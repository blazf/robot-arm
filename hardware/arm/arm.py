"""Robot arm, first 3D draft: the whole arm, to look at and to check sizes. NOT for printing yet.

    /Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python hardware/arm/arm.py

Writes arm.glb and arm.json for viewer.html and the same model for the Mac app (mac/RobotArm/Resources),
and prints sizes, weights, the shoulder load
and a check that no part runs into another when the joints turn.

The servo sizes below come from shop listings and typical DS3218 drawings. They get replaced
by sizes measured on a real servo (docs/design.md) before any servo holder is printed.

Every arm joint is built the same way:
  HOLDER  a box around the servo. The servo drops in from the horn side and hangs on its ears.
          On the far side the holder has a pin, exactly in line with the servo shaft.
  PLATE A the next link's side plate, screwed to the servo horn. The servo turns it.
  PLATE B the next link's other side plate. A 608 bearing in it rides on the pin.
So each joint is held on both sides, and the servo only has to turn, not carry.

A link is 3 printed parts: plate A, plate B, and a FRAME between them (a hollow block the
plates screw to, plus the holder for the next servo). The plates print flat.

Coordinates, mm: x forward, y to the left, z up from the table. The drawn pose is the arm
straight out, which is also the hardest pose for the shoulder servo.
"""

import itertools
import json
import math
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

HERE = Path(__file__).parent

# ---------------- servo: DS3218, sizes NOT measured yet --------------------
SV_L, SV_W, SV_H = 40.0, 20.0, 38.5          # body: length, width, height of the case
SV_SHAFT = 10.0                              # shaft centre, from the near end of the body
EAR_Z, EAR_T, EAR_L = 28.0, 2.5, 54.5        # mounting ears: underside height, thickness, tip to tip
EAR_HOLES_X, EAR_HOLES_Y, EAR_HOLE_D = 49.5, 10.0, 4.4
HORN_D, HORN_TOP = 21.0, 44.5                # round metal horn; its top face, from the servo's bottom
HORN_PCD_R = 7.0                             # horn screw holes: distance from the centre
SV_MASS = 60.0                               # g

# ---------------- hardware -------------------------------------------------
M3_CLEAR = 3.4
NUT_SLOT_W, NUT_SLOT_T = 5.8, 2.65           # an M3 nut slides in from the side (as on the rover)
BRG_OD, BRG_ID, BRG_W = 22.0, 8.0, 7.0       # 608 bearing

# ---------------- sizes ----------------------------------------------------
L_UPPER, L_FORE, L_HAND = 120.0, 100.0, 30.0  # shoulder-elbow, elbow-wrist, wrist-end plate
FIT = 0.25                                   # air around the servo in its pocket
WALL = 3.75                                  # holder wall beside the servo
HALF = SV_W / 2 + FIT + WALL                 # 14: half the height of a holder and of a link
BACK_T = 4.0                                 # holder wall under the servo's bottom
HOLD_REAR, HOLD_FRONT = -42.0, 20.0          # holder ends, measured from the shaft
PLATE_A_T, PLATE_B_T = 4.0, 8.0
A0, A1 = HORN_TOP, HORN_TOP + PLATE_A_T      # plate A, along the shaft
B1 = -BACK_T - 1.0                           # plate B: 1 mm from the holder ...
B0 = B1 - PLATE_B_T                          # ... to its outside face
Y_SHIFT = -(A1 + B0) / 2                     # puts the middle of a link on y = 0
END_R = 15.0                                 # round end of the side plates
FRAME_L = 20.0                               # the hollow block the plates screw to

