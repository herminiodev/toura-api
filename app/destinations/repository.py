from collections.abc import Sequence

from sqlalchemy import Select, delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, contains_eager

from app.core.search import contains
from app.destinations.models import (
    Category,
    Destination,
    DestinationPassage,
    DestinationTranslation,
)
from app.provinces.models import Province


class DestinationRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def search(
        self,
        language: str,
        text: str | None,
        province: str | None,
        category: Category | None,
        limit: int,
        offset: int,
    ) -> tuple[Sequence[Destination], int]:
        conditions = []
        if province:
            conditions.append(Destination.province.has(Province.slug == province))
        if category:
            conditions.append(Destination.category == category)
        if text:
            # Any language: a visitor reading in English may still type the Portuguese name.
            conditions.append(
                Destination.translations.any(contains(DestinationTranslation.name, text))
            )
        total = self._session.scalar(
            select(func.count()).select_from(Destination).where(*conditions)
        )
        rows = self._session.scalars(
            self._in_language(language)
            .where(*conditions)
            .order_by(Destination.slug)
            .limit(limit)
            .offset(offset)
        )
        return rows.unique().all(), total or 0

    def get_by_slug(self, slug: str, language: str) -> Destination | None:
        query = self._in_language(language).where(Destination.slug == slug)
        return self._session.scalars(query).unique().one_or_none()

    def add(self, destination: Destination) -> None:
        self._session.add(destination)
        self._session.flush()

    def replace_passages(self, slug: str, passages: Sequence[dict[str, str]]) -> None:
        """Leave the destination with exactly these passages, changing only what is different."""
        destination_id = self._session.scalars(
            select(Destination.id).where(Destination.slug == slug)
        ).one()
        self._session.execute(
            delete(DestinationPassage).where(
                DestinationPassage.destination_id == destination_id,
                DestinationPassage.topic.not_in({item["topic"] for item in passages}),
            )
        )
        new = insert(DestinationPassage).values(
            [{"destination_id": destination_id, **item} for item in passages]
        )
        self._session.execute(
            new.on_conflict_do_update(
                index_elements=["destination_id", "topic", "language"],
                set_={"text": new.excluded.text, "source_url": new.excluded.source_url},
            )
        )

    @staticmethod
    def _in_language(language: str) -> Select[Destination]:
        """One row per destination, with its province and only the requested translation."""
        return (
            select(Destination)
            .join(Destination.province)
            .join(Destination.translations)
            .where(DestinationTranslation.language == language)
            .options(
                contains_eager(Destination.province),
                contains_eager(Destination.translations),
            )
        )
