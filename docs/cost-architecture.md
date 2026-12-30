# M3.11 · Cost-constrained architecture decision

**Hold the full board. Prioritize one flat wire coil and a shared test fixture.** The reference board is expensive because it repeats a precision magnetic, switching and sensing assembly over almost a quarter square metre. The cheapest promising route to autonomous play is a dense array of individually testable wire spirals with their centers offset from the square centers, separate electronics, signed local drive and windowed absolute sensing. It remains a research candidate. The simpler grid placement change works with PCB coils too. Keep that comparison.

[Owner decisions](owner-decisions.md) · [Cost audit, quantities and sources](cost-model.md) · [Experimental plan](../experiments/README.md) · [Gates](roadmap.md)

## Decision for a personal budget

- Spend nothing yet. If metrology can be borrowed, review $27 of material tests first, then $96 more to test one coil. That tests necessary conditions. Only a powered handoff with a neighbor can demonstrate useful selective movement.
- Budget around $1,900–2,550 for **one successful** shifted wire build including illustrative landing and reserve, plus earlier experiments, equipment gaps, tooling and substantial time. There is no proven price for a functioning board. $1,500 is an aggressive pre-freight scenario. At 1,000 boards the model gives about $645 BOM and $920 assembled before tooling and distribution. No credible tenfold reduction emerged.
- Eliminating the custom stack while retaining copper is the most defensible large cash opportunity. Halving the selector population is worth investigating in parallel. The two changes require repeatable winding and a working isolated switch cell. A $348 volume BOM matrix fails the physics screen. Reject it despite its price.
- The latest owner clarification permits modest size and weight changes. Keep 50 mm as the coordinate reference. A 48 mm square and 480 mm footprint at the same rim proportion save 7.84% area, only $94 even on a $1,200 area-linear stack. Fixed counts save nothing. With three sites per square the pitch becomes 16 mm, leaving only 1.1 mm centerline clearance between 30.9 mm windings two pitches apart. At 46 mm the windings overlap on the same plane. Pair repulsion scales roughly as inverse distance to the fourth power in the far field, about 18% worse at 48 mm. Preserve room for lanes and test mass first.

## What changes the physics?

[Single-coil results](../results/value_coupon.csv) use the M1 finite magnet and closed current path at 10 mm offset. The trial spiral uses 44 turns, 15.45 to 4.45 mm radii, 0.25 mm turn pitch, 0.202 mm bare conductor, an insulated radial return 0.25 mm below and 0.55 mm family spacing. Verify actual enamel diameter, bend, adhesives, tails and crossover clearance. Four staggered depths put the deepest wire center 1.65 mm below the first. The 25 mm checkerboard variant uses 52 turns, 17.2 mm radius and two families. No steel or shielding.

| At 1.5 A, 10 × 2 mm disc | PCB pair | Wire |
|---|---:|---:|
| Cold resistance and dissipation | 2.176 Ω, 4.90 W | 1.448 Ω, 3.26 W |
| 28 g, static 0.16, excess pull at 2.7 / 3.2 mm | 9.10 / 3.63 mN | 12.08 / 6.21 mN |
| 25 g, static 0.12, excess at 3.2 mm | 19.17 mN | 21.83 mN |

At 28 g, friction requires 43.95 mN before downward attraction, versus 29.43 mN at 25 g and 0.12. A 1.48 T uniformly magnetized 10 × 2 disc gives approximately 0.185 A m², implying effective gradients of 0.238 and 0.159 T/m before preload. Acceleration adds ma. Wire pull at the heavy test point crosses zero surplus between gaps 3.7 and 4.2 mm. At 3.2 mm top gap the deepest family is already at 4.85 mm. Never extrapolate top-layer authority through the stack.

With fixed 2.761 m wire path and force linear in current, 3.2 mm heavy launch requires 1.5 × 43.95/(43.95+6.21) ≈ 1.31 A. At 5 W cold, A ≥ ρLI²/P ≈ 0.016 mm² or 44 mm³ copper per such coil, before thermal and process limits. The proposed wire actually uses 88.5 mm³, about 0.79 g or 0.58 kg across 729 sites before tails. This conditional bound cannot size arbitrary geometries. One 50 mm slide at 25 g and kinetic 0.098 costs about 12 mJ mechanically at gravity load. Electrical losses dominate.

A 9 mm magnet cuts modeled 35 mm pair force from 7.37 to 4.76 mN while wire heavy launch at 3.2 mm falls to −2.18 mN. At 25 g and 0.12 it retains +13.26 mN. Compare both discs on the same fixture. A parked piece at friction 0.08 needs at least 14.1 g for the larger pair alone at this separation under SEL-2, versus 9.1 g for the smaller. Do not lighten every piece blindly. Retain broad bases and low ballast. Stronger magnets raise pair interaction roughly quadratically versus linear coil force. Split or biased magnets require a new force and orientation map. Passive detents risk trapping pieces.

## Matched movement tests

