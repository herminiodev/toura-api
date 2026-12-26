"""Load the first destinations: python -m app.seed

Safe to run again: a destination that already exists is left as it is.
"""

import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.database import get_engine
from app.core.errors import AppError
from app.destinations.repository import DestinationRepository
from app.destinations.schemas import DestinationIn
from app.destinations.service import DestinationService
from app.provinces.repository import ProvinceRepository
from app.provinces.service import ProvinceService

SOURCE = Path(__file__).parent / "destinations" / "seed.json"


def seed(session: Session) -> int:
    service = DestinationService(
        session, DestinationRepository(session), ProvinceService(ProvinceRepository(session))
    )
    created = 0
    for item in json.loads(SOURCE.read_text(encoding="utf-8")):
        try:
            service.create(DestinationIn.model_validate(item), "en")
            created += 1
        except AppError as error:
            if error.code != "destination_slug_taken":
                raise
    return created


if __name__ == "__main__":
    with Session(get_engine()) as session:
        print(f"{seed(session)} destinations created")
