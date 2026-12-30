"""Measurement synthesis and causal reconstruction for the sensing workbench."""

from dataclasses import dataclass
from itertools import product
import numpy as np
from simulation.sensing import field, DEPTH
from simulation.pickup import velocity, emf
from .magnetic import fit, matrix
from .adaptive import predict


@dataclass(frozen=True)
class Design:
    method: str = "Hall"
    pitch: float = 12.5
    limit: float = 100
    residual: float = 0.05
    height_error: float = 0
    strength: float = 1.0
    noise: float = 0.025
    lsb: float = 0.01
    coil_noise: float = 25
    outage: float = 0
    slew_residual: float = 0.05
    drift: float = 0.0
    disabled: bool = False
    phase: float = 0
    mask_parked: bool = True


def compact(a):
    return np.round(a, 4).tolist()


def points_for(start, goal, pitch):
    axes = [
        np.arange(
            np.floor((min(a, b) - 50) / pitch), np.ceil((max(a, b) + 50) / pitch) + 1
        )
        * pitch
        for a, b in zip(start, goal)
    ]
    return np.array(list(product(*axes)))


class Observer:
    """Inverse model. Accepts measurements and masks, never simulated poses."""

    def __init__(self, c, s, array, start, points):
        self.c, self.s, self.array, self.points = c, s, array, points
        self.prior = start.copy()
        self.model = DEPTH + c.gap + 1 + s.height_error
        self.previous = None
        self.v = np.zeros(2)
        self.last = None
        self.x = start.copy()
        self.queue = []
        self.ready = self.fault = False
        self.trip = self.recovered = None
        self.clock = np.random.default_rng(c.seed + 100000)

    def locate(self, pts, y, prior):
        return fit(pts, y, prior, self.model)

    def observe(self, t, y, valid, volts, free):
        s = self.s
        dt = self.c.sample if self.previous is None else t - self.previous
        predicted = self.prior + dt * self.v
        xy = None
        used = False
        if s.method != "Coils" and valid.sum() >= 6:
            pts = self.points[valid]
            prior = predicted
            if self.fault:
                peak = pts[y[valid].argmax()]
                candidates = peak + np.array(list(product((-5, 0, 5), repeat=2)))
                prior = min(
                    candidates,
                    key=lambda p: np.linalg.norm(
                        field(pts, [p], self.model) - y[valid]
                    ),
                )
            residual, point, _ = self.locate(pts, y[valid], prior)
            if (
                residual / np.sqrt(len(pts)) < 0.10
                and np.linalg.norm(point - prior) < 3.95
            ):
                xy = point
        if s.method != "Hall" and free.any():
            G = self.array.coils(np.array([predicted if xy is None else xy]))[0, :2].T
            pickup = velocity(G[free], volts[free])
            if pickup is not None and np.linalg.norm(pickup) < 300:
                used = True
                if s.method == "Coils":
                    # Relative displacement only. Initial square is a prior.
                    xy = self.prior + dt * (self.v + pickup) * 0.5
        if xy is None:
            return None, False
        delta = np.zeros(2) if self.previous is None else (xy - self.prior) / dt
        v = 0.68 * self.v + 0.32 * delta
        if used:
            v = 0.45 * v + 0.55 * pickup
        self.v = v
        self.prior = xy
        self.previous = t
        delay = max(
            0, self.c.latency + self.clock.uniform(-self.c.jitter, self.c.jitter)
        )
        self.queue.append((t + delay, t, xy, v))
        return xy, used

    def deliver(self, t):
        while self.queue and self.queue[0][0] <= t + 1e-9:
            _, stamp, self.x, self.delivered = self.queue.pop(0)
            if self.fault and self.recovered is None:
                self.recovered = t
            self.last = stamp
        if (
            t - (self.last or 0)
            > self.c.latency + self.c.jitter + 3 * self.c.sample + 1e-9
            and not self.fault
        ):
            self.fault = True
            self.trip = t
        self.ready = self.last is not None and not self.fault
        return self.x, self.delivered if self.last is not None else np.zeros(2)


