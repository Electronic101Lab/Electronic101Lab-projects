/*
  02_OledTemp - Electronic101Lab - Thermo OLED Board Rev. A
  The same thermistor math as 01_ThermistorRaw, now shown big on a 0.96" 128x64 SSD1306 OLED (I2C).

  Wiring (board -> Arduino UNO):
    J1-1 +5V -> 5V    J1-2 GND -> GND    J1-3 TEMP -> A0
    J1-4 SDA -> A4    J1-5 SCL -> A5
  OLED module on J2 (same order as most modules): 1 GND, 2 VCC, 3 SCL, 4 SDA. I2C address 0x3C
  (some modules use 0x3D: it is printed on the back).
  Libraries (Library Manager): Adafruit SSD1306 + Adafruit GFX Library.
  The library asks for a 1024-byte screen buffer at runtime (128 x 64 / 8): half of the UNO's 2 KB of RAM.
*/

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const uint8_t TEMP_PIN = A0;
const float ADC_STEPS = 1024.0;
const float R_FIXED = 10000.0;
const float R25 = 10000.0;
const float BETA = 3977.0;
const float T25_K = 298.15;
const float KELVIN = 273.15;
const uint8_t SCREEN_W = 128;
const uint8_t SCREEN_H = 64;
const uint8_t OLED_ADDR = 0x3C;
const int8_t NO_RESET_PIN = -1;        // the module has no reset pin on the header
const unsigned long UPDATE_MS = 500;

Adafruit_SSD1306 display(SCREEN_W, SCREEN_H, &Wire, NO_RESET_PIN);

float readCelsius() {
  int counts = analogRead(TEMP_PIN);
  float ohms = R_FIXED * (ADC_STEPS / counts - 1.0);
  return 1.0 / (1.0 / T25_K + log(ohms / R25) / BETA) - KELVIN;
}

void setup() {
  Serial.begin(115200);
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("SSD1306 not found (check wiring, address, free RAM)"));
    while (true) {
    }
  }
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.display();
}

void loop() {
  float celsius = readCelsius();
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(F("TEMPERATURE"));
  display.setTextSize(3);
  display.setCursor(0, 24);
  display.print(celsius, 1);
  display.drawCircle(display.getCursorX() + 4, 26, 3, SSD1306_WHITE);   // the degree sign
  display.setCursor(display.getCursorX() + 10, 24);
  display.print('C');
  display.display();
  delay(UPDATE_MS);
}
