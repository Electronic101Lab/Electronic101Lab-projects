/*
  02_TwinkleMelody - Melody Buzzer Board Rev. A (Electronic101Lab)
  Press the button (SW1 on D2) and the PASSIVE buzzer plays the first two lines of
  "Twinkle Twinkle Little Star" (traditional melody, public domain). The red LED on D9
  lights during every note.

  A melody is just two lists: WHICH frequency (the note) and HOW LONG (the beat).
  Each note sounds for 90 % of its beat; the last 10 % is silence, so two equal notes
  in a row (C C, G G) are heard as two notes and not as one long one.

  Wiring (headers -> Arduino UNO R3): J1 = 5V, D2 (button to GND), GND;
  J2 = D7 (active buzzer via Q2, not used here), D8 (passive buzzer via Q1), D9 (LED).
  Board not built yet: compiled with arduino-cli, --warnings all, 0 warnings.
*/

const uint8_t PASSIVE_PIN = 8;
const uint8_t START_PIN = 2;
const uint8_t NOTE_LED_PIN = 9;
const uint16_t BEAT_MS = 400;     // one quarter note (150 beats per minute)

// note frequencies, octave 5 (equal temperament, A4 = 440 Hz)
const uint16_t NOTE_C5 = 523;
const uint16_t NOTE_D5 = 587;
const uint16_t NOTE_E5 = 659;
const uint16_t NOTE_F5 = 698;
const uint16_t NOTE_G5 = 784;
const uint16_t NOTE_A5 = 880;

const uint16_t MELODY[] = {
  NOTE_C5, NOTE_C5, NOTE_G5, NOTE_G5, NOTE_A5, NOTE_A5, NOTE_G5,
  NOTE_F5, NOTE_F5, NOTE_E5, NOTE_E5, NOTE_D5, NOTE_D5, NOTE_C5
};
const uint8_t BEATS[] = {1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2};   // 1 = quarter, 2 = half
const uint8_t MELODY_LEN = sizeof(MELODY) / sizeof(MELODY[0]);

void playMelody() {
  for (uint8_t i = 0; i < MELODY_LEN; i++) {
    const uint16_t lengthMs = BEATS[i] * BEAT_MS;
    const uint16_t soundMs = lengthMs * 9 / 10;
    digitalWrite(NOTE_LED_PIN, HIGH);
    tone(PASSIVE_PIN, MELODY[i], soundMs);
    delay(soundMs);
    digitalWrite(NOTE_LED_PIN, LOW);
    delay(lengthMs - soundMs);
  }
  noTone(PASSIVE_PIN);
}

void setup() {
  pinMode(START_PIN, INPUT_PULLUP);   // pressed = LOW
  pinMode(NOTE_LED_PIN, OUTPUT);
  Serial.begin(115200);
  Serial.print(F("Twinkle: "));
  Serial.print(MELODY_LEN);
  Serial.println(F(" notes. Press the button on D2."));
}

void loop() {
  if (digitalRead(START_PIN) == LOW) {
    Serial.println(F("Playing..."));
    playMelody();
    Serial.println(F("Done."));
    while (digitalRead(START_PIN) == LOW) {
      // wait until the button is released
    }
    delay(50);   // simple debounce
  }
}
