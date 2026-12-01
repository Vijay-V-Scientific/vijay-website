"""Integration test: the builder modules, run together, must reproduce the
committed pages byte-for-byte. This is the safety net for the split — if a
refactor changes any generated markup even slightly, this fails."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_pages  # noqa: E402
from assemble import assemble  # noqa: E402
from pages import PAGES  # noqa: E402
from sections import parse_sections  # noqa: E402
import siteconsts  # noqa: E402


class TestBuildReproducesCommitted(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = parse_sections(siteconsts.SRC.read_text(encoding="utf-8"))

    def test_each_page_reproduces_the_committed_file(self):
        for p in PAGES:
            with self.subTest(page=p["file"]):
                built = assemble(p, self.sections)
                on_disk = (siteconsts.ROOT / p["file"]).read_text(encoding="utf-8")
                self.assertEqual(built, on_disk,
                                 f"{p['file']} differs from generated output")

    def test_main_runs_and_writes_every_page(self):
        build_pages.main()  # must not raise; writes the seven pages
        for p in PAGES:
            self.assertTrue((siteconsts.ROOT / p["file"]).exists(), p["file"])


if __name__ == "__main__":
    unittest.main()
