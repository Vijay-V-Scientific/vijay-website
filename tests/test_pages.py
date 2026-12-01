import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pages  # noqa: E402
import siteconsts  # noqa: E402


class TestPages(unittest.TestCase):
    def test_seven_unique_pages_with_fields(self):
        self.assertEqual(len(pages.PAGES), 7)
        files = [p["file"] for p in pages.PAGES]
        self.assertEqual(len(set(files)), 7)
        for p in pages.PAGES:
            for field in ("file", "nav", "title", "desc", "sections", "scripts"):
                self.assertIn(field, p)
            self.assertTrue(p["sections"])
            self.assertTrue(p["scripts"])

    def test_nav_keys_match_siteconsts(self):
        nav_keys = {k for _l, _h, k in siteconsts.NAV}
        for p in pages.PAGES:
            self.assertIn(p["nav"], nav_keys)

    def test_section_page_reverse_map(self):
        self.assertEqual(pages.SECTION_PAGE["pricing"], "services.html")
        self.assertEqual(pages.SECTION_PAGE["contact"], "contact.html")
        self.assertEqual(pages.SECTION_PAGE["benchmark"], "work.html")
        self.assertEqual(pages.SECTION_PAGE["home"], "index.html")


if __name__ == "__main__":
    unittest.main()
