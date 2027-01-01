# BOM Parking Sensor Board Rev. A

Part numbers only (no prices). MPN and DigiKey PN verified on DigiKey (07_KiCad/ParkingSensor_ParkingBoard_revA_KiCad/verificacion_digikey.csv).

| Qty | References | Description | Value | Manufacturer | MPN | Supplier | Supplier PN | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| 1 | J1 | 1x6 pin header 2.54 mm (to the UNO) | UNO | Sullins Connector Solutions | PRPC006SAAN-RC | DigiKey | 35-PRPC006SAAN-RC-ND | PinHeader_1x06_P2.54mm_Vertical |
| 2 | J2 J3 | 1x4 pin header 2.54 mm (LED bar to the UNO; HC-SR04 jumpers) | UNO BAR | Sullins Connector Solutions | PRPC004SAAN-RC | DigiKey | 35-PRPC004SAAN-RC-ND | PinHeader_1x04_P2.54mm_Vertical |
| 1 | C1 | 100 nF 50 V X7R ceramic, 2.54 mm leads (+5V bypass at the sensor) | 100nF | KEMET | C320C104K5R5TA | DigiKey | 399-4264-ND | C_Disc_D5.0mm_W2.5mm_P2.50mm |
| 1 | BZ1 | Passive magnetic buzzer 12 mm, 5 V, 2.4 kHz rated | CEM-1206S | Same Sky (formerly CUI Devices) | CEM-1206S | DigiKey | 102-1155-ND | Buzzer_12x9.5RM7.6 |
| 1 | Q1 | NPN transistor 40 V 1 A, TO-92 (buzzer switch) | PN2222A | onsemi | PN2222ABU | DigiKey | PN2222AFS-ND | TO-92_Inline_Wide |
| 1 | D5 | 1N4007 rectifier diode 1 A 1000 V, DO-41 (buzzer flyback) | 1N4007 | onsemi | 1N4007G | DigiKey | 1N4007GOS-ND | D_DO-41_SOD81_P10.16mm_Horizontal |
| 1 | R1 | 1 k 5 % 1/4 W carbon film (Q1 base) | 1k | YAGEO | CFR-25JB-52-1K | DigiKey | 1.0KQBK-ND | R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal |
| 1 | R2 | 10 k 5 % 1/4 W carbon film (Q1 pull-down) | 10k | YAGEO | CFR-25JB-52-10K | DigiKey | 13-CFR-25JB-52-10K-ND | R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal |
| 4 | R3 R4 R5 R6 | 330 ohm 5 % 1/4 W carbon film (LED bar) | 330 | YAGEO | CFR-25JB-52-330R | DigiKey | 330QBK-ND | R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal |
| 2 | D1 D2 | 5 mm green LED (bar 1-2) | Green | Kingbright | WP7113GD | DigiKey | 754-1263-ND | LED_D5.0mm |
| 1 | D3 | 5 mm yellow LED (bar 3) | Yellow | Kingbright | WP7113YD | DigiKey | 754-1284-ND | LED_D5.0mm |
| 1 | D4 | 5 mm red LED (bar 4) | Red | Kingbright | WP7113ID | DigiKey | 754-1264-ND | LED_D5.0mm |
| 1 | PCB | PCB 64 x 42 mm, 2 layers FR-4 1.6 mm (Gerbers in 07_KiCad/JLCPCB_upload) | Rev A | - | - | - | - | - |
| 1 | SENSOR | HC-SR04 ultrasonic distance module, 5 V (off-board, 4 female-female jumpers to J3) |  | - | HC-SR04 | - | - | - |
| 1 | UNO | Arduino UNO R3 (off-board, drives the board with jumper wires) |  | Arduino | A000066 | DigiKey | 1050-1024-ND | - |
