"""Screen a half-cell offset with a common clipped local footprint."""

from dataclasses import replace
from itertools import product
from simulation.value_motion import Wire, HEAVY, run, write, Fields


class Offset:
    def __init__(self, div, sites, *args):
        super().__init__(div, sites - 25 / div, *args)
        self.sites = sites


class Shift(Offset, Wire):
    pass


class Control(Offset, Fields):
    pass


def shifted():
    for (div, factory), gap, scenario, reverse, (mass, mu) in product(
        ((2, Shift), (3, Shift), (3, Control)),
        (2.7, 3.2),
        ("single", "narrow"),
        (False, True),
        ((28, 0.16), (25, 0.12)),
    ):
        c = replace(
            HEAVY,
            div=div,
            compact_winding=div == 2,
            gap=gap,
            mass=mass,
            static=mu,
            scenario=scenario,
            reverse=reverse,
            banks=True,
        )
        r = run(c, False, field_factory=factory, site_shift=25 / div)
        m = r["metrics"]
        yield dict(
            div=div,
            gap=gap,
            scenario=scenario,
            reverse=reverse,
            mass=mass,
            mu=mu,
            winding=factory.__name__,
            status=m["status"],
            events="|".join(r["events"]),
            error=m["error"],
            drift=m["peakDrift"],
            energy=m["energy"],
            reserve=m["parkedReserve"],
            peak=m["peakPower"],
        )


if __name__ == "__main__":
    write(shifted(), "value_phase.csv")
