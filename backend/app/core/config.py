from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
    raindrop_api_key: str = ""
    fastino_api_key: str = ""
    linkup_api_key: str = ""
    freepik_api_key: str = ""

    # Backend
    backend_port: int = 8000
    backend_host: str = "localhost"

    # Database
    database_url: str = "postgresql://localhost/strategyevolve"

    # JWT Authentication
    secret_key: str = "your-secret-key-change-in-production-use-openssl-rand-hex-32"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080  # 7 days

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
