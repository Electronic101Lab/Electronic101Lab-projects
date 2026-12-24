/*
  02_MotorSpeed - Electronic101Lab - PWM MOSFET Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Set the speed of a small DC motor with PWM through a logic-level MOSFET, from the Serial Monitor.

  Wiring (board -> Arduino UNO):
    J2-2  MOTOR_PWM  -> D10  (D10 -> R2 100 ohm -> gate of Q2 IRLZ44N; R4 10k holds the gate low)
    J2-3  GND        -> GND  (common ground with the 5 V load supply)
    J3    M+ / M-    -> the DC motor; D1 (1N5819 Schottky) across it carries the current when Q2 turns off
    J1    +5V / GND  -> a 5 V supply for the loads

  analogWrite(10, value): Timer1, about 490 Hz. Commands (Serial Monitor, 115200 baud, any line ending):
    0 ... 9  -> 0 %, 11 %, 22 % ... 100 % duty cycle
  A small motor may not start below some duty cycle (friction): when it starts from a stop, the sketch gives it
  a short kick at 100 % (KICK_MS) and then drops to the speed you asked for.
*/

const uint8_t MOTOR_PWM_PIN = 10;       // D10 -> R2 -> Q2 gate (Timer1, OC1B)
const unsigned long KICK_MS = 150;      // full power for 150 ms when starting from a stop
uint8_t current = 0;                    // last analogWrite value

void setSpeed(uint8_t value) {
  if (current == 0 && value > 0) {      // starting from a stop: kick
    analogWrite(MOTOR_PWM_PIN, 255);
    delay(KICK_MS);
  }
  analogWrite(MOTOR_PWM_PIN, value);
  current = value;
  Serial.print(F("motor: analogWrite "));
  Serial.print(value);
  Serial.print(F(" = "));
  Serial.print(value * 100.0 / 255.0, 0);
  Serial.println(F(" % duty"));
}

void setup() {
  pinMode(MOTOR_PWM_PIN, OUTPUT);
  digitalWrite(MOTOR_PWM_PIN, LOW);     // motor off at start
  Serial.begin(115200);
  Serial.println(F("PWM MOSFET Board: motor speed on D10. Type 0-9."));
}

void loop() {
  if (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c >= '0' && c <= '9') {
      uint8_t level = (uint8_t)(c - '0');                  // 0 ... 9
      setSpeed((uint8_t)((level * 255U) / 9U));           // 0 ... 255
    }
  }
}
