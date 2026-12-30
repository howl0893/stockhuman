"""Envelope sensitivities only. Units mm, kg, Wh. No cell selection."""

from math import pi
from itertools import product
from simulation.connections import circuit, margins
from simulation.geometry import write
from simulation.motion.experiments import RUNS
import json

# Shared layers, local battery/electronics comparison happens below.
LAYERS = {
    "wood": 1.8,
    "finish_and_bond": 0.4,
    "winding": 2.2,
    "sensing": 0.7,
    "insulation": 0.7,
    "thermal": 0.8,
    "support": 2.5,
    "cover": 1.8,
    "feet": 1.5,
    "tolerance": 1.1,
}


def envelope(wh, location, thickness, sites=784):
    pack_mass = wh / 150
    # Protected module density parameter. Service shell and space additional.
    pack_mm = 8
    area = wh * 1e6 / 340 / pack_mm
    side = location == "side"
    length = area / (36 if side else 110)
    offset = pack_mass * 218 if side else 0
    electronics = 5.0
    service = pack_mm + 1.5 + 2.0
    height = sum(LAYERS.values()) + max(electronics, service)
    copper = circuit(3)[2] * (0.0003 * 69.6e-6) ** 2 / 1.68e-8 * 8920 * sites
    total = (
        pack_mass
        + copper
        + 0.25 * 0.0017 * 1850
        + 0.25 * 0.0018 * 650
        + 0.52
        + 0.23
        + 0.19
    )
    return dict(
        wh=wh,
        location=location,
        target=thickness,
        sites=sites,
        area_mm2=area,
        length=length,
        width=36 if side else 110,
        available=thickness - height,
        stack=height,
        fit=height <= thickness and length <= 420,
        copper_kg=copper,
        mass_kg=total,
        offset_mm=offset / total,
        pack_kg=pack_mass,
        assumed_USD=20 + wh * 1.1,
        aspect=thickness / 500,
    )


def coupling():
    # One passive shorted secondary referred to a winding. k is hypothetical.
    for f, k in product((125, 1000, 20000), (0.05, 0.2, 0.5)):
        omega = 2 * pi * f
        l1, l2, r = 150e-6, 0.25e-6, 0.008
        reflected = omega**2 * k**2 * l1 * l2 / complex(r, omega * l2)
        yield dict(
            hz=f,
            k=k,
            extra_ohm=reflected.real,
            effective_uH=(l1 + reflected.imag / omega) * 1e6,
            loss_W_at_100mA_rms=0.01 * reflected.real,
        )


def edges():
    for div in (2, 3):
        pitch = 50 / div
        for rows, cols in ((0, 0), (2, 0), (2, 2)):
            sites = (7 * div + 1 + rows * div) * (7 * div + 1 + cols * div)
            for inset in (1.2, 1.6, 2.0):
                # A terminal extends beyond the turn radius. Maximum land extent sets edge.
                extent = max(pitch - inset + 0.15, pitch - 0.35 + 0.30)
                yield dict(
                    extraRows=rows,
                    extraCols=cols,
                    sites=sites,
                    pads=3 * sites,
                    edgeBudget=(25 if rows else 75) - extent,
                    **margins(div, inset, 0.45, 0)
                )


if __name__ == "__main__":
    shapes = [
        envelope(*args)
        for args in product((20, 40, 60), ("side", "under"), (20, 25, 30, 35))
    ]
    write(shapes, "packaging.csv")
    write(coupling(), "backing.csv")
    write(edges(), "perimeter.csv")
    (RUNS / "packaging.json").write_text(json.dumps(dict(layers=LAYERS, shapes=shapes)))
