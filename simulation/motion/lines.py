"""Reference field streamlines for one energized coil in a vertical cutting plane."""

from pathlib import Path
import json
import numpy as np
from simulation.connections import circuit
from .experiments import RUNS


def streamlines(div):
    mid, dl, _ = circuit(div)

    def tangent(q):
        arm = np.array([q[0], 0, q[1]]) / 1000 - mid
        b = (np.cross(dl, arm) / np.linalg.norm(arm, axis=1)[:, None] ** 3).sum(axis=0)[
            [0, 2]
        ]
        return b / np.linalg.norm(b)

    lines = []
    for x in (-3, -2, -1, 1, 2, 3):
        q = np.array([float(x), 0.0])
        path = [q.tolist()]
        for _ in range(350):
            q = q + 0.28 * tangent(q + 0.14 * tangent(q))
            path.append(q.round(3).tolist())
            if q[1] < 0 or abs(q[0]) > 45:
                break
        lines.append(path)
    return lines


if __name__ == "__main__":
    (RUNS / "lines.json").write_text(json.dumps({i: streamlines(i) for i in (2, 3)}))
