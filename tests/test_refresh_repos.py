"""Tests for tools/refresh_repos.py — the thing that keeps the GitHub feed's
offline fallback honest. build_doc is pure, so this needs no network."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from refresh_repos import build_doc

LIVE = [
    {"name": "hearth", "html_url": "https://github.com/Vijay-V-Scientific/hearth",
     "stargazers_count": 0, "language": "Python",
     "pushed_at": "2026-11-21T10:00:00Z", "fork": False, "description": None},
    {"name": "lit", "html_url": "https://github.com/Vijay-V-Scientific/lit",
     "stargazers_count": 4, "language": "Python",
     "pushed_at": "2026-11-28T10:00:00Z", "fork": False,
     "description": "sim-to-real in one import"},
]


class TestBuildDoc(unittest.TestCase):
    def setUp(self):
        self.doc = build_doc(LIVE, "2026-11-29T02:00:00+00:00")

    def test_only_the_fields_the_site_reads_are_kept(self):
        for r in self.doc["repos"]:
            self.assertEqual(
                set(r), {"name", "url", "stars", "language", "pushed_at",
                         "fork", "description"})

    def test_star_count_and_url_come_straight_from_the_api(self):
        lit = [r for r in self.doc["repos"] if r["name"] == "lit"][0]
        self.assertEqual(lit["stars"], 4)
        self.assertEqual(lit["url"], "https://github.com/Vijay-V-Scientific/lit")

    def test_missing_description_stays_none_not_invented(self):
        h = [r for r in self.doc["repos"] if r["name"] == "hearth"][0]
        self.assertIsNone(h["description"])

    def test_document_carries_its_own_provenance(self):
        self.assertIn("api.github.com", self.doc["source"])
        self.assertEqual(self.doc["fetched_utc"], "2026-11-29T02:00:00+00:00")
        self.assertIn("tools/refresh_repos.py", self.doc["note"])

    def test_empty_api_list_is_not_an_error(self):
        self.assertEqual(build_doc([], "2026-11-29T02:00:00+00:00")["repos"], [])


if __name__ == "__main__":
    unittest.main()
