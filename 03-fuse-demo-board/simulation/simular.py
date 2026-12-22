"""Simulación (ngspice, la ngspice.dll que trae KiCad 10) de la protección de la Fuse Demo Board Rev. A.

1. POLARIDAD: 12 V DC en J1 al derecho y al revés, carga de 20 ohm (unos 0,5 A), con tres opciones:
   sin protección, un Schottky 1N5819 en serie y el puente BR1 (Diotec ABS2, lo que trae la placa).
   Modelos de diodo AJUSTADOS a dos puntos de la hoja de datos (no son modelos del fabricante):
     ABS2   VF < 0,95 V a 0,4 A y < 1,1 V a 0,8 A por diodo (Diotec ABS2, versión 2025-12-05) -> valores MÁXIMOS
     1N5819 VF máx 0,34 V a 0,1 A y 0,6 V a 1,0 A (onsemi 1N5817-D rev. 11)
2. PTC RF1 (Bourns MF-RHT050) frente a un CORTO en J2, con modelo electro-térmico simplificado:
     R(T) = Rmin x (1 + ALFA x dT) + Rmin x exp((dT - DT_SW) / ANCHO)        (dT = T - 23 °C, nodo "th")
     Cth x d(dT)/dt = I^2 x R - dT / Rth
   Calibrado con la hoja (mfrht.pdf p.1): Rmin 0,48 ohm, Ihold 0,5 A (no dispara), Itrip 0,92 A (dispara),
   tiempo máximo de disparo 2,5 s a 2,5 A, Pd 0,9 W disparado (-> Rth = DT_SW / 0,9).
   Circuito: un adaptador pequeño de 12 V DC modelado como fuente ideal + 4 ohm internos (SUPUESTO, anotado),
   F1 (0,0613 ohm en frío, Littelfuse 218 1 A), los dos diodos de BR1, C1 470 uF, RF1 y la carga de J2:
   34 ohm (unos 0,3 A) y un corto de 0,1 ohm entre t_corto y t_quita.
3. Cálculos de la hoja (sin ngspice): disipación del L7805 (Rth j-a 50 °C/W) y de Q1 (RDS(on) 25 mohm a 5 V).
Salida: resultados/resultados.json (y informe_simulacion.md)
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VT = 0.025852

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
    return [p.contents.realdata[k] for k in range(p.contents.length)]


def correr(lineas, analisis, vectores):
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    lineas = lineas + [analisis, '.end']
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')
    return {v: vec(v) for v in vectores}


def ajustar_diodo(n, p1, p2):
    """(I1, V1), (I2, V2) de la hoja -> IS y RS con n fijo"""
    (i1, v1), (i2, v2) = p1, p2
    rs = ((v2 - v1) - n * VT * math.log(i2 / i1)) / (i2 - i1)
    is_ = i1 / math.exp((v1 - i1 * rs) / (n * VT))
    return is_, rs


N_ABS2, N_SK = 2.0, 1.1
IS_ABS2, RS_ABS2 = ajustar_diodo(N_ABS2, (0.4, 0.95), (0.8, 1.1))
IS_SK, RS_SK = ajustar_diodo(N_SK, (0.1, 0.34), (1.0, 0.6))
MODELOS = [f'.model DABS D(IS={IS_ABS2:.4e} N={N_ABS2} RS={RS_ABS2:.4f} BV=200 IBV=5e-6)',
           f'.model DSK D(IS={IS_SK:.4e} N={N_SK} RS={RS_SK:.4f} BV=40 IBV=1e-3)']
R_CARGA = 20.0


def polaridad():
    out = {"i_carga": 12.0 / R_CARGA}
    for v, clave in ((12.0, "fwd"), (-12.0, "rev")):
        base = [f'V1 a 0 DC {v}']
        casos = {
            "sin": base + [f'Rl a 0 {R_CARGA}'],
            "serie_1n5819": base + ['D1 a o DSK', f'Rl o 0 {R_CARGA}'],
            # puente: entrada a (J1-1) y 0 (J1-2), salida op/on
            "puente_abs2": base + ['D1 a op DABS', 'D2 0 op DABS', 'D3 on a DABS', 'D4 on 0 DABS', f'Rl op on {R_CARGA}'],
        }
        for k, lin in casos.items():
            r = correr(['* pol'] + MODELOS + lin, '.op', ['v(a)', 'v(o)', 'v(op)', 'v(on)'])
            if k == "sin":
                vo = r['v(a)'][0]
            elif k == "serie_1n5819":
                vo = r['v(o)'][0]
            else:
                vo = r['v(op)'][0] - r['v(on)'][0]
            i = vo / R_CARGA
            out.setdefault(k, {})[clave] = {"vout": round(vo, 3), "i": round(i, 4), "caida": round(abs(v) - vo, 3),
                                            "perdida_w": round(max(0.0, (abs(v) - vo) * i), 3)}
    return out


# ---------------------------------------------------------------- PTC
RMIN, ALFA, DT_SW, ANCHO = 0.48, 0.012, 100.0, 3.0
RTH = DT_SW / 0.9


def ptc_lineas(cth):
    return [f'.param rmin={RMIN} alfa={ALFA} dtsw={DT_SW} ancho={ANCHO}',
            f'Bptc p1 p2 I=v(p1,p2)/(rmin*(1+alfa*max(v(th),0))+rmin*exp(min((v(th)-dtsw)/ancho,40)))',
            f'Bcalor 0 th I=v(p1,p2)*v(p1,p2)/(rmin*(1+alfa*max(v(th),0))+rmin*exp(min((v(th)-dtsw)/ancho,40)))',
            f'Cth th 0 {cth} IC=0', f'Rth th 0 {RTH}']


def disparo(cth, i_prueba, tmax=60.0):
    """fuente de 30 V (Vmax) + R serie que da i_prueba con RF1 frío; devuelve (t de disparo o None, I final)"""
    rs = 30.0 / i_prueba - RMIN
    r = correr(['* trip', 'V1 a 0 DC 30', f'Rs a p1 {rs}', 'Vm p2 0 DC 0'] + ptc_lineas(cth),
               f'.tran 1m {tmax} 0 5m uic', ['time', 'i(vm)'])
    t, i = r['time'], r['i(vm)']
    i0 = i[1]
    for tt, ii in zip(t, i):
        if ii < 0.5 * i0:
            return tt, i[-1]
    return None, i[-1]


def calibrar():
    """Cth tal que el disparo a 2,5 A tarda 2,0 s (la hoja: máximo 2,5 s)"""
    a, b = 0.005, 1.0
    for _ in range(25):
        m = (a + b) / 2
        t, _ = disparo(m, 2.5, 10)
        if t is None or t > 2.0:
            b = m
        else:
            a = m
    return (a + b) / 2


R_ADAPT, R_F1 = 4.0, 0.0613
T_CORTO, T_QUITA, T_FIN = 2.0, 22.0, 50.0


def corto(cth):
    # adaptador entre s (J1-1, por Ra y F1) y gin (J1-2); el puente completo; GND de la placa = nodo 0
    lin = ['* corto J2', 'V1 s gin DC 12', f'Ra s f {R_ADAPT}', f'Rf1 f j1 {R_F1}',
           'D1 j1 bus DABS', 'D2 gin bus DABS', 'D3 0 j1 DABS', 'D4 0 gin DABS', 'Rfuga gin 0 1e7',
           'C1 bus 0 470u IC=10.2', 'Vm bus p1 DC 0', 'Rl p2 0 34',
           f'Sw p2 0 ctl 0 SCORTO', f'Vctl ctl 0 PWL(0 0 {T_CORTO - 1e-3} 0 {T_CORTO} 1 {T_QUITA - 1e-3} 1 {T_QUITA} 0)',
           '.model SCORTO SW(VT=0.5 VH=0.01 RON=0.1 ROFF=1e9)'] + MODELOS + ptc_lineas(cth)
    r = correr(lin, f'.tran 5m {T_FIN} 0 5m uic', ['time', 'i(vm)', 'v(th)', 'v(p1)', 'v(p2)'])
    t, i, th = r['time'], r['i(vm)'], r['v(th)']
    rr = [(p1 - p2) / ii if abs(ii) > 1e-6 else 0 for p1, p2, ii in zip(r['v(p1)'], r['v(p2)'], i)]
    # muestreo cada 0,1 s para el video
    ts, ii_, tc, rs_ = [], [], [], []
    k = 0
    for n in range(int(T_FIN * 10) + 1):
        tq = n / 10
        while k < len(t) - 1 and t[k + 1] <= tq:
            k += 1
        ts.append(round(tq, 2)); ii_.append(round(i[k], 4)); tc.append(round(23 + th[k], 1)); rs_.append(round(rr[k], 3))
    # estadísticas sobre la serie muestreada (los pasos crudos se amontonan en el instante del corto: el pico de
    # descarga de C1 de unos ms no es la corriente sostenida del corto)
    m = lambda a, b: [x for x, tt in zip(ii_, ts) if a <= tt < b]  # noqa: E731
    pico = max(m(T_CORTO + 0.05, T_CORTO + 0.5))
    t_disp = next((tt - T_CORTO for tt, x in zip(ts, ii_) if T_CORTO + 0.1 < tt < T_QUITA and x < 0.5 * pico), None)
    disparado = m(T_QUITA - 2, T_QUITA)
    antes = m(1.0, T_CORTO)
    despues = m(T_FIN - 1, T_FIN + 1)
    t_recupera = next((tt - T_QUITA for tt, x in zip(ts, ii_) if tt > T_QUITA and x > 0.98 * despues[-1]), None)
    return {"t": ts, "i": ii_, "temp": tc, "r": rs_, "t_corto": T_CORTO, "t_quita": T_QUITA,
            "i_normal": round(sum(antes) / len(antes), 3), "i_pico": round(pico, 2),
            "t_disparo": round(t_disp, 2) if t_disp else None,
            "i_disparado": round(sum(disparado) / len(disparado), 4),
            "temp_max": round(max(tc), 0), "t_recupera": round(t_recupera, 1) if t_recupera else None,
            "i_final": round(sum(despues) / len(despues), 3),
            "r_adaptador_supuesto": R_ADAPT}


FUSIBLE_218 = {
    "nombre": "1 A time-lag glass fuse (F1)",
    "fuente": "Littelfuse 218 series datasheet (rev. 08/26/20), opening times",
    "filas": [
        {"pct": 150, "min_s": 3600, "texto": "holds at least 60 min", "no_abre": True},
        {"pct": 210, "max_s": 120, "texto": "opens within 2 min"},
        {"pct": 275, "min_s": 0.6, "max_s": 10, "texto": "0.6 to 10 s"},
        {"pct": 400, "min_s": 0.15, "max_s": 3, "texto": "0.15 to 3 s"},
        {"pct": 1000, "min_s": 0.02, "max_s": 0.3, "texto": "20 to 300 ms"},
    ]}

if __name__ == "__main__":
    pol = polaridad()
    cth = calibrar()
    chequeo = {}
    for i_ in (0.5, 0.92, 2.5):
        t, ifin = disparo(cth, i_, 600 if i_ < 1 else 10)
        chequeo[str(i_)] = {"t_disparo": round(t, 2) if t else None, "i_final": round(ifin, 4)}
    cor = corto(cth)
    vbus = 12 - 2 * 0.95
    calc = {
        "l7805_120mA": {"vin": round(vbus, 2), "p_w": round((vbus - 5) * 0.12, 2),
                        "dT_ja": round((vbus - 5) * 0.12 * 50, 0), "nota": "Rth j-a 50 °C/W (ST L78 DS0422 tabla 2), VF ABS2 máx 0,95 V a 0,4 A"},
        "q1_0p5A": {"rds_on": 0.025, "p_w": round(0.5 ** 2 * 0.025, 4), "nota": "IRLZ44N RDS(on) máx 25 mohm a VGS 5 V"},
        "f1_caida_1A": round(1.0 * 0.0613, 3),
    }
    res = {"polaridad": pol, "ptc_modelo": {"rmin": RMIN, "alfa": ALFA, "dt_sw": DT_SW, "ancho": ANCHO, "rth": round(RTH, 1),
                                           "cth": round(cth, 5), "chequeo": chequeo},
           "ptc_corto": cor, "fusible_tabla": FUSIBLE_218, "calculos": calc,
           "diodos": {"ABS2": {"IS": IS_ABS2, "N": N_ABS2, "RS": RS_ABS2}, "1N5819": {"IS": IS_SK, "N": N_SK, "RS": RS_SK}}}
    json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    r = {k: v for k, v in cor.items() if k not in ("t", "i", "temp", "r")}
    md = ["# Simulación de la protección (ngspice)", "", "## Polaridad (carga 20 ohm)", "",
          "| caso | al derecho: V carga / caída / pérdida | al revés: V carga |", "|---|---|---|"]
    for k in ("sin", "serie_1n5819", "puente_abs2"):
        a, b = pol[k]["fwd"], pol[k]["rev"]
        md.append(f"| {k} | {a['vout']} V / {a['caida']} V / {a['perdida_w']} W | {b['vout']} V |")
    md += ["", "## PTC RF1 (modelo calibrado)", "", f"Cth = {cth:.4f} J/K, Rth = {RTH:.0f} K/W", "",
           f"Chequeo: {json.dumps(chequeo)}", "", f"Corto en J2: {json.dumps(r, ensure_ascii=False)}", "",
           f"Cálculos: {json.dumps(calc, ensure_ascii=False)}"]
    open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write("\n".join(md))
    print("\n".join(md))

