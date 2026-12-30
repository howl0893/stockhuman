"""Signed offset stress, connectivity and step-size screen."""

from dataclasses import replace
from itertools import product
from concurrent.futures import ProcessPoolExecutor
from simulation.geometry import write
from simulation.power.motion import BASE, Link, Spec
from .engine import run

HEAVY = replace(
    BASE,
    turn_pitch=0.51,
    mass=28,
    static=0.16,
    kinetic=0.098,
    jitter=0.002,
    miss=0.02,
    offset=0.75,
)


def cases():
    for seed, rev, offset, gap in product(
        (42, 43, 71), (False, True), (-0.75, 0.75), (2.7, 3.2)
    ):
        for launch, banks in ((False, False), (True, False), (True, True)):
            yield replace(
                HEAVY,
                seed=seed,
                reverse=rev,
                offset=offset,
                gap=gap,
                launch=launch,
                banks=banks,
            )
    for dt, rev, offset in product((0.0005, 0.00025), (False, True), (-0.75, 0.75)):
        yield replace(HEAVY, launch=True, dt=dt, reverse=rev, offset=offset)


def trial(c):
    r = run(c, False, link=Link(Spec(soc=0.2)))
    return dict(
        seed=c.seed,
        reverse=c.reverse,
        offset=c.offset,
        gap=c.gap,
        launch=c.launch,
        banks=c.banks,
        dt=c.dt,
        **r["metrics"],
        events="|".join(r["events"])
    )


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        write(pool.map(trial, cases()), "breakaway.csv")
