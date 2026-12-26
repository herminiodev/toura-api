import hashlib
import hmac
from typing import Annotated

from fastapi import Depends, Security
from fastapi.security import APIKeyHeader

from app.core.config import Settings, get_settings
from app.core.errors import AppError

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_admin_key(
    settings: Annotated[Settings, Depends(get_settings)],
    key: Annotated[str | None, Security(api_key_header)] = None,
) -> None:
    """Only the SHA-256 of the key is stored. Without one configured, nobody can write."""
    expected = settings.admin_api_key_sha256
    received = hashlib.sha256((key or "").encode()).hexdigest()
    if not key or not expected or not hmac.compare_digest(received, expected.lower()):
        raise AppError("invalid_api_key", 401)
