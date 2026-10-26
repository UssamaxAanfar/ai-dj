import os
import pandas as pd
from sqlalchemy import create_engine, text

CSV_PATH = "/data/dataset.csv"

COLUMNS = {
    "track_id": "track_id",
    "track_name": "title",
    "artists": "artists",
    "album_name": "album",
    "track_genre": "genre",
    "popularity": "popularity",
    "duration_ms": "duration_ms",
    "explicit": "explicit",
    "danceability": "danceability",
    "energy": "energy",
    "valence": "valence",
    "acousticness": "acousticness",
    "instrumentalness": "instrumentalness",
    "speechiness": "speechiness",
    "liveness": "liveness",
    "loudness": "loudness",
    "tempo": "tempo",
    "key": "key",
    "mode": "mode",
    "time_signature": "time_signature",
}

df = pd.read_csv(CSV_PATH)
print(f"Lignes lues : {len(df)}")

df = df[list(COLUMNS)].rename(columns=COLUMNS)
df = df.dropna(subset=["track_id", "title", "artists"])
df = df[df["tempo"] > 0]                 # tempo à 0 = donnée invalide
df = df.drop_duplicates(subset="track_id")  # un titre peut apparaître dans plusieurs genres
print(f"Lignes après nettoyage : {len(df)}")

engine = create_engine(os.environ["DATABASE_URL"])
with engine.begin() as conn:
    conn.execute(text("TRUNCATE playlist_tracks, playlists, tracks CASCADE"))
    df.to_sql("tracks", conn, if_exists="append", index=False,
              method="multi", chunksize=1000)

print("Import terminé.")