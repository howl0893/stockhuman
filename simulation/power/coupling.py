"""Feed available voltage and protection decisions into the original RL integrator."""

import numpy as np
from .system import Pack, demand


class Link:
    def __init__(self, spec, buffer=None):
        if buffer and (not spec.regulated or spec.external_w):
            raise ValueError("Buffer requires cordless regulated supply")
        self.buffer = buffer
        self.pack = Pack(spec)
        self.peak_request = 0.0
        self.last = None
        self.returned = 0.0

    def step(self, c, I, request, R, emf, drive, dt):
        p = self.pack
        s = p.spec
        v, r, limit = p.supply()

        def trial(rail):
            nxt = drive(c, I, request, R, emf, rail)
            mean2 = (I * I + I * nxt + nxt * nxt) / 3
            copper = float(R @ mean2)
            driver = float(0.09 * mean2.sum() + 0.035 * np.count_nonzero(mean2 > 1e-8))
            exchange = float(
                0.5 * c.inductance * (nxt @ nxt - I @ I) / c.dt + 0.5 * emf @ (nxt + I)
            )
            return nxt, demand(s, "motion", copper, driver, exchange)

        rail = c.supply if s.regulated else min(c.supply, v)
        if self.buffer:
            rail = self.buffer.voltage(rail)
        nxt, d = trial(rail)
        if not s.regulated:
            for _ in range(4):
                current = (
                    2 * d["input"] / (v + np.sqrt(max(0, v * v - 4 * r * d["input"])))
                )
                rail = max(0, min(c.supply, v - current * r))
                nxt, d = trial(rail)
        self.peak_request = max(self.peak_request, d["input"])
        if self.buffer:
            source = self.buffer.predict(d, limit, dt)
            if d["nextRail"] < 0.90 * c.supply:
                p.fault = "bus undervoltage"
        sample = p.sample(d, dt, rail)
        if sample is None:
            # Stop at the rejected command. No fictional post-trip trajectory.
            self.last = dict(
                **d,
                soc=p.soc,
                voltage=v,
                current=0.0,
                watts=0.0,
                peak=p.peak,
                rail=rail if self.buffer else 0.0,
                used=p.used,
                remaining=max(0, p.energy - s.reserve * p.capacity),
                cellLoss=0.0,
                temperatures=p.thermal.t.copy(),
                ocv=v,
                external=0.0,
                charging=False,
                seconds=0.0
            )
        else:
            if self.buffer:
                self.buffer.accept(d, source, sample["seconds"])
            self.last = sample
            self.returned += max(0, -d["exchange"]) * sample["seconds"]
        self.last.update(fault=p.fault, limit=limit, returnedJ=self.returned)
        self.last["referenceHours"] = self.last["remaining"] / 0.8
        return nxt if not p.fault else I.copy()
