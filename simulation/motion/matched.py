"""Replay exact physical intents from the 670-site reference on other arrays."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import json
from .perimeter import LONG, CONTINUATION
from .sequence import DEFAULT, simulate
from .experiments import RUNS
from simulation.game import line
from simulation.geometry import write
from simulation.power.coupling import Link
from simulation.power.system import Spec

GRIDS = {616: "sides", 670: "castle", 784: True}


def study(seed):
    tape = {}

    def save(i, make):
        tape[i] = make()
        return tape[i]

    def replay(i, make):
        return tape[i]

    rows = []
    entries = []
    for sites, frozen in [
        (670, False),
        (616, False),
        (784, False),
        (616, True),
        (784, True),
    ]:
        source = 670 if frozen else sites
        r = simulate(
            "Matched",
            *line(LONG + CONTINUATION),
            replace(DEFAULT, jitter=0.002, miss=0.02, seed=seed),
            ring=GRIDS[sites],
            record=seed == 42,
            record_plies={9, 39},
            small_first=True,
            recenter=True,
            direct_storage=True,
            link=Link(Spec(soc=0.2)),
            plan_hook=replay if frozen else save if sites == 670 else None,
        )
        if sites == 670 and r["metrics"]["completed"] != 40:
            raise RuntimeError("Incomplete reference tape")
        print(seed, sites, source, r["metrics"]["completed"], flush=True)
        for ply, m in enumerate(r["moves"], 1):
            for j, s in enumerate(m["steps"], 1):
                a = s["metrics"]
                rows.append(
                    dict(
                        seed=seed,
                        sites=sites,
                        source=source,
                        ply=ply,
                        san=m["san"],
                        leg=j,
                        task=s["task"],
                        actor=s["ids"][0],
                        x=s["start"][0],
                        y=s["start"][1],
                        gx=s["goal"][0],
                        gy=s["goal"][1],
                        localSites=len(s["sites"]),
                        reserve=a["parkedReserve"],
                        critical=a["criticalId"],
                        time=a["reserveTime"],
                        error=a["error"],
                        energy=a["energy"],
                        status=a["status"],
                        reason=m.get("reason", ""),
                    )
                )
                if seed == 42 and ply == 39 and j == 1:
                    s["config"]["name"] = f"dxc5 · {sites} / plan {source}"
                    s["context"] = dict(
                        ply=ply, seed=seed, sites=sites, plan=source, fen=m["before"]
                    )
                    path = RUNS / f"matched{sites}_{source}.json"
                    path.write_text(
                        json.dumps(s, separators=(",", ":"), allow_nan=False)
                    )
                    entries.append(dict(file=path.name, config=s["config"], metrics=a))
    if entries:
        (RUNS / "matched.json").write_text(json.dumps(entries, indent=2))
    return rows


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        write((r for batch in pool.map(study, [42, 43]) for r in batch), "matched.csv")
