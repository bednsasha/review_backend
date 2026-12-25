from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.recommendation import RecommendationResponse
from app.services.recommendation_service import get_recommendations


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)

security = HTTPBearer()


@router.get(
    "/",
    response_model=list[RecommendationResponse]
)
def read_recommendations(
    limit: int = Query(default=10, ge=1, le=50),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_recommendations(
        user_id=current_user["id"],
        access_token=credentials.credentials,
        db=db,
        limit=limit
    )