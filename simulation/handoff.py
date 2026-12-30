"""Position-indexed current schedules. No time-domain motion is assumed."""

import csv
from functools import lru_cache
from itertools import product
import numpy as np
from scipy import sparse
from scipy.optimize import linprog
from simulation import screen as s
from simulation.connections import circuit
from simulation.geometry import layout, stack
from simulation.pieces import clearance, opening, pieces
from simulation.support import support
from simulation.stability import ROT


def fixture(name):
    if name in ("opening", "file"):
        parked = np.array(s.PARKED, float)
        kinds = opening(parked)
        if name == "file":
            parked[s.PARKED.index((-50, 0))] += [2, 1]
            parked[s.PARKED.index((50, 0))] += [0, -2]
        return parked, kinds
    if name == "flank":
        return (
            np.array([[-48, 1], [50, 0], [-50, 50], [0, -50], [50, 100]], float),
            "PPNBRp",
        )
    if name == "gate":
        return (
            np.array([[48, 1], [0, 50], [-50, 0], [0, -50], [100, 50]], float),
            "QPNBRp",
        )
    if name == "narrow":
        return (
            np.array(
                [[48, 2], [2, 48], [-50, 50], [50, -50], [100, 0], [50, 100]], float
            ),
            "QKQBRnp",
        )
    raise ValueError(name)


@lru_cache(None)
def model(div, diag, phase, depth_return, resolution, bridge=False):
    pitch = 50 / div
    path, end, rot = layout(div, diag, True)
    step = end / div
    coils = [tuple(-step), *path[:-2], tuple(end + step), *path[-2:]]
    # Put all path slots first, including a rear site at each end.
    coils.insert(div + 2, coils.pop(-3))
    if bridge and diag and div == 3:
        coils[div + 3 : -2] = [
            (pitch * i, pitch * k)
            for j in range(-1, div + 1)
            for i, k in ((j, j + 1), (j + 1, j))
        ]
    _, depth = stack(pitch, pitch - 1.2, 0.3, 0.2, phase)
    field, R = s.influence(
        pitch - 1.2,
        10,
        2,
        2.7,
        coils=coils,
        layer_depth=depth,
        torque=True,
        circuit=circuit(div, resolution, depth_return),
    )
    return np.array(coils), end, rot, field, R


def allowed(div, u, wide=False):
    # At a switch both departing and entering currents are exactly zero.
    x = round(div * u, 9)
    if wide:
        return np.abs(np.arange(-1, div + 2) - x) < 2
    return np.abs(np.arange(-1, div + 2) - x) < 1.5


