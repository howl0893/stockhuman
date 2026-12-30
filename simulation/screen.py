"""Static E2–E4 feasibility screen. Geometry in mm, force in mN, current in A."""

import csv
from functools import lru_cache
from pathlib import Path

import magpylib as mag
import numpy as np
from simulation.pairs import BR, interactions
from scipy.optimize import linprog

# Relative to E2. Current channels run north, then D2 and F2.
COILS = [(0, y) for y in range(0, 101, 25)] + [(-50, 0), (50, 0)]
PARKED = [
    (x, y) for y in (-50, 0, 250, 300) for x in range(-200, 151, 50) if (x, y) != (0, 0)
]
MU_MOVE, MU_PARK = 0.12, 0.08
SAFETY = 1.5
CONTACT = 0.25  # exploratory minimum fraction of weight
ANGLES = np.arange(12) * np.pi / 6
AXES = np.column_stack((np.cos(ANGLES), np.sin(ANGLES)))
RESULTS = Path(__file__).resolve().parents[1] / "results"


def winding(
    radius,
    resolution=72,
    *,
    width=0.4,
    clearance=0.15,
    copper=69.6,
    inner=4,
    spacing=0.2,
):
    """Two mirrored spirals with reinforced circulation and terminal closure."""
    turns = int((radius - inner) / (width + clearance) + 1e-10)
    t = np.linspace(0, 1, resolution * turns + 1)
    angle = 2 * np.pi * turns * t
    layers = []
    for start, end, z in [(radius, inner, 0), (inner, radius, -spacing)]:
        r = start + (end - start) * t
        layers.append(
            np.column_stack((r * np.cos(angle), r * np.sin(angle), z + 0 * t))
        )
    wire = np.vstack([*layers, layers[0][0]]) / 1000
    dl = np.diff(wire, axis=0)
    resistance = (
        1.68e-8 * np.linalg.norm(dl, axis=1).sum() / (width * 1e-3 * copper * 1e-6)
    )
    return wire[:-1] + dl / 2, dl, resistance


