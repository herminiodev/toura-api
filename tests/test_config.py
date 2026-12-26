import pytest

from app.core.config import Settings


@pytest.mark.parametrize("scheme", ["postgresql", "postgresql+psycopg"])
def test_database_url_always_uses_psycopg(scheme: str) -> None:
    settings = Settings(database_url=f"{scheme}://toura:secret@db:5432/toura")
    assert settings.database_url == "postgresql+psycopg://toura:secret@db:5432/toura"
