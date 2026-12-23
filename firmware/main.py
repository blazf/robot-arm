# Robot arm - joint program for the Pico (MicroPython, runs when the Pico gets power)
#
# The Mac sends text lines over the USB cable:
#
#   J <base> <shoulder> <elbow> <wrist>   where the joints should go, in degrees
#   V <speed>                             top speed, degrees per second (5..MAX_SPEED)
#   STOP                                  halt every joint where it is, and hold there
#   ON                                    start sending pulses: the servos take up their positions
#   OFF                                   stop sending pulses: the servos stop holding and the arm DROPS
#   ?                                     answers with the limits (L lines), the calibration (C lines) and the state (A line)
#   P                                     ping, answers "PONG arm 1"
#   C                                     answers with the calibration, one C line per joint
#   C <number> <trim> <direction> <scale> <lowest> <highest>     set one joint's calibration (see below)
#   SAVE                                  keep the calibration in the Pico's memory, answers "SAVED"
#
# The Pico answers, 20 times a second while something moves, else twice a second:
#
#   A <on> <base> <shoulder> <elbow> <wrist>     on = 1 while pulses are sent
#   L <number> <name> <lowest> <highest>         once per joint, after "?"
#   C <number> <trim> <direction> <scale> <lowest> <highest>     once per joint, after "?" or "C"
#
# Calibration makes the model's degrees and the real arm agree. Each joint has:
#   trim        degrees added at the servo, to put its middle exactly right (the horn only fits every 14.4 degrees)
#   direction   1 or -1: which way the servo turns for "more degrees"
#   scale       1.0 if the servo's degrees are true; a little more or less if it turns too little or too much
#   lowest, highest   how far the joint may go
# It lives in the file cal.json on the Pico after SAVE; until then a change is gone at power-off.
# While the servos have power, the direction can't change and trim and scale only in small steps,
# so that a calibration line can never make the arm jump.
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

import json
import math
import sys
import uselect
import utime
from machine import Pin, PWM

# One row per joint. Angles are the 3D model's: base 0 = forward, shoulder 0 = flat forward
# and 90 = straight up, elbow and wrist 0 = in line with the section before.
#   name, pin, lowest, highest, angle at the servo's middle, direction (1 or -1)
# These are the values before calibration. The limits start narrow (45 degrees each way,
# pulses 1000..2000 us). Widen them one servo at a time, from the app's Calibrate page,
# once its real end positions have been found.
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
CAL_FILE = "cal.json"
TRIM_MAX = 20.0                 # degrees: more than this means the horn should go on a tooth further
SCALE_MIN, SCALE_MAX = 0.8, 1.2
REACH = 90.0                    # a joint can never be allowed further than this from its servo's middle
TRIM_STEP, SCALE_STEP = 2.0, 0.05   # the biggest change in one C line while the servos have power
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

trim = [0.0] * N                             # the calibration, one value per joint
direction = [j[5] for j in JOINTS]
scale = [1.0] * N
lowest = [j[2] for j in JOINTS]
highest = [j[3] for j in JOINTS]


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def write_pulses():
    for i in range(N):
        turn = (pos[i] - JOINTS[i][4]) * scale[i] + trim[i]          # degrees from the servo's middle
        us = US_MIDDLE + turn * direction[i] * US_PER_DEGREE
        pwms[i].duty_ns(int(clamp(us, US_LOWEST, US_HIGHEST) * 1000) if on else 0)


def set_cal(i, t, d, s, lo, hi):
    """Take one joint's calibration if it is sensible and safe right now. Says whether it did."""
    middle = JOINTS[i][4]
    if d not in (1, -1) or abs(t) > TRIM_MAX or not SCALE_MIN <= s <= SCALE_MAX:
        return False
    if hi - lo < 1 or lo < middle - REACH or hi > middle + REACH:
        return False
    if on and (d != direction[i] or abs(t - trim[i]) > TRIM_STEP + 0.001 or abs(s - scale[i]) > SCALE_STEP + 0.001):
        return False                         # this would make a powered servo jump
    trim[i], direction[i], scale[i], lowest[i], highest[i] = t, d, s, lo, hi
    target[i] = clamp(target[i], lo, hi)     # if the joint is now outside its limits it walks back in, gently
    if not on:
        pos[i] = target[i]
    return True


def load_cal():
    try:
        with open(CAL_FILE) as f:
            rows = json.load(f)
        for i, row in enumerate(rows[:N]):
            set_cal(i, float(row[0]), int(row[1]), float(row[2]), float(row[3]), float(row[4]))
    except (OSError, ValueError, TypeError, IndexError):
        pass                                 # no file yet, or a broken one: keep the values from the table


def save_cal():
    with open(CAL_FILE, "w") as f:
        json.dump([[trim[i], direction[i], scale[i], lowest[i], highest[i]] for i in range(N)], f)


def print_cal(i):
    print("C", i, "%.1f" % trim[i], direction[i], "%.3f" % scale[i], "%.1f" % lowest[i], "%.1f" % highest[i])


def print_limits(i):
    print("L", i, JOINTS[i][0], lowest[i], highest[i])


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
                target[i] = clamp(float(parts[1 + i]), lowest[i], highest[i])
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
            for i in range(N):
                print_limits(i)
            for i in range(N):
                print_cal(i)
        elif cmd == "C" and len(parts) == 1:
            for i in range(N):
                print_cal(i)
        elif cmd == "C" and len(parts) == 7:
            i = int(parts[1])
            if not 0 <= i < N or not set_cal(i, float(parts[2]), int(parts[3]), float(parts[4]), float(parts[5]), float(parts[6])):
                print("ERR", line.strip())
                if 0 <= i < N:
                    print_cal(i)             # so the Mac shows what is really set
                return
            print_limits(i)
            print_cal(i)
        elif cmd == "SAVE":
            try:
                save_cal()
                print("SAVED")
            except OSError:
                print("ERR SAVE")
            return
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


load_cal()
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
