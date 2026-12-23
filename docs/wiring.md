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
5 V 10 A supply ── jack ─ + ── 7.5 or 10 A fuse ── STOP button ──▶ terminal block A (+) ──▶ servo red wires
                        └ − ────────────────────────────────────▶ terminal block B (−) ──▶ servo black/brown wires
                                                                        │
                                                                        └── Pico GND
```

| Joint | Signal pin | Pico physical pin |
|---|---|---|
| Base turn | GP2 | 4 |
| Shoulder | GP3 | 5 |
| Elbow | GP4 | 6 |
| Wrist tilt | GP5 | 7 |

- **A stop button the adult can reach.** The red emergency stop button sits in the plus wire, after the fuse: supply + → fuse → button terminal 1, button terminal 2 → terminal block A (+). It uses the NC contact (normally closed: current flows until the button is pushed). Pushed, it locks, the servos lose power and the arm goes limp at once; twist to release. The Pico stays on, since it runs from USB. Check with the multimeter which pair is NC before wiring ([safety](safety.md)).
- **Join the grounds.** Without the wire from Pico GND to the supply's minus, the servos can't read the signals.
- **Don't join the + sides.** The Pico gets its power from the Mac's USB. The supply's +5 V goes only to the servos.
- **Capacitors:** both across + and − at the terminal block, stripe to minus. The wrong way round they can burst.
- **No servo power through the breadboard.** It can't carry that much current.
- Keep the wire slack at each joint long enough for the full movement, and tie it down on both sides of the joint.
- In the finished arm the four signal wires and the ground wire are one five-wire plug on Pico pins 3 to 7, held by a printed clip ([design notes](design.md#electronics-area-and-the-pico-plug)). The breadboard is only for testing.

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
