"""Reduced workload proxy using saved physical legs. Does not establish game legality."""

from dataclasses import asdict
from functools import lru_cache
import json
from random import Random

from simulation.geometry import write
from simulation.motion.experiments import RUNS
from .system import Spec, Pack, demand, COMPUTE, NODES


@lru_cache(None)
def library():
    def read(n):
        return json.loads((RUNS / (n + ".json")).read_text())

    def leg(s):
        t = s["frames"][-1]["t"]
        return t, s["metrics"]["energy"], s["metrics"]["peakPower"]

    data = {
        n: [(m["san"], [leg(s) for s in m["steps"]]) for m in read(n)["moves"]]
        for n in ("line0", "line2", "line6", "policy3", "stall1")
    }
    data["queen"] = [("diagonal", [leg(read("power0"))])]
    return data


def events(s, kind="human", plies=80, seed=12, reset=False):
    rng = Random(seed)
    lib = library()
    if kind in ("sleep", "storage", "idle", "search"):
        yield kind, kind, 3600.0, 0.0, 0.0
        return

    def steps(name, legs, mode="motion"):
        for dt, j, peak in legs:
            yield name, mode, dt, j / dt, peak

    if kind in (
        "line0",
        "line2",
        "line6",
        "policy3",
        "queen",
        "stall1",
        "single",
        "knight",
    ):
        ms = {"single": lib["line0"][:1], "knight": lib["line0"][2:3]}.get(
            kind, lib.get(kind)
        )
        for san, legs in ms:
            yield from steps(
                san, legs, "stall" if kind == "stall1" and san == "cxd4" else "motion"
            )
        return
    if kind != "reset":
        for i in range(plies):
            human = i % 2 == 0 and kind != "demo"
            delay = (
                min(240, max(3, rng.lognormvariate(3.65, 0.75)))
                if human
                else min(30, max(0.5, rng.lognormvariate(1.2, 0.65)))
                * COMPUTE[s.computer][2]
            )
            roll = rng.random()
            # Event classes only, no invented chess notation.
            label, pool = (
                ("capture", [lib["line2"][-1], lib["policy3"][-1]])
                if roll < 0.21
                else (
                    ("knight", lib["line0"][2:4])
                    if roll < 0.35
                    else (
                        ("diagonal", lib["line0"][4:6] + lib["queen"])
                        if roll < 0.56
                        else (
                            ("castle", [lib["line0"][-1]])
                            if roll < 0.58
                            else ("straight", lib["line0"][:2] + lib["line6"])
                        )
                    )
                )
            )
            name = f"{i+1} · {label}"
            legs = rng.choice(pool)[1]
            yield name, "idle" if human else "search", delay, 0.0, 0.0
            if s.voice:
                yield name, "speech", 1.0, 0.0, 0.0
            if not human or kind != "human":
                yield from steps(name, legs)
    if reset or kind == "reset":
        for i in range(32):
            yield from steps(
                f"reset {i+1}", rng.choice(lib["line6"] + lib["line0"])[1], "reset"
            )


def simulate(
    s, kind="human", plies=80, seed=12, reset=False, cycles=1, trace=False, step=60
):
    p = Pack(s)
    time = peak = 0.0
    samples = []
    costs = {
        k: 0.0
        for k in (
            "copper",
            "driver",
            "compute",
            "sensing",
            "aux",
            "converter",
            "cellLoss",
        )
    }
    high = p.thermal.t.copy()
    count = 0
    for game in range(cycles):
        for label, mode, duration, cu, peak_cu in events(
            s, kind, plies, seed + game, reset
        ):
            driver = 0.09 * cu + (0.14 if cu else 0.0)
            d = demand(s, mode, cu, driver)
            request = demand(
                s, mode, peak_cu, 0.09 * peak_cu + (0.32 if peak_cu else 0.0)
            )["input"]
            peak = max(peak, request)
            if request > p.supply()[2] + s.external_w + 1e-8:
                p.fault = "peak envelope"
                break
            while duration > 1e-8:
                dt = min(step, duration)
                x = p.sample(d, dt)
                if x is None:
                    break
                h = x["seconds"]
                if trace:
                    samples.append(
                        dict(
                            t=time,
                            game=game + 1,
                            label=label,
                            mode=mode,
                            soc=x["soc"],
                            remaining=x["remaining"],
                            used=x["used"],
                            watts=x["watts"],
                            voltage=x["voltage"],
                            temperatures=x["temperatures"],
                            duration=h,
                            wh=d["input"] * h / 3600,
                        )
                    )
                for k in costs:
                    costs[k] += x[k] * h / 3600
                high = [max(a, b) for a, b in zip(high, p.thermal.t)]
                time += h
                duration -= h
                if p.fault:
                    break
            if p.fault:
                break
        if p.fault:
            break
        count += 1
    if trace:
        samples.append(
            dict(
                t=time,
                game=min(cycles, count + 1),
                label=p.fault or "End",
                mode="stop",
                soc=p.soc,
                remaining=max(0, p.energy - s.reserve * p.capacity),
                used=p.used,
                watts=0,
                voltage=p.supply()[0],
                temperatures=p.thermal.t,
                duration=0,
                wh=0,
            )
        )
    return dict(
        kind=kind,
        plies=plies,
        seed=seed,
        reset=reset,
        cycles=cycles,
        completed=count,
        **asdict(s),
        hours=time / 3600,
        netWh=p.used,
        peakW=peak,
        meanW=p.used * 3600 / time if time else 0,
        endSoc=p.soc,
        fault=p.fault,
        **{k + "Wh": v for k, v in costs.items()},
        **{k + "C": v for k, v in zip(NODES, high)},
        samples=samples,
    )


