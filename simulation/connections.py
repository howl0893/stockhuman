"""Periodic winding, two separate feeds and an inner through connection. mm."""

from itertools import product
import numpy as np
from scipy.spatial import cKDTree
from simulation.keepouts import nearest
from simulation.geometry import write

PAD = 0.30
TRACE = 0.15
GAP = 0.15


def design(div, inset=1.2, shift=0.45, angle=0, resolution=144, turn_pitch=0.475):
    pitch = 50 / div
    radius = pitch - inset
    turns = int((radius - 4) / turn_pitch)
    if turns < 1:
        raise ValueError("No complete winding turns")
    a = np.deg2rad(angle)
    rot = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    t = np.linspace(0, turns, resolution * turns + 1)
    r = radius - (radius - 4) * t / turns
    xy = np.column_stack([r * np.cos(2 * np.pi * t), r * np.sin(2 * np.pi * t)])
    top = np.vstack([[pitch - 0.35, -0.46], xy, [shift, 0]]) @ rot
    bottom = (
        top[::-1] * [1, -1] if not angle else top[::-1] @ rot.T @ np.diag([1, -1]) @ rot
    )
    if shift == 4:
        return top[:-1], bottom[1:]
    return top, bottom


def margins(div, inset, shift, angle, checker=False, turn_pitch=0.475):
    pitch = 50 / div
    top, bottom = design(div, inset, shift, angle, turn_pitch=turn_pitch)
    pads = np.array([top[0], top[-1], bottom[-1]])
    pad_gap = trace_gap = same_gap = np.inf

    # Midpoint kd-tree on subdivided straight leads for neighboring same-layer paths.
    def sample(line):
        return np.vstack(
            [
                np.linspace(line[0], line[1], 51),
                line[2:-2],
                np.linspace(line[-2], line[-1], 101),
            ]
        )

    samples = [sample(line) for line in (top, bottom)]
    for i, j in product(range(-2, 3), repeat=2):
        offset = pitch * np.array([i, j])
        distances = np.linalg.norm(pads[:, None, :] + offset - pads, axis=2)
        if not i and not j:
            np.fill_diagonal(distances, np.inf)
        pad_gap = min(pad_gap, distances.min() - 2 * PAD - GAP)
        if ((i + j) % 2 == 0 if checker else i % 2 == 0 and j % 2 == 0) and (i or j):
            for path in samples:
                # Vertex distance less half the longest segment on each path
                # gives a conservative bound on true segment separation.
                step = max(np.linalg.norm(np.diff(path, axis=0), axis=1))
                bound = cKDTree(path).query(path + offset)[0].min() - step
                same_gap = min(same_gap, bound - 2 * TRACE - GAP)
        for k, point in enumerate(pads + offset):
            if np.linalg.norm(point) > pitch + 1:
                continue
            for layer, line in enumerate((top, bottom)):
                if not i and not j:
                    # Omit only the incident segment. Use opposite layer for feed keepout.
                    if k == 1:
                        line = line[:-1] if not layer else line[1:]
                    if k == 0 and not layer:
                        line = line[1:]
                    if k == 2 and layer:
                        line = line[:-1]
                dist = nearest(point, (line[1:] + line[:-1]) / 2, np.diff(line, axis=0))
                trace_gap = min(trace_gap, dist - PAD - TRACE - GAP)
    # Nearest nonlocal point-to-segment distances on the same spiral.
    line = samples[0]
    dl = np.diff(line, axis=0)
    arc = np.r_[0, np.cumsum(np.linalg.norm(dl, axis=1))]
    pairs = cKDTree(line).query_pairs(1.5, output_type="ndarray")
    pairs = pairs[np.abs(arc[pairs[:, 0]] - arc[pairs[:, 1]]) > 2]
    a, b = np.vstack([pairs, pairs[:, ::-1]]).T
    b = np.minimum(b, len(dl) - 1)
    v = line[a] - line[b]
    t = np.clip((v * dl[b]).sum(axis=1) / (dl[b] ** 2).sum(axis=1), 0, 1)
    turn_gap = np.linalg.norm(v - t[:, None] * dl[b], axis=1).min() - 2 * TRACE - GAP
    return dict(
        turn_mm=turn_gap,
        div=div,
        inset_mm=inset,
        shift_mm=shift,
        angle_deg=angle,
        pad_mm=pad_gap,
        trace_mm=trace_gap,
        same_layer_bound_mm=same_gap,
    )


def circuit(
    div, resolution=96, return_depth=2.0, inset=1.2, turn_pitch=0.475, pair_spacing=0.2
):
    """Close at a hypothetical local return plane below the pair, for field estimates."""
    if not 0 < pair_spacing < return_depth:
        raise ValueError("Check copper plane order")
    top, bottom = design(div, inset=inset, resolution=resolution, turn_pitch=turn_pitch)

    def xyz(points, z):
        return np.column_stack([points, np.full(len(points), z)])

    path = np.vstack(
        [
            xyz(top, 0),
            xyz(bottom, -pair_spacing),
            xyz([bottom[-1], top[0]], -return_depth),
            [*top[0], 0],
        ]
    )
    # Subdivide long radial, vertical and closure segments before quadrature.
    lengths = np.linalg.norm(np.diff(path, axis=0), axis=1)
    chunks = []
    start = 0
    for j in np.flatnonzero(lengths > 1):
        chunks.extend(
            [
                path[start:j],
                np.linspace(
                    path[j], path[j + 1], int(lengths[j] / 0.1) + 2, endpoint=False
                ),
            ]
        )
        start = j + 1
    wire = np.vstack([*chunks, path[start:]]) / 1000
    dl = np.diff(wire, axis=0)
    r = 1.68e-8 * lengths.sum() / 1000 / (0.0003 * 69.6e-6)
    return wire[:-1] + dl / 2, dl, r


if __name__ == "__main__":
    write(
        (
            margins(*case)
            for case in product((2, 3), (1.0, 1.2, 1.4), (0, 0.45, 4), (0, 10, 90))
        ),
        "connections.csv",
    )
