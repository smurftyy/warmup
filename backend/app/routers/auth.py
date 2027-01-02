from fastapi import APIRouter, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db import DbSession
from app.login_limits import clear_attempts, record_attempt
from app.models import User
from app.passwords import hash_password, needs_rehash, verify_password
from app.schemas import LoginIn, SignupIn, UserOut
from app.sessions import CurrentUser, SessionToken, end_session, start_session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def signup(body: SignupIn, db: DbSession, response: Response, token: SessionToken = None) -> User:
    """Create an account and log in."""
    user = User(email=body.email, password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        # The unique constraint decides, so two sign-ups at the same moment cannot both win.
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "This email already has an account."
        ) from None
    start_session(db, response, user, token)
    db.commit()
    return user


@router.post("/login", response_model=UserOut)
def login(
    body: LoginIn,
    db: DbSession,
    request: Request,
    response: Response,
    token: SessionToken = None,
) -> User:
    """Log in. Too many failed attempts return a 429."""
    record_attempt(db, body.email, request.client.host if request.client else "unknown")

    user = db.scalar(select(User).where(User.email == body.email))
    password_hash = user.password_hash if user else None
    if not verify_password(password_hash, body.password) or user is None:
        # The same answer for every cause, so it does not reveal which accounts exist.
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password.")

    if password_hash and needs_rehash(password_hash):
        user.password_hash = hash_password(body.password)
    clear_attempts(db, body.email)
    start_session(db, response, user, token)
    db.commit()
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(db: DbSession, response: Response, token: SessionToken = None) -> None:
    """Log out. Succeeds even if nobody is logged in."""
    end_session(db, response, token)
    db.commit()


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user
