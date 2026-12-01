import json

from django.test import TestCase

from .models import Quote


class QuoteApiTests(TestCase):
    def post(self, payload):
        return self.client.post("/api/quotes/", json.dumps(payload), content_type="application/json")

    def test_create_quote(self):
        res = self.post({"text": "Stay hungry", "author": "Steve", "tag": "life"})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["tag"], "life")

    def test_create_validation(self):
        self.assertEqual(self.post({"author": "x"}).status_code, 400)
        self.assertEqual(self.post({"text": "x"}).status_code, 400)
        self.assertEqual(self.post({"text": "x", "author": "y", "tag": "t" * 51}).status_code, 400)
        self.assertEqual(self.post({"text": "x", "author": "y", "tag": 3}).status_code, 400)

    def test_list_filter_by_tag(self):
        Quote.objects.create(text="a", author="x", tag="one")
        Quote.objects.create(text="b", author="x", tag="two")
        self.assertEqual(self.client.get("/api/quotes/").json()["count"], 2)
        res = self.client.get("/api/quotes/?tag=two")
        self.assertEqual([q["text"] for q in res.json()["results"]], ["b"])

    def test_random_returns_a_quote_from_the_requested_tag(self):
        Quote.objects.create(text="a", author="x", tag="one")
        Quote.objects.create(text="b", author="x", tag="two")
        for _ in range(5):
            self.assertEqual(self.client.get("/api/quotes/random/?tag=two").json()["text"], "b")

    def test_random_without_match_is_json_404(self):
        res = self.client.get("/api/quotes/random/?tag=missing")
        self.assertEqual(res.status_code, 404)
        self.assertEqual(res.json(), {"error": "No quotes found"})
