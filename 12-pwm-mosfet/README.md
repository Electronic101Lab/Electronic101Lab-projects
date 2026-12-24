# 12 · PWM for Real: the PWM MOSFET Board (Rev. A)

![PWM MOSFET Board render](docs/render.png)

The project from our video **"PWM Explained: Dim LEDs and Control Motor Speed with a MOSFET and Arduino ($13.55)"**.
An Arduino UNO sets the brightness of a bank of 8 LEDs (75 mA) and the speed of a small DC motor with **PWM**, through
two **logic-level MOSFETs (IRLZ44N)**. You see what the **duty cycle** is, why the **frequency** matters (490 Hz from
`analogWrite()` makes a motor whine, 25 kHz with Timer1 set by hand is silent), why the pin needs a MOSFET, and why the
motor needs a **flyback diode**.

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. Load power (external 5 V) | J1: 1 = +5 V, 2 = GND, for the LEDs and the motor only; C1 470 µF reservoir | J1, C1 |
| B. Arduino UNO | J2: 1 = LED_PWM (D9), 2 = MOTOR_PWM (D10), 3 = GND (common with J1) | J2 |
| C. LED bank (8 × 9.4 mA = 75 mA) | 8 × (330 Ω + red LED) from +5 V to the drain of Q1; D9 → R1 100 Ω → gate; R3 10 k gate pull-down | Q1, R1, R3, R5–R12, D2–D9 |
| D. Motor speed | J3: 1 = M+ (+5 V), 2 = M− (drain of Q2); D1 1N5819 Schottky across the motor; D10 → R2 100 Ω → gate; R4 10 k pull-down | Q2, R2, R4, D1, J3 |

The rule of the series: the signal comes from the Arduino, the energy from its own supply, and the ground is shared.
The pin only charges the gate (about 1700 pF); it never carries the load current.

88 × 54 mm, 2 layers, FR-4 1.6 mm, 1 oz, black mask, all through-hole (easy to hand-solder), 1.0 mm power traces.
Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules, black mask), 27/27 parts checked
> on DigiKey (`kicad/verificacion.md`), all 3D models present, and all three sketches compile for the Arduino UNO R3
> with all warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or
> measured: the numbers below come from the ngspice simulation and the datasheets.

## The numbers (datasheets)

- IRLZ44NPbF (Infineon, Rev. 2.1): 55 V, 47 A, VGS(th) 1.0–2.0 V, **RDS(on) 0.025 Ω max at VGS = 5 V**, Ciss 1700 pF,
  Qg 48 nC max, RθJA 62 °C/W.
- Red LED (Kingbright WP7113ID): 1.9 V at 10 mA → (5 − 1.9) V / 330 Ω = 9.4 mA per branch, 75 mA for all 8.
- 1N5819 (Vishay): 40 V, 1 A Schottky, VF 0.60 V max at 1 A.
- `analogWrite()` on pins 9/10 of the UNO: Timer1, 8-bit phase-correct, 16 MHz / 64 / 510 = **490 Hz**
  (Arduino AVR core 1.8.8). Sketch 3: Timer1 mode 10, TOP = ICR1 = 320, no prescaler →
  16 MHz / (2 × 320) = **25 kHz** (ATmega328P datasheet, Timer1 phase-correct PWM).

## Simulation (`simulation/`, ngspice)

`simulation/simular.py` uses the ngspice DLL that ships with KiCad 10 (edit the `DLL` path for your machine). The
IRLZ44N model is Infineon's MODPEX model (`irlz44n.sin`, Saber format), which we don't redistribute: download it from
https://www.infineon.com/assets/row/public/documents/24/50/irlz44n.sin into `simulation/` and the script converts it
to SPICE syntax when it runs (same elements and parameters). The LED and the motor are approximations: the motor is modeled as 12 Ω + 1 mH with no
back-EMF (a stalled motor, the worst case) — the inductance is our assumption, not a measurement.

![LED bank](docs/led_bank_pwm.jpg)

| Duty cycle (490 Hz) | LED bank average current |
|---|---|
| 25 % | 18.5 mA |
| 50 % | 37.1 mA |
| 75 % | 55.6 mA |
| 100 % | 74.1 mA |

The LEDs are always fully ON or fully OFF: only the fraction of time changes. With 75 mA flowing, the MOSFET drops
1.6 mV.

![Motor current](docs/motor_current_490hz_vs_25khz.jpg)

