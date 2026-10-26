import os
import pandas as pd
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="AI DJ", page_icon="🎧", layout="wide")
st.title("🎧 AI DJ")


@st.cache_data(ttl=3600)
def get_genres():
    return requests.get(f"{API_URL}/tracks/genres", timeout=10).json()


st.sidebar.header("Filtres")
q = st.sidebar.text_input("Titre ou artiste")
genre = st.sidebar.selectbox("Genre", ["(tous)"] + get_genres())
tempo = st.sidebar.slider("Tempo (BPM)", 40, 220, (40, 220))
energy = st.sidebar.slider("Énergie", 0.0, 1.0, (0.0, 1.0), step=0.05)

params = {
    "q": q or None,
    "genre": None if genre == "(tous)" else genre,
    "tempo_min": tempo[0],
    "tempo_max": tempo[1],
    "energy_min": energy[0],
    "energy_max": energy[1],
    "limit": 50,
}
params = {k: v for k, v in params.items() if v is not None}

try:
    data = requests.get(f"{API_URL}/tracks/search", params=params, timeout=10).json()
except Exception as e:
    st.error(f"API injoignable : {e}")
    st.stop()

st.caption(f"{data['total']} morceaux trouvés (50 affichés)")

if data["results"]:
    df = pd.DataFrame(data["results"])
    df["durée"] = (df["duration_ms"] // 1000).apply(lambda s: f"{s // 60}:{s % 60:02d}")
    st.dataframe(
        df[["title", "artists", "genre", "tempo", "energy", "valence", "durée"]],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Fiche d'un morceau")
    labels = {f"{r['title']} - {r['artists']}": r["track_id"] for r in data["results"]}
    choice = st.selectbox("Choisir un morceau", list(labels))
    track = requests.get(f"{API_URL}/tracks/{labels[choice]}", timeout=10).json()

    c1, c2, c3 = st.columns(3)
    c1.metric("Tempo", f"{track['tempo']:.0f} BPM")
    c2.metric("Énergie", f"{track['energy']:.2f}")
    c3.metric("Valence", f"{track['valence']:.2f}")
    st.progress(float(track["danceability"]), text=f"Danceability : {track['danceability']:.2f}")
    st.progress(float(track["acousticness"]), text=f"Acousticness : {track['acousticness']:.2f}")
else:
    st.info("Aucun morceau ne correspond à ces filtres.")