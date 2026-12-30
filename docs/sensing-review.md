# Sensing feasibility review · M1, M2 and M3

Can the winding recover a board at rest, and how far can we reduce the number of separate sensors while moving? This review extends the [architecture screen](sensing.md). All results are simulations. The two models address different operating conditions.

## M1 · A stationary conducting magnet can change terminal impedance

The [disc calculation](../results/sense_disc.csv) replaces assumed coupling with the existing 0.51 mm pitch two-sided spiral and return. Represent a 10 × 2 mm disc by 10 radial and four axial cells carrying circular currents. Use bulk resistivity 1.5 µΩ m from the [thyssenkrupp NdFeB data sheet](https://ucpcdn.thyssenkrupp.com/_binary/UCPthyssenkruppBAMXSchulteMicrositeMagnettechnik/en/products/permanent-magnets/link-thyssenkruppMagnettechnik-Factsheet-neodym-magnets.pdf#page=3). The 3 µΩ m variant is a sensitivity assumption.

For each annulus use circumference times resistivity divided by cell area for resistance. Compute coaxial filament mutual inductances by elliptic integrals. Approximate self terms by an axial separation of 0.2235 times the sum of cell width and thickness. Integrate the annulus vector potential along the actual source path to obtain coupling vector M. Solve the coupled shorted loops using ΔZ = ω² Mᵀ(R + jωL)⁻¹ M. Tests check reciprocity, positive dissipation, Joule power and mesh sensitivity.

At **100 kHz and 10 mA** the centered disc at 2.7 mm gives 5.24 mV contrast magnitude on approximately 0.94 V excitation. Moving 8 mm sideways leaves 1.71 mV in this approximation. A 4.55 mm gap gives 2.86 mV centered. Two assumed conductive face films of 10 µm at 0.02 µΩ m raise nominal contrast to 7.66 mV. With an alternative centered 40 mm diameter, 30 µm thick conducting backing disc at 5 mm and 0.03 µΩ m, contrast falls to 3.42 mV. Moving the empty backing by 0.1 mm changes the baseline by 1.27 mV. This is a packaging sensitivity example, not a battery model.

Doubling winding resolution and disc subdivisions changes uncoated contrast magnitude by less than 1% at the sampled nominal-gap points. This tests numerical refinement within a restricted current model. It assumes unit incremental relative permeability, circular currents around the target axis even off center and no surrounding switched returns. Non-axisymmetric current paths, plating magnetism, drive parasitics, winding self-resonance and frequency-dependent losses require independent verification. The foil screen is concentric only.

## SEN-1 · Recovering occupancy

[Cold-start experiment](../results/sense_cold.csv) compares three classifiers on the same placements, with one centered winding or nine local windings per square at 50/3 mm pitch. Each of 32 layouts per spread contains 32 unknown occupied squares, uniform independent XY deviations and ≥34 mm magnet spacing. No storage rim. Radially interpolate each layer's positive-X response at 2 mm spacing, truncate past 50 mm and add target responses independently. Ignore inter-target induction. This models a candidate 24 × 24 scan area. Availability of every port remains unverified.

Apply 0–10 °C independent winding rises, Gaussian phase error per port and tone, and 2.5 mΩ RMS real-channel noise. Subtract a nominal empty baseline. Declare occupied above 0.10 Ω of extra real resistance at 100 kHz, or the difference between 100 and 50 kHz real contrasts. The latter cancels the modeled common copper drift. The nine-port method takes the largest paired contrast within the square. The detector uses a fixed screening threshold across all settings.

| Exact layouts out of 32, nominal resistivity | Single tone | Paired tones | Paired, nine ports |
|---|---:|---:|---:|
| ±2 mm, 0.001° RMS | 32 | 32 | 32 |
| ±2 mm, 0.01° RMS | 13 | 32 | 32 |
| ±2 mm, 0.05° RMS | 0 | 0 | 0 |
| ±8 mm, 0.01° RMS | 2 | 0 | 0 |
| ±12 mm, 0.01° RMS | 0 | 0 | 0 |

At doubled resistivity the paired ±2 mm, 0.01° case drops to 22/32. The spread conditions are different draws. These repeated parameter comparisons share boards and noise. They establish sensitivity, not a population success probability. More taps also multiply false-positive opportunities.

**M3 implication.** Even an assumed ten carrier cycles per tone require 0.30 ms per port, hence 19.2 ms for 64 or 172.8 ms for 576 sequential ports before isolation, settling or processing. Retain dual-frequency interrogation for centered inventory checks. Do not base 8 ms full-board feedback, human move recognition or identity recovery on it.

## M2 · Timing and calibration

[288 closed-loop trials](../results/sense_scan.csv) cross four lattice translations along both axes (0, ¼, ½ and ¾ pitch), two directions and seeds 101 and 307 with six settings and three pitches. Keep the 28 g queen, assisted launch, nominal mechanical gap, delayed control, 20% supply case and established motion gates. Partition the fixed aperture by point index modulo five. At each 8 ms scan end, banks report samples taken 0–4 ms ago. First scan assumes stationary pre-roll. Fit error uses truth at scan end. The controller still predicts from the scan timestamp. This is a timing stress, without a bus or processor model.

| Motion passes out of 16 | 12.5 mm | 16.67 mm | 25 mm |
|---|---:|---:|---:|
| Simultaneous baseline | 16 | 15 | 16 |
| Rolling, current timestamp per bank | 16 | 16 | 13 |
| Rolling, subtract scan-end current everywhere | 10 | 12 | 6 |
| Rolling, perturbed magnet, fixed fit | 1 | 5 | 5 |
| Rolling, perturbed magnet, adaptive fit | 16 | 16 | 11 |
| Rolling, nominal magnet, adaptive fit | 16 | 16 | 10 |

The perturbed fixture pairs +0.10 mm sensing distance with −1.5% strength and the opposite signs for the other seed. The adaptive fit estimates XY, distance and gain from each packet independently. It quadratically interpolates field tables at nominal and ±0.2 mm, bounds gain within ±4%, and penalizes either nuisance parameter with 0.05 mT at its limit. It receives no true pose or injected parameter values as observations. Height and gain can trade off. Do not interpret the fitted values as independently measured properties. Magnet variation affects sensing only here. Physical force and torque remain nominal, and the fit assumes the same magnet shape as the simulator.

### Held-out conditions and decision

[288 additional trials](../results/sense_holdout.csv) use new lattice translations of ⅛, ⅜, ⅝ and ⅞ pitch. Each seed draws a cross-track launch within ±0.75 mm, sensing height within ±0.16 mm, gain within ±2.5% and residual interference between 3 and 9%. Reuse that draw across directions, translations, pitches and estimators. The initial seeds 509, 811 and 977 all generated positive height errors. Seeds 1001–1003 were added to cover negative errors. No tuning between groups. This is six distinct perturbation sets, not 48 independent samples per cell.

| Pitch | Fixed passes / 48 | Adaptive passes / 48 | Adaptive trips | Accepted fits over 2 mm, adaptive | Worst accepted fit, adaptive |
|---|---:|---:|---:|---:|---:|
| 12.5 | 15 | 47 | 1 | 0 | 0.93 mm |
| 16.67 | 25 | 45 | 0 | 0 | 1.72 mm |
| 25 | 24 | 33 | 0 | 82 | 3.50 mm |

**Keep 16.67 mm as the cost-reduction candidate and 12.5 mm as the reference.** The 16.67 mm aperture has 100 sites versus 169 for the reference, or 784 versus 1,369 across the [assumed board envelope](sensing.md). Its three misses are two stalls (811 reverse at ⅛ and 1003 forward at ⅞) and one parked reserve violation (977 reverse at ⅜). All passed the tracking timeout check. Compare these against ground-truth feedback for diagnosis only. The 25 mm estimator can deliver wrong positions without tripping. Require an ambiguity check before accepting fixes. The dense grid also failed one trajectory. None qualify against MOV-1. No architecture is released.

### Reproduce

Activate the [project environment](../README.md#run-python-experiments). The scan runner uses four workers. The two CSV groups are generated from disjoint fixtures.

```sh
python -m simulation.induction
python -m simulation.motion.scan
python -m unittest discover
python -m simulation.motion.bundle
python -m simulation.evidence --check
```

Use [Engineering → Sensing](replay.md#investigate-sensing) for the four Scan replays. Timestamps, accepted-fit errors, trips and final movement outcomes answer different questions. The simulation does not budget numerical solver time or measure an achievable analog noise floor.
