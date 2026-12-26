# Robot arm

Desk robot arm: 4 joints, 25 cm reach, 100 g lift, 4 × Miuzei MS24 servos (20 kg class), old Raspberry Pi Pico over USB, controlled from the Mac. No gripper yet. Read `README.md` and `docs/plan.md` first; the plan's checkboxes show where the project stands. Tick them and update the docs as things get done.

## Decided
- 4 joints: base turn, shoulder, elbow, wrist tilt. The end is a flat plate.
- Miuzei MS24 180° servos (the notes used to say DS3218) on their own 5 V 10 A supply. The Pico runs on USB. Only the grounds are joined.
- Servo signals on GP2, GP3, GP4, GP5 (base, shoulder, elbow, wrist). No servo board.
- The foot is held down so the arm can't tip: two clamps on the desk edge to start with (the foot has clamp pads at the back corners), a wooden board of about 30 × 30 cm later (four screw holes). No weights.
- MicroPython on the Pico (`firmware/main.py`). On the Mac a native app, Swift with SwiftUI and SceneKit (`mac/`, see `docs/app.md`). Python on the Mac only for tools, such as the CAD script and `firmware/sim.py`.
- The app shows a 3D twin. The model comes from `hardware/arm/arm.py`, which also writes `mac/RobotArm/Resources`: after changing the model, run it and build the app again.
- The Pico sends no pulses after power-up, the app asks before powering the servos, STOP (space bar) freezes the arm in place, and speed is capped at 60°/s in both the app and the Pico. Keep all four.
- Calibration (trim, direction, scale, limits per joint) lives on the Pico in `cal.json` and is set from the app's Calibrate page. While the servos have power the Pico refuses a direction change and big trim or scale steps: keep that too.
- `hardware/arm/arm.py` uses sizes measured with a ruler on 2026-12-22 (`docs/design.md`, Measured sizes). Print one test holder and try a servo in it before printing the rest.
- Print files: `hardware/arm/plates.py` writes the 3MF plates to `hardware/arm/print/` (run it after changing the model). Every printed part must be one solid piece and sit on the bed without the slicer inventing supports; check both before handing over a plate.
- The horn is the metal clamping arm that came with each servo. Printed rails hug it and one M3 screw (6 or 8 mm) holds the plate on; its two threaded holes are too close for two screw heads.

## Website
- `site/` is the build report, in the same look as blazfortuna.com (made with the `project-website` skill). `.github/workflows/pages.yml` publishes it to https://blazf.github.io/robot-arm/ on every push to `main` that changes `site/`.
- `site/` holds copies of the 3D model, the viewer, the wiring diagram, the measuring sheets and the app pictures. After changing any of them, run `python3 site/refresh.py`.
- When the status, the parts or the plan change, update the page's Now list, build log, parts table and sidebar too. Written as "we". No names, ages or email on the page.
- Preview: the `website` entry in `.claude/launch.json` (port 8766).

## Working with the user
- It's a project with their kid: explain things simply and step by step, and define new terms.
- Use they/them for people whose pronouns weren't given.
- Commit when asked. Push only after a clear OK, every time.
- Before anything moves: say what will move, and check that the arm is clear. The house rules are in `docs/safety.md`; follow them and point to them.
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
| WireViz, for `hardware/wiring/arm.yml` | `.venv/bin/wireviz` |
| Text commands over USB on the Pico | `firmware/main.py` |

The rover stops its motors when commands stop. An arm must **hold its position** instead, or it falls: don't copy that part unchanged.
