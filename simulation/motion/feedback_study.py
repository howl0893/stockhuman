"""Causal observations, nine independent drivers or nine fixed banks."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
import json
from .launch import HEAVY, Link, Spec, run
from .magnetic import Probe
from .experiments import RUNS
from simulation.geometry import write

CASES = {
    "Calibrated": Probe(),
    "Height error": Probe(calibrate=False),
    "Clip mask": Probe(limit=25),
    "Coarse": Probe(pitch=50 / 3),
    "Short gap": Probe(outage=0.016),
    "Lost tracking": Probe(outage=0.08),
    "Banks": Probe(),
}


def simulate(name, seed, rev, save=False):
    c = replace(
        HEAVY,
        launch=True,
        seed=seed,
        reverse=rev,
        banks=name == "Banks",
        name="Bz · " + name,
    )
    return run(c, save, link=Link(Spec(soc=0.2)), probe=CASES[name])


def trial(args):
    name, seed, rev = args
    r = simulate(*args)
    return dict(
        case=name,
        seed=seed,
        reverse=rev,
        **r["tracking"],
        **r["metrics"],
        events="|".join(r["events"])
    )


def catalog():
    entries = []
    for name in ("Launch assist", "Calibrated", "Lost tracking"):
        if name == "Launch assist":
            r = run(replace(HEAVY, launch=True, name=name), link=Link(Spec(soc=0.2)))
        else:
            r = simulate(name, 42, False, True)
        path = RUNS / ("feedback" + str(len(entries)) + ".json")
        path.write_text(json.dumps(r, separators=(",", ":"), allow_nan=False))
        entries.append(dict(file=path.name, metrics=r["metrics"], config=r["config"]))
    (RUNS / "feedback.json").write_text(json.dumps(entries, indent=2))


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        write(
            pool.map(trial, product(CASES, (42, 43, 71), (False, True))), "feedback.csv"
        )
    catalog()