def table():
    for kind in (
        "single",
        "line6",
        "queen",
        "knight",
        "line2",
        "line0",
        "policy3",
        "reset",
        "stall1",
        "idle",
        "sleep",
        "storage",
        "search",
    ):
        yield simulate(
            Spec(), kind, 0, cycles=4 if kind in ("stall1", "reset", "queen") else 1
        )
    for wh in (20, 40, 60):
        for cpu in COMPUTE:
            for kind in ("human", "auto", "voice", "demo"):
                for n in (80, 120):
                    yield simulate(
                        Spec(wh=wh, computer=cpu, voice=kind == "voice"),
                        kind,
                        n,
                        cycles=2,
                        reset=True,
                    )


def study():
    def clean(r):
        return {k: v for k, v in r.items() if k != "samples"}

    write((clean(r) for r in table()), "duty.csv")
    profiles = [
        ("Hybrid · 40 Wh", Spec(), "human"),
        ("Hybrid · 20 Wh", Spec(wh=20), "human"),
        ("Hybrid · 60 Wh", Spec(wh=60), "human"),
        ("MCU estimate", Spec(computer="mcu"), "human"),
        ("Embedded Linux", Spec(computer="linux"), "human"),
        ("Always-on SBC", Spec(computer="sbc"), "human"),
        ("Voice · both sides", Spec(voice=True), "voice"),
        ("Engine demo", Spec(), "demo"),
        ("Aged · cool", Spec(health=0.8, ambient=10), "human"),
        ("Flat curve proxy", Spec(volts=12.8, life_curve=True), "human"),
        ("Under array · 32 °C", Spec(ambient=32, under=True), "auto"),
        ("External power", Spec(external_w=25, soc=0.4, charge_w=5), "auto"),
        ("Low charge", Spec(soc=0.1), "auto"),
        ("Standby · 30 days", Spec(), "sleep"),
        (
            "Hot · sustained CPU",
            Spec(ambient=38, computer="sbc", external_w=25),
            "search",
        ),
    ]
    charts = []
    for name, s, k in profiles:
        r = simulate(
            s,
            k,
            80,
            reset=k not in ("sleep", "search"),
            cycles=720 if k == "sleep" else 10,
            trace=True,
            step=3600 if k == "sleep" else 90,
        )
        for sample in r["samples"]:
            sample["hoursLeft"] = (
                sample["remaining"] / r["meanW"] if r["meanW"] > 0 else None
            )
            sample["gamesLeft"] = (
                sample["remaining"] * r["completed"] / r["netWh"]
                if r["netWh"] > 0 and k not in ("sleep", "search") and not r["fault"]
                else None
            )
        charts.append(
            dict(
                name=name,
                warning=next(
                    (x["t"] for x in r["samples"] if x["temperatures"][5] >= 40), None
                ),
                **r,
            )
        )
    (RUNS / "endurance.json").write_text(
        json.dumps(charts, allow_nan=False, separators=(",", ":"))
    )

    def trials():
        for name, s, k in [
            profiles[0],
            profiles[5],
            profiles[6],
            profiles[7],
            profiles[8],
            (
                "stress",
                Spec(health=0.8, ambient=10, computer="sbc", voice=True),
                "voice",
            ),
        ]:
            for seed in range(24):
                r = simulate(s, k, 120, seed + 110, reset=True)
                # Extrapolate only average energy. Does not guarantee late-discharge bursts.
                h = (
                    s.wh
                    * s.health
                    * max(0.55, 1 - 0.005 * max(0, 20 - s.ambient))
                    * (1 - s.reserve)
                    / r["meanW"]
                )
                yield dict(profile=name, energyHours=h, **clean(r))

    write(trials(), "runtime.csv")


if __name__ == "__main__":
    study()
