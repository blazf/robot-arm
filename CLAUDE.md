# Robot arm

Desk robot arm: 4 joints, 25 cm reach, 100 g lift, 4 × DS3218 servos, old Raspberry Pi Pico over USB, controlled from the Mac. No gripper yet. Read `README.md` and `docs/plan.md` first; the plan's checkboxes show where the project stands. Tick them and update the docs as things get done.

## Decided
- 4 joints: base turn, shoulder, elbow, wrist tilt. The end is a flat plate.
- DS3218 180° servos on their own 5 V 10 A supply. The Pico runs on USB. Only the grounds are joined.
- Servo signals on GP2, GP3, GP4, GP5 (base, shoulder, elbow, wrist). No servo board.
- MicroPython on the Pico, Python on the Mac.
- Don't print servo holders until a real servo has been measured. `hardware/arm/arm.py` is a draft from listing sizes.

## Working with the user
- It's a project with their kid: explain things simply and step by step, and define new terms.
- Use they/them for people whose pronouns weren't given.
- Commit when asked. Push only after a clear OK, every time.
- Before anything moves: say what will move, and check that the arm is clear.
- Never put the user's email or keys in files or requests to outside services.

## Tools
- Printer: Bambu Lab P2S with AMS, Bambu Studio. Deliver print plates as 3MF. The user slices in the app, because slicing from the command line failed.
- Filament at last count: black, and a bit of red. Ask before planning colours.
- Screws: DFDU M3 kit (6/8/10/12/16/20/25/30 mm, nuts, washers).
- The Mac has no `python` command. Use a `.venv` and give commands as `.venv/bin/python ...`.

## Reuse from the rover: `/Users/blazf/Projects/hobby/mars-rover`
Copy what's needed into this project; don't change the rover's files from here.

| What | Where |
|---|---|
| CadQuery environment | `.venv-cad/bin/python` |
| Trapped nuts, slots, print poses | `hardware/frame/frame.py` |
| Fit check | `hardware/frame/frame_check.py` |
| 3D viewer | `hardware/frame/viewer.html` |
| 3MF print plates, Bambu project | `hardware/truck2/plates2.py` (`write_plate`), `hardware/truck2/bambu.py` |
| Xbox controller on the Mac, USB link | `mac/drive.py` |
| Text commands over USB on the Pico | `firmware/main.py` |

The rover stops its motors when commands stop. An arm must **hold its position** instead, or it falls: don't copy that part unchanged.
