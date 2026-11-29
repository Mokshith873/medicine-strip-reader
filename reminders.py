"""Saved medicines + daily reminder times (SQLite file: medicines.db)."""
import os
import re
import sqlite3
from datetime import datetime

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "medicines.db")


def _conn():
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS meds(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL, expiry TEXT, times TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS taken(
                    med_id INTEGER, day TEXT, time TEXT,
                    PRIMARY KEY(med_id, day, time))""")
    return c


def parse_times(text):
    """'8:00, 20:30' -> ['08:00', '20:30'] ; returns None if any part is invalid."""
    out = []
    for part in text.replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        m = re.fullmatch(r"(\d{1,2}):(\d{2})", part)
        if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
            return None
        out.append(f"{int(m.group(1)):02d}:{m.group(2)}")
    return sorted(set(out)) or None


def add_med(name, expiry, times):
    with _conn() as c:
        c.execute("INSERT INTO meds(name, expiry, times) VALUES (?,?,?)",
                  (name, expiry, ",".join(times)))


def list_meds():
    with _conn() as c:
        return [(i, n, e, t.split(",")) for i, n, e, t in
                c.execute("SELECT id, name, expiry, times FROM meds ORDER BY id")]


def delete_med(med_id):
    with _conn() as c:
        c.execute("DELETE FROM meds WHERE id=?", (med_id,))
        c.execute("DELETE FROM taken WHERE med_id=?", (med_id,))


def mark_taken(med_id, time_str, day=None):
    day = day or datetime.now().strftime("%Y-%m-%d")
    with _conn() as c:
        c.execute("INSERT OR IGNORE INTO taken VALUES (?,?,?)", (med_id, day, time_str))


def due_now(now=None):
    """Doses whose time has passed today and are not marked taken: [(id, name, 'HH:MM')]."""
    now = now or datetime.now()
    day, hm = now.strftime("%Y-%m-%d"), now.strftime("%H:%M")
    due = []
    with _conn() as c:
        done = {(i, t) for i, t in c.execute("SELECT med_id, time FROM taken WHERE day=?", (day,))}
        for i, name, _exp, times in c.execute("SELECT id, name, expiry, times FROM meds"):
            for t in times.split(","):
                if t <= hm and (i, t) not in done:
                    due.append((i, name, t))
    return sorted(due, key=lambda d: d[2])
