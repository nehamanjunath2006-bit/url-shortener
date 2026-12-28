import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app import app
from services import db, cache, rate_limiter

class URLTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original = db.DB_PATH
        db.DB_PATH = Path(self.temp.name) / "test.db"
        cache.cache.clear()
        rate_limiter.requests.clear()
        self.client = TestClient(app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        db.DB_PATH = self.original
        self.temp.cleanup()

    def test_home_and_static_files(self):
        self.assertIn("Shortify", self.client.get("/").text)
        self.assertEqual(self.client.get("/static/style.css").status_code, 200)
        self.assertEqual(self.client.get("/static/script.js").status_code, 200)
        self.assertEqual(self.client.get("/docs").status_code, 200)

    def test_end_to_end(self):
        url = "https://example.com/a/long/path?key=123"
        r = self.client.post("/shorten", json={"long_url": url})
        self.assertEqual(r.status_code, 201)
        code = r.json()["short_code"]
        self.assertEqual(code, "b")
        for _ in range(2):
            r = self.client.get("/"+code, follow_redirects=False)
            self.assertEqual(r.status_code, 302)
            self.assertEqual(r.headers["location"], url)
        cache.cache.clear()
        self.assertEqual(self.client.get("/"+code, follow_redirects=False).headers["location"], url)
        self.assertEqual(self.client.get("/analytics/"+code).json()["total_clicks"], 3)
        links = self.client.post("/api/links", json={"codes": [code]}).json()
        self.assertEqual(links[0]["clicks"], 3)
        self.assertEqual(self.client.post("/api/links",json={"codes":[]}).json(),[])
        self.assertEqual(self.client.get("/absent").status_code,404)

    def test_validation(self):
        for url in ["not a URL", "javascript:alert(1)", "ftp://example.com"]:
            self.assertEqual(self.client.post("/shorten",json={"long_url":url}).status_code,422)

    def test_multiple_codes(self):
        codes = [self.client.post("/shorten",json={"long_url":"https://example.com"}).json()["short_code"] for _ in range(3)]
        self.assertEqual(len(set(codes)),3)

    def test_rate_limit(self):
        for _ in range(100):
            self.assertEqual(self.client.post("/shorten",json={"long_url":"https://example.com"}).status_code,201)
        self.assertEqual(self.client.post("/shorten",json={"long_url":"https://example.com"}).status_code,429)

if __name__ == "__main__":
    unittest.main()
