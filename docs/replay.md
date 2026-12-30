# M2.3–M2.5 · Motion lab

Use this lab to inspect physical predictions and failures before ordering hardware. The browser plays saved Python samples. Changing camera speed or materials leaves the underlying motion untouched.

## Choose a workspace

Open the [offline lab](../Stockhuman.html). **Experience** keeps attention on the board. **Engineering** keeps the selected object and failure jumps together. Expand **Validation & comparison** to select a reference and inspect limits. A new primary run clears the previous overlay. **Power & temperature** appears for powered runs. **Board & appearance** groups thickness, seated camera, battery badge and finishes. Run numbers are stable across the grouped menus.

- **59–61** show the first storage leg at ply 39. Choose 60, select 61 as reference and click SEL-2 to jump to the first violation. Click *Inspect b2* to select the affected piece at the saved sample at or before minimum reserve. IDs refer to original squares. Run 59 uses the smaller array. Compare equal elapsed time carefully because the routes end at different waypoints.
- **62–63** compare the same 2.7 mm gap under two loads. Inspect the stall warning and speed. The stress case also changes friction and offset. See the [controlled comparisons](decision-2026-12-29-feasibility.md) for isolated factors.
- **48** adds *Sensor error · offline* to Telemetry. Python estimates XY every 8 ms with a 12.5 mm probe pitch and 5% residual interference. The plot connects samples. A dash between samples means no estimate at that frame. The estimate did not control the motion.

### Inspect starting force and magnetic feedback

- **63 and 64** share the same 28 g load, offset, seed and 2.7 mm gap. Compare Speed and Copper loss to see when launch assistance breaks static friction.
- **65** uses delayed magnetic position estimates in the control loop. Select *Observation age* to inspect elapsed time since acquisition of the last delivered sample. *Validation & comparison* reports accepted-fit error, clipped readings and rejections. The [integration study](decision-2026-12-29-integration.md) explains why this differs from the offline overlay in 48.
- **66** injects an 80 ms interruption. Click *CTL-1 lost tracking* at 0.427 s, then *Position recovered* inside Validation & comparison. At 0.496 s tracking has a fresh estimate. Drive remains inhibited. Watch the remaining travel and end error.

## Investigate sensing

Use **Engineering → Sensing** to inspect where an estimate comes from. The inspector pauses the main replay and opens an independent collection of [Python experiments](sensing.md). Close it to return to the original frame. All data is simulated.

1. In **Compare · Queen · architecture**, select **Hybrid 25** and compare **Hall 25**. Scrub to 0.440 s. Change the signal layer without moving time. The two observers see the same movement and currents. Purple shows the comparison estimate. Try **All probes 25** to see the cost of retaining readings close to uncertain neighbors.
2. Click any probe or choose its XY coordinates. The map samples Bz at discrete points 3 mm below the first winding or pickup voltage at individual windings. No spatial interpolation. Color uses the square root of absolute magnitude up to the selected range. Red fills indicate positive values. Red rims flag clipping independently of color range. A slash marks a parked exclusion, missing probe or unavailable winding. Only dark green rims contributed. The broad gray circles are illustrative parked footprints. Coordinates increase right and up from A1 in mm.
3. Use ×10 to enlarge vectors from green truth to blue last delivered estimate, orange prediction and purple comparison. Numerical values and physical trajectory stay unscaled. Large errors can leave the map. The time plot connects saved present errors, including stale estimates. Click the plot or use Home, arrows and Space outside form inputs. Steps are 4 ms. Event buttons land on the first available frame at or after the event.
4. The map shows the latest acquisition. The delivery row shows the acquisition timestamp of the last delivered estimate and its age. Fit error compares with truth at acquisition. Travel is displacement since then. Present error includes both and need not equal their sum. RMS and maximum fit errors cover accepted samples only. Check rejection counts and inhibition before interpreting small errors.
5. **Feedback · Queen · Interruption** runs the observer in the loop. Jump to tracking loss and data resumption. The drive stays inhibited. **Compare** and **Manual** show hypothetical predictions on fixed motion. **Manual · Lift** illustrates field loss, while **Slide** with Hybrid 25 shows how ordinary sliding can produce a similar indication. Passive starts from an assumed square and cannot establish occupancy.

### Inspect a rolling scan

The last four **Scan** experiments show independent closed-loop runs on a 16.67 mm array. Switch among them at the same elapsed time. Probe inspection reports individual measurement time and scan end. Negative times show the assumed stationary pre-roll. A bank can be 4 ms older than the displayed scan timestamp.

Compare **Timed current** with **Wrong timestamp** at 0.548 s. The second has tripped. Compare **Fixed calibration** with **Adaptive calibration** near the end. The former stalls despite continuing to accept readings. See the [study and limitations](sensing-review.md).

## Check the cordless design

