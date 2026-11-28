"""Application configuration module using Pydantic BaseSettings."""

import os
from pathlib import Path
from typing import List, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base backend directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # Application Metadata
    PROJECT_NAME: str = "GSSSB Multilingual AI Recruitment Voice Bot"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True

    # Server Configuration
    HOST: str = "127.0.0.1"
    PORT: int = 8001
    ALLOWED_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8001",
        "http://127.0.0.1:8001",
    ]

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                import json
                try:
                    return json.loads(v)
                except Exception:
                    pass
            return [i.strip() for i in v.split(",") if i.strip()]
        return v

    # Security & Authentication
    SECRET_KEY: str = "gsssb_recruitment_voicebot_super_secret_jwt_key_change_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8  # 8 hours

    # Default Admin Credentials
    DEFAULT_ADMIN_USERNAME: str = "admin"
    DEFAULT_ADMIN_PASSWORD: str = "AdminPassword@GSSSB2026"
    DEFAULT_ADMIN_EMAIL: str = "admin@gsssb.gujarat.gov.in"

    # Database Configuration (SQLite default with easy migration to PostgreSQL)
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'gsssb_voicebot.db'}"

    # Directory Paths
    DATA_DIR: Path = BASE_DIR / "data"
    VECTOR_STORE_DIR: Path = BASE_DIR / "vector_store"
    UPLOAD_DIR: Path = BASE_DIR / "data" / "uploads"

    # AI / Model Configurations (Modular interfaces)
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    STT_MODEL_SIZE: str = "base"
    DEFAULT_LANGUAGE: str = "gu"
    GEMINI_API_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

# Ensure necessary data directories exist
for directory in [
    settings.DATA_DIR,
    settings.DATA_DIR / "advertisements",
    settings.DATA_DIR / "faq",
    settings.DATA_DIR / "rules",
    settings.DATA_DIR / "syllabus",
    settings.DATA_DIR / "examination",
    settings.DATA_DIR / "results",
    settings.UPLOAD_DIR,
    settings.VECTOR_STORE_DIR,
]:
    directory.mkdir(parents=True, exist_ok=True)
