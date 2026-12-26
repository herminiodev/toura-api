import logging
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.errors import register_error_handlers
from app.core.middleware import register_middleware
from app.destinations.router import router as destinations_router
from app.provinces.router import router as provinces_router

logging.basicConfig(level=logging.INFO)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Toura API",
        version="0.1.0",
        description="Provinces and destinations in Angola, in English and Portuguese.",
    )
    register_middleware(app)
    register_error_handlers(app)
    app.include_router(provinces_router)
    app.include_router(destinations_router)

    @app.get("/health/live", tags=["Health"], summary="Is the process running?")
    def live() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/health/ready", tags=["Health"], summary="Can it reach the database?")
    def ready(session: Annotated[Session, Depends(get_session)]) -> dict[str, str]:
        session.execute(text("SELECT 1"))
        return {"status": "ok"}

    return app


app = create_app()
