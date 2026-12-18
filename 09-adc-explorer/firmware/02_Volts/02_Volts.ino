/*
  02_Volts - Electronic101Lab - ADC Explorer Board Rev. A
  Turns the raw ADC counts into volts, and the light reading into the LDR's resistance.

  Wiring (board -> Arduino UNO):
    J1-1  +5V    -> 5V
    J1-2  GND    -> GND
    J1-3  KNOB   -> A0
    J1-4  LIGHT  -> A1

  ATmega328P datasheet (7810D, section 23.7): ADC = VIN x 1024 / VREF.
  So VIN = ADC x VREF / 1024. With the default reference, VREF = the UNO's 5 V.
  Light divider: +5V -> LDR -> A1 -> R1 10k -> GND, so
    VIN = 5 V x R1 / (R1 + R_LDR)  ->  R_LDR = R1 x (1024 / ADC - 1).
*/

const uint8_t KNOB_PIN = A0;
const uint8_t LIGHT_PIN = A1;
const float VREF_V = 5.0;             // default reference = AVCC = the 5 V pin
const float ADC_STEPS = 1024.0;       // 10 bits
const float R_FIXED_OHM = 10000.0;    // R1, from A1 to GND
const unsigned long PRINT_MS = 250;

float toVolts(int raw) {
  return raw * VREF_V / ADC_STEPS;
}

float ldrOhms(int raw) {
  if (raw == 0) {
    return -1.0;                      // 0 V on A1: too dark to tell
  }
  return R_FIXED_OHM * (ADC_STEPS / raw - 1.0);
}

void setup() {
  Serial.begin(9600);
}

void loop() {
  int knobRaw = analogRead(KNOB_PIN);
  int lightRaw = analogRead(LIGHT_PIN);
  Serial.print(F("A0 "));
  Serial.print(knobRaw);
  Serial.print(F(" = "));
  Serial.print(toVolts(knobRaw), 3);
  Serial.print(F(" V   A1 "));
  Serial.print(lightRaw);
  Serial.print(F(" = "));
  Serial.print(toVolts(lightRaw), 3);
  Serial.print(F(" V   LDR ~ "));
  Serial.print(ldrOhms(lightRaw), 0);
  Serial.println(F(" ohm"));
  delay(PRINT_MS);
}
