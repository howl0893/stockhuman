# Sensing architecture investigation · M1–M3

An actuator can move a magnet without telling us where it stopped. For motion control we need timely XY and velocity. For human play we also need wake, placement, unexpected movement and a way to reconcile the board after interruption. A known starting square is reasonable for a commanded move and circular for a cold boot.

**Recommendation for simulation.** Compare 16.67 and 25 mm absolute grids with 12.5 mm as the reference. Retain a pickup channel as an experiment only. Keep active winding interrogation open pending a credible target model. [Decision and reversal criteria](decision-sensing.md) · [Motion Lab instructions](replay.md#investigate-sensing). Nothing here selects hardware.

## What the board can observe

| Architecture | Stationary occupancy and cold start | Lift, placement, manual slide and unexpected changes | Sub-square tracking and braking under drive | Main additional burden |
|---|---|---|---|---|
| Open actuator or idle neighbor | No DC observable | Motion pulse if flux changes fast enough. Cannot confirm rest | Velocity projection given pose. Multiple independent gradients needed for XY velocity | Differential taps, protection, high impedance, low-noise amplification, ADC, switching rejection |
| Driven terminal back-EMF | None at rest | Weak changes buried in drive terms | Speed after subtracting voltage drops. Poor at slow approach | Synchronous voltage and current capture, hot R, L, PWM and mutual coupling model |
| Time-shared passive winding | Still no DC | May miss during blanking | Loses force during measurement. Neighbor taps avoid interrupting active sites | Isolated switches, decay paths, controlled settling and scheduling |
| Active impedance or ring-down | Possible if target changes complex impedance repeatably | Track contrast and distance, with lift versus lateral ambiguity | Scan localized response, differentiate successive fits. Drive competes for same copper | Excitation, resonance or I/Q detector, disconnect, frequency and temperature calibration |
| Linear Hall Bz grid | Absolute DC map, occupancy subject to offset and overlap | Track peaks or loss and return of field. Global scans needed for unexpected changes | Local nonlinear fit, derivative, prediction. Reject clipped sites and subtract actuator and parked fields | Local digitization, power and segmented buses, registration, gain, height and background calibration |
| Magnetoresistive bridge or IC | DC, axis dependent | As above if within range | Potential for weak-field readings. Strong near fields may overload | Bias, ADC and offset correction for analog parts. Check recovery, orientation and placement depth |
| Sparse Hall or threshold switches | Centered occupancy candidate | Useful wake trigger. Blind spots and ambiguous lift | Binary occupancy insufficient. Analog 50 mm underperformed | Fewer channels, higher dependence on alignment and inverse conditioning |
| Sparse analog + inactive taps | Absolute anchor from analog grid only | Motion corroboration, no new identity information | Velocity fusion where pickup matrix has rank. May lose channels during braking | Both signal chains, synchronization and fault logic |
| Capacitive and resonant piece tags | Occupancy or tag ID with appropriate targets | Touch, lift, placement and destination | No demonstrated sub-mm feedback here | Electrodes, interrogator, piece changes, moisture/hand rejection and EMC |
| External vision | Visible inventory and possible identity | Hands occlude pieces | Useful independent reference after authorization | Lighting, camera calibration and external equipment conflict with product goal |

Identical axial magnets do not encode chess identity, color or yaw. Preserve a last confirmed inventory, compare against a fresh global scan, and request reconciliation on incompatible or ambiguous states. Never infer a completed legal move from one transient. [DGT](https://www.digitalgametechnology.com/about-dgt-e-boards) describes commercial identity and location detection. A separate [chessboard patent publication](https://patents.google.com/patent/AU2025250240A1/en) describes capacitive changes triggering resonant identification. Neither establishes that our bare magnets and windings can do that.

## Physics and quantitative screens

### Voltage and timing

[Faraday induction](https://openstax.org/books/college-physics/pages/23-section-summary) gives open-circuit voltage −dλ/dt for a chosen winding polarity. Reciprocity gives ∂λ/∂x = Fₓ/I in the linear magnet model. Multiply mN/A by mm/s to get µV. Sum all moving magnets. Motion perpendicular to a gradient is locally invisible and a centered symmetric coil has almost no in-plane sensitivity. Integrating voltage requires initial flux and accumulates offset. A stationary unknown board produces zero motional voltage at every passive port.

[Winding screen](../results/sense_passive.csv) uses the M1 radial force lookup, 10 × 2 mm magnet, 2.7 mm gap and 0.51 mm turn pitch. From the nominal queen start the best local tap gives 0, 9.2, 46 and 920 µV at 0, 1, 5 and 100 mm/s. At 100 mm/s eight exceed 75 µV, at 5 mm/s none. A 4 mm offset raises the best 100 mm/s reading to about 2.35 mV. A 25 µV RMS budget and 3σ threshold here are hypotheses. Even a hypothetical 16-bit ±100 mV input gives 3.05 µV per code before noise. Compare amplifier input density with [AD8421 specifications](https://www.analog.com/en/products/ad8421.html). Switching common mode, offset, recovery and bandwidth determine the usable system floor.

[TI's motor note](https://www.ti.com/lit/an/slvaes1a/slvaes1a.pdf) and [solenoid reference](https://www.ti.com/tool/TIDA-00289) motivate testing both open and driven winding measurements. A guided plunger has different magnetic geometry. Here a 1% resistance mismatch at 0.5 A leaves 10.88 mV. L di/dt reaches 52.5 mV at 150 µH and 350 A/s. Even 1 µH mutual coupling gives 350 µV. These terms can overwhelm motion. Driven-terminal estimation was screened analytically only.

[Quiet-window bounds](../results/sense_windows.csv) distinguish an ideal R–L short decay from an actively slew-limited command. At 1 A, L/R × ln(1000) gives 0.476 ms to 1 mA in a short. That path still needs isolation before readout. A controlled ramp down and back plus an assumed 100 µs read costs 5.81 ms of 8 ms, rising to 8.67 ms at 1.5 A. No allowance for ringing. Avoid assuming free simultaneous sensing. The dynamic hybrid trial reads only idle local ports.

### Active winding interrogation

A fixed magnetic bias adds flux. In a linear air core it does not itself change incremental inductance. A conductive magnet or coating can support eddy currents, and permeability, backing, tags or nearby conductive structures can change the response. [TI inductive sensing](https://www.ti.com/lit/an/snoa931a/snoa931a.pdf) and the [four-channel LDC1614](https://www.ti.com/product/LDC1614) illustrate target-dependent excitation and conversion. Winding self resonance, Q and channel settling must be established before claiming a rate.

[Complex impedance sweep](../results/sense_active.csv) uses a hypothetical shorted secondary with τ = L₂/R₂, coupling k and reflected ΔZ = ω²k²L₁τ/(1+jωτ). At 100 kHz, 150 µH, k = 0.01 and τ = 1 µs, ΔR ≈ 4.25 mΩ and ΔL ≈ −4.25 nH. A 10 mA probe sees about 50 µV. At k = 0 the signal vanishes. These values illustrate sensitivity to k². No fitted k, pickup distance, carrier feasibility or component resolution is established. Next solve frequency-dependent contrast versus XY, height, plating, battery foil, return paths and neighboring terminations. Require position-dependent contrast above drift and interference before simulating multiplexed tracking.

## Cost, routing, power and timing

[Scenario arithmetic](../results/sense_costs.csv) spans −50 to 400 mm in each axis, a 450 mm center span inside the 500 mm footprint including the rim. Counts assume a full square lattice, independent of the competing 670-actuator layout. A smaller active window saves scan time and power but leaves blind regions unless scheduled background scans continue.

| Candidate pitch in mm | Dedicated points | Taps / 8-way switches | Illustrative USD | All active W | Full sweep ms |
|---|---:|---:|---:|---:|---:|
| Hall 12.5 | 1,369 | 0 | 821 | 10.39 | 32.86 |
| Hall 16.67 | 784 | 0 | 470 | 5.95 | 18.82 |
| Hall 25 | 361 | 0 | 217 | 2.74 | 8.66 |
| Hall 50 | 100 | 0 | 60 | 0.76 | 2.40 |
| Passive or active taps | 0 | 670 / 168 | 127 | 0.15 | 16.08 |
| Hybrid 25 | 361 | 670 / 168 | 344 | 2.89 | 24.74 |
| Hybrid 50 | 100 | 670 / 168 | 187 | 0.91 | 18.48 |

- **Assumed partial parts costs.** $0.60 per point, $0.55 per 8-way switch, two switched poles per tap, $35 and 150 mW allowance for shared readout. Halve and double prices in the CSV. Excludes bank selection beyond first tier, drive isolation, protection, active excitation, bus hubs, passives, calibration, assembly, yield and PCB. Reuse of driver switches may reduce count only if leakage and voltage ratings allow. No supplier quotes. The tap rows are optimistic placeholders.
- **Datasheet context.** [TMAG5273](https://www.ti.com/product/TMAG5273) lists 2.3 mA active, 1 µA wake/sleep and 20 ksps. At assumed 3.3 V, 361 waking points alone would draw about 1.19 mW in that low-power mode. Verify wake rate and the [6 mW sensing allowance](cordless.md) separately. Continuous dense sensing would use 41.6 Wh over four hours before conversion. The simulator's ±100 mT, 0.01 mT steps and 0.025 mT noise are independent assumptions. Compare with the [ADAF1080 8 mT AMR example](https://www.analog.com/en/products/adaf1080.html) before considering a lower-range bridge.
- **Traffic.** 24 bits per scalar at 1 Mbit/s, excluding protocol, wake, conversion, settling and computation. A 49-point queen window costs 1.18 ms, 169 points cost 4.06 ms and 42 extra winding channels add 1.01 ms. At 130 mm/s a 4 ms skew spans 0.52 mm. Serial scans violate the simultaneous-sample assumption unless synchronized or corrected. Budget parallel regions, timestamp each conversion and test delayed background alerts.
- **Packaging.** Hall packages need landing sites, power, decoupling, address isolation and bus escape under overlapping copper. A 3 mm probe plane leaves 1.65 mm below the deepest modeled primary plane before returns, substrate and insulation. Actual package clearance remains unknown. A second board adds alignment error and stack height. Tap routing can require 1,340 terminal connections crossing power paths. Keep incremental layers, assembly yield and thickness open until a tile escape and tolerance study fits the [25 mm envelope](enclosure.md).

## Reproduction and interpretation

With the [Python environment](../README.md#run-python-experiments) active, run from the repository root.

```sh
python -m simulation.pickup
python -m simulation.motion.bench
python -m unittest discover
python -m simulation.motion.bundle
python -m simulation.evidence --check
```

Review platform-dependent numerical differences before refreshing fingerprints. Inspect [raw loop scores](../results/sense_loop.csv) and [experiment catalog](../viewer/runs/sensing.json). The [observer](../simulation/motion/observer.py) splits signal synthesis, estimation, delivery and scoring. [Magnetic tracking literature](https://doi.org/10.1186/s40064-016-2170-0) illustrates inverse localization with scalar arrays. Here the near field uses a finite cylinder and signed normal component.

1. Simulate mover, parked magnets and energized winding Bz. Add noise and drift, clip and quantize. Remove the nominal background with a deliberately biased parked map (+0.08, −0.06 mm) and an estimated drive contribution, normally 95%. The residual layer subtracts mover truth only for scoring. Exclude clipped, missing, disabled and normally all probes within 12 mm of a mapped parked center.
2. Fit XY with at least six sites, up to 15 solver evaluations with numerical derivatives, ±4 mm search, displacement under 3.95 mm from prior and RMS residual below 0.10 mT. After loss try nine starts around the strongest remaining signal. A small residual does not ensure a correct pose. No calibrated confidence interval. Scalar thresholds and parked masks are provisional.
3. Estimate velocity with 32% new finite difference. Idle pickup uses a distance-based mutual proxy of 1 µH divided by 1 + (distance/17 mm)³, 5% switching residual and 25 µV RMS noise. No PWM waveform. Require at least three free ports, weakest gradient singular value ≥2 mN/A and speed below 300 mm/s. Blend 55% regularized pickup velocity when available. Passive integrates from a nominal prior. Lift uses axial response at 1 mm intervals. The planar observer cannot resolve height.
4. Closed loop uses an 8 ms period and nominal latency, ±2 ms jitter and 2% misses, with 4 ms control and 1 ms plant integration. The controller receives delayed observations and a nominal map. Predict 12 ms ahead. No delivery means no drive. Age beyond latency + jitter + three sample intervals latches inhibition. Data resumption cannot authorize a restart. Matched alternatives replay a recorded physical trace at 4 ms resolution with the same sample times. Interruption detection can therefore differ by a few milliseconds. Manual motion is prescribed without drive, jitter or random misses.
5. Shared forward and inverse magnet geometry, exact nominal parked coordinates in the motion planner, perfect current timing and availability masks, local apertures and correlated subtraction errors remain optimistic. No physical ADC, bus schedule, switching impulse, processor deadline, joint multi-target fit or sensor power feedback to the pack. Off-grid height, magnet variation, drift, lost samples and wrong fits need independent validation.

## Results and verification matrix

[80 feedback trials](../results/sense_loop.csv) use 20 cases × two directions × seeds 42 and 43. Each uses the 28 g narrow queen, +0.75 mm cross-track start, 2.7 mm gap, assisted launch and regulated supply at 20% charge. Pass counts use existing motion checks. Four trials cannot satisfy MOV-1 qualification.

| Observer | Motion passes / 4 | Largest accepted fit error across trials, mm |
|---|---:|---:|
| Hall 12.5 / 16.67 / 25 | 4 / 4 / 4 | 0.58 / 0.93 / 1.78 |
| Hall 25 shifted 6.25 mm along both axes | 3 | 2.05 |
| Hybrid 25 / shifted | 4 / 4 | 1.82 / 1.67 |
| Hall 50 / hybrid 50 | 0 / 0 | 7.06 / 7.53 |
| Passive | 0 | 1.27 |
| All probes 25 without parked mask | 0 | No accepted fits |

On the same forward seed-42 trajectory, Hall 25 and hybrid 25 give 0.371 mm acquisition RMS each. Pickup contributes on 77 of 198 acquisitions. Enabled velocity RMS falls from 15.70 to 14.80 mm/s and prediction RMS from 0.543 to 0.529 mm. At 50 mm pitch velocity RMS worsens. Closed-loop trajectories diverge, so compare observer errors on the matched path. Passive's modest closed-loop fit error reflects failure to travel. On the matched path it exceeds 60 mm RMS. Enabled-only scores can hide extended loss.

[Motion breakdown](../results/sense_regimes.csv) changes the interpretation. Of 396 reference control frames, 164 are below 1 mm/s. Among enabled near-rest frames, adding pickup at 25 mm cuts velocity RMS from 9.51 to 5.06 mm/s. During 110 accelerating frames it changes from 20.44 to 20.49 mm/s. During 119 driven slowing frames it changes from 17.12 to 16.98 mm/s. Only one moving frame has all currents below 1 µA and two others have negative coil force dotted with velocity. This is insufficient evidence for coasting or predictive braking. Next prescribe long coast and negative-work segments and repeat under feedback. The classifier tests near rest, then current, then negative electromagnetic work rate, then rising speed versus the prior frame. Disabled intervals contribute to coverage only.

At 12.5 mm, removing subtraction, using +0.25 mm fixed model height error, drifting 0.15 mT/s, or increasing noise and quantization together each failed all four. A 3% magnet gain change passed one. Doubling both sample period and latency passed two. Clipping at 25 mT and disabling every fifth site still passed four. The previous [calibrated tracker](decision-2026-12-29-integration.md) used a height search and different parked assumptions. This comparison does not isolate height calibration alone.

| Provisional requirement | Evidence | Remaining verification |
|---|---|---|
| SEN-1 · Cold occupancy, CTL-1 | [64 layouts](../results/sense_occupancy.csv), seed 471, 32 identical magnets, 100 points at 50 mm, 10 mT threshold. Zero missed at ±0 and ±2 mm independent uniform XY spread. 276 and 455 misses per 512 at ±10 and ±20 mm. Zero false positives | Repeat with physically valid crowded layouts, temperature, storage and unknown identities. Random perturbations can overlap. Require reconciliation before enable |
| SEN-2 · Human changes, IDLE-1 | Lift 20 mm and replace. Dense contrast drops below 5 mT at 328 ms and exceeds 10 mT at 728 ms. Hybrid 25 also flags weak field on a flat slide at 288 ms | Separate lift, slide, placement, disturbance and ambiguity using multiple observations. Verify wake and no silent moves |
| SEN-3 · Feedback, MOV-1 and SEL-1 | Fit, prediction, timestamp and velocity traces. No demonstrated sub-0.5 mm guarantee for parked motion | Check acceleration, coast and braking separately across phase, held-out magnet and friction variation, asynchronous scans and unexpected neighboring motion |
| SEN-4 · Loss, CTL-1 and PWR-1 | 80 ms interruption from 400 ms. Seed 42 trips at 427 ms, data resumes at 497 ms with drive inhibited | Bound current decay and coast, reject false fixes, verify stable occupancy, identity and rest before any replanning |
| SEN-5 · Integration, ELE-1 and FORM-1 | Cost and timing screens only | Demonstrate multiplexing, full routing, thermal and standby budgets with realistic driver and battery interference |
