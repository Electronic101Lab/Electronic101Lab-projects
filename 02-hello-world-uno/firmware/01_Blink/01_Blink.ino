/*
  Electronic101Lab - Mini project 02 - Hello World (1/3): Blink
  Arduino Uno R3 + Breadboard Buddy (episode 1).

  Wiring (Breadboard Buddy J1 pin -> Arduino Uno pin):
    1 GND -> GND
    2 VCC -> 5V
    3 LED_R -> D9
  Each LED on the Buddy already has its own 470 ohm resistor to GND,
  so HIGH = LED on (about 6.6 mA for the red LED at 5 V).
*/

const uint8_t LED_RED = 9;   // J1 pin 3 (LED_R)

void setup() {
  pinMode(LED_RED, OUTPUT);
}

void loop() {
  digitalWrite(LED_RED, HIGH);  // on
  delay(1000);                   // 1 second
  digitalWrite(LED_RED, LOW);   // off
  delay(1000);                   // 1 second
}
