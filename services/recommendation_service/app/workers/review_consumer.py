
import json
import uuid
from collections import defaultdict
from app.core.redis import invalidate_user_recommendations
import pika
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import ReviewSignal, GenrePreference, ProcessedEvent


EXCHANGE_NAME = "review_events"
QUEUE_NAME = "recommendation.review_events"


def get_rating_score(rating: int) -> int:
    if rating <= 4:
        return -1
    if rating <= 7:
        return 0
    return 1


def recalculate_preferences(
    db: Session,
    user_id: uuid.UUID
) -> None:
    signals = db.query(ReviewSignal).filter(
        ReviewSignal.user_id == user_id
    ).all()

    genre_scores = defaultdict(list)

    for signal in signals:
        score = get_rating_score(signal.rating)

        for genre_id in signal.genre_ids:
            genre_scores[uuid.UUID(genre_id)].append(score)

    preferences = db.query(GenrePreference).filter(
        GenrePreference.user_id == user_id
    ).all()

    existing_preferences = {
        preference.genre_id: preference
        for preference in preferences
    }

    for genre_id, scores in genre_scores.items():
        average_score = sum(scores) / len(scores)

        preference = existing_preferences.pop(
            genre_id,
            None
        )

        if preference is None:
            preference = GenrePreference(
                user_id=user_id,
                genre_id=genre_id,
                preference_score=average_score,
                reviews_count=len(scores)
            )
            db.add(preference)
        else:
            preference.preference_score = average_score
            preference.reviews_count = len(scores)

    for preference in existing_preferences.values():
        db.delete(preference)


def process_event(
    message: dict,
    db: Session
) -> None:
    event_id = message["event_id"]
    event_type = message["event_type"]
    data = message["data"]

    review_id = uuid.UUID(data["review_id"])
    user_id = uuid.UUID(data["user_id"])

    processed = db.query(ProcessedEvent).filter(
        ProcessedEvent.event_id == event_id
    ).first()

    if processed:
        invalidate_user_recommendations(str(user_id))
        print(f"Duplicate event skipped: {event_id}")
        return

    if event_type == "ReviewCreated":
        signal = ReviewSignal(
            review_id=review_id,
            user_id=user_id,
            media_item_id=uuid.UUID(data["media_item_id"]),
            rating=data["rating"],
            genre_ids=data["genre_ids"]
        )
        db.add(signal)

    elif event_type == "ReviewUpdated":
        signal = db.query(ReviewSignal).filter(
            ReviewSignal.review_id == review_id
        ).first()

        if signal is None:
            raise ValueError(
                f"ReviewSignal not found: {review_id}"
            )

        signal.rating = data["new_rating"]

    elif event_type == "ReviewDeleted":
        signal = db.query(ReviewSignal).filter(
            ReviewSignal.review_id == review_id
        ).first()

        if signal is not None:
            db.delete(signal)
        else:
            print(
                f"ReviewSignal already absent, "
                f"skipping deletion: {review_id}"
            )

    else:
        raise ValueError(f"Unknown event type: {event_type}")

    db.flush()

    recalculate_preferences(db, user_id)

    db.add(
        ProcessedEvent(
            event_id=event_id,
            event_type=event_type
        )
    )

    db.commit()

    invalidate_user_recommendations(str(user_id))

    print(
        f"Event processed: {event_type}, "
        f"ID: {event_id}"
    )


def process_message(ch, method, properties, body):
    db = SessionLocal()

    try:
        message = json.loads(body.decode("utf-8"))

        process_event(message, db)

        ch.basic_ack(
            delivery_tag=method.delivery_tag
        )

    except Exception as error:
        db.rollback()

        print(f"Consumer error: {error}")

        ch.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True
        )

    finally:
        db.close()


def main():
    credentials = pika.PlainCredentials(
        settings.rabbitmq_user,
        settings.rabbitmq_password
    )

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=settings.rabbitmq_host,
            port=settings.rabbitmq_port,
            credentials=credentials,
            heartbeat=600,
            blocked_connection_timeout=30
        )
    )

    channel = connection.channel()

    channel.exchange_declare(
        exchange=EXCHANGE_NAME,
        exchange_type="topic",
        durable=True
    )

    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True
    )

    for event_type in (
        "ReviewCreated",
        "ReviewUpdated",
        "ReviewDeleted"
    ):
        channel.queue_bind(
            exchange=EXCHANGE_NAME,
            queue=QUEUE_NAME,
            routing_key=event_type
        )

    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(
        queue=QUEUE_NAME,
        on_message_callback=process_message
    )

    print("Recommendation Consumer started")
    channel.start_consuming()


if __name__ == "__main__":
    main()
