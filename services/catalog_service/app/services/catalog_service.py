
import uuid

from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.media_item import MediaItem
from app.models.genre import Genre
from app.schemas.media_item import MediaItemCreate, MediaItemUpdate


def get_media_items(db: Session) -> list[MediaItem]:
    return db.query(MediaItem).order_by(MediaItem.title).all()


def get_media_item(
    media_item_id: uuid.UUID,
    db: Session
) -> MediaItem:
    media_item = db.query(MediaItem).filter(
        MediaItem.id == media_item_id
    ).first()

    if not media_item:
        raise HTTPException(
            status_code=404,
            detail="Произведение не найдено"
        )

    return media_item


def get_genres_by_ids(
    genre_ids: list[uuid.UUID],
    db: Session
) -> list[Genre]:
    if len(genre_ids) != len(set(genre_ids)):
        raise HTTPException(
            status_code=422,
            detail="Список жанров содержит повторяющиеся ID"
        )

    genres = db.query(Genre).filter(
        Genre.id.in_(genre_ids)
    ).all()

    if len(genres) != len(genre_ids):
        raise HTTPException(
            status_code=404,
            detail="Один или несколько жанров не найдены"
        )

    return genres


def create_media_item(
    media_item_data: MediaItemCreate,
    db: Session
) -> MediaItem:
    genres = get_genres_by_ids(media_item_data.genre_ids, db)

    new_media_item = MediaItem(
        title=media_item_data.title,
        release_year=media_item_data.release_year,
        country=media_item_data.country,
        description=media_item_data.description,
        type=media_item_data.type,
        genres=genres
    )

    try:
        db.add(new_media_item)
        db.commit()
        db.refresh(new_media_item)
    except Exception:
        db.rollback()
        raise

    return new_media_item


def update_media_item(
    media_item_id: uuid.UUID,
    media_item_data: MediaItemUpdate,
    db: Session
) -> MediaItem:
    media_item = get_media_item(media_item_id, db)

    update_data = media_item_data.model_dump(exclude_unset=True)

    for field in ("title", "release_year", "type"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"Поле {field} не может быть null"
            )

    if "genre_ids" in update_data:
        genre_ids = update_data.pop("genre_ids")

        if genre_ids is None:
            raise HTTPException(
                status_code=422,
                detail="Поле genre_ids не может быть null"
            )

        try:
            media_item.genres = get_genres_by_ids(genre_ids, db)
        except Exception:
            db.rollback()
            raise

    try:
        for field, value in update_data.items():
            setattr(media_item, field, value)

        db.commit()
        db.refresh(media_item)
    except Exception:
        db.rollback()
        raise

    return media_item


def delete_media_item(
    media_item_id: uuid.UUID,
    db: Session
) -> None:
    media_item = get_media_item(media_item_id, db)

    try:
        db.delete(media_item)
        db.commit()
    except Exception:
        db.rollback()
        raise
