"""Draws docs/wiring.svg, the wiring picture for the full arm. Run: python3 docs/wiring_diagram.py"""
import pathlib

RED, BLACK, ORANGE, GREY, INK = "#d4281c", "#222222", "#e8890c", "#8a8f98", "#1f2328"
# signal jumpers, GP2 to GP5: orange, yellow, green, blue
SIGNALS = (ORANGE, "#e0b400", "#2e9e44", "#1f6fd6")
out = []


def box(x, y, w, h, title, sub=(), fill="#f4f5f7", stroke="#555b66", tcol=INK):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    out.append(f'<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" font-weight="700" fill="{tcol}">{title}</text>')
    for i, s in enumerate(sub):
        out.append(f'<text x="{x + w / 2}" y="{y + 42 + 17 * i}" text-anchor="middle" font-size="13" fill="{tcol}">{s}</text>')


def wire(points, colour, width=4):
    d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(points))
    out.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')


def dot(x, y, colour):
    out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{colour}"/>')


def label(x, y, text, anchor="start", size=13, colour=INK, weight="400"):
    out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}" font-weight="{weight}">{text}</text>')


W, H = 1220, 840
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="15">')
out.append(f'<rect width="{W}" height="{H}" fill="white"/>')
label(30, 36, "Robot arm wiring: the full arm", size=22, weight="700")

# Mac and Pico
box(30, 150, 140, 70, "Mac", ("Robot Arm app",))
wire([(170, 185), (240, 185)], GREY, 6)
label(205, 172, "USB", "middle", 12)
box(240, 70, 190, 230, "Pico", ("power comes from USB",))
pins = [("GP2", 4, 150), ("GP3", 5, 190), ("GP4", 6, 230), ("GP5", 7, 270)]
for name, pin, y in pins:
    label(422, y + 5, f"{name}  pin {pin}", "end", 13)
label(335, 292, "GND  pin 3", "middle", 13)

# Servos
servos = [("Base", 60), ("Shoulder", 185), ("Elbow", 310), ("Wrist", 435)]
BROWN_X, RED_X = 1110, 1145
for (name, y), (gp, _, py), cx, sig in zip(servos, pins, (570, 540, 510, 480), SIGNALS):
    box(900, y, 180, 100, f"{name} servo", ("MS24",))
    wire([(430, py), (cx, py), (cx, y + 50), (900, y + 50)], sig)
    label(892, y + 43, f"signal {gp}", "end", 12, "#555b66")
    wire([(1080, y + 35), (BROWN_X, y + 35)], BLACK)
    # the red wire hops over the brown/black one: they are not joined there
    out.append(f'<path d="M1080,{y + 70} L{BROWN_X - 8},{y + 70} A8,8 0 0 1 {BROWN_X + 8},{y + 70} L{RED_X},{y + 70}" fill="none" stroke="{RED}" stroke-width="4"/>')
    dot(BROWN_X, y + 35, BLACK)
    dot(RED_X, y + 70, RED)
    label(1072, y + 30, "−", "end", 14)
    label(1072, y + 88, "+", "end", 14, RED)

# Power chain along the bottom
MINUS_Y, PLUS_Y = 600, 680
box(30, 590, 150, 100, "5 V 10 A", ("power supply",))
wire([(180, 640), (230, 640)], GREY, 8)
box(230, 570, 90, 140, "Jack", ("cable",))
box(370, 655, 90, 50, "Fuse", ("10 A, red",), fill="#fff6d6", stroke="#b58900")
box(500, 640, 150, 80, "STOP button", ("NC: terminals 1, 2",), fill="#ffd9d4", stroke=RED)
box(700, 560, 220, 160, "Terminal block")
label(712, MINUS_Y + 5, "B screws  −", size=14, weight="700")
label(712, PLUS_Y + 5, "A screws  +", size=14, weight="700", colour=RED)
wire([(320, MINUS_Y), (700, MINUS_Y)], BLACK)
wire([(320, PLUS_Y), (370, PLUS_Y)], RED)
wire([(460, PLUS_Y), (500, PLUS_Y)], RED)
wire([(650, PLUS_Y), (700, PLUS_Y)], RED)
label(312, MINUS_Y + 5, "−", "end", 15)
label(312, PLUS_Y + 5, "+", "end", 15, RED)

# Capacitors across the block
out.append(f'<rect x="835" y="{MINUS_Y + 22}" width="34" height="36" rx="5" fill="#2c3e73" stroke="#1b2647" stroke-width="2"/>')
wire([(852, MINUS_Y + 6), (852, MINUS_Y + 22)], BLACK, 3)
wire([(852, PLUS_Y - 22), (852, PLUS_Y - 6)], RED, 3)
label(828, MINUS_Y + 38, "2 capacitors,", "end", 12)
label(828, MINUS_Y + 53, "stripe to −", "end", 12)

# Servo power back to the block, and the Pico's ground
wire([(BROWN_X, servos[0][1] + 35), (BROWN_X, MINUS_Y), (920, MINUS_Y)], BLACK)
wire([(RED_X, servos[0][1] + 70), (RED_X, PLUS_Y), (920, PLUS_Y)], RED)
wire([(335, 300), (335, 530), (670, 530), (670, MINUS_Y)], BLACK)
dot(670, MINUS_Y, BLACK)
label(345, 520, "ground wire: joins the Pico's GND to the supply's −")

# Legend and rules
y = 760
for i, (c, t) in enumerate(((RED, "+5 V for the servos"), (BLACK, "− (ground, GND)"), (GREY, "cable"))):
    x = 30 + i * 230
    wire([(x, y), (x + 40, y)], c, 5)
    label(x + 50, y + 5, t, size=14)
for i, (c, t) in enumerate(zip(SIGNALS, ("GP2", "GP3", "GP4", "GP5"))):
    x = 720 + i * 95
    wire([(x, y), (x + 30, y)], c, 5)
    label(x + 38, y + 5, t, size=14)
label(712, y + 5, "signal:", "end", size=14)
label(30, 800, "The red + never goes to the Pico.   Pushing STOP cuts the servo power only: the arm goes limp, the Pico stays on.", size=14, weight="700")
label(30, 822, "On the diagram the Pico's GND is drawn at the bottom to keep the wires apart. On the real board it is pin 3, next to GP2.", size=13, colour="#555b66")
out.append("</svg>")
pathlib.Path(__file__).with_name("wiring.svg").write_text("\n".join(out) + "\n")
print("wrote docs/wiring.svg")
