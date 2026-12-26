# Plan

## 0. 3D draft

- [x] Draw the whole arm in 3D to see the shape and check sizes ([design notes](design.md#3d-draft)). It uses servo sizes from shop listings, so nothing is printed from it yet.

## 1. Move one small servo

Needs nothing new: the old Pico, micro-USB cable, breadboard, jumper wires and the 9g servo from the Thales kit.

- [x] Look at what's on the Pico. It had the rover's old `main.py` (MicroPython 1.17) and a traffic-light `test.py`. Replaced `main.py` with the arm's on 2026-12-25; `test.py` is still there.
- [ ] Wire the servo as in [wiring: one-servo test](wiring.md#one-servo-test).
- [x] Pico program (`firmware/main.py`): takes text commands over USB and moves the servos gently. Tested on the Mac with a pretend Pico, and on the real Pico with the servos off (2026-12-25: ping, limits, calibration list and targets answer). The first servo moved the same day.
- [x] Mac program: the Robot Arm app (`mac/`), with a 3D twin of the arm and a slider per joint. Tested with the pretend Pico; **not yet with the real one**.
- [ ] Put the program on the Pico, connect from the app, and move the 9g servo with the Base slider.

**Done when** the app can move the servo to an angle, smoothly, and it stays put when commands stop or the app is closed.

## 2. Order the parts

- [x] Ordered on 2026-12-21: servos, power supply, barrel jack cable, terminal block, capacitors, extension leads, bearings ([parts](bom.md#ordered)).
- [ ] Black PLA, if less than about 650 g is left.

## 3. Test the real servo and power supply

- [ ] Measure the supply before connecting anything: about 5 V, + and − where expected.
- [x] Print the measuring sheets and fill them in ([sheets 1 and 2](measuring-sheet-filled.pdf), [sheet 3](measuring-sheet-3-filled.pdf), 2026-12-22, with a ruler).
- [x] Put the measured sizes at the top of `hardware/arm/arm.py` and build the draft again ([what changed](design.md#measured-sizes)).
- [x] Measure the metal horn (sheet 3) and redraw the joints around it: rails that hug the horn, and one M3 screw.
- [ ] Check the tight fits (ear holes, bearing, the horn's 4 mm hole gap) with calipers if we get some.
- [x] Draw the console: one box across the back for the stop button, power socket, fuse, terminal block and Pico, with a cover.
- [ ] Still to draw inside it: the Pico cradle, the terminal block's four screws (50 × 32 mm), a clip for the fuse holder ([design notes](design.md#electronics-area-and-the-pico-plug)).
- [x] Run one big servo from the supply, with the Pico on USB and the grounds joined. Done 2026-12-25 with the base servo, loose on the desk: 20° each way at 20° a second, sent as text commands. Not yet from the app.
- [ ] Find its real end positions, starting in the middle.

**Done when** one big servo moves smoothly and the sizes are written down.

## 4. Base and shoulder

- [ ] Print one servo holder and one short plate with the horn rails first, and check that the servo and the horn fit.
- [ ] Design and print the base and shoulder.
- [x] Measure the stop button and draw its place to size: on one end of the console, with a post under each lid screw.
- [ ] Clamp the foot to the desk edge with two clamps on its back pads. Later, once the spot is settled: screw it to a piece of wood, about 30 × 30 cm, with four wood screws.
- [ ] Test with a stick as the arm: 100 g at 25 cm. Hold it for a minute and check the servo isn't getting hot.

**Done when** the shoulder lifts the test weight without shaking, overheating or tipping the base. **Don't print the rest before this passes.**

## 5. Elbow, wrist and end plate

- [ ] Print and mount them, set each servo to its middle before putting on the horn.
- [x] Calibrate page in the app, and calibration in the Pico program (trim, direction, scale, limits, saved on the Pico). Tested with the pretend Pico; **not yet with the real one**.
- [ ] Calibrate every joint ([how](app.md#calibrating)), and set its limits so the arm can't hit itself or the table.

## 6. Drive it with the Xbox controller

- [ ] Add the Xbox controller to the Robot Arm app (Apple's GameController framework; the rover's `mac/drive.py` shows which stick did what).
- [ ] Add saved positions, and a "rest" position to park in before power-off.

## Later

- Gripper on the end plate
- Move the end to a point in space (inverse kinematics), instead of joint by joint
- Put it on the rover. It needs a strong 5–6 V converter from the LiPo; the small buck converters are too weak.
