"""SimulaciÃ³n de la Debounce Counter Board Rev. A (ngspice, la ngspice.dll de KiCad 10) + la lÃ³gica EXACTA de los sketches.

El rebote es un MODELO (no una mediciÃ³n: la placa no estÃ¡ fabricada): tres toques cuyos rebotes caben dentro de los 5 ms
mÃ¡ximos de la hoja de Omron B3F ("Bounce time 5 ms max."); los tiempos se redondean a 4 us (resoluciÃ³n de micros() en
un UNO a 16 MHz). El contacto se modela como un interruptor de 0,1 ohm cerrado (contact resistance 100 mohm max., misma
hoja) y 1 Gohm abierto.
Circuitos (iguales al esquemÃ¡tico 07_KiCad/DebounceCounter_CounterBoard_revA_KiCad):
  RAW (D2): pull-up interno 35 k (hoja ATmega328P: 20-50 k) + 10 pF de entrada; SW1 a GND.
  RC (D3):  +5V - R1 10k - nodo A - SW2 - GND; nodo A - R2 1k - D3; C1 10 uF de D3 a GND (+ 10 pF del pin).
Entrada digital: umbrales de la hoja ATmega328P a 5 V: LOW por debajo de 0,3 VCC = 1,5 V, HIGH por encima de 0,6 VCC =
3,0 V (peor caso; entre los dos el pin tiene histÃ©resis/Schmitt). Un flanco de bajada = pasa de "HIGH" a por debajo de 1,5 V.
QuÃ© sale:
  01_RawCounter: interrupciÃ³n FALLING en D2 -> cuentas por toque y micros() de cada flanco.
  02_RCFilter: interrupciÃ³n FALLING en D3 -> cuentas por toque, retardo hasta LOW y vuelta a HIGH.
  03_SoftwareDebounce: digitalRead(D2) en cada vuelta de loop (cada 20 us en el modelo) + millis() entero + 20 ms.
Salida: resultados/resultados.json, resultados/curvas.json, resultados/informe_simulacion.md
Uso: .venv\\Scripts\\python.exe simular.py
"""
import ctypes, json, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DLL = 'C:/Users/Administrator/AppData/Local/Programs/KiCad/10.0/bin/ngspice.dll'
SAL = os.path.join(AQUI, 'resultados'); os.makedirs(SAL, exist_ok=True)
VCC, VIL, VIH = 5.0, 1.5, 3.0

# ------------------------------------------------------------------ modelo de rebote (us desde el primer contacto)
# cada toque: lista de instantes en que el contacto CAMBIA al apretar (cerrado, abierto, cerrado...) y al soltar
# (abierto, cerrado, abierto...). Todo dentro de 5 ms.
TOQUES = [
    {"t0": 0.100, "apretar": [0, 120, 212, 400, 588], "soltar": [0, 300, 420]},           # 3 + 1 bajadas
    {"t0": 0.500, "apretar": [0, 96, 180, 352, 716], "soltar": [0]},                      # 3 bajadas, suelta limpio
    {"t0": 0.900, "apretar": [0, 64, 148, 300, 452, 640, 1104], "soltar": [0]},
]
SUELTA = 0.150          # se suelta 150 ms despuÃ©s del primer contacto
FIN = 1.40


def eventos():
    """lista ordenada (t_s, cerrado) de todos los cambios del contacto"""
    ev = []
    for tq in TOQUES:
        for k, us in enumerate(tq["apretar"]):
            ev.append((tq["t0"] + us * 1e-6, k % 2 == 0))
        for k, us in enumerate(tq["soltar"]):
            ev.append((tq["t0"] + SUELTA + us * 1e-6, k % 2 == 1))
    return sorted(ev)


EV = eventos()
for tq in TOQUES:
    assert max(tq["apretar"]) <= 5000 and max(tq["soltar"]) <= 5000
    assert all(us % 4 == 0 for us in tq["apretar"] + tq["soltar"])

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


def pwl_control():
    """tensiÃ³n de control del interruptor: 1 V cerrado, 0 V abierto, flancos de 50 ns"""
    pts, nivel = [(0.0, 0.0)], 0.0
    for t, cerrado in EV:
        nuevo = 1.0 if cerrado else 0.0
        pts += [(t, nivel), (t + 50e-9, nuevo)]
        nivel = nuevo
    pts.append((FIN, nivel))
    return ' '.join(f'{t:.9g} {v:g}' for t, v in pts)


