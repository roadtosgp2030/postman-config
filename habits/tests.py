import json
from datetime import date, timedelta

from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from .models import Habit
from .streaks import compute_streaks


class ComputeStreaksTests(SimpleTestCase):
    today = date(2026, 6, 10)

    def days(self, *offsets):
        return [self.today - timedelta(days=n) for n in offsets]

    def test_no_checkins(self):
        self.assertEqual(compute_streaks([], self.today), (0, 0))

    def test_streak_through_today(self):
        self.assertEqual(compute_streaks(self.days(0, 1, 2), self.today), (3, 3))

    def test_streak_still_alive_if_last_was_yesterday(self):
        self.assertEqual(compute_streaks(self.days(1, 2), self.today), (2, 2))

    def test_streak_broken_after_two_missed_days(self):
        self.assertEqual(compute_streaks(self.days(2, 3, 4), self.today), (0, 3))

    def test_longest_is_kept_when_current_is_shorter(self):
        self.assertEqual(compute_streaks(self.days(0, 1, 5, 6, 7, 8), self.today), (2, 4))

    def test_duplicates_are_ignored(self):
        self.assertEqual(compute_streaks(self.days(0, 0, 1), self.today), (2, 2))


class HabitApiTests(TestCase):
    def post(self, url, payload=None):
        return self.client.post(url, json.dumps(payload or {}), content_type="application/json")

    def make(self):
        return Habit.objects.create(name="Read")

    def test_create_habit(self):
        res = self.post("/api/habits/", {"name": " Read 10 pages "})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["name"], "Read 10 pages")

    def test_create_validation(self):
        self.assertEqual(self.post("/api/habits/", {}).status_code, 400)
        self.assertEqual(self.post("/api/habits/", {"name": "  "}).status_code, 400)
        self.assertEqual(self.post("/api/habits/", {"name": "x" * 101}).status_code, 400)

    def test_checkin_defaults_to_today(self):
        habit = self.make()
        res = self.post(f"/api/habits/{habit.id}/checkin/")
        self.assertEqual(res.status_code, 201)
        body = res.json()
        self.assertEqual(body["date"], timezone.localdate().isoformat())
        self.assertEqual(body["current_streak"], 1)

    def test_checkin_twice_same_day_conflicts(self):
        habit = self.make()
        url = f"/api/habits/{habit.id}/checkin/"
        self.post(url)
        self.assertEqual(self.post(url).status_code, 409)

    def test_checkin_validation(self):
        habit = self.make()
        url = f"/api/habits/{habit.id}/checkin/"
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        self.assertEqual(self.post(url, {"date": tomorrow}).status_code, 400)
        self.assertEqual(self.post(url, {"date": "someday"}).status_code, 400)
        self.assertEqual(self.post(url, {"date": 5}).status_code, 400)

    def test_streak_endpoint(self):
        habit = self.make()
        today = timezone.localdate()
        for offset in (0, 1, 2, 5):
            self.post(f"/api/habits/{habit.id}/checkin/", {"date": (today - timedelta(days=offset)).isoformat()})
        body = self.client.get(f"/api/habits/{habit.id}/streak/").json()
        self.assertEqual(body["current_streak"], 3)
        self.assertEqual(body["longest_streak"], 3)
        self.assertEqual(body["total_checkins"], 4)

    def test_missing_habit_is_json_404(self):
        for res in (
            self.post("/api/habits/999/checkin/"),
            self.client.get("/api/habits/999/streak/"),
        ):
            self.assertEqual(res.status_code, 404)
            self.assertEqual(res.json(), {"error": "Habit not found"})
