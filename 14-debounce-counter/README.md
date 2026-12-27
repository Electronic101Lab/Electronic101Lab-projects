# 14 · Why Your Button Counts Twice: the Debounce Counter Board (Rev. A)

![Debounce Counter Board render](docs/render.png)

The project from our video **"Why Your Arduino Button Counts Twice: Debounce Explained with an RC Filter and Code
($6.61)"**. A 4-LED binary counter adds one with every press of a button. With a **raw** button the count jumps 3 or 4
numbers per press, because the contacts **bounce**. An interrupt stamps every falling edge with `micros()` so you can
see each bounce. Then two fixes: an **RC filter** on the second button (one clean edge per press) and **software
debounce** with `millis()` on the raw button.

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. Arduino UNO | J1: 1 = 5V, 2 = D2 (RAW button), 3 = D3 (RC button), 4 = GND · J2: 1..4 = D4..D7 (LEDs worth 1, 2, 4, 8) | J1, J2 |
| B. Raw button (no filter) | D2 → SW1 → GND; the sketch uses `INPUT_PULLUP` (pressed = LOW) | SW1 |
| C. RC filtered button | +5V → R1 10 k → node A → SW2 → GND; node A → R2 1 k → D3; C1 10 µF from D3 to GND | SW2, R1, R2, C1 |
| D. 4-LED binary counter | D4..D7 → 330 Ω → red LED → GND | R3..R6, D1..D4 |

D2 and D3 are the UNO's two interrupt pins (INT0 / INT1). Each LED takes (5 − 1.9) V / 330 Ω = 9.4 mA from its pin.

60 × 40 mm, 2 layers, FR-4 1.6 mm, 1 oz, black mask, all through-hole (easy to hand-solder). Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 15 3D models present, and
> all three sketches compile for the Arduino UNO R3 with all warnings on and **0 warnings**
> (`firmware/compile_output/`). The board has not been manufactured or measured. The bounce in the video is a **model**
> kept inside the 5 ms the datasheet allows, simulated in ngspice (`simulation/`); the counts come from the exact logic
> of the sketches.

## The numbers

- Omron B3F datasheet: **bounce time 5 ms max**, contact resistance 100 mΩ max, rating 1 to 50 mA at 3 to 24 VDC.
  At 16 MHz, 5 ms is 80,000 clock cycles: the UNO can see every bounce.
- ATmega328P: internal pull-up 20–50 kΩ; an input reads LOW below 0.3 VCC (1.5 V) and HIGH above 0.6 VCC (3.0 V).
  `micros()` has a 4 µs resolution on a 16 MHz UNO.
- RC filter: pressed, C1 empties through R2: τ = 1 kΩ × 10 µF = **10 ms**, D3 reads LOW after about **12 ms**.
  Released, C1 refills through R1 + R2: τ = 11 kΩ × 10 µF = **110 ms**, HIGH again about **100 ms** later. A bounce
  opens the contact for a fraction of a millisecond, far too short to bring D3 back above 3 V: one edge per press.
  R2 also limits the discharge through SW2 to 5 V / 1 kΩ = 5 mA.

![RC filter curve](docs/rc_filter_curve.jpg)

## Simulation (`simulation/`, ngspice + the sketches' logic)

| Press | Raw button (01_RawCounter) | Edges, µs after the first one | RC button (02_RCFilter) | Software (03, 20 ms) |
|---|---|---|---|---|
| 1 | 4 counts (count = 4) | 0, 212, 588, 150300 (on release) | 1 | 1 |
| 2 | 3 counts (count = 7) | 0, 180, 716 | 1 | 1 |
| 3 | 4 counts (count = 11) | 0, 148, 452, 1104 | 1 | 1 |

![Raw bounce](docs/raw_bounce.jpg)

## Firmware (`firmware/`, MIT)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_RawCounter` | Interrupt on every falling edge of D2: counts it, stamps it with `micros()`, prints the edges of each press | 2,920 bytes (9%) |
| `02_RCFilter` | The same counter on D3 (RC filter on the board, `INPUT` because R1 is the pull-up) | 2,752 bytes (8%) |
| `03_SoftwareDebounce` | D2 with no filter: a new state counts only after 20 ms without changes (`millis()`, no `delay()`) | 2,598 bytes (8%) |

## Files

- `kicad/` — schematic, PCB, project, netlist, STEP, ERC/DRC reports, the channel logo footprint (`e101.pretty`).
- `fabrication/` — Gerbers + drill (`CounterBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm, 1 oz, black mask, lead-free HASL).
- `bom/` — parts list with DigiKey part numbers and prices (`costo.json`).
- `docs/` — schematic PDF, assembly drawing, renders, wiring, the simulated waveforms.
- `simulation/` — the ngspice simulation and its results.

## Cost (DigiKey, USD, quantity 1, December 2026; shipping and taxes not included)

Parts for one board **$2.61** (the two B3F-1000 buttons are the most expensive parts, $0.35 each; the RC filter adds
$0.43) + 5 bare PCBs at JLCPCB **$4.00** (their online price for 2-layer boards up to 100 × 100 mm) = **$6.61**. Plus an
Arduino UNO. Nothing was ordered for the video.

## To do before you order

- C1 (Panasonic ECA-1HM100) was on backorder at DigiKey on Dec 23, 2026; ECA-1HM100B from the same series fits the same
  footprint (5 mm can, 2 mm pitch).
- After building: record the real bounce of SW1 with `01_RawCounter` and check that the RC button and
  `03_SoftwareDebounce` add exactly one per press.
