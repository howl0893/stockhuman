"""Rest-to-rest sequence backend. Commit chess moves only at verified boundaries."""

import argparse
import json
from dataclasses import replace
from pathlib import Path
import numpy as np
from simulation.game import OPENINGS, line, read
from simulation.routes import Layout, Blocked, visible, obstacles, center
from simulation.pieces import pieces
from .engine import Config, run

DEFAULT = Config(strategy="adaptive", strict=True, coast_factor=0.65, watchdog=True)


class World:
    def __init__(self, board, c, ring, small_first, recenter):
        if c.offset or c.reverse or c.height or c.base:
            raise ValueError(
                "Sequence geometry comes from profiles and persistent positions"
            )
        self.layout = Layout(board, c.profile, ring, small_first, recenter)
        self.link = None
        self.heat = {}
        self.mu_by_id = {}
        self.rng = np.random.default_rng(c.seed)
        self.energy = 0.0
        self.elapsed = 0.0
        self.c = c
        self.stopped = True
        grid = (
            np.arange(-c.div if ring else 0, (8 if ring else 7) * c.div + 1)
            * 50
            / c.div
        )
        self.grid = np.array(
            [
                (i, j)
                for i in grid
                for j in grid
                if ring not in ("sides", "castle")
                or 0 <= j <= 350
                or (ring == "castle" and 225 <= i <= 375)
            ]
        )
        self.residual = {}

    def observe(self, pos):
        if len(self.watch):
            self.drift = max(
                self.drift,
                float(np.linalg.norm(pos[self.watch] - self.baseline, axis=1).max()),
            )

    def setup(self):
        l = self.layout
        kinds = "".join(l.kind[k] for k in self.ids)
        return (
            l.xy[self.ids[0]],
            self.goal,
            np.array([l.xy[k] for k in self.ids[1:]]).reshape(-1, 2),
            kinds,
            pieces(kinds, self.c.profile, self.c.com),
            self.sites,
        )

    def temperatures(self):
        return np.array([self.heat.get(tuple(p), 20.0) for p in self.sites])

    def finish(self, pos, v, I, temp, mu):
        self.layout.xy.update(zip(self.ids, pos.copy()))
        self.heat.update(zip(map(tuple, self.sites), temp))
        self.mu_by_id[self.ids[0]] = mu
        self.stopped = not np.any(v) and not np.any(I)
        self.residual = dict(
            ids=self.ids,
            velocity=v.tolist(),
            currents=I.tolist(),
            sites=self.sites.tolist(),
        )

    def execute(self, leg, record):
        l = self.layout
        if not self.stopped:
            raise Blocked("Residual motion or current")
        key = leg.actor
        start = l.xy[key]
        self.goal = leg.goal
        if not visible(start, self.goal[None], *obstacles(l.xy, l.radius, key))[0]:
            raise Blocked("Residual offsets consumed clearance")
        self.ids = [key] + [k for k in l.xy if k != key]
        self.watch = [i for i, k in enumerate(self.ids) if k not in self.handled]
        self.baseline = np.array([self.initial[self.ids[i]] for i in self.watch])
        self.mu = self.mu_by_id.get(key, 0.08)
        d = self.goal - start
        distance = np.linalg.norm(d)
        if distance < 1e-6:
            raise Blocked("Already at waypoint")
        u = np.clip((self.grid - start) @ d / (d @ d), 0, 1)
        self.sites = self.grid[
            np.linalg.norm(self.grid - start - u[:, None] * d, axis=1)
            <= 2.25 * 50 / self.c.div
        ]
        duration = round(0.25 + 0.0125 * distance, 3)
        c = replace(
            self.c, name=leg.task + " · " + key, scenario="sequence", duration=duration
        )
        prior = max(self.heat.values(), default=20.0)
        result = run(c, record, segment=self, link=self.link)
        result["config"]["ring"] = l.ring
        result.update(
            ids=self.ids,
            energyBefore=self.energy,
            tempBefore=prior,
            timeBefore=self.elapsed,
            task=leg.task,
        )
        self.energy += result["metrics"]["energy"]
        self.elapsed += (
            result["frames"][-1]["t"] if record else result["metrics"]["elapsed"]
        )
        return result


