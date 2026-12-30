"""Spacing sensitivity and absolute comparison with the unsymmetrized wire."""

from dataclasses import replace
from itertools import product
from random import Random
import numpy as np
from .connections import margins, circuit
from .screen import influence
from .motion.fields import Fields
from .motion.engine import run
from .power.motion import BASE
from .geometry import write

PITCHES = (0.475, 0.51, 0.54, 0.58)


def copper():
    for div, pitch in product((2, 3), PITCHES):
        g = margins(div, 1.2, 0.45, 0, turn_pitch=pitch)
        turns = int((50 / div - 5.2) / pitch)
        yield dict(
            **g,
            pitch=pitch,
            turns=turns,
            resistance=circuit(div, turn_pitch=pitch)[2],
            stressedTurn=g["turn_mm"] - 0.06,
            stressedTrace=g["trace_mm"] - 0.03,
            stressedIntercoil=g["same_layer_bound_mm"] - 0.06
        )


def directional(pitch):
    # Compare the ideal radial lookup and a higher-resolution closed wire
    # for the same physical offsets. Include both feed and return.
    field = Fields(3, np.array([[0.0, 0.0]]), turn_pitch=pitch)
    wire = circuit(3, resolution=144, turn_pitch=pitch)
    for layer in (0, 3):
        field.layers[:] = layer
        fn, _ = influence(
            0, 10, 2, 2.7 + layer * 0.45, coils=[(0, 0)], torque=True, circuit=wire
        )
        for radius in (0, 4, 8, 12, 15, 17, 21, 25, 35):
            theta = np.arange(12) * np.pi / 6
            points = np.column_stack([np.cos(theta), np.sin(theta)]) * radius
            exact = fn(points)[:, :5, 0]
            proxy = field.coils(points)[:, :, 0]
            errors = exact - proxy
            yield dict(
                pitch=pitch,
                layer=layer,
                radius=radius,
                maxXY_mN_A=np.linalg.norm(errors[:, :2], axis=1).max(),
                maxZ_mN_A=abs(errors[:, 2]).max(),
                maxTorque_mNmm_A=np.linalg.norm(errors[:, 3:], axis=1).max(),
                peakXY_mN_A=np.linalg.norm(exact[:, :2], axis=1).max(),
            )


def dynamics(pitch):
    rng = Random(382)
    for i in range(12):
        c = replace(
            BASE,
            turn_pitch=pitch,
            seed=600 + i,
            static=rng.uniform(0.10, 0.16),
            kinetic=rng.uniform(0.065, 0.099),
            mass=rng.uniform(18, 25),
            offset=rng.uniform(-0.8, 0.8),
            miss=0.05,
            jitter=0.004,
            gap=2.7 if i % 2 == 0 else 3.2,
        )
        for rev in (False, True):
            r = run(replace(c, reverse=rev), False)
            yield dict(
                pitch=pitch,
                seed=c.seed,
                reverse=rev,
                gap=c.gap,
                mass=c.mass,
                offset=c.offset,
                static=c.static,
                kinetic=c.kinetic,
                **r["metrics"],
                events="|".join(r["events"])
            )


if __name__ == "__main__":
    write(copper(), "turn_spacing.csv")
    write((r for pitch in PITCHES for r in dynamics(pitch)), "spacing_motion.csv")
    write((r for pitch in PITCHES for r in directional(pitch)), "directional.csv")
