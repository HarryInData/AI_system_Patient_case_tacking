import os
from dataclasses import dataclass, field
from typing import List
from dotenv import load_dotenv

# Load .env file from root or backend directory
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"))

@dataclass
class Settings:
    APP_NAME: str = "MediKiosk Clinical Intake Backend"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    DEBUG: bool = True
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    SECRET_KEY: str = os.getenv("SECRET_KEY", "medikiosk-dev-secret-key-32bytes-minimum")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./database/medikiosk.db")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./data/uploads")
    CORS_ORIGINS: List[str] = field(default_factory=lambda: [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002"
    ])

settings = Settings()
