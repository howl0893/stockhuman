"""Separate legal inventory, ideal geometry and persistent movement evidence."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from .game import line
from .geometry import write
from .routes import Layout, Blocked
from .motion.matched import GRIDS, DEFAULT, Link, Spec, simulate

INPUT = Path(__file__).parent / "fixtures/stress.san"


def inventory(text):
    board, moves = line(text)
    captures = 0
    overflow = None
    for i, m in enumerate(moves, 1):
        if board.is_game_over():
            raise ValueError("Moves after termination")
        captures += board.is_capture(m)
        if captures > 16 and overflow is None:
            overflow = i
        board.push(m)
    if not board.is_checkmate():
        raise ValueError("Expected terminal workload")
    return len(moves), captures, overflow


def geometry(text, sites, clear=False):
    board, moves = line(text)
    layout = Layout(board, "light", GRIDS[sites], True, True)
    legs = visits = 0
    reason = ""
    for m in moves:
        try:
            physical, occ, stored = layout.plan(board, m, True)
        except Blocked as exc:
            reason = str(exc)
            break
        for leg in physical:
            layout.xy[leg.actor] = leg.goal
        layout.occupancy = occ
        layout.stored = stored
        if clear and stored:
            for key in stored:
                del layout.xy[key]
            visits += 1
            layout.stored = {}
        board.push(m)
        legs += len(physical)
    return dict(
        mode="assist" if clear else "geometry",
        completed=board.ply(),
        legs=legs,
        interventions=visits,
        reason=reason,
        peakC=None,
        packWh=None,
    )


def motion(text, sites, boost):
    r = simulate(
        "Inventory stress",
        *line(text),
        replace(
            DEFAULT, turn_pitch=0.51, jitter=0.002, miss=0.02, seed=42, launch=boost
        ),
        ring=GRIDS[sites],
        record=False,
        small_first=True,
        recenter=True,
        direct_storage=True,
        link=Link(Spec(soc=0.2, active_sensor=0.81315))
    )
    a = r["metrics"]
    return dict(
        mode="boost" if boost else "motion",
        completed=a["completed"],
        legs=a["legsPassed"],
        interventions=0,
        reason=r["moves"][-1].get("reason", ""),
        peakC=a["maxTemp"],
        packWh=r["packWh"],
    )


def trial(job):
    name, text, sites = job
    plies, captures, overflow = inventory(text)
    cases = [geometry(text, sites), geometry(text, sites, True)]
    if sites in (670, 784):
        cases.extend(motion(text, sites, b) for b in (False, True))
    return [
        dict(
            game=name,
            sites=sites,
            plies=plies,
            captures=captures,
            overflow16=overflow,
            **case
        )
        for case in cases
    ]


if __name__ == "__main__":
    jobs = [
        (*row.split(" ", 1), sites)
        for row in INPUT.read_text().splitlines()
        for sites in GRIDS
    ]
    with ProcessPoolExecutor(3) as pool:
        write((r for group in pool.map(trial, jobs) for r in group), "game_review.csv")