FOOT, FOOT_T, FOOT_R = 160.0, 6.0, 12.0      # foot plate: width, and how far it reaches forward (half of this)
FOOT_BACK = 130.0                            # the foot reaches further back, for the electronics
PAD_L, PAD_W = 44.0, 32.0                    # clamp pads: flat ears at the two back corners, clear of everything
TRAY_X0, TRAY_X1, TRAY_HALF_W = -128.0, -62.0, 72.0   # electronics area on the foot, behind the pedestal
TRAY_WALL, TRAY_H = 2.0, 14.0
TRAY_MAX_H = 34.0                            # nothing here may be taller: the turret's rim passes above
PICO_L, PICO_W, PICO_H = 51.0, 21.0, 12.0    # Pico with its pins and the plug on them
BLOCK_L, BLOCK_W, BLOCK_H = 70.0, 45.0, 25.0  # terminal block: a GUESS until the real one is measured
STOP_W, STOP_H = 68.0, 50.0                  # emergency stop: printed socket under the bought yellow lid. GUESSES
STOP_LID_H, STOP_HEAD_D, STOP_HEAD_H = 20.0, 40.0, 24.0   # until the real button is measured
STOP_X0, STOP_Y0 = -FOOT_BACK, -TRAY_HALF_W  # at a back corner: nearest the user, furthest from the moving parts
PED_R = 46.0                                 # round pedestal around the base servo
RING_IN = 41.0                               # the turret slides on a ring this wide inside
FLANGE_R, FLANGE_T = 52.0, 4.0               # rim the turret's hooks reach under
RING_TOP = FOOT_T + HORN_TOP                 # 50.5: top of the slide ring = top of the base horn
TURRET_R, TURRET_T = 60.0, 6.0
PLINTH = 4.0                                 # lifts the shoulder so the arm clears the turret disc
SHOULDER_Z = RING_TOP + TURRET_T + PLINTH + HALF     # 74.5: height of the shoulder shaft

PLA, FILL = 1.24, 0.6                        # g/cm³, and how much of a printed part is plastic (guess)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, z0, z1, d):
    return cq.Workplane().circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def ring(z0, z1, d_out, d_in):
    return cyl(0, 0, z0, z1, d_out).cut(cyl(0, 0, z0 - 1, z1 + 1, d_in))


