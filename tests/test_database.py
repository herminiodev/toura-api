import pytest
from sqlalchemy import text
from sqlalchemy.exc import DataError, IntegrityError

from app.core.database import get_engine

INSERT = text("INSERT INTO provinces (slug, name, capital) VALUES (:slug, :name, 'Test')")


def test_connection_uses_utc() -> None:
    with get_engine().connect() as connection:
        assert connection.scalar(text("SHOW timezone")) == "UTC"


def test_refuses_text_that_does_not_fit_instead_of_cutting_it() -> None:
    with get_engine().connect() as connection, pytest.raises(DataError):
        connection.execute(INSERT, {"slug": "x" * 61, "name": "Test"})


def test_refuses_a_repeated_slug() -> None:
    with get_engine().connect() as connection, pytest.raises(IntegrityError):
        connection.execute(INSERT, {"slug": "luanda", "name": "Another name"})
