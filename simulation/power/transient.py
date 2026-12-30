"""Optional first-order regulated output with a finite precharged DC link."""

from math import expm1, sqrt, isfinite
from dataclasses import replace
from .motion import BASE, WEAK
from .system import Spec
from .coupling import Link
from simulation.geometry import write
from simulation.motion.engine import run


class Buffer:
    def __init__(self, uf, tau=0.001):
        if not all(isfinite(x) and x > 0 for x in (uf, tau)):
            raise ValueError("Positive capacitance and time constant required")
        self.c = uf * 1e-6
        self.tau = tau
        self.energy = None
        self.source = self.load_j = self.delivered_j = 0.0

    def voltage(self, nominal):
        if self.energy is None:
            self.initial = self.energy = 0.5 * self.c * nominal**2
            self.minimum = self.nominal = nominal
        if nominal != self.nominal:
            raise ValueError("Cannot change precharge during simulation")
        return sqrt(2 * self.energy / self.c)

    def predict(self, d, limit, dt):
        load = d["input"] - d["converter"]
        headroom = self.initial - self.energy
        cap = limit * d["efficiency"]
        target = min(cap, load + headroom / self.tau)
        # Exact mean of the first-order response to a held power target.
        start = min(self.source, cap)
        rise = -expm1(-dt / self.tau)
        out = target + (start - target) * rise * self.tau / dt if dt else start
        if dt:
            out = min(out, load + headroom / dt)
        next_j = self.energy + (out - load) * dt
        d.update(
            loadW=load,
            sourceW=out,
            bufferJ=self.energy,
            capUF=self.c * 1e6,
            input=out / d["efficiency"],
            converter=out * (1 / d["efficiency"] - 1),
            nextRail=sqrt(max(0, 2 * next_j / self.c)),
        )
        return (
            min(start + (target - start) * rise, load)
            if next_j >= self.initial
            else start + (target - start) * rise
        )

    def accept(self, d, source, dt):
        self.energy = min(self.initial, self.energy + (d["sourceW"] - d["loadW"]) * dt)
        self.source = source
        self.minimum = min(self.minimum, self.voltage(self.nominal))
        self.delivered_j += d["sourceW"] * dt
        self.load_j += d["loadW"] * dt


def trial(spec, uf, dt, record=False):
    buf = Buffer(uf)
    link = Link(replace(spec, soc=0.2), buf)
    r = run(replace(BASE, dt=dt, name=f"Bus · {uf} µF"), record, link=link)
    if record:
        return r
    return dict(
        volts=spec.volts,
        uf=uf,
        dt=dt,
        minAcceptedV=buf.minimum,
        balanceJ=buf.delivered_j - buf.load_j + buf.initial - buf.energy,
        **r["metrics"],
        events="|".join(r["events"]),
    )


if __name__ == "__main__":
    write(
        (
            trial(s, u, t)
            for s in (Spec(), WEAK)
            for u in (220, 1000, 4700)
            for t in (0.001, 0.0005, 0.00025)
        ),
        "transient.csv",
    )
