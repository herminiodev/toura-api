FROM python:3.13-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv
ENV PATH="/srv/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Same checks as the CI: docker compose run --rm --build test
FROM base AS test
RUN uv sync --frozen
COPY . .
CMD ["sh", "-c", "ruff format --check . && ruff check . && mypy && pytest && alembic check"]

FROM base AS api
COPY . .
RUN useradd --system toura
USER toura
EXPOSE 8000
# Hosting services choose the port through PORT.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
