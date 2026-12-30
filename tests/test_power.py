import csv
import json
import unittest
from dataclasses import replace

from simulation.motion.experiments import RUNS
from simulation.motion.engine import run
from simulation.power.coupling import Link
from simulation.power.duty import events, simulate
from simulation.power.motion import BASE, WEAK
from simulation.power.packaging import envelope, coupling
from simulation.power.system import Spec, Pack, Thermal, demand, loads, ocv
from simulation.screen import RESULTS


class ElectricalTests(unittest.TestCase):
    def test_constant_power_and_reserve(self):
        p = Pack(Spec(resistance=0, wh=20))
        d = demand(p.spec, "idle")
        x = p.sample(d, 3600)
        self.assertAlmostEqual(p.energy, 20 - d["input"])
        self.assertAlmostEqual(x["voltage"] * x["current"], d["input"])
        self.assertGreater(d["converter"], 0)
        p.sample(d, 3600 * 90)
        self.assertAlmostEqual(p.soc, 0.08)
        self.assertEqual(p.fault, "reserve")
        self.assertIsNone(p.sample(d, 1))

    def test_step_balance(self):
        s = Spec()
        p = Pack(s)
        x = p.sample(demand(s, "motion", 8, 0.7, 0.2), 0.04)
        self.assertLess(x["voltage"], x["ocv"])
        self.assertAlmostEqual(x["watts"], x["voltage"] * x["current"])
        self.assertAlmostEqual(p.used * 3600, 0.04 * (x["watts"] + x["cellLoss"]))
        self.assertAlmostEqual(
            x["watts"],
            sum(
                x[k]
                for k in (
                    "copper",
                    "driver",
                    "converter",
                    "exchange",
                    "aux",
                    "sensing",
                    "compute",
                )
            ),
        )

    def test_limits(self):
        for params in (dict(soc=1.1), dict(health=0), dict(continuous_a=5)):
            with self.assertRaises(ValueError):
                Pack(Spec(**params))
        s = Spec(continuous_a=0.5)
        p = Pack(s)
        d = demand(s, "motion", 9)
        self.assertEqual(p.sample(d, 4)["seconds"], 2)
        self.assertIn("sustained", p.fault)
        self.assertIsNone(Pack(s).sample(demand(s, "motion", 100), 0.001))

    def test_charge_and_no_regeneration(self):
        s = Spec(external_w=25, charge_w=5, soc=0.99)
        p = Pack(s)
        x = p.sample(demand(s, "idle"), 3600)
        self.assertTrue(x["charging"])
        self.assertLessEqual(p.soc, 1)
        self.assertGreater(p.soc, 0.99)
        p = Pack(Spec())
        x = p.sample(demand(p.spec, "motion", 1, 0.2, -2), 1)
        self.assertAlmostEqual(x["dump"], 0.8)
        self.assertGreater(x["watts"], 0)

    def test_thermal_flux(self):
        t = Thermal(Spec())
        t.step((6, 0, 0, 0, 0, 0), 1)
        self.assertEqual(t.t[0], 23)
        t.step([0] * 6, 1)
        self.assertGreater(t.t[1], 22)
        self.assertAlmostEqual(sum((x - 22) * c for x, c in zip(t.t, t.cap)), 6)
        t.step([0] * 6, 600)
        self.assertLess(max(t.t), 23)

    def test_convergence(self):
        def discharge(dt):
            p = Pack(Spec())
            for _ in range(int(240 / dt)):
                p.sample(demand(p.spec, "search"), dt)
            return p

        a, b = discharge(1), discharge(0.25)
        self.assertAlmostEqual(a.soc, b.soc, places=6)
        self.assertAlmostEqual(a.thermal.t[4], b.thermal.t[4], delta=0.04)

    def test_curve_direction(self):
        # Qualitative load ordering only. Molicel P42A nominal reference in docs.
        s = Spec(volts=3.6, resistance=0.016)
        self.assertGreater(ocv(s, 1), ocv(s, 0.5))
        self.assertAlmostEqual(ocv(s, 0.5) - 10 * s.resistance, 3.44)
        self.assertLess(
            ocv(s, 0.5) - 10 * s.resistance, ocv(s, 0.5) - 4.2 * s.resistance
        )


