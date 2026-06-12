"""
query_manager.py
────────────────────────────────────────────────────────
Semua query SQLite untuk Spotify Analytics Dashboard.
Dipanggil oleh app.py (Flask) via API endpoints.

Setiap fungsi membuka koneksi sendiri agar thread-safe di Flask.
"""

import random
import sqlite3
from config import (
    DB_PATH, TABLE, SCATTER_SAMPLE, SCATTER_SEED,
    ALBUM_MIN_TRACKS, ARTIST_MIN_TRACKS, GENRE_MIN_TRACKS,
)


# ── koneksi ──────────────────────────────────────────────────────────────────

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _q(sql, params=None):
    """Eksekusi query, kembalikan list[dict] JSON-safe."""
    if params is None:
        params = []
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        return [_clean(dict(r)) for r in rows]
    finally:
        conn.close()


def _clean(row):
    """Konversi Decimal/Numeric/Boolean agar JSON-serialisable."""
    out = {}
    for k, v in row.items():
        try:
            out[k] = float(v) if v is not None and not isinstance(v, (int, str, bool)) else v
        except (TypeError, ValueError):
            out[k] = v
    return out


# ── KPI ──────────────────────────────────────────────────────────────────────

def get_kpi_summary():
    """KPI: total tracks, genres, artists, avg popularity, % explicit, avg duration."""
    sql = f"""
        SELECT
            COUNT(*)                                                  AS total_tracks,
            COUNT(DISTINCT genre)                                     AS total_genres,
            COUNT(DISTINCT artists)                                   AS total_artists,
            ROUND(AVG(popularity), 1)                                 AS avg_pop,
            ROUND((100.0 * SUM(CAST(explicit AS INT)) / COUNT(*)), 1) AS pct_explicit,
            ROUND((AVG(duration_ms) / 60000.0), 2)                    AS avg_dur_min
        FROM {TABLE}
    """
    return _q(sql)[0]


# ── TAB 1: OVERVIEW ──────────────────────────────────────────────────────────

def get_top_tracks():
    """Insight #1 — Top 15 tracks berdasarkan popularity."""
    return _q(f"""
        SELECT name, artists, genre, CAST(popularity AS INT) AS popularity
        FROM {TABLE}
        ORDER BY popularity DESC
        LIMIT 15
    """)


def get_explicit_split():
    """Insight #3 — Explicit vs Clean: jumlah dan avg popularity."""
    return _q(f"""
        SELECT
            CASE WHEN explicit = 1 THEN 'Explicit' ELSE 'Clean' END AS label,
            COUNT(*)                                                AS count,
            ROUND(AVG(popularity), 1)                               AS avg_pop
        FROM {TABLE}
        GROUP BY explicit
        ORDER BY explicit
    """)


def get_popularity_distribution():
    """Insight #6 — Distribusi popularity: tier donut + histogram 20 bucket."""
    tiers = _q(f"""
        SELECT
            CASE
                WHEN popularity = 0   THEN 'Unknown'
                WHEN popularity <= 25 THEN 'Low'
                WHEN popularity <= 50 THEN 'Medium'
                WHEN popularity <= 75 THEN 'High'
                ELSE 'Viral'
            END AS tier,
            COUNT(*) AS count
        FROM {TABLE}
        GROUP BY tier
        ORDER BY count DESC
    """)
    histogram = _q(f"""
        SELECT (popularity / 5) * 5 AS lo, COUNT(*) AS count
        FROM {TABLE}
        GROUP BY lo
        ORDER BY lo
    """)
    raw = {int(r["lo"]): int(r["count"]) for r in histogram}
    hist_full = [
        {"bucket": f"{i*5}-{i*5+5}", "lo": i * 5, "count": raw.get(i * 5, 0)}
        for i in range(20)
    ]
    return {"tiers": tiers, "histogram": hist_full}


def get_duration_buckets():
    """Insight #13 — Bucket durasi: count dan avg popularity."""
    return _q(f"""
        SELECT
            CASE
                WHEN duration_ms < 120000 THEN '<2min'
                WHEN duration_ms < 210000 THEN '2-3.5min'
                WHEN duration_ms < 300000 THEN '3.5-5min'
                WHEN duration_ms < 420000 THEN '5-7min'
                ELSE '>7min'
            END AS bucket,
            COUNT(*)                  AS count,
            ROUND(AVG(popularity), 1) AS avg_pop
        FROM {TABLE}
        GROUP BY bucket
        ORDER BY MIN(duration_ms)
    """)


