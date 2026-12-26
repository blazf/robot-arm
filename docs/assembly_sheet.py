"""Draws the assembly sheet: which way each servo's horn points when the joint is at its middle.

Writes docs/assembly-1.svg and docs/assembly-sheet.pdf.   Run: python3 docs/assembly_sheet.py   (the PDF needs rsvg-convert)

The directions come from hardware/arm/arm.py: in the servo's own frame the body lies towards -x and the horn
points along +x at joint angle 0. HOME is (0, 90, 0, 0), and BASE_HORN_TURN = 90 turns the base horn to the left.
If one of those changes, change the pictures here too.
"""
import pathlib
import subprocess

HERE = pathlib.Path(__file__).parent
W, H = 816, 1056                       # US Letter at 96 px per inch
INK, RED, PART, FILL, GREY, METAL = "#1f2328", "#c2261c", "#3a3f47", "#eceef1", "#555b66", "#cfd3d9"
K = 3.0                                # pixels per millimetre in the servo pictures
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
     f'font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13">',
     f'<rect width="{W}" height="{H}" fill="white"/>']


def text(x, y, s, anchor="start", size=13, colour=INK, weight="400"):
    o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}" font-weight="{weight}">{s}</text>')


def rect(x, y, w, h, fill=FILL, stroke=PART, sw=2, rx=3):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def arrow(x1, y1, x2, y2, colour=RED, sw=2.5):
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{sw}"/>')
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    p = [(x2, y2)] + [(x2 - 11 * math.cos(a + d), y2 - 11 * math.sin(a + d)) for d in (0.4, -0.4)]
    o.append('<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in p) + f' z" fill="{colour}"/>')


def servo(cx, cy, body, horn):
    """A servo seen from the shaft side, shaft at (cx, cy). body and horn are directions in degrees:
    0 = right, 90 = up, 180 = left, 270 = down. The cable leaves at the shaft end, opposite the body."""
    o.append(f'<g transform="translate({cx},{cy}) rotate({-body})">')
    o.append(f'<path d="M{-10 * K},0 q-22,0 -26,16 t-26,14" fill="none" stroke="{PART}" stroke-width="5" stroke-linecap="round"/>')   # cable
    for x in (-17.5 * K, 30 * K):                                                              # the two ears
        o.append(f'<rect x="{x}" y="{-10.25 * K}" width="{7.5 * K}" height="{20.5 * K}" rx="2" fill="#dfe2e6" stroke="{PART}" stroke-width="1.5"/>')
    o.append(f'<rect x="{-10 * K}" y="{-10.25 * K}" width="{40 * K}" height="{20.5 * K}" rx="4" fill="{FILL}" stroke="{PART}" stroke-width="2"/>')
    o.append('</g>')
    o.append(f'<g transform="translate({cx},{cy}) rotate({-horn})">')                          # the metal horn
    o.append(f'<rect x="0" y="{-4 * K}" width="{23.5 * K}" height="{8 * K}" fill="{METAL}" stroke="{PART}" stroke-width="2"/>')
    o.append(f'<circle cx="{23.5 * K}" cy="0" r="{4 * K}" fill="{METAL}" stroke="{PART}" stroke-width="2"/>')
    o.append(f'<rect x="1" y="{-4 * K + 1}" width="{23.5 * K}" height="{8 * K - 2}" fill="{METAL}"/>')
    o.append(f'<circle cx="0" cy="0" r="{7.5 * K}" fill="{METAL}" stroke="{PART}" stroke-width="2"/>')
    o.append(f'<circle cx="0" cy="0" r="{3.2 * K}" fill="#8f949c" stroke="{PART}" stroke-width="1.5"/>')
    for x in (20 * K, 24 * K):                                                                 # the two threaded holes
        o.append(f'<circle cx="{x}" cy="0" r="{1.5 * K}" fill="white" stroke="{PART}" stroke-width="1.2"/>')
    o.append('</g>')


def panel(x, y, w, h, title, sub):
    rect(x, y, w, h, "white", "#b9bec7", 1.5, 8)
    rect(x, y, w, 30, "#2a2c31", "#2a2c31", 1, 8)
    rect(x, y + 16, w, 14, "#2a2c31", "#2a2c31", 0, 0)
    text(x + 14, y + 20, title, colour="white", weight="700", size=14)
    text(x + w - 14, y + 20, sub, "end", 12, "white")


def lines(x, y, rows, size=12.5, gap=17, colour=INK):
    for i, t in enumerate(rows):
        text(x, y + i * gap, t, size=size, colour=colour)


text(40, 46, "Assembly sheet 1: which way the horns point", size=24, weight="700")
text(40, 68, "The horn is the metal arm on the servo's shaft. It must point the right way when the joint is at its middle.", colour=GREY)

# ---- how to put a horn on
rect(40, 84, W - 80, 118, "#fff8e1", "#e0b84a", 1.5, 8)
text(54, 104, "Putting a horn on, every time", weight="700")
lines(54, 123, [
    "1.  Send the servo to its MIDDLE: power it with the app in the pose called Middle. After that, don't turn the shaft by hand.",
    "2.  Take out the black screw in the middle of the horn, loosen the clamp screw in the side of its round end, and pull the horn off.",
    "3.  Push it back on, pointing as in the picture for that joint. It only fits every 14°, so take the nearest tooth.",
    "4.  Tighten the clamp screw, then the black screw. Up to 7° off is normal: the app's Calibrate page fixes the rest (trim).",
])
text(54, 194, "An adult checks: the arm is clear and the stop button is in reach before any servo gets power.", size=12, colour=RED)

PW, PH = 360, 318
X1, X2, Y1, Y2 = 40, 416, 218, 552

# ---- base
panel(X1, Y1, PW, PH, "1. Base", "seen from ABOVE")
cx, cy = X1 + 205, Y1 + 122
servo(cx, cy, 270, 180)
arrow(X1 + 318, Y1 + 150, X1 + 318, Y1 + 70, GREY, 2)
text(X1 + 318, Y1 + 60, "front", "middle", 12, GREY)
text(X1 + 318, Y1 + 166, "of the arm", "middle", 12, GREY)
arrow(cx - 40, cy - 34, cx - 96, cy - 34)
text(cx - 68, cy - 42, "horn", "middle", 12, RED, "700")
text(cx, Y1 + 258, "console and stop button are at this end (the back)", "middle", 11.5, GREY)
lines(X1 + 14, Y1 + 280, ["The horn points to the arm's LEFT, square to the body.",
                           "The body lies towards the back, the cable end to the front."])

# ---- shoulder
panel(X2, Y1, PW, PH, "2. Shoulder", "seen from the arm's LEFT side")
cx, cy = X2 + 150, Y1 + 190
servo(cx, cy, 0, 90)
arrow(cx + 34, cy - 40, cx + 34, cy - 96)
text(cx + 42, cy - 70, "horn: straight UP", "start", 12, RED, "700")
arrow(X2 + 70, Y1 + 62, X2 + 24, Y1 + 62, GREY, 2)
text(X2 + 76, Y1 + 66, "front of the arm", "start", 12, GREY)
text(X2 + PW - 16, Y1 + 66, "back", "end", 12, GREY)
lines(X2 + 14, Y1 + 280, ["The servo lies on its side, body towards the back.",
                           "The horn points straight up, square to the body."])

# ---- elbow and wrist
panel(X1, Y2, PW, PH, "3. Elbow   4. Wrist", "both the same")
cx, cy = X1 + 120, Y2 + 140
servo(cx, cy, 270, 90)
arrow(cx + 34, cy - 30, cx + 34, cy - 86)
text(cx + 42, cy - 60, "horn: straight ON", "start", 12, RED, "700")
text(cx + 42, cy - 44, "towards the hand", "start", 12, RED)
text(cx + 46, cy + 70, "the servo's body points", "start", 12, GREY)
text(cx + 46, cy + 86, "back towards the shoulder", "start", 12, GREY)
lines(X1 + 14, Y2 + 280, ["The horn points away from the body, in line with it,",
                           "out past the end where the cable leaves."])

# ---- the whole arm in the Middle pose
panel(X2, Y2, PW, PH, "The whole arm at Middle", "seen from the arm's LEFT side")
bx, by = X2 + 190, Y2 + 268                      # shoulder shaft
k = 0.62
o.append(f'<rect x="{bx - 60}" y="{by + 10}" width="170" height="14" rx="3" fill="#3c3e44"/>')                 # foot
o.append(f'<rect x="{bx + 52}" y="{by - 12}" width="58" height="22" rx="3" fill="#3c3e44"/>')                 # console
o.append(f'<circle cx="{bx + 92}" cy="{by - 20}" r="9" fill="#d7231e"/>')                                     # stop button
o.append(f'<rect x="{bx - 24}" y="{by - 14}" width="48" height="24" rx="4" fill="#cd2d28"/>')                 # turret
for (y0, length, colour, name) in ((by, 120 * k, "#f0aa1e", "shoulder"), (by - 120 * k, 100 * k, "#2878c8", "elbow"), (by - 220 * k, 30 * k + 8, "#3ca05a", "wrist")):
    o.append(f'<rect x="{bx - 9}" y="{y0 - length}" width="18" height="{length}" rx="5" fill="{colour}" opacity="0.9"/>')
for y0, name in ((by, "shoulder"), (by - 120 * k, "elbow"), (by - 220 * k, "wrist")):
    o.append(f'<circle cx="{bx}" cy="{y0}" r="6.5" fill="white" stroke="{PART}" stroke-width="2"/>')
    arrow(bx + 16, y0 - 4, bx + 16, y0 - 34, RED, 2)
    text(bx - 34, y0 + 4, name, "end", 12, GREY)
text(bx + 26, by - 120 * k - 16, "every horn", "start", 12, RED, "700")
text(bx + 26, by - 120 * k, "points up", "start", 12, RED, "700")
arrow(X2 + 70, Y2 + 62, X2 + 24, Y2 + 62, GREY, 2)
text(X2 + 76, Y2 + 66, "front", "start", 12, GREY)
text(X2 + PW / 2, Y2 + 306, "Middle = the arm stands straight up, facing forward.", "middle", 12)

# ---- then the printed part
y = 890
text(40, y, "Then the printed part goes on", size=15, weight="700")
lines(40, y + 22, [
    "•  Two printed rails under the plate hug the horn from both sides. Slide the plate on so the horn sits between them.",
    "•  ONE M3 screw, 6 or 8 mm long, goes through the slot into one of the horn's two threaded holes. Snug, not hard.",
    "•  On the base the screw goes in from above, through the red turret, and its head sinks into the turret.",
    "•  Not sure the servo is still at its middle? Take the horn off, power the servo to Middle again, and put it back.",
], gap=18)
text(40, 1024, "The directions come from the 3D model (hardware/arm/arm.py). Nothing was printed when this sheet was made: check the first joint against the model.", size=11, colour=GREY)

(HERE / "assembly-1.svg").write_text("\n".join(o + ["</svg>"]) + "\n")
subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(HERE / "assembly-sheet.pdf"), str(HERE / "assembly-1.svg")], check=True)
print("wrote docs/assembly-1.svg and docs/assembly-sheet.pdf")
