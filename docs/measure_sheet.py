"""Draws the measuring sheets: docs/measure-1.svg, -2.svg, -3.svg, docs/measuring-sheet.pdf and measuring-sheet-3.pdf.
Run: python3 docs/measure_sheet.py   (the PDF needs rsvg-convert)"""
import pathlib
import subprocess

HERE = pathlib.Path(__file__).parent
W, H = 816, 1056                       # US Letter at 96 px per inch
INK, DIM, PART, FILL = "#1f2328", "#c2261c", "#3a3f47", "#eceef1"


class Sheet:
    def __init__(self, title, sub):
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
                  f'font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13">',
                  f'<rect width="{W}" height="{H}" fill="white"/>']
        self.text(40, 46, title, size=24, weight="700")
        self.text(40, 68, sub, size=13, colour="#555b66")
        self.text(W - 40, 46, "Measured by: ____________________", "end")
        self.text(W - 40, 68, "Date: ____________", "end")

    def text(self, x, y, s, anchor="start", size=13, colour=INK, weight="400"):
        self.o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}" font-weight="{weight}">{s}</text>')

    def rect(self, x, y, w, h, fill=FILL, stroke=PART, sw=2, rx=3, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, x, y, r, fill="white", stroke=PART, sw=2):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, colour=PART, sw=2, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{sw}"{d}/>')

    def tag(self, x, y, label):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="11" fill="white" stroke="{DIM}" stroke-width="1.5"/>')
        self.text(x, y + 4.5, label, "middle", 12 if len(label) < 2 else 11, DIM, "700")

    def hdim(self, x1, x2, y, label, from_y=None):
        """A measurement from left to right, with the thin helper lines coming from from_y."""
        if from_y is not None:
            for x in (x1, x2):
                self.line(x, from_y, x, y + (6 if y > from_y else -6), DIM, 0.8)
        self.line(x1, y, x2, y, DIM, 1.5)
        for x, s in ((x1, 1), (x2, -1)):
            self.o.append(f'<path d="M{x},{y} l{7 * s},-4 l0,8 z" fill="{DIM}"/>')
        mid = (x1 + x2) / 2
        self.tag(mid, y, label) if abs(x2 - x1) > 40 else self.tag(max(x1, x2) + 18, y, label)

    def vdim(self, y1, y2, x, label, from_x=None):
        if from_x is not None:
            for y in (y1, y2):
                self.line(from_x, y, x + (6 if x > from_x else -6), y, DIM, 0.8)
        self.line(x, y1, x, y2, DIM, 1.5)
        for y, s in ((min(y1, y2), 1), (max(y1, y2), -1)):
            self.o.append(f'<path d="M{x},{y} l-4,{7 * s} l8,0 z" fill="{DIM}"/>')
        mid = (y1 + y2) / 2
        self.tag(x, mid, label) if abs(y2 - y1) > 40 else self.tag(x, min(y1, y2) - 16, label)

    def table(self, x, y, w, rows, row_h, head="What to measure"):
        self.rect(x, y, w, 26, "#2a2c31", "#2a2c31", 1, 4)
        self.text(x + 40, y + 18, head, colour="white", weight="700")
        self.text(x + w - 60, y + 18, "we measured", "middle", 12, "white")
        y += 26
        for label, what, guess in rows:
            if label == "":                                # a heading inside the table
                self.rect(x, y, w, row_h, "#e3e6ea", "#b9bec7", 1, 0)
                self.text(x + 10, y + row_h / 2 + 4.5, what, weight="700")
            else:
                self.rect(x, y, w, row_h, "white", "#b9bec7", 1, 0)
                self.tag(x + 19, y + row_h / 2, label)
                self.text(x + 40, y + row_h / 2 - 1, what, size=12.5)
                self.text(x + 40, y + row_h / 2 + 12, "shop doesn't say" if guess == "?" else "our guess: " + guess[:-1] if guess.endswith("?") else "shop says " + guess, size=10.5, colour="#7a808a")
                self.line(x + w - 100, y + row_h - 7, x + w - 30, y + row_h - 7, INK, 1)
                self.text(x + w - 8, y + row_h - 8, "mm", "end", 11, "#555b66")
            y += row_h
        return y

    def save(self, name):
        (HERE / name).write_text("\n".join(self.o + ["</svg>"]) + "\n")


