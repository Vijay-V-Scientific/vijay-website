"""Tests for tools/refresh_endpoints.py — the thing that keeps the API
reference snapshot honest. build_doc/validate are pure, so no worker repo or
network is needed here."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from refresh_endpoints import build_doc, validate

DOC = {
    "name": "V-Scientific API",
    "version": "0.1.0",
    "generated": "2026-11-18",
    "count": 3,
    "endpoints": [
        {"method": "POST", "path": "/image/info",
         "description": "Read image dimensions.", "cost": 1},
        {"method": "GET", "path": "/id/uuid", "description": "UUIDv4.", "cost": 1},
        {"method": "POST", "path": "/data/base64",
         "description": "Encode a file to base64.", "cost": 3},
    ],
}


class TestValidate(unittest.TestCase):
    def test_valid_doc_returns_endpoint_count(self):
        self.assertEqual(validate(DOC), 3)

    def test_empty_endpoints_list_is_rejected(self):
        bad = dict(DOC, endpoints=[], count=0)
        with self.assertRaises(ValueError):
            validate(bad)

    def test_count_must_match_list_length(self):
        bad = dict(DOC, count=99)
        with self.assertRaises(ValueError):
            validate(bad)

    def test_blank_description_is_rejected(self):
        eps = [dict(DOC["endpoints"][0], description="   ")]
        bad = dict(DOC, endpoints=eps, count=1)
        with self.assertRaises(ValueError):
            validate(bad)

    def test_missing_description_is_rejected(self):
        e = {k: v for k, v in DOC["endpoints"][0].items() if k != "description"}
        bad = dict(DOC, endpoints=[e], count=1)
        with self.assertRaises(ValueError):
            validate(bad)

    def test_bad_method_is_rejected(self):
        bad = dict(DOC, endpoints=[dict(DOC["endpoints"][0], method="PUT")],
                   count=1)
        with self.assertRaises(ValueError):
            validate(bad)

    def test_relative_path_is_rejected(self):
        bad = dict(DOC, endpoints=[dict(DOC["endpoints"][0], path="image/info")],
                   count=1)
        with self.assertRaises(ValueError):
            validate(bad)

    def test_negative_cost_is_rejected(self):
        bad = dict(DOC, endpoints=[dict(DOC["endpoints"][0], cost=-1)], count=1)
        with self.assertRaises(ValueError):
            validate(bad)


class TestBuildDoc(unittest.TestCase):
    def test_keeps_every_endpoint_and_field_untouched(self):
        out = build_doc(DOC)
        self.assertEqual(out["endpoints"], DOC["endpoints"])
        self.assertEqual(out["count"], 3)
        self.assertEqual(out["version"], "0.1.0")
        self.assertEqual(out["name"], "V-Scientific API")

    def test_provenance_is_added(self):
        out = build_doc(DOC)
        self.assertIn("vijay-api-worker", out["source"])
        self.assertIn("refresh_endpoints.py", out["note"])
        self.assertIn("export_endpoints.py", out["note"])


if __name__ == "__main__":
    unittest.main()
