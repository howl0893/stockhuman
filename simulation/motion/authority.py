"""Optimistic static force bound with nine channels and an ideal copper budget."""

from dataclasses import replace
from itertools import product
import numpy as np
from .fields import Fields, permanent
from .engine import setup
from .launch import HEAVY
from simulation.geometry import write


def bound(c, power, n=720):
    start, end, parked, _, _, sites = setup(c)
    direction = (end - start) / np.linalg.norm(end - start)
    x = start + c.offset * direction[::-1] * [1, -1]
    pos = np.vstack([x, parked])
    pair = permanent(pos, np.triu_indices(len(pos), 1))[0][0]
    model = Fields(c.div, sites, c.gap, c.spacing, turn_pitch=c.turn_pitch)
    B = model.coils(pos[:1])[0]
    theta = np.arange(n) * 2 * np.pi / n
    unit = np.column_stack([np.cos(theta), np.sin(theta)])
    # Nearest sampled direction resolves at least cos(pi/n) of any vector.
    unit /= np.cos(np.pi / n)
    coeff = unit @ B[:2] + c.static * B[2]
    best = np.partition(coeff**2, -c.channels, axis=1)[:, -c.channels :]
    # For each projection, allocate current proportional to gain until
    # an output saturates. Then redistribute only over unsaturated coils.
    budget = np.full(n, power / model.R)
    force = np.zeros(n)
    for _ in range(c.channels):
        scale = np.sqrt(np.maximum(0, budget) / np.maximum(1e-30, best.sum(axis=1)))
        currents = np.sqrt(best) * scale[:, None]
        saturate = currents > c.limit
        fixed = saturate | (~saturate.any(axis=1))[:, None]
        used = np.where(fixed, np.minimum(currents, c.limit), 0.0)
        force += np.sum(used * np.sqrt(best), axis=1)
        budget -= np.sum(used**2, axis=1)
        best[fixed] = 0
        if not best.any():
            break
    return float(np.max(unit @ pair + force) - c.static * c.mass * 9.81)


if __name__ == "__main__":
    write(
        (
            dict(
                gap=g,
                reverse=r,
                offset=o,
                power=p,
                upperMarginMN=bound(replace(HEAVY, gap=g, reverse=r, offset=o), p),
            )
            for g, r, o, p in product(
                (2.7, 3.2, 3.5, 4.0, 5.0), (False, True), (-0.75, 0.75), (17, 20)
            )
        ),
        "authority.csv",
    )
