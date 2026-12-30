# Contributing

A promising result can disappear when geometry, friction or current assumptions change. Keep every conclusion traceable to a repeatable run.

1. Identify the [requirement](specifications.md) and record the hypothesis, inputs, units and failure criteria before changing the model.
2. Preserve archived material. Add a regression test, run the [reproduction commands](README.md) and compare updated tables with the previous baseline. Document failed cases and model limits.
3. For architecture changes, add a dated decision note under docs with context, alternatives, evidence, consequences and a condition for revisiting the decision. Update the milestone status and affected interfaces.
4. Keep generated tables separate from measured evidence. Preserve raw measurements and list calibration, environment, software revision and random seeds where relevant. Never use optimized static currents as hardware instructions.

## Maintain the evidence and Motion Lab

Simulation changes can invalidate saved comparisons. Run `python -m simulation.evidence --check` to identify affected files. Use the [review reproduction instructions](docs/decision-2026-12-29-feasibility.md) before updating the manifest. Keep summaries, fixed seeds and representative clips. Retain large exploratory batches outside Git.

Every viewer change gets a cleanup pass. Keep two workspaces. Put failure jumps beside the selected object, hide unavailable signals, group advanced controls by task and remove duplicated readouts. Preserve existing run numbers and saved-file compatibility. Verify that a new user can find a failing run, inspect its cause and compare an alternative without losing the board. Check narrow screens for cropped notation and overlapping controls.

With the [project environment](README.md), Node.js, npm and desktop Chrome, run the same offline checks as CI from the repository root. npm requires network access for the initial test dependency. The shipped viewer itself needs no installation.

```sh
python -m simulation.motion.bundle
npm install --prefix viewer --no-save --package-lock=false --ignore-scripts playwright-core@1.64.0
NODE_PATH="$PWD/viewer/node_modules" node tests/viewer.cjs
```
