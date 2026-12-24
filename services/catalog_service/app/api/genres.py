from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user, get_current_admin
from app.schemas.genre import GenreCreate, GenreUpdate, GenreResponse
from app.services import genre_service


router = APIRouter(
    prefix="/genres",
    tags=["Genres"]
)


@router.get(
    "/",
    response_model=list[GenreResponse]
)
def read_genres(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return genre_service.get_genres(db)


@router.get(
    "/{genre_id}",
    response_model=GenreResponse
)
def read_genre(
    genre_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return genre_service.get_genre(genre_id, db)


@router.post(
    "/",
    response_model=GenreResponse,
    status_code=status.HTTP_201_CREATED
)
def create_genre(
    genre_data: GenreCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return genre_service.create_genre(genre_data, db)


@router.patch(
    "/{genre_id}",
    response_model=GenreResponse
)
def edit_genre(
    genre_id: UUID,
    genre_data: GenreUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return genre_service.update_genre(genre_id, genre_data, db)


@router.delete(
    "/{genre_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_genre(
    genre_id: UUID,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    genre_service.delete_genre(genre_id, db)