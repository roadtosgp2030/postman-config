import json

from django.test import TestCase
from django.utils import timezone

from .models import Expense


class ExpenseApiTests(TestCase):
    def post(self, payload):
        return self.client.post("/api/expenses/", json.dumps(payload), content_type="application/json")

    def test_create_expense(self):
        res = self.post({"description": "Pho", "amount": 12.5, "category": "food", "spent_on": "2026-01-02"})
        self.assertEqual(res.status_code, 201)
        body = res.json()
        self.assertEqual(body["amount"], "12.50")
        self.assertEqual(body["spent_on"], "2026-01-02")

    def test_create_defaults_category_and_date(self):
        body = self.post({"description": "Misc", "amount": 3}).json()
        self.assertEqual(body["category"], "other")
        self.assertEqual(body["spent_on"], timezone.localdate().isoformat())

    def test_amount_validation(self):
        for bad in (0, -5, "12", True, None, 1.234, 10**9):
            res = self.post({"description": "x", "amount": bad})
            self.assertEqual(res.status_code, 400, msg=f"amount={bad!r}")
        self.assertEqual(self.post({"description": "x"}).status_code, 400)

    def test_other_field_validation(self):
        self.assertEqual(self.post({"amount": 5}).status_code, 400)
        self.assertEqual(self.post({"description": "x", "amount": 5, "category": "yacht"}).status_code, 400)
        self.assertEqual(self.post({"description": "x", "amount": 5, "spent_on": "yesterday"}).status_code, 400)

    def test_list_filter_and_total(self):
        Expense.objects.create(description="a", amount="10.10", category="food")
        Expense.objects.create(description="b", amount="5.05", category="food")
        Expense.objects.create(description="c", amount="100", category="bills")
        body = self.client.get("/api/expenses/?category=food").json()
        self.assertEqual(body["count"], 2)
        self.assertEqual(body["total"], "15.15")
        self.assertEqual(self.client.get("/api/expenses/?category=yacht").status_code, 400)

    def test_summary(self):
        Expense.objects.create(description="a", amount="10.10", category="food")
        Expense.objects.create(description="b", amount="0.20", category="food")
        Expense.objects.create(description="c", amount="100", category="bills")
        body = self.client.get("/api/expenses/summary/").json()
        self.assertEqual(body["total"], "110.30")
        self.assertEqual(body["by_category"]["food"], "10.30")
        self.assertEqual(body["by_category"]["fun"], "0.00")

    def test_summary_empty(self):
        body = self.client.get("/api/expenses/summary/").json()
        self.assertEqual(body["count"], 0)
        self.assertEqual(body["total"], "0.00")
