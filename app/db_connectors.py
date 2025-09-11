from __future__ import annotations

import asyncio
import json
from typing import Any, Dict, List, Optional

import psycopg
from psycopg.rows import dict_row
from motor.motor_asyncio import AsyncIOMotorClient

from .config import Settings


class ExporterError(Exception):
    pass


class AbstractExporter:
    async def export(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        raise NotImplementedError


class PostgresExporter(AbstractExporter):
    def __init__(
        self,
        dsn: str,
        query: Optional[str] = None,
        table: Optional[str] = None,
    ) -> None:
        self._dsn = dsn
        self._query = query
        self._table = table

    def _export_sync(self, limit: Optional[int]) -> List[Dict[str, Any]]:
        try:
            with psycopg.connect(self._dsn, row_factory=dict_row) as conn:
                with conn.cursor() as cur:
                    if self._query:
                        final_query = self._query
                        if limit is not None and "limit" not in self._query.lower():
                            final_query = f"{self._query.rstrip(';')} LIMIT {int(limit)}"
                        cur.execute(final_query)
                    elif self._table:
                        if limit is not None:
                            cur.execute(
                                f"SELECT * FROM {self._table} LIMIT %s",
                                (int(limit),),
                            )
                        else:
                            cur.execute(f"SELECT * FROM {self._table}")
                    else:
                        raise ExporterError(
                            "Postgres exporter requires POSTGRES_QUERY or POSTGRES_TABLE"
                        )
                    rows = cur.fetchall()
                    return [dict(r) for r in rows]
        except Exception as exc:  # noqa: BLE001
            raise ExporterError(f"Postgres export failed: {exc}") from exc

    async def export(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        return await asyncio.to_thread(self._export_sync, limit)


class MongoExporter(AbstractExporter):
    def __init__(
        self, uri: str, database: str, collection: str, filter_json: Optional[str] = None
    ) -> None:
        self._client = AsyncIOMotorClient(uri)
        self._db = self._client[database]
        self._collection = self._db[collection]
        self._filter = json.loads(filter_json) if filter_json else {}

    async def export(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        try:
            cursor = self._collection.find(self._filter)
            if limit is not None:
                cursor = cursor.limit(int(limit))
            docs: List[Dict[str, Any]] = []
            async for doc in cursor:
                doc = dict(doc)
                if "_id" in doc:
                    doc["_id"] = str(doc["_id"])  # stringify ObjectId
                docs.append(doc)
            return docs
        except Exception as exc:  # noqa: BLE001
            raise ExporterError(f"Mongo export failed: {exc}") from exc


def get_exporter_from_settings(settings: Settings) -> Optional[AbstractExporter]:
    if settings.db_type is None:
        return None

    db_type = settings.db_type.lower()

    if db_type == "postgres":
        if not settings.postgres_dsn:
            raise ExporterError("POSTGRES_DSN/DATABASE_URL is required for Postgres")
        return PostgresExporter(
            dsn=settings.postgres_dsn,
            query=settings.postgres_query,
            table=settings.postgres_table,
        )

    if db_type == "mongo":
        if not (settings.mongo_uri and settings.mongo_db and settings.mongo_collection):
            raise ExporterError(
                "MONGO_URI, MONGO_DB, and MONGO_COLLECTION are required for Mongo"
            )
        return MongoExporter(
            uri=settings.mongo_uri,
            database=settings.mongo_db,
            collection=settings.mongo_collection,
            filter_json=settings.mongo_filter_json,
        )

    raise ExporterError(f"Unsupported DB_TYPE: {settings.db_type}")