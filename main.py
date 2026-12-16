import os
import ssl
from contextlib import contextmanager
from urllib.parse import urlparse, parse_qs, unquote

import pg8000.dbapi
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, request, abort, jsonify


# -------------------------------- CONFIG --------------------------------
# Read the .env file that sits next to main.py (it holds DB_URL)
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

app= Flask(__name__)

# Each service has its own table. The booking forms send the service name,
# and this dict maps it to the matching table.
# (Table names can't be passed as %s parameters in SQL, so we only ever use
# names from this fixed dict, never text typed by the visitor.)
SERVICE_TABLES = {
    "extraction": "extraction_appointments",
    "orthodontics": "orthodontics_appointments",
    "whitening": "whitening_appointments",
}

# Values the booking forms are allowed to send
VALID_SERVICES = set(SERVICE_TABLES)
VALID_DAYS = {"monday", "tuesday", "wednesday", "thursday", "friday"}

# Bookable time slots, in order, with the label shown to the patient
TIME_LABELS = {
    "9": "09:00 AM",
    "10": "10:00 AM",
    "11": "11:00 AM",
    "12": "12:00 PM",
}
VALID_TIMES = set(TIME_LABELS)


# -------------------------------- DATABASE --------------------------------
# DB_URL is one connection string, for example:
#   postgresql://user:password@host:5432/dbname?sslmode=require
SSL_MODES = {"disable", "prefer", "require", "verify-ca", "verify-full"}


def parse_db_url(url):
    """Split the single DB_URL string into what pg8000 needs.

    Returns (connection keyword arguments, sslmode).
    """
    if not url:
        raise RuntimeError(
            "DB_URL is not set. Create a .env file next to main.py containing a line like:\n"
            "DB_URL=postgresql://user:password@host:5432/dbname"
        )

    parsed = urlparse(url.strip())
    if parsed.scheme not in ("postgresql", "postgres", "postgresql+pg8000"):
        raise RuntimeError("DB_URL must start with postgresql:// (or postgres://).")

    database = unquote(parsed.path.lstrip("/"))
    if not parsed.hostname or not database:
        raise RuntimeError("DB_URL needs a host and a database name: postgresql://user:password@host:5432/dbname")

    # Extra options after the "?" (for example sslmode=require). Unknown ones are ignored.
    options = {key: values[0] for key, values in parse_qs(parsed.query).items()}
    sslmode = options.get("sslmode", "disable")
    if sslmode not in SSL_MODES:
        raise RuntimeError(f"Unsupported sslmode '{sslmode}' in DB_URL. Use one of: {', '.join(sorted(SSL_MODES))}.")

    params = {
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
        "host": parsed.hostname,
        "port": parsed.port or 5432,
        "database": database,
    }
    return params, sslmode


DB_PARAMS, DB_SSLMODE = parse_db_url(os.environ.get("DB_URL"))


def make_ssl_context(sslmode):
    """SSL settings that match what the sslmode in DB_URL means in other PostgreSQL tools."""
    context = ssl.create_default_context()
    if sslmode in ("prefer", "require"):
        # Encrypted connection, but the server's certificate is not checked
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
    elif sslmode == "verify-ca":
        context.check_hostname = False   # certificate is checked, host name is not
    return context                       # verify-full: certificate and host name are checked


def connect():
    if DB_SSLMODE == "disable":
        return pg8000.dbapi.connect(**DB_PARAMS, timeout=15)
    try:
        return pg8000.dbapi.connect(**DB_PARAMS, ssl_context=make_ssl_context(DB_SSLMODE), timeout=15)
    except pg8000.dbapi.InterfaceError:
        if DB_SSLMODE != "prefer":
            raise
        # "prefer" means: use SSL if the server has it, otherwise connect without
        return pg8000.dbapi.connect(**DB_PARAMS, timeout=15)


@contextmanager
def get_db():
    """Open a connection; save the changes if the block succeeds, undo them if it fails."""
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create one appointments table per service if they don't exist yet."""
    with get_db() as conn:
        cur = conn.cursor()
        for table in SERVICE_TABLES.values():
            # UNIQUE (day, time) means the database itself refuses a second booking
            # of the same slot, even if two people submit at the same moment.
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {table} (
                    id         SERIAL PRIMARY KEY,
                    name       TEXT NOT NULL,
                    email      TEXT NOT NULL,
                    day        TEXT NOT NULL,
                    time       TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                    UNIQUE (day, time)
                )
                """
            )


init_db()


def is_unique_violation(error):
    """True if PostgreSQL refused a row because it breaks a UNIQUE rule (error code 23505).

    pg8000 puts the server's error details in a dict as the first argument.
    """
    details = error.args[0] if error.args else None
    return isinstance(details, dict) and details.get("C") == "23505"


def get_taken_times(conn, service, day):
    """Return the set of time slots already booked for this service on this day."""
    table = SERVICE_TABLES[service]  # service must already be validated
    cur = conn.cursor()
    cur.execute(f"SELECT time FROM {table} WHERE day = %s", (day,))
    return {row[0] for row in cur.fetchall()}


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

@app.route("/available_times/<service>/<day>")
def available_times(service, day):
    """Free time slots for a service on a day, as JSON. The booking forms call this."""
    if service not in VALID_SERVICES or day not in VALID_DAYS:
        abort(404)

    with get_db() as conn:
        taken = get_taken_times(conn, service, day)

    return jsonify(
        [
            {"value": value, "label": label}
            for value, label in TIME_LABELS.items()
            if value not in taken
        ]
    )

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

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute(
                f"INSERT INTO {table} (name, email, day, time) VALUES (%s, %s, %s, %s)",
                (name, email, day, time),
            )
    except pg8000.dbapi.DatabaseError as error:
        if is_unique_violation(error):
            # The form only offers free times, but someone else may have booked this slot
            # after the page loaded. The UNIQUE (day, time) rule in the table caught it.
            abort(409, "Sorry, that time was just booked. Please pick another time.")
        raise  # any other database problem is a real error

    return redirect(url_for("home"))

# ----------------------------------------------------------------------------------------------
if __name__=="__main__":
    app.run(debug=True)


# TODO: 8. patient get reminder 30 min before appointment
# TODO: 9. submission leads to thank you