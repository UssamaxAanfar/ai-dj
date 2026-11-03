from typing import List, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.sequencer import CURVES, sequence

router = APIRouter(prefix="/sequence", tags=["sequence"])


class Track(BaseModel):
    track_id: str
    title: str
    artists: str
    genre: str | None = None
    tempo: float
    energy: float
    valence: float | None = None
    duration_ms: int | None = None


class SequenceRequest(BaseModel):
    tracks: List[Track] = Field(min_length=1, max_length=100)
    curve: str = "montee"
    method: Literal["none", "greedy", "anneal"] = "anneal"
    lam: float = Field(0.5, ge=0, le=5)


@router.get("/curves")
def list_curves():
    return [{"key": k, "label": v} for k, v in CURVES.items()]


@router.post("")
def run_sequence(req: SequenceRequest):
    try:
        return sequence([t.model_dump() for t in req.tracks],
                        req.curve, req.method, req.lam)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))