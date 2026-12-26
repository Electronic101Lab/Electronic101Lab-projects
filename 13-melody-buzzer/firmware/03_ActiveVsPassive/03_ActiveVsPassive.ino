/*
  03_ActiveVsPassive - Melody Buzzer Board Rev. A (Electronic101Lab)
  The same melody, twice:
    1. PASSIVE buzzer (BZ1 CEM-1206S, D8): tone() sets the frequency, so you hear the tune.
    2. ACTIVE buzzer (BZ2 CMI-1295-05TH, D7): it has its own oscillator inside. The pin can
       only switch its power ON and OFF, so you hear the rhythm, every note at the
       buzzer's own pitch (2.4 kHz rated). It cannot play a tune.

  Wiring (headers -> Arduino UNO R3): J1 = 5V, D2 (button to GND), GND;
  J2 = D7 (active buzzer via Q2), D8 (passive buzzer via Q1), D9 (LED).
  Board not built yet: compiled with arduino-cli, --warnings all, 0 warnings.
*/

const uint8_t PASSIVE_PIN = 8;
const uint8_t ACTIVE_PIN = 7;
const uint8_t START_PIN = 2;
const uint8_t NOTE_LED_PIN = 9;
const uint16_t BEAT_MS = 400;

const uint16_t MELODY[] = {523, 523, 784, 784, 880, 880, 784, 698, 698, 659, 659, 587, 587, 523};
const uint8_t BEATS[] = {1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2};
const uint8_t MELODY_LEN = sizeof(MELODY) / sizeof(MELODY[0]);

void playPassive() {
  for (uint8_t i = 0; i < MELODY_LEN; i++) {
    const uint16_t lengthMs = BEATS[i] * BEAT_MS;
    const uint16_t soundMs = lengthMs * 9 / 10;
    digitalWrite(NOTE_LED_PIN, HIGH);
    tone(PASSIVE_PIN, MELODY[i], soundMs);    // the pin makes the wave: any frequency
    delay(soundMs);
    digitalWrite(NOTE_LED_PIN, LOW);
    delay(lengthMs - soundMs);
  }
}

void playActive() {
  for (uint8_t i = 0; i < MELODY_LEN; i++) {
    const uint16_t lengthMs = BEATS[i] * BEAT_MS;
    const uint16_t soundMs = lengthMs * 9 / 10;
    digitalWrite(NOTE_LED_PIN, HIGH);
    digitalWrite(ACTIVE_PIN, HIGH);           // power ON: its own oscillator beeps
    delay(soundMs);
    digitalWrite(ACTIVE_PIN, LOW);            // power OFF: silence
    digitalWrite(NOTE_LED_PIN, LOW);
    delay(lengthMs - soundMs);                // MELODY[i] is never used: the pitch can't change
  }
}

void setup() {
  pinMode(ACTIVE_PIN, OUTPUT);
  pinMode(START_PIN, INPUT_PULLUP);
  pinMode(NOTE_LED_PIN, OUTPUT);
  Serial.begin(115200);
  Serial.println(F("Press the button on D2: passive first, then active."));
}

void loop() {
  if (digitalRead(START_PIN) == LOW) {
    Serial.println(F("1. Passive buzzer + tone(): the tune"));
    playPassive();
    delay(800);
    Serial.println(F("2. Active buzzer + ON/OFF: only the rhythm"));
    playActive();
    Serial.println(F("Done."));
    while (digitalRead(START_PIN) == LOW) {
      // wait until the button is released
    }
    delay(50);
  }
}
