/*
  Electronic101Lab - Mini project 02 - Hello World (3/3): Fade
  Arduino Uno R3 + Breadboard Buddy: each LED fades in and out with PWM.
  D9, D10 and D11 are PWM pins on the Uno (marked with ~ on the board).

  Wiring (Breadboard Buddy J1 pin -> Arduino Uno pin):
    1 GND -> GND, 2 VCC -> 5V, 3 LED_R -> D9, 4 LED_Y -> D10, 5 LED_G -> D11
*/

const uint8_t LEDS[] = {9, 10, 11};      // red, yellow, green
const uint8_t NUM_LEDS = sizeof(LEDS) / sizeof(LEDS[0]);
const uint8_t FADE_STEP = 5;           // brightness step (0-255)
const unsigned long WAIT_MS = 10;      // ms between steps

void setup() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) {
    pinMode(LEDS[i], OUTPUT);
  }
}

void loop() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) {
    for (int b = 0; b <= 255; b += FADE_STEP) {   // fade in
      analogWrite(LEDS[i], b);
      delay(WAIT_MS);
    }
    for (int b = 255; b >= 0; b -= FADE_STEP) {   // fade out
      analogWrite(LEDS[i], b);
      delay(WAIT_MS);
    }
  }
}
