from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.errors import ErrorResponse
from app.core.params import Limit, Offset, SearchText, SlugPath
from app.provinces.models import Province
from app.provinces.repository import ProvinceRepository
from app.provinces.schemas import ProvinceList, ProvinceOut
from app.provinces.service import ProvinceService

router = APIRouter(prefix="/v1/provinces", tags=["Provinces"])


def get_service(session: Annotated[Session, Depends(get_session)]) -> ProvinceService:
    return ProvinceService(ProvinceRepository(session))


Service = Annotated[ProvinceService, Depends(get_service)]


@router.get("", summary="List and search provinces", responses={422: {"model": ErrorResponse}})
def list_provinces(
    service: Service,
    q: SearchText = None,
    limit: Limit = 25,
    offset: Offset = 0,
) -> ProvinceList:
    return service.search(q, limit, offset)


@router.get(
    "/{slug}",
    summary="Get one province",
    response_model=ProvinceOut,
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def get_province(slug: SlugPath, service: Service) -> Province:
    return service.get(slug)
