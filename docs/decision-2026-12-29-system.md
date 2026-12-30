# Preliminary system architecture · 2026-12-29

**Decision · hold full-board investment.** A single stationary coil is a credible calibration experiment. Autonomous gameplay, repeatable selectivity and a producible board remain unproved. Move from broad simulation sweeps to decisions that can eliminate an architecture, bound a budget or define a discriminating measurement. This replaces the execution order in earlier sensing decisions. [Evidence and costs](system-evidence.md) · [Roadmap](roadmap.md) · [Validation plan](../experiments/README.md).

## Proposed reference and alternatives

The reference is a common basis for comparisons. The subsystems have never passed as an integrated implementation.

| Boundary | Reference for the next review | Credible alternative and condition for changing |
|---|---|---|
| Surface and piece | 500 mm continuous footprint, 50 mm squares, compact low-mass carriers with axial 10 × 2 mm magnets. Measure actual friction, support radius and mass. Carry 2.7 and 3.2 mm gaps | Recess or thinner finish only after flatness and wear checks. Larger pieces require new clearance and torque evidence |
| Magnetics | 16.67 mm pitch, 0.51 mm turn pitch, four depth families of mirrored pairs. Full rim of 784 sites for autonomous inventory. Up to nine active signed channels | 0.54 mm turn pitch for extra clearance. Keep 670 sites for assisted use. Four-layer compact windings failed the earlier [motion screen](architecture.md). Reopen only with changed geometry |
| Construction | Uninterrupted passive winding area plus distributed smaller electronics modules. Verify vertical feed escape, dielectric stack and connector height before adopting | Qualified large-format integrated assembly, staggered layer seams or separately wound coils if escape fails. Separate coils require new overlap, repeatability and cost analysis |
| Drive | Use independent closed-loop signed channels on the smallest test patch to isolate magnetic performance. Price independent bridges as the control for full scale | Nine fixed banks only after conflict, bidirectional isolation, decay, off-state and loss tests. The apparent bridge saving adds thousands of switches |
| Localization | Independent external measurement for early tests. Product candidate uses 16.67 mm absolute field sensing below copper, synchronized current subtraction, adaptive local fit and background surveillance | 12.5 mm reference. Retain active coil interrogation for inventory only. Passive pickup cannot detect static occupancy. Do not rely on 25 mm to confirm arrival |
| Power and form | External controlled bench power first. Carry 40 Wh as an energy calculation point, regulated rail, passive cooling, local controller plus sleeping offline compute. Use 30 mm as a working packaging envelope with 25 mm preferred | Retain 20–60 Wh, perimeter and under-array placement, 35 mm sensitivity and battery-free diagnostic operation. No pack specification or charge path released |
| Gameplay | Legal state and physical inventory are distinct. Store victim first, restore blockers, verify every rest and commit only after reconciliation. Retain stable IDs and measured residual positions | Explicit assistance for blocked paths or promotion until reserve inventory works. A game requiring assistance counts separately. Revisit storage shape if the rim cannot remain accessible |

## Integration contract

The chess backend proposes a legal ply. The planner reserves identities, path, storage and recovery space. The estimator supplies timestamped positions, velocity, validity and age to the motion controller. The power supervisor limits simultaneous currents and thermal duty. Local drivers return actual currents, temperatures and faults. An independent inhibit overrides commands. A stopped, verified inventory advances the logical record. On ambiguity, inhibit, retain the last confirmed position and partial physical history, then reconcile before replanning. Simulation truth belongs to scoring and explicitly marked diagnostic controls. A display or chess process cannot own the protection loop.

The budget is provisional. Carry the [reviewed timing and sensor power](control-review.md) alongside measured bridge losses when available. The earlier 17 W cold copper screen excludes distribution and cannot be treated as battery demand. Include winding, rail, protected pack, processor, surface and driver hot spots before claiming silent cordless operation. The [25 mm envelope](enclosure.md) has zero unallocated depth, and only 0.5 mm remains above the 2.2 mm top within the nominal gap. More underside volume cannot fix excess thickness above copper.

## What can change the decision?

| Major question | Evidence that computation can supply | Evidence that must come from outside the model |
|---|---|---|
| Authority and selectivity | [12/12 nominal and 0/12 larger-gap launches](decision-2026-12-29-integration.md), force bounds, clearance and opposing force requirements. Reject any measured stack with negative optimistic authority | Friction tails, actual magnet strength and centering, coil force and normal load, torque, passive attraction or repulsion and neighboring slip |
| PCB and winding | Copper envelopes, seam crossings, return-aware repeat cell, net and clearance checks against a stated process | Supplier stack acceptance, registration, yield, delivered resistance and warpage |
| Drive | Channel conflict, switch count, I²R and voltage bounds. Simulate faults against a concrete topology only | Current ripple, isolation, decay, EMI, hot path resistance and real protection latency |
| Sensing | [Grid comparison](sensing-review.md), observability and timing budgets eliminate weak options | Signal floor under switching, real calibration, wake and identity ambiguity, independent optical error |
| Power and packaging | Exclude stacks and schedules exceeding energy, volume or stiffness limits | Heat paths, safe limits, battery construction and field interaction, surface temperature, audible switching and sliding, humidity and durability |
| Cost | Count sites, joints, layer area, parts, yield and sensitivity. Stop if the optimistic case exceeds an agreed ceiling | Comparable quotes on the same drawing, test time, assembly loss, rework and service cost |
| Complete game | [Terminal workloads](system-evidence.md) expose capacity limits and repeated reserve failure. Separate legal completion, route feasibility and simulated motion | Play, error handling, setup, reset, capture access and noise on a representative assembly |

**Reconsider** if the calibrated single-site force cannot support a feasible multi-site path, the full-rim interconnect cannot be routed, or cost exceeds the owner's ceiling. Preserve the wooden, quiet experience as the objective. Record an explicit scope decision before accepting manual capture, a thicker enclosure or a different actuation mechanism.
