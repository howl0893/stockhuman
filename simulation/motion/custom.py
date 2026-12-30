"""Save a modified experiment without touching the reference catalog."""

import argparse
from dataclasses import replace
from pathlib import Path
from .experiments import CASES, save


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--case", type=int, choices=range(len(CASES)), default=2)
    p.add_argument("--name", default="Custom trial")
    for key in (
        "mass",
        "height",
        "base",
        "com",
        "static",
        "kinetic",
        "park",
        "gap",
        "duration",
        "latency",
        "noise",
        "limit",
        "slew",
        "inductance",
        "offset",
        "dropout",
        "dt",
    ):
        p.add_argument("--" + key, type=float)
    p.add_argument("--feedback", choices=["sampled", "ideal", "open"])
    p.add_argument(
        "--strategy", choices=["track", "coast", "brake", "cubic", "adaptive"]
    )
    p.add_argument("--profile", choices=["light", "world", "compact", "ballast"])
    p.add_argument("--div", type=int, choices=[2, 3])
    p.add_argument("--channels", type=int)
    p.add_argument("--coast-factor", type=float)
    p.add_argument("--halo", action="store_true", default=None)
    p.add_argument("--watchdog", action="store_true", default=None)
    p.add_argument("--compact-winding", action="store_true", default=None)
    p.add_argument("--strict", action="store_true", default=None)
    p.add_argument("--seed", type=int)
    args = vars(p.parse_args())
    output = args.pop("output")
    c = replace(
        CASES[args.pop("case")], **{k: v for k, v in args.items() if v is not None}
    )
    if output.exists():
        p.error("Choose an unused output path.")
    print(save(c, output)["metrics"])


if __name__ == "__main__":
    main()
