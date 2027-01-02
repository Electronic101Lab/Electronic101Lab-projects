/*
  01_ThermistorRaw - Electronic101Lab - Thermo OLED Board Rev. A
  Reads the thermistor divider on A0 and prints every step of the math in the Serial Monitor:
  analogRead counts -> volts -> thermistor ohms -> degrees Celsius (Beta equation).

  Wiring (board -> Arduino UNO):
    J1-1 +5V -> 5V    J1-2 GND -> GND    J1-3 TEMP -> A0
  Divider: +5V -> TH1 (NTC 10k, Vishay NTCLE100E3103JB0) -> A0 -> R1 10k -> GND.
  Hotter = lower NTC resistance = higher voltage on A0 = higher reading.
  Serial Monitor at 115200 baud.
*/

const uint8_t TEMP_PIN = A0;
const float VCC = 5.0;                 // the divider and the ADC reference are the same 5 V
const float ADC_STEPS = 1024.0;        // ATmega328P: ADC = Vin x 1024 / Vref
const float R_FIXED = 10000.0;         // R1, ohms
const float R25 = 10000.0;             // NTC resistance at 25 C, ohms (datasheet)
const float BETA = 3977.0;             // NTCLE100E3103JB0: B25/85 = 3977 K (datasheet)
const float T25_K = 298.15;            // 25 C in kelvin
const float KELVIN = 273.15;
const unsigned long PRINT_MS = 500;

void setup() {
  Serial.begin(115200);
  Serial.println(F("counts\tvolts\tohms\tcelsius"));
}

void loop() {
  int counts = analogRead(TEMP_PIN);
  float volts = counts * VCC / ADC_STEPS;
  // divider with the NTC on top: counts / 1024 = R_FIXED / (R_FIXED + R_ntc)
  float ohms = R_FIXED * (ADC_STEPS / counts - 1.0);
  // Beta equation: 1/T = 1/T25 + ln(R / R25) / BETA   (T in kelvin)
  float kelvin = 1.0 / (1.0 / T25_K + log(ohms / R25) / BETA);
  float celsius = kelvin - KELVIN;

  Serial.print(counts);
  Serial.print('\t');
  Serial.print(volts, 3);
  Serial.print('\t');
  Serial.print(ohms, 0);
  Serial.print('\t');
  Serial.println(celsius, 1);
  delay(PRINT_MS);
}
