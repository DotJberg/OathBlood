"""The logo of OathBlood, drawn by code: clean capitals of one width, and a drop as the inside of one O.

    python3 art/logo/make.py [folder for the PNGs to look at]

Writes, with outlines only and no live text:
  art/logo/oathblood-{line,stacked}-on-{dark,light}.svg   the name in one line and in two, for dark and for light pages
  art/logo/icon.svg                                       OB on a dark square, with the drop in the O
  docs/logo-on-{dark,light}.svg                           the one line again, for the README
  data/art/interface/title.png                            the two lines for the title screen: pale stone and red wax,
                                                          cut and lit like the buttons of art/interface.py
  data/art/interface/icon.png, game/blood.ico             the icon for the window, the packages and the Windows program
and PNGs of all of it, with a sheet, in the folder (~/.cache/blood-game/night/logo unless named).
Needs python3-shapely python3-scipy python3-pil inkscape.
"""
import math
import os
import shutil
import subprocess
import sys

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))

CAP = 700
WEIGHT = 108         # the one width of every stroke
WHITE = 275          # the mean white between two letters
RED = "#d8382c"      # the red of the game's old title: as far from white as from GitHub's dark
PALE = "#a99d88"     # OATH on dark pages and on stone
DEEP = "#7a6f5e"     # OATH on light pages
DARK = "#15110f"     # the square behind the icon
BAND = box(-5000, 0, 5000, CAP)


# ---- shapes -------------------------------------------------------------------------------------------------------

def move(piece, dx=0.0, dy=0.0, scale=1.0):
    """A piece is a list of (shape, colour), y upwards."""
    return [(affinity.translate(affinity.scale(g, scale, scale, origin=(0, 0)), dx, dy), c) for g, c in piece]


def bounds(piece):
    return unary_union([g for g, _ in piece]).bounds


def above(top, bottom, gap):
    a, b = bounds(top), bounds(bottom)
    return move(top, (b[0] + b[2]) / 2 - (a[0] + a[2]) / 2, b[3] + gap - a[1]) + bottom


def arc(cx, cy, rx, ry, start, end, n=40):
    return [(cx + rx * math.cos(math.radians(start + (end - start) * i / n)), cy + ry * math.sin(math.radians(start + (end - start) * i / n))) for i in range(n + 1)]


def drop(h, w, n=160):
    """A drop with its point up, standing on y = 0."""
    pts = [(math.sin(t) * math.sin(t / 2), h * (1 + math.cos(t)) / 2) for t in (2 * math.pi * i / n for i in range(n))]
    widest = max(x for x, _ in pts)
    return Polygon([(x * w / 2 / widest, y) for x, y in pts]).buffer(0)


def thin(w, *strokes):
    return unary_union([LineString(p).buffer(w / 2, cap_style="flat", join_style="mitre", mitre_limit=8) for p in strokes]).intersection(BAND)


def letter(ch, w=WEIGHT, inside=None):
    """A capital drawn with one width `w`. `inside` is another shape for the inner space of O, standing on y = 0."""
    h, r, x = w / 2, (CAP - w) / 2, 80
    stem = [(x, -40), (x, 740)]
    if ch == "O":   # a true circle, a little over the lines as round letters must be
        hole = Point(350, 350).buffer(356 - w, 64) if inside is None else affinity.translate(inside, 350, w - 6)
        return Point(350, 350).buffer(356, 64).difference(hole)
    if ch == "A":
        return thin(w, [(20, -40), (320, 740), (620, -40)], [(150, 215), (490, 215)])
    if ch == "T":
        return thin(w, [(280, -40), (280, CAP)], [(0, CAP - h), (560, CAP - h)])
    if ch == "H":
        return thin(w, stem, [(520, -40), (520, 740)], [(x, 362), (520, 362)])
    if ch == "L":
        return thin(w, stem, [(x, h), (410, h)])
    if ch == "D":
        return thin(w, stem, [(x, CAP - h), (250, CAP - h)] + arc(250, 350, r, r, 90, -90, 56) + [(x, h)])
    r1 = r * 0.46   # B: the upper bowl is the smaller one
    r2 = r - r1
    mid = h + 2 * r2
    return thin(w, stem, [(x, CAP - h), (x + 105, CAP - h)] + arc(x + 105, CAP - h - r1, r1, r1, 90, -90) + [(x, mid)],
                [(x, mid), (x + 125, mid)] + arc(x + 125, h + r2, r2, r2, 90, -90) + [(x, h)])


