from fastapi import Depends, HTTPException
from app.core.token import decode_access_token
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
import uuid
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

oauth2_scheme = HTTPBearer()
def get_current_user(token: HTTPAuthorizationCredentials = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = decode_access_token(token.credentials)
    sub = payload.get("sub")
    if sub is None:
        raise HTTPException(status_code=401, detail="Неверный токен")
    try:
        sub_uuid = uuid.UUID(sub)
    except ValueError:
        raise HTTPException(status_code=401, detail="Неверный токен")
    user=db.query(User).filter(User.id == sub_uuid).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Недействительный токен")
    return user

def get_current_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Доступ запрещен")
    return user