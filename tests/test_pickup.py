import csv
import json
import unittest
from pathlib import Path
import numpy as np
from simulation.pickup import emf, velocity, reflected, occupancy, costs, windows
from simulation.motion.bench import closed, hand, presence


class Sensing(unittest.TestCase):
    def test_reciprocity(self):
        g = np.array([[40.0, 0], [0, 40], [20, 20]])
        v = np.array([10.0, -5])
        y = emf(g.T[None], v[None])
        self.assertEqual(y[0], -400)
        np.testing.assert_allclose(velocity(g, y), v, atol=0.01)
        self.assertIsNone(velocity(g * 0, y))
        np.testing.assert_array_equal(emf(g.T[None], v[None] * 0), 0)

    def test_secondary_and_windows(self):
        self.assertEqual(reflected(10000, 0), 0)
        z = reflected(10000, 0.01)
        self.assertGreater(z.real, 0)
        self.assertLess(z.imag, 0)
        self.assertAlmostEqual(abs(reflected(10000, 0.02) / z), 4)
        self.assertGreater(list(windows())[-1]["rampReadRampFraction"], 1)
        self.assertEqual({r["points"] for r in costs()}, {0, 100, 361, 784, 1369})

    def test_cold_boot(self):
        rows = list(occupancy())
        self.assertEqual(rows, list(occupancy()))
        self.assertFalse(
            any(r["missed"] or r["falsePositive"] for r in rows if r["spread"] <= 2)
        )
        self.assertTrue(any(r["missed"] for r in rows if r["spread"] == 10))

    def test_lift(self):
        events = presence(hand("Lift").packets)
        self.assertLess(events["Weak field"], events["Field returned"])
        self.assertEqual(presence(hand("Stationary").packets), {})

    def test_interrupt(self):
        b, r = closed("Interruption")
        self.assertEqual(r["metrics"]["status"], "fail")
        self.assertGreater(b.observer.recovered, b.observer.trip)
        self.assertFalse(
            any(f["enabled"] for f in b.frames if f["t"] >= b.observer.trip)
        )
        self.assertFalse(np.any(b.states[-1][2]))
        for f in b.frames:
            if f["stamp"] is not None:
                self.assertGreaterEqual(f["age"], 5.99)

    def test_regime_coverage(self):
        root = Path(__file__).resolve().parents[1]
        with (root / "results/sense_regimes.csv").open() as source:
            rows = list(csv.DictReader(source))
        for run in json.loads((root / "viewer/runs/sense0.json").read_text()):
            subset = [row for row in rows if row["observer"] == run["name"]]
            self.assertEqual(len(subset), 5)
            self.assertEqual(
                sum(int(row["frames"]) for row in subset), len(run["frames"])
            )
            self.assertEqual(
                sum(int(row["enabled"]) for row in subset),
                sum(f["enabled"] for f in run["frames"]),
            )
            for row in subset:
                self.assertEqual(bool(row["velocityRmsMMs"]), int(row["enabled"]) > 0)
                self.assertEqual(bool(row["predictionRmsMM"]), int(row["enabled"]) > 0)

    def test_paired_replay(self):
        root = Path(__file__).resolve().parents[1] / "viewer/runs"
        runs = json.loads((root / "sense0.json").read_text())
        for r in runs:
            self.assertEqual(
                [f["actual"] for f in r["frames"]],
                [f["actual"] for f in runs[0]["frames"]],
            )
            for packet in r["packets"]:
                if "fields" in packet:
                    a, b, c, d, *_ = np.array(packet["fields"])
                    np.testing.assert_allclose(a + b + c, d, atol=0.00021)
                if packet["used"]:
                    self.assertTrue(any(packet["free"]))
        self.assertTrue(any(p["used"] for p in runs[2]["packets"]))
        self.assertFalse(any(p["used"] for p in runs[0]["packets"]))
