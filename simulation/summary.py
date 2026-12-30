"""Summarize individual snapshots without treating the stop as a restart."""

import csv
from itertools import groupby
from simulation.screen import RESULTS

with (RESULTS / "screen.csv").open() as f:
    rows = list(csv.DictReader(f))
keys = ["radius_mm", "diameter_mm", "thickness_mm", "mass_g", "gap_mm", "mode"]
with (RESULTS / "summary.csv").open("w", newline="") as f:
    out = csv.writer(f)
    out.writerow(
        keys
        + ["launch_mN", "min_restart_mN", "worst_y_mm", "peak_W", "infeasible_count"]
    )
    for case, group in groupby(
        sorted(rows, key=lambda r: tuple(r[k] for k in keys)),
        key=lambda r: tuple(r[k] for k in keys),
    ):
        data = [r for r in group if float(r["y_mm"]) < 100]
        valid = [r for r in data if r["feasible"] == "True"]
        worst = min(valid, key=lambda r: float(r["restart_mN"]), default={})
        out.writerow(
            [
                *case,
                data[0]["restart_mN"],
                worst.get("restart_mN"),
                worst.get("y_mm"),
                max((float(r["power_W"]) for r in valid), default=None),
                len(data) - len(valid),
            ]
        )
