/*
  01_BitByBit - Shift Register Board Rev. A (Electronic101Lab)
  Sends bits into two chained 74HC595 shift registers BY HAND, one clock pulse at a time,
  slow enough to watch (and printed on the Serial Monitor at 115200 baud).

  How a 74HC595 works (TI datasheet SCLS041J, Table 8-1):
    SRCLK rising edge: every bit moves one place along, and SER goes into the first place (QA).
    RCLK rising edge:  the 8 bits of the shift register are copied to the outputs, all at once.
  So: put a bit on SER, pulse SRCLK, repeat 8 times... then pulse RCLK once (the "latch").

  Two chips in a chain: U1 QH' (pin 9) feeds U2 SER (pin 14). With 16 clocks, the FIRST byte
  you send ends up in the FAR chip (U2, the 7-segment display) and the LAST byte in U1 (the LEDs).

  Wiring (J1 on the board -> Arduino UNO):
    J1-1 +5V  -> 5V
    J1-2 SER  -> D11   (data)
    J1-3 RCLK -> D8    (latch)
    J1-4 SRCLK-> D12   (clock)
    J1-5 GND  -> GND
  OE is tied to GND (outputs always on) and SRCLR to +5V (never cleared) on the board.
  The board is not built yet: designed in KiCad and compiled with arduino-cli --warnings all.
*/

const uint8_t DATA_PIN = 11;     // SER
const uint8_t LATCH_PIN = 8;     // RCLK
const uint8_t CLOCK_PIN = 12;    // SRCLK
const uint16_t SLOW_MS = 150;    // slow motion: 150 ms per clock edge (the chip itself can take MHz)
const uint16_t HOLD_MS = 2000;

const uint8_t PATTERNS[] = {0b10000001, 0b11110000, 0b10101010, 0b00011000};
const uint8_t PATTERN_COUNT = sizeof(PATTERNS) / sizeof(PATTERNS[0]);
const uint8_t DIGIT_ONE = 0b00000110;   // segments b and c = "1" on the display (QA = a ... QG = g, QH = DP)

uint8_t next = 0;

void pulse(uint8_t pin) {
  digitalWrite(pin, HIGH);       // the rising edge is what counts
  delay(SLOW_MS);
  digitalWrite(pin, LOW);
  delay(SLOW_MS);
}

void sendByteSlowly(uint8_t value) {
  for (int8_t bit = 7; bit >= 0; bit--) {          // most significant bit first
    uint8_t level = (value >> bit) & 1;
    digitalWrite(DATA_PIN, level ? HIGH : LOW);    // 1. set the data
    pulse(CLOCK_PIN);                              // 2. clock it in
    Serial.print(level);
  }
  Serial.print(' ');
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  pinMode(LATCH_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  digitalWrite(LATCH_PIN, LOW);
  digitalWrite(CLOCK_PIN, LOW);
  Serial.begin(115200);
  Serial.println(F("16 bits by hand: first byte -> U2 (display), second byte -> U1 (LEDs)"));
}

void loop() {
  Serial.print(F("shifting: "));
  sendByteSlowly(DIGIT_ONE);        // travels through U1 and ends up in U2
  sendByteSlowly(PATTERNS[next]);   // stays in U1
  pulse(LATCH_PIN);                 // 3. latch: all 16 outputs change at once
  Serial.println(F(" -> latched"));
  next = (next + 1) % PATTERN_COUNT;
  delay(HOLD_MS);
}
