/*
  03_TwoCurrents - Electronic101Lab - LED Bandgap Board Rev. A
  The same LED at two currents: Vf is not a fixed number.

  Wiring (board -> Arduino UNO):
    J1-1..5  DRIVE1..5 -> D3..D7   (each through its own 330 ohm)
    J1-6     GND       -> GND
    J2-1..5  SENSE1..5 -> A0..A4   (the anode of each LED)
    J2-6     GND       -> GND

  STRONG: drive pin = OUTPUT HIGH                 -> about 5-9 mA through 330 ohm.
  WEAK:   drive pin = INPUT_PULLUP (no output)    -> the chip's internal pull-up (20-50 k, ATmega328P datasheet)
                                                     in series with 330 ohm: well under 0.2 mA, the LED barely glows.
*/

const uint8_t LED_COUNT = 5;
const uint8_t DRIVE_PINS[LED_COUNT] = {3, 4, 5, 6, 7};
const uint8_t SENSE_PINS[LED_COUNT] = {A0, A1, A2, A3, A4};
const char *const NAMES[LED_COUNT] = {"red", "yellow", "green GaP", "green InGaN", "blue"};
const float VREF_V = 5.0;
const long ADC_STEPS = 1024;
const uint8_t SAMPLES = 8;
const unsigned long SETTLE_MS = 20;
const unsigned long SHOW_MS = 1500;

int readAverage(uint8_t pin) {
  long sum = 0;
  for (uint8_t i = 0; i < SAMPLES; i++) {
    sum += analogRead(pin);
  }
  return (int)(sum / SAMPLES);
}

float readVolts(uint8_t pin) {
  return readAverage(pin) * VREF_V / ADC_STEPS;
}

void ledOff(uint8_t pin) {
  pinMode(pin, OUTPUT);
  digitalWrite(pin, LOW);
}

void setup() {
  Serial.begin(9600);
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    ledOff(DRIVE_PINS[i]);
  }
  Serial.println("color, Vf strong V, Vf weak V, difference V");
}

void loop() {
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    digitalWrite(DRIVE_PINS[i], HIGH);              // strong: pin drives 5 V
    delay(SETTLE_MS);
    float strong = readVolts(SENSE_PINS[i]);

    pinMode(DRIVE_PINS[i], INPUT_PULLUP);           // weak: internal pull-up only
    delay(SETTLE_MS);
    float weak = readVolts(SENSE_PINS[i]);
    ledOff(DRIVE_PINS[i]);

    Serial.print(NAMES[i]);
    Serial.print(", ");
    Serial.print(strong, 3);
    Serial.print(", ");
    Serial.print(weak, 3);
    Serial.print(", ");
    Serial.println(strong - weak, 3);
    delay(SHOW_MS);
  }
  Serial.println();
}
