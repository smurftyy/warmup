"""Request and response bodies. Validation messages are shown to users as they are."""

from datetime import date
from typing import Annotated
from uuid import UUID

from email_validator import EmailNotValidError, validate_email
from pydantic import AfterValidator, BaseModel, ConfigDict
from pydantic_core import PydanticCustomError

from app.access import Role

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MAX_LIST_NAME_LENGTH = 100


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


Email = Annotated[str, AfterValidator(_check_email)]
Password = Annotated[str, AfterValidator(_check_password)]
NewPassword = Annotated[Password, AfterValidator(_check_new_password)]
ListName = Annotated[str, AfterValidator(_check_list_name)]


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
