/*
  01_NoteScale - Melody Buzzer Board Rev. A (Electronic101Lab)
  Plays the C major scale (C5 to C6) on the PASSIVE buzzer and prints, for every note,
  the frequency you asked for and how long one wave lasts.

  Wiring (board headers -> Arduino UNO R3):
    J1-1 5V, J1-2 D2 (START: push button SW1 to GND, internal pull-up), J1-3 GND
    J2-1 D7 (ACTIVE: 1 k -> Q2 base, PN2222A; BZ2 CMI-1295-05TH from +5 V to the collector)
    J2-2 D8 (PASSIVE: 1 k -> Q1 base, PN2222A; BZ1 CEM-1206S from +5 V to the collector)
    J2-3 D9 (NOTE LED: 330 ohm -> red LED D3 -> GND)

  How tone() makes a note: it flips the pin HIGH and LOW, once every half wave.
  One wave at 523 Hz lasts 1,000,000 / 523 = 1912 us, so the pin flips every 956 us.
  Board not built yet: compiled with arduino-cli, --warnings all, 0 warnings.
*/

const uint8_t PASSIVE_PIN = 8;
const uint8_t NOTE_LED_PIN = 9;
const uint16_t NOTE_MS = 400;     // how long each note sounds
const uint16_t GAP_MS = 100;      // silence between notes

void printNote(const char* name, uint16_t hz) {
  const uint32_t waveUs = 1000000UL / hz;   // one full wave
  Serial.print(name);
  Serial.print(F(": "));
  Serial.print(hz);
  Serial.print(F(" Hz, one wave = "));
  Serial.print(waveUs);
  Serial.print(F(" us, the pin flips every "));
  Serial.print(waveUs / 2);
  Serial.println(F(" us"));
}

void setup() {
  pinMode(NOTE_LED_PIN, OUTPUT);
  Serial.begin(115200);
  Serial.println(F("Melody Buzzer Board: C major scale on D8"));
}

// C major scale, octave 5 (equal temperament, A4 = 440 Hz), rounded to whole hertz
const uint16_t SCALE_HZ[] = {523, 587, 659, 698, 784, 880, 988, 1047};
const char* const SCALE_NAME[] = {"C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6"};
const uint8_t SCALE_LEN = sizeof(SCALE_HZ) / sizeof(SCALE_HZ[0]);

void loop() {
  for (uint8_t i = 0; i < SCALE_LEN; i++) {
    printNote(SCALE_NAME[i], SCALE_HZ[i]);
    digitalWrite(NOTE_LED_PIN, HIGH);
    tone(PASSIVE_PIN, SCALE_HZ[i], NOTE_MS);   // returns at once; the timer keeps the note going
    delay(NOTE_MS + GAP_MS);
    digitalWrite(NOTE_LED_PIN, LOW);
  }
  Serial.println();
  delay(1500);
}
