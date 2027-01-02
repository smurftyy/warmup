"""Who can see and change which lists and items. Every list and item endpoint goes through here.

The user always comes from the session, never from the URL or the request body.
"""

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy import Select, and_, func, literal, or_, select

from app.db import DbSession
from app.models import Item, ListShare, TodoList, User
from app.sessions import CurrentUser


class Role(StrEnum):
    OWNER = "owner"
    COLLABORATOR = "collaborator"


@dataclass
class ListAccess:
    """A list the current user may open, and what they are to it."""

    todo_list: TodoList
    role: Role
    open_count: int


def _accessible_lists(user: User) -> Select[TodoList, int]:
    """The rule itself: lists the user owns, and lists shared with them."""
    open_count = (
        select(func.count())
        .select_from(Item)
        .where(Item.list_id == TodoList.id, Item.is_done.is_(False))
        .scalar_subquery()
    )
    share = and_(ListShare.list_id == TodoList.id, ListShare.user_id == user.id)
    return (
        select(TodoList, open_count)
        .outerjoin(ListShare, share)
        .where(or_(TodoList.owner_id == user.id, ListShare.user_id == user.id))
    )


def _to_access(user: User, todo_list: TodoList, open_count: int) -> ListAccess:
    role = Role.OWNER if todo_list.owner_id == user.id else Role.COLLABORATOR
    return ListAccess(todo_list, role, open_count)


def _not_found(thing: str) -> HTTPException:
    # Also the answer for someone else's list or item, so it does not confirm that it exists.
    return HTTPException(status.HTTP_404_NOT_FOUND, f"This {thing} could not be found.")


def _parse_id(value: str, thing: str) -> UUID:
    """A mistyped ID in a link is a list or item that does not exist, not a form error."""
    try:
        return UUID(value)
    except ValueError:
        raise _not_found(thing) from None


def get_all_access(db: DbSession, user: CurrentUser) -> list[ListAccess]:
    """Every list the user may open, oldest first."""
    query = _accessible_lists(user).order_by(TodoList.created_at, TodoList.id)
    return [_to_access(user, *row) for row in db.execute(query)]


def get_list_access(list_id: str, db: DbSession, user: CurrentUser) -> ListAccess:
    query = _accessible_lists(user).where(TodoList.id == _parse_id(list_id, "list"))
    row = db.execute(query).one_or_none()
    if row is None:
        raise _not_found("list")
    return _to_access(user, *row)


def lock_list(db: DbSession, list_id: UUID) -> None:
    """Make other changes that lock this list wait until this one commits."""
    locked = db.scalar(select(TodoList.id).where(TodoList.id == list_id).with_for_update())
    if locked is None:  # Deleted since the access check.
        raise _not_found("list")


def get_owned_list(
    access: Annotated[ListAccess, Depends(get_list_access)], db: DbSession
) -> ListAccess:
    """Load a list to rename or delete it."""
    if access.role is not Role.OWNER:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only the list's owner can do this.")
    lock_list(db, access.todo_list.id)
    return access


def get_item(item_id: str, db: DbSession, user: CurrentUser) -> Item:
    """Load an item to change it. The lock makes an edit during a delete a 404, not a crash."""
    accessible = _accessible_lists(user).with_only_columns(literal(1))
    item = db.scalar(
        select(Item)
        .where(
            Item.id == _parse_id(item_id, "item"),
            accessible.where(TodoList.id == Item.list_id).correlate(Item).exists(),
        )
        .with_for_update()
    )
    if item is None:
        raise _not_found("item")
    return item


# Add one of these to an endpoint's parameters. Each needs a logged-in user and returns a 404
# for anything they cannot open.
AllLists = Annotated[list[ListAccess], Depends(get_all_access)]
AccessibleList = Annotated[ListAccess, Depends(get_list_access)]
OwnedList = Annotated[ListAccess, Depends(get_owned_list)]
AccessibleItem = Annotated[Item, Depends(get_item)]
