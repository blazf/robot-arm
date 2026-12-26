# Wiring

## One-servo test

Only for the small **9g servo**, with nothing attached to it.

| Servo wire | Pico |
|---|---|
| Brown or black (GND) | GND, pin 38 |
| Red (+5 V) | VBUS, pin 40 |
| Orange, yellow or white (signal) | GP2, pin 4 |

Pins 38 and 40 are on the right side, 3rd and 1st from the top, with the USB connector up and the chips facing you. Unplug the USB before changing any wire. If the Pico restarts when the servo moves, the servo is pulling too much: stop and use the 5 V supply.

**Never power a big servo from the Pico.**

## The full arm

![Wiring of the full arm](wiring.svg)

The picture is drawn by `docs/wiring_diagram.py`; change the script and run it again when the wiring changes.

**Pin by pin**, in the same kind of diagram as the rover's. Every box is a part, every row a pin or screw, every line a wire in its real colour:

[![Pin-by-pin wiring](../hardware/wiring/arm.png)](../hardware/wiring/arm.svg)

Source: [`hardware/wiring/arm.yml`](../hardware/wiring/arm.yml) (WireViz, a program that draws wiring from a text file). After editing it, draw it again with the rover's copy of the program:

```
/Users/blazf/Projects/hobby/mars-rover/.venv/bin/wireviz hardware/wiring/arm.yml
```

The same thing in text:

```
5 V 10 A supply ── jack ─ + ──── 10 A fuse ──────── STOP button ──▶ terminal block A (+) ──▶ servo red wires
                        └ − ────────────────────────────────────▶ terminal block B (−) ──▶ servo black/brown wires
                                                                        │
                                                                        └── Pico GND
```

| Joint | Signal pin | Pico physical pin | Jumper colour |
|---|---|---|---|
| Base turn | GP2 | 4 | orange |
| Shoulder | GP3 | 5 | yellow |
| Elbow | GP4 | 6 | green |
| Wrist tilt | GP5 | 7 | blue |

The colour is that of the short jumper wire between the Pico and the servo's lead. A different colour for each joint makes it easy to see which is which. The servo's own signal wire is always orange.

