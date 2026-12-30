# M1–M3 · Winding clearance, castling routes and supply transients

A layout can move a queen and still fail on castling or lose power at launch. This review compares three independent failure mechanisms for planners and simulation contributors. All evidence comes from Python simulations. No build release.

## Decision

Carry 670 sites and the 0.51 and 0.54 mm winding options into further tests. Retain 616 and 784 controls. Keep the 500 mm continuous top, 400 mm playing area and conceptual 25 mm envelope. No capacitor, pack, winding or board topology is selected. Revisit when matched routes, independent positions, tolerance stacks and physical package budgets are available.

## M1 · ELE-1, SEL-2 and TOL-1

[Winding geometry](../results/turn_spacing.csv) uses the existing spiral and two feeds. Minimum requested turn pitch determines integer turns per face, spread evenly over the available radial span. A hypothetical 20% trace width increase from 0.30 to 0.36 mm consumes 0.06 mm of inter-turn allowance beyond the 0.15 mm gap. This is a margin stress only. Motion uses nominal copper width and the existing inductance assumption. Samples cover 25 and 16.67 mm actuator grids. The table shows the latter.

| Requested pitch (mm) | Turns | Stressed turn margin (mm) | Queen passes | Mean copper J per attempt |
|---|---:|---:|---:|---:|
| 0.475 | 24 | −0.0326 | 23/24 | 2.433 |
| 0.510 | 22 | +0.0108 | 24/24 | 2.560 |
| 0.540 | 21 | +0.0356 | 24/24 | 2.629 |
| 0.580 | 19 | +0.0930 | 24/24 | 2.927 |

[Paired narrow queen cases](../results/spacing_motion.csv) use 12 draws (seed 382), both directions, 18–25 g, ±0.8 mm offset, variable friction, alternating 2.7/3.2 mm gaps, 4 ms jitter and 5% misses. The baseline miss was SEL-2. These correlated trials cannot establish MOV-1. The turn check samples the top spiral and assumes a mirrored return. Routing, etch distributions, pads, via escape and seams still need a full layout check.

[Direct wire comparison](../results/directional.csv) checks 12 azimuths at nine radii on winding pairs 0 and 3 against the radial force lookup. Peak sampled XY discrepancy was below 0.059 mN/A across pitches. The comparison includes discretization (144 vs 96 segments per turn), feed geometry and an assumed local closure. It excludes common returns, mutual inductance, battery backing and arbitrary offsets. Recheck narrow reserve events with the full directional model.

## M2 · GAME-1, SEL-2 and MOV-1

[Per-ply results](../results/perimeter_trials.csv) use a legal 40-ply Ruy López line, seeds 42 and 43, 20% initial charge, regulated supply without the transient option, 2 ms jitter, 2% misses, nine outputs and persistent physical state. The planner favors small blockers, recenters returns and allows direct storage. Each row reports cumulative copper energy, pack depletion and the hottest winding at the end of that attempt.

| Coverage | Pitch (mm) | Confirmed plies by seed | Last result |
|---|---:|---|---|
| Side strips, 616 | 0.475 | 8, 8 | SEL-2 on O-O |
| Side strips plus lanes, 670 | 0.475 | 40, 40 | 120.9 / 123.2 J |
| Same 670 | 0.510 | 40, 40 | 125.5 / 129.7 J |
| Same 670 | 0.540 | 40, 40 | 131.4 / 131.7 J |
| Full rim, 784 | 0.475 | 38, 38 | SEL-2 on dxc5 |

The extra 54 sites cover x = 225–375 mm outside the two home ranks relative to A1. Off-rank waypoints use x = 250–350 mm. Segments beyond a 2 mm endpoint band must remain over the extension. Storage remains on the sides. This removes 114 sites versus a full rim (14.5%). Cost savings cannot be inferred directly. Planner routes and parking choices change along with site availability. Replay identical trajectories on the full rim and check queenside castling, reverse paths, capture access and resets before attributing failures to hardware. A stopped reserve check does not imply visible displacement. No complete game was tested.

## M3 · PWR-1 and ELE-1

[Transient sweep](../results/transient.csv) couples a precharged output capacitor to the RL drive. At each step the starting rail is sqrt(2E/C). A unidirectional source targets downstream load plus recharge of the energy deficit over 1 ms, capped by available pack power times estimated efficiency. Integrate the first-order response over the held step, clipping excess at full charge. The capacitor gains delivered joules minus downstream joules. No regeneration into the pack. Reject a predicted endpoint below 90% of 10.5 V before committing the step. The threshold and response are trial assumptions.

At 20% charge a 220 µF buffer tripped on both supply models. At 1,000 µF only the nominal 11.1 V model passed. At 4,700 µF both passed. The weaker 3.7 V case also changes resistance and current limits. At 0.25 ms the minimum accepted rails with 4,700 µF were 10.394 and 9.675 V. All 18 cases kept the same classifications within each 1, 0.5 and 0.25 ms group. Accepted-step energy imbalance stayed below 1e−10 J. Passing endpoint errors changed from 1.51 to 1.67 mm across refinement. Keep numerical uncertainty open.

This is one 22 g narrow queen transfer with a modeled common converted bus, a cold source response, downstream-load efficiency proxy and free initial precharge. Compare final capacitor energy as well as pack depletion. Startup cost, ESR, ripple, converter stability, fault coast, repeated pulses, actual packaging and thermal integration remain unresolved. Test those before treating added capacitance as feasible in the thin enclosure.

## Reproduce

Use the [Python environment](../README.md) from the project root. These commands regenerate tables, four replays and the standalone viewer. The perimeter comparison runs four workers.

```sh
python -m simulation.winding_review
python -m simulation.motion.perimeter
python -m simulation.power.transient
python -m simulation.motion.review
python -m simulation.motion.bundle
python -m unittest discover
```
