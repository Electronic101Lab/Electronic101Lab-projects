/*
  03_SafeLoad - Electronic101Lab - Fuse Demo Board Rev. A
  The UNO only turns the 12 V load on when the rails are healthy, and if a protector opens it switches the
  load OFF and stays off (latched) until you press the UNO's RESET button after fixing the cause.
  The fuses still do the protecting: the code only stops the board from trying again on its own.

  Wiring: the same as 02_RailWatch, plus
    J5-1  CTRL -> D9,  J5-2 GND -> GND
  The UNO's built-in LED blinks the fault code: 1 = RF1 (12V OUT), 2 = RF2 (5V OUT), 3 = F3 (load fuse).
*/

const uint8_t CTRL_PIN = 9;
const uint8_t OUT12_PIN = A0;
const uint8_t OUT5_PIN = A1;
const uint8_t LOAD_PIN = A2;
const long VREF_MV = 5000;
const long ADC_STEPS = 1024;
const long DIV_NUM = 37;               // 27k + 10k divider: x 3.7
const long DIV_DEN = 10;
const long RAIL12_OK_MV = 8000;
const long RAIL5_OK_MV = 4000;
const unsigned long CHECK_MS = 20;     // look at the rails 50 times per second
const unsigned long BLINK_MS = 250;
const unsigned long PAUSE_MS = 1500;

uint8_t fault = 0;                     // 0 = no fault, 1..3 = code above

long pinMillivolts(uint8_t pin) {
  return analogRead(pin) * VREF_MV / ADC_STEPS;
}

long railMillivolts(uint8_t pin) {
  return pinMillivolts(pin) * DIV_NUM / DIV_DEN;
}

uint8_t findFault() {
  if (railMillivolts(OUT12_PIN) < RAIL12_OK_MV) {
    return 1;
  }
  if (pinMillivolts(OUT5_PIN) < RAIL5_OK_MV) {
    return 2;
  }
  if (railMillivolts(LOAD_PIN) < RAIL12_OK_MV) {
    return 3;
  }
  return 0;
}

void blinkCode(uint8_t code) {
  for (uint8_t i = 0; i < code; i++) {
    digitalWrite(LED_BUILTIN, HIGH);
    delay(BLINK_MS);
    digitalWrite(LED_BUILTIN, LOW);
    delay(BLINK_MS);
  }
  delay(PAUSE_MS);
}

void setup() {
  pinMode(CTRL_PIN, OUTPUT);
  digitalWrite(CTRL_PIN, LOW);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
  fault = findFault();
  if (fault == 0) {
    digitalWrite(CTRL_PIN, HIGH);
    Serial.println(F("rails OK: load ON"));
  } else {
    Serial.print(F("not starting, fault "));
    Serial.println(fault);
  }
}

void loop() {
  if (fault != 0) {
    digitalWrite(CTRL_PIN, LOW);       // latched off until RESET
    blinkCode(fault);
    return;
  }
  fault = findFault();
  if (fault != 0) {
    digitalWrite(CTRL_PIN, LOW);
    Serial.print(F("FAULT "));
    Serial.print(fault);
    Serial.println(F(": load OFF, fix the cause, then press RESET"));
  }
  delay(CHECK_MS);
}
