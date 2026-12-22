/*
  02_RailWatch - Electronic101Lab - Fuse Demo Board Rev. A
  Reads the three protected outputs and tells you WHICH protector opened.

  Wiring (board -> Arduino UNO), with 3 extra resistors on a breadboard:
    J2-1  12V OUT (after RF1)  -> 27k -> A0 -> 10k -> GND    (divider: 12 V becomes about 3.2 V)
    J4-1  LOAD +  (after F3)   -> 27k -> A2 -> 10k -> GND    (same divider)
    J3-1  5V OUT  (after RF2)  -> 10k -> A1                  (series resistor only: 5 V is already safe)
    any board GND              -> GND
  With 12 V DC on J1 the board's +12V rail is about 12 V minus two bridge diodes (BR1).
  Divider math: V_pin = V_rail x 10k / (27k + 10k), so V_rail = V_pin x 3.7.
*/

const uint8_t OUT12_PIN = A0;          // J2, after the radial PTC RF1
const uint8_t OUT5_PIN = A1;           // J3, after the SMD PTC RF2
const uint8_t LOAD_PIN = A2;           // J4-1, after the TR5 fuse F3
const long VREF_MV = 5000;             // default reference = the UNO's 5 V pin
const long ADC_STEPS = 1024;           // 10 bits
const long DIV_NUM = 37;               // (27k + 10k) / 10k = 3.7 = 37 / 10
const long DIV_DEN = 10;
const long RAIL12_OK_MV = 8000;        // below this, the 12 V side is "gone"
const long RAIL5_OK_MV = 4000;         // below this, the 5 V output is "gone"
const unsigned long PRINT_MS = 500;

long pinMillivolts(uint8_t pin) {
  return analogRead(pin) * VREF_MV / ADC_STEPS;
}

long railMillivolts(uint8_t pin) {
  return pinMillivolts(pin) * DIV_NUM / DIV_DEN;
}

void printVolts(long mv) {
  Serial.print(mv / 1000);
  Serial.print('.');
  long dec = (mv % 1000) / 10;
  if (dec < 10) {
    Serial.print('0');
  }
  Serial.print(dec);
  Serial.print(F(" V"));
}

void setup() {
  Serial.begin(9600);
  Serial.println(F("02_RailWatch: 12V OUT, 5V OUT, LOAD+"));
}

void loop() {
  long out12 = railMillivolts(OUT12_PIN);
  long load = railMillivolts(LOAD_PIN);
  long out5 = pinMillivolts(OUT5_PIN);
  Serial.print(F("12V OUT "));
  printVolts(out12);
  Serial.print(F("  5V OUT "));
  printVolts(out5);
  Serial.print(F("  LOAD+ "));
  printVolts(load);
  Serial.print(F("  -> "));
  bool ok12 = out12 >= RAIL12_OK_MV;
  bool okLoad = load >= RAIL12_OK_MV;
  bool ok5 = out5 >= RAIL5_OK_MV;
  if (!ok12 && !okLoad && !ok5) {
    Serial.println(F("no input: check J1 and F1"));
  } else {
    if (!ok12) {
      Serial.print(F("RF1 tripped  "));
    }
    if (!ok5) {
      Serial.print(F("RF2 tripped  "));
    }
    if (!okLoad) {
      Serial.print(F("F3 open  "));
    }
    if (ok12 && ok5 && okLoad) {
      Serial.print(F("all OK"));
    }
    Serial.println();
  }
  delay(PRINT_MS);
}
