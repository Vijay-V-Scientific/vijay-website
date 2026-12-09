"""Tests for assets/check_og.py: the og.png generator's overall geometry —
correct canvas size, the logo mark actually rendered, and no bright ink
running off the right edge or clipped at the very bottom row."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets"))
import check_og  # noqa: E402


class TestOgGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = check_og.measure()

    def test_canvas_is_og_standard_size(self):
        self.assertEqual(self.m["size"], (1200, 630))

    def test_logo_mark_rendered(self):
        self.assertGreater(self.m["mark_ink"], 1000)

    def test_no_bright_ink_near_right_edge(self):
        self.assertEqual(self.m["right_edge_bright"], 0)

    def test_no_ink_clipped_at_bottom_row(self):
        self.assertEqual(self.m["bottom_row_bright"], 0)


if __name__ == "__main__":
    unittest.main()
