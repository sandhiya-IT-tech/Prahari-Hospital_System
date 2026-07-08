"""
Prahari — Flask + SQLite backend

Provides a single generic key/value storage API that the frontend
(templates/index.html) already talks to:

    GET    /api/storage/<key>   -> 200 {"key": ..., "value": ...}  or 404 if missing
    PUT    /api/storage/<key>   -> body {"value": ...}, upserts the row
    DELETE /api/storage/<key>   -> deletes the row (204)

The database (prahari.db) starts completely empty. Nothing is pre-seeded.
The very first time the frontend asks for a key that doesn't exist yet, it
gets a 404 and treats that module as empty — no demo/sample rows get
written until the user actually adds something through the UI (patients,
stock items, beds, staff, etc). From that point on, every add/edit/delete
in the app is persisted here, in prahari.db, and will still be there the
next time the app is opened.
"""

import json
import os
import sqlite3
from flask import Flask, g, jsonify, request, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "prahari.db")

app = Flask(__name__)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the storage table if it doesn't exist yet. Never inserts any
    rows — the table (and therefore the whole app's data) starts empty."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS storage (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------- frontend
@app.route("/")
def index():
    return render_template("index.html")


# ------------------------------------------------------------- storage API
@app.route("/api/storage/<path:key>", methods=["GET"])
def storage_get(key):
    db = get_db()
    row = db.execute("SELECT value FROM storage WHERE key = ?", (key,)).fetchone()
    if row is None:
        return jsonify({"error": "not found"}), 404
    return jsonify({"key": key, "value": json.loads(row["value"])})


@app.route("/api/storage/<path:key>", methods=["PUT"])
def storage_put(key):
    body = request.get_json(silent=True) or {}
    if "value" not in body:
        return jsonify({"error": "missing 'value' in request body"}), 400
    value_json = json.dumps(body["value"])
    db = get_db()
    db.execute(
        """
        INSERT INTO storage (key, value) VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        (key, value_json),
    )
    db.commit()
    return jsonify({"key": key, "value": body["value"]})


@app.route("/api/storage/<path:key>", methods=["DELETE"])
def storage_delete(key):
    db = get_db()
    db.execute("DELETE FROM storage WHERE key = ?", (key,))
    db.commit()
    return "", 204


# --------------------------------------------------------------- utilities
@app.route("/api/storage", methods=["GET"])
def storage_list():
    """Handy for debugging: lists every key currently stored (not used by
    the frontend, but useful to confirm the DB is empty / see what's in it)."""
    db = get_db()
    rows = db.execute("SELECT key FROM storage ORDER BY key").fetchall()
    return jsonify({"keys": [r["key"] for r in rows]})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
