# Engineering risks and assumptions

**Current priorities.** [M3.11](cost-architecture.md) adds winding repeatability, interrupted restart and cost validation to the release blockers. The [system decision](decision-2026-12-29-system.md) ranks real force margin, winding construction and driver losses ahead of individual solver failures. Hold full-board spending.

Use this register to decide which simulations are credible for a design review. Every row is open. The project has no hardware measurements. [First paired screens](decision-2026-12-29-feasibility.md) cover route selection, a combined load failure and height sensitivity. Update evidence and retirement criteria with each decision.

[Integration update](decision-2026-12-29-integration.md) leaves four specific failures open. Assisted launch still stalls at 3.2 mm, a tracking outage can leave the piece between squares, capture ranking can shift the interference failure to the next turn, and straight tile cuts intersect winding copper.

| Risk / requirements | Working assumption or failure | Evidence needed to retire |
|---|---|---|
| Wound assembly · COST-2 TOL-1 | Inner return, insulation and tails may consume the gap or manual time saving | Time ten windings, check every return and compare worst stack to held-out force data and PCB quote |
| Offset launch · MOV-1 CTL-1 | Positive center launches can hide unrecoverable stops and reduced edge reach | Demonstrate controlled stop, safe replan and return at weak locations, including rim |
| Cost transfer · ELE-1 SEN-2 | Shared terminal and analog multiplexing can increase loss, ghost currents and false fixes | Instrument fault and timing tests on a bank, require equivalent closed-loop performance and rated hot margins |
| Underpricing · COST-1/2 | Donated labor, unpriced jigs and optimistic yield mask real cost | Independently review landed BOM, spares, tooling amortization and timed rework before scaling |
| Numerical sensitivity · MOV-1 | [Seed 1003](control-review.md) passes at 0.25 ms but fails at 0.125 and 0.0625 ms | Identify first divergent decision and verify motion across refinements before counting borderline passes |
| Background polling · SEN-2/5, IDLE-1 | [Local-window estimates](control-review.md) assume 1% background duty with up to 100 ms between observations | Measure missed-event rate, address overhead, processing time and power under window transitions |
| Rolling scans · SEN-3, MOV-1, SEL-2 | [Held-out motion](sensing-review.md) includes stalls without timeout and 82 accepted errors over 2 mm at 25 mm with adaptive fitting | Compare failures with ideal feedback. Verify ambiguity gates, current timestamps and solver deadlines before reducing density |
| Active inventory · SEN-1, SEN-5 | [Dual-frequency sweep](../results/sense_cold.csv) sensitive to offset, temperature and phase. Conductive backing alters contrast | Verify off-axis response, driver loads and analog calibration against displacement and storage conditions |
| Cold start · SEN-1/2 | [Sparse scans](sensing.md) miss displaced magnets. A slide can resemble lift. Identity is unknown | Reconcile ambiguous layouts, detect concurrent changes and verify manual events at wake duty |
| False confidence · SEN-3/4 | A low residual can accompany wrong XY. Shared models and synchronized currents mask errors | Independent magnet variation, scan skew, wrong-fix and loss injection with verified rest and position before re-enable |
| Winding reuse · SEN-5, ELE-1 | Idle ports see switching pickup. Active contrast and isolation are unknown | Bound target impedance, settling, analog dynamic range and routing. Include thermal drift and conductive backing |
| Sensing · CTL-1, IDLE-1 | [Timing study](cordless.md) assumes a known initial fix. 16 ms sampling plus 16 ms delay passed 4/16 | Demonstrate field rejection, accurate acquisition and closed-loop operation with delayed, biased and missing readings |
| Gap · MECH-1, TOL-1 | [Stack](enclosure.md) leaves 0.5 mm above 2.2 mm finish and wood at nominal gap | Bound copper depth, glide, recess and local flatness. Recheck across seams and measured wear |
| Routing · ELE-1 | [Spacing screen](decision-2026-12-29-review.md) omits board-level escape and switch topology | Feasible returns and signed concurrent connectivity under hot resistance, coupling and registration variation |
| Selectivity · SEL-1/2, MOV-1, STB-1 | [Three terminal games](../results/game_review.csv) all stop on parked reserve with standard control. The heavy-piece boost fails light-pawn support | Extend matched plans, check convergence, extreme masses, friction and independent validation cases |
| Storage · PLAN-1, GAME-1 | All three stress games need more than 16 capture slots. Full-rim geometry clears all three | Demonstrate high capture counts, recovery, promotion policy, undo and reset or document assistance |
| Supply · PWR-1/2, THM-1/2 | Precharged buffer, assumed response, no fault coast | Compare repeated pulses, protection, independent heating bounds and post-trip state |
| Product · BAT-1/2, FORM-1, PACK-1, ACT-1 | [Duty estimates](cordless.md), zero spare depth at 25 mm, sound unmeasured | Integrated workload and packaging review, service and acoustic tests after authorization |
| Construction · SYS-1 | [Winding footprint](system-evidence.md) exceeds a reference assembly line short dimension. Straight cuts interrupt coils | Supplier-supported assembly process, feed and probe escape and accepted repeat-cell DRC |
| Driver loss · ELE-1, THM-1 | [Banked conduction](../results/system_network.csv) exceeds earlier peak driver allowance | Signed current trace, switch isolation, heat and short-circuit response on a representative module |
| Cost · COST-1 | [Budget](system-evidence.md) includes provisional yield, assembly, electronics and material allowances | Quote equivalent builds, identify instrumentation gaps, agree ceiling and include nonrecurring costs |
