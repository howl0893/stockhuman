"""Direct M1 comparisons and coil-only Bz viewing kernel at magnet-center height."""

import json
import numpy as np
from scipy.constants import mu_0
from simulation.connections import circuit
from simulation.screen import influence, RESULTS
from simulation.geometry import write
from .fields import Fields
from .experiments import RUNS


def samples():
    for div in (2, 3):
        for layer in range(4):
            src = np.array([[layer // 2, layer % 2]]) * 50 / div
            model = Fields(div, src)
            direct, _ = influence(
                0,
                10,
                2,
                2.7 + layer * 0.45,
                coils=[(0, 0)],
                torque=True,
                circuit=circuit(div),
            )
            for d in [0, 4.3, 9.2, 15.3, 18.8, 25.1, 35.35, 50.2, 95.6]:
                theta = np.arange(8) * np.pi / 4
                pos = np.column_stack([np.cos(theta), np.sin(theta)]) * d
                delta = direct(pos)[:, :5, 0] - model.coils(pos + src)[:, :, 0]
                yield dict(
                    div=div,
                    layer=layer,
                    distance=d,
                    maxForceError_mN_A=max(np.linalg.norm(delta[:, :3], axis=1)),
                    maxTorqueError_mNmm_A=max(np.linalg.norm(delta[:, 3:], axis=1)),
                )


def kernel(div, gap):
    mid, dl, _ = circuit(div)
    out = []
    for z in range(4):
        row = []
        for r in np.arange(0, 101, 0.5):
            arm = (
                np.array([[r, 0, gap + 1 + z * 0.45], [-r, 0, gap + 1 + z * 0.45]])[
                    :, None, :
                ]
                * 0.001
                - mid
            )
            b = (
                mu_0
                / (4 * np.pi)
                * (
                    np.cross(dl, arm) / np.linalg.norm(arm, axis=2)[:, :, None] ** 3
                ).sum(axis=1)
            )
            row.append(round(float(b[:, 2].mean() * 1000), 6))
        out.append(row)
    return out


if __name__ == "__main__":
    write(samples(), "field_check.csv")
    (RUNS / "field.json").write_text(json.dumps({d: kernel(d, 2.7) for d in (2, 3)}))
