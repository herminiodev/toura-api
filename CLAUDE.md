# Toura API

FastAPI backend for Toura, a tourism platform for Angola. It will replace the current Laravel API.
Plan: `docs/plan.md`.

## How to work

- Claude writes the code and its tests; Herminio reviews. Keep each change small enough to review.
- Explain the hardest decision of each change, with the alternative that was rejected.

## Rules

- Route → service → repository. Routes hold no business logic.
- English is the main language and the fallback; Portuguese is second. No user-facing text outside `app/core/i18n.py` or translation tables.
- Every error uses `AppError` or the shared handlers. Clients depend on `code`.
- Never log or echo request bodies or received values.
- Uniqueness and references are enforced by database constraints, not only in code.
- Text search goes through `app/core/search.py`, which ignores accents and escapes wildcards.
- Do not edit an applied migration; create another.
- Do not invent facts about places. Published content needs a source.
- Never claim to be an official or government platform.
- Tests run on real PostgreSQL 18. Never weaken a test to make it pass.

## Commands

    docker compose run --rm --build test
    uv run ruff format . && uv run ruff check . && uv run mypy && uv run pytest
    uv run alembic revision --autogenerate -m "message"
    uv run uvicorn app.main:app --reload

## Ask first

Before adding a dependency, a second database, changing a published response, or deploying.
