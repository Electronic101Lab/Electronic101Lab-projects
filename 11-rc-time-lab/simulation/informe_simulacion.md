# Simulación RC Time Board Rev. A (ngspice de KiCad 10, transitorio)

| Canal | R | C | tau = RC | t a 63,2 % (sim) | t a 36,8 % al descargar (sim) | t hasta 647 cuentas |
|---|---|---|---|---|---|---|
| lento | 10k | 470.0 uF | 4.7 s | 4.6996 s | 4.6891 s | 4.6975 s |
| rapido | 10k | 10.0 uF | 0.1 s | 0.1 s | 0.0997 s | 0.0999 s |

## Carga del canal lento (porcentaje del final, lectura del ADC)

| tau | t | V | % | ADC |
|---|---|---|---|---|
| 1 | 4.7 s | 3.16 | 63.2 | 647 |
| 2 | 9.4 s | 4.323 | 86.5 | 885 |
| 3 | 14.1 s | 4.75 | 95.0 | 972 |
| 4 | 18.8 s | 4.907 | 98.1 | 1005 |
| 5 | 23.5 s | 4.965 | 99.3 | 1016 |

## Descarga del canal lento

| tau | V | % | ADC |
|---|---|---|---|
| 1 | 1.836 | 36.7 | 375 |
| 2 | 0.675 | 13.5 | 138 |
| 3 | 0.248 | 5.0 | 50 |
| 4 | 0.091 | 1.8 | 18 |
| 5 | 0.034 | 0.7 | 6 |

- Tolerancia +-20 % (376 / 564 uF): t a 63,2 % = 3.7597 s / 5.6395 s.
- Corriente al empezar a cargar: 5 V / 10k = 0.5 mA (pin del UNO: muy por debajo de su límite).
- Peor caso de fuga de 1 uA en la entrada: 10.5 mV en R2 = 3 cuentas.
- Hallazgos: ninguno. Los umbrales de los sketches (647 y 377 cuentas) caen en tau con error < 0,5 %.
