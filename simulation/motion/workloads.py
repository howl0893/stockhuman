"""Generate opening, move and repetition evidence and offline replay additions."""

import json
from dataclasses import replace
import numpy as np
from simulation.game import line, OPENINGS
from simulation.geometry import write
from simulation.routes import Layout, Blocked
from .sequence import DEFAULT, simulate
from .experiments import RUNS
from .study import QUEEN
from .engine import run


def geometry():
    for name, text in OPENINGS.items():
        for ring in (False, True):
            b, ms = line(text)
            l = Layout(b, ring=ring)
            for m in ms:
                san = b.san(m)
                row = dict(opening=name, ring=ring, san=san)
                try:
                    legs, l.occupancy, l.stored = l.plan(b, m)
                except Blocked as e:
                    yield dict(**row, legs=0, mm=0, route=str(e))
                    break
                distance = 0.0
                for leg in legs:
                    distance += np.linalg.norm(l.xy[leg.actor] - leg.goal)
                    l.xy[leg.actor] = leg.goal
                yield dict(
                    **row,
                    legs=len(legs),
                    mm=round(distance, 3),
                    route=" | ".join(
                        f"{s.task} {s.actor} {s.goal.tolist()}" for s in legs
                    ),
                )
                b.push(m)


def catalog():
    index = []

    def save(key, data):
        path = RUNS / (key + ".json")
        path.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")))
        index.append(
            dict(
                file=path.name, **{k: data[k] for k in ("config", "schema", "metrics")}
            )
        )

    for name, opts in [
        ("Adaptive · narrow queen", {}),
        ("Adaptive · four outputs", dict(channels=4)),
        ("Adaptive · sparse grid", dict(div=2)),
    ]:
        save("control" + str(len(index)), run(replace(QUEEN, name=name, **opts)))

    def rows():
        for n, (name, text) in enumerate(
            [
                *OPENINGS.items(),
                ("Return cycle", "Nf3 Nf6 Ng1 Ng8 " * 3),
                ("Repeated rook", "Ra2 Rh7 Ra1 Rh8 " * 3),
                ("Italian · earlier coast", OPENINGS["Italian Game"]),
            ]
        ):
            args = (
                line(text, "4k2r/8/8/8/8/8/8/R3K3 w - - 0 1") if n == 6 else line(text)
            )
            c = replace(DEFAULT, coast_factor=1 if n == 7 else 0.65, watchdog=False)
            result = simulate(name, *args, c, ring=n != 6)
            print(
                name, result["metrics"], result["moves"][-1].get("reason"), flush=True
            )
            if n in (0, 2, 6, 7):
                save("line" + str(n), result)
            for m in result["moves"]:
                yield dict(
                    name=name,
                    san=m["san"],
                    status=m["status"],
                    legs=len(m["steps"]),
                    passed=sum(s["metrics"]["status"] == "pass" for s in m["steps"]),
                    planned=m.get("planned", 0),
                    energy=m["energy"],
                    maxTemp=m["maxTemp"],
                    offset=m.get("worstOffset"),
                    drift=m.get("parkedDrift"),
                    reason=m.get("reason", ""),
                )

    write(rows(), "openings.csv")
    (RUNS / "sequences.json").write_text(json.dumps(index, indent=2, allow_nan=False))


def guard():
    path = RUNS / "sequences.json"
    index = json.loads(path.read_text())[:7]
    for enabled in (False, True):
        key = "stall" + str(int(enabled)) + ".json"
        data = simulate(
            "Sicilian · " + ("watchdog" if enabled else "unguarded"),
            *line(OPENINGS["Sicilian Defense"]),
            replace(DEFAULT, watchdog=enabled),
        )
        (RUNS / key).write_text(
            json.dumps(data, allow_nan=False, separators=(",", ":"))
        )
        index.append(
            dict(file=key, **{k: data[k] for k in ("config", "schema", "metrics")})
        )
        print(key, data["metrics"], flush=True)
    path.write_text(json.dumps(index, indent=2, allow_nan=False))


if __name__ == "__main__":
    write(geometry(), "routes.csv")
    catalog()
    guard()