def revolve(pts):
    """Turn a (radius, z) outline around the z axis."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


_mid = SV_SHAFT - SV_L / 2                   # body centre, measured from the shaft (-10)
EAR_XY = [(_mid + sx * EAR_HOLES_X / 2, sy * EAR_HOLES_Y / 2) for sx in (-1, 1) for sy in (-1, 1)]
HORN_XY = [(0, 0)] + [(HORN_PCD_R * math.cos(a), HORN_PCD_R * math.sin(a)) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]


# ============ parts in the servo's own frame ===============================
# Shaft at x = y = 0 pointing up (+z), z = 0 at the servo's bottom, body towards -x.
def servo():
    s = box(SV_SHAFT - SV_L, SV_SHAFT, -SV_W / 2, SV_W / 2, 0, SV_H).edges("|Z").fillet(1.5)
    ears = box(_mid - EAR_L / 2, _mid + EAR_L / 2, -SV_W / 2, SV_W / 2, EAR_Z, EAR_Z + EAR_T)
    for x, y in EAR_XY:
        ears = ears.cut(cyl(x, y, EAR_Z - 1, EAR_Z + EAR_T + 1, EAR_HOLE_D))
    return s.union(ears).union(cyl(0, 0, SV_H, SV_H + 2, 13))


def horn():
    return cyl(0, 0, SV_H + 2, HORN_TOP, HORN_D)


def holder():
    h = box(HOLD_REAR, HOLD_FRONT, -HALF, HALF, -BACK_T, EAR_Z).edges("|Z").fillet(4)
    h = h.cut(box(SV_SHAFT - SV_L - FIT, SV_SHAFT + FIT, -SV_W / 2 - FIT, SV_W / 2 + FIT, 0, EAR_Z + 1))
    h = h.cut(box(-24, 4, -HALF - 1, HALF + 1, 5, 20).edges("|Y").fillet(3))      # windows: lighter, and for the cable
    for x, y in EAR_XY:
        h = h.cut(cyl(x, y, EAR_Z - 16, EAR_Z + 1, M3_CLEAR))
    for x in sorted({x for x, _ in EAR_XY}):                                      # one slot takes both nuts of an ear
        h = h.cut(box(x - NUT_SLOT_W / 2, x + NUT_SLOT_W / 2, -HALF - 1, EAR_HOLES_Y / 2 + NUT_SLOT_W / 2,
                      EAR_Z - 9, EAR_Z - 9 + NUT_SLOT_T))
    h = h.union(cyl(0, 0, B1, -BACK_T, 11))                                       # shoulder the bearing rests on
    return h.union(cyl(0, 0, B0 + 1, B1, BRG_ID))                                 # the pin


def pin_cap():
    """Washer and screw head that keep the bearing on the pin."""
    return cyl(0, 0, B0, B0 + 1, 12)


def bearing():
    return ring(B0 + 1, B0 + 1 + BRG_W, BRG_OD, BRG_ID)


def plate_a(length):
    p = box(0, length, -HALF, HALF, A0, A1).union(cyl(0, 0, A0, A1, 2 * END_R))
    p = p.cut(cyl(0, 0, A0 - 1, A1 + 1, 7))                                       # the horn's middle screw shows through
    for x, y in HORN_XY[1:]:
        p = p.cut(cyl(x, y, A0 - 1, A1 + 1, M3_CLEAR))
    return _plate_cuts(p, length, A0, A1)


def plate_b(length):
    p = box(0, length, -HALF, HALF, B0, B1).union(cyl(0, 0, B0, B1, 2 * END_R))
    p = p.cut(cyl(0, 0, B0 + 1, B1 + 1, BRG_OD + 0.2))                            # bearing seat, 1 mm lip outside
    p = p.cut(cyl(0, 0, B0 - 1, B0 + 2, 16))
    return _plate_cuts(p, length, B0, B1)


def _plate_cuts(p, length, z0, z1):
    if length > FRAME_L + 40:                                                     # long plates get a window
        p = p.cut(box(END_R + 7, length - FRAME_L - 5, -6, 6, z0 - 1, z1 + 1).edges("|Z").fillet(5))
    for x, y in frame_screws(length):
        p = p.cut(cyl(x, y, z0 - 1, z1 + 1, M3_CLEAR))
    return p


def frame_screws(length):
    return [(length - dx, sy * 8.0) for dx in (5.0, 15.0) for sy in (-1, 1)]


def frame(length):
    """Hollow block between the two plates, in one piece with the holder for the next servo."""
    f = box(length - FRAME_L, length, -HALF, HALF, B1, A0)
    f = f.cut(box(length - FRAME_L - 1, length + 1, -8, 8, B1 + 8, A0 - 8))       # wires run through here
    for x, y in frame_screws(length):
        f = f.cut(cyl(x, y, A0 - 12, A0 + 1, M3_CLEAR)).cut(cyl(x, y, B1 - 1, B1 + 12, M3_CLEAR))
    return f.union(holder().translate((length - HOLD_REAR, 0, 0)))


def hand():
    """Both side plates and the flat end plate in one piece. Holes every 10 mm, like the rover's deck."""
    h = plate_a(L_HAND - 4).union(plate_b(L_HAND - 4))
    mid = (A1 + B0) / 2
    end = box(L_HAND - 4, L_HAND, -25, 25, B0, A1)
    for y in range(-20, 21, 10):
        for dz in range(-20, 21, 10):
            end = end.cut(cq.Workplane("YZ").circle(M3_CLEAR / 2).extrude(6).translate((L_HAND - 5, y, mid + dz)))
    return h.union(end)


# ============ base and turret, already in table coordinates =================
def base():
    b = box(-FOOT_BACK, FOOT / 2, -FOOT / 2, FOOT / 2, 0, FOOT_T).edges("|Z").fillet(FOOT_R)
    pads = box(-FOOT_BACK, -FOOT_BACK + PAD_L, -FOOT / 2 - PAD_W, FOOT / 2 + PAD_W, 0, FOOT_T).edges("|Z").fillet(8)
    b = b.union(pads)                                                             # a clamp grips each pad from behind
    for x, sy in itertools.product((-FOOT_BACK + 12, FOOT / 2 - 12), (-1, 1)):    # screw it to a board
        b = b.cut(cyl(x, sy * 68, -1, FOOT_T + 1, 4.5))
    seat = FOOT_T + EAR_Z
    b = b.union(cyl(0, 0, FOOT_T, seat, 2 * PED_R)).union(ring(seat, RING_TOP, 2 * PED_R, 2 * RING_IN))
    under = RING_TOP - FLANGE_T
    b = b.union(revolve([(PED_R - 1, under - (FLANGE_R - PED_R) - 1), (FLANGE_R, under), (FLANGE_R, RING_TOP), (PED_R - 1, RING_TOP)]))
    b = b.cut(box(SV_SHAFT - SV_L - FIT, SV_SHAFT + FIT, -SV_W / 2 - FIT, SV_W / 2 + FIT, FOOT_T, seat + 1))
    for x, y in EAR_XY:
        b = b.cut(cyl(x, y, seat - 16, seat + 1, M3_CLEAR))
        to_pocket = sorted((x + math.copysign(NUT_SLOT_W / 2, x - _mid), _mid + math.copysign(SV_L / 2, x - _mid)))
        b = b.cut(box(*to_pocket, y - NUT_SLOT_W / 2, y + NUT_SLOT_W / 2, seat - 9, seat - 9 + NUT_SLOT_T))   # nut goes in from the pocket
    return b.cut(box(-PED_R - 2, SV_SHAFT - SV_L, -4, 4, FOOT_T, FOOT_T + 9))     # the cable leaves at the back


