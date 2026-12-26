"""Load the first destinations: python -m app.seed

Safe to run again: a destination that already exists is left as it is. Its passages always follow
passages.json, so a correction in that file reaches the database.
"""

from pathlib import Path

from pydantic import TypeAdapter
from sqlalchemy.orm import Session

from app.core.database import get_engine
from app.core.errors import AppError
from app.destinations.models import Topic
from app.destinations.repository import DestinationRepository
from app.destinations.schemas import DestinationIn, PassageIn
from app.destinations.service import DestinationService
from app.provinces.repository import ProvinceRepository
from app.provinces.service import ProvinceService

DATA = Path(__file__).parent / "destinations"
DESTINATIONS = TypeAdapter(list[DestinationIn])
PASSAGES = TypeAdapter(dict[str, dict[Topic, PassageIn]])


def seed(session: Session) -> int:
    service = DestinationService(
        session, DestinationRepository(session), ProvinceService(ProvinceRepository(session))
    )
    created = 0
    for item in DESTINATIONS.validate_json((DATA / "seed.json").read_bytes()):
        try:
            service.create(item, "en")
            created += 1
        except AppError as error:
            if error.code != "destination_slug_taken":
                raise
    for slug, passages in PASSAGES.validate_json((DATA / "passages.json").read_bytes()).items():
        service.replace_passages(slug, passages)
    return created


if __name__ == "__main__":
    with Session(get_engine()) as session:
        print(f"{seed(session)} destinations created")
