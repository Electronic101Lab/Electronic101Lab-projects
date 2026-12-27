# SimulaciÃ³n Debounce Counter Board Rev. A (ngspice + lÃ³gica de los sketches)

Rebote MODELADO dentro de los 5 ms mÃ¡ximos de la hoja Omron B3F (no medido: la placa no estÃ¡ fabricada).

| Toque | RAW cuentas | micros() relativos | total RAW | RC cuentas | RC LOW tras (ms) | RC HIGH tras soltar (ms) |
|---|---|---|---|---|---|---|
| 1 | 4 | 0 212 588 150300 | 4 | 1 | 12.32 | 100.9 |
| 2 | 3 | 0 180 716 | 7 | 1 | 11.41 | 100.8 |
| 3 | 4 | 0 148 452 1104 | 11 | 1 | 11.66 | 100.8 |

03_SoftwareDebounce (20 ms): 3 cuentas; flancos crudos vistos 12.
TeÃ³rico RC: LOW tras 12.04 ms, HIGH tras 100.8 ms.
