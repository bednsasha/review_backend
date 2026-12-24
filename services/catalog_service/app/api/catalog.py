from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user, get_current_admin
from app.schemas.media_item import (
    MediaItemCreate,
    MediaItemUpdate,
    MediaItemResponse
)
from app.services import catalog_service


router = APIRouter(
    prefix="/catalog",
    tags=["Catalog"]
)


@router.get(
    "/",
    response_model=list[MediaItemResponse]
)
def read_catalog(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return catalog_service.get_media_items(db)


@router.get(
    "/{media_item_id}",
    response_model=MediaItemResponse
)
def read_media_item(
    media_item_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return catalog_service.get_media_item(media_item_id, db)


@router.post(
    "/",
    response_model=MediaItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_media_item(
    media_item_data: MediaItemCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return catalog_service.create_media_item(media_item_data, db)


@router.patch(
    "/{media_item_id}",
    response_model=MediaItemResponse
)
def edit_media_item(
    media_item_id: UUID,
    media_item_data: MediaItemUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return catalog_service.update_media_item(
        media_item_id,
        media_item_data,
        db
    )


@router.delete(
    "/{media_item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_media_item(
    media_item_id: UUID,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    catalog_service.delete_media_item(media_item_id, db)
