/*
  01_ColorTest - RGB Mixer Board Rev. A (Electronic101Lab)
  Shows the 3 chips alone and then the mixes: red, green, blue, yellow, cyan, magenta, white.
  Wiring (board J2 -> UNO): 1 D9 red, 2 D10 green, 3 D11 blue, 4 GND.
  LED: Kingbright WP154A4SUREQBFZGC, common cathode (longest lead to GND).
  Common anode LED? Common lead to 5V and set COMMON_ANODE to true.
*/

const uint8_t RED_PIN = 9;     // PWM, through R1 330 ohm
const uint8_t GREEN_PIN = 10;  // PWM, through R2 150 ohm
const uint8_t BLUE_PIN = 11;   // PWM, through R3 150 ohm
const bool COMMON_ANODE = false;
const uint16_t STEP_MS = 1500;

struct Color {
  const char *name;
  uint8_t r, g, b;
};

const Color COLORS[] = {
  {"red", 255, 0, 0},
  {"green", 0, 255, 0},
  {"blue", 0, 0, 255},
  {"yellow = red + green", 255, 255, 0},
  {"cyan = green + blue", 0, 255, 255},
  {"magenta = red + blue", 255, 0, 255},
  {"white = all three", 255, 255, 255},
};
const uint8_t COLOR_COUNT = sizeof(COLORS) / sizeof(COLORS[0]);

void writeChannel(uint8_t pin, uint8_t value) {
  analogWrite(pin, COMMON_ANODE ? 255 - value : value);
}

void setColor(uint8_t r, uint8_t g, uint8_t b) {
  writeChannel(RED_PIN, r);
  writeChannel(GREEN_PIN, g);
  writeChannel(BLUE_PIN, b);
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  Serial.begin(115200);
  Serial.println(F("RGB Mixer Board: color test"));
}

void loop() {
  for (uint8_t i = 0; i < COLOR_COUNT; i++) {
    setColor(COLORS[i].r, COLORS[i].g, COLORS[i].b);
    Serial.println(COLORS[i].name);
    delay(STEP_MS);
  }
}