def get_top_albums():
    """Insight #16 — Top album berdasarkan avg popularity (min 3 tracks)."""
    return _q(f"""
        SELECT album, artists,
               COUNT(*) AS tracks,
               ROUND(AVG(popularity), 1) AS avg_pop
        FROM {TABLE}
        GROUP BY album, artists
        HAVING COUNT(*) >= {ALBUM_MIN_TRACKS}
        ORDER BY avg_pop DESC
        LIMIT 10
    """)


# ── TAB 2: GENRE ─────────────────────────────────────────────────────────────

def get_genre_popularity():
    """Insight #2 — Avg popularity per genre, top 15."""
    return _q(f"""
        SELECT genre,
               ROUND(AVG(popularity), 1) AS avg_pop,
               COUNT(*) AS tracks
        FROM {TABLE}
        GROUP BY genre
        ORDER BY avg_pop DESC
        LIMIT 15
    """)


def get_genre_count():
    """Jumlah track per genre (semua genre)."""
    return _q(f"""
        SELECT genre, COUNT(*) AS track_count
        FROM {TABLE}
        GROUP BY genre
        ORDER BY track_count DESC
    """)


def get_genre_duration():
    """Insight #5 — Avg durasi per genre, top 12."""
    return _q(f"""
        SELECT genre,
               ROUND(AVG(duration_ms) / 60000.0, 2) AS avg_min
        FROM {TABLE}
        GROUP BY genre
        ORDER BY avg_min DESC
        LIMIT 12
    """)


def get_explicit_by_genre():
    """Insight #9 — % explicit per genre, top 12."""
    return _q(f"""
        SELECT genre,
               ROUND((100.0 * SUM(CAST(explicit AS INT)) / COUNT(*)), 1) AS explicit_pct
        FROM {TABLE}
        GROUP BY genre
        ORDER BY explicit_pct DESC
        LIMIT 12
    """)


def get_explicit_vs_clean_by_genre():
    """Insight #14 — Avg popularity Explicit vs Clean per genre."""
    return _q(f"""
        SELECT genre,
            ROUND(AVG(CASE WHEN explicit = 1 THEN popularity END), 1) AS exp_pop,
            ROUND(AVG(CASE WHEN explicit = 0 THEN popularity END), 1) AS clean_pop
        FROM {TABLE}
        GROUP BY genre
        HAVING
            AVG(CASE WHEN explicit = 1 THEN popularity END) IS NOT NULL AND
            AVG(CASE WHEN explicit = 0 THEN popularity END) IS NOT NULL
        ORDER BY clean_pop DESC
        LIMIT 12
    """)


def get_popularity_heatmap():
    """Insight #19 — Heatmap tier popularity per genre (top 15 by viral%)."""
    return _q(f"""
        SELECT genre,
            ROUND(AVG(CASE WHEN popularity BETWEEN 0  AND 25 THEN 1.0 ELSE 0.0 END) * 100, 0) AS low,
            ROUND(AVG(CASE WHEN popularity BETWEEN 26 AND 50 THEN 1.0 ELSE 0.0 END) * 100, 0) AS med,
            ROUND(AVG(CASE WHEN popularity BETWEEN 51 AND 75 THEN 1.0 ELSE 0.0 END) * 100, 0) AS high,
            ROUND(AVG(CASE WHEN popularity > 75 THEN 1.0 ELSE 0.0 END) * 100, 0)             AS viral
        FROM {TABLE}
        GROUP BY genre
        ORDER BY viral DESC
        LIMIT 15
    """)


def get_genre_zero_pop():
    """Insight #12 — Genre dengan track popularity=0 terbanyak."""
    return _q(f"""
        SELECT genre, COUNT(*) AS zero_count
        FROM {TABLE}
        WHERE popularity = 0
        GROUP BY genre
        ORDER BY zero_count DESC
        LIMIT 12
    """)


# ── TAB 3: ARTISTS ───────────────────────────────────────────────────────────

def get_top_artists():
    """Insight #7 — Artist dengan track terbanyak."""
    return _q(f"""
        SELECT artists,
               COUNT(*) AS track_count,
               ROUND(AVG(popularity), 1) AS avg_pop
        FROM {TABLE}
        GROUP BY artists
        ORDER BY track_count DESC
        LIMIT 10
    """)


