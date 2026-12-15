/*
  02_EdgeCounter - Electronic101Lab - 555 Blinker Board Rev. A
  A steadier frequency reading: an interrupt counts every rising edge of the 555 output
  for 10 seconds and timestamps the first and the last one with micros().
  f = (edges - 1) / (time between the first and the last edge).

  Wiring (board J1 -> UNO): J1-1 -> 5V, J1-2 -> GND, J1-3 (OUT) -> D2 (INT0).
*/

const uint8_t OUT_PIN = 2;               // D2 = external interrupt 0 on the UNO
const unsigned long WINDOW_MS = 10000UL; // 10 s per reading

volatile unsigned long edgeCount = 0;
volatile unsigned long firstEdgeUs = 0;
volatile unsigned long lastEdgeUs = 0;

void onRisingEdge() {
  unsigned long nowUs = micros();
  if (edgeCount == 0) {
    firstEdgeUs = nowUs;
  }
  lastEdgeUs = nowUs;
  edgeCount++;
}

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
  attachInterrupt(digitalPinToInterrupt(OUT_PIN), onRisingEdge, RISING);
  Serial.println(F("Counting 555 edges for 10 s..."));
}

void loop() {
  static unsigned long windowStartMs = millis();
  if (millis() - windowStartMs < WINDOW_MS) {
    return;
  }
  windowStartMs += WINDOW_MS;

  noInterrupts();
  unsigned long edges = edgeCount;
  unsigned long spanUs = lastEdgeUs - firstEdgeUs;
  edgeCount = 0;
  interrupts();

  if (edges < 2 || spanUs == 0) {
    Serial.println(F("Fewer than 2 edges: check the wiring"));
    return;
  }
  float freqHz = (edges - 1) * 1.0e6 / spanUs;
  Serial.print(edges);
  Serial.print(F(" edges | f = "));
  Serial.print(freqHz, 3);
  Serial.print(F(" Hz | period = "));
  Serial.print(1000.0 / freqHz, 1);
  Serial.println(F(" ms"));
}
