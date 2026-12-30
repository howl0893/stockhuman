"""Numerical clearance screen for through pads against adjacent coils only."""

from itertools import product
import numpy as np
from simulation.geometry import write
from simulation.screen import winding


def nearest(point, mid, dl):
    local = point - mid
    fraction = np.clip((local * dl).sum(axis=1) / (dl * dl).sum(axis=1), -0.5, 0.5)
    return min(np.linalg.norm(local - fraction[:, None] * dl, axis=1))


def sweep():
    for div in (2, 3):
        radius = 48 / div
        mid, dl, _ = winding(radius, 144, width=0.3)
        planar = np.linalg.norm(dl[:, :2], axis=1) > 1e-12
        mid, dl = mid[planar, :2] * 1000, dl[planar, :2] * 1000
        for label, x in [("center", 0), ("inner", 4), ("outer", radius)]:
            for i, j in product(range(-2, 3), repeat=2):
                if not (i or j):
                    continue
                point = np.array([x, 0]) - np.array([i, j]) * 50 / div
                if np.linalg.norm(point) > radius + 1:
                    continue
                dist = nearest(point, mid, dl)
                yield dict(
                    div=div,
                    site=label,
                    neighbor_x=i,
                    neighbor_y=j,
                    trace_distance_mm=dist,
                    margin_mm=dist - (0.3 + 0.15 + 0.15),
                )


if __name__ == "__main__":
    write(sweep(), "keepouts.csv")
