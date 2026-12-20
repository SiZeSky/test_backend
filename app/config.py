from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "Clinic API"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Database (async PostgreSQL by default, SQLite works for local smoke tests)
    DATABASE_URL: str = "postgresql+asyncpg://clinic:clinic@localhost:5432/clinic"

    # JWT
    JWT_SECRET_KEY: str = "change-me-in-production-please-use-a-long-random-secret"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # CORS
    CORS_ORIGINS: list[str] = ["*"]

    # S3 / MinIO
    S3_ENDPOINT_URL: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET: str = "clinic-documents"
    S3_REGION: str = "us-east-1"
    S3_PRESIGNED_URL_EXPIRE_SECONDS: int = 3600

    # External medication API (RxNav / NIH)
    MEDICATION_API_BASE_URL: str = "https://rxnav.nlm.nih.gov"
    MEDICATION_API_TIMEOUT_SECONDS: float = 10.0


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
