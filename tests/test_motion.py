import json
import unittest
from dataclasses import replace
from functools import lru_cache
import numpy as np
from simulation.motion.engine import Config, run, slide, drive
from simulation.motion.control import reference
from simulation.motion.experiments import RUNS, CASES
from simulation.motion.fields import Fields, permanent


class Mechanics(unittest.TestCase):
    def test_static_threshold(self):
        m = np.array([20.0])
        for force, stuck in [(19.0, True), (21.0, False)]:
            _, _, f, stick = slide(
                np.zeros((1, 2)), np.array([[force, 0]]), m * 10, m, 0.1, 0.08, 0.001
            )
            self.assertEqual(stick[0], stuck)
            self.assertAlmostEqual(-f[0, 0], 19 if stuck else 16)

    def test_free_stop(self):
        v = np.array([[100.0, 0.0]])
        s = 0
        for i in range(180):
            vn, *_ = slide(
                v, v * 0, np.array([196.2]), np.array([20.0]), 0.12, 0.08, 0.001
            )
            s += (v[0, 0] + vn[0, 0]) * 0.0005
            v = vn
        self.assertEqual(v[0, 0], 0.0)
        self.assertAlmostEqual(s, 100**2 / (2 * 9810 * 0.08), delta=0.001)

    def test_drive_limit(self):
        c = Config(inductance=0.01, supply=1, slew=10000)
        a = np.zeros(1)
        self.assertAlmostEqual(
            drive(c, a, a + 1, a + 2, a)[0], 0.5 * (1 - np.exp(-0.2))
        )
        self.assertAlmostEqual(drive(replace(c, slew=12), a, a + 1, a + 2, a)[0], 0.012)

    def test_table_symmetry(self):
        m = Fields(3, np.array([[0.0, 0.0]]))
        b = m.coils(np.array([[5.0, 2.0], [-5.0, -2.0]]))[:, :, 0]
        np.testing.assert_allclose(b[0] * [-1, -1, 1, -1, -1], b[1])
        p = np.array([[0.0, 0.0], [50.0, 1.0], [10.0, 44.0]])
        np.testing.assert_allclose(
            permanent(p, np.triu_indices(3, 1))[0].sum(axis=0), 0, atol=1e-9
        )

    def test_braking(self):
        start = np.zeros(2)
        goal = np.array([0, 50])
        p, v, a = reference(0.7, 1, start, goal, "track")
        self.assertLess(a[1], 0)
        np.testing.assert_allclose(reference(1, 1, start, goal, "track")[1], 0)

    def test_reproducible_and_converged(self):
        base = Config()
        a = run(base)
        self.assertEqual(a["metrics"]["status"], "pass")
        self.assertEqual(a["metrics"], run(base, False)["metrics"])
        self.assertAlmostEqual(
            a["metrics"]["error"],
            run(replace(base, dt=0.0005), False)["metrics"]["error"],
            delta=0.15,
        )
        self.assertLess(a["metrics"]["workResidualJ"], 1e-10)
        self.assertAlmostEqual(a["metrics"]["finalSpeed"], 0)
        self.assertGreater(a["metrics"]["brakingJ"], 0)
        self.assertGreater(a["metrics"]["restTime"], 0.25)
        energy = a["metrics"]["energy"]
        cap = a["resistance"] * (0.0003 * 69.6e-6) ** 2 / 1.68e-8 * 8920 * 385
        self.assertAlmostEqual(
            cap * sum(x - 20 for x in a["frames"][-1]["temp"]), energy, delta=0.002
        )

    def test_detect_invalid(self):
        r = run(CASES[22])
        self.assertIn("STB-1 support", r["events"])
        self.assertEqual(r["metrics"]["status"], "invalid")

    def test_failed_launch(self):
        self.assertEqual(run(Config(limit=0.05), False)["metrics"]["error"], 50)

    def test_catalog(self):
        index = json.loads((RUNS / "index.json").read_text())
        self.assertEqual(len(index), len(CASES))
        for entry in index:
            data = json.loads((RUNS / entry["file"]).read_text())
            self.assertEqual(data["schema"], "stockhuman/1")
            self.assertEqual(data["metrics"], entry["metrics"])
            frames = data["frames"]
            times = [f["t"] for f in frames]
            self.assertTrue(all(b > a for a, b in zip(times, times[1:])))
            self.assertTrue(all(t in times for t in data["events"].values()))
            for f in frames:
                self.assertEqual(len(f["x"]), len(data["props"]))
                self.assertEqual(len(f["amps"]), len(data["sites"]))
            if data["metrics"]["status"] == "pass":
                self.assertLessEqual(frames[-1]["error"], 2)
                self.assertFalse(data["events"])

    def test_collision_and_slip(self):
        r = run(CASES[28], False)
        self.assertIn("STB-1 collision", r["events"])
        self.assertGreater(run(CASES[21], False)["metrics"]["peakDrift"], 0.5)

    def test_strict_channel_and_coasting(self):
        r = run(CASES[33])
        self.assertLessEqual(
            max(sum(abs(i) > 1e-4 for i in f["amps"]) for f in r["frames"]), 9
        )
        coast = run(CASES[10])
        cut = [
            f for f in coast["frames"] if 0.38 <= f["t"] <= 0.42 and not any(f["amps"])
        ]
        self.assertGreater(cut[-1]["x"][0][1] - cut[0]["x"][0][1], 4)
