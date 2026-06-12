# 🎵 Spotify Analytics Dashboard — Flask + PostgreSQL

Dashboard analytics web untuk Spotify Tracks.
**Flask backend · PostgreSQL database · Chart.js frontend**

---

## 📁 Struktur Project

```
spotify_project/
├── 7_spotify_tracks.csv         ← letakkan CSV di sini
├── .env                         ← buat dari .env.example
├── .env.example                 ← template kredensial PostgreSQL
├── requirements.txt             ← flask, psycopg2-binary, python-dotenv
├── config.py                    ← load .env & semua konstanta
├── create_table_spotify.sql     ← DDL schema PostgreSQL
├── import_csv.py                ← import CSV → PostgreSQL (bulk upsert)
├── query_manager.py             ← semua fungsi SQL query
├── app.py                       ← Flask server + API endpoints
└── dashboard.html               ← frontend Chart.js (fetch dari API)
```

---

## ⚡ Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Buat database PostgreSQL
```sql
CREATE DATABASE spotify_analytics;

-- Drop jika tabel sudah ada
DROP TABLE IF EXISTS spotify_tracks;

-- Buat tabel dengan schema baru
CREATE TABLE spotify_tracks (
    id          VARCHAR PRIMARY KEY,
    name        TEXT,
    genre       VARCHAR,
    artists     TEXT,
    album       TEXT,
    popularity  INT,
    duration_ms INT,
    explicit    BOOLEAN
);

-- Alter column tipe data jika diperlukan
ALTER TABLE spotify_tracks
ALTER COLUMN explicit TYPE BOOLEAN
USING explicit::BOOLEAN;

-- Buat index untuk performa query
CREATE INDEX IF NOT EXISTS idx_spotify_genre ON spotify_tracks(genre);
CREATE INDEX IF NOT EXISTS idx_spotify_popularity ON spotify_tracks(popularity);
CREATE INDEX IF NOT EXISTS idx_spotify_artists ON spotify_tracks(artists);
```

### 3. Setup kredensial
```bash
cp .env.example .env
```
Edit `.env`:
```env
PG_HOST=localhost
PG_PORT=5432
PG_DBNAME=spotify_analytics
PG_USER=postgres
PG_PASSWORD=your_password
```

### 4. Import data CSV → PostgreSQL
```bash
python import_csv.py
```

### 5. Jalankan Flask server
```bash
python app.py
```

### 6. Buka di browser
```
http://localhost:5000
```

---

## 🔗 API Endpoints

| Endpoint | Data |
|----------|------|
| `GET /` | Dashboard HTML |
| `GET /api/kpi` | Total tracks, genres, artists, avg popularity |
| `GET /api/top_tracks` | Top 10 tracks by popularity |
| `GET /api/genre_popularity` | Avg popularity per genre (top 15) |
| `GET /api/genre_duration` | Avg duration per genre (top 12) |
| `GET /api/explicit_split` | Explicit vs Clean count & avg pop |
| `GET /api/pop_distribution` | Tiers donut + histogram 20 bucket |
| `GET /api/duration_buckets` | Duration bucket count & avg pop |
| `GET /api/top_albums` | Top albums by avg popularity |
| `GET /api/explicit_by_genre` | % explicit per genre |
| `GET /api/explicit_vs_clean_genre` | Explicit vs Clean per genre |
| `GET /api/pop_heatmap` | Tier heatmap per genre |
| `GET /api/genre_zero_pop` | Genre dengan track popularity=0 |
| `GET /api/top_artists` | Artist terbanyak track |
| `GET /api/top_artists_pop` | Artist avg popularity tertinggi |
| `GET /api/longest_tracks` | Track terpanjang |
| `GET /api/multi_genre_artists` | Artist multi-genre |
| `GET /api/genre_bubble` | Genre bubble (avg_dur, avg_pop, total) |
| `GET /api/scatter_explicit_pop` | Scatter explicit rate vs popularity |
| `GET /api/genre_diversity` | Genre diversity bubble |
| `GET /api/scatter_dur_pop` | Scatter 1500 sampel durasi vs popularity |
| `GET /api/tracks?page=1&limit=20&genre=pop&search=love` | Semua tracks (paginated) |
| `GET /api/genres` | Semua genre unik |

---

## 🔧 Cara Kerja

```
Browser (dashboard.html)
    │  fetch('/api/kpi')
    │  fetch('/api/top_tracks')
    │  ...
    ▼
Flask app.py (:5000)
    │  qm.get_kpi_summary()
    │  qm.get_top_tracks()
    │  ...
    ▼
query_manager.py
    │  psycopg2 → SQL query
    ▼
PostgreSQL (spotify_analytics.spotify_tracks)
```

---

## 🐛 Troubleshooting

| Error | Solusi |
|-------|--------|
| `connection refused` | Pastikan PostgreSQL berjalan |
| `password authentication failed` | Cek `.env` → `PG_PASSWORD` |
| `database "spotify_analytics" does not exist` | `CREATE DATABASE spotify_analytics;` |
| `ModuleNotFoundError: flask` | `pip install -r requirements.txt` |
| `Address already in use :5000` | `PORT=5001 python app.py` atau kill proses di port 5000 |
