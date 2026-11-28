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

**License:** code under MIT (`firmware/LICENSE`).
