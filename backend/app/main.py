from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.migrations import router as migrations_router
from app.api.projects import router as projects_router
from app.core.config import settings
from app.core.database import create_db_and_tables
from app.core.logging import setup_logging

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup: auto-create tables for SQLite (skip for PostgreSQL — use Alembic)
    if settings.database_url.startswith("sqlite"):
        # Import models so SQLModel registers them
        import app.models  # noqa: F401
        create_db_and_tables()
    yield


app = FastAPI(title="jira2rally", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(migrations_router)
