# Chaque feature : (cible, poids). Cibles entre 0 et 1 ; le tempo est en BPM.
MOODS = {
    "etude": {
        "label": "Étude / concentration",
        "energy": (0.25, 3.0),
        "instrumentalness": (0.7, 2.0),
        "speechiness": (0.04, 1.5),
        "acousticness": (0.6, 1.0),
        "tempo": (85, 1.5),
    },
    "sport": {
        "label": "Sport / motivation",
        "energy": (0.88, 3.0),
        "tempo": (150, 2.5),
        "danceability": (0.7, 1.0),
        "valence": (0.6, 1.0),
    },
    "soiree": {
        "label": "Soirée / fête",
        "danceability": (0.8, 3.0),
        "valence": (0.75, 2.0),
        "energy": (0.75, 2.0),
        "tempo": (122, 1.5),
    },
    "detente": {
        "label": "Détente / calme",
        "energy": (0.2, 3.0),
        "acousticness": (0.75, 2.0),
        "valence": (0.45, 1.0),
        "tempo": (80, 1.0),
    },
}

TEMPO_RANGE = 180.0  # normalisation : écart max considéré (40 à 220 BPM)