def tips(s, y):
    s.rect(40, y, W - 80, 62, "#fff8e1", "#e0b84a", 1.5, 8)
    s.text(54, y + 20, "How to measure", weight="700")
    s.text(54, y + 38, "Use the calipers if we have them, a ruler if not. Write millimetres (mm) with one number after the point, like 20.3.", size=12.5)
    s.text(54, y + 54, "Measure every size twice. Hole to hole means from the middle of one hole to the middle of the other.", size=12.5)


# ---------------------------------------------------------------- sheet 1: the servo
s = Sheet("Measuring sheet 1: the big servo", "DS3218 servo and its round metal horn. Each red letter on a drawing is one line in the table.")
tips(s, 84)

k = 5                                   # pixels per millimetre in the drawings
ox, yb = 66, 500                        # side view: left ear tip, and the bottom of the servo
s.text(40, 178, "From the side", size=15, weight="700")
bl, br, top = ox + 36, ox + 236, yb - 192
s.rect(bl, top, 200, 192)                                   # body
s.rect(ox, yb - 152, 272, 12)                               # ears
cx = bl + 50
s.rect(cx - 32, top - 12, 64, 12)                           # the bump the shaft comes out of
s.rect(cx - 9, top - 20, 18, 8)
s.rect(cx - 52, top - 34, 104, 14, "#cfd3d9")                # horn
s.text(cx + 62, top - 22, "horn", size=12, colour="#555b66")
s.o.append(f'<path d="M{br},{yb - 22} q26,0 30,26 t26,20" fill="none" stroke="{PART}" stroke-width="5"/>')
s.text(br + 40, yb - 4, "cable", size=12, colour="#555b66")
s.hdim(bl, br, yb + 26, "A", yb)
s.hdim(ox, ox + 272, yb + 56, "D", yb - 140)
s.hdim(bl, cx, top - 58, "G", top - 34)
s.line(cx, top - 58, cx, top + 30, DIM, 0.8, "4 3")
s.vdim(yb, yb - 140, ox - 22, "E", ox)
s.vdim(yb - 152, yb - 140, ox + 290, "F", ox + 272)
s.vdim(yb, top, ox + 322, "C", br)
s.vdim(yb, top - 34, ox + 356, "H", cx + 52)

tx, ty = 100, 640                       # top view
s.text(40, 606, "From above", size=15, weight="700")
s.rect(tx, ty, 272, 100)
s.line(tx + 36, ty, tx + 36, ty + 100, PART, 1.2)
s.line(tx + 236, ty, tx + 236, ty + 100, PART, 1.2)
for hx in (tx + 12, tx + 260):
    for hy in (ty + 25, ty + 75):
        s.circle(hx, hy, 9)
s.circle(tx + 86, ty + 50, 52, "#cfd3d9")
s.circle(tx + 86, ty + 50, 6)
s.hdim(tx + 12, tx + 260, ty - 24, "J", ty + 25)
s.vdim(ty + 25, ty + 75, tx - 26, "K", tx + 12)
s.vdim(ty, ty + 100, tx + 304, "B", tx + 272)
s.line(tx + 268, ty + 82, tx + 300, ty + 132, DIM, 1)
s.tag(tx + 306, ty + 142, "L")

hx, hy, hk = 130, 930, 6                # the horn on its own
s.text(40, 820, "The horn on its own", size=15, weight="700")
s.circle(hx, hy, 10.5 * hk, "#cfd3d9")
s.circle(hx, hy, 7)
for dx, dy in ((42, 0), (-42, 0), (0, 42), (0, -42)):
    s.circle(hx + dx, hy + dy, 6)
