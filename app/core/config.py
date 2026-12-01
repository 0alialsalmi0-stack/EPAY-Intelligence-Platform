
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = (
        "EPAY - Yemen Environmental Intelligence Platform"
    )
    PROJECT_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "sqlite:///./data/epay.db"

    # Satellite asset storage
    ASSET_STORAGE_ROOT: str = "data/assets"

    # Maximum permitted download size: 500 MB
    ASSET_DOWNLOAD_MAX_BYTES: int = Field(
        default=524288000,
        gt=0,
    )

    # Download timeout in seconds
    ASSET_DOWNLOAD_TIMEOUT_SECONDS: float = Field(
        default=120.0,
        gt=0,
    )

    # Maximum number of HTTP redirects
    ASSET_DOWNLOAD_MAX_REDIRECTS: int = Field(
        default=5,
        ge=0,
        le=10,
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
