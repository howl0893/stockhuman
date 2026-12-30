"""Held-out paired directions with the sequence braking and watchdog settings."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from random import Random
from math import sqrt
from simulation.geometry import write
from .study import QUEEN
from .engine import run


def cases():
    rng = Random(51639)
    for i in range(100):
        c = replace(
            QUEEN,
            watchdog=True,
            coast_factor=0.65,
            seed=1000 + i,
            static=rng.uniform(0.1, 0.16),
            kinetic=rng.uniform(0.065, 0.099),
            gap=rng.choice([2.7, 3.2]),
            latency=rng.choice([0.008, 0.016]),
            slew=rng.choice([150, 350]),
            offset=rng.uniform(-0.8, 0.8),
        )
        for rev in (False, True):
            yield replace(c, reverse=rev)
    for scene in ("corner", "edge"):
        for rev in (False, True):
            for gap in (2.7, 3.2):
                for halo in (False, True):
                    yield replace(
                        QUEEN,
                        scenario=scene,
                        reverse=rev,
                        mass=18,
                        duration=0.85,
                        coast_factor=0.65,
                        watchdog=True,
                        gap=gap,
                        halo=halo,
                    )


def wilson(passed, n):
    p = passed / n
    v = 1.96**2 / n
    return tuple(
        (p + v / 2 + s * sqrt(v * (p * (1 - p) + v / 4))) / (1 + v) for s in (-1, 1)
    )


def test_case(c):
    r = run(c, False)
    return dict(**asdict(c), **r["metrics"], events="|".join(r["events"]))


def crossover():
    """Hold direction, random stream and all disturbances fixed. Swap latency."""
    matched = (
        replace(c, latency=0.016 if c.latency == 0.008 else 0.008)
        for c in cases()
        if c.scenario == "narrow"
    )
    with ProcessPoolExecutor(max_workers=4) as pool:
        write(pool.map(test_case, matched, chunksize=4), "latency.csv")


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(test_case, cases(), chunksize=4))
    write(rows, "robustness.csv")
    for rev in (False, True):
        group = [r for r in rows if r["scenario"] == "narrow" and r["reverse"] == rev]
        count = sum(r["status"] == "pass" for r in group)
        print(rev, count, wilson(count, len(group)))

    crossover()