s.hdim(hx - 63, hx + 63, hy + 84, "M", hy)
s.hdim(hx - 42, hx + 42, hy - 84, "P", hy)
s.rect(270, hy - 9, 126, 18, "#cfd3d9")
s.text(333, hy - 22, "from the side", "middle", 12, "#555b66")
s.vdim(hy - 9, hy + 9, 418, "N", 396)

rows = [("A", "Body: how long", "40"), ("B", "Body: how wide", "20"), ("C", "Body: bottom to top of case", "38.5"),
        ("D", "Ear tip to ear tip", "54.5"), ("E", "Bottom to underside of ears", "28"), ("F", "How thick an ear is", "2.5"),
        ("G", "Body end to middle of shaft", "10"), ("H", "Bottom to top of horn (horn on)", "44.5"),
        ("J", "Hole to hole, the long way", "49.5"), ("K", "Hole to hole, the short way", "10"), ("L", "How wide a hole is", "4.4"),
        ("M", "Horn: how wide", "21"), ("N", "Horn: how thick", "?"), ("P", "Horn: hole to opposite hole", "14")]
y = s.table(446, 176, 330, rows, 38)
s.text(456, y + 30, "Also find out", size=15, weight="700")
for i, q in enumerate(("How many screw holes does the horn have?   ______",
                       "Does an M3 screw fit into a horn hole?    yes  /  no",
                       "Which end does the cable come out of? Mark it with",
                       "an X on the drawing if ours is different.",
                       "How heavy is one servo with its horn?   ______ g")):
    s.text(456, y + 56 + i * (22 if i != 3 else 20) + (0 if i < 4 else 6), q, size=12.5)
s.save("measure-1.svg")

# ---------------------------------------------------------------- sheet 2: stop button, terminal block, small things
s = Sheet("Measuring sheet 2: stop button and friends", "The stop button, the terminal block and a few small things. Each red number is one line in the table.")
tips(s, 84)

k = 2.6
s.text(40, 178, "Stop button from the side (lid off the black box)", size=15, weight="700")
lx, ly = 110, 300                       # lid: left, top
lw, lh = 68 * k, 20 * k
s.rect(lx, ly, lw, lh, "#f7d774", "#a37b00")
mx = lx + lw / 2
s.rect(mx - 15 * k, ly - 8 * k, 30 * k, 8 * k, "#55585e")
s.rect(mx - 20 * k, ly - 32 * k, 40 * k, 24 * k, "#e4675f", "#9c1f17", rx=8)
s.rect(mx - 16 * k, ly + lh, 32 * k, 46 * k, "#55585e")
s.text(mx, ly + lh + 23 * k + 4, "contact block", "middle", 11.5, "white")
s.hdim(lx, lx + lw, ly + lh + 46 * k + 52, "1", ly + lh)
s.vdim(ly, ly + lh, lx - 24, "3", lx)
s.vdim(ly + lh, ly + lh + 46 * k, lx + lw + 26, "7", mx + 16 * k)
s.hdim(mx - 16 * k, mx + 16 * k, ly + lh + 46 * k + 22, "8", ly + lh + 46 * k)
s.hdim(mx - 20 * k, mx + 20 * k, ly - 32 * k - 24, "10", ly - 32 * k)
s.vdim(ly - 32 * k, ly, lx + lw + 62, "11", mx + 20 * k)

s.text(40, 556, "Stop button from above", size=15, weight="700")
qx, qy = 120, 590
s.rect(qx, qy, lw, lw, "#f7d774", "#a37b00", rx=10)
for dx in (9 * k, lw - 9 * k):
    for dy in (9 * k, lw - 9 * k):
        s.circle(qx + dx, qy + dy, 6)
