"""Projected eddy currents in coaxial conducting annuli. SI internally."""

from functools import lru_cache
from itertools import product
import numpy as np
from scipy.special import ellipk, ellipe
from .connections import circuit
from .geometry import write

MU = 4e-7 * np.pi
RHO = 1.5e-6


def mutual(a, b, d):
    """Coaxial circular filaments. Caller regularizes self terms."""
    q = 4 * a * b / ((a + b) ** 2 + d * d)
    return MU * np.sqrt(a * b / q) * ((2 - q) * ellipk(q) - 2 * ellipe(q))


def sheet(radius, thickness, center, rho, n, layers):
    dr = radius / n
    dz = thickness / layers
    r = np.tile((np.arange(n) + 0.5) * dr, layers)
    z = np.repeat(center + ((np.arange(layers) + 0.5) * dz - thickness / 2), n)
    return np.array(
        [r, z, 2 * np.pi * r * rho / (dr * dz), np.full_like(r, 0.2235 * (dr + dz))]
    )


def coupling(r, z, x, resolution):
    mid, dl, _ = circuit(3, resolution=resolution, turn_pitch=0.51)
    dx, dy, h = mid.T
    dx = dx - x
    radius = np.hypot(dx, dy)
    # A_phi per ampere is mutual inductance divided by circumference.
    weight = (dx * dl[:, 1] - dy * dl[:, 0]) / (2 * np.pi * radius**2)
    return np.array([mutual(a, radius, h - b) @ weight for a, b in zip(r, z)])


@lru_cache(128)
def system(gap=2.7, x=0, n=10, coat=False, back=0, resolution=96, empty=False, rho=RHO):
    if back and x:
        raise ValueError("Backing and disc must be concentric")
    parts = []
    if not empty:
        parts.append(sheet(0.005, 0.002, (gap + 1) * 0.001, rho, n, round(0.4 * n)))
        if coat:
            for z in (gap - 0.005, gap + 2.005):
                parts.append(sheet(0.005, 0.00001, z * 0.001, 2e-8, n, 1))
    if back:
        parts.append(sheet(0.020, 0.00003, -back * 0.001, 3e-8, 2 * n, 1))
    if not parts:
        return np.empty((0, 0)), np.empty(0), np.empty(0)
    r, z, R, g = np.hstack(parts)
    d = z[:, None] - z
    np.fill_diagonal(d, g)
    L = mutual(r[:, None], r, d)
    M = coupling(r, z, x * 0.001, resolution)
    return L, R, M


def response(hz, **params):
    L, R, M = system(**params)
    if not len(M):
        return 0j
    w = 2 * np.pi * hz
    return w * w * M @ np.linalg.solve(np.diag(R) + 1j * w * L, M)


def rows():
    for case, args in [
        ("bulk", {}),
        ("film", dict(coat=True)),
        ("foil", dict(back=5)),
        ("lower conductivity", dict(rho=3e-6)),
        ("coarse", dict(n=5, resolution=48)),
        ("fine", dict(n=20, resolution=192)),
    ]:
        for gap, x in product((2.7, 3.2, 4.55), (0, 4, 8, 11.785)):
            if case == "foil" and x:
                continue
            if case in ("coarse", "fine") and gap != 2.7:
                continue
            for f in (10000, 50000, 100000, 250000):
                z = response(f, x=x, gap=gap, **args)
                background = response(f, empty=True, back=5) if case == "foil" else 0j
                shift = (
                    response(f, empty=True, back=5.1) - background
                    if case == "foil"
                    else 0j
                )
                dz = z - background
                yield dict(
                    case=case,
                    gap=gap,
                    x=x,
                    hz=f,
                    deltaRmOhm=dz.real * 1e3,
                    deltaLnH=dz.imag * 1e9 / (2 * np.pi * f),
                    contrastUV=abs(dz) * 1e4,
                    foilDriftUV=abs(shift) * 1e4,
                    driveV=0.01 * abs(2.176 + 1j * 2 * np.pi * f * 150e-6 + z),
                )


def templates(rho=RHO):
    # Angular average approximated using the positive X response.
    radii = np.arange(0, 51, 2)
    values = np.array(
        [
            [
                [response(f, gap=2.7 + 0.45 * layer, x=x, rho=rho) for x in radii]
                for layer in range(4)
            ]
            for f in (50000, 100000)
        ]
    )
    return radii, values


def cold(rho=RHO):
    radii, delta = templates(rho)
    coords = np.array(list(product(range(8), repeat=2)))
    offsets = np.array(list(product((-1, 0, 1), repeat=2)))
    taps = (3 * coords[:, None] + offsets).reshape(-1, 2)
    layers = 2 * (taps[:, 0] % 2) + taps[:, 1] % 2
    size = len(taps)
    pts = 50 * coords
    rng = np.random.default_rng(1181)

    def layout(spread):
        xy = []
        truth = np.zeros(64, bool)
        for index in rng.permutation(64):
            p = pts[index] + rng.uniform(-spread, spread, 2)
            if not xy or min(np.linalg.norm(xy - p, axis=1)) >= 34:
                xy.append(p)
                truth[index] = True
            if len(xy) == 32:
                return np.array(xy), truth
        raise ValueError("Insufficient clearance")

    omega = 2 * np.pi * np.array([[50000], [100000]])
    for spread in (2, 8, 12):
        for trial in range(32):
            xy, truth = layout(spread)
            d = np.linalg.norm(taps[:, None] * (50 / 3) - xy, axis=2)
            dz = np.zeros((2, size), complex)
            for f, l in product(range(2), range(4)):
                ix = layers == l
                dz[f, ix] = np.interp(d[ix], radii, delta[f, l], right=0).sum(axis=1)
            heat = rng.uniform(0, 10, size)
            phase = rng.normal(size=(2, size))
            noise = rng.normal(size=(2, size)) * 0.0025
            z0 = 2.176 + 1j * omega * 150e-6
            for jitter in (0.001, 0.01, 0.05):
                observed = (z0 + dz + 2.176 * 0.00393 * heat) * np.exp(
                    1j * np.deg2rad(jitter * phase)
                )
                residual = (observed - z0).real + noise
                for name, contrast in [
                    ("single", residual[1].reshape(64, 9)[:, 4]),
                    ("paired", (residual[1] - residual[0]).reshape(64, 9)[:, 4]),
                    ("nine", (residual[1] - residual[0]).reshape(64, 9).max(axis=1)),
                ]:
                    detected = contrast > 0.10
                    yield dict(
                        rho=rho,
                        spread=spread,
                        trial=trial,
                        phaseRmsDeg=jitter,
                        method=name,
                        misses=int(sum(truth & ~detected)),
                        false=int(sum(~truth & detected)),
                        exact=bool(np.array_equal(truth, detected)),
                    )


if __name__ == "__main__":
    write(rows(), "sense_disc.csv")
    write((r for rho in (RHO, 3e-6) for r in cold(rho)), "sense_cold.csv")
