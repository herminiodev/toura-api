# Toura API

Tourism API for Angola: 21 provinces and the first destinations, in English and Portuguese, each with its source.
[Versão em português](README.pt.md)

Toura is an independent proposal. It is not an official platform and has no link to any government body.

## Run it

```bash
docker compose up --build
```

Open http://localhost:8000/docs. If port 8000 is taken, use `API_PORT=8010 docker compose up --build`.

## Example

```bash
curl -H "Accept-Language: pt" "http://localhost:8000/v1/destinations?province=malanje&category=nature&limit=1"
```

```json
{
  "items": [
    {
      "slug": "cangandala-national-park",
      "name": "Parque Nacional da Cangandala",
      "summary": "O parque nacional mais pequeno de Angola, a cerca de 50 km da cidade de Malanje, criado para proteger a palanca-negra-gigante.",
      "category": "nature",
      "province": { "slug": "malanje", "name": "Malanje" },
      "latitude": -9.8,
      "longitude": 16.75,
      "source_url": "https://pt.wikipedia.org/wiki/Parque_Nacional_da_Cangandala"
    }
  ],
  "total": 2
}
```

Every error has the same shape. Clients rely on `code`; `message` follows `Accept-Language` (`en` by default, or `pt`).

```json
{"error": {"code": "destination_not_found", "message": "Destination not found.", "request_id": "...", "fields": []}}
```

## Endpoints

| Endpoint | Purpose | Access |
| --- | --- | --- |
| `GET /v1/provinces` | List and search, with `q`, `limit` and `offset` | Public |
| `GET /v1/provinces/{slug}` | One province | Public |
| `GET /v1/destinations` | List, with `province`, `category`, `q`, `limit` and `offset` | Public |
| `GET /v1/destinations/{slug}` | One destination | Public |
| `POST /v1/destinations` | Create a destination in both languages | `X-API-Key` |
| `GET /health/live`, `GET /health/ready` | Health checks | Public |

To create destinations, choose a key and give the API only its SHA-256. Without it, nobody can write.

```bash
ADMIN_API_KEY_SHA256=$(printf %s "your-key" | sha256sum | cut -d' ' -f1) docker compose up --build
```

## Tests

One command runs the same checks as the CI: format, lint, types, tests on a real PostgreSQL, and migrations.

```bash
docker compose run --rm --build test
```

The tests rebuild the schema, so they only accept a database whose name ends in `_test`.

## Three decisions

- **The database enforces the rules.** Five simultaneous requests with the same slug create one destination: the unique constraint decides, and the others get `409`. [The test](tests/test_destinations.py) runs them at the same time.
- **A list always costs two queries**, for 1 or 50 destinations. Relationships use `lazy="raise"`, so a forgotten join fails in the tests.
- **PostgreSQL instead of MySQL**, and what was rejected: [ADR 003](docs/adr/003-postgresql.md).

Structure: route → service → repository, in one module per subject.

Stack: Python 3.13, FastAPI, Pydantic, SQLAlchemy 2, Alembic, PostgreSQL 18, pytest, Ruff, mypy, Docker, GitHub Actions.

## Limits and next steps

Destinations can be created but not edited yet, and there is one key instead of user accounts. Next: editing, places near a point, and events. See the [plan](docs/plan.md).

[MIT](LICENSE)