def simulate(
    name,
    board,
    moves,
    c=DEFAULT,
    ring=True,
    record=True,
    small_first=False,
    recenter=False,
    direct_storage=False,
    link=None,
    plan_hook=None,
    record_plies=None,
    rank_storage=False,
):
    if rank_storage and (plan_hook or direct_storage):
        raise ValueError("Choose a single storage policy")
    if not moves:
        raise ValueError("Empty sequence")
    board = board.copy()
    w = World(board, c, ring, small_first, recenter)
    w.link = link
    l = w.layout
    history = []
    legs_passed = completed = 0
    for m in moves:
        if not board.is_legal(m):
            raise ValueError("Illegal mainline move")
        item = dict(
            san=board.san(m), uci=m.uci(), before=board.fen(), steps=[], status="fail"
        )
        history.append(item)
        try:
            plan = lambda: l.plan(board, m, direct_storage)
            if rank_storage and board.is_capture(m):
                from .storage import choose

                (legs, occ, stored), item["candidates"] = choose(w, board, m)
            else:
                legs, occ, stored = (
                    plan_hook(len(history), plan) if plan_hook else plan()
                )
            item["planned"] = len(legs)
            w.initial = l.xy.copy()
            w.drift = 0.0
            w.handled = {leg.actor for leg in legs}
            for leg in legs:
                r = w.execute(
                    leg,
                    record and (record_plies is None or len(history) in record_plies),
                )
                item["steps"].append(r)
                item["parkedDrift"] = w.drift
                if w.drift > 0.5:
                    raise Blocked("SEL-1 across physical legs")
                if r["metrics"]["status"] != "pass" or not w.stopped:
                    raise Blocked(", ".join(r["events"]) or "Residual state")
                legs_passed += 1
            targets = {k: center(s) for s, k in occ.items()} | stored
            item["worstOffset"] = max(
                float(np.linalg.norm(l.xy[k] - p)) for k, p in targets.items()
            )
            if item["worstOffset"] > 2:
                raise Blocked("Accumulated square error")
            l.occupancy, l.stored = occ, stored
            board.push(m)
            completed += 1
            item["status"] = "pass"
        except Blocked as e:
            item["reason"] = str(e)
        item.update(
            after=board.fen(),
            storage=l.stored.copy(),
            energy=w.energy,
            maxTemp=max(w.heat.values(), default=20.0),
        )
        if item["status"] != "pass":
            break
    count = sum(len(m["steps"]) for m in history)
    return dict(
        schema="stockhuman/sequence1",
        source="simulation",
        config=dict(
            name=name,
            ring=ring,
            smallFirst=small_first,
            recenter=recenter,
            directStorage=direct_storage,
            rankStorage=rank_storage,
        ),
        moves=history,
        metrics=dict(
            status="pass" if completed == len(moves) else "fail",
            completed=completed,
            requested=len(moves),
            legsPassed=legs_passed,
            attempted=count,
            energy=w.energy,
            maxTemp=max(w.heat.values(), default=20.0),
            elapsed=w.elapsed,
        ),
        **({"packWh": link.pack.used, "endSoc": link.pack.soc} if link else {}),
        physical={k: p.tolist() for k, p in l.xy.items()},
        residual=w.residual,
        confirmed=board.fen(),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--pgn", type=Path)
    g.add_argument("--opening", choices=OPENINGS)
    g.add_argument("--san")
    p.add_argument("--plies", type=int)
    p.add_argument("--small-first", action="store_true")
    p.add_argument("--battery-wh", type=float)
    p.add_argument("--soc", type=float, default=1.0)
    storage = p.add_mutually_exclusive_group()
    storage.add_argument("--direct-storage", action="store_true")
    storage.add_argument("--rank-storage", action="store_true")
    p.add_argument("--recenter", action="store_true")
    perimeter = p.add_mutually_exclusive_group()
    perimeter.add_argument("--no-ring", action="store_true")
    perimeter.add_argument("--castle-lanes", action="store_true")
    perimeter.add_argument("--side-strips", action="store_true")
    p.add_argument("--coast-factor", type=float, default=0.65)
    p.add_argument("--channels", type=int, default=9)
    p.add_argument(
        "--profile", default="light", choices=["light", "compact", "ballast", "world"]
    )
    a = p.parse_args()
    b, m = read(a.pgn) if a.pgn else line(a.san or OPENINGS[a.opening])
    if a.plies is not None and a.plies < 1:
        p.error("Expected positive ply count")
    if a.output.exists():
        p.error("Output exists")
    from simulation.power.system import Spec
    from simulation.power.coupling import Link

    link = Link(Spec(wh=a.battery_wh, soc=a.soc)) if a.battery_wh is not None else None
    data = simulate(
        a.opening or "Mainline",
        b,
        m[: a.plies],
        replace(
            DEFAULT, coast_factor=a.coast_factor, channels=a.channels, profile=a.profile
        ),
        "castle" if a.castle_lanes else "sides" if a.side_strips else not a.no_ring,
        small_first=a.small_first,
        recenter=a.recenter,
        direct_storage=a.direct_storage,
        rank_storage=a.rank_storage,
        link=link,
    )
    with a.output.open("x") as f:
        json.dump(data, f, allow_nan=False, separators=(",", ":"))
    print(data["metrics"], data["moves"][-1].get("reason", ""))


if __name__ == "__main__":
    main()
