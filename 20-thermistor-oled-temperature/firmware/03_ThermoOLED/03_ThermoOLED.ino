/*
  03_ThermoOLED - Electronic101Lab - Thermo OLED Board Rev. A
  A live thermometer: big temperature, min and max, a 96-second graph on the OLED, a HOT LED above 30 C,
  and a sensor check so a loose or shorted thermistor shows "CHECK SENSOR" instead of a crazy number.

  Wiring (board -> Arduino UNO):
    J1-1 +5V -> 5V    J1-2 GND -> GND    J1-3 TEMP -> A0
    J1-4 SDA -> A4    J1-5 SCL -> A5     J1-6 HOT -> D3 (R2 330 -> D1 red LED)
  OLED module on J2: 1 GND, 2 VCC, 3 SCL, 4 SDA, address 0x3C.
  Divider: +5V -> TH1 (NTC 10k, B25/85 = 3977 K) -> A0 -> R1 10k -> GND, C1 100 nF on A0.
  Libraries: Adafruit SSD1306 + Adafruit GFX Library. No delay() in the loop: everything runs with millis().
*/

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const uint8_t TEMP_PIN = A0;
const uint8_t HOT_PIN = 3;
const float ADC_STEPS = 1024.0;
const float R_FIXED = 10000.0;
const float R25 = 10000.0;
const float BETA = 3977.0;
const float T25_K = 298.15;
const float KELVIN = 273.15;
const uint8_t SAMPLES = 16;            // average 16 readings: less noise on the last digit
const int OPEN_BELOW = 10;             // about 0 V on A0: the thermistor is disconnected
const int SHORT_ABOVE = 1013;          // about 5 V on A0: the thermistor is shorted
const float HOT_ON_C = 30.0;           // HOT LED on above this...
const float HOT_OFF_C = 29.5;          // ...and off only below this (no flicker at 30.0)
const unsigned long READ_MS = 250;
const unsigned long GRAPH_MS = 1000;
const uint8_t SCREEN_W = 128;
const uint8_t SCREEN_H = 64;
const uint8_t OLED_ADDR = 0x3C;
const int8_t NO_RESET_PIN = -1;
const uint8_t GRAPH_N = 96;            // one point per second: the last 96 s
const uint8_t GRAPH_X = 32;
const uint8_t GRAPH_Y = 40;
const uint8_t GRAPH_H = 24;

Adafruit_SSD1306 display(SCREEN_W, SCREEN_H, &Wire, NO_RESET_PIN);

int16_t history[GRAPH_N];              // tenths of a degree, oldest first
uint8_t stored = 0;
float minC = 1000.0;
float maxC = -1000.0;
bool hot = false;
unsigned long lastRead = 0;
unsigned long lastGraph = 0;

int averageCounts() {
  long sum = 0;
  for (uint8_t i = 0; i < SAMPLES; i++) {
    sum += analogRead(TEMP_PIN);
  }
  return (int)((sum + SAMPLES / 2) / SAMPLES);
}

float countsToCelsius(int counts) {
  float ohms = R_FIXED * (ADC_STEPS / counts - 1.0);
  return 1.0 / (1.0 / T25_K + log(ohms / R25) / BETA) - KELVIN;
}

void pushHistory(float celsius) {
  if (stored < GRAPH_N) {
    stored++;
  } else {
    for (uint8_t i = 1; i < GRAPH_N; i++) {
      history[i - 1] = history[i];
    }
  }
  history[stored - 1] = (int16_t)(celsius * 10.0 + (celsius >= 0 ? 0.5 : -0.5));
}

void drawGraph() {
  int16_t lo = history[0];
  int16_t hi = history[0];
  for (uint8_t i = 1; i < stored; i++) {
    lo = min(lo, history[i]);
    hi = max(hi, history[i]);
  }
  if (hi - lo < 20) {                  // at least 2 C tall, so noise does not look like a mountain
    int16_t mid = (hi + lo) / 2;
    lo = mid - 10;
    hi = mid + 10;
  }
  for (uint8_t i = 0; i < stored; i++) {
    int16_t y = GRAPH_Y + GRAPH_H - 1 - (int16_t)((long)(history[i] - lo) * (GRAPH_H - 1) / (hi - lo));
    display.drawPixel(GRAPH_X + i, y, SSD1306_WHITE);
  }
  display.setTextSize(1);
  display.setCursor(0, GRAPH_Y);
  display.print(hi / 10);
  display.setCursor(0, GRAPH_Y + GRAPH_H - 8);
  display.print(lo / 10);
}

void showTemperature(float celsius) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(F("MIN "));
  display.print(minC, 1);
  display.setCursor(74, 0);
  display.print(F("MAX "));
  display.print(maxC, 1);
  display.setTextSize(3);
  display.setCursor(4, 12);
  display.print(celsius, 1);
  display.drawCircle(display.getCursorX() + 4, 14, 3, SSD1306_WHITE);
  display.setCursor(display.getCursorX() + 10, 12);
  display.print('C');
  if (hot) {
    display.setTextSize(1);
    display.setCursor(110, 30);
    display.print(F("HOT"));
  }
  drawGraph();
  display.display();
}

void showSensorProblem(int counts) {
  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(0, 8);
  display.print(F("CHECK"));
  display.setCursor(0, 28);
  display.print(F("SENSOR"));
  display.setTextSize(1);
  display.setCursor(0, 52);
  display.print(counts < OPEN_BELOW ? F("A0 near 0 V: open?") : F("A0 near 5 V: short?"));
  display.display();
}

void setup() {
  pinMode(HOT_PIN, OUTPUT);
  Serial.begin(115200);
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("SSD1306 not found (check wiring, address, free RAM)"));
    while (true) {
    }
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  unsigned long now = millis();
  if (now - lastRead < READ_MS) {
    return;
  }
  lastRead = now;
  int counts = averageCounts();
  if (counts < OPEN_BELOW || counts > SHORT_ABOVE) {
    digitalWrite(HOT_PIN, LOW);
    showSensorProblem(counts);
    return;
  }
  float celsius = countsToCelsius(counts);
  minC = min(minC, celsius);
  maxC = max(maxC, celsius);
  if (!hot && celsius > HOT_ON_C) {
    hot = true;
  } else if (hot && celsius < HOT_OFF_C) {
    hot = false;
  }
  digitalWrite(HOT_PIN, hot ? HIGH : LOW);
  if (stored == 0 || now - lastGraph >= GRAPH_MS) {
    lastGraph = now;
    pushHistory(celsius);
  }
  showTemperature(celsius);
  Serial.println(celsius, 1);
}
