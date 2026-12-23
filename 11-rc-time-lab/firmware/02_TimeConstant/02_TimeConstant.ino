/*
  02_TimeConstant - Electronic101Lab - RC Time Board Rev. A
  Measure the time constant (tau) of the slow RC with micros(): the time to charge from empty to 63.2 %,
  and the time to discharge from full to 36.8 %. Both should be R x C = 10k x 470 uF = 4.7 s (+-20 %).

  Wiring (board -> Arduino UNO):
    J1-1  SLOW_DRIVE  -> D7   (D7 -> R1 10k -> C1 470 uF -> GND)
    J1-2  SLOW_SENSE  -> A0   (C1 voltage, through R2 10k)
    J2-1  LED         -> D9   (D1 red "CHARGING", through R5 330)
    J2-2  GND         -> GND

  Thresholds in ADC counts (reading = V x 1024 / 5):
    63.2 % of 1024 = 647   (one tau while charging)
    36.8 % of 1024 = 377   (one tau while discharging)
    99.3 % of 1024 = 1016  (5 tau: "full")
  Serial Monitor at 115200 baud.
*/

const uint8_t DRIVE_PIN = 7;
const uint8_t SENSE_PIN = A0;
const uint8_t LED_PIN = 9;
const int EMPTY_COUNTS = 2;              // about 10 mV: empty
const int TAU_UP_COUNTS = 647;           // 63.2 %
const int TAU_DOWN_COUNTS = 377;         // 36.8 %
const int FULL_COUNTS = 1016;            // 99.3 % = 5 tau
const unsigned long TIMEOUT_US = 60000000UL;   // 60 s: something is disconnected

// Wait until the reading crosses the threshold; return the time in microseconds (0 = timeout).
unsigned long waitFor(int threshold, bool rising) {
  unsigned long start = micros();
  while (true) {
    int raw = analogRead(SENSE_PIN);
    unsigned long elapsed = micros() - start;
    if (rising ? raw >= threshold : raw <= threshold) {
      return elapsed;
    }
    if (elapsed > TIMEOUT_US) {
      return 0;
    }
  }
}

void printSeconds(const __FlashStringHelper *label, unsigned long us) {
  Serial.print(label);
  if (us == 0) {
    Serial.println(F("timeout: check the wiring"));
    return;
  }
  Serial.print(us / 1000000UL);
  Serial.print('.');
  unsigned long ms = (us / 1000UL) % 1000UL;
  if (ms < 100) Serial.print('0');
  if (ms < 10) Serial.print('0');
  Serial.print(ms);
  Serial.println(F(" s"));
}

void setup() {
  Serial.begin(115200);
  pinMode(DRIVE_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  Serial.println(F("RC Time Board: tau = R1 x C1 = 10k x 470 uF = 4.7 s (+-20 %)"));
}

void loop() {
  digitalWrite(DRIVE_PIN, LOW);                       // 1. empty C1
  waitFor(EMPTY_COUNTS, false);

  digitalWrite(LED_PIN, HIGH);                        // 2. charge to 63.2 %
  digitalWrite(DRIVE_PIN, HIGH);
  printSeconds(F("charge to 63.2 %:    tau = "), waitFor(TAU_UP_COUNTS, true));

  waitFor(FULL_COUNTS, true);                         // 3. fill (5 tau)
  digitalWrite(LED_PIN, LOW);

  digitalWrite(DRIVE_PIN, LOW);                       // 4. discharge to 36.8 %
  printSeconds(F("discharge to 36.8 %: tau = "), waitFor(TAU_DOWN_COUNTS, false));
}
