"""Robot arm, first 3D draft: the whole arm, to look at and to check sizes. NOT for printing yet.

    /Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python hardware/arm/arm.py

Writes arm.glb and arm.json for viewer.html and the same model for the Mac app (mac/RobotArm/Resources),
and prints sizes, weights, the shoulder load
and a check that no part runs into another when the joints turn.

The servo, horn, stop button and terminal block sizes below were measured on the real parts with a ruler
(docs/measuring-sheet-filled.pdf), to about half a millimetre; the servo body is from its leaflet. Check the tight fits with calipers,
and print one test holder, before printing the rest.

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

# ---------------- servo: Miuzei MS24-A (20 kg, 180 degrees, 25T) ------------
# Body size from the leaflet in the box; the rest measured with a ruler (docs/measuring-sheet-filled.pdf).
SV_L, SV_W, SV_H = 40.0, 20.5, 40.5          # body: length, width, height of the case
SV_SHAFT = 10.0                              # shaft centre, from the near end of the body
EAR_Z, EAR_T, EAR_L = 28.0, 3.0, 55.0        # mounting ears: underside height, thickness, tip to tip
EAR_HOLES_X, EAR_HOLES_Y, EAR_HOLE_D = 48.0, 10.0, 4.0
# The horn is the METAL arm that came with each servo: it clamps on the shaft and has two M3 threaded holes.
HORN_TOP = 49.0                              # its top face, from the servo's bottom
HORN_T, HORN_W, HORN_END_D = 4.0, 8.0, 15.0  # arm thickness, arm width, width of the round end on the shaft
HORN_LEN = 35.0 - HORN_END_D / 2             # 27.5: shaft centre to the tip
HORN_HOLE_1, HORN_HOLE_GAP = 20.0, 4.0       # shaft centre to the nearer threaded hole, and on to the next. The gap
                                             # is too small for two screw heads, so ONE M3 screw goes in, through a
                                             # slot that reaches both holes; printed rails hug the arm and do the turning
KEY_FIT, KEY_W, KEY_H = 0.3, 4.5, 3.5        # air beside the horn, width and height of each rail
KEY_X0, KEY_X1 = HORN_END_D / 2 + 1.5, HORN_LEN + 6.0
SV_MASS = 69.0                               # g, weighed with a horn (the leaflet says 60 g for the bare servo)

# ---------------- hardware -------------------------------------------------
M3_CLEAR = 3.4
NUT_SLOT_W, NUT_SLOT_T = 5.8, 2.65           # an M3 nut slides in from the side (as on the rover)
BRG_OD, BRG_ID, BRG_W = 22.0, 8.0, 7.0       # 608 bearing

# ---------------- sizes ----------------------------------------------------
L_UPPER, L_FORE, L_HAND = 120.0, 100.0, 30.0  # shoulder-elbow, elbow-wrist, wrist-end plate
FIT = 0.25                                   # air around the servo in its pocket
WALL = 3.5                                   # holder wall beside the servo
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
FOOT_BACK = 140.0                            # the foot reaches further back, for the console
PAD_L, PAD_W = 44.0, 32.0                    # clamp pads: flat ears at the two back corners, clear of everything
# The console: one box across the back of the foot. Electronics under a flat cover, the stop button on one end,
# the USB and power plugs at the back.
CON_X0, CON_X1 = -FOOT_BACK, -62.0           # back wall and front wall (the front stays clear of the turret)
CON_WALL, CON_H, COVER_T = 2.4, 34.0, 2.0    # wall thickness, wall height, cover thickness
PICO_L, PICO_W, PICO_H = 51.0, 21.0, 12.0    # Pico with its pins and the plug on them
BLOCK_L, BLOCK_W, BLOCK_H = 57.0, 38.0, 27.0  # terminal block, measured. Screws down at its corners: 50 x 32 mm, 3 mm holes
FUSE_L, FUSE_W = 41.0, 12.0                  # fuse holder, measured
JACK_L, JACK_W = 34.0, 13.0                  # power socket on its short cable: round, 13 mm across (measured again)
TIE_W = 5.5                                  # slots for zip ties up to 4.8 mm wide
STOP_W = 68.0                                # emergency stop: the bought yellow lid, measured. Its contact block
STOP_H = CON_H + COVER_T                     # (30 x 30 mm) hangs 24 mm under the lid, into the console
STOP_LID_H, STOP_HEAD_D, STOP_HEAD_H = 21.0, 40.0, 26.0   # measured: the red head ends 34 mm above the lid
STOP_SCREWS, STOP_SCREW_D = 50.0, 4.0        # the lid's four screws: 50 x 50 mm
STOP_X0, STOP_Y0 = CON_X0 + (CON_X1 - CON_X0 - STOP_W) / 2, -FOOT / 2   # at one end: nearest the user, furthest from the moving parts
BAY_Y = STOP_Y0 + STOP_W                     # the wall between the button's end and the electronics
JACK_Y = BAY_Y + CON_WALL + 1 + JACK_W / 2   # lanes, side by side from that wall: power socket,
BLOCK_Y = JACK_Y + JACK_W / 2 + 3 + BLOCK_W / 2      # terminal block,
PICO_Y = BLOCK_Y + BLOCK_W / 2 + 3 + PICO_W / 2      # Pico. The fuse lies across, in front of the block and the Pico
FUSE_Y = 24.0 + FUSE_L / 2                   # ... but clear of y = 4..22, where the base servo's cable comes in
PICO_Z = 9.5                                 # the Pico lies pins up (its pin names are printed on that side); this is how
                                             # high its board lies above the foot. Under it hang the USB socket and, at the far end, the three debug pins (8.5 mm)
BLOCK_Z = 2.0                                # the terminal block stands on four low bosses on the foot
BLOCK_SCREWS = (50.0, 32.0)                  # its corner holes
CON_POSTS = [(CON_X0 + 7, FOOT / 2 - 6.4), (CON_X1 - 7, FOOT / 2 - 6.4)]     # two posts at the far end
PED_R = 46.0                                 # round pedestal around the base servo
RING_IN = 41.0                               # the turret slides on a ring this wide inside
FLANGE_R, FLANGE_T = 52.0, 4.0               # rim the turret's hooks reach under
RING_TOP = FOOT_T + HORN_TOP - HORN_T        # 51: top of the slide ring = underside of the base horn's arm
TURRET_R, TURRET_T = 60.0, 10.0              # thick enough that the horn lies in a groove in its flat underside
BASE_HORN_TURN = 90                          # degrees: which way the base servo's horn points when the arm faces forward
PLINTH = 4.0                                 # lifts the shoulder so the arm clears the turret disc
SHOULDER_Z = RING_TOP + TURRET_T + PLINTH + HALF     # 79: height of the shoulder shaft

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


# ============ parts in the servo's own frame ===============================
# Shaft at x = y = 0 pointing up (+z), z = 0 at the servo's bottom, body towards -x.
def servo():
    s = box(SV_SHAFT - SV_L, SV_SHAFT, -SV_W / 2, SV_W / 2, 0, SV_H).edges("|Z").fillet(1.5)
    ears = box(_mid - EAR_L / 2, _mid + EAR_L / 2, -SV_W / 2, SV_W / 2, EAR_Z, EAR_Z + EAR_T)
    for x, y in EAR_XY:
        ears = ears.cut(cyl(x, y, EAR_Z - 1, EAR_Z + EAR_T + 1, EAR_HOLE_D))
    return s.union(ears).union(cyl(0, 0, SV_H, SV_H + 2, 13))


def horn():
    """The metal horn, pointing along +x."""
    z0 = HORN_TOP - HORN_T
    arm = box(0, HORN_LEN - HORN_W / 2, -HORN_W / 2, HORN_W / 2, z0, HORN_TOP).union(cyl(HORN_LEN - HORN_W / 2, 0, z0, HORN_TOP, HORN_W))
    return cyl(0, 0, SV_H + 2, HORN_TOP, HORN_END_D).union(arm)


def horn_key(x1=KEY_X1):
    """Two printed rails that hug the horn's arm from both sides, hanging under a plate whose face is at z = HORN_TOP."""
    y0 = HORN_W / 2 + KEY_FIT
    k = box(KEY_X0, x1, y0, y0 + KEY_W, HORN_TOP - KEY_H, HORN_TOP)
    return k.union(box(KEY_X0, x1, -y0 - KEY_W, -y0, HORN_TOP - KEY_H, HORN_TOP))


