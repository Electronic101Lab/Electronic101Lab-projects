/*
  01_LedDimmer - Electronic101Lab - PWM MOSFET Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Dim a bank of 8 red LEDs (about 75 mA in total) with PWM through a logic-level MOSFET.

  Wiring (board -> Arduino UNO):
    J2-1  LED_PWM    -> D9   (D9 -> R1 100 ohm -> gate of Q1 IRLZ44N; R3 10k holds the gate low)
    J2-3  GND        -> GND  (common ground with the 5 V load supply)
    J1    +5V / GND  -> a 5 V supply for the loads (the LEDs and the motor never run from the UNO pin)

  analogWrite(9, value) on the UNO: Timer1, about 490 Hz (16 MHz / 64 / 510).
  value 0 ... 255 = duty cycle 0 ... 100 %. The LEDs are fully ON or fully OFF; only the fraction of time changes.
  Cycle: 0 -> 25 -> 50 -> 75 -> 100 % (2 s each), then a smooth fade up and down.
  Serial Monitor at 115200 baud: prints the value, the duty cycle and the average LED current.
*/

const uint8_t LED_PWM_PIN = 9;          // D9 -> R1 -> Q1 gate (Timer1, OC1A)
const float BANK_CURRENT_MA = 75.0;     // 8 x (5 V - 1.9 V) / 330 ohm, from the LED and resistor datasheets
const uint8_t STEPS[] = {0, 64, 128, 191, 255};   // 0, 25, 50, 75, 100 %
const unsigned long HOLD_MS = 2000;     // time on each step
const uint8_t FADE_DELAY_MS = 8;        // 256 steps x 8 ms = about 2 s per fade

void setDuty(uint8_t value) {
  analogWrite(LED_PWM_PIN, value);
  float duty = value * 100.0 / 255.0;
  Serial.print(F("analogWrite "));
  Serial.print(value);
  Serial.print(F(" = "));
  Serial.print(duty, 1);
  Serial.print(F(" % duty, average LED current about "));
  Serial.print(BANK_CURRENT_MA * duty / 100.0, 1);
  Serial.println(F(" mA"));
}

void setup() {
  pinMode(LED_PWM_PIN, OUTPUT);
  digitalWrite(LED_PWM_PIN, LOW);       // LEDs off at start (R3 also holds the gate low during reset)
  Serial.begin(115200);
  Serial.println(F("PWM MOSFET Board: LED dimmer on D9 (about 490 Hz)"));
}

void loop() {
  for (uint8_t i = 0; i < sizeof(STEPS); i++) {
    setDuty(STEPS[i]);
    delay(HOLD_MS);
  }
  for (int value = 255; value >= 0; value--) {     // fade down
    analogWrite(LED_PWM_PIN, value);
    delay(FADE_DELAY_MS);
  }
  for (int value = 0; value <= 255; value++) {     // fade up
    analogWrite(LED_PWM_PIN, value);
    delay(FADE_DELAY_MS);
  }
}
