from app.core.errors import AppError
from app.provinces.models import Province
from app.provinces.repository import ProvinceRepository
from app.provinces.schemas import ProvinceList, ProvinceOut


class ProvinceService:
    def __init__(self, repository: ProvinceRepository) -> None:
        self._repository = repository

    def search(self, text: str | None, limit: int, offset: int) -> ProvinceList:
        rows, total = self._repository.search(text, limit, offset)
        return ProvinceList(items=[ProvinceOut.model_validate(row) for row in rows], total=total)

    def find(self, slug: str) -> Province | None:
        """For other modules, which decide what a missing province means to them."""
        return self._repository.get_by_slug(slug)

    def get(self, slug: str) -> Province:
        province = self.find(slug)
        if province is None:
            raise AppError("province_not_found", 404)
        return province
