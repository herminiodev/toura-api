import pytest
from fastapi.testclient import TestClient


def test_lists_the_21_provinces_in_order(client: TestClient) -> None:
    body = client.get("/v1/provinces").json()
    slugs = [item["slug"] for item in body["items"]]
    assert body["total"] == 21
    assert len(slugs) == 21
    assert slugs == sorted(slugs)


def test_pages_do_not_overlap(client: TestClient) -> None:
    first = client.get("/v1/provinces", params={"limit": 10}).json()
    second = client.get("/v1/provinces", params={"limit": 10, "offset": 10}).json()
    first_slugs = {item["slug"] for item in first["items"]}
    second_slugs = {item["slug"] for item in second["items"]}
    assert first["total"] == second["total"] == 21
    assert first_slugs.isdisjoint(second_slugs)


def test_search_ignores_case(client: TestClient) -> None:
    body = client.get("/v1/provinces", params={"q": "LUNDA"}).json()
    assert [item["slug"] for item in body["items"]] == ["lunda-norte", "lunda-sul"]


@pytest.mark.parametrize("text", ["huila", "Huíla", "HUÍLA"])
def test_search_ignores_accents(client: TestClient, text: str) -> None:
    body = client.get("/v1/provinces", params={"q": text}).json()
    assert [item["slug"] for item in body["items"]] == ["huila"]


@pytest.mark.parametrize("wildcard", ["%", "_"])
def test_search_treats_wildcards_as_text(client: TestClient, wildcard: str) -> None:
    assert client.get("/v1/provinces", params={"q": wildcard}).json()["total"] == 0


def test_gets_one_province(client: TestClient) -> None:
    response = client.get("/v1/provinces/huila")
    assert response.status_code == 200
    assert response.json() == {"slug": "huila", "name": "Huíla", "capital": "Lubango"}


@pytest.mark.parametrize(
    ("language", "message"),
    [("en", "Province not found."), ("pt-AO,pt;q=0.9,en;q=0.5", "Província não encontrada.")],
)
def test_unknown_province_is_explained_in_the_right_language(
    client: TestClient, language: str, message: str
) -> None:
    response = client.get("/v1/provinces/atlantis", headers={"Accept-Language": language})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "province_not_found"
    assert response.json()["error"]["message"] == message


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 51}, {"offset": -1}, {"q": "x" * 61}])
def test_rejects_invalid_parameters(client: TestClient, params: dict[str, str | int]) -> None:
    response = client.get("/v1/provinces", params=params)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert response.json()["error"]["fields"][0]["field"] == f"query.{next(iter(params))}"
