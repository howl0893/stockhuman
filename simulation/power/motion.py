"""Power-aware dynamics. Preserve unpowered reference catalogs."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace, asdict
from random import Random
import json
from simulation.motion.engine import run
from simulation.motion.study import QUEEN
from simulation.motion.experiments import RUNS
from simulation.geometry import write
from .coupling import Link
from .system import Spec

BASE = replace(QUEEN, coast_factor=0.65, watchdog=True)
WEAK = Spec(volts=3.7, peak_a=6, continuous_a=4, resistance=0.08)


def cases():
    rng = Random(902)
    for seed in range(16):
        c = replace(
            BASE,
            seed=400 + seed,
            reverse=bool(seed % 2),
            static=rng.uniform(0.1, 0.16),
            kinetic=rng.uniform(0.066, 0.098),
            offset=rng.uniform(-0.75, 0.75),
        )
        noisy = replace(c, jitter=0.004, miss=0.05)
        for label, trial in [
            ("baseline", c),
            ("timing", noisy),
            ("mass", replace(noisy, mass=rng.uniform(18, 28))),
            ("backing stress", replace(noisy, field_scale=0.9, inductance=0.00012)),
            ("slow scan", replace(c, sample=0.016, latency=0.016)),
        ]:
            yield label, trial, Spec(soc=0.2)
    for spec in [Spec(), WEAK, Spec(volts=7.4), Spec(health=0.8, ambient=5)]:
        for reg in (False, True):
            for charge in (1.0, 0.5, 0.2, 0.1):
                yield "bus", BASE, replace(spec, soc=charge, regulated=reg)


def trial(item):
    label, c, s = item
    link = Link(s)
    data = run(c, False, link=link)
    return dict(
        group=label,
        **asdict(c),
        **asdict(s),
        **data["metrics"],
        events="|".join(data["events"]),
    )


def catalog():
    entries = []
    for i, (name, s) in enumerate(
        [
            ("Regulated · full", Spec()),
            ("Regulated · 20%", Spec(soc=0.2)),
            ("Low rail · full", WEAK),
            ("Low rail · 20%", replace(WEAK, soc=0.2)),
            ("External · charging", Spec(soc=0.4, external_w=25, charge_w=5)),
            ("Aged · cold", Spec(health=0.8, ambient=5, soc=0.2)),
        ]
    ):
        r = run(replace(BASE, name=name), link=Link(s))
        path = RUNS / f"power{i}.json"
        path.write_text(json.dumps(r, allow_nan=False, separators=(",", ":")))
        entries.append(dict(file=path.name, config=r["config"], metrics=r["metrics"]))
    (RUNS / "powered.json").write_text(json.dumps(entries, indent=2))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        write(pool.map(trial, cases(), chunksize=4), "power_motion.csv")
    catalog()
