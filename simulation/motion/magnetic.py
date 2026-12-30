"""Causal magnetic feedback. Only synthesis and scoring have access to true positions."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
import numpy as np
from simulation.sensing import DEPTH, field, estimate, transfer


@dataclass(frozen=True)
class Probe:
    pitch: float = 12.5
    residual: float = 0.05
    limit: float = 100
    height_bias: float = 0.25
    calibrate: bool = True
    outage: float = 0


@lru_cache(8)
def matrix(points, sites, layers, pitch):
    return transfer(np.array(points), np.array(sites), layers, turn_pitch=pitch)


def fit(points, y, x, height, calibrate=False):
    def candidate(h):
        xy = estimate(points, y, x, h)
        residual = np.linalg.norm(field(points, [xy], h) - y)
        return residual, xy, h

    heights = height + np.arange(-8, 9) * 0.05 if calibrate else [height]
    return min((candidate(round(h, 5)) for h in heights), key=lambda v: v[0])


class Tracker:
    def __init__(self, c, s, array, start, goal, parked):
        if s.pitch <= 0 or s.limit <= 0 or s.outage < 0:
            raise ValueError("Invalid probe")
        self.c, self.s = c, s
        # Fixed local window on the board lattice. No tracking from truth.
        axes = [
            np.arange(
                np.floor((min(a, b) - 50) / s.pitch),
                np.ceil((max(a, b) + 50) / s.pitch) + 1,
            )
            * s.pitch
            for a, b in zip(start, goal)
        ]
        self.points = np.array(list(product(*axes)))
        self.M = matrix(
            tuple(map(tuple, self.points)),
            tuple(map(tuple, array.sites)),
            tuple(array.layers),
            c.turn_pitch,
        )
        self.h = DEPTH + c.gap + 1
        self.model = self.h + s.height_bias
        self.background = field(self.points, parked, self.h)
        self.x = self.prior = start.copy()
        self.v = np.zeros(2)
        self.q = []
        self.rng = np.random.default_rng(c.seed)
        self.clock = np.random.default_rng(c.seed + 100000)
        self.next = 0
        self.last = None
        self.ready = self.fault = False
        self.errors = []
        self.clipped = self.rejects = self.missed = 0
        self.maxage = 0
        self.reacquired = None

    def read(self, t, pos, I):
        c, s = self.c, self.s
        if t + 1e-9 >= self.next:
            self.next += c.sample
            noise = self.rng.normal(0, 0.025, len(self.points))
            if 0.4 <= t < 0.4 + s.outage or self.clock.random() < c.miss:
                self.missed += 1
            else:
                coil = self.M @ I
                raw = field(self.points, pos, self.h) + coil + noise
                good = abs(raw) < s.limit
                self.clipped += int((~good).sum())
                # Discard clipped readings before compensation.
                y = (raw - self.background - (1 - s.residual) * coil)[good]
                if len(y) >= 6:
                    prior = self.prior
                    # After a latched loss only, use the local field peak to
                    # seed a fresh fit. This never authorizes a restart.
                    if self.fault and self.last is not None and t - self.last > 0.035:
                        candidates = self.points[good][np.argmax(y)] + np.array(
                            list(product((-4, 0, 4), repeat=2))
                        )
                        prior = min(
                            candidates,
                            key=lambda p: np.linalg.norm(
                                field(self.points[good], [p], self.model) - y
                            ),
                        )
                    residual, xy, h = fit(
                        self.points[good],
                        y,
                        prior,
                        self.model,
                        s.calibrate and not self.errors,
                    )
                    if (
                        residual / np.sqrt(len(y)) < 0.10
                        and np.linalg.norm(xy - prior) < 3.9
                    ):
                        self.prior = xy
                        self.model = h
                        self.errors.append(float(np.linalg.norm(xy - pos[0])))
                        self.q.append(
                            (
                                t
                                + max(
                                    0,
                                    c.latency + self.clock.uniform(-c.jitter, c.jitter),
                                ),
                                t,
                                xy,
                            )
                        )
                    else:
                        self.rejects += 1
                else:
                    self.rejects += 1
        while self.q and self.q[0][0] <= t + 1e-9:
            _, stamp, x = self.q.pop(0)
            if self.last is not None:
                self.v = 0.68 * self.v + 0.32 * (x - self.x) / (stamp - self.last)
            if self.fault and self.reacquired is None:
                self.reacquired = t
            self.x, self.last = x, stamp
        age = t - (self.last or 0.0)
        self.maxage = max(age, self.maxage)
        if age > c.latency + c.jitter + 3 * c.sample + 1e-9:
            self.fault = True
        self.ready = self.last is not None and not self.fault
        return self.x, self.v

    def snapshot(self, t):
        return dict(
            xy=self.x.tolist() if self.last is not None else None,
            stamp=self.last,
            enabled=self.ready,
        )

    def summary(self):
        return dict(
            accepted=len(self.errors),
            missed=self.missed,
            rejected=self.rejects,
            clipped=self.clipped,
            height=self.model,
            maxAge=self.maxage,
            reacquired=self.reacquired,
            latched=self.fault,
            p95=float(np.percentile(self.errors, 95)) if self.errors else None,
        )
