"""Straight seam interference and required bending stiffness, not a proposed stack."""

from itertools import product
import numpy as np
import chess
from .connections import design, TRACE, PAD
from .motion.sequence import DEFAULT, World
from .geometry import write


def seams():
    for ring, pitch in product(("sides", "castle", True), (0.51, 0.54)):
        grid = World(chess.Board(), DEFAULT, ring, True, True).grid
        wire = np.vstack(design(3, turn_pitch=pitch))
        lo = np.minimum(wire.min(axis=0) - TRACE, wire[[0, -1]].min(axis=0) - PAD)
        hi = np.maximum(wire.max(axis=0) + TRACE, wire[[0, -1]].max(axis=0) + PAD)
        # Include pads at both ends of each mirrored half and the central via.
        cut = 175
        for axis in (0, 1):
            x = grid[:, axis]
            hit = (x + lo[axis] <= cut) & (cut <= x + hi[axis])
            yield dict(
                sites=len(grid),
                turnPitch=pitch,
                axis="xy"[axis],
                cutMM=cut,
                interrupted=int(hit.sum()),
                minWidthMM=hi[axis] - lo[axis],
                requiredExtraPitchMM=hi[axis] - lo[axis] - 50 / 3,
                dedicatedLeads=2 * len(grid),
                bankBusConductors=18,
            )


def stiffness(span, load, allowed):
    """Simply supported 50 mm strip, point load and uniform 3.29 kg board share."""
    length = span / 1000
    q = 3.29 * 9.81 * 0.05 / 0.5**2
    return (load * length**3 / 48 + 5 * q * length**4 / 384) / (allowed / 1000)


def spans():
    for span, force, allowed in product(
        (50, 100, 125, 250, 500), (0, 5), (0.1, 0.25, 0.5)
    ):
        yield dict(
            spanMM=span,
            pointN=force,
            sagMM=allowed,
            requiredEI_Nm2=stiffness(span, force, allowed),
        )


if __name__ == "__main__":
    write(seams(), "seams.csv")
    write(spans(), "stiffness.csv")
