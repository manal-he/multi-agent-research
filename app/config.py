"""Configuration du projet avec Pydantic Settings."""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import json


class Settings(BaseSettings):
    """Settings chargés depuis .env ou variables d'environnement."""

    # LLM Provider
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.0-flash", alias="GEMINI_MODEL")

    # Search APIs
    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")

    # Agent Config
    max_iterations: int = Field(default=10, alias="MAX_ITERATIONS")
    max_sources: int = Field(default=15, alias="MAX_SOURCES")
    research_timeout: int = Field(default=120, alias="RESEARCH_TIMEOUT")
    max_concurrent_requests: int = Field(default=5, alias="MAX_CONCURRENT_REQUESTS")

    # API
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    cors_origins: List[str] = Field(
        default=["http://localhost:8501"], alias="CORS_ORIGINS"
    )

    # Storage
    reports_dir: str = Field(default="data/reports", alias="REPORTS_DIR")
    environment: str = Field(default="development", alias="ENVIRONMENT")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "populate_by_name": True,
    }


settings = Settings()
