import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.core import *

client = TestClient(app)


class SOCTests(unittest.TestCase):
    def setUp(self):
        self.events = [
            {"id": str(i), "kind": "login_failed", "actor": "a", "source": "demo"}
            for i in range(3)
        ]

    def test_approval_gate(self):
        x = client.post("/triage", json={"events": self.events}).json()
        self.assertEqual(x["severity"], "medium")
        self.assertIsNone(x["recommendation"])
        self.assertEqual(x["findings"][0]["evidence"], ["0", "1", "2"])
        self.assertTrue(triage(self.events, True)["recommendation"])

    def test_correlation(self):
        self.events.append(
            {"id": "4", "kind": "outbound_anomaly", "actor": "a", "source": "demo"}
        )
        self.assertEqual(triage(self.events)["severity"], "high")

    def test_duplicate(self):
        self.assertEqual(
            client.post("/triage", json={"events": [self.events[0]] * 2}).status_code,
            400,
        )

    def test_empty(self):
        self.assertEqual(triage([])["severity"], "informational")
