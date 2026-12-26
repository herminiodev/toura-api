"""Query and path parameters shared by every list and detail endpoint."""

from typing import Annotated

from fastapi import Path, Query

# PostgreSQL cannot store a NUL character, so it is refused before it reaches the database.
NO_NUL = r"^[^\x00]*$"
SLUG = r"^[a-z0-9]+(-[a-z0-9]+)*$"

SearchText = Annotated[
    str | None, Query(max_length=60, pattern=NO_NUL, description="Part of the name")
]
SlugFilter = Annotated[str | None, Query(max_length=80, pattern=SLUG)]
SlugPath = Annotated[str, Path(max_length=80, pattern=SLUG)]
Limit = Annotated[int, Query(ge=1, le=50)]
Offset = Annotated[int, Query(ge=0, le=10_000)]
