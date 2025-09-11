from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..services.export_service import export_all_tables, export_single_table


router = APIRouter()


@router.get("", summary="Export database as JSON")
def export_all(limit: Optional[int] = Query(default=None, ge=1, le=100000), schema: Optional[str] = None):
    try:
        return export_all_tables(limit=limit, schema=schema)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/{table_name}", summary="Export a single table as JSON")
def export_table(table_name: str, limit: Optional[int] = Query(default=None, ge=1, le=100000), schema: Optional[str] = None):
    try:
        return export_single_table(table_name, limit=limit, schema=schema)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

