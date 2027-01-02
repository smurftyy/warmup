from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from app.db import engine


@pytest.fixture
def db() -> Iterator[Session]:
    """A session whose changes, even committed ones, are undone when the test ends."""
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()
