# M3.11 · What would a board actually cost?

This model helps an owner compare one successful personal build, a commercial build and the cash needed to reach it. USD per board, no orders or quotations. [Architecture decision](cost-architecture.md) · [Experiment gates](../experiments/README.md).

## Reconcile the reference first

[Independent arithmetic check](../simulation/cost_audit.py) reconstructs 10 totals from the frozen subsystem lines, joint populations and yields without calling the original pricing function. It checks consistency, not market validity. Independent human review and vendor validation are outstanding. See [all quantities](../results/value_audit.csv) and [ranked sensitivities](../results/value_drivers.csv).

| One banked board | USD | Cumulative share | Commercial saving if line falls 25% |
|---|---:|---:|---:|
| Continuous stack and boards | 1,200 | 22% | 375 |
| Loss at 80% usable | 1,066 | 41% | 266 |
| Control and support, 784 × $0.975 | 764 | 54% | 239 |
| Integration and test | 650 | 66% | 203 |
| 784 magnetic ICs × $0.72 | 564 | 76% | 176 |
| 3,136 FETs × $0.15 plus nine bridges × $1.17 | 481 | 85% | 150 |
| Wood, pieces and magnets | 340 | 91% | 106 |
| Batch setup | 250 | 95% | 63 |
| Compute and protected power | 220 | 99% | 69 |
| 26,800 assumed joints | 43 | 100% | 13 |

BOM $3,570 plus placement and setup gives $3,863 first success with personal integration. Commercial cost divides BOM, placement and integration by yield then adds setup. Yield burden is derived, so never sum the savings column. Full-board scrap may overstate losses for replaceable modules. Cheap placement excludes screening and rework. Support is a placeholder with no routed netlist. The $224 commercial advantage over dedicated drive is smaller than the impact of a 25% support error. Replacing only the board allowance with $148 of wire and formers plus a $160 carrier saves $892 cash before new labor. The further $911 reduction in drive plus support for aligned wire depends on lower unit prices and floating switch circuitry. Halving selectors alone at frozen prices saves $235 on 784 sites. No such price reduction is guaranteed.

## Matched economic comparisons

Each entry gives **parts BOM / assembled manufacturing**. Manufacturing includes estimated paid build time, placement, losses and setup. The [machine-readable model](../results/value_cost.csv) also reports successful cash, counts, yield stress and savings relative to matching categories. Assisted and matrix rows sacrifice functionality.

| Concept | 1 | 5 | 10 | 100 | 1,000 |
|---|---:|---:|---:|---:|---:|
| banked | 3570 / 5578 | 2663 / 3771 | 2250 / 3037 | 1683 / 2043 | 1317 / 1520 |
| dedicated | 3751 / 5802 | 3021 / 4189 | 2640 / 3477 | 2129 / 2519 | 1756 / 1975 |
| PCB25 | 1682 / 2476 | 1368 / 1918 | 1185 / 1607 | 876 / 1100 | 667 / 801 |
| wire | 1370 / 4174 | 1166 / 3215 | 1025 / 2439 | 817 / 1362 | 656 / 942 |
| shift | 1349 / 4007 | 1149 / 3089 | 1010 / 2352 | 803 / 1324 | 645 / 920 |
| spokes | 1297 / 3590 | 1090 / 2757 | 958 / 2118 | 769 / 1230 | 618 / 863 |
| assisted | 1128 / 3115 | 937 / 2375 | 824 / 1828 | 644 / 1049 | 510 / 726 |
| matrix | 792 / 2406 | 632 / 1786 | 567 / 1377 | 444 / 773 | 348 / 522 |

[Price vectors and assumptions](../simulation/value_cost.py) are scenarios, including interpolated small-lot discounts. One-off shifted wire assumes $83 wire, $65 carrier fixtures, $160 electronics PCBs, $313 switching, $354 sensing, $40 offline control, $105 energy system, $95 finished wood materials, $75 set with magnets and $60 harness. Add $28 placement and $120 batch setup. Owner time 60.6 h at $35/h adds $2,121 equivalent integration. The wire allowance is four minutes/site plus twelve hours integration. At 1,000 it assumes 18 seconds/site plus 2.5 hours integration, requiring unpriced automation. Every additional minute/site costs $425 commercial labor before loss. Apply separate engineering hours × actual rate, e.g. 100 h × $60 adds $6,000 development value, never charged as repeat assembly. Add jig, programming, DFM, compliance and tooling NRE divided by actual volume. $10k adds $100 at 100 units. No warranty, sales overhead or retail margin included.

