# M2 · From rest to rest

This is the initial M2 study. See the later [adaptive results](adaptive.md) and [chained workloads](sequences.md) for updated evidence.

A static force screen cannot predict how a piece stops. This experiment integrates the motion of each piece, including neighbors, from rest through the commanded move and an unpowered observation window. It uses the [M1 winding revision](handoff.md) with a new time-based controller. Its results are deterministic model predictions with unmeasured parameters. No command sequence is approved for hardware.

## What the first runs establish

The [35 saved runs](../results/motion.csv) include 23 passes, 10 failures and two stops at the boundary of the model. They were chosen to exercise different behaviors, so the counts do not estimate reliability. Numbers below are distances at the end of observation. Run numbers match the [viewer](../Stockhuman.html).

| Run | Condition | Error | Interpretation |
|---|---|---:|---|
| 01 | E2–E3, 32 pieces | 0.12 mm | Sampled feedback, no modeled drift |
| 02 | E2–E4, 32 pieces | 0.10 mm | 1.25 s plan |
| 05 / 06 | Assisted braking / coasting, 0.55 s | 0.09 / 0.82 mm | Both within tolerance for this friction |
| 07 / 08 | Open loop / ideal sensor and drive | 26.89 / 0.03 mm | Open-loop feedforward loses tracking |
| 13 / 26 | Asymmetric gate, 0.8 / 1.35 s | 9.90 / 0.03 mm | Longer plan helps the 22 g queen |
| 14 / 25 | Narrow diagonal, 0.8 / 1.35 s | 2.41 / 0.06 mm | Fast queen overshoots, reverses and settles short |
| 22 | Very low parked friction | 0.05 mm | Mover lands, neighbors drift up to 1.95 mm |
| 23 / 29 | Narrow support / oversized base | — | Stop at tipping threshold / first overlap |
| 33 / 34 / 35 | Strict nine-channel opening / slow queen / fast queen | 0.05 / 0.04 / 2.45 mm | Restricting simultaneous drive still allows the two slower examples |

**Reliability remains open.** In the [92-run study](../results/motion_trials.csv), five seeded sensor noise sequences crossed three static/kinetic friction pairs (0.09/0.065, 0.12/0.08 and 0.15/0.105). The single pawn passed 15/15. The 22 g queen in the narrow fixture passed 1/15 at 0.8 s and 9/15 at 1.35 s. The slower nominal run consumed 12.38 J of copper heat versus 10.06 J. Longer travel is an interesting tradeoff, with no evidence yet of meeting MOV-1 across tolerances.

### Inertia experiment

During run 11's nominal 40 ms command interruption, two recorded zero-current samples at 388 and 420 ms bracket 4.64 mm of travel. Forward speed fell from 157.6 to 132.5 mm/s. At zero current an isolated piece could not have launched there. Run 12's 180 ms interruption instead exhausted momentum and the eventual endpoint error was 6.38 mm. On this timing grid cuts through 120 ms met the endpoint criterion, while 140 and 180 ms failed. Current decay and controller sampling make the duration without force different from the requested cut. Actual weak regions may have opposing forces. Never assume restart capability or use a universal gap-crossing distance.

## Methods and limitations

### M2.1 · Plant

