/*
  02_KnobServo - Electronic101Lab, Servo Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Wiring (Servo Board):
    D9   -> J2 pin 3 (SIG)  -> servo signal
    A0   -> J2 pin 2 (POT)  -> RV1 wiper (10 k potentiometer)
    5V   -> J2 pin 1 (5V)   -> RV1 top end (the pot is powered by the UNO, the servo is not)
    GND  -> J2 pin 4 (GND)  -> common ground

  Turn the knob, the servo follows: 0..1023 from the ADC becomes 1000..2000 us.
  Only pulses that change by more than DEADBAND_US are sent, so ADC noise does not make the servo jitter.
*/
#include <Servo.h>

const uint8_t SERVO_PIN = 9;
const uint8_t KNOB_PIN = A0;
const uint16_t PULSE_MIN_US = 1000;
const uint16_t PULSE_MAX_US = 2000;
const uint16_t ADC_MAX = 1023;        // 10-bit ADC on the UNO R3
const uint8_t DEADBAND_US = 8;        // ignore changes smaller than this (about 1.4 degrees)
const uint8_t LOOP_DELAY_MS = 20;     // one new reading per servo frame (20 ms)

Servo arm;
uint16_t lastPulse = 0;

void setup() {
  arm.attach(SERVO_PIN, PULSE_MIN_US, PULSE_MAX_US);
}

void loop() {
  uint16_t raw = analogRead(KNOB_PIN);
  uint16_t pulse = map(raw, 0, ADC_MAX, PULSE_MIN_US, PULSE_MAX_US);
  if (abs((int)pulse - (int)lastPulse) > DEADBAND_US) {
    arm.writeMicroseconds(pulse);
    lastPulse = pulse;
  }
  delay(LOOP_DELAY_MS);
}
