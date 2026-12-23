from app.schemas.user import UserCreate, UserResponse, UserLogin, TokenResponse
from app.db.session import get_db
from app.services.user_service import authenticate_user, create_user
from app.core.token import create_access_token
from app.core.dependencies import get_current_user
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from app.models.user import User
router = APIRouter()


@router.post("/register", response_model=UserResponse)
def create_user_endpoint(user_data: UserCreate, db: Session = Depends(get_db)) -> User:
    new_user = create_user(user_data, db)
    return new_user


@router.post("/login", response_model=TokenResponse)
def login_user_endpoint(user_data: UserLogin, db: Session = Depends(get_db)) -> TokenResponse:
    user = authenticate_user(user_data.email, user_data.password, db)
    access_token = create_access_token(
        {'sub': str(user.id), 'role': user.role})
    return TokenResponse(access_token=access_token, token_type="bearer")


@router.get("/users/me", response_model=UserResponse)
def get_current_user_endpoint(
    current_user: User = Depends(get_current_user)
):
    return current_user
