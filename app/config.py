"""Application settings loaded from environment variables."""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str
    SECRET_KEY: str
    ALGORITHM: str

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    )


settings = Settings()


def get_db_url() -> str:
    """Build async PostgreSQL connection URL from settings.

    Returns:
        str: SQLAlchemy async database URL.
    """
    return (
        f"postgresql+asyncpg://{settings.DB_USER}:{settings.DB_PASSWORD}@"
        f"{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
    )


def get_auth_data() -> dict[str, str]:
    """Return JWT signing configuration.

    Returns:
        dict[str, str]: Secret key and algorithm for token encoding.
    """
    return {"secret_key": settings.SECRET_KEY, "algorithm": settings.ALGORITHM}
