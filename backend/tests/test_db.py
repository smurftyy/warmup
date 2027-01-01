import pytest
from sqlalchemy import text

from app.db import SessionLocal, to_sqlalchemy_url


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+psycopg"])
def test_url_uses_psycopg_and_keeps_the_rest(scheme: str) -> None:
    url = to_sqlalchemy_url(f"{scheme}://ada:p%40ss@db.example.com:5433/todo?sslmode=require")
    assert url.drivername == "postgresql+psycopg"
    assert (url.username, url.password) == ("ada", "p@ss")
    assert (url.host, url.port, url.database) == ("db.example.com", 5433, "todo")
    assert url.query == {"sslmode": "require"}


def test_url_rejects_other_databases() -> None:
    with pytest.raises(ValueError, match="DATABASE_URL"):
        to_sqlalchemy_url("sqlite:///todo.db")


def test_connects_to_the_database() -> None:
    with SessionLocal() as session:
        assert session.scalar(text("SELECT 1")) == 1
