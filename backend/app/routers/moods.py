from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.moods import MOODS
from app.services.playlist_generator import generate

router = APIRouter(prefix="/moods", tags=["moods"])


class GenerateRequest(BaseModel):
    mood: str
    energy_shift: float = Field(0.0, ge=-0.5, le=0.5)
    tempo_shift: float = Field(0.0, ge=-40, le=40)
    genre: Optional[str] = None
    duration_min: int = Field(60, ge=5, le=240)


@router.get("")
def list_moods():
    return [{"key": k, "label": v["label"]} for k, v in MOODS.items()]


@router.post("/generate")
def generate_playlist(req: GenerateRequest):
    try:
        tracks = generate(req.mood, req.energy_shift, req.tempo_shift,
                          req.genre, req.duration_min)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    total_s = sum(t["duration_ms"] for t in tracks) // 1000
    return {"count": len(tracks), "duration_s": total_s, "tracks": tracks}