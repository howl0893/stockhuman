# Project Specification: Silent Solid-State Automated Chessboard

## 1. Project Overview & Design Philosophy
* **Objective:** Build an automated, screen-free physical chessboard that enables solo play against chess engines (Stockfish, Lichess, Chess.com) with zero mechanical noise and no visible robotic gantries.
* **Core Architecture:** A solid-state planar PCB electromagnetic coil array embedded beneath a thin hardwood playing surface. Overlapping spiral coils generate localized magnetic field gradients to slide weighted, N52-magnetized wooden chess pieces (Isle of Lewis set) silently across squares in all 8 directions (orthogonal and diagonal "queen" movement).
* **Development Strategy:** Validate physics and electronics on a modular **2×2 square test tile (`100mm × 100mm`)** designed to scale into a full **8×8 board (`400mm × 400mm`)** via a 4×4 grid of identical tiles.

---

## 2. Mechanical & Physical Specifications

| Parameter | Specification | Notes / Rationale |
| :--- | :--- | :--- |
| **Board Pitch** | `50.0 mm × 50.0 mm` per square | Standard tournament-scale square spacing; yields a `100mm × 100mm` 2×2 tile. |
| **Playing Surface** | `1.5 mm` hardwood veneer (maple) | Finished with satin polyurethane or hardwax oil; keeps total magnetic air gap `≤ 2.2 mm`. |
| **Chess Pieces** | Custom Isle of Lewis wooden set | Target mass `~35 g` per piece; base diameter `≥ 28–32 mm` with low center of gravity to prevent tipping. |
| **Piece Magnet** | `12 mm × 3 mm` N52 neodymium disc | Axial magnetization ($B_r \approx 1.48\text{ T}$); recessed flush into piece base. |
| **Glide Interface** | Skived PTFE / UHMW glide pads | Target static friction coefficient $\mu_s \approx 0.08\text{–}0.12$ (low enough for smooth sliding, high enough to prevent neighboring piece drift). |
| **Thermal Backing** | `1.5–2.0 mm` anodized aluminum plate | Paramagnetic (zero magnetic interference); bonded via silicone thermal pad to dissipate pulse heat. |

---

## 3. Electromagnetic Coil & PCB Stackup Specifications

### 3.1 Validated Coil Geometry (Per Coil)
* **Winding Topology:** 2-layer series-connected spiral (bifilar-style reinforcement via center via so current circulates in the same rotational direction on both layers).
* **Outer Radius ($R_{\text{out}}$):** `35.0–36.0 mm` (overlaps adjacent square centers to eliminate central magnetic dead zones).
* **Inner Radius ($R_{\text{in}}$):** `4.0 mm` (accommodates center via and optional Hall-effect sensor).
* **Trace Width / Clearance:** `0.40 mm` trace width / `0.15 mm` spacing (`58 turns/layer`, `116 turns total`).
* **Total Trace Length:** `~14.57 m` per coil.
* **Copper Weight:** `2 oz` (`70 µm` thickness) on `1.6 mm` FR4 PCB.
* **DC Resistance:** `~8.79 Ω` per coil.

### 3.2 4-Layer Checkerboard Stackup (Zero Same-Layer Overlap)
To achieve full 8-directional ("queen") movement without shorting overlapping `70–72 mm` diameter coils:
* **Primary Dark Squares + Center Intersection:** Assigned to dedicated copper layer pairs spaced `70.7 mm` apart center-to-center (`R_out ≤ 35.0 mm` prevents physical contact).
* **Primary Light Squares + Edge Midpoint Coils:** Assigned to alternating copper layer pairs (`F.Cu + In1.Cu` vs. `In2.Cu + B.Cu`) so overlapping coils remain insulated by FR4 dielectric cores.

---

## 4. Simulated Performance & Operating Envelope
Validated via `magpylib` 3D magnetic force simulation across a `35.35 mm` diagonal move (`Z_gap = 2.2 mm`):

