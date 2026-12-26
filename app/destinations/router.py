from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.errors import ErrorResponse
from app.core.i18n import Language
from app.core.params import Limit, Offset, SearchText, SlugFilter, SlugPath
from app.core.security import require_admin_key
from app.destinations.models import Category
from app.destinations.repository import DestinationRepository
from app.destinations.schemas import DestinationIn, DestinationList, DestinationOut
from app.destinations.service import DestinationService
from app.provinces.repository import ProvinceRepository
from app.provinces.service import ProvinceService

router = APIRouter(prefix="/v1/destinations", tags=["Destinations"])


def get_service(session: Annotated[Session, Depends(get_session)]) -> DestinationService:
    return DestinationService(
        session, DestinationRepository(session), ProvinceService(ProvinceRepository(session))
    )


Service = Annotated[DestinationService, Depends(get_service)]


@router.get(
    "", summary="List, search and filter destinations", responses={422: {"model": ErrorResponse}}
)
def list_destinations(
    service: Service,
    language: Language,
    q: SearchText = None,
    province: SlugFilter = None,
    category: Category | None = None,
    limit: Limit = 20,
    offset: Offset = 0,
) -> DestinationList:
    return service.search(language, q, province, category, limit, offset)


@router.get(
    "/{slug}",
    summary="Get one destination",
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def get_destination(slug: SlugPath, service: Service, language: Language) -> DestinationOut:
    return service.get(slug, language)


@router.post(
    "",
    status_code=201,
    summary="Create a destination",
    dependencies=[Depends(require_admin_key)],
    responses={code: {"model": ErrorResponse} for code in (401, 409, 422)},
)
def create_destination(
    data: DestinationIn, service: Service, language: Language, response: Response
) -> DestinationOut:
    created = service.create(data, language)
    response.headers["Location"] = f"/v1/destinations/{created.slug}"
    return created