[192 aligned trials](../results/value_motion.csv) and [48 shifted trials](../results/value_phase.csv) use one deterministic seed, sampled noisy feedback with missed readings, 0.75 mm lateral offset, 1 ms integration, adaptive control without launch boost, a 50 mm line and narrow queen diagonal, each direction at 2.7 and 3.2 mm. Only the mover changes. Kinetic friction stays 0.098 and parked static stays 0.08. Four channels are freely assigned, nine use fixed banks and decay. The count comparison changes both channel count and assignment. The offset is half a pitch in both axes, preserving the local selection radius and layer indexing. No replay geometry was fabricated for wire.

| Trials passed out of eight per column | 28 g / 0.16 | 25 g / 0.16 | 25 g / 0.12 |
|---|---:|---:|---:|
| Dense aligned PCB, nine | 0 | 1 | 8 |
| Dense aligned wire, nine | 0 | 2 | 8 |
| Dense aligned wire, four | 0 | 0 | 6 |
| 25 mm aligned PCB or wire, nine | 0 | 0 | 0 |
| 25 mm shifted wire, nine | 0 | — | 2 |
| Dense shifted PCB, nine | 8 | — | 8 |
| Dense shifted wire, nine | 8 | — | 8 |

Shifted dense wire used 1.93–3.47 J winding energy vs 2.90–5.92 J PCB. Peak wire copper 13.84 W, worst endpoint 1.86 mm, minimum crowded SEL-2 excess 2.01 mN, no simulated drift. A sparse shifted failure exceeded the reserve limit with under 0.006 mm drift. Keep both tests. These are local controller screens using radial averaging, inherited 150 µH, a regulated supply and synthetic position samples. They omit hardware sensing, selector parasitics, thermal history and real feedback bias. Small changes in timing can change pass counts. No reliability estimate follows. The original three full-rim games still stop at 34/72, 22/88 and 9/112 plies on reserve, despite complete geometric routes.

[Restart bounds](../results/value_limits.csv) rank per-amp forward gain including friction relief, g = Fx + μFz. For the best k coils take the lesser of 1.5 Σ|g| and √(17/R) ‖g‖₂, clipping negative gain for one polarity. This is an upper bound over an 11 × 11 neighborhood with no torque or banking penalty. At 3.2 mm, 28 g, aligned origin, dense wire needs at least four signed sites for +x. One polarity fails even with nine. At the cell center two signed sites could suffice by this bound. Half a pitch farther along x the nine-site limit is only 28.3 mN against 43.95 required, implying at least 41 W for that directed restart. A shifted board can coast across a weak region. After an interruption require a verified lateral escape or stop for reconciliation. Arbitrary instantaneous planar commands need rank two, with extra independent constraints for suppression. Neither a universal channel minimum nor arbitrary restart has been demonstrated.

## Architecture comparison and elimination rules

All alternatives retain local play, controlled shutdown, passive cooling goal, protected cordless supply and separate position verification. Compare [cost scenarios](cost-model.md) at equal quantity. Price assumptions do not qualify parts. Each blocker vetoes release independently.

| Concept | Successful first cash | Function and construction | Limiting evidence and decision |
|---|---:|---|---|
| Original banked | $3,863 | 784 sites, 8 copper planes, 3,136 selectors, 784 digital sensors | Hard to repair, size and seam conflicts, selectivity stops games. Keep as control |
| PCB25 | $1,820 | 361 sites, 4 winding planes, 722 selectors, dense analog readout | Less depth but weak centered launch. Reject current geometry |
| Wire aligned | $1,519 | 784 sites, 1,568 selectors, four wire planes, modular carriers | Lower R, many terminations, heavy stalls. Keep as comparison |
| Shifted wire | $1,497 | 27² sites, 1,458 selectors, 784 analog sensors. Active span 433 mm plus winding diameter | Local passes, weak mid-path recovery, untested rim, sensor substitution and heat. First research choice |
| Spokes | $1,441 | 484 central sites plus 36 three-site branches, same dense sensing | $78 saving vs aligned wire. Diagonal corner reach, access past parked pieces and reverse extraction uncertain. Defer |
| Assisted | $1,266 | 484 core sites and sensors, manual removal | Saves $253 vs aligned. Loses autonomous storage, automatic return and rim supervision. Explicit fallback only |
| Diode matrix | $915 | 19² wire sites with 38 line switches, 361 diodes, 100 analog occupancy points | Optimistic floor excludes multi-channel arbitration. Cannot reproduce signed control or accurate feedback. Reject |

**Gameplay.** At least 24 captured pieces need homes in the observed workloads if never cleared, up to 30 original non-kings plus any inventory for promotion swaps. Keep 36 dynamic positions for comparison. Prior 16-slot plans exhausted accessible space. An outer stop can be passive only if reachable and recoverable. Route victim first, reserve extraction paths, use empty parking for blockers and reconcile before commit. Shifted centers end 8.33 mm inside the former outer centers. Run the terminal games with actual edge coverage, undo, reverse reset, failures and residual drift before crediting equal service. A cheaper perimeter is not the largest saving.