- [Fields](../simulation/motion/fields.py) reuse the finite cylindrical magnet, closed winding and four layer-pair depths. To make long runs tractable, average the responses on opposite X radii and rotate the radial force, vertical force and transverse tilt moment. Sample every 0.5 mm, interpolate linearly, taper from 90 to 100 mm and ignore farther coils. [Direct comparisons](../results/field_check.csv) at nine radii, eight angles, four depths and both pitches had maximum force discrepancy 0.078 mN/A and tilt-moment discrepancy 0.221 mN·mm/A. These sparse checks are not global error bounds.
- Interpolate finite equal-height pair repulsion between every pair of upright, parallel 10 × 2 mm magnets. Recompute each step and apply equal and opposite forces. All pieces move freely in the plane. The default assembled mass is 18 g. See [profiles](pieces.md) for the alternate dimensions. The mover mass overrides the profile. All center heights and material properties remain estimates.
- [Integrator](../simulation/motion/engine.py) uses millimeters, seconds, grams and millinewtons. At rest the static limit is μs times gravity less upward magnetic force. On sliding, subtract a kinetic impulse along the free-step velocity up to its magnitude. This allows resticking without friction-induced reversal. Update position by mean velocity. Default mover friction is 0.12 static and 0.08 kinetic. Parked pieces use 0.08 static and kinetic friction capped at 95% of their static value. Each base is a disk checked for overlap at each integration sample. This does not model swept impacts, overhanging carvings, yaw, rebound or post-contact dynamics.
- Apply the [M1 pressure-offset test](pieces.md) with actual acceleration and magnetic tilt torque for every piece. The support radius is 80% of the base radius. Nonpositive normal load, support utilization greater than one or collision stops the simulation. Bodies remain upright until that boundary. The rest-to-rest screen requires no monitored violation, final error and cross-track error each ≤2 mm, neighbor drift ≤0.5 mm, 1.5× parked friction reserve, final speed of every piece ≤0.1 mm/s, and at least 250 ms unpowered at the end. Final speed is checked at the endpoint, not continuously for 250 ms. Off-state drift is recorded separately.
- Model each winding as a series RL branch. For a constant available voltage the change envelope is (V − RI − back EMF) × (1 − exp(−RΔt/L)) / R. Clip the requested current change to that envelope and a separate current-loop slew limit. Estimate back EMF by reciprocity from force per ampere dotted with velocity. Default assumptions are 150 µH, ±10.5 V, 350 A/s, 1.5 A commands and 19.5 W cold command budget with a 20 W simulated loss check. Average current over a step assumes a linear ramp within the envelope. No fast PWM ripple, mutual inductance, real feedback circuit, bus droop, switching losses or conductive backing.
- Copper resistivity rises by an assumed 0.393%/°C. Integrate R times mean-square ramp current for each interval. Infer copper heat capacity from trace area, resistance, 8,920 kg/m³ and 385 J/kg/K. Start every run at 20°C with adiabatic winding-average heating. Power and energy mean **copper loss only**. There is no board thermal network, hot-spot limit or repeated-duty qualification.

### M2.2 · Controller

[Planner and regulator](../simulation/motion/control.py) use a quintic position reference with zero endpoint velocity and acceleration, or a cubic alternative. The regulator combines acceleration and friction feedforward with position and velocity correction. Assisted braking adds damping after 55% of the reference time. Coasting cuts commands at halfway. A regularized least-squares allocation balances tracking, partial unloading, tilt moment, neighboring forces and current. It considers nearby sites on the actual bounded grid. It does not run the M1 joint optimizer or guarantee every constraint.

The default regulator updates every 4 ms. The synthetic sensor samples every 8 ms with 8 ms latency after initialization, independent Gaussian noise (0.08 mm standard deviation), 0.1 mm quantization and filtered velocity. The first observation initializes position immediately. The controller assumes initial neighbor positions and exact geometry. No Hall sensor performance has been established. Ideal feedback receives exact state. Open loop uses planned position and velocity. Ideal drive bypasses the RL and slew constraints.

Nine simultaneous **requests** can leave more than nine nonzero branch currents during decay. The [replay audit](../results/replay_checks.csv) observed up to 12 at the recorded frames above 0.1 mA. Strict mode withholds new sites until a previous current is below 10 nA. That approximates channel availability. It does not validate a switch matrix or transient isolation.

### M2.6 · Numerical evidence

- Integration steps of 2, 1, 0.5 and 0.25 ms gave single-piece errors of 0.037, 0.077, 0.018 and 0.047 mm. The quick queen gave 2.533, 2.411, 2.293 and 2.575 mm. Halving the field spacing gave 0.022 and 2.408 mm respectively. Classifications agree, but endpoint estimates are nonmonotonic near stick-slip and sample transitions. Do not claim submillimeter predictive accuracy.
- Exact-state feedback with bounded drive gave a 0.10 mm queen error. Sampled feedback with ideal drive gave 1.18 mm and sampled feedback with bounded drive gave 2.41 mm. A 60 A/s cap worsened the latter to 9.72 mm. Varying inductance from 50 µH to 5 mH had little effect under this separate slew constraint. Calibrate both before trusting hardware predictions.
- Check net force work against change in kinetic energy using the same discrete mean velocity. This is an integration identity check. The [tests](../tests/test_motion.py) also check independent free-slide stopping distance, RL response, pair symmetry, failure detection and determinism. The replay audit reconstructs thermal energy from rounded temperature traces. A full electrical, magnetic and mechanical energy balance remains open.

## Next experiments

Prioritize the high-friction and low-friction queen failures. Estimate friction online, limit braking based on remaining stopping distance, compare strict channel handoffs under delay and add continuous rest-window checks. Then repeat with measured parameter distributions after M3 review. M1 terminal routing, stack tolerances, edge escape and physical sensing remain open.
