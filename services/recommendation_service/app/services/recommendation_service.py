
import uuid

from sqlalchemy.orm import Session
import json
import redis

from app.core.redis import redis_client
from app.models import GenrePreference
from app.services.catalog_client import get_catalog
from app.services.review_client import (
    get_user_reviews,
    get_all_media_ratings
)


def get_recommendations(
    user_id: uuid.UUID,
    access_token: str,
    db: Session,
    limit: int = 10
) -> list[dict]:

    cache_key = f"recommendations:{user_id}:{limit}"

    try:
        cached_result = redis_client.get(cache_key)

        if cached_result is not None:
            return json.loads(cached_result)


    except (redis.RedisError, json.JSONDecodeError):
        print("CACHE ERROR")

    preferences = db.query(GenrePreference).filter(
        GenrePreference.user_id == user_id
    ).all()
    preference_scores = {
        str(preference.genre_id): preference.preference_score
        for preference in preferences
    }

    catalog = get_catalog(access_token)
    user_reviews = get_user_reviews(access_token)
    media_ratings = get_all_media_ratings(access_token)

    reviewed_items = {
        str(review["media_item_id"])
        for review in user_reviews
    }

    personalized = []
    popular = []

    for item in catalog:
        item_id = str(item["id"])

        if item_id in reviewed_items:
            continue

        genre_ids = [
            str(genre["id"])
            for genre in item["genres"]
        ]

        if not genre_ids:
            continue

        if any(
            preference_scores.get(genre_id, 0) < 0
            for genre_id in genre_ids
        ):
            continue

        scores = [
            preference_scores[genre_id]
            for genre_id in genre_ids
            if preference_scores.get(genre_id, 0) > 0
        ]

        rating_data = media_ratings.get(item_id, {})
        average_rating = rating_data.get("average_rating") or 0
        reviews_count = rating_data.get("reviews_count", 0)

        if scores:
            genre_score = sum(scores) / len(scores)

            personalized.append({
                **item,
                "recommendation_score": round(genre_score, 3),
                "recommendation_type": "personalized"
            })

        elif reviews_count > 0:
            popular.append({
                **item,
                "recommendation_score": round(float(average_rating), 3),
                "recommendation_type": "popular",
                "_reviews_count": reviews_count
            })

    personalized.sort(
        key=lambda item: item["recommendation_score"],
        reverse=True
    )

    popular.sort(
        key=lambda item: (
            item["_reviews_count"],
            item["recommendation_score"]
        ),
        reverse=True
    )

    recommendations = personalized[:limit]

    remaining = limit - len(recommendations)

    recommendations.extend(popular[:remaining])

    for item in recommendations:
        item.pop("_reviews_count", None)

    try:
        redis_client.setex(
            cache_key,
            300,
            json.dumps(recommendations, ensure_ascii=False)
        )
    except redis.RedisError:
        pass

    return recommendations