**Electronics.** For an ideal n × n resistive crossbar with one driven row and column and unused lines floating, symmetry gives adjacent current (n−1)/(2n−1) of selected and total input n²/(2n−1). At 28 this gives 49% ghosts and 14.25 times current. Diodes can isolate a single selected intersection but multiple rows and columns form unintended combinations. Sequential duty 1/k needs k times peak current and k times average copper loss for equal mean force absent current retention. Orthogonal long lines need only 56 controls but excite whole ranks or files. Linear field superposition provides no intersection-only attraction. Traveling waves, elongated tracks and staggered triangular arrays still need local suppression. A triangular grid at equal nearest spacing adds 15% sites. Revisit if measured weak regions demand it.

Price one common terminal per bank with two opposing FETs per other terminal, a floating gate, independent current measurement and break-before-make confirmed after decay. A shared terminal carries transients to every off coil. Reject if leakage, coupled voltage, body paths, turnoff energy, single short or routing defeat isolation. At 17 W wire copper, ΣI² = 11.74 A². With 0.2–0.7 Ω bridge plus two 25–75 mΩ switches expect 2.9–10 W conduction before switching, potentially worse than the original 2.34–7.81 W. Test off-current and thermal limits before sharing. [TI multichannel half bridges](https://www.ti.com/product/DRV8908-Q1) offer eight outputs, 1 A RMS each. Even one output per site needs 92 packages and a rated return rail. Shared polarity cannot independently brake and suppress. Keep independent protected channels for tests.

**Manufacture.** Separate wound modules avoid cutting overlapping traces. They move risk to placement, insulation, 1,458 end connections, bending and plane flatness. Use removable testable strips with staggered boundaries, continuity and isolation checks and timed replacement. Verify ten specimens and actual processing time before a jig. Flex or laminated pairs preserve routing precision at unknown bonding cost. Stacking cheap thick boards loses pull at depth (−2.32 mN at 1.6 mm pair spacing and 3.2 mm gap). Doubling trace thickness halves cold resistance at fixed width but needs etch clearance. Stamping needs tooling, insulation and a return crossing. Soft returns or bias may increase gradients but add mass, detents, hysteresis and sensor bias. Defer until air-core data justify them. [PCB planar coil research](https://pubs2.ascee.org/index.php/IJRCS/article/view/936), [MIT's Actuated Workbench](https://tangible.media.mit.edu/project/actuated-workbench/) and [Beckhoff XPlanar](https://download.beckhoff.com/download/document/catalog/Beckhoff_XPlanar_e.pdf) motivate distributed field control. None supplies evidence for these cost, gap and crowded chess requirements.

**Sensing.** Two independent scalar gradients are a local minimum for planar tracking with known height and strength. Free height and moment need more observations and robust redundancy. Sixty-four occupancy bits plus inventory and legal history can constrain human moves but cannot localize a displaced piece or identify swapped pieces. [Earlier evidence](sensing-review.md) gives 45/48 trials at 16.67 mm vs 33/48 at 25 mm. Keep local high-rate tracking with background intrusion monitoring. Price 49 multiplexers and buffered ADC paths for 784 linear Hall points. A 100-point window per 8 ms needs at least 12.5 ksample/s plus 6.84 ksample/s for the other 684 every 100 ms, before settling and blanking. Prove range, calibration, switching rejection, latency and fault detection on held-out positions. Analog sensing has **not** repeated digital results. Retain digital Hall or MR if residuals demand it. Passive coils cannot see static pieces. Active impedance requires isolation, excitation, references and temperature compensation. [Existing sensing review](sensing.md) and [resonant identification patent](https://patents.google.com/patent/DE4207534A1/en) support testing hybrid inventory later. Stop on ambiguous identity and require guided reconciliation.

**Support.** Benchmark one MCU with deadline isolation and a small offline engine against a sleeping local coprocessor. [Pico 2](https://www.raspberrypi.com/products/raspberry-pi-pico-2/) starts at $5, a controller price anchor only. Keep speech and wireless optional. [Earlier duty model](control-review.md) reduced assumed mean load from 7.27 to 0.80 W with windowing. Four hours at 80% usable energy implies ≥36.4 vs 4 Wh before design margin. Do not resize the pack until analog bias, hot paths, transient sag, reset and full games are measured. Compare an integrated [power path](https://www.ti.com/lit/gpn/BQ25792) with separate conversion. Retain independent protection. Check battery proximity, induced heating and removable access at 25 and 30 mm.

## Reproduce and stop

Use the [Python environment](../README.md). Generated tables are local screens, separate from Motion Lab's historical measured-variable definitions.

```sh
python -m simulation.cost_audit
python -m simulation.value_cost
python -m simulation.value_motion
python -m simulation.value_phase
python -m simulation.value_limits
python -m unittest discover
python -m simulation.evidence --check
```

Decide now to retain signed dense actuation and the autonomous objective for testing. Analytical bounds remove simple matrices and limit claims about restart. Targeted simulations justify comparing shifted wire and shifted PCB. Stop broad sweeps. Force, friction, switch isolation, sensing and heat need measurements. Manufacturing cost and yield need independent review, timed builds and quotations. Reopen the choice if poor repeatability erases the wire saving, a PCB quote undercuts it, or recovery cannot be made reliable.
