# Engineering roadmap

The project can fail through poor launch, excessive drift, impossible routing or weak stopping control. Resolve these risks with inexpensive numerical experiments before committing to a build. Each milestone ends in a written decision identifying evidence, residual risks and the next allowed activity.

| Milestone | Work and exit evidence | Decision |
|---|---|---|
| M0 · Baseline review | Original model reproduced. Gap, winding overlap, driver voltage and missing movement cases documented in [interfaces](interfaces.md) | Complete for initial review. Retain the baseline for comparison |
| M1 · Static selectivity | [Finite pairs and geometry comparison](geometry.md) complete for the first two pitches. [Mixed masses, equal channels and support moments](pieces.md) screened. [Local connections and position-based handoff](handoff.md) screened. Terminal escape, stack tolerances, seams and complete routing remain open | Advance multiple plausible candidates with margins, power and layer tradeoffs. Reject geometrically incompatible variants |
| M2 · Controlled motion | [Adaptive motion](adaptive.md), [persistent planning](sequences.md) and [offline replay](replay.md) tested. Latency, crowded storage and accumulated errors remain limiting | Require reproducible trajectories and explicit failure maps for MOV-1, SEL-1/2 and STB-1 |
| M3 · Robustness and feasibility review | Propagate manufacturing and measurement uncertainty. Check winding packing, terminal and via escape allowances, realistic stack depth, driver count, RL response, hot resistance, duty cycle, heat flow, noise risks and sensor observability. Compare against smaller or sparser arrays | Review the evidence together before any design work or purchases. If no robust region remains, revise assumptions and repeat M1–M3 |
| M4 · Material characterization | After review, test available samples and the smallest necessary material set. Measure friction, magnet interactions, mass distribution and gap. Fit parameters and rerun M1–M3 on held-out examples | Release only a small coupon design if the calibrated model still passes |
| M5 · Physical selectivity | Review coupon layout and protection, then build a minimal independently driven array with neighbors and external tracking. Follow [bench protocol](../experiments/README.md) | Require model correlation, motion, acoustic, thermal and fault evidence before expanding |
| M6 · Integration | Add closed-loop sensing on a small grid, calibration, motion primitives, collision planner, engine adapter and recovery. Run adversarial positions and long sequences | Require repeatable bidirectional operation across a seam and traceable faults before full-board layout |
| M7 · Full board | Finalize layer stack, power distribution, serviceable enclosure, wood finish, storage and manual UX. Test full games, resets, environmental drift and serviceability | Publish verified operating envelope, costs, assembly and maintenance instructions |

## M2 deliverables and open work

| ID | Evidence in the project | Next check |
|---|---|---|
| M2.1 | Planar integrator, stick-slip, finite magnet lookup, RL envelope, support limits and heat accounting | Refine contacts and stop detection. Compare full winding forces near weak points |
| M2.2 | Quintic and cubic references, active braking, coast, open-loop and delayed-feedback control | [Adaptive release](adaptive.md) tested. Refine delayed velocity estimation and near-target faults |
| M2.3 | Versioned [JSON replays](replay.md) and standalone build | Add measured-source metadata, timestamps and missing-data handling before hardware integration |
| M2.4 | Three.js board, five cameras, selectable pieces, copper layers and field displays | Preserve coasting and smooth pacing as secondary preferences within validated limits |
| M2.5 | Synchronized plots, overlays, comparison and event jumps | Add measured-versus-estimated telemetry when real data exists |
| M2.6 | 35 original replays plus 31 additions, [adaptive trials and paired latency checks](adaptive.md) | Extend to realistic sensing and thermal workloads |
| M2.7 | [Persistent physics](sequences.md), cumulative heat, recorded failures, PGN mainlines and leg navigation | Verify longer games, bounded memory and recovery from interrupted transfers |
| M2.8 | [Chess planning](sequences.md) with swept clearances, temporary relocation, castling, storage and en passant geometry | Compare curved and segmented paths. Exercise reserve inventory, undo and resets |
| M2.9 | [Cordless model](cordless.md), 112 electrical and timing cases, reduced workloads, Power lab and three opening cross-checks | Fit discharge curves, refine supply transients, benchmark compute and sensing, simulate startup, sleep and faults |
| M2.10 | [Enclosure, thermal and perimeter screen](enclosure.md), powered 20-ply line and bounded physical capture undo/reset | Compare placement, guarded battery bays, hot spots, alternate coverage and longer games |
| M2.11 | [Castling lanes, 40 plies and supply response](decision-2026-12-29-review.md) | [Matched plans](decision-2026-12-29-feasibility.md) tested. Repeat with finite supply response |

