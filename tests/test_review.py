import csv
import unittest

import chess
import numpy as np

from simulation.motion.sequence import DEFAULT, World
from simulation.power.coupling import Link
from simulation.power.system import Spec
from simulation.power.transient import Buffer, trial
from simulation.screen import RESULTS
from simulation.connections import circuit, margins


class ReviewTests(unittest.TestCase):
    def test_turn_tradeoff(self):
        for div in (2, 3):

            def spare(p):
                return margins(div, 1.2, 0.45, 0, turn_pitch=p)["turn_mm"] - 0.06

            self.assertLess(spare(0.475), 0)
            self.assertGreater(spare(0.51), 0)
            self.assertLess(circuit(div, turn_pitch=0.51)[2], circuit(div)[2])

    def test_lane_mask(self):
        grid = World(chess.Board(), DEFAULT, "castle", True, True).grid
        outside = grid[(grid[:, 1] < 0) | (grid[:, 1] > 350)]
        self.assertEqual(len(grid), 670)
        self.assertEqual(len(outside), 54)
        self.assertTrue(np.all((outside[:, 0] >= 225) & (outside[:, 0] <= 375)))

    def test_step_response(self):
        b = Buffer(1000)
        b.voltage(10)
        d = dict(input=5.0, converter=1.0, efficiency=0.8)
        s = b.predict(d, 10, 0.001)
        self.assertAlmostEqual(d["sourceW"], 4 / np.e)
        b.accept(d, s, 0.001)
        self.assertAlmostEqual(b.energy, 0.05 - 0.004 * (1 - 1 / np.e))
        with self.assertRaises(ValueError):
            Link(Spec(regulated=False), b)
        with self.assertRaises(ValueError):
            Buffer(0)

    def test_low_charge_motion(self):
        for uf, expected in ((220, "invalid"), (4700, "pass")):
            row = trial(Spec(), uf, 0.0005)
            self.assertEqual(row["status"], expected)
            self.assertLess(abs(row["balanceJ"]), 1e-10)
            self.assertEqual("PWR-1 bus undervoltage" in row["events"], uf == 220)

    def test_perimeter_outcomes(self):
        with (RESULTS / "perimeter_trials.csv").open() as f:
            rows = list(csv.DictReader(f))
        for seed in ("42", "43"):
            for n, completed in (("616", 8), ("670", 40), ("784", 38)):
                group = [
                    r
                    for r in rows
                    if r["seed"] == seed and r["sites"] == n and r["pitch"] == "0.475"
                ]
                self.assertEqual(sum(r["status"] == "pass" for r in group), completed)
                if completed < 40:
                    self.assertEqual(group[-1]["reason"], "SEL-2 reserve")
