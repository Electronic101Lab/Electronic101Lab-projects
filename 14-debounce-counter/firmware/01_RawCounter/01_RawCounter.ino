/*
  01_RawCounter - Debounce Counter Board Rev. A (Electronic101Lab)
  The RAW button (SW1 on D2, no filter) adds one to a 4-LED binary counter on every
  falling edge. An interrupt catches EVERY edge and stamps it with micros(), so one
  press that bounces shows up as several counts, and the Serial Monitor prints when
  each edge arrived (micros() has a 4 us resolution on a 16 MHz UNO).

  Wiring (headers -> Arduino UNO R3): J1 = 5V, D2 (RAW button to GND), D3 (RC button), GND;
  J2 = D4, D5, D6, D7 (LEDs worth 1, 2, 4, 8).
  Board not built yet: compiled with arduino-cli, --warnings all, 0 warnings.
*/

const uint8_t RAW_PIN = 2;                       // INT0
const uint8_t LED_PINS[] = {4, 5, 6, 7};         // bit 0..3 of the count
const uint8_t LED_COUNT = sizeof(LED_PINS) / sizeof(LED_PINS[0]);
const uint8_t MAX_STAMPS = 16;                   // edges remembered per press
const uint32_t QUIET_US = 200000UL;              // 200 ms without edges = the press is over

volatile uint16_t count = 0;                     // every falling edge adds one
volatile uint8_t edges = 0;                      // edges in the current press
volatile uint32_t stamps[MAX_STAMPS];            // micros() of each edge

void onFallingEdge() {
  const uint32_t now = micros();
  if (edges < MAX_STAMPS) {
    stamps[edges] = now;
  }
  edges++;
  count++;
}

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
  attachInterrupt(digitalPinToInterrupt(RAW_PIN), onFallingEdge, FALLING);
  Serial.println(F("Debounce Counter Board: RAW button on D2, every falling edge counts"));
}

void loop() {
  noInterrupts();                                // copy the shared values in one piece
  const uint16_t c = count;
  const uint8_t n = edges;
  const uint32_t last = (n > 0) ? stamps[min(n, MAX_STAMPS) - 1] : 0;
  interrupts();

  showCount(c);

  if (n > 0 && micros() - last > QUIET_US) {
    uint32_t copy[MAX_STAMPS];
    noInterrupts();
    const uint8_t kept = min(edges, MAX_STAMPS);
    for (uint8_t i = 0; i < kept; i++) {
      copy[i] = stamps[i];
    }
    edges = 0;
    interrupts();

    Serial.print(F("one press = "));
    Serial.print(n);
    Serial.print(F(" counts, edges at"));
    for (uint8_t i = 0; i < kept; i++) {
      Serial.print(F(" +"));
      Serial.print(copy[i] - copy[0]);
    }
    Serial.print(F(" us -> count = "));
    Serial.println(c);
  }
}
