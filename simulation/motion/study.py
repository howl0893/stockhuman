"""Compare strict channel allocations under shared disturbances."""

from dataclasses import asdict, replace
import random
from .engine import Config, run
from simulation.geometry import write

QUEEN = Config(
    "Adaptive · narrow queen",
    "narrow",
    strategy="adaptive",
    mass=22,
    strict=True,
    duration=1.08,
)


def cases():
    rng = random.Random(371)
    for seed in range(24):
        c = replace(
            QUEEN,
            seed=seed,
            static=rng.uniform(0.1, 0.16),
            kinetic=rng.uniform(0.065, 0.099),
            latency=rng.choice([0.008, 0.016]),
            slew=rng.choice([150, 350]),
            reverse=rng.choice([True, False]),
            offset=rng.uniform(-0.8, 0.8),
        )
        for strategy, n in [
            ("track", 9),
            ("adaptive", 9),
            ("adaptive", 6),
            ("adaptive", 4),
        ]:
            yield "paired", replace(c, strategy=strategy, channels=n)
    for dt in (0.002, 0.001, 0.0005, 0.00025):
        yield "resolution", replace(QUEEN, dt=dt)
    for div in (3, 2):
        for compact in (False, True):
            for scene in ("single", "edge", "corner", "narrow"):
                for rev in (False, True):
                    yield "architecture", replace(
                        QUEEN,
                        div=div,
                        compact_winding=compact,
                        scenario=scene,
                        reverse=rev,
                        mass=22 if scene == "narrow" else 18,
                        duration=1.08 if scene == "narrow" else 0.85,
                    )
    for gap in (2.7, 3.2):
        for duration in (0.8, 1.08, 1.35, 1.8):
            for strategy in ("track", "adaptive"):
                yield "pace", replace(
                    QUEEN, gap=gap, duration=duration, strategy=strategy
                )


def rows():
    for group, c in cases():
        r = run(c, False, diagnostics=True)
        print(group, c.strategy, c.channels, r["metrics"]["status"], flush=True)
        yield dict(
            group=group, **asdict(c), **r["metrics"], events="|".join(r["events"])
        )


if __name__ == "__main__":
    write(rows(), "adaptive.csv")
