# M2 · Adaptive approach and held-out trials

The narrow diagonal exposed overshoot, repeated launches and delayed corrections. This study asks whether control can reduce heating and relax hardware demands while respecting the original parked-piece requirements. Compare [Motion Lab](../Stockhuman.html) runs 14, 25 and 36, then inspect 37 and 38.

## Paired study

The [148 trials](../results/adaptive.csv) include a 24-case paired comparison using the same noise seeds, direction, offset and mechanical inputs across controllers. The 22 g queen follows a 1.08 s quintic reference on the 16.67 mm grid. The controller requests signed currents every 4 ms under strict release-before-reuse limits. Energy includes failed attempts.

| Controller | Outputs | Passes | Approximate Wilson 95% interval | Mean copper J | Mean reverse travel mm | Mean launches |
|---|---:|---:|---:|---:|---:|---:|
| Earlier tracking | 9 | 9/24 | 21–57% | 13.63 | 6.75 | 1.50 |
| Adaptive | 9 | 23/24 | 80–99% | 2.65 | 0 | 1 |
| Adaptive | 6 | 15/24 | 43–79% | 2.82 | 0 | 1 |
| Adaptive | 4 | 16/24 | 47–82% | 2.82 | 0 | 1 |

This is a comparison of complete controllers. It cannot attribute the 81% energy reduction to friction estimation alone. Six outputs lost parked reserve nine times. Four lost it seven times and missed one endpoint. The adaptive nine-output failure was a reverse move ending 2.92 mm away at 16 ms delay and 150 A/s slew. Reducing channel count remains risky despite a successful nominal 37.

[Adaptive control](../simulation/motion/adaptive.py) extrapolates the delayed observation, integrates forward speed error into a bounded effective friction coefficient during travel, boosts force after stalls, and uses signed acceleration and a stopping-distance cap. Regularized allocation penalizes neighboring forces and current while reducing the previous lift demand. Near arrival, release uses estimated speed squared divided by twice estimated frictional deceleration. A latch avoids chasing noisy endpoints. The effective coefficient also absorbs modeling error. It is neither a material measurement nor an independent identification of static friction.

The first study uses the full stopping distance. The sequence experiment scales this estimate to 65% to delay release during filtered deceleration. It adds a progress watchdog. While more than 3 mm remain and the reference leads the last progress point by over 1 mm, the estimated position must advance over 0.7 mm within 160 ms. A trip latches zero demand, still subject to drive decay. Test false trips and near-target stalls separately. No automatic retry.

At nominal gap, 36 completed with one launch, 1.46 mm error, no reverse travel and 2.04 J. The 1.35 s adaptive trial relaunched once and consumed 2.73 J. The earlier 1.35 s controller launched seven times and consumed 12.64 J. Count a launch above 3 mm/s after rest below 0.1 mm/s. This proxy misses small oscillations. Peak overshoot is measured along the path, independently of backward travel. Favor continuous travel and passive final braking where margins permit. Some motions require active braking. Tune perceived pace later.

## Reliability and resolution

In the [held-out study](../results/robustness.csv), 100 shared parameter draws per direction gave **97/100 forward** (95% Wilson 91.5–99.0%) and **94/100 reverse** (87.5–97.2%). Both missed MOV-1. In the [latency crossover](../results/latency.csv), each draw repeats at the other delay with identical noise, direction, gap and friction. Combining original and swapped runs gives the following paired comparison.

| Delay beyond 8 ms sampling | Forward | Reverse | Distinct failure types |
|---|---:|---:|---|
| 8 ms | 100/100 | 100/100 | None observed |
| 16 ms | 92/100 | 88/100 | 16 endpoint only, 3 reserve only, 1 both |

Treat 8 ms as a candidate latency budget. Even 100/100 gives a Wilson lower bound of about 96.3%. The crossover reuses parameter draws, not independent replications. Neither study qualifies individual gap and friction conditions. The [generator](../simulation/motion/robustness.py) uses fixed seed 51639, uniform static friction 0.10–0.16 and kinetic 0.065–0.099, uniform start offset ±0.8 mm, 150 or 350 A/s, 2.7 or 3.2 mm gap and 0.08 mm sensor noise with 0.1 mm quantization. The first study uses seed 371 and fixed 2.7 mm gap. All distributions are hypothetical. Repeat under correlated errors, missed samples, variable mass, timing jitter and the full nonradial winding model.

The full-distance controller’s nominal error was 1.443, 1.463, 1.513 and 1.601 mm at 2, 1, 0.5 and 0.25 ms integration. Energy varied by under 0.01 J. The decision stayed unchanged but endpoint error remains timestep sensitive. Refine borderline results before relying on them. See the [underlying model](motion.md) for friction, torque, lookup and thermal limitations.

## Architecture implications and reproduction

The baseline eight-winding-layer 484-site grid passed 7/8 nominal directional cases. The corner missed by 0.021 mm. The 225-site version passed 6/8, failing both narrow launches. The [four-layer comparison](architecture.md) failed all launches. With later release, the held-out edge and corner fixtures passed all 16 checks across direction, gap and presence of an extra perimeter. These were isolated 18 g pieces at one noise seed. Occupied corners, manufacturing clearance and storage transitions remain open. Do not infer a need for a full ring from the isolated tests.

After [setup](../README.md), regenerate the studies or load an individual experiment in Motion Lab.

```sh
python -m simulation.motion.study
python -m simulation.motion.robustness
python -m simulation.motion.custom approach.json --case 13 --strategy adaptive --duration 1.08 --strict --coast-factor 0.65 --watchdog
```