## Computational work in execution order

The immediate decision is whether our actuator, sensing and construction assumptions can coexist. Keep the 500 mm footprint, 400 mm field and existing acceptance thresholds fixed for comparisons. Candidate values remain provisional. A–D are the first increment. Review the [risk and assumptions register](risks.md) before choosing inputs.

1. **A · Explain the perimeter anomaly.** Replay the same ordered actors, waypoints and storage assignments on 616, 670 and 784 sites. Distinguish route choice from physical tracking and identify the first differing leg. Preserve reserve violations even without visible displacement.
2. **B · Establish construction limits.** Translate wood, finish, recess, glide, sensor and copper depth into gap. Sweep the narrow queen in both directions. Carry 25 and 30 mm envelopes, with 20 and 35 mm sensitivity cases.
3. **C · Establish sensing plausibility.** Estimate position from simulated magnetic readings while current flows. Quantify error, bias, saturation, latency and dropout. Follow with closed-loop tests.
4. **D · Maintain evidence throughout.** Keep reproducible manifests, CI, diagnostic replay, the risk register and a recurring Motion Lab usability check alongside each investigation.

### Current review · sensing and motion reliability

[Conductive disc and rolling scan review](sensing-review.md) extends the [architecture decision](decision-sensing.md). The two-tone winding screen recovers centered inventory under narrow assumptions. Displaced cold starts remain unresolved. Adaptive calibration passed 47/48 held-out motion cases at 12.5 mm, 45/48 at 16.67 mm and 33/48 at 25 mm. None meet the qualification gate. Motion Lab includes four scan timing and calibration cases.

[Counterfactual and duty review](control-review.md) reproduced all four stronger-grid failures. Exact delayed position cleared them in diagnostic runs. One failure changed classification with step size. A local 16.67 mm scan window projects 0.80 W mean human-play demand versus 7.27 W with all sensors continuously active in the 40 Wh scenario.

1. **M2 · Close the motion failure envelope.** Locate the first divergent control decision in seed 1003. Compare timestamp-aware XY estimation and uncertainty-aware launch against the fixed solver, retaining seeds 811, 977 and 1001 as regression cases. Check false positions on the 25 mm grid. Test sustained coasting and active braking, coupled magnet tolerance, moving neighbors and guarded recovery. Require MOV-1, SEL-1/2, STB-1 and SEN-3/4 together.
2. **M1 and M2 · Recover unknown boards.** Resolve off-axis eddy currents, adjacent winding loads, PWM and conductive backing before relying on occupancy contrast. Compare multi-site fits with absolute scans on displaced inventory, storage, lift and sliding. Require SEN-1/2 and independent rest and inventory checks before re-enable.
3. **M3 · Establish system feasibility.** Test the local-window savings on 12.5 and 16.67 mm grids against wake latency, missed manual moves, window handoff, bus scheduling, compute timing, driver isolation, battery and routing budgets. Check stack depth and 3.2 mm launch together. Revisit 25 mm if wrong-fix rejection and motion success improve. No physical release.

### Earlier integration queue · still open

[Integrated simulations](decision-2026-12-29-integration.md) cover signed-offset launch, magnetic feedback, a latched tracking fault, bank switching, capture forecasts, seam intersections and strip stiffness. Keep assisted launch, magnetic sensing and ranked storage experimental. TOL-1, SEL-2 and complete-game reliability remain open.

1. At 3.2 mm compare feasible launch headings with current slew, torque and parked-force constraints. Test new seeds and mixed masses before changing the mechanical stack.
2. Evaluate off-grid height calibration, moving neighbors, current measurement error and scan skew. Require identity and rest verification before automatic recovery.
3. Compare switch resistance, dead time, off-state paths and staggered seams against an uninterrupted winding assembly. Map differential deflection separately from total sag.
4. Replay the seed-42 Nf8 reserve violation from the previous capture boundary. Compare multiple forecasts, then test high storage occupancy. Repeat with finite supply response.

