from __future__ import annotations

from typing import Dict, List, Optional

from sqlalchemy import MetaData, Table, create_engine, inspect, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .config import get_settings


_engine: Optional[Engine] = None
_SessionLocal: Optional[sessionmaker] = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(settings.database_url, pool_pre_ping=True, future=True)
    return _engine


def get_session() -> Session:
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), autoflush=False, autocommit=False, future=True)
    return _SessionLocal()


def list_table_names(schema: Optional[str] = None) -> List[str]:
    engine = get_engine()
    inspector = inspect(engine)
    try:
        return inspector.get_table_names(schema=schema)
    finally:
        inspector = None  # help GC


def reflect_table(table_name: str, schema: Optional[str] = None) -> Table:
    engine = get_engine()
    metadata = MetaData(schema=schema)
    return Table(table_name, metadata, autoload_with=engine)


def select_all_from_table(table: Table, limit: Optional[int] = None):
    stmt = select(table)
    if isinstance(limit, int) and limit > 0:
        stmt = stmt.limit(limit)
    return stmt

