# نظام حجز مواعيد عربي — Arabic Appointment Booking

نظام حجز مواعيد خفيف للعيادات والصالونات والمكاتب: مقدمو خدمة، خدمات بمدد وأسعار،
ساعات عمل وأيام إجازة، مواعيد متاحة تُحسب تلقائياً، ومنع تعارض الحجوزات داخل
معاملة واحدة. يعمل دون إنترنت وبمكتبة Python القياسية فقط (SQLite).

## التشغيل

```bash
python3 src/server.py 8080   # افتح http://localhost:8080
python3 -m unittest discover tests -v
```

## المزايا

- صفحة حجز عربية RTL جاهزة + JSON API (`/api/services`, `/api/slots`, `/api/book`, `/api/cancel`, `/api/schedule`)
- حجز ذري: إعادة فحص التعارض والإدخال في transaction واحدة، فلا حجز مزدوج
- إلغاء يحرر الموعد فوراً، وجدول يومي مع ملخص إيراد
- بلا أي مكتبات خارجية

## الحدود

مقدم خدمة واحد في صفحة الحجز الافتراضية (النواة تدعم عدة مقدمين)؛
التذكير عبر واتساب والدفع الإلكتروني توسعات عند الطلب.

---

Lightweight Arabic RTL appointment booking for clinics, salons and offices:
providers, services with durations/prices, working hours and days off,
auto-computed free slots, and conflict-safe atomic bookings. Stdlib-only
Python + SQLite, works offline, ships a ready RTL booking page and JSON API.

MIT © Abdulaleem Al-Rofaid
