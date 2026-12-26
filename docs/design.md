# Design notes

## Strength

Worst case: the arm straight out, holding 100 g. The weights are estimates; replace them with real ones as parts are printed.

| Shoulder has to hold | Weight | Distance | Load |
|---|---|---|---|
| Elbow servo | 69 g | 12 cm | 0.8 kg·cm |
| Wrist servo | 69 g | 22 cm | 1.5 kg·cm |
| Printed links | 100 g | 12 cm | 1.2 kg·cm |
| Screws, horns, wires | 50 g | 15 cm | 0.8 kg·cm |
| Object | 100 g | 25 cm | 2.5 kg·cm |
| **Total** | | | **6.8 kg·cm** |

Our servos are Miuzei MS24-A. The leaflet in the box gives a stall torque of **20.5 kg·cm at 4.8 V**, so there's about **3× margin**. That number is for a stalled servo; it can't hold that for long. Keep the everyday load under about a third of it. A gripper will use up part of the 100 g.

The leaflet gives the stall current (what a stuck servo draws) as **2.1 A at 4.8 V**, so about 8.5 A if all four get stuck. The 10 A supply covers that.

## 3D draft

`hardware/arm/arm.py` draws the whole arm. Since 2026-12-22 it uses the sizes we measured on the real parts ([below](#measured-sizes)). They were taken with a ruler, so print **one test holder first** and try a servo in it before printing more.

Build it (about 10 seconds), then look at it:

```
/Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python hardware/arm/arm.py
/Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python -m http.server 8765 --bind 127.0.0.1 --directory hardware/arm
```

and open <http://localhost:8765/viewer.html>. The sliders turn the four joints.

**How a joint is built.** All three arm joints are the same:

- The servo sits in a **holder**, a box it drops into and hangs in by its ears (the two tabs with screw holes).
- The next section has two **side plates**, one on each side of the holder. One is fixed to the servo's **horn**: the small metal arm that clamps onto the servo's shaft. The plate has two printed rails that hug the horn from both sides, so the horn turns the plate, and one M3 screw goes through a slot in the plate into the horn to hold it on.
- The other side plate has a **608 bearing** (a steel ring that turns easily) riding on a pin on the holder, exactly in line with the shaft. It carries the weight.

Each arm section is 3 printed parts: two flat side plates and a frame between them, which is also the holder for the next servo.

**Which way the horns point.** With every servo at its middle the arm stands straight up, facing forward. The base horn then points to the arm's left; the shoulder horn points straight up, square to its servo's body; the elbow and wrist horns point straight on, away from their servo's body. The [assembly sheet](assembly-sheet.pdf) shows it in pictures, with the steps for putting a horn on.

**The base.** The base servo stands upright in a round pedestal on a foot 160 mm wide and 220 mm long, 224 mm wide across the two clamp pads at the back. The foot reaches further back than forward, to make room for the electronics. The turret (the red turning part) sits on the base servo's horn with one sunk M3 screw from above. Here the horn lies in a groove in the turret's flat underside instead of between rails, so the turret can print flat on the bed; the horn points sideways there, so the screw is not under the shoulder servo. The turret slides on a ring on top of the pedestal, so the ring carries the arm and the servo only turns it. Two half rings under the turret hook under the pedestal's rim, so the arm can't lever the turret off. The shoulder servo lies on its side on the turret, which keeps the arm low: the shoulder shaft is 79 mm above the table.

**What the draft shows** (weights are estimates from the model: plastic counted as 60% solid, servos 69 g each as weighed):

| | |
|---|---|
| Width of an arm section | 66 mm |
| Moving arm (3 sections with their servos) | about 310 g |
| Shoulder load, arm straight out with 100 g | **7.0 kg·cm** of the servo's 20.5, close to the 6.8 estimated above |
| Printed plastic in total | about 590 g, of which the base is 316 g |
| Joint ranges without parts touching | base ±90°, shoulder 0–150° (flat forward, over the top, and part of the way back; flat back it would hit the stop button), elbow ±90°, wrist ±90° |

The script checks that no part sits inside another, as drawn and with each joint turned in 30° steps. It checks one joint at a time. Two joints bent together can still fold the arm into itself or into the table; the limits in the Pico program have to stop that (plan, step 5).

**The console:** one printed box across the back of the foot, 160 × 78 mm and 36 mm tall, with a flat cover. The stop button's yellow lid sits on top at one end, the end nearest the user and furthest from the moving parts; its contact block hangs down into the box, and its four screws also hold that end of the cover. The other end holds the electronics ([below](#electronics-area-and-the-pico-plug)). The fit check moves one joint at a time, so reaching back over the button with the base turned still needs a limit in the Pico's program (plan, step 5).

**Not drawn yet:** wires and their tie-down points, hard stops, a gripper. The clamps, and the wooden board the foot is screwed to later.

**Choices made in the draft, easy to change:**

- The base turn uses a printed slide ring, not a ball bearing, because a 608 doesn't fit around a servo. So only 3 of the 4 bearings on the parts list are used.
- The base is a lot of plastic (316 g). It can be hollowed out once the shape is settled, since the clamps or the wooden board keep the arm from tipping, not the base's weight.

## Measured sizes

Measured on 2026-12-22 with a ruler, to about half a millimetre ([filled-in sheets](measuring-sheet-filled.pdf)). The servo's label says **MS24**; its leaflet says MS24-A, body 40.0 × 20.5 × 40.5 mm, and the model uses those three.

| | Shop said or we guessed | Measured |
|---|---|---|
| Servo case height | 38.5 | 41 (leaflet: 40.5) |
| Bottom of servo to top of horn | 44.5 | 49 |
| Ear thickness | 2.5 | 3 |
| Ear holes, long way × short way | 49.5 × 10 | 48 × 10 |
| Servo weight with horn | 60 g | 69 g |
| Horn | metal disc, M3 holes | **metal arm**, one per servo, marked 25T: 35 mm long, arm 8 wide and 4 thick, round end 15 wide; two M3 threaded holes right through, 20 and 24 mm from the shaft; 4 mm gap under the arm |
| Plastic disc horn (not used) | | 20 mm wide, 2 mm thick, 12 holes; 2 × 12 mm pointed screws |
| Stop button: block under the lid | 46 | 24 (block 30 × 30; lid screws 50 × 50, 4 mm holes) |
| Terminal block | 70 × 45 × 25 | 57 × 38 × 27 (screws 50 × 32, 3 mm holes) |
| Fuse holder, power socket | | 41 × 12, 34 long and round, 13 across |
| Desk top at the edge | | 16 |

The cable leaves the servo at the shaft end, low down, so each holder and the base have a channel there.

**Why one screw:** the horn's two threaded holes are only 4 mm apart, and an M3 screw head is 5.5 mm wide, so two heads don't fit side by side. The rails carry the turning force; the screw only keeps the plate on. Use an M3 × 6 or 8 so the tip doesn't come out under the horn and touch the servo (4 mm gap).

**From the leaflet:** signal 500 to 2500 µs for 180°, middle at 1500 µs (what the Pico program already sends); a longer pulse turns it counterclockwise. Wires: brown minus, red plus, orange signal.

## Electronics area and the Pico plug

![The console from behind](mac-app-twin-rear.png)

Under the console's cover, side by side from the button's end: the **power socket** (its opening is in the back wall, so the plug goes in from behind), the **terminal block**, and the **Pico** with its USB socket at the back wall. The **fuse holder** lies across at the front wall, in front of the block and the Pico, clear of the corner where the base servo's cable comes in.

![Inside the console, seen from above](console-inside.svg)

- **Power socket** (round, 13 mm): pokes into a round hole in the back wall, its mouth level with the outside, so the plug goes in fully. A printed fork behind it takes the push; its two wires leave through the fork. A zip tie holds it down: it goes through two slots in the foot, with a groove underneath so the foot still sits flat.
- **Terminal block:** stands on four low bosses on the foot. Four M3 screws come up through the foot (heads sunk underneath), with a nut on top of each corner. Its bare underside only ever touches plastic.
- **Pico:** lies pins up, on two ledges between two lips, its USB socket at the back wall. The pin names are printed on that side of the board. The board lies 9.5 mm above the foot, so the three debug pins at its far end (they point the other way from the rest) hang free underneath. A small hook and a zip tie hold the far end down, away from the five wires. The tie runs under both ledges and over the pins.
- **Fuse holder:** lies loose in a pocket of low ribs, so the fuse can be changed.

Low ribs keep each part in its lane. The light green blocks in the model are the measured sizes of these parts.

- Power comes in at the back, goes through the fuse, then through a notch in the inner wall to the stop button and back, then to the terminal block.
- The servo cables come in through a notch at the top of the front wall. The base servo's cable comes in low down.
- The cover is held by the button's four screws at one end and two M3 screws at the other. Four M3 screws come up through the foot into the console's posts.
- Not drawn yet: a comb that holds the wires behind the Pico's plug. Until then, tie the wires together so a tug doesn't reach the pins.

**No breadboard and no breakout board in the finished arm.** The five wires the arm needs sit on five Pico pins in a row:

| Pico pin | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| What | Ground | GP2 base | GP3 shoulder | GP4 elbow | GP5 wrist |

- **The plug:** five jumper wires with a female end (a small socket that pushes onto a pin), side by side on pins 3 to 7.
- **The joins:** each jumper's other end is soldered to a servo's orange signal wire and covered with heat-shrink. The ground jumper goes to the minus side of the terminal block.
- **Printed:** a cradle the Pico snaps into, with its USB socket at the back wall; a clip that presses on the plug so it can't work loose; a comb that holds the wires just behind the plug, so a tug on a cable never reaches the pins; and a cover over everything.

The breadboard is still used for the first tests (plan, steps 1 and 3).

**Still to do:** the clip on the plug and the comb for the wires.

## Starting sizes

| | |
|---|---|
| Shoulder to elbow | 120 mm |
| Elbow to wrist | 100 mm |
| Wrist to end plate | 30 mm |

These are a starting point, not decided.

## Measure before designing

From a real servo, not from a listing. The **[measuring sheets](measuring-sheet.pdf)** have a drawing for every size and a line to write it on: print both pages and fill them in. Sheet 1 is the servo and its horn, sheet 2 the stop button, terminal block and small things. They are drawn by `docs/measure_sheet.py`.

![Measuring sheet 1](measure-1.svg)

- [ ] Body length, width, height
- [ ] Mounting ears: height, thickness, hole spacing and hole size (standard servos often have holes for M4, so M3 screws may need washers)
- [ ] Where the shaft sits along the body
- [ ] Horn: diameter, thickness, screw hole spacing and thread
- [ ] Where the cable comes out

## Rules for the parts

- **The servo turns the joint, a bearing or bolt on the far side carries it.** Hold every arm joint on both sides.
- **The base turn rides on its own bearing**, so the shaft doesn't carry the arm's weight.
- **Screws go into trapped M3 nuts**, not into plastic, so it comes apart easily.
- **Print direction matters.** Printed parts split between layers, so lay the links flat.
- **The foot is held down, or the arm tips over when stretched out.** Decided 2026-12-21: first with two clamps on the desk edge, later screwed to a piece of wood of about 30 × 30 cm. The foot has both built in: two flat clamp pads (44 × 32 mm) sticking out at the back corners, and four corner holes (4.5 mm, for wood screws of about 4 mm). With clamps, the back of the foot sits at the desk edge and the arm reaches into the desk.
- Hard stops in the plastic as well as limits in the code.
- No supports needed, if possible. Test-print the servo holder first.

## Lessons from the rover

- Print a small test piece before a big part.
- Measure every power source with a multimeter before connecting the electronics.
- Cover bare boards and wires, so a knock can't short them.
- 3MF files need shared corner points between triangles, or Bambu Studio loses holes. The rover's `write_plate` already does this.

## Open questions

- Does the exact servo have a 180° version with a metal horn in stock?
- Later, on the rover: does the size still suit its 385 × 121 mm deck?
