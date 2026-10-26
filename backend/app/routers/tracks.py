from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import text

from app.db import engine

router = APIRouter(prefix="/tracks", tags=["tracks"])

SEARCH_COLUMNS = (
    "track_id, title, artists, album, genre, popularity, duration_ms, "
    "danceability, energy, valence, acousticness, instrumentalness, tempo"
)


@router.get("/genres")
def list_genres():
    with engine.connect() as conn:
        rows = conn.execute(
            text("SELECT DISTINCT genre FROM tracks WHERE genre IS NOT NULL ORDER BY genre")
        )
        return [r[0] for r in rows]


@router.get("/search")
def search_tracks(
    q: Optional[str] = Query(None, description="Texte dans le titre ou l'artiste"),
    genre: Optional[str] = None,
    tempo_min: Optional[float] = None,
    tempo_max: Optional[float] = None,
    energy_min: Optional[float] = Query(None, ge=0, le=1),
    energy_max: Optional[float] = Query(None, ge=0, le=1),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    conditions = []
    params = {"limit": limit, "offset": offset}

    if q:
        conditions.append("(title ILIKE :q OR artists ILIKE :q)")
        params["q"] = f"%{q}%"
    if genre:
        conditions.append("genre = :genre")
        params["genre"] = genre
    if tempo_min is not None:
        conditions.append("tempo >= :tempo_min")
        params["tempo_min"] = tempo_min
    if tempo_max is not None:
        conditions.append("tempo <= :tempo_max")
        params["tempo_max"] = tempo_max
    if energy_min is not None:
        conditions.append("energy >= :energy_min")
        params["energy_min"] = energy_min
    if energy_max is not None:
        conditions.append("energy <= :energy_max")
        params["energy_max"] = energy_max

    where = "WHERE " + " AND ".join(conditions) if conditions else ""

    with engine.connect() as conn:
        total = conn.execute(
            text(f"SELECT count(*) FROM tracks {where}"), params
        ).scalar()
        rows = conn.execute(
            text(
                f"SELECT {SEARCH_COLUMNS} FROM tracks {where} "
                "ORDER BY popularity DESC NULLS LAST, track_id "
                "LIMIT :limit OFFSET :offset"
            ),
            params,
        ).mappings().all()

    return {"total": total, "results": [dict(r) for r in rows]}


@router.get("/{track_id}")
def get_track(track_id: str):
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT * FROM tracks WHERE track_id = :id"), {"id": track_id}
        ).mappings().first()
    if row is None:
        raise HTTPException(status_code=404, detail="Morceau introuvable")
    return dict(row)