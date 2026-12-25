from pydantic import BaseModel, ConfigDict


class RecommendationResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    title: str
    release_year: int
    country: str | None
    description: str | None
    type: str
    genres: list[dict]
    recommendation_score: float
    recommendation_type: str