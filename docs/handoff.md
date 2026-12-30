# M1 · Can the coils hand off a moving piece?

A large force at isolated positions can hide an impossible jump between currents. A second risk is that a convenient winding model can leave no space for electrical connections. This study tests local copper geometry and interpolated current schedules together. All values are simulation results. No trace is suitable for hardware playback.

## Results and decision

**Advance moving steering on the dense grid to a braking study.** The [36 primary runs](../results/profiles.csv) include forward and reverse moves. Each number below is the weaker direction's minimum restart surplus in mN through 5/6 of travel. The diagonal comparison changes which four steering sites can be selected. Both arrangements allow at most nine channels at a time.

| Fixture | 25 mm fixed | 16.67 mm fixed | 16.67 mm moving steering |
|---|---:|---:|---:|
| 32-piece opening | −1.82 | +5.83 | — |
| Offset opening | −2.46 | +5.44 | — |
| Asymmetric file with five neighbors | −2.99 | +5.11 | — |
| Gate, 18 g queen | −10.45 | +0.16 | +5.44 |
| Gate, 22 g queen | −15.16 | −4.55 | +5.25 |
| Narrow, 18 g queen | −12.64 | −0.34 | +5.42 |
| Narrow, 22 g queen | −17.35 | −5.05 | +5.53 |

The three straight fixtures use five available channels on both pitches. Only three were needed in the dense main runs. The 25 mm comparison uses fixed diagonal steering only. It has no matched moving-steering result. Do not attribute the full improvement to pitch.

All eight dense diagonals with moving steering cleared the primary screen. The closest base clearance was 2.03 mm, leaving little room for tracking error. The fixed dense arrangement cleared three of eight diagonal cases. The moving arrangement uses up to 18 distinct sites over a move, including reserved holds. A driver design must address those sites even if fewer are active at once.

The [22 follow-up runs](../results/handoff_checks.csv) show why independent validation matters. Removing midpoint constraints changed the offset opening from +5.77 to −0.19 mN. Doubling intervals and increasing winding resolution to 144 segments per turn gave +5.87 mN. Changing the local return depth from 0.4 to 3.6 mm changed that case by less than 0.01 mN. The 18 g narrow diagonal at origin (1,0) retained +5.49 mN forward but missed the parked-piece target by 0.022 mN between knots. That deficit is relative to the 1.5× safety factor. It does not prove actual sliding.

The [reserve rerun](../results/reserve.csv) asks the optimizer for a 1.7× factor at knots and retains the original 1.5× verification threshold everywhere sampled. Across four layer origins, both directions and 18 g and 22 g queens in the narrow fixture, all 16 cases cleared the screen. Minimum restart was +5.38 mN, minimum parked reserve +1.61 mN and peak copper loss 18.70 W. Seven sites were active at once at peak. The previously weak origin recovered +1.68 mN parked reserve. These are selected combinations under assumed friction, not reliability estimates.

**These M1 profiles leave residual energy.** The [M2 follow-up](motion.md) uses a separate braking controller. Across the 18 positive primary profiles the [work audit](../results/audit.csv) gave conservative endpoint estimates of +274 to +751 µJ under the assumed kinetic friction. The force schedules leave residual energy at arrival even after switching off. A braking experiment must model velocity, friction transitions, start ramps, coil response and the final unpowered equilibrium. Do not classify these results as completed moves.

## Local winding connections

The old through pad at the 4 mm inner radius collided with neighboring copper. The [new geometry](../simulation/connections.py) takes both inner traces radially to one through connection 0.45 mm from center. The two outer ends fan out to separate feed pads 0.92 mm apart near the adjacent site's center. Each coil has two layers, four alternating pairs repeat every two pitches, and all sites share the same orientation.

The [54-case comparison](../results/connections.csv) crosses two pitches, three radial insets, three inner pad locations and three winding angles. At 1.2 mm inset and zero rotation the following distances are **spare clearance after** 0.15 mm spacing, 0.30 mm trace width and 0.60 mm pad diameter.

| Local check | 25 mm pitch | 16.67 mm pitch |
|---|---:|---:|
| Outer centerline radius | 23.80 mm | 15.47 mm |
| Turns per layer | 41 | 24 |
| Nearest through pads | 0.170 mm | 0.170 mm |
| Pad to unrelated trace | 0.209 mm | 0.209 mm |
| Same-layer neighboring windings, conservative bound | 0.361 mm | 0.693 mm |
| Adjacent turns, sampled | 0.033 mm | 0.027 mm |
| Nominal modeled loop resistance | 5.77 Ω | 2.37 Ω |

