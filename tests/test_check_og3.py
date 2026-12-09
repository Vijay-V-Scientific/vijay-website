"""Tests for assets/check_og3.py: below the tagline pill in og.png there must be
no stray element — at most the pill's own anti-aliased bottom edge, i.e. all of
the ink is in the single row directly under the pill and the rows below that
are empty."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets"))
import check_og3  # noqa: E402


class TestBelowPill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = check_og3.measure()

    def test_canvas_bottom_as_expected(self):
        self.assertEqual(self.m["H"], 630)

    def test_ink_only_in_first_row_below_pill(self):
        per_row = self.m["per_row"]
        self.assertGreater(per_row[0], 0, "pill bottom edge should be present")
        for i, v in enumerate(per_row[1:], start=1):
            with self.subTest(row=i):
                self.assertEqual(v, 0, f"stray ink {v}px in row {i} below pill")


if __name__ == "__main__":
    unittest.main()
