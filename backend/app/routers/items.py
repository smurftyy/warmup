from fastapi import APIRouter, status
from sqlalchemy import func, select

from app.access import AccessibleItem, AccessibleList, lock_list
from app.db import DbSession
from app.models import Item
from app.schemas import ItemIn, ItemOut, ItemUpdate

router = APIRouter(tags=["items"])


@router.post("/lists/{list_id}/items", status_code=status.HTTP_201_CREATED, response_model=ItemOut)
def add_item(body: ItemIn, access: AccessibleList, db: DbSession) -> Item:
    """Add an item to the bottom of a list."""
    list_id = access.todo_list.id
    # One at a time per list, so that two new items cannot get the same position.
    lock_list(db, list_id)
    last = db.scalar(select(func.max(Item.position)).where(Item.list_id == list_id))
    item = Item(
        list_id=list_id,
        text=body.text,
        due_date=body.due_date,
        position=0 if last is None else last + 1,
    )
    db.add(item)
    db.commit()
    return item


@router.patch("/items/{item_id}", response_model=ItemOut)
def update_item(body: ItemUpdate, item: AccessibleItem, db: DbSession) -> Item:
    """Change only the fields that are sent. A null due_date removes the due date."""
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.commit()
    return item


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item: AccessibleItem, db: DbSession) -> None:
    db.delete(item)
    db.commit()
