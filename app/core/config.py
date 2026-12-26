from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    # SHA-256 of the key that may create destinations. Empty means nobody can.
    admin_api_key_sha256: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