def get_top_artists_by_pop():
    """Insight #8 — Artist avg popularity tertinggi (min 3 tracks)."""
    return _q(f"""
        SELECT artists,
               ROUND(AVG(popularity), 1) AS avg_pop,
               COUNT(*) AS tracks
        FROM {TABLE}
        GROUP BY artists
        HAVING COUNT(*) >= {ARTIST_MIN_TRACKS}
        ORDER BY avg_pop DESC
        LIMIT 10
    """)


def get_longest_tracks():
    """Insight #10 — Top 15 track terpanjang."""
    return _q(f"""
        SELECT name, artists, genre,
               ROUND(duration_ms / 60000.0, 2) AS dur_min
        FROM {TABLE}
        ORDER BY duration_ms DESC
        LIMIT 15
    """)


def get_multi_genre_artists():
    """Insight #18 — Artist yang span paling banyak genre (min 3 tracks)."""
    return _q(f"""
        SELECT artists,
               COUNT(DISTINCT genre)     AS genres,
               COUNT(*)                  AS tracks,
               ROUND(AVG(popularity), 1) AS avg_pop
        FROM {TABLE}
        GROUP BY artists
        HAVING COUNT(*) >= {ARTIST_MIN_TRACKS}
        ORDER BY genres DESC
        LIMIT 10
    """)


# ── TAB 4: ADVANCED ──────────────────────────────────────────────────────────

def get_genre_bubble():
    """Insight #11 — Genre bubble: avg_dur, avg_pop, total."""
    return _q(f"""
        SELECT genre,
               ROUND(AVG(popularity), 1)            AS avg_pop,
               ROUND(AVG(duration_ms) / 60000.0, 2) AS avg_dur,
               COUNT(*) AS total
        FROM {TABLE}
        GROUP BY genre
        ORDER BY avg_pop DESC
        LIMIT 25
    """)


def get_scatter_explicit_pop():
    """Insight #16b — Scatter explicit rate vs avg popularity per genre."""
    return _q(f"""
        SELECT genre,
               ROUND((100.0 * SUM(CAST(explicit AS INT)) / COUNT(*)), 1) AS exp_rate,
               ROUND(AVG(popularity), 1)                                 AS avg_pop,
               COUNT(*) AS total
        FROM {TABLE}
        GROUP BY genre
        HAVING COUNT(*) >= {GENRE_MIN_TRACKS}
    """)


def get_genre_diversity():
    """Insight #17 — Genre diversity bubble."""
    return _q(f"""
        SELECT genre,
               COUNT(DISTINCT artists)   AS unique_artists,
               COUNT(*)                  AS tracks,
               ROUND(AVG(popularity), 1) AS avg_pop,
               MAX(popularity) - MIN(popularity)  AS pop_range
        FROM {TABLE}
        GROUP BY genre
        ORDER BY unique_artists DESC
        LIMIT 15
    """)


def get_scatter_dur_pop():
    """Insight #20 — Scatter 1500 sampel durasi vs popularity."""
    rows = _q(f"""
        SELECT duration_ms, popularity, explicit
        FROM {TABLE}
        WHERE duration_ms <= 900000
    """)
    random.seed(SCATTER_SEED)
    sample = random.sample(rows, min(SCATTER_SAMPLE, len(rows)))
    return [
        {"x": round(r["duration_ms"] / 60000, 2), "y": r["popularity"], "e": 1 if r["explicit"] else 0}
        for r in sample
    ]


# ── TRACKS TABLE (paginated) ─────────────────────────────────────────────────

def get_tracks_paged(page=1, per_page=20, genre="", search=""):
    """Tabel track dengan pagination, filter genre dan pencarian nama/artist."""
    offset = (page - 1) * per_page
    conditions = []
    params = []

    if genre:
        conditions.append("genre = ?")
        params.append(genre)
    if search:
        conditions.append("(LOWER(name) LIKE ? OR LOWER(artists) LIKE ?)")
        params.extend([f"%{search.lower()}%", f"%{search.lower()}%"])

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    count_sql = f"SELECT COUNT(*) AS total FROM {TABLE} {where}"
    data_sql  = f"""
        SELECT name, artists, genre, popularity, duration_ms, explicit
        FROM {TABLE} {where}
        ORDER BY popularity DESC
        LIMIT ? OFFSET ?
    """
    params_count = params[:]
    params_data  = params + [per_page, offset]

    total = _q(count_sql, params_count)[0]["total"]
    rows  = _q(data_sql,  params_data)
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
        "data": rows,
    }


def get_all_genres():
    """Semua genre unik untuk dropdown filter."""
    return [r["genre"] for r in _q(f"SELECT DISTINCT genre FROM {TABLE} ORDER BY genre")]
