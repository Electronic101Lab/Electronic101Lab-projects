/*
  03_LedBar - Electronic101Lab - ADC Explorer Board Rev. A
  A 4-LED bar graph: turn the knob (or change one line to read the light).

  Wiring (board -> Arduino UNO):
    J1-1  +5V    -> 5V
    J1-2  GND    -> GND
    J1-3  KNOB   -> A0
    J1-4  LIGHT  -> A1
    J2-1  BAR1   -> D3   (D1 green, through R2 330)
    J2-2  BAR2   -> D4   (D2 green, through R3 330)
    J2-3  BAR3   -> D5   (D3 yellow, through R4 330)
    J2-4  BAR4   -> D6   (D4 red, through R5 330)

  The 1024 counts are split into 5 equal bands (0, 1, 2, 3 or 4 LEDs on):
    0-204: none, 205-409: 1, 410-614: 2, 615-819: 3, 820-1023: 4.
  Eight readings are averaged so the bar doesn't flicker on a band edge.
*/

const uint8_t SOURCE_PIN = A0;        // A0 = knob; change to A1 for a light meter
const uint8_t LED_PINS[] = {3, 4, 5, 6};
const uint8_t LED_COUNT = sizeof(LED_PINS);
const uint8_t SAMPLES = 8;
const long ADC_STEPS = 1024;
const unsigned long LOOP_MS = 20;

int readAverage(uint8_t pin) {
  long sum = 0;
  for (uint8_t i = 0; i < SAMPLES; i++) {
    sum += analogRead(pin);
  }
  return (int)(sum / SAMPLES);
}

void setup() {
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    pinMode(LED_PINS[i], OUTPUT);
  }
}

void loop() {
  int raw = readAverage(SOURCE_PIN);
  uint8_t lit = (uint8_t)((long)raw * (LED_COUNT + 1) / ADC_STEPS);   // 0..4
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    digitalWrite(LED_PINS[i], i < lit ? HIGH : LOW);
  }
  delay(LOOP_MS);
}
