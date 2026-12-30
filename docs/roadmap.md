# Engineering roadmap

Stockhuman needs a decision about the smallest worthwhile experiment. Further tuning of a perfect virtual board cannot establish real friction, winding quality or manufacturing cost. Use the [system architecture decision](decision-2026-12-29-system.md) and [quantitative review](system-evidence.md) for the current baseline.

**Current disposition · [M3.11 cost review](cost-architecture.md).** The numerical shortlist is complete. Prioritize a shared fixture for wire and PCB force comparison. Independent pricing review, equipment availability and owner authorization remain open. The evidence supports planning a material and single-winding experiment. Full-board feasibility is unproven. No physical work, procurement or fabrication is released. Earlier A–D and sensing queues are evidence history. They no longer determine execution order.

## Milestones and decisions

| Milestone | Evidence or next action | Exit decision |
|---|---|---|
| M0 · Baseline | [Original model and interfaces](interfaces.md) reviewed | Retain the original as a comparison |
| M1 · Authority and construction | [Finite magnets](geometry.md), [pieces](pieces.md), [handoff](handoff.md), [spacing](decision-2026-12-29-review.md), [gap](decision-2026-12-29-integration.md) and [coupon targets](../results/system_coupon.csv) screened | Enough to specify the first discriminating measurements. Larger-gap launch and manufacturing remain open |
| M2 · Motion and play | [Adaptive control](adaptive.md), [planner](sequences.md), [observer](sensing-review.md), [sensitivity](control-review.md) and [terminal games](../results/game_review.csv) screened | Full rim clears three ideal games. Zero of three standard full-rim motion attempts finish. Hold performance claims |
| M3 · System feasibility | Bound cost, switches, thermal duty, packaging and release scope together. Apply the gates below | Stop broad numerical sweeps. Prepare only the next decision. No full-board release |
| M3.11 · Cost-constrained architecture optimization | [Owner flexibility](owner-decisions.md), [baseline reconciliation](../results/value_audit.csv) and [cost model](cost-model.md) | Shifted wire leads for experiments. Shifted PCB remains the control. No demonstrated $500 volume BOM or tenfold saving |
| M4 · Materials | After approval, measure friction, gap, magnetic variation and passive interaction. Refit and verify on held-out samples | Stop if no plausible force and tolerance overlap. Otherwise review a single winding |
| M5 · Electromagnetic demonstration | After separate approval, measure one restrained winding. Only then consider overlapping handoff and neighboring pieces | Correlate force, current, stability, heat and shutdown before increasing area |
| M6 · Representative module | Demonstrate a 50 mm move, crowded diagonal, feedback while switching, seams, faults and repeatability with actual electronics | Require measured performance, representative routing, packaging and quotes before considering a full array |
| M7 · Product validation | Full inventory, manual handling, terminal games, reset, cordless endurance, sound, service and environmental tests | Report unassisted and recovered outcomes separately. Release only a verified operating envelope |

## Spending gates · COST-2

Compare each incremental cash estimate against $50–150 initial, $150–300 small demonstrator, $300–600 partial and $800–1,500 personal. Reconcile [cumulative cost](../results/value_path.csv) and review a $250–500 production parts target separately. Before each gate require an inventory, actual landed cap, explicit approval and the preceding evidence. Revisit the owner decision if a compromise changes play.

## Computational exit criteria

A numerical study can close with a negative result. An experiment gate answers whether a small test is worth funding. It does not waive the [product requirements](../specifications.md).

| Gate | Required evidence and stop rule | Current result |
|---|---|---|
| C1 · Material measurement | Reproducible force and friction bounds at both gaps, defined geometry, measurable uncertainty and itemized incremental budget. If even the optimistic force bound is negative everywhere, revise geometry first | Screen complete. Material measurements have decision value. Owner approval pending |
| C2 · One winding | Feed M4 measurements back into the model. Verify a plausible force window, a dimensioned wire spiral or quoted two-sided winding with known spacing and explicit return, metrology resolution, test limits, independent protection and a capped budget. Recalculate any changed stack | Open. No physical inputs, validated instrument list, accepted stack or quote |
| C3 · Handoff patch | Use observed bounds to show positive launch margin in both directions, SEL-2 and STB-1 at rest and in motion, with realistic supply, driver loss, depth and tolerance. Require zero unresolved winding or feed clearance violations in the patch and a documented fault path | Blocked by unknown force correlation and the 3.2 mm failure. Do not scale on a nominal pass |
| C4 · Integrated module | Verify routing and simultaneous channel assignment on an actual repeating cell. Include bank conflicts, bus deadlines, thermal limits, background sensing, post-trip drift and event reconciliation. Validate measured inputs on unseen cases. Test ≥100 trials per declared condition per direction against MOV-1 and every hard constraint | Blocked. Timing and cost comparisons only |
| C5 · Full-board consideration | Require geometry for capacity, capture, castling, promotion, undo and reset. Demonstrate end-to-end simulation with calibrated sensors, supply and persistent state on the three stress games plus independent 80/120-ply workloads. Require zero unhandled faults or silent state changes, two games including resets, 4 h minimum, credible passive heat paths, owner cost ceiling and comparable quotes | Blocked by selectivity, unverified assembly, thermal and game coverage. M6 measurements and explicit approval still required |

## Work in value order

1. **Bound the first expenditure.** Use the [bench plan](../experiments/README.md), [run sheet](../experiments/run-template.md) and [itemized allowances](../results/system_prototype.csv). Identify borrowable instruments, exact construction assumptions and acceptance limits before requesting material or coupon approval. Seek external quotes only with permission.
2. **Resolve the construction fork.** Measure spiral thickness, return crossing and repeatability before comparing modular wire assembly with a shifted PCB control. Reopen CAD-level repeat-cell routing once process rules, return paths and a cost ceiling exist. Reject simple rectangular cuts through active copper.
3. **Use calibration to decide scaling.** Test light and heavy movers, asymmetric neighbors, switch isolation and safe stop on a small patch. Prioritize repeated SEL-2 and support failures. Retain individual timestep anomalies as regressions. Investigate them further only if they change a release decision.
4. **Integrate only surviving candidates.** Carry 12.5 and 16.67 mm sensing, local scan scheduling, controller effort, 25/30 mm stack budgets and battery placement through measured power and thermal tests. Compare [cost bands](../results/system_cost.csv) with actual yield and service access.
5. **Prove a game before polishing play.** Extend inventory and recovery using verified primitives. Measure physical leg, committed ply, complete game, assisted completion and reset separately. Defer Stockfish integration, voice, gameplay styling and extra viewer modes until they address a milestone decision.

## Evidence maintenance

Use [Motion Lab](replay.md) in Experience and Engineering. Keep existing paired views, event jumps, Sensing and Power lab. Add measured overlays only when matching bench traces exist. No new panels for cost tables or parameter sweeps. Preserve historical run IDs. Run the [automated workflow](../CONTRIBUTING.md) and update [risks](risks.md) and decisions when evidence changes. The [earlier milestone detail](https://github.com/howl0893/stockhuman/blob/b0374b9/docs/roadmap.md) remains available for traceability.
