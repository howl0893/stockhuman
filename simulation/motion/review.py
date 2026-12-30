"""Export paired castling and supply diagnostics for offline playback."""

import json
from dataclasses import replace
from .experiments import RUNS
from .perimeter import LONG
from .sequence import DEFAULT, simulate
from simulation.game import line
from simulation.power.coupling import Link
from simulation.power.system import Spec
from simulation.power.transient import trial


def catalog():
    entries = []

    def save(file, data):
        (RUNS / file).write_text(
            json.dumps(data, allow_nan=False, separators=(",", ":"))
        )
        entries.append(
            dict(
                file=file,
                **{k: data[k] for k in ("schema", "config", "metrics") if k in data},
            )
        )

    for ring, n in (("sides", 616), ("castle", 670)):
        b, m = line(LONG)
        data = simulate(
            f"Castling · {n}",
            b,
            m[:9],
            replace(DEFAULT, jitter=0.002, miss=0.02, seed=42),
            ring=ring,
            record=True,
            small_first=True,
            recenter=True,
            direct_storage=True,
            link=Link(Spec(soc=0.2)),
        )
        save(f"castle{n}.json", data)
    for uf in (220, 4700):
        save(f"bus{uf}.json", trial(Spec(), uf, 0.0005, True))
    (RUNS / "review.json").write_text(json.dumps(entries, indent=2))


if __name__ == "__main__":
    catalog()
