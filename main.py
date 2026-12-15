import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, render_template, redirect, url_for, request, abort


# -------------------------------- CONFIG --------------------------------
app= Flask(__name__)

# SQLite database file, stored next to main.py
DB_PATH = os.path.join(app.root_path, "appointments.db")

# Each service has its own table. The booking forms send the service name,
# and this dict maps it to the matching table.
# (Table names can't be passed as "?" parameters in SQL, so we only ever use
# names from this fixed dict, never text typed by the visitor.)
SERVICE_TABLES = {
    "extraction": "ExtractionAppointments",
    "orthodontics": "OrthodonticsAppointments",
    "whitening": "WhiteningAppointments",
}

# Values the booking forms are allowed to send
VALID_SERVICES = set(SERVICE_TABLES)
VALID_DAYS = {"monday", "tuesday", "wednesday", "thursday", "friday"}
VALID_TIMES = {"9", "10", "11", "12"}


# -------------------------------- DATABASE --------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create one appointments table per service if they don't exist yet."""
    with get_db() as conn:
        for table in SERVICE_TABLES.values():
            conn.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {table} (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    name       TEXT NOT NULL,
                    email      TEXT NOT NULL,
                    day        TEXT NOT NULL,
                    time       TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )


init_db()


# -------------------------------- ROUTES --------------------------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/extraction")
def extraction():
    return render_template("extraction.html")

@app.route("/orthodontics")
def orthodontics():
    return render_template("orthodontics.html")

@app.route("/whitening")
def whitening():
    return render_template("whitening.html")

@app.route("/ext_booking")
def ext_booking():
    return render_template("ext_booking.html")

@app.route("/ortho_booking")
def ortho_booking():
    return render_template("ortho_booking.html")

@app.route("/whi_booking")
def whi_booking():
    return render_template("whi_booking.html")

@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    service = request.form.get("service", "").strip()
    day = request.form.get("day", "").strip()
    time = request.form.get("time", "").strip()

    # The HTML "required" attributes are easy to bypass, so check again here
    if not name or not email:
        abort(400, "Name and email are required.")
    if service not in VALID_SERVICES or day not in VALID_DAYS or time not in VALID_TIMES:
        abort(400, "Invalid service, day or time.")

    # Pick the table for this service (safe: service was validated above)
    table = SERVICE_TABLES[service]

    with get_db() as conn:
        conn.execute(
            f"INSERT INTO {table} (name, email, day, time, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (name, email, day, time, datetime.now(timezone.utc).isoformat()),
        )

    return redirect(url_for("home"))

# ----------------------------------------------------------------------------------------------
if __name__=="__main__":
    app.run(debug=True)


# TODO: 5. book button checks google calendar for available hours
# TODO: 6. available hours rendered in appointment form
# TODO: 8. patient get reminder 30 min before appointment
# TODO: 9. submission leads to thank you