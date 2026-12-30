"""Compare selective coverage with a complete powered perimeter and carry power along a game."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import json
from simulation.motion.experiments import RUNS
from simulation.motion.sequence import simulate, DEFAULT
from simulation.game import OPENINGS, line
from simulation.geometry import write
from .coupling import Link
from .system import Spec

# Extended legal mainline intent. Terminate at first physical failure.
LONG = "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7 Re1 b5 Bb3 d6 c3 O-O h3 Nb8 d4 Nbd7"


def trial(args):
    ring, name, san = args
    save = name == "Queen’s Gambit"
    link = Link(Spec(soc=0.2))
    title = ("Two strips" if ring == "sides" else "Full rim") + " · capture"
    r = simulate(
        title,
        *line(san),
        replace(DEFAULT, jitter=0.002, miss=0.02),
        ring=ring,
        record=save,
        small_first=True,
        recenter=True,
        direct_storage=True,
        link=link
    )
    if save:
        path = RUNS / ("sides.json" if ring == "sides" else "rim.json")
        path.write_text(json.dumps(r, allow_nan=False, separators=(",", ":")))
    last = r["moves"][-1]
    return dict(
        name=name,
        sites=616 if ring == "sides" else 784,
        **r["metrics"],
        last=last["san"],
        reason=last.get("reason", ""),
        packWh=r["packWh"],
        peakW=link.pack.peak
    )


def index():
    records = []
    for file in ("rim.json", "sides.json"):
        r = json.loads((RUNS / file).read_text())
        records.append(
            dict(file=file, **{k: r[k] for k in ("schema", "config", "metrics")})
        )
    (RUNS / "coverage.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    jobs = [
        (ring, n, san)
        for n, san in [
            ("Queen’s Gambit", OPENINGS["Queen’s Gambit"]),
            ("Sicilian Defense", OPENINGS["Sicilian Defense"]),
            ("Italian Game", OPENINGS["Italian Game"]),
            ("Extended", LONG),
        ]
        for ring in (True, "sides")
    ]
    with ProcessPoolExecutor(max_workers=4) as pool:
        write(pool.map(trial, jobs), "coverage.csv")
    index()
