# Bench verification plan

Simulations cannot establish surface friction, real drift or acceptable sound. This plan is for M4 onward after the numerical review. No measurements have been recorded.

## Minimum cash path · M3.11

[Comparison and predictions](../docs/cost-architecture.md) · [Incremental and cumulative USD](../results/value_path.csv). Planning allowances with borrowed supply, oscilloscope, metrology and phone. The reusable subset is included in each increment and carried forward without resale credit. No purchases or construction authorized. Review actual costs, equipment gaps and independent limits at every gate.

| Gate | Extra / cumulative / reusable subset | Discriminating observation |
|---|---|---|
| M4 | $27 / $27 / $12 | $12 carriers and 9/10 mm discs, $15 finishes and glides. Compare 25 and 28 g, 0.12 and 0.16 friction hypotheses, 4.76 vs 7.37 mN pair predictions at 35 mm. Reject combinations lacking both launch and retention |
| M5.1 | $96 / $123 / $50 | $31 wire, $20 protected drive/interface, $10 spacers, $20 protection and wiring, $15 shipping. Use same restrained fixture and blinded gaps. Expect 6.21 mN heavy surplus at 3.2 mm and 10 mm offset at model current. Stop if uncertainty masks margin, crossing fails or the approved limit prevents a useful test |
| M5.2 | $185 / $308 / $120 | Up to three additional $25 channels, $45 fixture, $40 capture/protection and $25 consumables and shipping. Test exact subset computationally first. Expect weaker midpoint recovery. Stop if both directions and all retention gates cannot be demonstrated within cap |
| M6 | $430 / $738 / $160 | $125 patch, $95 switches, $80 sensing, $65 control and $65 fixture/shipping. Local model suggests motion within 2 mm, analog accuracy unknown. Require the module evidence below. Stop and reprice if more channels or calibration are needed |
| M7 | $1,519 / $2,257 / no credit | Conservative aligned wire cash placeholder, replace with selected design after C5. Includes no earlier tooling credit. Cumulative allowance about $2,878 with $60 full-board freight, 8% illustrative tax/duty and 15% reserve. No prediction of completed games |

The first two increments reserve about $153 combined with tax and contingency. Missing instruments can add $200–1,600 under the [older plan](../results/system_prototype.csv). Borrow first. An optional PCB comparator adds the earlier $20–125 coupon allowance plus any separate freight, only if wire repeatability or magnetic performance changes the decision. Match return reference, face height and measured current. Aim for combined force uncertainty below 1 mN to resolve a 2.57 mN difference. A phone measures motion only after calibration. It cannot establish static reserve. Keep successful and rejected samples.

## Smallest useful demonstration

**Status · plan only.** The first powered experiment measures force from one stationary winding under a restrained magnet. A centered piece cannot show useful lateral transport with a symmetric coil. The goal is to measure whether there is enough usable force at real gaps to justify overlapping windings. No battery, complete board, embedded sensor array or chess engine is needed.

Use the [computational gates](../docs/roadmap.md), [predicted force map](../results/system_coupon.csv) and [cash allowances](../results/system_prototype.csv). Obtain separate owner approval before purchases or fabrication. The simulated 1.5 A limit is a calculation point. Establish actual current, voltage, pulse, duty and temperature limits independently before energizing.

| Milestone | Minimum evidence to collect | Advance, revise or stop |
|---|---|---|
| M4 · Materials first | Weigh light and heavy carriers. Measure friction, gap, magnet orientation and pair forces using the protocol below. Start with existing samples where available. Record range and uncertainty across specimens | Recalculate launch and parked margins with worst credible friction, height and magnetic strength. Stop the current geometry if even the optimistic multi-coil bound fails. Otherwise review C2 |
| M5.1 · One coil | One wire spiral with measured turns, thickness and return crossing, or a two-sided PCB control with known copper thickness, spacing, center connection and paired leads. One protected signed channel, independent cutoff, nonmagnetic fixture, calibrated lateral and vertical force measurement, current capture, temperature and gap gauge | Compare force vectors, cold and hot resistance and transient response with predictions. Refit once using declared training points. Reject scaling if force direction is wrong, remaining uncertainty spans the needed margin or temperatures exceed approved limits |
| M5.2 · Local handoff | Start with two adjacent overlapping sites on separate depth pairs at 16.67 mm pitch. Simulate exactly those sites first. If they cannot launch, review the minimum additional sites required before fabrication. Add one parked neighbor, then two | Demonstrate bidirectional travel across one pitch from rest with zero final current. Require endpoint and stability checks at both gaps and no excess parked disturbance. A pass applies only to this fixture |
| M6 · Representative patch | At least four centers for a 50 mm line plus the modeled transverse support sites. Include all depth families, real switch paths, sensing window, asymmetric neighbors, edge or seam, simulated storage path and independent video | Require MOV-1, SEL-1/2, TOL-1 and STB-1, including 100 attempts per condition per direction, temperature and fault evidence, accepted routing and updated cost before expanding |
| M7 · Full system | Only after C5 and approval. Run complete legal games, promotion, undo, reset, wake, shutdown and state recovery. Include charging, aged supply, heat, acoustic and endurance checks | Stop on any unverified physical state. Record human help separately. No inferred game success from single-leg statistics |

