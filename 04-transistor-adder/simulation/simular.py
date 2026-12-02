#!/usr/bin/env python3
"""Simulación DC (ngspice, la ngspice.dll que trae KiCad 10) de la Transistor Adder Board para las 4 entradas.
Lee la netlist exportada de KiCad (TransistorAdder.net), arma el circuito SPICE con:
  - J1 = fuente de 5,00 V entre +5V y GND;
  - SW1/SW2 = 0,1 ohm (presionado) o 1 Gohm (suelto);
  - Q = 2N3904 (Gummel-Poon, APROXIMACION: common model, not the official onsemi file);
  - LED = diodo con N = 2 ajustado a la Vf típica de la hoja de Kingbright (APROXIMACION).
Escribe resultados/informe_simulacion.md y resultados/resultados.json.
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
NET = os.path.join(AQUI, '..', 'kicad', 'TransistorAdder.net')
DLL = os.environ.get('NGSPICE_DLL', 'C:/Program Files/KiCad/10.0/bin/ngspice.dll')   # the ngspice shared library that ships with KiCad
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VT = 0.02585
# Vf típica de la hoja / DigiKey (la misma que usa el proyecto 01): rojo 1,9 V a 10 mA, amarillo 2,1 V a 20 mA, verde 2,2 V a 20 mA
LED = {'Red': (1.9, 0.010), 'Yellow': (2.1, 0.020), 'Green': (2.2, 0.020)}
Q_MODEL = ('.model Q2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 '
           'Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 '
           'Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)')


def leer_net(path):
    t = open(path, encoding='utf-8').read()
    comps = {}
    for blk in re.split(r'\n\s*\(comp\s', t[t.find('(components'):t.find('(libparts')])[1:]:
        ref = re.search(r'\(ref "([^"]+)"\)', blk).group(1)
        comps[ref] = re.search(r'\(value "([^"]*)"\)', blk).group(1)
    pin = {}
    for blk in re.split(r'\n\s*\(net\s', t[t.find('(nets'):])[1:]:
        name = re.search(r'\(name "([^"]+)"\)', blk).group(1)
        for r, p in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', blk):
            pin.setdefault(r, {})[p] = name
    return comps, pin


def nodo(n):
    return '0' if n == 'GND' else re.sub(r'[^A-Za-z0-9_]', '_', n.replace('+5V', 'VCC')).strip('_')


def valor(v):
    v = v.lower().replace('ω', '')
    m = {'k': 1e3, 'm': 1e6}
    return float(v[:-1]) * m[v[-1]] if v[-1] in m else float(v)


def circuito(comps, pin, a, b):
    L = ['* Transistor Adder', Q_MODEL]
    for col, (vf, i) in LED.items():
        L.append(f'.model LED_{col} D(Is={i / math.exp(vf / (2 * VT)):.4e} N=2 Rs=2)')
    for ref, val in sorted(comps.items()):
        p = {k: nodo(v) for k, v in pin.get(ref, {}).items()}
        if ref.startswith('R'):
            L.append(f'{ref} {p["1"]} {p["2"]} {valor(val)}')
        elif ref.startswith('Q'):
            L.append(f'{ref} {p["3"]} {p["2"]} {p["1"]} Q2N3904')
        elif ref.startswith('D'):
            L.append(f'{ref} {p["2"]} {p["1"]} LED_{val}')      # pin 2 = A, pin 1 = K
        elif ref.startswith('SW'):
            cerrado = a if ref == 'SW1' else b
            L.append(f'R_{ref} {p["1"]} {p["2"]} {"0.1" if cerrado else "1G"}')
        elif ref == 'J1':
            L.append(f'VJ1 {p["1"]} {p["2"]} DC 5')
    L += ['.op', '.end']
    return L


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


def correr(lineas):
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b"run")
    if os.environ.get("DEPURA"): ng.ngSpice_Command(b"display")


comps, pin = leer_net(NET)
import atexit; atexit.register(lambda: print(chr(10).join(salida[-60:])) if os.environ.get("DEPURA") else None)
res = {}
for a in (0, 1):
    for b in (0, 1):
        lineas = circuito(comps, pin, a, b)
        correr(lineas)
        r = {n: vec(n) for n in ('a', 'b', 'n1', 'carry', 'sum', 'net__q4_c', 'net__q6_c')}
        for d in ('D1', 'D2', 'D3', 'D4'):
            an, ka = nodo(pin[d]['2']), nodo(pin[d]['1'])
            va = vec(an.lower()) or 0.0
            vk = 0.0 if ka == '0' else (vec(ka.lower()) or 0.0)
            col = comps[d]
            vf, i0 = LED[col]
            isat = i0 / math.exp(vf / (2 * VT))
            r[d + '_mA'] = 1000 * isat * (math.exp(max(-5, (va - vk)) / (2 * VT)) - 1) if va - vk > 0 else 0.0
        r['I_total_mA'] = -1000 * (vec('vj1#branch') or 0.0)
        res[f'{a}+{b}'] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}
        ng.ngSpice_Command(b'destroy all')
        ng.ngSpice_Command(b'remcirc')
open(os.path.join(SAL, 'netlist_1+1.cir'), 'w').write('\n'.join(circuito(comps, pin, 1, 1)) + '\n')
json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w'), indent=1)

ok = True
filas = []
for k, r in res.items():
    a, b = map(int, k.split('+'))
    s_esp, c_esp = (a ^ b), (a & b)
    s_led, c_led = r['D4_mA'] > 1.0, r['D3_mA'] > 1.0
    bien = (s_led == bool(s_esp)) and (c_led == bool(c_esp)) and (r['D1_mA'] > 1.0) == bool(a) and (r['D2_mA'] > 1.0) == bool(b)
    ok &= bien
    filas.append(f"| {a} | {b} | {r['n1']:.2f} | {r['sum']:.2f} | {r['carry']:.2f} | {r['D4_mA']:.2f} | {r['D3_mA']:.2f} | "
                 f"{r['I_total_mA']:.1f} | {c_esp}{s_esp} | {'OK' if bien else 'FALLA'} |")
inf = ['# Informe de simulación (ngspice 45 de KiCad 10, punto de operación DC)', '',
       'Circuito: netlist de KiCad `TransistorAdder.net` (sin cambios), J1 = 5,00 V, botón presionado = 0,1 Ω, suelto = 1 GΩ.',
       'Modelos: 2N3904 Gummel-Poon (APROXIMACION, ver `06_Datasheet/SPICE/2N3904/FUENTE.md`); LED = diodo N=2 ajustado a la',
       'Vf típica de Kingbright (rojo 1,9 V a 10 mA, amarillo 2,1 V y verde 2,2 V a 20 mA; APROXIMACION).', '',
       '| A | B | N1 (V) | SUM (V) | CARRY (V) | D4 SUM (mA) | D3 CARRY (mA) | I total (mA) | esperado C S | resultado |',
       '|---|---|---|---|---|---|---|---|---|---|', *filas, '',
       f"Criterio: LED encendido = más de 1 mA. **{'Las 4 combinaciones dan la tabla de verdad del medio sumador.' if ok else 'HAY FALLAS.'}**"]
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(inf) + '\n')
print('\n'.join(inf))
sys.exit(0 if ok else 1)
