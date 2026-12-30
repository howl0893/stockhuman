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
