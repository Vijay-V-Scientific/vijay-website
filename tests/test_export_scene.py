"""Tests for tools/export_scene.py. geom_record is pure (no MuJoCo needed, so
this runs under plain python3); the rest checks the committed data/robots.json
that the tool actually produced, so the whole pipeline is covered even where
MuJoCo isn't installed."""
import sys, json, math, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from export_scene import geom_record, KEEP

DOC = json.loads((ROOT / "data" / "robots.json").read_text())


class TestGeomRecord(unittest.TestCase):
    def test_only_the_four_primitives_survive(self):
        for t in KEEP.values():
            self.assertIsNotNone(geom_record(t, "g", [0, 0, 0], [1, 0, 0, 0],
 [1, 1, 0], [1, 1, 1, 1]))
        self.assertIsNone(geom_record("plane", "floor", [0, 0, 0], [1, 0, 0, 0],
 [0, 0, 1], [1, 1, 1, 1]))
        self.assertIsNone(geom_record("mesh", "g", [0, 0, 0], [1, 0, 0, 0],
 [0, 0, 1], [1, 1, 1, 1]))

    def test_rounds_to_compact_but_faithful_values(self):
        r = geom_record("capsule", "g", [0.123456789, 0, 0], [1, 0, 0, 0],
                        [0.032001, 0.14, 0], [0.5, 0.5, 0.5, 1.0])
        self.assertEqual(r["pos"], [0.1235, 0.0, 0.0])
        self.assertEqual(r["size"], [0.032, 0.14, 0.0])

    def test_all_numbers_are_plain_floats_for_json(self):
        r = geom_record("box", "g", (0, 0, 0), (1, 0, 0, 0), (1, 1, 1), (1, 1, 1, 1))
        for v in r["pos"] + r["quat"] + r["size"] + r["rgba"]:
            self.assertIsInstance(v, float)


class TestExportedData(unittest.TestCase):
    """The committed artifact, validated so a bad regeneration fails here."""
    def setUp(self):
        self.robots = DOC["robots"]

    def test_document_has_provenance(self):
        self.assertIn("generated", DOC)
        self.assertIn("github.com", DOC["note"])

    def test_all_four_robots_present_with_geometry(self):
        by_id = {r["id"]: r for r in self.robots}
        for rid in ["arm", "cartpole", "quadruped", "quadrotor"]:
            self.assertIn(rid, by_id)
            self.assertGreater(len(by_id[rid]["geoms"]), 0)
            self.assertTrue(by_id[rid]["label"])

    def test_every_geom_is_a_drawable_primitive_with_sane_numbers(self):
        for r in self.robots:
            for g in r["geoms"]:
                self.assertIn(g["type"], KEEP.values())
                self.assertEqual(len(g["pos"]), 3)
                self.assertEqual(len(g["size"]), 3)
                self.assertEqual(len(g["rgba"]), 4)
                for v in g["pos"] + g["size"]:
                    self.assertTrue(math.isfinite(v))
                self.assertGreater(g["size"][0], 0)

    def test_quaternions_are_normalised(self):
        for r in self.robots:
            for g in r["geoms"]:
                n = math.sqrt(sum(v * v for v in g["quat"]))
                self.assertAlmostEqual(n, 1.0, places=4)

    def test_no_geom_lies_below_the_floor(self):
        # every geometry sits at or above z=0 (LitSim floors at z=0); a large
        # negative z would mean the world transform went wrong.
        for r in self.robots:
            for g in r["geoms"]:
                self.assertGreater(g["pos"][2], -0.5)

    def test_captures_the_arm_reach_from_real_geometry(self):
        # The 3-DoF arm's farthest capsule should extend in +x (it reaches
        # outward), which is exactly what the site's 202 mm pick claim is about.
        arm = [r for r in self.robots if r["id"] == "arm"][0]
        xs = [g["pos"][0] for g in arm["geoms"]]
        self.assertGreater(max(xs), 0.3)


if __name__ == "__main__":
    unittest.main()
