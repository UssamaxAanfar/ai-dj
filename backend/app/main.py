from fastapi import FastAPI
from sqlalchemy import text

from app.db import engine
from app.routers import tracks

app = FastAPI(title="AI DJ API")
app.include_router(tracks.router)


@app.get("/health")
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}