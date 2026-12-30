"""M3.11 discriminating tests. Dimensions mm unless noted. No replay exports."""

from dataclasses import replace
from functools import lru_cache
from itertools import product
import numpy as np
from simulation.motion.fields import Fields, response_table
from simulation.motion.launch import HEAVY, run
from simulation.geometry import write
from simulation.screen import influence
from simulation.pairs import pair
from simulation.connections import circuit

AREA = np.pi * (0.202e-3 / 2) ** 2


def pancake(div=3, res=72):
    turns, radius = (44, 15.45) if div == 3 else (52, 17.2)
    t = np.linspace(0, turns, turns * res + 1)
    r = radius - 0.25 * t
    top = np.c_[r * np.cos(2 * np.pi * t), r * np.sin(2 * np.pi * t), 0 * t]
    back = np.linspace([r[-1], 0, -0.25], [radius, 0, -0.25], 120)
    line = np.vstack([top, back, top[:1]]) / 1000
    dl = np.diff(line, axis=0)
    return line[:-1] + dl / 2, dl, 1.68e-8 * np.linalg.norm(dl, axis=1).sum() / AREA


@lru_cache(None)
def table(div, gap, spacing):
    return response_table(pancake(div), gap, spacing, 0.55)


class Wire(Fields):
    area = AREA

    def __init__(self, div, sites, gap, spacing, compact, turn_pitch):
        self.table, self.R = table(div, gap, spacing)
        self.spacing = spacing
        self.sites = sites
        i, j = np.rint(sites.T * div / 50).astype(int)
        self.bank = 3 * (i % 3) + j % 3
        self.layers = (i + j) % 2 if compact else 2 * (i % 2) + j % 2


def moves():
    for div, factory in [(3, Fields), (3, Wire), (2, Fields), (2, Wire)]:
        for gap, (mass, mu), channels, scenario, reverse in product(
            (2.7, 3.2),
            ((28, 0.16), (25, 0.16), (25, 0.12)),
            (4, 9),
            ("single", "narrow"),
            (False, True),
        ):
            c = replace(
                HEAVY,
                div=div,
                compact_winding=div == 2,
                gap=gap,
                mass=mass,
                static=mu,
                channels=channels,
                scenario=scenario,
                reverse=reverse,
                banks=channels == 9,
            )
            out = run(c, False, field_factory=factory)
            m = out["metrics"]
            yield dict(
                grid=div,
                winding=factory.__name__,
                gap=gap,
                mass=mass,
                mu=mu,
                channels=channels,
                scenario=scenario,
                reverse=reverse,
                ohm=out["resistance"],
                events="|".join(out["events"]),
                **{
                    k: m[k]
                    for k in (
                        "status",
                        "error",
                        "peakDrift",
                        "parkedReserve",
                        "energy",
                        "peakPower",
                        "peakChannels",
                        "backtrack",
                    )
                }
            )


def coupons():
    for name, wire in [("PCB", circuit(3, turn_pitch=0.51)), ("wire", pancake())]:
        for gap, d in product((2.7, 3.2, 3.7, 4.2, 4.7), (9, 10)):
            calc, R = influence(0, d, 2, gap, coils=[(0, 0)], circuit=wire)
            fx, _, fz = calc([(-10, 0)])[0, :3, 0] * 1.5
            yield dict(
                winding=name,
                gap=gap,
                diameter=d,
                ohm=R,
                power=2.25 * R,
                fx=fx,
                fz=fz,
                pair35=pair(35, d, 2)[0],
                heavy=fx - 0.16 * (28 * 9.81 - fz),
                light=fx - 0.12 * (25 * 9.81 - fz),
            )


if __name__ == "__main__":
    write(coupons(), "value_coupon.csv")
    write(moves(), "value_motion.csv")
