# Parts

The main parts were ordered on 2026-12-21.

## Have

| Part | Use |
|---|---|
| Raspberry Pi Pico (RP2040, headers soldered, no wireless) | Controls the servos. It can drive all 4 directly, no servo board needed. |
| Micro-USB cable | Commands from the Mac, power for the Pico only |
| Breadboard, jumper wires (SunFounder Thales kit) | Servo **signals**, and power for the small test servo only |
| 9g servo (Thales kit) | Step 1 test. Too weak for the arm's joints. |
| Potentiometers, 2 (Thales kit) | Could turn a joint by hand while testing |
| Blade fuse holder and fuses, 5–40 A | The red **10 A** in the 5 V line (four stuck servos draw about 8.4 A). Never 20 A or more here. |
| 16 AWG red and black wire | 5 V supply → fuse → terminal block |
| DFDU M3 screw kit | M3 × 6/8/10/12/16/20/25/30 socket head, nuts, washers, lock washers |
| Xbox controller, Mac | Steering |
| Bambu Lab P2S with AMS | All printed parts |

## Ordered

Ordered from Amazon on 2026-12-21, $133.92 before tax. The servos, stop button, terminal block and small parts have arrived and been measured (2026-12-22). Nothing is powered or tested yet.

| Part | Qty | What was ordered | Price |
|---|---|---|---|
| **20 kg servo, 180° version** (label: MS24; the notes used to call it DS3218, a look-alike) | 5 (4 + a spare) | Miuzei 20 kg digital servo, metal gears, 25T. One 4-pack and one single from the same listing. Listed at 22.8 kg·cm at 6.8 V; Leaflet: MS24-A, 20.5 kg·cm and 2.1 A stall at 4.8 V. Each came with a metal clamping arm horn with two M3 holes (the one we use) and plastic horns: a disc, a 4-arm star, a 6-arm star and arms. | $47.99 + $13.99 |
| **5 V 10 A power supply** | 1 | Aclorol 5 V 10 A 50 W enclosed brick, 5.5 × 2.1 mm plug | $19.99 |
| Barrel jack cable | 3 | 16 AWG pigtail, female 5.5 × 2.1 mm socket with red and black wire ends, 0.8 ft, listed at 15 A. Replaces the screw-terminal adapter, which is only made for 3–5 A. | $9.99 |
| Power distribution terminal block | 1 | OONO 30 A 2 × 6 module: inputs A and B, six outputs each, for 26–10 AWG wire. The small screws alternate A, B, A, B. **A is +, B is −.** No cover; the bare underside must never rest on metal. | $12.99 |
| Capacitors | 240 | ALLECIN 24-value kit. The arm uses two of the 1000 µF 16 V (10 × 16 mm). | $9.99 |
| Servo extension leads | 15 | 30 cm, 3-pin, male to female, 60-core. Brown = minus, red = +5 V, orange = signal. | $11.99 |
| 608 2RS bearings | 20 | SHKI, 8 × 22 × 7 mm, rubber seals. The draft uses 3. | $6.99 |

Wire joins are soldered and covered with heat-shrink tube (both at home), so no lever connectors were bought.

## Still to buy

| Part | Qty | What to look for |
|---|---|---|
| Black PLA | 1 spool (1 kg) | The 3D draft needs about 590 g, plus test prints. Skip only if well over 650 g is left. |
| Clamps | 2 | Small bar clamps or C-clamps with soft pads. The desk top is 16 mm thick and the foot 6 mm, so they must open to at least 25 mm, and reach in about 30 mm. Needed from step 4, not before. |

## Check when the parts arrive

- The servo label says 180°, and all five are the same.
- The supply's plug is centre positive, and it measures about 5 V.
- The horn: done. The draft uses the metal arm horn that came with each servo.
- The barrel jack socket doesn't get warm after the arm has worked for a while.

## Watch out for, if more servos are ever bought

- **270° servos.** Many 4-packs are this version. They work, but move less precisely for the same signal. Don't mix them with 180° ones.
- **Very cheap packs.** [Four for $19.89](https://www.walmart.com/ip/11994069724) contradicts itself on strength and comes with plastic horns.
- **"DS3218" from other makers.** Some list different strengths. Go by the torque **at 5 V**.

## Don't use

| Part | Why not |
|---|---|
| MP1584EN buck converters (rover spares) | 1.8 A is too weak for these servos, and one of them put out 5.64 V instead of 5 V. |
| The Mac's USB for the big servos | Far too little current. |
| MDD20A motor driver | For the rover's DC motors, not for servos. |
| PCA9685 servo board | Fine, but not needed for 4 servos. |

## Ordered later

| Part | Price | Notes |
|---|---|---|
| APIELE emergency stop button XB2-11ZS-BOX, 1NO1NC, 10 A, with box | $9.99 | Ordered 2026-12-21. The off switch for the servo power, so no power strip or outlet switch is needed. We use the NC contact (terminals 1 and 2). The yellow lid goes onto a printed socket at the back of the foot; the black box bottom is spare. |
