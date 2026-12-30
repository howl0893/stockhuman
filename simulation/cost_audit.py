"""Independent reconciliation of frozen M3 full-rim estimates, in USD."""

import csv
from pathlib import Path
from simulation.geometry import write

RESULTS = Path(__file__).resolve().parents[1] / "results"
TARGETS = dict(
    winding=100,
    drive=55,
    sensing=40,
    compute=35,
    power=40,
    wood=60,
    pieces=40,
    interconnect=30,
)


def baseline():
    with (RESULTS / "system_cost.csv").open() as f:
        for row in csv.DictReader(f):
            if row["sites"] != "784" or row["scenario"] != "base":
                continue
            numbers = {
                k: float(v) for k, v in row.items() if k not in ("scenario", "driver")
            }
            yield int(row["quantity"]), row["driver"], numbers


def reconcile():
    for qty, driver, a in baseline():
        shared = driver == "banked"
        sites = 28**2
        bridges = 9 if shared else sites
        fets = 4 * sites if shared else 0
        joints = sites * (8 + (14 if shared else 8)) + 16 * bridges + 3 * fets
        if joints != a["joints"]:
            raise ValueError("Joint count")
        bom = sum(
            a[k]
            for k in (
                "boards",
                "drivers",
                "controlAndSupport",
                "sensors",
                "computePowerPack",
                "woodPiecesMagnets",
            )
        )
        smt = joints * 0.0016
        started = bom + smt + a["assemblyTest"]
        scrap = started * (1 - a["usable"]) / a["usable"]
        commercial = started + scrap + a["setupPerUnit"]
        if abs(commercial - a["unitUSD"]) > 1e-6:
            raise ValueError("Cost mismatch")
        # One successful attempt with donated integration time and no scrapped board.
        yield dict(
            qty=qty,
            driver=driver,
            bridges=bridges,
            fets=fets,
            joints=joints,
            bom=bom,
            placement=smt,
            integration=a["assemblyTest"],
            scrap=scrap,
            setup=a["setupPerUnit"],
            firstAttempt=bom + smt + a["setupPerUnit"],
            commercial=commercial,
        )


def pareto():
    for qty, driver, a in baseline():
        if driver != "banked":
            continue
        items = {
            k: a[k]
            for k in (
                "boards",
                "drivers",
                "controlAndSupport",
                "sensors",
                "computePowerPack",
                "woodPiecesMagnets",
                "smt",
                "assemblyTest",
            )
        }
        items["setup"] = a["setupPerUnit"]
        items["yield burden"] = a["unitUSD"] - sum(items.values())
        running = 0
        for key, value in sorted(items.items(), key=lambda p: -p[1]):
            running += value
            saving = (
                0.25 * value / (1 if key in ("setup", "yield burden") else a["usable"])
            )
            yield dict(
                qty=qty,
                item=key,
                usd=value,
                percent=100 * value / a["unitUSD"],
                cumulativePct=100 * running / a["unitUSD"],
                savedIfCut25=saving,
            )


def allocation():
    for total in (250, 400, 500):
        for name, target in TARGETS.items():
            for count in (
                [784, 616, 484, 361] if name in ("winding", "drive", "sensing") else [1]
            ):
                yield dict(
                    target=total,
                    subsystem=name,
                    allowed=target * total / 400,
                    positions=count,
                    perPosition=target * total / 400 / count,
                )


if __name__ == "__main__":
    for key, fn in [("audit", reconcile), ("drivers", pareto), ("targets", allocation)]:
        write(fn(), "value_" + key + ".csv")