s.circle(qx + lw / 2, qy + lw / 2, 20 * k, "#e4675f", "#9c1f17")
s.hdim(qx + 9 * k, qx + lw - 9 * k, qy - 22, "4", qy + 9 * k)
s.vdim(qy + 9 * k, qy + lw - 9 * k, qx - 26, "5", qx + 9 * k)
s.vdim(qy, qy + lw, qx + lw + 28, "2", qx + lw)
s.line(qx + lw - 9 * k + 5, qy + lw - 9 * k + 5, qx + lw + 22, qy + lw + 26, DIM, 1)
s.tag(qx + lw + 30, qy + lw + 34, "6")
s.text(40, qy + lw + 40, "9 is the contact block's other side:", size=12, colour=DIM)
s.text(40, qy + lw + 56, "turn the lid a quarter turn and measure 8 again.", size=12, colour=DIM)

s.text(40, 856, "Terminal block from above", size=15, weight="700")
bx, by, bw, bh = 110, 900, 70 * k, 45 * k
s.rect(bx, by, bw, bh)
for i in range(6):
    for j in (0.3, 0.7):
        s.circle(bx + 28 + i * (bw - 56) / 5, by + bh * j, 7, "#cfd3d9")
for dx in (9, bw - 9):
    s.circle(bx + dx, by + bh / 2, 4)
s.hdim(bx, bx + bw, by + bh + 22, "12", by + bh)
s.vdim(by, by + bh, bx - 26, "13", bx)
s.hdim(bx + 9, bx + bw - 9, by - 20, "15", by + bh / 2)
s.text(bx + bw + 18, by + 30, "Ours may look different.", size=12, colour="#555b66")
s.text(bx + bw + 18, by + 46, "Measure the outside,", size=12, colour="#555b66")
s.text(bx + bw + 18, by + 62, "and the holes for", size=12, colour="#555b66")
s.text(bx + bw + 18, by + 78, "screwing it down.", size=12, colour="#555b66")

rows = [("", "Stop button", ""),
        ("1", "Yellow lid: how wide", "68?"), ("2", "Yellow lid: the other way", "68?"), ("3", "Yellow lid: how tall", "20?"),
        ("4", "Lid screw to lid screw", "?"), ("5", "Lid screw to screw, other way", "?"), ("6", "Lid screw hole: how wide", "?"),
        ("7", "Block hangs under lid by", "46?"), ("8", "Contact block: how wide", "?"), ("9", "Contact block: the other way", "?"),
        ("10", "Red head: how wide", "40"), ("11", "Lid top to top of red head", "32?"),
        ("", "Terminal block", ""),
        ("12", "How long", "70?"), ("13", "How wide", "45?"), ("14", "How tall, cover on", "25?"),
        ("15", "Screw-down hole to hole", "?"), ("16", "Screw-down hole: how wide", "?"),
        ("", "Small things", ""),
        ("17", "Ball bearing: outside width", "22"), ("18", "Ball bearing: the hole", "8"), ("19", "Ball bearing: how thick", "7"),
        ("20", "Fuse holder: how long", "?"), ("21", "Fuse holder: how wide", "?"),
        ("22", "Power socket: how long", "?"), ("23", "Power socket: how wide", "?"),
        ("24", "Desk top: thickness at edge", "?")]
s.table(446, 176, 330, rows, 30)
s.save("measure-2.svg")

# ---------------------------------------------------------------- sheet 3: the metal horn
s = Sheet("Measuring sheet 3: the metal horn", "The metal horn from the servo's bag, clamped on the shaft. Each red letter is one line in the table.")
tips(s, 84)
METAL = "#cfd3d9"