def correr():
    lineas = ['* Debounce Counter Board - raw and RC button',
              'VDD vdd 0 DC 5',
              f'VCTL ctl 0 PWL({pwl_control()})',
              '.model CONTACTO SW(Vt=0.5 Vh=0.1 Ron=0.1 Roff=1G)',
              '* RAW: pull-up interno + SW1',
              'RPU vdd raw 35k',
              'CPIN1 raw 0 10p',
              'S1 raw 0 ctl 0 CONTACTO',
              '* RC: R1, SW2, R2, C1',
              'R1 vdd a 10k',
              'S2 a 0 ctl 0 CONTACTO',
              'R2 a rc 1k',
              'C1 rc 0 10u IC=5',
              'CPIN2 rc 0 10p',
              f'.tran 2u {FIN} 0 4u uic',
              '.end']
    ng.ngSpice_Command(b'destroy all')
    ng.ngSpice_Command(b'remcirc')
    arr = (ctypes.c_char_p * (len(lineas) + 1))(*[x.encode() for x in lineas], None)
    ng.ngSpice_Circ(arr)
    ng.ngSpice_Command(b'run')
    return vec('time'), vec('v(raw)'), vec('v(rc)')


def flancos_bajada(t, v):
    """flancos que verÃ­a la interrupciÃ³n FALLING: de HIGH (>3 V) a LOW (<1.5 V); instante del cruce de 1,5 V"""
    out, alto = [], v[0] > VIH
    for i in range(1, len(t)):
        if alto and v[i] < VIL:
            a, b = v[i - 1], v[i]
            out.append(t[i - 1] + (t[i] - t[i - 1]) * (VIL - a) / (b - a) if a != b else t[i])
            alto = False
        elif not alto and v[i] > VIH:
            alto = True
    return out


def cruces_subida(t, v):
    out, alto = [], v[0] > VIH
    for i in range(1, len(t)):
        if alto and v[i] < VIL:
            alto = False
        elif not alto and v[i] > VIH:
            a, b = v[i - 1], v[i]
            out.append(t[i - 1] + (t[i] - t[i - 1]) * (VIH - a) / (b - a) if a != b else t[i])
            alto = True
    return out


def micros(x):
    return int(x * 1e6) // 4 * 4                 # resoluciÃ³n de 4 us


def por_toque(flancos):
    """agrupa como 01_RawCounter: 200 ms sin flancos = se terminÃ³ el toque"""
    grupos = []
    for x in flancos:
        if grupos and x - grupos[-1][-1] <= 0.200:
            grupos[-1].append(x)
        else:
            grupos.append([x])
    return grupos


def software_debounce(t, v, paso=20e-6, debounce_ms=20):
    """03_SoftwareDebounce: digitalRead cada `paso` s; millis() entero; lectura binaria con histÃ©resis"""
    last_reading = stable = 1
    last_change = 0
    count = raw_edges = 0
    nivel, j = 1, 0
    cuentas = []
    x = 0.0
    while x < FIN:
        while j + 1 < len(t) and t[j + 1] <= x:
            j += 1
        vv = v[j]
        if nivel == 1 and vv < VIL:
            nivel = 0
        elif nivel == 0 and vv > VIH:
            nivel = 1
        ms = int(x * 1000)
        if nivel != last_reading:
            if nivel == 0:
                raw_edges += 1
            last_reading = nivel
            last_change = ms
        if ms - last_change >= debounce_ms and nivel != stable:
            stable = nivel
            if stable == 0:
                count += 1
                cuentas.append({"t": round(x, 4), "count": count, "raw_edges": raw_edges})
        x += paso
    return cuentas, raw_edges


def recortar(t, v, a, b, n=600):
    sel = [(x, y) for x, y in zip(t, v) if a <= x <= b]
    if len(sel) > n:
        k = len(sel) / n
        sel = [sel[int(i * k)] for i in range(n)]
    return [[round((x - a) * 1e3, 4), round(y, 3)] for x, y in sel]


