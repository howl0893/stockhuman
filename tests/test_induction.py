import csv
from pathlib import Path
import unittest

import numpy as np
from simulation.induction import mutual, system, response
from simulation.motion.scan import simulate


class Architecture(unittest.TestCase):
    def test_passivity(self):
        self.assertEqual(response(1e5, empty=True), 0)
        self.assertEqual(response(0), 0)
        self.assertAlmostEqual(
            mutual(0.01, 0.02, 0.001), mutual(0.02, 0.01, 0.001), places=15
        )
        for args in ({}, {"coat": True}, {"back": 5}):
            L, R, M = system(**args)
            np.testing.assert_allclose(L, L.T)
            self.assertTrue((R > 0).all())
            self.assertGreater(np.linalg.eigvalsh(L).min(), 0)
            z = response(1e5, **args)
            self.assertGreater(z.real, 0)
            self.assertLess(z.imag, 0)
            w = 2e5 * np.pi
            induced = np.linalg.solve(np.diag(R) + 1j * w * L, -1j * w * M)
            self.assertAlmostEqual(z.real, float(R @ abs(induced) ** 2), places=10)

    def test_mesh(self):
        for x in (0, 11.785):
            reference = response(1e5, x=x, n=20, resolution=192)
            self.assertLess(abs(response(1e5, x=x) / reference - 1), 0.02)
        self.assertLess(abs(response(1e5, x=8)), abs(response(1e5)))
        self.assertLess(abs(response(1e5, gap=4.55)), abs(response(1e5)))
        with self.assertRaises(ValueError):
            system(back=5, x=8)

    def test_paired_scan(self):
        def replay(case):
            return simulate((50 / 3, 0, case, 101, False), True)

        fixed, adaptive = map(replay, ("variation", "adaptive"))
        self.assertEqual((fixed["result"], adaptive["result"]), ("fail", "pass"))
        self.assertEqual(
            fixed["packets"][0]["fields"], adaptive["packets"][0]["fields"]
        )
        self.assertEqual(set(adaptive["bankAgeMs"]), set(range(5)))
        stale = replay("stale")
        self.assertIsNotNone(stale["summary"]["trip"])
        self.assertFalse(stale["frames"][-1]["enabled"])

    def test_counterfactual_controls(self):
        results = Path(__file__).resolve().parents[1] / "results"
        with (results / "sense_holdout.csv").open() as source:
            failures = {
                r["seed"]: r
                for r in csv.DictReader(source)
                if r["case"] == "blind"
                and float(r["pitch"]) < 20
                and r["status"] == "fail"
            }
        with (results / "sense_diagnosis.csv").open() as source:
            trials = list(csv.DictReader(source))
        self.assertEqual(len(trials), 60)
        self.assertEqual(set(failures), {r["seed"] for r in trials})
        for r in trials:
            base = failures[r["seed"]]
            for field in ("pitch", "phase", "reverse"):
                self.assertEqual(r[field], base[field])
            if r["mode"] == "magnetic" and float(r["dt"]) == 0.001:
                self.assertEqual(r["events"], base["events"])
                self.assertAlmostEqual(
                    float(r["error"]), float(base["error"]), places=6
                )
            if r["mode"] == "ideal":
                self.assertFalse(r["trip"])

    def test_schedule(self):
        from simulation.power.readout import schedule

        for pitch in (12.5, 50 / 3, 25.0):
            local = schedule(pitch, "window")
            full = schedule(pitch, "global")
            self.assertEqual(local["points"], full["points"])
            self.assertLess(local["idleW"], local["activeW"])
            self.assertLess(local["activeW"], full["activeW"])
            self.assertGreaterEqual((local["links"] - 1) * 100, local["local"])
        self.assertEqual(schedule(50 / 3, "window")["local"], 100)

    def test_coverage(self):
        results = Path(__file__).resolve().parents[1] / "results"
        for label, count in (("scan", 288), ("holdout", 288), ("cold", 1728)):
            with (results / f"sense_{label}.csv").open() as source:
                entries = list(csv.DictReader(source))
            self.assertEqual(len(entries), count)
            if label == "cold":
                for r in entries:
                    self.assertEqual(
                        r["exact"] == "True", int(r["misses"]) + int(r["false"]) == 0
                    )
            else:
                self.assertEqual(
                    len(
                        set(
                            (r["pitch"], r["phase"], r["case"], r["seed"], r["reverse"])
                            for r in entries
                        )
                    ),
                    count,
                )
