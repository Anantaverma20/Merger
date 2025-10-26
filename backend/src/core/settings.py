from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.test" if os.getenv("ENVIRONMENT") == "test" else ".env",
        extra="ignore"  # Ignore extra env variables we don't need
    )

    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    FAIL_FAST: bool = False
    SECRET_KEY: str

    # Authentication (Optional - currently not used)
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""

    # AI APIs (Required for report generation)
    QLOO_API_KEY: str
    GEMINI_API_KEY: str
    GEMINI_MODEL_NAME: str = "gemini-2.5-pro"
    TAVILY_API_KEY: str
    SCRAPER_API_KEY: str = ""
    LANDINGAI_API_KEY: str = ""  # Optional: For financial document field extraction

    # CORS Configuration
    CORS_ORIGINS: str = '["http://localhost:3000/"]'

    # Database
    POSTGRES_DATABASE_URL: str
    POSTGRES_SCHEMA: str = "public"
    POSTGRES_POOL_SIZE: int = 10
    POSTGRES_MAX_OVERFLOW: int = 5
    POSTGRES_POOL_TIMEOUT: int = 30
    POSTGRES_POOL_RECYCLE: int = 1800
    POSTGRES_USE_SSL: bool = False

@lru_cache
def get_settings():
    return Settings()
