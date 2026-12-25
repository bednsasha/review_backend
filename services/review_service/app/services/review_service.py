
import uuid
from app.services.outbox_service import add_outbox_event
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from app.services.catalog_client import check_media_item
from app.models.review import Review
from app.models.review_history import ReviewHistory
from app.schemas.review import ReviewCreate, ReviewUpdate



def create_review(
    user_id: uuid.UUID,
    media_item_id: uuid.UUID,
    review_data: ReviewCreate,
    access_token: str,
    db: Session
) -> Review:
    existing_review = db.query(Review).filter(
        Review.user_id == user_id,
        Review.media_item_id == media_item_id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=409,
            detail="Вы уже оставили рецензию на это произведение"
        )

    genre_ids = check_media_item(media_item_id, access_token)

    new_review = Review(
        user_id=user_id,
        media_item_id=media_item_id,
        rating=review_data.rating,
        text=review_data.text
    )

    try:
        db.add(new_review)
        db.flush()

        add_outbox_event(
            db,
            "ReviewCreated",
            {
                "review_id": str(new_review.id),
                "user_id": str(user_id),
                "media_item_id": str(media_item_id),
                "rating": new_review.rating,
                "text": new_review.text,
                "genre_ids": genre_ids
            }
        )

        db.commit()
        db.refresh(new_review)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Рецензия на это произведение уже существует"
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка при создании рецензии"
        )

    return new_review



def get_review(review_id: uuid.UUID, db: Session) -> Review:
    review = db.query(Review).filter(
        Review.id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Рецензия не найдена"
        )

    return review


def get_user_reviews(
    user_id: uuid.UUID,
    db: Session
) -> list[Review]:
    return db.query(Review).filter(
        Review.user_id == user_id
    ).order_by(Review.created_at.desc()).all()


def get_media_reviews(
    media_item_id: uuid.UUID,
    db: Session
) -> list[Review]:
    return db.query(Review).filter(
        Review.media_item_id == media_item_id
    ).order_by(Review.created_at.desc()).all()


def update_review(
    review_id: uuid.UUID,
    user_id: uuid.UUID,
    review_data: ReviewUpdate,
    db: Session
) -> Review:
    review = get_review(review_id, db)

    if review.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Вы не можете изменять чужую рецензию"
        )

    update_data = review_data.model_dump(exclude_unset=True)

    try:
        old_rating = review.rating
        old_text = review.text
        history_record = ReviewHistory(
            review_id=review.id,
            user_id=review.user_id,
            media_item_id=review.media_item_id,
            rating=review.rating,
            text=review.text,
            action="updated"
        )

        db.add(history_record)

        for field, value in update_data.items():
            setattr(review, field, value)
        db.flush()

        add_outbox_event(
            db,
            "ReviewUpdated",
            {
                "review_id": str(review.id),
                "user_id": str(user_id),
                "media_item_id": str(review.media_item_id),
                "old_rating": old_rating,
                "new_rating": review.rating,
                "old_text": old_text,
                "new_text": review.text
            }
        )
        db.commit()
        db.refresh(review)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка при обновлении рецензии"
        )

    return review


def delete_review(
    review_id: uuid.UUID,
    user_id: uuid.UUID,
    db: Session
) -> None:
    review = get_review(review_id, db)

    if review.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Вы не можете удалять чужую рецензию"
        )

    try:
        history_record = ReviewHistory(
            review_id=review.id,
            user_id=review.user_id,
            media_item_id=review.media_item_id,
            rating=review.rating,
            text=review.text,
            action="deleted"
        )
        add_outbox_event(
            db,
            "ReviewDeleted",
            {
                "review_id": str(review.id),
                "user_id": str(user_id),
                "media_item_id": str(review.media_item_id),
                "rating": review.rating,
                "text": review.text
            }
        )
        db.add(history_record)
        db.delete(review)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка при удалении рецензии"
        )


def get_review_history(
    review_id: uuid.UUID,
    user_id: uuid.UUID,
    db: Session
) -> list[ReviewHistory]:
    return db.query(ReviewHistory).filter(
        ReviewHistory.review_id == review_id,
        ReviewHistory.user_id == user_id
    ).order_by(ReviewHistory.changed_at.desc()).all()


def get_media_rating(
    media_item_id: uuid.UUID,
    db: Session
) -> dict:
    result = db.query(
        func.avg(Review.rating),
        func.count(Review.id)
    ).filter(
        Review.media_item_id == media_item_id
    ).first()

    average_rating, reviews_count = result

    return {
        "average_rating": round(float(average_rating), 2)
        if average_rating is not None else None,
        "reviews_count": reviews_count
    }

def get_all_media_ratings(db: Session) -> dict:
    results = db.query(
        Review.media_item_id,
        func.avg(Review.rating),
        func.count(Review.id)
    ).group_by(
        Review.media_item_id
    ).all()

    return {
        str(media_item_id): {
            "average_rating": round(float(average_rating), 2),
            "reviews_count": reviews_count
        }
        for media_item_id, average_rating, reviews_count in results
    }
