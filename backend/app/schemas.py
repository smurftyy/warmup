"""Request and response bodies. Validation messages are shown to users as they are."""

import re
from datetime import date
from typing import Annotated
from uuid import UUID

from email_validator import EmailNotValidError, validate_email
from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    StrictBool,
    field_validator,
)
from pydantic_core import PydanticCustomError

from app.access import Role

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MAX_LIST_NAME_LENGTH = 100
MAX_ITEM_TEXT_LENGTH = 500


def _check_characters(value: str) -> str:
    """Refuse what PostgreSQL cannot store: null characters and halves of surrogate pairs."""
    if any(char == "\0" or "\ud800" <= char <= "\udfff" for char in value):
        raise PydanticCustomError(
            "characters_invalid", "This contains a character that cannot be used."
        )
    return value


def _check_email(value: str) -> str:
    value = value.strip()
    if not value:
        raise PydanticCustomError("email_empty", "Enter your email.")
    try:
        # Lowercase, because the database stores and compares emails that way.
        return validate_email(value, check_deliverability=False).normalized.lower()
    except EmailNotValidError:
        raise PydanticCustomError("email_invalid", "Enter a valid email address.") from None


def _check_password(value: str) -> str:
    if not value:
        raise PydanticCustomError("password_empty", "Enter a password.")
    if len(value) > MAX_PASSWORD_LENGTH:
        raise PydanticCustomError(
            "password_too_long",
            "Use a password of {max} characters or fewer.",
            {"max": MAX_PASSWORD_LENGTH},
        )
    return _check_characters(value)


def _check_new_password(value: str) -> str:
    if len(value) < MIN_PASSWORD_LENGTH:
        raise PydanticCustomError(
            "password_too_short",
            "Use a password of at least {min} characters.",
            {"min": MIN_PASSWORD_LENGTH},
        )
    return value


def _check_list_name(value: str) -> str:
    value = value.strip()
    if not value:
        raise PydanticCustomError("name_empty", "Enter a name for the list.")
    if len(value) > MAX_LIST_NAME_LENGTH:
        raise PydanticCustomError(
            "name_too_long", "Use {max} characters or fewer.", {"max": MAX_LIST_NAME_LENGTH}
        )
    return _check_characters(value)


def _check_item_text(value: str) -> str:
    value = value.strip()
    if not value:
        raise PydanticCustomError("text_empty", "Enter some text for the item.")
    if len(value) > MAX_ITEM_TEXT_LENGTH:
        raise PydanticCustomError(
            "text_too_long", "Use {max} characters or fewer.", {"max": MAX_ITEM_TEXT_LENGTH}
        )
    return _check_characters(value)


def _check_date(value: object) -> date:
    """Accept only YYYY-MM-DD. Pydantic alone would also turn numbers and times into dates."""
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise PydanticCustomError("date_invalid", "Enter a valid date.")


Email = Annotated[str, AfterValidator(_check_email)]
Password = Annotated[str, AfterValidator(_check_password)]
NewPassword = Annotated[Password, AfterValidator(_check_new_password)]
ListName = Annotated[str, AfterValidator(_check_list_name)]
ItemText = Annotated[str, AfterValidator(_check_item_text)]
DueDate = Annotated[date, BeforeValidator(_check_date)]


class LoginIn(BaseModel):
    email: Email
    password: Password


class SignupIn(BaseModel):
    email: Email
    password: NewPassword


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str


class ListIn(BaseModel):
    name: ListName


class ListOut(BaseModel):
    id: UUID
    name: str
    role: Role
    open_count: int


class ItemIn(BaseModel):
    text: ItemText
    due_date: DueDate | None = None


class ItemUpdate(BaseModel):
    """Every field is optional. Use model_dump(exclude_unset=True) to see which were sent."""

    text: ItemText | None = None
    is_done: StrictBool | None = None
    due_date: DueDate | None = None

    @field_validator("text", "is_done", mode="before")
    @classmethod
    def _not_null(cls, value: object) -> object:
        # Runs only for fields that were sent. Of these, only due_date can be removed.
        if value is None:
            raise PydanticCustomError("null_not_allowed", "This cannot be empty.")
        return value


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    list_id: UUID
    text: str
    is_done: bool
    due_date: date | None
    position: int


class ListDetailOut(ListOut):
    items: list[ItemOut]
