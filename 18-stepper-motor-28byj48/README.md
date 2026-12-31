# 18 · How a Stepper Motor Moves Exactly 1 Step: the 28BYJ-48 Stepper Driver Board (Rev. A)

![Stepper Driver Board render](docs/render.png)

The project from our video **"How a Stepper Motor Moves Exactly 1 Step: 28BYJ-48 + ULN2003 with Arduino"**.
A **ULN2003A** drives the four phases of the small **28BYJ-48** 5 V unipolar stepper from **4 Arduino UNO pins**
(D8-D11), with a **red LED on every phase** so you can see each step. A cardboard needle on the shaft shows the angle.
Along the way: what's inside the motor, how one coil pulls the rotor one step, full step and half step, why the driver
and its clamp diodes are needed, and why the motor silently loses steps if you go too fast.

## How it works

- 28BYJ-48 (5 V version): 4 phases, unipolar, **50 Ω per phase** (about 100 mA per coil at 5 V), stride angle
  5.625° / 64, gearbox about 1:64 → **2048 full steps (0.176°) or 4096 half steps (0.088°) per output turn**.
- Wires: red = the middle of both coils (+5 V); orange / pink = the two ends of coil 1; yellow / blue = the two ends of
  coil 2. Pulling one end to GND turns on half a coil (one phase).
- **Full step** (two coils on, steadier force): AB, BC, CD, DA. **Half step**: A, AB, B, BC, C, CD, D, DA.
- The Arduino only counts the steps it **sent**. If the rotor misses one (too fast, too much load), nothing tells you:
  the needle simply ends up in the wrong place. The datasheet gives an in-traction (start, no load) frequency over
  600 Hz; a speed ramp lets you go faster than a standing start.

![Full step](docs/full_step.jpg)

![Half step](docs/half_step.jpg)

## Wiring

![Wiring](docs/wiring.png)

| Board | Signal | Connect to |
|---|---|---|
| J1-1 | IN1 · phase A (orange) | UNO D8 |
| J1-2 | IN2 · phase B (yellow) | UNO D9 |
| J1-3 | IN3 · phase C (pink) | UNO D10 |
| J1-4 | IN4 · phase D (blue) | UNO D11 |
| J1-5, J1-6 | GND | UNO GND |
| J2-1 / J2-2 | +5 V / GND for the motor | a 5 V supply, 500 mA or more (not an Arduino pin) |
| J3 | JST XH 5-pin | the 28BYJ-48 plug: 1 blue, 2 pink, 3 yellow, 4 orange, 5 red |

| Area | What it does | Parts |
|---|---|---|
| A. Arduino UNO | 1x6 header: the 4 phase signals and GND | J1 |
| B. Motor power | separate 5 V input, 470 µF bulk + 100 nF ceramic | J2, C1, C2 |
| C. Driver | ULN2003A: 7 Darlington switches to GND, 50 V / 500 mA each; COM (pin 9) to +5 V so the built-in diodes catch the coil kick; unused inputs to GND | U1 |
| D. Motor + phase LEDs | the motor plug and one red LED + 1 kΩ per phase (about 2 mA: a status light) | J3, D1..D4, R1..R4 |

68 × 46 mm, 2 layers, FR-4 1.6 mm. **All through-hole**, easy to solder at home. Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 14 3D models present, all 14
> parts checked on DigiKey (`kicad/verificacion.md`), and all three sketches compile for the Arduino UNO R3 with all
> warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or measured; what
> moves in the video is a simulation driven by the exact step sequence of the sketches, and the speed test shown there
> is what the datasheet predicts, not a measurement.

## Never from an Arduino pin

One coil wants about 100 mA; an ATmega328P I/O pin is rated for 40 mA as an absolute maximum. And a coil kicks back
with a voltage spike when it is switched off: the ULN2003A has a clamp diode on every output, joined at COM (pin 9),
which must go to the motor's +5 V. With two coils on, a stepper standing still turns about 1 W into heat: release the
coils (`writeCoils(0)`) when you don't need it to hold.

## Firmware (`firmware/`, MIT)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_OneStep` | Full step by hand, no library: 8 slow steps (500 ms, prints the coils and the angle), then the rest of a quarter turn (512 steps = 90°) at 3 ms per step; releases the coils and waits 1 s | 4,454 bytes (13%) |
| `02_HalfStep` | Half step: 8 patterns, 4096 per turn; a quarter turn forward and back, 2 ms per half step with `micros()` | 3,950 bytes (12%) |
| `03_SpeedTest` | One exact turn (2048 steps) at 250, 333, 400, 500, 555, 625, 714, 833 and 1000 steps/s, without and with a ramp (starts at 250 steps/s, speeds up over 256 steps); the needle should come back to 0 | 2,698 bytes (8%) |

![The needle after a quarter turn](docs/needle_quarter_turn.jpg)

## Files

- `kicad/` — schematic, PCB, project, netlist, STEP, ERC/DRC reports, part verification, the channel logo footprints
  (`e101.pretty`).
- `fabrication/` — Gerbers + drill (`StepperBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm), positions.
- `bom/` — parts list with manufacturer part numbers and DigiKey part numbers (no prices).
- `docs/` — schematic PDF, assembly drawing, renders, wiring, full step / half step graphics.

## To do before you order

- Build it and run `03_SpeedTest`: find where this motor really starts to slip with this board, with and without the
  ramp.
- Check how warm the motor gets with two coils held on, and the brightness of the phase LEDs with 1 kΩ.
- The gearbox is not exactly 1:64 (people who counted the gear teeth report about 63.68:1): if the needle drifts after
  many turns, measure it.
