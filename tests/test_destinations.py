import copy
import hashlib
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_engine
from app.main import create_app
from app.seed import seed

KEY = "test-key"
HEADERS = {"X-API-Key": KEY}
VALID: dict[str, Any] = {
    "slug": "blue-bay",
    "province": "namibe",
    "category": "beach",
    "latitude": -15.2,
    "longitude": 12.1,
    "source_url": "https://example.com/blue-bay",
    "translations": {
        "en": {"name": "Blue Bay", "summary": "A bay."},
        "pt": {"name": "Baía Azul", "summary": "Uma baía."},
    },
}


@pytest.fixture(autouse=True)
def empty_destinations() -> Iterator[None]:
    yield
    with get_engine().begin() as connection:
        connection.execute(text("TRUNCATE destinations CASCADE"))


@pytest.fixture
def client() -> Iterator[TestClient]:
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(
        admin_api_key_sha256=hashlib.sha256(KEY.encode()).hexdigest()
    )
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


def create(client: TestClient, **changes: Any) -> None:
    response = client.post("/v1/destinations", json=VALID | changes, headers=HEADERS)
    assert response.status_code == 201, response.text


def slugs(client: TestClient, **params: str | int) -> list[str]:
    body = client.get("/v1/destinations", params=params).json()
    return [item["slug"] for item in body["items"]]


def test_creates_and_returns_a_destination(client: TestClient) -> None:
    response = client.post("/v1/destinations", json=VALID, headers=HEADERS)
    assert response.status_code == 201
    assert response.headers["Location"] == "/v1/destinations/blue-bay"
    assert response.json() == {
        "slug": "blue-bay",
        "name": "Blue Bay",
        "summary": "A bay.",
        "category": "beach",
        "province": {"slug": "namibe", "name": "Namibe"},
        "latitude": -15.2,
        "longitude": 12.1,
        "source_url": "https://example.com/blue-bay",
    }
    assert client.get("/v1/destinations/blue-bay").json() == response.json()


@pytest.mark.parametrize(
    ("header", "language", "name"),
    [("pt-AO", "pt", "Baía Azul"), ("en", "en", "Blue Bay"), ("fr", "en", "Blue Bay")],
)
def test_content_follows_the_language(
    client: TestClient, header: str, language: str, name: str
) -> None:
    create(client)
    for path in ("/v1/destinations/blue-bay", "/v1/destinations"):
        response = client.get(path, headers={"Accept-Language": header})
        body = response.json()
        assert (body["items"][0] if "items" in body else body)["name"] == name
        assert response.headers["Content-Language"] == language
        assert response.headers["Vary"] == "Accept-Language"


def test_filters_combine_and_total_counts_only_the_matches(client: TestClient) -> None:
    create(client)
    create(client, slug="green-hill", category="nature")
    create(client, slug="old-fort", province="luanda", category="historic")
    assert slugs(client) == ["blue-bay", "green-hill", "old-fort"]
    assert slugs(client, province="namibe", category="nature") == ["green-hill"]
    assert slugs(client, province="luanda", category="beach") == []
    body = client.get("/v1/destinations", params={"province": "namibe", "limit": 1}).json()
    assert (len(body["items"]), body["total"]) == (1, 2)


@pytest.mark.parametrize("query", ["blue", "BAIA", "baía"])
def test_search_ignores_case_accents_and_reading_language(client: TestClient, query: str) -> None:
    create(client)
    body = client.get("/v1/destinations", params={"q": query}).json()
    assert body["total"] == 1
    assert body["items"][0]["name"] == "Blue Bay"


def test_search_treats_wildcards_as_text(client: TestClient) -> None:
    create(client)
    assert slugs(client, q="%") == []


