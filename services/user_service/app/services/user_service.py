from app.schemas.user import UserCreate
from app.models.user import User
from app.core.security import hash_password
from sqlalchemy.orm import Session
from fastapi import HTTPException


def create_user(user_data: UserCreate, db: Session) -> User:
    if db.query(User).filter(User.email==user_data.email).first():
        raise HTTPException(status_code=409, detail="Пользователь с таким email уже существует")
    hashed_password = hash_password(user_data.password)
    new_user=User(username=user_data.username, email=user_data.email, password_hash=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user