Shift first success $1,497 before freight vs $3,863. Allow $60 freight, illustrative 8% combined tax/duty and 15% contingency for $1,934 planning cash. A 50% increase in winding, boards, switching and sensing raises first attempt to $1,984 before landing, about $2,539 reserved. These are scenarios, not a statistical range. Repricing wood, compute and power at old assumptions adds $245 before landing. At 90% usable, manufacturing is $4,007 vs $4,493 at 80%. Compare 28% one-off manufacturing and 40% volume manufacturing reductions with 61% personal cash and 51% volume BOM reductions. A 73–86% reduction against commercial prototype cost mixes bases when compared to unpaid assembly. $800–1,500 cash requires 61–79% off successful cash. $250–500 parts requires 62–81% off the old $1,317 volume BOM.

## Work backwards from $400

[Allocations](../results/value_targets.csv) scale the owner's eight lines to $250 and $500 too. At 729 coils and 784 sensors, $100 winding gives 13.7 cents/site, $55 switching 7.5 cents/site and $40 sensing 5.1 cents/site before shared costs. At 1,000 units shifted wire plus carrier costs $113, drive $122, sensing $244 and everything else $166. Even free sensors leave $401. To reach $500 with the other lines unchanged sensing must cost ≤$99, roughly 280 positions with $16 overhead and $0.27 + $0.34/16 each (before rounding). At $40 the same assumptions allow 81 with six muxes. At $55 drive less $27 shared and $0.13/site buys 215 sites. $100 less $43 carrier and $20 former buys about 536 coils at $0.069 copper each before spool rounding. No qualified architecture fits all three.

At 482² mm the entire $100 allows $430/m² finished, or $54 per copper-layer m² if spread across eight layers by area. Scaling the old $240 board assumption linearly would buy 0.097 m² at eight layers or about three layers over the footprint. This is a negotiation threshold only. Four depth families with paired traces require eight planes. At 95% usable a $500 assembled ceiling would permit only $471 before $4 setup, already below shifted material cost. No attainable yield fixes that. A 99% chance of zero bad sites across 729 independent sites needs 99.9986% good sites individually. Design for continuity test, replaceability and isolation before bonding.

## Procurement evidence and limits

US catalog observations during review. Refresh prices, lot minimums, freight and qualification before any release.

- [Small magnet wire spool](https://www.digikey.com/en/products/detail/remington-industries/32HNSP.5/11614982) $30.79 and [2.5 lb spool](https://www.digikey.com/en/products/detail/remington-industries/32HNS2-5/11614230) $82.75 for about 3,722 m. Model rounds up spools including 12% extra length. [Self-bonding wire](https://www.elektrisola.com/en/Selfbonding-Wire/Info) could simplify handling but needs a separate quote and process trial.
- [Linear Hall](https://www.digikey.com/en/products/detail/diodes-incorporated/AH49FNTR-G1/4470723) $0.3667 at 100 and $0.27898 at 9,000. [16-way mux](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74HC4067BQ-118/2034124) $0.6106 at 100. [Shift register](https://www.digikey.com/en/products/detail/texas-instruments/SN74HC595DR/562919) $0.3365 at 100 covers logic only. [Marketplace FET](https://www.digikey.com/en/products/detail/goodwork/AO3400A/29516530) $0.02426 at 3,000 is a price comparison only. Verify traceability, drive voltage, transient and hot resistance. Volume assumptions below catalog need negotiation.
- [Existing PCB, assembly and bridge sources](system-evidence.md) establish dimensions and fee anchors. [JLCPCB thickness and introductory pricing](https://jlcpcb.com/resources/pcb-thickness) cannot price special copper or a full stack. Request comparable quotes only after authorization for accepted thickness, finished conductor, electrical test, failed-piece handling, termination, pick and place, connectors and rework at all five volumes. No RFQs sent.
