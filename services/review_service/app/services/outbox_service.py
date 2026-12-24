
from sqlalchemy.orm import Session

from app.models.outbox_event import OutboxEvent


def add_outbox_event(
    db: Session,
    event_type: str,
    payload: dict
) -> None:
    event = OutboxEvent(
        event_type=event_type,
        payload=payload
    )
    db.add(event)
