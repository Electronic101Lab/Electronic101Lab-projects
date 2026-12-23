# 11 · The Capacitor in Time: the RC Time Board (Rev. A)

![RC Time Board render](docs/render.png)

The project from our video **"Capacitor Charging Explained: the RC Time Constant (63%) Measured with Arduino
($5.90)"**. An Arduino UNO **charges and discharges** a capacitor through a resistor from a digital pin and watches the
voltage with `analogRead()`. You see the curve, measure the **time constant tau = R × C**, check why one tau is always
**63.2 %**, and turn the UNO into a **capacitance meter** (C = tau / R).

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. To the Arduino UNO | J1: 1 = SLOW_DRIVE (D7), 2 = SLOW_SENSE (A0), 3 = FAST_DRIVE (D8), 4 = FAST_SENSE (A1); J2: 1 = LED (D9), 2 = GND | J1, J2 |
| B. Slow RC (tau = 4.7 s) | D7 → R1 10 k → C1 470 µF → GND; C1 → R2 10 k → A0 | R1, C1, R2 |
| C. Fast RC (tau = 0.1 s) | D8 → R3 10 k → C2 10 µF → GND; C2 → R4 10 k → A1 | R3, C2, R4 |
| D. Charging LED | D9 → R5 330 Ω → red LED → GND | R5, D1 |

There is no 5 V wire: the Arduino pins charge the capacitors themselves (0.5 mA at most: 5 V / 10 k). R2 and R4 sit in
series with the analog inputs: almost no current flows into an analog pin, so they don't change the curve, but they
limit the current through the pin's protection diodes if you unplug the UNO while a capacitor is full.

50 × 30 mm, 2 layers, FR-4 1.6 mm, all through-hole (easy to hand-solder). Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), 10/10 parts checked on DigiKey
> (`kicad/verificacion.md`), all 3D models present, and all three sketches compile for the Arduino UNO R3 with all
> warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or measured: the
> numbers below come from the ngspice simulation and the datasheets.

## The curve (ngspice simulation, `simulation/`)

`simulation/simular.py` uses the ngspice DLL that ships with KiCad 10 (edit the `DLL` path for your machine). The
analog input is modelled with the ATmega328P's typical 100 MΩ input resistance; a separate run adds the datasheet's
worst-case 1 µA pin leakage.

Charging: V = 5 V × (1 − e^(−t/RC)). Discharging: V = V0 × e^(−t/RC).

![Charge curve](docs/charge_curve.jpg)

| Slow RC (10 k + 470 µF) | Time | % of 5 V | Reading |
|---|---|---|---|
| 1 tau | 4.7 s | 63.2 % | 647 |
| 2 tau | 9.4 s | 86.5 % | 885 |
| 3 tau | 14.1 s | 95.0 % | 972 |
| 4 tau | 18.8 s | 98.1 % | 1005 |
| 5 tau | 23.5 s | 99.3 % | 1016 |

- Simulated time to 63.2 %: slow RC 4.700 s, fast RC (10 k + 10 µF) 0.100 s.
- Discharging: 36.8 % left after one tau (same 4.7 s).
- Electrolytic capacitors are ±20 %: tau of the slow RC between 3.76 s and 5.64 s.
- Worst-case 1 µA leakage into A0: 10.5 mV across R2 = 3 counts.
- Reading = floor(V × 1024 / 5) (ATmega328P datasheet 7810D, section 23.7). One `analogRead()` takes about 104 µs
  (13 ADC clocks at 125 kHz, section 23.4 + Arduino AVR core), so timing resolution is about 0.1 % on the fast RC.

![Fast vs slow](docs/fast_vs_slow.jpg)

## Firmware (`firmware/`, MIT license)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_ChargeCurve` | D7 high 25 s / low 25 s; prints the capacitor voltage every 50 ms for the Serial Plotter, with a 63.2 % line | 3,976 bytes (12 %) |
| `02_TimeConstant` | empties C1, times the climb to 647 counts (63.2 %) with `micros()`, lets it fill to 1016 (5 tau), then times the fall to 377 (36.8 %) | 2,722 bytes (8 %) |
| `03_CapacitanceMeter` | both RCs, three runs each, prints C = tau / R in µF (µs / Ω = µF) | 4,454 bytes (13 %) |

Compiled with arduino-cli 1.6.0, Arduino AVR core 1.8.8, `--warnings all`: 0 warnings. Serial at 115200 baud.

Why it works even if your USB gives 4.8 V: the same pin voltage charges the capacitor and sets the ADC reference, so
63.2 % is still 63.2 % — tau doesn't depend on the exact supply. C = tau / R does depend on the 5 % resistor tolerance.

## Bill of materials and cost (`bom/`)

| Ref | Part | DigiKey | USD (qty 1) |
|---|---|---|---|
| C1 | Nichicon UHE1C471MPD, 470 µF 16 V | 493-1522-ND | 0.75 |
| C2 | Panasonic ECA-1HM100, 10 µF 50 V | P5178-ND | 0.23 |
| R1–R4 | YAGEO CFR-25JB-52-10K, 10 k | 13-CFR-25JB-52-10K-ND | 4 × 0.10 |
| R5 | YAGEO CFR-25JB-52-330R, 330 Ω | 330QBK-ND | 0.11 |
| D1 | Kingbright WP7113ID, red 5 mm | 754-1264-ND | 0.21 |
| J1 | Sullins PRPC004SAAN-RC, 1×4 header | 35-PRPC004SAAN-RC-ND | 0.10 |
| J2 | Sullins PRPC002SAAN-RC, 1×2 header | 35-PRPC002SAAN-RC-ND | 0.10 |

Parts for one board **$1.90** + 5 bare PCBs at JLCPCB **$4.00** = **$5.90** (USD, no shipping or taxes). Prices read
on DigiKey between Dec 1 and Dec 23, 2026 (dates per line in `bom/BOM_RCTimeLab_revA.csv`); the JLCPCB price is their
online price for 2-layer boards up to 100 × 100 mm (Dec 2026). Nothing was ordered. Plus an Arduino UNO R3.

## Files

- `kicad/` — KiCad 10 project (schematic, PCB, rules, ERC/DRC reports, DigiKey verification, STEP).
- `fabrication/` — Gerbers and drill file; `RCBoard_revA_gerbers_JLCPCB.zip` is ready to upload (2 layers, 1.6 mm,
  1 oz, HASL, black mask).
- `docs/` — schematic PDF, assembly drawing, renders, wiring and curve images.
- `simulation/` — the ngspice script and its results.

## To do

- Build the board and measure the real curve and tau of C1 and C2 (expected within ±20 %).
- C2 (ECA-1HM100) was on backorder on Dec 23, 2026; the ECA-1HM100B is the same value and footprint.
