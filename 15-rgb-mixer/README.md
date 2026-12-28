# 15 · Mix Any Color with an RGB LED: the RGB Mixer Board (Rev. A)

![RGB Mixer Board render](docs/render.png)

The project from our video **"How to Mix Any Color with an RGB LED and Arduino: 3 Knobs, PWM and One Resistor per Color
($10.44)"**. Three knobs (10 kΩ trimmers on A0, A1 and A2) mix the red, green and blue chips of one **common-cathode RGB
LED** live, through the UNO's PWM pins 9, 10 and 11. Along the way: what is inside an RGB LED, common cathode vs common
anode, why **each color needs its own resistor**, PWM, `analogRead() >> 2`, a web hex code on the Serial Monitor and a
color wheel that runs on `millis()`.

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. Arduino UNO | J1: 1 = 5V, 2 = A0 (red knob), 3 = A1 (green knob), 4 = A2 (blue knob) · J2: 1 = D9 (red), 2 = D10 (green), 3 = D11 (blue), 4 = GND | J1, J2 |
| B. Color knobs | each knob is a voltage divider: ends to 5V and GND, wiper to A0/A1/A2 | RV1, RV2, RV3 |
| C. RGB LED (common cathode) | D9 → 330 Ω → red · D10 → 150 Ω → green · D11 → 150 Ω → blue · shared cathode → GND | R1, R2, R3, D1 |

LED: Kingbright WP154A4SUREQBFZGC, 5 mm, water clear, common cathode. Pin 1 red, **pin 2 common cathode (longest lead)**,
pin 3 blue, pin 4 green. Its legs are 1.27 mm apart, too tight for clean pads at JLCPCB's rules, so the footprint uses
staggered holes (bend the legs at least 3 mm below the lens, as the datasheet says). Common-anode LED? Wire the shared
lead to 5V and set `COMMON_ANODE = true` in the sketches.

60 × 40 mm, 2 layers, FR-4 1.6 mm, 1 oz, black mask, all through-hole (easy to hand-solder). Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 9 3D models present, and all
> three sketches compile for the Arduino UNO R3 with all warnings on and **0 warnings** (`firmware/compile_output/`).
> The board has not been manufactured or measured. The currents in the video come from an ngspice simulation
> (`simulation/`) with each LED chip modeled from its datasheet curves and the UNO pin as an ideal 5 V source; the colors
> come from the exact logic of the sketches.

## The numbers

- Datasheet (Kingbright WP154A4SUREQBFZGC, Rev V.11A): typical VF at 20 mA **red 1.9 V, green 3.3 V, blue 3.3 V**; max DC
  current red 30 mA, green 25 mA, blue 30 mA; typical luminous intensity at 20 mA red 1300 mcd, green 3600 mcd, blue 900 mcd.
- One resistor per color (ngspice): red 330 Ω → **9.6 mA**, green 150 Ω → **12.9 mA**, blue 150 Ω → **12.6 mA**
  (35 mA in total from the UNO's 5 V, every pin under 20 mA). Red with 150 Ω would take 20.6 mA.
- **One shared 150 Ω resistor** (the classic mistake): red 20.4 mA, green 0.02 mA, blue 0.18 mA. The red chip holds the
  shared node at 1.90 V, below what green and blue need: only red lights up.

![Shared resistor](docs/shared_resistor.jpg)

- PWM: `analogWrite(9, 64)` at about 490 Hz is on for 0.51 ms of every 2.04 ms (25 %): 9.6 mA pulses, 2.41 mA on average.
  0-255 per color → 256 × 256 × 256 = **16,777,216** colors.
- Brightness at our currents (datasheet intensity × current / 20 mA): green ≈ 2,316 mcd, red ≈ 623 mcd, blue ≈ 567 mcd.
  Green is almost 4× brighter than red, so a "255, 255, 255" white can look greenish: scale green down in code or raise R2.

![I-V curves](docs/iv_curves.jpg)

## Firmware (`firmware/`, MIT)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_ColorTest` | Red, green, blue, then yellow, cyan, magenta and white, 1.5 s each; prints the color name | 2,374 bytes (7%) |
| `02_KnobMixer` | Reads the 3 knobs (`analogRead() >> 2`: 0-1023 → 0-255) and writes the 3 PWM pins; prints `R G B -> #RRGGBB` every 250 ms | 2,648 bytes (8%) |
| `03_ColorWheel` | Walks around the color wheel on its own (1536 steps = 6 segments × 256); the red knob sets the speed (1.5 s to 30.7 s per lap); `millis()`, no `delay()` | 1,504 bytes (4%) |

## Files

- `kicad/` — schematic, PCB, project, netlist, STEP, ERC/DRC reports, the channel logo and LED footprints (`e101.pretty`),
  the clear-lens LED 3D model (`MixerBoard.3dshapes`).
- `fabrication/` — Gerbers + drill (`MixerBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm, 1 oz, black mask, lead-free HASL).
- `bom/` — parts list with DigiKey part numbers and prices (`costo.json`).
- `docs/` — schematic PDF, assembly drawing, renders, wiring, common cathode vs common anode, simulation graphics.
- `simulation/` — the ngspice simulation and its results.

## Cost (DigiKey, USD, quantity 1, December 2026; shipping and taxes not included)

Parts for one board **$6.44** (the three Bourns 3386W knobs are the most expensive parts, $1.36 each; the RGB LED is
$1.85) + 5 bare PCBs at JLCPCB **$4.00** (their online price for 2-layer boards up to 100 × 100 mm) = **$10.44**. Plus an
Arduino UNO. Nothing was ordered for the video.

## To do before you order

- Build it and measure the three real currents (a real UNO pin gives a bit less than 5 V under load), then balance the
  white by eye.
- Check the pin pitch of the Bourns 3386W against its PDF (official KiCad footprint).
