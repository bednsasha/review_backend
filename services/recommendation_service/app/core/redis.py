import logging
import redis

from app.core.config import settings


logger = logging.getLogger(__name__)

redis_client = redis.Redis.from_url(
    settings.redis_url,
    decode_responses=True,
    protocol=2
)


def check_redis_connection() -> bool:
    return redis_client.ping()


def invalidate_user_recommendations(user_id: str) -> None:
    try:
        pattern = f"recommendations:{user_id}:*"

        keys = list(redis_client.scan_iter(match=pattern))

        if keys:
            redis_client.delete(*keys)
            logger.info(
                "Recommendations cache invalidated for user %s",
                user_id
            )

    except redis.RedisError:
        logger.exception(
            "Failed to invalidate recommendations cache for user %s",
            user_id
        )