import json

from django.test import TestCase

from .models import Book


class BookApiTests(TestCase):
    def post(self, url, payload):
        return self.client.post(url, json.dumps(payload), content_type="application/json")

    def patch(self, url, payload):
        return self.client.patch(url, json.dumps(payload), content_type="application/json")

    def make(self, **kwargs):
        defaults = {"title": "Dune", "author": "Frank Herbert", "pages": 400}
        return Book.objects.create(**{**defaults, **kwargs})

    def test_create_book(self):
        res = self.post("/api/books/", {"title": "Dune", "author": "Frank Herbert", "pages": 400})
        self.assertEqual(res.status_code, 201)
        body = res.json()
        self.assertEqual(body["status"], "want_to_read")
        self.assertEqual(body["progress_percent"], 0)

    def test_create_requires_title_and_author(self):
        self.assertEqual(self.post("/api/books/", {"title": "x"}).status_code, 400)
        self.assertEqual(self.post("/api/books/", {"author": "x"}).status_code, 400)

    def test_create_rejects_invalid_json(self):
        res = self.client.post("/api/books/", "not json", content_type="application/json")
        self.assertEqual(res.status_code, 400)

    def test_create_rejects_current_page_beyond_pages(self):
        res = self.post("/api/books/", {"title": "a", "author": "b", "pages": 10, "current_page": 11})
        self.assertEqual(res.status_code, 400)

    def test_list_and_filter_by_status(self):
        self.make(title="A", status="reading")
        self.make(title="B", status="finished")
        res = self.client.get("/api/books/")
        self.assertEqual(res.json()["count"], 2)
        res = self.client.get("/api/books/?status=reading")
        self.assertEqual([b["title"] for b in res.json()["results"]], ["A"])
        self.assertEqual(self.client.get("/api/books/?status=bogus").status_code, 400)

    def test_retrieve_and_404(self):
        book = self.make()
        self.assertEqual(self.client.get(f"/api/books/{book.id}/").json()["title"], "Dune")
        res = self.client.get("/api/books/999/")
        self.assertEqual(res.status_code, 404)
        self.assertEqual(res.json(), {"error": "Book not found"})

    def test_patch_updates_progress(self):
        book = self.make()
        res = self.patch(f"/api/books/{book.id}/", {"status": "reading", "current_page": 100})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["progress_percent"], 25)

    def test_patch_validation(self):
        book = self.make()
        url = f"/api/books/{book.id}/"
        self.assertEqual(self.patch(url, {"rating": 6}).status_code, 400)
        self.assertEqual(self.patch(url, {"rating": True}).status_code, 400)
        self.assertEqual(self.patch(url, {"status": "nope"}).status_code, 400)
        self.assertEqual(self.patch(url, {"current_page": 401}).status_code, 400)
        self.assertEqual(self.patch(url, {"title": "  "}).status_code, 400)

    def test_delete(self):
        book = self.make()
        res = self.client.delete(f"/api/books/{book.id}/")
        self.assertEqual(res.status_code, 204)
        self.assertFalse(Book.objects.filter(pk=book.id).exists())

    def test_stats(self):
        self.make(status="finished", pages=300, rating=5)
        self.make(status="finished", pages=200, rating=4)
        self.make(status="reading", pages=100, current_page=40)
        self.make(status="want_to_read")
        body = self.client.get("/api/books/stats/").json()
        self.assertEqual(body["total"], 4)
        self.assertEqual(body["by_status"]["finished"], 2)
        self.assertEqual(body["average_rating"], 4.5)
        self.assertEqual(body["pages_read"], 540)

    def test_stats_empty(self):
        body = self.client.get("/api/books/stats/").json()
        self.assertEqual(body["total"], 0)
        self.assertIsNone(body["average_rating"])

    def test_method_not_allowed(self):
        self.assertEqual(self.client.delete("/api/books/").status_code, 405)
