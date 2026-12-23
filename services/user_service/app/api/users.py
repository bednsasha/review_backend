from app.schemas.user import UserCreate, UserResponse
from app.db.session import get_db
from app.services.user_service import create_user
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from app.models.user import User
router = APIRouter()
@router.post("/users", response_model=UserResponse)
def create_user_endpoint(user_data:UserCreate, db: Session = Depends(get_db)) -> User:
    new_user = create_user(user_data, db)
    return new_user
