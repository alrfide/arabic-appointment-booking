"""Tiny stdlib HTTP server: Arabic RTL booking page + JSON API.

Run: python3 src/server.py [port]   (default 8080, db file bookings.db)
"""
import json
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from booking import BookingError, BookingSystem

system = BookingSystem("bookings.db")
if not system.db.execute("SELECT COUNT(*) FROM providers").fetchone()[0]:
    system.add_provider("د. أحمد — عيادة الأسنان")
    system.add_service("كشف عام", 30, 50)
    system.add_service("تنظيف أسنان", 45, 80)

PAGE = """<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">
<title>حجز المواعيد</title>
<style>body{font-family:system-ui;background:#0f172a;color:#e2e8f0;margin:0;padding:24px}
.card{max-width:560px;margin:auto;background:#1e293b;border-radius:16px;padding:24px}
button{background:#0ea5e9;color:#fff;border:0;border-radius:10px;padding:10px 18px;cursor:pointer}
input,select{width:100%;padding:10px;margin:6px 0 14px;border-radius:10px;border:1px solid #334155;
background:#0f172a;color:#e2e8f0;box-sizing:border-box}.slot{display:inline-block;margin:4px}</style>
<div class="card"><h1>حجز موعد</h1>
<label>الاسم</label><input id="name"><label>الهاتف</label><input id="phone">
<label>الخدمة</label><select id="service"></select>
<label>اليوم</label><input type="date" id="day">
<div id="slots"></div><p id="msg"></p></div>
<script>
const $=id=>document.getElementById(id);
async function load(){const s=await(await fetch('/api/services')).json();
$('service').innerHTML=s.map(x=>`<option value="${x.id}">${x.name} — ${x.duration_min} دقيقة</option>`).join('');
$('day').value=new Date().toISOString().slice(0,10);slots();}
async function slots(){const q=`provider=1&service=${$('service').value}&day=${$('day').value}`;
const s=await(await fetch('/api/slots?'+q)).json();
$('slots').innerHTML=s.length?s.map(t=>`<button class="slot" onclick="book('${t}')">${t}</button>`).join('')
:'لا مواعيد متاحة هذا اليوم';}
async function book(t){const r=await fetch('/api/book',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({provider:1,service:+$('service').value,customer:$('name').value,
phone:$('phone').value,day:$('day').value,start:t})});
const d=await r.json();$('msg').textContent=r.ok?`تم الحجز رقم ${d.id} الساعة ${t}`:d.error;slots();}
$('service').onchange=slots;$('day').onchange=slots;load();
</script></html>"""


class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u, q = urlparse(self.path), parse_qs(urlparse(self.path).query)
        try:
            if u.path == "/":
                body = PAGE.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/api/services":
                rows = system.db.execute("SELECT * FROM services").fetchall()
                self._json([dict(r) for r in rows])
            elif u.path == "/api/slots":
                day = date.fromisoformat(q["day"][0])
                self._json(system.available_slots(int(q["provider"][0]), int(q["service"][0]), day))
            elif u.path == "/api/schedule":
                day = date.fromisoformat(q["day"][0])
                self._json(system.day_summary(int(q["provider"][0]), day))
            else:
                self._json({"error": "not found"}, 404)
        except (BookingError, KeyError, ValueError) as e:
            self._json({"error": str(e)}, 400)

    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if urlparse(self.path).path == "/api/book":
                bid = system.book(data["provider"], data["service"], data["customer"],
                                  date.fromisoformat(data["day"]), data["start"], data.get("phone", ""))
                self._json({"id": bid}, 201)
            elif urlparse(self.path).path == "/api/cancel":
                system.cancel(data["id"])
                self._json({"ok": True})
            else:
                self._json({"error": "not found"}, 404)
        except (BookingError, KeyError, ValueError) as e:
            self._json({"error": str(e)}, 400)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    print(f"http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
