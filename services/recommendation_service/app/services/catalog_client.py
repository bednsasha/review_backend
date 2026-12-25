import httpx

from fastapi import HTTPException, status

from app.core.config import settings


def get_catalog(access_token: str) -> list[dict]:
    try:
        response = httpx.get(
            f"{settings.catalog_service_url}/catalog/",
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
            detail="Не удалось получить каталог"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Catalog Service недоступен"
        )