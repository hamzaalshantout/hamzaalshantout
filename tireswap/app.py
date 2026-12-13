import os
import secrets
import sqlite3
from contextlib import closing
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from flask import Flask, abort, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("BOOKING_SECRET", secrets.token_hex(32))
app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_HTTPONLY=True)
DB = os.environ.get("BOOKING_DB", "bookings.sqlite3")
TORONTO = ZoneInfo("America/Toronto")
HOURS = range(8, 20)
RIMS = ("Yes", "No", "Not sure")
with closing(sqlite3.connect(DB)) as db, db:
    db.executescript("""
        CREATE TABLE IF NOT EXISTS bookings (
            ref TEXT PRIMARY KEY, day TEXT NOT NULL, hour INTEGER NOT NULL,
            name TEXT NOT NULL, email TEXT NOT NULL, vehicle TEXT NOT NULL,
            area TEXT NOT NULL, rims TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending approval'
        );
        CREATE UNIQUE INDEX IF NOT EXISTS active_slot ON bookings(day, hour)
        WHERE status IN ('Pending approval', 'Confirmed');
    """)

PAGE = """
<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} | TireSwap</title>
<style>
*{box-sizing:border-box}body{margin:0;font:1rem/1.5 system-ui;color:#151918;background:#f3f5f3}
header{background:#131915;color:white;padding:1rem max(6vw,1rem);border-bottom:4px solid #baf350}
main{max-width:720px;margin:2rem auto;padding:0 1rem}h1{line-height:1.15}a{color:#255623}
form,.card{background:white;border:1px solid #d5dcd6;padding:1.15rem;border-radius:14px;margin:1rem 0}
label{display:block;font-weight:620;margin:.7rem 0 .25rem}
input,select,button{font:inherit;padding:.65rem .8rem;border:1px solid #9daa9e;border-radius:8px;max-width:100%}
input,select{width:100%}button{background:#baf350;color:#151918;font-weight:700;cursor:pointer;margin-top:.85rem}
.error{color:#982222}.inline{display:inline-block;padding:0;margin:0;border:0}
</style>
<header><strong>TireSwap</strong> · Mississauga, ON</header>
<main><h1>{{ title }}</h1>""" 

def page(title, body, status=200, **values):
    return render_template_string(PAGE + body + "</main></html>", title=title, **values), status

def token():
    return session.setdefault("csrf", secrets.token_urlsafe(24))

def verify():
    if not secrets.compare_digest(session.get("csrf", "!"), request.form.get("csrf", "")):
        abort(403)

def label(hour):
    start = datetime(2000, 1, 1, hour)
    end = start + timedelta(hours=1)
    return f"{start.strftime('%I:%M %p').lstrip('0')} – {end.strftime('%I:%M %p').lstrip('0')}"

def open_hours(day):
    with closing(sqlite3.connect(DB)) as db:
        taken = {r[0] for r in db.execute("SELECT hour FROM bookings WHERE day=? AND status!='Declined'", (day.isoformat(),))}
    now = datetime.now(TORONTO)
    return [(hour, label(hour)) for hour in HOURS if hour not in taken and
            datetime(day.year, day.month, day.day, hour, tzinfo=TORONTO) > now]

@app.get("/")
def home():
    today = datetime.now(TORONTO).date()
    try:
        day = date.fromisoformat(request.args.get("day", today.isoformat()))
    except ValueError:
        abort(400)
    if day < today:
        return redirect(url_for("home"))
    return page("Book a tire swap", """
    <p>Open daily, 8 a.m. to 8 p.m. Toronto time. Requests are confirmed after approval.</p>
    <form method="get">
      <label for="day">Booking date</label><input id="day" name="day" type="date" min="{{ today }}" value="{{ day }}" required>
      <button>Show available times</button>
    </form>
    {% if slots %}
    <form method="post" action="{{ url_for('book') }}">
      <input type="hidden" name="csrf" value="{{ csrf }}"><input type="hidden" name="day" value="{{ day }}">
      <label for="hour">Available times on {{ day }}</label><select id="hour" name="hour" required>
        <option value="">Select one hour</option>{% for hour, text in slots %}<option value="{{ hour }}">{{ text }}</option>{% endfor %}
      </select>
      {% for key, text, kind in fields %}
      <label for="{{ key }}">{{ text }}</label><input id="{{ key }}" name="{{ key }}" type="{{ kind }}" maxlength="120" required>
      {% endfor %}
      <label for="rims">Are the tires already on rims?</label><select id="rims" name="rims" required>
        <option value="">Select an answer</option>{% for option in rims %}<option>{{ option }}</option>{% endfor %}
      </select>
      <button>Request booking</button>
    </form>
    {% else %}<p>No available slots for this date. Pick another day.</p>{% endif %}
    <p><a href="{{ url_for('owner') }}">Owner sign-in</a></p>
    """, today=today, day=day, slots=open_hours(day), csrf=token(), rims=RIMS,
        fields=[("name","Name","text"),("email","Email","email"),("vehicle","Vehicle year, make and model","text"),
                ("area","Neighbourhood or nearest intersection","text")])

