# 03 · Fuse Demo Board (Rev. A)

![Fuse Demo Board render](docs/render.png)

The board from our **fuse lesson** and our **circuit protection** episode: a small 12 V / 5 V supply where **every
branch is protected by a different kind of protector**, each one in the place where you would find it on a real
product:

| Ref | Protector | Protects |
|---|---|---|
| F1 | 5×20 mm glass cartridge, time-lag T1A 250 V (Schurter 0031.8201 holder + Littelfuse 0218001.MXP) | the whole board, right at the input |
| BR1 | Bridge rectifier (Diotec ABS2) | reverse polarity: 12 V AC or DC of any polarity works |
| RF1 | Radial resettable PTC (polyfuse), 0.5 A hold (Bourns MF-RHT050-0) | the 12 V output (J2) |
| RF2 | SMD 1210 resettable PTC, 0.2 A hold (Littelfuse 1210L020WR) | the 5 V output (J3) |
| F2 | SMD 1206 fast fuse, 0.5 A (Littelfuse 0466.500NR) | the power LED branch |
| F3 | TR5 time-lag 0.5 A fuse (Littelfuse 37205000411) in a TR5 socket (Littelfuse 56000001009) | the switched 12 V load (J4) |

Input: 12 V AC or DC on J1 → F1 → BR1 → +12 V rail (470 µF) → L7805 5 V regulator. With 12 V DC in, the "+12 V"
rail is really about 10 V (two bridge diodes). J4 is a switched load: an IRLZ44N logic-level MOSFET on the low side,
driven from J5 (CTRL, 3.3–5 V, HIGH = on; 10 k pull-down keeps the load off if CTRL floats). 2 layers, 90 × 60 mm,
FR-4 1.6 mm. Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** The design passes ERC and DRC (0 violations) and every part was checked on
> DigiKey (exists, active, footprint matches), but the board has not been manufactured or tested. The firmware
> compiles with zero warnings and the protection was simulated in ngspice, but nothing was measured on real hardware.

## What's inside

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 10 project: schematic and PCB (open `FuseDemoBoard.kicad_pro`) |
| `fabrication/` | Gerbers + drill file. `FuseDemoBoard_revA_gerbers.zip` is ready to upload to a PCB fab; `posiciones.csv` = pick-and-place |
| `bom/` | Bill of materials with manufacturer and DigiKey part numbers (now including the two fuses); `costo.json` = prices |
| `firmware/` | Three Arduino UNO sketches + the compiler output (`compile_output/`) |
| `simulation/` | `simular.py` (ngspice) and its results: reverse polarity and a short on the 12 V output |
| `docs/` | Schematic (PDF), 3D renders, top assembly drawing, drill map, wiring and simulation images |

## Firmware (Arduino UNO R3)

Compiled with arduino-cli 1.6.0 (`arduino:avr:uno`, `--warnings all`): **0 warnings**.

| Sketch | What it does | Size |
|---|---|---|
| `01_LoadSwitch` | D9 → CTRL: switches the 12 V load on J4 on and off every 2 s | 2,086 bytes |
| `02_RailWatch` | Reads the 12 V output, the 5 V output and the load supply, and prints which protector opened | 2,768 bytes |
| `03_SafeLoad` | Turns the load on only if the rails are healthy; if a protector opens it switches the load off and stays off until RESET; the built-in LED blinks 1 = RF1, 2 = RF2, 3 = F3 | 2,832 bytes |

![Wiring](docs/wiring.png)

Wiring (UNO on USB, board on its own 12 V, **common ground**):

- J5-1 CTRL → D9, J5-2 GND → GND
- J2-1 (12 V OUT, after RF1) → 27 k → **A0** → 10 k → GND
- J4-1 (LOAD +, after F3) → 27 k → **A2** → 10 k → GND
- J3-1 (5 V OUT, after RF2) → 10 k in series → **A1**

The 27 k / 10 k dividers divide by 3.7, so the pin stays under 5 V up to about 18.5 V on the rail. The code counts a
12 V rail as healthy above 8 V and the 5 V rail above 4 V. The fuses do the protecting; the Arduino only tells you
where to look.

## Simulation (ngspice)

