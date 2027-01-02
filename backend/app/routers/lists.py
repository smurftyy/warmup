from fastapi import APIRouter, status
from sqlalchemy import select

from app.access import AccessibleList, AllLists, ListAccess, OwnedList, Role
from app.db import DbSession
from app.models import Item, TodoList
from app.schemas import ItemOut, ListDetailOut, ListIn, ListOut
from app.sessions import CurrentUser

router = APIRouter(prefix="/lists", tags=["lists"])


def _to_out(access: ListAccess) -> ListOut:
    todo_list = access.todo_list
    return ListOut(
        id=todo_list.id, name=todo_list.name, role=access.role, open_count=access.open_count
    )


@router.get("")
def get_lists(lists: AllLists) -> list[ListOut]:
    """Every list the user can open, oldest first."""
    return [_to_out(access) for access in lists]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_list(body: ListIn, db: DbSession, user: CurrentUser) -> ListOut:
    todo_list = TodoList(owner_id=user.id, name=body.name)
    db.add(todo_list)
    db.commit()
    return _to_out(ListAccess(todo_list, Role.OWNER, open_count=0))


@router.get("/{list_id}")
def get_list(access: AccessibleList, db: DbSession) -> ListDetailOut:
    """One list with its items in order."""
    items = db.scalars(
        select(Item)
        .where(Item.list_id == access.todo_list.id)
        .order_by(Item.position, Item.created_at, Item.id)
    )
    return ListDetailOut(
        **_to_out(access).model_dump(), items=[ItemOut.model_validate(item) for item in items]
    )


@router.patch("/{list_id}")
def rename_list(body: ListIn, access: OwnedList, db: DbSession) -> ListOut:
    access.todo_list.name = body.name
    db.commit()
    return _to_out(access)


@router.delete("/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(access: OwnedList, db: DbSession) -> None:
    """Delete a list. The database deletes its items and shares with it."""
    db.delete(access.todo_list)
    db.commit()
