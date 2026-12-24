/*
  03_Quiet25kHz - Electronic101Lab - PWM MOSFET Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Same board, same duty cycles, but Timer1 runs at 25 kHz instead of about 490 Hz:
  above what we can hear (about 20 kHz), so the motor stops whining, and its current gets much smoother.

  Wiring: the same as 01_LedDimmer and 02_MotorSpeed (D9 = LEDs, D10 = motor, GND).

  Timer1, mode 10 (phase-correct PWM, TOP = ICR1), no prescaler (ATmega328P datasheet, section 16):
    f = 16 MHz / (2 x 1 x ICR1) = 16 000 000 / (2 x 320) = 25 000 Hz
  Duty cycle: OCR1A (D9) and OCR1B (D10) from 0 to ICR1 (320 steps instead of 255).
  Note: after this, analogWrite() on D9/D10 no longer works as usual. Pins 5 and 6 (Timer0, millis) are untouched.
  Cycle: LEDs and motor at 25, 50, 75 and 100 %, 3 s each. Serial Monitor at 115200 baud.
*/

const uint8_t LED_PWM_PIN = 9;          // OC1A
const uint8_t MOTOR_PWM_PIN = 10;       // OC1B
const uint16_t PWM_TOP = 320;           // 16 MHz / (2 x 320) = 25 kHz
const uint8_t PERCENTS[] = {25, 50, 75, 100};
const unsigned long HOLD_MS = 3000;

void pwm25kHzBegin() {
  pinMode(LED_PWM_PIN, OUTPUT);
  pinMode(MOTOR_PWM_PIN, OUTPUT);
  TCCR1A = 0;
  TCCR1B = 0;
  TCNT1 = 0;
  ICR1 = PWM_TOP;
  OCR1A = 0;
  OCR1B = 0;
  TCCR1A = _BV(COM1A1) | _BV(COM1B1) | _BV(WGM11);   // non-inverting on both pins, WGM11
  TCCR1B = _BV(WGM13) | _BV(CS10);                   // WGM13 (mode 10), clock / 1
}

void setPercent(uint8_t pin, uint8_t percent) {
  uint16_t value = (uint16_t)(((uint32_t)percent * PWM_TOP) / 100U);
  if (pin == LED_PWM_PIN) {
    OCR1A = value;
  } else {
    OCR1B = value;
  }
}

void setup() {
  Serial.begin(115200);
  pwm25kHzBegin();
  Serial.println(F("PWM MOSFET Board: Timer1 at 25 kHz on D9 (LEDs) and D10 (motor)"));
}

void loop() {
  for (uint8_t i = 0; i < sizeof(PERCENTS); i++) {
    setPercent(LED_PWM_PIN, PERCENTS[i]);
    setPercent(MOTOR_PWM_PIN, PERCENTS[i]);
    Serial.print(F("25 kHz, duty "));
    Serial.print(PERCENTS[i]);
    Serial.print(F(" %, compare value "));
    Serial.print(OCR1A);
    Serial.print(F(" of "));
    Serial.println(PWM_TOP);
    delay(HOLD_MS);
  }
}