def drop_o(w=WEIGHT):
    """An O whose inside is a slim drop. Its point reaches a little into the ring, so it is sharp; the ring stays whole."""
    r = 356 - w
    return letter("O", w, drop(2 * r + 0.3 * w, 1.42 * r))


# ---- spacing: the same white between every two letters ------------------------------------------------------------

def edge(g, right, deep=75, rows=28):
    """How far the letter stands back from its own side, row by row. Deeper than `deep` doesn't count as room."""
    x0, _, x1, _ = g.bounds
    out = []
    for i in range(rows):
        cut = g.intersection(box(x0 - 1, CAP * i / rows, x1 + 1, CAP * (i + 1) / rows))
        out.append(None if cut.is_empty else min(deep, x1 - cut.bounds[2] if right else cut.bounds[0] - x0))
    return out


def set_line(glyphs, white=WHITE):
    """Letters side by side so that the mean white between neighbours is `white`."""
    placed = []
    for g in glyphs:
        if placed:
            prev = placed[-1]
            pairs = [(a, b) for a, b in zip(edge(prev, True), edge(g, False)) if a is not None and b is not None]
            g = affinity.translate(g, prev.bounds[2] + white - sum(a + b for a, b in pairs) / len(pairs) - g.bounds[0])
        else:
            g = affinity.translate(g, -g.bounds[0])
        placed.append(g)
    assert all(a.distance(b) > white / 3 for a, b in zip(placed, placed[1:])), "letters too close"
    return placed


def lettering(oath):
    """The name in one line and in two, with the same spaces in both. The drop is in the middle letter of BLOOD."""
    shapes = {c: letter(c) for c in "OATHBLD"}
    top, low = [shapes[c] for c in "OATH"], [shapes[c] for c in "BL"] + [drop_o(), shapes["O"], shapes["D"]]
    two = above([(g, oath) for g in set_line(top)], [(g, RED) for g in set_line(low)], WHITE)
    return {"line": list(zip(set_line(top + low), [oath] * 4 + [RED] * 5)), "stacked": two}


def icon():
    """OB on the dark square that a taskbar needs: a pale O with the drop as its inside, and a red B."""
    o, b = set_line([drop_o(), letter("B")], 130)   # closer than in the name, to be larger
    piece = [(o, PALE), (b, RED)]
    x0, y0, x1, y1 = bounds(piece)
    k = 840 / (x1 - x0)
    square = box(0, 0, 1000, 1000).buffer(-150).buffer(150)
    return [(square, DARK)] + move(piece, 500 - (x0 + x1) / 2 * k, 500 - (y0 + y1) / 2 * k, k)


