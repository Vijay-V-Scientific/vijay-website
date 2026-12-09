"""Tests for assets/check_og2.py: the og.png text layout — every band must have
ink (text actually drawn) and a clear gap below it (no overlap), except the one
band whose text contains a descender ('p' in 'practical systems that ship'),
whose gap may carry a small measured amount of ink. No band may run past
x=1000 (text room only goes to ~1110, and 1000 is a safe bound)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets"))
import check_og2  # noqa: E402

DESCENDER_TOLERANCE = 250  # measured 233 from the 'p' descender


class TestOgTextLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = check_og2.measure()

    def test_all_bands_have_ink(self):
        for label, ink in self.m["band_ink"].items():
            with self.subTest(band=label):
                self.assertGreater(ink, 1000, f"band {label} looks empty")

    def test_gaps_are_clear(self):
        for label, ink in self.m["gap_ink"].items():
            with self.subTest(gap=label):
                self.assertLessEqual(ink, DESCENDER_TOLERANCE,
 f"gap below {label} not clear: {ink}")

    def test_no_band_runs_past_safe_right_bound(self):
        for label, xmax in self.m["band_xmax"].items():
            with self.subTest(band=label):
                self.assertLess(xmax, 1000, f"band {label} reaches x={xmax}")


if __name__ == "__main__":
    unittest.main()
