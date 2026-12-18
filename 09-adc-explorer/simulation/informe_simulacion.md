# Simulación DC de la ADC Explorer Board Rev. A (ngspice)

Paso del ADC: 5 V / 1024 = 4.883 mV. ADC = floor(V x 1024 / 5), tope 1023.

## Perilla (RV1 10k, cursor -> A0)

| giro | V(A0) | ADC |
|---|---|---|
| 0.00 | 0.000 V | 0 |
| 0.05 | 0.250 V | 51 |
| 0.10 | 0.500 V | 102 |
| 0.15 | 0.750 V | 153 |
| 0.20 | 1.000 V | 204 |
| 0.25 | 1.250 V | 256 |
| 0.30 | 1.500 V | 307 |
| 0.35 | 1.750 V | 358 |
| 0.40 | 2.000 V | 409 |
| 0.45 | 2.250 V | 460 |
| 0.50 | 2.500 V | 512 |
| 0.55 | 2.750 V | 563 |
| 0.60 | 3.000 V | 614 |
| 0.65 | 3.250 V | 665 |
| 0.70 | 3.500 V | 716 |
| 0.75 | 3.750 V | 768 |
| 0.80 | 4.000 V | 819 |
| 0.85 | 4.250 V | 870 |
| 0.90 | 4.500 V | 921 |
| 0.95 | 4.750 V | 972 |
| 1.00 | 5.000 V | 1023 |

Thévenin máximo en A0 (cursor al medio): 10k/4 = 2500 ohm.

## Luz (+5V -> LDR1 -> A1 -> R1 10k -> GND)

| LDR1 | V(A1) | ADC | Thévenin |
|---|---|---|---|
| 1 k | 4.545 V | 930 | 909 ohm |
| 2 k | 4.167 V | 853 | 1667 ohm |
| 3 k | 3.846 V | 787 | 2308 ohm |
| 5 k | 3.333 V | 682 | 3333 ohm |
| 7 k | 2.941 V | 602 | 4118 ohm |
| 10 k | 2.500 V | 512 | 5000 ohm |
| 11 k | 2.381 V | 487 | 5238 ohm |
| 20 k | 1.667 V | 341 | 6667 ohm |
| 50 k | 0.833 V | 170 | 8333 ohm |
| 100 k | 0.455 V | 93 | 9091 ohm |
| 200 k | 0.238 V | 48 | 9524 ohm |
| 500 k | 0.098 V | 20 | 9804 ohm |
| 1000 k | 0.050 V | 10 | 9901 ohm |

## LED (pin en ALTO, 5 V ideales -> 330 -> LED; modelo genérico, aprox.)

| LED | Vf típica | V LED | I |
|---|---|---|---|
| rojo | 1.9 V a 10 mA | 1.916 V | 9.35 mA |
| verde | 2.2 V a 20 mA | 2.174 V | 8.56 mA |
| amarillo | 2.1 V a 20 mA | 2.077 V | 8.86 mA |

Los 4 encendidos: 35.3 mA en total.

## Bandas de 03_LedBar (raw x 5 / 1024)

| LED encendidos | desde | hasta |
|---|---|---|
| 0 | 0 | 204 |
| 1 | 205 | 409 |
| 2 | 410 | 614 |
| 3 | 615 | 819 |
| 4 | 820 | 1023 |
