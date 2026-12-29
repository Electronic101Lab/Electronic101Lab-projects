/*
  02_SpeedAndDirection - H-Bridge Motor Board Rev. A (Electronic101Lab)
  One number, -255 to +255: the sign is the direction, the size is the speed.
  PWM with SLOW decay (DRV8833 datasheet SLVSAR1E Table 2):
    forward: AIN1 = 1, AIN2 = PWM   -> during the "off" part the bridge brakes (1,1)
    reverse: AIN1 = PWM, AIN2 = 1
  So the pin that PWMs is LOW for the "drive" part: analogWrite(pin, 255 - speed).
  Set SLOW_DECAY = false for FAST decay (PWM one input, the other LOW: the "off" part coasts).
  The sketch sweeps -255 .. +255 and back (a triangle), one step every 20 ms, with millis().

  Wiring: AIN1 -> D9, AIN2 -> D10, nSLEEP -> D8, nFAULT -> D7, GND -> GND (see 01_FourStates).
  D9 and D10 are PWM pins on the UNO (Timer1, about 490 Hz with analogWrite).
  The board is not built yet: designed in KiCad and compiled with arduino-cli --warnings all.
*/

const uint8_t AIN1_PIN = 9;
const uint8_t AIN2_PIN = 10;
const uint8_t SLEEP_PIN = 8;
const uint8_t FAULT_PIN = 7;
const bool SLOW_DECAY = true;
const int16_t MAX_SPEED = 255;
const uint16_t STEP_MS = 20;       // 510 steps per sweep -> about 10 s each way
const uint16_t PRINT_MS = 250;

int16_t speed = 0;
int8_t stepDir = 1;
uint32_t lastStep = 0;
uint32_t lastPrint = 0;

void setMotor(int16_t s) {
  s = constrain(s, -MAX_SPEED, MAX_SPEED);
  uint8_t duty = (uint8_t)abs(s);
  if (SLOW_DECAY) {
    if (s >= 0) {                  // forward: AIN1 high, AIN2 PWM (low = drive)
      digitalWrite(AIN1_PIN, HIGH);
      analogWrite(AIN2_PIN, MAX_SPEED - duty);
    } else {                       // reverse: AIN2 high, AIN1 PWM (low = drive)
      digitalWrite(AIN2_PIN, HIGH);
      analogWrite(AIN1_PIN, MAX_SPEED - duty);
    }
  } else {
    if (s >= 0) {                  // forward: AIN1 PWM, AIN2 low
      digitalWrite(AIN2_PIN, LOW);
      analogWrite(AIN1_PIN, duty);
    } else {                       // reverse: AIN2 PWM, AIN1 low
      digitalWrite(AIN1_PIN, LOW);
      analogWrite(AIN2_PIN, duty);
    }
  }
}

void setup() {
  pinMode(AIN1_PIN, OUTPUT);
  pinMode(AIN2_PIN, OUTPUT);
  digitalWrite(AIN1_PIN, LOW);
  digitalWrite(AIN2_PIN, LOW);
  pinMode(FAULT_PIN, INPUT_PULLUP);
  pinMode(SLEEP_PIN, OUTPUT);
  digitalWrite(SLEEP_PIN, HIGH);
  delay(1);                        // tWAKE, up to 1 ms
  Serial.begin(115200);
  Serial.println(F("speed -255..255: sign = direction, size = speed"));
}

void loop() {
  uint32_t now = millis();
  if (now - lastStep >= STEP_MS) {
    lastStep = now;
    speed += stepDir;
    if (speed >= MAX_SPEED || speed <= -MAX_SPEED) {
      stepDir = -stepDir;
    }
    setMotor(speed);
  }
  if (now - lastPrint >= PRINT_MS) {
    lastPrint = now;
    Serial.print(F("speed "));
    Serial.print(speed);
    Serial.print(F("  ("));
    Serial.print((int32_t)speed * 100 / MAX_SPEED);
    Serial.print(F(" %)"));
    if (digitalRead(FAULT_PIN) == LOW) {
      Serial.print(F("  FAULT"));
    }
    Serial.println();
  }
}
