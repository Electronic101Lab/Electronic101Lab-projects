/*
  02_HalfStep - Stepper Driver Board Rev. A (Electronic101Lab)
  Half step: one coil, then two, then one... A, AB, B, BC, C, CD, D, DA.
  8 patterns instead of 4, so every step is half as big: 4096 half steps per output turn
  (0.088 degrees each) and the motion is smoother.
  It turns a quarter turn forward (1024 half steps), waits, comes back, waits, forever,
  2 ms per half step, timed with micros() so nothing else is blocked.

  Wiring: D8 -> IN1 (A, orange), D9 -> IN2 (B, yellow), D10 -> IN3 (C, pink), D11 -> IN4 (D, blue), GND.
  Motor power: 5 V on J2. The board is not built yet: compiled with arduino-cli --warnings all.
*/

const uint8_t COIL_PINS[4] = {8, 9, 10, 11};   // phases A, B, C, D
const uint8_t HALF_STEP[8] = {                  // bit 0 = A ... bit 3 = D
  0b0001,   // A
  0b0011,   // A + B
  0b0010,   // B
  0b0110,   // B + C
  0b0100,   // C
  0b1100,   // C + D
  0b1000,   // D
  0b1001    // D + A
};
const uint16_t HALF_STEPS_PER_TURN = 4096;
const uint16_t QUARTER_TURN = HALF_STEPS_PER_TURN / 4;
const uint32_t STEP_US = 2000;
const uint32_t PAUSE_MS = 1000;

uint8_t phase = 0;
long position = 0;                             // in half steps
int8_t direction = 1;
uint16_t stepsLeft = QUARTER_TURN;
uint32_t lastStep = 0;
uint32_t pauseStart = 0;
bool pausing = false;

void writeCoils(uint8_t pattern) {
  for (uint8_t i = 0; i < 4; i++) {
    digitalWrite(COIL_PINS[i], ((pattern >> i) & 1) ? HIGH : LOW);
  }
}

void halfStep(int8_t dir) {
  phase = (phase + 8 + dir) % 8;
  writeCoils(HALF_STEP[phase]);
  position += dir;
}

void setup() {
  for (uint8_t i = 0; i < 4; i++) {
    pinMode(COIL_PINS[i], OUTPUT);
  }
  writeCoils(0);
  Serial.begin(115200);
  Serial.println(F("02_HalfStep: 4096 half steps per turn"));
}

void loop() {
  if (pausing) {
    if (millis() - pauseStart >= PAUSE_MS) {
      pausing = false;
      direction = -direction;
      stepsLeft = QUARTER_TURN;
    }
    return;
  }
  if (micros() - lastStep >= STEP_US) {
    lastStep = micros();
    halfStep(direction);
    stepsLeft--;
    if (stepsLeft == 0) {
      writeCoils(0);                           // release while it waits
      Serial.print(F("angle "));
      Serial.println(position * 360.0 / HALF_STEPS_PER_TURN, 2);
      pausing = true;
      pauseStart = millis();
    }
  }
}