def horn_slot(z0, z1, d):
    """A slot along the horn that reaches both of its threaded holes."""
    x0, x1 = HORN_HOLE_1, HORN_HOLE_1 + HORN_HOLE_GAP
    return box(x0, x1, -d / 2, d / 2, z0, z1).union(cyl(x0, 0, z0, z1, d)).union(cyl(x1, 0, z0, z1, d))


def holder():
    h = box(HOLD_REAR, HOLD_FRONT, -HALF, HALF, -BACK_T, EAR_Z).edges("|Z").fillet(4)
    h = h.cut(box(SV_SHAFT - SV_L - FIT, SV_SHAFT + FIT, -SV_W / 2 - FIT, SV_W / 2 + FIT, 0, EAR_Z + 1))
    h = h.cut(box(-24, 4, -HALF - 1, HALF + 1, 5, 20).edges("|Y").fillet(3))      # windows: lighter
    h = h.cut(box(SV_SHAFT - 1, SV_SHAFT + 6, -4, HALF + 1, 0, 10))               # the cable leaves the servo at the shaft end, low down, and turns out to the side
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
    p = p.union(horn_key(min(KEY_X1, length)))                                    # rails that hug the horn
    p = p.cut(cyl(0, 0, A0 - 1, A1 + 1, 8))                                       # the horn's middle screw shows through
    p = p.cut(horn_slot(A0 - 1, A1 + 1, M3_CLEAR))                                # one M3 screw into the horn
    return _plate_cuts(p, length, A0, A1)


