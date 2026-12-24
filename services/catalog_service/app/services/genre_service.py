
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from app.models.genre import Genre
from app.schemas.genre import GenreCreate, GenreUpdate


def get_genres(db: Session) -> list[Genre]:
    return db.query(Genre).order_by(Genre.name).all()


def get_genre(genre_id, db: Session) -> Genre:
    genre = db.query(Genre).filter(Genre.id == genre_id).first()

    if not genre:
        raise HTTPException(
            status_code=404,
            detail="Жанр не найден"
        )

    return genre


def create_genre(genre_data: GenreCreate, db: Session) -> Genre:
    new_genre = Genre(name=genre_data.name)

    try:
        db.add(new_genre)
        db.commit()
        db.refresh(new_genre)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Жанр с таким названием уже существует"
        )

    return new_genre


def update_genre(
    genre_id,
    genre_data: GenreUpdate,
    db: Session
) -> Genre:
    genre = get_genre(genre_id, db)

    genre.name = genre_data.name

    try:
        db.commit()
        db.refresh(genre)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Жанр с таким названием уже существует"
        )

    return genre


def delete_genre(genre_id, db: Session) -> None:
    genre = get_genre(genre_id, db)

    db.delete(genre)
    db.commit()
