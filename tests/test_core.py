import pytest
from fastapi.testclient import TestClient

from app.core.i18n import MESSAGES, pick_language
from app.main import create_app


def test_every_language_has_the_same_messages() -> None:
    keys = MESSAGES["en"].keys()
    assert all(messages.keys() == keys for messages in MESSAGES.values())


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        (None, "en"),
        ("", "en"),
        ("fr", "en"),
        ("pt", "pt"),
        ("en;q=0.2, pt-AO;q=0.8", "pt"),
        ("pt;q=0", "en"),
        ("pt;q=abc", "en"),
    ],
)
def test_picks_the_language(header: str | None, expected: str) -> None:
    assert pick_language(header) == expected


def test_health(client: TestClient) -> None:
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200


def test_keeps_a_safe_request_id_and_replaces_an_unsafe_one(client: TestClient) -> None:
    safe = client.get("/health/live", headers={"X-Request-ID": "abc-12345"})
    unsafe = client.get("/health/live", headers={"X-Request-ID": "bad id with spaces"})
    assert safe.headers["X-Request-ID"] == "abc-12345"
    assert unsafe.headers["X-Request-ID"] != "bad id with spaces"


def test_unknown_route_uses_the_same_error_format() -> None:
    # A plain client: the shared one refuses routes that are not in the contract.
    response = TestClient(create_app()).get("/nothing-here")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_unexpected_failure_hides_the_details() -> None:
    app = create_app()

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("secret detail")

    response = TestClient(app, raise_server_exceptions=False).get("/boom")
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert response.json()["error"]["request_id"] == response.headers["X-Request-ID"]
    assert "secret detail" not in response.text