def test_unknown_destination(client: TestClient) -> None:
    response = client.get("/v1/destinations/nowhere", headers={"Accept-Language": "pt"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "destination_not_found"
    assert response.json()["error"]["message"] == "Destino não encontrado."


@pytest.mark.parametrize("key", [None, "", "wrong", "chave-não-ascii".encode()])
def test_refuses_to_create_without_the_right_key(
    client: TestClient, key: str | bytes | None
) -> None:
    headers = {} if key is None else {"X-API-Key": key}
    response = client.post("/v1/destinations", json={}, headers=headers)  # type: ignore[arg-type]
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_api_key"
    assert slugs(client) == []


def test_nobody_can_create_when_no_key_is_configured() -> None:
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(admin_api_key_sha256=None)
    response = TestClient(app).post("/v1/destinations", json=VALID, headers=HEADERS)
    assert response.status_code == 401


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("latitude",), 90.1),
        (("latitude",), "NaN"),
        (("longitude",), -180.1),
        (("category",), "casino"),
        (("slug",), "Blue Bay"),
        (("source_url",), "javascript:alert(1)"),
        (("extra",), "x"),
        (("translations", "pt"), None),
        (("translations", "fr"), {"name": "Baie", "summary": "Une baie."}),
        (("translations", "en", "name"), "   "),
        (("translations", "en", "name"), "a\x00b"),
        (("translations", "en", "summary"), "x" * 501),
    ],
)
def test_rejects_invalid_data(client: TestClient, path: tuple[str, ...], value: object) -> None:
    data = copy.deepcopy(VALID)
    target = data
    for part in path[:-1]:
        target = target[part]
    target[path[-1]] = value
    response = client.post("/v1/destinations", json=data, headers=HEADERS)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert response.json()["error"]["fields"][0]["field"] == ".".join(("body", *path))


def test_requires_both_languages(client: TestClient) -> None:
    data = VALID | {"translations": {"en": VALID["translations"]["en"]}}
    response = client.post("/v1/destinations", json=data, headers=HEADERS)
    assert response.status_code == 422


def test_unknown_province_is_refused(client: TestClient) -> None:
    data = VALID | {"province": "atlantis"}
    response = client.post("/v1/destinations", json=data, headers=HEADERS)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "province_not_found"


@pytest.mark.parametrize("path", ["/v1/destinations", "/v1/provinces"])
def test_a_nul_character_is_a_client_error(client: TestClient, path: str) -> None:
    assert client.get(path, params={"q": "\x00"}).status_code == 422
    assert client.get(f"{path}/%00").status_code == 422


def test_simultaneous_requests_create_only_one(client: TestClient) -> None:
    attempts = 5  # the connection pool holds five connections
    barrier = Barrier(attempts)

    def attempt(number: int) -> int:
        barrier.wait(timeout=10)
        response = client.post(
            "/v1/destinations", json=VALID | {"latitude": number}, headers=HEADERS
        )
        if response.status_code != 201:
            assert response.json()["error"]["code"] == "destination_slug_taken"
        return response.status_code

    with ThreadPoolExecutor(attempts) as pool:
        statuses = sorted(pool.map(attempt, range(attempts)))
    assert statuses == [201, 409, 409, 409, 409]
    assert slugs(client) == ["blue-bay"]


def test_listing_uses_the_same_number_of_queries_for_1_and_50(client: TestClient) -> None:
    def count_queries() -> int:
        statements: list[str] = []

        def record(_c: object, _cur: object, statement: str, *_rest: object) -> None:
            statements.append(statement)

        event.listen(get_engine(), "before_cursor_execute", record)
        try:
            body = client.get("/v1/destinations", params={"limit": 50}).json()
        finally:
            event.remove(get_engine(), "before_cursor_execute", record)
        assert len(body["items"]) == body["total"]
        return len(statements)

    create(client)
    with_one = count_queries()
    for number in range(49):
        create(client, slug=f"place-{number}")
    assert count_queries() == with_one == 2


@pytest.mark.parametrize(
    "change", ["latitude = 91", "longitude = 181", "category = 'casino'", "province_id = 0"]
)
def test_the_database_also_refuses_bad_values(client: TestClient, change: str) -> None:
    create(client)
    with get_engine().connect() as connection, pytest.raises(IntegrityError):
        connection.execute(text(f"UPDATE destinations SET {change}"))  # noqa: S608


def test_seed_is_valid_and_can_run_twice(client: TestClient) -> None:
    with Session(get_engine()) as session:
        assert seed(session) == 7
        assert seed(session) == 0
    assert client.get("/v1/destinations").json()["total"] == 7
