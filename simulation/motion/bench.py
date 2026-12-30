"""Paired sensing experiments. Keep the numerical backend independent of rendering."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from itertools import product
import json
import numpy as np
from .observer import Bench, Design, compact
from .launch import HEAVY, run, Link, Spec
from .engine import setup
from .fields import Fields
from .experiments import RUNS
from simulation.geometry import write
from simulation.connections import circuit
from simulation.screen import influence

DENSE = Design()
SPARSE = Design(pitch=25)
HYBRID = Design("Hybrid", 25)
COIL = Design("Coils", 0)
TOOLS = {
    "Hall 12.5": DENSE,
    "Hall 25": SPARSE,
    "Hybrid 25": HYBRID,
    "Hall 50": Design(pitch=50),
    "Hybrid 50": Design("Hybrid", 50),
    "Passive": COIL,
    "Hall 16.67": Design(pitch=50 / 3),
    "Hybrid 16.67": Design("Hybrid", 50 / 3),
    "Hall 25 shifted": replace(SPARSE, phase=0.25),
    "Hybrid 25 shifted": replace(HYBRID, phase=0.25),
}
EXTRA = {
    "All probes 25": replace(SPARSE, mask_parked=False),
    "Height +0.25": replace(DENSE, height_error=0.25),
    "Clipped": replace(DENSE, limit=25, disabled=True),
    "Interruption": replace(DENSE, outage=0.08),
    "No subtraction": replace(DENSE, residual=1),
    "Drift": replace(DENSE, drift=0.15),
    "Gain +3%": replace(DENSE, strength=1.03),
    "Noisy ADC": replace(DENSE, noise=0.09, lsb=0.1),
    "Slow scan": DENSE,
    "Switch pickup": replace(HYBRID, slew_residual=1),
}
ALL = TOOLS | EXTRA


def config(name, seed, rev):
    c = replace(HEAVY, launch=True, seed=seed, reverse=rev)
    if name == "Slow scan":
        c = replace(c, sample=0.016, latency=0.016)
    return c


def closed(name, seed=42, rev=False, save=True):
    c = config(name, seed, rev)
    holder = []

    def factory(*args):
        b = Bench(*args)
        b.record = save
        holder.append(b)
        return b

    r = run(c, False, probe=ALL[name], instrument=factory, link=Link(Spec(soc=0.2)))
    return holder[0], r


def trial(job):
    name, seed, rev = job
    b, r = closed(name, seed, rev, False)
    return dict(
        name=name,
        seed=seed,
        reverse=rev,
        **r["tracking"],
        **r["metrics"],
        events="|".join(r["events"]),
    )


def presence(packets):
    """Single-target contrast detector. A weak field alone cannot prove lift."""
    present = None
    events = {}
    for packet in packets:
        if "mask" not in packet:
            continue
        signals = [y for y, m in zip(packet["fields"][6], packet["mask"]) if m == 1]
        if not signals:
            continue
        peak = max(signals)
        if peak > 10 and present is not True:
            if present is False:
                events.setdefault("Field returned", packet["t"])
            present = True
        elif peak < 5 and present:
            events.setdefault("Weak field", packet["t"])
            present = False
    return events


def package(name, b, controlled=None):
    data = dict(
        name=name,
        settings=asdict(b.s),
        sample=b.c.sample,
        latency=b.c.latency,
        points=compact(b.points),
        sites=compact(b.array.sites),
        layers=b.array.layers.tolist(),
        parked=compact(b.parked),
        frames=b.frames,
        packets=b.packets,
        summary=b.summary(),
    )
    for field, key in [("velocityError", "velocityRms"), ("error", "predictionRms")]:
        values = [f[field] for f in b.frames if f["enabled"]]
        data["summary"][key] = (
            float(np.sqrt(np.mean(np.square(values)))) if values else None
        )
    if controlled:
        data.update(events=controlled["events"], result=controlled["metrics"]["status"])
    elif b.c.miss == 0:
        data["events"] = presence(b.packets)
    return data


def replay(base, name):
    c = config(name, base.c.seed, base.c.reverse)
    start, end = setup(c)[:2]
    b = Bench(c, ALL[name], base.array, start, end, base.parked)
    for t, pos, I, v, slope, z, vertical in base.states:
        b.lift = z
        b.vertical = vertical
        b.read(t, pos, I, v, slope)
    return b


def hand(kind):
    c = replace(HEAVY, miss=0, jitter=0, offset=0)
    start, end, _, _, _, sites = setup(c)
    parked = np.empty((0, 2))
    if kind == "Opening":
        grid = np.array(list(product(np.arange(8) * 50, [0, 50, 300, 350])))
        start = np.array([200.0, 50.0])
        end = start + [0, 50]
        parked = grid[(grid != start).any(axis=1)]
        sites = sites + [0, -100]
    array = Fields(3, sites, turn_pitch=c.turn_pitch)
    b = Bench(c, DENSE, array, start, end, parked)
    zero = np.zeros(len(sites))
    # Prescribed motion, no actuator commands. Vertical force is evaluated
    # from the unsymmetrized winding at 1 mm intervals of lift.
    if kind == "Lift":
        wire = circuit(3, turn_pitch=c.turn_pitch)

        def depth(a, b, r):
            i, j = np.rint(np.array([a, b]) * 3 / 50).astype(int)
            return 0.45 * (2 * (i % 2) + j % 2)

        table = np.array(
            [
                influence(
                    0, 10, 2, c.gap + h, coils=sites, layer_depth=depth, circuit=wire
                )[0]([start])[0, 2]
                for h in range(21)
            ]
        )
    for k in range(251):
        t = k * 0.004
        u = np.clip((t - 0.1) / 0.8, 0, 1)
        xy = start.copy()
        vel = np.zeros(2)
        if kind in ("Slide", "Opening"):
            xy = start + (end - start) * (0.5 - 0.5 * np.cos(np.pi * u))
            vel = (end - start) * np.pi / 0.8 * 0.5 * np.sin(np.pi * u)
        if kind == "Lift":
            b.lift = round(float(10 - 10 * np.cos(2 * np.pi * u)), 5)
            zspeed = 20 * np.pi / 0.8 * np.sin(2 * np.pi * u)
            i = min(int(b.lift), 19)
            b.vertical = -zspeed * (table[i] + (b.lift - i) * (table[i + 1] - table[i]))
        b.read(t, np.vstack([xy, parked]), zero, np.vstack([vel, parked * 0]))
    return b


def regimes(base, items):
    """Classify from the reference plant only after observer playback."""
    labels = []
    previous = 0
    for t, pos, I, v, *_ in base.states:
        speed = np.linalg.norm(v[0])
        power = (base.array.coils(pos)[0, :2] @ I) @ v[0]
        if speed < 1:
            label = "near rest"
        elif max(abs(I)) < 1e-6:
            label = "coasting"
        elif power < 0:
            label = "active braking"
        elif speed > previous:
            label = "accelerating"
        else:
            label = "driven slowing"
        previous = speed
        labels.append(label)
    for item in items:
        for label in (
            "near rest",
            "accelerating",
            "driven slowing",
            "coasting",
            "active braking",
        ):
            frames = [
                f for k, f in zip(labels, item["frames"], strict=True) if k == label
            ]
            usable = [f for f in frames if f["enabled"]]

            def rms(key):
                return (
                    np.sqrt(np.mean([f[key] ** 2 for f in usable])) if usable else None
                )

            yield dict(
                observer=item["name"],
                motion=label,
                frames=len(frames),
                enabled=len(usable),
                velocityRmsMMs=rms("velocityError"),
                predictionRmsMM=rms("error"),
            )


def export():
    cases = []

    def add(label, group, items):
        path = RUNS / f"sense{len(cases)}.json"
        path.write_text(json.dumps(items, allow_nan=False, separators=(",", ":")))
        cases.append(dict(label=label, group=group, file=path.name))

    base, r = closed("Hall 12.5")
    for label, names in [
        ("Queen · architecture", list(TOOLS) + ["All probes 25"]),
        (
            "Queen · interference",
            ["Hall 12.5", "Clipped", "No subtraction", "Switch pickup", "Interruption"],
        ),
        (
            "Queen · calibration",
            [
                "Hall 12.5",
                "Height +0.25",
                "Gain +3%",
                "Drift",
                "Noisy ADC",
                "Slow scan",
            ],
        ),
    ]:
        items = [
            package(n, base) if n == "Hall 12.5" else package(n, replay(base, n))
            for n in names
        ]
        if label == "Queen · architecture":
            write(regimes(base, items), "sense_regimes.csv")
        add(label, "matched", items)
    for n in ("Hall 12.5", "Hybrid 25", "Passive", "Interruption"):
        b, out = (base, r) if n == "Hall 12.5" else closed(n)
        add("Queen · " + n, "closed", [package(n, b, out)])
    for kind in ("Stationary", "Slide", "Lift", "Opening"):
        b = hand(kind)
        same = []
        for name in ("Hall 12.5", "Passive", "Hybrid 25"):
            s = Bench(
                b.c, ALL[name], b.array, b.states[0][1][0], b.states[-1][1][0], b.parked
            )
            for t, pos, I, v, slope, z, vertical in b.states:
                s.lift = z
                s.vertical = vertical
                s.read(t, pos, I, v, slope)
            same.append(package(name, s))
        add(kind, "manual", same)
    (RUNS / "sensing.json").write_text(json.dumps(cases, indent=2))


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        write(pool.map(trial, product(ALL, (42, 43), (False, True))), "sense_loop.csv")
    export()
