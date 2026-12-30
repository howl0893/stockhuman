# M2.7–M2.8 · Can the board finish a chess move?

A legal turn may need several starts, detours and stops. Use the offline [Motion Lab](../Stockhuman.html) to compare failed transfers with successful alternatives. These are seeded Python simulations of short lines. No hardware performance or full-game success rate has been measured.

## Evidence and decisions

The [opening study](../results/openings.csv) starts each line independently. Within the line all bodies remain present, including captured pieces. Standard starting positions use 32 compact pieces of **18 g each** and a one-square perimeter, increasing the dense array to **784 sites**. The repeated rook fixture uses two kings, two rooks and 484 sites. Each row below is one deterministic sequence. A ply is one side’s move.

| Workload | Legs passed / attempted | Plies confirmed / requested | Copper J | Peak winding °C | Replay |
|---|---:|---:|---:|---:|---|
| Italian through O-O | 16/16 | 7/7 | 31.17 | 26.51 | 39 |
| Ruy López through Bxc6 | 16/16 | 7/7 | 31.10 | 26.42 | CSV |
| Queen’s Gambit through dxc4 | 5/5 | 4/4 | 11.45 | 22.66 | 40 |
| Sicilian through cxd4, nearest slot | 11/12 | 5/6 | 62.67 | 77.65 | 43 |
| King’s Indian through d6 | 12/12 | 8/8 | 18.39 | 22.81 | CSV |
| Rook return cycle | 12/12 | 12/12 | 18.62 | 30.32 | 41 |
| Knight return cycle | 40/40 | 9/12 | 52.29 | 28.95 | CSV |

**Route choice changed the capture result.** In 43 the displaced pawn was fractionally closer to the south edge. The planner chose a three-leg detour ending at (150, −50) mm. The final storage leg stalled near the corner and consumed 38.12 J. In 44 the controller requested zero current at 0.640 s, cutting total loss to 27.76 J and peak temperature to 26.66 °C. The capture remained unconfirmed. In 46 it prioritized a clear straight route to (−50, 150) mm. Both storage and capture completed, giving 11/11 legs, 6/6 plies, 23.47 J and 24.06 °C. Favor clear direct storage in further trials. A watchdog still matters if a destination becomes inaccessible. This software experiment offers no independent electrical protection.

**Parking policy matters.** In 39 the bishop moves aside for Nf3 and returns. In 45 a tie between equally close blockers favors the smaller base. Moving the pawn instead shortens Nf3 from five legs to four. The Italian line took 27.13 J and 27.41 s versus 31.17 J and 31.37 s. The 45 trial also enables the watchdog, which never trips. In 42, using the full estimated stopping distance instead of 65% left the knight 2.075 mm from its waypoint. The bishop remained displaced.

**Restore to a square target.** In the [return comparison](../results/alternatives.csv), restoring each blocker to its previous physical position accumulated 2.616 mm of offset at ply ten. All individual legs had passed. Targeting its logical square center with a real simulated return completed 48/48 legs and 12/12 plies. Final worst offset was 1.625 mm. No coordinates are reset. This warrants further repetitions under varied friction and feedback.

## How the backend works

1. [Rules](../simulation/game.py) parse SAN or a PGN mainline. The [planner](../simulation/routes.py) tries direct paths, then one or two waypoints on a 25 mm grid, minimizing distance at the first feasible waypoint count. The swept segment must clear every circular base by 2 mm. A 28 mm knight cannot pass centrally between two 24 mm pawns 50 mm apart with this margin. The planner can park one obstacle on an empty square, transfer the mover, then restore the obstacle. It stops at the first feasible relocation. It cannot prove global infeasibility.
2. Captures store the victim first. En passant uses the off-target pawn. Castling moves king then rook, with the lane available for detours. The [geometric comparison](../results/routes.csv) uses ideal waypoint endpoints with and without the ring. The physics backend replans every ply from actual positions and rechecks each leg. Square-centered routes can differ from the executed plan. Rounded corners, continuous curves and multiple simultaneous relocations remain open.
3. [Execution](../simulation/motion/sequence.py) carries position, stable ID, per-piece friction estimate, sensor random stream, coil temperatures by absolute location, energy and elapsed time. The filter reacquires each mover after rest. Initial and parked locations supplied to planning are exact, an optimistic assumption. Feedback during travel uses delayed noisy samples. Nominal travel takes 0.25 s + 12.5 ms/mm plus a 0.5 s observation tail. Heat starts at 20 °C with no cooling. Winding-average temperature is a model diagnostic. It misses local hot spots, board heat flow, switches and ambient variation.
4. Each leg checks every integration step and requires continuous rest, zero final velocity and current before proceeding. Monitor drift per leg and across the ply for untouched pieces. After the last leg verify every piece against its square or storage slot within 2 mm. Only then update FEN and storage. A failed move leaves prior logical state and actual final physical state, including partial transfers. Stop for reconciliation. Do not blindly retry or rewind.
5. Report successful legs, committed legal plies, complete requested sequences, and completed unassisted games separately. The later [terminal game review](system-evidence.md) completed three geometric games. Physical simulation stopped before checkmate. Complete automatic reset remains unverified. As an illustration, independent 99% leg success would give only about 22% for 150 legs. Errors and heat can be correlated.

## Reproduce and extend

After [Python setup](../README.md) use fresh output paths. The sequence CLI enables the watchdog. The three optional policy switches below select the alternative strategies. For a historical PGN, the first game and its mainline are used. Omit the ply limit to attempt the whole line. Generation and replay memory grow with recorded samples.

```sh
python -m simulation.motion.sequence italian.json --opening 'Italian Game' --small-first
python -m simulation.motion.sequence capture.json --opening 'Sicilian Defense' --direct-storage
python -m simulation.motion.sequence return.json --san 'Nf3 Nf6 Ng1 Ng8' --recenter
python -m simulation.motion.sequence game.json --pgn game.pgn --plies 8
```

Load the JSON in Motion Lab. A planning refusal before any motion produces a diagnostic JSON without playable frames. Use [rebuild instructions](replay.md) for catalog studies.

## Next planning experiments

Use hard constraints for legal state, swept clearance, support, parked reserve, current, temperature and restoration. Rank feasible alternatives by number of relocations and starts, then simulated time, energy, peak temperature and residual margin. Evaluate sensitivity to the ranking. Compare curved corridors against short stop-start paths. Expose manual assistance when the lane fills or no route exists. Promotion currently stops before motion for a manual exchange. Model reserve inventory before autonomous promotion. For undo, reverse the confirmed transfer log with new collision checks and retrieve the stored victim. For reset, solve matching among interchangeable pieces and schedule cycles using a buffer. Both require sensed identity and a recovery procedure for displaced, absent or partially stored pieces. See the [decision record](decision-2026-12-16.md).
