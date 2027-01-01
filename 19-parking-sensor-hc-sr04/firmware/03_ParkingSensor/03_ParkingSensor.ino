/*
  03_ParkingSensor - Electronic101Lab - Parking Sensor Board Rev. A
  A parking sensor: the LED bar shows the distance and the beeps get faster as you get closer.
  Under 10 cm the tone stays on (STOP). No beeps at 100 cm or more.

  Wiring (board -> Arduino UNO):
    J1-1 +5V -> 5V    J1-2 GND -> GND    J1-3 TRIG -> D9    J1-4 ECHO -> D10
    J1-5 BUZZ -> D8   (R1 1k -> Q1 PN2222A -> BZ1 CEM-1206S passive buzzer)
    J2-1..4 BAR1..BAR4 -> D3..D6 (green, green, yellow, red)
  Beep period = distance x 8 ms: 100 cm -> 800 ms, 50 cm -> 400 ms, 20 cm -> 160 ms.
  No echo for 3 pings in a row = "nothing there". A soft or angled obstacle can do that too:
  this sensor helps you park, it does not replace looking.
  Everything runs with millis(): no delay() in the loop.
*/

const uint8_t TRIG_PIN = 9;
const uint8_t ECHO_PIN = 10;
const uint8_t BUZZ_PIN = 8;
const uint8_t LED_PINS[] = {3, 4, 5, 6};
const uint8_t LED_COUNT = sizeof(LED_PINS);
const uint16_t BAND_CM[] = {80, 50, 30, 15};
const unsigned int TRIG_US = 10;
const unsigned long ECHO_TIMEOUT_US = 25000UL;
const unsigned long SOUND_M_PER_S = 343;
const unsigned long PING_MS = 60;                // HC-SR04: at least 60 ms between pings
const uint16_t BEEP_FROM_CM = 100;               // start beeping under this
const uint16_t STOP_CM = 10;                     // steady tone under this
const unsigned long MS_PER_CM = 8;               // beep period = distance x 8 ms
const unsigned int BEEP_HZ = 2400;               // CEM-1206S rated frequency
const unsigned long BEEP_MS = 50;
const uint8_t MISS_LIMIT = 3;                    // pings without echo before "nothing there"

uint16_t distance = 0;                           // last good distance, 0 = nothing seen
uint8_t misses = 0;
unsigned long lastPing = 0;
unsigned long lastBeep = 0;
bool steady = false;                             // true while the STOP tone is on

uint16_t distanceCm() {                          // 0 = no echo
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(TRIG_US);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long us = pulseInLong(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);
  return (uint16_t)((us * SOUND_M_PER_S + 10000UL) / 20000UL);   // rounded; 0 us -> 0
}

void showBar(uint16_t cm) {
  uint8_t lit = 0;
  if (cm > 0) {
    for (uint8_t i = 0; i < LED_COUNT; i++) {
      if (cm < BAND_CM[i]) {
        lit++;
      }
    }
  }
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    digitalWrite(LED_PINS[i], i < lit ? HIGH : LOW);
  }
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(BUZZ_PIN, OUTPUT);
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    pinMode(LED_PINS[i], OUTPUT);
  }
}

void loop() {
  unsigned long now = millis();
  if (now - lastPing >= PING_MS) {
    lastPing = now;
    uint16_t cm = distanceCm();
    if (cm > 0) {
      distance = cm;
      misses = 0;
    } else if (misses < MISS_LIMIT) {
      misses++;
      if (misses == MISS_LIMIT) {
        distance = 0;                            // 3 pings with no echo: nothing seen
      }
    }
    showBar(distance);
  }

  if (distance == 0 || distance >= BEEP_FROM_CM) {
    if (steady) {
      noTone(BUZZ_PIN);
      steady = false;
    }
  } else if (distance < STOP_CM) {
    if (!steady) {
      tone(BUZZ_PIN, BEEP_HZ);                   // STOP: steady tone
      steady = true;
    }
  } else {
    if (steady) {
      noTone(BUZZ_PIN);
      steady = false;
    }
    if (now - lastBeep >= distance * MS_PER_CM) {
      lastBeep = now;
      tone(BUZZ_PIN, BEEP_HZ, BEEP_MS);          // one short beep
    }
  }
}
