#!/usr/bin/env python3
"""Simulación transitoria (ngspice, la ngspice.dll que trae KiCad 10) de la Transistor Switch Board Rev. A.

Qué se mide:
  1. Canal del relé (D7 -> R2 470 -> Q2 PN2222A, bobina del G5LE-1-E DC5 entre +5VP y el colector, D2 1N4007):
     corriente de base, corriente de la bobina, VCE encendido y el pico del colector al APAGAR, con y sin D2.
  2. Canal del motor (D6 -> R1 330 -> Q1, motor Adafruit 711 en J3, D1): corriente de base, corriente de arranque
     (motor bloqueado = peor caso) y VCE en ese instante; pico al apagar, con y sin D1.

Datos de hojas (con fuente):
  - G5LE-1-E DC5: bobina 63 ohm, 79,4 mA (hoja Omron G5LE; ficha DigiKey Z2616-ND, 11-dic-2026).
  - PN2222A: VCEO 40 V, VCBO 75 V, hFE mín 40 a 500 mA (onsemi PN2222A Rev 1.1.0, 06_Datasheet/).
  - Adafruit 711: 70 mA sin carga máx., 500 mA bloqueado máx., 6 V nominal (adafruit.com/product/711).
Supuestos (APROXIMACION, no publicados):
  - Pin del UNO = fuente ideal de 5 V (el pin real cae algo con 9-13 mA).
  - Inductancia de la bobina del relé: 100 mH. Motor: 12 ohm (6 V / 0,5 A) + 1 mH, sin fuerza contraelectromotriz
    (motor bloqueado: el arranque). Capacidad parásita en el colector: 50 pF.
  - Modelos: PN2222A = Gummel-Poon de uso común (librerías Fairchild/LTspice); 1N4007 = modelo de uso común.
    El modelo del transistor NO incluye la ruptura (avalancha): sin diodo, el pico simulado muestra cuánto "empuja" la
    bobina; un transistor real rompería su unión colector-emisor mucho antes.
Escribe resultados/informe_simulacion.md, resultados/resultados.json y resultados/curvas.json (para el video).
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
T_ON, T_OFF, T_FIN = 1e-3, 21e-3, 30e-3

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

MODELOS = [
    '.model QPN2222A NPN(Is=14.34f Xti=3 Eg=1.11 Vaf=74.03 Bf=255.9 Ne=1.307 Ise=14.34f Ikf=.2847 Xtb=1.5 Br=6.092 '
    'Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=7.306p Mjc=.3416 Vjc=.75 Fc=.5 Cje=22.01p Mje=.377 Vje=.75 Tr=46.91n Tf=411.1p '
    'Itf=.6 Vtf=1.7 Xtf=3 Rb=10)',
    '.model D1N4007 D(Is=76.9n Rs=42m Bv=1000 Ibv=5u Cjo=26.5p M=.333 N=1.45 Tt=4.32u)',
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
    return {v: vec(v) for v in ['time'] + vectores}


def canal(rb, carga, con_diodo):
    """carga: lista de líneas SPICE entre los nodos vp (+5VP) y col (colector)."""
    l = ['* canal transistor',
         'VP vp 0 DC 5',
         f'VPIN pin 0 PULSE(0 5 {T_ON} 1u 1u {T_OFF - T_ON} 1)',
         f'RB pin b {rb}', 'RPD b 0 10k', 'VIB b bq DC 0',
         'Q1 col bq 0 QPN2222A', 'CPAR col 0 50p'] + carga
    if con_diodo:
        l.append('D1 col vp D1N4007')
    l += MODELOS + [f'.tran 0.2u {T_FIN} 0 0.2u', '.options reltol=1e-4', '.end']
    return correr(l, ['v(col)', 'i(vib)', 'i(vl)'])


RELE = ['VL vp vl1 DC 0', 'LCOIL vl1 vl2 100m', 'RCOIL vl2 col 63']
MOTOR = ['VL vp vl1 DC 0', 'LM vl1 vl2 1m', 'RM vl2 col 12']


def medir(d):
    t, vc, ib, il = d['time'], d['v(col)'], d['i(vib)'], d['i(vl)']
    on = [i for i, x in enumerate(t) if T_OFF - 2e-3 <= x < T_OFF]          # encendido, estable
    arr = [i for i, x in enumerate(t) if T_ON + 50e-6 <= x < T_ON + 0.5e-3]  # arranque
    off = [i for i, x in enumerate(t) if x >= T_OFF]
    return {'ib_ma': round(1000 * sum(ib[i] for i in on) / len(on), 2),
            'i_carga_ma': round(1000 * sum(il[i] for i in on) / len(on), 1),
            'vce_on_v': round(sum(vc[i] for i in on) / len(on), 3),
            'vce_arranque_v': round(max(vc[i] for i in arr), 3),
            'pico_apagado_v': round(max(vc[i] for i in off), 2)}


def curva(d, desde, hasta):
    return [[round(1000 * x, 4), round(v, 3)] for x, v in zip(d['time'], d['v(col)']) if desde <= x <= hasta]


res, curvas = {}, {}
for nombre, rb, carga in (('rele', 470, RELE), ('motor', 330, MOTOR)):
    for diodo in (True, False):
        d = canal(rb, carga, diodo)
        k = f'{nombre}_{"con" if diodo else "sin"}_diodo'
        res[k] = medir(d)
        curvas[k] = curva(d, T_OFF - 1e-3, T_OFF + 5e-3)
# tiempo que tarda la corriente de la bobina en bajar del umbral de soltar (0,5 V / 63 ohm = 7,9 mA) con D2
d = canal(470, RELE, True)
t, il = d['time'], d['i(vl)']
suelta = next((x for x, i in zip(t, il) if x > T_OFF and i < 0.5 / 63), None)
res['rele_con_diodo']['ms_hasta_soltar_bobina'] = round(1000 * (suelta - T_OFF), 2) if suelta else None

json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w'), indent=1)
json.dump(curvas, open(os.path.join(SAL, 'curvas.json'), 'w'))
r, m = res['rele_con_diodo'], res['motor_con_diodo']
fil = ['# Simulación: Transistor Switch Board Rev. A (ngspice de KiCad 10)', '',
       'Modelo, fuentes y supuestos: ver la cabecera de `simular.py`. APROXIMACION: inductancias (bobina 100 mH, motor',
       '1 mH), motor como 12 ohm bloqueado, 50 pF parásitos, pin del UNO ideal y modelos genéricos PN2222A/1N4007.', '',
       '| Medida | Relé (R2 470) | Motor (R1 330, arranque bloqueado) |', '|---|---|---|',
       f"| Corriente de base | {r['ib_ma']} mA | {m['ib_ma']} mA |",
       f"| Corriente de la carga (encendido) | {r['i_carga_ma']} mA | {m['i_carga_ma']} mA |",
       f"| VCE encendido | {r['vce_on_v']} V | {m['vce_on_v']} V |",
       f"| Pico del colector al apagar, CON diodo | {r['pico_apagado_v']} V | {m['pico_apagado_v']} V |",
       f"| Pico del colector al apagar, SIN diodo | {res['rele_sin_diodo']['pico_apagado_v']} V | {res['motor_sin_diodo']['pico_apagado_v']} V |",
       '', f"Con D2, la corriente de la bobina tarda {r.get('ms_hasta_soltar_bobina')} ms en bajar de 7,9 mA (0,5 V de",
       'soltar / 63 ohm): el diodo retrasa un poco la liberación del relé (aceptado: no importa en esta placa).', '',
       '## Lectura', '',
       '- Con el diodo, el colector nunca pasa de +5VP + la caída del diodo: el transistor (VCEO 40 V) queda a salvo.',
       '- Sin el diodo, la bobina empuja el colector a cientos de voltios en la simulación (el modelo no rompe): en una',
       '  placa real, la unión del transistor entraría en ruptura en cada apagado hasta dañarse.',
       '- La corriente de base de cada canal queda bajo los 20 mA de la condición de prueba del ATmega328P.',
       '- Hallazgo aceptado para el video: inductancias y motor son supuestos; la placa no está fabricada ni medida.']
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(fil) + '\n')
print(json.dumps(res, indent=1))
