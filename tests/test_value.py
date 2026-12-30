import unittest
from simulation.cost_audit import reconcile, pareto, TARGETS


class ValueTests(unittest.TestCase):
    def test_independent_totals(self):
        rows = list(reconcile())
        self.assertEqual(len(rows), 10)
        shared = {r["qty"]: r for r in rows if r["driver"] == "banked"}
        self.assertEqual(
            [round(shared[q]["commercial"]) for q in (1, 5, 10, 100, 1000)],
            [5578, 3771, 3037, 2043, 1520],
        )
        self.assertAlmostEqual(shared[1]["firstAttempt"], 3862.69)
        for qty, row in shared.items():
            parts = [r for r in pareto() if r["qty"] == qty]
            self.assertAlmostEqual(sum(r["usd"] for r in parts), row["commercial"])
            self.assertAlmostEqual(parts[-1]["cumulativePct"], 100)
        self.assertEqual(sum(TARGETS.values()), 400)

    def test_alternative_costs(self):
        from simulation.value_cost import compare, path

        cases = list(compare())
        self.assertEqual(len(cases), 30)
        for r in cases:
            self.assertGreater(r["yieldStress"], r["manufacture"])
            self.assertGreater(r["manufacture"], r["firstAttempt"])
            self.assertAlmostEqual(
                sum(
                    r[k]
                    for k in (
                        "winding",
                        "carrier",
                        "drive",
                        "sensing",
                        "compute",
                        "power",
                        "wood",
                        "pieces",
                        "harness",
                    )
                ),
                r["bom"],
            )
        milestones = list(path())
        self.assertEqual(
            sum(r["increment"] for r in milestones), milestones[-1]["cumulative"]
        )

    def test_winding(self):
        import numpy as np
        from simulation.value_motion import pancake, coupons
        from simulation.value_limits import ghost

        for d in (2, 3):
            _, dl, R = pancake(d)
            np.testing.assert_allclose(dl.sum(axis=0), 0, atol=1e-12)
            self.assertAlmostEqual(R, pancake(d, 144)[2], delta=0.001)
        pcb, wire = [r for r in coupons() if r["gap"] == 3.2 and r["diameter"] == 10]
        self.assertAlmostEqual(pcb["heavy"], 3.63, delta=0.01)
        self.assertAlmostEqual(wire["heavy"], 6.21, delta=0.01)
        self.assertLess(wire["power"], pcb["power"])
        adjacent, total = ghost(28)
        self.assertAlmostEqual(1 + 27 * adjacent, total)

    def test_shift(self):
        from simulation.motion.engine import setup
        from simulation.value_motion import HEAVY, run, Wire
        import numpy as np

        sites = setup(HEAVY, 25 / 3)[-1]
        np.testing.assert_allclose((sites * 3 / 50) % 1, 0.5, atol=1e-12)
        with self.assertRaises(ValueError):
            run(HEAVY, field_factory=Wire)

    def test_shift_screen_preserves_failures(self):
        import csv
        from simulation.cost_audit import RESULTS

        with (RESULTS / "value_phase.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 48)
        shifted = [r for r in rows if r["winding"] == "Shift"]
        for div, expected in [("2", 2), ("3", 16)]:
            self.assertEqual(
                sum(r["div"] == div and r["status"] == "pass" for r in shifted),
                expected,
            )
        self.assertTrue(
            any("SEL-2" in r["events"] and float(r["drift"]) < 0.5 for r in shifted)
        )
