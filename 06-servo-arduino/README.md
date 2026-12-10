# 06 · Servo with Arduino UNO + Servo Board (Rev. A)

![Servo Board render](docs/render.png)

The project from our video **"Servo Motor with Arduino UNO: How It Holds an Angle, Why It Resets Your Board, and the
$9 Fix"**. Three Arduino UNO sketches, and a small board that gives the servo **its own 5 V** so its current spikes
never pull the UNO's 5 V down to the brown-out reset (2.7 V).

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. Servo power | J1 = external 5 V for the servo only (4 × AA NiMH or a 5 V adapter). C1 470 µF bulk + C2 100 nF on the servo rail. D1 = servo power present | J1, C1, C2, R1, D1 |
| B. Arduino UNO | J2 to the UNO: 1 = 5V, 2 = A0 (knob), 3 = D9 (signal), 4 = GND. RV1 (10 k trimmer) is powered by the UNO | J2, RV1 |
| C. Servo | J3 = standard servo plug: 1 GND (brown), 2 V+ (red), 3 SIG (orange) | J3 |

Rule of thumb: **signal** from the Arduino, **power** from its own supply, **ground** shared by everything.

50 × 34 mm, 2 layers, FR-4 1.6 mm, all through-hole (easy to hand-solder). Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), 8/8 parts checked on DigiKey
> (exists, active, footprint matches; `kicad/verificacion.md`), all 3D models present, and the three sketches compile
> for the Arduino UNO R3 with all warnings on and **0 warnings in our code** (`firmware/compile_output/`). The board has
> not been manufactured or tested. Still to confirm before ordering: the pin spacing of the Bourns 3386W in the PDF
> drawing (we use KiCad's official footprint for it).

## Firmware (Arduino UNO R3, Servo library 1.3.0)

| Sketch | What it does | Size |
|---|---|---|
| `01_Sweep` | 0° → 180° → 0°, one degree every 15 ms (≈ 2.7 s per sweep); `attach(9, 1000, 2000)` | 2,056 bytes (6 %) |
| `02_KnobServo` | the knob on A0 moves the servo: `analogRead` 0..1023 → `map` 1000..2000 µs; 8 µs deadband against jitter | 1,952 bytes (6 %) |
| `03_PulseByHand` | the same 50 Hz signal written by hand: 1.0 / 1.5 / 2.0 ms pulses every 20 ms | 1,068 bytes (3 %) |

Notes from the Servo library source (`Servo.h` 1.3.0): refresh every 20,000 µs (50 Hz); default range 544–2400 µs
(we use 1000–2000); on the UNO it takes Timer1, so `analogWrite` stops working on pins 9 and 10.
`delayMicroseconds()` is only accurate up to 16383 µs, so `03_PulseByHand` splits the rest of the frame into ms + µs.

## Why the servo resets the UNO (simulation)

`simulation/simular.py` (ngspice, the DLL that ships with KiCad 10; edit the `DLL` path for your machine).
**Assumption:** a 1 A start-up spike (the Adafruit 169 doesn't publish its current), 50 mA for the UNO.

| Servo on the UNO's 5 V, path resistance | 0.5 Ω | 1 Ω | 2 Ω | 2.5 Ω | 3 Ω |
|---|---|---|---|---|---|
| lowest 5 V | 4.47 V | 3.95 V | 2.90 V | **2.38 V (reset)** | **1.85 V (reset)** |

With the Servo Board (servo on 4.8 V batteries through 1 Ω): the UNO's 5 V stays at 4.97 V; 0.2 ms into the spike the
servo line is at 4.38 V with C1 and 3.81 V without it. Full report: `simulation/informe_simulacion.md`.

## Cost (December 9, 2026, USD, DigiKey quantity 1, before shipping and taxes)

| Item | Price |
|---|---|
| Parts for one board (8 parts, see `bom/`) | $5.08 |
| 5 bare PCBs at JLCPCB (online price for 2-layer boards up to 100 × 100 mm, quoted Dec 1–2, 2026) | $4.00 |
| **Board total** | **$9.08** |
| Optional: Adafruit 169 micro servo | $6.96 |
| Optional: Arduino UNO R3 (A000066) | $27.60 |

## What's inside

| Folder | Contents |
|---|---|
| `firmware/` | The three sketches + the compiler output (MIT) |
| `kicad/` | KiCad 10 project: schematic, PCB, JLCPCB design rules (`.kicad_dru`), logo footprint, ERC/DRC reports, DigiKey check |
| `fabrication/` | Gerbers + drill file; `ServoBoard_revA_gerbers_JLCPCB.zip` is ready to upload to a PCB fab |
| `bom/` | Bill of materials with manufacturer and DigiKey part numbers and prices |
| `docs/` | Schematic (PDF), 3D renders, wiring, top assembly drawing, simulation plots |
| `simulation/` | `simular.py` and its results (MIT) |

## Datasheets

Not included (they belong to the manufacturers). Search the part numbers in the BOM on the manufacturer's site or on
DigiKey.

## License

Hardware (`kicad/`, `fabrication/`, `bom/`, `docs/`): **CERN-OHL-P-2.0**; `firmware/` and `simulation/`: MIT. See
`LICENSE` at the root of this repository. Build it, change it, even sell it — just credit **Electronic101Lab**.

---

## En español

El proyecto del video del **servo con Arduino UNO**: tres sketches (barrido, una perilla que mueve el servo y la señal
de 50 Hz hecha a mano) y una placa pequeña que le da al servo **sus propios 5 V**, para que sus picos de corriente no
bajen los 5 V del UNO hasta el reinicio por bajo voltaje (2,7 V). Regla: la **señal** sale del Arduino, la **energía**
de su propia fuente y la **tierra** es compartida. 50 × 34 mm, 2 capas, todo de agujero pasante. **Estado: Rev. A,
todavía no fabricada** (ERC 0, DRC 0, 8/8 piezas verificadas en DigiKey, 0 advertencias al compilar). Costo al 9 de
diciembre de 2026: piezas $5.08 + 5 placas en JLCPCB $4.00 = **$9.08** (sin envío).
