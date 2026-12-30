# M2.9 · Can a cordless board finish a game?

Motion peaks and average runtime pose different problems. A battery can store enough energy for hours while failing to supply a single launch. This guide is for evaluating both constraints before committing to an enclosure or electronics. Everything below is simulated or assumed unless explicitly attributed to a supplier.

## Decision

Keep **20, 40 and 60 Wh** in the investigation. Use 40 Wh as a comparison point and a dedicated motion controller with a sleeping engine computer as the reference workload. Keep the current loop and active sensing awake through verified rest. The energy estimate supports further study. Pack current capability, sensing, routing and packaging remain open. The [mechanical comparison](enclosure.md) explains the 25 mm target.

### Battery-aware motion

[112 trials](../results/power_motion.csv) use the existing strict nine-output controller and 22 g narrow queen at 1 ms resolution. Each supply case runs at 100%, 50%, 20% and 10% energy fraction, with direct and regulated rails. Both modes passed the fresh 11.1 V proxy at every tested charge. All eight protection trips occurred with reduced voltage headroom. The 3.7 V proxy tripped at 20% and 10%, the 7.4 V proxy at 10%, and the cold aged 11.1 V proxy at 10%. Pack current and resistance assumptions differ. This does not rank chemistries.

- Motion Lab 47 and 48 show 11.1 V full and 20%. The full run consumed 3.96 J from storage, including 2.05 J of copper loss. Pack demand peaked at 16.63 W.
- Compare 49 and 50. The 3.7 V, 0.08 Ω proxy passed at full charge and rejected a demand at 25 ms at 20%. The simulator ends at the last known physical state. Current decay, residual travel and safe recovery after such a trip remain unresolved. A regulated converter cannot create input power.
- 51 illustrates external supply and charging under an assumed power budget. 52 uses 80% health at 5 °C with 20% remaining. These traces are simulation examples only.

The timing study paired 16 seeded starts per group, varying direction, offset and friction. The baseline, ±4 ms latency jitter with 5% missed samples, added 18–28 g mass variation, and a separate 10% field reduction with 20% lower inductance each passed 16/16. The 16 ms sampling and 16 ms delay case passed **4/16**. The first observation remains immediately available. The queued sensor preserves acquisition order and estimates velocity using actual sample spacing. Timing disturbances repeat per leg, while position noise carries across legs. Extend to correlated outages, delayed wake acquisition, nonlinear field distortion and heavier profiles before setting sensor requirements.

### Runtime and the cost of staying awake

The [two-game screen](../results/duty.csv) uses two consecutive 80-ply human-versus-computer cycles with a reset proxy after each, seeds 12 and 13, 40 Wh, 22 °C. Human plies have no actuator demand. Compute, sensing and auxiliary loads continue through thinking time.

| Compute proxy | Base + additional search W | Mean pack W | Estimated peak demand W | Peak processor node °C |
|---|---:|---:|---:|---:|
| MCU | 0.09 + 0.24 | 0.49 | 17.36 | 23.1 |
| Embedded Linux | 0.70 + 1.55 | 1.34 | 18.01 | 26.5 |
| Always-on SBC | 3 + 3 | 3.98 | 20.49 | 35.3 |
| Hybrid | 0.14 + 2.86 | 0.79 | 17.41 | 25.5 |

The hybrid used **1.046 Wh in 1.32 h**. Compute accounted for 0.510 Wh, sensing 0.165, winding copper 0.123, drivers 0.028, auxiliary loads 0.067 and conversion 0.151, with additional internal loss. Voice-enabled automation used 1.532 Wh and the engine demo 1.222 Wh. An engine demo compresses the workload into less time and raises average power.

The [repeated discharge study](../results/discharge.csv) runs 120-ply proxies with a reset after each until an unavailable peak or energy reserve. The stress case assumes an always-on SBC, both sides automated, voice, 80% health and 10 °C. Peak tests use averaged battery state and original leg peak estimates.

