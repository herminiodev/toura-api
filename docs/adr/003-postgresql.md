# ADR 003: PostgreSQL 18 as the main database

**Status:** accepted, 26 December 2026. Replaces [ADR 002](002-mysql.md).

**Context.** The API was planned on MySQL because shared hosting offers it. FastAPI runs on a server with Docker instead, where both databases take the same effort. The next versions need accent-free search, "near me" queries and events that must not overlap at the same place.

**Decision.** Use PostgreSQL 18 with psycopg 3, in sync mode. Search uses the `unaccent` extension. PostGIS and MongoDB are not added now.

**Rejected.**
- MySQL 8.4: search and simple filters work, but it has no exclusion constraints, and a failed migration is left half applied.
- PostGIS from the start: a larger image and one more thing to learn before any endpoint needs distances. It is reconsidered with `nearby`, in v0.2.
- Async: the work is almost all database reads and rules, so it would add complexity without a measured gain.

**Consequences.**
- A migration that fails is undone completely.
- Text comparison is exact by default, so search must go through `app/core/search.py`.
- `unaccent` in a filter reads the whole table. That is fine for hundreds of places; measure before adding an index.
- Slugs use collation `C`, so the order is the same on every server.
