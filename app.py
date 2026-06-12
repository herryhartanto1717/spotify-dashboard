# ============================================================
#  app.py — Flask Backend Spotify Analytics Dashboard
#  Database: SQLite (spotify.db)
#
#  Setup:
#    1. pip install -r requirements.txt
#    2. python import_csv.py   (import data CSV ke SQLite)
#    3. python app.py
#
#  Buka: http://localhost:5000
# ============================================================

from flask import Flask, jsonify, request, send_from_directory
import os
import query_manager as qm

app = Flask(__name__)

# ── API Endpoints ──────────────────────────────────────────

@app.route("/api/kpi")
def api_kpi():
    return jsonify(qm.get_kpi_summary())

@app.route("/api/top_tracks")
def api_top_tracks():
    return jsonify(qm.get_top_tracks())

@app.route("/api/genre_popularity")
def api_genre_popularity():
    return jsonify(qm.get_genre_popularity())

@app.route("/api/genre_count")
def api_genre_count():
    return jsonify(qm.get_genre_count())

@app.route("/api/explicit_split")
def api_explicit_split():
    return jsonify(qm.get_explicit_split())

@app.route("/api/pop_distribution")
def api_pop_distribution():
    return jsonify(qm.get_popularity_distribution())

@app.route("/api/genre_duration")
def api_genre_duration():
    return jsonify(qm.get_genre_duration())

@app.route("/api/top_artists")
def api_top_artists():
    return jsonify(qm.get_top_artists())

@app.route("/api/top_artists_pop")
def api_top_artists_pop():
    return jsonify(qm.get_top_artists_by_pop())

@app.route("/api/explicit_by_genre")
def api_explicit_by_genre():
    return jsonify(qm.get_explicit_by_genre())

@app.route("/api/genre_bubble")
def api_genre_bubble():
    return jsonify(qm.get_genre_bubble())

@app.route("/api/duration_buckets")
def api_duration_buckets():
    return jsonify(qm.get_duration_buckets())

@app.route("/api/explicit_vs_clean_genre")
def api_explicit_vs_clean_genre():
    return jsonify(qm.get_explicit_vs_clean_by_genre())

@app.route("/api/pop_heatmap")
def api_pop_heatmap():
    return jsonify(qm.get_popularity_heatmap())

@app.route("/api/genre_zero_pop")
def api_genre_zero_pop():
    return jsonify(qm.get_genre_zero_pop())

@app.route("/api/top_albums")
def api_top_albums():
    return jsonify(qm.get_top_albums())

@app.route("/api/longest_tracks")
def api_longest_tracks():
    return jsonify(qm.get_longest_tracks())

@app.route("/api/multi_genre_artists")
def api_multi_genre_artists():
    return jsonify(qm.get_multi_genre_artists())

@app.route("/api/scatter_explicit_pop")
def api_scatter_explicit_pop():
    return jsonify(qm.get_scatter_explicit_pop())

@app.route("/api/genre_diversity")
def api_genre_diversity():
    return jsonify(qm.get_genre_diversity())

@app.route("/api/scatter_dur_pop")
def api_scatter_dur_pop():
    return jsonify(qm.get_scatter_dur_pop())

@app.route("/api/tracks")
def api_tracks():
    page     = int(request.args.get("page",   1))
    per_page = int(request.args.get("limit",  20))
    genre    = request.args.get("genre",  "")
    search   = request.args.get("search", "")
    return jsonify(qm.get_tracks_paged(page, per_page, genre, search))

@app.route("/api/genres")
def api_genres():
    return jsonify(qm.get_all_genres())

# ── Serve Dashboard ────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory(
        os.path.dirname(os.path.abspath(__file__)),
        "dashboard.html"
    )

# ── Run ────────────────────────────────────────────────────
if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, port=port, host="0.0.0.0")