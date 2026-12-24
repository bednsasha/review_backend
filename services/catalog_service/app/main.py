from fastapi import FastAPI

from app.core.config import settings
from app.api import catalog, genres


app = FastAPI(
    title=settings.app_name,
    version="1.0.0"
)

app.include_router(catalog.router)
app.include_router(genres.router)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "catalog_service",
        "environment": settings.app_env
    } 