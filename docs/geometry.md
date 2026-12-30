# M1 · Finite magnets and actuator spacing

Can a piece pass between two occupied squares without disturbing either neighbor? The [opening screen](screening.md) has generous clearance after departure. This study adds a three-piece diagonal with 35.36 mm minimum center separation. It tests whether the moving piece could restart from rest at each sample. It cannot demonstrate continuous motion or settling.

## Findings

**Keep both pitches under study.** The denser grid gives more force in the tested layout. It also uses more sites and one additional available path channel. The comparison cannot isolate pitch alone.

| Metric | 25 mm grid | 16.67 mm grid |
|---|---:|---:|
| Sites across the 350 mm center span | 15 × 15 | 22 × 22 |
| Outer trace centerline radius | 24 mm | 16 mm |
| Turns per winding layer | 44 | 26 |
| Assumed winding layers across board | 8 | 8 |
| Available straight / assisted diagonal channels | 5 / 9 | 6 / 10 |
| Weakest straight restart, 48 samples | +0.30 mN | +7.21 mN |
| Weakest assisted diagonal restart, 48 samples | −0.35 mN | +11.07 mN |

These [refined comparisons](../results/shortlist.csv) use 0.30 mm traces, 69.6 µm copper, 4 mm inner radius, 0.20 mm layer spacing, 2.7 mm face gap, 10 × 2 mm magnets at 1.48 T and 18 g pieces. Values include the worst tested square origin. Three actuator intervals per square switch layer assignment between successive squares, so four origins were tested for the dense grid. Two intervals repeat the same assignment.

- **Diagonal steering matters.** None of 48 coarse diagonal cases had positive restart margin throughout with only on-path coils and optional neighbor holds. Four additional off-path coils raised that count to 24. Straight moves had 22 positive cases out of 48. These are parameter combinations, not probabilities.
- **Coarse sampling missed a weak spot.** For the 25 mm assisted diagonal the 12-point screen gave +2.39 mN. At 96 samples, restart surplus at 46.875% travel was −0.42 mN with 72 segments per turn and −0.37 mN with 144. A second deficit inside the 2 mm endpoint tolerance may be compatible with stopping. The dense grid retained +11.07 mN minimum at 96 samples for the tested origin. Test both in M2.
- **The strongest magnet can be harder to control.** At fixed 18 g, 1.48 T and dense pitch, the 12 × 3 mm case gave +35.02 mN minimum straight surplus but seven of twelve assisted diagonal points had no admissible current vector. The 10 × 2 mm case kept all twelve feasible. This comparison uses the conservative optimization constraints below.
- **Reserve is thin.** One dense assisted run had only 0.023 mN of parked friction reserve beyond the 1.5× target. Maximizing forward force can consume nearly all of the permitted margin. Compare lower-power profiles with an explicit reserve before selecting hardware.

## Finite magnet correction

The [pair model](../simulation/pairs.py) integrates the source cylinder's external field over the target's oppositely signed end faces. It assumes identical upright magnets with uniform axial polarization, free space and no nearby magnetic backing. Integrate in squared radius with five Gauss nodes and 20 azimuths. Rotate the radial result into board coordinates, include vertical force for unequal heights and accumulate each pair once with opposite signs.

| Pair | Distance | Dipole | Finite cylinder | Increase |
|---|---:|---:|---:|---:|
| 12 × 3 mm | 30 mm | 59.14 mN | 68.46 mN | 15.76% |
| 12 × 3 mm | 35.36 mm | 30.66 mN | 34.00 mN | 10.90% |
| 12 × 3 mm | 50 mm | 7.66 mN | 8.06 mN | 5.19% |
| 10 × 2 mm | 35.36 mm | 6.57 mN | 7.07 mN | 7.61% |

The [88 pair checks](../results/pairs.csv) cover 30–75 mm, including the intersection distance, with 0 and 0.5 mm center-height differences. Doubling quadrature resolution changed forces by less than 1e−8 mN. A [separate rim-current integration](../tests/test_m1.py) checks an offset pair with the same source field. These checks address numerical consistency. Remanence, magnetization uniformity, tilt and installation tolerances require measurements. Some pair distances would collide with large bases and are field checks only.

The 32-piece nominal opening margin for the 24 mm radius, 10 × 2 mm magnet and 18 g piece changed from +8.09 to +8.17 mN. Neighbors behind the departing piece can assist launch. Use the updated [opening table](screening.md) for that fixture.

## Reproduce and interpret

Use the [root commands](../README.md). Inspect each dataset separately.

1. [Geometry sweep](../results/geometry.csv) compares 24 winding variants at two gaps on three routes. Each pitch uses radii of 68% and 96% of pitch. Vary one baseline parameter at a time across trace widths 0.30/0.40/0.50 mm, copper 69.6/104.4 µm, inner radius 3/4 mm and layer spacing 0.2/0.3 mm. Clearance is 0.15 mm. Turns follow available radial space. Two layer pairs alternate when diagonal clearance permits, otherwise four pairs repeat every two pitches. Check actual trace spacing, stack tolerances, lead escape, vias and board edges separately.
2. [Shortlist](../results/shortlist.csv) crosses four magnet sizes, four total masses and two polarization values at the larger gap for both candidate windings and two routes. These 128 coarse cases and ten refined checks are a discrete search. A mass and magnet combination may be impractical to build.
3. [Refinement](../results/refinement.csv) records 96 independent restart points per run at origin (0,0). Compare matching fractions when changing wire resolution. The last point is 95/96 of the move.

Coordinates in mm start at (0,0). Straight travel ends at (0,50) with neighbors at (±50,0). Diagonal travel ends at (50,50) with neighbors at (50,0) and (0,50). Assisted diagonals add the two orthogonal grid sites one pitch from each endpoint toward the other. Rotate forces into the path frame. Both parked coils can only attract. All path and steering coils can reverse.

Use the [opening solver limits](screening.md) with 20 W copper loss and a stricter minimum normal load of 50% of weight. This floor is provisional. The 12-sided friction approximation and conservative power bound can exclude borderline solutions. Endpoints must separately satisfy unpowered friction for all three pieces. A positive row requires both endpoints and every sampled restart. Missing minima indicate infeasible points. Peak power and reserve cover solved points only.

Next compare equal channel budgets in crowded positions, include positioning errors and check support moments. No PCB or purchase decision follows from these snapshots.
