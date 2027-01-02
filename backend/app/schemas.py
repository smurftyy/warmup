"""Request and response bodies. Validation messages are shown to users as they are."""

from typing import Annotated
from uuid import UUID

from email_validator import EmailNotValidError, validate_email
from pydantic import AfterValidator, BaseModel, ConfigDict
from pydantic_core import PydanticCustomError

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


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
    try:
        value.encode()
    except UnicodeEncodeError:
        # JSON can carry half of a surrogate pair, which cannot be hashed.
        raise PydanticCustomError(
            "password_invalid", "This password contains a character that cannot be used."
        ) from None
    return value


def _check_new_password(value: str) -> str:
    if len(value) < MIN_PASSWORD_LENGTH:
        raise PydanticCustomError(
            "password_too_short",
            "Use a password of at least {min} characters.",
            {"min": MIN_PASSWORD_LENGTH},
        )
    return value


Email = Annotated[str, AfterValidator(_check_email)]
Password = Annotated[str, AfterValidator(_check_password)]
NewPassword = Annotated[Password, AfterValidator(_check_new_password)]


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
