# 10 · Why a Red LED Drops 1.9 V and a Blue One 3 V: the LED Bandgap Board (Rev. A)

![LED Bandgap Board render](docs/render.png)

The project from our video **"Why a Red LED Drops 1.9 V and a Blue One 3 V: the Band Gap, Measured with Arduino
($7.56)"**. Five LEDs — red, yellow, a GaP green, an InGaN green and blue — each with its own 330 Ω resistor driven by
an Arduino UNO pin. The anode of every LED also goes to an analog pin, so the UNO reads the **forward voltage (Vf) of
each color** with `analogRead()`. The lesson: energy bands explained simply (valence band, conduction band and the
band gap), how an LED turns the band gap into light, and why bluer light needs more volts.

This lesson answers a question from a viewer, @shnigglizzle. Thanks for asking!

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. To the Arduino UNO | J1: DRIVE1..DRIVE5 → D3..D7, pin 6 GND; J2: SENSE1..SENSE5 → A0..A4, pin 6 GND | J1, J2 |
| B. Five colors, five forward voltages | each lane: pin HIGH → 330 Ω → LED anode (SENSE, to an analog pin) → cathode → GND | R1..R5, D1..D5 |

60 × 36 mm, 2 layers, FR-4 1.6 mm, all through-hole (easy to hand-solder). Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), 12/12 parts checked on DigiKey
> (`kicad/verificacion.md`), all 3D models present, and all three sketches compile for the Arduino UNO R3 with all
> warnings on and **0 warnings** (`firmware/compile_output/`). The board has not been manufactured or measured: the
> voltages below come from a simulation with generic LED models.

## The five LEDs (Kingbright datasheets)

| Ref | Part | Material | Peak wavelength | Vf typ / max | Test current | Photon energy (1239.84 / λ) |
|---|---|---|---|---|---|---|
| D1 | WP7113ID red | GaAsP/GaP | 627 nm | 1.9 / 2.3 V | 10 mA | 1.98 eV |
| D2 | WP7113YD yellow | GaAsP/GaP | 590 nm | 1.95 / 2.4 V | 10 mA | 2.10 eV |
| D3 | WP7113GD green | GaP | 565 nm | 2 / 2.4 V | 10 mA | 2.19 eV |
| D4 | WP7113ZGC/G green | InGaN | 520 nm | 3.2 / 4.0 V | 20 mA | 2.38 eV |
| D5 | WP7113QBC/D blue | InGaN | 460 nm | 3.3 / 4.0 V | 20 mA | 2.69 eV |

![Spectrum](docs/spectrum.jpg)

## The idea in one picture

An electron that falls across the **band gap** (from the conduction band to the valence band) gives out one photon
with about the energy of the gap. To keep electrons arriving at the top of the gap, the supply has to lift each one
by about that energy — so the forward voltage in volts is close to the gap in electron volts.

![Band gap](docs/band_gap.jpg)
![PN junction](docs/pn_junction.jpg)

## Simulation (ngspice, `simulation/`)

`simulation/simular.py` uses the ngspice DLL that ships with KiCad 10 (edit the `DLL` path for your machine). Generic
diode models (RS = 2 Ω; N = 2 for GaAsP/GaP, N = 4 for InGaN) with IS fitted so each LED gives its datasheet's typical
Vf at its test current. Real parts vary up to the datasheet maximum.

| LED | Vf, pin HIGH (5 V → 330 Ω) | Current | Reading | Vf − photon energy | Vf, INPUT_PULLUP (35 k) |
|---|---|---|---|---|---|
| Red | 1.90 V | 9.4 mA | 388 | −0.08 V | 1.64 V, 95 µA |
| Yellow | 1.94 V | 9.3 mA | 398 | −0.16 V | 1.69 V, 94 µA |
| Green (GaP) | 1.99 V | 9.1 mA | 408 | −0.20 V | 1.74 V, 92 µA |
| Green (InGaN) | 3.05 V | 5.9 mA | 624 | +0.66 V | 2.58 V, 69 µA |
| Blue | 3.14 V | 5.6 mA | 643 | +0.45 V | 2.67 V, 66 µA |

The GaAsP/GaP LEDs land within 0.2 V of their photon energy; the InGaN ones need about half a volt more (extra
resistance and barriers in their layers, lost as heat). At a tiny current every Vf drops.

![Vf vs photon energy](docs/vf_vs_photon.jpg)
![Two currents](docs/two_currents.jpg)

## Firmware (Arduino UNO R3)

| Sketch | What it does | Size |
|---|---|---|
| `01_ColorScan` | lights one LED at a time, averages 8 readings of its anode, prints Vf = reading × 5 / 1024 | 3,884 bytes (12 %) |
| `02_PhotonEnergy` | Vf, photon energy (1239.84 / wavelength), the difference, and the current (5 V − Vf) / 330 Ω | 4,472 bytes (13 %) |
| `03_TwoCurrents` | the same LED with the pin HIGH and with `INPUT_PULLUP` (internal 20–50 k pull-up: µA) | 4,386 bytes (13 %) |

Serial Monitor at 9600.

![Color scan](docs/color_scan.jpg)

**Volts are an estimate:** the ADC reference is the UNO's 5 V pin, and on USB it is often a little under 5 V. For
real volts, measure that pin with a multimeter and put the value in `VREF_V`. The current in `02_PhotonEnergy` also
assumes the pin gives a full 5 V (under load it gives a bit less; the ATmega328P datasheet guarantees at least 4.1 V
at 20 mA).

## Bill of materials and cost

`bom/BOM_LEDBandgap_revA.csv` and `bom/costo.json` (USD, DigiKey, quantity 1, no shipping or taxes):
parts for one board **$3.56** (the five LEDs are $2.17; the most expensive is the InGaN green, $1.06) + 5 bare PCBs at
JLCPCB **$4.00** (their online price for 2-layer boards up to 100 × 100 mm, quoted Dec 1–2, 2026) = **$7.56**. Plus an
Arduino UNO R3 ($27.60). Prices read Dec 1, 11 and 22, 2026 (dates per part in the CSV; the Dec 22 prices were read
through a search engine because DigiKey blocks automated reading — check them before ordering). Nothing was ordered
for the video.

## Files

- `kicad/` — schematic, PCB, project, netlist, JLCPCB design rules, logo footprint, 3D models, ERC/DRC reports, STEP
- `fabrication/` — Gerbers + drill (and the same files zipped for JLCPCB)
- `firmware/` — the three sketches (MIT license) and the compiler output
- `simulation/` — the ngspice script, results and report
- `docs/` — schematic PDF, renders, wiring, assembly drawing and the images from the video
