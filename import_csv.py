"""
import_csv.py
Baca 7_spotify_tracks.csv → INSERT ke SQLite via sqlite3.

Usage: python import_csv.py
"""
import csv, os, sys
import sqlite3
from config import CSV_PATH, CSV_DELIMITER, TABLE, DB_PATH


def get_conn():
    return sqlite3.connect(DB_PATH)


def create_table(conn):
    ddl = """
    DROP TABLE IF EXISTS spotify_tracks;

    CREATE TABLE spotify_tracks (
        id          TEXT PRIMARY KEY,
        name        TEXT,
        genre       TEXT,
        artists     TEXT,
        album       TEXT,
        popularity  INTEGER,
        duration_ms INTEGER,
        explicit    INTEGER -- 0 for Clean, 1 for Explicit
    );

    CREATE INDEX IF NOT EXISTS idx_spotify_genre ON spotify_tracks(genre);
    CREATE INDEX IF NOT EXISTS idx_spotify_popularity ON spotify_tracks(popularity);
    CREATE INDEX IF NOT EXISTS idx_spotify_artists ON spotify_tracks(artists);
    """
    conn.executescript(ddl)


def parse_row(row):
    return (
        row["id"], row["name"], row["genre"], row["artists"], row["album"],
        int(row["popularity"])  if row["popularity"]  else 0,
        int(row["duration_ms"]) if row["duration_ms"] else 0,
        1 if row["explicit"].strip().upper() == "TRUE" else 0,
    )


def import_csv():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"CSV tidak ditemukan: {CSV_PATH}")

    print(f"[1/3] Membaca {CSV_PATH} ...")
    rows = []
    seen_ids = set()
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter=CSV_DELIMITER):
            parsed = parse_row(row)
            # Skip duplicate IDs - keep first occurrence
            if parsed[0] not in seen_ids:
                rows.append(parsed)
                seen_ids.add(parsed[0])
    print(f"      {len(rows):,} baris ditemukan (duplikat dihilangkan)")

    print(f"[2/3] Koneksi ke SQLite ({DB_PATH}) ...")
    try:
        conn = get_conn()
    except sqlite3.Error as e:
        print(f"\n✗ Gagal koneksi:\n  {e}", file=sys.stderr)
        sys.exit(1)

    cur = conn.cursor()
    print("[3/3] Membuat tabel & insert data ...")
    create_table(conn)

    upsert_sql = f"""
        INSERT INTO {TABLE} (id,name,genre,artists,album,popularity,duration_ms,explicit)
        VALUES (?,?,?,?,?,?,?,?)
        ON CONFLICT (id) DO UPDATE SET
            name=excluded.name, genre=excluded.genre, artists=excluded.artists,
            album=excluded.album, popularity=excluded.popularity,
            duration_ms=excluded.duration_ms, explicit=excluded.explicit
    """
    CHUNK = 500
    for i in range(0, len(rows), CHUNK):
        cur.executemany(upsert_sql, rows[i:i+CHUNK])
        pct = min(i+CHUNK, len(rows))
        print(f"\r      {pct:,}/{len(rows):,} ({pct*100//len(rows)}%)", end="", flush=True)

    conn.commit()
    cur.close()
    conn.close()
    print(f"\n[OK] {len(rows):,} tracks berhasil diimpor ke SQLite")
    return len(rows)


if __name__ == "__main__":
    import_csv()
