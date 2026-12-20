"""Settings read from environment variables (or a local .env file)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Required on purpose: a misconfigured deploy should fail loudly.
    database_url: str


@lru_cache
def get_settings() -> Settings:
    return Settings()