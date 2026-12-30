"""Compare reduced estimates with full RL traces and repeated-duty limits."""

from simulation.game import line, OPENINGS
from simulation.geometry import write
from simulation.motion.sequence import simulate as sequence
from .system import Spec
from .coupling import Link
from .duty import simulate


def check():
    for case, name in (
        ("line0", "Italian Game"),
        ("line2", "Queen’s Gambit"),
        ("policy3", "Sicilian Defense"),
    ):
        link = Link(Spec())
        r = sequence(
            name,
            *line(OPENINGS[name]),
            link=link,
            record=False,
            direct_storage=case == "policy3"
        )
        model = simulate(Spec(), case)
        yield dict(
            name=name,
            status=r["metrics"]["status"],
            fullWh=r["packWh"],
            estimateWh=model["netWh"],
            fullPeak=link.pack.peak,
            estimatePeak=model["peakW"],
            errorPct=100 * (model["netWh"] / r["packWh"] - 1),
        )


def drain():
    for wh in (20, 40, 60):
        for cpu, kind, health, temp in [
            ("hybrid", "human", 1, 22),
            ("sbc", "human", 1, 22),
            ("sbc", "voice", 0.8, 10),
            ("hybrid", "demo", 1, 22),
        ]:
            s = Spec(
                wh=wh, computer=cpu, voice=kind == "voice", health=health, ambient=temp
            )
            r = simulate(s, kind, 120, reset=True, cycles=240)
            yield {k: v for k, v in r.items() if k != "samples"}


if __name__ == "__main__":
    write(drain(), "discharge.csv")
    write(check(), "power_validation.csv")
