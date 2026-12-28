/*
  02_KnobMixer - RGB Mixer Board Rev. A (Electronic101Lab)
  Three knobs mix red, green and blue live, and the Serial Monitor prints the color as a web hex code.
  Wiring (board -> UNO):
    J1: 1 5V, 2 A0 (red knob), 3 A1 (green knob), 4 A2 (blue knob)
    J2: 1 D9 (red), 2 D10 (green), 3 D11 (blue), 4 GND
  analogRead gives 0-1023 (10 bits); analogWrite takes 0-255 (8 bits): drop the 2 lowest bits (>> 2).
  Common anode LED? Common lead to 5V and set COMMON_ANODE to true.
*/

const uint8_t RED_KNOB = A0;
const uint8_t GREEN_KNOB = A1;
const uint8_t BLUE_KNOB = A2;
const uint8_t RED_PIN = 9;     // PWM, through R1 330 ohm
const uint8_t GREEN_PIN = 10;  // PWM, through R2 150 ohm
const uint8_t BLUE_PIN = 11;   // PWM, through R3 150 ohm
const bool COMMON_ANODE = false;
const uint16_t PRINT_MS = 250;

uint8_t readKnob(uint8_t pin) {
  return analogRead(pin) >> 2;  // 0-1023 -> 0-255
}

void writeChannel(uint8_t pin, uint8_t value) {
  analogWrite(pin, COMMON_ANODE ? 255 - value : value);
}

void printHex(uint8_t value) {
  if (value < 16) {
    Serial.print('0');
  }
  Serial.print(value, HEX);
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  Serial.begin(115200);
  Serial.println(F("RGB Mixer Board: turn the knobs"));
}

void loop() {
  static uint32_t lastPrint = 0;
  uint8_t r = readKnob(RED_KNOB);
  uint8_t g = readKnob(GREEN_KNOB);
  uint8_t b = readKnob(BLUE_KNOB);
  writeChannel(RED_PIN, r);
  writeChannel(GREEN_PIN, g);
  writeChannel(BLUE_PIN, b);

  if (millis() - lastPrint >= PRINT_MS) {
    lastPrint = millis();
    Serial.print(F("R "));
    Serial.print(r);
    Serial.print(F("  G "));
    Serial.print(g);
    Serial.print(F("  B "));
    Serial.print(b);
    Serial.print(F("  ->  #"));
    printHex(r);
    printHex(g);
    printHex(b);
    Serial.println();
  }
}
