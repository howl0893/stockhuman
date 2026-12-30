"""Optimistic directed restart bounds, no torque, neighbors or bank constraints."""

import numpy as np
from simulation.value_motion import Wire
from simulation.motion.fields import Fields
from simulation.geometry import write


def ghost(n):
    """Floating unused lines, square resistive crossbar."""
    return (n - 1) / (2 * n - 1), n * n / (2 * n - 1)


def bounds():
    for div in (3, 2):
        sites = np.indices((11, 11)).reshape(2, -1).T - 5
        for kind in (Wire, Fields):
            field = kind(div, sites * 50 / div, 3.2, 0.5, div == 2, 0.51)
            for phase in (0, 0.5):
                for offset in (0, 0.5):
                    x = np.array([[phase, phase], [phase + offset, phase]]) * 50 / div
                    force = field.coils(x)[1]
                    for mass, mu in ((28, 0.16), (25, 0.12)):
                        gain = force[0] + mu * force[2]
                        for signed in (True, False):
                            ordered = np.sort(
                                abs(gain) if signed else np.maximum(0, gain)
                            )[::-1]
                            # Both are upper bounds. Taking their minimum remains optimistic.
                            cap = np.minimum(
                                1.5 * np.cumsum(ordered),
                                np.sqrt(17 / field.R * np.cumsum(ordered**2)),
                            )
                            need = mu * mass * 9.81
                            ok = np.flatnonzero(cap >= need)
                            yield dict(
                                div=div,
                                kind=kind.__name__,
                                phase=phase,
                                offset=offset,
                                mass=mass,
                                mu=mu,
                                signed=signed,
                                need=need,
                                one=cap[0],
                                four=cap[3],
                                nine=cap[8],
                                minSites=int(ok[0]) + 1 if ok.size else "excluded",
                                wattsAtNineLower=field.R
                                * need**2
                                / (ordered[:9] @ ordered[:9]),
                            )


if __name__ == "__main__":
    write(bounds(), "value_limits.csv")
