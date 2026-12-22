from fastapi import FastAPI

app = FastAPI(
    title="User Service",
    version="1.0.0"
)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "user_service"
    }