Open [Stockhuman.html](../Stockhuman.html) locally. The continuous 500 × 500 mm wood top includes a 50 mm sliding border. The 400 mm inlay and piece coordinates remain unchanged. In Engineering, enable Actuators to see actual grid extent. Use Board envelope and Seated view to compare 20, 25, 30 and 35 mm bodies with an 18 mm apparent edge. These controls change the exterior only. The 2D fallback cannot show depth.

- **47–52** include battery telemetry. Compare 49 to 50 in Engineering and click PWR-1 to see the rejected demand. Plot voltage, terminal power, current, charge, rail or net pack energy. At a rejected step the electrical loads describe demand. Delivered power is zero and the trace ends. Select 51 for external power. Toggle the badge in Engineering before entering Experience. Click it to expand. A separate hours estimate uses a fixed 0.8 W reference.
- **53 and 54** replay the same capture with 784 and 616 sites at 20% initial charge. Inspect which border coils actually exist. The sequence strip still totals copper J. Pack Wh carries through every leg. Runs 01–46 omit battery telemetry.
- **55 and 56** carry the same opening through kingside castling. Click O-O in 55 to inspect the failed rook leg at 1.278 s. Failed plies jump to the first recorded violation on the failed leg. In 56 enable Actuators to see the extra 54 sites. Use `--castle-lanes` with the sequence CLI for this coverage.
- **57 and 58** compare 220 and 4,700 µF at 20% charge. Plot Rail and select PWR-1 in Engineering. The inspector shows start-of-step energy, mean delivered and demanded power and predicted end voltage. A rejected step never becomes a position sample. [Model and assumptions](decision-2026-12-29-review.md).
- **Power lab** compares Python-generated duty estimates on a shared elapsed-time axis. Choose a profile and reference, scrub or play at 60× through 86,400×. Try Low charge or Hot · sustained CPU and click the event below the chart. The step cards report the primary interval. Reference traces end when their data ends. The thermal flag is an exploratory review threshold. The packaging comparison is independent of the workload. Hover over a stack segment for its allowance.

Battery runs retain stockhuman/1 or stockhuman/sequence1 with optional supplyModel and per-frame battery data. Power is positive on discharge. Energy fraction, usable Wh after reserve, open circuit and terminal V, A, W, signed net depletion Wh, efficiency fraction and six temperatures in °C are computed in Python. The thermal node order is winding zone, PCB, driver, pack, processor and surface. Use [power reproduction commands](cordless.md) after regenerating the original catalog and before the final bundle.

## Start with three comparisons

Open [Stockhuman.html](../Stockhuman.html) in a modern desktop browser. The offline copy contains Three.js, the catalog and field data. Chrome with WebGL 2 was used for testing. A top-down 2D fallback offers basic replay if WebGL fails.

1. **Experience** — choose 02 and 32 in turn at 1× for two E2–E4 pacing choices. Orbit by dragging, right-drag to pan, scroll to zoom. Try Follow or Low angle. Set material preferences in Engineering before switching.
2. **Engineering** — choose 14, Detail, Actuators, Ghost pieces and Forces. Pick a coil from the inspector or click a visible winding. Inspect its current, temperature, location, polarity and layer pair. The timeline uses saved samples. Space toggles playback, arrows step and Home restarts. Click the chart to scrub.
3. **Validation & comparison** — keep 14 selected and compare 25. Orange denotes the reference mover and chart at the same elapsed time. The primary run sets the timeline length. Swap them to see the longer finish. Click a violation to jump to the first recorded occurrence. Compare 22 for neighbor drift, 23 for support loss, 29 for a collision and 33–35 for strict driver allocation.

The chart follows the mover except for global quantities and selected coil current. Coil comparisons use the same array index, which can refer to different locations across scenarios. Check coordinates before interpreting. The selected coil current defaults to the first site. Drift magnification changes the drawing of parked pieces only and is labeled. Return to 1× for geometry checks.

## Follow a chess sequence

Select 39 to play seven Italian Game plies. The strip below the scene shows SAN in move order. Click Nf3, then use the chevrons to inspect parking, waypoint stops and restoration. Press Play to advance through recorded legs automatically. Restart returns to the beginning of the line. The timeline, step buttons, requirement events and pass badge apply to one leg. The strip reports the final confirmed ply count, any failed move in rust and running time, copper loss and hottest winding across the board. The Energy and Winding peak chart signals include prior legs. IDs refer to starting squares. The extra wooden border depicts the assumed peripheral storage area.

In Engineering, expand Validation & comparison and compare 39 to 42 at the second Nf3 leg. Try 43 against 44 on the third leg of cxd4 and click the shutdown event in 44. Compare 46 for a different storage destination and 45 for a different knight route. Sequence references align on ply index, pre-move FEN, UCI move, physical task, identity and target. Incompatible legs have no overlay. Each matched trace starts at local time zero. Totals for failed runs include only attempted legs.

