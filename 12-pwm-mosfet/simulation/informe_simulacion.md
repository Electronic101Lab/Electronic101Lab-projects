# Simulación: PWM MOSFET Board Rev. A (ngspice de KiCad 10, transitorio)

Modelos: IRLZ44N = modelo MODPEX de Infineon pasado a SPICE; 1N5819 = modelo de uso común (VF simulado a 1 A: 0.419 V; hoja Vishay: 0,60 V máx.); LED rojo = diodo ajustado a 1,9 V a 10 mA (APROXIMACION); motor = 12 ohm + 1 mH sin fuerza contraelectromotriz (APROXIMACION, peor caso).

## Canal LED (8 x WP7113ID + 330 ohm, PWM 490.2 Hz)

| Ciclo de trabajo | Corriente promedio | Corriente encendido |
|---|---|---|
| 25 % | 18.54 mA | 74.08 mA |
| 50 % | 37.06 mA | 74.08 mA |
| 75 % | 55.57 mA | 74.08 mA |
| 100 % | 74.07 mA | 74.07 mA |

- VDS con el banco encendido: 1.56 mV.
- Compuerta 0,5 -> 4,5 V: 1730.5 ns; drenador cae: 289.1 ns (R1 = 100 ohm + 25 ohm del pin).

## Canal motor (50 %)

| PWM | mín. | máx. | promedio | rizado | pico por D1 | potencia en Q2 |
|---|---|---|---|---|---|---|
| 490hz | -0.0 mA | 415.9 mA | 205.3 mA | 416.0 mA | 412.9 mA | 76.66 mW |
| 25khz | 175.8 mA | 228.1 mA | 202.1 mA | 52.3 mA | 226.3 mA | 517.56 mW |

- 100 %: 415.9 mA, VDS 8.75 mV -> RDS(on) 21.0 mohm, 3.64 mW en Q2 (x 62 C/W = +0.23 C, sin disipador).
- Sin D1 (490 Hz): el drenador salta a 55.3 V al apagar (el modelo incluye la avalancha del diodo interno, 55 V). Con D1: 5.36 V.

Hallazgos: ninguno fuera de límite. El banco de LEDs (~75 mA) y el motor (hasta ~0,42 A frenado) quedan muy lejos de los 47 A del IRLZ44N; la compuerta a 5 V lo enciende del todo (RDS(on) en mohm). Sin D1 cada apagado lleva el drenador a la avalancha: D1 no se quita.
