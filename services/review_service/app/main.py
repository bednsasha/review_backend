from fastapi import FastAPI
from app.api.reviews import router as reviews_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    version="1.0.0"
)


app.include_router(reviews_router)

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "review_service",
        "environment": settings.app_env
    }
