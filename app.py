import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_NAME = "notes.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/notes", methods=["GET"])
def get_notes():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT id, content, created_at FROM notes ORDER BY id DESC")
        notes = [dict(row) for row in cursor.fetchall()]
    return jsonify(notes)

@app.route("/api/notes", methods=["POST"])
def add_note():
    data = request.get_json()
    content = data.get("content", "").strip() if data else ""

    if not content:
        return jsonify({"error": "Note content cannot be empty"}), 400

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("INSERT INTO notes (content) VALUES (?)", (content,))
        note_id = cursor.lastrowid
        conn.row_factory = sqlite3.Row
        new_note = dict(conn.execute(
            "SELECT id, content, created_at FROM notes WHERE id = ?", (note_id,)
        ).fetchone())

    return jsonify(new_note), 201

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
