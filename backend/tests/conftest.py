from collections.abc import Iterator
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db import engine, get_db
from app.main import app


@pytest.fixture
def db() -> Iterator[Session]:
    """A session whose changes, even committed ones, are undone when the test ends."""
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    """A browser-like client that keeps cookies and uses the test's database session."""
    app.dependency_overrides[get_db] = lambda: db
    # https, because the session cookie is Secure.
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client
    app.dependency_overrides.clear()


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
