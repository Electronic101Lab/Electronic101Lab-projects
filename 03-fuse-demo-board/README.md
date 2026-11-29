# 03 · Fuse Demo Board (Rev. A)

![Fuse Demo Board render](docs/render.png)

The board from our **fuse lesson**: a small 12 V / 5 V supply where **every branch is protected by a different kind of
fuse**, each one in the place where you would find it on a real product:

| Ref | Fuse type | Protects |
|---|---|---|
| F1 | 5×20 mm glass cartridge, time-lag T1A 250 V (Schurter 0031.8201 holder) | the whole board, right at the input |
| RF1 | Radial resettable PTC (polyfuse), 0.5 A hold (Bourns MF-RHT050-0) | the 12 V output (J2) |
| RF2 | SMD 1210 resettable PTC, 0.2 A hold (Littelfuse 1210L020WR) | the 5 V output (J3) |
| F2 | SMD 1206 fast fuse, 0.5 A (Littelfuse 0466.500NR) | the power LED branch |
| F3 | TR5 fuse, time-lag 0.5 A, in a TR5 socket (Littelfuse 56000001009) | the switched 12 V load (J4) |

Input: 12 V AC or DC on J1 (any polarity: ABS2 bridge rectifier) → +12 V rail (470 µF) → L7805 5 V regulator.
J4 is a switched load: an IRLZ44N logic-level MOSFET on the low side, driven from J5 (CTRL, 3.3–5 V, HIGH = on;
10 k pull-down keeps the load off if CTRL floats). 2 layers, 90 × 60 mm, FR-4 1.6 mm. Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** The design passes ERC and DRC (0 violations) and every part was checked on
> DigiKey (exists, active, footprint matches), but the board has not been manufactured or tested.

## What's inside

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 10 project: schematic and PCB (open `FuseDemoBoard.kicad_pro`) |
| `fabrication/` | Gerbers + drill file. `FuseDemoBoard_revA_gerbers.zip` is ready to upload to a PCB fab; `posiciones.csv` = pick-and-place |
| `bom/` | Bill of materials with manufacturer part numbers and DigiKey part numbers |
| `docs/` | Schematic (PDF), 3D renders, top assembly drawing, drill map |

## Notes

- The fuses themselves for F1 (5×20 glass, T1A 250 V) and F3 (TR5 time-lag 0.5 A, e.g. Littelfuse 372 series) go
  into their holders and are **not** in the BOM: pick the rating you want to demo.
- U1 (L7805) has no heatsink: keep the 5 V load under ~120 mA.
- LED current: (5 V − 2 V) / 1 kΩ ≈ 3 mA.
- KiCad has no 3D model for the Bourns MF-RHT050 footprint; the render uses a 7.5 mm disc as a stand-in (looks the
  same, footprint and pads are the real Bourns ones).
- PTCs reset by themselves after the fault is removed and they cool down; F1, F2 and F3 must be replaced once they blow.
  **Never bridge a fuse.**

## Datasheets

Not included (they belong to the manufacturers). Search the part numbers in the BOM on the manufacturer's site or on
DigiKey.

## License

- Hardware (`kicad/`, `fabrication/`, `bom/`, `docs/`): **CERN-OHL-P-2.0** (see `LICENSE` at the root of this repository).

You can build it, change it and even sell it; please credit **Electronic101Lab**.

---

## En español

La placa de nuestra **lección de fusibles**: una fuente pequeña de 12 V / 5 V donde **cada rama está protegida por un
tipo de fusible distinto** (5×20 de vidrio a la entrada, PTC radial en la salida de 12 V, PTC SMD 1210 en la de 5 V,
fusible SMD 1206 en el LED y fusible TR5 en la carga conmutada con un MOSFET IRLZ44N). Entrada de 12 V CA o CC por
J1, con puente rectificador. En `kicad/` está el proyecto de KiCad 10, en `fabrication/` los Gerber listos para
fabricar (el .zip se sube tal cual a JLCPCB u otro fabricante), en `bom/` la lista de partes con los números de
DigiKey y en `docs/` el esquemático en PDF y los renders.

**Ojo: es la Rev. A y todavía no se fabricó ni se probó.** Pasa ERC y DRC sin errores y cada pieza se verificó en
DigiKey, pero no se ha armado. Los fusibles de F1 y F3 no están en la lista: se ponen en su portafusible según la
corriente que quieras mostrar. Cuando el canal pase de 1.000 suscriptores y el video de la lección pase de 1.000 me
gusta y 500 comentarios, armamos la placa real en nuestro laboratorio.

Licencia: hardware CERN-OHL-P-2.0. Puedes armarla, modificarla y venderla; menciona a Electronic101Lab.
