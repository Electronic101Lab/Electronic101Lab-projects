# Electronic101Lab — project files

Free downloads for the projects on the **Electronic101Lab** YouTube channel: https://www.youtube.com/@Electronic101Lab

Every project comes with the KiCad files, the Gerbers ready for a PCB fab, the bill of materials and the code.
Click a folder, or use **Code → Download ZIP** to get everything at once.

| # | Project | What it is | Status |
|---|---|---|---|
| 01 | [Breadboard Buddy](01-breadboard-buddy/) | 3 LEDs, 2 buttons and a trimmer that plug into a breadboard (Arduino / ESP32) | Rev. A, designed, not built yet |
| 02 | [Hello World with Arduino Uno](02-hello-world-uno/) | Blink, chaser and fade on the Breadboard Buddy LEDs | Code compiled; board not built yet |
| 03 | [Fuse Demo Board](03-fuse-demo-board/) | 12 V / 5 V supply with one protector of each type (5×20 time-lag glass fuse, SMD fuse, TR5, radial and SMD PTC, bridge against reverse polarity) + 3 Arduino sketches that tell you which protector opened, simulated in ngspice | Rev. A, designed and simulated, not built yet |
| 04 | [Transistor Adder](04-transistor-adder/) | Half adder from 11 NPN transistors: press A and B, LEDs show 1 + 1 = 10 | Rev. A, designed and simulated, not built yet |
| 05 | [Differential Pressure Sensors](05-diff-pressure-sensors/) | ND130 (differential) + DLHR (gage) on a board that plugs into a Waveshare ESP32-S3 3.5" touch display | Rev. A, built and running in our lab |
| 06 | [Servo with Arduino UNO](06-servo-arduino/) | 3 servo sketches (sweep, knob, the 50 Hz signal by hand) + a Servo Board that powers the servo on its own 5 V so the UNO stops resetting | Rev. A, designed and simulated, not built yet |
| 07 | [Transistor Switch](07-transistor-switch/) | One Arduino pin switches a DC motor and a relay through NPN transistors: base resistors calculated, flyback diodes, 3 sketches | Rev. A, designed and simulated, not built yet |
| 08 | [555 Timer Blinker](08-timer-555-blinker/) | An NE555 in astable mode blinks two LEDs with no microcontroller; the blink formula checked by simulation, plus 2 optional UNO sketches that measure it | Rev. A, designed and simulated, not built yet |
| 09 | [ADC Explorer](09-adc-explorer/) | Arduino `analogRead()`: a knob and an LDR light sensor as voltage dividers on A0/A1, a 4-LED bar on D3..D6, 3 sketches (raw counts, volts, LED bar) | Rev. A, designed and simulated, not built yet |
| 10 | [LED Bandgap Board](10-led-bandgap/) | Why a red LED drops 1.9 V and a blue one 3 V: energy bands explained, 5 LED colors whose forward voltage the UNO reads on A0..A4, 3 sketches (color scan, photon energy, two currents) | Rev. A, designed and simulated, not built yet |
| 11 | [RC Time Board](11-rc-time-lab/) | The capacitor in time: the UNO charges a slow RC (4.7 s) and a fast RC (0.1 s) from D7/D8 and reads them on A0/A1; the charging curve, tau = R × C and the 63.2 %, 3 sketches (Serial Plotter curve, measure tau with micros(), capacitance meter) | Rev. A, designed and simulated, not built yet |
| 12 | [PWM MOSFET Board](12-pwm-mosfet/) | PWM for real: the UNO dims a bank of 8 LEDs and sets a DC motor's speed through two logic-level MOSFETs (IRLZ44N); duty cycle, 490 Hz vs 25 kHz, the flyback diode, 3 sketches (LED dimmer, motor speed, Timer1 at 25 kHz) | Rev. A, designed and simulated, not built yet |
| 13 | [Melody Buzzer Board](13-melody-buzzer/) | Melodies with `tone()`: the UNO plays a tune on a passive buzzer and the same notes on an active one (which can't); how a frequency makes a note, the real frequencies of tone(), 3 sketches (scale, Twinkle Twinkle, active vs passive) | Rev. A, designed, not built yet |
| 14 | [Debounce Counter Board](14-debounce-counter/) | Why a button counts twice: a 4-LED binary counter, a raw button whose bounces are caught with an interrupt and `micros()`, an RC-filtered button, and software debounce with `millis()`, 3 sketches, simulated in ngspice | Rev. A, designed and simulated, not built yet |
| 15 | [RGB Mixer Board](15-rgb-mixer/) | Mix any color: 3 knobs drive a common-cathode RGB LED through PWM; what is inside an RGB LED, common cathode vs anode, why each color needs its own resistor (a shared one lights only red, simulated in ngspice), 3 sketches (color test, knob mixer with hex codes, color wheel) | Rev. A, designed and simulated, not built yet |
| 16 | [H-Bridge Motor Board](16-h-bridge-motor/) | Reverse a DC motor: a DRV8833 H-bridge runs a motor forward, reverse, brake and coast from 2 UNO pins; the four-switch H-bridge, shoot-through (13.9 A), brake vs coast and slow vs fast decay simulated in ngspice, 3 sketches (four states, speed + direction, safe reverse with nFAULT) | Rev. A, designed and simulated, not built yet |
| 17 | [Shift Register Board](17-shift-register-74hc595/) | 8 LEDs + a 7-segment display (16 outputs) from 3 UNO pins with two chained 74HC595; the clock and the latch bit by bit, the 70 mA chip budget, the daisy chain through QH', 3 sketches (bit by bit, running lights, counter) | Rev. A, designed and compiled, not built yet |
| 18 | [Stepper Driver Board](18-stepper-motor-28byj48/) | A 28BYJ-48 stepper with a ULN2003A and a LED on every phase, from 4 UNO pins; one coil = one step, full step and half step, the clamp diodes, why it loses steps and the ramp, 3 sketches (one step, half step, speed test) | Rev. A, designed and compiled, not built yet |
| 19 | [Parking Sensor Board](19-parking-sensor-hc-sr04/) | An HC-SR04 parking sensor: echo time to centimeters, a 4-LED distance bar and a passive buzzer that beeps faster when closer; temperature and the speed of sound, why soft or angled targets send no echo, 3 sketches (measure, LED bar, parking sensor) | Rev. A, designed and compiled, not built yet |
| 20 | [Thermo OLED Board](20-thermistor-oled-temperature/) | A 10 k NTC thermistor in a divider, the Beta equation from analogRead to °C, a 0.96" SSD1306 OLED over I2C with min/max and a graph, a HOT LED with hysteresis, and a sensor check (a loose wire reads −273 °C); ngspice simulation, 3 sketches | Rev. A, designed and compiled, not built yet |

**License:** hardware under CERN-OHL-P-2.0 (`LICENSE`), code under MIT (`LICENSE` inside each `firmware/` folder).
Build it, change it, even sell it — just credit Electronic101Lab.

*Archivos gratis de los proyectos del canal: KiCad, Gerber para fabricar, lista de partes y código. Usa
**Code → Download ZIP** para bajar todo junto.*
