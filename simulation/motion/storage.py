"""Shortlist capture plans using independent preflight simulations."""

from copy import deepcopy
from dataclasses import replace
import numpy as np
from simulation.routes import Blocked, center


def choose(world, board, move):
    choices = []
    notes = []
    seen = set()
    for direct, index in [(True, 0), (False, 0), (False, 1), (False, 2)]:
        try:
            plan = world.layout.plan(board, move, direct, index)
        except Blocked:
            continue
        legs, occ, stored = plan
        key = tuple((l.actor, *l.goal) for l in legs)
        if key in seen:
            continue
        seen.add(key)
        # Do not use the future observation stream from the actual execution.
        w = deepcopy(world)
        w.rng = np.random.default_rng(1701)
        w.c = replace(w.c, seed=1701)
        w.initial = w.layout.xy.copy()
        w.drift = 0.0
        w.handled = {l.actor for l in legs}
        note = dict(
            slot=next(l.goal.tolist() for l in reversed(legs) if l.task == "store"),
            legs=len(legs),
            selected=False,
        )
        notes.append(note)
        reserve = float("inf")
        try:
            for leg in legs:
                r = w.execute(leg, False)
                reserve = min(reserve, r["metrics"]["parkedReserve"])
                note.update(reserve=reserve, copperJ=w.energy - world.energy)
                if r["metrics"]["status"] != "pass" or not w.stopped or w.drift > 0.5:
                    raise Blocked(", ".join(r["events"]) or "drift or residual state")
            targets = {k: center(s) for s, k in occ.items()} | stored
            if any(np.linalg.norm(w.layout.xy[k] - p) > 2 for k, p in targets.items()):
                raise Blocked("Accumulated square error")
        except Blocked as error:
            note["reason"] = str(error)
            continue
        choices.append(((-min(2.0, reserve), note["copperJ"], len(legs)), plan, note))
    if not choices:
        raise Blocked("No passing storage forecast")
    _, plan, winner = min(choices, key=lambda x: x[0])
    winner["selected"] = True
    return plan, notes
