/*
  03_Counter - Shift Register Board Rev. A (Electronic101Lab)
  The 7-segment display (U2) counts 0 to 9, once per second, and the 8 LEDs (U1) show the
  same number in binary. 16 outputs, still 3 Arduino pins.

  Segment bits (U2 outputs -> HDSP-7503 common-cathode display, through RN2 470 ohm):
    QA = a, QB = b, QC = c, QD = d, QE = e, QF = f, QG = g, QH = DP (decimal point)
         a
       f   b
         g
       e   c
         d   DP
  The decimal point blinks every half second so you can see the board is alive.

  Wiring: SER -> D11, RCLK -> D8, SRCLK -> D12, +5V, GND (see 01_BitByBit).
  The board is not built yet: designed in KiCad and compiled with arduino-cli --warnings all.
*/

const uint8_t DATA_PIN = 11;     // SER
const uint8_t LATCH_PIN = 8;     // RCLK
const uint8_t CLOCK_PIN = 12;    // SRCLK
const uint16_t COUNT_MS = 1000;
const uint16_t BLINK_MS = 500;
const uint8_t DP_BIT = 0b10000000;

//                              gfedcba
const uint8_t DIGITS[10] = {0b00111111,   // 0
                            0b00000110,   // 1
                            0b01011011,   // 2
                            0b01001111,   // 3
                            0b01100110,   // 4
                            0b01101101,   // 5
                            0b01111101,   // 6
                            0b00000111,   // 7
                            0b01111111,   // 8
                            0b01101111};  // 9
const uint8_t DIGIT_COUNT = sizeof(DIGITS) / sizeof(DIGITS[0]);

uint8_t count = 0;
bool dotOn = false;
uint32_t lastCount = 0;
uint32_t lastBlink = 0;

void writeBoard(uint8_t displayByte, uint8_t ledByte) {
  digitalWrite(LATCH_PIN, LOW);
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, displayByte);   // first byte -> far chip (U2)
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, ledByte);       // second byte -> U1
  digitalWrite(LATCH_PIN, HIGH);
}

void show() {
  uint8_t segments = DIGITS[count] | (dotOn ? DP_BIT : 0);
  writeBoard(segments, count);      // the LEDs show the count in binary
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  pinMode(LATCH_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  Serial.begin(115200);
  show();
}

void loop() {
  uint32_t now = millis();
  if (now - lastCount >= COUNT_MS) {
    lastCount = now;
    count = (count + 1) % DIGIT_COUNT;
    Serial.print(F("count "));
    Serial.println(count);
    show();
  }
  if (now - lastBlink >= BLINK_MS) {
    lastBlink = now;
    dotOn = !dotOn;
    show();
  }
}
