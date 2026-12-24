import uuid

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ReviewHistoryResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: uuid.UUID
    review_id: uuid.UUID
    user_id: uuid.UUID
    media_item_id: uuid.UUID
    rating: int
    text: str | None
    action: str
    changed_at: datetime