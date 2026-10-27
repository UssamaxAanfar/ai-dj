import threading

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sqlalchemy import text

from app.db import engine

FEATURES = [
    "danceability", "energy", "valence", "acousticness", "instrumentalness",
    "speechiness", "liveness", "loudness", "tempo",
]
OUTPUT = ["track_id", "title", "artists", "genre", "tempo", "energy", "valence"]


class Recommender:
    def __init__(self):
        self.df = None
        self.X = None    # vecteurs standardisés
        self.Xn = None   # mêmes vecteurs, normalisés (norme = 1)
        self._lock = threading.Lock()

    def load(self):
        query = "SELECT track_id, title, artists, genre, " + ", ".join(FEATURES) + " FROM tracks"
        df = pd.read_sql(text(query), engine).dropna(subset=FEATURES).reset_index(drop=True)
        X = StandardScaler().fit_transform(df[FEATURES])
        norms = np.linalg.norm(X, axis=1, keepdims=True)
        norms[norms == 0] = 1
        self.df, self.X, self.Xn = df, X, X / norms

    def ensure_loaded(self):
        with self._lock:
            if self.df is None:
                self.load()

    def recommend(self, track_ids, limit=10, genre=None):
        self.ensure_loaded()
        idx = self.df.index[self.df["track_id"].isin(track_ids)].to_numpy()
        if len(idx) == 0:
            raise ValueError("Aucun des morceaux sélectionnés n'est dans le catalogue")

        profile = self.X[idx].mean(axis=0)
        norm = np.linalg.norm(profile)
        if norm == 0:
            raise ValueError("Profil neutre : sélection trop contrastée")
        scores = self.Xn @ (profile / norm)   # similarité cosinus

        scores[idx] = -np.inf                  # exclure la sélection
        if genre:
            scores[(self.df["genre"] != genre).to_numpy()] = -np.inf

        limit = min(limit, int(np.isfinite(scores).sum()))
        if limit == 0:
            return []
        top = np.argpartition(-scores, limit - 1)[:limit]
        top = top[np.argsort(-scores[top])]

        result = self.df.iloc[top][OUTPUT].to_dict("records")
        for row, i in zip(result, top):
            row["similarity"] = round(float(scores[i]), 4)
        return result


recommender = Recommender()