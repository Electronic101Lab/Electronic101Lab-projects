# Simulación H-Bridge Motor Board (ngspice)

Interruptores con la RDS(on) de la hoja del DRV8833 (Rev. E, VM 5 V, 500 mA, 25 °C); motor Adafruit 711 con R y k de su página; L = 1 mH y J = 1e-7 kg·m² son SUPUESTOS. VM = 5 V ideal.

```
{
 "parametros": {
  "VM": 5.0,
  "R_HS": 0.2,
  "R_LS": 0.16,
  "RM": 12.0,
  "LM": 0.001,
  "k": 0.005415,
  "friccion_Nm": 0.000379,
  "J": 1e-07,
  "w_sin_carga_6V_rpm": 9100
 },
 "arranque": {
  "pico_mA": 401.0,
  "final_mA": 70.0,
  "final_rpm": 7291,
  "tau_ms": 42.1
 },
 "coast": {
  "t_10pc_ms": 181.3,
  "t_1pc_ms": 199.5,
  "corriente_min_mA": -0.0,
  "rpm_inicio": 7291
 },
 "brake": {
  "t_10pc_ms": 57.3,
  "t_1pc_ms": 71.8,
  "corriente_min_mA": -331.5,
  "rpm_inicio": 7291
 },
 "proporcion_coast_brake_10pc": 3.2,
 "inversion_golpe": {
  "pico_mA": -730.9,
  "rpm_final": -7291
 },
 "inversion_segura": {
  "freno_ms": 150,
  "rpm_al_invertir": 0,
  "pico_mA": -401.0
 },
 "corto": {
  "A": 13.89,
  "formula": "5.0 V / (0.2 + 0.16) ohm",
  "iocp_hoja_A": [
   2.0,
   3.3
  ],
  "tdeg_us": 4,
  "tdead_ns": 450
 },
 "pwm50_lento": {
  "rpm_prom": 2897,
  "mA_prom_motor": 70.0,
  "mA_min": -133.4,
  "mA_max": 271.8,
  "mA_prom_fuente": 120.6
 },
 "pwm50_rapido": {
  "rpm_prom": 5536,
  "mA_prom_motor": 70.2,
  "mA_min": -2.5,
  "mA_max": 150.6,
  "mA_prom_fuente": 69.2
 }
}
```
