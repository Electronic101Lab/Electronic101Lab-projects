"""Simulación de la H-Bridge Motor Board Rev. A (ngspice, la ngspice.dll de KiCad 10).

Puente H = 4 interruptores (modelo SW de ngspice) con la resistencia de la hoja del DRV8833 (TI SLVSAR1E Rev. E, 6.5,
VM = 5 V, 500 mA, 25 °C): lado alto 0,200 ohm, lado bajo 0,160 ohm (HS + LS = 0,360 ohm). Cada interruptor lleva su
diodo de cuerpo (modelo genérico, SUPUESTO). VM = 5 V ideal.
Motor Adafruit 711 (página del producto: 6,0 V nominal, sin carga 70 mA máx. y 9100 rpm, bloqueado 500 mA máx.):
  R = 6 V / 0,5 A = 12 ohm (el mismo valor de los episodios 07 y 12); L = 1 mH (SUPUESTO, como en el episodio 12);
  k = (6 V - 0,07 A x 12 ohm) / (9100 rpm en rad/s) = 5,41 mV/(rad/s) (= N·m/A);
  fricción = k x 0,07 A = 0,38 mN·m (toda la corriente sin carga se toma como fricción);
  inercia del rotor J = 1,0e-7 kg·m² (SUPUESTO: no está en la página; cambia los tiempos absolutos, no la proporción
  entre frenar y dejar girar, que solo depende de k, R y la fricción).
Mecánica como circuito: nodo w = velocidad (rad/s), condensador J, fuente de par k·i, fricción tanh.
Casos:
  arranque     FORWARD desde 0 (corriente de arranque, velocidad final)
  coast/brake  FORWARD hasta régimen y después COAST o BRAKE: tiempo hasta el 10 % de la velocidad, corriente de frenado
  inversion    FORWARD a régimen y REVERSE de golpe (corriente pico) contra frenar 150 ms y después REVERSE
  corto        los dos interruptores del MISMO lado cerrados (lo que el DRV8833 nunca deja pasar): corriente de VM
  pwm50        50 % a 490 Hz (analogWrite 127/128) con decaimiento lento (FORWARD/BRAKE) y rápido (FORWARD/COAST)
Salida: resultados/resultados.json, resultados/curvas.json, resultados/informe_simulacion.md
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)

VM = 5.0
R_HS, R_LS = 0.200, 0.160
RM, LM = 12.0, 1e-3
W_NL = 9100 * 2 * math.pi / 60
K = (6.0 - 0.07 * RM) / W_NL
TF = K * 0.07
J = 1.0e-7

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
        raise RuntimeError('sin vector ' + nombre + '\n' + '\n'.join(salida[-30:]))
    return [p.contents.realdata[i] for i in range(p.contents.length)]


# estados del puente: (HS1, LS1, HS2, LS2) encendidos
ESTADOS = {'FORWARD': (1, 0, 0, 1), 'REVERSE': (0, 1, 1, 0), 'BRAKE': (0, 1, 0, 1), 'COAST': (0, 0, 0, 0)}


def pwl(tramos, idx):
    """tramos [(t0, estado)] -> PWL de la compuerta idx (0..3), flancos de 1 us"""
    pts, prev = [], None
    for t0, est in tramos:
        v = 1.0 * ESTADOS[est][idx]
        if prev is None:
            pts.append((0.0, v))
        elif v != prev:
            pts += [(t0, prev), (t0 + 1e-6, v)]
        prev = v
    return 'PWL(' + ' '.join(f'{t:.7e} {v}' for t, v in pts) + ')'


def puente(gates):
    return [f'VM vm 0 {VM}',
            f'VG1 g1 0 {gates[0]}', f'VG2 g2 0 {gates[1]}', f'VG3 g3 0 {gates[2]}', f'VG4 g4 0 {gates[3]}',
            'S1 vm out1 g1 0 SWH', 'S2 out1 0 g2 0 SWL', 'S3 vm out2 g3 0 SWH', 'S4 out2 0 g4 0 SWL',
            'DB1 out1 vm DBODY', 'DB2 0 out1 DBODY', 'DB3 out2 vm DBODY', 'DB4 0 out2 DBODY',
            f'.model SWH SW(Ron={R_HS} Roff=1e8 Vt=0.5 Vh=0.1)',
            f'.model SWL SW(Ron={R_LS} Roff=1e8 Vt=0.5 Vh=0.1)',
            '.model DBODY D(IS=1e-12 N=1.4 RS=0.05)']


def motor(w0=0.0):
    return ['VIM out1 m1 0', f'RM m1 ma {RM}', f'LM ma mb {LM}', f'BEMF mb out2 V={K:.6e}*V(w)',
            f'CJ w 0 {J:.3e} IC={w0}', f'BT 0 w I={K:.6e}*I(VIM)', f'BF w 0 I={TF:.6e}*tanh(V(w)/2)']


def correr(lineas, analisis):
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    todo = ['* H-Bridge Motor Board'] + lineas + [analisis, '.end']
    arr = (ctypes.c_char_p * (len(todo) + 1))(*[x.encode() for x in todo], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')


def tran(tramos, fin, paso=20e-6):
    g = [pwl(tramos, k) for k in range(4)]
    correr(puente(g) + motor(), f'.tran {paso} {fin} 0 {paso} uic')
    t, i, w = vec('time'), vec('vim#branch'), vec('v(w)')
    ivm = [-x for x in vec('vm#branch')]
    return t, i, w, ivm


def rpm(w):
    return w * 60 / (2 * math.pi)


def muestrear(t, *ys, dt=1e-3):
    out, k = [[] for _ in range(len(ys) + 1)], 0
    x = 0.0
    while x <= t[-1]:
        while k < len(t) - 2 and t[k + 1] < x:
            k += 1
        out[0].append(round(x, 4))
        for j, y in enumerate(ys):
            out[j + 1].append(round(y[k], 5))
        x += dt
    return out


res = {'parametros': {'VM': VM, 'R_HS': R_HS, 'R_LS': R_LS, 'RM': RM, 'LM': LM, 'k': round(K, 6), 'friccion_Nm': round(TF, 7),
                      'J': J, 'w_sin_carga_6V_rpm': 9100}}
curvas = {}

# ---------------------------------------------------------------- arranque
T_ON = 0.4
t, i, w, _ = tran([(0, 'FORWARD')], T_ON)
res['arranque'] = {'pico_mA': round(max(i) * 1000, 1), 'final_mA': round(i[-1] * 1000, 1), 'final_rpm': round(rpm(w[-1])),
                   'tau_ms': round(1000 * next(tt for tt, ww in zip(t, w) if ww >= 0.632 * w[-1]), 1)}
W_SS = w[-1]

# ---------------------------------------------------------------- coast contra brake
def parada(estado):
    t, i, w, _ = tran([(0, 'FORWARD'), (T_ON, estado)], T_ON + 0.5)
    k0 = next(k for k, tt in enumerate(t) if tt >= T_ON)
    t10 = next((tt for tt, ww in zip(t[k0:], w[k0:]) if ww <= 0.1 * w[k0]), None)
    t0 = next((tt for tt, ww in zip(t[k0:], w[k0:]) if ww <= 0.01 * w[k0]), None)
    imin = min(i[k0:])
    m = muestrear(t, [rpm(x) for x in w], [x * 1000 for x in i], dt=1e-3)
    curvas[estado.lower()] = {'t_s': m[0], 'rpm': m[1], 'mA': m[2]}
    return {'t_10pc_ms': round((t10 - T_ON) * 1000, 1) if t10 else None,
            't_1pc_ms': round((t0 - T_ON) * 1000, 1) if t0 else None,
            'corriente_min_mA': round(imin * 1000, 1), 'rpm_inicio': round(rpm(w[k0]))}


res['coast'] = parada('COAST')
res['brake'] = parada('BRAKE')
res['proporcion_coast_brake_10pc'] = round(res['coast']['t_10pc_ms'] / res['brake']['t_10pc_ms'], 1)

# ---------------------------------------------------------------- inversión de golpe contra frenar primero
t, i, w, ivm = tran([(0, 'FORWARD'), (T_ON, 'REVERSE')], T_ON + 0.4)
k0 = next(k for k, tt in enumerate(t) if tt >= T_ON)
res['inversion_golpe'] = {'pico_mA': round(min(i[k0:]) * 1000, 1), 'rpm_final': round(rpm(w[-1]))}
m = muestrear(t, [rpm(x) for x in w], [x * 1000 for x in i], dt=1e-3)
curvas['golpe'] = {'t_s': m[0], 'rpm': m[1], 'mA': m[2]}
t, i, w, ivm = tran([(0, 'FORWARD'), (T_ON, 'BRAKE'), (T_ON + 0.15, 'REVERSE')], T_ON + 0.55)
k1 = next(k for k, tt in enumerate(t) if tt >= T_ON + 0.15)
res['inversion_segura'] = {'freno_ms': 150, 'rpm_al_invertir': round(rpm(w[k1])), 'pico_mA': round(min(i[k1:]) * 1000, 1)}
m = muestrear(t, [rpm(x) for x in w], [x * 1000 for x in i], dt=1e-3)
curvas['segura'] = {'t_s': m[0], 'rpm': m[1], 'mA': m[2]}

# ---------------------------------------------------------------- corto: los dos del mismo lado
correr(puente(['1', '1', '0', '0']) + motor(), '.op')
res['corto'] = {'A': round(-vec('vm#branch')[0], 2), 'formula': f'{VM} V / ({R_HS} + {R_LS}) ohm',
                'iocp_hoja_A': [2.0, 3.3], 'tdeg_us': 4, 'tdead_ns': 450}

# ---------------------------------------------------------------- PWM 50 % a 490 Hz: lento contra rápido
T = 1 / 490.2
ton = T * 128 / 255
for nombre, apagado in (('lento', 'BRAKE'), ('rapido', 'COAST')):
    tramos, x = [], 0.0
    while x < 0.6:
        tramos += [(x, 'FORWARD'), (x + ton, apagado)]
        x += T
    t, i, w, ivm = tran(tramos, 0.6, 5e-6)
    k0 = next(k for k, tt in enumerate(t) if tt >= 0.6 - 10 * T)
    dt = [t[k + 1] - t[k] for k in range(k0, len(t) - 1)]
    prom = lambda y: sum(d * (y[k0 + j] + y[k0 + j + 1]) / 2 for j, d in enumerate(dt)) / sum(dt)
    res['pwm50_' + nombre] = {'rpm_prom': round(rpm(prom(w))), 'mA_prom_motor': round(prom(i) * 1000, 1),
                              'mA_min': round(min(i[k0:]) * 1000, 1), 'mA_max': round(max(i[k0:]) * 1000, 1),
                              'mA_prom_fuente': round(prom(ivm) * 1000, 1)}
    kk = next(k for k, tt in enumerate(t) if tt >= 0.6 - 3 * T)
    curvas['pwm_' + nombre] = {'t_ms': [round((tt - t[kk]) * 1000, 4) for tt in t[kk::4]],
                               'mA': [round(x * 1000, 2) for x in i[kk::4]]}

json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump(curvas, open(os.path.join(SAL, 'curvas.json'), 'w', encoding='utf-8'))
md = ['# Simulación H-Bridge Motor Board (ngspice)', '',
      'Interruptores con la RDS(on) de la hoja del DRV8833 (Rev. E, VM 5 V, 500 mA, 25 °C); motor Adafruit 711 con R y k de '
      'su página; L = 1 mH y J = 1e-7 kg·m² son SUPUESTOS. VM = 5 V ideal.', '',
      '```', json.dumps(res, ensure_ascii=False, indent=1), '```']
open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print(json.dumps(res, ensure_ascii=False, indent=1))
