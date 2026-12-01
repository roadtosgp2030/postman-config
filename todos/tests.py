import json

from django.test import TestCase

from .models import Todo


class TodoApiTests(TestCase):
    def post(self, url, payload):
        return self.client.post(url, json.dumps(payload), content_type="application/json")

    def test_create_defaults(self):
        res = self.post("/api/todos/", {"title": "  Buy milk "})
        self.assertEqual(res.status_code, 201)
        body = res.json()
        self.assertEqual(body["title"], "Buy milk")
        self.assertEqual(body["priority"], "normal")
        self.assertFalse(body["done"])

    def test_create_validation(self):
        self.assertEqual(self.post("/api/todos/", {}).status_code, 400)
        self.assertEqual(self.post("/api/todos/", {"title": "  "}).status_code, 400)
        self.assertEqual(self.post("/api/todos/", {"title": 5}).status_code, 400)
        self.assertEqual(
            self.post("/api/todos/", {"title": "x", "priority": "urgent"}).status_code, 400
        )
        res = self.client.post("/api/todos/", "nope", content_type="application/json")
        self.assertEqual(res.status_code, 400)

    def test_list_filter_by_done(self):
        Todo.objects.create(title="a", done=True)
        Todo.objects.create(title="b")
        res = self.client.get("/api/todos/?done=false")
        self.assertEqual([t["title"] for t in res.json()["results"]], ["b"])
        self.assertEqual(self.client.get("/api/todos/").json()["count"], 2)
        self.assertEqual(self.client.get("/api/todos/?done=maybe").status_code, 400)

    def test_toggle_flips_and_flips_back(self):
        todo = Todo.objects.create(title="a")
        url = f"/api/todos/{todo.id}/toggle/"
        self.assertTrue(self.client.post(url).json()["done"])
        self.assertFalse(self.client.post(url).json()["done"])

    def test_toggle_missing_is_json_404(self):
        res = self.client.post("/api/todos/999/toggle/")
        self.assertEqual(res.status_code, 404)
        self.assertEqual(res.json(), {"error": "Todo not found"})

    def test_toggle_requires_post(self):
        todo = Todo.objects.create(title="a")
        self.assertEqual(self.client.get(f"/api/todos/{todo.id}/toggle/").status_code, 405)
