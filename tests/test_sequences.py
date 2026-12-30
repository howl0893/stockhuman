"""Check rules, physical routes and independent replay invariants."""

from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import chess
import numpy as np
from simulation.game import line, read, OPENINGS
from simulation.routes import Layout, Blocked, obstacles, visible
from simulation.motion.sequence import DEFAULT, simulate
from simulation.motion.experiments import RUNS
from simulation.motion.study import QUEEN
from simulation.motion.engine import run


def replay(name):
    return json.loads((RUNS / (name + ".json")).read_text())


class RulesTests(unittest.TestCase):
    def test_pgn(self):
        with TemporaryDirectory() as root:
            p = Path(root) / "game.pgn"
            p.write_text("1. e4 e5 (1... c5) 2. Nf3 *\n")
            b, ms = read(p)
            self.assertEqual(ms, line("e4 e5 Nf3")[1])
            self.assertEqual(b.fen(), chess.STARTING_FEN)
        with self.assertRaises(ValueError):
            line("e5")

    def test_geometric_openings(self):
        for name, san in OPENINGS.items():
            b, ms = line(san)
            l = Layout(b, ring=True)
            for m in ms:
                steps, occ, stored = l.plan(b, m)
                for s in steps:
                    self.assertTrue(
                        visible(
                            l.xy[s.actor],
                            s.goal[None],
                            *obstacles(l.xy, l.radius, s.actor)
                        )[0],
                        name,
                    )
                    l.xy[s.actor] = s.goal
                b.push(m)
                l.occupancy, l.stored = occ, stored
                self.assertEqual(
                    {q: l.kind[k] for q, k in occ.items()},
                    {q: p.symbol() for q, p in b.piece_map().items()},
                )
                self.assertEqual(set(occ.values()) | set(stored), set(l.xy))

    def test_special_cases(self):
        b, ms = line("exd6", "4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2")
        with self.assertRaises(Blocked):
            Layout(b).plan(b, ms[0])
        legs, occ, slots = Layout(b, ring=True).plan(b, ms[0])
        self.assertIn("d5", slots)
        self.assertEqual(legs[0].task, "store")
        self.assertEqual(occ[chess.D6], "e5")
        b, ms = line("a8=Q+", "4k3/P7/8/8/8/8/8/4K3 w - - 0 1")
        r = simulate("exchange", b, ms)
        self.assertEqual(r["confirmed"], b.fen())
        self.assertEqual(r["metrics"]["attempted"], 0)
        self.assertIn("manual", r["moves"][0]["reason"])


