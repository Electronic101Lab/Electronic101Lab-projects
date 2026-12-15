# 08 · 555 Timer Without a Microcontroller: the 555 Blinker Board (Rev. A)

![555 Blinker Board render](docs/render.png)

The project from our video **"555 Timer Without a Microcontroller: Astable Mode and the Blink Formula, Checked by
Simulation ($9)"**. An NE555 in **astable mode** makes two LEDs take turns about once per second, with no
microcontroller and no code at all. An Arduino UNO is optional: it only supplies 5 V and **measures** the blink on D2.

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. To the Arduino UNO | J1: 1 = +5V, 2 = GND, 3 = OUT (to UNO D2, only to measure) | J1 |
| B. 555 in astable mode | RA = R1 1 k, RB = R2 68 k, C = C1 10 µF; C2 100 nF on CONT, C3 100 nF decoupling, RESET tied to VCC | U1, R1, R2, C1, C2, C3 |
| C. Output: two LEDs | OUT HIGH → red D1 on (R3 330 Ω to GND); OUT LOW → green D2 on (R4 330 Ω from +5V, pin 3 sinks) | R3, R4, D1, D2 |

58 × 36 mm, 2 layers, FR-4 1.6 mm, all through-hole (easy to hand-solder). Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), 11/11 parts checked on DigiKey
> (`kicad/verificacion.md`), all 3D models present, and both sketches compile for the Arduino UNO R3 with all warnings
> on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or measured.

## The formula (TI NE555 datasheet SLFS022K, section 6.3.2)

| | Equation | Our board (1 k, 68 k, 10 µF) |
|---|---|---|
| HIGH time | tH = 0.693 (RA + RB) C | 0.478 s |
| LOW time | tL = 0.693 RB C | 0.471 s |
| Frequency | f = 1.44 / ((RA + 2 RB) C) | **1.051 Hz** |
| Duty cycle (HIGH) | (RA + RB) / (RA + 2 RB) | 50.4 % |

The capacitor charges through RA + RB up to ~2/3 VCC and discharges through RB (into pin 7) down to ~1/3 VCC. Both
thresholds are fractions of the supply, so the timing does not depend on VCC.

![Inside the 555](docs/inside_the_555.jpg)

## Simulation

`simulation/simular.py` (ngspice, the DLL that ships with KiCad 10; edit the `DLL` path for your machine). The 555 is
modeled from its **block diagram** (comparators at 1/3 and 2/3 VCC + flip-flop as a hysteresis switch, a 19 Ω discharge
switch, output 3.3 V high / 0.1 V low), not at transistor level. LEDs use generic models.

| | Formula | Simulation |
|---|---|---|
| HIGH | 0.478 s | 0.478 s |
| LOW | 0.471 s | 0.491 s |
| Frequency | 1.051 Hz | **1.032 Hz** (−1.8 %) |
| First HIGH after power-up | 0.758 s | 0.759 s |

The LOW time is a little longer because pin 7 is not a perfect short: R1 pushes ~5 mA into it, so it sits at ~0.1 V
(the datasheet gives 0.15 V typical at 8 mA). At 9 V the simulated frequency is the same, 1.032 Hz.

![Simulation](docs/simulation_capacitor_and_output.jpg)

**Real parts drift:** with C1 ±20 % (electrolytic) and ±5 % resistors, the formula gives anything from
**0.83 to 1.38 Hz**. For accurate timing use a film capacitor or add a trimmer in series with RB — and measure.

![Tolerance](docs/tolerance.png)

## Firmware (Arduino UNO R3, optional)

| Sketch | What it does | Size |
|---|---|---|
| `01_BlinkMeter` | Prints the formula's prediction, then times one HIGH and one LOW with `pulseIn()`: HIGH, LOW, frequency, duty | 4,152 bytes (12 %) |
| `02_EdgeCounter` | Interrupt on D2 counts rising edges for 10 s; f = (edges − 1) / time between the first and last edge | 4,298 bytes (13 %) |

Wiring: J1-1 → 5V, J1-2 → GND, J1-3 → D2. Serial Monitor at 9600. Expected reading with the simulated board: about
1.03 Hz; a real board will land somewhere in the tolerance window above.

## Bill of materials and cost

`bom/BOM_Timer555Blinker_revA.csv` and `bom/costo.json` (USD, DigiKey, quantity 1, no shipping or taxes):
parts for one board **$4.68** (NE555P $0.51) + 5 bare PCBs at JLCPCB **$4.00** (their online price for 2-layer boards
up to 100 × 100 mm, quoted Dec 1–2, 2026) = **$8.68**. Prices read Dec 1, 11 and 15, 2026 (dates per part in the CSV).
Nothing was ordered for the video.

## Files

- `kicad/` — schematic, PCB, project, netlist, JLCPCB design rules, logo footprint, 3D models, ERC/DRC reports, STEP
- `fabrication/` — Gerbers + drill (and the same files zipped for JLCPCB)
- `firmware/` — the two sketches (MIT license) and the compiler output
- `simulation/` — the ngspice script, results and report
- `docs/` — schematic PDF, renders, wiring, assembly drawing, simulation and tolerance images