### First increment review

[Matched replay, gap and sensing results](decision-2026-12-29-feasibility.md) support three next checks. Use predicted reserve to rank capture slots on the full rim. Map the 28 g breakaway failure across signed offsets before changing surface thickness. Test height calibration, dropout detection and predictive feedback in the loop. Keep driver connectivity and manufacturing next in M3.3. The two-view [Motion Lab](replay.md) and [evidence workflow](../CONTRIBUTING.md) support each check.

### Continuing M1 and M2

| Work | Next evidence |
|---|---|
| M1.1–2 · Field fidelity and windings | Converge off-axis loads, tilt and magnet tolerance. Compare 0.51 and 0.54 mm windings against the original reference at stack-derived gaps |
| M1.3–4 · Coupling and manufacturing | Include mutual inductance, switched returns, conductive backing and sensor interaction. Screen tile escape, vias, trace registration, routing density, seams and yield before PCB design |
| M1.5 · Selectivity | Search heavy/light combinations, occupied edges, corners, storage and asymmetric formations. Retain candidates with positive allowance through credible variation |
| M2.12 · Physics | Refine contact, directional friction, surface slope, rocking and timestep convergence at boundary cases |
| M2.13 · Control | Compare state estimation, predictive coast and braking, constrained allocation, energy, jerk and restart counts under sensor and switch limits |
| M2.14 · Faults | Simulate decay and travel after shutdown. Reconcile physical identities and storage before retry, rollback or assistance |
| M2.15 · Throughput | Profile, cache, checkpoint and validate reduced workloads against detailed traces. Preserve reproducible failures without saving every frame |

### M3 · Integrated computational review

| ID | Investigation and decision evidence |
|---|---|
| M3.1 | Gap distributions, sag, warp, finish, seams and service access. Identify constructions that can meet TOL-1 |
| M3.2 | Compare magnetic, time-multiplexed, inductive and hybrid sensing. Include lift, wake, association, ADC range, scan timing and power. Feed estimated observations into M2 |
| M3.3 | Compare shared switches, banks, matrix addressing and local drivers. Enforce simultaneous connectivity, losses, current decay and fault isolation. Close winding routing and manufacturing estimates with M1 |
| M3.4 | Shortlist two or three credible architectures by reliability, manufacturability, coverage, energy, cost and thickness. Carry sparse and manual-storage alternatives |
| M3.5 | Paired uncertainty studies then independent holdouts. Start at 100 trials per condition per direction. Report confidence and correlated misses separately. Exercise detection and recovery |
| M3.6 | Plan around crowded knights, both castles, en passant, promotion inventory, undo and reset. Stress storage beyond 16 captures and access with blockers. Compare curved paths, clearance, heating and assistance |
| M3.7 | In parallel, couple pulse trains, precharge, hot windings, passive heat paths, pack placement, charging and standby. Compare MCU, Linux and hybrid loads over age and ambient |
| M3.8 | Run opening corpus, tactical and long games, two consecutive 80-ply games with reset, 120-ply cycles and injected faults. Separate first-attempt leg, recovered leg, ply, sequence, reset and unassisted game rates |
| M3.9 | Maintain cost ranges from M3.3. Include yield, assembly, sensing, power, woodworking, calibration and service for 1, 5, 10, 100 and 1,000 units |
| M3.10 | Review all requirements, including acoustic risk, protection and uncertainty. Record a decision to authorize limited characterization separately, revise architecture, revisit requirements with the owner, or stop |

## Motion Lab and later work

Keep Experience for playback and Engineering for inspection and validation. At every increment exercise scenario discovery, fault navigation, scene layers, comparison and narrow screens before adding controls. Extend the same views with field and sensor diagnostics, construction sections, route alternatives, inventory, full games, statistical failure replay and eventually measured overlays.

After computational review, the [playable twin](decision-2026-12-16.md) can proceed alongside separately authorized M4. Add local engine play, UCI versus WebAssembly and licensing review, manual input, offline speech and pacing. Separate virtual, illustrative, simulated and measured execution. M4 recalibrates on held-out samples, M5 validates individual coils then a small array, M6 integrates a partial board, M7 validates complete cordless gameplay and maintenance. No physical milestone is released.
