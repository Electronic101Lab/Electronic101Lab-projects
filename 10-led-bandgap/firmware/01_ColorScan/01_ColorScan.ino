/*
  01_ColorScan - Electronic101Lab - LED Bandgap Board Rev. A
  Lights one LED at a time and measures its forward voltage (Vf) on its anode.

  Wiring (board -> Arduino UNO):
    J1-1..5  DRIVE1..5 -> D3..D7   (each through its own 330 ohm)
    J1-6     GND       -> GND
    J2-1..5  SENSE1..5 -> A0..A4   (the anode of each LED)
    J2-6     GND       -> GND
  Lanes: 1 red, 2 yellow, 3 green (GaP), 4 green (InGaN), 5 blue.

  Vf = reading x 5.0 V / 1024 (the 5 V pin is the ADC reference).
*/

const uint8_t LED_COUNT = 5;
const uint8_t DRIVE_PINS[LED_COUNT] = {3, 4, 5, 6, 7};
const uint8_t SENSE_PINS[LED_COUNT] = {A0, A1, A2, A3, A4};
const char *const NAMES[LED_COUNT] = {"red", "yellow", "green GaP", "green InGaN", "blue"};
const float VREF_V = 5.0;
const long ADC_STEPS = 1024;
const uint8_t SAMPLES = 8;
const unsigned long SETTLE_MS = 5;
const unsigned long SHOW_MS = 1000;

int readAverage(uint8_t pin) {
  long sum = 0;
  for (uint8_t i = 0; i < SAMPLES; i++) {
    sum += analogRead(pin);
  }
  return (int)(sum / SAMPLES);
}

void setup() {
  Serial.begin(9600);
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    pinMode(DRIVE_PINS[i], OUTPUT);
    digitalWrite(DRIVE_PINS[i], LOW);
  }
}

void loop() {
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    digitalWrite(DRIVE_PINS[i], HIGH);              // only this LED on
    delay(SETTLE_MS);
    int raw = readAverage(SENSE_PINS[i]);
    float vf = raw * VREF_V / ADC_STEPS;
    Serial.print(NAMES[i]);
    Serial.print(": ");
    Serial.print(raw);
    Serial.print(" -> Vf = ");
    Serial.print(vf, 3);
    Serial.println(" V");
    delay(SHOW_MS);
    digitalWrite(DRIVE_PINS[i], LOW);
  }
  Serial.println();
}
