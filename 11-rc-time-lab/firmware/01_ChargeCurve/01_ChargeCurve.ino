/*
  01_ChargeCurve - Electronic101Lab - RC Time Board Rev. A
  Charge and discharge the slow RC (R1 10k + C1 470 uF, tau = 4.7 s) and draw the curve in the Serial Plotter.

  Wiring (board -> Arduino UNO):
    J1-1  SLOW_DRIVE  -> D7   (D7 -> R1 10k -> C1 470 uF -> GND)
    J1-2  SLOW_SENSE  -> A0   (C1 voltage, through R2 10k)
    J1-3  FAST_DRIVE  -> D8   (not used here)
    J1-4  FAST_SENSE  -> A1   (not used here)
    J2-1  LED         -> D9   (D1 red "CHARGING", through R5 330)
    J2-2  GND         -> GND

  D7 HIGH for 25 s (more than 5 tau = 23.5 s): C1 fills to 99 %.
  D7 LOW for 25 s: C1 empties through the same 10k.
  Open Tools > Serial Plotter at 115200 baud: you'll see the capacitor voltage and the 63.2 % line.
*/

const uint8_t DRIVE_PIN = 7;
const uint8_t SENSE_PIN = A0;
const uint8_t LED_PIN = 9;
const float VREF_V = 5.0;                // the UNO's 5 V pin is the ADC reference
const float ADC_STEPS = 1024.0;
const float ONE_TAU_V = 0.632 * VREF_V;  // 63.2 % of the supply: 3.16 V
const unsigned long PHASE_MS = 25000;    // > 5 tau of the slow RC
const unsigned long SAMPLE_MS = 50;      // 20 points per second

bool charging = false;
unsigned long phaseStart = 0;
unsigned long lastSample = 0;

void setup() {
  Serial.begin(115200);
  pinMode(DRIVE_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(DRIVE_PIN, LOW);          // start by emptying the capacitor
  digitalWrite(LED_PIN, LOW);
  phaseStart = millis();
  lastSample = phaseStart;
}

void loop() {
  unsigned long now = millis();
  if (now - phaseStart >= PHASE_MS) {    // switch between charge and discharge
    charging = !charging;
    digitalWrite(DRIVE_PIN, charging ? HIGH : LOW);
    digitalWrite(LED_PIN, charging ? HIGH : LOW);
    phaseStart = now;
  }
  if (now - lastSample >= SAMPLE_MS) {   // time for the next point
    lastSample += SAMPLE_MS;
    float volts = analogRead(SENSE_PIN) * VREF_V / ADC_STEPS;
    Serial.print(F("capacitor_V:"));
    Serial.print(volts, 3);
    Serial.print(F(",one_tau_63pct:"));
    Serial.println(ONE_TAU_V, 2);
  }
}
