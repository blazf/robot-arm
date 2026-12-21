# Design notes

## Strength

Worst case: the arm straight out, holding 100 g. The weights are estimates; replace them with real ones as parts are printed.

| Shoulder has to hold | Weight | Distance | Load |
|---|---|---|---|
| Elbow servo | 60 g | 12 cm | 0.7 kg·cm |
| Wrist servo | 60 g | 22 cm | 1.3 kg·cm |
| Printed links | 100 g | 12 cm | 1.2 kg·cm |
| Screws, horns, wires | 50 g | 15 cm | 0.8 kg·cm |
| Object | 100 g | 25 cm | 2.5 kg·cm |
| **Total** | | | **6.5 kg·cm** |

A DS3218 is listed at [19 kg·cm at 5 V](https://rcdrone.top/products/dsservo-ds3218-digital-servo), so there's about **3× margin**. That number is for a stalled servo; it can't hold that for long. Keep the everyday load under about a third of it. A gripper will use up part of the 100 g.

The stall current wasn't in the listing. The power plan **assumes about 2 A per servo**, 8 A if all four get stuck. Check it when buying.

## 3D draft

`hardware/arm/arm.py` draws the whole arm. It is a draft to look at, **not for printing**: the servo sizes in it come from shop listings, not from a real servo.

Build it (about 10 seconds), then look at it:

```
/Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python hardware/arm/arm.py
/Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python -m http.server 8765 --bind 127.0.0.1 --directory hardware/arm
```

and open <http://localhost:8765/viewer.html>. The sliders turn the four joints.

**How a joint is built.** All three arm joints are the same:

- The servo sits in a **holder**, a box it drops into and hangs in by its ears (the two tabs with screw holes).
- The next section has two **side plates**, one on each side of the holder. One is screwed to the servo's **horn** (the metal disc on the servo's shaft). The servo turns it.
- The other side plate has a **608 bearing** (a steel ring that turns easily) riding on a pin on the holder, exactly in line with the shaft. It carries the weight.

Each arm section is 3 printed parts: two flat side plates and a frame between them, which is also the holder for the next servo.

**The base.** The base servo stands upright in a round pedestal on a foot 160 mm wide and 210 mm long. The foot reaches further back than forward, to make room for the electronics. The turret (the red turning part) is screwed to the base servo's horn and slides on a ring on top of the pedestal, so the ring carries the arm and the servo only turns it. Two half rings under the turret hook under the pedestal's rim, so the arm can't lever the turret off. The shoulder servo lies on its side on the turret, which keeps the arm low: the shoulder shaft is 74.5 mm above the table.

**What the draft shows** (weights are estimates from the model: plastic counted as 60% solid, servos 60 g each):

| | |
|---|---|
| Width of an arm section | 61.5 mm |
| Moving arm (3 sections with their servos) | about 320 g |
| Shoulder load, arm straight out with 100 g | **7.0 kg·cm** of the servo's 19, close to the 6.5 guessed below |
| Printed plastic in total | about 510 g, of which the base is 295 g |
| Joint ranges without parts touching | base ±90°, shoulder 0–180° (flat forward, over the top, flat back), elbow ±90°, wrist ±90° |

The script checks that no part sits inside another, as drawn and with each joint turned in 30° steps. It checks one joint at a time. Two joints bent together can still fold the arm into itself or into the table; the limits in the Pico program have to stop that (plan, step 5).

**Not drawn yet:** wires and their tie-down points, hard stops, a gripper. The electronics have a reserved area but no finished tray ([below](#electronics-area-and-the-pico-plug)). The base is a foot with 4 screw holes for a board; clamp or heavy foot is still open.

**Choices made in the draft, easy to change:**

- The base turn uses a printed slide ring, not a ball bearing, because a 608 doesn't fit around a servo. So only 3 of the 4 bearings on the parts list are used.
- The base is a lot of plastic (295 g). It can be hollowed out once the shape is settled. It also wants to be heavy.

## Electronics area and the Pico plug

![The draft from behind, with the electronics area](arm-draft-rear.jpg)

The foot has an area behind the pedestal, 66 × 144 mm, for the Pico, the terminal block, the capacitors, the fuse and the barrel jack. In the draft it is a low wall with two light green blocks: one the size of a Pico with its plug, one a **guess** for the terminal block (70 × 45 × 25 mm). Nothing there may be taller than 34 mm above the table, because the turret's rim passes over it. The weight sits at the back, which helps against tipping.

**No breadboard and no breakout board in the finished arm.** The five wires the arm needs sit on five Pico pins in a row:

| Pico pin | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| What | Ground | GP2 base | GP3 shoulder | GP4 elbow | GP5 wrist |

- **The plug:** five jumper wires with a female end (a small socket that pushes onto a pin), side by side on pins 3 to 7.
- **The joins:** each jumper's other end is soldered to a servo's orange signal wire and covered with heat-shrink. The ground jumper goes to the minus side of the terminal block.
- **Printed:** a cradle the Pico snaps into, with its USB socket at the back wall; a clip that presses on the plug so it can't work loose; a comb that holds the wires just behind the plug, so a tug on a cable never reaches the pins; and a cover over everything.

The breadboard is still used for the first tests (plan, steps 1 and 3).

**Still to do, once the terminal block has been measured:** draw the real tray with the cradle, clip, comb, mounts and cover, and replace the guessed block size in `arm.py`.

## Starting sizes

| | |
|---|---|
| Shoulder to elbow | 120 mm |
| Elbow to wrist | 100 mm |
| Wrist to end plate | 30 mm |

These are a starting point, not decided.

## Measure before designing

From a real servo, not from a listing:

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
- **The base needs weight or a clamp**, or the arm tips over when stretched out.
- Hard stops in the plastic as well as limits in the code.
- No supports needed, if possible. Test-print the servo holder first.

## Lessons from the rover

- Print a small test piece before a big part.
- Measure every power source with a multimeter before connecting the electronics.
- Cover bare boards and wires, so a knock can't short them.
- 3MF files need shared corner points between triangles, or Bambu Studio loses holes. The rover's `write_plate` already does this.

## Open questions

- Base: clamped to the table, or a wide heavy foot?
- Does the exact servo have a 180° version with a metal horn in stock?
- Later, on the rover: does the size still suit its 385 × 121 mm deck?