class SequenceTests(unittest.TestCase):
    def test_approach(self):
        m = run(QUEEN, False)["metrics"]
        self.assertEqual(m["status"], "pass")
        self.assertEqual(m["breakaways"], 1)
        self.assertLess(m["energy"], 2.2)
        self.assertLess(m["backtrack"], 0.01)
        self.assertGreaterEqual(m["continuousRest"], 0.25)
        self.assertLessEqual(m["peakChannels"], QUEEN.channels)
        self.assertLess(m["workResidualJ"], 1e-10)

    def test_watchdog(self):
        r = run(replace(DEFAULT, limit=0.01))
        self.assertIn("CTL-1 stalled", r["events"])
        self.assertEqual(r["metrics"]["error"], 50)
        self.assertFalse(any(r["frames"][-1]["amps"]))

    def test_live_sequence(self):
        args = line("Ra2 Rh7 Ra1", "4k2r/8/8/8/8/8/8/R3K3 w - - 0 1")
        a = simulate("return", *args, ring=False)
        b = simulate("return", *args, ring=False, record=False)
        self.assertEqual(a["metrics"], b["metrics"])
        self.assertEqual(a["metrics"]["completed"], 3)
        first = a["moves"][0]["steps"][0]
        third = a["moves"][2]["steps"][0]
        self.assertNotEqual(first["goal"], third["start"])
        np.testing.assert_allclose(
            first["frames"][-1]["x"][0], third["start"], atol=1e-5
        )
        self.assertGreater(max(third["frames"][0]["temp"]), 20)
        self.assertEqual(args[0].turn, chess.WHITE)

    def test_sequence_contract(self):
        for entry in replay("sequences"):
            data = json.loads((RUNS / entry["file"]).read_text())
            self.assertEqual(entry["metrics"], data["metrics"])
            if data["schema"] == "stockhuman/1":
                continue
            prior = None
            temp = {}
            energy = elapsed = 0.0
            b = chess.Board(data["moves"][0]["before"])
            for move in data["moves"]:
                self.assertEqual(b.fen(), move["before"])
                m = b.parse_san(move["san"])
                for s in move["steps"]:
                    self.assertAlmostEqual(s["energyBefore"], energy)
                    self.assertAlmostEqual(s["timeBefore"], elapsed)
                    start, end = s["frames"][0], s["frames"][-1]
                    if prior is not None:
                        self.assertEqual(dict(zip(s["ids"], start["x"])), prior)
                    prior = dict(zip(s["ids"], end["x"]))
                    sites = list(map(tuple, s["sites"]))
                    self.assertEqual(start["temp"], [temp.get(p, 20) for p in sites])
                    temp.update(zip(sites, end["temp"]))
                    energy += end["energy"]
                    elapsed += end["t"]
                    self.assertTrue(
                        all(
                            t in [f["t"] for f in s["frames"]]
                            for t in s["events"].values()
                        )
                    )
                    if move["status"] == "pass":
                        self.assertEqual(s["metrics"]["status"], "pass")
                        self.assertGreaterEqual(
                            s["metrics"]["continuousRest"], 0.25 - 1e-8
                        )
                if move["status"] == "pass":
                    b.push(m)
                self.assertEqual(b.fen(), move["after"])
            self.assertEqual(b.fen(), data["confirmed"])
            self.assertAlmostEqual(energy, data["metrics"]["energy"])
            self.assertAlmostEqual(
                max(temp.values()), data["metrics"]["maxTemp"], places=4
            )

    def test_capture_strategies(self):
        hot, cold, direct = [replay(k) for k in ("stall0", "stall1", "policy3")]
        self.assertGreater(hot["metrics"]["maxTemp"], 70)
        self.assertLess(cold["metrics"]["maxTemp"], 30)
        self.assertEqual(cold["metrics"]["completed"], 5)
        self.assertIn("CTL-1", cold["moves"][-1]["reason"])
        self.assertEqual(cold["confirmed"], cold["moves"][-1]["before"])
        self.assertLess(cold["physical"]["d2"][0], 0)
        self.assertEqual(direct["metrics"]["completed"], 6)
        self.assertIn("d2", direct["moves"][-1]["storage"])


class StudyTests(unittest.TestCase):
    def test_latency_pairs(self):
        import csv
        from simulation.screen import RESULTS
        from simulation.motion.robustness import wilson

        def load(file):
            with (RESULTS / file).open() as f:
                return [r for r in csv.DictReader(f) if r["scenario"] == "narrow"]

        base = load("robustness.csv")
        swap = load("latency.csv")
        self.assertEqual(len(base), 200)
        for a, b in zip(base, swap, strict=True):
            self.assertEqual({a["latency"], b["latency"]}, {"0.008", "0.016"})
            for k in ("seed", "gap", "slew", "offset", "static", "kinetic", "reverse"):
                self.assertEqual(a[k], b[k])
        self.assertAlmostEqual(wilson(100, 100)[0], 0.963, places=3)

    def test_few_layers(self):
        from simulation.motion.engine import setup
        from simulation.motion.fields import Fields

        sites = setup(QUEEN)[-1]
        small = Fields(3, sites, compact=True)
        self.assertEqual(set(small.layers), {0, 1})
        self.assertLess(small.R, Fields(3, sites).R)
