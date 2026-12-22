# Plan

## 0. 3D draft

- [x] Draw the whole arm in 3D to see the shape and check sizes ([design notes](design.md#3d-draft)). It uses servo sizes from shop listings, so nothing is printed from it yet.

## 1. Move one small servo

Needs nothing new: the old Pico, micro-USB cable, breadboard, jumper wires and the 9g servo from the Thales kit.

- [ ] Look at what's on the Pico. It probably still has the rover's `main.py`, which drives GP2, GP3, GP6 and GP7. Replace it **before** connecting a servo.
- [ ] Wire the servo as in [wiring: one-servo test](wiring.md#one-servo-test).
- [x] Pico program (`firmware/main.py`): takes text commands over USB and moves the servos gently. Written and tested on the Mac with a pretend Pico; **not yet on the real Pico**.
- [x] Mac program: the Robot Arm app (`mac/`), with a 3D twin of the arm and a slider per joint. Tested with the pretend Pico; **not yet with the real one**.
- [ ] Put the program on the Pico, connect from the app, and move the 9g servo with the Base slider.

**Done when** the app can move the servo to an angle, smoothly, and it stays put when commands stop or the app is closed.

## 2. Order the parts

- [x] Ordered on 2026-12-21: servos, power supply, barrel jack cable, terminal block, capacitors, extension leads, bearings ([parts](bom.md#ordered)).
- [ ] Black PLA, if less than about 650 g is left.

## 3. Test the real servo and power supply

- [ ] Measure the supply before connecting anything: about 5 V, + and − where expected.
- [ ] Print the [measuring sheets](measuring-sheet.pdf) and fill them in: sheet 1 for one servo and its horn, sheet 2 for the stop button, terminal block and small things.
- [ ] Put the measured sizes at the top of `hardware/arm/arm.py` and build the draft again.
- [ ] Measure the terminal block, fuse holder and barrel jack, and draw the electronics tray with the Pico cradle ([design notes](design.md#electronics-area-and-the-pico-plug)).
- [ ] Run one DS3218 from the supply, with the Pico on USB and the grounds joined.
- [ ] Find its real end positions, starting in the middle.

**Done when** one big servo moves smoothly and the sizes are written down.

## 4. Base and shoulder

- [ ] Print one servo holder first and check that the servo and horn fit.
- [ ] Design and print the base and shoulder.
- [ ] Measure the stop button (lid size, screw spacing, how far the contact block hangs down) and draw its real socket.
- [ ] Clamp the foot to the desk edge with two clamps on its back pads. Later, once the spot is settled: screw it to a piece of wood, about 30 × 30 cm, with four wood screws.
- [ ] Test with a stick as the arm: 100 g at 25 cm. Hold it for a minute and check the servo isn't getting hot.

**Done when** the shoulder lifts the test weight without shaking, overheating or tipping the base. **Don't print the rest before this passes.**

## 5. Elbow, wrist and end plate

- [ ] Print and mount them, set each servo to its middle before screwing on the horn.
- [ ] Set safe limits for every joint in the Pico program, so the arm can't hit itself or the table.

## 6. Drive it with the Xbox controller

- [ ] Add the Xbox controller to the Robot Arm app (Apple's GameController framework; the rover's `mac/drive.py` shows which stick did what).
- [ ] Add saved positions, and a "rest" position to park in before power-off.

## Later

- Gripper on the end plate
- Move the end to a point in space (inverse kinematics), instead of joint by joint
- Put it on the rover. It needs a strong 5–6 V converter from the LiPo; the small buck converters are too weak.
