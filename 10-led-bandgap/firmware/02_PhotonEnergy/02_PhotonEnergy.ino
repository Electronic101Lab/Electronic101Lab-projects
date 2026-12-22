/*
  02_PhotonEnergy - Electronic101Lab - LED Bandgap Board Rev. A
  For each LED: its forward voltage, the energy of its photons and the current through it.

  Wiring (board -> Arduino UNO):
    J1-1..5  DRIVE1..5 -> D3..D7   (each through its own 330 ohm)
    J1-6     GND       -> GND
    J2-1..5  SENSE1..5 -> A0..A4   (the anode of each LED)
    J2-6     GND       -> GND

  Photon energy E (eV) = 1239.84 / wavelength (nm). Peak wavelengths from the Kingbright datasheets:
    WP7113ID 627 nm, WP7113YD 590 nm, WP7113GD 565 nm, WP7113ZGC/G 520 nm, WP7113QBC/D 460 nm.
  Current (mA) = (5 V - Vf) / 330 ohm, assuming the pin gives a full 5 V (it gives a bit less under load).
*/

const uint8_t LED_COUNT = 5;
const uint8_t DRIVE_PINS[LED_COUNT] = {3, 4, 5, 6, 7};
const uint8_t SENSE_PINS[LED_COUNT] = {A0, A1, A2, A3, A4};
const char *const NAMES[LED_COUNT] = {"red", "yellow", "green GaP", "green InGaN", "blue"};
const int PEAK_NM[LED_COUNT] = {627, 590, 565, 520, 460};
const float HC_EV_NM = 1239.84;
const float VREF_V = 5.0;
const float R_LED_OHM = 330.0;
const long ADC_STEPS = 1024;
const uint8_t SAMPLES = 8;
const unsigned long SETTLE_MS = 5;
const unsigned long SHOW_MS = 1000;

int readAverage(uint8_t pin) {
  long sum = 0;
  for (uint8_t i = 0; i < SAMPLES; i++) {
    sum += analogRead(pin);
  }
  return (int)(sum / SAMPLES);
}

float photonEnergy(int nm) {
  return HC_EV_NM / nm;
}

void setup() {
  Serial.begin(9600);
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    pinMode(DRIVE_PINS[i], OUTPUT);
    digitalWrite(DRIVE_PINS[i], LOW);
  }
  Serial.println("color, nm, photon eV, Vf V, Vf - photon, mA");
}

void loop() {
  for (uint8_t i = 0; i < LED_COUNT; i++) {
    digitalWrite(DRIVE_PINS[i], HIGH);
    delay(SETTLE_MS);
    float vf = readAverage(SENSE_PINS[i]) * VREF_V / ADC_STEPS;
    digitalWrite(DRIVE_PINS[i], LOW);
    float energy = photonEnergy(PEAK_NM[i]);
    float milliamps = (VREF_V - vf) / R_LED_OHM * 1000.0;
    Serial.print(NAMES[i]);
    Serial.print(", ");
    Serial.print(PEAK_NM[i]);
    Serial.print(", ");
    Serial.print(energy, 2);
    Serial.print(", ");
    Serial.print(vf, 3);
    Serial.print(", ");
    Serial.print(vf - energy, 2);
    Serial.print(", ");
    Serial.println(milliamps, 1);
    delay(SHOW_MS);
  }
  Serial.println();
}
