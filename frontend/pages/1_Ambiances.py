import os
import pandas as pd
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Ambiances - AI DJ", page_icon="🎚️", layout="wide")
st.title("🎚️ Playlist par ambiance")

moods = requests.get(f"{API_URL}/moods", timeout=10).json()
labels = {m["label"]: m["key"] for m in moods}

c1, c2 = st.columns(2)
choice = c1.selectbox("Ambiance", list(labels))
duration = c2.slider("Durée (minutes)", 10, 180, 60, step=5)

c3, c4 = st.columns(2)
energy_shift = c3.slider("Énergie (moins ↔ plus)", -0.3, 0.3, 0.0, step=0.05)
tempo_shift = c4.slider("Tempo (BPM, décalage)", -30, 30, 0, step=5)

if st.button("🎵 Générer la playlist", type="primary"):
    r = requests.post(
        f"{API_URL}/moods/generate",
        json={"mood": labels[choice], "duration_min": duration,
              "energy_shift": energy_shift, "tempo_shift": tempo_shift},
        timeout=60,
    )
    if r.ok:
        data = r.json()
        st.success(f"{data['count']} morceaux, {data['duration_s'] // 60} min")
        df = pd.DataFrame(data["tracks"])
        df["durée"] = (df["duration_ms"] // 1000).apply(lambda s: f"{s // 60}:{s % 60:02d}")
        st.dataframe(
            df[["title", "artists", "genre", "tempo", "energy", "valence", "durée", "score"]],
            use_container_width=True, hide_index=True,
        )
    else:
        st.error(r.json().get("detail", "Erreur"))