def tray():
    """Low wall around the space kept for the electronics. The real tray and its cover come once the parts are measured."""
    z0, z1 = FOOT_T, FOOT_T + TRAY_H
    t = box(TRAY_X0, TRAY_X1, -TRAY_HALF_W, TRAY_HALF_W, z0, z1).edges("|Z").fillet(6)
    t = t.cut(box(TRAY_X0 + TRAY_WALL, TRAY_X1 + 1, -TRAY_HALF_W + TRAY_WALL, TRAY_HALF_W - TRAY_WALL, z0 - 1, z1 + 1))   # open towards the pedestal
    t = t.cut(box(STOP_X0 - 1, STOP_X0 + STOP_W, STOP_Y0 - 1, STOP_Y0 + STOP_W, z0 - 1, z1 + 1))     # the stop button's socket stands here
    return t.cut(box(TRAY_X0 - 1, TRAY_X0 + TRAY_WALL + 1, PICO_Y - 7, PICO_Y + 7, z0 + 2, z1 + 1))     # the USB cable comes in here


PICO_Y = 58.0                                # the Pico lies along x, USB socket at the back wall
BLOCK_Y = 21.5                               # the block lies along x now, to leave a corner for the stop button


def pico_space():
    x0 = TRAY_X0 + TRAY_WALL + 1
    return box(x0, x0 + PICO_L, PICO_Y - PICO_W / 2, PICO_Y + PICO_W / 2, FOOT_T + 3, FOOT_T + 3 + PICO_H)


def block_space():
    x0 = TRAY_X0 + TRAY_WALL + 2
    return box(x0, x0 + BLOCK_L, BLOCK_Y - BLOCK_W / 2, BLOCK_Y + BLOCK_W / 2, FOOT_T, FOOT_T + BLOCK_H)


def stop_socket():
    """Printed box on the foot that takes the place of the stop button's own black box. The contact block hangs inside."""
    x1, y1, z0, z1 = STOP_X0 + STOP_W, STOP_Y0 + STOP_W, FOOT_T, FOOT_T + STOP_H
    s = box(STOP_X0, x1, STOP_Y0, y1, z0, z1).edges("|Z").fillet(6)
    s = s.cut(box(STOP_X0 + 3, x1 - 3, STOP_Y0 + 3, y1 - 3, z0, z1 + 1))
    return s.cut(box(STOP_X0 + 20, x1 - 20, y1 - 4, y1 + 1, z0, z0 + 12))       # the two wires leave towards the fuse and block


def stop_lid():
    z0 = FOOT_T + STOP_H
    return box(STOP_X0, STOP_X0 + STOP_W, STOP_Y0, STOP_Y0 + STOP_W, z0, z0 + STOP_LID_H).edges("|Z").fillet(6)


def stop_head():
    x, y, z0 = STOP_X0 + STOP_W / 2, STOP_Y0 + STOP_W / 2, FOOT_T + STOP_H + STOP_LID_H
    return cyl(x, y, z0, z0 + 8, 30).union(cyl(x, y, z0 + 8, z0 + 8 + STOP_HEAD_H, STOP_HEAD_D))


