
import uuid
from datetime import datetime, timezone

from sqlalchemy import Float, DateTime, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class GenrePreference(Base):
    __tablename__ = "genre_preferences"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "genre_id",
            name="unique_user_genre_preference"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        nullable=False,
        index=True
    )
    genre_id: Mapped[uuid.UUID] = mapped_column(
        nullable=False,
        index=True
    )
    preference_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0
    )
    reviews_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
