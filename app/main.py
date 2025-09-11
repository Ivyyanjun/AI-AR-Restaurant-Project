from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import get_settings
from .db_connectors import (
    ExporterError,
    MongoExporter,
    PostgresExporter,
    get_exporter_from_settings,
)
from .datasets import get_fallback_dataset


class ExportResponse(BaseModel):
    source: str
    exported_at: str
    count: int
    data: List[Dict[str, Any]]


app = FastAPI(title="AI-Agent Export API", version="1.0.0")

# Enable CORS for Unity (adjust origins if needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz")
async def healthz() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/export", response_model=ExportResponse)
async def export(
    limit: Optional[int] = Query(default=None, ge=1, le=100000),
) -> ExportResponse:
    settings = get_settings()

    exporter = get_exporter_from_settings(settings)

    # Allow query param to override default limit
    effective_limit = limit if limit is not None else settings.export_limit

    try:
        if exporter is not None:
            if isinstance(exporter, PostgresExporter):
                rows = await exporter.export(limit=effective_limit)
                source = "postgres"
            elif isinstance(exporter, MongoExporter):
                rows = await exporter.export(limit=effective_limit)
                source = "mongo"
            else:
                rows = get_fallback_dataset(limit=effective_limit)
                source = "fallback"
        else:
            rows = get_fallback_dataset(limit=effective_limit)
            source = "fallback"
    except ExporterError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return ExportResponse(
        source=source,
        exported_at=datetime.now(timezone.utc).isoformat(),
        count=len(rows),
        data=rows,
    )


# Convenience for `python -m app.main`
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)