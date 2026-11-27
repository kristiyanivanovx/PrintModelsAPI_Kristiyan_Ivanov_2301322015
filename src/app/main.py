from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import inspect

from app.api.routes import api_router
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Fail early when the required Alembic migrations have not been run."""
    try:
        columns = {column["name"] for column in inspect(engine).get_columns("print_models")}
    except Exception as exc:
        raise RuntimeError("The database has not been migrated. Run: alembic upgrade head") from exc
    if "difficulty" not in columns:
        raise RuntimeError("The database is not migrated to head. Run: alembic upgrade head")
    yield

app = FastAPI(
    title="Print Models Catalog API",
    description="REST API for a catalog of 3D-printable models.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
def root() -> dict[str, str]:
    return {"message": "Print Models Catalog API", "docs": "/docs"}
