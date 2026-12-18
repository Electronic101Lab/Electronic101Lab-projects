# 09 · Reading the World with the Arduino ADC: the ADC Explorer Board (Rev. A)

![ADC Explorer Board render](docs/render.png)

The project from our video **"Arduino analogRead Explained: Voltage Dividers, a Knob, a Light Sensor and an LED Bar
($10)"**. Two **voltage dividers** that an Arduino UNO reads with `analogRead()` — a knob on A0 and a light sensor
(LDR) on A1 — plus a **4-LED bar** on D3..D6 that shows the reading. Three short sketches go from raw counts to volts
to a bar graph.

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. To the Arduino UNO | J1: 1 = +5V, 2 = GND, 3 = KNOB (A0), 4 = LIGHT (A1); J2: BAR1..BAR4 (D3..D6); C1 100 nF decoupling | J1, J2, C1 |
| B. The knob (A0) | RV1 10 k trimmer: ends to +5V and GND, wiper to A0 | RV1 |
| C. The light (A1) | +5V → LDR1 → A1 → R1 10 k → GND | LDR1, R1 |
| D. The LED bar (D3..D6) | each pin → 330 Ω → LED → GND (green, green, yellow, red) | R2..R5, D1..D4 |

60 × 34 mm, 2 layers, FR-4 1.6 mm, all through-hole (easy to hand-solder). Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), 14/14 parts checked on DigiKey
> (`kicad/verificacion.md`), all 3D models present, and all three sketches compile for the Arduino UNO R3 with all
> warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or measured.

## The ADC (Microchip ATmega328P datasheet 7810D-AVR-01/15)

- 10 bits: **ADC = VIN × 1024 / VREF** (section 23.7). 0 V reads 0; the top code, 1023, is VREF minus one step.
  With VREF = the 5 V pin, one step is 5 V / 1024 ≈ **4.88 mV**.
- "Optimized for analog signals with an output impedance of approximately 10 kΩ or less" (23.6.1).
- 13 ADC clock cycles per conversion (23.4). The Arduino AVR core sets 16 MHz / 128 = 125 kHz → about **104 µs**
  per reading.

![ADC steps](docs/adc_steps.jpg)

## The two dividers (ngspice simulation, `simulation/`)

`simulation/simular.py` uses the ngspice DLL that ships with KiCad 10 (edit the `DLL` path for your machine).
Reading = floor(V × 1024 / 5), capped at 1023.

| Knob (RV1 10 k) | V(A0) | Reading |
|---|---|---|
| bottom | 0.000 V | 0 |
| middle | 2.500 V | 512 |
| top | 5.000 V | 1023 |

Worst-case source resistance on A0 (wiper in the middle): 10 k / 4 = 2.5 kΩ.

| LDR1 (PDV-P8001) | V(A1) | Reading |
|---|---|---|
| 3 k (10 lux, low end of the datasheet range) | 3.846 V | 787 |
| 10 k | 2.500 V | 512 |
| 11 k (10 lux, high end) | 2.381 V | 487 |
| 200 k (dark, datasheet minimum) | 0.238 V | 48 |

Source resistance on A1 = 10 k ∥ LDR1, always below 10 kΩ. The LDR's datasheet: 3–11 kΩ at 10 lux, at least
200 kΩ in the dark (10 s after removing 10 lux). LEDs (generic models): about 8.6–9.4 mA each, about 35 mA with all
four on.

![Knob divider](docs/knob_divider.jpg)
![Light divider](docs/light_divider.jpg)

## Firmware (Arduino UNO R3)

| Sketch | What it does | Size |
|---|---|---|
| `01_RawCounts` | `analogRead(A0)` and `analogRead(A1)`, printed 4 times per second | 2,128 bytes (6 %) |
| `02_Volts` | counts → volts (× 5.0 / 1024) and the LDR's resistance: R1 × (1024 / reading − 1) | 3,890 bytes (12 %) |
| `03_LedBar` | average of 8 readings → 5 bands → 0 to 4 LEDs; set `SOURCE_PIN` to A1 for a light meter | 1,228 bytes (3 %) |

Bands in `03_LedBar` (reading × 5 / 1024): 0–204 none, 205–409 one, 410–614 two, 615–819 three, 820–1023 four.
Serial Monitor at 9600.

![LED bar](docs/led_bar.jpg)

**Volts are an estimate:** the reference is the UNO's 5 V pin, and on USB it is often a little under 5 V. For real
volts, measure that pin with a multimeter and put the value in `VREF_V`.

## Bill of materials and cost

`bom/BOM_ADCExplorer_revA.csv` and `bom/costo.json` (USD, DigiKey, quantity 1, no shipping or taxes):
parts for one board **$6.09** (the most expensive is the LDR, $1.60) + 5 bare PCBs at JLCPCB **$4.00** (their online
price for 2-layer boards up to 100 × 100 mm, quoted Dec 1–2, 2026) = **$10.09**. Plus an Arduino UNO R3 ($27.60).
Prices read Dec 1, 9, 11 and 18, 2026 (dates per part in the CSV; the LDR price was read through a search engine
because DigiKey blocks automated reading — check it before ordering). Nothing was ordered for the video.

## Files

- `kicad/` — schematic, PCB, project, netlist, JLCPCB design rules, logo footprint, 3D models, ERC/DRC reports, STEP
- `fabrication/` — Gerbers + drill (and the same files zipped for JLCPCB)
- `firmware/` — the three sketches (MIT license) and the compiler output
- `simulation/` — the ngspice script, results and report
- `docs/` — schematic PDF, renders, wiring, assembly drawing and the images from the video
