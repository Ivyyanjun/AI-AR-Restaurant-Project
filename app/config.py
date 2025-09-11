from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    db_type: Optional[str]
    postgres_dsn: Optional[str]
    postgres_query: Optional[str]
    postgres_table: Optional[str]
    mongo_uri: Optional[str]
    mongo_db: Optional[str]
    mongo_collection: Optional[str]
    mongo_filter_json: Optional[str]
    export_limit: int


def get_settings() -> Settings:
    return Settings(
        db_type=os.getenv("DB_TYPE"),  # "postgres" or "mongo"
        postgres_dsn=os.getenv("POSTGRES_DSN") or os.getenv("DATABASE_URL"),
        postgres_query=os.getenv("POSTGRES_QUERY"),
        postgres_table=os.getenv("POSTGRES_TABLE"),
        mongo_uri=os.getenv("MONGO_URI"),
        mongo_db=os.getenv("MONGO_DB"),
        mongo_collection=os.getenv("MONGO_COLLECTION"),
        mongo_filter_json=os.getenv("MONGO_FILTER_JSON"),
        export_limit=int(os.getenv("EXPORT_LIMIT", "1000")),
    )