def main():
    t, vraw, vrc = correr()
    raw = flancos_bajada(t, vraw)
    rc = flancos_bajada(t, vrc)
    rc_sube = cruces_subida(t, vrc)
    g_raw, g_rc = por_toque(raw), por_toque(rc)
    sw, sw_raw = software_debounce(t, vraw)
    toques = []
    total = 0
    for k, tq in enumerate(TOQUES):
        gr = [x for x in raw if tq["t0"] - 1e-4 <= x < tq["t0"] + 0.35]
        total += len(gr)
        st = [micros(x) for x in gr]
        prc = [x for x in rc if tq["t0"] - 1e-4 <= x < tq["t0"] + 0.35]
        sube = [x for x in rc_sube if tq["t0"] + SUELTA <= x < tq["t0"] + 0.39]
        toques.append({
            "toque": k + 1,
            "raw_cuentas": len(gr),
            "raw_cuentas_apretar": len([x for x in gr if x < tq["t0"] + 0.1]),
            "raw_micros_relativos": [s - st[0] for s in st],
            "raw_total_tras": total,
            "rc_cuentas": len(prc),
            "rc_retardo_ms": round((prc[0] - tq["t0"]) * 1e3, 2) if prc else None,
            "rc_vuelve_high_ms": round((sube[0] - tq["t0"] - SUELTA) * 1e3, 1) if sube else None,
            "rc_minimo_v_al_soltar": round(min(y for x, y in zip(t, vrc) if tq["t0"] + SUELTA <= x < tq["t0"] + SUELTA + 0.006), 3),
            "rebote_apretar_us": max(tq["apretar"]), "rebote_soltar_us": max(tq["soltar"]),
        })
    # cuÃ¡nto sube la lÃ­nea RC durante el hueco abierto mÃ¡s largo del rebote al apretar
    peor_subida = 0.0
    for tq in TOQUES:
        a = tq["t0"]
        sel = [y for x, y in zip(t, vrc) if a + 20e-6 <= x <= a + 0.006]
        peor_subida = max(peor_subida, max(sel) - min(sel[: max(1, len(sel) // 50)]) if sel else 0)
    res = {
        "modelo": "rebote modelado dentro de los 5 ms max de Omron B3F; NO medido",
        "umbrales_v": {"VIL": VIL, "VIH": VIH},
        "toques": toques,
        "raw_total": len(raw),
        "rc_total": len(rc),
        "software": {"debounce_ms": 20, "cuentas": sw, "flancos_crudos": sw_raw},
        "tau_ms": {"apretar": 1e3 * 1e3 * 10e-6, "soltar": 11e3 * 10e-6 * 1e3},
        "rc_teorico_ms": {"low": round(10 * math.log(5 / 1.5), 2), "high": round(110 * math.log(5 / 2), 1)},
        "corriente_descarga_ma": 5.0,
        "corriente_pullup_ma": 0.5,
    }
    a = TOQUES[0]["t0"]
    curvas = {
        "raw_toque1_3ms": recortar(t, vraw, a - 0.0005, a + 0.0030),
        "raw_toque1_suelta_3ms": recortar(t, vraw, a + SUELTA - 0.0005, a + SUELTA + 0.0030),
        "rc_toque1_3ms": recortar(t, vrc, a - 0.0005, a + 0.0030),
        "rc_toque1_300ms": recortar(t, vrc, a - 0.010, a + 0.300, 1200),
        "raw_toque1_300ms": recortar(t, vraw, a - 0.010, a + 0.300, 1200),
        "raw_todo": recortar(t, vraw, 0, FIN, 2400),
        "rc_todo": recortar(t, vrc, 0, FIN, 2400),
        "eventos": [[round(x, 6), c] for x, c in EV],
    }
    json.dump(res, open(os.path.join(SAL, 'resultados.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(curvas, open(os.path.join(SAL, 'curvas.json'), 'w', encoding='utf-8'))
    md = ['# SimulaciÃ³n Debounce Counter Board Rev. A (ngspice + lÃ³gica de los sketches)', '',
          'Rebote MODELADO dentro de los 5 ms mÃ¡ximos de la hoja Omron B3F (no medido: la placa no estÃ¡ fabricada).', '',
          '| Toque | RAW cuentas | micros() relativos | total RAW | RC cuentas | RC LOW tras (ms) | RC HIGH tras soltar (ms) |',
          '|---|---|---|---|---|---|---|']
    for q in toques:
        md.append(f"| {q['toque']} | {q['raw_cuentas']} | {' '.join(str(x) for x in q['raw_micros_relativos'])} | "
                  f"{q['raw_total_tras']} | {q['rc_cuentas']} | {q['rc_retardo_ms']} | {q['rc_vuelve_high_ms']} |")
    md += ['', f"03_SoftwareDebounce (20 ms): {len(sw)} cuentas; flancos crudos vistos {sw_raw}.",
           f"TeÃ³rico RC: LOW tras {res['rc_teorico_ms']['low']} ms, HIGH tras {res['rc_teorico_ms']['high']} ms."]
    open(os.path.join(SAL, 'informe_simulacion.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()

