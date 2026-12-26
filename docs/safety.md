# Safety

The arm is small, but it is strong enough to pinch hard, and it can't feel when it is pushing against a person. Read this together before the first big servo gets power.

## What can hurt

| | Why |
|---|---|
| **Pinching at a joint** | The biggest risk. Each servo is in the 20 kg·cm class. Right at a joint, where the side plates pass the servo holder like scissors, that is enough to hurt a finger badly. Out at the end plate it is about 1 kg of push. |
| **It doesn't feel anything** | The arm has no sensors. With a hand in the way, a servo keeps pushing at full strength until someone stops it. |
| **Jumps** | When the servos get power, each one snaps to its position at full speed. |
| **Dropping** | When the servo power goes, the arm falls under its own weight. |
| **Face and eyes** | On a desk, the arm swings at a seated child's face height. A gripper will add a pointed end. |
| **Heat** | 5 V can't give a shock. But the supply can deliver 10 A: a short circuit can make a wire hot enough to burn, a capacitor connected backwards can burst, and a stuck servo gets too hot to touch. |

## House rules

1. **Hands off while the servos have power.** Look, don't touch. To move or fix anything by hand, switch the power off first.
2. **An adult is there, with a hand near the red button,** every time the servos have power.
3. **Faces stay outside the arm's reach,** about 30 cm around the base. Sit back from it.
4. **Say it before you start it.** Whoever presses Power servos… or sends a move says "arm moving" first, and waits until everyone has their hands away.
5. **Something wrong? Stop first, ask later.** A strange noise, a smell, a servo that hums and doesn't move, anything caught: space bar or red button.
6. **Never powered and alone.** Park the arm, then push the red button and unplug the supply before leaving the room.
7. **Tie back long hair, and no dangling sleeves, cords or necklaces** near the arm.
8. **Safety glasses once there is a gripper,** or whenever the arm holds something that could fly off.
9. **Power off and unplugged before touching wires.** Then follow "First power-up" in [wiring](wiring.md) every time something was rewired.

## Two ways to stop it

| | What it does | Use it when |
|---|---|---|
| **STOP in the app, or the space bar** | Every joint halts where it is and keeps holding. Nothing drops. | The arm is heading somewhere it shouldn't, or you just want it to wait. |
| **The red stop button on the foot** | The servos lose power and the arm goes limp and drops. | Something or someone is caught, the app or the Mac has frozen, anything smells or smokes. |

**After pushing the red button, don't twist it out straight away.** The Pico runs on USB and keeps sending its signals, so the servos would jump back at full speed. First press Relax servos… in the app, then release the button.

The space bar depends on the Mac, the app, the cable and the Pico all working. The red button depends on nothing: it cuts the servo power itself. That is why it has to be within the adult's reach, and why it is the one to use when someone is caught: a limp arm lets go, a frozen arm keeps squeezing.

Practise both with the small 9g servo, before the big servos arrive.

## What the arm does for you

- After power-up nothing moves. The Pico sends no pulses until someone presses Power servos… in the app and confirms.
- The app warns before powering the servos and before relaxing them.
- Joints speed up and slow down gently, and the top speed is capped at 60° a second in the app and again in the Pico.
- Each joint has limits in the Pico's program. They start narrow, 45° each way.
- A 10 A fuse (the red one) sits in the 5 V line.
- The foot is clamped or screwed down, so the arm can't tip over.

## Still to add

- Printed guards over the gaps at the joints, and hard stops in the plastic (after the servos are measured).
- Limits that keep the arm out of the table and out of itself when two joints bend together (plan, step 5).
- A covered tray for the electronics, so nothing metal can fall onto bare contacts.
