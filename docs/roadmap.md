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
| M2.6 | 35 original replays plus 23 additions, [adaptive trials and paired latency checks](adaptive.md) | Extend to realistic sensing and thermal workloads |
| M2.7 | [Persistent physics](sequences.md), cumulative heat, recorded failures, PGN mainlines and leg navigation | Verify longer games, bounded memory and recovery from interrupted transfers |
| M2.8 | [Chess planning](sequences.md) with swept clearances, temporary relocation, castling, storage and en passant geometry | Compare curved and segmented paths. Exercise reserve inventory, undo and resets |
| M2.9 | [Cordless model](cordless.md), 112 electrical and timing cases, reduced workloads, Power lab and three opening cross-checks | Fit discharge curves, refine supply transients, benchmark compute and sensing, simulate startup, sleep and faults |
| M2.10 | [Enclosure, thermal and perimeter screen](enclosure.md), powered 20-ply line and bounded physical capture undo/reset | Compare placement, guarded battery bays, hot spots, alternate coverage and longer games |
| M2.11 | [Castling lanes, 40 plies and supply response](decision-2026-12-29-review.md) | Force identical route choices across layouts and repeat with finite supply response |

## Next simulation backlog in execution order

1. Close M1 risks in the [winding and cost comparison](architecture.md). Take the [0.51 and 0.54 mm candidates](decision-2026-12-29-review.md) through return routing, tile seams and tolerance stacks. Recompute marginal reserve trajectories with directional fields and mutual coupling.
2. Expand the [jitter and mass screen](cordless.md) with delayed starts, correlated missed samples, wake-up, measured masses and off-center parked neighbors. Recheck marginal endpoints with shorter timesteps. Preserve the stringent parked-piece reserve.
3. Rank capture slots by clear routes and thermal cost. Test restoration to logical centers across all openings with independent seed sets. Exercise both castling directions, en passant, promotion assistance, undo, reset and fault reconciliation.
4. Increase from repeated moves to complete PGNs and resets. Publish leg, ply, sequence and unassisted game rates with denominators and uncertainty. Include thermal diffusion, sensing observability and acoustic risks in M3. Compare sparse edges, strips and manual storage before committing to a topology.
5. Continue the [cordless decision](decision-2026-12-16-cordless.md) alongside feasibility work. Compare pulse trains, precharge, buffer packaging, passive heat flow, queenside castling, usable charge window and stiffness before any battery optimization. At M3 require reviewed evidence for safety, cost, runtime, service access, coupling and shortfall handling. Preserve a no-build outcome if margins remain inadequate.
6. Only after separate release, M4 can characterize materials and establish pack and thermal measurement protocols. M5–M7 would verify first on instrumented samples, then integrated use, fault handling, wake, charging, storage and complete unassisted games.

## Later software milestone · Playable twin

After the computational review, exercise the [backend boundaries](decision-2026-12-16.md) with local engine play, side selection, strength and thinking time, demonstrations, manual and voice input, history, undo and restart. Keep instant, illustrative, simulated and measured outputs distinguishable. Gameplay can proceed independently of hardware approval.

Passive centering remains an alternative if stopping accuracy is limiting. No physical milestone has been released.
