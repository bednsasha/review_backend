import uuid

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator


class ReviewCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    rating: int = Field(ge=1, le=10)
    text: str | None = None


class ReviewUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    rating: int | None = Field(default=None, ge=1, le=10)
    text: str | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("Необходимо указать хотя бы одно поле для обновления")

        if "rating" in self.model_fields_set and self.rating is None:
            raise ValueError("Рейтинг не может быть пустым")

        return self


class ReviewResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: uuid.UUID
    user_id: uuid.UUID
    media_item_id: uuid.UUID
    rating: int
    text: str | None
    created_at: datetime
    updated_at: datetime