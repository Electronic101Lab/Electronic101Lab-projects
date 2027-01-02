# 20 · Temperature on an OLED with Arduino and a Thermistor: the Thermo OLED Board (Rev. A)

![Thermo OLED Board render](docs/render.png)

The project from our video **"How to Show Temperature on an OLED with Arduino and a Thermistor: analogRead to °C, Step
by Step"**. A **10 k NTC thermistor** in a voltage divider feeds A0 (the divider from our ADC Explorer, project 09), the
**Beta equation** turns the reading into degrees Celsius, a **0.96" SSD1306 OLED** (128 × 64, I2C) shows it with min,
max and a graph, and a **HOT LED** turns on above 30 °C. Touch the thermistor and the number climbs.

## How it works

- **Thermistor:** Vishay NTCLE100E3103JB0, 10 k at 25 °C ±5 %, B25/85 = 3977 K, rated −40 to +125 °C, thermal time
  constant about 15 s, dissipation factor 7 mW/K (Vishay datasheet, doc 29049). Hotter = lower resistance, along a curve.
- **Divider:** +5V → NTC → A0 → 10 k → GND. At 25 °C, A0 = 2.50 V = `analogRead` 512. Hotter = higher reading.
  The divider and the ADC reference are the same 5 V, so the reading doesn't depend on the USB voltage (ratiometric).
- **Counts to °C:** `R = 10k × (1024 / counts − 1)`, then `1/T = 1/298.15 + ln(R / 10k) / 3977`, `°C = T − 273.15`.
  568 counts → 8,028 Ω → 30.0 °C.

![Counts vs temperature (ngspice)](docs/divider_counts_ngspice.jpg)

## Simulation (`simulation/`, ngspice)

| °C | V(A0) | analogRead |
|---|---|---|
| 0 | 1.14 V | 233 |
| 20 | 2.22 V | 454 |
| 25 | 2.50 V | 512 |
| 30 | 2.77 V | 568 |
| 50 | 3.69 V | 754 |

About 11.4 counts per degree near 25 °C (0.087 °C per count); ADC rounding error under 0.13 °C from 0 to 50 °C;
0.25 mA through the divider, about 0.09 °C of self-heating. The bigger error is the ±5 % part: a thermistor 5 % high
reads about 1.1 °C low, so **calibrate** (ice water = 0 °C).

## Wiring

![Wiring](docs/wiring.png)

| Board | Signal | Connect to |
|---|---|---|
| J1-1 | +5V | UNO 5V |
| J1-2 | TEMP | UNO A0 |
| J1-3 | SDA | UNO A4 (or SDA) |
| J1-4 | SCL | UNO A5 (or SCL) |
| J1-5 | HOT | UNO D3 |
| J1-6 | GND | UNO GND |
| J2-1..4 | GND, VCC, SCL, SDA | the OLED module (4 female-female jumpers). **Check your module's pin order: some swap GND and VCC.** |

| Area | What it does | Parts |
|---|---|---|
| A. To the Arduino UNO | 1x6 header | J1 |
| B. Thermistor divider | NTC on top, 10 k below, 100 nF filter (0.5 ms) | TH1, R1, C1 |
| C. OLED display | 1x4 header for the SSD1306 module + 100 nF bypass | J2, C2 |
| D. HOT LED | 330 Ω + red LED (about 9 mA) | R2, D1 |

52 × 34 mm, 2 layers, FR-4 1.6 mm, **all through-hole**. The thermistor sits on the edge next to "TOUCH". Designed in
KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 8 3D models present,
> 7 of 8 parts checked on DigiKey (`kicad/verificacion.md`; **the thermistor's DigiKey number is still to confirm**),
> and all three sketches compile for the Arduino UNO R3 with all warnings on and **0 warnings**
> (`firmware/compile_output/`). The board has not been manufactured or measured; what you see on the screen in the
> video is a simulation driven by the sketches.

## Firmware (`firmware/`, MIT)

Libraries (Library Manager): **Adafruit SSD1306** (2.5.18) and **Adafruit GFX Library** (2.0.0).

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_ThermistorRaw` | every 500 ms prints counts, volts, ohms and °C (Beta equation) to the Serial Monitor | 4,162 bytes (12%) |
| `02_OledTemp` | the temperature big on the OLED (text size 3, one decimal, a circle for the degree sign) | 17,258 bytes (53%) |
| `03_ThermoOLED` | 16-sample average every 250 ms, MIN/MAX, 96-second graph, HOT LED on above 30.0 °C and off below 29.5 °C (hysteresis), CHECK SENSOR; all with `millis()` | 19,086 bytes (59%) |

**The RAM trap:** the compiler reports 755 bytes of RAM for sketch 3, but the SSD1306 library allocates a 1,024-byte
screen buffer at runtime (128 × 64 / 8): 1,779 of 2,048 bytes (87%). If `begin()` fails, the sketch prints
"SSD1306 not found".

![RAM](docs/ram_screen_buffer.jpg)

## When it lies

- **Open thermistor** (a loose wire): A0 = 0 V → 0 counts → infinite ohms → 0 K → sketch 1 prints **−273.1 °C**.
- **Shorted thermistor:** A0 = 5 V → 1023 counts → about 10 Ω → **347 °C**.
- Sketch 3 never trusts the extremes: under 10 or over 1013 counts it shows **CHECK SENSOR** and keeps the LED off.
- Past its rating (125 °C; 150 °C only briefly) the coating can crack: no soldering irons or heat guns.

![Open sensor](docs/open_sensor_minus_273.jpg)

## Files

- `kicad/` — schematic, PCB, project, netlist, ERC/DRC reports, part verification, the grey thermistor 3D model, the
  channel logo footprints (`e101.pretty`).
- `fabrication/` — Gerbers + drill (`ThermoBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm), positions.
- `bom/` — parts list with manufacturer part numbers (no prices).
- `simulation/` — the ngspice divider simulation and its results.
- `docs/` — schematic PDF, assembly drawing, renders, wiring and graphics from the video.

## To do before you order

- Confirm the thermistor on DigiKey (part number, status, 2.5 mm lead spacing).
- Build it, calibrate it in ice water (0 °C) and compare with a reference thermometer at room temperature.
- Check your OLED module's pin order and I2C address (0x3C or 0x3D).
