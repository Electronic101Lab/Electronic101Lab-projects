/*
  03_SoftwareDebounce - Debounce Counter Board Rev. A (Electronic101Lab)
  Back to the RAW button (SW1 on D2, no filter), fixed in code: a new reading only
  counts when it has stayed the same for DEBOUNCE_MS. The Omron B3F datasheet allows
  5 ms of bounce, so 20 ms leaves 4x margin and is still far too short for a person
  to notice. No interrupt, no delay(): loop() keeps running for everything else.

  Wiring (headers -> Arduino UNO R3): J1 = 5V, D2 (RAW button to GND), D3 (RC button), GND;
  J2 = D4, D5, D6, D7 (LEDs worth 1, 2, 4, 8).
  Board not built yet: compiled with arduino-cli, --warnings all, 0 warnings.
*/

const uint8_t RAW_PIN = 2;
const uint8_t LED_PINS[] = {4, 5, 6, 7};         // bit 0..3 of the count
const uint8_t LED_COUNT = sizeof(LED_PINS) / sizeof(LED_PINS[0]);
const uint32_t DEBOUNCE_MS = 20;                 // 4x the 5 ms max bounce of the B3F

uint8_t lastReading = HIGH;                      // what the pin said last time
uint8_t stableState = HIGH;                      // the button state we trust
uint32_t lastChangeMs = 0;                       // when the reading last changed
uint16_t count = 0;
uint16_t rawEdges = 0;                           // falling edges seen, bounces included

void showCount(uint16_t value) {
  for (uint8_t bit = 0; bit < LED_COUNT; bit++) {
    digitalWrite(LED_PINS[bit], (value >> bit) & 1 ? HIGH : LOW);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(RAW_PIN, INPUT_PULLUP);                // released = HIGH, pressed = LOW
  for (uint8_t bit = 0; bit < LED_COUNT; bit++) {
    pinMode(LED_PINS[bit], OUTPUT);
  }
  Serial.println(F("Debounce Counter Board: RAW button on D2, debounced in software"));
}

void loop() {
  const uint8_t reading = digitalRead(RAW_PIN);
  if (reading != lastReading) {                  // it moved: bounce or a real change
    if (reading == LOW) {
      rawEdges++;
    }
    lastReading = reading;
    lastChangeMs = millis();                     // restart the wait
  }

  if (millis() - lastChangeMs >= DEBOUNCE_MS && reading != stableState) {
    stableState = reading;                       // quiet for 20 ms: believe it
    if (stableState == LOW) {                    // a real press
      count++;
      showCount(count);
      Serial.print(F("count = "));
      Serial.print(count);
      Serial.print(F(" (raw falling edges so far: "));
      Serial.print(rawEdges);
      Serial.println(F(")"));
    }
  }
}
