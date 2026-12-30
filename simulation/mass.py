"""Vary only assembled queen mass. Two parked compact pawns remain 18 g."""

from itertools import product
from simulation.stability import fixture, snapshots, score
from simulation.pieces import pieces
from simulation.geometry import write


def sweep():
    for phase in product(range(2), repeat=2):
        end, rot, parked, matrix, R = fixture(3, "assisted", phase)
        for reverse in (False, True):
            _, _, data = snapshots(3, end, rot, parked, matrix, reverse, (0, 0), 48)
            for mass in (18, 20, 22, 24, 26, 28, 30):
                props = pieces("QPP", "light")
                props[0, 2] = mass
                yield dict(
                    origin_x=phase[0],
                    origin_y=phase[1],
                    reverse=reverse,
                    mass_g=mass,
                    **score(data, R, props)
                )


if __name__ == "__main__":
    write(sweep(), "mass.csv")
