# Stockhuman

Can a wooden chessboard quietly move one piece through a crowded position while every other piece stays put? This repository is for people testing the magnetic, mechanical and control assumptions behind that question.

**Current investigation · [Sensing and motion reliability](docs/sensing-review.md).** Adaptive calibration passed 45/48 held-out simulations at 16.67 mm pitch. Two stalls and a parked-piece reserve failure remain. Compare the Scan experiments in **Engineering → Sensing**.

**M1–M3 · [Breakaway and magnetic feedback](docs/decision-2026-12-29-integration.md).** The assisted 28 g queen passed 12/12 signed-offset simulations at 2.7 mm and 0/12 at 3.2 mm. [Open Motion Lab](Stockhuman.html) locally. Compare 63 and 64, then inspect tracking loss in 66. See the [viewer guide](docs/replay.md).

[Power and runtime](docs/cordless.md) depend strongly on idle computation and peak current. [The enclosure study](docs/enclosure.md) finds no spare depth at 25 mm. All evidence is simulated. Full games, protected battery integration, thermal behavior and manufacturing feasibility remain open. Keep purchases and fabrication on hold through [M3 review](docs/roadmap.md).

## Run Python experiments

Use Python 3.14 from the project root. Initial dependency installation requires package index access.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python -m simulation.motion.sequence trial.json --opening 'Italian Game' --small-first --battery-wh 40
```

Load trial.json in Motion Lab. See [M2 regeneration instructions](docs/replay.md) or [reproduce M1](docs/reproduce-m1.md) for complete studies.

## Work on the project

- [Requirements and verification targets](specifications.md) define success.
- [Milestones and release decisions](docs/roadmap.md) identify the next experiment.
- [Engineering interfaces and risks](docs/interfaces.md) connect the disciplines.
- [Physical validation plan](experiments/README.md) separates future measurements from predictions.
- [Contribution workflow](CONTRIBUTING.md) covers reproducibility and design changes.

The [original concept](archive/specifications.md), [original script](archive/simulate_chess_coil.py), [independent baseline check](archive/check_chess.py) and [selectivity proposal](archive/selectivity-proposal.md) preserve the reasoning behind the investigation. Historical performance claims are superseded by the evidence above.
