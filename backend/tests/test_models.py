from datetime import UTC, datetime
from uuid import uuid4

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import func, inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Base, Item, ListShare, TodoList, User, UserSession


def add_user(db: Session, email: str | None = None) -> User:
    # A random address cannot clash with accounts already in a development database.
    user = User(email=email or f"{uuid4()}@example.com")
    db.add(user)
    db.flush()
    return user


def add_list(db: Session, owner: User, name: str = "Groceries") -> TodoList:
    todo_list = TodoList(owner_id=owner.id, name=name)
    db.add(todo_list)
    db.flush()
    return todo_list


def count(db: Session, model: type[Base]) -> int:
    return db.scalar(select(func.count()).select_from(model)) or 0


def test_migrations_match_the_models(db: Session) -> None:
    context = MigrationContext.configure(db.connection())
    assert compare_metadata(context, Base.metadata) == []


def test_foreign_keys_are_indexed(db: Session) -> None:
    inspector = inspect(db.connection())
    for table, column in [
        ("sessions", "user_id"),
        ("lists", "owner_id"),
        ("items", "list_id"),
        ("list_shares", "user_id"),
    ]:
        assert [column] in [index["column_names"] for index in inspector.get_indexes(table)]


def test_new_item_defaults(db: Session) -> None:
    item = Item(list_id=add_list(db, add_user(db)).id, text="Milk")
    db.add(item)
    db.flush()
    assert (item.is_done, item.due_date, item.position) == (False, None, 0)
    assert item.created_at.tzinfo is not None


def test_email_must_be_lowercase(db: Session) -> None:
    with pytest.raises(IntegrityError, match="users_email_check"):
        add_user(db, "Ada@example.com")


def test_email_must_be_unique(db: Session) -> None:
    user = add_user(db)
    with pytest.raises(IntegrityError, match="users_email_key"):
        add_user(db, user.email)


@pytest.mark.parametrize("name", ["", "   ", "x" * 101])
def test_list_name_length(db: Session, name: str) -> None:
    owner = add_user(db)
    add_list(db, owner, "x" * 100)
    with pytest.raises(IntegrityError, match="lists_name_check"):
        add_list(db, owner, name)


@pytest.mark.parametrize("text", ["", "   ", "x" * 501])
def test_item_text_length(db: Session, text: str) -> None:
    todo_list = add_list(db, add_user(db))
    db.add(Item(list_id=todo_list.id, text="x" * 500))
    db.flush()
    db.add(Item(list_id=todo_list.id, text=text))
    with pytest.raises(IntegrityError, match="items_text_check"):
        db.flush()


def test_deleting_a_list_deletes_only_its_items_and_shares(db: Session) -> None:
    owner, friend = add_user(db), add_user(db)
    doomed, kept = add_list(db, owner), add_list(db, owner, "Work")
    for todo_list in (doomed, kept):
        db.add(Item(list_id=todo_list.id, text="Milk"))
        db.add(ListShare(list_id=todo_list.id, user_id=friend.id))
    db.flush()
    kept_id = kept.id

    db.delete(doomed)
    db.flush()

    # Other rows may exist in a development database, so look only at these users' lists.
    shares = select(ListShare.list_id).where(ListShare.user_id == friend.id)
    assert db.scalars(shares).all() == [kept_id]
    items = select(Item.list_id).join(TodoList).where(TodoList.owner_id == owner.id)
    assert db.scalars(items).all() == [kept_id]


def test_deleting_a_user_deletes_their_data(db: Session) -> None:
    before = [count(db, model) for model in (User, UserSession, TodoList, Item)]
    user = add_user(db)
    db.add(Item(list_id=add_list(db, user).id, text="Milk"))
    db.add(UserSession(token_hash="test-hash", user_id=user.id, expires_at=datetime.now(UTC)))
    db.flush()

    db.delete(user)
    db.flush()

    assert [count(db, model) for model in (User, UserSession, TodoList, Item)] == before
