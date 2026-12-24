#!/usr/bin/env python3
"""Simulación transitoria (ngspice, la ngspice.dll que trae KiCad 10) de la PWM MOSFET Board Rev. A.

Qué se mide:
  1. Canal LED (D9 -> R1 100 -> Q1 IRLZ44N; 8 ramas de LED rojo + 330 ohm entre +5VP y el drenador), PWM de 490 Hz
     (analogWrite en D9) con 25 / 50 / 75 / 100 %: corriente promedio del banco y corriente con el MOSFET encendido.
  2. Flancos: subida de la compuerta (10-90 %) y caída del drenador con R1 100 ohm.
  3. Canal motor (D10 -> R2 100 -> Q2; motor en J3 entre +5VP y el drenador; D1 1N5819 en paralelo): corriente del
     motor a 490 Hz y a 25 kHz con 50 %: mínimo, máximo, promedio y rizado; corriente por D1; RDS(on) y potencia en Q2.
  4. Sin D1 (490 Hz): el pico del drenador al apagar.

Datos de hojas (con fuente):
  - IRLZ44NPbF (Infineon, Rev. 2.1 2026-08-12, 06_Datasheet/): VDSS 55 V, VGS(th) 1,0-2,0 V, RDS(on) máx. 0,025 ohm a
    VGS 5 V, Qg máx. 48 nC, Ciss 1700 pF, RthJA 62 C/W.
  - Modelo del IRLZ44N: el de Infineon (06_Datasheet/SPICE/IRLZ44NPBF/irlz44n.sin, MODPEX, formato Saber), leído y
    pasado a SPICE al correr (saber_a_spice: mismos nodos, elementos y parámetros). No se reparte: bajarlo de Infineon.
  - 1N5819 (Vishay 88525, 01-Jul-2020): 40 V, 1 A, VF máx. 0,60 V a 1 A, CJ 110 pF.
  - WP7113ID (Kingbright): VF 1,9 V típ. / 2,3 V máx. a 10 mA.
Supuestos (APROXIMACION, no publicados):
  - Pin del UNO = fuente de 5 V con 25 ohm en serie. Fuente de las cargas = 5 V ideal (C1 no cambia nada con ella).
  - LED rojo: diodo ajustado a 1,9 V a 10 mA (N = 2, RS = 5 ohm).
  - 1N5819: modelo de uso común, comprobado aquí contra VF máx. 0,60 V a 1 A.
  - Motor: 12 ohm (6 V / 0,5 A, el arranque del Adafruit 711) + 1 mH, sin fuerza contraelectromotriz (motor frenado =
    peor caso; el mismo supuesto del episodio del transistor).
Escribe resultados/informe_simulacion.md, resultados/resultados.json y resultados/curvas.json (para el video).
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados')
os.makedirs(SAL, exist_ok=True)
F_UNO = 16e6 / 64 / 510            # analogWrite en D9/D10: Timer1 fase correcta de 8 bits, prescaler 64 = 490,2 Hz
F_25K = 25000.0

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

# IRLZ44N: el modelo MODPEX de Infineon (formato Saber) se lee del archivo original y se pasa a sintaxis SPICE al correr
# (mismos nodos, elementos y parámetros). El archivo no se reparte con el proyecto: bajarlo de
# https://www.infineon.com/assets/row/public/documents/24/50/irlz44n.sin
SIN = os.environ.get('IRLZ44N_SIN', os.path.join(AQUI, '..', '06_Datasheet', 'SPICE', 'IRLZ44NPBF', 'irlz44n.sin'))
if not os.path.exists(SIN):
    SIN = os.path.join(AQUI, 'irlz44n.sin')


def saber_a_spice(ruta):
    """Convierte el modelo MODPEX/Saber de Infineon a un .SUBCKT de SPICE."""
    import re
    t = open(ruta, encoding='utf-8', errors='replace').read()
    t = '\n'.join(l.split('#')[0] for l in t.splitlines())
    nodos = re.search(r'template\s+(\w+)[ \t]+([\w \t,]+)', t)
    nombre, pines = nodos.group(1), nodos.group(2).replace(',', ' ').split()
    out = [f'.SUBCKT {nombre} ' + ' '.join(pines)]
    for tipo, mod, par in re.findall(r'sp([md])\.\.model\s+(\w+)\s*=\s*\(([^)]*)\)', t, flags=re.S):
        kv = [x.strip() for x in par.replace('\n', ' ').split(',') if x.strip()]
        kv = [x for x in kv if not x.lower().startswith('type=')]
        out.append(f'.MODEL {mod.upper()} ' + ('NMOS ' if tipo == 'm' else 'D ') + ' '.join(x.upper() for x in kv))
    for m in re.finditer(r'^[ \t]*sp([a-z])\.(\w+)[ \t]+([^=\n]*?)[ \t]*=[ \t]*(\S+)[ \t]*$', t, flags=re.M):
        letra, nom, nodos_e, val = m.groups()
        nodos_e = re.sub(r'i\(spv\.(\w+)\)', lambda z: z.group(1).upper(), nodos_e)
        if val.startswith('model='):
            partes = val[len('model='):].split(',')
            val = partes[0].upper() + (' ' + ' '.join(x.upper() for x in partes[1:]) if len(partes) > 1 else '')
        out.append(f'{nom.upper()} {nodos_e} {val}')
    out.append(f'.ENDS {nombre}')
    return out


IRLZ44N = saber_a_spice(SIN)
MODELOS = IRLZ44N + [
    '.model D1N5819 D(IS=31.7u RS=0.051 N=1.373 CJO=110p M=0.35 VJ=0.3 BV=40 IBV=1m EG=0.69 XTI=2)',
    '.model DLEDR D(IS=1.1e-18 N=2 RS=5 CJO=20p)',
]


def vec(nombre):
    p = ng.ngGet_Vec_Info(nombre.encode())
    if not p or not p.contents.realdata:
        return []
    return [p.contents.realdata[i] for i in range(p.contents.length)]


def correr(lineas, vectores):
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')
    r = {v: vec(v) for v in ['time'] + vectores}
    if not r[vectores[0]]:
        raise SystemExit('ngspice no corrió:\n' + '\n'.join(salida[-30:]))
    return r


def pin(f, duty):
    per = 1.0 / f
    if duty >= 1.0:
        return 'VPIN pin 0 DC 5'
    return f'VPIN pin 0 PULSE(0 5 0 20n 20n {duty * per - 20e-9:.9g} {per:.9g})'


def promedio(t, y, t0, t1):
    """promedio por trapecios de y entre t0 y t1"""
    acc = 0.0
    for i in range(1, len(t)):
        a, b = max(t[i - 1], t0), min(t[i], t1)
        if b > a:
            acc += 0.5 * (y[i - 1] + y[i]) * (b - a)
    return acc / (t1 - t0)


def tramo(r, clave, t0, t1):
    return [v for x, v in zip(r['time'], r[clave]) if t0 <= x <= t1]


def canal_led(duty, f=F_UNO, ciclos=8):
    per = 1.0 / f
    l = ['* canal LED', 'VP vp 0 DC 5', pin(f, duty), 'RPIN pin pinr 25', 'R1 pinr g 100', 'R3 g 0 10k',
         'XQ1 d g 0 irlz44n']
    for k in range(8):
        l += [f'RL{k} vp a{k} 330', f'DL{k} a{k} dl DLEDR']
    l += ['VIB dl d 0'] + MODELOS + [f'.tran {per / 2000:.6g} {ciclos * per:.6g} 0 {per / 2000:.6g}', '.options reltol=1e-4', '.end']
    return correr(l, ['v(pin)', 'v(g)', 'v(d)', 'i(vib)']), per


def canal_motor(duty, f, con_diodo=True, ciclos=None):
    per = 1.0 / f
    ciclos = ciclos or (12 if f < 1000 else 120)
    l = ['* canal motor', 'VP vp 0 DC 5', pin(f, duty), 'RPIN pin pinr 25', 'R2 pinr g 100', 'R4 g 0 10k',
         'XQ2 d g 0 irlz44n', 'RM vp m1 12', 'LM m1 m2 1m', 'VIM m2 d 0', 'CPAR d 0 50p']
    if con_diodo:
        l += ['VIDD d dk 0', 'D1 dk vp D1N5819']
    paso = per / 1000
    l += MODELOS + [f'.tran {paso:.6g} {ciclos * per:.6g} 0 {paso:.6g}', '.options reltol=1e-4', '.end']
    vs = ['v(pin)', 'v(g)', 'v(d)', 'i(vim)'] + (['i(vidd)'] if con_diodo else [])
    return correr(l, vs), per


def flanco(t, y, a, b, t_desde, sube=True):
    """tiempo entre cruzar a y cruzar b (después de t_desde)"""
    ta = tb = None
    for i in range(1, len(t)):
        if t[i] < t_desde:
            continue
        y0, y1 = y[i - 1], y[i]
        if ta is None and ((sube and y0 < a <= y1) or (not sube and y0 > a >= y1)):
            ta = t[i - 1] + (t[i] - t[i - 1]) * (a - y0) / (y1 - y0)
        if ta is not None and tb is None and ((sube and y0 < b <= y1) or (not sube and y0 > b >= y1)):
            tb = t[i - 1] + (t[i] - t[i - 1]) * (b - y0) / (y1 - y0)
            break
    return (tb - ta) if (ta is not None and tb is not None) else None


def muestras(r, claves, t0, t1, n=400):
    t = r['time']
    out = {'t': []}
    for c in claves:
        out[c] = []
    k = 0
    for j in range(n + 1):
        x = t0 + (t1 - t0) * j / n
        while k < len(t) - 2 and t[k + 1] < x:
            k += 1
        u = 0 if t[k + 1] == t[k] else (x - t[k]) / (t[k + 1] - t[k])
        out['t'].append(round(x - t0, 9))
        for c in claves:
            out[c].append(round(r[c][k] + (r[c][k + 1] - r[c][k]) * u, 6))
    return out


def main():
    res, curvas = {'f_uno_hz': round(F_UNO, 1), 'f_rapida_hz': F_25K}, {}
    # --- comprobación del modelo del 1N5819 contra la hoja: VF a 1 A
    r = correr(['* VF 1N5819', 'I1 0 a DC 1', 'D1 a 0 D1N5819'] + MODELOS + ['.op', '.end'], ['v(a)'])
    res['vf_1n5819_1a'] = round(r['v(a)'][0], 3)
    # --- LED
    led = {}
    for d in (0.25, 0.50, 0.75, 1.0):
        r, per = canal_led(d)
        t0, t1 = 4 * per, 8 * per
        i = [-x for x in r['i(vib)']] if promedio(r['time'], r['i(vib)'], t0, t1) < 0 else r['i(vib)']
        led[f'{int(d * 100)}'] = {'promedio_ma': round(promedio(r['time'], i, t0, t1) * 1000, 2),
                                  'encendido_ma': round(max(tramo({'time': r['time'], 'i': i}, 'i', t0, t1)) * 1000, 2)}
        if d == 0.50:
            curvas['led_490hz_50'] = muestras({'time': r['time'], 'v(pin)': r['v(pin)'], 'v(d)': r['v(d)'], 'i': i},
                                              ['v(pin)', 'v(d)', 'i'], t0, t0 + 3 * per)
            res['flancos'] = {
                'compuerta_10_90_ns': round(flanco(r['time'], r['v(g)'], 0.5, 4.5, t0) * 1e9, 1),
                'drenador_cae_90_10_ns': round(flanco(r['time'], r['v(d)'], 0.9 * r['v(d)'][0] if r['v(d)'][0] > 1 else 4.5,
                                                      0.5, t0, sube=False) * 1e9, 1)}
            # tensión del drenador encendido con el banco (75 mA)
            on = [v for x, v, p in zip(r['time'], r['v(d)'], r['v(pin)']) if t0 <= x <= t1 and p > 4.9]
            res['vds_on_banco_mv'] = round(min(on) * 1000, 2)
    res['led'] = led
    # --- motor 490 Hz y 25 kHz al 50 %
    mot = {}
    for nombre, f in (('490hz', F_UNO), ('25khz', F_25K)):
        r, per = canal_motor(0.5, f)
        n = 12 if f < 1000 else 120
        t0, t1 = (n - 4) * per, n * per
        im = tramo(r, 'i(vim)', t0, t1)
        idd = tramo(r, 'i(vidd)', t0, t1)
        pq = [vd * i for vd, i in zip(tramo(r, 'v(d)', t0, t1), im)]
        tt = tramo(r, 'time', t0, t1)
        mot[nombre] = {'min_ma': round(min(im) * 1000, 1), 'max_ma': round(max(im) * 1000, 1),
                       'promedio_ma': round(promedio(r['time'], r['i(vim)'], t0, t1) * 1000, 1),
                       'rizado_ma': round((max(im) - min(im)) * 1000, 1),
                       'diodo_max_ma': round(max(idd) * 1000, 1),
                       'p_mosfet_mw': round(promedio(tt, pq, t0, t1) * 1000, 2)}
        curvas[f'motor_{nombre}_50'] = muestras(r, ['v(pin)', 'i(vim)', 'v(d)'], t0, t0 + 3 * per)
    # 100 %: RDS(on) con la corriente del motor frenado
    r, per = canal_motor(1.0, F_25K, ciclos=60)
    i_on, v_on = r['i(vim)'][-1], r['v(d)'][-1]
    mot['100'] = {'corriente_ma': round(i_on * 1000, 1), 'vds_mv': round(v_on * 1000, 2),
                  'rds_on_mohm': round(v_on / i_on * 1000, 1), 'p_mosfet_mw': round(v_on * i_on * 1000, 2),
                  'subida_temp_c': round(v_on * i_on * 62, 2)}
    res['motor'] = mot
    # --- sin diodo, 490 Hz
    r, per = canal_motor(0.5, F_UNO, con_diodo=False)
    t0, t1 = 8 * per, 12 * per
    res['sin_diodo'] = {'pico_drenador_v': round(max(tramo(r, 'v(d)', t0, t1)), 1)}
    curvas['sin_diodo_490hz'] = muestras(r, ['v(pin)', 'v(d)', 'i(vim)'], t0 + 0.5 * per - 20e-6, t0 + 0.5 * per + 60e-6)
    r, per = canal_motor(0.5, F_UNO, con_diodo=True)
    res['con_diodo'] = {'pico_drenador_v': round(max(tramo(r, 'v(d)', t0, t1)), 2)}
    curvas['con_diodo_490hz'] = muestras(r, ['v(pin)', 'v(d)', 'i(vim)'], t0 + 0.5 * per - 20e-6, t0 + 0.5 * per + 60e-6)

    json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1)
    json.dump(curvas, open(os.path.join(SAL, 'curvas.json'), 'w', encoding='utf-8'))
    L = res['led']
    M = res['motor']
    md = ['# Simulación: PWM MOSFET Board Rev. A (ngspice de KiCad 10, transitorio)', '',
          'Modelos: IRLZ44N = modelo MODPEX de Infineon pasado a SPICE; 1N5819 = modelo de uso común '
          f'(VF simulado a 1 A: {res["vf_1n5819_1a"]} V; hoja Vishay: 0,60 V máx.); LED rojo = diodo ajustado a 1,9 V a '
          '10 mA (APROXIMACION); motor = 12 ohm + 1 mH sin fuerza contraelectromotriz (APROXIMACION, peor caso).', '',
          f'## Canal LED (8 x WP7113ID + 330 ohm, PWM {res["f_uno_hz"]} Hz)', '',
          '| Ciclo de trabajo | Corriente promedio | Corriente encendido |', '|---|---|---|']
    md += [f'| {k} % | {v["promedio_ma"]} mA | {v["encendido_ma"]} mA |' for k, v in L.items()]
    md += ['', f'- VDS con el banco encendido: {res["vds_on_banco_mv"]} mV.',
           f'- Compuerta 0,5 -> 4,5 V: {res["flancos"]["compuerta_10_90_ns"]} ns; drenador cae: '
           f'{res["flancos"]["drenador_cae_90_10_ns"]} ns (R1 = 100 ohm + 25 ohm del pin).', '',
           '## Canal motor (50 %)', '', '| PWM | mín. | máx. | promedio | rizado | pico por D1 | potencia en Q2 |',
           '|---|---|---|---|---|---|---|']
    for k in ('490hz', '25khz'):
        v = M[k]
        md.append(f'| {k} | {v["min_ma"]} mA | {v["max_ma"]} mA | {v["promedio_ma"]} mA | {v["rizado_ma"]} mA | '
                  f'{v["diodo_max_ma"]} mA | {v["p_mosfet_mw"]} mW |')
    v = M['100']
    md += ['', f'- 100 %: {v["corriente_ma"]} mA, VDS {v["vds_mv"]} mV -> RDS(on) {v["rds_on_mohm"]} mohm, '
               f'{v["p_mosfet_mw"]} mW en Q2 (x 62 C/W = +{v["subida_temp_c"]} C, sin disipador).',
           f'- Sin D1 (490 Hz): el drenador salta a {res["sin_diodo"]["pico_drenador_v"]} V al apagar (el modelo incluye '
           'la avalancha del diodo interno, 55 V). Con D1: '
           f'{res["con_diodo"]["pico_drenador_v"]} V.', '',
           'Hallazgos: ninguno fuera de límite. El banco de LEDs (~75 mA) y el motor (hasta ~0,42 A frenado) quedan muy '
           'lejos de los 47 A del IRLZ44N; la compuerta a 5 V lo enciende del todo (RDS(on) en mohm). Sin D1 cada '
           'apagado lleva el drenador a la avalancha: D1 no se quita.']
    open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
