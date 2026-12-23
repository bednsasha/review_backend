from app.schemas.user import UserCreate
from app.models.user import User
from app.core.security import hash_password, verify_password
from sqlalchemy.orm import Session
from fastapi import HTTPException


def create_user(user_data: UserCreate, db: Session) -> User:
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=409,
            detail="Пользователь с таким email уже существует"
        )

    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=409,
            detail="Пользователь с таким username уже существует"
        )

    hashed_password = hash_password(user_data.password)

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка при создании пользователя"
        )

    return new_user


def authenticate_user(email: str, password: str, db: Session) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=401, detail="Неверный email или пароль")
    if not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=401, detail="Неверный email или пароль")
    return user
