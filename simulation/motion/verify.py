"""Audit replay records independently of the simulation status flag."""

import json
import numpy as np
from .experiments import RUNS
from simulation.screen import RESULTS
from simulation.geometry import write


def audit():
    for row in json.loads((RUNS / "index.json").read_text()):
        data = json.loads((RUNS / row["file"]).read_text())
        f = data["frames"]
        config = data["config"]
        a = np.array([s["amps"] for s in f])
        active = (abs(a) > 1e-4).sum(axis=1)
        if config.get("strict") and active.max() > config["channels"]:
            raise ValueError(row["file"])
        mass = np.array(data["props"])[:, 2]
        cap = data["resistance"] * (0.0003 * 69.6e-6) ** 2 / 1.68e-8 * 8920 * 385
        energy = cap * (np.array(f[-1]["temp"]) - 20).sum()
        velocity = np.array([s["v"] for s in f])
        ke = 0.5 * np.sum(mass[None, :, None] * velocity**2, axis=(1, 2)) * 1e-9
        yield dict(
            file=row["file"],
            peak_observed_coils=int(active.max()),
            max_current_A=abs(a).max(),
            peak_KE_J=ke.max(),
            end_KE_J=ke[-1],
            thermal_residual_J=energy - f[-1]["energy"],
        )


if __name__ == "__main__":
    write(audit(), "replay_checks.csv")
