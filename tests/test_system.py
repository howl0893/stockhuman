import csv
import unittest
from pathlib import Path
from simulation.connections import circuit
from simulation.game_review import INPUT, inventory, geometry
from simulation.system_review import budget, coupon, network, prototype

ROOT = Path(__file__).resolve().parents[1]


class SystemReview(unittest.TestCase):
    def test_cost_and_yield(self):
        for shared in (False, True):
            a, b, c = [budget(1, 784, shared, k) for k in ("low", "base", "high")]
            self.assertLess(a["unitUSD"], b["unitUSD"])
            self.assertLess(b["unitUSD"], c["unitUSD"])
            components = sum(
                b[k]
                for k in (
                    "sensors",
                    "drivers",
                    "controlAndSupport",
                    "boards",
                    "computePowerPack",
                    "woodPiecesMagnets",
                    "smt",
                    "assemblyTest",
                )
            )
            self.assertAlmostEqual(
                (b["unitUSD"] - b["setupPerUnit"]) * b["usable"], components
            )
        self.assertEqual(
            sum(
                r["base"] for r in prototype() if r["scope"] in ("material", "one coil")
            ),
            197,
        )

    def test_winding(self):
        with self.assertRaises(ValueError):
            circuit(3, pair_spacing=2.0)
        sample = [
            r
            for r in coupon()
            if r["gap"] == 3.2 and r["turnPitch"] == 0.51 and r["offset"] == -10
        ]
        self.assertGreater(sample[0]["pullMarginMN"], 0)
        self.assertLess(sample[-1]["pullMarginMN"], 0)
        for row in network():
            self.assertEqual(row["coilEnds"], 2 * row["sites"])
            if row["driver"] == "banked":
                self.assertEqual(row["selectorFets"], 4 * row["sites"])
                self.assertGreater(row["additionalLossW"], row["oldDriverAllowanceW"])

    def test_game_evidence(self):
        with (ROOT / "results/game_review.csv").open() as data:
            results = list(csv.DictReader(data))
        self.assertEqual(len(results), 30)
        for row in INPUT.read_text().splitlines():
            name, san = row.split(" ", 1)
            plies, captures, overflow = inventory(san)
            self.assertGreater(captures, 16)
            self.assertLessEqual(overflow, plies)
            self.assertEqual(geometry(san, 784)["completed"], plies)
            self.assertLess(geometry(san, 670)["completed"], overflow)
            for saved in results:
                if saved["game"] == name:
                    self.assertEqual(int(saved["plies"]), plies)
                    self.assertEqual(int(saved["captures"]), captures)
                    self.assertLessEqual(int(saved["completed"]), plies)
                    self.assertEqual(
                        bool(saved["reason"]), int(saved["completed"]) < plies
                    )
