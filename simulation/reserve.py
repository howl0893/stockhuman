"""Stress the narrow diagonal at all origins with additional friction reserve."""

from itertools import product
from simulation.handoff import run, save


def study():
    for phase, reverse, mass in product(
        product(range(2), repeat=2), (False, True), (18, 22)
    ):
        yield run(3, "narrow", reverse, mass, phase=phase, bridge=True, safety=1.7)


if __name__ == "__main__":
    save(study(), "reserve")