def plate_b(length):
    p = box(0, length, -HALF, HALF, B0, B1).union(cyl(0, 0, B0, B1, 2 * END_R))
    p = p.cut(cyl(0, 0, B0 + 1, B1 + 1, BRG_OD + 0.2))                            # bearing seat, 1 mm lip outside
    p = p.cut(cyl(0, 0, B0 - 1, B0 + 2, 16))
    return _plate_cuts(p, length, B0, B1)


def _plate_cuts(p, length, z0, z1):
    if length - FRAME_L - 5 > KEY_X1 + 16:                                        # long plates get a window, past the horn
        p = p.cut(box(KEY_X1 + 4, length - FRAME_L - 5, -6, 6, z0 - 1, z1 + 1).edges("|Z").fillet(5))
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
    end = end.cut(box(L_HAND - 5, HORN_LEN + 1, -HORN_W / 2 - 1, HORN_W / 2 + 1, A0 - HORN_T - 1, A0))   # the horn's tip reaches into the end plate
    for y in range(-20, 21, 10):
        for dz in range(-20, 21, 10):
            end = end.cut(cq.Workplane("YZ").circle(M3_CLEAR / 2).extrude(6).translate((L_HAND - 5, y, mid + dz)))
    return h.union(end)


# ============ base and turret, already in table coordinates =================
def base():
    b = box(-FOOT_BACK, FOOT / 2, -FOOT / 2, FOOT / 2, 0, FOOT_T).edges("|Z").fillet(FOOT_R)
    pads = box(-FOOT_BACK, -FOOT_BACK + PAD_L, -FOOT / 2 - PAD_W, FOOT / 2 + PAD_W, 0, FOOT_T).edges("|Z").fillet(8)
    b = b.union(pads)                                                             # a clamp grips each pad from behind
    for x, y in [(FOOT / 2 - 12, 68), (-FOOT_BACK + PAD_L / 2, FOOT / 2 + PAD_W / 2)]:   # screw it to a board: two holes
        for sy in (-1, 1):                                                        # in front, one on each pad
            b = b.cut(cyl(x, sy * y, -1, FOOT_T + 1, 4.5))
    for x, y in console_screws():                                                 # M3 screws come up into the console's posts
        b = b.cut(cyl(x, y, -1, FOOT_T + 1, M3_CLEAR)).cut(cyl(x, y, -1, 3, 6.5))
    for y in jack_tie_y():                                                        # a zip tie holds the power socket down:
        b = b.cut(box(JACK_TIE_X - TIE_W / 2, JACK_TIE_X + TIE_W / 2, y - 1, y + 1, -1, FOOT_T + 1))   # two slots ...
    b = b.cut(box(JACK_TIE_X - TIE_W / 2, JACK_TIE_X + TIE_W / 2, jack_tie_y()[0] - 1, jack_tie_y()[1] + 1, -1, 1.6))   # ... and a groove underneath
    for x, y in block_screws():                                                   # the terminal block: an M3 screw comes up
        b = b.union(cyl(x, y, FOOT_T, FOOT_T + BLOCK_Z, 7))                       # through a low boss, with a nut on top
        b = b.cut(cyl(x, y, -1, FOOT_T + BLOCK_Z + 1, M3_CLEAR)).cut(cyl(x, y, -1, 3, 6.5))
    seat = FOOT_T + EAR_Z
    b = b.union(cyl(0, 0, FOOT_T, seat, 2 * PED_R)).union(ring(seat, RING_TOP, 2 * PED_R, 2 * RING_IN))
    under = RING_TOP - FLANGE_T
    b = b.union(revolve([(PED_R - 1, under - (FLANGE_R - PED_R) - 1), (FLANGE_R, under), (FLANGE_R, RING_TOP), (PED_R - 1, RING_TOP)]))
    b = b.cut(box(SV_SHAFT - SV_L - FIT, SV_SHAFT + FIT, -SV_W / 2 - FIT, SV_W / 2 + FIT, FOOT_T, seat + 1))
    for x, y in EAR_XY:
        b = b.cut(cyl(x, y, seat - 16, seat + 1, M3_CLEAR))
        to_pocket = sorted((x + math.copysign(NUT_SLOT_W / 2, x - _mid), _mid + math.copysign(SV_L / 2, x - _mid)))
        b = b.cut(box(*to_pocket, y - NUT_SLOT_W / 2, y + NUT_SLOT_W / 2, seat - 9, seat - 9 + NUT_SLOT_T))   # nut goes in from the pocket
    side = SV_W / 2 + FIT                                                         # the cable leaves the servo at the shaft end:
    b = b.cut(box(SV_SHAFT - 1, SV_SHAFT + 7, -4, side + 7, FOOT_T, FOOT_T + 9))  # a channel takes it round the side ...
    return b.cut(box(-PED_R - 2, SV_SHAFT + 7, side - 1, side + 7, FOOT_T, FOOT_T + 9))     # ... and out at the back


