# System evidence · physical scale, cash and game coverage

A small force experiment and a finished board answer different questions. This screen helps the owner decide what is worth validating and which costs need quotes. All currency is USD. No part, fabricator, topology or layout has been selected.

## Minimum experiment and cost

[Itemized cash allowances](../results/system_prototype.csv) assume borrowed instruments, existing computer and unpaid development. Check existing stock and metrology first. These are planning allowances. No supplier has reviewed the winding.

| Increment | Low | Base | High | What it can decide |
|---|---:|---:|---:|---|
| Materials and magnet carriers | 5 | 27 | 60 | Sliding friction, geometry and passive disturbance |
| Single winding, test fixture, channel, protection and shipping | 70 | 170 | 380 | Current response, force, normal load, heating and layer depth |
| Combined first evidence | 75 | 197 | 440 | Whether a calibrated handoff experiment is justified |
| Instruments if unavailable, additional | 200 | 600 | 1,600 | Force and position resolution, supply and synchronized capture. Seek loan access first |
| Later overlap patch, additional | 230 | 650 | 1,500 | Whether current can transfer across sites with a parked neighbor |

The first test can use a restrained magnet and a single signed drive channel. Compare against the [single-winding force map](../results/system_coupon.csv). With the 0.51 mm pitch, 10 × 2 mm magnet and −10 mm offset, the 2.7 mm gap produces 38.31 mN/A lateral and −18.39 mN/A vertical. Pulling downward increases friction. At the modeled 1.5 A limit, 28 g and static coefficient 0.16, the lateral surplus is 9.10 mN. Centered lateral force is effectively zero. Use the signed normal component. The separate optimistic column assumes favorable vertical polarity.

| Top copper to magnet face | Copper plane separation | Pull surplus at −10 mm |
|---|---:|---:|
| 2.7 mm | 0.2 mm | +9.10 mN |
| 3.2 mm | 0.2 mm | +3.63 mN |
| 3.2 mm | 0.4 mm | +2.66 mN |
| 3.2 mm | 1.6 mm | −2.32 mN |
| 4.55 mm | 0.2 mm | −8.20 mN |

The last row represents the deepest pair at the larger gap. These are static single-site values at one offset with a hypothetical return and no nearby pieces. A standard thick coupon may reverse a conclusion. Require measured conductor spacing, lead geometry and copper weight in the model before comparison. Use shims to emulate deeper layers. A single coil cannot demonstrate transport. See the [physical gates](../experiments/README.md).

## Construction and drive economics

The full rim has 28 × 28 centers spaced 50/3 mm. The 450 mm center span plus about 32 mm winding extent requires about 482 mm before edge processing. A straight center split crosses 56 windings per axis in the [seam study](../results/seams.csv). Four interleaved families of two copper layers consume eight winding layers before distribution, feed escape and sensing. A 0.51 mm requested pitch leaves only 11 µm spare turn clearance in the [width stress](../results/turn_spacing.csv). Retain 0.54 mm as the lower-turn alternative. At the 0.92 mm terminal center separation, two 0.60 mm pads leave 0.32 mm between edges. A 0.30 mm finished hole with 0.254 mm annulus would require 0.808 mm pads, leaving just 0.112 mm. Separate via rules and plated component-hole rules during layout.

