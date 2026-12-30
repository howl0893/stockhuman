"""Sensitivity of the 24 mm candidate to an imposed normal-load floor."""

import csv
import numpy as np
from simulation import screen as s


def evaluate():
    for gap in (2.2, 2.7):
        matrix, resistance = s.influence(24, 10, 2, gap)
        for floor in (0.25, 0.5, 0.75):
            for y in range(0, 100, 5):
                pos = np.array([(0, y), *s.PARKED])
                A = matrix(pos)
                p = s.interactions(pos, 10, 2)
                weight = 18 * 9.81
                currents = s.optimize(A, p, weight, 1.5, 7, resistance, contact=floor)
                if currents is None:
                    raise ValueError((gap, floor, y))
                f = (A @ currents + p)[0]
                yield [gap, floor, y, round(f[1] - s.MU_MOVE * (weight - f[2]), 5)]


if __name__ == "__main__":
    with (s.RESULTS / "contact.csv").open("w", newline="") as stream:
        out = csv.writer(stream)
        out.writerow(["gap_mm", "contact_floor", "y_mm", "restart_mN"])
        out.writerows(evaluate())
