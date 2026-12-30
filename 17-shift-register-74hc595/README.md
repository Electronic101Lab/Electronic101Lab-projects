# 17 · 8 LEDs from 3 Arduino Pins: the 74HC595 Shift Register Board (Rev. A)

![Shift Register Board render](docs/render.png)

The project from our video **"How to Control 8 LEDs with 3 Arduino Pins: the 74HC595 Shift Register, Bit by Bit"**.
Two **74HC595** shift registers, chained, drive **8 LEDs and a 7-segment display (16 outputs)** from **3 Arduino UNO
pins**: data (SER), shift clock (SRCLK) and latch (RCLK). Along the way: what's inside the chip (a shift register and a
storage register), the clock and the latch bit by bit in slow motion, why the latch stops the flicker, the current
budget of the whole chip, and the daisy chain through QH'.

![Inside the 74HC595](docs/inside_74hc595.jpg)

## How it works (TI SN74HC595 datasheet SCLS041J, Table 8-1)

- **SRCLK rising edge**: every bit moves one place along the shift register, and the bit on **SER** goes into the first
  stage (QA).
- **RCLK rising edge**: the 8 bits of the shift register are copied to the storage register, so QA..QH change **all at
  once** (the latch).
- **OE** high disables the outputs (here tied to GND: always on). **SRCLR** low clears the shift register (here tied to
  5 V: never cleared).
- **QH'** is the last stage of the shift register: wire it to the SER of the next chip and the two become one 16-bit
  register. The **first** byte you send ends up in the **far** chip.

![Clock, bit by bit](docs/clock_bit_by_bit.jpg)

![Daisy chain](docs/daisy_chain.jpg)

## Wiring

![Wiring](docs/wiring.png)

| J1 pin | Signal | Arduino UNO |
|---|---|---|
| 1 | +5V | 5V |
| 2 | SER (data) | D11 |
| 3 | RCLK (latch) | D8 |
| 4 | SRCLK (shift clock) | D12 |
| 5 | GND | GND |
| 6 | QH_OUT (U2 QH') | chain: SER of a third 74HC595 |

| Area | What it does | Parts |
|---|---|---|
| A. Arduino UNO | 1x6 header: power, the 3 signals and the chain output | J1 |
| B. Shift register 1 + 8 LEDs | 74HC595 + 100 nF bypass; QA..QH → 8 × 470 Ω (one 16-DIP network) → 8 red LEDs | U1, C1, RN1, D1..D8 |
| C. Shift register 2 + 7-segment | 74HC595 fed from U1 QH'; QA..QG = segments a..g, QH = decimal point, 8 × 470 Ω; common-cathode display | U2, C2, RN2, DS1 |

92 × 50 mm, 2 layers, FR-4 1.6 mm. **All through-hole**, easy to solder at home. Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 16 3D models present, all 16
> parts checked on DigiKey (`kicad/verificacion.md`), and all three sketches compile for the Arduino UNO R3 with all
> warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or measured; the
> lights in the video follow the exact logic of the sketches.

## The current budget

![Current budget](docs/current_budget.png)

The 74HC595 datasheet (SCLS041J, absolute maximum ratings) allows **±35 mA per output** but only **±70 mA through VCC or
GND** for the whole chip. With a red LED (Kingbright WP7113ID, 1.9 V typical at 10 mA):

- 330 Ω: (5 − 1.9) / 330 = 9.4 mA per LED, **75 mA** with all 8 on: over the limit.
- **470 Ω** (this board): 6.6 mA per LED, **53 mA** with all 8 on: under the limit.

The board takes its 5 V from the UNO's 5V pin.

## Firmware (`firmware/`, MIT)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_BitByBit` | No library: sets SER and pulses SRCLK by hand, 150 ms per edge so you can watch, prints every bit; 2 bytes then one latch pulse | 2,410 bytes (7%) |
| `02_RunningLights` | `shiftOut()` + latch; one bit (`1 << position`) runs back and forth across the 8 LEDs, 80 ms per step with `millis()` | 1,010 bytes (3%) |
| `03_Counter` | The display counts 0-9 once per second (one byte per digit), the LEDs show the count in binary, the decimal point blinks every 0.5 s | 2,280 bytes (7%) |

If it shows garbage: bytes swapped (send the display byte FIRST), `LSBFIRST` instead of `MSBFIRST` (every byte comes out
mirrored), or the latch on the wrong pin (nothing changes).

## Files

- `kicad/` — schematic, PCB, project, netlist, STEP, ERC/DRC reports, part verification, the channel logo footprints
  (`e101.pretty`).
- `fabrication/` — Gerbers + drill (`ShiftBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm).
- `bom/` — parts list with manufacturer part numbers and DigiKey part numbers (no prices).
- `docs/` — schematic PDF, assembly drawing, renders, wiring, current budget, slow-motion graphics.

## To do before you order

- Build it and check it: brightness of the LEDs and the display at 470 Ω, the 5 V current with everything on.
- DS1 (Broadcom HDSP-A153): DigiKey lists 1.8 V typical at 20 mA; the Broadcom datasheet table puts it in the deep red
  column (2.1 V typical). That is (5 − 1.8) / 470 ≈ 6.8 mA or (5 − 2.1) / 470 ≈ 6.2 mA per segment; with all 8 on
  (an "8." on the display) at most about 54 mA for U2, still under 70 mA. Read the datasheet and measure.
