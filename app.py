import json
import urllib.request
import urllib.error
import hmac
import os
import secrets
import sqlite3
import uuid

from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)


# ==================================================
# 1. APPLICATION CONFIGURATION
# ==================================================

app = Flask(__name__)

app.config["SECRET_KEY"] = (
    os.environ.get("AQUAGUARD_SECRET_KEY")
    or secrets.token_hex(32)
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False
app.config["SESSION_COOKIE_NAME"] = "aquaguard_admin_session"
app.config["SESSION_PERMANENT"] = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")

os.makedirs(DATABASE_DIR, exist_ok=True)

DATABASE = os.path.join(DATABASE_DIR, "aquaguard.db")
def send_slack_notification(complaint_id, location, description, severity):
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")

    if not webhook_url:
        print("Slack webhook is not configured.")
        return

    message = {
        "text": (
            "💧 *New AquaGuard Complaint!*\n\n"
            f"*Complaint ID:* {complaint_id}\n"
            f"*Location:* {location}\n"
            f"*Severity:* {severity}\n"
            f"*Description:* {description[:500]}\n"
            "*Status:* Pending"
        )
    }

    data = json.dumps(message).encode("utf-8")

    req = urllib.request.Request(
        webhook_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            print("Slack notification sent:", response.status)

    except (urllib.error.URLError, TimeoutError) as error:
        print("Slack notification failed:", error)
# New token on every application startup.
# Existing administrator sessions become invalid after restart.
APP_SESSION_TOKEN = secrets.token_hex(32)

def send_status_update_notification(complaint_id, location, severity, status):

    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")

    if not webhook_url:
        print("Slack webhook is not configured.")
        return

    message = {
        "text": (
            "🔔 *AquaGuard Complaint Status Updated!*\n\n"
            f"*Complaint ID:* {complaint_id}\n"
            f"*Location:* {location}\n"
            f"*Severity:* {severity}\n"
            f"*New Status:* {status}"
        )
    }

    data = json.dumps(message).encode("utf-8")

    req = urllib.request.Request(
        webhook_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            print("Slack status notification sent:", response.status)

    except (urllib.error.URLError, TimeoutError) as error:
        print("Slack status notification failed:", error)
def get_admin_password():
    return os.environ.get("AQUAGUARD_ADMIN_PASSWORD")


# ==================================================
# 2. ADMIN AUTHENTICATION
# ==================================================

def admin_required(view):

    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))

        # Reject sessions created before the latest app startup.
        if not hmac.compare_digest(
            str(session.get("app_token", "")),
            APP_SESSION_TOKEN
        ):
            session.clear()
            return redirect(url_for("admin_login"))

        return view(*args, **kwargs)

    return wrapped_view


# ==================================================
# 3. DATABASE CONNECTION
# ==================================================

def get_db():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


def initialize_database():

    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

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


# ==================================================
# 4. HOME PAGE
# ==================================================

@app.route("/")
def home():

    return render_template("index.html")


# ==================================================
# 5. CITIZEN: REPORT WATER LEAKAGE
# ==================================================

@app.route("/report", methods=["GET", "POST"])
def report():

    if request.method == "POST":

        location = request.form.get(
            "location", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        severity = request.form.get("severity")

        if (
            not location
            or not description
            or severity not in ["Low", "Medium", "High"]
        ):
            return "Please provide valid complaint details.", 400

        complaint_id = (
            "AQ-" + uuid.uuid4().hex[:8].upper()
        )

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

        # Send notification to Slack
        print("DEBUG: Calling Slack notification...")

        send_slack_notification(
            complaint_id,
            location,
            description,
            severity
        )

        return render_template(
            "success.html",
            complaint_id=complaint_id
        )

    return render_template("report.html")


# ==================================================
# 6. CITIZEN: TRACK COMPLAINT
# ==================================================

@app.route("/track", methods=["GET", "POST"])
def track():

    complaint = None

    if request.method == "POST":

        complaint_id = request.form.get(
            "complaint_id", ""
        ).strip()

        conn = get_db()

        complaint = conn.execute(
            "SELECT * FROM complaints WHERE complaint_id = ?",
            (complaint_id,)
        ).fetchone()

        conn.close()

    return render_template(
        "track.html",
        complaint=complaint
    )


# ==================================================
# 7. ADMIN: LOGIN
# ==================================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if session.get("is_admin"):

        if hmac.compare_digest(
            str(session.get("app_token", "")),
            APP_SESSION_TOKEN
        ):
            return redirect(url_for("dashboard"))

        session.clear()

    if request.method == "POST":

        submitted_password = request.form.get(
            "password", ""
        )

        admin_password = get_admin_password()

        print(
            "ADMIN PASSWORD CONFIGURED:",
            bool(admin_password)
        )

        if not admin_password:

            return (
                "Admin login is not configured. "
                "Set AQUAGUARD_ADMIN_PASSWORD "
                "in the application environment.",
                503
            )

        if hmac.compare_digest(
            submitted_password,
            admin_password
        ):

            session.clear()

            session.permanent = False

            session["is_admin"] = True

            session["app_token"] = APP_SESSION_TOKEN

            return redirect(url_for("dashboard"))

        flash(
            "Incorrect administrator password. Please try again.",
            "error"
        )

    return render_template("login.html")


# ==================================================
# 8. ADMIN: LOGOUT
# ==================================================

@app.route("/admin/logout", methods=["POST"])
@admin_required
def admin_logout():

    session.clear()

    return redirect(url_for("admin_login"))


# ==================================================
# 9. ADMIN: DASHBOARD
# ==================================================

@app.route("/dashboard")
@admin_required
def dashboard():

    conn = get_db()

    complaints = conn.execute(
        "SELECT * FROM complaints ORDER BY id DESC"
    ).fetchall()

    total = len(complaints)

    resolved = sum(
        complaint["status"] == "Resolved"
        for complaint in complaints
    )

    pending = total - resolved

    conn.close()

    return render_template(
        "dashboard.html",
        complaints=complaints,
        total=total,
        resolved=resolved,
        pending=pending
    )


# ==================================================
# 10. ADMIN: UPDATE COMPLAINT STATUS
# ==================================================

@app.route("/update/<int:complaint_id>", methods=["POST"])
@admin_required
def update_status(complaint_id):

    status = request.form.get("status")

    if status not in [
        "Pending",
        "In Progress",
        "Resolved"
    ]:
        return "Invalid status", 400

    conn = get_db()

    # Get complaint details before updating
    complaint = conn.execute(
        "SELECT complaint_id, location, severity FROM complaints WHERE id = ?",
        (complaint_id,)
    ).fetchone()

    if complaint is None:
        conn.close()
        return "Complaint not found", 404

    # Update complaint status
    conn.execute(
        "UPDATE complaints SET status = ? WHERE id = ?",
        (status, complaint_id)
    )

    conn.commit()
    conn.close()

    # Notify Slack about the status change
    send_status_update_notification(
        complaint["complaint_id"],
        complaint["location"],
        complaint["severity"],
        status
    )

    return redirect(url_for("dashboard"))



# ==================================================
# 11. APPLICATION START
# ==================================================

if __name__ == "__main__":

    initialize_database()

    print("-----------------------------------")
    print("AquaGuard Application Starting")
    print("Admin Password Configured:", bool(get_admin_password()))
    print("Previous Admin Sessions Invalidated")
    print("-----------------------------------")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
