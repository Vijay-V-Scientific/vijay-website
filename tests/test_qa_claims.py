"""Tests for tools/qa_claims.py — the rule that makes this a research site: a
measured number must sit next to its evidence. Also checks duplicate-asset
detection, which finds files left behind by re-renders."""
import sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qa_claims import check_claims, check_duplicates


def codes(blocks):
    return [f["code"] for f in check_claims(blocks)]


class TestClaimEvidence(unittest.TestCase):
    def test_number_with_no_evidence_nearby_is_flagged(self):
        self.assertIn("claim-without-evidence",
                      codes(["We achieve 3.0 mm accuracy on every task."]))

    def test_number_next_to_a_method_word_passes(self):
        self.assertEqual(codes(["Measured headless, seed 0: 3.0 mm worst case."]), [])

    def test_number_next_to_downloadable_data_passes(self):
        self.assertEqual(codes(["Lands within 3.0 mm — raw CSV available."]), [])

    def test_plain_text_without_measurements_produces_nothing(self):
        self.assertEqual(codes(["Custom AI, built and shipped."]), [])

    def test_fps_is_a_measurement(self):
        self.assertIn("claim-without-evidence", codes(["runs at 30 fps"]))

    def test_percent_is_not_treated_as_a_result(self):
        # Deliberate scope choice: on this site % is a protocol spec or a
        # price, never a measurement, so flagging it is a false positive.
        self.assertEqual(codes(["±20% mass perturbation"]), [])
        self.assertEqual(codes(["50% up front, 50% on delivery"]), [])

    def test_evidence_counts_across_collapsed_whitespace(self):
        # In real HTML the prose is split over dozens of indented lines. The
        # window is measured over collapsed text, or every real claim on the
        # page would be flagged for spacing rather than for missing evidence.
        block = "worst error 3.0 mm\n" + " " * 1200 + "\nmeasured headless"
        gap = block.index("measured") - block.index("3.0 mm")
        self.assertGreater(gap, 400)          # raw: evidence out of range
        self.assertEqual(codes([block]), [])  # collapsed: within range

    def test_evidence_far_away_does_not_count(self):
        blocks = ["3.0 mm " + "word " * 500, "measured " + "word " * 500]
        self.assertIn("claim-without-evidence", codes(blocks))


class TestDuplicates(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        (self.d / "a.jpg").write_bytes(b"same")
        (self.d / "b.jpg").write_bytes(b"same")
        (self.d / "c.jpg").write_bytes(b"different")

    def test_byte_identical_files_are_reported_together(self):
        f = check_duplicates(self.d)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["code"], "duplicate-asset")
        self.assertIn("a.jpg", f[0]["msg"])
        self.assertIn("b.jpg", f[0]["msg"])
        self.assertNotIn("c.jpg", f[0]["msg"])

    def test_unique_folder_is_clean(self):
        (self.d / "a.jpg").write_bytes(b"unique")
        self.assertEqual(check_duplicates(self.d), [])

    def test_missing_folder_is_not_an_error(self):
        self.assertEqual(check_duplicates(self.d / "nope"), [])

    def tearDown(self):
        import shutil
        shutil.rmtree(self.d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