class Bench:
    """Plant-side transducers. Records compact sample packets for playback."""

    estimator = Observer

    def __init__(self, c, s, array, start, goal, parked):
        self.c, self.s, self.array = c, s, array
        self.points = (
            points_for(start, goal, s.pitch) + s.phase * s.pitch
            if s.method != "Coils"
            else np.empty((0, 2))
        )
        self.observer = self.estimator(c, s, array, start, self.points)
        self.h = c.gap + 1 + DEPTH
        if len(self.points):
            self.M = matrix(
                tuple(map(tuple, self.points)),
                tuple(map(tuple, array.sites)),
                tuple(array.layers),
                c.turn_pitch,
            )
            # Nominal parked map with deliberately imperfect registration.
            stored = parked + [0.08, -0.06]
            self.background = field(self.points, stored, self.h)
            self.exclude = (
                np.linalg.norm(self.points[:, None] - stored, axis=-1) < 12
            ).any(axis=1)
        spacing = np.linalg.norm(array.sites[:, None] - array.sites, axis=-1)
        self.coupling = 1 / (1 + (spacing / 17) ** 3)
        np.fill_diagonal(self.coupling, 0)
        self.noise = np.random.default_rng(c.seed)
        self.voltage_noise = np.random.default_rng(c.seed + 789)
        self.loss = np.random.default_rng(c.seed + 123)
        self.next = 0
        self.ready = self.fault = False
        self.prev = np.zeros(len(array.sites))
        self.errors = []
        self.packets = []
        self.states = []
        self.frames = []
        self.truth = {}
        self.parked = parked
        self.counts = dict(accepted=0, rejected=0, missed=0, clipped=0)
        self.lift = 0.0
        self.vertical = None
        self.record = True

    def signals(self, pos, I):
        p = self.points
        return (
            self.s.strength * field(p, pos[:1], self.h + self.lift),
            field(p, pos[1:], self.h),
            self.M @ I,
            self.M @ ((1 - self.s.residual) * I),
        )

    def sample(self, t, pos, v, I, slope):
        s = self.s
        missing = 0.4 <= t < 0.4 + s.outage or self.loss.random() < self.c.miss
        p = self.points
        good = np.zeros(len(p), bool)
        y = np.zeros(len(p))
        packet = dict(t=t)
        if len(p):
            mover, neighbors, drive, artifact = self.signals(pos, I)
            total = mover + neighbors + drive
            raw = total + self.noise.normal(0, s.noise, len(p)) + s.drift * t
            clip = abs(raw) >= s.limit
            adc = np.clip(np.rint(raw / s.lsb) * s.lsb, -s.limit, s.limit)
            y = adc - artifact - self.background
            disabled = np.zeros(len(p), bool)
            if s.disabled:
                disabled[::5] = True
            good = ~(clip | disabled)
            if s.mask_parked:
                good &= ~self.exclude
            if missing:
                good[:] = False
            self.counts["clipped"] += (
                int((clip & ~disabled).sum()) if not missing else 0
            )
            if self.record:
                packet["fields"] = [
                    compact(a)
                    for a in [
                        mover,
                        neighbors,
                        drive,
                        total,
                        adc,
                        artifact,
                        y,
                        y - mover,
                    ]
                ]
                packet["mask"] = np.where(
                    disabled | missing, 0, np.where(clip, 2, np.where(good, 1, 3))
                ).tolist()
        free = (abs(I) < 1e-6) & (abs(slope) < 1e-6)
        if missing or s.method == "Hall":
            free[:] = False
        volts = np.zeros(len(I))
        if s.method != "Hall":
            # One µH times A/s gives µV. Coupling law is a sensitivity proxy.
            motion = emf(self.array.coils(pos), v) * s.strength
            if self.vertical is not None:
                motion = self.vertical
            switch = self.coupling @ slope
            volts = (
                motion
                + switch * s.slew_residual
                + self.voltage_noise.normal(0, s.coil_noise, len(I))
            )
            if self.record:
                packet.update(
                    coils=[compact(a) for a in [motion, switch, volts]],
                    free=free.astype(int).tolist(),
                )
        xy, used = (
            (None, False) if missing else self.observer.observe(t, y, good, volts, free)
        )
        status = "missed" if missing else "rejected" if xy is None else "accepted"
        self.counts[status] += 1
        if xy is not None:
            self.errors.append(float(np.linalg.norm(xy - pos[0])))
        if self.record:
            packet.update(status=status, used=used)
            self.packets.append(packet)
        self.truth[t] = pos[0].copy()

    def read(self, t, pos, I, v, slope=None):
        c = self.c
        if slope is None:
            slope = (I - self.prev) / c.dt
        self.prev = I.copy()
        if t + 1e-9 >= self.next:
            self.next += c.sample
            self.sample(t, pos, v, I, slope)
        o = self.observer
        x, u = o.deliver(t)
        self.ready, self.fault = o.ready, o.fault
        if self.record and abs(t / c.control - round(t / c.control)) < 1e-6:
            self.states.append(
                (
                    t,
                    pos.copy(),
                    I.copy(),
                    v.copy(),
                    slope.copy(),
                    self.lift,
                    self.vertical,
                )
            )
            f = dict(
                t=t,
                actual=compact(pos[0]),
                speed=compact(v[0]),
                z=self.lift,
                packet=len(self.packets) - 1,
                stamp=o.last,
                enabled=self.ready,
            )
            if o.last is not None:
                predicted = predict(c, x, u)
                f.update(
                    estimate=compact(x),
                    velocity=compact(u),
                    prediction=compact(predicted) if self.ready else None,
                    measurement=float(np.linalg.norm(x - self.truth[o.last])),
                    lag=float(np.linalg.norm(self.truth[o.last] - pos[0])),
                    present=float(np.linalg.norm(x - pos[0])),
                    velocityError=float(np.linalg.norm(u - v[0])),
                    age=1000 * (t - o.last),
                    error=(
                        float(np.linalg.norm(predicted - pos[0]))
                        if self.ready
                        else None
                    ),
                )
            self.frames.append(f)
        return x, u

    def snapshot(self, t):
        return dict(enabled=self.ready, stamp=self.observer.last)

    def summary(self):
        return dict(
            **self.counts,
            trip=self.observer.trip,
            recovered=self.observer.recovered,
            rms=(
                float(np.sqrt(np.mean(np.square(self.errors)))) if self.errors else None
            ),
            peak=max(self.errors, default=None)
        )