def contrast(a, b):
    def lum(c):
        v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(k * (x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for k, x in zip((0.2126, 0.7152, 0.0722), v))
    hi, lo = max(lum(a), lum(b)), min(lum(a), lum(b))
    return (hi + 0.05) / (lo + 0.05)


# ---- the title picture: stone and wax, as art/interface.py makes the buttons ----------------------------------------

GRAIN = 3     # pixels to a unit of the game's screen, as in sheet.png
WIDE = 340    # units: as wide as the buttons of the title screen
RIM = 8       # units of room for the shadow


def raster(g, x0, y1, u, w, h):
    """A shape as a grid of 0 to 1, `u` pixels to one of its units."""
    import numpy as np
    from PIL import Image, ImageDraw
    im = Image.new("L", (w * 2, h * 2), 0)
    d = ImageDraw.Draw(im)
    for p in getattr(g, "geoms", [g]):
        for n, ring in enumerate([p.exterior, *p.interiors]):
            d.polygon([((x - x0) * u * 2, (y1 - y) * u * 2) for x, y in ring.coords], fill=0 if n else 255)
    return np.asarray(im.resize((w, h), Image.BOX)) / 255.0


def carved(piece, file):
    """OATH of pale stone like the bone slab, BLOOD of red wax like the Play button, standing out of the wall with
    the light from the upper left. Returns the size of the picture in units."""
    import numpy as np
    from scipy import ndimage
    from interface import BLOOD, light, noise, picture, rgb, smooth, stone_colour, stone_relief
    x0, y0, x1, y1 = bounds(piece)
    u = WIDE * GRAIN / (x1 - x0)
    tall = math.ceil((y1 - y0) * u / GRAIN) + 2 * RIM
    w, h = (WIDE + 2 * RIM) * GRAIN, tall * GRAIN
    grid = lambda red: raster(unary_union([g for g, c in piece if (c == RED) == red]), x0 - RIM * GRAIN / u, y1 + RIM * GRAIN / u, u, w, h)
    wobble = ndimage.gaussian_filter(np.random.default_rng(5).normal(0, 1, (h, w)), 12)
    depth = lambda m: ndimage.distance_transform_edt(m > 0.5) - ndimage.distance_transform_edt(m <= 0.5) + wobble / wobble.std() * 0.8
    # Stone: plate(0xBDAA82, raised=0.9, rough=0.3), with a narrower edge because a stroke is narrower than a button.
    d = depth(grid(False))
    height = smooth(0.5, 9, d) * 8 + stone_relief(h, w, 15, 0.3) * smooth(2, 10, d)
    stone = light(height, stone_colour(h, w, 15, 0xBDAA82), ambient=0.5) * (0.25 + 0.75 * smooth(0, 4.5, d))[..., None]
    a_stone = smooth(-0.5, 1.5, d)
    # Wax: wax_plate(BLOOD, bright=1.2).
    d = depth(grid(True))
    lip = np.exp(-((d - 8) / 5.5) ** 2) * 1.2
    soft = noise(h, w, 3.4, 22) * 1.1 + noise(h, w, 2.0, 23) * 0.35
    colour = np.clip(rgb(BLOOD) * 0.72 * 1.2 * (1 + 0.07 * noise(h, w, 2.6, 24)[..., None]), 0, 1)
    wax = light(ndimage.gaussian_filter(lip + smooth(-2, 9, d) * 8 + soft, 1.4), colour, gloss=0.28, power=40, ambient=0.5)
    a_wax = smooth(-0.5, 1.5, d)
    a = np.maximum(a_stone, a_wax)
    shade = ndimage.gaussian_filter(ndimage.shift(a, (7, 4)), 4) * 0.7   # what they throw on the wall, away from the light
    alpha = a + (1 - a) * shade
    picture((stone * a_stone[..., None] + wax * a_wax[..., None]) / np.maximum(alpha, 1e-6)[..., None], alpha).save(file)
    return WIDE + 2 * RIM, tall


# ---- files --------------------------------------------------------------------------------------------------------

def path(g, top):
    out = []
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior, *p.interiors]:
            out.append("M" + " ".join(f"{x:.1f},{top - y:.1f}" for x, y in list(ring.simplify(0.25).coords)[:-1]) + "Z")
    return "".join(out)


def svg(piece, file):
    x0, y0, x1, y1 = bounds(piece)
    body = "".join(f'<path fill="{c}" fill-rule="evenodd" d="{path(affinity.translate(g, -x0, -y0), y1 - y0)}"/>' for g, c in piece)
    with open(file, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1 - x0:.1f} {y1 - y0:.1f}">{body}</svg>\n')


def png(source, file, width):
    subprocess.run(["nice", "-n", "19", "inkscape", source, "--export-type=png", f"--export-filename={file}", f"--export-width={width}"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, "DISPLAY": ""})


def fit(im, w, h):
    from PIL import Image
    k = min(w / im.width, h / im.height)
    return im.resize((max(round(im.width * k), 1), max(round(im.height * k), 1)), Image.LANCZOS)


