# 05 · Differential Pressure Sensors (Rev. A) — two sensors, one live touchscreen

![Sensor board render](docs/render.png)

A small sensor board that carries **two pressure sensors** and plugs straight into a **Waveshare
ESP32-S3-Touch-LCD-3.5B** (ESP32-S3, 3.5" 320×480 capacitive touch display), which shows both readings live.

| Sensor | Part | What it measures | Bus |
|---|---|---|---|
| U1 | Superior Sensor Technology **ND130-SM02-R** | **Differential**: the difference between Port A and Port B, 6 selectable ranges from ±2 to ±30 inH2O | I2C 0x28 |
| U2 | All Sensors **DLHR-L30G-E1BD-C-NAV8** | **Gage**, 0 to 30 inH2O (against the room air) | I2C 0x29 |

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> **Status: Rev. A.** ERC 0, DRC 0 with JLCPCB's design rules (black solder mask), schematic and PCB in sync.
> Boards from this same layout were built and run in our lab (see the video); this release updates the silkscreen to
> the channel's (logo, name, date) — same nets, same parts, same placement.

## Functional areas

| Area | Content | Key points |
|---|---|---|
| A. Sensor power | FB1, C1, C2, U3 (TPS7A2033), C3 | VBUS (5 V USB) → ferrite → +5F → LDO → **+3.3VA, sensors only**. 10 µVrms LDO; load < 10 mA of 300 mA. |
| B. ESP32-S3 connection | J1 (2×16 right-angle male header, 2.54 mm) | Mates with J8 on the back of the display board. Uses VBUS, GND, IO17 (SDA), IO18 (SCL), IO21 (ND130 data ready), IO38 (DLHR end of conversion). |
| C. Pressure sensors | U1, U2, C4, C5, R1, R2, R3 | Dedicated I2C bus at 400 kHz. R1 holds the DLHR /SS high (I2C mode); R2/R3 4.7 k pull-ups to +3.3VA; decoupling at each supply pin. |

**Why a dedicated I2C bus:** the display board's own I2C bus is shared by the touch controller, RTC, IMU, PMIC and IO
expander. The ESP32-S3's second I2C controller can be routed to any GPIO, so the sensors get their own bus on
IO17/IO18: no address clashes and no traffic delaying samples.

**Pneumatics:** one test line, a wye, and the same length of tubing to **Port B** of each sensor; both Ports A stay
open to the air inside the enclosure (the reference). Check on first power-up: blow gently into the line, both
readings must rise. Dry, non-corrosive air only.

## Board

| Item | Value |
|---|---|
| Size / stack-up | 60.5 × 31.0 mm, 2 layers, 1.6 mm FR-4, 1 oz, GND pour on both sides, black mask, white silkscreen |
| Mounting | Stands on J1 (right angle) in J8, perpendicular to the display. H1/H2: M2 holes for an enclosure bracket |
| Assembly | JLCPCB can place U3, FB1, C1–C5, R1–R3 (`fabrication/JLCPCB_BOM.csv`, `JLCPCB_CPL.csv`; U3 rotation already corrected). Hand-solder U1 (SMD, extended pads, MSL 3), U2 (through-hole) and J1 |
| Check | `kicad/erc.rpt`, `kicad/drc.rpt` |

## Cost (December 2, 2026, USD, before shipping and taxes)

| Item | Price |
|---|---|
| Parts for one sensor board (DigiKey, JLCPCB Parts, LCSC; 1-piece prices, see `bom/cost_DiffPressureSensors_revA.csv`) | $112.89 |
| 5 bare PCBs at JLCPCB (online quote: 2 layers, 60.5 × 31 mm, black) | $4.00 |
| **Sensor board** | **$116.89** |
| Waveshare ESP32-S3-Touch-LCD-3.5B (waveshare.com, from) | $25.99 |
| **Whole build** | **$142.88** |

The two sensors are 97 % of the parts cost.

## What's inside

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 10 project: schematic, PCB, JLCPCB design rules (`.kicad_dru`), custom symbols/footprints/3D models (`e101.*`), ERC/DRC reports |
| `fabrication/` | Gerbers + drill; `DiffPressureSensors_revA_gerbers_JLCPCB.zip` is ready to upload; JLCPCB BOM and CPL |
| `bom/` | Full BOM (manufacturer, DigiKey and LCSC numbers) and the cost sheet |
| `docs/` | Schematic (PDF), J8/J1 interconnection drawing, 3D renders, drill map |

## Datasheets

Not included (they belong to the manufacturers): ND Series (Superior Sensor Technology, DS-0003), DLHR Series
(All Sensors, DS-0350), TPS7A20 (Texas Instruments), ESP32-S3-Touch-LCD-3.5B (Waveshare wiki).

## License

Hardware (`kicad/`, `fabrication/`, `bom/`, `docs/`): **CERN-OHL-P-2.0**, see `LICENSE` at the root of this
repository. Build it, change it, even sell it — just credit **Electronic101Lab**.

---

## En español

Una placa pequeña con **dos sensores de presión** que se enchufa directo a una **Waveshare ESP32-S3-Touch-LCD-3.5B**
(pantalla táctil capacitiva de 3,5"), que muestra las dos lecturas en vivo. U1 = Superior **ND130** (diferencial:
la diferencia entre el puerto A y el B, 6 rangos de ±2 a ±30 inH2O); U2 = All Sensors **DLHR-L30G** (manométrico,
0 a 30 inH2O contra el aire del ambiente). Bus I2C propio en IO17/IO18 y un LDO de bajo ruido solo para los sensores.
**Estado: Rev. A**, ERC 0 y DRC 0 con las reglas de JLCPCB; placas de este mismo diseño ya funcionan en nuestro
laboratorio. Costo al 2 de diciembre de 2026: partes $112.89 + 5 placas en JLCPCB $4.00 = **$116.89** la placa de
sensores; con la pantalla ($25.99) **$142.88** (sin envío).
