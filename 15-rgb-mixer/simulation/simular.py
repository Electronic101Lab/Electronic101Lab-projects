"""Simulación de la RGB Mixer Board Rev. A (ngspice, la ngspice.dll de KiCad 10).

Modelos de los tres chips del LED Kingbright WP154A4SUREQBFZGC (hoja Rev V.11A, 25-mar-2025): diodo SPICE (IS, N, RS)
AJUSTADO a tres puntos leídos de las curvas "Forward Current vs. Forward Voltage" de la hoja (página 3) más el VF típico
de la tabla (20 mA: rojo 1,9 V, azul 3,3 V, verde 3,3 V). Es un MODELO: la placa no está fabricada.
El pin del UNO se modela como una fuente ideal de 5 V (la hoja del ATmega328P garantiza VOH >= 4,2 V a 20 mA: en la
realidad la corriente puede ser algo menor).
Casos:
  propio    una resistencia por color (R1 330 rojo, R2 150 verde, R3 150 azul) - la placa
  igual150  la misma 150 ohm en los tres (el rojo se lleva casi el doble)
  compartida  UNA sola resistencia de 150 ohm para los tres ánodos unidos (sale casi todo por el rojo)
  pwm       rojo con analogWrite(64) a 490 Hz (25 %): corriente instantánea y promedio
Brillo estimado: Iv típ. a 20 mA de la hoja (rojo 1300, azul 900, verde 3600 mcd) x I / 20 mA (la curva "Luminous
intensity vs forward current" de la hoja es una recta por el origen).
Salida: resultados/resultados.json, resultados/curvas.json, resultados/informe_simulacion.md
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VT = 0.02585
# puntos (V, mA) leídos de las curvas de la hoja (página 3) + VF típico de la tabla a 20 mA
PUNTOS = {
    'rojo': [(1.80, 5.0), (1.90, 20.0), (1.95, 30.0)],
    'verde': [(2.75, 5.0), (3.30, 20.0), (3.45, 25.0)],
    'azul': [(2.80, 5.0), (3.30, 20.0), (3.50, 30.0)],
}
IV_TIP = {'rojo': 1300, 'verde': 3600, 'azul': 900}   # mcd a 20 mA (hoja, Selection Guide)
IMAX = {'rojo': 30, 'verde': 25, 'azul': 30}            # mA DC máx. (hoja, Absolute Maximum Ratings)


def ajustar(pts):
    """IS, N, RS que pasan por el punto del medio y minimizan el error relativo en los otros dos"""
    vm, im = pts[1][0], pts[1][1] / 1000
    mejor = None
    for n10 in range(10, 121):
        n = n10 / 10
        for rs10 in range(0, 301):
            rs = rs10 / 10
            vd = vm - im * rs
            if vd <= 0:
                continue
            is_ = im / (math.exp(vd / (n * VT)) - 1)
            err = 0.0
            for v, i_ma in (pts[0], pts[2]):
                # I en V dado: resolver I = IS(exp((V - I RS)/(N VT)) - 1) por bisección
                a, b = 0.0, 0.2
                for _ in range(60):
                    c = (a + b) / 2
                    f = is_ * (math.exp(min(80, (v - c * rs) / (n * VT))) - 1) - c
                    a, b = (c, b) if f > 0 else (a, c)
                err += (math.log(max(a, 1e-9) * 1000 / i_ma)) ** 2
            if mejor is None or err < mejor[0]:
                mejor = (err, is_, n, rs)
    return {'IS': mejor[1], 'N': mejor[2], 'RS': mejor[3], 'error': mejor[0]}


MOD = {c: ajustar(p) for c, p in PUNTOS.items()}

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


def modelos():
    return [f'.model D{c.upper()} D(IS={m["IS"]:.4e} N={m["N"]:.2f} RS={m["RS"]:.2f})' for c, m in MOD.items()]


def correr(lineas, analisis):
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    todo = ['* RGB Mixer Board'] + modelos() + lineas + [analisis, '.end']
    arr = (ctypes.c_char_p * (len(todo) + 1))(*[x.encode() for x in todo], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')


def caso_op(lineas):
    """corriente por chip (mA) y tensión de cada ánodo (V); las fuentes VMx miden la corriente de cada chip"""
    correr(lineas + ['VMR ar ark 0', 'VMG ag agk 0', 'VMB ab abk 0',
                     'DR ark 0 DROJO', 'DG agk 0 DVERDE', 'DB abk 0 DAZUL'], '.op')
    r = {}
    for c, k in (('rojo', 'vmr'), ('verde', 'vmg'), ('azul', 'vmb')):
        i = vec(f'{k}#branch')[0] * 1000
        v = vec({'rojo': 'v(ar)', 'verde': 'v(ag)', 'azul': 'v(ab)'}[c])[0]
        r[c] = {'mA': round(i, 2), 'VF': round(v, 3), 'mcd': round(IV_TIP[c] * i / 20),
                'dentro_max': i <= IMAX[c]}
    return r


CASOS = {
    'propio': ['VR pr 0 5', 'VG pg 0 5', 'VB pb 0 5', 'R1 pr ar 330', 'R2 pg ag 150', 'R3 pb ab 150'],
    'igual150': ['VR pr 0 5', 'VG pg 0 5', 'VB pb 0 5', 'R1 pr ar 150', 'R2 pg ag 150', 'R3 pb ab 150'],
    'compartida': ['VR p 0 5', 'R1 p n 150', 'RJR n ar 1m', 'RJG n ag 1m', 'RJB n ab 1m'],
}
res = {'modelos': MOD, 'puntos_hoja': PUNTOS, 'iv_tip_mcd_20mA': IV_TIP, 'imax_mA': IMAX}
for nombre, lin in CASOS.items():
    res[nombre] = caso_op(lin)

# verificación del ajuste: corriente del modelo a cada tensión leída
chequeo = {}
for c, pts in PUNTOS.items():
    fila = []
    for v, ima in pts:
        correr([f'VX x 0 {v}', 'VMX x xk 0', f'DX xk 0 D{c.upper()}'], '.op')
        fila.append({'V': v, 'hoja_mA': ima, 'modelo_mA': round(vec('vmx#branch')[0] * 1000, 2)})
    chequeo[c] = fila
res['chequeo_ajuste'] = chequeo

# PWM: rojo con analogWrite(64): 490 Hz (periodo 2,04 ms), 64/255 del tiempo en alto
T = 1 / 490.0
ton = T * 64 / 255
correr([f'VR pr 0 PULSE(0 5 0 1u 1u {ton:.7e} {T:.7e})', 'R1 pr ar 330', 'VMR ar ark 0', 'DR ark 0 DROJO'],
       f'.tran 2u {3 * T:.6f}')
t, i = vec('time'), [x * 1000 for x in vec('vmr#branch')]
prom = sum((t[k + 1] - t[k]) * (i[k] + i[k + 1]) / 2 for k in range(len(t) - 1)) / t[-1]
res['pwm'] = {'valor': 64, 'frecuencia_hz': 490, 'periodo_ms': round(T * 1000, 3), 'alto_ms': round(ton * 1000, 3),
              'ciclo': round(64 / 255, 4), 'pico_mA': round(max(i), 2), 'promedio_mA': round(prom, 2)}
curvas = {'pwm_t_ms': [round(x * 1000, 4) for x in t[::2]], 'pwm_i_mA': [round(x, 3) for x in i[::2]]}
# curvas I-V de los tres modelos (para el gráfico)
for c in PUNTOS:
    vs = [1.5 + 0.02 * k for k in range(126)]
    ii = []
    for v in vs:
        correr([f'VX x 0 {v:.3f}', 'VMX x xk 0', f'DX xk 0 D{c.upper()}'], '.op')
        ii.append(round(vec('vmx#branch')[0] * 1000, 3))
    curvas['iv_' + c] = [[round(v, 3), x] for v, x in zip(vs, ii)]
json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump(curvas, open(os.path.join(SAL, 'curvas.json'), 'w', encoding='utf-8'))
md = ['# Simulación RGB Mixer Board (ngspice)', '',
      'Modelo de diodo ajustado a las curvas de la hoja Kingbright WP154A4SUREQBFZGC Rev V.11A; pin del UNO = 5 V ideal.', '']
for c, m in MOD.items():
    md.append(f'- {c}: IS={m["IS"]:.3e} N={m["N"]} RS={m["RS"]} | chequeo: '
              + ', '.join(f'{x["V"]} V hoja {x["hoja_mA"]} mA / modelo {x["modelo_mA"]} mA' for x in chequeo[c]))
for nombre in CASOS:
    md += ['', f'## {nombre}', '', '| chip | mA | VF | mcd est. | <= máx |', '|---|---|---|---|---|']
    md += [f'| {c} | {v["mA"]} | {v["VF"]} | {v["mcd"]} | {v["dentro_max"]} |' for c, v in res[nombre].items()]
md += ['', '## PWM rojo analogWrite(64)', '', json.dumps(res['pwm'], ensure_ascii=False)]
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
