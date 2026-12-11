# Simulación: Transistor Switch Board Rev. A (ngspice de KiCad 10)

Modelo, fuentes y supuestos: ver la cabecera de `simular.py`. APROXIMACION: inductancias (bobina 100 mH, motor
1 mH), motor como 12 ohm bloqueado, 50 pF parásitos, pin del UNO ideal y modelos genéricos PN2222A/1N4007.

| Medida | Relé (R2 470) | Motor (R1 330, arranque bloqueado) |
|---|---|---|
| Corriente de base | 8.71 mA | 12.19 mA |
| Corriente de la carga (encendido) | 77.6 mA | 378.5 mA |
| VCE encendido | 0.11 V | 0.458 V |
| Pico del colector al apagar, CON diodo | 5.52 V | 5.58 V |
| Pico del colector al apagar, SIN diodo | 3451.2 V | 1280.92 V |

Con D2, la corriente de la bobina tarda 2.72 ms en bajar de 7,9 mA (0,5 V de
soltar / 63 ohm): el diodo retrasa un poco la liberación del relé (aceptado: no importa en esta placa).

## Lectura

- Con el diodo, el colector nunca pasa de +5VP + la caída del diodo: el transistor (VCEO 40 V) queda a salvo.
- Sin el diodo, la bobina empuja el colector a cientos de voltios en la simulación (el modelo no rompe): en una
  placa real, la unión del transistor entraría en ruptura en cada apagado hasta dañarse.
- La corriente de base de cada canal queda bajo los 20 mA de la condición de prueba del ATmega328P.
- Hallazgo aceptado para el video: inductancias y motor son supuestos; la placa no está fabricada ni medida.
