"""Simulación DC (ngspice, la ngspice.dll que trae KiCad 10) de la LED Bandgap Board Rev. A.

Cada carril: pin del UNO -> 330 -> ánodo del LED (= SENSE, a una entrada analógica) -> cátodo -> GND.
Modelos: LED genéricos (diodo SPICE, RS = 2; N = 2 en los GaAsP/GaP y N = 4 en los InGaN, porque con N = 2 la IS
de un LED de 3,3 V queda en ~1e-29 A y ngspice la recorta) con IS ajustada para que den la VF TÍPICA de la hoja de Kingbright
a su corriente de prueba (rojo WP7113ID 1,9 V, amarillo WP7113YD 1,95 V y verde GaP WP7113GD 2 V a 10 mA; verde InGaN
WP7113ZGC/G 3,2 V y azul WP7113QBC/D 3,3 V a 20 mA). Son aproximaciones: la VF real varía de pieza a pieza (hasta la
máxima de la hoja: 2,3 / 2,4 / 2,4 / 4,0 / 4,0 V).
Casos (cada uno un .op):
  1. fuerte: pin en ALTO (5 V ideales; la hoja del ATmega328P garantiza VOH >= 4,1 V a 20 mA) -> 330 -> LED.
  2. débil: pin como INPUT_PULLUP (resistencia interna RPU de 20 a 50 k, hoja ATmega328P tabla 28-1) -> 330 -> LED;
     se simulan 20 k, 35 k y 50 k.
  3. pin a 4,7 V (en vez de 5 V): cuánto cambia la VF y la corriente (para la nota honesta del "pin ideal").
Para cada caso: V del ánodo, corriente, lectura analogRead = floor(V x 1024 / 5) (tope 1023), la VF que calcularía
el firmware (lectura x 5 / 1024) y la energía del fotón E = 1239,84 / lambda_pico (eV).
Salida: resultados/resultados.json, resultados/informe_simulacion.md
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VCC, RLED, VT, N, RS = 5.0, 330.0, 0.025852, 2.0, 2.0
HC = 1239.84  # eV·nm

LEDS = [  # clave, nombre, MPN, material, lambda pico (nm), VF típ., VF máx., corriente de prueba (A)
    ('rojo', 'Red', 'WP7113ID', 'GaAsP/GaP', 627, 1.9, 2.3, 0.010),
    ('amarillo', 'Yellow', 'WP7113YD', 'GaAsP/GaP', 590, 1.95, 2.4, 0.010),
    ('verde_gap', 'Green (GaP)', 'WP7113GD', 'GaP', 565, 2.0, 2.4, 0.010),
    ('verde_ingan', 'Green (InGaN)', 'WP7113ZGC/G', 'InGaN', 520, 3.2, 4.0, 0.020),
    ('azul', 'Blue', 'WP7113QBC/D', 'InGaN', 460, 3.3, 4.0, 0.020),
]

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


def adc(v):
    return max(0, min(1023, int(math.floor(v * 1024 / VCC))))


def n_de(vf):
    return 4.0 if vf > 3 else N


def is_led(vf, i):
    """IS tal que el diodo (N, RS) dé vf a la corriente i"""
    return i / math.exp((vf - i * RS) / (n_de(vf) * VT))


def carril(vf, iref, rpu=0.0, vpin=VCC):
    lineas = ['* carril', f'V1 pin 0 DC {vpin}', f'R an_r an {RLED}', 'D1 an 0 DL',
              f'.model DL D(IS={is_led(vf, iref):.4e} N={n_de(vf)} RS={RS})']
    lineas.insert(2, f'Rpu pin an_r {rpu}' if rpu else 'Rpu pin an_r 1e-3')
    r = op(lineas, ['v(an)', 'i(v1)'])
    v, i = r['v(an)'], -r['i(v1)']
    lect = adc(v)
    return {'v_anodo': round(v, 4), 'i_mA': round(i * 1000, 3), 'adc': lect, 'vf_firmware': round(lect * VCC / 1024, 3)}


res = {'fuente': 'ngspice (KiCad 10), .op por punto', 'vcc': VCC, 'r_led': RLED, 'modelo': {'N_GaAsP_GaP': N, 'N_InGaN': 4.0, 'RS': RS},
       'paso_adc_mV': round(VCC / 1024 * 1000, 3), 'leds': {}}
for k, nom, mpn, mat, lam, vf, vmax, iref in LEDS:
    e = HC / lam
    fuerte = carril(vf, iref)
    debil = {f'{int(r / 1000)}k': carril(vf, iref, r) for r in (20e3, 35e3, 50e3)}
    pin47 = carril(vf, iref, vpin=4.7)
    res['leds'][k] = {'nombre': nom, 'mpn': mpn, 'material': mat, 'lambda_nm': lam, 'vf_tip': vf, 'vf_max': vmax,
                      'i_prueba_mA': iref * 1000, 'foton_eV': round(e, 3), 'fuerte': fuerte, 'debil': debil,
                      'pin_4v7': pin47,
                      'vf_menos_foton': round(fuerte['vf_firmware'] - e, 3),
                      'caida_debil_V': round(fuerte['v_anodo'] - debil['35k']['v_anodo'], 3)}

json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

L = ['# Simulación DC de la LED Bandgap Board Rev. A (ngspice)', '',
     f'Carril: pin -> {RLED:.0f} ohm -> ánodo (analogRead) -> LED -> GND. Modelos genéricos N = {N} (GaAsP/GaP) o 4 (InGaN), RS = {RS} ohm, '
     'IS ajustada a la VF típica de cada hoja Kingbright. ADC = floor(V x 1024 / 5).', '',
     '## Pin en ALTO (5 V ideales)', '',
     '| LED | lambda | fotón | VF hoja (típ.) | V ánodo | I | analogRead | VF firmware | VF - fotón |',
     '|---|---|---|---|---|---|---|---|---|']
for k, d in res['leds'].items():
    f = d['fuerte']
    L.append(f"| {d['nombre']} ({d['mpn']}, {d['material']}) | {d['lambda_nm']} nm | {d['foton_eV']:.2f} eV | "
             f"{d['vf_tip']} V a {d['i_prueba_mA']:g} mA | {f['v_anodo']:.3f} V | {f['i_mA']:.2f} mA | {f['adc']} | "
             f"{f['vf_firmware']:.3f} V | {d['vf_menos_foton']:+.2f} V |")
L += ['', '## Pin como INPUT_PULLUP (RPU 20-50 k de la hoja ATmega328P)', '',
      '| LED | RPU 20 k | RPU 35 k | RPU 50 k | caída vs. pin en ALTO (35 k) |', '|---|---|---|---|---|']
for k, d in res['leds'].items():
    c = d['debil']
    L.append(f"| {d['nombre']} | {c['20k']['v_anodo']:.3f} V, {c['20k']['i_mA'] * 1000:.0f} µA | "
             f"{c['35k']['v_anodo']:.3f} V, {c['35k']['i_mA'] * 1000:.0f} µA | "
             f"{c['50k']['v_anodo']:.3f} V, {c['50k']['i_mA'] * 1000:.0f} µA | {d['caida_debil_V']:.3f} V |")
L += ['', '## Pin a 4,7 V en vez de 5 V', '', '| LED | V ánodo | I |', '|---|---|---|']
for k, d in res['leds'].items():
    L.append(f"| {d['nombre']} | {d['pin_4v7']['v_anodo']:.3f} V | {d['pin_4v7']['i_mA']:.2f} mA |")
L += ['', 'Nota: modelos aproximados; la placa no está fabricada. La VF real depende de la pieza (hasta la máxima de la '
      'hoja), de la temperatura y de la corriente.']
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
