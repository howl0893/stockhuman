"""Separate the effect of wire resolution from extra samples near the goal."""

import numpy as np
from simulation.geometry import evaluate, write


def refine():
    for div, r, resolution in ((2, 24, 72), (2, 24, 144), (3, 16, 144)):
        trace = []
        list(
            evaluate(
                (div, r, 0.3, 69.6, 4, 0.2),
                10,
                2,
                2.7,
                "assist",
                [(18, 1.48)],
                resolution=resolution,
                samples=96,
                trace=trace,
            )
        )
        for j, margin in enumerate(trace):
            yield dict(
                pitch_mm=50 / div,
                resolution=resolution,
                fraction=j / 96,
                remaining_mm=50 * np.sqrt(2) * (1 - j / 96),
                restart_mN=margin,
            )


if __name__ == "__main__":
    write(refine(), "refinement.csv")
