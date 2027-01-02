from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.access import get_item
from app.main import app
from app.models import Item, ListShare, TodoList, User

NOT_FOUND = {"detail": "This list could not be found."}


def sign_up(client: TestClient) -> UUID:
    body = {"email": f"{uuid4()}@example.com", "password": "correct horse"}
    return UUID(client.post("/api/auth/signup", json=body).json()["id"])


@pytest.fixture
def ada(client: TestClient) -> TestClient:
    sign_up(client)
    return client


@pytest.fixture
def bob(client: TestClient) -> Iterator[TestClient]:
    """A second browser, logged in to another account."""
    with TestClient(app, base_url="https://testserver") as other:
        sign_up(other)
        yield other


def create(client: TestClient, name: str = "Groceries") -> str:
    response = client.post("/api/lists", json={"name": name})
    assert response.status_code == 201
    return str(response.json()["id"])


def add_items(db: Session, list_id: str, *items: Item) -> None:
    for item in items:
        item.list_id = UUID(list_id)
    db.add_all(items)
    db.flush()


def share_with(db: Session, list_id: str, client: TestClient) -> None:
    user_id = UUID(client.get("/api/auth/me").json()["id"])
    db.add(ListShare(list_id=UUID(list_id), user_id=user_id))
    db.flush()


def user_of(db: Session, client: TestClient) -> User:
    return db.get_one(User, UUID(client.get("/api/auth/me").json()["id"]))


# Endpoints


def test_a_new_account_has_no_lists(ada: TestClient) -> None:
    response = ada.get("/api/lists")
    assert (response.status_code, response.json()) == (200, [])


def test_create_returns_the_list_and_saves_it(ada: TestClient) -> None:
    response = ada.post("/api/lists", json={"name": "  Groceries  "})
    assert response.status_code == 201
    created = response.json()
    assert created == {
        "id": created["id"],
        "name": "Groceries",
        "role": "owner",
        "open_count": 0,
    }
    assert ada.get("/api/lists").json() == [created]


def test_lists_are_oldest_first_with_their_own_open_counts(ada: TestClient, db: Session) -> None:
    ids = [create(ada, name) for name in ("One", "Two", "Three")]
    for age, list_id in enumerate(ids):
        # Everything in a test shares one transaction, so created_at would be identical.
        db.get_one(TodoList, UUID(list_id)).created_at = datetime.now(UTC) - timedelta(days=age)
    add_items(db, ids[0], Item(text="a"), Item(text="b"), Item(text="c", is_done=True))
    add_items(db, ids[1], Item(text="d", is_done=True))

    lists = ada.get("/api/lists").json()
    assert [(entry["name"], entry["open_count"]) for entry in lists] == [
        ("Three", 0),
        ("Two", 0),
        ("One", 2),
    ]


def test_get_one_list_includes_its_items_in_order(ada: TestClient, db: Session) -> None:
    list_id = create(ada)
    add_items(
        db,
        list_id,
        Item(text="Second", position=1, is_done=True),
        Item(text="First", position=0, due_date=datetime(2027, 1, 5).date()),
    )
    response = ada.get(f"/api/lists/{list_id}")
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "id": list_id,
        "name": "Groceries",
        "role": "owner",
        "open_count": 1,
        "items": [
            {
                "id": body["items"][0]["id"],
                "list_id": list_id,
                "text": "First",
                "is_done": False,
                "due_date": "2027-01-05",
                "position": 0,
            },
            {
                "id": body["items"][1]["id"],
                "list_id": list_id,
                "text": "Second",
                "is_done": True,
                "due_date": None,
                "position": 1,
            },
        ],
    }


def test_rename_returns_the_list_and_saves_it(ada: TestClient, db: Session) -> None:
    list_id = create(ada)
    add_items(db, list_id, Item(text="Milk"))
    response = ada.patch(f"/api/lists/{list_id}", json={"name": " Food "})
    assert response.status_code == 200
    assert response.json() == {"id": list_id, "name": "Food", "role": "owner", "open_count": 1}
    assert ada.get("/api/lists").json() == [response.json()]


