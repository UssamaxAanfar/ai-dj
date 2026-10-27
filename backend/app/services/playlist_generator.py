import numpy as np

from app.services.moods import MOODS, TEMPO_RANGE
from app.services.recommender import recommender

OUTPUT = ["track_id", "title", "artists", "genre", "tempo", "energy", "valence", "duration_ms"]


def generate(mood, energy_shift=0.0, tempo_shift=0.0, genre=None,
             duration_min=60, diversity=True):
    if mood not in MOODS:
        raise ValueError(f"Ambiance inconnue : {mood}")
    recommender.ensure_loaded()
    df = recommender.df

    # durée : chargée à la demande avec les autres colonnes
    if "duration_ms" not in df.columns:
        from sqlalchemy import text
        from app.db import engine
        import pandas as pd
        dur = pd.read_sql(text("SELECT track_id, duration_ms FROM tracks"), engine)
        recommender.df = df = df.merge(dur, on="track_id", how="left")

    total_w = 0.0
    dist = np.zeros(len(df))
    for feat, spec in MOODS[mood].items():
        if feat == "label":
            continue
        target, weight = spec
        if feat == "energy":
            target = float(np.clip(target + energy_shift, 0, 1))
        if feat == "tempo":
            target = target + tempo_shift
            d = np.abs(df["tempo"].to_numpy() - target) / TEMPO_RANGE
        else:
            d = np.abs(df[feat].to_numpy() - target)
        dist += weight * np.clip(d, 0, 1)
        total_w += weight
    score = 1 - dist / total_w

    if genre:
        score[(df["genre"] != genre).to_numpy()] = -np.inf

    order = np.argsort(-score)
    chosen, seen, total_ms = [], set(), 0
    target_ms = duration_min * 60 * 1000
    per_artist = {}
    for i in order:
        if not np.isfinite(score[i]) or total_ms >= target_ms:
            break
        row = df.iloc[i]
        key = (row["title"].lower(), row["artists"].lower())
        artist = row["artists"].split(";")[0]
        if key in seen:
            continue
        if diversity and per_artist.get(artist, 0) >= 2:
            continue
        seen.add(key)
        per_artist[artist] = per_artist.get(artist, 0) + 1
        item = {c: row[c] for c in OUTPUT}
        item["duration_ms"] = int(row["duration_ms"])
        item["score"] = round(float(score[i]), 4)
        chosen.append(item)
        total_ms += item["duration_ms"]
    return chosen