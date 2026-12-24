
import json
import time
from datetime import datetime, timezone

import pika
from sqlalchemy import select

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.outbox_event import OutboxEvent


EXCHANGE_NAME = "review_events"
QUEUE_NAME = "recommendation.review_events"


def publish_event(event: OutboxEvent) -> None:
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

    try:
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

        channel.confirm_delivery()

        message = {
            "event_id": str(event.id),
            "event_type": event.event_type,
            "created_at": event.created_at.isoformat(),
            "data": event.payload
        }

        channel.basic_publish(
            exchange=EXCHANGE_NAME,
            routing_key=event.event_type,
            body=json.dumps(
                message,
                ensure_ascii=False
            ).encode("utf-8"),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                message_id=str(event.id)
            ),
            mandatory=True
        )

    finally:
        connection.close()


def process_outbox_event() -> bool:
    db = SessionLocal()

    try:
        event = db.execute(
            select(OutboxEvent)
            .where(OutboxEvent.published_at.is_(None))
            .order_by(OutboxEvent.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        ).scalars().first()

        if event is None:
            return False

        event.attempts += 1

        try:
            publish_event(event)

            event.published_at = datetime.now(timezone.utc)
            event.last_error = None

            db.commit()

            print(f"Event published: {event.event_type}, ID: {event.id}")
            return True

        except Exception as error:
            event.last_error = str(error)[:2000]
            db.commit()

            print(f"Failed to publish event {event.id}: {error}")
            return False

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def main():
    print("Outbox Publisher started")

    while True:
        try:
            event_published = process_outbox_event()

            if not event_published:
                time.sleep(3)

        except Exception as error:
            print(f"Publisher error: {error}")
            time.sleep(5)


if __name__ == "__main__":
    main()
