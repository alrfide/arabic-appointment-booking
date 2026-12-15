import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from booking import BookingError, BookingSystem  # noqa: E402

MONDAY = date(2026, 12, 14)  # weekday 0
FRIDAY = date(2026, 12, 18)  # weekday 4 (default day off)


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.s = BookingSystem()
        self.p = self.s.add_provider("عيادة", "09:00", "12:00", 30)
        self.svc = self.s.add_service("كشف", 30, 50)
        self.long = self.s.add_service("جلسة طويلة", 60, 90)

    def test_slots_fill_working_hours(self):
        self.assertEqual(self.s.available_slots(self.p, self.svc, MONDAY),
                         ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"])

    def test_day_off_has_no_slots(self):
        self.assertEqual(self.s.available_slots(self.p, self.svc, FRIDAY), [])

    def test_long_service_needs_full_duration(self):
        slots = self.s.available_slots(self.p, self.long, MONDAY)
        self.assertNotIn("11:30", slots)
        self.assertIn("11:00", slots)

    def test_booking_removes_slot_and_blocks_overlap(self):
        self.s.book(self.p, self.long, "سارة", MONDAY, "09:00")
        slots = self.s.available_slots(self.p, self.svc, MONDAY)
        self.assertNotIn("09:00", slots)
        self.assertNotIn("09:30", slots)
        self.assertIn("10:00", slots)
        with self.assertRaises(BookingError):
            self.s.book(self.p, self.svc, "عمر", MONDAY, "09:30")

    def test_cancel_frees_slot(self):
        bid = self.s.book(self.p, self.svc, "سارة", MONDAY, "09:00")
        self.s.cancel(bid)
        self.assertIn("09:00", self.s.available_slots(self.p, self.svc, MONDAY))
        with self.assertRaises(BookingError):
            self.s.cancel(bid)

    def test_outside_hours_rejected(self):
        with self.assertRaises(BookingError):
            self.s.book(self.p, self.svc, "سارة", MONDAY, "13:00")

    def test_empty_customer_rejected(self):
        with self.assertRaises(BookingError):
            self.s.book(self.p, self.svc, "  ", MONDAY, "09:00")

    def test_day_summary_revenue(self):
        self.s.book(self.p, self.svc, "سارة", MONDAY, "09:00")
        self.s.book(self.p, self.long, "عمر", MONDAY, "10:00")
        summary = self.s.day_summary(self.p, MONDAY)
        self.assertEqual(summary["bookings"], 2)
        self.assertEqual(summary["revenue"], 140)

    def test_other_provider_unaffected(self):
        p2 = self.s.add_provider("صالون", "09:00", "12:00", 30)
        self.s.book(self.p, self.svc, "سارة", MONDAY, "09:00")
        self.assertIn("09:00", self.s.available_slots(p2, self.svc, MONDAY))


if __name__ == "__main__":
    unittest.main()
