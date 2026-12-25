import uuid
import httpx

from fastapi import HTTPException

from app.core.config import settings


def check_media_item(
    media_item_id: uuid.UUID,
    access_token: str
) -> list[str]:
    url = (
        f"{settings.catalog_service_url}/catalog/{media_item_id}"
    )

    try:
        response = httpx.get(
            url,
            headers={
                "Authorization": f"Bearer {access_token}"
            },
            timeout=5.0
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Сервис каталога временно недоступен"
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Произведение не найдено в каталоге"
        )

    if response.status_code in (401, 403):
        raise HTTPException(
            status_code=response.status_code,
            detail="Не удалось проверить доступ к каталогу"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=503,
            detail="Ошибка при обращении к сервису каталога"
        )

    media_item = response.json()

    return [
        str(genre["id"])
        for genre in media_item["genres"]
    ]
