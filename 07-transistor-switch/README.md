# 07 · Transistor Switch with Arduino UNO: a motor and a relay (Rev. A)

![Transistor Switch Board render](docs/render.png)

The project from our video **"Arduino Transistor Switch: Motor + Relay, the Base Resistor Math, and the Diode That
Saves It ($15)"**. One Arduino pin gives about 20 mA; a relay coil wants 79.4 mA and a small DC motor up to 500 mA when
it starts. On this board an NPN transistor does the heavy lifting: the pin only gives the order, the load gets its
power from its own 5 V supply, and a flyback diode protects each transistor.

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. Load power | J1 = external 5 V for the LOADS only (motor + relay coil). C1 470 µF bulk + C2 100 nF | J1, C1, C2 |
| B. Arduino UNO | J2 to the UNO: 1 = D6 (MOTOR, PWM), 2 = D7 (RELAY), 3 = GND (shared) | J2 |
| C. Motor switch | R1 330 Ω base resistor, R5 10 k pull-down, Q1 PN2222A, D1 1N4007 across the motor, D3 yellow LED + R3 1 k. J3 = motor (1 M+, 2 M−) | R1, R3, R5, Q1, D1, D3, J3 |
| D. Relay switch | R2 470 Ω base resistor, R6 10 k pull-down, Q2 PN2222A, D2 1N4007 across the coil, D4 green LED + R4 1 k, K1 G5LE-1-E DC5. J4 = contacts (1 NO, 2 NC, 3 COM) | R2, R4, R6, Q2, D2, D4, K1, J4 |

66 × 48 mm, 2 layers, FR-4 1.6 mm, all through-hole (easy to hand-solder). Designed in KiCad 10.

> ⚠️ **J4 is for LOW VOLTAGE only (30 V DC max).** The relay itself is rated for more, but this board is not laid out
> for mains voltage.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), 19/19 parts checked on DigiKey
> (exists, active, footprint matches; `kicad/verificacion.md`), all 3D models present, and the three sketches compile
> for the Arduino UNO R3 with all warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been
> manufactured or tested. Still to confirm before ordering: that the G5LE-1-E uses the same footprint as the G5LE-1
> (we use KiCad's official G5LE-1 footprint) and the TO-92 orientation in the PN2222A drawing (the datasheet says EBC).

## The base resistor, calculated (from the datasheets)

R = (5 V − ~0.8 V across the base) / base current needed.

| Channel | Load current | Base current | Max R | Used |
|---|---|---|---|---|
| Relay (G5LE-1-E DC5: 63 Ω coil, 79.4 mA) | 79.4 mA | load / 10 = 7.9 mA (hard switch rule) | ≈ 530 Ω | **470 Ω** (≈ 8.9 mA) |
| Motor (Adafruit 711: stall up to 500 mA) | 500 mA worst case | 500 mA / 40 (PN2222A min gain at 500 mA) = 12.5 mA | ≈ 336 Ω | **330 Ω** (≈ 12.7 mA) |

Both stay under the ATmega328P's 20 mA test condition (40 mA is the absolute maximum per pin).
R5/R6 (10 k) hold each base at 0 V while the UNO boots or takes an upload (its pins float for a moment).

## Firmware (Arduino UNO R3)

| Sketch | What it does | Size |
|---|---|---|
| `01_RelayClick` | D7: relay 1 s on / 1 s off | 930 bytes (2 %) |
| `02_MotorSoftStart` | D6 PWM (~980 Hz): duty 0 → 250 in 51 steps of 20 ms (~1 s), 3 s full speed, 2 s stopped | 1,142 bytes (3 %) |
| `03_SerialSwitch` | Serial Monitor at 9600: `m` toggles the motor, `r` the relay, `0` turns everything off | 2,096 bytes (6 %) |

## Why the flyback diode matters (simulation)

`simulation/simular.py` (ngspice, the DLL that ships with KiCad 10; edit the `DLL` path for your machine).
**Assumptions:** 100 mH relay coil, motor modeled as 12 Ω + 1 mH held still (start-up), 50 pF stray capacitance, an
ideal 5 V pin, and common generic models for the PN2222A and 1N4007.

| | Relay | Motor (start-up) |
|---|---|---|
| Base current | 8.71 mA | 12.19 mA |
| Load current | 77.6 mA | 378.5 mA |
| Transistor voltage when on | 0.11 V | 0.46 V |
| Collector at turn-off, **with** the diode | 5.52 V | 5.58 V |
| Collector at turn-off, **without** the diode | 3,451 V | 1,281 V |

Without the diode the numbers are unrealistically high because the simulation model can't break down; a real PN2222A
(VCEO 40 V) would avalanche on every turn-off until it fails. With the diode, the relay releases a little later
(≈ 2.7 ms for the assumed coil). Full report (Spanish): `simulation/informe_simulacion.md`.

![Without the diode](docs/simulation_no_diode.jpg)
![With the diode](docs/simulation_with_diode.jpg)

## Cost (December 11, 2026, USD, DigiKey quantity 1, before shipping and taxes)

| Item | Price |
|---|---|
| Parts for one board (19 parts, see `bom/`) | $10.73 |
| 5 bare PCBs at JLCPCB (online price for 2-layer boards up to 100 × 100 mm, quoted Dec 1–2, 2026) | $4.00 |
| **Board total** | **$14.73** |
| Optional: Adafruit 711 DC motor | $1.95 |
| Optional: Arduino UNO R3 (Dec 9, 2026) | $27.60 |

## What's inside

| Folder | Contents |
|---|---|
| `firmware/` | The three sketches + the compiler output (MIT) |
| `kicad/` | KiCad 10 project: schematic, PCB, JLCPCB design rules (`.kicad_dru`), logo footprint, ERC/DRC reports, DigiKey check |
| `fabrication/` | Gerbers + drill file; `SwitchBoard_revA_gerbers_JLCPCB.zip` is ready to upload to a PCB fab (2 layers, 1.6 mm, 1 oz, HASL) |
| `bom/` | Bill of materials with manufacturer and DigiKey part numbers and prices |
| `simulation/` | The ngspice script and its results |
| `docs/` | Schematic PDF, assembly drawing, renders, wiring and simulation images |

Hardware under CERN-OHL-P-2.0 (see the `LICENSE` in the repository root), code under MIT (`firmware/LICENSE`).
