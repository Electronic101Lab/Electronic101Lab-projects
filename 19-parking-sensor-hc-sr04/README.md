# 19 · Build an Arduino Parking Sensor with HC-SR04: the Parking Sensor Board (Rev. A)

![Parking Sensor Board render](docs/render.png)

The project from our video **"Build an Arduino Parking Sensor with HC-SR04: Echo Time to Centimeters, Beeps and an LED
Bar"**. An **HC-SR04** ultrasonic module measures the distance, a **4-LED bar** (green, green, yellow, red) shows it,
and a **passive buzzer** beeps faster as you get closer, with a steady tone under 10 cm. The beeper (transistor + diode)
comes from our Melody Buzzer Board (project 13) and the LED bar from the ADC Explorer (project 09).

## How it works

- A 10 µs HIGH pulse on **TRIG** starts one measurement. The module sends 8 cycles of 40 kHz sound and raises
  **ECHO**; ECHO goes LOW when the echo returns, so its HIGH time is the round trip.
- **distance = echo time × speed of sound ÷ 2.** At 20 °C sound travels about 343 m/s = 0.0343 cm/µs, so 1 m is a
  5,831 µs echo. The datasheet shortcut: µs ÷ 58 = cm.
- Temperature matters: about 331.3 + 0.606 × T m/s. With 343 m/s fixed, an object at 100 cm reads 103.5 cm at 0 °C
  and 97.3 cm at 35 °C (`calculo` in the project).
- Bar: under 80 cm 1 LED, under 50 cm 2, under 30 cm 3, under 15 cm 4. Beeps: period = distance × 8 ms
  (50 cm → 400 ms, 20 cm → 160 ms); under 10 cm a steady tone; 100 cm or more, silence.

![TRIG and ECHO](docs/trig_echo_timing.jpg)

## Wiring

![Wiring](docs/wiring.png)

| Board | Signal | Connect to |
|---|---|---|
| J1-1 | +5V | UNO 5V |
| J1-2, J1-6 | GND | UNO GND |
| J1-3 | TRIG | UNO D9 |
| J1-4 | ECHO | UNO D10 |
| J1-5 | BUZZ | UNO D8 |
| J2-1..4 | BAR1..BAR4 | UNO D3..D6 |
| J3-1..4 | VCC, TRIG, ECHO, GND | the HC-SR04, same order as the module (4 female-female jumpers) |

| Area | What it does | Parts |
|---|---|---|
| A. To the Arduino UNO | 1x6 + 1x4 headers | J1, J2 |
| B. HC-SR04 sensor | the module's header + 100 nF on +5V | J3, C1 |
| C. Beeper | passive CEM-1206S switched by a PN2222A (4.3 mA of base current from D8), 10 k pull-down, 1N4007 across the coil | BZ1, Q1, R1, R2, D5 |
| D. Distance bar | 4 LEDs with 330 Ω each (about 9 mA) | D1..D4, R3..R6 |

64 × 42 mm, 2 layers, FR-4 1.6 mm. **All through-hole**, easy to solder at home. Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 17 3D models present, all 17
> parts checked on DigiKey (`kicad/verificacion.md`), and all three sketches compile for the Arduino UNO R3 with all
> warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or measured; what
> reacts in the video is a simulation driven by the logic of the sketches.

## When it fails

- **Soft things** (foam, cushions, coats) swallow and scatter the sound: no echo comes back.
- **Angled smooth walls** reflect the sound away like a mirror: no echo, or an echo from something farther away.
- **Thin poles** and anything outside the ~15° beam can disappear.
- `03_ParkingSensor` keeps the last distance for up to 3 pings without echo (about 0.2 s), then says "nothing there".
  That stops the beeper from stuttering, but it cannot see a wall that never echoes: a parking sensor helps, you
  still look.

![Lost echoes](docs/lost_echoes.jpg)

**Plug the module in the right way round:** 5 V on its GND pin can damage it. J3 copies the module's pin order.

## Firmware (`firmware/`, MIT)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_EchoDistance` | one ping every 100 ms, `pulseInLong()` with a 25 ms timeout (about 4.3 m), prints µs and cm (float, × 0.0343 ÷ 2) | 3,722 bytes (11%) |
| `02_DistanceBar` | the distance on the 4-LED bar (80 / 50 / 30 / 15 cm), whole-number math, rounded | 2,700 bytes (8%) |
| `03_ParkingSensor` | bar + beeps that speed up (period = cm × 8 ms), steady tone under 10 cm, 3 pings without echo = nothing; all with `millis()`, no `delay()` | 2,564 bytes (7%) |

`pulseInLong()` times with `micros()`; the Arduino reference says it handles interrupts better than `pulseIn()`, and
`tone()` runs on Timer2 interrupts.

![LED bar bands](docs/led_bar_bands.jpg)

## Files

- `kicad/` — schematic, PCB, project, netlist, design rules, ERC/DRC reports, part verification, 3D models for the
  colored LEDs, the channel logo footprints (`e101.pretty`).
- `fabrication/` — Gerbers + drill (`ParkingBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm), positions.
- `bom/` — parts list with manufacturer part numbers and DigiKey part numbers (no prices).
- `docs/` — schematic PDF, assembly drawing, renders, wiring and timing graphics.

## To do before you order

- Build it and measure real distances against a tape measure: cardboard, foam and a wall at 0°, 30° and 60°.
- Check whether the beeps (`tone()` on Timer2) change the readings.
- HC-SR04 clones vary: check the datasheet of the module you buy.
