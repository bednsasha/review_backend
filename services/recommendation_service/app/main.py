from fastapi import FastAPI
from app.core.redis import check_redis_connection
from app.core.config import settings
from app.api.recommendations import router as recommendations_router


app = FastAPI(
    title=settings.app_name,
    version="1.0.0"
)

app.include_router(recommendations_router)
@app.get("/health/redis")
async def redis_health_check():
    try:
        return {
            "status": "ok",
            "redis": check_redis_connection()
        }
    except Exception:
        return {
            "status": "error",
            "redis": False
        }

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "recommendation_service",
        "environment": settings.app_env
    }