def stop_posts():
    cx, cy = STOP_X0 + STOP_W / 2, STOP_Y0 + STOP_W / 2
    return [(cx + sx * STOP_SCREWS / 2, cy + sy * STOP_SCREWS / 2) for sx in (-1, 1) for sy in (-1, 1)]


JACK_TIE_X = CON_X0 + JACK_L / 2              # the tie goes round the middle of the socket
PICO_TIE_X = CON_X0 + CON_WALL + 0.5 + PICO_L - 9    # and one round the Pico's far end, away from the five wires


def jack_tie_y():
    return JACK_Y - JACK_W / 2 - 1.5, JACK_Y + JACK_W / 2 + 1.5


def block_screws():
    cx, cy = CON_X0 + CON_WALL + 0.5 + BLOCK_L / 2, BLOCK_Y
    return [(cx + sx * BLOCK_SCREWS[0] / 2, cy + sy * BLOCK_SCREWS[1] / 2) for sx in (-1, 1) for sy in (-1, 1)]


def console_screws():
    """Where the foot's four screws come up into the console: two of the button's posts, and the two far posts."""
    sp = stop_posts()
    return [sp[0], sp[3]] + CON_POSTS


def console():
    """One printed box across the back of the foot. The button's contact block hangs in one end; the rest holds
    the power socket, the fuse, the terminal block and the Pico. No floor: it stands on the foot."""
    z0, z1, w = FOOT_T, FOOT_T + CON_H, CON_WALL
    c = box(CON_X0, CON_X1, -FOOT / 2, FOOT / 2, z0, z1).edges("|Z").fillet(8)
    c = c.cut(box(CON_X0 + w, CON_X1 - w, -FOOT / 2 + w, BAY_Y, z0 - 1, z1 + 1).edges("|Z").fillet(5))            # the button's end
    c = c.cut(box(CON_X0 + w, CON_X1 - w, BAY_Y + w, FOOT / 2 - w, z0 - 1, z1 + 1).edges("|Z").fillet(2))          # the electronics
    mid_x = (CON_X0 + CON_X1) / 2
    for x, y in stop_posts():                                                     # a post under each of the lid's screws,
        wall = CON_X0 + w / 2 if x < mid_x else CON_X1 - w / 2                    # joined to the nearest wall by a web
        c = c.union(cyl(x, y, z0, z1, 10)).union(box(min(x, wall), max(x, wall), y - 1.5, y + 1.5, z0, z1))
        c = c.cut(cyl(x, y, z1 - 14, z1 + 1, STOP_SCREW_D - 0.8))
    for x, y in CON_POSTS:                                                        # two posts for the cover's other end,
        c = c.union(cyl(x, y, z0, z1, 8)).union(box(x - 4, x + 4, y, FOOT / 2 - w / 2, z0, z1))   # grown into the end wall
        c = c.cut(cyl(x, y, z1 - 12, z1 + 1, 2.6))
    for x, y in console_screws():
        c = c.cut(cyl(x, y, z0 - 1, z0 + 10, 2.6))                                # the foot's screws bite in here
    back = CON_X0 + w
    y = JACK_Y + JACK_W / 2 + 1.5                                                 # a low rib between socket and block
    c = c.union(box(back, back + BLOCK_L, y - 0.8, y + 0.8, z0, z0 + 6))
    # the power socket pokes into a round hole in the back wall, its mouth level with the outside. A fork behind it
    # takes the push of the plug, and a zip tie through the foot holds it down and against the pull
    jx = CON_X0 + 0.2 + JACK_L + 0.5
    c = c.union(box(jx, jx + 3, BAY_Y + w / 2, y, z0, z0 + JACK_W))
    c = c.cut(box(jx - 1, jx + 4, JACK_Y - 4, JACK_Y + 4, z0 + 2, z0 + JACK_W + 1))                 # its two wires leave through the fork
    c = c.cut(cq.Workplane("YZ").circle(JACK_W / 2 + 0.4).extrude(w + 2).translate((CON_X0 - 1, JACK_Y, z0 + JACK_W / 2)))
    t0, t1 = JACK_TIE_X - TIE_W / 2 - 0.5, JACK_TIE_X + TIE_W / 2 + 0.5
    c = c.cut(box(t0, t1, BAY_Y - 1, BAY_Y + w + 1.2, z0 - 1, z0 + 9))            # the tie comes up through the dividing wall ...
    c = c.cut(box(t0, t1, y - 1, y + 1, z0 - 1, z0 + 7))                          # ... and through a gap in the rib
    # the Pico's cradle: it lies pins up on two ledges, between two lips, its USB socket at the back wall
    xe = back + 0.5 + PICO_L + 0.3
    for sy in (-1, 1):
        y_in, y_mid, y_out = (PICO_Y + sy * d for d in (9.0, PICO_W / 2 + 0.2, PICO_W / 2 + 1.8))
        c = c.union(box(back, xe + 1.5, min(y_in, y_mid), max(y_in, y_mid), z0, z0 + PICO_Z))
        c = c.union(box(back, xe + 1.5, min(y_mid, y_out), max(y_mid, y_out), z0, z0 + PICO_Z + 2.5))
    t0, t1 = PICO_TIE_X - TIE_W / 2, PICO_TIE_X + TIE_W / 2                       # a zip tie over the Pico: it runs under
    for sy in (-1, 1):                                                            # both rails and up through a gap in each lip
        y_a, y_b = sorted((PICO_Y + sy * 8.9, PICO_Y + sy * (PICO_W / 2 + 1.9)))
        c = c.cut(box(t0, t1, y_a, y_b, z0 - 1, z0 + 2))
        y_a, y_b = sorted((PICO_Y + sy * (PICO_W / 2 + 0.2), PICO_Y + sy * (PICO_W / 2 + 1.9)))
        c = c.cut(box(t0, t1, y_a, y_b, z0 - 1, z0 + PICO_Z + 3))
    c = c.union(box(xe, xe + 1.5, PICO_Y - 9.5, PICO_Y + 9.5, z0, z0 + PICO_Z))  # end stop ...
    hook = cq.Workplane("XZ").polyline([(xe, z0), (xe + 1.5, z0), (xe + 1.5, z0 + PICO_Z + 3), (xe - 0.6, z0 + PICO_Z + 3),
                                        (xe - 0.6, z0 + PICO_Z + 2), (xe, z0 + PICO_Z + 1.3)]).close().extrude(-12)
    c = c.union(hook.translate((0, PICO_Y - 6, 0)))                               # ... with a hook over the board's end
    # the fuse holder lies in a pocket against the front wall
    fx = CON_X1 - w - FUSE_W - 1
    c = c.union(box(fx - 1.6, fx, FUSE_Y - FUSE_L / 2 - 2.1, FUSE_Y + FUSE_L / 2 + 2.1, z0, z0 + 8))
    c = c.union(box(fx - 1.6, CON_X1 - w / 2, FUSE_Y + FUSE_L / 2 + 0.5, FUSE_Y + FUSE_L / 2 + 2.1, z0, z0 + 6))   # ties that rib to the wall
    c = c.union(box(fx - 1.6, fx + 3, FUSE_Y - FUSE_L / 2 - 2.1, FUSE_Y - FUSE_L / 2 - 0.5, z0, z0 + 8))
    c = c.cut(box(CON_X0 - 1, back + 1, PICO_Y - 6.5, PICO_Y + 6.5, z0, z0 + PICO_Z + 4))           # USB plug, at the back
    c = c.cut(box(CON_X1 - w - 1, CON_X1 + 1, BLOCK_Y - 14, BLOCK_Y + 14, z1 - 12, z1 + 1))         # servo cables, towards the arm
    c = c.cut(box(CON_X1 - w - 1, CON_X1 + 1, 4, 22, z0, z0 + 9))                                   # the base servo's cable, low down
    mid = (CON_X0 + CON_X1) / 2
    return c.cut(box(mid - 10, mid + 10, BAY_Y - 1, BAY_Y + w + 1, z0 + 6, z0 + 22))                # two wires from the button


