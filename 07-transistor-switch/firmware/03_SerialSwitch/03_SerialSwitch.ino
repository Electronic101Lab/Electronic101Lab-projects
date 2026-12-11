/*
  03_SerialSwitch - Electronic101Lab, Transistor Switch Board Rev. A
  Board: Arduino UNO R3 (arduino:avr:uno)

  Wiring (Transistor Switch Board):
    D6   -> J2 pin 1 (MOTOR) -> R1 470 ohm -> Q1 base   (motor on J3)
    D7   -> J2 pin 2 (RELAY) -> R2 470 ohm -> Q2 base   (relay K1, contacts on J4)
    GND  -> J2 pin 3 (GND)   -> common ground with the 5 V load supply (J1)

  Open the Serial Monitor at 9600 baud and type:
    m = toggle the motor     r = toggle the relay     0 = everything off
  The UNO prints the new state of both outputs after each command.
*/

const uint8_t MOTOR_PIN = 6;
const uint8_t RELAY_PIN = 7;
const unsigned long BAUD = 9600;

bool motorOn = false;
bool relayOn = false;

void showState() {
  Serial.print(F("motor: "));
  Serial.print(motorOn ? F("ON ") : F("OFF"));
  Serial.print(F("  relay: "));
  Serial.println(relayOn ? F("ON") : F("OFF"));
}

void apply() {
  digitalWrite(MOTOR_PIN, motorOn ? HIGH : LOW);
  digitalWrite(RELAY_PIN, relayOn ? HIGH : LOW);
  showState();
}

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  Serial.begin(BAUD);
  Serial.println(F("Transistor Switch Board: m = motor, r = relay, 0 = all off"));
  apply();
}

void loop() {
  if (Serial.available() > 0) {
    char command = (char)Serial.read();
    if (command == 'm') {
      motorOn = !motorOn;
      apply();
    } else if (command == 'r') {
      relayOn = !relayOn;
      apply();
    } else if (command == '0') {
      motorOn = false;
      relayOn = false;
      apply();
    }
  }
}