`simulation/simular.py` uses the ngspice library that ships with KiCad 10. Diode models are fitted to two points of
each datasheet (they are **not** manufacturer models), and the PTC is a **simplified electro-thermal model** tuned to
the Bourns MF-RHT050 datasheet (0.5 A hold does not trip, 0.92 A trips, 2.0 s at 2.5 A against a 2.5 s maximum, 0.9 W
when tripped).

| Case (20 Ω load) | Right way: drop / heat | Backwards |
|---|---|---|
| No protection | 0 V | the load sees **−12 V** |
| Schottky 1N5819 in series | 0.49 V / 0.28 W | blocked (0 V) |
| Bridge ABS2 (datasheet max VF) | 1.98 V / 0.99 W | still **+10.0 V** |

Short on J2, fed from a small 12 V adapter modeled with 4 Ω inside (an assumption): 0.265 A normal, **1.94 A** with
the short, RF1 trips after **3.8 s**, then about 105 mA keeps it tripped; it conducts again after the short is
removed. F1 (1 A time-lag) does not open: 1.94 A is about 194 % of its rating, and the Littelfuse 218 datasheet allows
up to 120 s at 210 %.

![PTC short simulation](docs/ptc_short_simulation.jpg)

## Cost

DigiKey, USD, quantity 1, read on Dec 22, 2026: **$18.56** in parts for one board (the protection alone: $8.34), plus
5 bare PCBs at JLCPCB for $4.00 (online price for 2-layer boards up to 100 × 100 mm, quoted Dec 1-2, 2026) = **$22.56**.
Not included: the Arduino UNO, a 12 V adapter and the 5 breadboard resistors for the sketches. Details in
`bom/costo.json`. Heads-up: the 10 µF C3 (CL31A106KBHNNNE) was out of stock that day; use an equivalent 10 µF 50 V 1206.

## Notes

- U1 (L7805) has no heatsink: keep the 5 V load under ~120 mA.
- LED current: (5 V − 2 V) / 1 kΩ ≈ 3 mA.
- KiCad has no 3D model for the Bourns MF-RHT050 footprint; the render uses a 7.5 mm disc as a stand-in (footprint
  and pads are the real Bourns ones).
- PTCs reset by themselves after the fault is removed and they cool down; F1, F2 and F3 must be replaced once they blow.
  **Never bridge a fuse, and never replace it with a bigger one.**

## Datasheets

Not included (they belong to the manufacturers). Search the part numbers in the BOM on the manufacturer's site or on
DigiKey.

## License

- Hardware (`kicad/`, `fabrication/`, `bom/`, `docs/`): **CERN-OHL-P-2.0** (see `LICENSE` at the root of this repository).
- Firmware and simulation (`firmware/`, `simulation/`): **MIT** (see `firmware/LICENSE`).

You can build it, change it and even sell it; please credit **Electronic101Lab**.

---

## En español

La placa de nuestra **lección de fusibles** y del episodio de **protección de circuitos**: una fuente pequeña de
12 V / 5 V donde **cada rama tiene una protección distinta** (5×20 de vidrio lento a la entrada, puente rectificador
contra la polaridad inversa, PTC radial en la salida de 12 V, PTC SMD 1210 en la de 5 V, fusible SMD 1206 en el LED y
fusible TR5 en la carga conmutada con un MOSFET IRLZ44N). En `firmware/` hay tres programas para el Arduino UNO
(encender la carga, decir qué protección se abrió y dejar la carga apagada hasta RESET), en `simulation/` la
simulación en ngspice (polaridad inversa y un corto en la salida de 12 V), en `kicad/` el proyecto de KiCad 10, en
`fabrication/` los Gerber, en `bom/` la lista de partes con precios y en `docs/` el esquemático, los renders y el
cableado.

**Ojo: es la Rev. A y todavía no se fabricó ni se probó.** Pasa ERC y DRC sin errores, el firmware compila sin
advertencias y la protección está simulada, pero nada se midió en una placa real. Costo: $18.56 en piezas (DigiKey,
22-dic-2026) + 5 placas en JLCPCB $4.00 = $22.56.

Licencia: hardware CERN-OHL-P-2.0, firmware y simulación MIT. Puedes armarla, modificarla y venderla; menciona a
Electronic101Lab.
