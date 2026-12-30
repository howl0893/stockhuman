"""Construction scenarios in mm and a paired tolerance screen at 20% charge."""

from dataclasses import dataclass, asdict, replace
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from .geometry import write
from .motion.engine import run
from .power.motion import BASE
from .power.coupling import Link
from .power.system import Spec


@dataclass(frozen=True)
class Stack:
    wood: float = 1.8
    finish_bond: float = 0.4
    recess: float = 0.15
    glide: float = 0.2
    copper_depth: float = 0.15
    sensor_above: float = 0
    local_lift: float = 0

    def gap(self):
        return round(sum(asdict(self).values()), 5)


def stacks():
    for name, s in [
        ("thin", Stack(wood=1.6)),
        ("reference", Stack()),
        ("raised", Stack(local_lift=0.5)),
        ("sensor above", Stack(sensor_above=0.7)),
        ("thicker wood", Stack(wood=2.6)),
        ("combined", Stack(wood=2.6, sensor_above=0.7, local_lift=0.5)),
    ]:
        yield dict(
            name=name, **asdict(s), gap=s.gap(), allowance=round(2.7 - s.gap(), 5)
        )


def trial(job):
    gap, pitch = job
    for seed, rev, stress in product((42, 43), (False, True), (False, True)):
        c = replace(
            BASE,
            gap=gap,
            turn_pitch=pitch,
            seed=seed,
            reverse=rev,
            jitter=0.002,
            miss=0.02,
        )
        if stress:
            c = replace(c, mass=28, static=0.16, kinetic=0.098, offset=0.75)
        r = run(c, False, link=Link(Spec(soc=0.2)))
        yield dict(
            gap=gap,
            stress=stress,
            pitch=pitch,
            seed=seed,
            reverse=rev,
            **r["metrics"],
            events="|".join(r["events"]),
        )


def group(job):
    return list(trial(job))


def isolate():
    """Cross all four changes at nominal gap, holding pitch and seed fixed."""
    import json
    from .motion.experiments import RUNS

    entries = []
    for mass, us, uk, offset, rev in product(
        (22, 28), (0.12, 0.16), (0.08, 0.098), (0, 0.75), (False, True)
    ):
        save = not rev and (
            (mass, us, uk, offset) in [(22, 0.12, 0.08, 0), (28, 0.16, 0.098, 0.75)]
        )
        c = replace(
            BASE,
            turn_pitch=0.51,
            seed=42,
            jitter=0.002,
            miss=0.02,
            mass=mass,
            static=us,
            kinetic=uk,
            offset=offset,
            reverse=rev,
            name=f"Gap 2.7 · {mass} g " + ("reference" if mass == 22 else "stress"),
        )
        r = run(c, save, link=Link(Spec(soc=0.2)))
        if save:
            path = RUNS / f"gap{mass}.json"
            path.write_text(json.dumps(r, separators=(",", ":"), allow_nan=False))
            entries.append(
                dict(file=path.name, config=r["config"], metrics=r["metrics"])
            )
        yield dict(
            mass=mass,
            static=us,
            kinetic=uk,
            offset=offset,
            reverse=rev,
            **r["metrics"],
            events="|".join(r["events"]),
        )
    (RUNS / "gap.json").write_text(json.dumps(entries, indent=2))


if __name__ == "__main__":
    write(stacks(), "gap_stack.csv")
    gaps = sorted(
        {s["gap"] for s in stacks()} | {2.0, 2.5, 2.7, 3.0, 3.2, 3.5, 4.0, 5.0}
    )
    with ProcessPoolExecutor(3) as pool:
        write(
            (r for rows in pool.map(group, product(gaps, (0.51, 0.54))) for r in rows),
            "gap_motion.csv",
        )
    write(isolate(), "gap_factors.csv")
