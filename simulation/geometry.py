"""M1 static geometry search with three identical pieces. Run from repository root."""

import csv
from itertools import product
import numpy as np
from simulation import screen as s


def layout(divisions, diagonal, assist):
    step = 50 / divisions
    end = np.array([50 * int(diagonal), 50])
    path = [tuple(end * k / divisions) for k in range(divisions + 1)]
    parked = [(50, 0), (0, 50) if diagonal else (-50, 0)]
    if diagonal and assist:
        path += [(step, 0), (0, step), (50 - step, 50), (50, 50 - step)]
    c = 1 / np.sqrt(2) if diagonal else 1
    t = c if diagonal else 0
    rotation = np.array([[c, -t, 0], [t, c, 0], [0, 0, 1]])
    return path + parked, end, rotation


def stack(pitch, radius, width, spacing, phase=(0, 0)):
    required = 2 * radius + width + 0.15
    if required > 2 * pitch:
        raise ValueError("Coils overlap on repeat")
    pairs = 2 if required <= pitch * np.sqrt(2) else 4

    def depth(x, y, _):
        i, j = (round(x / pitch) + phase[0]) % 2, (round(y / pitch) + phase[1]) % 2
        return (i ^ j) * 1.3 if pairs == 2 else (2 * i + j) * (0.25 + spacing)

    return pairs, depth


def candidates():
    for divisions, ratio in product((2, 3), (0.68, 0.96)):
        for width, copper, inner, spacing in [
            (0.4, 69.6, 4, 0.2),
            (0.3, 69.6, 4, 0.2),
            (0.5, 69.6, 4, 0.2),
            (0.4, 104.4, 4, 0.2),
            (0.4, 69.6, 3, 0.2),
            (0.4, 69.6, 4, 0.3),
        ]:
            yield divisions, ratio * 50 / divisions, width, copper, inner, spacing


def evaluate(
    case, d, h, gap, route, loads, resolution=72, samples=12, phase=(0, 0), trace=None
):
    div, r, width, cu, inner, spacing = case
    pitch = 50 / div
    pairs, depth = stack(pitch, r, width, spacing, phase)
    coils, end, rot = layout(div, route != "straight", route == "assist")
    matrix, R = s.influence(
        r,
        d,
        h,
        gap,
        resolution,
        coils=coils,
        layer_depth=depth,
        width=width,
        copper=cu,
        inner=inner,
        spacing=spacing,
    )
    snapshots = []
    for fraction in np.linspace(0, 1, samples + 1):
        positions = np.array([fraction * end, *coils[-2:]])
        snapshots.append(
            (rot @ matrix(positions), s.interactions(positions, d, h) @ rot.T)
        )
    for mass, br in loads:
        weight = 9.81 * mass
        scale = br / s.BR
        off = min(
            s.MU_PARK * weight
            - s.SAFETY * scale**2 * max(np.linalg.norm(p[:, :2], axis=1))
            for _, p in (snapshots[0], snapshots[-1])
        )
        surplus = []
        power = []
        reserve = []
        for A, p in snapshots[:-1]:
            A, p = A * scale, p * scale**2
            i = s.optimize(A, p, weight, min(1.5, 10.5 / R), len(coils), R, contact=0.5)
            if i is None:
                surplus.append(None)
                continue
            f = A @ i + p
            normal = weight - f[:, 2]
            parked = np.linalg.norm(f[1:, :2], axis=1)
            reserve.append(min(s.MU_PARK * normal[1:] - s.SAFETY * parked))
            power.append(R * (i @ i))
            surplus.append(f[0, 1] - s.MU_MOVE * normal[0])
        if trace is not None:
            trace.extend(surplus)
        complete = None not in surplus
        yield dict(
            origin_x=phase[0],
            origin_y=phase[1],
            samples=samples,
            resolution=resolution,
            pitch_mm=pitch,
            radius_mm=r,
            width_mm=width,
            copper_um=cu,
            inner_mm=inner,
            spacing_mm=spacing,
            layers=2 * pairs,
            turns=int((r - inner) / (width + 0.15) + 1e-10),
            resistance_ohm=R,
            diameter_mm=d,
            thickness_mm=h,
            gap_mm=gap,
            mass_g=mass,
            br_T=br,
            route=route,
            channels=len(coils),
            infeasible=surplus.count(None),
            launch_mN=surplus[0],
            min_mN=min(surplus) if complete else None,
            worst_fraction=np.argmin(surplus) / samples if complete else None,
            peak_W=max(power, default=None),
            park_reserve_mN=min(reserve, default=None),
            off_reserve_mN=off,
            positive=complete and min(surplus) > 0 and off >= 0,
        )


def search():
    # Compare winding variants with one magnet before varying loads.
    for case in candidates():
        for gap, route in product((2.2, 2.7), ("straight", "diagonal", "assist")):
            yield from evaluate(case, 10, 2, gap, route, [(18, 1.48)])


def write(rows, filename):
    with (s.RESULTS / filename).open("w", newline="") as f:
        for index, row in enumerate(rows):
            if not index:
                out = csv.DictWriter(f, fieldnames=row.keys())
                out.writeheader()
            out.writerow(row)


if __name__ == "__main__":
    s.RESULTS.mkdir(exist_ok=True)
    write(search(), "geometry.csv")
