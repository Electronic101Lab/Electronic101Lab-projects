/*
  01_BlinkMeter - Electronic101Lab - 555 Blinker Board Rev. A
  The 555 blinks the two LEDs on its own: no code needed for that.
  This sketch only MEASURES the blink with an Arduino UNO.

  Wiring (board J1 -> UNO):
    J1-1  +5V  -> 5V
    J1-2  GND  -> GND
    J1-3  OUT  -> D2

  It times one HIGH and one LOW pulse with pulseIn() and prints the HIGH time, LOW time,
  period, frequency and duty cycle, next to the datasheet formula
  (TI NE555, SLFS022K, eq. 1-4): tH = 0.693 (RA + RB) C, tL = 0.693 RB C,
  f = 1.44 / ((RA + 2 RB) C), with RA = R1 1k, RB = R2 68k, C = C1 10 uF.
*/

const uint8_t OUT_PIN = 2;                   // 555 pin 3 (OUT) through J1-3
const unsigned long TIMEOUT_US = 3000000UL;  // 3 s: longer than one 555 cycle
const float RA_OHM = 1000.0;                 // R1
const float RB_OHM = 68000.0;                // R2
const float C_FARAD = 10.0e-6;               // C1 (electrolytic, +-20 %)
const float K_TIME = 0.693;                  // ln(2): charge from 1/3 to 2/3 VCC

void printFormula() {
  float tHighMs = 1000.0 * K_TIME * (RA_OHM + RB_OHM) * C_FARAD;
  float tLowMs = 1000.0 * K_TIME * RB_OHM * C_FARAD;
  float freqHz = 1.44 / ((RA_OHM + 2.0 * RB_OHM) * C_FARAD);
  Serial.print(F("Formula: HIGH "));
  Serial.print(tHighMs, 0);
  Serial.print(F(" ms, LOW "));
  Serial.print(tLowMs, 0);
  Serial.print(F(" ms, f = "));
  Serial.print(freqHz, 3);
  Serial.println(F(" Hz"));
}

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
  printFormula();
}

void loop() {
  unsigned long highUs = pulseIn(OUT_PIN, HIGH, TIMEOUT_US);
  unsigned long lowUs = pulseIn(OUT_PIN, LOW, TIMEOUT_US);
  if (highUs == 0 || lowUs == 0) {
    Serial.println(F("No blink: check 5V, GND and OUT"));
    return;
  }
  unsigned long periodUs = highUs + lowUs;
  float freqHz = 1.0e6 / periodUs;
  float dutyPct = 100.0 * highUs / periodUs;

  Serial.print(F("HIGH "));
  Serial.print(highUs / 1000UL);
  Serial.print(F(" ms | LOW "));
  Serial.print(lowUs / 1000UL);
  Serial.print(F(" ms | f = "));
  Serial.print(freqHz, 3);
  Serial.print(F(" Hz | duty "));
  Serial.print(dutyPct, 1);
  Serial.println(F(" %"));
}
