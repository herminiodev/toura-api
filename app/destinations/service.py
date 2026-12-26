from psycopg.errors import UniqueViolation
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.destinations.models import Category, Destination, DestinationTranslation
from app.destinations.repository import DestinationRepository
from app.destinations.schemas import DestinationIn, DestinationList, DestinationOut, ProvinceRef
from app.provinces.service import ProvinceService


class DestinationService:
    def __init__(
        self, session: Session, repository: DestinationRepository, provinces: ProvinceService
    ) -> None:
        self._session = session
        self._repository = repository
        self._provinces = provinces

    def search(
        self,
        language: str,
        text: str | None,
        province: str | None,
        category: Category | None,
        limit: int,
        offset: int,
    ) -> DestinationList:
        rows, total = self._repository.search(language, text, province, category, limit, offset)
        return DestinationList(items=[to_out(row, language) for row in rows], total=total)

    def get(self, slug: str, language: str) -> DestinationOut:
        destination = self._repository.get_by_slug(slug, language)
        if destination is None:
            raise AppError("destination_not_found", 404)
        return to_out(destination, language)

    def create(self, data: DestinationIn, language: str) -> DestinationOut:
        province = self._provinces.find(data.province)
        if province is None:
            raise AppError("province_not_found", 422)
        destination = Destination(
            slug=data.slug,
            province=province,
            category=data.category,
            latitude=data.latitude,
            longitude=data.longitude,
            source_url=str(data.source_url),
            translations=[
                DestinationTranslation(language=code, name=text.name, summary=text.summary)
                for code, text in (("en", data.translations.en), ("pt", data.translations.pt))
            ],
        )
        try:
            self._repository.add(destination)
        except IntegrityError as error:
            # Checking first is not enough: two requests can pass the check at the same time.
            self._session.rollback()
            if (
                isinstance(error.orig, UniqueViolation)
                and error.orig.diag.constraint_name == "uq_destinations_slug"
            ):
                raise AppError("destination_slug_taken", 409) from error
            raise
        created = to_out(destination, language)
        self._session.commit()
        return created


def to_out(destination: Destination, language: str) -> DestinationOut:
    text = next(item for item in destination.translations if item.language == language)
    return DestinationOut(
        slug=destination.slug,
        name=text.name,
        summary=text.summary,
        category=Category(destination.category),
        province=ProvinceRef(slug=destination.province.slug, name=destination.province.name),
        latitude=destination.latitude,
        longitude=destination.longitude,
        source_url=destination.source_url,
    )