def depth(x, y, radius):
    # 25 mm grid. Assign two colors if diagonal neighbors clear, else four.
    i, j = (x // 25) % 2, (y // 25) % 2
    return 1.3 * (i ^ j) if 2 * radius + 0.55 <= 25 * np.sqrt(2) else 0.45 * (2 * i + j)


def influence(
    radius,
    diameter,
    thickness,
    gap,
    resolution=72,
    *,
    coils=COILS,
    layer_depth=depth,
    torque=False,
    circuit=None,
    **geometry,
):
    mid, dl, resistance = (
        winding(radius, resolution, **geometry) if circuit is None else circuit
    )
    disc = mag.magnet.Cylinder(
        polarization=(0, 0, BR), dimension=(diameter / 1000, thickness / 1000)
    )

    @lru_cache(None)
    def response(x, y, z):
        # Reaction to the Lorentz force on the closed wire in the magnet field.
        center = np.array([x, y, gap + thickness / 2 + z]) / 1000
        arm = mid - center
        df = -1000 * np.cross(dl, disc.getB(arm))
        force = df.sum(axis=0)
        if torque:
            return np.r_[force, np.cross(1000 * arm, df).sum(axis=0)]
        return force

    def matrix(positions):
        return np.array(
            [
                [response(x - a, y - b, layer_depth(a, b, radius)) for a, b in coils]
                for x, y in positions
            ]
        ).transpose(0, 2, 1)

    return matrix, resistance


def limits(
    A,
    p,
    weight,
    limit,
    channels,
    resistance=None,
    contact=CONTACT,
    extra=None,
    safety=SAFETY,
):
    """Maximize signed restart surplus. Conservative inscribed friction polygon."""
    n = A.shape[-1]
    weight = np.broadcast_to(weight, (len(A),))
    k = MU_PARK / safety * np.cos(np.pi / 12)
    normals = np.column_stack((AXES, np.full(len(AXES), k)))
    rows = (normals @ A[1:]).reshape(-1, n)
    rhs = (k * weight[1:, None] - p[1:] @ normals.T).ravel()
    rows = np.vstack([rows, A[:, 2], A[0, 0], -A[0, 0]])
    rhs = np.r_[rhs, (1 - contact) * weight - p[:, 2], 5 - p[0, 0], 5 + p[0, 0]]
    if extra is not None:
        rows = np.vstack([rows, extra[0]])
        rhs = np.r_[rhs, extra[1]]
    bounds = [(-limit, limit) if i < channels else (0, 0) for i in range(n)]
    cost = -A[0, 1] - MU_MOVE * A[0, 2]
    if resistance is not None:
        # Piecewise linear upper envelope of R*I² via secant interpolation.
        # Epigraph variables in watts. Hold channels can only attract.
        rows = np.pad(rows, ((0, 0), (0, n)))
        bounds[n - 2 :] = [(0, limit)] * (channels - (n - 2)) + [(0, 0)] * (
            n - channels
        )
        bounds += [(0, None)] * n
        cost = np.r_[cost, np.full(n, 1e-6)]
        knots = np.linspace(-limit, limit, 17)
        for a, b in zip(knots, knots[1:]):
            rows = np.vstack(
                [rows, np.hstack([resistance * (a + b) * np.eye(n), -np.eye(n)])]
            )
            rhs = np.r_[rhs, np.full(n, resistance * a * b)]
        rows = np.vstack([rows, np.r_[np.zeros(n), np.ones(n)]])
        rhs = np.r_[rhs, 20.0]
    return cost, rows, rhs, bounds


def optimize(
    A, p, weight, limit, channels, resistance=None, contact=CONTACT, extra=None
):
    n = A.shape[-1]
    cost, rows, rhs, bounds = limits(
        A, p, weight, limit, channels, resistance, contact, extra
    )
    fit = linprog(cost, A_ub=rows, b_ub=rhs, bounds=bounds)
    if fit.status == 2:
        return None
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x[:n]


def sweep():
    for radius in (17, 21, 24, 25):
        for d, h, mass in [(12, 3, 35), (12, 2, 20), (10, 2, 18), (8, 2, 15)]:
            for gap in (2.2, 2.7):
                matrix, R = influence(radius, d, h, gap)
                weight = mass * 9.81
                limit = min(1.5, 10.5 / R)
                for y in range(0, 101, 5):
                    positions = np.array([(0, y), *PARKED])
                    A = matrix(positions)
                    p = interactions(positions, d, h)
                    for mode in ("off", "path", "shape", "budget5", "budget7"):
                        row = dict(
                            radius_mm=radius,
                            diameter_mm=d,
                            thickness_mm=h,
                            mass_g=mass,
                            gap_mm=gap,
                            y_mm=y,
                            mode=mode,
                            resistance_ohm=round(R, 4),
                            pitch_clear=2 * radius + 0.55 <= 50,
                        )
                        I = (
                            np.zeros(7)
                            if mode == "off"
                            else optimize(
                                A,
                                p,
                                weight,
                                limit,
                                5 if mode in ("path", "budget5") else 7,
                                R if mode.startswith("budget") else None,
                            )
                        )
                        if I is None:
                            yield dict(row, feasible=False)
                            continue
                        force = A @ I + p
                        normal = weight - force[:, 2]
                        parked = np.linalg.norm(force[1:, :2], axis=1)
                        metrics = dict(
                            restart_mN=force[0, 1] - MU_MOVE * normal[0],
                            forward_mN=force[0, 1],
                            transverse_mN=force[0, 0],
                            min_normal_mN=min(normal),
                            max_parked_mN=max(parked),
                            park_reserve_mN=min(MU_PARK * normal[1:] - SAFETY * parked),
                            power_W=R * (I @ I),
                            max_voltage_V=R * max(abs(I)),
                        )
                        metrics.update({f"I{i}_A": v for i, v in enumerate(I)})
                        yield dict(
                            row,
                            feasible=True,
                            **{k: round(v, 5) for k, v in metrics.items()},
                        )


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    rows = list(sweep())
    with (RESULTS / "screen.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} static snapshots written")
