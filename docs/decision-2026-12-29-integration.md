# Integrated feasibility review · breakaway, feedback and construction

Can a heavy queen start off center under the same electrical limits, and can a magnetic tracker control the resulting motion? The [earlier screen](decision-2026-12-29-feasibility.md) found a reproducible stall. The new policies are opt-in. Preserve the baseline for paired comparisons. No hardware milestone is released.

## MOV-1, SEL-2 and TOL-1 · starting from rest

The [80 launch trials](../results/breakaway.csv) use a 28 g queen, friction coefficients 0.16/0.098, 0.51 mm winding pitch, 20% initial charge, 2 ms jitter, 2% misses and the existing watchdog. Each cell below crosses seeds 42, 43 and 71 with both directions and ±0.75 mm lateral offset. The supply is regulated with no finite output buffer in these trials.

| Simulated policy at 1 ms | 2.7 mm gap | 3.2 mm gap |
|---|---:|---:|
| Previous adaptive | 1/12 | 0/12 |
| Launch assist | 12/12 | 0/12 |
| Launch assist with nine fixed banks | 12/12 | 0/12 |

After 24 ms of low estimated speed with positive demand and over 6 mm remaining, prioritize the magnitude of projected force plus 0.16 times upward force. Bias the heading toward the centerline, clamp individual outputs to 1.5 A and redistribute the unused 17 W cold-resistance budget. The ordinary tracking solver resumes when the trigger clears. The boost bypasses its neighbor penalty. Continue checking all neighbors, contact, energy and endpoint conditions throughout. Temperature can raise actual copper power above the request budget. The 20 W monitor remains in place.

All eight finer runs (0.5 and 0.25 ms, seed 42, 2.7 mm, independent outputs) retained passing classifications. This is a tuned stress fixture. Test independent masses, misalignment, neighboring positions, thermal states and transient supply before changing the default.

### Is the larger gap impossible?

The [static upper bound](../results/authority.csv) relaxes timing, sensing, torque, bank assignment and selectivity. For each of 720 headings, scale the horizontal projection by sec(π/720) to cover angular discretization. Add friction relief from lift, choose the nine largest absolute coefficients in the local candidate set, then allocate the ideal current norm under the power and per-output limits. Include the parked magnets' resultant and subtract static friction under gravity.

At 3.2 mm and 17 W the optimistic margins are +6.74 to +9.29 mN. A positive upper bound cannot prove feasible motion. At 5 mm all four margins are negative at 17 W. Under these assumptions even unrestricted heading choice would fail there. Next compare constrained force directions and slower current transitions at 3.2 mm. Preserve the nominal and +0.5 mm requirement.

## CTL-1 and IDLE-1 · magnetic feedback

[42 trials](../results/feedback.csv) feed delayed estimates back into the controller. Each condition has three seeds in both directions at +0.75 mm and 2.7 mm gap. The tracker uses a local Bz grid below the windings, nominal 12.5 mm pitch, 8 ms sampling and nominal 8 ms delay. It synthesizes readings from the actual piece positions and present coil currents. The estimator receives compensated, unclipped readings, a nominal start and the initial parked background. It uses the existing finite magnet model, 0.025 mT RMS noise and 95% coil subtraction. Position and velocity truth are excluded from controller inputs. The height fit searches ±0.4 mm in 0.05 mm steps around an initial +0.25 mm bias.

| Condition | Passed | Interpretation |
|---|---:|---|
| Calibrated, ±100 mT | 6/6 | Accepted-sample position error p95 ranged from 0.26 to 0.41 mm |
| Fixed height bias | 0/6 | Residual gate rejected acquisition and drive stayed off |
| Mask clipped probes at ±25 mT | 6/6 | Remaining observations sufficed on this path |
| 16.67 mm pitch | 6/6 | Larger fit errors than the denser reference |
| 16 ms interruption | 6/6 | Extrapolation tolerated this timing |
| 80 ms interruption | 0/6 | All six inhibited drive and later acquired a new position |
| Calibrated with nine banks | 6/6 | Connectivity screen only |

