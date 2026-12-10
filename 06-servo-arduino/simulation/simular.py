#!/usr/bin/env python3
"""Simulación transitoria (ngspice, la ngspice.dll que trae KiCad 10) de la alimentación del servo con un Arduino UNO.

Por qué el servo reinicia el Arduino: el pico de corriente del motor del servo pasa por la MISMA resistencia del camino
de alimentación del UNO (cable USB, fusible reseteable, cables de protoboard) y hunde la línea de 5 V. Si baja de
2,7 V, el detector de bajo voltaje (brown-out) del ATmega328P reinicia la placa (fusible extendido 0xFD del
boards.txt de Arduino AVR 1.8.8 = BODLEVEL 2,7 V).

Modelo (todo lo que no sale de una hoja de datos va marcado APROXIMACION en el informe):
  - fuente USB 5,00 V; carga del UNO 50 mA constante (APROXIMACION);
  - servo = fuente de corriente: 0,10 A en reposo, y al arrancar un pico de 1,0 A que sube en 50 us y baja
    exponencialmente a 0,20 A con tau = 15 ms (APROXIMACION: ni Adafruit ni DigiKey publican la corriente del 169);
  - caso A (servo colgado del 5V del UNO): camino de 0,5 / 1 / 2 / 3 ohm (APROXIMACION, barrido);
  - caso B (servo con su propia fuente, la Servo Board): 4 x AA NiMH = 4,8 V con 1 ohm de camino (pilas + cables,
    APROXIMACION) y el UNO en su USB con 0,5 ohm; C1 470 uF con ESR 0,1 ohm (APROXIMACION) sí / no.
Escribe resultados/informe_simulacion.md, resultados/resultados.json y resultados/curvas.json (para el video).
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
BOD = 2.7
T_PICO = 10e-3        # el servo arranca a los 10 ms
T_FIN = 60e-3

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


def servo_pwl():
    """corriente del servo como PWL: reposo 0,1 A, pico 1,0 A a T_PICO, baja a 0,2 A con tau 15 ms"""
    import math
    pts = [(0, 0.10), (T_PICO, 0.10), (T_PICO + 50e-6, 1.0)]
    t = T_PICO + 50e-6
    while t < T_FIN:
        t += 0.5e-3
        pts.append((t, 0.20 + 0.80 * math.exp(-(t - T_PICO - 50e-6) / 15e-3)))
    return 'PWL(' + ' '.join(f'{a:.6g} {b:.4g}' for a, b in pts) + ')'


def correr(lineas, vectores):
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')
    return {v: vec(v) for v in ['time'] + vectores}


def caso_a(r):
    return correr(['* caso A: servo en el 5V del UNO',
                   'VUSB usb 0 DC 5',
                   f'RPATH usb v5 {r}',
                   'IUNO v5 0 DC 0.05',
                   f'ISERVO v5 0 {servo_pwl()}',
                   f'.tran 20u {T_FIN} 0 20u', '.end'], ['v(v5)'])


def caso_b(con_c1):
    l = ['* caso B: servo con su propia fuente',
         'VUSB usb 0 DC 5', 'RPATH usb v5 0.5', 'IUNO v5 0 DC 0.05',
         'VBAT bat 0 DC 4.8', 'RBAT bat vs 1', f'ISERVO vs 0 {servo_pwl()}']
    if con_c1:
        l += ['RESR vs c1 0.1', 'C1 c1 0 470u IC=4.7']
    l += [f'.tran 20u {T_FIN} 0 20u uic', '.end']
    return correr(l, ['v(v5)', 'v(vs)'])


def resumen(t, v, desde=T_PICO - 1e-3):
    vv = [x for tt, x in zip(t, v) if tt >= desde]
    return round(min(vv), 3)


res = {'bod_v': BOD, 'caso_a': {}, 'caso_b': {}}
curvas = {}
for r in (0.5, 1.0, 2.0, 2.5, 3.0):
    d = caso_a(r)
    vmin = resumen(d['time'], d['v(v5)'])
    res['caso_a'][f'{r:g}'] = {'v_min': vmin, 'reinicia': vmin < BOD}
    curvas[f'a_{r:g}'] = {'t': [round(x * 1000, 3) for x in d['time']], 'v': [round(x, 3) for x in d['v(v5)']]}
for c in (False, True):
    d = caso_b(c)
    k = 'con_c1' if c else 'sin_c1'
    res['caso_b'][k] = {'uno_v_min': resumen(d['time'], d['v(v5)']), 'servo_v_min': resumen(d['time'], d['v(vs)'])}
    curvas['b_' + k] = {'t': [round(x * 1000, 3) for x in d['time']], 'v_uno': [round(x, 3) for x in d['v(v5)']],
                        'v_servo': [round(x, 3) for x in d['v(vs)']]}
# a 0,2 ms del arranque (el borde rápido): lo que cubre C1
for k in ('sin_c1', 'con_c1'):
    c = curvas['b_' + k]
    i = next(j for j, tt in enumerate(c['t']) if tt >= T_PICO * 1000 + 0.2)
    res['caso_b'][k]['servo_v_0_2ms'] = c['v_servo'][i]

json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w'), indent=1)
json.dump(curvas, open(os.path.join(SAL, 'curvas.json'), 'w'))
fil = ['# Simulación: alimentación del servo (ngspice de KiCad 10)', '',
       'Modelo y supuestos: ver la cabecera de `simular.py`. Todo valor marcado APROXIMACION no sale de una hoja de datos:',
       'la corriente del servo (Adafruit 169: no se publica), la carga del UNO, la resistencia de los caminos y la ESR de C1.',
       f'Umbral de reinicio: brown-out del ATmega328P a {BOD} V (BODLEVEL del fusible extendido 0xFD, boards.txt de Arduino AVR 1.8.8).',
       '', '## Caso A: servo conectado al pin 5V del UNO (pico de 1 A)', '',
       '| Resistencia del camino (APROXIMACION) | 5 V mínimo | ¿Reinicia? |', '|---|---|---|']
for r, x in res['caso_a'].items():
    fil.append(f"| {r} ohm | {x['v_min']:.2f} V | {'SÍ' if x['reinicia'] else 'no'} |")
fil += ['', '## Caso B: servo con su propia fuente (Servo Board), UNO en su USB', '',
        '| C1 470 uF | 5 V del UNO mínimo | Línea del servo mínima | Línea del servo a 0,2 ms del pico |', '|---|---|---|---|']
for k, x in res['caso_b'].items():
    fil.append(f"| {'sí' if k == 'con_c1' else 'no'} | {x['uno_v_min']:.2f} V | {x['servo_v_min']:.2f} V | {x['servo_v_0_2ms']:.2f} V |")
fil += ['', '## Lectura', '',
        '- El pico del motor cae entero sobre el camino que comparte con el UNO: a partir de unos 2,2 ohm de cable, fusible y protoboard (1,05 A x 2,2 ohm = 2,3 V perdidos) la línea pasa por debajo de 2,7 V y el UNO se reinicia.',
        '- Con la fuente aparte, la línea de 5 V del UNO solo ve su propio consumo: no se mueve.',
        '- C1 cubre el borde rápido del pico (las primeras décimas de milisegundo); el trabajo de fondo lo hace la fuente aparte.',
        '- Hallazgo aceptado para el video: los números de corriente son supuestos; la placa no está fabricada ni medida.']
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(fil) + '\n')
print(json.dumps(res, indent=1))
