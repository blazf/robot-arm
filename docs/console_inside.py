"""Top view of the console's inside, drawn from the sizes in hardware/arm/arm.py. Writes docs/console-inside.svg.

    /Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python docs/console_inside.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hardware" / "arm"))
import arm as a  # noqa: E402

S, PAD = 6, 40
W, H = 160 * S + 2 * PAD, 78 * S + 2 * PAD + 90
RED, TIE = "#c0392b", "#1f6fd6"
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica,Arial" font-size="15">',
     f'<rect width="{W}" height="{H}" fill="white"/>']


def X(y):                                   # the arm's y runs across the page
    return PAD + (y + 80) * S


def Y(x):                                   # front wall (towards the arm) at the top, back wall at the bottom
    return PAD + 50 + (a.CON_X1 - x) * S


def rect(x0, x1, y0, y1, fill, label=None, sub=None, sw=1.5, stroke="#333"):
    o.append(f'<rect x="{X(y0):.1f}" y="{Y(x1):.1f}" width="{(y1 - y0) * S:.1f}" height="{(x1 - x0) * S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    if label:
        cx, cy = (X(y0) + X(y1)) / 2, (Y(x0) + Y(x1)) / 2
        o.append(f'<text x="{cx:.1f}" y="{cy + (0 if sub else 5):.1f}" text-anchor="middle" font-weight="bold">{label}</text>')
        if sub:
            o.append(f'<text x="{cx:.1f}" y="{cy + 18:.1f}" text-anchor="middle" font-size="12">{sub}</text>')


def arrow(y, x, txt, up):
    yy, d = Y(x), (-1 if up else 1)
    o.append(f'<line x1="{X(y)}" y1="{yy + d * 8}" x2="{X(y)}" y2="{yy + d * 38}" stroke="{RED}" stroke-width="3"/>')
    o.append(f'<path d="M{X(y) - 7},{yy + d * 20} L{X(y)},{yy + d * 6} L{X(y) + 7},{yy + d * 20} Z" fill="{RED}"/>')
    o.append(f'<text x="{X(y)}" y="{yy + d * 50 + (6 if not up else 0)}" text-anchor="middle" fill="{RED}">{txt}</text>')


w = a.CON_WALL
rect(a.CON_X0, a.CON_X1, -80, 80, "#d9d9d9")
rect(a.CON_X0 + w, a.CON_X1 - w, -80 + w, a.BAY_Y, "white")
rect(a.CON_X0 + w, a.CON_X1 - w, a.BAY_Y + w, 80 - w, "white")
for (x, y), r in [(p, 5) for p in a.stop_posts()] + [(p, 4) for p in a.CON_POSTS]:
    o.append(f'<circle cx="{X(y)}" cy="{Y(x)}" r="{r * S}" fill="#d9d9d9" stroke="#333"/>')
cx, cy = a.STOP_X0 + a.STOP_W / 2, a.STOP_Y0 + a.STOP_W / 2
rect(cx - 15, cx + 15, cy - 15, cy + 15, "#f6d94a", "Stop button", "contact block")
b = a.CON_X0 + w + 0.5
rect(a.CON_X0, a.CON_X0 + a.JACK_L, a.JACK_Y - a.JACK_W / 2, a.JACK_Y + a.JACK_W / 2, "#bfe3c0")
o.append(f'<text transform="translate({X(a.JACK_Y) + 5},{Y(a.CON_X0 + 26)}) rotate(-90)" text-anchor="middle" font-weight="bold">Socket</text>')
rect(b, b + a.BLOCK_L, a.BLOCK_Y - a.BLOCK_W / 2, a.BLOCK_Y + a.BLOCK_W / 2, "#bfe3c0", "Terminal block", "4 screws into the foot")
for x, y in a.block_screws():
    o.append(f'<circle cx="{X(y)}" cy="{Y(x)}" r="{1.7 * S}" fill="#555"/>')
rect(b, b + a.PICO_L, a.PICO_Y - a.PICO_W / 2, a.PICO_Y + a.PICO_W / 2, "#bfe3c0", "Pico", "pins up")
x1 = a.CON_X1 - w - 0.5
rect(x1 - a.FUSE_W, x1, a.FUSE_Y - a.FUSE_L / 2, a.FUSE_Y + a.FUSE_L / 2, "#f2b8b8", "Fuse")
xe = b + a.PICO_L + 0.3                     # printed bits, dark grey
for sy in (-1, 1):
    y0, y1 = sorted((a.PICO_Y + sy * 10.7, a.PICO_Y + sy * 12.3))
    rect(a.CON_X0 + w, xe + 1.5, y0, y1, "#888", sw=0.8)
rect(xe, xe + 1.5, a.PICO_Y - 6, a.PICO_Y + 6, "#888", sw=0.8)
jx = a.CON_X0 + 0.2 + a.JACK_L + 0.5
rect(jx, jx + 3, a.BAY_Y + w, a.JACK_Y - 4, "#888", sw=0.8)
rect(jx, jx + 3, a.JACK_Y + 4, a.JACK_Y + a.JACK_W / 2 + 1.5, "#888", sw=0.8)
fx = a.CON_X1 - w - a.FUSE_W - 1
rect(fx - 1.6, fx, a.FUSE_Y - a.FUSE_L / 2 - 2.1, a.FUSE_Y + a.FUSE_L / 2 + 2.1, "#888", sw=0.8)
ty = a.jack_tie_y()                         # the two zip ties, blue
rect(a.JACK_TIE_X - 2, a.JACK_TIE_X + 2, ty[0] - 1, ty[1] + 1, TIE, sw=0, stroke="none")
rect(a.PICO_TIE_X - 2, a.PICO_TIE_X + 2, a.PICO_Y - 12.4, a.PICO_Y + 12.4, TIE, sw=0, stroke="none")
arrow(a.JACK_Y, a.CON_X0, "power plug", False)
arrow(a.PICO_Y, a.CON_X0, "USB cable", False)
arrow(13, a.CON_X1, "base servo cable (low)", True)
o.append(f'<text x="{X(a.BLOCK_Y + 30)}" y="{Y(a.CON_X1) - 30}" text-anchor="middle" fill="{RED}">other servo cables (over the top edge)</text>')
o.append(f'<text x="{PAD}" y="24" font-size="17" font-weight="bold">Inside the console, seen from above (cover off)</text>')
o.append(f'<text x="{W - PAD}" y="24" text-anchor="end" font-size="13">the arm is this way ↑    grey = printed, green and red = bought, <tspan fill="{TIE}" font-weight="bold">blue = zip tie</tspan></text>')
o.append("</svg>")
(HERE / "console-inside.svg").write_text("\n".join(o))
print("wrote docs/console-inside.svg")