def solve(samples, props, R, div, reverse, wide=False, mids=(), safety=1.5):
    weight = 9.81 * props[:, 2]
    steps = len(samples) - 1
    n = samples[0][0].shape[-1]
    blocks = []
    rhs = []
    bounds = []
    for j, (A, T, p) in enumerate(samples):
        extra, _ = support(A, T, p, props)
        cost, B, b, box = s.limits(
            A, p, weight, min(1.5, 10.5 / R), n, R, 0.53, extra, safety
        )
        # Leave interpolation headroom on transverse force.
        b[12 * (len(p) - 1) + len(p) : 12 * (len(p) - 1) + len(p) + 2] -= 1
        for k, on in enumerate(
            allowed(div, 1 - j / steps if reverse else j / steps, wide)
        ):
            if not on:
                box[k] = (0, 0)
        if n == 18:
            u = round(4 * (1 - j / steps if reverse else j / steps), 8)
            u = min(3.9, max(0.1, u))
            for k in range(10):
                if not (k // 2 - 1 < u < k // 2 + 1):
                    box[6 + k] = (0, 0)
        if j == steps:
            box[:n] = [(0, 0)] * n
        # Drop inequalities already guaranteed by the per-variable bounds.
        check = len(b) - 16 * n - 1
        keep = np.ones(len(b), bool)
        keep[:check] = np.abs(B[:check, :n]).sum(axis=1) * 1.5 > b[:check] - 1e-9
        B, b = B[keep], b[keep]
        # Maximize a shared restart surplus, with a cap, through 5/6 travel.
        if j * 6 <= 5 * steps:
            B = np.vstack([B, np.r_[cost[:n], np.zeros(n)]])
            b = np.r_[b, p[0, 1] - s.MU_MOVE * (weight[0] - p[0, 2])]
        blocks.append(sparse.csr_matrix(B))
        rhs.append(b)
        bounds.extend(box)
    B = sparse.block_diag(blocks, format="csr")
    margin = np.zeros(B.shape[0])
    margin[np.cumsum([len(b) for b in rhs])[: 5 * steps // 6 + 1] - 1] = 1
    delta = sparse.kron(
        sparse.diags([-1.0, 1.0], [0, 1], shape=(steps, steps + 1)),
        sparse.eye(n, 2 * n),
    )
    slew = 18 / steps
    B = sparse.vstack([B, delta, -delta])
    B = sparse.hstack(
        [B, sparse.csr_matrix(np.r_[margin, np.zeros(2 * steps * n)][:, None])]
    )
    b = np.r_[np.concatenate(rhs), np.full(2 * steps * n, slew)]
    if mids:
        # Also constrain restart halfway between knots using the interpolated currents.
        rows = []
        rhs2 = []
        for j, (A, T, p) in enumerate(mids):
            row = sparse.lil_matrix((1, B.shape[1]))
            for slot in (j, j + 1):
                row[0, 2 * n * slot : 2 * n * slot + n] = -0.5 * (
                    A[0, 1] + 0.12 * A[0, 2]
                )
            row[0, -1] = 1
            rows.append(row)
            rhs2.append(p[0, 1] - 0.12 * (weight[0] - p[0, 2]))
        B = sparse.vstack([B, *rows])
        b = np.r_[b, rhs2]
    # Small power penalty discourages irrelevant holding currents.
    c = np.r_[np.tile(np.r_[np.zeros(n), np.full(n, 0.0005 / steps)], steps + 1), -1]
    fit = linprog(c, A_ub=B, b_ub=b, bounds=bounds + [(None, 6)])
    if fit.status == 2:
        return None
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x[:-1].reshape(-1, 2 * n)[:, :n]


def run(
    div,
    name,
    reverse,
    mass,
    phase=(0, 0),
    steps=24,
    sub=4,
    wide=False,
    depth_return=2.0,
    resolution=96,
    bridge=False,
    midcheck=True,
    safety=1.5,
):
    diag = name in ("gate", "narrow")
    coils, end, frame, field, R = model(
        div, diag, phase, depth_return, resolution, bridge
    )
    parked, kinds = fixture(name)
    props = pieces(kinds, "light", 0.45)
    props[0, 2] = mass
    start, stop = (end, np.zeros(2)) if reverse else (np.zeros(2), end)
    if reverse:
        frame = ROT @ frame
    if name != "opening":
        start = start - 2 * frame[1, :2]
    gap = clearance(start, stop, parked, props[:, 1])
    row = dict(
        bridge=bridge,
        midcheck=midcheck,
        div=div,
        fixture=name,
        reverse=reverse,
        mass_g=mass,
        origin_x=phase[0],
        origin_y=phase[1],
        wide=wide,
        steps=steps,
        sub=sub,
        depth_mm=depth_return,
        resolution=resolution,
        clear_mm=gap,
    )
    if safety != 1.5:
        row["solver_safety"] = safety
    if gap <= 0:
        return dict(row, status="collision"), []

    @lru_cache(None)
    def snapshot(k):
        pos = np.vstack([start + (stop - start) * (k / (steps * sub)), parked])
        F = field(pos)
        return frame @ F[:, :3], frame @ F[:, 3:], s.interactions(pos, 10, 2) @ frame.T

    knots = [snapshot(k * sub) for k in range(steps + 1)]
    mids = (
        [snapshot(j * sub + sub // 2) for j in range(5 * steps // 6)]
        if midcheck
        else []
    )
    I = solve(knots, props, R, div, reverse, wide, mids, safety)
    if I is None:
        return dict(row, status="infeasible"), []
    w = 9.81 * props[:, 2]
    off = min(
        min(s.MU_PARK * w - s.SAFETY * np.linalg.norm(p[:, :2], axis=1))
        for _, _, p in (knots[0], knots[-1])
    )
    trace = []
    for k in range(steps * sub + 1):
        j = min(k // sub, steps - 1)
        i = I[j] + (k / sub - j) * (I[j + 1] - I[j])
        A, T, p = snapshot(k)
        f = A @ i + p
        N = w - f[:, 2]
        _, usage = support(A, T, p, props)
        trace.append(
            dict(
                fraction=k / (steps * sub),
                restart=f[0, 1] - 0.12 * N[0],
                lateral=abs(f[0, 0]),
                normal=min(N / w),
                support=max(usage(i)),
                park=min(0.08 * N[1:] - 1.5 * np.linalg.norm(f[1:, :2], axis=1)),
                power=R * (i @ i),
                active=sum(abs(i) > 1e-7),
                currents=" ".join(f"{x:.8f}" for x in i),
            )
        )

    def peak(key):
        return max(t[key] for t in trace)

    def low(key):
        return min(t[key] for t in trace)

    worst = min(
        (t for t in trace if t["fraction"] <= 5 / 6), key=lambda t: t["restart"]
    )
    positive = (
        worst["restart"] > 0
        and low("normal") >= 0.5 - 1e-7
        and peak("support") <= 1.000001
        and low("park") >= -1e-6
        and peak("lateral") <= 5.000001
        and off >= 0
    )
    return (
        dict(
            row,
            status="positive" if positive else "weak",
            off_mN=off,
            restart_mN=worst["restart"],
            worst_fraction=worst["fraction"],
            lateral_mN=peak("lateral"),
            normal_fraction=low("normal"),
            support=peak("support"),
            park_mN=low("park"),
            peak_W=peak("power"),
            active=peak("active"),
            max_step_A=np.abs(np.diff(I, axis=0)).max(),
            sites_mm=" ".join(f"{x:.4f},{y:.4f}" for x, y in coils),
        ),
        trace,
    )


def study():
    for div, name, rev in product(
        (3, 2), ("opening", "file", "flank", "gate", "narrow"), (False, True)
    ):
        for mass in ((18, 22) if name in ("gate", "narrow") else (18,)):
            yield run(div, name, rev, mass)
            if div == 3 and name in ("gate", "narrow"):
                yield run(div, name, rev, mass, bridge=True)


def save(cases, label):
    with (s.RESULTS / (label + ".csv")).open("w", newline="") as summary, (
        s.RESULTS / (label + "_traces.csv")
    ).open("w", newline="") as traces:
        rows = []
        out = None
        for index, (row, trace) in enumerate(cases):
            rows.append(dict(case=index, **row))
            if trace and out is None:
                out = csv.DictWriter(traces, fieldnames=["case", *trace[0]])
                out.writeheader()
            for sample in trace:
                out.writerow(dict(case=index, **sample))
            print(
                index,
                row["fixture"],
                row["status"],
                round(row.get("restart_mN", 0), 2),
                flush=True,
            )
        writer = csv.DictWriter(
            summary, fieldnames=list(dict.fromkeys(k for row in rows for k in row))
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    save(study(), "profiles")
