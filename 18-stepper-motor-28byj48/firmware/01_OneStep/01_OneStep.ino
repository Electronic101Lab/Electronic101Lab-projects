/*
  01_OneStep - Stepper Driver Board Rev. A (Electronic101Lab)
  A 28BYJ-48 stepper moved one FULL step at a time, by hand, with no library.
  Full step = two coils on at a time: AB, BC, CD, DA (then AB again).
  The first 8 steps are slow (500 ms) so you can watch the phase LEDs and the needle;
  the rest of a quarter turn (512 full steps = 90 degrees) runs at 3 ms per step.
  Then the coils are switched off (no holding current, the motor stays cool) and it waits 1 s.

  Wiring: D8 -> IN1 (phase A, orange wire), D9 -> IN2 (B, yellow), D10 -> IN3 (C, pink),
          D11 -> IN4 (D, blue), GND -> GND. Motor power: 5 V on J2, never from an Arduino pin.
  28BYJ-48: 32 full steps per motor turn, gearbox about 1:64 -> 2048 full steps per output turn.
  The board is not built yet: designed in KiCad and compiled with arduino-cli --warnings all.
*/

const uint8_t COIL_PINS[4] = {8, 9, 10, 11};   // phases A, B, C, D
const uint8_t FULL_STEP[4] = {                  // bit 0 = A ... bit 3 = D
  0b0011,   // A + B
  0b0110,   // B + C
  0b1100,   // C + D
  0b1001    // D + A
};
const uint16_t STEPS_PER_TURN = 2048;          // full steps per output shaft turn
const uint16_t QUARTER_TURN = STEPS_PER_TURN / 4;
const uint16_t SLOW_STEPS = 8;
const uint16_t SLOW_MS = 500;
const uint16_t FAST_MS = 3;
const uint16_t PAUSE_MS = 1000;

uint8_t phase = 0;
long position = 0;                             // in full steps

void writeCoils(uint8_t pattern) {
  for (uint8_t i = 0; i < 4; i++) {
    digitalWrite(COIL_PINS[i], ((pattern >> i) & 1) ? HIGH : LOW);
  }
}

void stepOnce(int8_t direction) {
  phase = (phase + 4 + direction) % 4;
  writeCoils(FULL_STEP[phase]);
  position += direction;
}

void printPattern(uint8_t pattern) {
  const char NAMES[4] = {'A', 'B', 'C', 'D'};
  for (uint8_t i = 0; i < 4; i++) {
    Serial.print(((pattern >> i) & 1) ? NAMES[i] : '-');
  }
}

void setup() {
  for (uint8_t i = 0; i < 4; i++) {
    pinMode(COIL_PINS[i], OUTPUT);
  }
  writeCoils(0);
  Serial.begin(115200);
  Serial.println(F("01_OneStep: full step, 2048 steps per turn"));
}

void loop() {
  for (uint16_t i = 0; i < QUARTER_TURN; i++) {
    stepOnce(1);
    if (i < SLOW_STEPS) {
      Serial.print(F("step "));
      Serial.print(position);
      Serial.print(F("  coils "));
      printPattern(FULL_STEP[phase]);
      Serial.print(F("  angle "));
      Serial.println(position * 360.0 / STEPS_PER_TURN, 3);
      delay(SLOW_MS);
    } else {
      delay(FAST_MS);
    }
  }
  writeCoils(0);                               // release: no current while it waits
  Serial.print(F("quarter turn done, angle "));
  Serial.println(position * 360.0 / STEPS_PER_TURN, 1);
  delay(PAUSE_MS);
}
