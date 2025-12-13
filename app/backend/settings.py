import os
from functools import lru_cache

class Settings:
    """Simple settings loader from environment variables."""
    REPORTS_DATABASE_URL: str
    TRACKING_DATABASE_URL: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    def __init__(self) -> None:
        self.REPORTS_DATABASE_URL = os.getenv(
            "REPORTS_DATABASE_URL",
            "postgresql+psycopg2://postgres:postgres@localhost:5432/reportsdb",
        )
        self.TRACKING_DATABASE_URL = os.getenv(
            "TRACKING_DATABASE_URL",
            "postgresql+psycopg2://postgres:postgres@localhost:5432/trackreportsdb",
        )
        self.JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change_me")
        self.JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
        self.ACCESS_TOKEN_EXPIRE_MINUTES = int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
        )


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()
