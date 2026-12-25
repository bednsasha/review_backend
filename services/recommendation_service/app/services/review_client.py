import httpx

from fastapi import HTTPException, status

from app.core.config import settings


def get_user_reviews(access_token: str) -> list[dict]:
    try:
        response = httpx.get(
            f"{settings.review_service_url}/reviews/my",
            headers={
                "Authorization": f"Bearer {access_token}"
            },
            timeout=10.0
        )

        response.raise_for_status()

        return response.json()

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=error.response.status_code,
            detail="Не удалось получить рецензии пользователя"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Review Service недоступен"
        )

def get_all_media_ratings(access_token: str) -> dict:
    try:
        response = httpx.get(
            f"{settings.review_service_url}/reviews/ratings",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10.0
        )
        response.raise_for_status()
        return response.json()

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=error.response.status_code,
            detail="Не удалось получить рейтинги произведений"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Review Service недоступен"
        )
