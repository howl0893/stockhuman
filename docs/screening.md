# M1 experiment · Can the E2 pawn start moving?

The original half-diagonal model omitted neighbors and used a point magnet at the face height. This experiment screens the proposed smaller magnets and denser grid against an opening position. It places all 32 bases at fixed coordinates and repositions the E2 pawn numerically every 5 mm toward E4. Each sample is an independent optimization.

## Results after finite-pair correction

The [summary](../results/summary.csv) contains 160 cases across 3,360 [snapshots](../results/screen.csv). The table shows the weakest signed restart surplus in mN between 0 and 95 mm with a 20 W winding budget and optional attractive holds. Positive values indicate available forward force beyond static friction in this model. Zero or negative values flag weak restart positions. The final 100 mm point is available in the raw data but requires braking and settling analysis.

| Outer centerline radius | Magnet and total mass | 2.2 mm face gap | 2.7 mm face gap |
|---|---|---:|---:|
| 17 mm | 10 × 2 mm, 18 g | −3.05 | −4.84 |
| 21 mm | 10 × 2 mm, 18 g | −3.71 | −6.22 |
| 24 mm | 8 × 2 mm, 15 g | +0.38 | −0.20 |
| 24 mm | 10 × 2 mm, 18 g | +8.17 | +7.58 |
| 24 mm | 12 × 2 mm, 20 g | +16.82 | +16.57 |
| 24 mm | 12 × 3 mm, 35 g | +26.60 | +24.53 |

The 24 mm radius deserves further numerical study. The 10 × 2 mm case reaches the same minimum with five path channels alone. This particular opening does little to distinguish the value of holding. See the [diagonal comparison](geometry.md). The larger magnet also merits comparison under close approach. Mass and magnet changed together, so this sweep cannot attribute differences to either variable alone.

**The apparent margin depends on unloading the piece.** At nominal launch the 18 g case uses about 19.95 W and leaves only 44.1 mN of normal load. The [contact sensitivity run](../results/contact.csv) raises the minimum allowable load from 25% to 50% and 75% of weight. Launch surplus falls from +8.17 to +3.20 and then −2.02 mN. This makes tilt and stability modeling a priority. The load floor is an assumption, not a tipping criterion.

## Model and data dictionary

Run the [root commands](../README.md) from a clean environment. Python 3.14.0 was used for the recorded run. The experiment is deterministic. Solver ties can give different currents across platforms.

- Origin E2, +x toward F2, +y toward E4, +z upward. All pieces within a case have identical mass and parallel magnet orientation, regardless of color. The four magnet/mass combinations appear above.
- Each coil has two series spiral layers, 4 mm inner centerline radius, 0.40 mm traces, 0.15 mm nominal clearance, 69.6 µm copper and 0.2 mm layer separation. Resistivity is 1.68e−8 Ω m at room temperature. A short vertical return closes the model. External leads and via losses are omitted.
- At 25 mm pitch, 17 mm radius uses two alternating layer pairs with first depths 0 and 1.3 mm. Larger radii assume four pairs at 0, 0.45, 0.90 and 1.35 mm. The 25 mm radius fails the assumed 50 mm repeat clearance and remains a numerical comparison only. A true pitch_clear flag covers this one spacing check. Neither routing nor a realizable stack is verified.
- Compute force per ampere by integrating the reaction to the wire force in a finite cylindrical magnet field with 1.48 T polarization. Use 72 segments per turn. Sum finite cylinder pair forces with [surface quadrature](geometry.md). Tilt and nonuniform materials remain open.
- I0 through I4 are signed currents at 0, 25, 50, 75 and 100 mm along the path. I5 and I6 are under D2 and F2. Positive attracts. Modes off, path and shape use zero, five and seven bidirectional channels respectively. The latter two have no aggregate power cap. Modes budget5 and budget7 impose 20 W total copper loss. Only budget7 enables the two attraction-only holds.
- The linear program maximizes forward force minus 0.12 times normal load. Require absolute transverse force ≤5 mN, at least 25% weight on the board, ≤1.5 A and ≤10.5 V resistive drop per channel. Bound parked force by an inscribed 12-sided approximation to the friction circle with μ = 0.08 and safety factor 1.5. The budget uses 16 secants over each signed current range to overestimate quadratic loss. All limits are exploratory.
- feasible means optimizer constraints were satisfiable, even if restart failed. The off baseline bypasses optimization. Inspect park_reserve_mN for minimum available parked friction minus 1.5 times lateral force. Discard summaries with infeasible_count above zero before ranking. Power is instantaneous copper loss. No supply or thermal qualification follows.

## Decision

Continue simulation. No current sequence is ready to play back. Snapshots allow discontinuous current changes, assume centered stationary pieces and ignore momentum, kinetic friction, transient supply response, tipping, heat accumulation, position feedback and sound. Actual neighbor drift and final accuracy remain unknown. See [M1–M3](roadmap.md) for the tests needed before selecting an actuator.
