# Informe de simulación (ngspice 45 de KiCad 10, punto de operación DC)

Circuito: netlist de KiCad `TransistorAdder.net` (sin cambios), J1 = 5,00 V, botón presionado = 0,1 Ω, suelto = 1 GΩ.
Modelos: 2N3904 Gummel-Poon (APROXIMACION, ver `06_Datasheet/SPICE/2N3904/FUENTE.md`); LED = diodo N=2 ajustado a la
Vf típica de Kingbright (rojo 1,9 V a 10 mA, amarillo 2,1 V y verde 2,2 V a 20 mA; APROXIMACION).

| A | B | N1 (V) | SUM (V) | CARRY (V) | D4 SUM (mA) | D3 CARRY (mA) | I total (mA) | esperado C S | resultado |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 4.00 | 0.17 | 0.09 | 0.00 | 0.00 | 11.5 | 00 | OK |
| 0 | 1 | 4.01 | 4.61 | 0.09 | 7.54 | 0.00 | 24.6 | 01 | OK |
| 1 | 0 | 4.04 | 4.61 | 0.09 | 7.54 | 0.00 | 24.6 | 01 | OK |
| 1 | 1 | 0.17 | 0.17 | 4.61 | 0.00 | 8.39 | 31.6 | 10 | OK |

Criterio: LED encendido = más de 1 mA. **Las 4 combinaciones dan la tabla de verdad del medio sumador.**
