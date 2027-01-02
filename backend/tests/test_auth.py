from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app import login_limits
from app.models import LoginAttempt, User, UserSession
from app.sessions import COOKIE_NAME

PASSWORD = "correct horse"


@pytest.fixture
def email() -> str:
    return f"{uuid4()}@example.com"


def signup(client: TestClient, email: str, password: str = PASSWORD) -> Response:
    return client.post("/api/auth/signup", json={"email": email, "password": password})


def login(client: TestClient, email: str, password: str = PASSWORD) -> Response:
    return client.post("/api/auth/login", json={"email": email, "password": password})


def find_user(db: Session, email: str) -> User:
    return db.scalars(select(User).where(User.email == email)).one()


# Sign-up


def test_signup_creates_the_account_and_logs_in(client: TestClient, email: str) -> None:
    response = signup(client, email)
    assert response.status_code == 201
    assert response.json() == {"id": response.json()["id"], "email": email}
    assert client.get("/api/auth/me").json() == response.json()


def test_password_is_stored_only_as_an_argon2id_hash(
    client: TestClient, db: Session, email: str
) -> None:
    signup(client, email)
    password_hash = find_user(db, email).password_hash
    assert password_hash is not None
    assert password_hash.startswith("$argon2id$")
    assert PASSWORD not in password_hash


def test_email_ignores_case_and_outer_spaces(client: TestClient, email: str) -> None:
    assert signup(client, f" {email.upper()} ").json()["email"] == email
    assert login(client, email.title()).status_code == 200
    assert signup(client, email.upper()).status_code == 409


def test_duplicate_email_is_a_409_and_keeps_the_first_password(
    client: TestClient, email: str
) -> None:
    signup(client, email)
    response = signup(client, email, "another password")
    assert response.status_code == 409
    assert response.json() == {"detail": "This email already has an account."}
    assert login(client, email).status_code == 200


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("email", "", "Enter your email."),
        ("email", "   ", "Enter your email."),
        ("email", "ada", "Enter a valid email address."),
        ("password", "", "Enter a password."),
        ("password", "x" * 7, "Use a password of at least 8 characters."),
        ("password", "x" * 129, "Use a password of 128 characters or fewer."),
    ],
)
def test_invalid_signup_fields_are_a_422(
    client: TestClient, email: str, field: str, value: str, message: str
) -> None:
    response = client.post(
        "/api/auth/signup", json={"email": email, "password": PASSWORD, field: value}
    )
    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert (error["loc"], error["msg"]) == (["body", field], message)


