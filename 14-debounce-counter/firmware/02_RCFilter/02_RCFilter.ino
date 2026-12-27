/*
  02_RCFilter - Debounce Counter Board Rev. A (Electronic101Lab)
  Exactly the same counter as 01_RawCounter, but it listens to the RC FILTERED button
  (SW2 on D3). R2 1k + C1 10 uF slow the line down (press: tau = 10 ms; release:
  R1 + R2 = 11k, tau = 110 ms), so the 5 ms of bounce never cross the input thresholds
  twice: one press, one falling edge, +1 on the LEDs. Not one line of debounce code.

  Wiring (headers -> Arduino UNO R3): J1 = 5V, D2 (RAW button), D3 (RC button), GND;
  J2 = D4, D5, D6, D7 (LEDs worth 1, 2, 4, 8).
  Board not built yet: compiled with arduino-cli, --warnings all, 0 warnings.
*/

const uint8_t RC_PIN = 3;                        // INT1, pulled up by R1 on the board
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
  pinMode(RC_PIN, INPUT);                        // the board has its own pull-up (R1 10k)
  for (uint8_t bit = 0; bit < LED_COUNT; bit++) {
    pinMode(LED_PINS[bit], OUTPUT);
  }
  attachInterrupt(digitalPinToInterrupt(RC_PIN), onFallingEdge, FALLING);
  Serial.println(F("Debounce Counter Board: RC filtered button on D3"));
}

void loop() {
  noInterrupts();
  const uint16_t c = count;
  const uint8_t n = edges;
  const uint32_t last = (n > 0) ? stamps[min(n, MAX_STAMPS) - 1] : 0;
  interrupts();

  showCount(c);

  if (n > 0 && micros() - last > QUIET_US) {
    noInterrupts();
    edges = 0;
    interrupts();
    Serial.print(F("one press = "));
    Serial.print(n);
    Serial.print(n == 1 ? F(" count") : F(" counts"));
    Serial.print(F(" -> count = "));
    Serial.println(c);
  }
}
