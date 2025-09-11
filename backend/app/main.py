from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()


def get_allowed_origins() -> list[str]:
    origins_csv = os.getenv("CORS_ALLOW_ORIGINS", "*")
    if origins_csv.strip() == "*":
        return ["*"]
    return [origin.strip() for origin in origins_csv.split(",") if origin.strip()]


app = FastAPI(title="AI-Agent Export Service", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from .routers import health, export  # noqa: E402

app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(export.router, prefix="/export", tags=["export"])

