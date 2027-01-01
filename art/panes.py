"""Where the windows of the houses are, so that the game can light them: blender -b -P art/panes.py -- [humans/house-2x2-1b ...]

Builds each house without rendering it and writes `data/art/terrain/panes.txt`. A line has the name of a picture and then five
numbers for each window: how far its middle is right of and above the ground point, its width and its height, all in tiles, and
1 if a lamp burns in the picture already."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import homes, land_water_elves, lands, sheet
from kit import clear
import earth

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; path = sheet.ROOT / "data/art/terrain/panes.txt" if hasattr(sheet, "ROOT") else pathlib.Path(__file__).parents[1] / "data/art/terrain/panes.txt"
found, real = [], homes.window


def window_at(x, z, wide, high, y, lit): found.append((x, z * sheet.UP + (y - 0.075) * sheet.DEEP, wide, high * sheet.UP, lit))


def window(x, z, wide, high, wood, y, lit=False, *more, **other):
    window_at(x, z, wide, high, y, lit); real(x, z, wide, high, wood, y, lit, *more, **other)


def moon(x, y, z, r, lit=False, day=False, real=land_water_elves.moon):
    # Its corners reach no farther than the rim of pearl, which is too bright to shine. Lit glass is dim here, so it is one that always burns.
    if not day: window_at(x, z, 1.8 * r, 1.8 * r, y, 2 * lit)
    real(x, y, z, r, lit, day)


land_water_elves.moon = moon
for m in list(sys.modules.values()):
    if getattr(m, "window", None) is real: m.window = window
out = {l.split()[0]: l for l in path.read_text().splitlines() if l and l[0] != "#"} if path.exists() else {}
for land, there in lands.LANDS.items():
    for name, build in there.things.items():
        full = f"{land}/{name}".lstrip("/")
        if not name.startswith("house-") or args and full not in args: continue
        clear(); earth.own.clear(); earth.own["grass"] = there.grass; found.clear(); build()
        # What is behind the front wall isn't seen. The slits of towers, and lanterns and fires, are measured by hand and stay: 2 always burns.
        front = [w for w in found if w[2] > 0]
        if not front and len(out.get(full, "").split()) > 1: continue
        out[full] = " ".join([full] + [f"{x / earth.TILE:.4f} {y / earth.TILE:.4f} {w / earth.TILE:.4f} {h / earth.TILE:.4f} {int(lit)}" for x, y, w, h, lit in front]); print("PANES", full, len(front), flush=True)
path.write_text("# Made by art/panes.py.\n" + "\n".join(out[k] for k in sorted(out)) + "\n")
