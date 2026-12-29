/*
  01_FourStates - H-Bridge Motor Board Rev. A (Electronic101Lab)
  One DC motor, four states of an H-bridge (TI DRV8833, datasheet SLVSAR1E Table 1):

    AIN1 AIN2 | AOUT1 AOUT2 | what the motor does
     1    0   |   H     L   | FORWARD
     1    1   |   L     L   | BRAKE  (both low-side switches on: the motor is shorted)
     0    1   |   L     H   | REVERSE
     0    0   |   Z     Z   | COAST  (all four switches off: the motor spins down freely)

  Wiring (board -> Arduino UNO, jumper wires):
    J2-1 AIN1   -> D9
    J2-2 AIN2   -> D10
    J2-3 GND    -> GND
    J4-1 nSLEEP -> D8   (HIGH = driver awake; the DRV8833 has a 500k pull-down, so it sleeps if unplugged)
    J4-2 nFAULT -> D7   (open drain: LOW = overcurrent or overheating; we use the UNO's internal pull-up)
    J4-3 GND    -> GND
    J1 motor supply 5 V (+ and GND), J3 the motor (Adafruit 711, 130 size).
  The board is not built yet: designed in KiCad and compiled with arduino-cli --warnings all.
*/

const uint8_t AIN1_PIN = 9;
const uint8_t AIN2_PIN = 10;
const uint8_t SLEEP_PIN = 8;
const uint8_t FAULT_PIN = 7;
const uint16_t WAKE_MS = 1;        // datasheet tWAKE: up to 1 ms from nSLEEP high to the bridge on

struct State {
  const char *name;
  uint8_t in1;
  uint8_t in2;
  uint16_t ms;
};

const State STATES[] = {
  {"FORWARD", HIGH, LOW, 2000},
  {"BRAKE", HIGH, HIGH, 1000},
  {"REVERSE", LOW, HIGH, 2000},
  {"COAST", LOW, LOW, 1000},
};
const uint8_t N_STATES = sizeof(STATES) / sizeof(STATES[0]);

void setBridge(uint8_t in1, uint8_t in2) {
  digitalWrite(AIN1_PIN, in1);
  digitalWrite(AIN2_PIN, in2);
}

void setup() {
  pinMode(AIN1_PIN, OUTPUT);
  pinMode(AIN2_PIN, OUTPUT);
  setBridge(LOW, LOW);             // start in COAST: nothing moves
  pinMode(FAULT_PIN, INPUT_PULLUP);
  pinMode(SLEEP_PIN, OUTPUT);
  digitalWrite(SLEEP_PIN, HIGH);   // wake the DRV8833
  delay(WAKE_MS);
  Serial.begin(115200);
  Serial.println(F("H-Bridge Motor Board: FORWARD, BRAKE, REVERSE, COAST"));
}

void loop() {
  for (uint8_t i = 0; i < N_STATES; i++) {
    setBridge(STATES[i].in1, STATES[i].in2);
    Serial.print(STATES[i].name);
    Serial.print(F("  AIN1="));
    Serial.print(STATES[i].in1);
    Serial.print(F(" AIN2="));
    Serial.println(STATES[i].in2);
    delay(STATES[i].ms);
    if (digitalRead(FAULT_PIN) == LOW) {
      Serial.println(F("nFAULT is LOW: overcurrent or overheating"));
    }
  }
}