class WorkloadTests(unittest.TestCase):
    def test_motion_trip(self):
        full = run(BASE, False, link=Link(WEAK))
        trip = run(BASE, link=Link(replace(WEAK, soc=0.2)))
        self.assertEqual(full["metrics"]["status"], "pass")
        self.assertEqual(trip["metrics"]["status"], "invalid")
        self.assertIn("PWR-1 sag / current limit", trip["events"])
        self.assertEqual(trip["frames"][-1]["battery"]["watts"], 0)
        self.assertLess(trip["frames"][-1]["t"], 0.1)

    def test_modes(self):
        s = Spec()
        self.assertLess(loads(s, "sleep")["sensing"], loads(s, "idle")["sensing"])
        self.assertLess(loads(s, "idle")["sensing"], loads(s, "motion")["sensing"])
        self.assertEqual(list(events(s, seed=123)), list(events(s, seed=123)))
        a = simulate(s, "human")
        self.assertLess(a["copperWh"], simulate(s, "auto")["copperWh"])
        self.assertAlmostEqual(
            a["netWh"],
            sum(
                a[k + "Wh"]
                for k in (
                    "driver",
                    "compute",
                    "sensing",
                    "aux",
                    "copper",
                    "converter",
                    "cellLoss",
                )
            ),
        )
        self.assertEqual(a, simulate(s, "human"))

    def test_packaging(self):
        self.assertFalse(envelope(40, "under", 20)["fit"])
        self.assertFalse(envelope(60, "side", 25)["fit"])
        self.assertTrue(envelope(40, "under", 25)["fit"])
        self.assertTrue(
            all(r["extra_ohm"] > 0 and r["effective_uH"] < 150 for r in coupling())
        )

    def test_reference_replays(self):
        for catalog in ("powered", "coverage", "review", "matched", "gap"):
            for entry in json.loads((RUNS / (catalog + ".json")).read_text()):
                data = json.loads((RUNS / entry["file"]).read_text())
                self.assertEqual(entry["metrics"], data["metrics"])
                legs = (
                    [s for m in data["moves"] for s in m["steps"]]
                    if "moves" in data
                    else [data]
                )
                previous = None
                for leg in legs:
                    if leg["config"].get("ring") == "sides":
                        self.assertTrue(all(0 <= y <= 350 for _, y in leg["sites"]))
                    for f in leg["frames"]:
                        self.assertTrue(0 <= f["battery"]["soc"] <= 1)
                    if previous:
                        self.assertAlmostEqual(
                            previous, leg["frames"][0]["battery"]["soc"]
                        )
                    previous = leg["frames"][-1]["battery"]["soc"]

    def test_reduced_validation(self):
        with (RESULTS / "power_validation.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertEqual(row["status"], "pass")
            self.assertLess(abs(float(row["errorPct"])), 1)
            self.assertGreater(float(row["estimatePeak"]), float(row["fullPeak"]))


class CoverageTests(unittest.TestCase):
    def test_extended_case_and_home(self):
        with (RESULTS / "coverage.csv").open() as f:
            rows = [r for r in csv.DictReader(f) if r["name"] == "Extended"]
        self.assertEqual(
            [(int(r["sites"]), int(r["completed"])) for r in rows],
            [(784, 20), (616, 8)],
        )
        self.assertIn("SEL-2", rows[-1]["reason"])
        import chess

        with (RESULTS / "return_home.csv").open() as f:
            home = list(csv.DictReader(f))
        for n in (784, 616):
            rows = [r for r in home if int(r["sites"]) == n]
            self.assertEqual(rows[-1]["confirmed"], chess.STARTING_FEN)
            self.assertEqual(rows[4]["task"], "undo")
            self.assertFalse(any(r["reason"] for r in rows))
            self.assertTrue(
                all(
                    float(b["packWh"]) > float(a["packWh"])
                    for a, b in zip(rows, rows[1:])
                )
            )
