/*
  01_Sweep - Electronic101Lab, Servo Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Wiring (Servo Board):
    D9   -> J2 pin 3 (SIG)  -> servo signal (orange/yellow wire)
    GND  -> J2 pin 4 (GND)  -> common ground with the servo supply
    Servo red wire (V+) is powered from J1 (external 5 V), NOT from the UNO.

  The servo moves from MIN_ANGLE to MAX_ANGLE and back, one degree at a time.
  Pulses: 1000 us = MIN_ANGLE, 2000 us = MAX_ANGLE, one pulse every 20 ms (50 Hz, set by the Servo library).
*/
#include <Servo.h>

const uint8_t SERVO_PIN = 9;          // pin 9: Timer1 (analogWrite on 9 and 10 is disabled by the Servo library)
const uint16_t PULSE_MIN_US = 1000;   // standard servo range: 1 ms ...
const uint16_t PULSE_MAX_US = 2000;   // ... to 2 ms
const uint8_t MIN_ANGLE = 0;
const uint8_t MAX_ANGLE = 180;
const uint8_t STEP_DELAY_MS = 15;     // time per degree: about 2.7 s for a full sweep

Servo arm;

void setup() {
  arm.attach(SERVO_PIN, PULSE_MIN_US, PULSE_MAX_US);
}

void loop() {
  for (int angle = MIN_ANGLE; angle <= MAX_ANGLE; angle++) {
    arm.write(angle);
    delay(STEP_DELAY_MS);
  }
  for (int angle = MAX_ANGLE; angle >= MIN_ANGLE; angle--) {
    arm.write(angle);
    delay(STEP_DELAY_MS);
  }
}
