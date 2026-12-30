"""Interpolate M1 coil response and finite pair repulsion. Units mm, mN, mN mm."""

from functools import lru_cache
import numpy as np
from simulation.connections import circuit
from simulation.screen import influence
from simulation.pairs import pair


@lru_cache(None)
def lookup(div, gap, spacing, inset=1.2, turn_pitch=0.475):
    wire = circuit(div, inset=inset, turn_pitch=turn_pitch)
    return response_table(wire, gap, spacing)


def response_table(wire, gap, spacing, layer_step=0.45):
    radii = np.arange(0, 101, spacing)
    responses = []
    for layer in range(4):
        fn, R = influence(
            0,
            10,
            2,
            gap + layer * layer_step,
            coils=[(0, 0)],
            torque=True,
            circuit=wire,
        )
        a = fn([(r, 0) for r in radii])[:, :, 0]
        b = fn([(-r, 0) for r in radii])[:, :, 0]
        responses.append(
            np.array(
                [
                    (a[:, 0] - b[:, 0]) / 2,
                    (a[:, 2] + b[:, 2]) / 2,
                    (a[:, 4] - b[:, 4]) / 2,
                ]
            )
        )
    return np.array(responses), R


@lru_cache(None)
def radial_pairs():
    r = np.r_[np.arange(18, 81, 0.25), np.arange(81, 150), np.arange(150, 601, 5)]
    return r, np.array([pair(float(x), 10, 2)[0] for x in r])


def reduced_inset(div):
    # Two checkerboard families instead of four. Allow 0.4 mm radial setback.
    return (1 - 1 / np.sqrt(2)) * 50 / div + 0.4


class Fields:
    def __init__(
        self, div, sites, gap=2.7, spacing=0.5, compact=False, turn_pitch=0.475
    ):
        self.table, self.R = lookup(
            div, gap, spacing, reduced_inset(div) if compact else 1.2, turn_pitch
        )
        self.spacing = spacing
        self.sites = sites
        i, j = np.rint(sites.T * div / 50).astype(int)
        self.bank = 3 * (i % 3) + j % 3
        self.layers = (i + j) % 2 if compact else 2 * (i % 2) + j % 2

    def coils(self, pos):
        delta = pos[:, None, :] - self.sites
        dist = np.sqrt((delta**2).sum(axis=2))
        u = np.minimum(dist / self.spacing, self.table.shape[2] - 1.00001)
        j = u.astype(int)
        w = u - j
        a = (
            self.table[self.layers, :, j] * (1 - w[:, :, None])
            + self.table[self.layers, :, j + 1] * w[:, :, None]
        )
        a *= np.clip((100 - dist) / 10, 0, 1)[:, :, None]
        x, y = (delta / np.maximum(dist[:, :, None], 1e-12)).transpose(2, 0, 1)
        f, z, t = a.transpose(2, 0, 1)
        return np.stack([x * f, y * f, z, -y * t, x * t], axis=1)


def permanent(pos, indices):
    i, j = indices
    delta = pos[i] - pos[j]
    dist = np.linalg.norm(delta, axis=1)
    f = delta * (np.interp(dist, *radial_pairs()) / np.maximum(dist, 1e-9))[:, None]
    forces = np.zeros_like(pos)
    np.add.at(forces, i, f)
    np.add.at(forces, j, -f)
    return forces, dist
