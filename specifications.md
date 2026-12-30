# Stockhuman system requirements

A player should be able to play a physical, screen-free game against an engine without an audible gantry. The hardest requirement is controlling individual pieces in crowded positions. This working specification defines provisional review targets for the team. No target has passed physical verification.

## Scope and working assumptions

The intended board has 8 × 8 visible squares at 50 mm pitch, a nominal 400 mm playing area, wooden pieces, a finished wood surface and no moving actuator carriage. Treat tournament dimensions as comparison points. Modest size and weight changes are acceptable for investigation subject to clearance, feel and parked stability checks. Use the [World Chess reference footprint](docs/enclosure.md) of 500 × 500 mm with one flush playing and storage surface. Exterior size is independent of actuator coverage. Use local engine play first. Online services, a mobile bridge and automated reset are later integration options.

Air-core planar windings and axially aligned disc magnets are the baseline. Compare independent actuator grids at 25 mm and 50/3 mm pitch (225 and 484 sites between outer square centers), sparse alternatives and field shaping. No fixed layer count, coil count, driver, controller, finish, alloy or magnet size has been selected. Keep passive magnetic centering as a separate experiment because nonlinear steel changes the field model.

Use [piece-specific profiles](docs/pieces.md) for mass, height, support footprint and swept clearance. Test both naturally varied weights and low ballast. Keep the final shape, weight and material choices open.

The [preliminary architecture](docs/decision-2026-12-29-system.md) uses a 784-site full rim as the autonomous inventory reference and a 670-site assisted alternative. Neither configuration has passed integrated verification. [Computational gates](docs/roadmap.md) separate experiment decisions from product acceptance.

[M3.11](docs/cost-architecture.md) adds an offset wound-wire array and PCB control as candidates. Geometry, driver and sensing equivalence remain unverified.

## Verification matrix

