# M1 · Piece mass, balance and placement

Can one actuator layout handle a light pawn and a tall queen? Mass determines the upward force needed to unload the base. Height matters through the center of mass and the moment created during acceleration. A wider pad footprint can counteract some of that moment.

**Carry the 16.67 mm grid forward for simulation.** Test a range of assembled masses before standardizing the pieces. Keep the 25 mm grid as the simpler comparison. The [subsequent handoff study](handoff.md) revises the original conflicting inner terminal.

## Reference pieces and assumptions

The [World Chess wooden championship set](https://shop.worldchess.com/collections/chess-pieces/products/official-world-chess-pieces-fide-approved) supplies individual dimensions and masses. The [ChessBazaar 3-inch Lardy reproduction](https://chessbazaar.in/products/reproduced-french-lardy-exclusive-wooden-chess-pieces-with-extra-queen-handcrafted-in-ebonized-natural-boxwood-3-king-copy) supplies dimensions and a 666 g set total with stated ±10% variation. These are comparison fixtures. Piece appearance remains undecided.

| Piece | Championship height × base, mm | White / black, g | Compact height × base, mm | Estimated compact white, g |
|---|---:|---:|---:|---:|
| King | 95 × 39 | 54 / 54 | 78 × 31 | 30.1 |
| Queen | 84 × 37 | 53 / 52 | 65 × 30 | 29.5 |
| Bishop | 77 × 34 | 37 / 40 | 52 × 28 | 20.6 |
| Knight | 74 × 33 | 44 / 46 | 52 × 28 | 24.5 |
| Rook | 61 × 36 | 43 / 41 | 41 × 28 | 23.9 |
| Pawn | 56 × 30 | 24 / 23 | 37 × 24 | 13.4 |

The [profile code](../simulation/pieces.py) scales the championship weight distribution to 666 g across 34 pieces including two spare queens for the compact estimate. Actual compact piece masses are unknown. Assume the assembled mass includes the magnet, as if it replaces existing ballast. All pieces use identical 10 × 2 mm magnets with 1.48 T polarization. No production fit or weight allowance has been established.

- **world** uses listed masses. At rest, halving the normal load requires about 260 mN upward for the white queen and 118 mN for the white pawn.
- **compact** uses the estimated masses. **ballast** adds weight centered 3 mm above the surface to bring lighter pieces to 18 g. The white pawn gains 4.64 g and its estimated center of mass falls from 12.21 to 9.84 mm.
- **light** uses compact dimensions with an assumed 18 g total for every piece. Larger pieces may require hollowing or a lighter material. Adding weight alone cannot achieve this profile.

## What changed in the comparison

The [previous screen](geometry.md) used different channel counts. The [mixed-piece run](../results/stability.csv) uses three path channels plus two attractive holds for the full 32-piece E2–E3 fixture. The assisted diagonal between two pawns adds four steering channels. Both pitches therefore have five channels for the opening and nine for the assisted diagonal. The 16.67 mm grid changes the selected triple at midpath. The reduced diagonal keeps only the two steering sites near the original departure square, including on the return trip.

Each direction has 24 independently optimized positions per move plus an unpowered arrival check. Positive surplus means the model can overcome static friction in the nominal direction. The table shows the weaker direction for a centered start at layer origin (0,0) in mN.

| Movement and profile | 25 mm pitch | 16.67 mm pitch |
|---|---:|---:|
| Opening, championship pawn | −2.48 | +7.23 |
| Opening, 18 g uniform set | +2.08 | +10.76 |
| Assisted diagonal, championship queen | −36.56 | −28.62 |
| Assisted diagonal, estimated compact queen | −18.07 | −2.16 |
| Assisted diagonal, compact queen with ballasted neighbors | −13.59 | −0.97 |
| Assisted diagonal, 18 g uniform queen | −0.03 | +12.58 |

The seven-channel reduced layout dropped the dense 18 g queen's reverse margin to −7.62 mN. Try moving the steering sites with the piece before ruling out fewer channels.

## How heavy can a queen be?

The [mass-only sweep](../results/mass.csv) fixes both parked pawns at 18 g, holds the queen's center of mass at 21.45 mm and varies its total mass. It uses 48 restart samples per assisted diagonal, both directions and all four layer origins at 16.67 mm pitch.

| Queen mass | Positive cases out of 8 | Weakest surplus, mN |
|---:|---:|---:|
| 18 g | 8 | +10.99 |
| 20 g | 8 | +8.64 |
| 22 g | 8 | +6.28 |
| 24 g | 8 | +3.93 |
| 26 g | 8 | +1.58 |
| 28 g | 6 | −0.78 |
| 30 g | 0 | −3.13 |

Use 18–22 g as an exploratory range for this queen. A 26 g success with little spare force is weak evidence for manufacturing tolerance. Physical reachability of any mass and center-of-mass combination still needs a volume and material budget.

## Launch placement and stability

The [offset study](../results/sensitivity.csv) samples placement errors of ±2 mm along either axis in the path frame, tapering geometrically to zero at the goal. Reverse movements are mechanical stress tests. The 12 restart points per offset represent a prescribed line. They do not predict automatic recentring. With all pieces at 18 g, the dense opening was positive in 32 of 40 cases. The worst case started 2 mm behind the center.

In the [launch-only study](../results/launch.csv), replace the second forward site with the first site behind the moving pawn. Keep the central site, first forward site and two holds. Across seven offsets, both directions and four layer origins, the dense 18 g fixture improved from 40/56 to 56/56 positive launches. Worst surplus rose from −6.45 to +16.48 mN. The corresponding 25 mm result improved from 8/14 to 13/14. These counts describe a deterministic grid. The [follow-up](handoff.md) tests position-dependent channel changes with revised windings.

The [support model](../simulation/support.py) assumes an upright piece, a centered circular pad contact radius of 80% of base radius, a magnet center 1.5 mm above the playing surface and a center of mass at 33% of piece height before ballast. Keep at least half the weight on the board. Use the same 2.7 mm copper-to-magnet face gap, 1.5 A channel cap and 20 W winding budget as the refined geometry comparison.

Integrate coil torque about the magnet center from reaction moments of the wire segments. Equal-height identical upright magnet pairs have zero intrinsic tilt moment by symmetry. In the horizontal plane the required contact moment expressed as a pressure offset times normal load is

`N × offset = h_magnet × F_xy + (torque_y, −torque_x) − h_COM × mass × acceleration_xy`.

Check zero acceleration on every piece and a sliding proxy on the mover with kinetic friction 0.08 times normal force opposing nominal travel. Constrain both offsets to an inscribed 12-sided polygon. The solver first maximizes restart surplus without those constraints, then reoptimizes where necessary. A peak support ratio above 1 flags an invalid unconstrained force command. For the dense forward 18 g queen, raising assumed center height from 14.3 to 29.25 mm increased that peak ratio from 1.57 to 2.86. The constrained solver retained positive restart margins. This is a moment balance check. Dynamic pitch, pad flexibility, impacts, braking and actual tip angles remain open.

## Physical constraints and next tests

- The solver rejects swept circular base overlap. A championship queen passing a king at 35.36 mm needs 38 mm. Plan a detour or relocation. An identical path beside a pawn leaves only 1.86 mm nominal clearance.
- The [through-pad check](../results/keepouts.csv) uses a hypothetical 0.60 mm pad, 0.30 mm trace and 0.15 mm clearance against neighboring windings. A through connection at the 4 mm inner endpoint violates clearance by 0.55 mm on the coarse grid and 0.47 mm on the dense grid. Moving the connection to the center leaves only 0.067 mm spare on the dense grid before tolerances. See the [inward lead and split terminal comparison](handoff.md). This check excludes own-coil geometry, leads, via-to-via clearance, fabrication tolerances and board edges.
- The [handoff study](handoff.md) follows up on crowded positions and lighter queens. In M4 measure each assembled piece's mass, balance point, effective contact area and glide properties.

## Reproduction

Follow the [root commands](../README.md). In the CSVs, div counts intervals per square. min_mN is the weakest support-constrained restart surplus. park_mN is the smallest stationary friction reserve including the 1.5× factor. raw_peak_support is the highest unconstrained required offset divided by support radius. Peak power and lift cover solved points. Treat any infeasible point, nonpositive clearance or negative off-state reserve as a failed screen. See the [tests](../tests/test_stability.py) for a separate torque calculation from the wire field at magnet faces.
