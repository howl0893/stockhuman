# Where sensing changes motion and power

The [rolling scan study](sensing-review.md) left four held-out failures on the two stronger grids. We need to distinguish lack of actuator authority from feedback errors and numerical sensitivity. A separate power screen asks whether these sensor densities can fit cordless operation.

## M2 · Counterfactual diagnosis

[60 paired replays](../results/sense_diagnosis.csv) keep launch, trajectory, signed offset, load, power limits and sample schedule. Repeat each with 1, 0.5 and 0.25 ms mechanical steps. The acquisition clock stays at 1 ms precision. Compare the magnetic observer with exact XY, velocity or both substituted at scan end **after** fitting and rejection but **before** normal delivery. An additional ideal run bypasses sensing and delay. Only the original magnetic condition represents candidate feedback. The other four are diagnostic controls. Motion changes can change later readings, rejection and trip timing.

| Seed | Magnetic result at 1 / 0.5 / 0.25 ms | Exact XY only | Exact velocity only | Both delayed or ideal |
|---|---|---|---|---|
| 1001 · 12.5 mm | Tracking loss at all three steps | All pass | All pass | All pass |
| 811 · 16.67 mm | Never starts at any step | All pass | All pass | All pass |
| 977 · 16.67 mm | Parked reserve violated at all steps | All pass | All pass | All pass |
| 1003 · 16.67 mm | Stall / stall / pass | All pass | Never starts | All pass |

[Two additional refinements](../results/sense_refine.csv) for 1003 both fail. Endpoint error in order of decreasing timestep is 4.26, 4.29, 1.15, 4.23 and 4.26 mm down to 0.0625 ms. Preserve this as an unresolved threshold-sensitive failure. The isolated 0.25 ms pass cannot establish convergence. Next record the first divergent command and test whether discontinuous current selection, stick-slip or the endpoint latch dominates.

For 977, even sub-millimeter final error cannot override the parked reserve violation. For 811, velocity remains zero throughout the original run. For 1003, true velocity combined with an estimated position changes the launch decision. A single intervention cannot isolate every cause in a nonlinear feedback loop. No evidence here supports relaxing the limits or increasing available power.

## M3 · Readout and cordless operation

[36 workload estimates](../results/sense_readout.csv) change only the sensing demand in the [cordless workload](cordless.md). Use 20, 40 and 60 Wh, hybrid compute, two reduced 80-ply games plus resets, seeds 12 and 13. Human play includes manually moved human pieces. Demonstrations automate both sides. The table shows mean battery power. The last column gives equivalent parallel foreground and background links under a bandwidth assumption.

| 40 Wh case | Human W | Demo W | Links |
|---|---:|---:|---:|
| 12.5 mm continuously active | 12.19 | 14.15 | 14 |
| 12.5 mm local window | 0.90 | 3.44 | 3 |
| 16.67 mm continuously active | 7.27 | 9.23 | 8 |
| 16.67 mm local window | 0.80 | 3.13 | 2 |
| 25 mm continuously active | 3.74 | 5.69 | 4 |
| 25 mm local window | 0.72 | 2.89 | 2 |

The 16.67 mm window keeps 100 points active throughout motion and polls the remaining 684 for 1 ms each per 100 ms. Outside motion it polls every point on that slower schedule. Apply the [assumed active and sleep currents](sensing.md) at 3.3 V. This gives 0.813 W active and 0.062 W idle versus the previous 0.48 and 0.09 W allowances. The global comparator keeps all points active in either state. The window reduces mean human-play power much more than moving from 16.67 to 25 mm within that policy.

Budget 40 bits per point, 1 Mbit/s per link at 80% utilization and five 1 ms slots each scan. A link has capacity for 20 points per slot. Round up foreground demand for the largest bank and allocate background bandwidth separately. The 16.67 mm window consumes all budgeted foreground slot capacity on one link. The background can miss events lasting less than 100 ms and a moving observer may leave its assigned window. Conversion synchronization, wake settling, addressing, processing, additional bus power, collision handling and deadline compliance remain open. Do not assume one link can address all sensors electrically.

The CSV projects mean power over four and eight hours only for completed pairs. It does not simulate discharge to cutoff for that duration. It excludes added compute cost of adaptive fitting and changes in travel caused by the sensor. These results support prioritizing duty scheduling before further grid thinning. Preserve global surveillance and inhibition while testing slower background scans.

## Reproduce

From the [project environment](../README.md#run-python-experiments) run the following commands.

```sh
python -m simulation.motion.diagnose
python -m simulation.power.readout
python -m unittest discover
python -m simulation.evidence --check
```
