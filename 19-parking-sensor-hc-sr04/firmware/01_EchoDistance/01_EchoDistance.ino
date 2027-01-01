/*
  01_EchoDistance - Electronic101Lab - Parking Sensor Board Rev. A
  Sends one ultrasonic ping with the HC-SR04, times the echo and turns it into centimeters.

  Wiring (board J1 -> Arduino UNO):
    J1-1  +5V   -> 5V
    J1-2  GND   -> GND
    J1-3  TRIG  -> D9
    J1-4  ECHO  -> D10
    J1-5  BUZZ  -> D8   (not used here)
    J1-6  GND   -> GND
  The HC-SR04 module plugs into J3 (VCC, TRIG, ECHO, GND).

  How it works:
    1. A 10 us HIGH pulse on TRIG starts one measurement.
    2. The module sends 8 cycles of 40 kHz sound and raises ECHO.
    3. ECHO goes LOW when the echo comes back: its HIGH time is the round trip.
    distance = echo time x speed of sound / 2
    Speed of sound at 20 C: about 343 m/s = 0.0343 cm per microsecond.
  Serial Monitor at 115200 baud.
*/

const uint8_t TRIG_PIN = 9;
const uint8_t ECHO_PIN = 10;
const unsigned int TRIG_US = 10;                 // HC-SR04: 10 us trigger pulse
const unsigned long ECHO_TIMEOUT_US = 25000UL;   // about 4.3 m there and back: past the 4 m range
const float SOUND_CM_PER_US = 0.0343;            // 343 m/s at 20 C
const unsigned long LOOP_MS = 100;               // at least 60 ms between pings

unsigned long echoMicros() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(TRIG_US);
  digitalWrite(TRIG_PIN, LOW);
  return pulseInLong(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);   // 0 = no echo in time
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  Serial.begin(115200);
  Serial.println(F("echo_us\tdistance_cm"));
}

void loop() {
  unsigned long us = echoMicros();
  Serial.print(us);
  Serial.print('\t');
  if (us == 0) {
    Serial.println(F("no echo"));
  } else {
    float cm = us * SOUND_CM_PER_US / 2.0;
    Serial.println(cm, 1);
  }
  delay(LOOP_MS);
}
