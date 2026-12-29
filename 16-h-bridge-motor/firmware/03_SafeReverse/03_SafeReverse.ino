/*
  03_SafeReverse - H-Bridge Motor Board Rev. A (Electronic101Lab)
  Never flip a spinning motor straight into reverse: its back-EMF adds to the supply and the current jumps.
  This sketch changes direction in three steps, all with millis() (no delay in the loop):
    1. ramp the speed down to 0 in RAMP_MS
    2. BRAKE (AIN1 = AIN2 = 1) for BRAKE_MS: the motor's own voltage stops it
    3. ramp up the other way
  It also watches nFAULT: if the DRV8833 reports overcurrent or overheating, the sketch puts the
  driver to sleep for FAULT_REST_MS and starts again from zero.
  Send 'f' (forward), 'r' (reverse), 'b' (brake) or 'c' (coast) in the Serial Monitor (115200 baud).

  Wiring: AIN1 -> D9, AIN2 -> D10, nSLEEP -> D8, nFAULT -> D7, GND -> GND (see 01_FourStates).
  The board is not built yet: designed in KiCad and compiled with arduino-cli --warnings all.
*/

const uint8_t AIN1_PIN = 9;
const uint8_t AIN2_PIN = 10;
const uint8_t SLEEP_PIN = 8;
const uint8_t FAULT_PIN = 7;
const uint8_t FULL = 255;
const uint16_t RAMP_MS = 510;      // 0 <-> full speed: 255 PWM steps x 2 ms
const uint16_t BRAKE_MS = 150;
const uint16_t FAULT_REST_MS = 1000;

enum Mode : uint8_t { RUN, STOPPING, BRAKING, RESTING };

Mode mode = RUN;
int8_t dir = 1;                    // direction we are driving now: +1 forward, -1 reverse, 0 none
int8_t wanted = 1;                 // direction we want
bool coastWanted = false;
uint8_t duty = 0;
uint32_t modeStart = 0;
uint32_t lastRamp = 0;

void drive(int8_t d, uint8_t level) {        // slow-decay PWM (datasheet Table 2)
  if (d > 0) {
    digitalWrite(AIN1_PIN, HIGH);
    analogWrite(AIN2_PIN, FULL - level);
  } else if (d < 0) {
    digitalWrite(AIN2_PIN, HIGH);
    analogWrite(AIN1_PIN, FULL - level);
  }
}

void brake() {
  digitalWrite(AIN1_PIN, HIGH);
  digitalWrite(AIN2_PIN, HIGH);
}

void coast() {
  digitalWrite(AIN1_PIN, LOW);
  digitalWrite(AIN2_PIN, LOW);
}

void setMode(Mode m) {
  mode = m;
  modeStart = millis();
}

void readCommand() {
  if (!Serial.available()) {
    return;
  }
  char c = (char)Serial.read();
  if (c == 'f' || c == 'r') {
    wanted = (c == 'f') ? 1 : -1;
    coastWanted = false;
    if (wanted != dir && mode == RUN) {
      setMode(STOPPING);
    }
  } else if (c == 'b') {
    wanted = 0;
    coastWanted = false;
    setMode(STOPPING);
  } else if (c == 'c') {
    wanted = 0;
    coastWanted = true;
    duty = 0;
    dir = 0;
    coast();
    setMode(RUN);
  } else {
    return;
  }
  Serial.print(F("command "));
  Serial.println(c);
}

void setup() {
  pinMode(AIN1_PIN, OUTPUT);
  pinMode(AIN2_PIN, OUTPUT);
  coast();
  pinMode(FAULT_PIN, INPUT_PULLUP);
  pinMode(SLEEP_PIN, OUTPUT);
  digitalWrite(SLEEP_PIN, HIGH);
  delay(1);                        // tWAKE, up to 1 ms
  Serial.begin(115200);
  Serial.println(F("f = forward, r = reverse, b = brake, c = coast"));
  dir = wanted;
}

void loop() {
  uint32_t now = millis();
  readCommand();

  if (mode != RESTING && digitalRead(FAULT_PIN) == LOW) {
    coast();
    digitalWrite(SLEEP_PIN, LOW);
    duty = 0;
    Serial.println(F("FAULT: overcurrent or overheating, resting"));
    setMode(RESTING);
  }

  const uint16_t stepMs = RAMP_MS / FULL;       // 2 ms per PWM step
  switch (mode) {
    case RUN:
      if (!coastWanted && dir != 0 && duty < FULL && now - lastRamp >= stepMs) {
        lastRamp = now;
        duty++;
        drive(dir, duty);
      }
      break;
    case STOPPING:                                // 1. ramp down
      if (duty == 0) {
        brake();
        Serial.println(F("brake"));
        setMode(BRAKING);
      } else if (now - lastRamp >= stepMs) {
        lastRamp = now;
        duty--;
        drive(dir, duty);
      }
      break;
    case BRAKING:                                 // 2. brake, then 3. ramp up the other way
      if (wanted != 0 && now - modeStart >= BRAKE_MS) {
        dir = wanted;
        Serial.println(dir > 0 ? F("forward") : F("reverse"));
        setMode(RUN);
      }
      break;
    case RESTING:
      if (now - modeStart >= FAULT_REST_MS) {
        digitalWrite(SLEEP_PIN, HIGH);
        delay(1);
        dir = wanted;
        setMode(RUN);
      }
      break;
  }
}
