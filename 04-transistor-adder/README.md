# 04 · Transistor Adder (Rev. A) — from sand to chip

![Transistor Adder render](docs/render.png)

The board from our video **"From Sand to Chip"**: a **half adder built only from NPN transistors** (2N3904, RTL
logic). Press A, press B, and two LEDs show the sum in binary: **1 + 1 = 10**.

| Area | What it does | Parts |
|---|---|---|
| A. Power and inputs | J1 = 5 V in (pin 1 +5V, pin 2 GND). SW1 = A, SW2 = B (pressed = 1, 10 k pull-downs). Yellow LEDs D1/D2 show the inputs | J1, SW1, SW2, R1–R4, D1, D2 |
| B. NAND gate G1 | two transistors in **series**: N1 = NOT (A AND B) | Q1, Q2, R5–R7 |
| C. XOR = SUM | G2 = NAND(A, N1), G3 = NAND(B, N1), G4 = NAND(G2, G3) = A XOR B | Q4–Q9, R10–R18 |
| D. CARRY | G5 = NOT(N1) = A AND B | Q3, R8, R9 |
| E. Output LEDs | Q10 drives the red CARRY LED (D3), Q11 the green SUM LED (D4) | Q10, Q11, R19–R22, D3, D4 |

9 transistors do the math, 2 more just light the result LEDs (so the 6 mA LEDs never load the logic).
100 × 70 mm, 2 layers, FR-4 1.6 mm, all through-hole (easy to hand-solder). Designed in KiCad 10.
The 2N3904s use the `TO-92_Inline_Wide` footprint: spread the straight legs to 2.54 mm.

| A | B | CARRY (D3) | SUM (D4) |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 |
| 1 | 1 | **1** | **0** |

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), 40/40 parts checked on DigiKey
> (exists, active, footprint matches) and an ngspice DC simulation of the real netlist gives the right truth table
> (`simulation/results.md`), but the board has not been manufactured or tested.

## Cost (December 1, 2026, USD, before shipping and taxes)

| Item | Price |
|---|---|
| 5 bare PCBs at JLCPCB (online quote, 2 layers, 100 × 70 mm) | $4.00 |
| Parts for one board at DigiKey (40 parts, see `bom/`) | $5.04 |
| **Total** | **$9.04** |

## What's inside

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 10 project: schematic, PCB, JLCPCB design rules (`.kicad_dru`), colored LED 3D models |
| `fabrication/` | Gerbers + drill file; `TransistorAdder_revA_gerbers.zip` is ready to upload to a PCB fab |
| `bom/` | Bill of materials with manufacturer and DigiKey part numbers and the prices used above |
| `docs/` | Schematic (PDF), 3D renders, top assembly drawing, drill map |
| `simulation/` | `simular.py` (ngspice DC, the 4 input combinations), the 1 + 1 netlist and the results |

## Notes

- Gate HIGH level ≈ 4.0–4.6 V, LOW ≈ 0.17 V; LED current ≈ 6–8 mA; total supply current 12–32 mA (simulated).
- The 2N3904 SPICE model in `simular.py` is the common Gummel-Poon model, not the official onsemi file (approximation).
- Real chips build the same gates with CMOS transistors (a CMOS NAND uses 4 of them).

## Datasheets

Not included (they belong to the manufacturers). Search the part numbers in the BOM on the manufacturer's site or on
DigiKey.

## License

Hardware (`kicad/`, `fabrication/`, `bom/`, `docs/`): **CERN-OHL-P-2.0**; `simulation/simular.py`: MIT. See `LICENSE`
at the root of this repository. Build it, change it, even sell it — just credit **Electronic101Lab**.

---

## En español

La placa del video **"De la arena al chip"**: un **medio sumador hecho solo con transistores NPN** (2N3904, lógica
RTL). Presionas A, presionas B, y dos LED muestran la suma en binario: **1 + 1 = 10**. 9 transistores hacen la cuenta
y 2 encienden los LED. 100 × 70 mm, 2 capas, todo de agujero pasante. **Estado: Rev. A, todavía no fabricada**
(ERC 0, DRC 0, 40/40 piezas verificadas en DigiKey, simulación ngspice correcta). Costo al 1 de diciembre de 2026:
5 placas en JLCPCB $4.00 + piezas de una placa en DigiKey $5.04 = **$9.04** (sin envío).