| Capacity | Hybrid human h | SBC human h | Hybrid demo h | Stress h | Completed stress cycles |
|---|---:|---:|---:|---:|---:|
| 20 Wh | 23.95 | 4.66 | 6.13 | **3.20** | 3 |
| 40 Wh | 47.55 | 9.28 | 12.29 | 6.35 | 6 |
| 60 Wh | 71.96 | 13.97 | 18.43 | 9.33 | 8 |

The 4 h minimum fails in the 20 Wh stress case. The 8 h aspiration fails in the 40 Wh stress case. These results assume the same impedance and current limits across capacities, without self-discharge, standby drains between games, or aging during a run. They are not product runtime promises.

[24 seeded samples per profile](../results/runtime.csv) vary thinking time, capture and movement mix over one 120-ply cycle and extrapolate by usable energy. The table gives mean, second-shortest and shortest estimates in hours. The second-shortest approximates a lower tail with few observations. These statistics exclude uncertainty in electronics consumption and do not enforce future peak failures. The separate discharge test above does.

| 40 Wh proxy | Expected | Conservative | Worst sampled |
|---|---:|---:|---:|
| Hybrid human | 48.44 | 44.99 | 43.60 |
| SBC human | 9.31 | 9.19 | 9.14 |
| Voice both sides | 35.58 | 33.37 | 32.84 |
| Engine demo | 12.29 | 12.12 | 12.12 |
| Cool aged hybrid | 36.75 | 34.14 | 33.08 |
| Stress | 6.61 | 6.52 | 6.49 |

Propose **30 days of wake-capable standby** at room temperature. The assumed 6 mW wake sensing plus 6 mW management with 84% efficiency consumes 10.29 Wh over 720 h. Extended storage assumes a 1 mW load before conversion with wake disabled. Measure self-discharge and false wake rates. Never classify a long human turn as permission to power off a moving piece.

## Model contract