def turret():
    z0, z1 = RING_TOP, RING_TOP + TURRET_T
    t = cyl(0, 0, z0, z1, 2 * TURRET_R)
    t = t.union(box(HOLD_REAR, HOLD_FRONT, B0 + 9 + Y_SHIFT, EAR_Z + Y_SHIFT, z1, z1 + PLINTH + 1).edges("|Z").fillet(4))
    t = t.union(on_arm(holder(), 0, SHOULDER_Z))
    for x, y in HORN_XY:                                                          # screws down into the base horn;
        t = t.cut(cyl(x, y, z0 - 1, z0 + 3, M3_CLEAR))                            # the screwdriver comes down through
        t = t.cut(cyl(x, y, z0 + 3, SHOULDER_Z + HALF + 1, 6.5))                  # the empty shoulder holder
    for a in range(0, 360, 60):
        x, y = 56.5 * math.cos(math.radians(a + 30)), 56.5 * math.sin(math.radians(a + 30))
        t = t.cut(cyl(x, y, z0 - 1, z1 + 1, M3_CLEAR))
    return t


def retainer():
    """Two half rings under the turret that hook under the pedestal's rim, so the arm can't lever the turret off."""
    top, under = RING_TOP, RING_TOP - FLANGE_T
    r = revolve([(TURRET_R, top), (FLANGE_R + 1, top), (FLANGE_R + 1, under - 0.5), (FLANGE_R + 0.6, under - 0.5),
                 (FLANGE_R - 2.4, under - 3.5), (FLANGE_R - 2.4, under - 5.5), (TURRET_R, under - 5.5)])
    for a in range(0, 360, 60):
        x, y = 56.5 * math.cos(math.radians(a + 30)), 56.5 * math.sin(math.radians(a + 30))
        r = r.cut(cyl(x, y, under - 7, top + 1, M3_CLEAR))
    return r.cut(box(-TURRET_R - 1, TURRET_R + 1, -0.5, 0.5, under - 7, top + 1))


# ============ putting it together ==========================================
def on_arm(shape, x, z):
    """Servo frame -> table: the shaft points left (+y), the body points back towards the base."""
    return shape.rotate((0, 0, 0), (1, 0, 0), -90).translate((x, Y_SHIFT, z))


GROUPS = ["base", "turret", "upper", "fore", "hand"]          # each one turns on the one before it
ELBOW_X, WRIST_X = L_UPPER, L_UPPER + L_FORE
PIVOTS = {"base": (0, 0, 0), "turret": (0, 0, 0), "upper": (0, 0, SHOULDER_Z),
          "fore": (ELBOW_X, 0, SHOULDER_Z), "hand": (WRIST_X, 0, SHOULDER_Z)}
AXES = {"turret": (0, 0, 1), "upper": (0, -1, 0), "fore": (0, -1, 0), "hand": (0, -1, 0)}   # + lifts, + turns left
# The shoulder stops at 150: flat backward (180) it would hit the stop button at the back of the foot.
LIMITS = {"turret": (-90, 90), "upper": (0, 150), "fore": (-90, 90), "hand": (-90, 90)}
COLOURS = {"base": (60, 62, 68), "turret": (205, 45, 40), "upper": (240, 170, 30), "fore": (40, 120, 200),
           "hand": (60, 160, 90), "lid": (245, 190, 30), "button": (215, 35, 30), "servo": (25, 25, 28), "metal": (190, 192, 198), "board": (120, 200, 120)}


