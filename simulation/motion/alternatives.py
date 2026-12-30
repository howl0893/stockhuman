"""Controlled alternative blocker and restoration targets."""

import json
from dataclasses import replace
from simulation.game import OPENINGS, line
from simulation.geometry import write
from .sequence import simulate, DEFAULT
from .experiments import RUNS


def rows():
    for n, (name, san, watch, center) in enumerate(
        [
            ("Sicilian · pawn first", OPENINGS["Sicilian Defense"], False, False),
            ("Sicilian · protected", OPENINGS["Sicilian Defense"], True, False),
            ("Italian · pawn first", OPENINGS["Italian Game"], True, False),
            ("Return · previous position", "Nf3 Nf6 Ng1 Ng8 " * 3, True, False),
            ("Return · square center", "Nf3 Nf6 Ng1 Ng8 " * 3, True, True),
        ]
    ):
        data = simulate(
            name,
            *line(san),
            replace(DEFAULT, watchdog=watch),
            small_first=True,
            recenter=center,
            record=n == 2,
        )
        if n == 2:
            (RUNS / f"policy{n}.json").write_text(
                json.dumps(data, allow_nan=False, separators=(",", ":"))
            )
        m = data["moves"][-1]
        print(name, data["metrics"], m.get("reason"), flush=True)
        yield dict(
            name=name,
            **data["metrics"],
            last=m["san"],
            reason=m.get("reason", ""),
            worstOffset=m.get("worstOffset"),
        )


def direct():
    data = simulate(
        "Sicilian · direct storage",
        *line(OPENINGS["Sicilian Defense"]),
        direct_storage=True,
    )
    print(data["metrics"])
    (RUNS / "policy3.json").write_text(
        json.dumps(data, allow_nan=False, separators=(",", ":"))
    )


def append():
    path = RUNS / "sequences.json"
    index = json.loads(path.read_text())[:9]
    for n in (2, 3):
        key = f"policy{n}.json"
        data = json.loads((RUNS / key).read_text())
        index.append(
            dict(file=key, **{k: data[k] for k in ("config", "schema", "metrics")})
        )
    path.write_text(json.dumps(index, indent=2, allow_nan=False))


if __name__ == "__main__":
    write(rows(), "alternatives.csv")
    direct()
    append()
