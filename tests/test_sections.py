import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pages  # noqa: E402
import siteconsts  # noqa: E402
from sections import parse_sections  # noqa: E402


class TestSections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = parse_sections(siteconsts.SRC.read_text(encoding="utf-8"))

    def test_every_needed_section_present(self):
        needed = set()
        for p in pages.PAGES:
            needed |= set(p["sections"])
        missing = needed - set(self.sections)
        self.assertFalse(missing, f"missing sections: {missing}")

    def test_each_block_is_a_full_section(self):
        for key, html in self.sections.items():
            self.assertTrue(html.startswith("<section"), key)
            self.assertTrue(html.endswith("</section>"), key)


if __name__ == "__main__":
    unittest.main()