| ID | Provisional requirement | Evidence needed |
|---|---|---|
| MOV-1 | Complete at least 99 of 100 commanded transitions per condition in each direction, settle within 2 mm radial error, stay within 2 mm of the planned path | M2 trajectory traces and M5 calibrated video, including failures |
| SEL-1 | Each parked piece moves at most 0.5 mm at any time per move. Report residual drift and cumulative drift separately | M2 multi-body run and M5 tracking of every base |
| SEL-2 | While parked, available static friction ≥1.5 times resultant lateral force, including unpowered endpoints | M1–M3 force margins, M4 measured friction bounds and M5 correlation |
| STB-1 | No contact loss, tipping, collisions or uncontrolled launches | M2 contact and torque checks, M5 video and fault tests |
| TOL-1 | Meet motion targets at nominal gap and +0.5 mm, both directions, with measured mass, finish and alignment variation | [Gap and load study](results/gap_motion.csv), [assisted breakaway](results/breakaway.csv), M4 material measurements and M5 shims |
| ELE-1 | Independently regulate all required signed currents within measured hot resistance, supply, switching and slew limits | [Winding and transient review](docs/decision-2026-12-29-review.md), M3 circuit model and M5 current traces |
| THM-1 | Survive repetitive moves, reset workload and stuck-command faults within documented component, adhesive and touch-temperature limits | Set limits before hardware release. M3 thermal model and M5 instrumented soak |
| CTL-1 | Detect manual moves, verify arrival, de-energize on ambiguous state or timeout, recover without losing game state | [Magnetic feedback and outage study](results/feedback.csv), M6 replay and injected fault logs |
| SEN-1 | Establish stationary occupancy after startup or power loss. Flag unknown identities and withhold drive until reconciled | [Passive field scan](results/sense_occupancy.csv), [active winding inventory](results/sense_cold.csv), displaced inventories and ambiguous swaps |
| SEN-2 | Detect and distinguish human lift, placement, slide and unexpected displacement or explicitly report uncertainty | [Manual scenarios](docs/sensing.md), wake latency, missed events and false alarms |
| SEN-3 | Maintain timestamped position and velocity feedback during actuation sufficient for MOV-1 and SEL-1. Report error, age and unavailable intervals | [Observer comparisons](results/sense_loop.csv), [rolling scan verification](docs/sensing-review.md), held-out timing, saturation and interference tests |
| SEN-4 | Inhibit drive before first fix and on stale or ambiguous tracking. Require independent rest and state verification to restart | [Loss and resumption](docs/sensing.md), wrong-fix injection and residual travel |
| SEN-5 | Include readout hardware, duty, routing and calibration in power, cost, thickness and timing budgets | [Architecture screen](results/sense_costs.csv), [readout schedules](results/sense_readout.csv), integrated M3 review |
| ACT-1 | Demonstrate quiet operation with no visible mechanism | Set a listening target before M5. Compare matched room background, manual slide and automated move at 1 m with spectrum and listener notes |
| GAME-1 | Support legal turns, blocked knights, captures, castling, en passant and promotion with explicit storage or manual assistance policy | [M2 routing and opening evidence](docs/sequences.md), [40-ply coverage trials](results/perimeter_trials.csv), [terminal stress games](results/game_review.csv), M6 recovery and M7 complete physical games |
| SYS-1 | Before scaling, demonstrate a routable winding and readout cell with signed drive, fault isolation and accepted manufacturing rules | [Switch count and loss](results/system_network.csv), DRC report, supplier stack and measured module |
| COST-2 | Aspirational USD cash per build, initial experiments $50–150, small demonstrator $150–300, partial $300–600, personal $800–1,500. Production parts BOM $250–500 | [Owner register](docs/owner-decisions.md), [allocation](results/value_targets.csv). Report cumulative cash, labor, yield and tooling separately. No release implied |
| COST-1 | Bound initial cash exposure separately from complete board cost. Obtain an owner ceiling before committing to scale | [Experiment allowances](results/system_prototype.csv), [quantity and yield cases](results/system_cost.csv), equivalent quotes, tooling and rework |
| MECH-1 | Preserve glide, gap and manual handling across the usable surface and tile seams | [Strip stiffness](results/stiffness.csv), [seam screen](results/seams.csv), M4 finish coupons, M7 flatness map and repeated wear trials |

Treat 99/100 as a screening rule. Report sample counts and uncertainty separately from any reliability claim. The proposed 60 mN forward and 10 mN neighbor targets are diagnostics. Net acceleration and available friction determine motion. A positive restart margin alone cannot satisfy MOV-1.

## Simulation and replay requirements

| ID | Deliverable | Verification |
|---|---|---|
| SIM-1 | Seeded, time-dependent planar motion with static recapture, thermal accounting, individual drive limits and invalid-state stops | [Numerical checks](docs/motion.md) and [tests](tests/test_motion.py) |
| SIM-2 | Compare control modes across positions, feedback quality, mass, friction, integration resolution and driver availability | [Trial matrix](results/motion_trials.csv) and [strict channel checks](results/replay_checks.csv). Extend across measured distributions before reliability claims |
| SIM-3 | Observe at least 250 ms unpowered and end at ≤0.1 mm/s for every piece in addition to MOV-1 and SEL-1/2 | Continuous rest checked on adaptive, diagnostic and sequence runs. Legacy catalog checks final speed and elapsed off-time only |
| VIS-1 | Offline replay at independent playback rates, raw step inspection, load/save, synchronized telemetry and event navigation | [Viewer workflow and schema](docs/replay.md) and catalog tests |
| VIS-2 | Keep Experience playback separate from Engineering. Provide validation and comparison alongside inspection. Label illustrative fields and amplified displacement | Desktop WebGL review. Live telemetry and measured overlays remain future work |
| SEQ-1 | Carry actual positions, identities, friction memory, coil heat and cumulative loss between verified rest boundaries. Commit only verified turns | [Continuity and fault tests](tests/test_sequences.py) and [opening trials](results/openings.csv) |
| PLAN-1 | Distinguish legal moves, geometric candidates, completed legs and confirmed turns. Keep all pieces within 2 mm of assigned squares or storage on commit | [Geometry](results/routes.csv), [return comparisons](results/alternatives.csv) and replay 44. [Matched capture routes](results/matched.csv). [Storage forecasts](results/storage_rank.csv). Full-game recovery open |
| VIS-3 | Navigate SAN and physical steps independently. Identify source, cumulative loss, winding temperature and first fault | [Sequence replay guide](docs/replay.md), runs 39–46 |
| REL-1 | Report leg, ply, sequence and unassisted game completion separately. Preserve failures and publish sampling assumptions | [Paired direction and latency trials](docs/adaptive.md). No complete game verification yet |

