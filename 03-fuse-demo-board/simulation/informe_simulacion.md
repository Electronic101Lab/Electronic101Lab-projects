# Simulación de la protección (ngspice)

## Polaridad (carga 20 ohm)

| caso | al derecho: V carga / caída / pérdida | al revés: V carga |
|---|---|---|
| sin | 12.0 V / 0.0 V / 0.0 W | -12.0 V |
| serie_1n5819 | 11.506 V / 0.494 V / 0.284 W | -0.0 V |
| puente_abs2 | 10.018 V / 1.982 V / 0.993 W | 10.018 V |

## PTC RF1 (modelo calibrado)

Cth = 0.0783 J/K, Rth = 111 K/W

Chequeo: {"0.5": {"t_disparo": null, "i_final": 0.4992}, "0.92": {"t_disparo": 77.21, "i_final": 0.0382}, "2.5": {"t_disparo": 2.0, "i_final": 0.0372}}

Corto en J2: {"t_corto": 2.0, "t_quita": 22.0, "i_normal": 0.265, "i_pico": 1.94, "t_disparo": 3.8, "i_disparado": 0.1046, "temp_max": 139.0, "t_recupera": 2.7, "i_final": 0.265, "r_adaptador_supuesto": 4.0}

Cálculos: {"l7805_120mA": {"vin": 10.1, "p_w": 0.61, "dT_ja": 31.0, "nota": "Rth j-a 50 °C/W (ST L78 DS0422 tabla 2), VF ABS2 máx 0,95 V a 0,4 A"}, "q1_0p5A": {"rds_on": 0.025, "p_w": 0.0063, "nota": "IRLZ44N RDS(on) máx 25 mohm a VGS 5 V"}, "f1_caida_1A": 0.061}