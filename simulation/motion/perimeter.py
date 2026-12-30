"""Full-state comparison through an extended legal Ruy López line."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from simulation.game import line
from simulation.power.lanes import LONG
from simulation.power.system import Spec
from simulation.power.coupling import Link
from simulation.geometry import write
from .sequence import DEFAULT, simulate, World

CONTINUATION = (
    " c4 c6 Nc3 Bb7 Bg5 Re8 Rc1 Bf8 a3 h6 Bh4 g6 Ba2 Bg7 b4 Qb8 c5 dxc5 dxc5 Nf8"
)


def trial(job):
    ring, seed, pitch = job
    b, ms = line(LONG + CONTINUATION)
    c = replace(DEFAULT, jitter=0.002, miss=0.02, seed=seed, turn_pitch=pitch)
    sites = len(World(b, c, ring, True, True).grid)
    r = simulate(
        "Ruy López",
        b,
        ms,
        c,
        ring=ring,
        record=False,
        small_first=True,
        recenter=True,
        direct_storage=True,
        link=Link(Spec(soc=0.2)),
    )
    rows = []
    for i, m in enumerate(r["moves"], 1):
        rows.append(
            dict(
                sites=sites,
                pitch=pitch,
                seed=seed,
                ply=i,
                san=m["san"],
                status=m["status"],
                legs=len(m["steps"]),
                copperJ=m["energy"],
                hotC=m["maxTemp"],
                reason=m.get("reason", ""),
                error=m.get("worstOffset"),
                packWh=m["steps"][-1]["metrics"]["packWh"] if m["steps"] else None,
            )
        )
    print(sites, seed, r["metrics"], rows[-1], flush=True)
    return rows


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        write(
            (
                r
                for group in pool.map(
                    trial,
                    [
                        (ring, seed, pitch)
                        for seed in (42, 43)
                        for ring in (True, "castle", "sides")
                        for pitch in (
                            (0.475, 0.51, 0.54) if ring == "castle" else (0.475,)
                        )
                    ],
                )
                for r in group
            ),
            "perimeter_trials.csv",
        )
