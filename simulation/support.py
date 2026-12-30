"""Linear support constraints for upright centered pieces, mN and mm."""

import numpy as np
from simulation.screen import AXES

MAGNET_Z = 1.5  # 1 mm half thickness plus assumed 0.5 mm pad
MU_K = 0.08
SUPPORT = 0.8  # fraction of base radius within circular pad contact


def demand(force, torque, weight, com):
    """Required center-of-pressure displacement times normal load.
    First row moves along +y, other rows stay still. Last axis indexes currents.
    """
    normal = weight - force[:, 2]
    moment = MAGNET_Z * force[:, :2] + np.stack([torque[:, 1], -torque[:, 0]], axis=1)
    sliding = moment[0] - com * (force[0, :2] - np.array([[0], [MU_K]]) * normal[0])
    return np.vstack([moment, sliding[None]]), np.r_[normal, normal[:1]]


def support(A, T, p, props):
    """Return LP rows plus an exact circular utilization check for each solution."""
    n = A.shape[-1]
    force = np.concatenate([A, p[:, :, None]], axis=2)
    torque = np.pad(T, ((0, 0), (0, 0), (0, 1)))
    weight = np.zeros((len(p), n + 1))
    weight[:, -1] = props[:, 2] * 9.81
    moment, normal = demand(force, torque, weight, props[0, 3])
    capacity = normal * (SUPPORT * np.r_[props[:, 1], props[0, 1]] / 2)[:, None]
    planes = (AXES @ moment - capacity[:, None, :] * np.cos(np.pi / 12)).reshape(
        -1, n + 1
    )

    def usage(i):
        coeff = np.r_[i, 1.0]
        return np.linalg.norm(moment @ coeff, axis=1) / (capacity @ coeff)

    return (planes[:, :n], -planes[:, n]), usage
