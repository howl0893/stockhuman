from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import json
from simulation.game import line, OPENINGS
from simulation.geometry import write
from simulation.power.coupling import Link
from simulation.power.system import Spec
from .sequence import DEFAULT, simulate
from .perimeter import LONG, CONTINUATION


def trial(args):
    name, seed, rank = args
    text = LONG + CONTINUATION if name == "Extended" else OPENINGS[name]
    r = simulate(
        name,
        *line(text),
        replace(DEFAULT, seed=seed, jitter=0.002, miss=0.02),
        record=False,
        small_first=True,
        recenter=True,
        rank_storage=rank,
        direct_storage=not rank,
        link=Link(Spec(soc=0.2))
    )
    print(name, seed, rank, r["metrics"]["completed"], flush=True)
    return dict(
        name=name,
        seed=seed,
        ranked=rank,
        **r["metrics"],
        reason=r["moves"][-1].get("reason", ""),
        candidates=json.dumps(
            [m["candidates"] for m in r["moves"] if "candidates" in m]
        )
    )


if __name__ == "__main__":
    cases = [("Extended", s, True) for s in (42, 43)] + [
        (n, 71, r)
        for n in ("Queen’s Gambit", "Sicilian Defense", "Ruy López")
        for r in (False, True)
    ]
    with ProcessPoolExecutor(3) as pool:
        write(pool.map(trial, cases), "storage_rank.csv")
