# 16 · Reverse a DC Motor: the H-Bridge Motor Board (Rev. A)

![H-Bridge Motor Board render](docs/render.png)

The project from our video **"How to Reverse a DC Motor with an H-Bridge and Arduino: Forward, Reverse, Brake and Coast
($10.92)"**. A Texas Instruments **DRV8833** H-bridge drives a small DC motor (Adafruit 711) **forward, in reverse, with a
brake and in coast** from two Arduino UNO pins. Along the way: the H-bridge as four switches, the one combination that
makes a short circuit (shoot-through), brake vs coast, slow decay vs fast decay PWM, why you brake before you reverse, and
how `nSLEEP` and `nFAULT` work.

![H-bridge, forward](docs/h_bridge_forward.jpg)

| AIN1 | AIN2 | AOUT1 | AOUT2 | Motor |
|---|---|---|---|---|
| 1 | 0 | H | L | FORWARD |
| 0 | 1 | L | H | REVERSE |
| 1 | 1 | L | L | BRAKE (both low-side switches on) |
| 0 | 0 | Z | Z | COAST (all off) |

(DRV8833 datasheet SLVSAR1E Rev. E, Table 1.)

![Wiring](docs/wiring.png)

| Area | What it does | Parts |
|---|---|---|
| A. Motor power | 5 V for the motor on its own screw terminal (DRV8833 VM: 2.7 to 10.8 V), 470 µF reserve | J1, C4 |
| B. Arduino UNO | J2: 1 = D9 (AIN1), 2 = D10 (AIN2), 3 = GND · J4: 1 = D8 (nSLEEP), 2 = D7 (nFAULT, use `INPUT_PULLUP`), 3 = GND | J2, J4 |
| C. H-bridge | DRV8833 (bridge A only): 10 µF on VM, 2.2 µF on VINT, 10 nF from VCP to VM; AISEN/BISEN and BIN1/BIN2 to GND | U1, C1, C2, C3 |
| D. Motor + LEDs | J3 to the motor; a red (FWD) and a green (REV) LED back to back with one 330 Ω resistor across the motor | J3, R1, D1, D2 |

`kicad/concept/` is a separate teaching drawing: a battery, four switches (S1..S4) and the motor. It is not a board.

50 × 40 mm, 2 layers, FR-4 1.6 mm, 1 oz, black mask. The DRV8833 is an HTSSOP-16 with a PowerPAD (0.65 mm pitch: hand-
solderable with flux and a fine tip, the pad needs hot air or a via-heated joint); six 0.3 mm vias tie the pad to the GND
copper on the back. Everything else is through-hole. Designed in KiCad 10.

▶ Video: Electronic101Lab on YouTube — https://www.youtube.com/@Electronic101Lab

> ⚠️ **Status: Rev. A, not built yet.** ERC 0 and DRC 0 (with JLCPCB's design rules), all 12 3D models present, and all
> three sketches compile for the Arduino UNO R3 with all warnings on and **0 warnings** (`firmware/compile_output/`).
> The board has not been manufactured or measured. The currents and stopping times in the video come from an ngspice
> simulation (`simulation/`); the motor on screen follows the exact logic of the sketches.

## The numbers

- DRV8833 datasheet (SLVSAR1E Rev. E): RDS(on) **200 mΩ high side + 160 mΩ low side** (VM 5 V, 500 mA, 25 °C); 1.5 A RMS /
  2 A peak per bridge (HTSSOP, VM 5 V); internal dead time 450 ns; overcurrent trip 2 to 3.3 A → bridge off, nFAULT low;
  nSLEEP has a 500 kΩ pull-down (unplugged = asleep), wake-up up to 1 ms.
- **Shoot-through** (both switches of one side on): 5 V / 0.36 Ω = **13.9 A** (ngspice: 13.89 A). The DRV8833's logic
  never allows it: two inputs, four safe states.

![Shoot-through](docs/shoot_through.jpg)

- Motor (Adafruit 711 product page): 6 V rated, no-load 70 mA max at 9100 rpm, stall 500 mA max. Model: R = 12 Ω and
  k = 5.41 mV/(rad/s) from those specs; **L = 1 mH and rotor inertia 1e-7 kg·m² are assumptions**.
- At 5 V (ngspice): start **401 mA** → 70 mA, about 7,291 rpm.
- **Brake vs coast**: down to 10 % speed in **57 ms** braking vs **181 ms** coasting (3.2×). The milliseconds depend on the
  assumed inertia; the ratio only depends on k, R and friction. Braking current: −332 mA for a moment.

![Brake vs coast](docs/brake_vs_coast.jpg)

- **Reversing at full speed**: −731 mA (above the motor's 500 mA stall rating). Brake 150 ms first: −401 mA, like a start.
- **50 % PWM at 490 Hz**: slow decay (drive + brake) ≈ 2,897 rpm; fast decay (drive + coast) ≈ 5,536 rpm.

## Firmware (`firmware/`, MIT)

| Sketch | What it does | Size (UNO R3) |
|---|---|---|
| `01_FourStates` | FORWARD 2 s, BRAKE 1 s, REVERSE 2 s, COAST 1 s from a table; prints the state; checks nFAULT | 2,720 bytes (8%) |
| `02_SpeedAndDirection` | `setMotor(-255..255)`: sign = direction, size = speed; slow decay (or fast with `SLOW_DECAY = false`); sweeps full reverse → full forward with `millis()` | 3,158 bytes (9%) |
| `03_SafeReverse` | `f`/`r`/`b`/`c` from the Serial Monitor; ramps down in 510 ms, brakes 150 ms, ramps up the other way; on nFAULT it coasts, sleeps 1 s and restarts | 3,148 bytes (9%) |

## Files

- `kicad/` — schematic, PCB, project, netlist, STEP, ERC/DRC reports, the channel logo footprints (`e101.pretty`), the
  green-lens LED 3D model (`HBridgeBoard.3dshapes`), `concept/` (the four-switch drawing).
- `fabrication/` — Gerbers + drill (`HBridgeBoard_revA_gerbers_JLCPCB.zip`: 2 layers, 1.6 mm, 1 oz, black mask, lead-free HASL).
- `bom/` — parts list with DigiKey part numbers and prices (`costo.json`).
- `docs/` — schematic and concept PDFs, assembly drawing, renders, wiring, truth table, simulation graphics.
- `simulation/` — the ngspice simulation and its results.

## Cost (DigiKey, USD, quantity 1, December 2026; shipping and taxes not included)

Parts for one board **$6.92** (the DRV8833 is the most expensive part, $3.02; the two screw terminals $1.90) + 5 bare PCBs
at JLCPCB **$4.00** (their online price for 2-layer boards up to 100 × 100 mm) = **$10.92**. Plus the Adafruit 711 motor
($1.95) and an Arduino UNO. Nothing was ordered for the video.

## To do before you order

- Build it and measure: start and braking current, the real stopping times, the motor's inductance and inertia.
- The 10 µF 0805 (CL21A106KAYNNNE) was out of stock at DigiKey on Dec 29, 2026: any 10 µF ≥ 16 V X5R/X7R 0805 works.
- Use a separate 5 V supply for the motor (not the UNO's 5 V pin) and share the ground.
