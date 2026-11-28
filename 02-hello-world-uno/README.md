# 02 · Hello World with Arduino Uno + Breadboard Buddy

Episode 2 of Electronic101Lab. Episode 1 designed the Breadboard Buddy ([01-breadboard-buddy](../01-breadboard-buddy/),
video: https://www.youtube.com/watch?v=r4CQSQxiRww). Here an Arduino Uno R3 drives its three LEDs.

> **Status:** the code is real and compiles; the board (Rev. A) is not built yet. The video shows a simulation of the
> LEDs using the exact timing of this code.

![wiring](docs/wiring.png)

## Wiring (Breadboard Buddy J1 -> Arduino Uno R3)
| J1 pin | Signal | Uno pin |
|---|---|---|
| 1 | GND | GND |
| 2 | VCC | 5V |
| 3 | LED_R | D9 (PWM) |
| 4 | LED_Y | D10 (PWM) |
| 5 | LED_G | D11 (PWM) |
| 6-8 | BTN1, BTN2, POT | not used in this episode |

Each LED already has its own 470 ohm resistor to GND on the Buddy, so HIGH = on (red LED: (5 - 1.9) / 470 = 6.6 mA).
No Buddy? Three LEDs with a 470 ohm resistor each on a breadboard work the same.

## Sketches (`firmware/`)
| Sketch | What it does | Flash (Uno) |
|---|---|---|
| 01_Blink | red LED on 1 s / off 1 s | 924 bytes |
| 02_Chaser | red -> yellow -> green, 300 ms each | 962 bytes |
| 03_Fade | each LED fades in and out with `analogWrite` (step 5 every 10 ms) | 1,230 bytes |

Compiled with arduino-cli 1.6.0, core arduino:avr 1.8.8, `--warnings all`: 0 warnings.
PWM on the Uno: pins 3, 5, 6, 9, 10, 11 (about 490 Hz on 9, 10 and 11). `analogWrite` on a non-PWM pin gives LOW
below 128 and HIGH from 128.

## Arduino IDE setup, step by step (`docs/ide/`)
1. Install Arduino IDE 2 from arduino.cc and open it ([step 1](docs/ide/step_01_ide_open.png)).
2. Plug the Uno in with a USB cable ([step 2](docs/ide/step_02_plug_in.png)).
3. Tools > Board > Arduino AVR Boards > Arduino Uno ([step 3](docs/ide/step_03_tools_board_uno.png), [step 4](docs/ide/step_04_board_selected.png)).
4. If the AVR core is missing: Tools > Board > Boards Manager, search "Arduino AVR Boards", INSTALL ([step 5](docs/ide/step_05_menu_boards_manager.png)).
5. Tools > Port: pick the port that says "Arduino Uno" (clones with a CH340 chip may need its driver).
6. File > Preferences > Compiler warnings: **All**, so the IDE tells you everything.
7. Verify (check mark) to compile, then Upload (arrow) ([step 8](docs/ide/step_08_verify_done_compiling.png)).

## Code, line by line (`docs/code/`)
The cards from the video, with the explained lines highlighted:
- Blink: [header](docs/code/01_Blink_header.png), [const](docs/code/01_Blink_const.png), [setup](docs/code/01_Blink_setup.png), [loop](docs/code/01_Blink_loop.png)
- Chaser: [array](docs/code/02_Chaser_array.png), [timing](docs/code/02_Chaser_timing.png), [setup](docs/code/02_Chaser_setup.png), [loop](docs/code/02_Chaser_loop.png)
- Fade: [const](docs/code/03_Fade_const.png), [fade in](docs/code/03_Fade_fade_in.png), [fade out](docs/code/03_Fade_fade_out.png)

Good practices used: a header with the wiring, no magic numbers (`const` + UPPERCASE names), the right type
(`int` for the fade value so it can go below 0 and above 255), 0 warnings, one change at a time, and keep your code
on GitHub. Next step: replace `delay()` with `millis()` so the board can do two things at once.

## The deal
When the channel passes 1,000 subscribers and the video passes 1,000 likes and 500 comments, we build the real board
in our lab and run these programs on it.

**License:** code under MIT (`firmware/LICENSE`).
