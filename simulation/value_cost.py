"""Illustrative USD per unit. Replace price assumptions with comparable RFQs."""

from math import ceil
from simulation.cost_audit import baseline
from simulation.geometry import write

# sites, sensors, selector type, process
OPTIONS = {
    "PCB25": (361, 784, "bank", "pcb"),
    "wire": (784, 784, "bank", "wire"),
    "shift": (729, 784, "bank", "wire"),
    "spokes": (592, 784, "bank", "wire"),
    "assisted": (484, 484, "bank", "wire"),
    "matrix": (361, 100, "diode", "wire25"),
}
# price assumptions by board quantity, including provisioning for small lots
# hall, mux, fet, gate/site, bridge, carrier PCB, wire fixtures/unit,
# compact 4L winding, computer, power incl pack, wood, set, harness, lot setup, yield
PRICES = {
    1: (0.37, 0.65, 0.08, 0.22, 2, 160, 65, 620, 40, 105, 95, 75, 60, 120, 0.90),
    5: (0.34, 0.61, 0.065, 0.18, 1.7, 120, 50, 450, 36, 90, 82, 67, 50, 240, 0.91),
    10: (0.30, 0.58, 0.055, 0.15, 1.5, 100, 42, 370, 33, 82, 74, 60, 45, 330, 0.92),
    100: (0.28, 0.45, 0.04, 0.10, 1.25, 65, 30, 220, 25, 65, 55, 46, 33, 1100, 0.95),
    1000: (0.25, 0.34, 0.03, 0.07, 1, 43, 20, 140, 18, 48, 42, 34, 24, 4000, 0.97),
}


def estimate(key, q):
    sites, sensors, driver, process = OPTIONS[key]
    (
        hall,
        mux,
        fet,
        gate,
        bridge,
        carrier,
        former,
        pcb,
        cpu,
        power,
        wood,
        pieces,
        harness,
        setup,
        y,
    ) = PRICES[q]
    matrix = driver == "diode"
    bridges = 0 if matrix else 9
    fets = 38 if matrix else 2 * sites
    diodes = sites if matrix else 0
    muxes = ceil(sensors / 16)
    # One bank terminal common. Include floating gate logic allowance per site.
    switching = (
        bridges * bridge
        + fets * fet
        + (38 * gate + sites * 0.055 if matrix else sites * gate)
        + 18
    )
    sense = sensors * (hall + 0.02) + muxes * mux + 16
    wire = process != "pcb"
    metres = sites * (3.55 if process == "wire25" else 2.77) * 1.12 if wire else 0
    copper = ceil(metres * q / 3722) * 82.75 / q
    winding = copper + former if wire else pcb
    bom = carrier + winding + switching + sense + cpu + power + wood + pieces + harness
    joints = (
        5 * sensors
        + 26 * muxes
        + 3 * fets
        + 2 * diodes
        + 16 * bridges
        + (38 if matrix else sites) * 10
        + 300
    )
    smt = 0.0016 * joints
    # Integration includes test. Assume progressive automation, separately cost tooling.
    minutes = {1: 4, 5: 3, 10: 2, 100: 0.65, 1000: 0.3}[q]
    hours = {1: 12, 5: 9, 10: 7, 100: 4, 1000: 2.5}[q] + (
        sites * minutes / 60 if wire else 0
    )
    labor = hours * 35
    first = bom + smt + setup / q
    manufacture = (bom + smt + labor) / y + setup / q
    return dict(
        option=key,
        qty=q,
        sites=sites,
        probes=sensors,
        selectors=fets,
        bridges=bridges,
        diodes=diodes,
        muxes=muxes,
        metres=metres,
        copper=copper,
        winding=winding,
        carrier=carrier,
        drive=switching,
        sensing=sense,
        compute=cpu,
        power=power,
        wood=wood,
        pieces=pieces,
        harness=harness,
        bom=bom,
        joints=joints,
        placement=smt,
        hours=hours,
        labor=labor,
        usable=y,
        setup=setup / q,
        firstAttempt=first,
        manufacture=manufacture,
        boardStress=first + 0.5 * (carrier + winding + switching + sense),
        yieldStress=(bom + smt + labor) / (y - 0.1) + setup / q,
    )


def compare():
    for q, driver, a in baseline():
        if driver != "banked":
            continue
        for key in OPTIONS:
            r = estimate(key, q)
            ref = a["unitUSD"]
            cash = (
                (ref - a["setupPerUnit"]) * a["usable"]
                - a["assemblyTest"]
                + a["setupPerUnit"]
            )
            yield dict(
                **r,
                cashSavingPct=100 * (1 - r["firstAttempt"] / cash),
                manufacturingSavingPct=100 * (1 - r["manufacture"] / ref),
                bomSavingPct=100
                * (1 - r["bom"] / (cash - a["smt"] - a["setupPerUnit"]))
            )


def path():
    total = 0
    for milestone, increment, reusable in [
        ("M4 materials", 27, 12),
        ("M5.1 wire", 31 + 20 + 10 + 20 + 15, 50),
        ("M5.2 handoff", 3 * 25 + 45 + 40 + 25, 120),
        ("M6 module", 125 + 95 + 80 + 65 + 65, 160),
        ("M7 wire", estimate("wire", 1)["firstAttempt"], 0),
    ]:
        total += increment
        yield dict(
            milestone=milestone,
            increment=increment,
            reusableSubset=reusable,
            cumulative=total,
            freightExtra=60 if milestone.startswith("M7") else 0,
            landedScenario=(total + (60 if milestone.startswith("M7") else 0))
            * 1.08
            * 1.15,
        )


if __name__ == "__main__":
    write(compare(), "value_cost.csv")
    write(path(), "value_path.csv")
