"""Causal five-bank scan. No access to future motion or future current samples."""

from collections import deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from itertools import product
import json
import numpy as np
from .bench import config, package, Link, Spec, run, RUNS
from .observer import Bench, Design, Observer
from scipy.optimize import least_squares
from simulation.geometry import write
from simulation.sensing import field


@dataclass(frozen=True)
class Scan(Design):
    timing: str = "aligned"
    height: float = 0
    compensate: bool = False


class AdaptiveFit(Observer):
    """Estimate height and strength as bounded nuisance terms from the current packet."""

    def locate(self, pts, y, prior):
        if not self.s.compensate:
            return super().locate(pts, y, prior)

        def error(p):
            xy = p[:2]
            a, b = p[2:]
            # Quadratic height interpolation, nodes outside the hidden test offsets.
            low, mid, high = [field(pts, [xy], self.model + d) for d in (-0.2, 0, 0.2)]
            value = mid + 0.5 * a * (high - low + a * (high + low - 2 * mid))
            return np.r_[value * (1 + 0.04 * b) - y, 0.05 * a, 0.05 * b]

        x = np.r_[prior, 0.0, 0.0]
        bounds = np.array([4, 4, 1, 1])
        result = least_squares(error, x, bounds=(x - bounds, x + bounds), max_nfev=15)
        return (
            np.linalg.norm(result.fun[:-2]),
            result.x[:2],
            self.model + 0.2 * result.x[2],
        )


class Rolling(Bench):
    estimator = AdaptiveFit

    def __init__(self, *args):
        super().__init__(*args)
        self.bank = np.arange(len(self.points)) % 5
        self.history = deque(maxlen=5)
        self.wrong = 0
        self.unavailable = 0
        if self.c.dt != 0.001 or self.s.timing not in ("snapshot", "aligned", "stale"):
            raise ValueError("Expected 1 ms steps and a known scan policy")

    def read(self, t, pos, I, v, slope=None):
        self.history.appendleft((pos.copy(), I.copy()))
        x, u = super().read(t, pos, I, v, slope)
        self.unavailable += int(not self.ready)
        return x, u

    def signals(self, pos, I):
        # First scan assumes a stationary pre-roll with zero drive.
        values = np.empty((4, len(self.points)))
        for b in range(5):
            mask = self.bank == b
            p = self.points[mask]
            old, current = self.history[
                0 if self.s.timing == "snapshot" else min(b, len(self.history) - 1)
            ]
            model = I if self.s.timing == "stale" else current
            values[:, mask] = [
                self.s.strength * field(p, old[:1], self.h + self.s.height),
                field(p, old[1:], self.h),
                self.M[mask] @ current,
                self.M[mask] @ ((1 - self.s.residual) * model),
            ]
        return values

    def sample(self, *args):
        n = len(self.errors)
        super().sample(*args)
        if len(self.errors) > n and self.errors[-1] > 2:
            self.wrong += 1


def fixture(job):
    pitch, phase, case, seed, rev = job
    c = config("", seed, rev)
    s = Scan(
        pitch=pitch,
        phase=phase,
        timing=case if case in ("snapshot", "stale") else "aligned",
        compensate=case in ("adaptive", "control"),
    )
    if case in ("variation", "adaptive"):
        sign = 1 if seed == 101 else -1
        s = replace(s, height=0.1 * sign, strength=1 - 0.015 * sign)
    if case in ("blind", "fixed"):
        # Same fixture for all architectures and both estimators.
        rng = np.random.default_rng(seed)
        c = replace(c, offset=rng.uniform(-0.75, 0.75))
        s = replace(
            s,
            compensate=case == "blind",
            height=rng.uniform(-0.16, 0.16),
            strength=rng.uniform(0.975, 1.025),
            residual=rng.uniform(0.03, 0.09),
        )
    return c, s


def simulate(job, save=False):
    pitch, phase, case, seed, rev = job
    c, s = fixture(job)
    holder = []

    def factory(*args):
        b = Rolling(*args)
        b.record = save
        holder.append(b)
        return b

    r = run(c, False, probe=s, instrument=factory, link=Link(Spec(soc=0.2)))
    b = holder[0]
    if save:
        data = package(f"{case.title()} · {pitch:.2f}", b, r)
        data["bankAgeMs"] = (
            b.bank.tolist() if s.timing != "snapshot" else [0] * len(b.bank)
        )
        return data
    return dict(
        pitch=pitch,
        phase=phase,
        case=case,
        seed=seed,
        reverse=rev,
        height=s.height,
        gain=s.strength,
        **b.summary(),
        acceptedOver2mm=b.wrong,
        inhibitedSamples=b.unavailable,
        **r["metrics"],
        events="|".join(r["events"]),
    )


def export():
    for case in ("aligned", "stale", "variation", "adaptive"):
        data = simulate((50 / 3, 0, case, 101, False), True)
        (RUNS / f"scan-{case}.json").write_text(
            json.dumps([data], allow_nan=False, separators=(",", ":"))
        )
    (RUNS / "scans.json").write_text(
        json.dumps(
            [
                dict(label="Scan · " + label, group="closed", file=f"scan-{case}.json")
                for case, label in [
                    ("aligned", "Timed current"),
                    ("stale", "Wrong timestamp"),
                    ("variation", "Fixed calibration"),
                    ("adaptive", "Adaptive calibration"),
                ]
            ],
            indent=2,
        )
    )


def heldout():
    jobs = product(
        (12.5, 50 / 3, 25.0),
        (0.125, 0.375, 0.625, 0.875),
        ("fixed", "blind"),
        (509, 811, 977, 1001, 1002, 1003),
        (False, True),
    )
    with ProcessPoolExecutor(4) as pool:
        write(pool.map(simulate, jobs), "sense_holdout.csv")


if __name__ == "__main__":
    jobs = product(
        (12.5, 50 / 3, 25.0),
        (0, 0.25, 0.5, 0.75),
        ("snapshot", "aligned", "stale", "variation", "adaptive", "control"),
        (101, 307),
        (False, True),
    )
    with ProcessPoolExecutor(4) as pool:
        write(pool.map(simulate, jobs), "sense_scan.csv")
    heldout()
    export()
