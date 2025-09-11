import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DB_URL", "sqlite:////workspace/backend/data/app.db")
    cors_allow_origins: str = os.getenv("CORS_ALLOW_ORIGINS", "*")


def get_settings() -> Settings:
    return Settings()

