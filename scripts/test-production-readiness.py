"""Exercise the checked-out production gate with offline HTTP fixtures."""
import importlib.util
import io
import json
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

spec = importlib.util.spec_from_file_location(
    "production", Path(__file__).with_name("build-production.py"))
production = importlib.util.module_from_spec(spec)
spec.loader.exec_module(production)
EXPECTED = "0006_events_weekly_content"


class GateTests(unittest.TestCase):
    def setUp(self):
        self.health = {"status": "ok", "review": False}
        self.ready = {"status": "ready", "schema_revision": EXPECTED}
        self.headers = Message()
        self.headers["Access-Control-Allow-Origin"] = production.FRONTEND
        self.headers["Access-Control-Allow-Credentials"] = "true"
        self.headers["Access-Control-Allow-Methods"] = "GET, PATCH"
        self.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type, X-CSRF-Token"
        self.calls = []
        mock = patch.object(production, "urlopen", side_effect=self.respond)
        self.open = mock.start()
        self.addCleanup(mock.stop)

    def respond(self, request, timeout):
        self.calls.append((request.get_method(), request.full_url))
        payload = {"/api/health": self.health, "/api/ready": self.ready,
                   "/api/auth/profile": {}}[request.selector]
        response = io.BytesIO(json.dumps(payload).encode())
        response.headers = self.headers
        return response

    def test_exact_pair_and_preflight(self):
        production.verify_live_api()
        self.assertEqual(self.calls, [
            ("GET", production.API + "/api/health"),
            ("GET", production.API + "/api/ready"),
            ("OPTIONS", production.API + "/api/auth/profile")])

    def test_wrong_or_missing_schema(self):
        for schema in ("0002_announcements", "0003_events_calendar",
                       "0006_events_weekly_content", "unknown", None):
            if schema != EXPECTED:
                with self.subTest(schema=schema), self.assertRaises(SystemExit):
                    self.ready["schema_revision"] = schema
                    production.verify_live_api()
        del self.ready["schema_revision"]
        with self.assertRaises(SystemExit):
            production.verify_live_api()

    def test_unhealthy_or_review(self):
        for self.health in ({"status": "down"}, {"status": "ok", "review": True}):
            with self.assertRaises(SystemExit):
                production.verify_live_api()

    def test_not_ready(self):
        self.ready["status"] = "not_ready"
        with self.assertRaises(SystemExit):
            production.verify_live_api()

    def test_unavailable(self):
        self.open.side_effect = URLError("offline")
        with self.assertRaises(URLError):
            production.verify_live_api()

    def test_duplicate_origin(self):
        self.headers["Access-Control-Allow-Origin"] = production.FRONTEND
        with self.assertRaises(SystemExit):
            production.verify_live_api()

    def test_missing_csrf_preflight(self):
        del self.headers["Access-Control-Allow-Headers"]
        with self.assertRaises(SystemExit):
            production.verify_live_api()


if __name__ == "__main__":
    unittest.main()
