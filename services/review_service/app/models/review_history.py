
import uuid

from datetime import datetime, timezone

from sqlalchemy import Integer, Text, DateTime, String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class ReviewHistory(Base):
    __tablename__ = "review_history"

    __table_args__ = (
        CheckConstraint(
            "rating >= 1 AND rating <= 10",
            name="history_rating_check"
        ),
        CheckConstraint(
            "action IN ('updated', 'deleted')",
            name="history_action_check"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    review_id: Mapped[uuid.UUID] = mapped_column(
        nullable=False,
        index=True
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        nullable=False,
        index=True
    )

    media_item_id: Mapped[uuid.UUID] = mapped_column(
        nullable=False,
        index=True
    )

    rating: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    action: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