def build():
    """{name: (group, colour, kind, shape)}; kind is 'print', 'servo', 'metal', 'bought' (a bought part on the foot) or 'space' (room kept for a part)."""
    z = SHOULDER_Z
    parts = {
        "base": ("base", "base", "print", base()),
        "base_servo": ("base", "servo", "servo", servo().translate((0, 0, FOOT_T))),
        "tray": ("base", "base", "print", tray()),
        "pico_space": ("base", "board", "space", pico_space()),
        "block_space": ("base", "board", "space", block_space()),
        "stop_socket": ("base", "base", "print", stop_socket()),
        "stop_lid": ("base", "lid", "bought", stop_lid()),
        "stop_head": ("base", "button", "bought", stop_head()),
        "base_horn": ("turret", "metal", "metal", horn().translate((0, 0, FOOT_T))),
        "turret": ("turret", "turret", "print", turret()),
        "retainer": ("turret", "turret", "print", retainer()),
    }
    joints = [("shoulder", "turret", "upper", 0), ("elbow", "upper", "fore", ELBOW_X), ("wrist", "fore", "hand", WRIST_X)]
    for name, fixed, moving, x in joints:
        parts[f"{name}_servo"] = (fixed, "servo", "servo", on_arm(servo(), x, z))
        parts[f"{name}_pin_cap"] = (fixed, "metal", "metal", on_arm(pin_cap(), x, z))
        parts[f"{name}_horn"] = (moving, "metal", "metal", on_arm(horn(), x, z))
        parts[f"{name}_bearing"] = (moving, "metal", "metal", on_arm(bearing(), x, z))
    for link, x, length in (("upper", 0, L_UPPER), ("fore", ELBOW_X, L_FORE)):
        lp = length + HOLD_REAR                                   # the plates end where the holder begins
        parts[f"{link}_plate_a"] = (link, link, "print", on_arm(plate_a(lp), x, z))
        parts[f"{link}_plate_b"] = (link, link, "print", on_arm(plate_b(lp), x, z))
        parts[f"{link}_frame"] = (link, link, "print", on_arm(frame(lp), x, z))
    parts["hand"] = ("hand", "hand", "print", on_arm(hand(), WRIST_X, z))
    return parts


def turned(shape, group, angles):
    """The shape with every joint between it and the table turned (degrees)."""
    for g in reversed(GROUPS[1:GROUPS.index(group) + 1]):
        p, a = PIVOTS[g], AXES[g]
        shape = shape.rotate(p, tuple(pi + ai for pi, ai in zip(p, a)), angles.get(g, 0))
    return shape


def overlap(a, b):
    ba, bb = a.val().BoundingBox(), b.val().BoundingBox()
    if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
            or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
        return 0.0
    return a.intersect(b).val().Volume()


def check(parts):
    """Nothing may sit inside anything else: as drawn, and with each joint at steps through its range."""
    bad = []
    names = list(parts)
    for a, b in itertools.combinations(names, 2):
        v = overlap(parts[a][3], parts[b][3])
        if v > 1:
            bad.append(f"as drawn: {a} / {b} overlap {v:.0f} mm³")
    for g in GROUPS[1:]:
        lo, hi = LIMITS[g]
        outer = GROUPS[GROUPS.index(g):]                           # everything that moves with this joint
        for ang in range(lo, hi + 1, 30):
            if ang == 0:
                continue
            for a in names:
                if parts[a][0] not in outer:
                    continue
                moved = turned(parts[a][3], g, {g: ang})
                for b in names:
                    if parts[b][0] in outer:
                        continue
                    v = overlap(moved, parts[b][3])
                    if v > 1:
                        bad.append(f"{g} at {ang:+d}°: {a} / {b} overlap {v:.0f} mm³")
    return bad


def mass(kind, shape):
    if kind in ("space", "bought"):
        return 0.0
    return SV_MASS if kind == "servo" else shape.val().Volume() / 1000 * (PLA * FILL if kind == "print" else 7.8)


def export(parts):
    scene = trimesh.Scene()
    for name, (group, colour, _, shape) in parts.items():
        verts, tris = shape.val().tessellate(0.1, 0.2)
        v = np.array([(p.x, p.z, -p.y) for p in verts])                           # glTF is y-up
        m = trimesh.Trimesh(v, np.array(tris), process=True)
        m.visual = trimesh.visual.ColorVisuals(m, face_colors=(*COLOURS[colour], 255))
        scene.add_geometry(m, node_name=f"{group}__{name}", geom_name=f"{group}__{name}")
    scene.export(HERE / "arm.glb")
    info = {"groups": GROUPS, "pivots": PIVOTS, "limits": LIMITS,
            "reach": L_UPPER + L_FORE + L_HAND, "shoulder_z": SHOULDER_Z}
    (HERE / "arm.json").write_text(json.dumps(info, indent=1))


