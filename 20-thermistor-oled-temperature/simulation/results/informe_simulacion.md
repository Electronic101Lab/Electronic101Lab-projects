# Simulación del divisor del termistor (ngspice)

+5V -> TH1 NTC 10k (B25/85 = 3977 K) -> A0 -> R1 10k -> GND. ADC = floor(V x 1024 / 5).

| °C | R NTC (Ω) | V(A0) | analogRead | el firmware calcula | error |
|---|---|---|---|---|---|
| -10 | 58952 | 0.725 | 148 | -10.07 | -0.07 |
| -5 | 44474 | 0.918 | 187 | -5.12 | -0.12 |
| 0 | 33900 | 1.139 | 233 | -0.03 | -0.03 |
| 5 | 26094 | 1.385 | 283 | 4.93 | -0.07 |
| 10 | 20272 | 1.652 | 338 | 9.98 | -0.02 |
| 15 | 15887 | 1.931 | 395 | 14.95 | -0.05 |
| 20 | 12555 | 2.217 | 454 | 20.00 | -0.00 |
| 25 | 10000 | 2.500 | 512 | 25.00 | +0.00 |
| 30 | 8025 | 2.774 | 568 | 29.99 | -0.01 |
| 35 | 6486 | 3.033 | 621 | 34.99 | -0.01 |
| 40 | 5278 | 3.273 | 670 | 39.98 | -0.02 |
| 45 | 4324 | 3.491 | 714 | 44.89 | -0.11 |
| 50 | 3563 | 3.687 | 754 | 49.87 | -0.13 |
| 55 | 2954 | 3.860 | 790 | 54.93 | -0.07 |
| 60 | 2463 | 4.012 | 821 | 59.89 | -0.11 |

- Sensibilidad a 25 °C: 11.45 cuentas/°C = 0.087 °C por cuenta.
- Error de cuantización máximo 0-50 °C: 0.13 °C (solo el ADC; sin contar la tolerancia de ±5 % de R25 y R1).
- Corriente del divisor a 25 °C: 0.25 mA; potencia en el NTC 0.625 mW; autocalentamiento ≈ 0.089 °C con δ = 7 mW/K.
- NTC abierto: V(A0) = 0.0 V, analogRead 0, 01 imprime -273.15 °C.
- NTC en corto: V(A0) = 5.0 V, analogRead 1023, 01 imprime 347.4 °C.
- Filtro en A0: tau = 0.5 ms.
- Tolerancia: un NTC 5 % más alto que 10 k a 25 °C se lee -1.13 °C (por eso conviene calibrar).
- Dedo (primer orden, tau 15 s, 22 -> 32 °C, referencia): 5 s 24.83 °C, 15 s 28.32 °C, 30 s 30.65 °C.
- RAM de 03_ThermoOLED: 755 B globales (compilador) + 1024 B del buffer del SSD1306 en tiempo de ejecución = 1779 B de 2048 (86.9 %).
