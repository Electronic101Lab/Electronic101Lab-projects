/*
  02_MotorSoftStart - Electronic101Lab, Transistor Switch Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Wiring (Transistor Switch Board):
    D6   -> J2 pin 1 (MOTOR) -> R1 470 ohm -> base of Q1 (NPN)
    GND  -> J2 pin 3 (GND)   -> common ground with the 5 V load supply (J1)
    The motor (J3) is powered from J1 (external 5 V). D1 (1N4007) across the motor
    carries the motor current every time the transistor turns off (flyback diode).

  Pin 6 is a PWM pin on the UNO (Timer0, about 980 Hz). Instead of slamming the motor on,
  the duty cycle ramps up in RAMP_STEPS steps: a softer start-up current.
  Cycle: ramp up (about 1 s), run RUN_MS at full speed, stop for STOP_MS.
*/

const uint8_t MOTOR_PIN = 6;          // D6 -> R1 -> Q1 base (PWM)
const uint8_t RAMP_STEPS = 51;        // steps 0 ... 50
const uint8_t RAMP_STEP_SIZE = 5;     // duty cycle added per step
const uint8_t RAMP_DELAY_MS = 20;     // 51 steps x 20 ms = about 1 s ramp
const unsigned long RUN_MS = 3000;    // full speed time
const unsigned long STOP_MS = 2000;   // stopped time

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
  digitalWrite(MOTOR_PIN, LOW);       // motor off at start (R5 holds it off during reset)
}

void loop() {
  for (uint8_t step = 0; step < RAMP_STEPS; step++) {
    analogWrite(MOTOR_PIN, step * RAMP_STEP_SIZE);   // 0 ... 250
    delay(RAMP_DELAY_MS);
  }
  analogWrite(MOTOR_PIN, 255);        // full on (the pin stays HIGH)
  delay(RUN_MS);
  analogWrite(MOTOR_PIN, 0);          // off
  delay(STOP_MS);
}