def console_cover():
    """Flat cover over the whole console. The yellow lid sits on top of it and its four screws hold this end down;
    two M3 screws hold the other end."""
    z0, z1 = FOOT_T + CON_H, FOOT_T + CON_H + COVER_T
    c = box(CON_X0, CON_X1, -FOOT / 2, FOOT / 2, z0, z1).edges("|Z").fillet(8)
    cx, cy = STOP_X0 + STOP_W / 2, STOP_Y0 + STOP_W / 2
    c = c.cut(box(cx - 17, cx + 17, cy - 17, cy + 17, z0 - 1, z1 + 1))            # the contact block comes down through
    for x, y in stop_posts():
        c = c.cut(cyl(x, y, z0 - 1, z1 + 1, STOP_SCREW_D + 0.4))
    for x, y in CON_POSTS:
        c = c.cut(cyl(x, y, z0 - 1, z1 + 1, M3_CLEAR))
    return c.cut(box(CON_X1 - CON_WALL - 1, CON_X1 + 1, BLOCK_Y - 14, BLOCK_Y + 14, z0 - 1, z1 + 1))   # servo cables


def pico_space():
    x0 = CON_X0 + CON_WALL + 0.5                 # the Pico lies along x, USB socket at the back wall
    z = FOOT_T + PICO_Z                          # pins up: the board, the parts hanging under it, the pins above it
    p = box(x0, x0 + PICO_L, PICO_Y - PICO_W / 2, PICO_Y + PICO_W / 2, z, z + 1)
    for sy in (-1, 1):
        p = p.union(box(x0, x0 + PICO_L, PICO_Y + sy * 9 - 1.5, PICO_Y + sy * 9 + 1.5, z + 1, z + PICO_H - 3))
    p = p.union(box(x0, x0 + PICO_L, PICO_Y - 8, PICO_Y + 8, z - 3, z))
    return p.union(box(x0 + PICO_L - 4, x0 + PICO_L, PICO_Y - 4.5, PICO_Y + 4.5, z - 8.5, z))     # the three debug pins


