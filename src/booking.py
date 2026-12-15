"""Arabic appointment booking core: providers, services, slots, conflict-safe bookings.

Stdlib only (sqlite3). A booking occupies [start, start+duration); overlapping
active bookings for the same provider are rejected inside one transaction.
"""
import sqlite3
from datetime import date, datetime, time, timedelta

SCHEMA = """
CREATE TABLE IF NOT EXISTS providers(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL,
  work_start TEXT NOT NULL DEFAULT '09:00', work_end TEXT NOT NULL DEFAULT '17:00',
  slot_minutes INTEGER NOT NULL DEFAULT 30, days_off TEXT NOT NULL DEFAULT '4');
CREATE TABLE IF NOT EXISTS services(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, duration_min INTEGER NOT NULL, price REAL NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS bookings(
  id INTEGER PRIMARY KEY, provider_id INTEGER NOT NULL, service_id INTEGER NOT NULL,
  customer TEXT NOT NULL, phone TEXT NOT NULL DEFAULT '',
  start TEXT NOT NULL, end TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'active');
"""


class BookingError(Exception):
    pass


class BookingSystem:
    def __init__(self, db_path=":memory:"):
        self.db = sqlite3.connect(db_path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def add_provider(self, name, work_start="09:00", work_end="17:00", slot_minutes=30, days_off="4"):
        cur = self.db.execute(
            "INSERT INTO providers(name,work_start,work_end,slot_minutes,days_off) VALUES(?,?,?,?,?)",
            (name, work_start, work_end, slot_minutes, days_off))
        self.db.commit()
        return cur.lastrowid

    def add_service(self, name, duration_min, price=0):
        if duration_min <= 0:
            raise BookingError("duration must be positive")
        cur = self.db.execute("INSERT INTO services(name,duration_min,price) VALUES(?,?,?)",
                              (name, duration_min, price))
        self.db.commit()
        return cur.lastrowid

    def _provider(self, pid):
        row = self.db.execute("SELECT * FROM providers WHERE id=?", (pid,)).fetchone()
        if not row:
            raise BookingError("provider not found")
        return row

    def _service(self, sid):
        row = self.db.execute("SELECT * FROM services WHERE id=?", (sid,)).fetchone()
        if not row:
            raise BookingError("service not found")
        return row

    def _busy(self, pid, day):
        rows = self.db.execute(
            "SELECT start,end FROM bookings WHERE provider_id=? AND status='active' AND date(start)=?",
            (pid, day.isoformat())).fetchall()
        return [(datetime.fromisoformat(r["start"]), datetime.fromisoformat(r["end"])) for r in rows]

    def available_slots(self, provider_id, service_id, day):
        """Return list of 'HH:MM' start times that fit the service without overlap."""
        p, s = self._provider(provider_id), self._service(service_id)
        if str(day.weekday()) in p["days_off"].split(","):
            return []
        start = datetime.combine(day, time.fromisoformat(p["work_start"]))
        end = datetime.combine(day, time.fromisoformat(p["work_end"]))
        busy, slots, cur = self._busy(provider_id, day), [], start
        dur = timedelta(minutes=s["duration_min"])
        while cur + dur <= end:
            if not any(cur < b_end and cur + dur > b_start for b_start, b_end in busy):
                slots.append(cur.strftime("%H:%M"))
            cur += timedelta(minutes=p["slot_minutes"])
        return slots

    def book(self, provider_id, service_id, customer, day, start_hhmm, phone=""):
        p, s = self._provider(provider_id), self._service(service_id)
        if not customer.strip():
            raise BookingError("customer name required")
        start = datetime.combine(day, time.fromisoformat(start_hhmm))
        end = start + timedelta(minutes=s["duration_min"])
        if start_hhmm not in self.available_slots(provider_id, service_id, day):
            raise BookingError("slot unavailable")
        with self.db:  # atomic re-check + insert
            clash = self.db.execute(
                "SELECT COUNT(*) c FROM bookings WHERE provider_id=? AND status='active' "
                "AND start<? AND end>?", (provider_id, end.isoformat(), start.isoformat())).fetchone()["c"]
            if clash:
                raise BookingError("slot just taken")
            cur = self.db.execute(
                "INSERT INTO bookings(provider_id,service_id,customer,phone,start,end) VALUES(?,?,?,?,?,?)",
                (provider_id, service_id, customer.strip(), phone, start.isoformat(), end.isoformat()))
        return cur.lastrowid

    def cancel(self, booking_id):
        cur = self.db.execute("UPDATE bookings SET status='cancelled' WHERE id=? AND status='active'",
                              (booking_id,))
        self.db.commit()
        if cur.rowcount == 0:
            raise BookingError("booking not found or already cancelled")

    def day_schedule(self, provider_id, day):
        rows = self.db.execute(
            "SELECT b.id,b.customer,b.phone,b.start,b.end,s.name service,s.price FROM bookings b "
            "JOIN services s ON s.id=b.service_id WHERE b.provider_id=? AND b.status='active' "
            "AND date(b.start)=? ORDER BY b.start", (provider_id, day.isoformat())).fetchall()
        return [dict(r) for r in rows]

    def day_summary(self, provider_id, day):
        sched = self.day_schedule(provider_id, day)
        return {"date": day.isoformat(), "bookings": len(sched),
                "revenue": round(sum(r["price"] for r in sched), 2), "schedule": sched}