### M5.1 measurement matrix

- Match the proposed 22-turn-per-face, 0.30 mm trace, 0.51 mm nominal pitch geometry or recompute the exact available construction. Record actual copper center-plane distance. A 1.6 mm separation changes the predicted sign of the pull surplus at 3.2 mm. Never treat nominal PCB thickness as measured copper spacing.
- Define zero at the coil center. Use top copper to nearest magnet face gaps 2.7 and 3.2 mm. Use 4.05 and 4.55 mm shim cases to represent the deepest pair. Map offsets 0, ±4, ±8, ±10 and ±14 mm. Include current zero and both polarities at two approved nonzero levels. Randomize order within gap blocks. Repeat at least five times after returning to a comparable thermal baseline.
- Record actual XY, gap, force components, current, voltage, winding resistance and temperature with polarity and timestamps. Subtract the zero-current baseline. Reverse current to check the odd force component and repeat with the lead orientation changed to expose fixture bias. Do not infer lateral force from vertical pull.
- Aim for expanded force uncertainty ≤1 mN and gap uncertainty ≤0.05 mm. These are proposed decision thresholds given only 3.63 mN predicted surplus at the nominal −10 mm larger-gap fixture. Establish repeatability and zero drift first. If uncertainty overwhelms the margin, improve metrology or label the result inconclusive.
- Fit nominal-gap data only. Hold out the other gaps and a second magnet. Compare each critical prediction against its uncertainty interval. Propagate residuals conservatively into the multi-site model. For a favorable launch require the lower bound on directed force to exceed upper-bound friction including signed normal force, with positive contact and adequate support. For parked pieces require the opposite friction extreme and SEL-2. A single favorable offset cannot authorize an array.

The handoff budget assumes an overlap patch can be built within the allowance. Reprice any added layers, channels or isolated switching before release. Keep the first tests externally powered. Do not introduce a battery into an unverified actuator stack.

## M4 material tests

1. Assign specimen IDs. Record measured dimensions, mass including magnet, polarity, balance, finish, cure time, humidity and temperature. Map top-copper-to-face gap including adhesive and glide pads.
   Record each type and color separately. Include magnet and pads in assembled mass. Measure the axial balance point with a padded cradle, record support radius from a contact print and repeat after low ballast. Compare with the [simulation profiles](../docs/pieces.md).
2. Measure breakaway angle both along and across grain, in both directions, with at least ten repeats per combination. Estimate static friction from tan(angle). Estimate kinetic friction from video acceleration on a known incline using (g sin θ − a)/(g cos θ). Keep magnets away from nearby steel during baseline trials.
3. Measure lateral pair force versus separation with restrained samples and a calibrated force gauge. Include 50 mm and the closest collision-free approach. Compare with predicted force and record uncertainty.
4. Fit on one set of samples and check the model on different specimens. Revisit M3 if measured variation exceeds assumptions.

## M5 actuator tests

Require reviewed current limits, independent cutoff, documented temperature limits, secured magnets, current-limited supply, accessible disconnect and calibrated instruments before energizing. Stop on unexpected heat, current, loss of tracking, lifting, tipping or collision. Isolate power before inspection.

- Measure cold resistance and current response first. Check polarity, force against displacement, and each layer depth separately. Verify shutdown on lost commands before repeated operation.
- Track bases from above with fixed fiducials, a calibrated scale and timestamps synchronized to measured currents. Demonstrate tracking uncertainty below 0.1 mm for the 0.5 mm drift target. Use side video for lift and tilt.
- Progress from one piece to two flanking neighbors to adverse asymmetric arrangements. Compare identical paths with and without holding. Test both directions and gap shims. Measure endpoint after a defined rest interval and include drift after switch-off.
- Log temperature at windings, drivers and playing surface through repeated moves, resets and cooldown. Compare backing installed and removed. Record sound at a fixed distance with matched background and manual slides.
- Preserve failures. Evaluate [verification IDs](../specifications.md) per condition. Report maximum displacement, distributions, trial counts and model residuals before release.

Create a directory per run with a copy of [the run sheet](run-template.md), raw traces, calibration evidence and a separate analysis. Preserve original samples.
