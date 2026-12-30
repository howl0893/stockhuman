# Matched routes, construction gaps and position sensing

Can the planner explain the full rim failure, can a thicker surface still move the queen, and can sensors resolve that motion? These three screens use simulated inputs. None establishes manufacturing viability or hardware performance.

## A · The full rim can execute a different capture

[430 physical legs](../results/matched.csv) across ten simulations repeat the [40-ply line](decision-2026-12-29-review.md), with 0.475 mm windings, nine outputs, 20% charge, 2 ms jitter and 2% misses. For each seed (42, 43) record the 670-site plan, then replay exact actors, tasks, destinations, restoration and storage assignments on each alternative. Recompute clearances, controller actions, heat, power and actual positions on each board. Identical intent allows different physical histories.

| Sites | Native plies confirmed, both seeds | 670 plan, both seeds |
|---|---:|---:|
| 616 | 8 | 8 |
| 670 | 40 | 40 |
| 784 | 38 | 40 |

- **616** first changes the local actuator set at ply 3 leg 2. Its native castling plan parks h2 and fails SEL-2 during the rook transfer. Forcing the 670 plan instructs the rook to visit an unpowered rank-side waypoint. That deliberately infeasible control stalls at ply 9. Keep testing other routes.
- **784** changes the available sites at ply 4 leg 2. Its native plan first differs from the 670 plan at ply 39, dxc5. On the same full board the two histories are identical up to that decision. The direct transfer of the piece originally on d7 to (0, −50) mm passes close to the b2 pawn. Its minimum parked reserve is −2.40 and −4.15 mN for the two seeds. The alternative visits (−25, 325) en route to (−50, 200) and completes the line. Coordinates are relative to A1. A negative reserve violates the safety factor even without visible drift.
- **Decision** Keep the full rim in consideration. Rank accessible routes by predicted reserve before favoring a direct slot. Validate on independent captures and high occupancy. The successful alternative changes both destination and path. The study cannot separate those effects. Neither the 16 side slots nor two runs establish game-level reliability.

Motion Lab 59–61 isolate the first storage leg, with inherited physical and electrical state. Compare 60 and 61 for the controlled pair. Total energy of a two-leg route cannot be inferred from its first leg.

## B · Load and friction limit the gap result

[Construction allowances](../results/gap_stack.csv) add finished wood, bond and coating, magnet recess, glide, top copper depth, any sensor above the coil and local separation. The 2.7 mm case assigns 1.8 + 0.4 + 0.15 + 0.20 + 0.15 mm. Raising the surface locally by 0.5 mm yields 3.2 mm. Moving a 0.7 mm sensor layer above the winding yields 3.4 mm. These are hypotheses pending structural and manufacturing analysis. Common deflection of the whole assembly need not change this gap.

[160 trials](../results/gap_motion.csv) cross ten gaps from 2 to 5 mm, 0.51 and 0.54 mm turn pitch, both directions and seeds 42/43 at 20% charge with a regulated rail. All 80 nominal 22 g narrow queen trials passed. Mean copper energy rose from 2.45 J at 2.7 mm to 4.18 J at 5 mm. Only one of 80 combined stress trials passed, at 2 mm. Failures include a watchdog stop and endpoint miss.

[32 follow-up trials](../results/gap_factors.csv) cross 22/28 g, static friction 0.12/0.16, kinetic friction 0.08/0.098, lateral offset 0/0.75 mm and direction at 2.7 mm, pitch 0.51, seed 42. Exactly four stalled. Each combined 28 g, 0.16 static friction and 0.75 mm offset. Both kinetic settings and both directions failed there. Motion Lab 62 and 63 show the reference and the combined stress case.

**Decision** Keep both 25 and 30 mm envelopes. Before thinning wood, investigate breakaway authority and watchdog timing across offsets, including negative offsets and different surface profiles. Fixed friction, upright pieces, known controller mass, nominal inductance, uniform gap and the original supply model limit this screen. No acceptable physical gap has been established.

## C · Magnetic localization is sensitive to calibration

[30 offline fits](../results/sensing.csv) use 198 samples at 8 ms intervals from the existing low-charge run 48. Sensor sites occupy a local 200 mm square starting at (100,100) with grid phase 0 or half a pitch in both axes. Each measures Bz 3 mm below top copper. Sum the existing finite cylinders and closed winding fields with saved mean currents. Add 0.025 mT RMS Gaussian noise (seed 817), clip at ±100 mT or ±25 mT, subtract the known initial parked field and a fraction of coil interference. Fit XY by local least squares within ±4 mm per axis of the previous estimate. The initial location is known.

| Probe pitch | 95th percentile XY error across the two grid origins, 95% coil subtraction | Same with +0.25 mm assumed mover height |
|---|---:|---:|
| 12.5 mm | 0.044–0.088 mm | 0.983–1.292 mm |
| 16.67 mm | 0.212–0.334 mm | 0.806–1.496 mm |
| 25 mm | 0.422–0.568 mm | 1.006–1.515 mm |

These are ranges over two alignments of one trajectory. Without subtraction some fits lost track by tens of millimeters. Clipping before subtraction also caused large failures. At 12.5 mm, one sample of uncompensated delay increased the 95th percentile to about 0.93 mm. The simulated 0.08 mm noise setting in the original controller is a standard deviation, so these percentiles do not directly verify it.

**Decision** Prioritize calibration, saturation detection, reacquisition and predictive delay compensation before selecting sensor density. The model assumes synchronous reads, known stationary magnets, identical field models for generation and fitting, no switch ripple and a single known mover. Phase changes edge probe counts too. No closed-loop performance, scan bandwidth, cost or power claim follows. The sensor trace in run 48 is an offline overlay only.

## Reproduce and review

Use the [project Python environment](../README.md). Verify the saved evidence before regenerating. The matched comparison runs two workers and can take several minutes. Review numerical differences before deliberately updating the [manifest](../results/review_manifest.json).

```sh
python -m simulation.evidence --check
python -m simulation.motion.matched
python -m simulation.gap
python -m simulation.sensing
python -m unittest discover
python -m simulation.motion.bundle
git diff --stat
python -m simulation.evidence --write
```

The manifest fingerprints Python sources, dependency pins, input replay, tables and selected outputs. Git history identifies the revision. Hashes check exact files. Floating point differences across environments require numerical review. Only targeted failure and comparison clips are retained.
