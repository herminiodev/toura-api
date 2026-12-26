# ADR 001: PostgreSQL first, MongoDB later

**Status:** superseded by [ADR 002](002-mysql.md)

**Context.** Provinces and destinations have stable fields, relations and filters. Experiences and events may need different fields per type.

**Decision.** v0.1 uses PostgreSQL only. MongoDB is reconsidered when experiences are built.

**Rejected.** MongoDB from day one: two databases to run and test before any feature needs them.

**Consequences.** Constraints and joins are enforced by the database. If experiences move to MongoDB, references between the two must be checked in code.
