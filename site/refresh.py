"""Copies the newest model, pictures and sheets into site/, so the website shows what the project has.

Run after changing the 3D model, the wiring diagram, the measuring sheets or the app pictures:
    python3 site/refresh.py
"""
import pathlib
import shutil
import subprocess
import tempfile

SITE = pathlib.Path(__file__).parent
ROOT = SITE.parent
DOCS, ARM = ROOT / "docs", ROOT / "hardware" / "arm"
(SITE / "img").mkdir(exist_ok=True)
(SITE / "3d").mkdir(exist_ok=True)


def jpeg(src, name):
    """Any picture -> JPEG, quality 82."""
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", str(src),
                    "--out", str(SITE / "img" / name)], check=True, capture_output=True)


# the 3D model you can move
shutil.copy(ARM / "viewer.html", SITE / "3d" / "index.html")
shutil.copy(ARM / "arm.glb", SITE / "3d" / "arm.glb")
shutil.copy(ARM / "arm.json", SITE / "3d" / "arm.json")

# pictures
jpeg(DOCS / "mac-app-twin.png", "twin.jpg")
jpeg(DOCS / "mac-app-twin-rear.png", "twin-rear.jpg")
shutil.copy(DOCS / "arm-draft.jpg", SITE / "img" / "draft.jpg")
shutil.copy(DOCS / "wiring.svg", SITE / "img" / "wiring.svg")

# measuring sheets: the PDF to print, and a picture of each page
if (DOCS / "measuring-sheet.pdf").exists():        # else keep the copy the site already has
    shutil.copy(DOCS / "measuring-sheet.pdf", SITE / "measuring-sheet.pdf")
with tempfile.TemporaryDirectory() as tmp:
    for n in (1, 2):
        png = pathlib.Path(tmp) / f"m{n}.png"
        subprocess.run(["rsvg-convert", "-w", "1400", "-b", "white", str(DOCS / f"measure-{n}.svg"),
                        "-o", str(png)], check=True)
        jpeg(png, f"measure-{n}.jpg")

print("site/ is up to date")
