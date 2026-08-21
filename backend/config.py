import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
    PROJECT_NAME: str = "EcoDistrict — Autonomous Urban Zoning & Sustainable District Design Swarm"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/ecodistrict"
    )
    SQLITE_FALLBACK_URL: str = "sqlite:///./ecodistrict.db"
    CORS_ORIGINS: list[str] = ["*"]
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

settings = Settings()
