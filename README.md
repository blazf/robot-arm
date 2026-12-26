# Robot arm

**Website:** [blazf.github.io/robot-arm](https://blazf.github.io/robot-arm/)

A desk-sized, 3D-printed robot arm, built together by a parent and a kid, and controlled from the Mac. It ends in a flat plate for now, ready for a gripper later. Later it could ride on the [Mars rover](https://github.com/blazf/mars-rover).

**Status (2026-12-26):** the electronics are wired, the Pico runs the arm program, and the base and shoulder servos have moved, loose on the desk. The stop button works under power. The print files for the base are in `hardware/arm/print/`; the test plate goes first. The Mac app has not driven a real servo yet. Nothing is printed yet.

![First 3D draft of the arm](docs/arm-draft.jpg)

| | |
|---|---|
| Joints | 4: base turn, shoulder, elbow, wrist tilt |
| Reach | about 25 cm from the shoulder |
| Lift | 100 g with the arm straight out |
| Servos | 4 × Miuzei MS24 (20 kg class, 180°) |
| Brain | Raspberry Pi Pico (the old one, no wireless) |
| Control | A Mac app with a 3D twin of the arm → USB cable → Pico, later with the Xbox controller |
| Power | 5 V 10 A plug-in supply for the servos; the Mac's USB for the Pico |

```
Xbox controller ──▶ Mac ──USB──▶ Pico ──signal wires──▶ 4 servos
                                                          ▲
                        5 V 10 A supply ── fuse ──────────┘
```

## Documents

| File | What |
|---|---|
| [Plan](docs/plan.md) | The steps, in order, and when each one is done |
| [Parts](docs/bom.md) | What we have, what to buy, what to avoid |
| [Safety](docs/safety.md) | What can hurt, the house rules, and the two ways to stop the arm |
| [Wiring](docs/wiring.md) | The one-servo test and the full arm |
| [Design notes](docs/design.md) | Strength numbers, sizes, printing rules, open questions |
| [Website](site/index.html) | The build report in `site/`, published at https://blazf.github.io/robot-arm/ |
| [Mac app](docs/app.md) | The Robot Arm app: a 3D twin with a slider per joint, and how it talks to the Pico |
| [3D draft](hardware/arm/arm.py) | The arm as a 3D model, with a [viewer](docs/design.md#3d-draft) where the joints move |
| [CLAUDE.md](CLAUDE.md) | Instructions for Claude sessions in this folder |

## Next step

Move the small 9g servo from the Mac through the old Pico ([plan, step 1](docs/plan.md#1-move-one-small-servo)). Everything for it is already here, so it can be done while the [ordered parts](docs/bom.md#ordered) are on their way.
