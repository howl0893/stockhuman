"""Follow-up on the two 0.30 mm width candidates at the larger gap."""

from itertools import product
from simulation.geometry import evaluate, write


def followup():
    for div, r in [(2, 24), (3, 16)]:
        case = (div, r, 0.3, 69.6, 4, 0.2)
        for route in ("straight", "assist"):
            for d, h in [(8, 2), (10, 2), (12, 2), (12, 3)]:
                yield from evaluate(
                    case,
                    d,
                    h,
                    2.7,
                    route,
                    list(product((15, 18, 25, 35), (1.35, 1.48))),
                )
            for origin in product(range(2 if div == 3 else 1), repeat=2):
                yield from evaluate(
                    case,
                    10,
                    2,
                    2.7,
                    route,
                    [(18, 1.48)],
                    resolution=144,
                    samples=48,
                    phase=origin,
                )


if __name__ == "__main__":
    write(followup(), "shortlist.csv")
