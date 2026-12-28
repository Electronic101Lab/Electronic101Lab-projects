/*
  03_ColorWheel - RGB Mixer Board Rev. A (Electronic101Lab)
  No knobs: the LED walks around the color wheel on its own (red -> yellow -> green -> cyan -> blue -> magenta -> red).
  The red knob (A0) sets the speed. Uses millis(), never delay(), so loop() keeps running.
  Wiring: same as 02_KnobMixer. Common anode LED? set COMMON_ANODE to true.
*/

const uint8_t SPEED_KNOB = A0;
const uint8_t RED_PIN = 9;
const uint8_t GREEN_PIN = 10;
const uint8_t BLUE_PIN = 11;
const bool COMMON_ANODE = false;
const uint16_t WHEEL_STEPS = 1536;  // 6 segments x 256 steps
const uint8_t MIN_STEP_MS = 1;
const uint8_t MAX_STEP_MS = 20;

void writeChannel(uint8_t pin, uint8_t value) {
  analogWrite(pin, COMMON_ANODE ? 255 - value : value);
}

// position 0-1535 on the wheel -> one of 6 segments; in each one, one channel ramps up or down
void wheel(uint16_t pos, uint8_t &r, uint8_t &g, uint8_t &b) {
  uint8_t segment = pos / 256;
  uint8_t ramp = pos % 256;
  switch (segment) {
    case 0: r = 255; g = ramp; b = 0; break;        // red -> yellow
    case 1: r = 255 - ramp; g = 255; b = 0; break;  // yellow -> green
    case 2: r = 0; g = 255; b = ramp; break;        // green -> cyan
    case 3: r = 0; g = 255 - ramp; b = 255; break;  // cyan -> blue
    case 4: r = ramp; g = 0; b = 255; break;        // blue -> magenta
    default: r = 255; g = 0; b = 255 - ramp; break; // magenta -> red
  }
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
}

void loop() {
  static uint16_t pos = 0;
  static uint32_t lastStep = 0;
  uint32_t stepMs = map(analogRead(SPEED_KNOB), 0, 1023, MAX_STEP_MS, MIN_STEP_MS);
  if (millis() - lastStep >= stepMs) {
    lastStep = millis();
    pos = (pos + 1) % WHEEL_STEPS;
    uint8_t r, g, b;
    wheel(pos, r, g, b);
    writeChannel(RED_PIN, r);
    writeChannel(GREEN_PIN, g);
    writeChannel(BLUE_PIN, b);
  }
}
