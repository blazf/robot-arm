# Robot arm - joint program for the Pico (MicroPython, runs when the Pico gets power)
#
# The Mac sends text lines over the USB cable:
#
#   J <base> <shoulder> <elbow> <wrist>   where the joints should go, in degrees
#   V <speed>                             top speed, degrees per second (5..MAX_SPEED)
#   STOP                                  halt every joint where it is, and hold there
#   ON                                    start sending pulses: the servos take up their positions
#   OFF                                   stop sending pulses: the servos stop holding and the arm DROPS
#   ?                                     answers with the limits (L lines) and the state (A line)
#   P                                     ping, answers "PONG arm 1"
#
# The Pico answers, 20 times a second while something moves, else twice a second:
#
#   A <on> <base> <shoulder> <elbow> <wrist>     on = 1 while pulses are sent
#   L <number> <name> <lowest> <highest>         once per joint, after "?"
#
# Different from the rover on purpose: when commands stop coming, the rover stops its
# motors. An arm must HOLD where it is, or it falls. So there is no timeout here: the
# pulses keep going until OFF, or until the power is gone.
#
# After power-up the servos get no pulses. Nothing moves until the Mac sends ON. Until
# then a J line only sets where the servos will go when ON arrives. The Pico can't know
# where a servo really is: at ON each one jumps to its position at full speed.
#
# A servo reads its position from the length of a pulse that comes 50 times a second:
# 1500 microseconds (us) is the middle, about 11 us more or less turns it 1 degree.

import math
import sys
import uselect
import utime
from machine import Pin, PWM

# One row per joint. Angles are the 3D model's: base 0 = forward, shoulder 0 = flat forward
# and 90 = straight up, elbow and wrist 0 = in line with the section before.
#   name, pin, lowest, highest, angle at the servo's middle, direction (1 or -1)
# The limits start narrow (45 degrees each way, pulses 1000..2000 us). Widen them one
# servo at a time, once its real end positions have been found.
JOINTS = (
    ("base", 2, -45.0, 45.0, 0.0, 1),
    ("shoulder", 3, 45.0, 135.0, 90.0, 1),
    ("elbow", 4, -45.0, 45.0, 0.0, 1),
    ("wrist", 5, -45.0, 45.0, 0.0, 1),
)
US_MIDDLE = 1500
US_PER_DEGREE = 2000 / 180
US_LOWEST, US_HIGHEST = 500, 2500   # never send a pulse outside this, whatever the table says

SPEED = 40.0        # degrees per second, changed by V
MAX_SPEED = 60.0    # V can't go above this. Raise it only when everyone knows the arm.
ACCEL = 240.0       # how quickly a joint speeds up and slows down, degrees per second, each second
TICK_MS = 20        # one step of movement per servo pulse
N = len(JOINTS)

pwms = []
for _, pin, _, _, _, _ in JOINTS:
    p = PWM(Pin(pin, Pin.OUT, value=0))     # the pin is low before pulses could start
    p.freq(50)
    p.duty_u16(0)
    pwms.append(p)

try:
    led = Pin("LED", Pin.OUT, value=1)
except (TypeError, ValueError):
    led = Pin(25, Pin.OUT, value=1)          # plain Pico

pos = [j[4] for j in JOINTS]                 # where each joint is being told to be, right now
vel = [0.0] * N
target = list(pos)
on = False
speed = SPEED


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def write_pulses():
    for i, (_, _, _, _, middle, direction) in enumerate(JOINTS):
        us = US_MIDDLE + (pos[i] - middle) * direction * US_PER_DEGREE
        pwms[i].duty_ns(int(clamp(us, US_LOWEST, US_HIGHEST) * 1000) if on else 0)


def step(dt):
    """Move every joint a little towards its target: speed up, cruise, slow down in time."""
    moving = False
    for i in range(N):
        d = target[i] - pos[i]
        dist = abs(d)
        if dist < 0.01 and abs(vel[i]) < 1.0:
            pos[i], vel[i] = target[i], 0.0
            continue
        moving = True
        want = min(speed, math.sqrt(2 * ACCEL * dist)) * (1 if d > 0 else -1)
        vel[i] += clamp(want - vel[i], -ACCEL * dt, ACCEL * dt)
        s = vel[i] * dt
        if abs(s) >= dist and s * d > 0:
            pos[i], vel[i] = target[i], 0.0
        else:
            pos[i] += s
    return moving


def report():
    print("A", 1 if on else 0, *("%.1f" % p for p in pos))


def handle(line):
    global on, speed
    parts = line.split()
    if not parts:
        return
    cmd = parts[0].upper()
    try:
        if cmd == "J" and len(parts) == 1 + N:
            for i in range(N):
                target[i] = clamp(float(parts[1 + i]), JOINTS[i][2], JOINTS[i][3])
            if not on:                       # nothing is moving: this is only where ON will put the servos
                for i in range(N):
                    pos[i], vel[i] = target[i], 0.0
        elif cmd == "V" and len(parts) == 2:
            speed = clamp(float(parts[1]), 5.0, MAX_SPEED)
        elif cmd == "STOP":                 # stay exactly here; the servos keep holding
            for i in range(N):
                target[i], vel[i] = pos[i], 0.0
        elif cmd == "ON":
            on = True
        elif cmd == "OFF":
            on = False
            for i in range(N):
                target[i], vel[i] = pos[i], 0.0
        elif cmd == "?":
            for i, j in enumerate(JOINTS):
                print("L", i, j[0], j[2], j[3])
        elif cmd == "P":
            print("PONG arm 1")
            return
        else:
            print("ERR", line.strip())
            return
    except ValueError:
        print("ERR", line.strip())
        return
    write_pulses()
    report()


poll = uselect.poll()
poll.register(sys.stdin, uselect.POLLIN)

print("ARM ready")
last_tick = utime.ticks_ms()
last_report = last_tick

while True:
    if poll.poll(TICK_MS):
        handle(sys.stdin.readline())

    now = utime.ticks_ms()
    moving = False
    if utime.ticks_diff(now, last_tick) >= TICK_MS:
        dt = min(utime.ticks_diff(now, last_tick), 100) / 1000
        last_tick = now
        moving = step(dt) if on else False
        write_pulses()
    if utime.ticks_diff(now, last_report) >= (50 if moving else 500):
        last_report = now
        report()