JOINT_NAMES = {"turret": "Base", "upper": "Shoulder", "fore": "Elbow", "hand": "Wrist"}
HOME = {"turret": 0, "upper": 90, "fore": 0, "hand": 0}       # every servo in its middle: the arm points straight up
POSES = [("Middle", [0, 90, 0, 0]), ("Ready", [30, 60, -70, -50]), ("Straight out", [0, 0, 0, 0]),
         ("Bent", [0, 125, -90, -35]), ("Reach down", [-40, 25, -75, -40])]
TWIN = HERE.parents[1] / "mac" / "RobotArm" / "Resources"


def export_twin(parts):
    """The same model for the Mac app: arm.bin holds the triangles, arm.json says what is where.

    arm.bin: for every triangle corner 6 numbers (x y z, then the direction the face points), 4-byte floats,
    in the model's own coordinates (mm, z up)."""
    TWIN.mkdir(parents=True, exist_ok=True)
    blob, index = bytearray(), []
    for name, (group, colour, kind, shape) in parts.items():
        verts, tris = shape.val().tessellate(0.15, 0.3)
        tri = np.array([(p.x, p.y, p.z) for p in verts], dtype=np.float64)[np.array(tris)]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        length = np.linalg.norm(n, axis=1, keepdims=True)
        n = n / np.where(length == 0, 1, length)
        data = np.concatenate([tri.reshape(-1, 3), np.repeat(n, 3, axis=0)], axis=1).astype("<f4")
        index.append({"name": name, "group": group, "kind": kind, "colour": [c / 255 for c in COLOURS[colour]],
                      "offset": len(blob), "vertices": len(data)})
        blob += data.tobytes()
    joints = [{"name": JOINT_NAMES[g], "group": g, "axis": AXES[g], "min": LIMITS[g][0], "max": LIMITS[g][1],
               "home": HOME[g], "colour": [c / 255 for c in COLOURS[g]]} for g in GROUPS[1:]]
    info = {"groups": GROUPS, "pivots": PIVOTS, "joints": joints, "parts": index,
            "poses": [{"name": n, "angles": a} for n, a in POSES]}
    (TWIN / "arm.bin").write_bytes(blob)
    (TWIN / "arm.json").write_text(json.dumps(info, indent=1))
    return len(blob)


def main():
    parts = build()
    print("printed parts                size mm                 plastic")
    for name, (group, _, kind, shape) in parts.items():
        if kind == "print":
            bb = shape.val().BoundingBox()
            print(f"  {name:14s} {bb.xlen:6.1f} x {bb.ylen:5.1f} x {bb.zlen:5.1f}   {mass(kind, shape):5.0f} g")
    print("\nweight by section, and what the shoulder servo has to hold with the arm straight out")
    load = 0.0
    for g in GROUPS:
        m = sum(mass(k, s) for gr, _, k, s in parts.values() if gr == g)
        line = f"  {g:7s} {m:5.0f} g"
        if g in ("upper", "fore", "hand"):
            mx = sum(mass(k, s) * s.val().Center().x for gr, _, k, s in parts.values() if gr == g)
            load += mx / 10 / 1000
            line += f"   centre {mx / m:5.0f} mm out   {mx / 10 / 1000:4.1f} kg·cm"
        print(line)
    obj = 0.1 * (L_UPPER + L_FORE + L_HAND) / 10
    print(f"  object    100 g   at {L_UPPER + L_FORE + L_HAND:.0f} mm            {obj:4.1f} kg·cm")
    print(f"  shoulder load {load + obj:.1f} kg·cm of 19 (design notes guessed 6.5)")
    print(f"\nshoulder shaft {SHOULDER_Z:g} mm above the table, link width {A1 - B0:g} mm, reach {L_UPPER + L_FORE + L_HAND:g} mm")
    bad = check(parts)
    for name in ("tray", "pico_space", "block_space"):
        top = parts[name][3].val().BoundingBox().zmax
        if top > TRAY_MAX_H:
            bad.append(f"{name} is {top:g} mm tall, the limit there is {TRAY_MAX_H:g}")
    print("\nfit check:", "nothing overlaps" if not bad else "")
    for b in bad:
        print("  !!", b)
    export(parts)
    size = export_twin(parts)
    print(f"wrote arm.glb, arm.json, and the Mac app's model ({size / 1e6:.1f} MB) in {TWIN.relative_to(HERE.parents[1])}")


if __name__ == "__main__":
    main()
