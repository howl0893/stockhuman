"""Hypothetical energy-domain pack, DC link and thermal network. SI plus Wh and °C."""

from dataclasses import dataclass
from math import sqrt

# Base electronics, extra when searching, search duration multiplier.
COMPUTE = {
    "mcu": (0.09, 0.24, 3.0),
    "linux": (0.7, 1.55, 1.4),
    "sbc": (3.0, 3.0, 1.0),
    "hybrid": (0.14, 2.86, 1.2),
}
NODES = ("winding", "pcb", "driver", "battery", "cpu", "surface")
CAP = (6.0, 510.0, 24.0, 240.0, 18.0, 470.0)
AIR = (0.0, 0.28, 0.04, 0.06, 0.06, 0.75)


@dataclass(frozen=True)
class Spec:
    wh: float = 40
    soc: float = 1
    health: float = 1
    ambient: float = 22
    volts: float = 11.1
    resistance: float = 0.18
    peak_a: float = 3
    continuous_a: float = 2
    cutoff: float = 0.82  # fraction of nominal terminal voltage
    reserve: float = 0.08
    regulated: bool = True
    computer: str = "hybrid"
    voice: bool = False
    wireless: float = 0.0
    under: bool = False
    external_w: float = 0.0
    charge_w: float = 0.0
    life_curve: bool = False
    idle_sensor: float = 0.09
    active_sensor: float = 0.48
    bms: float = 0.006
    driver_idle: float = 0.035
    audio: float = 0.6
    indicator: float = 0.01


class Thermal:
    def __init__(self, s):
        self.air = s.ambient
        self.t = [s.ambient] * 6
        self.links = (
            (0, 1, 0.45),
            (1, 2, 0.55),
            (1, 3, 0.55 if s.under else 0.085),
            (1, 4, 0.34),
            (1, 5, 0.69),
        )
        self.cap = list(CAP)
        self.cap[3] *= s.wh / 40

    def step(self, watts, dt):
        # Explicit conservative edge fluxes. Split slow workload intervals.
        while dt > 1e-10:
            h = min(dt, 4.0)
            q = [w - g * (t - self.air) for w, g, t in zip(watts, AIR, self.t)]
            for i, j, g in self.links:
                flux = g * (self.t[i] - self.t[j])
                q[i] -= flux
                q[j] += flux
            self.t = [t + h * w / c for t, w, c in zip(self.t, q, self.cap)]
            dt -= h


def loads(s, mode):
    if mode in ("sleep", "storage"):
        return dict(
            compute=0.0,
            sensing=0.006 if mode == "sleep" else 0.0,
            aux=s.bms if mode == "sleep" else 0.001,
        )
    base, search, _ = COMPUTE[s.computer]
    active = mode in ("motion", "reset", "stall")
    return dict(
        compute=base + search * (mode == "search"),
        sensing=s.active_sensor if active else s.idle_sensor,
        aux=s.bms
        + s.indicator
        + s.wireless
        + s.driver_idle
        + (0.16 if s.voice else 0.0)
        + (s.audio if mode == "speech" else 0.0),
    )


def ocv(s, soc):
    # Piecewise illustrative curves vs fraction of available energy.
    low, mid, high = (0.89, 1.0, 1.09) if s.life_curve else (0.83, 1.0, 1.135)
    return s.volts * (
        low + (mid - low) * min(1, soc / 0.5) + (high - mid) * max(0, 2 * soc - 1)
    )


def demand(s, mode, copper=0.0, driver=0.0, exchange=0.0):
    parts = loads(s, mode)
    local = max(0.0, -exchange)
    dump = max(0.0, local - copper - driver)
    bus = copper + driver + exchange + dump
    load = bus + sum(parts.values())
    eta = 0.80 + 0.13 * load / (load + 1.8)
    if mode in ("sleep", "storage"):
        eta = 0.84
    return dict(
        **parts,
        copper=copper,
        driver=driver,
        exchange=exchange,
        dump=dump,
        efficiency=eta,
        converter=load * (1 / eta - 1),
        input=load / eta
    )


class Pack:
    def __init__(self, s):
        if not (
            0 <= s.reserve < 1
            and 0 <= s.soc <= 1
            and 0 < s.health <= 1
            and s.wh > 0
            and s.volts > 0
            and s.resistance >= 0
            and 0 < s.continuous_a <= s.peak_a
            and 0 < s.cutoff < 1
            and min(s.external_w, s.charge_w) >= 0
        ):
            raise ValueError("Invalid pack envelope")
        self.spec = s
        self.capacity = s.wh * s.health * max(0.55, 1 - 0.005 * max(0, 20 - s.ambient))
        self.energy = s.soc * self.capacity
        self.thermal = Thermal(s)
        self.used = self.loss = self.peak = self.burst = 0.0
        self.fault = ""

    @property
    def soc(self):
        return self.energy / self.capacity

    def supply(self):
        s = self.spec
        r = (
            s.resistance
            * (1 + 2 * (1 - s.health))
            * (1 + 0.02 * max(0, 20 - self.thermal.t[3]))
        )
        v = ocv(s, self.soc)
        limit = s.peak_a if self.burst < 2 else s.continuous_a
        i = min(
            limit,
            max(0, (v - s.volts * s.cutoff) / max(r, 1e-12)),
            v / max(2 * r, 1e-12),
        )
        if self.soc <= s.reserve + 1e-10:
            i = 0
        return v, r, i * (v - r * i)

    def sample(self, d, dt, rail=10.5):
        """Return start-of-step observations. Reject unserviceable loads before integration."""
        if dt < 0:
            raise ValueError("Negative interval")
        s = self.spec
        v, r, limit = self.supply()
        external = min(s.external_w, d["input"])
        p = d["input"] - external
        if p > limit + 1e-9:
            self.fault = (
                "reserve" if self.soc <= s.reserve + 1e-10 else "sag / current limit"
            )
        if self.fault:
            return None
        charge = min(
            s.charge_w,
            max(0, s.external_w - external),
            max(0, self.capacity - self.energy) * 3600 / max(dt, 1e-9) / 0.9,
        )
        p -= charge * 0.9
        current = 2 * p / (v + sqrt(max(0, v * v - 4 * r * p)))
        watts = current * v
        cell = current**2 * r
        available = max(0, self.energy - s.reserve * self.capacity)
        h = min(dt, available * 3600 / watts) if watts > 0 else dt
        if current > s.continuous_a + 1e-9 and h > 2 - self.burst + 1e-9:
            h = max(0, 2 - self.burst)
            self.fault = "sustained limit"
        if h < dt and not self.fault:
            self.fault = "reserve"
        self.peak = max(self.peak, p)
        sample = dict(
            **d,
            soc=self.soc,
            ocv=v,
            voltage=v - current * r,
            current=current,
            watts=p,
            peak=self.peak,
            rail=rail,
            used=self.used,
            remaining=available,
            cellLoss=cell,
            external=external + charge,
            charging=charge > 0,
            temperatures=self.thermal.t.copy(),
            seconds=h
        )
        self.burst = self.burst + h if current > s.continuous_a + 1e-9 else 0.0
        self.energy = min(self.capacity, max(0, self.energy - watts * h / 3600))
        self.used += watts * h / 3600
        self.loss += cell * h / 3600
        self.thermal.step(
            (
                d["copper"],
                d["sensing"] + d["aux"],
                d["driver"] + d["converter"] + d["dump"] + 0.1 * charge,
                cell,
                d["compute"],
                0,
            ),
            h,
        )
        return sample
