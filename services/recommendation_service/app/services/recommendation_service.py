import uuid

from sqlalchemy.orm import Session

from app.models import GenrePreference
from app.services.catalog_client import get_catalog
from app.services.review_client import get_user_reviews


def get_recommendations(
    user_id: uuid.UUID,
    access_token: str,
    db: Session,
    limit: int = 10
) -> list[dict]:

    # Получаем предпочтения пользователя
    preferences = db.query(GenrePreference).filter(
        GenrePreference.user_id == user_id
    ).all()

    if not preferences:
        return []

    preference_scores = {
        str(preference.genre_id): preference.preference_score
        for preference in preferences
    }

    # Получаем каталог и рецензии пользователя
    catalog = get_catalog(access_token)
    user_reviews = get_user_reviews(access_token)

    reviewed_items = {
        str(review["media_item_id"])
        for review in user_reviews
    }

    recommendations = []

    for item in catalog:
        item_id = str(item["id"])

        # Исключаем уже оценённые произведения
        if item_id in reviewed_items:
            continue

        genre_ids = [
            str(genre["id"])
            for genre in item["genres"]
        ]

        if not genre_ids:
            continue

        # Рассчитываем соответствие жанрам
        scores = [
            preference_scores[genre_id]
            for genre_id in genre_ids
            if genre_id in preference_scores
        ]

        if not scores:
            continue

        genre_score = sum(scores) / len(scores)

        if genre_score <= 0:
            continue

        recommendations.append({
            **item,
            "recommendation_score": round(genre_score, 3)
        })

    recommendations.sort(
        key=lambda item: item["recommendation_score"],
        reverse=True
    )

    return recommendations[:limit]