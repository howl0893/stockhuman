"""Planning arithmetic, independent of any fabrication process or component approval."""

from itertools import product
import numpy as np
from .connections import circuit
from .screen import influence
from .geometry import write


def coupon():
    # Nominal geometry, no pair forces. +z reduces the support load.
    points = [(x, 0.0) for x in range(-20, 21, 2)]
    for pitch, gap, spacing in product(
        (0.51, 0.54), (2.7, 3.2, 4.05, 4.55), (0.2, 0.4, 1.6)
    ):
        fn, r = influence(
            0,
            10,
            2,
            gap,
            coils=[(0, 0)],
            circuit=circuit(3, turn_pitch=pitch, pair_spacing=spacing),
            torque=True,
        )
        for (x, _), field in zip(points, fn(points)):
            fx, fy, fz, tx, ty, _ = field[:, 0]
            yield dict(
                turnPitch=pitch,
                gap=gap,
                offset=x,
                ohm=r,
                fxMNperA=fx,
                fyMNperA=fy,
                fzMNperA=fz,
                tyMNmmPerA=ty,
                copperAtLimitW=r * 1.5**2,
                lateralAtLimitMN=1.5 * np.hypot(fx, fy),
                spacing=spacing,
                pullMarginMN=1.5 * (np.hypot(fx, fy) + 0.16 * fz) - 0.16 * 28 * 9.81,
                optimisticMarginMN=1.5 * (np.hypot(fx, fy) + 0.16 * abs(fz))
                - 0.16 * 28 * 9.81,
            )


def network():
    for sites, driver in product((616, 670, 784), ("dedicated", "banked")):
        shared = driver == "banked"
        bridges = 9 if shared else sites
        selectors = 4 * sites if shared else 0
        for bridge, selector in product((0.2, 0.7), (0.025, 0.075) if shared else (0,)):
            # Simultaneous copper budget, equal path resistances. Loss excludes wiring.
            path = bridge + (4 * selector if shared else 0)
            yield dict(
                sites=sites,
                driver=driver,
                bridges=bridges,
                selectorFets=selectors,
                coilEnds=sites * 2,
                sharedRails=18 if shared else 0,
                bridgeOhm=bridge,
                selectorOhm=selector,
                seriesOhm=path,
                additionalLossW=17 / 2.176 * path,
                hotDropV=1.5 * (2.176 * (1 + 0.00393 * 50) + path),
                maxActive=9,
                oldDriverAllowanceW=0.09 * 17 + 0.32,
            )


# Per finished unit, USD before yield and lot overhead. Cost anchors in systems.md.
# Annual demand is not a committed order. Use explicit volume bands.
# qty: Hall, bridge, selector FET, per-site support, boards, compute & power, furniture,
#      integration labor, batch setup, first-pass yield
BANDS = {
    1: (0.72, 1.17, 0.15, 0.65, 1200, 220, 340, 650, 250, 0.80),
    5: (0.62, 1.12, 0.10, 0.50, 800, 185, 280, 440, 350, 0.85),
    10: (0.58, 1.06, 0.085, 0.42, 620, 165, 240, 340, 450, 0.88),
    100: (0.56, 1.0, 0.065, 0.32, 360, 125, 170, 160, 1500, 0.93),
    1000: (0.48, 0.90, 0.05, 0.26, 240, 100, 130, 95, 5000, 0.96),
}


def budget(qty, sites, shared, scenario, probes=784):
    hall, bridge, fet, support, pcb, power, wood, labor, setup, y = BANDS[qty]
    parts, custom, yield_delta = {
        "low": (0.8, 0.6, 0.03),
        "base": (1, 1, 0),
        "high": (1.3, 2, -0.1),
    }[scenario]
    bridges = 9 if shared else sites
    fets = sites * 4 if shared else 0
    # Allow six joints per Hall, two per bypass, 16 per bridge, three per FET,
    # plus an explicit support-joint allowance. No claim of routability.
    joints = 8 * probes + 16 * bridges + 3 * fets + sites * (14 if shared else 8)
    items = dict(
        sensors=parts * hall * probes,
        drivers=parts * (bridge * bridges + fet * fets),
        controlAndSupport=parts * support * sites * (1.5 if shared else 1),
        boards=custom * pcb,
        computePowerPack=parts * power,
        woodPiecesMagnets=custom * wood,
        smt=custom * joints * 0.0016,
        assemblyTest=custom * labor,
    )
    usable = y + yield_delta
    total = sum(items.values()) / usable + custom * setup / qty
    return dict(
        quantity=qty,
        sites=sites,
        probes=probes,
        driver="banked" if shared else "dedicated",
        scenario=scenario,
        **items,
        joints=joints,
        usable=usable,
        setupPerUnit=custom * setup / qty,
        unitUSD=total,
        lotUSD=total * qty
    )


def costs():
    for qty, sites, shared, case in product(
        BANDS, (670, 784), (False, True), ("low", "base", "high")
    ):
        yield budget(qty, sites, shared, case)


def prototype():
    # Incremental cash, no labor or major instruments. No sourcing commitment.
    for scope, lines in [
        (
            "material",
            {
                "magnets and carriers": (5, 12, 25),
                "surface and glide samples": (0, 15, 35),
            },
        ),
        (
            "one coil",
            {
                "coupon batch": (20, 55, 125),
                "one drive and interface": (15, 35, 70),
                "fixture and shims": (10, 25, 60),
                "protection and wiring": (15, 30, 75),
                "shipping": (10, 25, 50),
            },
        ),
        (
            "instrument gap",
            {
                "force and position metrology": (80, 250, 700),
                "supply and capture": (120, 350, 900),
            },
        ),
        (
            "handoff patch",
            {
                "overlap winding lot": (100, 300, 700),
                "additional drive and current capture": (80, 210, 450),
                "fixture and protection": (50, 140, 350),
            },
        ),
    ]:
        for item, (low, base, high) in lines.items():
            yield dict(scope=scope, item=item, low=low, base=base, high=high)


if __name__ == "__main__":
    for name, fn in (
        ("coupon", coupon),
        ("network", network),
        ("cost", costs),
        ("prototype", prototype),
    ):
        write(fn(), "system_" + name + ".csv")
