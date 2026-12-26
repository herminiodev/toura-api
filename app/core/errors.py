import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from app.core.i18n import pick_language, translate

logger = logging.getLogger("toura")


class FieldError(BaseModel):
    field: str
    type: str


class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str
    fields: list[FieldError] = []


class ErrorResponse(BaseModel):
    error: ErrorBody


class AppError(Exception):
    """A known failure. Clients rely on `code`; `message` is for people."""

    def __init__(self, code: str, status_code: int) -> None:
        super().__init__(code)
        self.code = code
        self.status_code = status_code


def error_response(
    request: Request, code: str, status_code: int, fields: list[FieldError] | None = None
) -> JSONResponse:
    language = pick_language(request.headers.get("accept-language"))
    body = ErrorBody(
        code=code,
        message=translate(code, language),
        request_id=request.state.request_id,
        fields=fields or [],
    )
    return JSONResponse(
        ErrorResponse(error=body).model_dump(),
        status_code=status_code,
        headers={"Content-Language": language, "Vary": "Accept-Language"},
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return error_response(request, exc.code, exc.status_code)

    @app.exception_handler(HTTPException)
    def handle_http_error(request: Request, exc: HTTPException) -> JSONResponse:
        codes = {404: "not_found", 405: "method_not_allowed"}
        return error_response(request, codes.get(exc.status_code, "http_error"), exc.status_code)

    @app.exception_handler(RequestValidationError)
    def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Never echo the received value: it may hold personal data.
        fields = [
            FieldError(field=".".join(str(part) for part in error["loc"]), type=error["type"])
            for error in exc.errors()
        ]
        return error_response(request, "validation_error", 422, fields)