Reject fits with fewer than six usable readings, RMS residual ≥0.10 mT or a step ≥3.9 mm from the fit seed. Wait for the first delivered fix. Latch zero command when age exceeds nominal latency plus jitter allowance plus three sampling intervals. Continue integrating current decay and travel. After loss, seed the fit near the strongest remaining reading. Reacquisition does not re-enable drive or commit a chess move. Verify identity and rest before any future recovery policy.

The same ideal field geometry generates and fits observations. Grid-aligned calibration, known parked background, no switching ripple, no scan skew and a single identified mover are optimistic. Fit p95 excludes rejected readings and delivery delay. Validate tracking near real seams, with perturbed magnets, off-grid calibration, multiple possible movers and a separately timed acquisition model.

## PLAN-1 and GAME-1 · capture forecasts

The [storage study](../results/storage_rank.csv) compares the direct candidate and up to three nearby feasible routes. Simulate the entire capture on independent copies of current state using forecast seed 1701. Reject predicted failures. Rank by minimum SEL-2 reserve capped at 2 mN, then copper energy and leg count. This experimental cap limits how much energy the planner spends chasing surplus margin.

The full rim advanced from [38/40 on both seeds](../results/matched.csv) to 39/40 and 40/40. Seed 42 now failed SEL-2 on the subsequent Nf8. All three shorter seed-71 opening prefixes passed both policies. The forecast sees current simulated state and cannot guarantee subsequent moves. Compare multiple forecast seeds and next-move access before adopting this policy.

## ELE-1 and MECH-1 · switching, routing and flatness

The bank screen assigns sites by the pair of grid indices modulo three. Each bank owns one signed output. Only one site per bank can be requested, and switching waits for residual current to decay. Nine isolated two-wire buses would require 18 shared power conductors plus local selection, control and protection. A dedicated pair per site would require 1,340 winding leads on the 670-site option. These are connectivity counts. Switch drops, dead time, fault isolation, bus coupling, local fan-out and routing layers remain open.

[Seam intersections](../results/seams.csv) use winding copper and terminal extents at the central x or y cut through the board. On the 670-site layout, 44 windings cross the x cut and 56 cross the y cut. Both turn pitches give the same counts. A simple cut through an intact periodic array would interrupt copper. Compare staggered layer boundaries and an unbroken winding assembly before assuming rectangular tiles. This check excludes return escapes and fabrication keepouts.

[Stiffness requirements](../results/stiffness.csv) model an isolated simply supported 50 mm strip under its share of 3.29 kg uniformly spread across 500 × 500 mm, plus an optional centered 5 N force. For span L, line load q and point force P, required EI is (5qL⁴/384 + PL³/48) divided by allowed deflection in SI units. At 0.25 mm allowance and 5 N, increasing span from 125 to 250 mm raises required EI from 0.90 to 7.82 N·m². These are sensitivity targets. A bonded plate distributes load differently. Only differential deformation changes magnetic separation. Measure local flatness, warp, humidity and support compliance after release.

## Reproduce

Use the [Python environment](../README.md). Run from the root. Studies use up to three workers. Compare results before refreshing the [manifest](../results/review_manifest.json).

```sh
python -m simulation.motion.launch
python -m simulation.motion.authority
python -m simulation.motion.feedback_study
python -m simulation.motion.storage_study
python -m simulation.construction
python -m simulation.motion.sequence ranked.json --opening 'Sicilian Defense' --rank-storage --small-first --recenter --battery-wh 40 --soc 0.2
python -m unittest discover
python -m simulation.motion.bundle
python -m simulation.evidence --check
```

The CLI example uses default timing. The study module applies the jitter and missing-read assumptions. The magnetic tracker is limited to isolated adaptive runs. Capture forecasts use sampled position feedback.
