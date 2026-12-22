# The Robot Arm app

A Mac app that shows a 3D twin of the arm and controls the real one through the Pico.

![The 3D twin in the app](mac-app-twin.png)

**Twin** means a copy on the screen that does what the real arm does. One honest limit: a hobby servo can't report where it really is. So the twin shows where the Pico is *telling* each servo to be. If a servo is unplugged, stuck or too weak, the twin won't know.

## Run it

Open `mac/RobotArm.xcodeproj` in Xcode and press Run (the ▶ button). Or build it from the Terminal:

```
xcodebuild -project mac/RobotArm.xcodeproj -scheme RobotArm -derivedDataPath mac/build build
open mac/build/Build/Products/Debug/RobotArm.app
```

## What's in the window

| | |
|---|---|
| The 3D view | Drag to turn it, scroll or pinch to zoom. The buttons on top jump to fixed views. Each floor square is 1 cm. |
| STOP, or the space bar | Halts every joint where it is. The servos keep holding, so nothing drops. Moving a slider afterwards starts it again. |
| Status | **Practice**: no Pico, only the picture moves. **Connected, servos off**: the Pico answers, but nothing moves yet. **Connected, servos holding**: the real servos follow. |
| Port and Connect | The app finds the Pico's USB port by itself. |
| Power servos… | Starts the servos. They jump to the pose on screen at full speed, so the app asks first. |
| Relax servos… | Stops the servos holding. **The arm drops**, so the app asks first. |
| Joints | One slider per joint. The first number is where you asked it to go, "now" is where it is on its way there. |
| Speed | How fast the joints turn, in degrees a second. It tops out at 60, and the Pico refuses anything faster (`MAX_SPEED` in `firmware/main.py`). |
| Poses | Saved positions. A pose outside a joint's limits stops at the limit. |

When a Pico is connected, the sliders only go as far as the Pico's limits. These start narrow, 45° each way, and are widened in `firmware/main.py` once a servo's real end positions are known.

## How the parts talk

```
Robot Arm app ──USB cable──▶ Pico (firmware/main.py) ──signal wires──▶ servos
     ▲                              │
     └──── "A 1 30.0 60.0 …" ◀──────┘   the Pico reports 20 times a second
```

The app and the Pico send each other short lines of text:

| The app sends | Meaning |
|---|---|
| `J 30 60 -20 0` | Where the four joints should go, in degrees: base, shoulder, elbow, wrist |
| `V 40` | Top speed, degrees a second, at most 60 |
| `STOP` | Halt every joint where it is, and hold there |
| `ON` | Start sending pulses to the servos |
| `OFF` | Stop sending pulses: the arm drops |
| `?` | Ask for the limits and the state |
| `P` | Ping; the Pico answers `PONG arm 1` |

| The Pico sends | Meaning |
|---|---|
| `A 1 30.0 60.0 -20.0 0.0` | 1 = servos on, then where each joint is being told to be |
| `L 0 base -45.0 45.0` | A joint's limits, after `?` |

Four rules are built in on purpose (see also [safety](safety.md)):

- **Nothing moves by itself.** After power-up the Pico sends no pulses. A servo only starts when someone presses Power servos… in the app and confirms.
- **The arm holds.** If the app is closed or the cable to the Mac is pulled while the Pico still has power, the Pico keeps the servos where they are. The rover stopped its motors when commands stopped; an arm would fall.
- **STOP freezes, it doesn't drop.** The STOP button and the space bar halt the arm in place. Only Relax servos… and cutting the power make it go limp.
- **The Pico moves gently.** The app only says where to go. The Pico speeds each joint up, cruises, and slows it down before the target.

Angles are the 3D model's: base 0° is forward, shoulder 0° is flat forward and 90° is straight up, elbow and wrist 0° are in line with the section before. Everything starts in **Middle** (0, 90, 0, 0), which is every servo in its middle position and the arm pointing straight up.

## Trying it without a Pico

`firmware/sim.py` is a pretend Pico. It runs the real `firmware/main.py` on the Mac and prints every pulse a servo would get.

```
python3 firmware/sim.py
```

It prints a port name, such as `port: /dev/ttys012`. Start the app with that port and it appears in the port list:

```
ARM_PORT=/dev/ttys012 mac/build/Build/Products/Debug/RobotArm.app/Contents/MacOS/RobotArm
```

## The files

| File | What |
|---|---|
| `mac/RobotArm/RobotArmApp.swift` | Where the app starts |
| `mac/RobotArm/ContentView.swift` | The window: controls on the left, 3D view on the right |
| `mac/RobotArm/ArmScene.swift` | Builds the 3D picture, with each section hanging on the joint before it |
| `mac/RobotArm/ArmController.swift` | Keeps track of targets and positions, and talks to the Pico |
| `mac/RobotArm/SerialPort.swift` | The USB line |
| `mac/RobotArm/Resources/arm.json`, `arm.bin` | The 3D model, written by `hardware/arm/arm.py`. Don't edit by hand. |
| `firmware/main.py` | The Pico's program |
| `firmware/sim.py` | The pretend Pico |

After changing the arm's shape in `hardware/arm/arm.py`, run it and build the app again, and the twin has the new shape.

## Not there yet

- The Xbox controller (plan, step 6).
- Tried on a real Pico. So far it has only been run against the pretend Pico.
- Shadows, and a warning when a pose would put the arm into the table or into itself.
