"""Sensing screens. mm, mm/s, mN/A, µV, mT. All interfaces are hypothetical."""

from itertools import product
from math import pi, ceil, log
import numpy as np
from .geometry import write
from .sensing import field
from .motion.launch import HEAVY
from .motion.engine import setup
from .motion.fields import Fields


def emf(g, v):
    # Reciprocity: 1 mN/A times 1 mm/s = 1 microvolt.
    return -np.einsum("ijk,ij->k", g[:, : v.shape[1]], v)


def velocity(G, y):
    # Ridge scale in mN/A. Reject geometrically unobservable fits.
    if len(y) < 3 or np.linalg.svd(G, compute_uv=False)[-1] < 2:
        return None
    return np.linalg.solve(G.T @ G + np.eye(2), -G.T @ y)


def passive():
    c = HEAVY
    start, _, _, _, _, sites = setup(c)
    f = Fields(3, sites, turn_pitch=c.turn_pitch)
    for distance, speed in product((0, 4, 8, 12, 16), (0, 1, 5, 25, 100, 150)):
        g = f.coils(np.array([start + [distance, 0]]))
        y = emf(g, np.array([[speed, 0]]))
        yield dict(
            offset=distance,
            speed=speed,
            peakUV=max(abs(y)),
            above75=int((abs(y) > 75).sum()),
            rErrorUV=0.01 * f.R * 0.5 * 1e6,
            mutualUV=1e-6 * 350 * 1e6,
            selfUV=c.inductance * 350 * 1e6,
        )


def reflected(frequency, k, L=150e-6, tau=1e-6):
    # Equivalent shorted secondary. No target properties inferred.
    w = 2 * pi * frequency
    return w * w * k * k * L * tau / (1 + 1j * w * tau)


def active():
    for f, k, tau in product(
        (10000, 100000, 500000), (0, 0.001, 0.01, 0.05), (1e-6, 10e-6)
    ):
        z = reflected(f, k, tau=tau)
        yield dict(
            hz=f,
            k=k,
            tauUS=tau * 1e6,
            deltaR_mOhm=z.real * 1e3,
            deltaL_nH=z.imag / (2 * pi * f) * 1e9,
            deltaUV=abs(z) * 0.01 * 1e6,
        )


def windows():
    c = HEAVY
    R = Fields(3, setup(c)[-1], turn_pitch=c.turn_pitch).R
    for initial in (0.5, 1, 1.5):
        settle = c.inductance / R * log(initial / 0.001)
        ramp = initial / c.slew
        yield dict(
            initialA=initial,
            shortDecayMs=1000 * settle,
            rampMs=1000 * ramp,
            rampReadRampFraction=(2 * ramp + 0.0001) / c.sample,
        )


def costs():
    # A dedicated point at each square/subdivision center in 10x10 cell envelope.
    for method, pitch in [
        ("Hall", 12.5),
        ("Hall", 50 / 3),
        ("Hall", 25),
        ("Hall", 50),
        ("Hybrid", 25),
        ("Hybrid", 50),
        ("Passive", 0),
        ("Active", 0),
    ]:
        sensors = (round(450 / pitch) + 1) ** 2 if pitch else 0
        taps = 670 if method != "Hall" else 0
        # Two poles per tap, external 8:1 banks with a shared 8-channel readout.
        mux = 2 * ceil(taps / 8)
        for factor in (0.5, 1.0, 2.0):
            yield dict(
                method=method,
                pitch=pitch,
                points=sensors,
                windingTaps=taps,
                mux8=mux,
                scale=factor,
                partsUSD=factor * (sensors * 0.6 + mux * 0.55 + (35 if taps else 0)),
                activeW=sensors * 0.0023 * 3.3 + (0.15 if taps else 0),
                scansPerSec=(sensors + taps) * 125,
                serialMs=(sensors + taps) * 24 / 1000,
            )


def occupancy():
    # Cold start, centered grid, no coil current, 32 magnets. Candidate set
    # includes the perimeter. No prior on occupied squares.
    rng = np.random.default_rng(471)
    pts = np.array(list(product(np.arange(-50, 401, 50), repeat=2)))
    for spread in (0, 2, 10, 20):
        for trial in range(16):
            chosen = rng.choice(len(pts), 32, False)
            truth = np.zeros(len(pts), bool)
            truth[chosen] = True
            magnets = pts[chosen] + rng.uniform(-spread, spread, (32, 2))
            raw = field(pts, magnets, 6.7) + rng.normal(0, 0.025, len(pts))
            detected = raw > 10
            yield dict(
                spread=spread,
                trial=trial,
                falsePositive=int(sum(detected & ~truth)),
                missed=int(sum(~detected & truth)),
            )


if __name__ == "__main__":
    for fn in (passive, active, costs, occupancy, windows):
        write(fn(), "sense_" + fn.__name__ + ".csv")
