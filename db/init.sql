CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE tracks (
    track_id         TEXT PRIMARY KEY,
    title            TEXT NOT NULL,
    artists          TEXT NOT NULL,
    album            TEXT,
    genre            TEXT,
    popularity       INT,
    duration_ms      INT,
    explicit         BOOLEAN,
    danceability     REAL,
    energy           REAL,
    valence          REAL,
    acousticness     REAL,
    instrumentalness REAL,
    speechiness      REAL,
    liveness         REAL,
    loudness         REAL,
    tempo            REAL,
    key              INT,
    mode             INT,
    time_signature   INT
);

CREATE INDEX idx_tracks_genre  ON tracks (genre);
CREATE INDEX idx_tracks_energy ON tracks (energy);
CREATE INDEX idx_tracks_tempo  ON tracks (tempo);
CREATE INDEX idx_tracks_title_trgm   ON tracks USING gin (title gin_trgm_ops);
CREATE INDEX idx_tracks_artists_trgm ON tracks USING gin (artists gin_trgm_ops);

CREATE TABLE playlists (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    mood        TEXT,
    created_at  TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE playlist_tracks (
    playlist_id INT  NOT NULL REFERENCES playlists(id) ON DELETE CASCADE,
    track_id    TEXT NOT NULL REFERENCES tracks(track_id),
    position    INT  NOT NULL,
    PRIMARY KEY (playlist_id, track_id)
);