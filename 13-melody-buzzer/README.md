# 13 · Melodies with a Buzzer: the Melody Buzzer Board (Rev. A)

![Melody Buzzer Board render](docs/render.png)

The project from our video **"How to Play Melodies with a Buzzer and Arduino: tone(), Notes and Frequency ($8.63)"**.
An Arduino UNO plays a melody with `tone()` on a **passive** buzzer (Same Sky CEM-1206S, no oscillator inside) and the
same melody on an **active** buzzer (Same Sky CMI-1295-05TH, with its own oscillator), so you can hear why an active
buzzer can't play a tune. You see how a **frequency becomes a note**, how `tone()` makes a square wave with Timer2 (and
why the frequency gets rounded by a few cents), why each buzzer needs a **transistor** and a **flyback diode**, and how
to write a melody as **two lists**.

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. Arduino UNO | J1: 1 = 5V, 2 = D2 (START), 3 = GND · J2: 1 = D7 (ACTIVE), 2 = D8 (PASSIVE, `tone()`), 3 = D9 (NOTE LED) | J1, J2 |
| B. Passive buzzer (tone) | D8 → R1 1 k → base of Q1 (PN2222A); R3 10 k base pull-down; BZ1 from +5 V to the collector; D1 1N4007 across BZ1 | Q1, R1, R3, D1, BZ1 |
| C. Active buzzer (fixed pitch) | the same with D7, R2, R4, Q2, D2 and BZ2 | Q2, R2, R4, D2, BZ2 |
| D. Start + note LED | SW1 from D2 to GND (`INPUT_PULLUP`, pressed = LOW); D9 → R5 330 Ω → red LED D3 | SW1, R5, D3 |

No pin carries buzzer current: each pin gives 4.3 mA (a transistor base) or 9.4 mA (the LED). Both buzzers run from
the UNO's 5 V (45 mA + 30 mA at most).

64 × 44 mm, 2 layers, FR-4 1.6 mm, 1 oz, black mask, all through-hole (easy to hand-solder), 0.8 mm power traces.
Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 15 3D models present, and
> all three sketches compile for the Arduino UNO R3 with all warnings on and **0 warnings**
> (`firmware/compile_output/`). The board has not been manufactured or measured. The sound in the video is synthesized
> from the exact frequencies and timing of the code (`calc/`).

## The numbers

- `tone()` on the UNO (Arduino AVR core 1.8.8, `Tone.cpp`): Timer2 in CTC mode toggles the pin;
  `ocr = F_CPU / f / 2 / prescaler − 1` (integer math), `f_real = 16 MHz / (2 × prescaler × (ocr + 1))`.
  Ask for 440 Hz and you get **440.14 Hz**. `calc/tone_uno.py` computes the whole scale (`calc/resultados.json`):

![What tone() really plays](docs/tone_real_frequencies.png)

- C major scale, octave 5: 523, 587, 659, 698, 784, 880, 988, 1047 Hz. The worst note is D5 = 589.62 Hz, **+6.7 cents**
  (a cent is 1/100 of a semitone). Lowest possible tone ≈ 31 Hz.
- One wave at 523 Hz = 1,000,000 / 523 = 1912 µs, so the pin flips every 956 µs.
- CEM-1206S (Same Sky): magnetic transducer, externally driven, 5 V rated (3–8 V), 45 mA mean max, 2.4 kHz rated.
- CMI-1295-05TH (Same Sky): magnetic indicator, internally driven, 5 V, 30 mA, 2.4 kHz, 85 dB at 10 cm.
- Base current: (5 − 0.7) V / 1 kΩ = 4.3 mA. ATmega328P pin: 20 mA test condition, 40 mA absolute max.
- `tone()` limits (Arduino reference): one tone at a time; it uses Timer2, so PWM on pins 3 and 11 stops while it plays.

## Firmware (`firmware/`, MIT)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_NoteScale` | The C major scale C5..C6 on D8; prints each note, its frequency, one wave and how often the pin flips | 3,988 bytes (12%) |
| `02_TwinkleMelody` | Press the button: "Twinkle Twinkle Little Star" (traditional, public domain) on the passive buzzer; the LED lights with every note | 4,068 bytes (12%) |
| `03_ActiveVsPassive` | The same melody on the passive buzzer (`tone()`) and then on the active one (only ON/OFF): rhythm, no tune | 4,272 bytes (13%) |

A melody is two lists: the note (frequency) and its length (beats). Each note sounds for 90 % of its beat; the last
10 % is silence, so two equal notes in a row are heard as two notes.

## Files

- `kicad/` — schematic, PCB, project, netlist, STEP, ERC/DRC reports, the channel logo footprint (`e101.pretty`).
- `fabrication/` — Gerbers + drill (`BuzzerBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm, 1 oz, black mask, lead-free HASL).
- `bom/` — parts list with DigiKey part numbers and prices (`costo.json`).
- `docs/` — schematic PDF, assembly drawing, renders, wiring, the tone() frequency table.
- `calc/` — the `tone()` frequency calculator.

## Cost (DigiKey, USD, quantity 1, December 2026; shipping and taxes not included)

Parts for one board **$4.63** (the active buzzer is the most expensive part, $1.39; the passive one $0.85) + 5 bare
PCBs at JLCPCB **$4.00** (their online price for 2-layer boards up to 100 × 100 mm) = **$8.63**. Plus an Arduino UNO.
Nothing was ordered for the video.

## To do before you order

- Check the CMI-1295-05TH footprint (7.6 mm pin pitch, the same `Buzzer_12x9.5RM7.6` as the CEM-1206S) against Same
  Sky's drawing.
- After building: measure the real frequency on D8 and compare it with `calc/resultados.json`.