@app.post("/book")
def book():
    verify()
    try:
        day = date.fromisoformat(request.form["day"])
        hour = int(request.form["hour"])
    except ValueError:
        abort(400)
    details = [request.form.get(key, "").strip() for key in ("name", "email", "vehicle", "area", "rims")]
    if any(not value or len(value)>120 for value in details) or "@" not in details[1] or details[-1] not in RIMS:
        abort(400)
    taken = """<p>That time is no longer available.</p><p><a href="{{ url_for('home', day=day) }}">Choose another time</a></p>"""
    if hour not in dict(open_hours(day)):
        return page("Choose another time", taken, 409, day=day)
    ref = secrets.token_urlsafe(24)
    try:
        with closing(sqlite3.connect(DB)) as db, db:
            db.execute("INSERT INTO bookings VALUES (?,?,?,?,?,?,?,?,'Pending approval')",
                       (ref, day.isoformat(), hour, *details))
    except sqlite3.IntegrityError:
        return page("Choose another time", taken, 409, day=day)
    return redirect(url_for("status", ref=ref), 303)

@app.get("/booking/<ref>")
def status(ref):
    with closing(sqlite3.connect(DB)) as db:
        result = db.execute("SELECT day,hour,status FROM bookings WHERE ref=?", (ref,)).fetchone()
    if not result:
        abort(404)
    day, hour, state = result
    return page("Booking status", """
    <div class="card"><strong>{{ state }}</strong><p>{{ day }} · {{ time }} (Toronto time)</p></div>
    <p>Save this page’s link to check for updates.</p>
    """, day=day, time=label(hour), state=state)

@app.route("/owner", methods=["GET", "POST"])
def owner():
    password = os.environ.get("BOOKING_OWNER_PASSWORD")
    if not password:
        return page("Owner access needs setup", "<p>Set BOOKING_OWNER_PASSWORD before using this page.</p>", 503)
    if request.method == "POST":
        verify()
        supplied = request.form.get("password", "").encode()
        if not secrets.compare_digest(password.encode(), supplied):
            return page("Sign-in failed", """<p><a href="{{ url_for('owner') }}">Try again</a></p>""", 401)
        session.clear()
        session["owner"] = True
        return redirect(url_for("owner"), 303)
    if not session.get("owner"):
        return page("Owner sign-in", """
        <form method="post"><input type="hidden" name="csrf" value="{{ csrf }}">
        <label for="password">Password</label><input type="password" id="password" name="password" required>
        <button>Sign in</button></form>""", csrf=token())
    with closing(sqlite3.connect(DB)) as db:
        rows = db.execute("SELECT * FROM bookings ORDER BY day,hour").fetchall()
    return page("Manage bookings", """
    <a href="{{ url_for('home') }}">Booking page</a>
    <form method="post" action="{{ url_for('sign_out') }}" class="inline"><input type="hidden" name="csrf" value="{{ csrf }}"><button>Sign out</button></form>
    {% for ref, day, hour, name, email, vehicle, area, rims, state in rows %}
    <div class="card"><strong>{{ day }} · {{ label(hour) }}</strong><p>{{ state }}<br>{{ name }} · {{ email }}<br>{{ vehicle }} · {{ area }}<br>On rims: {{ rims }}</p>
    {% if state == 'Pending approval' %}
    <form class="inline" method="post" action="{{ url_for('decision', ref=ref) }}">
    <input type="hidden" name="csrf" value="{{ csrf }}">
    <button name="decision" value="Confirmed">Approve</button> <button name="decision" value="Declined">Decline</button>
    </form>{% endif %}</div>
    {% else %}<p>No booking requests yet.</p>{% endfor %}
    """, csrf=token(), rows=rows, label=label)

@app.post("/owner/sign-out")
def sign_out():
    verify()
    session.clear()
    return redirect(url_for("owner"), 303)

@app.post("/owner/bookings/<ref>")
def decision(ref):
    if not session.get("owner"):
        abort(403)
    verify()
    new_status = request.form.get("decision")
    if new_status not in ("Confirmed", "Declined"):
        abort(400)
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("UPDATE bookings SET status=? WHERE ref=? AND status='Pending approval'", (new_status, ref))
    return redirect(url_for("owner"), 303)

if __name__ == "__main__":
    app.run()
