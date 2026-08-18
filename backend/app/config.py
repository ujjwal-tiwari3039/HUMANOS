"""
Configuration settings for HUMANOS simulation backend.
Supports environment variable overrides for hosting and experimentation.
"""

import os
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "HUMANOS API"
    host: str = os.getenv("HUMANOS_HOST", "127.0.0.1")
    port: int = int(os.getenv("HUMANOS_PORT", "8000"))
    default_seed: int = int(os.getenv("HUMANOS_SEED", "42"))
    default_population: int = int(os.getenv("HUMANOS_POPULATION", "20"))
    cors_origins: list[str] = ["*"]
    db_path: str = os.getenv("HUMANOS_DB_PATH", ":memory:")


settings = Settings()
