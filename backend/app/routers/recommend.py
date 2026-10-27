from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.recommender import recommender

router = APIRouter(prefix="/recommend", tags=["recommend"])


class SimilarRequest(BaseModel):
    track_ids: List[str] = Field(min_length=1, max_length=50)
    limit: int = Field(10, ge=1, le=100)
    genre: Optional[str] = None


@router.post("/similar")
def similar(req: SimilarRequest):
    try:
        results = recommender.recommend(req.track_ids, req.limit, req.genre)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"count": len(results), "results": results}