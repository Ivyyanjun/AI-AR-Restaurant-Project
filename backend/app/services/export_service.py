from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy import Table
from sqlalchemy.orm import Session

from ..db import get_session, list_table_names, reflect_table, select_all_from_table


def row_to_dict(row) -> Dict[str, Any]:
    # SQLAlchemy 2.0 returns Row objects which support _mapping
    mapping = row._mapping if hasattr(row, "_mapping") else row
    return {key: mapping[key] for key in mapping.keys()}


def export_all_tables(limit: Optional[int] = None, schema: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
    table_names = list_table_names(schema=schema)
    result: Dict[str, List[Dict[str, Any]]] = {}
    with get_session() as session:
        for table_name in table_names:
            table = reflect_table(table_name, schema=schema)
            result[table_name] = _export_table(session, table, limit=limit)
    return result


def export_single_table(table_name: str, limit: Optional[int] = None, schema: Optional[str] = None) -> List[Dict[str, Any]]:
    with get_session() as session:
        table = reflect_table(table_name, schema=schema)
        return _export_table(session, table, limit=limit)


def _export_table(session: Session, table: Table, limit: Optional[int] = None) -> List[Dict[str, Any]]:
    stmt = select_all_from_table(table, limit=limit)
    rows = session.execute(stmt).all()
    return [row_to_dict(row) for row in rows]