## Provisional cordless product targets

A player should be able to set the wooden board down and play offline without a screen, visible cable or exposed electronics. Keep a concealed rechargeable battery and a discreet accessible charging port. Investigate outdoor table use without claiming environmental protection. No chemistry, electrical configuration or battery supplier is fixed.

| ID | Provisional criterion | Current evidence and verification still required |
|---|---|---|
| BAT-1 | At least 4 h continuous gameplay, stretch 8+ h. Complete two representative games including reset on one charge | [80 and 120 ply proxies](docs/cordless.md) with human handling, two-sided automation, voice and engine demo reported separately. Use repeated 120-ply human cycles with resets to test hours, two consecutive 80-ply games plus reset to test count. Repeat at defined age and ambient limits. Require legal completed physical games before sign-off |
| BAT-2 | Screen 20–60 Wh. Investigate at least 30 days of wake-capable standby and a separate storage state | [Duty table](results/duty.csv) and 720 h sensitivity. Measure wake current and false wakes |
| PWR-1 | Maintain MOV-1, SEL-1/2, STB-1 and ELE-1 throughout the declared operating range. Inhibit unsafe commands and retain last confirmed state | [Supply sweep](results/power_motion.csv) and [finite bus sensitivity](results/transient.csv). Verify protective shutdown, post-trip travel and recovery, including residual field energy |
| PWR-2 | Cordless and external operation, USB-C with PD preferred. Charging during play conditional on available power and protection | Run 51 is illustrative. Test negotiation, disconnects, power paths, independent protection and thermal limits |
| IDLE-1 | Wake on lift or motion, sleep after inactivity, optional spoken low-charge cue. Preserve offline play and active feedback | [Offline localization](results/sensing.csv) assumes a known first fix. Evaluate inactivity timers and wake acquisition. Use 8 ms sampling and ≤8 ms nominal latency as candidates. Withhold drive until state is verified |
| FORM-1 | Explore 20 mm, prefer 25 mm, carry 30 mm and 35+ mm alternatives, visible edge 15–20 mm | [Stack and balance](results/packaging.csv). Verify structural and magnetic tolerances, mass, touch comfort and portability |
| PACK-1 | Concealed serviceable pack replaceable from below without disturbing the playing surface. Preserve protection, separation and expansion space | [Placement and coupling](docs/enclosure.md). Require independent safety, EMI, thermal and service reviews before release |
| THM-2 | Prefer silent passive cooling. Check surface, cell, processor, windings, board and driver temperatures in play, idle, charging and faults | [Power model](docs/cordless.md). Set material and component limits and verify against measured hot spots later |
| VIS-4 | Distinguish battery-coupled motion, reduced workload estimates and legacy traces. Display limits and support event jumps | [Motion Lab](docs/replay.md) runs 47–66 and Power lab. No measured data |

## Next decision

Follow the [milestone gates](docs/roadmap.md). Record measured values with specimen IDs, uncertainty and conditions before replacing any assumption. Revisit fixed performance thresholds together before relaxing them.
