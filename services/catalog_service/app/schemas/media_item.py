
import uuid

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.genre import GenreResponse


class MediaItemCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    title: str = Field(min_length=1, max_length=255)
    release_year: int = Field(ge=1888)
    country: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=1000)
    type: Literal["movie", "series"] = "movie"
    genre_ids: list[uuid.UUID] = Field(default_factory=list)


class MediaItemUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    title: str | None = Field(default=None, min_length=1, max_length=255)
    release_year: int | None = Field(default=None, ge=1888)
    country: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=1000)
    type: Literal["movie", "series"] | None = None
    genre_ids: list[uuid.UUID] | None = None


class MediaItemResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: uuid.UUID
    title: str
    release_year: int
    country: str | None
    description: str | None
    type: str
    genres: list[GenreResponse]
