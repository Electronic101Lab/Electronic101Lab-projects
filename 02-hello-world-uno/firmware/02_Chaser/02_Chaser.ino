/*
  Electronic101Lab - Mini project 02 - Hello World (2/3): LED chaser
  Arduino Uno R3 + Breadboard Buddy: red -> yellow -> green, one at a time.

  Wiring (Breadboard Buddy J1 pin -> Arduino Uno pin):
    1 GND -> GND, 2 VCC -> 5V, 3 LED_R -> D9, 4 LED_Y -> D10, 5 LED_G -> D11
*/

const uint8_t LEDS[] = {9, 10, 11};      // red, yellow, green
const uint8_t NUM_LEDS = sizeof(LEDS) / sizeof(LEDS[0]);
const unsigned long STEP_MS = 300;       // time each LED stays on

void setup() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) {
    pinMode(LEDS[i], OUTPUT);
  }
}

void loop() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) {
    digitalWrite(LEDS[i], HIGH);
    delay(STEP_MS);
    digitalWrite(LEDS[i], LOW);
  }
}