def sheet(out):
    """Everything on one page: the name on dark and on light, the icon at every size, and the title screens if they are there."""
    from PIL import Image, ImageDraw, ImageFont
    tiny = ImageFont.truetype(f"{ROOT}/data/font/IBMPlexSansCondensed-Medium.ttf", 18)
    half = 1000
    shots = [f"{out}/title-{s}.png" for s in ("1280x720", "1920x1080", "3440x1440") if os.path.exists(f"{out}/title-{s}.png")]
    im = Image.new("RGBA", (2 * half, 300 + 330 + (460 if shots else 0)), (58, 58, 62, 255))
    d = ImageDraw.Draw(im)
    for side, (name, back, ink) in enumerate((("dark", (13, 17, 23), (150, 158, 168)), ("light", (255, 255, 255), (90, 96, 104)))):
        x = side * half
        d.rectangle([x + 4, 4, x + half - 5, 295], fill=back)
        d.rectangle([x + 4, 304, x + half - 5, 625], fill=back)
        line = fit(Image.open(f"{out}/oathblood-line-on-{name}.png"), 580, 90)
        im.alpha_composite(line, (x + 40, 150 - line.height // 2))
        two = fit(Image.open(f"{out}/oathblood-stacked-on-{name}.png"), 300, 230)
        im.alpha_composite(two, (x + 660, 150 - two.height // 2))
        at = x + 24
        for size, zoom in ((256, 1), (128, 1), (48, 1), (32, 1), (16, 1), (48, 3), (32, 4), (16, 6)):
            pic = Image.open(f"{out}/icon-{size}.png").convert("RGBA").resize((size * zoom, size * zoom), Image.NEAREST)
            im.alpha_composite(pic, (at, 450 - pic.height // 2))
            d.text((at + pic.width // 2, 602), f"{size}" + (f" x{zoom}" if zoom > 1 else ""), font=tiny, fill=ink, anchor="mm")
            at += pic.width + 12
    at = 4
    for shot in shots:   # the same corner of each screen
        pic = Image.open(shot).convert("RGBA")
        k = pic.height / 720
        pic = fit(pic.crop((0, 0, round(470 * k), round(330 * k))), 660, 448)
        im.alpha_composite(pic, (at, 634))
        d.text((at + 8, 640), os.path.basename(shot)[6:-4], font=tiny, fill=(240, 240, 240))
        at += pic.width + 6
    im.convert("RGB").save(f"{out}/sheet-final.png")


if __name__ == "__main__":
    from PIL import Image
    out = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/.cache/blood-game/night/logo")
    os.makedirs(out, exist_ok=True)
    assert contrast(DEEP, "#ffffff") >= 4.5 and contrast(PALE, "#0d1117") >= 4.5, "OATH is too faint"
    for name, oath in (("dark", PALE), ("light", DEEP)):
        for kind, piece in lettering(oath).items():
            svg(piece, f"{HERE}/oathblood-{kind}-on-{name}.svg")
            png(f"{HERE}/oathblood-{kind}-on-{name}.svg", f"{out}/oathblood-{kind}-on-{name}.png", 2400)
        shutil.copy(f"{HERE}/oathblood-line-on-{name}.svg", f"{ROOT}/docs/logo-on-{name}.svg")
    print("title.png in units:", *carved(lettering(PALE)["stacked"], f"{ROOT}/data/art/interface/title.png"))
    svg(icon(), f"{HERE}/icon.svg")
    sizes = (1024, 256, 128, 48, 32, 16)
    for size in sizes:
        png(f"{HERE}/icon.svg", f"{out}/icon-{size}.png", size)
    shutil.copy(f"{out}/icon-1024.png", f"{ROOT}/data/art/interface/icon.png")
    small = [Image.open(f"{out}/icon-{size}.png") for size in sizes[1:]]   # an .ico holds 256 at most
    small[0].save(f"{ROOT}/game/blood.ico", sizes=[(i.width, i.height) for i in small], append_images=small[1:])
    sheet(out)