def block_space():
    x0 = CON_X0 + CON_WALL + 0.5
    return box(x0, x0 + BLOCK_L, BLOCK_Y - BLOCK_W / 2, BLOCK_Y + BLOCK_W / 2, FOOT_T + BLOCK_Z, FOOT_T + BLOCK_Z + BLOCK_H)


def jack_space():
    x0 = CON_X0 + CON_WALL + 0.5
    return cq.Workplane("YZ").circle(JACK_W / 2).extrude(JACK_L).translate((CON_X0 + 0.2, JACK_Y, FOOT_T + JACK_W / 2))


def fuse_space():
    x1 = CON_X1 - CON_WALL - 0.5
    return box(x1 - FUSE_W, x1, FUSE_Y - FUSE_L / 2, FUSE_Y + FUSE_L / 2, FOOT_T, FOOT_T + FUSE_W)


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
    lift, turn = (0, 0, FOOT_T), ((0, 0, 0), (0, 0, 1), BASE_HORN_TURN)           # the base horn points sideways,
    groove = box(0, HORN_LEN - HORN_W / 2, -HORN_W / 2 - KEY_FIT, HORN_W / 2 + KEY_FIT, HORN_TOP - HORN_T - 1, HORN_TOP + 0.2)
    groove = groove.union(cyl(HORN_LEN - HORN_W / 2, 0, HORN_TOP - HORN_T - 1, HORN_TOP + 0.2, HORN_W + 2 * KEY_FIT))
    groove = groove.union(cyl(0, 0, HORN_TOP - HORN_T - 1, HORN_TOP + 0.2, HORN_END_D + 1))
    t = t.cut(groove.translate(lift).rotate(*turn))                               # out from under the shoulder holder. It lies in
                                                                                  # a groove, so the underside prints flat on the bed
    t = t.cut(horn_slot(0, HORN_TOP + TURRET_T + 1, M3_CLEAR).translate(lift).rotate(*turn))
    t = t.cut(horn_slot(HORN_TOP + TURRET_T - 3, HORN_TOP + TURRET_T + 1, 6.5).translate(lift).rotate(*turn))   # the screw head sinks in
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
        "console": ("base", "base", "print", console()),
        "console_cover": ("base", "base", "print", console_cover()),
        "pico_space": ("base", "board", "space", pico_space()),
        "block_space": ("base", "board", "space", block_space()),
        "jack_space": ("base", "board", "space", jack_space()),
        "fuse_space": ("base", "board", "space", fuse_space()),
        "stop_lid": ("base", "lid", "bought", stop_lid()),
        "stop_head": ("base", "button", "bought", stop_head()),
        "base_horn": ("turret", "metal", "bought", horn().translate((0, 0, FOOT_T)).rotate((0, 0, 0), (0, 0, 1), BASE_HORN_TURN)),
        "turret": ("turret", "turret", "print", turret()),
        "retainer": ("turret", "turret", "print", retainer()),
    }
    joints = [("shoulder", "turret", "upper", 0), ("elbow", "upper", "fore", ELBOW_X), ("wrist", "fore", "hand", WRIST_X)]
    for name, fixed, moving, x in joints:
        parts[f"{name}_servo"] = (fixed, "servo", "servo", on_arm(servo(), x, z))
        parts[f"{name}_pin_cap"] = (fixed, "metal", "metal", on_arm(pin_cap(), x, z))
        parts[f"{name}_horn"] = (moving, "metal", "bought", on_arm(horn(), x, z))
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
    print(f"  shoulder load {load + obj:.1f} kg·cm of 20.5 (the leaflet's stall torque at 4.8 V; design notes estimated 6.8)")
    print(f"\nshoulder shaft {SHOULDER_Z:g} mm above the table, link width {A1 - B0:g} mm, reach {L_UPPER + L_FORE + L_HAND:g} mm")
    bad = check(parts)
    for name in ("pico_space", "block_space", "jack_space", "fuse_space"):
        top = parts[name][3].val().BoundingBox().zmax
        if top > FOOT_T + CON_H - 1:
            bad.append(f"{name} is {top:g} mm tall, the console's cover is at {FOOT_T + CON_H:g}")
    print("\nfit check:", "nothing overlaps" if not bad else "")
    for b in bad:
        print("  !!", b)
    export(parts)
    size = export_twin(parts)
    print(f"wrote arm.glb, arm.json, and the Mac app's model ({size / 1e6:.1f} MB) in {TWIN.relative_to(HERE.parents[1])}")


if __name__ == "__main__":
    main()
