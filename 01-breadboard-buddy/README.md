# 01 · Breadboard Buddy (Rev. A)

![Breadboard Buddy render](docs/render.png)

A tiny learning module that plugs straight into a breadboard: **3 LEDs (red, yellow, green), 2 push buttons and a
10 k trimmer**, all through-hole. Works with **3.3 V and 5 V** boards (Arduino Uno R3 / UNO R4, ESP32, Arduino UNO Q).
2 layers, 53 × 31 mm, FR-4 1.6 mm. Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** The design passes ERC and DRC and the firmware compiles, but the board has not
> been manufactured or tested. Before ordering, check the LED lead spacing (2.54 mm) on the LED datasheet drawing
> (the three LEDs are marked "NO VERIFICADO" in the BOM). If we reach 1,000 subscribers we'll order it and test it live.

## What's inside

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 10 project: schematic, PCB and the 3D models it uses (open `BreadboardBuddy.kicad_pro`) |
| `fabrication/` | Gerbers + drill file. `BreadboardBuddy_revA_gerbers.zip` is ready to upload to a PCB fab (we quoted it at JLCPCB) |
| `bom/` | Bill of materials with manufacturer part numbers and DigiKey part numbers |
| `firmware/` | Arduino sketch (traffic light demo) for Uno R3, UNO R4, UNO Q and ESP32 |
| `docs/` | Schematic as PDF and PNG, 3D render |

## Pinout (J1, 1×8, 2.54 mm)

| Pin | Signal | Uno R3 / UNO R4 / UNO Q | ESP32 DevKit |
|---|---|---|---|
| 1 | GND | GND | GND |
| 2 | VCC | 5V (R3, R4) / 3V3 (UNO Q) | 3V3 |
| 3 | LED_R | D9 | GPIO25 |
| 4 | LED_Y | D10 | GPIO26 |
| 5 | LED_G | D11 | GPIO27 |
| 6 | BTN1 | D2 | GPIO32 |
| 7 | BTN2 | D3 | GPIO33 |
| 8 | POT | A0 | GPIO34 (input only) |

LEDs turn on with HIGH (470 Ω to GND on the module). Buttons go to GND: use `INPUT_PULLUP` (pressed = LOW).

## LED current

I = (VCC − Vf) / R. With 470 Ω: red ≈ 6.6 mA at 5 V and ≈ 3.0 mA at 3.3 V — safe for the UNO R4 (8 mA per pin).

## Firmware

`firmware/BreadboardBuddy/BreadboardBuddy.ino`: BTN1 changes the mode (traffic light → blink → chaser), BTN2 pauses,
the trimmer sets the speed (100 ms to 2 s per step). Open it in the Arduino IDE and pick your board.
Note: the generic ESP32 board does **not** define `LED_BUILTIN`, so the sketch doesn't use it.

## Datasheets

Not included (they belong to the manufacturers). Search the part numbers in the BOM on the manufacturer's site or on
DigiKey: Kingbright WP7113ID / WP7113YD / WP7113GD, Omron B3F-1000, Bourns 3296W-1-103LF, Sullins PRPC008SAAN-RC.

## License

- Hardware (`kicad/`, `fabrication/`, `bom/`, `docs/`): **CERN-OHL-P-2.0** (see `LICENSE` at the root of this repository).
- Firmware (`firmware/`): **MIT** (see `firmware/LICENSE`).

You can build it, change it and even sell it; please credit **Electronic101Lab**.

---

## En español

Módulo didáctico que se enchufa en la protoboard: 3 LED, 2 pulsadores y un trimmer de 10 k, todo through-hole;
funciona con placas de 3,3 V y 5 V. En `kicad/` está el proyecto de KiCad 10, en `fabrication/` los Gerber listos
para fabricar (el .zip se sube tal cual a JLCPCB u otro fabricante), en `bom/` la lista de partes con los números de
DigiKey y en `firmware/` el código de Arduino/ESP32.

**Ojo: es la Rev. A y todavía no se fabricó ni se probó.** Pasa ERC y DRC y el código compila, pero antes de pedirla
revisa la separación de las patas de los LED (2,54 mm) en el plano del fabricante. Si llegamos a 1.000 suscriptores,
la pedimos y la probamos en vivo.

Licencia: hardware CERN-OHL-P-2.0 y código MIT. Puedes armarlo, modificarlo y venderlo; menciona a Electronic101Lab.
