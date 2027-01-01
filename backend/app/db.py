from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import URL, create_engine, make_url
from sqlalchemy.orm import Session, sessionmaker

from app.config import get_settings


def to_sqlalchemy_url(database_url: str) -> URL:
    """Select the psycopg 3 driver, which plain postgres:// and postgresql:// URLs do not."""
    url = make_url(database_url)
    if url.drivername not in {"postgres", "postgresql", "postgresql+psycopg"}:
        raise ValueError("DATABASE_URL must start with postgresql://")
    return url.set(drivername="postgresql+psycopg")


# Creating the engine does not connect; the first query does.
engine = create_engine(
    to_sqlalchemy_url(get_settings().database_url.get_secret_value()),
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(engine)


def get_db() -> Iterator[Session]:
    """Give a request its own session. Endpoints commit; anything uncommitted is rolled back."""
    with SessionLocal() as session:
        yield session


DbSession = Annotated[Session, Depends(get_db)]
