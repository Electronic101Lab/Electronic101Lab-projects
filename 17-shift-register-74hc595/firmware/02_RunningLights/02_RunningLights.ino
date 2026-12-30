/*
  02_RunningLights - Shift Register Board Rev. A (Electronic101Lab)
  A light that runs back and forth across the 8 LEDs of U1, with the Arduino's shiftOut().
  shiftOut(data, clock, MSBFIRST, value) does the 8 "set SER, pulse SRCLK" steps of 01_BitByBit
  at full speed; we only add the latch (RCLK) so the LEDs change in one clean step.
  Timing with millis(): one step every 80 ms, 14 steps there and back.

  Wiring: SER -> D11, RCLK -> D8, SRCLK -> D12, +5V, GND (see 01_BitByBit).
  Two chips are chained, so each update sends 2 bytes: the display byte first (blank here), then the LEDs.
  The board is not built yet: designed in KiCad and compiled with arduino-cli --warnings all.
*/

const uint8_t DATA_PIN = 11;     // SER
const uint8_t LATCH_PIN = 8;     // RCLK
const uint8_t CLOCK_PIN = 12;    // SRCLK
const uint16_t STEP_MS = 80;
const uint8_t LAST_LED = 7;
const uint8_t DISPLAY_OFF = 0b00000000;

uint8_t position = 0;
int8_t direction = 1;
uint32_t lastStep = 0;

void writeBoard(uint8_t displayByte, uint8_t ledByte) {
  digitalWrite(LATCH_PIN, LOW);
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, displayByte);   // first byte -> far chip (U2)
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, ledByte);       // second byte -> U1
  digitalWrite(LATCH_PIN, HIGH);                          // rising edge: all 16 outputs at once
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  pinMode(LATCH_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  writeBoard(DISPLAY_OFF, 0);
}

void loop() {
  uint32_t now = millis();
  if (now - lastStep >= STEP_MS) {
    lastStep = now;
    writeBoard(DISPLAY_OFF, (uint8_t)(1 << position));   // one bit = one LED
    if (position == LAST_LED) {
      direction = -1;
    } else if (position == 0) {
      direction = 1;
    }
    position += direction;
  }
}
