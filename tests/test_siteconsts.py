import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import siteconsts  # noqa: E402


class TestSiteConsts(unittest.TestCase):
    def test_nav_has_seven_entries_with_keys(self):
        self.assertEqual(len(siteconsts.NAV), 7)
        self.assertEqual([k for _l, _h, k in siteconsts.NAV],
                         ["home", "work", "robotics", "services", "api", "notes", "contact"])

    def test_script_lines_maps_named_and_paths(self):
        self.assertIn("three@0.160.1", siteconsts.script_lines(["three"])[0])
        self.assertIn("katex.min.js", siteconsts.script_lines(["katex"])[0])
        self.assertIn("qrcode.min.js", siteconsts.script_lines(["qrcode"])[0])
        em = siteconsts.script_lines(["emailjs"])[0]
        self.assertIn("emailjs", em)
        self.assertIn("emailjs.init", em)
        self.assertEqual(siteconsts.script_lines(["js/main.js"]),
                         ['<script src="js/main.js"></script>'])

    def test_root_points_at_project(self):
        self.assertTrue((siteconsts.ROOT / "index.html").exists())
        self.assertTrue(siteconsts.SRC.exists())


if __name__ == "__main__":
    unittest.main()
