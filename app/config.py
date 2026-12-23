import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """Application settings using Pydantic for validation"""
    APP_NAME: str = "MedInsight AI"
    APP_VERSION: str = "2.0.0"
    
    # API Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY") or os.getenv("Gemini_API_KEY") or ""
    GEMINI_MODEL: str = (os.getenv("GEMINI_MODEL") or "").strip() or "gemini-3.5-flash-lite"
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    
    # App Settings
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "https://medinsightai-delta.vercel.app").strip().rstrip("/")
    CORS_ALLOW_ORIGINS: list[str] = [
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "CORS_ALLOW_ORIGINS",
            "https://medinsightai-delta.vercel.app,http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
        ).split(",")
        if origin.strip()
    ]
    
    # File Constraints
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".pdf"}
    ALLOWED_MIME_TYPES: set = {
        "image/jpeg",
        "image/png",
        "application/pdf",
    }
    MAX_TTS_TEXT_LENGTH: int = 3000

    class Config:
        case_sensitive = True

settings = Settings()
if not settings.GEMINI_MODEL.strip():
    settings.GEMINI_MODEL = "gemini-3.5-flash-lite"
if settings.FRONTEND_URL and "*" not in settings.CORS_ALLOW_ORIGINS:
    if settings.FRONTEND_URL not in settings.CORS_ALLOW_ORIGINS:
        settings.CORS_ALLOW_ORIGINS.append(settings.FRONTEND_URL)

# Diagnostic logging for deployment
import logging
diagnostic_logger = logging.getLogger("app.config")
if settings.GEMINI_API_KEY:
    diagnostic_logger.info("✅ GEMINI_API_KEY loaded successfully")
else:
    diagnostic_logger.error("❌ GEMINI_API_KEY NOT FOUND in environment variables!")
diagnostic_logger.info(f"Using Model: {settings.GEMINI_MODEL}")
