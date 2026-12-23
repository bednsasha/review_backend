from fastapi import HTTPException
import jwt
from datetime import datetime, timedelta, timezone
from app.core.config import settings


def create_access_token(data: dict) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    data_copy = data.copy()
    data_copy.update({"exp": expire})
    return jwt.encode(data_copy, settings.secret_key, algorithm="HS256")


def decode_access_token(token: str) -> dict:
    try:
        token_data = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Неверный токен")
    return token_data