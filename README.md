<!-- cover-section:start -->
<p align="center"><img src="docs/cover.png" alt="حجز المواعيد العربي — Arabic Appointment Booking" width="100%"></p>

## حجز المواعيد العربي — Arabic Appointment Booking

نظام حجز مواعيد خفيف للعيادات والصالونات والمكاتب.

**▶ نموذج حي يعمل:** https://alrfide.github.io/arabic-appointment-booking/ — احجز موعداً فعلياً وجرّب منع التعارض والإلغاء.

### المشكلة
تعارض حجوزات وحجز هاتفي مرهق يضيّع وقت الموظف والعميل.

### الحل
مقدمو خدمة وخدمات بمدد وأسعار وساعات عمل وإجازات، مواعيد متاحة تُحسب تلقائياً، ومنع تعارض داخل معاملة واحدة.

### أمثلة ومميزات
- شبكة أوقات متاح/محجوز، تأكيد فوري، يعمل دون إنترنت.

**التقنيات:** Python قياسي فقط، SQLite، واجهة عربية.

> Lightweight appointment booking for clinics, salons and offices: providers, services, working hours, auto-computed availability, conflict-proof booking in one transaction. Offline, pure Python + SQLite.

---
<!-- cover-section:end -->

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

---

## اطلب نظاماً مشابهاً لنشاطك

أبني مواقع وأنظمة عربية RTL للمطاعم والمتاجر والعيادات والمعاهد: صفحة طلب واتساب، منيو QR، حجز مواعيد، لوحة تحكم، أو شات بوت دعم — بتصميم بهوية نشاطك وتسليم سريع.

- واتساب: https://wa.me/967771796368
- ملفي وخدماتي على Contra: https://contra.com/abdulaleem_alrfide_gvhbctkn
