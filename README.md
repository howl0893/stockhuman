# Stockhuman

Can a wooden chessboard quietly move one piece through a crowded position while every other piece stays put? This repository is for people testing the magnetic, mechanical and control assumptions behind that question.

**Current decision · [Test wound wire first](docs/cost-architecture.md).** Shifting the dense grid improved local launches. Three earlier full games still stop on parked-piece force margins. The [cost review](docs/cost-model.md) puts a successful owner-built board near $1,500 before shipping, tax or retries. [First tests](experiments/README.md) could cost $123 with borrowed equipment. No purchases, construction or fabrication are approved.

[Open Motion Lab](Stockhuman.html) locally. Compare 63 and 64 for launch, inspect 66 for tracking loss, or choose Engineering → Sensing for time-aligned feedback. See the [viewer guide](docs/replay.md) and [milestone gates](docs/roadmap.md).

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
