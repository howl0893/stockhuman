"""Sampled path-speed control with friction adaptation and a coast latch."""

import numpy as np


def predict(c, x, v):
    return x + v * (c.latency + 0.5 * c.sample) if c.feedback == "sampled" else x


class Approach:
    def __init__(self, start, goal, mu=0.08):
        self.goal = goal
        self.forward = (goal - start) / np.linalg.norm(goal - start)
        self.side = self.forward[::-1] * [1, -1]
        self.anchor = start
        self.since = None
        self.tripped = False
        self.mu = mu
        self.done = False
        self.stall = 0.0

    def update(self, t, c, field, props, plan, estimate, parked, pair):
        x, v = estimate
        e = self.forward
        d = self.side
        speed = v @ e
        # Extrapolate the delayed observation to the current control instant.
        x = predict(c, x, v)
        remaining = (self.goal - x) @ e
        across = (self.goal - x) @ d
        target, vel, acc = plan
        mass = props[0, 2]
        if c.watchdog and remaining > 3 and (target - self.anchor) @ e > 1:
            if self.since is None or (x - self.anchor) @ e > 0.7:
                self.since = t
                self.anchor = x
            elif t - self.since >= 0.16:
                self.tripped = True
        else:
            self.since = None
        if self.tripped or self.done or t >= c.duration + 0.18:
            return np.zeros(len(field.sites))
        # Leave friction to do the final work. A shortfall permits another push.
        stopping = c.coast_factor * max(speed, 0) ** 2 / (2 * 9810 * self.mu)
        if remaining < 0.45 + stopping and abs(across) < 0.8 and remaining < 6:
            if abs(remaining - stopping) < 0.65 and abs(across) < 0.55:
                self.done = True
            return np.zeros(len(field.sites))
        err = (target - x) @ e
        desired = min(vel @ e + 12 * err, np.sqrt(2 * 600 * max(0, remaining - 0.35)))
        if remaining > 1 and t > 0.65 * c.duration:
            desired = max(32, desired)
        if abs(speed) > 35 and remaining > 6:
            self.mu = np.clip(
                self.mu + c.control * 0.006 * (desired - speed), 0.045, 0.125
            )
        self.stall = self.stall + c.control if speed < 10 and desired > 3 else 0.0
        feed = self.mu if self.stall == 0 else min(0.19, 0.115 + self.stall * 0.95)
        if t > 0.6 * c.duration and remaining < 10:
            desired = min(desired, max(32, remaining * 14))
        along = np.clip(
            (acc @ e if remaining > 8 else 0) + 31 * (desired - speed), -1200, 850
        )
        if desired < 1 and speed < 3 and t < c.duration * 0.2:
            return np.zeros(len(field.sites))
        lateral = np.clip(across * 1200 - 39 * (v @ d), -650, 650)
        drive = e * (along / 1000 + 9.81 * feed) + d * lateral / 1000
        F = field.coils(np.vstack([x, parked]))
        B = F[0, :2] + feed * e[:, None] * F[0, 2]
        rows = [B, F[0, 2:3] * 0.044, F[0, 3:] * 0.012]
        rhs = [mass * drive - pair[0], [0.0], [0.0, 0.0]]
        if len(parked):
            rows.append(F[1:, :2].reshape(-1, len(field.sites)) * 0.35)
            rhs.append(-0.35 * pair[1:].ravel())
        dist = np.linalg.norm(field.sites - x, axis=1)
        boost = c.launch and self.stall >= 0.024 and abs(speed) < 10 and remaining > 6
        priority = dist
        if boost:
            heading = e + np.clip(across, -0.6, 0.6) * d
            gradient = heading / np.linalg.norm(heading) @ F[0, :2] + 0.16 * F[0, 2]
            priority = -abs(gradient)
        ids = np.argsort(priority, kind="stable")[: c.channels]
        if c.banks:
            order = np.argsort(priority, kind="stable")
            _, first = np.unique(field.bank[order], return_index=True)
            ids = order[np.sort(first)]
        M = np.vstack(rows)[:, ids]
        penalty = 1.8 + (dist[ids] / 23) ** 4
        I = np.zeros(len(field.sites))
        if not boost:
            I[ids] = np.linalg.solve(
                M.T @ M + np.diag(penalty**2), M.T @ np.concatenate(rhs)
            )
        else:
            # Maximize projected force plus estimated friction relief.
            # Fix saturated outputs, then redistribute the remaining L2 budget.
            free = ids
            while len(free):
                gain = gradient[free]
                budget = max(0, 17 / field.R - I @ I)
                currents = gain * np.sqrt(budget) / max(np.linalg.norm(gain), 1e-12)
                saturated = abs(currents) > c.limit
                if not saturated.any():
                    I[free] = currents
                    break
                I[free[saturated]] = np.sign(currents[saturated]) * c.limit
                free = free[~saturated]
        I *= min(
            1,
            c.limit / max(abs(I).max(), 1e-10),
            np.sqrt(17 / max(field.R * (I @ I), 1e-10)),
        )
        return I