k = 4.5
ox, yb = 66, 520                        # side view: left ear tip, and the bottom of the servo
s.text(40, 178, "From the side, horn on the servo", size=15, weight="700")
bl, top = ox + 34, yb - 185
br = bl + 180
s.rect(bl, top, 180, 185)                                   # body
s.rect(ox, yb - 140, 248, 14)                               # ears
cx = bl + 45
s.rect(cx - 30, top - 10, 60, 10)                           # the bump the shaft comes out of
ht = yb - 220                                               # top of the horn
s.rect(cx - 32, ht, 64, top - 10 - ht, METAL)               # the round end, on the shaft
s.rect(cx - 32, ht, 158, 18, METAL)                         # the arm
s.line(cx + 32, ht + 18, cx + 32, top - 10, PART, 1.2)
s.text(cx - 40, ht + 14, "horn", "end", 12, "#555b66")
s.vdim(yb, ht, ox + 330, "R", cx + 126)
s.vdim(ht, ht + 18, cx + 150, "S", cx + 126)
gx = cx + 108                                               # the gap under the arm
s.line(gx, ht + 18, gx, top, DIM, 1.5)
s.o.append(f'<path d="M{gx},{ht + 18} l-4,6 l8,0 z" fill="{DIM}"/><path d="M{gx},{top} l-4,-6 l8,0 z" fill="{DIM}"/>')
s.line(gx + 2, top - 8, br + 22, top + 16, DIM, 1)
s.tag(br + 30, top + 22, "Y")

s.text(40, 640, "The horn from above", size=15, weight="700")
k = 9
hx, hy = 173, 770                       # middle of the big screw
tip = hx + 28 * k
s.rect(hx, hy - 36, tip - hx, 72, METAL, rx=36)             # the arm
s.circle(hx, hy, 63, METAL)                                 # the round end
s.line(hx - 63, hy, hx + 75, hy, PART, 1.5)                 # the slit
s.circle(hx, hy, 24, "#8d929a")                             # the big screw
s.line(hx - 9, hy - 9, hx + 9, hy + 9, PART, 2)
s.line(hx - 9, hy + 9, hx + 9, hy - 9, PART, 2)
s.circle(hx + 75, hy, 8)                                    # the end of the slit
h1, h2 = hx + 17 * k, hx + 24 * k
for x in (h1, h2):                                          # the two threaded holes
    s.circle(x, hy, 13)
    s.circle(x, hy, 9, "white", PART, 0.8)
s.hdim(hx, h1, hy - 86, "V", hy)
s.hdim(h1, h2, hy - 86, "W", hy)
s.hdim(hx - 63, tip, hy + 100, "X", hy)
s.vdim(hy - 63, hy + 63, hx - 92, "U", hx)
s.vdim(hy - 36, hy + 36, tip + 30, "T", tip - 30)
for i, t in enumerate(("V starts in the middle of the big screw.",
                       "The small smooth hole next to the big screw is the end of the slit. It is not for a screw.",
                       "The two holes with a thread inside are the ones we screw the arm to.")):
    s.text(40, hy + 150 + i * 18, t, size=12, colour=DIM if i == 0 else "#555b66")

rows = [("R", "Bottom of servo to top of horn", "?"), ("S", "How thick the arm is", "?"),
        ("T", "How wide the arm is", "?"), ("U", "How wide the round end is", "?"),
        ("V", "Big screw to nearer threaded hole", "?"), ("W", "Threaded hole to threaded hole", "?"),
        ("X", "Whole length, end to end", "?"), ("Y", "Gap under the arm, to the servo", "?")]
y = s.table(446, 176, 330, rows, 38)
s.text(456, y + 30, "Also find out", size=15, weight="700")
for i, q in enumerate(("How many metal horns came in all?   ______",
                       "Does an M3 screw turn easily into both holes?   yes  /  no",
                       "Do the holes go all the way through?   yes  /  no",
                       "What is written on the horn?   ______")):
    s.text(456, y + 56 + i * 24, q, size=12.5)
s.save("measure-3.svg")

subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(HERE / "measuring-sheet-3.pdf"), str(HERE / "measure-3.svg")], check=True)
subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(HERE / "measuring-sheet.pdf"),
                str(HERE / "measure-1.svg"), str(HERE / "measure-2.svg"), str(HERE / "measure-3.svg")], check=True)
print("wrote docs/measure-1.svg, -2.svg, -3.svg, docs/measuring-sheet.pdf (all three) and docs/measuring-sheet-3.pdf (the horn only)")
