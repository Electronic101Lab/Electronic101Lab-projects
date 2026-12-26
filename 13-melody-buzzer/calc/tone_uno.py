"""Frecuencias REALES que produce tone() en un Arduino UNO (ATmega328P a 16 MHz), copiando la cuenta entera de
Tone.cpp del núcleo Arduino AVR 1.8.8 (Timer2, modo CTC, el pin cambia en cada interrupción):
    ocr = F_CPU / f / 2 / prescaler - 1   (división entera, el primer prescaler con ocr <= 255;
                                           Timer2: 1, 8, 32, 64, 128, 256, 1024)
    f_real = F_CPU / (2 * prescaler * (ocr + 1))
También la nota de cada frecuencia en temperamento igual (A4 = 440 Hz) y los tiempos de la melodía de 02_TwinkleMelody.
Escribe resultados.json. Uso: .venv\\Scripts\\python.exe tone_uno.py"""
import json
import math
from pathlib import Path

F_CPU = 16_000_000
PRE_T2 = (1, 8, 32, 64, 128, 256, 1024)
AQUI = Path(__file__).resolve().parent


def tone_real(f: int) -> dict:
    for p in PRE_T2:
        ocr = F_CPU // f // 2 // p - 1
        if ocr <= 255:
            return {"pedida": f, "prescaler": p, "ocr": ocr, "real": F_CPU / (2 * p * (ocr + 1))}
    raise ValueError(f)


def nota_hz(nombre: str, octava: int) -> float:
    n = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"].index(nombre)
    return 440.0 * 2 ** ((n - 9) / 12 + (octava - 4))


ESCALA = [("C", 5), ("D", 5), ("E", 5), ("F", 5), ("G", 5), ("A", 5), ("B", 5), ("C", 6)]
FW = [523, 587, 659, 698, 784, 880, 988, 1047]          # 01_NoteScale SCALE_HZ
MELODIA = [523, 523, 784, 784, 880, 880, 784, 698, 698, 659, 659, 587, 587, 523]   # 02_TwinkleMelody
BEATS = [1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2]
BEAT_MS = 400

if __name__ == "__main__":
    escala = []
    for (n, o), f in zip(ESCALA, FW):
        r = tone_real(f)
        exacta = nota_hz(n, o)
        r.update({"nota": f"{n}{o}", "exacta": round(exacta, 2), "real": round(r["real"], 2),
                  "error_cents": round(1200 * math.log2(r["real"] / exacta), 1),
                  "onda_us": 1_000_000 // f, "medio_us": 1_000_000 // f // 2})   # como lo imprime 01_NoteScale (enteros)
        escala.append(r)
    a4 = tone_real(440)
    eventos, t = [], 0
    for f, b in zip(MELODIA, BEATS):
        largo = b * BEAT_MS
        suena = largo * 9 // 10
        eventos.append({"t_ms": t, "hz": f, "real": round(tone_real(f)["real"], 2), "suena_ms": suena, "largo_ms": largo})
        t += largo
    res = {"fuente": "Tone.cpp, Arduino AVR core 1.8.8 (arduino:avr), Timer2, F_CPU 16 MHz",
           "a4": {**a4, "real": round(a4["real"], 2)}, "escala": escala,
           "melodia": {"eventos": eventos, "total_ms": t, "notas": len(MELODIA), "distintas": len(set(MELODIA))},
           "minimo_hz": round(F_CPU / (2 * 1024 * 256), 1), "semitono": round(2 ** (1 / 12), 4)}
    (AQUI / "resultados.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for e in escala:
        print(e)
    print("A4", res["a4"], "total melodía", t, "ms", "mínimo", res["minimo_hz"])
