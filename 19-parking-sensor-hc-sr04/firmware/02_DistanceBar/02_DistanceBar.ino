/*
  02_DistanceBar - Electronic101Lab - Parking Sensor Board Rev. A
  The closer the obstacle, the more LEDs light up (green, green, yellow, red).

  Wiring (board -> Arduino UNO):
    J1-1 +5V -> 5V    J1-2 GND -> GND    J1-3 TRIG -> D9    J1-4 ECHO -> D10
    J2-1 BAR1 -> D3 (D1 green)   J2-2 BAR2 -> D4 (D2 green)
    J2-3 BAR3 -> D5 (D3 yellow)  J2-4 BAR4 -> D6 (D4 red)
  Bands: 80 cm or more (or no echo) = none, under 80 = 1, under 50 = 2, under 30 = 3, under 15 = 4.
  Integer math: cm = echo_us x 343 / 20000, rounded (343 m/s, divided by 2 for the round trip).
*/

const uint8_t TRIG_PIN = 9;
const uint8_t ECHO_PIN = 10;
const uint8_t LED_PINS[] = {3, 4, 5, 6};
const uint8_t LED_COUNT = sizeof(LED_PINS);
const uint16_t BAND_CM[] = {80, 50, 30, 15};     // one LED more under each of these
const unsigned int TRIG_US = 10;
const unsigned long ECHO_TIMEOUT_US = 25000UL;
const unsigned long SOUND_M_PER_S = 343;
const unsigned long LOOP_MS = 60;                // HC-SR04: at least 60 ms between pings

uint16_t distanceCm() {                          // 0 = no echo
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(TRIG_US);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long us = pulseInLong(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);
  return (uint16_t)((us * SOUND_M_PER_S + 10000UL) / 20000UL);   // rounded; 0 us -> 0
}

uint8_t ledsFor(uint16_t cm) {
  if (cm == 0) {
    return 0;                                    // no echo: nothing seen (see LEEME: soft or angled targets)
  }
  uint8_t lit = 0;
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    if (cm < BAND_CM[i]) {
      lit++;
    }
  }
  return lit;
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    pinMode(LED_PINS[i], OUTPUT);
  }
  Serial.begin(115200);
}

void loop() {
  uint16_t cm = distanceCm();
  uint8_t lit = ledsFor(cm);
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    digitalWrite(LED_PINS[i], i < lit ? HIGH : LOW);
  }
  Serial.print(cm);
  Serial.print(F(" cm, LEDs: "));
  Serial.println(lit);
  delay(LOOP_MS);
}
