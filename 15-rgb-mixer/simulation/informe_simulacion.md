# Simulación RGB Mixer Board (ngspice)

Modelo de diodo ajustado a las curvas de la hoja Kingbright WP154A4SUREQBFZGC Rev V.11A; pin del UNO = 5 V ideal.

- rojo: IS=5.810e-28 N=1.2 RS=3.8 | chequeo: 1.8 V hoja 5.0 mA / modelo 4.9 mA, 1.9 V hoja 20.0 mA / modelo 19.8 mA, 1.95 V hoja 30.0 mA / modelo 29.66 mA
- verde: IS=2.301e-11 N=5.3 RS=24.0 | chequeo: 2.75 V hoja 5.0 mA / modelo 4.97 mA, 3.3 V hoja 20.0 mA / modelo 19.95 mA, 3.45 V hoja 25.0 mA / modelo 24.92 mA
- azul: IS=1.072e-07 N=9.9 RS=9.7 | chequeo: 2.8 V hoja 5.0 mA / modelo 4.98 mA, 3.3 V hoja 20.0 mA / modelo 19.92 mA, 3.5 V hoja 30.0 mA / modelo 29.86 mA

## propio

| chip | mA | VF | mcd est. | <= máx |
|---|---|---|---|---|
| rojo | 9.58 | 1.839 | 623 | True |
| verde | 12.87 | 3.07 | 2316 | True |
| azul | 12.59 | 3.111 | 567 | True |

## igual150

| chip | mA | VF | mcd est. | <= máx |
|---|---|---|---|---|
| rojo | 20.64 | 1.904 | 1341 | True |
| verde | 12.87 | 3.07 | 2316 | True |
| azul | 12.59 | 3.111 | 567 | True |

## compartida

| chip | mA | VF | mcd est. | <= máx |
|---|---|---|---|---|
| rojo | 20.44 | 1.903 | 1329 | True |
| verde | 0.02 | 1.903 | 4 | True |
| azul | 0.18 | 1.903 | 8 | True |

## PWM rojo analogWrite(64)

{"valor": 64, "frecuencia_hz": 490, "periodo_ms": 2.041, "alto_ms": 0.512, "ciclo": 0.251, "pico_mA": 9.58, "promedio_mA": 2.41}
