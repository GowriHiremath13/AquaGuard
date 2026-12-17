
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime
import uuid

app = Flask(__name__)

DATABASE = "database/aquaguard.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id TEXT UNIQUE,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/report", methods=["GET", "POST"])
def report():
    if request.method == "POST":

        location = request.form.get("location")
        description = request.form.get("description")
        severity = request.form.get("severity")

        if not location or not description or severity not in ["Low", "Medium", "High"]:
            return "Please provide valid complaint details.", 400

        complaint_id = "AQ-" + uuid.uuid4().hex[:8].upper()

        conn = get_db()

        conn.execute("""
            INSERT INTO complaints
            (complaint_id, location, description, severity, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            complaint_id,
            location,
            description,
            severity,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

        conn.commit()
        conn.close()

        return render_template(
            "success.html",
            complaint_id=complaint_id
        )

    return render_template("report.html")


@app.route("/track", methods=["GET", "POST"])
def track():
    complaint = None

    if request.method == "POST":
        complaint_id = request.form.get("complaint_id", "").strip()

        conn = get_db()
        complaint = conn.execute(
            "SELECT * FROM complaints WHERE complaint_id = ?",
            (complaint_id,)
        ).fetchone()
        conn.close()

    return render_template("track.html", complaint=complaint)


@app.route("/dashboard")
def dashboard():
    conn = get_db()

    complaints = conn.execute(
        "SELECT * FROM complaints ORDER BY id DESC"
    ).fetchall()

    total = len(complaints)
    resolved = sum(c["status"] == "Resolved" for c in complaints)
    pending = total - resolved

    conn.close()

    return render_template(
        "dashboard.html",
        complaints=complaints,
        total=total,
        resolved=resolved,
        pending=pending
    )


@app.route("/update/<int:complaint_id>", methods=["POST"])
def update_status(complaint_id):
    status = request.form.get("status")

    if status not in ["Pending", "In Progress", "Resolved"]:
        return "Invalid status", 400

    conn = get_db()
    conn.execute(
        "UPDATE complaints SET status = ? WHERE id = ?",
        (status, complaint_id)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000, debug=True)
