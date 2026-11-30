from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DEV_JWT_SECRET = "dev-only-insecure-secret-change-me-please-32"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Nexus Analytics"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://nexus:nexus@localhost:5432/nexus"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret: str = DEFAULT_DEV_JWT_SECRET
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "nexus-analytics"
    jwt_audience: str = "nexus-analytics-api"
    access_token_minutes: int = Field(default=60, ge=1, le=10080)

    cors_origins: str = "http://localhost:3000"

    s3_endpoint_url: str = "http://localhost:9000"
    s3_bucket: str = "nexus-local"
    s3_access_key: str = "nexus-minio"
    s3_secret_key: str = "nexus-minio-secret"

    max_upload_size_mb: int = Field(default=50, ge=1, le=1024)

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("JWT_SECRET must be at least 32 characters long.")
        return value

    @model_validator(mode="after")
    def validate_production_safety(self) -> "Settings":
        if self.environment == "production":
            if self.jwt_secret == DEFAULT_DEV_JWT_SECRET:
                raise ValueError("JWT_SECRET must be replaced before running in production.")
            if self.debug:
                raise ValueError("DEBUG must be disabled in production.")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
