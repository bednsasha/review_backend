
import uuid

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.review import (
    ReviewCreate,
    ReviewUpdate,
    ReviewResponse
)
from app.schemas.review_history import ReviewHistoryResponse
from app.services import review_service


router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)

security = HTTPBearer()


@router.post(
    "/{media_item_id}",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED
)
def create_review(
    media_item_id: uuid.UUID,
    review_data: ReviewCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.create_review(
        user_id=current_user["id"],
        media_item_id=media_item_id,
        review_data=review_data,
        access_token=credentials.credentials,
        db=db
    )


@router.get(
    "/my",
    response_model=list[ReviewResponse]
)
def read_my_reviews(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.get_user_reviews(
        current_user["id"],
        db
    )


@router.get(
    "/media/{media_item_id}",
    response_model=list[ReviewResponse]
)
def read_media_reviews(
    media_item_id: uuid.UUID,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.get_media_reviews(
        media_item_id,
        db
    )


@router.get(
    "/{review_id}/history",
    response_model=list[ReviewHistoryResponse]
)
def read_review_history(
    review_id: uuid.UUID,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.get_review_history(
        review_id,
        current_user["id"],
        db
    )


@router.patch(
    "/{review_id}",
    response_model=ReviewResponse
)
def edit_review(
    review_id: uuid.UUID,
    review_data: ReviewUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.update_review(
        review_id,
        current_user["id"],
        review_data,
        db
    )


@router.delete(
    "/{review_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_review(
    review_id: uuid.UUID,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    review_service.delete_review(
        review_id,
        current_user["id"],
        db
    )


@router.get(
    "/media/{media_item_id}/rating"
)
def read_media_rating(
    media_item_id: uuid.UUID,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.get_media_rating(
        media_item_id,
        db
    )

@router.get("/ratings")
def read_all_media_ratings(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return review_service.get_all_media_ratings(db)
