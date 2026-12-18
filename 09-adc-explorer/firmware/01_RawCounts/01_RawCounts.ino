/*
  01_RawCounts - Electronic101Lab - ADC Explorer Board Rev. A
  Reads the two analog inputs and prints the raw ADC counts (0..1023).

  Wiring (board -> Arduino UNO):
    J1-1  +5V    -> 5V
    J1-2  GND    -> GND
    J1-3  KNOB   -> A0   (RV1 wiper: a voltage divider you turn by hand)
    J1-4  LIGHT  -> A1   (LDR on top, R1 10k to GND: a divider that light turns)

  The UNO's ADC has 10 bits: 2^10 = 1024 steps, so analogRead() returns 0..1023.
  0 = 0 V, 1023 = 5 V minus one step (ATmega328P datasheet, 23.7).
*/

const uint8_t KNOB_PIN = A0;          // J1-3
const uint8_t LIGHT_PIN = A1;         // J1-4
const unsigned long PRINT_MS = 250;   // 4 lines per second: easy to read

void setup() {
  Serial.begin(9600);
  Serial.println(F("knob (A0)  light (A1)   raw counts, 0..1023"));
}

void loop() {
  int knobRaw = analogRead(KNOB_PIN);
  int lightRaw = analogRead(LIGHT_PIN);
  Serial.print(F("knob: "));
  Serial.print(knobRaw);
  Serial.print(F("   light: "));
  Serial.println(lightRaw);
  delay(PRINT_MS);
}
