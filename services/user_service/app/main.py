from fastapi import FastAPI

from app.core.config import settings
from app.api.users import router 

app = FastAPI(
    title=settings.app_name,
    version="1.0.0"
)


app.include_router(router)

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "user_service",
        "environment": settings.app_env
    }