A hypothetical 0.025 mm reduction of spacing leaves about 0.002 mm between the dense winding and its spacing limit. A 0.05 mm reduction would fail both turn checks. These are sensitivity scenarios, not supplier capabilities. Local clearance depends on the *whole repeating pattern*. Rotating the exit 10° can move a pad back over a neighboring winding.

The through-pad test uses neighboring coils out to two grid intervals, checks both layers and excludes only incident segments. Same-layer intercoil separation uses sampled vertices with a segment-length deduction. The turn check samples nonlocal point-to-segment distances, with 144 segments per turn. It does not establish fabrication yield. The force calculation closes the feed pair with a short hypothetical return below each winding, including vertical legs. The assumed return depth is relative to the upper trace of each pair. Resistances use a uniform trace cross-section including these legs. The return is a magnetic approximation. Actual leads to drivers, via plating, pad annuli, sensor space, seams, panel edges, layer transitions and current capacity still require evaluation. This is a local solution to the earlier conflict, not a routed board.

## Joint current optimization

The [solver](../simulation/handoff.py) assigns a current to every candidate site at 25 positions. A sparse linear program links adjacent positions. Between positions currents interpolate linearly. At a site change both the entering and departing currents pass through zero. The cap of 0.75 A change per interval applies to 24 intervals and halves for 48. This is a position constraint. Translating it into A/s depends on speed. Launch starts at a prescribed current. The electrical ramp from rest is outside the model.

- Select three path sites including one behind the starting piece. Reserve two attraction-only holds at the original neighboring sites. On diagonals allow four additional steering sites. Fixed steering uses the sites near both endpoints. Moving steering selects two neighboring pairs from a sequence of five and switches at quarter intervals. This increases the number of addressable sites while preserving the simultaneous channel limit.
- Use the [previous force and tipping constraints](pieces.md), 10 × 2 mm magnets, 2.7 mm face gap, 18 g compact pieces except specified queen masses, and a high center of mass at 45% of height. Keep the 20 W copper budget, 1.5 A per channel and 10.5 V resistive limit. At knots enforce a 53% normal-load floor and 4 mN transverse limit to leave interpolation headroom.
- Maximize the weakest restart surplus up to a 6 mN target with a small copper penalty. Include midpoint restart constraints. The target stops at 5/6 of travel to leave room for release. Currents must be zero at the endpoint. There is no imposed stopping velocity.
- Resample each interval in quarters using fresh field calculations. A positive screen requires positive restart through 5/6, at least 50% normal load, at most 5 mN transverse force, support utilization at most one, parked friction reserve at safety factor 1.5, unpowered endpoint stability and swept circular base clearance. A positive screen says nothing about final accuracy. Margins near 6 mN reflect the objective cap.
- The [audit](../simulation/audit.py) checks current changes, simultaneous channel counts across adjacent samples, current bounds, power and release. It estimates residual work assuming motion along the prescribed line. With kinetic friction 0.08, sliding surplus equals restart surplus plus 0.04 times mover normal force. Substitute the lowest normalized load on any piece for a conservative estimate and integrate by trapezoids. This is a sampled diagnostic conditional on sliding along the path. It is not a rigorous bound between samples.

## Occupancy fixtures

Coordinates are millimeters relative to the original departure square. Reverse runs traverse the same fixture backward. Except in the nominal opening, start the mover 2 mm behind its nominal position in the travel frame. Require the original landing point. These are mechanical stress cases and do not imply legal chess sequences.

| Fixture | Occupancy |
|---|---|
| opening | All 32 starting pieces, E2 to E3 and return |
| file | Same position with D2 shifted by (+2,+1) and F2 by (0,−2) |
| flank | Five parked pieces beside a straight file, including a shifted pawn at (−48,1) |
| gate | Diagonal queen beside a pawn at (48,1), knight at (0,50) and three more pieces |
| narrow | Diagonal queen passing a king at (48,2) and queen at (2,48) with four other pieces |

## Reproduction

Follow the [root commands](../README.md). Join each summary to its trace by case within that dataset. The sites_mm column lists the x,y coordinates corresponding to the space-separated currents in amperes. In the traces, fraction runs from zero to one, restart, lateral and park use mN, power uses W, and normal and support are ratios. Negative restart during release is allowed. Origin indices select the two-by-two winding depth pattern. Bridge selects moving steering. The archived opening and earlier geometry results remain comparisons using their original winding assumptions.
