r"""Simulación DC (ngspice, la ngspice.dll que trae KiCad 10) del divisor del termistor de la Thermo OLED Board Rev. A.

Circuito: +5V -> TH1 (NTC 10k, Vishay NTCLE100E3103JB0) -> A0 -> R1 10k -> GND.
NTC: R(T) = R25 x exp(B x (1/T - 1/T25)), R25 = 10 k, B25/85 = 3977 K (hoja Vishay 29049, rev. 07-may-2025).
Qué simula (cada punto es un .op de ngspice):
  1. T = -10..60 C: V(A0) y el número de analogRead() (ADC = floor(V x 1024 / 5), hoja ATmega328P), y la temperatura
     que calcula el firmware con ese número (la misma ecuación Beta de 01/02/03): error de cuantización.
  2. Sensibilidad cerca de 25 C (cuentas por grado) y autocalentamiento: potencia en el NTC / 7 mW/K (factor de
     disipación de la hoja, "for information only").
  3. Fallas: NTC abierto (A0 solo con R1 a GND) y NTC en corto (A0 = 5 V): lo que imprimiría 01_ThermistorRaw.
  4. Filtro: tau = (R_NTC || R1) x C1 100 nF.
  5. El dedo (solo curva de referencia, sin ngspice): primer orden con la constante térmica de 15 s de la hoja, de 22 C
     hacia 32 C (piel ~32 C, valor aproximado; el video dice que es una simulación).
Salida: resultados/resultados.json, resultados/curvas.json, resultados/informe_simulacion.md
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VCC, R1, R25, BETA, T25 = 5.0, 10e3, 10e3, 3977.0, 298.15
DELTA_MW_K, TAU_S, C1 = 7.0, 15.0, 100e-9

salida = []
SALIDA_CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)(
    lambda s, i, u: salida.append(s.decode(errors='replace')) or 0)
NADA = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)(lambda *a: 0)
STAT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)(lambda *a: 0)
ng = ctypes.CDLL(DLL)
ng.ngSpice_Init(SALIDA_CB, STAT, NADA, None, None, None, None)


class VecInfo(ctypes.Structure):
    _fields_ = [('name', ctypes.c_char_p), ('type', ctypes.c_int), ('flags', ctypes.c_short),
                ('realdata', ctypes.POINTER(ctypes.c_double)), ('compdata', ctypes.c_void_p), ('length', ctypes.c_int)]


ng.ngGet_Vec_Info.restype = ctypes.POINTER(VecInfo)


def vec(nombre):
    p = ng.ngGet_Vec_Info(nombre.encode())
    if not p or not p.contents.realdata:
        return None
    return p.contents.realdata[0]


def op(lineas, vectores):
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    lineas = lineas + ['.op', '.end']
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')
    return {v: vec(v) for v in vectores}


def r_ntc(tc):
    return R25 * math.exp(BETA * (1.0 / (tc + 273.15) - 1.0 / T25))


def adc(v):
    return max(0, min(1023, int(math.floor(v * 1024 / VCC))))


def firmware_c(counts):
    """la misma cuenta que 01/02/03 (float del AVR ~ doble aquí)"""
    if counts == 0:
        return -273.15                     # 1024/0 = inf -> log(inf) = inf -> 1/inf = 0 K
    ohms = R1 * (1024.0 / counts - 1.0)
    return 1.0 / (1.0 / T25 + math.log(ohms / R25) / BETA) - 273.15


def divisor(rt):
    r = op(['* divisor NTC', f'V1 vcc 0 DC {VCC}', f'Rntc vcc a0 {rt}', f'R1 a0 0 {R1}'], ['v(a0)', 'v1#branch'])
    return r['v(a0)'], -r['v1#branch']


def main():
    filas = []
    for tc in range(-10, 61):
        rt = r_ntc(tc)
        v, i = divisor(rt)
        n = adc(v)
        back = firmware_c(n)
        filas.append({'c': tc, 'r_ntc': round(rt, 1), 'v_a0': round(v, 4), 'counts': n,
                      'firmware_c': round(back, 2), 'error_c': round(back - tc, 2), 'i_ma': round(i * 1e3, 4)})
    f = {x['c']: x for x in filas}
    sens = (f[26]['v_a0'] - f[24]['v_a0']) / 2 * 1024 / VCC          # cuentas por grado a 25 C
    v25, i25 = divisor(R25)
    p25 = (VCC - v25) * i25                                          # potencia en el NTC
    # máxima potencia posible en el NTC con este divisor: cuando R_NTC = R1 (25 C) -> Vcc^2 / (4 R1)
    abierto_v, _ = divisor(1e12)
    corto_v, _ = divisor(1e-3)
    tau_rc = (r_ntc(25) * R1 / (r_ntc(25) + R1)) * C1
    # tolerancia: un NTC real 5 % más alto que R25 a 25 C (NTCLE100E3103JB0 = ±5 %), el firmware usa 10 k nominal
    v_tol, _ = divisor(R25 * 1.05)
    tol_c = round(firmware_c(adc(v_tol)) - 25.0, 2)
    dedo = [{'t': t / 2, 'c': round(22 + (32 - 22) * (1 - math.exp(-(t / 2) / TAU_S)), 2)} for t in range(0, 121)]
    res = {
        'fuente': 'ngspice (KiCad 10 ngspice.dll), .op por punto; NTC Beta R25 10k B25/85 3977 K',
        't25': f[25], 't20': f[20], 't30': f[30], 't0': f[0], 't50': f[50],
        'cuentas_por_grado_25c': round(sens, 2), 'grados_por_cuenta_25c': round(1 / sens, 3),
        'error_max_abs_0_50c': round(max(abs(x['error_c']) for x in filas if 0 <= x['c'] <= 50), 2),
        'i_divisor_25c_ma': round(i25 * 1e3, 4), 'p_ntc_25c_mw': round(p25 * 1e3, 4),
        'autocalentamiento_25c_c': round(p25 * 1e3 / DELTA_MW_K, 3),
        'abierto': {'v_a0': round(abierto_v, 4), 'counts': adc(abierto_v), 'sketch01_c': round(firmware_c(adc(abierto_v)), 2)},
        'corto': {'v_a0': round(corto_v, 4), 'counts': adc(corto_v), 'sketch01_c': round(firmware_c(adc(corto_v)), 1)},
        'tau_filtro_ms': round(tau_rc * 1e3, 3),
        'ntc_mas_5pc_a_25c_lee_error_c': tol_c,
        'dedo_5s_c': dedo[10]['c'], 'dedo_15s_c': dedo[30]['c'], 'dedo_30s_c': dedo[60]['c'],
        'ram_03_runtime': {'globales': 755, 'buffer_ssd1306': 128 * 64 // 8, 'total': 755 + 1024, 'de': 2048,
                           'porcentaje': round((755 + 1024) / 2048 * 100, 1)},
    }
    json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'tabla': filas, 'dedo': dedo}, open(os.path.join(SAL, 'curvas.json'), 'w', encoding='utf-8'), indent=1)
    inf = ['# Simulación del divisor del termistor (ngspice)', '',
           '+5V -> TH1 NTC 10k (B25/85 = 3977 K) -> A0 -> R1 10k -> GND. ADC = floor(V x 1024 / 5).', '',
           '| °C | R NTC (Ω) | V(A0) | analogRead | el firmware calcula | error |', '|---|---|---|---|---|---|']
    for x in filas:
        if x['c'] % 5 == 0:
            inf.append(f"| {x['c']} | {x['r_ntc']:.0f} | {x['v_a0']:.3f} | {x['counts']} | {x['firmware_c']:.2f} | {x['error_c']:+.2f} |")
    inf += ['', f"- Sensibilidad a 25 °C: {res['cuentas_por_grado_25c']} cuentas/°C = {res['grados_por_cuenta_25c']} °C por cuenta.",
            f"- Error de cuantización máximo 0-50 °C: {res['error_max_abs_0_50c']} °C (solo el ADC; sin contar la tolerancia de ±5 % de R25 y R1).",
            f"- Corriente del divisor a 25 °C: {res['i_divisor_25c_ma']} mA; potencia en el NTC {res['p_ntc_25c_mw']} mW; "
            f"autocalentamiento ≈ {res['autocalentamiento_25c_c']} °C con δ = 7 mW/K.",
            f"- NTC abierto: V(A0) = {res['abierto']['v_a0']} V, analogRead {res['abierto']['counts']}, 01 imprime {res['abierto']['sketch01_c']} °C.",
            f"- NTC en corto: V(A0) = {res['corto']['v_a0']} V, analogRead {res['corto']['counts']}, 01 imprime {res['corto']['sketch01_c']} °C.",
            f"- Filtro en A0: tau = {res['tau_filtro_ms']} ms.",
            f"- Tolerancia: un NTC 5 % más alto que 10 k a 25 °C se lee {res['ntc_mas_5pc_a_25c_lee_error_c']:+.2f} °C (por eso conviene calibrar).",
            f"- Dedo (primer orden, tau 15 s, 22 -> 32 °C, referencia): 5 s {res['dedo_5s_c']} °C, 15 s {res['dedo_15s_c']} °C, 30 s {res['dedo_30s_c']} °C.",
            f"- RAM de 03_ThermoOLED: 755 B globales (compilador) + 1024 B del buffer del SSD1306 en tiempo de ejecución = "
            f"{res['ram_03_runtime']['total']} B de 2048 ({res['ram_03_runtime']['porcentaje']} %)."]
    open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(inf) + '\n')
    print('\n'.join(inf))


if __name__ == '__main__':
    main()
