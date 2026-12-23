/*
  03_CapacitanceMeter - Electronic101Lab - RC Time Board Rev. A
  Turn the time constant into a capacitance meter: C = tau / R. Measures both RCs on the board
  (slow: R1 10k + C1 470 uF on D7/A0, fast: R3 10k + C2 10 uF on D8/A1), three runs each, and prints the average.

  Wiring (board -> Arduino UNO):
    J1-1  SLOW_DRIVE  -> D7
    J1-2  SLOW_SENSE  -> A0
    J1-3  FAST_DRIVE  -> D8
    J1-4  FAST_SENSE  -> A1
    J2-1  LED         -> D9   (lit while a capacitor charges)
    J2-2  GND         -> GND

  tau in microseconds divided by R in ohms = C in microfarads.
  Electrolytic capacitors are +-20 %: 470 uF can read anywhere from 376 to 564 uF and still be in spec.
  Serial Monitor at 115200 baud.
*/

struct RcChannel {
  const char *name;
  uint8_t drivePin;
  uint8_t sensePin;
  float rOhms;
  float labelUf;
};

const RcChannel CHANNELS[] = {
  {"SLOW (C1)", 7, A0, 10000.0, 470.0},
  {"FAST (C2)", 8, A1, 10000.0, 10.0},
};
const uint8_t CHANNEL_COUNT = sizeof(CHANNELS) / sizeof(CHANNELS[0]);
const uint8_t LED_PIN = 9;
const uint8_t RUNS = 3;
const int EMPTY_COUNTS = 2;              // about 10 mV: empty
const int TAU_UP_COUNTS = 647;           // 63.2 % of 1024
const unsigned long TIMEOUT_US = 60000000UL;

// One charge from empty to 63.2 %: returns tau in microseconds (0 = timeout).
unsigned long measureTau(const RcChannel &ch) {
  digitalWrite(ch.drivePin, LOW);
  unsigned long start = micros();
  while (analogRead(ch.sensePin) > EMPTY_COUNTS) {
    if (micros() - start > TIMEOUT_US) return 0;
  }
  digitalWrite(LED_PIN, HIGH);
  digitalWrite(ch.drivePin, HIGH);
  start = micros();
  bool timedOut = false;
  while (analogRead(ch.sensePin) < TAU_UP_COUNTS) {
    if (micros() - start > TIMEOUT_US) {
      timedOut = true;
      break;
    }
  }
  unsigned long elapsed = micros() - start;
  digitalWrite(LED_PIN, LOW);
  digitalWrite(ch.drivePin, LOW);
  return timedOut ? 0 : elapsed;
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  for (uint8_t i = 0; i < CHANNEL_COUNT; i++) {
    pinMode(CHANNELS[i].drivePin, OUTPUT);
    digitalWrite(CHANNELS[i].drivePin, LOW);
  }
  Serial.println(F("RC Time Board capacitance meter: C = tau / R"));
}

void loop() {
  for (uint8_t i = 0; i < CHANNEL_COUNT; i++) {
    const RcChannel &ch = CHANNELS[i];
    float sumUs = 0;
    bool ok = true;
    for (uint8_t run = 0; run < RUNS; run++) {
      unsigned long tau = measureTau(ch);
      if (tau == 0) {
        ok = false;
        break;
      }
      sumUs += tau;
    }
    Serial.print(ch.name);
    if (!ok) {
      Serial.println(F(": timeout, check the wiring"));
      continue;
    }
    float tauUs = sumUs / RUNS;
    float cUf = tauUs / ch.rOhms;        // microseconds / ohms = microfarads
    Serial.print(F(": tau = "));
    Serial.print(tauUs / 1000.0, 1);
    Serial.print(F(" ms -> C = "));
    Serial.print(cUf, 1);
    Serial.print(F(" uF (label "));
    Serial.print(ch.labelUf, 0);
    Serial.println(F(" uF, +-20 %)"));
  }
  Serial.println();
  delay(2000);
}
