"""Generate browser replays and compact deterministic validation tables."""

import json
from dataclasses import replace, asdict
from pathlib import Path
from .engine import Config, run
from simulation.geometry import write
from simulation.screen import RESULTS

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "viewer" / "runs"
CASES = [
    Config("Opening · E2 → E3", "opening"),
    Config("Two squares · E2 → E4", "double", duration=1.25),
    Config("Single · straight"),
    Config("Single · diagonal", "diagonal"),
    Config("Assisted braking", strategy="brake", duration=0.55),
    Config("Coast from midpoint", strategy="coast", duration=0.55),
    Config("Open loop", feedback="open"),
    Config("Ideal tracking", feedback="ideal", ideal_drive=True),
    Config("Deliberate glide", duration=1.4),
    Config("Cubic velocity trial", strategy="cubic"),
    Config("Momentum · 40 ms cut", dropout=0.04),
    Config("Momentum · 180 ms cut", dropout=0.18),
    Config("Asymmetric gate", "gate", mass=22),
    Config("Narrow queen", "narrow", mass=22),
    Config("Return through gap", "narrow", mass=20, reverse=True),
    Config("Offset start", "file", offset=2),
    Config("Edge file", "edge"),
    Config("Corner departure", "corner"),
    Config("Coarse grid · 25 mm", "opening", div=2),
    Config("Insufficient current", limit=0.12),
    Config("High friction", static=0.26, kinetic=0.19),
    Config("Loose neighbors", "narrow", park=0.012),
    Config("Unstable base", "diagonal", com=0.55, height=88, base=16, duration=0.4),
    Config("Slow sensor", latency=0.065, sample=0.02, noise=0.3),
    Config("Queen · long glide", "narrow", mass=22, duration=1.35),
    Config("Gate · long glide", "gate", mass=22, duration=1.35),
    Config("Coast · fast", strategy="coast", duration=0.45),
    Config("Queen · ideal sensing", "narrow", mass=22, feedback="ideal"),
    Config("Base collision", "narrow", base=39, duration=1.35),
    Config("Light queen", "narrow", mass=18, duration=1.35),
    Config("Compact opening", "opening", profile="compact", mass=13.4),
    Config("Slow advance · E2 → E4", "double", duration=1.8),
    Config("Nine drivers · opening", "opening", strict=True),
    Config("Nine drivers · queen", "narrow", mass=22, duration=1.35, strict=True),
    Config("Nine drivers · quick queen", "narrow", mass=22, strict=True),
]


def save(c, path):
    result = run(c)
    path.write_text(json.dumps(result, allow_nan=False, separators=(",", ":")))
    return {k: result[k] for k in ("metrics", "events", "config")}


def catalog():
    RUNS.mkdir(exist_ok=True, parents=True)
    rows = []
    for j, c in enumerate(CASES):
        path = RUNS / f"{j:02}.json"
        row = save(c, path)
        rows.append(dict(file=path.name, **row))
        m = row["metrics"]
        print(c.name, m["status"], round(m["error"], 3), row["events"], flush=True)
    (RUNS / "index.json").write_text(json.dumps(rows, indent=2, allow_nan=False))
    write((dict(name=r["config"]["name"], **r["metrics"]) for r in rows), "motion.csv")


def trials():
    for scene in ("single", "narrow"):
        base = Config(scenario=scene, mass=22 if scene == "narrow" else 18)
        for dt in (0.002, 0.001, 0.0005, 0.00025):
            yield "step", replace(base, dt=dt)
        yield "field", replace(base, spacing=0.25)
        for drive in (True, False):
            for feedback in ("open", "ideal", "sampled"):
                yield "feedback", replace(base, feedback=feedback, ideal_drive=drive)
        for seed in range(5):
            for mu, uk in ((0.09, 0.065), (0.12, 0.08), (0.15, 0.105)):
                yield "friction", replace(base, static=mu, kinetic=uk, seed=seed)
        for gap in (2.2, 3.2):
            yield "gap", replace(base, gap=gap)
        for slew in (60, 150, 700):
            yield "slew", replace(base, slew=slew)
        for inductance in (0.00005, 0.001, 0.005):
            yield "inductance", replace(base, inductance=inductance)
    for seed in range(5):
        for mu, uk in ((0.09, 0.065), (0.12, 0.08), (0.15, 0.105)):
            yield "deliberate", Config(
                scenario="narrow",
                duration=1.35,
                mass=22,
                seed=seed,
                static=mu,
                kinetic=uk,
            )
    for ms in (0, 20, 40, 60, 80, 100, 120, 140, 180):
        yield "coast", Config(dropout=ms / 1000)


def validate():
    def rows():
        for test, c in trials():
            r = run(c, False)
            yield dict(
                test=test, **asdict(c), **r["metrics"], events="|".join(r["events"])
            )

    write(rows(), "motion_trials.csv")


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    catalog()
    validate()
