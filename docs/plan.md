# Plan

Each version is published before the next one starts.

| Version | Contents | Done when |
| --- | --- | --- |
| v0.1 | PostgreSQL, provinces, destinations: list, filters, one, and creation with an API key | CI passes, the README is enough to run it, `/docs` is online |
| v0.2 | Editing and publishing destinations, places near a point, events | The web reads destinations and events from the API |
| v0.3 | Accounts, favourites and reviews with moderation | Nobody can read or change another person's data, with a test |

The assistant is separate work, done in parts: sourced passages (done), [test questions](../tests/assistant_questions.json) (in review), search, answers with citations, the web, and an agent. It only uses `destination_passages`, where every text has a source.

Task for v0.1: [destinations](tasks/01-destinations.md).

Out of scope for now: bookings, payments, microservices, MongoDB, cache and background workers. Each one needs a problem that already exists.
