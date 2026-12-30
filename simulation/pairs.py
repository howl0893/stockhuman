"""Forces between identical, uniformly polarized upright cylinders. mm and mN."""

import csv
from functools import lru_cache
from pathlib import Path

import magpylib as mag
import numpy as np
from scipy.constants import mu_0

BR = 1.48


def dipole(distance, diameter, thickness, br=BR):
    moment = br / mu_0 * np.pi * (diameter / 2000) ** 2 * thickness / 1000
    return 1000 * 3 * mu_0 / (4 * np.pi) * moment**2 / (distance / 1000) ** 4


@lru_cache(maxsize=8192)
def pair(distance, diameter, thickness, dz=0.0, order=5):
    """Radial and vertical force on target displaced by (distance,0,dz).
    Integrate equivalent surface poles ±M over the two target faces.
    """
    if distance <= diameter or min(diameter, thickness) <= 0:
        raise ValueError("Requires positive dimensions and laterally separated magnets")
    radius, height = diameter / 2000, thickness / 1000
    source = mag.magnet.Cylinder(
        polarization=(0, 0, BR), dimension=(2 * radius, height)
    )
    x, w = np.polynomial.legendre.leggauss(order)
    r = radius * np.sqrt((x + 1) / 2)
    theta = np.arange(4 * order) * np.pi / (2 * order)
    xy = np.stack((np.cos(theta), np.sin(theta)), axis=-1) * r[:, None, None]
    points = np.zeros((2, order, len(theta), 3))
    points[..., :2] = xy
    points[..., 0] += distance / 1000
    points[..., 2] = dz / 1000 + np.array([1, -1])[:, None, None] * height / 2
    field = source.getB(points.reshape(-1, 3)).reshape(points.shape)
    avg = (field[0] - field[1]).mean(axis=1)
    force = 1000 * BR / mu_0 * np.pi * radius**2 * (w @ avg) / 2
    return float(force[0]), float(force[2])


def interactions(positions, diameter, thickness, br=BR):
    """Sum unordered pairs once. Optional third coordinate is center height."""
    pos = np.asarray(positions, dtype=float)
    i, j = np.triu_indices(len(pos), 1)
    delta = pos[i] - pos[j]
    rho = np.linalg.norm(delta[:, :2], axis=1)
    dz = delta[:, 2] if pos.shape[1] == 3 else np.zeros(len(i))
    forces = np.zeros((len(pos), 3))
    if not len(i):
        return forces
    radial, vertical = (
        np.array(
            [pair(float(r), diameter, thickness, float(z)) for r, z in zip(rho, dz)]
        ).T
        * (br / BR) ** 2
    )
    f = np.column_stack((delta[:, :2] * (radial / rho)[:, None], vertical))
    np.add.at(forces, i, f)
    np.add.at(forces, j, -f)
    return forces


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "results"
    folder.mkdir(exist_ok=True)
    with (folder / "pairs.csv").open("w", newline="") as stream:
        out = csv.writer(stream)
        out.writerow(
            [
                "diameter_mm",
                "thickness_mm",
                "distance_mm",
                "dz_mm",
                "radial_mN",
                "vertical_mN",
                "dipole_mN",
                "increase_pct",
                "refinement_mN",
            ]
        )
        for d, h in [(8, 2), (10, 2), (12, 2), (12, 3)]:
            for r in sorted([*range(30, 76, 5), 25 * np.sqrt(2)]):
                for z in (0, 0.5):
                    f, v = pair(r, d, h, z)
                    diff = np.linalg.norm(np.array([f, v]) - pair(r, d, h, z, 10))
                    approx = dipole(r, d, h)
                    out.writerow(
                        [
                            d,
                            h,
                            r,
                            z,
                            f,
                            v,
                            approx if not z else None,
                            100 * (f / approx - 1) if not z else None,
                            diff,
                        ]
                    )
