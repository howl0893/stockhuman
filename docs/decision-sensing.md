# Engineering decision · preserve an absolute reference during sensing research

**Status · provisional M1–M3 simulation policy.** No hardware release.

The board must know when it cannot safely move. The [sensing investigation](sensing.md) finds a structural ambiguity at rest for passive windings. The [active interrogation sweep](../results/sense_active.csv) cannot establish the response of the actual piece material. Dedicated probes remain a candidate. We have no evidence that one channel per square can support closed-loop braking across this geometry.

## Decision

- Carry 16.67 mm and 25 mm analog field grids into the next comparison. Use 12.5 mm for reference, 50 mm for wake and centered occupancy research, and passive pickup for a negative control. Retain the same motion and parked-piece limits. Changing which sensor sites are read reduces active power without reducing installed count.
- Reconsider hybrid if it materially reduces installed grid density or improves worst-case braking after switch interference and routing are included. On one paired trajectory the velocity improvement at 25 mm was about 6%. The extra taps have yet to justify their cost.
- Advance winding-only active sensing if a material and circuit model separates empty, displaced and lifted targets under credible drift, with timely scans and adequate force duty. Revisit resonant tags if unique identity after power loss proves essential. Keep unresolved identity explicit.
- Withhold automatic restart. Require independent rest, occupancy and identity checks and a fresh route from actual positions. A new fit after a fault only proves that the filter accepted data.

## Follow-up decision · rolling scans

The [576 motion trials and active interrogation screen](sensing-review.md) justify taking 16.67 mm forward alongside the dense reference. Keep 25 mm as a failure comparison. Require timestamped current subtraction, independent validation of adaptive fit latency and explicit handling of accepted wrong positions. Retain active coils for centered inventory research only. The displacement and phase screens leave unknown-board recovery open.

## Next decision

Diagnose stalls and selectivity on held-out paths and test under realistic readout deadlines. Include placements away from probe centers, neighboring drift, stalled launches and recovery from power loss. Report false acceptance, unavailable time and missed manual events alongside error and motion success. Include the readout and awake duty in cost and energy models. Reject any simplification that breaks [SEN-1 through SEN-5](../specifications.md) or hides an existing failure. No purchases or layout commitments follow from this screen.
