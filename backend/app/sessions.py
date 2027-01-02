"""Login sessions: a random token in the browser's cookie, and only its hash in the database."""

import secrets
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Response, status
from sqlalchemy import delete, func, select

from app.config import get_settings
from app.db import DbSession
from app.models import User, UserSession

COOKIE_NAME = "session"

SessionToken = Annotated[str | None, Cookie(alias=COOKIE_NAME, include_in_schema=False)]


def _hash_token(token: str) -> str:
    # The token is long and random, so a fast hash is enough. Passwords need Argon2id.
    return sha256(token.encode()).hexdigest()


def _delete_session(db: DbSession, token: str | None) -> None:
    if token:
        db.execute(delete(UserSession).where(UserSession.token_hash == _hash_token(token)))


def start_session(db: DbSession, response: Response, user: User, old_token: str | None) -> None:
    """Log the user in, ending the browser's previous session if it had one. The caller commits."""
    settings = get_settings()
    lifetime = timedelta(days=settings.session_days)
    token = secrets.token_urlsafe(32)

    _delete_session(db, old_token)
    db.execute(
        delete(UserSession).where(
            UserSession.user_id == user.id, UserSession.expires_at <= func.now()
        )
    )
    db.add(
        UserSession(
            token_hash=_hash_token(token),
            user_id=user.id,
            expires_at=datetime.now(UTC) + lifetime,
        )
    )
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=int(lifetime.total_seconds()),
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
    )


def end_session(db: DbSession, response: Response, token: str | None) -> None:
    """Log out. Does nothing if there is no session. The caller commits."""
    _delete_session(db, token)
    response.delete_cookie(
        COOKIE_NAME,
        httponly=True,
        secure=get_settings().session_cookie_secure,
        samesite="lax",
    )


def get_current_user(db: DbSession, token: SessionToken = None) -> User:
    user = None
    if token:
        user = db.scalar(
            select(User)
            .join(UserSession)
            .where(
                UserSession.token_hash == _hash_token(token), UserSession.expires_at > func.now()
            )
        )
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Log in to continue.")
    return user


# Add this to an endpoint's parameters to require a logged-in user.
CurrentUser = Annotated[User, Depends(get_current_user)]
