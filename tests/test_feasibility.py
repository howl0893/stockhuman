import unittest
import csv
import json
import numpy as np
from simulation.gap import Stack
from simulation.sensing import field, estimate, transfer
from simulation.screen import RESULTS
from simulation.motion.experiments import RUNS
from simulation.motion.sequence import simulate
from simulation.game import line


def rows(name):
    with (RESULTS / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


class Feasibility(unittest.TestCase):
    def test_frozen_intent(self):
        b, m = line("e4")
        tape = {}

        def store(i, plan):
            tape[i] = plan()
            return tape[i]

        first = simulate("control", b, m, record=False, plan_hook=store)
        other = simulate("control", b, m, record=False, plan_hook=lambda i, p: tape[i])
        self.assertEqual(first, other)

    def test_paired_storage(self):
        data = rows("matched")
        for seed in ("42", "43"):

            def group(grid, plan):
                return [
                    r
                    for r in data
                    if r["seed"] == seed and r["sites"] == grid and r["source"] == plan
                ]

            native = group("784", "784")
            forced = group("784", "670")
            reference = group("670", "670")
            intent = lambda rs: [(r["actor"], r["task"], r["gx"], r["gy"]) for r in rs]
            self.assertEqual(intent(forced), intent(reference))
            self.assertEqual(intent(native[:-1]), intent(forced[: len(native) - 1]))
            self.assertEqual(native[-1]["critical"], "b2")
            self.assertLess(float(native[-1]["reserve"]), 0)
            self.assertEqual(forced[-1]["ply"], "40")
            self.assertTrue(all(r["status"] == "pass" for r in forced))

    def test_stack(self):
        self.assertEqual(Stack().gap(), 2.7)
        self.assertEqual(Stack(sensor_above=0.7).gap(), 3.4)
        self.assertEqual(Stack(local_lift=0.5).gap(), 3.2)

    def test_interaction(self):
        data = rows("gap_factors")
        self.assertEqual(len(data), 32)
        for r in data:
            stalled = (
                float(r["mass"]) == 28
                and float(r["static"]) == 0.16
                and float(r["offset"]) == 0.75
            )
            self.assertEqual(stalled, "stalled" in r["events"])

    def test_observation(self):
        probes = np.array([[0.0, 0], [10.0, 0], [0.0, 10.0], [10.0, 10.0]])
        xy = np.array([4.0, 6.0])
        y = field(probes, [xy], 6.7)
        np.testing.assert_allclose(
            estimate(probes, y, np.array([5.0, 5.0]), 6.7), xy, atol=0.001
        )
        np.testing.assert_allclose(field(probes, [xy, xy], 6.7), 2 * y)

    def test_coil_resolution(self):
        def response(n):
            return transfer(
                np.array([[0.0, 0], [8.0, 2]]), np.array([[0.0, 0]]), [0], n
            )

        np.testing.assert_allclose(response(96), response(144), rtol=0.003)

    def test_trace(self):
        t = json.loads((RUNS / "localization.json").read_text())
        self.assertEqual(len(t["samples"]), 198)
        self.assertLess(max(s["error"] for s in t["samples"]), 0.31)
        self.assertEqual(len(rows("sensing")), 30)
