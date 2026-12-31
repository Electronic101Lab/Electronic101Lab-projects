/*
  03_SpeedTest - Stepper Driver Board Rev. A (Electronic101Lab)
  How fast can a 28BYJ-48 go before it loses steps? Glue a cardboard needle to the shaft and
  line it up with the 0 mark. For every speed in the table, the motor does exactly one output turn
  (2048 full steps) and stops. If no step was lost, the needle is back on 0. If it is not,
  the motor skipped steps at that speed (or stalled and only buzzed).
  Each speed runs twice: first starting at full speed, then with a ramp (it starts at 250 steps/s
  and speeds up over the first 256 steps, and slows down over the last 256).

  Wiring: D8 -> IN1 (A, orange), D9 -> IN2 (B, yellow), D10 -> IN3 (C, pink), D11 -> IN4 (D, blue), GND.
  Motor power: 5 V on J2. The board is not built yet: compiled with arduino-cli --warnings all.
*/

const uint8_t COIL_PINS[4] = {8, 9, 10, 11};
const uint8_t FULL_STEP[4] = {0b0011, 0b0110, 0b1100, 0b1001};   // AB, BC, CD, DA
const uint16_t STEPS_PER_TURN = 2048;
const uint16_t STEP_US[] = {4000, 3000, 2500, 2000, 1800, 1600, 1400, 1200, 1000};
const uint8_t SPEEDS = sizeof(STEP_US) / sizeof(STEP_US[0]);
const uint16_t RAMP_START_US = 4000;           // 250 steps per second
const uint16_t RAMP_STEPS = 256;
const uint16_t CHECK_MS = 3000;                // time to look at the needle

uint8_t phase = 0;

void writeCoils(uint8_t pattern) {
  for (uint8_t i = 0; i < 4; i++) {
    digitalWrite(COIL_PINS[i], ((pattern >> i) & 1) ? HIGH : LOW);
  }
}

void stepOnce() {
  phase = (phase + 1) % 4;
  writeCoils(FULL_STEP[phase]);
}

uint16_t stepTime(uint16_t i, uint16_t targetUs, bool ramp) {
  if (!ramp || targetUs >= RAMP_START_US) {
    return targetUs;
  }
  uint16_t fromEdge = min(i, (uint16_t)(STEPS_PER_TURN - 1 - i));
  if (fromEdge >= RAMP_STEPS) {
    return targetUs;
  }
  return RAMP_START_US - (uint32_t)(RAMP_START_US - targetUs) * fromEdge / RAMP_STEPS;
}

void oneTurn(uint16_t targetUs, bool ramp) {
  uint32_t last = micros();
  for (uint16_t i = 0; i < STEPS_PER_TURN; i++) {
    uint16_t wait = stepTime(i, targetUs, ramp);
    while (micros() - last < wait) {
    }
    last += wait;
    stepOnce();
  }
  writeCoils(0);
}

void setup() {
  for (uint8_t i = 0; i < 4; i++) {
    pinMode(COIL_PINS[i], OUTPUT);
  }
  writeCoils(0);
  Serial.begin(115200);
  Serial.println(F("03_SpeedTest: one turn per speed, check the needle"));
}

void loop() {
  for (uint8_t s = 0; s < SPEEDS; s++) {
    for (uint8_t r = 0; r < 2; r++) {
      bool ramp = (r == 1);
      Serial.print(1000000UL / STEP_US[s]);
      Serial.print(F(" steps/s"));
      Serial.println(ramp ? F(" with ramp: needle back on 0?") : F(" no ramp: needle back on 0?"));
      oneTurn(STEP_US[s], ramp);
      delay(CHECK_MS);
    }
  }
  Serial.println(F("done, starting again"));
}
