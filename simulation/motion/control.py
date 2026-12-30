"""Host-side tracking experiments. Commands are signed coil amperes."""

import numpy as np


def reference(t, duration, start, goal, curve):
    u = np.clip(t / duration, 0, 1)
    if curve == "cubic":
        p, v, a = 3 * u**2 - 2 * u**3, 6 * u * (1 - u), 6 - 12 * u
    else:
        p, v, a = (
            10 * u**3 - 15 * u**4 + 6 * u**5,
            30 * u * u * (1 - u) ** 2,
            60 * u * (1 - u) * (1 - 2 * u),
        )
    d = goal - start
    return (
        start + d * p,
        d * v / duration,
        d * a / duration**2 if 0 < t < duration else d * 0,
    )


class Sensor:
    def __init__(self, c):
        self.c = c
        self.rng = np.random.default_rng(c.seed)
        self.q = []
        self.clock = np.random.default_rng(c.seed + 100000)
        self.last_sample = None
        self.next = 0
        self.x = None
        self.v = np.zeros(2)

    def read(self, t, x, v):
        c = self.c
        if c.feedback == "ideal":
            return x, v
        if t + 1e-9 >= self.next:
            self.next += c.sample
            obs = np.round((x + self.rng.normal(0, c.noise, 2)) * 10) / 10
            if self.x is None or self.clock.random() >= c.miss:
                delay = max(0, c.latency + self.clock.uniform(-c.jitter, c.jitter))
                self.q.append((t + delay, t, obs))
        if self.x is None:
            self.x = self.q[0][2]
        while self.q and self.q[0][0] <= t + 1e-9:
            _, stamp, obs = self.q.pop(0)
            delta = c.sample if self.last_sample is None else stamp - self.last_sample
            self.last_sample = stamp
            self.v = 0.68 * self.v + 0.32 * (obs - self.x) / delta
            self.x = obs
        return self.x, self.v


def command(t, c, field, props, plan, estimate, parked, pair_force):
    x, v = estimate
    target, speed, acc = plan
    if c.feedback == "open":
        x, v = target, speed
    d = target - x
    mass = props[0, 2]
    direction = speed + 12 * d
    norm = np.linalg.norm(direction)
    off = t >= c.duration + 0.18 or (
        t >= c.duration
        and (
            np.linalg.norm(d) < 0.45 and np.linalg.norm(v) < 10 or c.feedback == "open"
        )
    )
    if off or (c.strategy == "coast" and t >= c.duration * 0.50):
        return np.zeros(len(field.sites))
    if c.strategy == "coast":
        acc = acc * float(t < c.duration * 0.5)
    # mm/s² tracking acceleration, including negative acceleration during braking.
    a = acc + 1000 * d + 48 * (speed - v)
    if c.strategy == "brake" and t >= c.duration * 0.55:
        a -= v * 9
    a *= min(1, 950 / max(np.linalg.norm(a), 1e-6))
    unit = direction / max(norm, 1e-5)
    mu = 0.08
    if np.linalg.norm(v) < 6 and norm > 2:
        mu = 0.135
    if norm < 1.5:
        mu = 0
    # Nominal friction feedforward, computed with estimated vertical load.
    F = field.coils(np.vstack([x, parked]))
    B = F[0, :2] + mu * unit[:, None] * F[0, 2]
    desired = mass * (a / 1000 + 9.81 * mu * unit) - pair_force[0]
    lift = mass * 9.81 * 0.22 * min(1, norm / 15)
    rows = [B, F[0, 2:3] * 0.14, F[0, 3:] * 0.025]
    rhs = [desired, [0.14 * lift], [0.0, 0.0]]
    if len(parked):
        rows.append(F[1:, :2].reshape(-1, len(field.sites)) * 0.55)
        rhs.append(-0.55 * pair_force[1:].ravel())
    # Local, regularized allocation with a finite number of current outputs.
    dist = np.linalg.norm(field.sites - x, axis=1)
    idx = np.argsort(dist, kind="stable")[: c.channels]
    M = np.vstack(rows)[:, idx]
    penalty = 1.1 + (dist[idx] / 24) ** 4
    I = np.zeros(len(field.sites))
    I[idx] = np.linalg.solve(M.T @ M + np.diag(penalty**2), M.T @ np.concatenate(rhs))
    I *= min(
        1,
        c.limit / max(abs(I).max(), 1e-10),
        np.sqrt(19.5 / max(field.R * (I @ I), 1e-10)),
    )
    return I