Published [JLCPCB fabrication capabilities](https://jlcpcb.com/capabilities/Capabilities?type=1) list 656 × 586 mm for six or more FR4 layers, general 2 oz multilayer clearance and distinct coil guidance for 1 oz. [Assembly limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) list 460 × 500 mm standard and 470 × 500 mm economic single boards. A roughly 482 mm square exceeds both short sides. Bare fabrication dimensions alone cannot establish a viable populated board. Compare an uninterrupted winding board with smaller electronics modules against a qualified large-format assembler. The former still needs 1,568 interconnects if every winding exits independently. A representative repeat cell must include its neighbors, real return, inner connection, two exits, registration allowance, protection, local power and a probe escape. Reject a cell with unresolved DRC errors or a stack that breaks the force budget.

[Driver screen](../results/system_network.csv) assumes a 17 W cold copper budget and 2.176 Ω per winding, so ΣI² is 7.81 A². At the same currents, conduction loss is ΣI² times complete path resistance. The [TI DRV8876 and DRV8874 family comparison](https://www.ti.com/product/DRV8876) gives 0.7 and 0.2 Ω example bridge paths. These are comparison anchors. No current-loop bandwidth or thermal performance is guaranteed.

| 784-site option | Hardware scale | Added conduction at 17 W copper |
|---|---|---:|
| Independent current bridge at each site | 784 bridges, at most nine simultaneously driven, plus local command distribution | 1.56–5.47 W |
| Nine fixed banks | Nine bridges, 18 bus conductors and 3,136 selector FETs assuming an opposing pair in each lead | 2.34–7.81 W |

Selectors assume 25–75 mΩ each, excluding gate supplies, hot rise, harness, current shunts and switching losses. At 1.5 A, one path with a 50 °C winding rise needs up to 5.41 V resistively. Inductive slew, flyback, startup and simultaneous bus faults require separate headroom. At 17 W the older peak driver approximation allows 1.85 W. Its power and thermal results cannot qualify either architecture. Nine banks must enforce decay before selection changes and cannot energize two same-bank sites independently. Reject an unisolated row-column matrix unless it can produce all required simultaneous signed currents with inactive currents bounded. A small bridge-per-site patch isolates the force question before spending on multiplexing.

## Full-board cost model

[60 cost cases](../results/system_cost.csv) combine site and probe counts, joint estimates, lot setup, first-pass yield, assembly and required subsystems. The [editable rates](../simulation/system_review.py) use distributor and process benchmarks, with explicit estimates where pricing is unavailable. The full-rim reference uses 784 probes at 16.67 mm. This omits the more expensive dense fallback. Both architectures still require a feasible actuator interconnect.

| Units | Dedicated base per board | Banked low | Banked base | Banked high |
|---:|---:|---:|---:|---:|
| 1 | 5,802 | 3,721 | 5,578 | 10,649 |
| 5 | 4,189 | 2,546 | 3,771 | 7,051 |
| 10 | 3,477 | 2,068 | 3,037 | 5,593 |
| 100 | 2,519 | 1,428 | 2,043 | 3,602 |
| 1,000 | 1,975 | 1,076 | 1,520 | 2,623 |

- [DigiKey Hall example](https://www.digikey.com/en/products/detail/texas-instruments/TMAG5273A1QDBVR/15666785) showed $0.7233 at 100 and $0.56421 at 9,000. [Bridge example](https://www.digikey.com/en/products/detail/texas-instruments/DRV8876PWPR/10270191) showed $1.1673 at 100. The one-off model applies that rate even to nine bridges, so obtain actual price breaks. [Magnet example](https://www.jc-magnetics.com/Magnet-disc-N52-10mm-2mm) lists $0.36 at 100 for a 10 × 2 mm disc. Verify grade, coating and variation before using any magnetic model. These snapshots are indicative, not quotes.
- [Published SMT fees](https://jlcpcb.com/help/article/pcb-assembly-price) give a $0.0016 per-joint benchmark. It covers only a placement allowance. For one full-rim banked board the central assumptions are $564 sensing, $481 bridges and FETs, $764 control and support, $1,200 boards, $220 compute and protected power, $340 finished wood, pieces and magnets, $43 placement and $650 integration and test. Divide by 80% usable yield, then add $250 lot setup. Board production, isolation, interconnect, yield, labor and negotiated volume pricing have especially low confidence. The board allowance assumes a viable manufacturing solution.
- Low and high scenarios scale standard parts by 0.8 and 1.3, custom costs and setup by 0.6 and 2, and change yield by +3 and −10 percentage points. These are correlated scenarios, not confidence intervals. The loss and price screens are independent. A low-resistance path may cost more. Removing 114 sites saves about $230 base on a one-off banked board with the same sensing and enclosure. The 670-site option cannot support all inventories.
- Excludes engineering time, design iterations, qualification, tooling beyond batch setup, compliance, freight on full boards, tax, warranty, retail margin and working capital. Every $100,000 of nonrecurring expense adds $1,000 per board at 100 units or $100 at 1,000. Even at volume this is presently a premium architecture. Establish an owner cost ceiling and obtain comparable bare stack, accepted assembly, selector and woodworking quotes before a large build. No vendor has been contacted.

## GAME-1 · Can a complete game run?

[Three fixed legal games](../simulation/fixtures/stress.san) begin with the same Italian castling line and end in checkmate. Generated with capture and check bias, these are storage stress cases. They exclude promotion, reset, manual mistakes and representative playing strength. [30 comparisons](../results/game_review.csv) distinguish planned geometry, assisted clearance and integrated physical motion.

| Fixture | Plies / captures | 17th capture at ply | 670 geometry completed | 784 geometry completed / legs | 670 / 784 motion completed |
|---|---:|---:|---:|---:|---:|
| 20 | 72 / 19 | 64 | 12 | 72 / 103 | 8 / 34 |
| 24 | 88 / 24 | 61 | 48 | 88 / 129 | 20 / 22 |
| 95 | 112 / 21 | 92 | 91 | 112 / 148 | 9 / 9 |

The 616 and 670 layouts have 16 side slots. Clearing the destination slot manually after every capture allows two of three games geometrically. Fixture 20 still blocks access before the second removal. Full-rim geometry has 36 positions and nominal room for up to 30 captured pieces. This does not guarantee access or promotion inventory. A manual on-square removal policy would be a different product behavior.

Motion uses 18 g compact pieces, 0.51 mm pitch, independent selection, seed 42, 20% charge, the delayed position-noise proxy, 0.81315 W active sensing, direct storage preference and persistent physical errors. All six standard attempts stopped on SEL-2. Reusing the heavy queen's launch boost on light pieces violates STB-1 on the shared first pawn move. These are correlated starts. No measured or rolling-sensor full game is claimed. At 148 legs even independent 99% reliability per leg yields only about 23% clean games. Count unassisted completions, interventions and recoveries separately.

## Reproduce

Use the [project environment](../README.md#run-python-experiments). The game study runs three workers. Inspect results before refreshing fingerprints.

```sh
python -m simulation.system_review
python -m simulation.game_review
python -m unittest discover
python -m simulation.evidence --check
```
