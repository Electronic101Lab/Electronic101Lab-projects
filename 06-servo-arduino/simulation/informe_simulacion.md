# Simulación: alimentación del servo (ngspice de KiCad 10)

Modelo y supuestos: ver la cabecera de `simular.py`. Todo valor marcado APROXIMACION no sale de una hoja de datos:
la corriente del servo (Adafruit 169: no se publica), la carga del UNO, la resistencia de los caminos y la ESR de C1.
Umbral de reinicio: brown-out del ATmega328P a 2.7 V (BODLEVEL del fusible extendido 0xFD, boards.txt de Arduino AVR 1.8.8).

## Caso A: servo conectado al pin 5V del UNO (pico de 1 A)

| Resistencia del camino (APROXIMACION) | 5 V mínimo | ¿Reinicia? |
|---|---|---|
| 0.5 ohm | 4.47 V | no |
| 1 ohm | 3.95 V | no |
| 2 ohm | 2.90 V | no |
| 2.5 ohm | 2.38 V | SÍ |
| 3 ohm | 1.85 V | SÍ |

## Caso B: servo con su propia fuente (Servo Board), UNO en su USB

| C1 470 uF | 5 V del UNO mínimo | Línea del servo mínima | Línea del servo a 0,2 ms del pico |
|---|---|---|---|
| no | 4.97 V | 3.80 V | 3.81 V |
| sí | 4.97 V | 3.89 V | 4.38 V |

## Lectura

- El pico del motor cae entero sobre el camino que comparte con el UNO: a partir de unos 2,2 ohm de cable, fusible y protoboard (1,05 A x 2,2 ohm = 2,3 V perdidos) la línea pasa por debajo de 2,7 V y el UNO se reinicia.
- Con la fuente aparte, la línea de 5 V del UNO solo ve su propio consumo: no se mueve.
- C1 cubre el borde rápido del pico (las primeras décimas de milisegundo); el trabajo de fondo lo hace la fuente aparte.
- Hallazgo aceptado para el video: los números de corriente son supuestos; la placa no está fabricada ni medida.
