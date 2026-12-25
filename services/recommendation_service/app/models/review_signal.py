
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class ReviewSignal(Base):
    __tablename__ = "review_signals"
    __table_args__ = (
        UniqueConstraint(
            "review_id",
            name="unique_review_signal"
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
    genre_ids: Mapped[list] = mapped_column(
        JSON,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
