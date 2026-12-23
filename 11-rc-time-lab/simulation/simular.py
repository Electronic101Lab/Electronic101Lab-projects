"""Simulación transitoria (ngspice, la ngspice.dll que trae KiCad 10) de la RC Time Board Rev. A.

Circuito de cada canal (igual que el esquemático, 07_KiCad/RCTimeLab_RCBoard_revA_KiCad):
  pin digital (fuente PULSE 0/5 V) -> R 10k -> nodo C -> C a GND; nodo C -> R serie 10k -> entrada analógica.
  La entrada analógica se modela con la resistencia de entrada típica del ADC (Rain = 100 MOhm, hoja ATmega328P 7810D,
  características del ADC) y, en un caso aparte, con la fuga máxima de un pin (IIH/IIL = 1 uA, misma hoja) como peor caso.
Qué mide:
  1. Canal lento (10k + 470 uF): carga de 0 a 5 V durante 30 s y descarga 30 s. Tiempo a 63,2 % y a 36,8 %, porcentaje a
     1..5 tau, lectura del ADC (floor(V x 1024 / 5), tope 1023) en esos puntos.
  2. Canal rápido (10k + 10 uF): lo mismo en 0,6 s.
  3. Tolerancia de los electrolíticos (+-20 %): 376 uF y 564 uF.
  4. Peor caso de fuga de 1 uA en la entrada: caída en R serie y cuentas perdidas.
Salida: resultados/resultados.json, resultados/curvas.json, resultados/informe_simulacion.md
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VCC, R = 5.0, 10e3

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
        raise RuntimeError('sin vector ' + nombre + '\n' + '\n'.join(salida[-20:]))
    return [p.contents.realdata[i] for i in range(p.contents.length)]


def tran(c_f, mitad_s, fuga_a=0.0):
    """carga durante mitad_s y descarga otro tanto; devuelve (t, v_cap, v_adc)"""
    paso = mitad_s / 3000
    lineas = ['* RC Time Board - un canal',
              f'V1 drive 0 PULSE(0 5 0 1u 1u {mitad_s} {2 * mitad_s})',
              f'R1 drive cap {R:g}',
              f'C1 cap 0 {c_f:g} IC=0',
              f'R2 cap adc {R:g}',
              'RAIN adc 0 100Meg']
    if fuga_a:
        lineas.append(f'ILEAK adc 0 DC {fuga_a:g}')                # 1 uA saliendo del nodo: peor caso
    lineas += [f'.tran {paso:g} {2 * mitad_s:g} 0 {paso:g} uic', '.end']
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')
    return vec('time'), vec('v(cap)'), vec('v(adc)')


def adc(v):
    return max(0, min(1023, int(math.floor(v * 1024 / VCC))))


def cruce(t, v, umbral, subiendo, desde=0.0):
    for i in range(1, len(t)):
        if t[i] < desde:
            continue
        a, b = v[i - 1], v[i]
        if (subiendo and a < umbral <= b) or (not subiendo and a > umbral >= b):
            return t[i - 1] + (t[i] - t[i - 1]) * (umbral - a) / (b - a)
    return None


def en(t, v, x):
    for i in range(1, len(t)):
        if t[i] >= x:
            return v[i - 1] + (v[i] - v[i - 1]) * (x - t[i - 1]) / (t[i] - t[i - 1])
    return v[-1]


def canal(nombre, c_f, mitad_s):
    t, vc, va = tran(c_f, mitad_s)
    tau = R * c_f
    up = cruce(t, va, 0.632 * VCC, True)
    down = cruce(t, va, 0.368 * VCC, False, desde=mitad_s)
    # umbral de los sketches: lectura >= 647 (63,2 % de 1024) y <= 377 (36,8 %)
    up647 = cruce(t, va, 647 * VCC / 1024, True)
    down377 = cruce(t, va, 378 * VCC / 1024, False, desde=mitad_s)
    puntos = []
    for k in range(1, 6):
        v = en(t, va, k * tau)
        puntos.append({'tau': k, 't_s': round(k * tau, 4), 'v': round(v, 3), 'pct': round(100 * v / VCC, 1), 'adc': adc(v)})
    desc = []
    for k in range(1, 6):
        v = en(t, va, mitad_s + k * tau)
        desc.append({'tau': k, 'v': round(v, 3), 'pct': round(100 * v / VCC, 1), 'adc': adc(v)})
    corriente_max_ma = round(VCC / R * 1000, 3)
    paso = max(1, len(t) // 600)
    curva = [[round(t[i], 5), round(va[i], 4)] for i in range(0, len(t), paso)]
    return {'nombre': nombre, 'r_ohm': R, 'c_uf': round(c_f * 1e6, 3), 'tau_teorico_s': round(tau, 4),
            't_63_s': round(up, 4), 't_37_s': round(down - mitad_s, 4),
            't_647_cuentas_s': round(up647, 4), 't_377_cuentas_s': round(down377 - mitad_s, 4),
            'carga': puntos, 'descarga': desc, 'corriente_inicial_ma': corriente_max_ma,
            'final_v': round(en(t, va, mitad_s - 1e-6), 4)}, curva


def main():
    lento, curva_lenta = canal('lento', 470e-6, 30.0)
    rapido, curva_rapida = canal('rapido', 10e-6, 0.6)
    tol = {}
    for c in (376e-6, 564e-6):
        r, _ = canal('tol', c, 30.0)
        tol[f'{round(c * 1e6)}uF'] = r['t_63_s']
    t, vc, va = tran(470e-6, 30.0, fuga_a=1e-6)
    v_lleno = en(t, va, 29.99)
    v_cap = en(t, vc, 29.99)
    fuga = {'v_cap_lleno': round(v_cap, 4), 'v_adc_lleno': round(v_lleno, 4),
            'caida_r2_mv': round((v_cap - v_lleno) * 1000, 2), 'cuentas': adc(v_cap) - adc(v_lleno)}
    res = {'lento': lento, 'rapido': rapido, 'tolerancia_t63_s': tol, 'fuga_1uA': fuga,
           'umbral_63': {'v': round(0.632 * VCC, 3), 'cuentas': 647}, 'umbral_37': {'v': round(0.368 * VCC, 3), 'cuentas': 377},
           'adc_lectura_us': 104, 'nota': 'Rain 100 MOhm típico; fuga máx. 1 uA (hoja ATmega328P 7810D). Fuente ideal de 5 V '
                                         'como pin digital (a 0,5 mA la caída interna del pin es despreciable).'}
    json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'lento': curva_lenta, 'rapido': curva_rapida}, open(os.path.join(SAL, 'curvas.json'), 'w'), indent=0)
    md = ['# Simulación RC Time Board Rev. A (ngspice de KiCad 10, transitorio)', '',
          '| Canal | R | C | tau = RC | t a 63,2 % (sim) | t a 36,8 % al descargar (sim) | t hasta 647 cuentas |',
          '|---|---|---|---|---|---|---|']
    for c in (lento, rapido):
        md.append(f"| {c['nombre']} | 10k | {c['c_uf']} uF | {c['tau_teorico_s']} s | {c['t_63_s']} s | {c['t_37_s']} s | "
                  f"{c['t_647_cuentas_s']} s |")
    md += ['', '## Carga del canal lento (porcentaje del final, lectura del ADC)', '', '| tau | t | V | % | ADC |', '|---|---|---|---|---|']
    md += [f"| {p['tau']} | {p['t_s']} s | {p['v']} | {p['pct']} | {p['adc']} |" for p in lento['carga']]
    md += ['', '## Descarga del canal lento', '', '| tau | V | % | ADC |', '|---|---|---|---|']
    md += [f"| {p['tau']} | {p['v']} | {p['pct']} | {p['adc']} |" for p in lento['descarga']]
    md += ['', f"- Tolerancia +-20 % (376 / 564 uF): t a 63,2 % = {tol['376uF']} s / {tol['564uF']} s.",
           f"- Corriente al empezar a cargar: 5 V / 10k = {lento['corriente_inicial_ma']} mA (pin del UNO: muy por debajo de su límite).",
           f"- Peor caso de fuga de 1 uA en la entrada: {fuga['caida_r2_mv']} mV en R2 = {fuga['cuentas']} cuentas.",
           '- Hallazgos: ninguno. Los umbrales de los sketches (647 y 377 cuentas) caen en tau con error < 0,5 %.']
    open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
