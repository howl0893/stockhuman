"""Estimate mover XY from normal field probes below the array. mm, mT, seconds."""

from functools import lru_cache
from itertools import product
import json
import numpy as np
import magpylib as mag
from scipy.optimize import least_squares
from .pairs import BR
from .connections import circuit
from .geometry import write
from .motion.experiments import RUNS

DEPTH = 3.0
DT = 0.008


@lru_cache(None)
def curve(height):
    r = np.linspace(0, 600, 30001)
    magnet = mag.magnet.Cylinder(polarization=(0, 0, BR), dimension=(0.010, 0.002))
    z = magnet.getB(np.column_stack([r, 0 * r, 0 * r - height]) * 0.001)[:, 2] * 1000
    return r, z


def field(probes, positions, height):
    d = np.linalg.norm(probes[:, None] - np.asarray(positions), axis=2)
    return np.interp(d, *curve(height)).sum(axis=1)


def transfer(probes, sites, layers, resolution=96, turn_pitch=0.475):
    """Midpoint Biot–Savart Bz in mT/A, with the local return included."""
    mid, dl, _ = circuit(3, resolution=resolution, turn_pitch=turn_pitch)

    @lru_cache(None)
    def response(dx, dy, l):
        arm = np.array([dx, dy, 0.45 * l - DEPTH]) * 0.001 - mid
        return 1e-4 * np.sum(
            (dl[:, 0] * arm[:, 1] - dl[:, 1] * arm[:, 0])
            / np.linalg.norm(arm, axis=1) ** 3
        )

    return np.array(
        [
            [response(*np.round(p - s, 6), l) for s, l in zip(sites, layers)]
            for p in probes
        ]
    )


def estimate(probes, values, previous, h):
    # Local tracker. No access to mover truth or future observations.
    return least_squares(
        lambda x: field(probes, [x], h) - values,
        previous,
        bounds=(previous - 4, previous + 4),
        diff_step=1e-6,
        max_nfev=15,
    ).x


def study(run, pitch, phase=0, trace=None):
    probes = np.array(
        list(product(np.arange(100 + phase * pitch, 300.001, pitch), repeat=2))
    )
    h = DEPTH + run["config"]["gap"] + 1
    frames = run["frames"]
    times = np.array([f["t"] for f in frames])
    ticks = np.arange(0, times[-1] + 1e-9, DT)
    idx = np.searchsorted(times, ticks - 1e-8)
    assert np.allclose(times[idx], ticks)
    poses = np.array([frames[i]["x"] for i in idx])
    amps = np.array([frames[i]["amps"] for i in idx])
    interference = amps @ transfer(probes, np.array(run["sites"]), run["layers"]).T
    clean = np.array([field(probes, p, h) for p in poses])
    parked = field(probes, poses[0, 1:], h)
    noise = np.random.default_rng(817).normal(0, 0.025, clean.shape)
    for label, cancel, limit, bias in [
        ("uncorrected", 0, 100, 0),
        ("ideal gain", 1, 100, 0),
        ("5% residual", 0.95, 100, 0),
        ("clipped", 0.95, 25, 0),
        ("height bias", 0.95, 100, 0.25),
    ]:
        raw = clean + interference + noise
        values = np.clip(raw, -limit, limit) - cancel * interference - parked
        prev = poses[0, 0].copy()
        est = []
        for v in values:
            prev = estimate(probes, v, prev, h + bias)
            est.append(prev)
        err = np.linalg.norm(np.array(est) - poses[:, 0], axis=1)
        delayed = np.linalg.norm(np.array(est[:-1]) - poses[1:, 0], axis=1)
        if trace is not None and pitch == 12.5 and not phase and label == "5% residual":
            trace.update(
                pitch=pitch,
                residual=0.05,
                period=DT,
                samples=[
                    dict(t=t, xy=p.tolist(), error=e)
                    for t, p, e in zip(ticks, est, err)
                ],
            )
        yield dict(
            pitch=pitch,
            phase=phase,
            case=label,
            probes=len(probes),
            samples=len(err),
            peakCoilMT=abs(interference).max(),
            clippedReadings=int((abs(raw) > limit).sum()),
            medianMM=np.median(err),
            p95MM=np.percentile(err, 95),
            maxMM=max(err),
            delayedP95MM=np.percentile(delayed, 95),
            worstS=ticks[err.argmax()],
        )


if __name__ == "__main__":
    run = json.loads((RUNS / "power1.json").read_text())
    trace = {}
    write(
        (
            r
            for pitch in (12.5, 50 / 3, 25.0)
            for phase in (0, 0.5)
            for r in study(run, pitch, phase, trace)
        ),
        "sensing.csv",
    )
    (RUNS / "localization.json").write_text(json.dumps(trace, allow_nan=False))
