#!/usr/bin/env python3
"""Simulación transitoria (ngspice, la ngspice.dll que trae KiCad 10) de la 555 Blinker Board Rev. A.

Modelo del NE555 = su DIAGRAMA DE BLOQUES (TI SLFS022K, 6.2 y 6.3.2), no un modelo de transistores:
  - dos comparadores a 2/3 y 1/3 de VCC + el biestable  ->  un interruptor con histéresis (modelo `sw` de ngspice) que
    se cierra cuando THRES/TRIG pasa 2/3 VCC (3,333 V) y se abre cuando baja de 1/3 VCC (1,667 V);
  - transistor de descarga (DISCH, pin 7) = ese interruptor a GND, 0,15 V a 8 mA típ. (hoja: "DISCH switch on-state
    voltage, VCC = 5 V, IO = 8 mA: 0.15 typ") -> RON 19 ohm;
  - salida (pin 3) = 3,3 V en ALTO (hoja: VOH típ. 3,3 V a VCC = 5 V, IOH = -100 mA; a corriente chica es algo más:
    supuesto conservador) y 0,1 V en BAJO (VOL típ. 0,1 V a 5 mA) con 10 ohm en serie.
Circuito de la placa (netlist de KiCad): RA = R1 1k, RB = R2 68k, C = C1 10 uF, R3/R4 330, D1 rojo, D2 verde, VCC 5 V.
Supuestos (APROXIMACION): LED rojo Vf ~1,9 V a 10 mA (Kingbright WP7113ID, ficha leída el 01-dic), LED verde con un
modelo genérico de ~2,1 V a 10 mA; C2/C3 no cambian el tiempo (no se simulan); el comparador real tiene tolerancia
(TRIG 1,1-2,2 V y THRES 2,4-4,2 V a 5 V según la hoja): por eso además se calcula el rango con las tolerancias de las
piezas (C1 +-20 %, R +-5 %).
Escribe resultados/resultados.json, resultados/curvas.json e informe_simulacion.md.
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
RA, RB, C, VCC = 1e3, 68e3, 10e-6, 5.0
T_FIN = 6.0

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
        return []
    return [p.contents.realdata[i] for i in range(p.contents.length)]


def correr(lineas, vectores):
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')
    return {v: vec(v) for v in ['time'] + vectores}


def circuito(ra=RA, rb=RB, c=C, vcc=VCC):
    hi, lo = 2 * vcc / 3, vcc / 3
    l = ['* 555 astable (diagrama de bloques)',
         f'VCC vcc 0 DC {vcc}',
         f'R1 vcc dis {ra}', f'R2 dis thr {rb}', f'C1 thr 0 {c} IC=0',
         # comparadores + biestable + transistor de descarga: interruptor con histéresis 1/3..2/3 VCC
         'SDIS dis 0 thr 0 SWDIS',
         f'.model SWDIS sw(vt={(hi + lo) / 2} vh={(hi - lo) / 2} ron=19 roff=1e9)',
         # estado de la salida: el mismo interruptor sobre un nodo interno (q = 1 V en ALTO, 0 en BAJO)
         'VQ q1 0 DC 1', 'RQ q1 q 1k', 'SQ q 0 thr 0 SWDIS',
         'BOUT o_int 0 V = v(q) > 0.5 ? 3.3 : 0.1', 'ROUT o_int out 10',
         'R3 out d1a 330', 'D1 d1a 0 LEDRED', 'VI1 d1a d1x DC 0',
         'R4 vcc d2a 330', 'D2 d2a out LEDGRN',
         '.model LEDRED D(Is=1e-19 N=2.0 Rs=5)',
         '.model LEDGRN D(Is=1e-17 N=2.2 Rs=5)',
         f'.tran 1m {T_FIN} 0 1m uic', '.options reltol=1e-4', '.end']
    # VI1 queda colgando (solo marca); la corriente de D1 se calcula con la caída de R3
    l = [x for x in l if not x.startswith('VI1')]
    return correr(l, ['v(thr)', 'v(out)', 'v(d1a)', 'v(d2a)'])


def flancos(t, v, nivel=1.7):
    sube, baja = [], []
    for i in range(1, len(t)):
        if v[i - 1] < nivel <= v[i]:
            sube.append(t[i])
        elif v[i - 1] >= nivel > v[i]:
            baja.append(t[i])
    return sube, baja


def medir(d):
    t, vo = d['time'], d['v(out)']
    sube, baja = flancos(t, vo)
    # el primer ALTO empieza en t = 0 (C1 descargado): es más largo (de 0 a 2/3 VCC)
    primer_alto = baja[0] if baja else None
    # ciclos completos después del primero: de una subida a la siguiente
    periodos = [b - a for a, b in zip(sube, sube[1:])]
    altos = [b - a for a in sube for b in baja if b > a][:1]
    th = [next(b for b in baja if b > a) - a for a in sube if any(b > a for b in baja)]
    tl = [next(s for s in sube if s > b) - b for b in baja if any(s > b for s in sube)]
    per = sum(periodos) / len(periodos)
    i_d1 = [(vo[i] - d['v(d1a)'][i]) / 330 for i in range(len(t)) if vo[i] > 2]
    i_d2 = [(VCC - d['v(d2a)'][i]) / 330 for i in range(len(t)) if vo[i] < 1]
    thr = [x for x, tt in zip(d['v(thr)'], t) if tt > 1.5]
    return {'primer_alto_s': round(primer_alto, 3), 'th_s': round(sum(th) / len(th), 3),
            'tl_s': round(sum(tl) / len(tl), 3), 'periodo_s': round(per, 3), 'f_hz': round(1 / per, 3),
            'duty_alto_pct': round(100 * (sum(th) / len(th)) / per, 1), 'ciclos': len(periodos),
            'thr_max_v': round(max(thr), 3), 'thr_min_v': round(min(thr), 3),
            'i_d1_ma': round(1000 * sum(i_d1) / len(i_d1), 2), 'i_d2_ma': round(1000 * sum(i_d2) / len(i_d2), 2)}


def formula(ra=RA, rb=RB, c=C):
    th, tl = 0.693 * (ra + rb) * c, 0.693 * rb * c
    return {'th_s': round(th, 4), 'tl_s': round(tl, 4), 'periodo_s': round(th + tl, 4),
            'f_hz': round(1.44 / ((ra + 2 * rb) * c), 4), 'duty_alto_pct': round(100 * (ra + rb) / (ra + 2 * rb), 1),
            'primer_alto_s': round(1.0986 * (ra + rb) * c, 4)}


res = {'formula': formula()}
d = circuito()
res['simulacion'] = medir(d)
res['error_formula_vs_sim_pct'] = round(100 * (res['simulacion']['f_hz'] - res['formula']['f_hz']) / res['formula']['f_hz'], 2)
# tolerancias de las piezas (fórmula; C1 +-20 %, R1/R2 +-5 %)
lento = formula(RA * 1.05, RB * 1.05, C * 1.2)
rapido = formula(RA * 0.95, RB * 0.95, C * 0.8)
res['rango_tolerancias'] = {'f_min_hz': lento['f_hz'], 'f_max_hz': rapido['f_hz'],
                            'nota': 'C1 +20 % y R +5 % (lento) / C1 -20 % y R -5 % (rápido)'}
# el mismo circuito con C1 en sus extremos (simulación)
res['sim_c1_mas20'] = medir(circuito(c=C * 1.2))
res['sim_c1_menos20'] = medir(circuito(c=C * 0.8))
# la frecuencia no depende de VCC (hoja 6.3.2): misma simulación a 9 V
res['sim_vcc_9v'] = {k: v for k, v in medir(circuito(vcc=9.0)).items() if k in ('f_hz', 'th_s', 'tl_s')}

curvas = {'t': [round(x, 3) for x in d['time'][::5]], 'thr': [round(x, 3) for x in d['v(thr)'][::5]],
          'out': [round(x, 3) for x in d['v(out)'][::5]]}
json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w'), indent=1)
json.dump(curvas, open(os.path.join(SAL, 'curvas.json'), 'w'))
f, s = res['formula'], res['simulacion']
fil = ['# Simulación: 555 Blinker Board Rev. A (ngspice de KiCad 10)', '',
       'Modelo y supuestos: ver la cabecera de `simular.py` (NE555 como su diagrama de bloques: comparadores 1/3-2/3 VCC,',
       'biestable, descarga de 19 ohm y salida de 3,3 V / 0,1 V con 10 ohm; LED con modelos genéricos).', '',
       '| Medida | Fórmula (TI SLFS022K, ec. 1-4) | Simulación |', '|---|---|---|',
       f"| Tiempo en ALTO tH | {f['th_s']} s | {s['th_s']} s |",
       f"| Tiempo en BAJO tL | {f['tl_s']} s | {s['tl_s']} s |",
       f"| Periodo | {f['periodo_s']} s | {s['periodo_s']} s |",
       f"| Frecuencia | {f['f_hz']} Hz | {s['f_hz']} Hz ({res['error_formula_vs_sim_pct']} %) |",
       f"| Ciclo de trabajo (ALTO) | {f['duty_alto_pct']} % | {s['duty_alto_pct']} % |",
       f"| Primer ALTO (C1 empieza en 0 V) | {f['primer_alto_s']} s (1,1 (RA+RB) C) | {s['primer_alto_s']} s |",
       '', f"THRES/TRIG oscila entre {s['thr_min_v']} V y {s['thr_max_v']} V (1/3 y 2/3 de 5 V).",
       f"Corriente de LED (aprox.): D1 rojo {s['i_d1_ma']} mA en ALTO, D2 verde {s['i_d2_ma']} mA en BAJO.",
       '', '## Tolerancias', '',
       f"- Fórmula con C1 +-20 % y R +-5 %: de {res['rango_tolerancias']['f_min_hz']} Hz a {res['rango_tolerancias']['f_max_hz']} Hz.",
       f"- Simulación con C1 +20 %: {res['sim_c1_mas20']['f_hz']} Hz; con C1 -20 %: {res['sim_c1_menos20']['f_hz']} Hz.",
       f"- Con VCC = 9 V: {res['sim_vcc_9v']['f_hz']} Hz (la frecuencia no depende de VCC).", '',
       'Hallazgo aceptado: modelo de bloques, no de transistores; la placa no está fabricada ni medida.']
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(fil) + '\n')
print(json.dumps(res, indent=1))