- [Pack and thermal network](../simulation/power/system.py) use an energy-based SOC proxy. Effective Wh equals nameplate × health × a cold factor with a 0.55 floor. The default reserve is 8%. Piecewise open-circuit voltage at empty, half and full uses 0.83, 1.00 and 1.135 times nominal. A flatter proxy uses 0.89, 1.00 and 1.09. Default nominal voltage 11.1 V, resistance 180 mΩ, terminal cutoff 82% of nominal, 3 A peak for two seconds and 2 A continuous are hypothetical pack-level values. Cold and age raise resistance. Solve P = I(Voc − IR) on the stable branch. Integrate Voc × I and report terminal and internal losses separately. The peak timer resets below the continuous limit.
- [Coupling](../simulation/power/coupling.py) uses 10.5 V regulated or the smaller of terminal voltage and 10.5 V. Recompute the direct rail against the load. The RL current envelope, hot copper, signed motion EMF and change in magnetic energy determine demand. Assume 90 mΩ combined drive/path resistance per channel and 35 mW per active channel. Excess negative exchange is dissipated locally. A negative exchange can offset simultaneous load, but the battery receives **zero regenerative credit**. The displayed negative exchange is gross and includes magnetic field collapse. No resolved PWM, converter bandwidth, bus capacitor, inrush, wiring network, active clamp or individual protection IC model exists yet. Evaluate those transients before any hardware decision.
- Conversion efficiency is 0.80 + 0.13 × load/(load + 1.8 W). External power serves the load first. The charging example budgets 25 W input and up to 5 W charging at 90% efficiency. This is a power accounting example without cell charging logic, charge qualification, USB negotiation or thermal interlocks. Require an independently reviewed power path and a defined fallback for insufficient negotiated power under [USB Power Delivery](https://www.usb.org/document-library/usb-power-delivery).
- The passive network uses winding zone, PCB, driver, battery, processor and surface nodes with symmetric thermal links and ambient losses. Heat capacities and conductances are assumptions in the source. The under-array proxy increases PCB-to-pack conductance from 0.085 to 0.55 W/K. The separate original per-winding adiabatic model still drives hot resistance. Never add its temperature rise to the network. The network aggregates spatial hot spots, with no sunlight or convection variation. At 38 °C ambient, a sustained externally powered SBC workload crossed an illustrative 40 °C surface review flag at 18 minutes of sampled time. This is neither a touch limit nor safety validation.
- [Duty generator](../simulation/power/duty.py) samples actual leg durations, copper integrals and peaks from saved movement, knight, castling, capture, diagonal and stalled runs. Human delay is lognormal with natural-log parameters 3.65 and 0.75 clipped to 3–240 s. Engine delay uses 1.2 and 0.65 clipped to 0.5–30 s before assumed platform multipliers. Independent event weights are 21% capture, 14% knight, 21% diagonal, 2% castle and 42% straight. These are exploratory mixes, not historical frequencies or legal games. Reset samples 32 transfers from rook and opening traces. The 80/120-ply duty proxies supply timing and energy only. The dedicated [undo test](../results/return_home.csv) is physical motion simulation.
- The reduced model uses leg-average copper plus 9% and 140 mW for drive losses while moving. The peak screen uses peak copper plus 9% and 320 mW. [Paired validation](../results/power_validation.csv) on three shared opening inputs gave absolute total energy differences below 0.13% and peak overestimates of roughly 5%. This checks aggregation on those inputs only. Establish independent holdouts before extending accuracy claims. The [Molicel P42A reference](https://www.molicel.com/wp-content/uploads/%E7%84%A6%E9%BB%9E%E7%94%A2%E5%93%81INR21700P42A_1.7_Product-Data-Sheet-of-INR-21700-P42A-80092.pdf) shows greater sag under heavier load. Its nominal 3.6 V and 16 mΩ DC test imply 0.16 V instantaneous drop at 10 A in the simple model. This qualitative check does not fit a discharge curve or qualify a flat pack.

## Computing decisions still open

[Raspberry Pi documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) lists 600 mA typical bare-board active current for a Pi 4B. At about 5 V this anchors the SBC order of magnitude. The [Zero 2 W brief](https://pip-assets.raspberrypi.com/categories/584-raspberry-pi-zero-2-w/documents/RP-008359-DS-1-raspberry-pi-zero-2-w-product-brief.pdf) gives 65 × 30 mm and 512 MB. Neither source measures Stockhuman. All load parameters here are assumptions. A microcontroller may support tight motor timing and wake detection at low cost. Full-strength Stockfish and offline speech on it are unproven. Linux increases memory and software flexibility but requires wake and scheduling tests. Hybrid adds a second processor and communication overhead. Compare engine nodes per joule, move quality at bounded thinking time, peak RAM, wake latency and installed cost on matched positions. Keep continuous analysis, radio and audio off by default. Evaluate gated search, clock scaling, dedicated keyword detection and verified wake before the first current command.

## Run and inspect

Use [Python setup](../README.md) and run the following from the repository root. The batch commands overwrite generated tables and catalog data. Execute them in this order after the original [replay studies](replay.md).

```sh
python -m simulation.power.motion
python -m simulation.power.duty
python -m simulation.power.validation
python -m simulation.power.packaging
python -m simulation.power.lanes
python -m simulation.power.return_home
python -m simulation.motion.bundle
python -m unittest discover
```

For one new battery-aware sequence use a fresh filename. Omit the side-strip flag to retain the complete perimeter.

```sh
python -m simulation.motion.sequence battery.json --opening 'Queen’s Gambit' --battery-wh 40 --soc 0.2 --side-strips --direct-storage --recenter
```

## Sensor duty sensitivity

The [readout and motion study](control-review.md) compares global and local sensing on three grids with the same workload generator. The earlier fixed sensor loads remain the reference for legacy runs. Window handoff, wake reliability and extra computation remain unverified.
