
import uuid

from sqlalchemy import String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class MediaItem(Base):
    __tablename__ = "media_items"

    __table_args__ = (
        CheckConstraint(
            "release_year >= 1888",
            name="release_year_check"
        ),
        CheckConstraint(
            "type IN ('movie', 'series')",
            name="media_type_check"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    release_year: Mapped[int] = mapped_column(
        nullable=False
    )

    country: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    description: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True
    )

    type: Mapped[str] = mapped_column(
        String(20),
        default="movie",
        nullable=False
    )

    genres: Mapped[list["Genre"]] = relationship(
        secondary="media_item_genres",
        back_populates="media_items"
    )
