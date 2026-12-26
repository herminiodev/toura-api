# ADR 002: MySQL 8.4 as the main database

**Status:** superseded by [ADR 003](003-postgresql.md). Accepted on 22 December 2026, replacing ADR 001.

**Context.** MySQL is the default database for new projects because more hosting services offer it. Provinces and destinations need unique constraints, foreign keys and simple filters, which MySQL covers.

**Decision.** Use MySQL 8.4 LTS with InnoDB and `utf8mb4`. MongoDB is still reconsidered when experiences are built.

**Rejected.** PostgreSQL: it offers partial indexes, exclusion constraints and PostGIS, but no planned feature needs them yet.

**Consequences.**
- A migration that fails halfway is not undone, so each one makes a single schema change.
- Text comparison ignores accents and case by default. This helps search and also applies to unique names.
- Strict mode and UTC are set on every connection, because hosting providers change the defaults.
- MariaDB is not the same database. Run the tests on it before choosing a host that only offers MariaDB.
- Revisit this decision if maps need areas or distance indexes.
