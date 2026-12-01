import json

from django.test import TestCase

from .models import Bookmark


class BookmarkApiTests(TestCase):
    def post(self, payload):
        return self.client.post("/api/bookmarks/", json.dumps(payload), content_type="application/json")

    def test_create_bookmark(self):
        res = self.post({"url": " https://example.com/a ", "title": "A", "tag": "docs"})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["url"], "https://example.com/a")

    def test_url_validation(self):
        for bad in (None, "", "not a url", "ftp://example.com/x", "javascript:alert(1)", 5):
            self.assertEqual(self.post({"url": bad}).status_code, 400, msg=f"url={bad!r}")
        self.assertEqual(self.post({}).status_code, 400)

    def test_optional_field_validation(self):
        self.assertEqual(self.post({"url": "https://a.io", "tag": "t" * 51}).status_code, 400)
        self.assertEqual(self.post({"url": "https://a.io", "title": 3}).status_code, 400)

    def test_duplicate_url_conflicts(self):
        self.assertEqual(self.post({"url": "https://a.io"}).status_code, 201)
        res = self.post({"url": "https://a.io"})
        self.assertEqual(res.status_code, 409)

    def test_list_filter_by_tag(self):
        Bookmark.objects.create(url="https://a.io", tag="one")
        Bookmark.objects.create(url="https://b.io", tag="two")
        self.assertEqual(self.client.get("/api/bookmarks/").json()["count"], 2)
        res = self.client.get("/api/bookmarks/?tag=one")
        self.assertEqual([b["url"] for b in res.json()["results"]], ["https://a.io"])

    def test_delete(self):
        bookmark = Bookmark.objects.create(url="https://a.io")
        res = self.client.delete(f"/api/bookmarks/{bookmark.id}/")
        self.assertEqual(res.status_code, 204)
        self.assertFalse(Bookmark.objects.exists())

    def test_delete_missing_is_json_404(self):
        res = self.client.delete("/api/bookmarks/999/")
        self.assertEqual(res.status_code, 404)
        self.assertEqual(res.json(), {"error": "Bookmark not found"})
