# config.py — Spotify Analytics Dashboard
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# SQLite Database
DB_PATH     = os.path.join(BASE_DIR, "spotify.db")

# Paths
CSV_PATH    = os.path.join(BASE_DIR, "7.spotify_tracks.csv")
OUTPUT_HTML = os.path.join(BASE_DIR, "dashboard.html")
DATA_JSON   = os.path.join(BASE_DIR, "spotify_data.json")

CSV_DELIMITER    = ";"
TABLE            = "spotify_tracks"
SCATTER_SAMPLE   = 1500
SCATTER_SEED     = 42
ALBUM_MIN_TRACKS  = 3
ARTIST_MIN_TRACKS = 3
GENRE_MIN_TRACKS  = 20
