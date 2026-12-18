"""Simulación DC (ngspice, la ngspice.dll que trae KiCad 10) de la ADC Explorer Board Rev. A.

Qué simula (cada caso es un .op de ngspice):
  1. La perilla RV1 10k: el cursor parte la pista en R_arriba = 10k x (1 - a) y R_abajo = 10k x a, a = 0..1.
     -> V(A0) y el número que daría analogRead(): ADC = floor(V x 1024 / 5) (hoja ATmega328P 7810D, 23.7), tope 1023.
  2. El divisor de luz: +5V -> LDR1 -> A1 -> R1 10k -> GND, con LDR1 de 1 k a 1 M.
     La hoja del PDV-P8001 da 3-11 k a 10 lux y >= 200 k a oscuras (10 s después de quitar 10 lux).
  3. La barra de LED: un pin del UNO en ALTO (5 V ideales) -> 330 -> LED -> GND, con LED genéricos ajustados a la Vf
     típica anotada en el BOM del proyecto 01 (Kingbright: rojo 1,9 V a 10 mA, verde 2,2 V y amarillo 2,1 V a 20 mA): corriente aproximada de cada LED.
Además calcula (sin ngspice) la resistencia de Thévenin que ve el pin del ADC en cada divisor: la hoja pide
fuentes de ~10 k o menos.
Salida: resultados/resultados.json, resultados/curvas.json, resultados/informe_simulacion.md
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VCC, RPOT, R1, RLED = 5.0, 10e3, 10e3, 330.0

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
    return min(1023, int(math.floor(v * 1024 / VCC)))


def perilla(a):
    rarr, rab = max(RPOT * (1 - a), 1e-3), max(RPOT * a, 1e-3)
    r = op(['* perilla', f'V1 vcc 0 DC {VCC}', f'Rarr vcc a0 {rarr}', f'Rab a0 0 {rab}'], ['v(a0)'])
    return r['v(a0)']


def luz(rldr):
    r = op(['* luz', f'V1 vcc 0 DC {VCC}', f'Rldr vcc a1 {rldr}', f'R1 a1 0 {R1}'], ['v(a1)'])
    return r['v(a1)']


# LED genérico: n = 2, Is tal que V(i_ref) = Vf típica (aprox.)
VT = 0.025852


def is_led(vf, n=2.0, i=0.020):
    return i / math.exp(vf / (n * VT))


def led(vf, iref):
    r = op(['* led', f'V1 pin 0 DC {VCC}', f'R pin an {RLED}', 'D1 an 0 DL',
            f'.model DL D(IS={is_led(vf, i=iref):.4e} N=2 RS=2)'], ['v(an)', 'i(v1)'])
    return r['v(an)'], -r['i(v1)']


res = {'vcc': VCC, 'fuente': 'ngspice (KiCad 10), .op por punto'}
curva_perilla = []
for k in range(0, 21):
    a = k / 20
    v = perilla(a)
    curva_perilla.append({'giro': a, 'v': round(v, 4), 'adc': adc(v)})
res['perilla'] = {'mitad_v': next(p['v'] for p in curva_perilla if p['giro'] == 0.5),
                  'mitad_adc': next(p['adc'] for p in curva_perilla if p['giro'] == 0.5),
                  'tope_adc': curva_perilla[-1]['adc'], 'cero_adc': curva_perilla[0]['adc'],
                  'thevenin_max_ohm': RPOT / 4}

curva_luz = []
for rl in (1e3, 2e3, 3e3, 5e3, 7e3, 10e3, 11e3, 20e3, 50e3, 100e3, 200e3, 500e3, 1e6):
    v = luz(rl)
    curva_luz.append({'r_ldr': rl, 'v': round(v, 4), 'adc': adc(v), 'thevenin_ohm': round(R1 * rl / (R1 + rl))})
porr = {p['r_ldr']: p for p in curva_luz}
res['luz'] = {'r1_ohm': R1, '10lux_3k': porr[3e3], '10lux_11k': porr[11e3], 'igual_10k': porr[10e3],
              'oscuro_200k': porr[200e3], 'oscuro_1M': porr[1e6], 'thevenin_max_ohm': R1}

leds = {}
for nombre, vf, iref in (('rojo', 1.9, 0.010), ('verde', 2.2, 0.020), ('amarillo', 2.1, 0.020)):
    va, i = led(vf, iref)
    leds[nombre] = {'vf_tipica': vf, 'a_mA': iref * 1000, 'v_led': round(va, 3), 'i_mA': round(i * 1000, 2)}
res['leds'] = leds
res['leds_total_mA_4_encendidos'] = round(leds['verde']['i_mA'] * 2 + leds['amarillo']['i_mA'] + leds['rojo']['i_mA'], 1)
res['bandas'] = [{'leds': n, 'desde': math.ceil(n * 1024 / 5), 'hasta': math.ceil((n + 1) * 1024 / 5) - 1}
                 for n in range(5)]
res['bandas'][-1]['hasta'] = 1023
res['adc'] = {'paso_mV': round(VCC / 1024 * 1000, 3), 'conversion_us_uno': 13 / (16e6 / 128) * 1e6,
              'nota': '16 MHz / 128 = 125 kHz (wiring.c del núcleo AVR 1.8.8); 13 ciclos por conversión (hoja 23.4)'}

json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump({'perilla': curva_perilla, 'luz': curva_luz}, open(os.path.join(SAL, 'curvas.json'), 'w'), indent=1)

L = ['# Simulación DC de la ADC Explorer Board Rev. A (ngspice)', '',
     f'Paso del ADC: 5 V / 1024 = {res["adc"]["paso_mV"]} mV. ADC = floor(V x 1024 / 5), tope 1023.', '',
     '## Perilla (RV1 10k, cursor -> A0)', '', '| giro | V(A0) | ADC |', '|---|---|---|']
L += [f'| {p["giro"]:.2f} | {p["v"]:.3f} V | {p["adc"]} |' for p in curva_perilla]
L += ['', f'Thévenin máximo en A0 (cursor al medio): 10k/4 = {RPOT / 4:.0f} ohm.', '',
      '## Luz (+5V -> LDR1 -> A1 -> R1 10k -> GND)', '', '| LDR1 | V(A1) | ADC | Thévenin |', '|---|---|---|---|']
L += [f'| {p["r_ldr"] / 1e3:g} k | {p["v"]:.3f} V | {p["adc"]} | {p["thevenin_ohm"]} ohm |' for p in curva_luz]
L += ['', '## LED (pin en ALTO, 5 V ideales -> 330 -> LED; modelo genérico, aprox.)', '',
      '| LED | Vf típica | V LED | I |', '|---|---|---|---|']
L += [f'| {k} | {v["vf_tipica"]} V a {v["a_mA"]:g} mA | {v["v_led"]} V | {v["i_mA"]} mA |' for k, v in leds.items()]
L += ['', f'Los 4 encendidos: {res["leds_total_mA_4_encendidos"]} mA en total.', '',
      '## Bandas de 03_LedBar (raw x 5 / 1024)', '', '| LED encendidos | desde | hasta |', '|---|---|---|']
L += [f'| {b["leds"]} | {b["desde"]} | {b["hasta"]} |' for b in res['bandas']]
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
