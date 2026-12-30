"""Equal channel, mixed-load comparison. Run with python -m simulation.stability."""

from itertools import product
import numpy as np
from simulation import screen as s
from simulation.geometry import stack, layout, write
from simulation.pieces import PROFILES, opening, pieces, clearance
from simulation.support import support

ROT = np.diag([-1, -1, 1])


def fixture(div, route, phase):
    diag = route != "opening"
    coils, end, rot = layout(div, diag, diag)
    parked = np.array(coils[-2:] if diag else s.PARKED, dtype=float)
    if route == "reduced":
        coils = coils[: div + 3] + coils[-2:]  # assist only near starting square
    _, depth = stack(50 / div, 48 / div, 0.3, 0.2, phase)
    matrix, r = s.influence(
        48 / div, 10, 2, 2.7, coils=coils, layer_depth=depth, width=0.3, torque=True
    )
    return end, rot, parked, matrix, r


def snapshots(div, end, rot, parked, matrix, reverse, offset, steps):
    frame = ROT @ rot if reverse else rot
    start, stop = (end, np.zeros(2)) if reverse else (np.zeros(2), end)
    start = start + frame[:2, :2].T @ offset
    data = []
    for t in np.linspace(0, 1, steps + 1):
        pos = np.vstack([start + t * (stop - start), parked])
        p = s.interactions(pos, 10, 2) @ frame.T
        if t == 1:
            data.append((None, None, p))
            break
        field = matrix(pos)
        # Three nearest path channels plus fixed steering and two holds.
        omit = 0 if (1 - t if reverse else t) > 0.5 else div
        if div == 3:
            field = np.delete(field, omit, axis=2)
        data.append((frame @ field[:, :3], frame @ field[:, 3:], p))
    return start, stop, data


def score(data, R, props):
    weight = props[:, 2] * 9.81
    off = min(
        np.min(s.MU_PARK * weight - s.SAFETY * np.linalg.norm(p[:, :2], axis=1))
        for _, _, p in (data[0], data[-1])
    )
    capped = []
    raw = []
    usage = []
    power = []
    reserve = []
    lift = []
    for A, T, p in data[:-1]:
        rows, check = support(A, T, p, props)
        args = (A, p, weight, min(1.5, 10.5 / R), A.shape[-1], R, 0.5)
        i = s.optimize(*args)
        if i is None:
            continue

        def surplus(current):
            f = A[0] @ current + p[0]
            return f[1] - 0.12 * (weight[0] - f[2])

        raw.append(surplus(i))
        usage.append(max(check(i)))
        if np.max(rows[0] @ i - rows[1]) > 1e-7:
            i = s.optimize(*args, extra=rows)
            if i is None:
                continue
        if max(check(i)) > 1.000001:
            raise ArithmeticError("Support bound exceeded")
        capped.append(surplus(i))
        power.append(R * (i @ i))
        f = A @ i + p
        lift.append(f[0, 2] / weight[0])
        reserve.append(
            min(
                s.MU_PARK * (weight[1:] - f[1:, 2])
                - s.SAFETY * np.linalg.norm(f[1:, :2], axis=1)
            )
        )
    n = len(data) - 1
    return dict(
        off_mN=off,
        infeasible=n - len(capped),
        raw_min_mN=min(raw) if len(raw) == n else None,
        raw_peak_support=max(usage, default=None),
        peak_W=max(power, default=None),
        peak_lift_fraction=max(lift, default=None),
        park_mN=min(reserve, default=None),
        min_mN=min(capped) if len(capped) == n else None,
        positive=len(capped) == n and min(capped) > 0 and off >= 0,
    )


def cases(div, route, phase, offsets, loads, steps):
    end, rot, parked, matrix, R = fixture(div, route, phase)
    for rev, offset in product((False, True), offsets):
        start, stop, data = snapshots(div, end, rot, parked, matrix, rev, offset, steps)
        for profile, kind, ratio in loads:
            kinds = opening(parked) if route == "opening" else kind + "PP"
            props = pieces(kinds, profile, ratio)
            gap = clearance(start, stop, parked, props[:, 1])
            row = dict(
                div=div,
                route=route,
                origin_x=phase[0],
                origin_y=phase[1],
                reverse=rev,
                lateral_mm=offset[0],
                forward_mm=offset[1],
                samples=steps,
                profile=profile,
                piece=kinds[0],
                com_ratio=ratio,
                mass_g=props[0, 2],
                com_mm=props[0, 3],
                clearance_mm=gap,
                channels=data[0][0].shape[-1],
            )
            if gap <= 0:
                yield dict(row, positive=False)
            else:
                yield dict(row, **score(data, R, props))


def study():
    for div in (2, 3):
        for route in ("opening", "assisted", "reduced"):
            kinds = (
                "P" if route == "opening" else "PQKBNR" if route == "assisted" else "PQ"
            )
            yield from cases(
                div, route, (0, 0), [(0, 0)], list(product(PROFILES, kinds, [0.33])), 24
            )


def sensitivity():
    for div in (2, 3):
        for route in ("opening", "assisted"):
            kinds = "P" if route == "opening" else "PQ"
            for origin in product(range(2 if div == 3 else 1), repeat=2):
                loads = list(product(("compact", "light"), kinds, [0.33]))
                yield from cases(
                    div,
                    route,
                    origin,
                    [(0, 0), (-2, 0), (2, 0), (0, -2), (0, 2)],
                    loads,
                    12,
                )
        yield from cases(
            div,
            "assisted",
            (0, 0),
            [(0, 0)],
            list(product(PROFILES, "PQ", [0.22, 0.45])),
            24,
        )


if __name__ == "__main__":
    write(study(), "stability.csv")
    write(sensitivity(), "sensitivity.csv")
