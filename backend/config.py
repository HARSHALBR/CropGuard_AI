"""
CropGuard AI — Configuration
Loads all settings from environment variables / .env file.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # --- Paths ---
    BASE_DIR: Path = Path(__file__).resolve().parent
    MODEL_PATH: str = "./models/crop_disease_v1.pth"
    MODEL_INPUT_SIZE: int = 224
    CONFIDENCE_THRESHOLD: float = 0.60

    # --- Weather API ---
    WEATHER_API_KEY: str = "demo_key_replace_me"
    WEATHER_API_BASE_URL: str = "https://api.openweathermap.org/data/2.5"
    WEATHER_FALLBACK_ENABLED: bool = True

    # --- Database ---
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/cropguard.db"

    # --- Server ---
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    CORS_ORIGINS: str = "http://localhost:5173"

    # --- Upload ---
    MAX_FILE_SIZE_MB: int = 20
    MAX_BATCH_SIZE: int = 5
    UPLOAD_DIR: str = "./data/uploads"
    OUTPUT_DIR: str = "./data/outputs"
    RESULTS_DIR: str = "./data/results"

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = "../.env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
