from fastapi import FastAPI

from app.api.routes import api_router

app = FastAPI(
    title="Print Models Catalog API",
    description="REST API for a catalog of 3D-printable models.",
    version="1.0.0",
)
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
def root() -> dict[str, str]:
    return {"message": "Print Models Catalog API", "docs": "/docs"}
