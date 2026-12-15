# Simulación: 555 Blinker Board Rev. A (ngspice de KiCad 10)

Modelo y supuestos: ver la cabecera de `simular.py` (NE555 como su diagrama de bloques: comparadores 1/3-2/3 VCC,
biestable, descarga de 19 ohm y salida de 3,3 V / 0,1 V con 10 ohm; LED con modelos genéricos).

| Medida | Fórmula (TI SLFS022K, ec. 1-4) | Simulación |
|---|---|---|
| Tiempo en ALTO tH | 0.4782 s | 0.478 s |
| Tiempo en BAJO tL | 0.4712 s | 0.491 s |
| Periodo | 0.9494 s | 0.969 s |
| Frecuencia | 1.0511 Hz | 1.032 Hz (-1.82 %) |
| Ciclo de trabajo (ALTO) | 50.4 % | 49.3 % |
| Primer ALTO (C1 empieza en 0 V) | 0.758 s (1,1 (RA+RB) C) | 0.759 s |

THRES/TRIG oscila entre 1.668 V y 3.332 V (1/3 y 2/3 de 5 V).
Corriente de LED (aprox.): D1 rojo 3.84 mA en ALTO, D2 verde 8.53 mA en BAJO.

## Tolerancias

- Fórmula con C1 +-20 % y R +-5 %: de 0.8342 Hz a 1.383 Hz.
- Simulación con C1 +20 %: 0.859 Hz; con C1 -20 %: 1.289 Hz.
- Con VCC = 9 V: 1.032 Hz (la frecuencia no depende de VCC).

Hallazgo aceptado: modelo de bloques, no de transistores; la placa no está fabricada ni medida.
