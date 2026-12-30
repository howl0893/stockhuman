"""Recheck serialized handoffs and estimate a lower bound on residual work."""

import csv
import numpy as np
from simulation.screen import RESULTS
from simulation.geometry import write


def audit(label):
    with (RESULTS / (label + "_traces.csv")).open() as f:
        traces = {}
        for t in csv.DictReader(f):
            traces.setdefault(t["case"], []).append(t)
    with (RESULTS / (label + ".csv")).open() as f:
        for row in csv.DictReader(f):
            if row["status"] in ("collision", "infeasible"):
                continue
            group = traces[row["case"]]
            i = np.array([np.fromstring(t["currents"], sep=" ") for t in group])
            x = np.array([float(t["fraction"]) for t in group])
            n = int(row["steps"]) * int(row["sub"])
            np.testing.assert_allclose(x, np.linspace(0, 1, n + 1))
            diag = row["fixture"] in ("gate", "narrow")
            nonzero = abs(i) > 1e-7
            active = (nonzero[1:] | nonzero[:-1]).sum(axis=1).max()
            if (
                active > (9 if diag else 5)
                or np.max(abs(i)) > 1.50001
                or np.max(abs(np.diff(i, axis=0))) > 18 / n + 1e-6
                or np.max(abs(i[-1])) > 1e-6
                or i[:, -2:].min() < -1e-6
                or max(float(t["power"]) for t in group) > 20.00001
            ):
                raise ValueError((label, row["case"]))
            # mN times mm gives microjoules. Mover load is at least
            # the smallest normalized load among the pieces times its weight.
            w = 9.81 * float(row["mass_g"])
            lower = np.array(
                [float(t["restart"]) + 0.04 * w * float(t["normal"]) for t in group]
            )
            length = (50 * np.sqrt(2) if diag else 50) + (
                0 if row["fixture"] == "opening" else 2
            )
            work = np.cumsum(0.5 * (lower[:-1] + lower[1:]) * np.diff(x) * length)
            yield dict(
                dataset=label,
                case=row["case"],
                peak_channels=active,
                min_work_uJ=work.min(),
                end_work_uJ=work[-1],
            )


if __name__ == "__main__":
    write(
        (
            row
            for name in ("profiles", "handoff_checks", "reserve")
            for row in audit(name)
        ),
        "audit.csv",
    )