[Generate your own sequence](sequences.md) from SAN or PGN in Python, then load the resulting JSON. Save exports the full sequence. The viewer never computes legal moves or interpolates a route. The original 35 runs keep their numbers. Runs 36–38 compare [adaptive control](adaptive.md) and 39–46 cover chained execution.

## Reading the display

- The board uses procedural materials and illustrative silhouettes scaled to the specified height and base. Real finishes, contact shadows and piece styles are undecided. Piece positions are in the board plane. The model does not predict body rotation. No interpolation between mechanical samples smooths out stick-slip. A slow render can skip displayed samples. Step to examine the complete saved sequence.
- Orange and cyan winding colors indicate positive and negative current. Brightness is illustrative. Outlines away from the simulated corridor mark other grid locations. Detailed turns use 32 segments per turn for display. Eight layer filters use 0.20 mm pair spacing and 0.45 mm pair-to-pair increments.
- The Bz view sums current-weighted Python field kernels at the magnet center height for the 2.7 mm gap. It shows the vertical coil field only and omits permanent magnets. Color saturates near ±1.88 mT. The optional field lines show single-coil XZ sections from Python for the selected or strongest coil. They show shape, not an instantaneous multi-coil field solution. Gray indicates an idle source.
- Force arrows show the magnetic resultant at 0.85 mm/mN. Gold marks the center of mass, blue marks the magnet and +Z axis, green marks the support footprint and orange rings show collision bounds. Support use above one ends the run. The chart and events remain unscaled.

## Generate a different run

After the [Python setup](../README.md), run the following from the project root. CLI cases are zero-based, so viewer 14 is case 13. Choose a new output filename each time. Use **Load run** and **Save** for standalone JSON exchange.

```sh
python -m simulation.motion.custom queen20.json --case 13 --name "20 g queen" --mass 20 --base 30 --height 65 --com 0.30 --duration 1.25 --strict
python -m simulation.motion.custom --help
```

Geometry uses mm, mass g, COM a fraction of height, time s, noise mm, inductance H and slew A/s. Use the CLI for physical changes. The renderer never reruns a simulation. Rebuild the reference outputs and offline file in this order. Commands replace generated files.

```sh
python -m simulation.motion.experiments
python -m simulation.motion.field_check
python -m simulation.motion.lines
python -m simulation.motion.verify
python -m simulation.motion.workloads
python -m simulation.motion.alternatives
python -m simulation.motion.bundle
python -m unittest discover -v
```

For browser development use `python -m http.server 8943 --bind 127.0.0.1 --directory viewer` and open [localhost](http://127.0.0.1:8943/). The native ES modules use the locally included [Three.js 0.180.0 license](../viewer/vendor/LICENSE). No build service or npm install is required.

## Replay contract

The [engine](../simulation/motion/engine.py) emits stockhuman/1 JSON. The [catalog](../viewer/runs/index.json) lists metadata. Each run contains config and seed, piece codes in index order (uppercase white), props as height, base diameter, mass and COM height, start and goal, coil sites and pair indices, winding paths, summary metrics, first violation times and frames. A1 is (0,0) mm with +X toward H1 and +Y toward A8. The mover is piece zero.

Each frame records time t in seconds, x, v, a as XY arrays in mm and derivatives, f as Fx, Fy, Fz in mN and Tx, Ty in mN·mm, fr as friction XY, stuck flags, normal load in mN, support utilization, average amps, winding temperatures in °C, target XY, power W, cumulative energy J, minimum clearance, target error and maximum current neighbor displacement in mm. State and temperature are at step start, forces and currents refer to the next interval. Samples are ordinarily 4 ms apart plus event and terminal samples. A single step in the viewer advances one saved sample. The first invalid sample is retained.

For a future hardware adapter, preserve timestamps and channel mapping, add source, calibration, units, uncertain and missing observations, and version the schema. Keep measured positions separate from estimates. Current support covers simulation files only. There is no live hardware connection.


### Sequence contract

The [additional catalog](../viewer/runs/sequences.json) lists independent stockhuman/1 trials and stockhuman/sequence1 files. A sequence carries source simulation, requested and confirmed counts, ordered moves, final physical coordinates, residual velocities and currents, and the last confirmed FEN. Each move records SAN, UCI, FEN before and after, committed storage, physical steps and any stop reason. Each physical step is a stockhuman/1 run with stable IDs, task, timeBefore in seconds, energyBefore in joules and tempBefore in °C for the previous board maximum. Sequence samples are ordinarily 16 ms apart plus events and terminal state. Checks use the 1 ms integrator. The plots cannot resolve every current peak. Missing optional controller settings in older files use the original defaults. Heatmaps and field lines use the original eight-layer kernels and are disabled for the four-layer challenger.
