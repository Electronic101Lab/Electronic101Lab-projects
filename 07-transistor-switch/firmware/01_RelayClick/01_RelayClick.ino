/*
  01_RelayClick - Electronic101Lab, Transistor Switch Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Wiring (Transistor Switch Board):
    D7   -> J2 pin 2 (RELAY) -> R2 470 ohm -> base of Q2 (NPN)
    GND  -> J2 pin 3 (GND)   -> common ground with the 5 V load supply (J1)
    The relay coil is powered from J1 (external 5 V), NOT from the UNO pin.
    D2 (1N4007) across the coil catches the turn-off spike (flyback diode).

  The pin only feeds the transistor's base (about 9 mA). The coil current (about 80 mA)
  flows from J1 through the coil and Q2 to ground.
  The relay turns on for ON_MS, off for OFF_MS: you hear one click each way.
*/

const uint8_t RELAY_PIN = 7;        // D7 -> R2 -> Q2 base
const unsigned long ON_MS = 1000;   // relay on time
const unsigned long OFF_MS = 1000;  // relay off time

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);     // relay off at start (R6 holds it off during reset)
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);    // base current on -> Q2 saturates -> coil on -> click
  delay(ON_MS);
  digitalWrite(RELAY_PIN, LOW);     // base current off -> Q2 opens -> D2 takes the coil current
  delay(OFF_MS);
}
