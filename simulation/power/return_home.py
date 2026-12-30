"""Exercise a bounded physical undo and reset from a short capture history."""

import numpy as np
from simulation.motion.sequence import DEFAULT, World
from simulation.game import line, OPENINGS
from simulation.routes import Leg, Blocked, center
from simulation.geometry import write
from .system import Spec
from .coupling import Link


def home(ring=True):
    board, moves = line(OPENINGS["Queen’s Gambit"])
    world = World(board, DEFAULT, ring, True, True)
    world.link = Link(Spec())
    l = world.layout
    history = []

    def perform(legs, occ, stored):
        world.initial = l.xy.copy()
        world.handled = {s.actor for s in legs}
        world.drift = 0.0
        for step in legs:
            r = world.execute(step, False)
            if r["events"] or not world.stopped or world.drift > 0.5:
                raise Blocked(str(r["events"]) or "Unsettled")
        targets = {k: center(s) for s, k in occ.items()} | stored
        worst = max(np.linalg.norm(l.xy[k] - p) for k, p in targets.items())
        if worst > 2:
            raise Blocked("offset")
        l.occupancy, l.stored = occ, stored
        return worst

    def report(task, name, reason="", offset=None):
        return dict(
            sites=784 if ring is True else 616,
            task=task,
            move=name,
            confirmed=board.fen(),
            reason=reason,
            maxOffset=offset,
            packWh=world.link.pack.used,
            copperJ=world.energy,
            peakC=max(world.heat.values(), default=20),
        )

    try:
        for m in moves:
            task = "play"
            name = board.san(m)
            legs, occ, stored = l.plan(board, m, True)
            # Log logical targets. Only handles direct legs, one per actor.
            if len({leg.actor for leg in legs}) != len(legs):
                raise Blocked("Waypoints require a new inverse plan")
            targets = {k: center(s) for s, k in l.occupancy.items()}
            inverse = [
                Leg(leg.actor, targets[leg.actor], "return") for leg in reversed(legs)
            ]
            history.append((name, inverse, l.occupancy, l.stored))
            offset = perform(legs, occ, stored)
            board.push(m)
            yield report(task, name, offset=offset)
        while history:
            task = "undo" if len(history) == len(moves) else "reset"
            name, legs, occ, stored = history.pop()
            offset = perform(legs, occ, stored)
            board.pop()
            yield report(task, name, offset=offset)
    except Blocked as exc:
        yield report(task, name, str(exc))


if __name__ == "__main__":
    write((row for ring in (True, "sides") for row in home(ring)), "return_home.csv")
