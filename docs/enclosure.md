# M1 and M2.10 · One surface, competing actuator and battery envelopes

A captured piece must cross the border without a step or an uncontrolled gap. Use the [World Chess championship set](https://shop.worldchess.com/collections/official-sets) as a **plan-view reference**. Its 500 mm footprint and 50 mm squares leave a 400 mm playing area with 50 mm on each side. Thickness, styling and storage are Stockhuman design hypotheses. No specific piece style or wood is selected.

## Coverage and routing evidence

The full grid has centers from −50 to 400 mm on both axes relative to A1. The side strips extend only across files. They provide 16 nominal slots versus 36 for the ring. Center positions on the perimeter are 25 mm from the outer edge. In [18 geometry checks](../results/perimeter.csv), the modeled outer terminal pad leaves only **0.05 mm** at 25 mm pitch and **8.38 mm** at 16.67 mm pitch along a populated edge. Reducing turn radius alone leaves that terminal in place. No kerf, registration, panel routing or service allowance is proved. The [earlier cost table](architecture.md) uses active area for the PCB. Use a common 500 mm exterior for the enclosure across all variants.

[Paired sequence study](../results/coverage.csv) at 20% charge, ±2 ms timing jitter and 2% missing samples, 18 g pieces, direct storage preference and square-centered physical restoration. Values are completed plies, leg attempts and pack energy drawn. Both schemes retain the same clearance, support and parked-force tests.

| Workload | Full rim · 784 | Two strips · 616 |
|---|---|---|
| Queen’s Gambit | 4/4 · 5 · 7.26 mWh | 4/4 · 5 · 7.26 mWh |
| Sicilian | 6/6 · 10 · 11.73 mWh | 6/6 · 10 · 11.70 mWh |
| Italian | 7/7 · 15 · 17.21 mWh | 7/7 · 18 · 23.47 mWh |
| Extended Ruy López | 20/20 · 35 · 37.64 mWh | 8/20 · 20 · 22.16 mWh, stopped at castling on SEL-2 |

The strips save 168 sites and 504 pad positions. Losing rank-side detours can increase energy and jeopardize castling. The [capture undo experiment](../results/return_home.csv) physically returned the capturing pawn and retrieved the victim, then reversed the first three plies. Both layouts ended within 0.684 mm of the starting squares, using 13.82 mWh including forward travel. It only supports the known straight-leg history. Failed moves require state reconciliation before any rollback.

## Thickness and weight

[Envelope calculator](../simulation/power/packaging.py) with [24 comparisons](../results/packaging.csv). Values are provisional vertical allowances, not safety clearances.

| Allocation | mm |
|---|---:|
| Playing wood | 1.8 |
| Coating and adhesive | 0.4 |
| Winding assembly | 2.2 |
| Sensor layer | 0.7 |
| Insulation | 0.7 |
| Thermal interface and spreader | 0.8 |
| Support structure | 2.5 |
| Cover | 1.8 |
| Feet | 1.5 |
| Assembly tolerance | 1.1 |
| Shared bay, larger of electronics and pack envelope | 11.5 |
| **Total** | **25.0** |

The 5 mm electronics allowance assumes a different horizontal zone from the pack. Battery allocation assumes an 8 mm protected module plus 1.5 mm enclosure and 2 mm expansion space. A supplier-specific swelling limit, mechanical protection and access path must replace these placeholders. With a 2.2 mm top, only 0.5 mm remains in the simulated 2.7 mm magnetic gap for all other offsets to the nearest magnet face, including magnet recess, glide material and top copper depth. A sensor above the winding could consume that margin. Do not count the thermal interface as structural support.

- **20 mm** leaves a 5 mm deficit. Revisit only with a different stack.
- **25 mm** is the preferred study target with zero unallocated depth.
- **30 mm** is a prudent parallel envelope with 5 mm extra room.
- **35 mm** provides 10 mm extra at 7% of board width. Use Motion Lab’s seated comparison with the illustrative 18 mm edge and recessed lower body. Larger volumes may add mass.

Estimated bare-board mass assumes 0.43 kg copper including approximate returns, 1.7 mm of 1,850 kg/m³ dielectric, 1.8 mm of 650 kg/m³ wood and 0.94 kg combined structure, electronics and hardware. The 40 Wh case is about 2.72 kg without pieces, about 3.29 kg with 32 light pieces. The side placement offsets the modeled center of mass about 21 mm. The mass model holds the other structure fixed as thickness varies. Board sag, local loads, shock, fasteners, adhesive creep, thermal expansion and moisture warp need a supported-panel analysis and later measurements. Begin with the allowable gap error, then set the stiffness requirement. A thin unsupported veneer is not a load path.

### Battery tradeoffs

The [runtime screen](cordless.md) uses an illustrative 11.1 V equivalent, a 3 A transient limit and 2 A sustained limit. At nominal open-circuit voltage and 0.18 Ω that gives about 31.7 W and 21.5 W terminal capability respectively. These are model inputs independent of capacity. Cost assumes $20 plus $1.10/Wh for sensitivity only. Module density is 340 Wh/L and 150 Wh/kg. Shapes represent the same volume in two locations.

| Wh | Voltage proxy | Under array mm | Side bay mm | Pack / board kg | Assumed USD | Hybrid / stress h |
|---|---:|---|---|---:|---:|---:|
| 20 | 11.1 V | 67 × 110 × 8 | 204 × 36 × 8 | 0.13 / 2.58 | 42 | 23.95 / 3.20 |
| 40 | 11.1 V | 134 × 110 × 8 | 408 × 36 × 8 | 0.27 / 2.72 | 64 | 47.55 / 6.35 |
| 60 | 11.1 V | 201 × 110 × 8 | 613 × 36 × 8 | 0.40 / 2.85 | 86 | 71.96 / 9.33 |

The 420 mm single-side bay excludes the 60 Wh shape. Two balanced bays could improve weight distribution and fit but need more protected interconnects, isolation and service checks. A side bay still sits beneath coils with a full perimeter. A centered module improves balance and may see more repeated fields. Keep a removable underside compartment independent of the playing surface and supports. Explore a recessed side USB-C port outside the sliding path with accessible strain relief. A nominally self-contained product still needs a reviewed charging and servicing process.

**Supplier references, independent of simulated envelopes.** A [protected BatterySpace polymer module](https://www.batteryspace.com/polymerli-ionmodule37v10000mah37wh85arate-prewiredwithpcbpl9059156.aspx) lists 37 Wh, 3.7 V, 159 × 62 × 9 mm and an 8 A protection limit at $60.89. It exceeds the assumed module depth by 1 mm and is too wide for the side bay. A [protected Adafruit cylindrical pack](https://www.adafruit.com/product/353) lists 3.7 V, 6.6 Ah, 69 × 54 × 18 mm at $24.50 with a 2 A connector limitation. It conflicts with the thin stack and modeled launch power. Neither is selected. Prices are catalog snapshots. Compare [TI’s chemistry overview](https://www.ti.com/lit/an/sluaar1/sluaar1.pdf) for LiFePO₄’s lower nominal cell voltage, lower specific energy and different discharge profile. Treat a flat pouch as a packaging form, not a guarantee of chemistry or protection.

## Battery and magnetic interaction

Conductive backing can create eddy currents and change inductance and loss, as described in [TI’s inductive target study](https://www.ti.com/lit/an/snoa957b/snoa957b.pdf). The [frequency sensitivity table](../results/backing.csv) represents a **hypothetical** passive secondary of 0.25 µH and 8 mΩ coupled to one 150 µH winding. Reflected impedance is ω²M²/(R₂ + jωL₂) with M = k√(L₁L₂). At 20 kHz, k = 0.2 gives 144.4 µH and 0.18 Ω extra. At k = 0.5 it gives 114.8 µH and 1.13 Ω extra. The assumed 100 mA RMS spectral component is illustrative. No value of k is established for a real pack. This result cannot infer distance, static magnetic distortion or battery heating from geometry.

Compare pouch foils, tabs, fasteners, rails, structural metals and spreaders in a frequency-dependent field model. Include PWM spectra, mutual coupling, sensor offsets and BMS susceptibility. Check local thermal paths and isolation before considering shields. Keep the passive thermal concept pending evidence. Follow a system-level protection review covering charge, discharge, short circuits, temperatures and balancing per [CPSC guidance](https://www.cpsc.gov/Regulations-Laws--Standards/Voluntary-Standards/Topics/Batteries). Require supplier-defined clearances, insulation, swelling accommodation and independent compression, puncture and impact protection. No numerical result releases a build.
