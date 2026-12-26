from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from qa_toolkit import Contract

from app.core.config import get_settings
from app.main import create_app


@pytest.fixture(scope="session", autouse=True)
def migrated_database() -> None:
    # The tests rebuild the schema, so refuse any database that is not a test one.
    if not get_settings().database_url.endswith("_test"):
        pytest.exit("DATABASE_URL must point to a database whose name ends in _test")
    config = Config("alembic.ini")
    command.downgrade(config, "base")
    command.upgrade(config, "head")


@pytest.fixture
def client() -> Iterator[TestClient]:
    app = create_app()
    with TestClient(app, raise_server_exceptions=False) as test_client:
        # Every response in the tests must be what /docs promises to clients.
        Contract(app.openapi()).watch(test_client)
        yield test_client