def test_delete_removes_the_list_and_its_items(ada: TestClient, db: Session) -> None:
    doomed, kept = create(ada), create(ada, "Work")
    add_items(db, doomed, Item(text="Milk"))

    assert ada.delete(f"/api/lists/{doomed}").status_code == 204
    assert [entry["id"] for entry in ada.get("/api/lists").json()] == [kept]
    assert ada.delete(f"/api/lists/{doomed}").status_code == 404
    items = select(func.count()).select_from(Item).where(Item.list_id == UUID(doomed))
    assert db.scalar(items) == 0


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("", "Enter a name for the list."),
        ("   ", "Enter a name for the list."),
        ("x" * 101, "Use 100 characters or fewer."),
        ("a\0b", "This contains a character that cannot be used."),
    ],
)
def test_invalid_names_are_a_422(ada: TestClient, name: str, message: str) -> None:
    list_id = create(ada)
    for response in (
        ada.post("/api/lists", json={"name": name}),
        ada.patch(f"/api/lists/{list_id}", json={"name": name}),
    ):
        assert response.status_code == 422
        [error] = response.json()["detail"]
        assert (error["loc"], error["msg"]) == (["body", "name"], message)
    assert [entry["name"] for entry in ada.get("/api/lists").json()] == ["Groceries"]


def test_longest_name_counts_characters_not_bytes(ada: TestClient) -> None:
    assert ada.post("/api/lists", json={"name": f" {'🛒' * 100} "}).status_code == 201


# Access

REQUESTS = [("GET", None), ("PATCH", {"name": "Mine now"}), ("DELETE", None)]


@pytest.mark.parametrize(("method", "body"), REQUESTS)
def test_someone_elses_list_looks_like_a_missing_one(
    ada: TestClient, bob: TestClient, method: str, body: dict[str, str] | None
) -> None:
    list_id = create(ada)
    before = ada.get(f"/api/lists/{list_id}").json()

    for target in (list_id, str(uuid4()), "not-an-id"):
        response = bob.request(method, f"/api/lists/{target}", json=body)
        assert (response.status_code, response.json()) == (404, NOT_FOUND)

    assert bob.get("/api/lists").json() == []
    assert ada.get(f"/api/lists/{list_id}").json() == before


def test_an_owner_in_the_body_is_ignored(ada: TestClient, bob: TestClient) -> None:
    ada_id = ada.get("/api/auth/me").json()["id"]
    body = {"name": "Planted", "owner_id": ada_id, "user_id": ada_id}
    assert bob.post("/api/lists", json=body).status_code == 201
    assert ada.get("/api/lists").json() == []
    assert len(bob.get("/api/lists").json()) == 1


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/lists"),
        ("POST", "/api/lists"),
        ("GET", f"/api/lists/{uuid4()}"),
        ("PATCH", f"/api/lists/{uuid4()}"),
        ("DELETE", f"/api/lists/{uuid4()}"),
    ],
)
def test_every_endpoint_needs_a_login(client: TestClient, method: str, path: str) -> None:
    assert client.request(method, path, json={"name": "x"}).status_code == 401


def test_a_collaborator_can_open_a_list_but_not_rename_or_delete_it(
    ada: TestClient, bob: TestClient, db: Session
) -> None:
    list_id = create(ada)
    share_with(db, list_id, bob)
    add_items(db, list_id, Item(text="Milk"))

    shared = {"id": list_id, "name": "Groceries", "role": "collaborator", "open_count": 1}
    assert bob.get("/api/lists").json() == [shared]
    assert bob.get(f"/api/lists/{list_id}").json()["role"] == "collaborator"
    for response in (
        bob.patch(f"/api/lists/{list_id}", json={"name": "Mine now"}),
        bob.delete(f"/api/lists/{list_id}"),
    ):
        assert response.status_code == 403
    assert ada.get("/api/lists").json() == [{**shared, "role": "owner"}]


def test_sharing_with_several_people_does_not_repeat_the_list(
    ada: TestClient, bob: TestClient, db: Session
) -> None:
    list_id = create(ada)
    share_with(db, list_id, bob)
    with TestClient(app, base_url="https://testserver") as carol:
        sign_up(carol)
        share_with(db, list_id, carol)
        for person in (ada, bob, carol):
            assert len(person.get("/api/lists").json()) == 1


def test_item_access_follows_its_list(ada: TestClient, bob: TestClient, db: Session) -> None:
    """The item endpoints (#8) use this check, so it is tested directly until they exist."""
    list_id = create(ada)
    create(bob)
    item = Item(text="Milk")
    add_items(db, list_id, item)
    owner, stranger = user_of(db, ada), user_of(db, bob)

    assert get_item(str(item.id), db, owner) is item
    for user, item_id in ((stranger, str(item.id)), (owner, str(uuid4())), (owner, "not-an-id")):
        with pytest.raises(HTTPException) as error:
            get_item(item_id, db, user)
        assert error.value.status_code == 404

    share_with(db, list_id, bob)
    assert get_item(str(item.id), db, stranger) is item