| Operating Metric | Nominal Bench Target | Notes |
| :--- | :--- | :--- |
| **Drive Current (Attract Coil)** | `1.2 A` pulse | Driven from a `12 V DC` supply (`~10.55 V` across `8.79 Ω`). |
| **Drive Current (Depart Coil)** | `-0.85 × I` (`-1.02 A`) | Reverse polarity provides upward repulsion lift to reduce static friction at launch. |
| **Instantaneous Power** | `12.66 W` per active coil | `~6.3 Joules` per `0.5 s` move pulse; ~`6°C/s` adiabatic copper rise. |
| **Lateral Pull Force ($F_{\text{lat}}$)** | `97.8 mN – 154.7 mN` | Maintains a **3× to 7× force margin** over static friction (`15.9 – 44.7 mN`) across the path. |
| **PWM Modulation** | `> 25 kHz` with `80–120 ms` S-curve ramp | Prevents audible coil whine and eliminates piece-tipping torque on startup. |

---

## 5. Electronics, Sensing & Control Architecture

### 5.1 Bench Prototype (2×2 Test Tile)
* **MCU & Wireless:** `ESP32-S3-DevKitC-1` (handles BLE communication with Lichess/Chess.com/Stockfish and hardware LEDC PWM > `25 kHz`).
* **Coil Drivers:** `DRV8833` dual H-bridge breakout boards (or discrete half-bridges) wired to `2.54 mm` edge headers on the test tile for rapid current/polarity testing.
* **Position Sensing:** Analog/digital Hall-effect sensors (`SS49E` or `A3144`) centered under each square (`R_in = 4.0 mm` pocket) to detect manual player moves.
* **Power Supply:** `12 V DC, 3A–5A` bench supply with a `5 V` buck converter for logic.

### 5.2 Full-Scale Production Architecture (8×8 Board / 113 Coils)
* **Driver Topology:** `11 × 11` Crossbar Half-Bridge Matrix (`121` addressable nodes covering `64` square coils + `49` intersection coils).
  * Uses `22` discrete dual-MOSFET half-bridges (`11` row drivers + `11` column drivers, e.g., `AO4606`) with series anti-parallel/steering diodes, reducing driver silicon cost under `$10`.
* **Mandatory Hardware Safety Watchdog:** Hardware monostable timer (`74HC123`) or AC-coupled gate cutoff limiting maximum continuous coil energization to **`≤ 1.5 seconds`** regardless of firmware state, preventing trace overheating if the MCU hangs.

---

## 6. Bill of Materials (2×2 Bench Prototype)

| Item | Specification / Model | Qty | Purpose |
| :--- | :--- | :--- | :--- |
| **Custom 2×2 Coil PCB** | 4-Layer FR4, `100×100mm`, `1.6mm`, `2 oz` Cu | 5 (min order) | Primary + diagonal overlapping planar spiral array |
| **Microcontroller** | ESP32-S3-DevKitC-1 | 1 | PWM ramp generation, Hall sensor readout, BLE bridge |
| **H-Bridge Drivers** | DRV8833 Dual H-Bridge Modules | 4–5 | Bi-directional current drive for 8–9 test coils |
| **Piece Magnets** | `12 mm × 3 mm` N52 Neodymium Discs | 10+ | Base magnets for test pieces |
| **Hall-Effect Sensors** | SS49E (analog) or A3144 (digital) | 4 | Square occupancy detection |
| **Glide Material** | Skived PTFE / UHMW adhesive dots | 1 sheet | Low-friction base pads for wooden pieces |
| **Power & Passives** | `12V 5A` DC supply, `5V` buck, `2.54mm` headers | 1 set | Bench power and modular coil interconnect |

---

## 7. Implementation Milestones
1. **CAD Generation (KiCad 8/9):** Generate split-layer `35.0 mm` spiral footprints via Python (`generate_chess_coil.py`), place the 2×2 square + intersection array on a `100mm × 100mm` board, pass DRC, and export Gerbers.
2. **PCB Fabrication:** Order `4-layer, 2 oz copper` boards via JLCPCB/PCBWay.
3. **Bench Characterization:** Validate single-square and diagonal piece transitions through `1.5 mm` maple veneer using `12 V` pulses, tuning PWM ramp times (`80–120 ms`) and reverse-polarity lift (`-0.85 × I`).
4. **Firmware & BLE Integration:** Implement move trajectory interpolation and Hall-sensor state tracking on ESP32-S3, linking to Lichess/Stockfish over BLE.
5. **Scale-Up:** Design the `11 × 11` MOSFET crossbar driver board and tile 16 PCB modules (`4×4` grid) into the final hardwood enclosure with an anodized aluminum thermal backing plate.