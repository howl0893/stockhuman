"""Counterfactual controls only. Never use an oracle for feasibility scoring."""

from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .scan import Rolling, fixture, run, Link, Spec
from simulation.geometry import write

FAILURES = [
    (12.5, 0.125, 1001, False),
    (50 / 3, 0.125, 811, True),
    (50 / 3, 0.375, 977, True),
    (50 / 3, 0.875, 1003, False),
]


class Diagnostic(Rolling):
    """Preserve 1 ms bank timing at every mechanical refinement."""

    def __init__(self, c, *args, mode):
        super().__init__(replace(c, dt=0.001), *args)
        self.mode = mode
        self.record = False
        self.last_read = None
        self.first_move = None
        self.max_v_error = 0.0

    def sample(self, t, pos, v, I, slope):
        obs = self.observer
        before = len(obs.queue)
        super().sample(t, pos, v, I, slope)
        if len(obs.queue) > before:
            delivery, stamp, x, u = obs.queue[-1]
            self.max_v_error = max(self.max_v_error, np.linalg.norm(v[0] - u))
            # Substitute only the queued values after the magnetic fit and gate.
            # Timing, missed packets and the observer's internal state stay causal.
            obs.queue[-1] = (
                delivery,
                stamp,
                pos[0].copy() if self.mode in ("xy", "both") else x,
                v[0].copy() if self.mode in ("velocity", "both") else u,
            )

    def read(self, t, pos, I, v):
        if self.first_move is None and np.linalg.norm(v[0]) >= 1:
            self.first_move = t
        if abs(t * 1000 - round(t * 1000)) < 1e-7:
            self.last_read = super().read(t, pos, I, v)
        return self.last_read


def diagnose(job):
    (pitch, phase, seed, reverse), dt, mode = job
    c, s = fixture((pitch, phase, "blind", seed, reverse))
    c = replace(c, dt=dt)
    holder = []

    def factory(*args):
        obj = Diagnostic(*args, mode=mode)
        holder.append(obj)
        return obj

    kwargs = dict(instrument=factory, probe=s)
    if mode == "ideal":
        c = replace(c, feedback="ideal")
        kwargs = {}
    r = run(c, False, link=Link(Spec(soc=0.2)), **kwargs)
    b = holder[0] if holder else None
    return dict(
        seed=seed,
        reverse=reverse,
        pitch=pitch,
        phase=phase,
        offset=c.offset,
        dt=dt,
        mode=mode,
        firstMove=b.first_move if b else None,
        maxObservedVelocityError=b.max_v_error if b else None,
        trip=b.observer.trip if b else None,
        **r["metrics"],
        events="|".join(r["events"])
    )


def refine():
    # The 1003 stall changes classification between 0.5 and 0.25 ms.
    write(
        (diagnose((FAILURES[-1], dt, "magnetic")) for dt in (0.000125, 0.0000625)),
        "sense_refine.csv",
    )


if __name__ == "__main__":
    jobs = product(
        FAILURES,
        (0.001, 0.0005, 0.00025),
        ("magnetic", "xy", "velocity", "both", "ideal"),
    )
    with ProcessPoolExecutor(4) as pool:
        write(pool.map(diagnose, jobs), "sense_diagnosis.csv")
    refine()
