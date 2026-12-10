/*
  03_PulseByHand - Electronic101Lab, Servo Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  The same signal the Servo library makes, written by hand, so you can see it:
  a HIGH pulse of 1 to 2 ms, repeated every 20 ms (50 times per second).
    1000 us -> one end, 1500 us -> center, 2000 us -> the other end.
  Every 2 s the pulse width changes: 1000 -> 1500 -> 2000 -> 1500 -> ...

  Wiring: D9 -> J2 pin 3 (SIG), GND -> J2 pin 4. Servo powered from J1.
  Teaching sketch only: while it waits, the UNO can do nothing else (the library does this in the background).
*/
const uint8_t SERVO_PIN = 9;
const uint16_t FRAME_US = 20000;            // 20 ms frame = 50 Hz
const uint16_t PULSES_US[] = {1000, 1500, 2000, 1500};
const uint8_t N_PULSES = sizeof(PULSES_US) / sizeof(PULSES_US[0]);
const uint8_t FRAMES_PER_STEP = 100;        // 100 frames x 20 ms = 2 s on each position

void setup() {
  pinMode(SERVO_PIN, OUTPUT);
  digitalWrite(SERVO_PIN, LOW);
}

void sendFrame(uint16_t highUs) {
  digitalWrite(SERVO_PIN, HIGH);
  delayMicroseconds(highUs);
  digitalWrite(SERVO_PIN, LOW);
  // rest of the 20 ms frame. delayMicroseconds() is only accurate up to 16383 us, so split it: ms + us
  uint16_t restUs = FRAME_US - highUs;
  delay(restUs / 1000);
  delayMicroseconds(restUs % 1000);
}

void loop() {
  for (uint8_t i = 0; i < N_PULSES; i++) {
    for (uint8_t f = 0; f < FRAMES_PER_STEP; f++) {
      sendFrame(PULSES_US[i]);
    }
  }
}
