"""Base SQLite et règles métier (docs/modele_de_donnees.md et parcours_utilisateur.md)."""
import os
import sqlite3
import threading
import time

FRIDGES = 3
SLOTS = 3
# température affichée = brute * gain + offset (simulation de démo, à valider en équipe)
TEMP_GAIN = float(os.getenv("TEMP_GAIN", "1"))
TEMP_OFFSET = float(os.getenv("TEMP_OFFSET", "17"))
TEMP_ALERT = float(os.getenv("TEMP_ALERT", "70"))
TEMP_REARM = float(os.getenv("TEMP_REARM", "65"))
BATTERY_LOW = 20
OFFLINE_AFTER = 15  # secondes sans message
GUIDE_MAX = 30

SCHEMA = """
CREATE TABLE IF NOT EXISTS fridges(id INTEGER PRIMARY KEY, name TEXT, online INTEGER DEFAULT 0,
  battery INTEGER, temp_raw REAL, temp REAL, thermal TEXT DEFAULT 'unavailable', last_seen REAL);
CREATE TABLE IF NOT EXISTS slots(fridge_id INTEGER, slot INTEGER, status TEXT DEFAULT 'unknown',
  PRIMARY KEY(fridge_id, slot));
CREATE TABLE IF NOT EXISTS bins(uid TEXT PRIMARY KEY, name TEXT, fridge_id INTEGER, slot INTEGER);
CREATE TABLE IF NOT EXISTS readings(fridge_id INTEGER, raw REAL, temp REAL, status TEXT, at REAL);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, type TEXT, fridge_id INTEGER, slot INTEGER,
  uid TEXT, at REAL);
CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY, fridge_id INTEGER, type TEXT, at REAL,
  resolved_at REAL);
"""


