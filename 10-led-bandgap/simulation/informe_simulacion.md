# Simulación DC de la LED Bandgap Board Rev. A (ngspice)

Carril: pin -> 330 ohm -> ánodo (analogRead) -> LED -> GND. Modelos genéricos N = 2.0 (GaAsP/GaP) o 4 (InGaN), RS = 2.0 ohm, IS ajustada a la VF típica de cada hoja Kingbright. ADC = floor(V x 1024 / 5).

## Pin en ALTO (5 V ideales)

| LED | lambda | fotón | VF hoja (típ.) | V ánodo | I | analogRead | VF firmware | VF - fotón |
|---|---|---|---|---|---|---|---|---|
| Red (WP7113ID, GaAsP/GaP) | 627 nm | 1.98 eV | 1.9 V a 10 mA | 1.897 V | 9.40 mA | 388 | 1.895 V | -0.08 V |
| Yellow (WP7113YD, GaAsP/GaP) | 590 nm | 2.10 eV | 1.95 V a 10 mA | 1.946 V | 9.26 mA | 398 | 1.943 V | -0.16 V |
| Green (GaP) (WP7113GD, GaP) | 565 nm | 2.19 eV | 2.0 V a 10 mA | 1.994 V | 9.11 mA | 408 | 1.992 V | -0.20 V |
| Green (InGaN) (WP7113ZGC/G, InGaN) | 520 nm | 2.38 eV | 3.2 V a 20 mA | 3.047 V | 5.92 mA | 624 | 3.047 V | +0.66 V |
| Blue (WP7113QBC/D, InGaN) | 460 nm | 2.69 eV | 3.3 V a 20 mA | 3.142 V | 5.63 mA | 643 | 3.140 V | +0.45 V |

## Pin como INPUT_PULLUP (RPU 20-50 k de la hoja ATmega328P)

| LED | RPU 20 k | RPU 35 k | RPU 50 k | caída vs. pin en ALTO (35 k) |
|---|---|---|---|---|
| Red | 1.669 V, 164 µA | 1.640 V, 95 µA | 1.622 V, 67 µA | 0.256 V |
| Yellow | 1.718 V, 161 µA | 1.690 V, 94 µA | 1.671 V, 66 µA | 0.256 V |
| Green (GaP) | 1.767 V, 159 µA | 1.739 V, 92 µA | 1.721 V, 65 µA | 0.256 V |
| Green (InGaN) | 2.630 V, 117 µA | 2.575 V, 69 µA | 2.539 V, 49 µA | 0.473 V |
| Blue | 2.725 V, 112 µA | 2.671 V, 66 µA | 2.635 V, 47 µA | 0.471 V |

## Pin a 4,7 V en vez de 5 V

| LED | V ánodo | I |
|---|---|---|
| Red | 1.890 V | 8.52 mA |
| Yellow | 1.938 V | 8.37 mA |
| Green (GaP) | 1.987 V | 8.22 mA |
| Green (InGaN) | 3.030 V | 5.06 mA |
| Blue | 3.123 V | 4.78 mA |

Nota: modelos aproximados; la placa no está fabricada. La VF real depende de la pieza (hasta la máxima de la hoja), de la temperatura y de la corriente.
