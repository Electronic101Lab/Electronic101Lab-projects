/*
  01_LoadSwitch - Electronic101Lab - Fuse Demo Board Rev. A
  The UNO switches the board's 12 V load (J4) on and off through the logic-level MOSFET Q1 (IRLZ44N).

  Wiring (board -> Arduino UNO):
    J5-1  CTRL  -> D9   (HIGH = load on; R3 10k pulls the gate low if this wire falls off)
    J5-2  GND   -> GND  (common ground: the UNO is powered by USB, the board by its own 12 V on J1)

  The load on J4 is fed from +12V through F3 (TR5, time-lag 0.5 A).
*/

const uint8_t CTRL_PIN = 9;
const unsigned long ON_MS = 2000;
const unsigned long OFF_MS = 2000;

void setup() {
  pinMode(CTRL_PIN, OUTPUT);
  digitalWrite(CTRL_PIN, LOW);      // start with the load off
  Serial.begin(9600);
  Serial.println(F("01_LoadSwitch: load on J4 toggles every 2 s"));
}

void loop() {
  digitalWrite(CTRL_PIN, HIGH);
  Serial.println(F("load ON"));
  delay(ON_MS);
  digitalWrite(CTRL_PIN, LOW);
  Serial.println(F("load OFF"));
  delay(OFF_MS);
}
