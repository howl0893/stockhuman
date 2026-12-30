import json
from dataclasses import replace
import unittest
import numpy as np
from simulation.motion.launch import HEAVY, run, Link, Spec
from simulation.motion.feedback_study import simulate
from simulation.motion.authority import bound
from simulation.motion.sequence import World, DEFAULT
from simulation.motion.storage import choose
from simulation.motion.experiments import RUNS
from simulation.construction import seams, stiffness
from simulation.game import line


class Integration(unittest.TestCase):
    def test_bank_release(self):
        c = replace(HEAVY, launch=True, banks=True)
        r = run(c, link=Link(Spec(soc=0.2)))
        self.assertEqual(r["metrics"]["status"], "pass")
        ij = np.rint(np.array(r["sites"]) * 3 / 50).astype(int) % 3
        groups = 3 * ij[:, 0] + ij[:, 1]
        for f in r["frames"]:
            occupied = groups[np.abs(f["amps"]) > 0]
            self.assertEqual(len(set(occupied)), len(occupied))
            self.assertLessEqual(max(abs(np.array(f["amps"]))), c.limit)

    def test_calibrated(self):
        r = simulate("Calibrated", 42, False, True)
        self.assertAlmostEqual(r["tracking"]["height"], 6.7)
        self.assertEqual(r["metrics"]["status"], "pass")
        for f in r["frames"]:
            obs = f["observation"]
            if obs["stamp"] is None:
                self.assertFalse(any(f["amps"]))
            else:
                self.assertLessEqual(obs["stamp"], f["t"] + 1e-9)

    def test_fail_closed(self):
        r = simulate("Lost tracking", 42, False, True)
        self.assertTrue(r["tracking"]["latched"])
        self.assertGreater(
            r["tracking"]["reacquired"], r["events"]["CTL-1 lost tracking"]
        )
        for f in r["frames"]:
            if f["t"] > 0.5:
                self.assertFalse(f["observation"]["enabled"])
                self.assertFalse(any(f["amps"]))

    def test_disabled_on_bad_calibration(self):
        r = simulate("Height error", 42, False, False)
        self.assertEqual(r["metrics"]["energy"], 0)
        self.assertTrue(r["tracking"]["latched"])

    def test_physical_bounds(self):
        self.assertGreater(bound(HEAVY, 20), bound(HEAVY, 17))
        self.assertGreater(stiffness(250, 5, 0.25), 8 * stiffness(125, 5, 0.25))
        self.assertEqual({r["interrupted"] for r in seams()}, {44, 56})

    def test_preflight_isolation(self):
        board, moves = line("exd5", "4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1")
        world = World(board, DEFAULT, True, True, True)
        before = world.rng.bit_generator.state
        xy = {k: p.copy() for k, p in world.layout.xy.items()}
        _, notes = choose(world, board, moves[0])
        self.assertEqual(sum(n["selected"] for n in notes), 1)
        self.assertEqual(world.rng.bit_generator.state, before)
        self.assertEqual(world.heat, {})
        for k, p in xy.items():
            np.testing.assert_array_equal(p, world.layout.xy[k])

    def test_clip_catalog(self):
        for entry in json.loads((RUNS / "feedback.json").read_text()):
            replay = json.loads((RUNS / entry["file"]).read_text())
            self.assertEqual(replay["metrics"], entry["metrics"])
