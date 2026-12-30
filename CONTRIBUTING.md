# Contributing

A promising result can disappear when geometry, friction or current assumptions change. Keep every conclusion traceable to a repeatable run.

1. Identify the [requirement](specifications.md) and record the hypothesis, inputs, units and failure criteria before changing the model.
2. Preserve archived material. Add a regression test, run the [reproduction commands](README.md) and compare updated tables with the previous baseline. Document failed cases and model limits.
3. For architecture changes, add a dated decision note under docs with context, alternatives, evidence, consequences and a condition for revisiting the decision. Update the milestone status and affected interfaces.
4. Keep generated tables separate from measured evidence. Preserve raw measurements and list calibration, environment, software revision and random seeds where relevant. Never use optimized static currents as hardware instructions.
