import os

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Ambiances - AI DJ", page_icon="🎚️", layout="wide")
st.title("🎚️ Playlist par ambiance")

moods = requests.get(f"{API_URL}/moods", timeout=10).json()
curves = requests.get(f"{API_URL}/sequence/curves", timeout=10).json()
mood_labels = {m["label"]: m["key"] for m in moods}
curve_labels = {c["label"]: c["key"] for c in curves}

c1, c2 = st.columns(2)
choice = c1.selectbox("Ambiance", list(mood_labels))
duration = c2.slider("Durée (minutes)", 10, 180, 60, step=5)

c3, c4 = st.columns(2)
energy_shift = c3.slider("Énergie (moins ↔ plus)", -0.3, 0.3, 0.0, step=0.05)
tempo_shift = c4.slider("Tempo (BPM, décalage)", -30, 30, 0, step=5)

c5, c6 = st.columns(2)
curve_choice = c5.selectbox("Progression d'énergie", list(curve_labels))
method = c6.selectbox(
    "Méthode d'ordonnancement",
    ["anneal", "greedy", "none"],
    format_func={"anneal": "Recuit simulé", "greedy": "Glouton",
                 "none": "Aucun (ordre par score)"}.get,
)

if st.button("🎵 Générer la playlist", type="primary"):
    r = requests.post(
        f"{API_URL}/moods/generate",
        json={"mood": mood_labels[choice], "duration_min": duration,
              "energy_shift": energy_shift, "tempo_shift": tempo_shift},
        timeout=60,
    )
    if not r.ok:
        st.error(r.json().get("detail", "Erreur"))
        st.stop()
    tracks = r.json()["tracks"]
    if not tracks:
        st.info("Aucun morceau trouvé.")
        st.stop()

    s = requests.post(
        f"{API_URL}/sequence",
        json={"tracks": tracks, "curve": curve_labels[curve_choice], "method": method},
        timeout=60,
    )
    if not s.ok:
        st.error(s.json().get("detail", "Erreur de séquencement"))
        st.stop()
    st.session_state["result"] = s.json()

result = st.session_state.get("result")
if result:
    df = pd.DataFrame(result["tracks"])
    df.insert(0, "n°", range(1, len(df) + 1))
    df["durée"] = (df["duration_ms"] // 1000).apply(lambda s: f"{s // 60}:{s % 60:02d}")

    total = sum(t["duration_ms"] for t in result["tracks"]) // 60000
    st.success(f"{len(df)} morceaux, environ {total} min")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["n°"], y=result["target"], mode="lines",
                             name="Courbe cible", line=dict(dash="dash")))
    fig.add_trace(go.Scatter(x=df["n°"], y=df["energy"], mode="lines+markers",
                             name="Énergie réelle"))
    fig.add_trace(go.Scatter(x=df["n°"], y=df["tempo"] / 200, mode="lines",
                             name="Tempo (÷200)", line=dict(width=1)))
    fig.update_layout(xaxis_title="Position", yaxis_title="Valeur (0 à 1)",
                      yaxis_range=[0, 1.05], height=380)
    st.plotly_chart(fig, use_container_width=True)

    costs = result["costs"]
    m1, m2, m3 = st.columns(3)
    m1.metric("Coût : ordre initial", costs["original"])
    m2.metric("Coût : glouton", costs["greedy"])
    m3.metric("Coût : méthode choisie", costs["chosen"])

    st.dataframe(df[["n°", "title", "artists", "genre", "tempo", "energy", "valence", "durée"]],
                 use_container_width=True, hide_index=True)