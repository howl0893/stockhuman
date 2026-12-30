# M1 · What do fewer windings and peripheral storage buy?

A sparse board can use fewer switches but demand more energy or fail to launch. A capture lane changes the whole board envelope. Compare alternatives at the same driver limits before pursuing layout.

See the [current system and cost review](system-evidence.md) for complete-board estimates. The initial comparison below preserves earlier assumptions.

## Initial screen

The [24 cost scenarios](../results/architecture.csv) estimate **sensitivity only**. The following arbitrary USD inputs make tradeoffs reproducible without vendor quotes. Assume $100 per 400 mm square at eight winding layers, proportional to area and winding layers, $0.25 per switched site and $6 per independent current output. Replace them using the arguments of [rows](../simulation/economics.py). These figures omit extra routing layers, drivers beyond the model, sensing, return paths, thermal management, panel yield, labor, enclosure, tax and shipping. They are unsuitable as a product budget.

| Pitch | Winding layers | Central sites | Nine outputs | With one full peripheral ring | Nine outputs with ring |
|---|---:|---:|---:|---:|---:|
| 25 mm | 8 | 225 | $210.25 | 361 | $300.50 |
| 16.67 mm | 8 | 484 | $275 | 784 | $406.25 |
| 25 mm | 4 | 225 | $160.25 | 361 | $222.38 |
| 16.67 mm | 4 | 484 | $225 | 784 | $328.12 |

The ring adds 36 nominal parking squares, 50 mm per side and 56.25% surface area. Parked pieces still obstruct passage. The 500 mm square is a working envelope with visible storage and no allowance for trim. A single side strip would need only 22 × 25 = 550 dense sites and 400 × 450 mm, but eight slots cannot hold every capture. Two opposite strips would give 616 sites and 16 slots. A manual removal policy avoids this extension and interrupts autonomous play. Test separate transit lanes or compact off-board storage before treating all 36 ring slots as usable.

### Copper and escape limits

The [original winding](handoff.md) uses four depth groups of two layers each. The four-layer challenger uses two checkerboard groups with outer radius pitch/√2 − 0.40 mm. Recompute turns, resistance and magnetic response, retaining the same feeds. In the [dynamic screen](../results/adaptive.csv) **both four-layer variants failed all eight cases each**. The 25 mm variant also has an inconclusive negative conservative intercoil bound. A different terminal or winding layout could change this result.

Two feeds and an inner through connection per site imply 968 feeds and 1,452 pad positions at 484 sites, rising to 1,568 and 2,352 with the ring. For perimeter drivers the inner 20 × 20 dense array must route 800 feeds across its boundary. At 0.45 mm track pitch an empty dedicated layer fits at most about 2,960 straight transverse slots by this simple count. This is only a congestion screen. Vias, corners, return pairing, pad keepouts, local bottlenecks and switches consume that space. Moving drivers inward trades routes for electronics, heat and area. Cutting nine outputs to four saves $30 under this model without removing site switches.

The [published JLCPCB capability table](https://jlcpcb.com/capabilities/Capabilities?type=1) separates copper weights and special coil rules. General multilayer spacing does not establish acceptance of a 2 oz winding. Stress the assumed 0.30 mm trace at +20% width with fixed centers, holding the desired 0.15 mm gap. The nominal spare turn clearance of 27–33 µm for eight layers becomes a **27–33 µm deficit**. This is a sensitivity case, not a yield prediction. Check vendor-specific coil rules, inner pad and hole clearances, plating and dielectric stack before using prices.

## Next check

Run `python -m simulation.economics` after [setup](../README.md). Vary unit costs separately. Test a wider turn pitch against magnetic losses, explicit differential feed escape, segmented edge coverage, seams and a local switched tile. Require current, temperature and noise performance with real return geometry before preferring a manufacturing process. M1 remains open.
