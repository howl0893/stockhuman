# Engineering interfaces and open risks

The board couples wood tolerances, magnetic force, electrical headroom and feedback. Use the same coordinate system and measured parameters across teams so a change in one subsystem triggers the right retests.

| Boundary | Exchange | Main failure and check |
|---|---|---|
| [Wood and pieces](../mechanical/README.md) → simulation | Local surface height, gap, mass, center of gravity, base radius, pad footprint, friction distributions | Warp, adhesive buildup or tipping consumes launch margin. Recheck MOV-1 and STB-1 |
| Simulation → [electronics](../hardware/README.md) | Coil coordinates, layer depths, signed currents, simultaneous channels, allowed error, slew and duty history | Routing or voltage constraints invalidate optimized profiles. Return measured R, L, mutual coupling, temperature and current traces |
| Electronics → [control](../firmware/README.md) | Channel index, polarity, current feedback, sensor calibration, blanking time, fault status and timestamp | Hall saturation or switching pickup hides position. Test sensing during current decay and compare with video |
| Control → game | Board occupancy, motion confidence, planned swept footprints, acknowledged endpoint and faults | A legal move may lack a collision-free path. Reserve storage and define manual recovery before moving |
| Assembly → validation | Specimen revision, backing, seams, finish cure, mounting pressure and ambient conditions | Acoustic resonance, eddy currents and thermal drift may change performance. Repeat the same trajectory after each assembly change |

Use SI inside field calculations. Record boundary units in names. Map board A1 to (0,0) mm, +x toward H1 and +y toward A8. Add (200,50) mm to the local E2 fixture. Positive z points out of the surface. Define gap from the top copper center plane to the nearest magnet face. Add half magnet thickness once to obtain center height.

## Decisions from the baseline review

- A 35–36 mm radius exceeds the 25 mm tile edge allowance. A square pair and shared intersection overlap pairwise, requiring at least three distinct winding pairs with the original geometry. Do not treat repeated tiles or checkerboard routing as resolved.
- The original 36 mm script uses −0.60 A departure and omits both endpoints. The original text used −1.02 A. Reproduce the earlier comparison with `python archive/check_chess.py archive/simulate_chess_coil.py`. The direct 50 mm launch points backward in that fixture.
- Exclude the [DRV8833](https://www.ti.com/product/DRV8833) from a 12 V rail. Its 11.8 V absolute maximum is below that supply. The [74HC123](https://www.ti.com/product/CD74HC123) can retrigger. Verify an independent hard shutdown under continuous triggers and repeated commands. Passive matrix isolation and simultaneous bipolar drive remain unproven.
- Treat conductive backing, ferromagnetic inserts and Hall sensing as separate variables. Establish air-core performance before introducing them. Compare observed effects with the same fixture and current waveform.

Review these decisions whenever the model, material stack or intended workload changes.

See the [sequence and digital twin decision](decision-2026-12-16.md) for the logical commit boundary, source labels, later engine integration and recovery responsibilities.

## Cordless interfaces

Battery-aware steps exchange available power, terminal voltage, rail, current, winding demand and fault status. Only verified rest permits the next transfer. Later firmware must separate wake detection from active control and protection. Mechanical packaging supplies clearances, temperature limits and conductive material locations to the field model. See the [decision and unresolved dependencies](decision-2026-12-16-cordless.md).