class Store:
    def __init__(self, path, send=lambda cmd: None):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.send = send  # envoie une commande à la passerelle
        self.guides = {}  # (frigo, tiroir) -> heure de fin
        self.db.executescript(SCHEMA)
        for f in range(1, FRIDGES + 1):
            self.db.execute("INSERT OR IGNORE INTO fridges(id, name) VALUES(?, ?)", (f, f"Frigo {f}"))
            for s in range(1, SLOTS + 1):
                self.db.execute("INSERT OR IGNORE INTO slots(fridge_id, slot) VALUES(?, ?)", (f, s))
        self.db.commit()

    def rows(self, sql, *args):
        with self.lock:
            return [dict(r) for r in self.db.execute(sql, args)]

    def event(self, kind, fridge, slot=None, uid=None, now=None):
        self.db.execute("INSERT INTO events(type, fridge_id, slot, uid, at) VALUES(?,?,?,?,?)",
                        (kind, fridge, slot, uid, now or time.time()))

    def alert(self, fridge, kind, active, now):
        """Crée ou résout une alerte, seulement quand l'état change."""
        current = self.db.execute(
            "SELECT id FROM alerts WHERE fridge_id=? AND type=? AND resolved_at IS NULL",
            (fridge, kind)).fetchone()
        if active and not current:
            self.db.execute("INSERT INTO alerts(fridge_id, type, at) VALUES(?,?,?)", (fridge, kind, now))
            self.event(f"alerte {kind}", fridge, now=now)
        elif not active and current:
            self.db.execute("UPDATE alerts SET resolved_at=? WHERE id=?", (now, current["id"]))
            self.event(f"fin alerte {kind}", fridge, now=now)

    def state(self, msg, now=None):
        """Message 'state' d'un frigo : heartbeat, batterie, température et tiroirs."""
        now = now or time.time()
        f = msg["fridge"]
        with self.lock, self.db:
            old = self.db.execute("SELECT * FROM fridges WHERE id=?", (f,)).fetchone()
            if not old:
                return
            if not old["online"]:
                self.event("connexion", f, now=now)
            self.alert(f, "hors ligne", False, now)
            self._temperature(f, msg.get("temp"), old["thermal"], now)
            battery = msg.get("battery")
            self.db.execute("UPDATE fridges SET online=1, battery=?, last_seen=? WHERE id=?",
                            (battery, now, f))
            if battery is not None:
                self.alert(f, "batterie faible", battery < BATTERY_LOW, now)
            for s in msg.get("slots", []):
                self._slot(f, s["slot"], s.get("present"), s.get("uid"), now)
            slots = [r["status"] for r in self.db.execute("SELECT status FROM slots WHERE fridge_id=?", (f,))]
            self.alert(f, "plein", slots.count("occupied") == SLOTS, now)
            self.alert(f, "anomalie tiroir", "anomaly" in slots, now)

    def _temperature(self, f, raw, previous, now):
        valid = isinstance(raw, (int, float)) and -40 <= raw <= 125
        temp = raw * TEMP_GAIN + TEMP_OFFSET if valid else None
        if not valid:
            status = "unavailable"
        elif temp > TEMP_ALERT or (previous == "critical" and temp >= TEMP_REARM):
            status = "critical"
        else:
            status = "normal"
        self.db.execute("UPDATE fridges SET temp_raw=?, temp=?, thermal=? WHERE id=?",
                        (raw if valid else None, temp, status, f))
        self.db.execute("INSERT INTO readings VALUES(?,?,?,?,?)", (f, raw if valid else None, temp, status, now))
        self.alert(f, "capteur température", not valid, now)
        # une perte de capteur ne doit pas faire disparaître une alerte incendie
        if valid:
            self.alert(f, "incendie", status == "critical", now)
        if status == "critical":
            for key in [k for k in self.guides if k[0] == f]:
                self.stop_guide(*key)

    def _slot(self, f, slot, present, uid, now):
        row = self.db.execute("SELECT status FROM slots WHERE fridge_id=? AND slot=?", (f, slot)).fetchone()
        if not row:
            return
        # présence et RFID doivent être d'accord
        if present and uid:
            status = "occupied"
        elif not present and not uid:
            status = "empty"
        else:
            status = "anomaly"
        self.db.execute("UPDATE slots SET status=? WHERE fridge_id=? AND slot=?", (status, f, slot))
        if status == "anomaly":
            return
        old = self.db.execute("SELECT uid FROM bins WHERE fridge_id=? AND slot=?", (f, slot)).fetchone()
        if old and old["uid"] != uid:
            self.db.execute("UPDATE bins SET fridge_id=NULL, slot=NULL WHERE uid=?", (old["uid"],))
            self.event("retrait", f, slot, old["uid"], now)
            self.stop_guide(f, slot)
        if uid and (not old or old["uid"] != uid):
            self.db.execute("INSERT OR IGNORE INTO bins(uid, name) VALUES(?, ?)", (uid, f"Bac {uid}"))
            self.db.execute("UPDATE bins SET fridge_id=?, slot=? WHERE uid=?", (f, slot, uid))
            self.event("ajout", f, slot, uid, now)

    def locate(self, uid, now=None):
        now = now or time.time()
        with self.lock, self.db:
            b = self.db.execute(
                "SELECT b.*, f.online, f.thermal FROM bins b JOIN fridges f ON f.id=b.fridge_id WHERE uid=?",
                (uid,)).fetchone()
            if not b:
                return "Ce bac n'est pas stocké."
            if not b["online"]:
                return "Frigo hors ligne."
            if b["thermal"] == "critical":
                return "Guidage bloqué : alerte incendie."
            self.send({"type": "locate", "fridge": b["fridge_id"], "slot": b["slot"], "on": True})
            self.guides[(b["fridge_id"], b["slot"])] = now + GUIDE_MAX
            self.event("guidage", b["fridge_id"], b["slot"], uid, now)

    def stop_guide(self, f, slot):
        if self.guides.pop((f, slot), None):
            self.send({"type": "locate", "fridge": f, "slot": slot, "on": False})

    def tick(self, now=None):
        """À appeler chaque seconde : fin des guidages et frigos hors ligne."""
        now = now or time.time()
        with self.lock, self.db:
            for key, end in list(self.guides.items()):
                if now >= end:
                    self.stop_guide(*key)
            lost = self.db.execute("SELECT id FROM fridges WHERE online=1 AND last_seen<?",
                                   (now - OFFLINE_AFTER,)).fetchall()
            for r in lost:
                self.db.execute("UPDATE fridges SET online=0 WHERE id=?", (r["id"],))
                self.event("déconnexion", r["id"], now=now)
                self.alert(r["id"], "hors ligne", True, now)

    def overview(self):
        with self.lock:
            fridges = self.rows("SELECT * FROM fridges ORDER BY id")
            for f in fridges:
                f["slots"] = self.rows(
                    "SELECT s.slot, s.status, b.uid, b.name FROM slots s LEFT JOIN bins b "
                    "ON b.fridge_id=s.fridge_id AND b.slot=s.slot WHERE s.fridge_id=? ORDER BY s.slot", f["id"])
                known = f["online"] and all(s["status"] in ("empty", "occupied") for s in f["slots"])
                f["partial"] = not known
                f["fill"] = round(100 * sum(s["status"] == "occupied" for s in f["slots"]) / SLOTS)
            # les frigos hors ligne ne sont pas comptés comme vides
            known = [s for f in fridges if f["online"] for s in f["slots"] if s["status"] in ("empty", "occupied")]
            fill = round(100 * sum(s["status"] == "occupied" for s in known) / len(known)) if known else None
            return {"fridges": fridges, "fill": fill, "partial": len(known) < FRIDGES * SLOTS}
