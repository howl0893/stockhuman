"""SEN-5 readout scheduling stress. Rates and currents are assumptions."""

from itertools import product
from math import ceil
from .duty import simulate, Spec
from simulation.geometry import write


def schedule(pitch, policy):
    total = (round(450 / pitch) + 1) ** 2
    window = (round(150 / pitch) + 1) ** 2
    # 24 payload bits plus 16 assumed overhead. 80% line utilization.
    # Five 1 ms slots for the foreground, one global sweep per 100 ms.
    capacity = 20
    if policy == "global":
        window = total
        active = idle = total
        background = 0
    elif policy == "window":
        active, idle = window, total * 0.01
        background = total - window
    else:
        raise ValueError(policy)
    power = lambda points: 3.3 * (0.0023 * points + 1e-6 * (total - points))
    # Reserve separate links for background. All links can scan when idle.
    foreground = ceil(ceil(window / 5) / capacity)
    other = ceil(background / (100 * capacity))
    return dict(
        points=total,
        local=window,
        links=foreground + other,
        idleW=power(idle),
        activeW=power(active + background * 0.01),
    )


def cases():
    for pitch, policy in product((12.5, 50 / 3, 25.0), ("global", "window")):
        cfg = schedule(pitch, policy)
        for wh, kind in product((20, 40, 60), ("human", "demo")):
            s = Spec(wh=wh, idle_sensor=cfg["idleW"], active_sensor=cfg["activeW"])
            r = simulate(s, kind, 80, reset=True, cycles=2)
            yield dict(
                pitch=pitch,
                policy=policy,
                **cfg,
                wh=wh,
                workload=kind,
                completed=r["completed"],
                hours=r["hours"],
                fault=r["fault"],
                peakW=r["peakW"],
                sensingWh=r["sensingWh"],
                totalWh=r["netWh"],
                averageW=r["meanW"],
                fourHourWh=4 * r["meanW"] if r["completed"] == 2 else None,
                eightHourWh=8 * r["meanW"] if r["completed"] == 2 else None
            )


if __name__ == "__main__":
    write(cases(), "sense_readout.csv")