@pytest.mark.parametrize("path", ["signup", "login"])
def test_broken_unicode_in_a_password_is_a_422(client: TestClient, email: str, path: str) -> None:
    response = client.post(
        f"/api/auth/{path}",
        content=f'{{"email": "{email}", "password": "\\ud800aaaaaaaa"}}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "password"]


def test_a_422_does_not_repeat_the_password(client: TestClient) -> None:
    response = client.post("/api/auth/signup", json={"password": "hunter2"})
    assert response.status_code == 422
    assert "hunter2" not in response.text


# Login and logout


def test_login_with_empty_fields_is_a_422(client: TestClient) -> None:
    response = login(client, "", "")
    assert response.status_code == 422
    assert [error["loc"][1] for error in response.json()["detail"]] == ["email", "password"]


def test_wrong_password_unknown_email_and_no_password_look_the_same(
    client: TestClient, db: Session, email: str
) -> None:
    signup(client, email)
    client.cookies.clear()
    google_only = f"{uuid4()}@example.com"
    db.add(User(email=google_only))
    db.flush()

    responses = [
        login(client, email, "wrong password"),
        login(client, f"{uuid4()}@example.com"),
        login(client, google_only),
    ]
    for response in responses:
        assert response.status_code == 401
        assert response.json() == {"detail": "Wrong email or password."}
        assert "set-cookie" not in response.headers


def test_session_cookie_is_protected_and_only_its_hash_is_stored(
    client: TestClient, db: Session, email: str
) -> None:
    cookie = signup(client, email).headers["set-cookie"].lower()
    for attribute in ("httponly", "secure", "samesite=lax", "path=/", "max-age=2592000"):
        assert attribute in cookie

    stored = db.scalars(select(UserSession.token_hash).join(User).where(User.email == email)).one()
    assert stored == sha256(client.cookies[COOKIE_NAME].encode()).hexdigest()


def test_logout_ends_the_session_on_the_server(client: TestClient, email: str) -> None:
    signup(client, email)
    token = client.cookies[COOKIE_NAME]

    assert client.post("/api/auth/logout").status_code == 204
    assert COOKIE_NAME not in client.cookies
    client.cookies.set(COOKIE_NAME, token)
    assert client.get("/api/auth/me").status_code == 401


def test_logout_succeeds_when_nobody_is_logged_in(client: TestClient) -> None:
    assert client.post("/api/auth/logout").status_code == 204


def test_me_without_a_valid_session_is_a_401(client: TestClient) -> None:
    assert client.get("/api/auth/me").status_code == 401
    client.cookies.set(COOKIE_NAME, "made-up")
    assert client.get("/api/auth/me").status_code == 401


def test_expired_session_stops_working_and_is_removed_at_login(
    client: TestClient, db: Session, email: str
) -> None:
    signup(client, email)
    user = find_user(db, email)
    sessions = update(UserSession).where(UserSession.user_id == user.id)
    db.execute(sessions.values(expires_at=datetime.now(UTC) - timedelta(minutes=1)))
    assert client.get("/api/auth/me").status_code == 401

    client.cookies.clear()
    login(client, email)
    hashes = db.scalars(select(UserSession).where(UserSession.user_id == user.id)).all()
    assert len(hashes) == 1


def test_logging_in_again_replaces_this_browsers_session(client: TestClient, email: str) -> None:
    signup(client, email)
    old_token = client.cookies[COOKIE_NAME]
    login(client, email)
    assert client.get("/api/auth/me").status_code == 200

    client.cookies.clear()
    client.cookies.set(COOKIE_NAME, old_token)
    assert client.get("/api/auth/me").status_code == 401


def test_login_upgrades_an_old_hash(client: TestClient, db: Session, email: str) -> None:
    weak = PasswordHasher(time_cost=1, memory_cost=8, parallelism=1).hash(PASSWORD)
    db.add(User(email=email, password_hash=weak))
    db.flush()

    assert login(client, email).status_code == 200
    assert find_user(db, email).password_hash != weak
    assert login(client, email).status_code == 200


# Limits on failed logins


def test_too_many_failures_block_only_that_account(
    client: TestClient, email: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(login_limits, "MAX_PER_ACCOUNT", 3)
    other = f"{uuid4()}@example.com"
    signup(client, email)
    signup(client, other)

    assert [login(client, email, "wrong").status_code for _ in range(4)] == [401, 401, 401, 429]
    blocked = login(client, email)
    assert blocked.status_code == 429
    assert blocked.headers["retry-after"] == "900"
    assert login(client, other).status_code == 200


def test_unknown_accounts_are_limited_too(
    client: TestClient, email: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(login_limits, "MAX_PER_ACCOUNT", 1)
    assert [login(client, email).status_code for _ in range(2)] == [401, 429]


def test_too_many_failures_from_one_address_block_it(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(login_limits, "MAX_PER_IP", 3)
    codes = [login(client, f"{uuid4()}@example.com").status_code for _ in range(4)]
    assert codes == [401, 401, 401, 429]


def test_a_successful_login_resets_the_account_limit(
    client: TestClient, email: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(login_limits, "MAX_PER_ACCOUNT", 2)
    signup(client, email)
    for _ in range(3):
        assert login(client, email, "wrong").status_code == 401
        assert login(client, email).status_code == 200


def test_the_limit_ends_after_the_window(
    client: TestClient, db: Session, email: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(login_limits, "MAX_PER_ACCOUNT", 1)
    signup(client, email)
    assert [login(client, email, "wrong").status_code for _ in range(2)] == [401, 429]

    db.execute(
        update(LoginAttempt)
        .where(LoginAttempt.email == email)
        .values(created_at=LoginAttempt.created_at - login_limits.WINDOW)
    )
    assert login(client, email).status_code == 200


@pytest.mark.parametrize(
    ("host", "key"),
    [
        ("203.0.113.5", "203.0.113.5"),
        ("::ffff:203.0.113.5", "203.0.113.5"),
        ("2001:db8:1:2:3:4:5:6", "2001:db8:1:2::/64"),
        ("testclient", "testclient"),
    ],
)
def test_ip_key(host: str, key: str) -> None:
    assert login_limits._ip_key(host) == key


# Requests from other sites


@pytest.mark.parametrize("origin", ["https://evil.example", "null", "https://testserver.evil.com"])
def test_other_sites_cannot_change_anything(client: TestClient, email: str, origin: str) -> None:
    signup(client, email)
    response = client.post("/api/auth/logout", headers={"Origin": origin})
    assert response.status_code == 403
    assert client.get("/api/auth/me", headers={"Origin": origin}).status_code == 200


@pytest.mark.parametrize("origin", ["http://localhost:5173", "https://testserver"])
def test_the_app_itself_can(client: TestClient, origin: str) -> None:
    response = client.post("/api/auth/logout", headers={"Origin": origin})
    assert response.status_code == 204
