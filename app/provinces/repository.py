from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.search import contains
from app.provinces.models import Province


class ProvinceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def search(self, text: str | None, limit: int, offset: int) -> tuple[Sequence[Province], int]:
        query = select(Province)
        if text:
            query = query.where(contains(Province.name, text))
        total = self._session.scalar(select(func.count()).select_from(query.subquery())) or 0
        rows = self._session.scalars(query.order_by(Province.slug).limit(limit).offset(offset))
        return rows.all(), total

    def get_by_slug(self, slug: str) -> Province | None:
        return self._session.scalar(select(Province).where(Province.slug == slug))
