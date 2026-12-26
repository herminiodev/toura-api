import hashlib
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from qa_toolkit import Contract, Template, record_queries, run_together
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_engine
from app.destinations.models import DestinationPassage
from app.main import create_app
from app.seed import DATA, DESTINATIONS, PASSAGES, seed

KEY = "test-key"
HEADERS = {"X-API-Key": KEY}
VALID = Template(
    {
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
)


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
        Contract(app.openapi()).watch(test_client)
        yield test_client


def create(client: TestClient, **changes: Any) -> None:
    response = client.post("/v1/destinations", json=VALID(**changes), headers=HEADERS)
    assert response.status_code == 201, response.text


def slugs(client: TestClient, **params: str | int) -> list[str]:
    body = client.get("/v1/destinations", params=params).json()
    return [item["slug"] for item in body["items"]]


def test_creates_and_returns_a_destination(client: TestClient) -> None:
    response = client.post("/v1/destinations", json=VALID(), headers=HEADERS)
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
    response = TestClient(app).post("/v1/destinations", json=VALID(), headers=HEADERS)
    assert response.status_code == 401


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("latitude", 90.1),
        ("latitude", "NaN"),
        ("longitude", -180.1),
        ("category", "casino"),
        ("slug", "Blue Bay"),
        ("source_url", "javascript:alert(1)"),
        ("extra", "x"),
        ("translations__pt", None),
        ("translations__fr", {"name": "Baie", "summary": "Une baie."}),
        ("translations__en__name", "   "),
        ("translations__en__name", "a\x00b"),
        ("translations__en__summary", "x" * 501),
    ],
)
def test_rejects_invalid_data(client: TestClient, field: str, value: object) -> None:
    response = client.post("/v1/destinations", json=VALID(**{field: value}), headers=HEADERS)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert response.json()["error"]["fields"][0]["field"] == f"body.{field.replace('__', '.')}"


def test_requires_both_languages(client: TestClient) -> None:
    data = VALID.without("translations__pt")
    response = client.post("/v1/destinations", json=data, headers=HEADERS)
    assert response.status_code == 422


def test_unknown_province_is_refused(client: TestClient) -> None:
    response = client.post("/v1/destinations", json=VALID(province="atlantis"), headers=HEADERS)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "province_not_found"


@pytest.mark.parametrize("path", ["/v1/destinations", "/v1/provinces"])
def test_a_nul_character_is_a_client_error(client: TestClient, path: str) -> None:
    assert client.get(path, params={"q": "\x00"}).status_code == 422
    assert client.get(f"{path}/%00").status_code == 422


def test_simultaneous_requests_create_only_one(client: TestClient) -> None:
    def attempt(latitude: int) -> tuple[int, str | None]:
        response = client.post("/v1/destinations", json=VALID(latitude=latitude), headers=HEADERS)
        return response.status_code, response.json().get("error", {}).get("code")

    # Five, because the connection pool holds five connections.
    outcomes = run_together(attempt, range(5))
    created, *refused = sorted(outcome.unwrap() for outcome in outcomes)
    assert created == (201, None)
    assert refused == [(409, "destination_slug_taken")] * 4
    assert slugs(client) == ["blue-bay"]


def test_listing_uses_the_same_number_of_queries_for_1_and_50(client: TestClient) -> None:
    create(client)
    with record_queries(get_engine()) as with_one:
        assert len(slugs(client, limit=50)) == 1
    for number in range(49):
        create(client, slug=f"place-{number}")
    with record_queries(get_engine()) as with_fifty:
        assert len(slugs(client, limit=50)) == 50
    assert len(with_one) == len(with_fifty) == 2, str(with_fifty)


@pytest.mark.parametrize(
    "change", ["latitude = 91", "longitude = 181", "category = 'casino'", "province_id = 0"]
)
def test_the_database_also_refuses_bad_values(client: TestClient, change: str) -> None:
    create(client)
    with get_engine().connect() as connection, pytest.raises(IntegrityError):
        connection.execute(text(f"UPDATE destinations SET {change}"))  # noqa: S608


def test_seed_is_valid_and_can_run_twice(client: TestClient) -> None:
    with Session(get_engine()) as session:
        assert seed(session) == 21
        assert seed(session) == 0
    assert client.get("/v1/destinations").json()["total"] == 21


def test_every_destination_has_passages_and_no_other() -> None:
    destinations = DESTINATIONS.validate_json((DATA / "seed.json").read_bytes())
    passages = PASSAGES.validate_json((DATA / "passages.json").read_bytes())
    assert passages.keys() == {item.slug for item in destinations}
    assert all(len(topics) >= 2 for topics in passages.values())


def test_seed_makes_the_passages_follow_the_file() -> None:
    query = select(DestinationPassage).order_by(
        DestinationPassage.destination_id, DestinationPassage.topic, DestinationPassage.language
    )
    with Session(get_engine()) as session:
        seed(session)
        first = [(row.topic, row.language, row.text) for row in session.scalars(query)]
        assert len(first) == 2 * 58  # the same passages in both languages
        session.execute(
            text("UPDATE destination_passages SET text = 'wrong' WHERE language = 'pt'")
        )
        session.execute(
            text(
                "INSERT INTO destination_passages SELECT destination_id, 'climate', 'en', 'old',"
                " 'https://example.com' FROM destination_passages"
                " JOIN destinations ON id = destination_id"
                " WHERE slug = 'kalandula-falls' LIMIT 1"
            )
        )
        session.commit()
        session.expire_all()
        seed(session)
        assert [(row.topic, row.language, row.text) for row in session.scalars(query)] == first


@pytest.mark.parametrize(
    "change",
    [
        "source_url = NULL",
        "source_url = ''",
        "source_url = 'a friend'",
        "text = ' '",
        "topic = 'prices'",
        "language = 'fr'",
    ],
)
def test_the_database_refuses_a_passage_without_a_source_or_a_text(change: str) -> None:
    with Session(get_engine()) as session:
        seed(session)
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    f"UPDATE destination_passages SET {change}"  # noqa: S608
                    " WHERE topic = 'access' AND language = 'en'"
                )
            )