| Motor at 50 % | Current | Ripple | Power in Q2 |
|---|---|---|---|
| 490 Hz | 0 → 416 mA every cycle (avg 205 mA) | 416 mA | 77 mW |
| 25 kHz | 176 → 228 mA (avg 202 mA) | 52 mA | 518 mW |

- At 490 Hz the coil has 2 ms per cycle, so its current swings all the way: that is the whine you hear.
- At 25 kHz it only has 40 µs: the current barely moves. But each switching edge takes about 1.7 µs with the 100 Ω
  gate resistor, and there are 50 times more edges per second: about 0.5 W in the MOSFET, roughly +32 °C on a bare
  TO-220 (62 °C/W). Fine here; a stronger gate driver would cut it.
- 100 %: 416 mA, simulated RDS(on) 21 mΩ, 3.6 mW.

![Flyback diode](docs/flyback_diode.jpg)

Without D1, every turn-off pushes the drain to 55 V (the MOSFET's own avalanche breakdown). With D1: 5.4 V.

## Firmware (`firmware/`, MIT license)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_LedDimmer` | D9: 0 / 25 / 50 / 75 / 100 % (2 s each) then a fade down and up; prints the value, the duty cycle and the average current | 4,334 bytes (13 %) |
| `02_MotorSpeed` | D10: type 0–9 in the Serial Monitor for 0–100 %; a 150 ms kick at full power when starting from a stop | 3,986 bytes (12 %) |
| `03_Quiet25kHz` | Timer1 at 25 kHz on D9 and D10 (OCR1A / OCR1B from 0 to 320); 25 / 50 / 75 / 100 % | 2,396 bytes (7 %) |

Compiled with arduino-cli 1.6.0, Arduino AVR core 1.8.8, `--warnings all`: 0 warnings. Serial at 115200 baud.
After sketch 3 configures Timer1, `analogWrite()` on pins 9 and 10 no longer works the usual way.

## Bill of materials and cost (`bom/`)

| Ref | Part | DigiKey | USD (qty 1) |
|---|---|---|---|
| Q1, Q2 | Infineon IRLZ44NPBF, logic-level N-MOSFET, TO-220 | IRLZ44NPBF-ND | 2 × 1.80 |
| D1 | Vishay 1N5819-E3/73, Schottky 40 V 1 A | 1N5819-E3/73GICT-ND | 0.24 |
| D2–D9 | Kingbright WP7113ID, red 5 mm | 754-1264-ND | 8 × 0.21 |
| R5–R12 | YAGEO CFR-25JB-52-330R, 330 Ω | 330QBK-ND | 8 × 0.11 |
| R1, R2 | YAGEO CFR-25JB-52-100R, 100 Ω | 100QBK-ND | 2 × 0.10 |
| R3, R4 | YAGEO CFR-25JB-52-10K, 10 k | 13-CFR-25JB-52-10K-ND | 2 × 0.10 |
| C1 | Nichicon UHE1C471MPD, 470 µF 16 V | 493-1522-ND | 0.75 |
| J1, J3 | Phoenix Contact 1729128, 2-pos screw terminal 5.08 mm | 277-1247-ND | 2 × 0.95 |
| J2 | Sullins PRPC003SAAN-RC, 1×3 header | 35-PRPC003SAAN-RC-ND | 0.10 |

- Parts for one board: **$9.55**. 5 bare PCBs at JLCPCB: **$4.00** (their online price for 2-layer boards up to
  100 × 100 mm, quoted Dec 1–2, 2026). **Board total: $13.55.**
- Not on the board: a small DC motor (Adafruit 711, $1.95), a 5 V supply for the loads, an Arduino UNO R3 ($27.60).
- DigiKey prices read Dec 1, Dec 11 and Dec 24, 2026 (USD, quantity 1, no shipping or taxes). Nothing was ordered.

## Fabrication (`fabrication/`)

`PWMBoard_revA_gerbers_JLCPCB.zip` is ready to upload: 2 layers, 1.6 mm, 1 oz, black solder mask, lead-free HASL.
`docs/assembly_top.pdf` shows where each part goes. KiCad 10 project, STEP model and the ERC/DRC reports in `kicad/`.

## To do once it's built

- Measure the LED brightness and current at each duty cycle, the motor whine at 490 Hz vs 25 kHz, and the MOSFET
  temperature at 25 kHz.
- Measure the real motor inductance (the simulation assumes 1 mH).