- **A stop button the adult can reach.** The red emergency stop button sits in the plus wire, after the fuse: supply + → fuse → button terminal 1, button terminal 2 → terminal block A (+). It uses the NC contact (normally closed: current flows until the button is pushed). Pushed, it locks, the servos lose power and the arm goes limp at once; twist to release. The Pico stays on, since it runs from USB. Check with the multimeter which pair is NC before wiring ([safety](safety.md)).
- **Join the grounds.** Without the wire from Pico GND to the supply's minus, the servos can't read the signals.
- **Don't join the + sides.** The Pico gets its power from the Mac's USB. The supply's +5 V goes only to the servos.
- **Capacitors:** both across + and − at the terminal block, stripe to minus. The wrong way round they can burst.
- **No servo power through the breadboard.** It can't carry that much current.
- Keep the wire slack at each joint long enough for the full movement, and tie it down on both sides of the joint.
- In the finished arm the four signal wires and the ground wire are one five-wire plug on Pico pins 3 to 7, held by a printed clip ([design notes](design.md#electronics-area-and-the-pico-plug)). The breadboard is only for testing.

## The terminal block

The block (marked D-1459) shares the power out to the servos. It has two big screws on one end, **A** and **B**, and twelve small screws in two lines of six.

```
            A1  B1  A2  B2  A3  B3
  A in  ▶
  B in  ▶
            A4  B4  A5  B5  A6  B6
```

- **The small screws take turns: A, B, A, B.** They are not one line of A and one line of B. Read the white label next to each screw.
- All seven A screws are joined inside the board, and all seven B screws. **A is plus, B is minus.**
- Check it with the multimeter set to beep, before any wire goes in: A in to each of A1 to A6 beeps, B in to each of B1 to B6 beeps, and A in to B in stays silent.
- The underside is bare solder points. Nothing metal may touch it.

| Screws | What goes in |
|---|---|
| A in, B in | Red 3 from the stop button, Black from the power socket |
| A1, B1 | Base servo: red, brown |
| A2, B2 | Shoulder servo: red, brown |
| A3, B3 | Elbow servo: red, brown |
| A4, B4 | Wrist servo: red, brown |
| A5 | spare |
| B5 | Ground wire from Pico pin 3 |
| A6, B6 | Both capacitors: plus legs in A6, stripe legs in B6 |

**The capacitors.** A6 and B6 sit side by side, so the legs go straight in without bending: the longer leg (plus) into A6, the leg by the stripe (minus) into B6. Twist the two plus legs together and the two minus legs together first, so both capacitors share the same two screws. Lay the cans down flat so the cover fits. An adult checks the stripe is on B before the supply is plugged in.

## Wire lengths

Worked out from the 3D model's sizes on 2026-12-23, before anything was printed. They are cut lengths with slack already added, rounded up. **Lay each wire in the real console before cutting it.**

Power wires inside the console (16 AWG):

| Wire | From → to | Cut to about |
|---|---|---|
| Red 1 | Power socket + → fuse holder IN | 10 cm |
| Red 2 | Fuse holder OUT → stop button terminal 1 | 16 cm |
| Red 3 | Stop button terminal 2 → terminal block A in | 18 cm |
| Black | Power socket − → terminal block B in | 8 cm |

- The power socket comes with its own red and black wires, about 24 cm each. Red 1 and Black are those wires, trimmed.
- If the fuse holder has its own wire tails, they become part of Red 1 and Red 2.
- Red 2 and Red 3 include about 8 cm extra, so the yellow lid can be lifted off with the wires still attached.
- The fuse is the **red 10 A** blade fuse. Four stuck servos draw about 8.4 A (2.1 A each, from the leaflet).

Small wires inside the console:

| Wire | From → to | Use |
|---|---|---|
| Ground | Pico pin 3 → terminal block B5 | a 10 cm jumper |
| Signal, 4 of them | Each servo's orange wire → Pico pins 4 to 7 | 10 cm jumpers: orange, yellow, green, blue |
| Servo plus and minus tails | Each lead's red and brown → block A1 to A4, B1 to B4 | about 6 cm each |
| Capacitors | Legs straight into A6 and B6, which sit side by side | no wire |

Servo leads. Each servo has its own 30 cm cable, and the extension leads are 30 cm:

| Servo | Path needs about | Use |
|---|---|---|
| Base | 14 cm | its own cable; coil the spare |
| Shoulder | 25 cm | its own cable; add an extension if it's tight when the base turns |
| Elbow | 42 cm | own cable + one extension (60 cm), about 18 cm spare |
| Wrist | 53 cm | own cable + one extension (60 cm), about 7 cm spare |

The paths include a loop of about 5 cm at every joint the cable crosses, and about 8 cm for the base turning.

- **Never cut a servo's own cable.** If a plug has to come off, cut an extension lead; there are 15.
- **Check the wrist lead by hand.** 7 cm spare isn't much. With the power off, move every joint to both ends and watch that no cable goes tight.
- **Cut long, trim later.**
- One guess to check on the real part: whether the fuse holder has wire tails or screw ends. It changes Red 1 and Red 2 by a few centimetres.

## First power-up, every time something was rewired

1. Arm in its rest position, nothing in reach. Fingers and cables clear.
2. Servo + disconnected: plug in the supply and measure about 5 V at the terminal block, with + and − the right way round.
3. Unplug, connect **one** servo, plug in, and test it. Then add the next.
4. Smell, smoke, or a servo too hot to touch: pull the supply's plug.

Servos can jump when they get power, and the arm **drops** when it loses power. Park it in the rest position before unplugging.

## Signals

| | |
|---|---|
| Frequency | 50 Hz |
| Middle | 1500 µs |
| Safe range to start with | 1000–2000 µs |
| Full range | often 500–2500 µs; find it carefully for each servo |
