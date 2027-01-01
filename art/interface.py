"""The materials of the menus: stone, wax, parchment, seals and icons, lit like real relief.

    python3 art/interface.py            everything
    python3 art/interface.py backdrop   one of: sheet seals slate vellum backdrop

Writes data/art/interface/. `sheet.png` is 2048 wide; `game/look.blood` knows where each piece is in it.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from marks import ICONS, MARKS, Pen, curve, drawn

OUT = "data/art/interface"
#          humans    wood-elves orcs     dwarves   water-e.  mountain  ryole     beasts    tidefolk  gnawers   saurians  hive
WAX = [0x35619F, 0x4F7D38, 0x9A3626, 0x5D6874, 0x2B8C86, 0xC2CEDA, 0xD5CBAE, 0x6A55A5, 0x1F5D7E, 0x75604C, 0x8F9C2E, 0xC47A1C, 0x7D9270, 0x8C1C46, 0xA8643E, 0xB05A84, 0xB8963A, 0x3A97D4]
BLOOD = 0x9C1C18


def rgb(h):
    return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], float) / 255


def noise(h, w, slope=2.0, seed=1, stretch=1.0, turn=0.0):
    """Clouds that repeat at the edges, with a middle of 0 and a spread of 1. `stretch` draws them out along `turn`."""
    rng = np.random.default_rng(seed)
    fy, fx = np.fft.fftfreq(h)[:, None] * max(h, w), np.fft.rfftfreq(w)[None, :] * max(h, w)
    c, s = math.cos(turn), math.sin(turn)
    f = np.hypot((fx * c + fy * s) * stretch, (-fx * s + fy * c) / stretch)
    f[0, 0] = 1e9
    wave = np.fft.irfft2(f ** (-slope / 2) * np.exp(2j * np.pi * rng.random(f.shape)), (h, w))
    return (wave - wave.mean()) / wave.std()


def light(height, colour, sun=(-0.55, -0.75, 0.6), ambient=0.42, gloss=0.0, power=24, warm=(1.06, 1.0, 0.9), wrap=False):
    """A relief in pixels lit from the upper left. Hollows are darker."""
    mode = "wrap" if wrap else "nearest"
    gy, gx = np.gradient(np.pad(height, 1, mode="wrap" if wrap else "edge"))
    gx, gy = gx[1:-1, 1:-1], gy[1:-1, 1:-1]
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    sun = np.array(sun) / np.linalg.norm(sun)
    lit = np.clip((-gx * sun[0] - gy * sun[1] + sun[2]) * n, 0, None)
    hollow = ndimage.gaussian_filter(height, 7, mode=mode) - height
    shade = 1 - np.clip(hollow * 0.09, -0.12, 0.55)
    out = colour * (ambient + (1.25 - ambient) * lit[..., None] / sun[2] * np.array(warm) * 0.8) * shade[..., None]
    if gloss:
        half = sun + np.array([0, 0, 1])
        half /= np.linalg.norm(half)
        out = out + gloss * np.clip((-gx * half[0] - gy * half[1] + half[2]) * n, 0, 1)[..., None] ** power
    return np.clip(out, 0, 1)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def picture(colour, alpha=None):
    a = np.ones(colour.shape[:2]) if alpha is None else alpha
    return Image.fromarray((np.clip(np.dstack([colour, a]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def white(mask):
    """A mask as a white picture that takes any colour in the game."""
    return Image.merge("RGBA", [Image.new("L", mask.size, 255)] * 3 + [mask])


def box_distance(h, w, r):
    """How deep each pixel lies inside a rectangle with cut corners."""
    y, x = np.mgrid[0:h, 0:w] + 0.5
    dx, dy = np.minimum(x, w - x), np.minimum(y, h - y)
    return np.minimum(np.minimum(dx, dy), (dx + dy - r) / math.sqrt(2))


# ---- Stone and parchment ----

def stone_relief(h, w, seed, rough=1.0):
    """Cut stone: soft waves, slanted chisel strokes and pits."""
    chisel = noise(h, w, 2.3, seed + 1, 2.0, math.radians(-32))
    pits = np.clip(noise(h, w, 1.7, seed + 2) - 1.7, 0, None)
    return rough * (noise(h, w, 3.2, seed) * 3.0 + chisel * 1.0 - pits * 2.2 + noise(h, w, 1.5, seed + 3) * 0.28)


def stone_colour(h, w, seed, base):
    spots = noise(h, w, 2.4, seed + 9)[..., None]
    warm = noise(h, w, 2.8, seed + 10)[..., None]
    return np.clip(rgb(base) * (1 + 0.09 * spots) + warm * np.array([0.010, 0.002, -0.008]), 0, 1)


def slate():
    n = 1024
    out = light(stone_relief(n, n, 5, 0.42), stone_colour(n, n, 5, 0x34302C), ambient=0.6, wrap=True)
    return picture(out).convert("RGB")


def vellum():
    n = 1024
    stain = noise(n, n, 3.0, 31)
    fibre = noise(n, n, 1.0, 32, 5, 0.3)
    colour = rgb(0xB39C70) * (1 + 0.05 * stain[..., None] + 0.02 * fibre[..., None])
    colour = colour - np.clip(noise(n, n, 2.6, 33) - 1.1, 0, None)[..., None] * np.array([0.05, 0.07, 0.09])
    return picture(light(noise(n, n, 2.6, 34) * 0.45, np.clip(colour, 0, 1), ambient=0.7, wrap=True)).convert("RGB")


# ---- Buttons ----

PLATE_W, PLATE_H = 1200, 120


def plate(base, seed, raised=1.0, bright=1.0, gloss=0.0, rough=0.5, rim=None):
    """A slab with a chiselled edge, 400 by 40 units at 3 pixels each. The game cuts it to length."""
    h, w = PLATE_H, PLATE_W
    d = box_distance(h, w, 13)
    d = d + ndimage.gaussian_filter1d(np.random.default_rng(seed).normal(0, 9, (h, w)), 14, axis=1) * 0.35
    relief = stone_relief(h, w, seed, rough) * smooth(3, 16, d)
    bevel = smooth(1, 13, d) * 11 * raised
    colour = stone_colour(h, w, seed, base) * bright
    y = np.linspace(1.07, 0.93, h)[:, None, None]
    if raised < 0:
        y = 2 - y
    if rim is not None:
        line = smooth(13, 15, d) * (1 - smooth(19, 21, d))
        colour = colour * (1 - line[..., None]) + rgb(rim) * line[..., None]
        bevel = bevel - line * 1.5
    out = light(bevel + relief, np.clip(colour * y, 0, 1), gloss=gloss, ambient=0.5)
    edge = smooth(-0.5, 1.5, d)
    dark = smooth(0, 4.5, d)[..., None]
    return picture(out * (0.25 + 0.75 * dark), edge)


def wax_plate(base, seed, raised=1.0, bright=1.0):
    """A bar of sealing wax with a soft, uneven rim."""
    h, w = PLATE_H, PLATE_W
    d = box_distance(h, w, 26) - 3
    wobble = ndimage.gaussian_filter(np.random.default_rng(seed).normal(0, 1, (h, w)), 16)
    d = d + wobble / wobble.std() * 2.2
    lip = np.exp(-((d - 12) / 7.5) ** 2) * 7 * raised
    body = smooth(-2, 12, d) * 9 * raised
    soft = noise(h, w, 3.4, seed + 1) * 1.1 + noise(h, w, 2.0, seed + 2) * 0.35
    colour = np.clip(rgb(base) * 0.72 * bright * (1 + 0.07 * noise(h, w, 2.6, seed + 3)[..., None]), 0, 1)
    out = light(ndimage.gaussian_filter(lip + body + soft, 1.4), colour, gloss=0.28, power=40, ambient=0.5)
    return picture(out, smooth(-0.5, 1.5, d))


HALO = 24


def halo(wax):
    """The light around a wax bar that asks to be pressed: the shape of the wax itself, wider and soft, with room around it."""
    shape = np.pad(np.asarray(wax)[..., 3] / 255, HALO)
    wide = ndimage.maximum_filter(shape, footprint=np.hypot(*np.mgrid[-8:9, -8:9]) <= 8.5)
    return picture(np.ones((*shape.shape, 3)) * rgb(0xF0C45A), np.clip(ndimage.gaussian_filter(wide, 6) * 1.15, 0, 1))


def ribbon(w, h, seed, torn=False):
    """The banner behind the result of a match: a heavy woven cloth whose ends fold behind it. Whole, it is in greys to
    multiply with a colour, and its gold hem comes as a second picture. Torn, it has its own dark colour and no gold."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w] + 0.5
    u = x / w
    drop, inner, outer = h / 6, w / 9, w / 6
    line = lambda size, k: ndimage.gaussian_filter1d(np.random.default_rng(seed + k).normal(0, 1, w + 400), size)[200:-200] * math.sqrt(size) * 1.9
    sag = 7 * np.sin(u * math.tau * 1.15 + 0.5) + 4 * np.sin(u * math.tau * 2.6 + 1.9)
    top, low = 15 + sag, h - drop - 15 + sag * 0.8 + 5 * np.sin(u * math.tau * 1.9)
    fray = (line(2, 1) * 1.3 + line(9, 2) * 2.2) if torn else line(3, 1) * 0.5
    top, low = top + np.abs(fray) * 0.7, low - np.abs(fray[::-1]) * (1.6 if torn else 1)
    left, right = inner + 3 * np.sin(y / 31), w - inner + 3 * np.sin(y / 37 + 2)
    tail_top, tail_low = top + drop - 4, low + drop - 4
    notch = lambda q: q - w / 26 * (1 - np.abs((y - (tail_top + tail_low) / 2) / ((tail_low - tail_top) / 2)))
    if torn:
        # Long rents from below, a few from above, and the ends in rags.
        for at, deep, wide, lean in [(0.17, 92, 15, 0.25), (0.262, 165, 20, -0.16), (0.395, 74, 13, 0.3), (0.60, 118, 17, 0.2), (0.735, 205, 22, 0.13), (0.815, 84, 14, -0.3)]:
            off = np.abs(x - at * w - lean * (low - y) - 5 * np.sin(y / 19 + at * 40))
            low = np.where(off < wide, np.minimum(low, low - deep * np.clip(1 - off / wide, 0, 1) ** 0.6), low)
        for at, deep, wide in [(0.335, 42, 11), (0.68, 60, 13)]:
            off = np.abs(x - at * w - 4 * np.sin(y / 13))
            top = np.where(off < wide, top + deep * np.clip(1 - off / wide, 0, 1) ** 0.7, top)
        rag = np.abs(ndimage.gaussian_filter1d(rng.normal(0, 1, h + 200), 5)[100:-100])[:, None] * 130
        side = lambda q: q - w / 26 * 0.7 - rag
    else:
        side = notch
    body = np.minimum(np.minimum(y - top, low - y), np.minimum(x - left, right - x))
    tails = [np.minimum(np.minimum(y - tail_top, tail_low - y), np.minimum(side(q), outer - q)) for q in (x, w - x)]
    # The piece between tail and banner that one sees from behind.
    folds = [np.minimum(np.minimum(q - inner, outer - q), np.minimum(y - low + 6, tail_low - (outer - q) / (outer - inner) * drop - y)) for q in (x, w - x)]
    if torn:
        holes = noise(h, w, 2.6, seed + 5) * 9 + 20 + 60 * np.clip(np.abs(y - h * 0.42) / h - 0.20, 0, 1)
        body = np.minimum(body, np.where(np.hypot((u - 0.215) * 9, (y / h - 0.36) * 2.6) < 1, holes - 9, 99))
    drift = ndimage.gaussian_filter(noise(h, w, 3.6, seed + 6), 6) * 26
    weave = np.sin(x * math.tau / 5) * np.sin(y * math.tau / 5) * 0.20 + noise(h, w, 0.9, seed + 7, 2.2) * 0.16
    ends = np.clip((np.abs(u - 0.5) - 0.16) / 0.24, 0, 1) ** 1.3
    hang = np.sin((x + drift + (y - h / 2) * 0.22 * np.sign(u - 0.5)) / w * math.tau * 15) * 8.5 * ends + np.sin((x + 1.6 * drift) / w * math.tau * 6.3 + 1) * 5.5
    hang = hang * (0.55 + 0.6 * y / h) + noise(h, w, 3.0, seed + 8, 1.6, 1.2) * (3.2 if torn else 1.8)
    deep = np.sin((x + 1.3 * drift) / w * math.tau * 25 + 0.6) * 7 + hang * 0.4
    if torn:
        stain = np.clip(noise(h, w, 2.7, seed + 9) * 0.5 + 0.35 + 0.5 * y / h, 0, 1)[..., None]
        base = rgb(0x4A3A37) * (1 - stain) + rgb(0x241B1B) * stain
        blood = smooth(0.9, 1.7, noise(h, w, 2.9, seed + 10))[..., None] * 0.55
        base = base * (1 - blood) + rgb(0x4E1512) * blood
    else:
        base = np.ones((h, w, 3)) * 0.74 * (1 + 0.05 * noise(h, w, 2.4, seed + 9))[..., None]
    out = np.zeros((h, w, 4))

    def lay(shape, relief, tone, dark=None):
        """One piece of cloth over what is there, with a thick rolled edge."""
        cover = smooth(-0.9, 0.9, shape)
        edge = 1 - np.exp(-np.clip(shape, 0, None) / 5)
        lit = light(relief + edge * 5 + weave, base, ambient=0.34, warm=(1, 1, 1)) * tone * (0.55 + 0.45 * smooth(0, 7, shape))[..., None]
        if dark is not None:
            lit = lit * (1 - dark[..., None])
        out[..., :3] = out[..., :3] * (1 - cover[..., None]) + lit * cover[..., None]
        out[..., 3] = np.maximum(out[..., 3], cover)

    # The banner throws its shadow on the ends behind it.
    near = 0.62 * (1 - smooth(0, 46, np.minimum(np.abs(x - left), np.abs(x - right))))
    for shape in tails:
        lay(shape, deep, 0.70, near)
    for shape in folds:
        lay(shape, deep * 0.3, 0.34)
    lay(body, hang, 1.12)
    cloth_of = picture(out[..., :3], out[..., 3])
    if torn:
        return cloth_of
    # Two braids of gold thread along the banner, which follow its waves and its folds.
    braid = np.zeros((h, w))
    for d, thick in ((y - top - 17, 4.6), (y - top - 27, 1.3), (low - y - 17, 4.6), (low - y - 27, 1.3)):
        braid = np.maximum(braid, smooth(-0.8, 0.8, thick - np.abs(d)))
    braid = braid * smooth(4, 7, np.minimum(x - left, right - x))
    twist = np.sin((x + 1.2 * y) * math.tau / 9) * 1.1
    gold = light(hang + ndimage.gaussian_filter(braid, 1.3) * 5 + twist, np.ones((h, w, 3)) * rgb(0xD9A544), ambient=0.34, gloss=0.35, power=18)
    return cloth_of, picture(gold, braid)


# ---- Frames ----

FRAME = 360


def stone_frame(line, seed):
    """The edge of a panel: a chiselled border with a coloured groove, and nothing inside."""
    n = FRAME
    d = box_distance(n, n, 22)
    d = d + ndimage.gaussian_filter(np.random.default_rng(seed).normal(0, 16, (n, n)), 5) * 0.5
    height = smooth(0, 9, d) * 9 - smooth(20, 27, d) * 10 + stone_relief(n, n, seed, 0.45)
    groove = smooth(10, 12, d) * (1 - smooth(15, 17, d))
    colour = stone_colour(n, n, seed, 0x57504A)
    colour = colour * (1 - groove[..., None]) + rgb(line) * groove[..., None]
    out = light(height - groove * 2.5, colour, ambient=0.5)
    alpha = smooth(-0.5, 1.5, d) * (1 - smooth(23, 27, d))
    # The border throws a shadow on what lies inside.
    shadow = (1 - smooth(24, 58, d)) * smooth(22, 26, d) * 0.5
    total = alpha + shadow * (1 - alpha)
    return picture(out * (alpha / np.maximum(total, 1e-6))[..., None], total)


def torn_frame(seed):
    """The ragged burnt edge of a sheet of parchment. It fades out towards the inside."""
    n = FRAME
    rag = noise(n, n, 1.7, seed) * 3.2 + noise(n, n, 2.8, seed + 1) * 2.4
    d = box_distance(n, n, 18) - 10 + rag
    skin = smooth(-0.7, 0.9, d)
    burn = np.clip(1 - d / 46, 0, 1) ** 2.4
    colour = rgb(0xCDB889) * (1 - burn[..., None]) + rgb(0x3E2614) * burn[..., None]
    alpha = skin * (1 - smooth(46, 88, d))
    return picture(colour, alpha)


def card_frame(seed):
    """The edge of a card, pale, so it takes any colour."""
    n = FRAME
    d = box_distance(n, n, 20)
    d = d + ndimage.gaussian_filter(np.random.default_rng(seed).normal(0, 9, (n, n)), 5) * 0.5
    height = smooth(0, 6, d) * 7 - smooth(12, 18, d) * 8 + stone_relief(n, n, seed, 0.25)
    out = light(height, stone_colour(n, n, seed, 0xB9B0A4), ambient=0.5)
    alpha = smooth(-0.5, 1.5, d) * (1 - smooth(15, 18, d))
    shadow = (1 - smooth(16, 34, d)) * smooth(14, 17, d) * 0.55
    total = alpha + shadow * (1 - alpha)
    return picture(out * (alpha / np.maximum(total, 1e-6))[..., None], total)


def gold_frame(seed):
    """A thin bright edge for what the mouse is over, or what is chosen."""
    n = FRAME
    d = box_distance(n, n, 22)
    ring = smooth(2, 4, d) * (1 - smooth(10, 12, d))
    out = light(ndimage.gaussian_filter(ring * 8, 1.2), np.ones((n, n, 3)) * rgb(0xE0A94A), gloss=0.4, ambient=0.5)
    glow = (1 - smooth(8, 44, d)) * smooth(0, 4, d) * 0.45
    total = np.clip(ring + glow * (1 - ring), 0, 1)
    return picture(out * ring[..., None] + rgb(0xE0A94A) * (1 - ring[..., None]), total)


# ---- Cloth ----

def cloth(w, h, seed):
    """Folds of a hanging flag as shades of grey, to multiply with a colour."""
    y, x = np.mgrid[0:h, 0:w]
    drift = ndimage.gaussian_filter(noise(h, w, 4.0, seed), 9) * 9
    folds = np.sin((x + drift + y * 0.10) / w * math.tau * 2.6) * 9 + np.sin((x + drift * 1.4) / w * math.tau * 5.3 + 1) * 2.4
    weave = ((x + y) % 2) * 0.10
    return light(folds * (0.55 + 0.45 * y / h) + weave, np.ones((h, w, 3)) * 0.8, ambient=0.5)


def divisions(w, h):
    """How a flag can be divided, as in heraldry."""
    out = []
    for shape in ["pale", "bend", "chevron", "quarter", "bars", "saltire", "pile", "border"]:
        im = Image.new("L", (w * 4, h * 4), 0)
        d = ImageDraw.Draw(im)
        W, H = w * 4, h * 4
        if shape == "pale":
            d.rectangle([W * 0.32, 0, W * 0.68, H], fill=255)
        elif shape == "bend":
            d.polygon([(0, H * 0.62), (W * 0.62, 0), (W, 0), (W, H * 0.38), (W * 0.38, H), (0, H)], fill=255)
        elif shape == "chevron":
            d.polygon([(0, H * 0.86), (W / 2, H * 0.28), (W, H * 0.86), (W, H * 1.36), (W / 2, H * 0.78), (0, H * 1.36)], fill=255)
        elif shape == "quarter":
            d.rectangle([0, 0, W / 2, H / 2], fill=255)
            d.rectangle([W / 2, H / 2, W, H], fill=255)
        elif shape == "bars":
            for i in (0, 2, 4):
                d.rectangle([0, H * i / 5, W, H * (i + 1) / 5], fill=255)
        elif shape == "saltire":
            d.line([(0, 0), (W, H)], fill=255, width=int(W * 0.17))
            d.line([(0, H), (W, 0)], fill=255, width=int(W * 0.17))
        elif shape == "pile":
            d.polygon([(W * 0.08, 0), (W * 0.92, 0), (W / 2, H * 0.98)], fill=255)
        else:
            d.rectangle([0, 0, W, H], fill=255)
            d.rectangle([W * 0.11, H * 0.13, W * 0.89, H * 0.87], fill=0)
        out.append(im.resize((w, h), Image.LANCZOS))
    return out


# ---- Map symbols ----

def symbols(size):
    """What stands on an old map, in ink with a little wash. Tiles meet, so walls and water run on."""
    ink, wash = (62, 40, 24, 255), {}
    s = size * 6
    k = s / 100

    def new():
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def P(points):
        return [(x * k, y * k) for x, y in points]

    def shape(d, points, fill, w=5):
        d.polygon(P(points), fill=fill)
        d.line(P(points + [points[0], points[1]]), fill=ink, width=int(w * k), joint="curve")

    out = []
    rng = np.random.default_rng(4)
    for v in range(3):    # trees
        im, d = new()
        for x, y, r in [[(34, 46, 25), (66, 58, 25)], [(50, 48, 30)], [(30, 58, 21), (54, 38, 22), (74, 62, 20)]][v]:
            d.rectangle([(x - 3) * k, (y + r * 0.6) * k, (x + 3) * k, (y + r * 1.45) * k], fill=ink)
            blobs = [(x + r * 0.55 * math.cos(a), y + r * 0.5 * math.sin(a), r * 0.55) for a in np.linspace(0, math.tau, 7)[:-1] + rng.random()]
            for bx, by, br in blobs:
                d.ellipse([(bx - br - 3) * k, (by - br - 3) * k, (bx + br + 3) * k, (by + br + 3) * k], fill=ink)
            for bx, by, br in blobs + [(x, y, r * 0.7)]:
                d.ellipse([(bx - br) * k, (by - br) * k, (bx + br) * k, (by + br) * k], fill=(112, 128, 72, 255))
            d.arc([(x - r * 0.7) * k, (y - r * 0.5) * k, (x + r * 0.7) * k, (y + r * 0.8) * k], 10, 95, fill=ink, width=int(3 * k))
        out.append(im)
    for v in range(2):    # hills
        im, d = new()
        top = 30 if v == 0 else 38
        shape(d, [(4, 82)] + curve((4, 82), (30, top - 18), (56, 52)) + curve((56, 52), (76, 30 + v * 8), (96, 82)), (176, 142, 90, 255))
        for x in (36, 46, 74):
            d.line(P([(x, top + 14), (x + 7, 74)]), fill=ink, width=int(3 * k))
        out.append(im)
    im, d = new()    # deep water
    d.rectangle([0, 0, s, s], fill=(96, 128, 136, 255))
    for y in (30, 72):
        d.line(P([(x, y + 6 * math.sin(x / 100 * math.tau)) for x in range(8 + (y > 50) * 24, 62 + (y > 50) * 30, 3)]), fill=(52, 76, 88, 255), width=int(5 * k), joint="curve")
    out.append(im)
    im, d = new()    # ford
    d.rectangle([0, 0, s, s], fill=(150, 170, 160, 255))
    for x, y in ((24, 26), (62, 44), (32, 70), (80, 80)):
        d.ellipse([(x - 9) * k, (y - 6) * k, (x + 9) * k, (y + 6) * k], fill=(198, 184, 150, 255), outline=ink, width=int(3 * k))
    out.append(im)
    im, d = new()    # marsh
    d.rectangle([0, 0, s, s], fill=(150, 150, 104, 255))
    for x, y in ((26, 42), (68, 34), (46, 82), (84, 80)):
        for dx in (-9, 0, 9):
            d.line(P([(x + dx * 0.4, y), (x + dx, y - 22)]), fill=ink, width=int(4 * k))
        d.line(P([(x - 15, y + 2), (x + 15, y + 2)]), fill=(70, 96, 92, 255), width=int(4 * k))
    out.append(im)
    im, d = new()    # road
    d.rectangle([0, 0, s, s], fill=(196, 164, 112, 255))
    for x, y in ((20, 30), (60, 20), (78, 62), (34, 76)):
        d.ellipse([(x - 4) * k, (y - 3) * k, (x + 4) * k, (y + 3) * k], fill=(156, 122, 78, 255))
    out.append(im)
    im, d = new()    # bridge
    d.rectangle([0, 0, s, s], fill=(96, 128, 136, 255))
    d.rectangle(P([(0, 12), (100, 88)])[0] + P([(0, 12), (100, 88)])[1], fill=(164, 116, 66, 255))
    for x in range(0, 101, 20):
        d.line(P([(x, 12), (x, 88)]), fill=ink, width=int(4 * k))
    for y in (12, 88):
        d.line(P([(0, y), (100, y)]), fill=ink, width=int(7 * k))
    out.append(im)
    im, d = new()    # wall
    d.rectangle([0, 0, s, s], fill=(128, 116, 104, 255))
    for y in (0, 33, 66, 99):
        d.line(P([(0, y), (100, y)]), fill=ink, width=int(5 * k))
        for x in (25, 75) if y in (0, 66) else (0, 50, 100):
            d.line(P([(x, y), (x, y + 33)]), fill=ink, width=int(5 * k))
    out.append(im)
    im, d = new()    # low wall
    for x, y, w in ((4, 40, 30), (36, 36, 28), (66, 42, 30), (16, 60, 32), (52, 58, 34)):
        shape(d, [(x, y), (x + w, y - 3), (x + w - 1, y + 18), (x + 2, y + 19)], (164, 150, 130, 255), 4)
    out.append(im)
    im, d = new()    # rubble
    for x, y, r in ((28, 62, 17), (62, 70, 14), (50, 40, 13), (80, 48, 11), (18, 34, 9)):
        shape(d, [(x + r * math.cos(a), y + r * 0.8 * math.sin(a)) for a in np.linspace(0, math.tau, 6)[:-1] + x], (164, 150, 130, 255), 4)
    out.append(im)
    for floors in (1, 2, 3):    # buildings
        im, d = new()
        top = 62 - floors * 14
        shape(d, [(18, 92), (18, top), (82, top), (82, 92)], (206, 184, 146, 255))
        shape(d, [(8, top + 3), (50, top - 28), (92, top + 3)], (150, 52, 38, 255))
        for f in range(floors):
            for x in (32, 60):
                d.rectangle(P([(x, 74 - f * 17)])[0] + P([(x + 9, 84 - f * 17)])[0], fill=ink)
        out.append(im)
    im, d = new()    # shrine
    for a in range(0, 360, 30):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line(P([(50 + 38 * c, 50 + 38 * q), (50 + 49 * c, 50 + 49 * q)]), fill=(156, 28, 24, 255), width=int(5 * k))
    d.ellipse(P([(15, 15)])[0] + P([(85, 85)])[0], fill=(156, 28, 24, 255), outline=ink, width=int(5 * k))
    d.polygon(P([(50, 22), (66, 50), (50, 78), (34, 50)]), fill=(240, 224, 186, 255))
    out.append(im)
    im, d = new()    # stumps
    for x, y in ((26, 38), (66, 30), (46, 70), (80, 72)):
        shape(d, [(x - 9, y + 12), (x - 7, y - 8), (x + 7, y - 8), (x + 9, y + 12)], (150, 116, 78, 255), 4)
    out.append(im)
    im, d = new()    # the banner of a base, white where the side's colour goes
    d.line(P([(28, 96), (28, 6)]), fill=(255, 255, 255, 255), width=int(9 * k))
    d.polygon(P([(28, 8), (92, 28), (28, 52)]), fill=(255, 255, 255, 255))
    out.append(im)
    im, d = new()    # open ground, for the help pages: maps leave it empty
    d.rectangle([0, 0, s, s], fill=(168, 164, 104, 255))
    for x, y in ((28, 44), (70, 38), (48, 80)):
        for dx in (-10, 0, 10):
            d.line(P([(x + dx * 0.3, y), (x + dx, y - 18)]), fill=(84, 98, 48, 255), width=int(5 * k))
    out.append(im)
    im, d = new()    # rocks
    for points in ([(6, 86), (16, 44), (36, 30), (54, 52), (58, 86)], [(46, 90), (56, 58), (74, 48), (92, 66), (95, 90)]):
        shape(d, points, (158, 150, 138, 255))
    for x, y in ((34, 42), (74, 60)):
        d.line(P([(x, y), (x - 6, y + 20), (x + 2, y + 34)]), fill=ink, width=int(3 * k))
    out.append(im)
    im, d = new()    # hedge
    for pad, fill in ((4, ink), (0, (92, 112, 60, 255))):
        for x in range(0, 101, 20):
            r = 15 + (x // 20 % 2) * 3 + pad
            d.ellipse([(x - r) * k, (54 - r) * k, (x + r) * k, (54 + r) * k], fill=fill)
    for x in (10, 34, 58, 82):
        d.arc([(x - 7) * k, 46 * k, (x + 7) * k, 62 * k], 10, 110, fill=ink, width=int(3 * k))
    out.append(im)
    im, d = new()    # crops
    d.rectangle([0, 0, s, s], fill=(206, 176, 92, 255))
    for x in (14, 38, 62, 86):
        for y in (30, 62, 94):
            d.line(P([(x, y), (x, y - 24)]), fill=ink, width=int(3 * k))
            for dy in (22, 15):
                d.line(P([(x - 6, y - dy - 5), (x, y - dy), (x + 6, y - dy - 5)]), fill=ink, width=int(3 * k))
    out.append(im)
    im, d = new()    # crates
    for x, y, w in ((10, 40, 44), (52, 52, 36)):
        shape(d, [(x, y), (x + w, y), (x + w, y + w), (x, y + w)], (176, 134, 80, 255))
        d.line(P([(x, y), (x + w, y + w)]), fill=ink, width=int(4 * k))
        d.line(P([(x + w, y), (x, y + w)]), fill=ink, width=int(4 * k))
    out.append(im)
    im, d = new()    # trench
    d.rectangle(P([(0, 26)])[0] + P([(100, 76)])[0], fill=(104, 78, 54, 255))
    d.line(P([(x, 26 + (x // 10 % 2) * 6) for x in range(0, 101, 10)]), fill=ink, width=int(6 * k))
    d.line(P([(x, 74 + (x // 10 % 2) * 6) for x in range(0, 101, 10)]), fill=ink, width=int(6 * k))
    for x in (20, 50, 80):
        d.line(P([(x, 34), (x, 72)]), fill=ink, width=int(3 * k))
    out.append(im)
    return [im.resize((size, size), Image.LANCZOS) for im in out]


# ---- Badges and bars on the board ----

SIDES = [0x2F6FDC, 0xD02A2E, 0x46CCB4, 0xF09420, 0x8B5FB5]
BADGE, BAR = 96, (400, 64)


def disc_filter(a, r):
    return ndimage.maximum_filter(a, footprint=np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + 0.5)


def outlined(colour, alpha, grow, soft, dark, drop):
    """With a dark rim, so it stands out on snow and on dark ground alike, and a short shadow below."""
    fat = disc_filter(alpha, grow)
    under = np.clip(ndimage.gaussian_filter(np.roll(fat, drop, 0), soft) * dark, 0, 1)
    under = np.maximum(ndimage.gaussian_filter(fat, 1.5) * 0.92, under)
    total = alpha + under * (1 - alpha)
    return picture((colour * alpha[..., None] + rgb(0x0E0A08) * (under * (1 - alpha))[..., None]) / np.maximum(total, 1e-6)[..., None], total)


COLD = {0x2F6FDC: 0x5088E4, 0x8B5FB5: 0x9A70C4}  # the darkest wax would be black when it is cold


def badge(base, seed, cold):
    """A side's seal, bolder than the peoples' because it is drawn small. Cold wax is half as
    bright and dull, but for its edge."""
    n = BADGE * 4
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    a = np.arctan2(y, x)
    rng = np.random.default_rng(seed)
    d = 0.80 + sum(rng.uniform(0.010, 0.032) * np.sin(k * a + rng.uniform(0, 6.3)) for k in (2, 3, 4, 5, 7)) - np.hypot(x, y)
    height = np.exp(-((d - 0.11) / 0.07) ** 2) * 21 + smooth(-0.02, 0.1, d) * 14 - smooth(0.18, 0.25, d) * 11
    height = ndimage.gaussian_filter(height + noise(n, n, 3.2, seed) * 2.4, 2.5)
    colour = np.clip(rgb(COLD.get(base, base) if cold else base) * (0.44 if cold else 0.72) * (1 + 0.05 * noise(n, n, 2.6, seed + 3)[..., None]), 0, 1)
    if cold:
        edge = smooth(0.14, 0.08, d)[..., None]
        colour = colour * (1 - edge) + rgb(base) * 0.72 * edge
    out, alpha = light(height, colour, gloss=0 if cold else 0.2, power=20, ambient=0.46), smooth(-0.004, 0.01, d)
    return outlined(out, alpha, 9, 9, 0.75, 7).resize((BADGE, BADGE), Image.LANCZOS)


def collar():
    """The iron round the badge of a squad with a shield, held by four rivets."""
    n = BADGE * 4
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    d = 0.97 - np.hypot(x, y)
    rivet = 0.095 - np.min([np.hypot(x - 0.89 * u, y - 0.89 * v) for u, v in ((0.707, 0.707), (-0.707, 0.707), (0.707, -0.707), (-0.707, -0.707))], axis=0)
    ring = np.minimum(d - 0.02, 0.155 - d)
    height = np.sqrt(np.clip(ring, 0, None)) * 40 + np.sqrt(np.clip(rivet, 0, None)) * 50
    out = light(height, np.ones((n, n, 3)) * rgb(0x8CA3B4), gloss=0.2, ambient=0.6)
    return outlined(out, smooth(0, 0.02, np.maximum(ring, rivet)), 5, 4, 0.5, 3).resize((BADGE, BADGE), Image.LANCZOS)


def nail():
    """A small iron head for the sign of an effect."""
    n = BADGE * 4
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    d = 0.84 - np.hypot(x, y)
    height = smooth(0, 0.08, d) * 9 - smooth(0.15, 0.22, d) * 7 + noise(n, n, 2.2, 9) * 0.5
    out = light(height, np.ones((n, n, 3)) * (rgb(0x3A342F) + (rgb(0xB0A598) - rgb(0x3A342F)) * smooth(0.17, 0.11, d)[..., None]), gloss=0.2, ambient=0.55)
    return outlined(out, smooth(-0.004, 0.015, d), 8, 5, 0.6, 5).resize((BADGE, BADGE), Image.LANCZOS)


def trough(seed):
    """An empty bar: worn iron with round ends and a dark hollow."""
    w, h = BAR[0] * 4, BAR[1] * 4
    y, x = np.mgrid[0:h, 0:w] + 0.5
    d = h / 2 - 14 - np.hypot(x - np.clip(x, h / 2, w - h / 2), y - h / 2)
    height = smooth(0, 15, d) * 13 - smooth(21, 34, d) * 17 + noise(h, w, 2.2, seed) * 1.5 + noise(h, w, 1.5, seed + 1) * 0.35
    colour = np.clip(rgb(0x8A8178) * (1 + 0.12 * noise(h, w, 2.0, seed + 2)[..., None]), 0, 1)
    rust = np.clip(noise(h, w, 2.2, seed + 7) - 0.6, 0, 1)[..., None] * 0.5
    colour = colour * (1 - rust) + rgb(0x6A3A22) * rust
    hollow = smooth(24, 33, d)[..., None]
    out = light(height, colour * (1 - hollow) + rgb(0x1B1512) * hollow, gloss=0.18, ambient=0.55)
    out = out * (1 - 0.6 * np.exp(-((y - h * 0.3) / 18) ** 2)[..., None] * hollow)
    return outlined(out, smooth(-1, 2, d), 6, 5, 0.5, 5).resize(BAR, Image.LANCZOS)


def poured(seed):
    """The wax in a bar, in greys to multiply with a colour."""
    w, h = BAR[0] * 4, BAR[1] * 4
    u = (np.mgrid[0:h, 0:w][0] + 0.5) / h * 2 - 1
    height = np.sqrt(np.clip(1 - u * u, 0, 1)) * 70 + noise(h, w, 2.6, seed) * 9
    return picture(light(height, np.ones((h, w, 3)) * 1.02, gloss=0.08, power=20, ambient=0.5, warm=(1, 1, 1))).resize(BAR, Image.LANCZOS)


def hatched():
    """Slanting strokes over the wax that a blow will take."""
    w, h = BAR[0] * 4, BAR[1] * 4
    y, x = np.mgrid[0:h, 0:w] + 0.5
    strokes = smooth(0.05, 0.16, np.abs((x + y * 1.3) / 112 % 1 - 0.5) - 0.26)
    return white(Image.fromarray((strokes * 255).astype(np.uint8))).resize(BAR, Image.LANCZOS)


# ---- The sheet ----

def ribbons(out):
    """The banners behind a result in their places: the cloth, its gold, and the torn one."""
    whole, gold = ribbon(2048, 480, 91)
    for im, y in ((whole, 1984), (gold, 2640), (ribbon(2048, 480, 97, True), 3120)):
        out.paste(im, (0, y))


def sheet():
    out = Image.new("RGBA", (128 * len(MARKS), 3600), (255, 255, 255, 0))
    for i, (_, f) in enumerate(MARKS):
        out.paste(white(drawn(f, 112)), (i * 128 + 8, 8))
    for i, f in enumerate(ICONS):
        out.paste(white(drawn(f, 84)), (i % 21 * 96 + 6, 128 + i // 21 * 96 + 6))
    w, h = 240, 192
    for i, m in enumerate(divisions(w, h)):
        out.paste(white(m), (i * 256, 416))
    out.paste(picture(cloth(w, h, 7)), (0, 616))
    # A standard on the board: its cloth in the side's colour, then the pole.
    flag = np.zeros((h, 160))
    pen = Image.new("L", (640, h * 4), 0)
    ImageDraw.Draw(pen).polygon([(60, 40), (600, 40), (600, 660), (330, 560), (60, 660)], fill=255)
    flag = np.asarray(pen.resize((160, h), Image.LANCZOS)) / 255
    out.paste(picture(cloth(160, h, 8), flag), (256, 616))
    pole = Image.new("RGBA", (640, h * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(pole)
    d.rounded_rectangle([20, 24, 620, 52], 14, fill=(92, 66, 40, 255), outline=(38, 26, 16, 255), width=6)
    d.rectangle([318, 0, 342, 766], fill=(92, 66, 40, 0))
    for x in (20, 620):
        d.ellipse([x - 20, 16, x + 20, 60], fill=(196, 150, 72, 255), outline=(60, 40, 18, 255), width=5)
    out.paste(pole.resize((160, h), Image.LANCZOS), (432, 616))
    # Warm and cold badges, the collar over the nail, then an empty bar over what fills it.
    for i, side in enumerate(SIDES):
        for cold in (False, True):
            out.paste(badge(side, 130 + i, cold), (642 + i * 100, 618 + cold * 100))
    out.paste(collar(), (1142, 618))
    out.paste(nail(), (1142, 718))
    out.paste(trough(141), (1244, 618))
    out.paste(poured(151), (1244, 686))
    out.paste(hatched(), (1244, 752))
    stones = [
        plate(0x4A4540, 11), plate(0x5E5750, 11, bright=1.12, rim=0xC79A4B), plate(0x3A3632, 11, raised=-0.8), plate(0x2F2C2A, 11, raised=0.35, bright=0.9, rough=0.3),
        plate(0xBDAA82, 15, raised=0.9, rough=0.3),
        wax_plate(BLOOD, 21), wax_plate(BLOOD, 21, bright=1.25), wax_plate(BLOOD, 21, raised=-0.7, bright=0.85),
    ]
    for i, p in enumerate(stones):
        out.paste(p, (0, 824 + i * 128))
    ribbons(out)
    out.paste(halo(stones[5]), (0, 2468))
    out.paste(stone_frame(0x7E1E18, 51), (1216, 824))
    out.paste(torn_frame(41), (1592, 824))
    out.paste(gold_frame(61), (1216, 1200))
    out.paste(card_frame(71), (1592, 1200))
    for i, m in enumerate(symbols(56)):
        out.paste(m, (1216 + i % 12 * 64 + 4, 1580 + i // 12 * 64 + 4))
    return out


# ---- Seals ----

SEAL = 256


def seal_shape(n, seed):
    """How far inside a pressed blob of wax each pixel lies, as a share of its radius, and its relief."""
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    a, r = np.arctan2(y, x), np.hypot(x, y)
    rng = np.random.default_rng(seed)
    edge = 0.88 + sum(rng.uniform(0.006, 0.030) * np.sin(k * a + rng.uniform(0, 6.3)) for k in (2, 3, 4, 5, 7, 9))
    return edge - r, r


def seal(mark, base, seed, n=SEAL * 2):
    d, r = seal_shape(n, seed)
    k = n / 512
    lip = np.exp(-((d - 0.11) / 0.055) ** 2) * 17 * k
    body = smooth(-0.02, 0.09, d) * 18 * k
    dish = -smooth(0.17, 0.21, d) * 9 * k
    ring = np.exp(-((d - 0.27) / 0.011) ** 2) * 6 * k
    press = np.zeros((n, n))
    if mark is not None:
        m = int(n * 0.55)
        im = Image.new("L", (n, n), 0)
        im.paste(drawn(mark, m), ((n - m) // 2, (n - m) // 2 + int(n * 0.005)))
        hard = np.asarray(im) / 255.0
        press = ndimage.gaussian_filter(hard, 2.2 * k) * 13 * k + ndimage.gaussian_filter(hard, 0.8 * k) * 3 * k
    lumps = (noise(n, n, 3.2, seed + 1) * 1.6 + noise(n, n, 2.0, seed + 2) * 0.35) * k
    height = ndimage.gaussian_filter(lip + body + dish + ring + lumps, 1.5 * k) + press
    colour = np.clip(rgb(base) * 0.8 * (1 + 0.06 * noise(n, n, 2.6, seed + 3)[..., None]), 0, 1)
    if mark is not None:  # lighter than the wax around it, or nobody can read it in a small seal
        # Dark wax needs more of it than pale wax does.
        pale = float(np.clip(0.62 - 0.75 * (rgb(base) @ np.array([0.3, 0.59, 0.11])), 0.12, 0.5))
        on = ndimage.gaussian_filter(hard, 1.5 * k)[..., None]
        colour = np.clip(colour * (0.84 + 0.46 * on), 0, 1)
        colour = colour * (1 - pale * on) + rgb(0xF2E2C4) * pale * on
    out = light(height, colour, gloss=0.30, power=34, ambient=0.46)
    return out, smooth(-0.004, 0.006, d)


def crack(n):
    """1 left of a jagged line down the middle, 0 right of it."""
    rng = np.random.default_rng(12)
    ys = np.linspace(-0.05, 1.05, 15)
    xs = 0.5 + rng.uniform(-0.06, 0.06, 15) * np.where(np.arange(15) % 2, 1, -1) - (ys - 0.5) * 0.12
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    return np.clip((np.interp(y, ys, xs) - x) * n / 2 + 0.5, 0, 1)


def pact(p):
    """Every people: a drop for each, falling towards the one in the middle."""
    n = len(MARKS)
    for i in range(n):
        a = math.radians(i * 360 / n - 90)
        x, y, r = 50 + 43 * math.cos(a), 50 + 43 * math.sin(a), 4.6
        p.disc(x, y, r)
        p.poly([(x + r * math.sin(a), y - r * math.cos(a)), (50 + 32 * math.cos(a), 50 + 32 * math.sin(a)), (x - r * math.sin(a), y + r * math.cos(a))])
    p.poly(curve((50, 20), (69, 44), (69, 57)) + [(50 + 19 * math.cos(math.radians(a)), 57 + 19 * math.sin(math.radians(a))) for a in range(0, 181, 6)] + curve((31, 57), (31, 44), (50, 20)))


def seals():
    """Whole seals in the first three rows, then their left halves, then their right ones. The last is everyone's."""
    out = Image.new("RGBA", (SEAL * 7, SEAL * 9), (0, 0, 0, 0))
    left = crack(SEAL * 2)
    for i in range(len(MARKS) + 1):
        colour, alpha = seal(MARKS[i][1] if i < len(MARKS) else pact, WAX[i] if i < len(MARKS) else BLOOD, 70 + i)
        rim = 1 - 0.55 * np.exp(-((left - 0.5) * 2) ** 2 * 3)
        for part, cut in enumerate([1, left, 1 - left]):
            im = picture(colour if part == 0 else colour * rim[..., None], alpha * cut)
            out.paste(im.resize((SEAL, SEAL), Image.LANCZOS), (i % 7 * SEAL, (part * 3 + i // 7) * SEAL))
    return out


# ---- The wall behind every menu ----

def backdrop():
    """The wall of the pact: the marks of all peoples in a ring, cut into stone, with old blood in them."""
    w, h = 2560, 1440
    relief = stone_relief(h, w, 81, 1.0)
    # Big blocks with worn joints.
    rows, joint = 5, np.zeros((h, w))
    y, x = np.mgrid[0:h, 0:w]
    wave = noise(h, w, 2.6, 82) * 4
    for i in range(rows + 1):
        joint = np.maximum(joint, np.exp(-((y + wave - i * h / rows) / 4.0) ** 2))
    for i in range(rows):
        band = (y >= i * h / rows) & (y < (i + 1) * h / rows)
        for j in range(6):
            at = (j + (0.5 if i % 2 else 0.0)) * w / 5.0 + 37 * math.sin(i * 7 + j * 3)
            joint = np.maximum(joint, band * np.exp(-((x + wave - at) / 4.0) ** 2))
    cut = Image.new("L", (w, h), 0)
    cx, cy, radius = w / 2, h / 2, 590
    for i, (_, f) in enumerate(MARKS):
        a = math.radians(i * 360 / len(MARKS) - 80)
        im = drawn(f, 160)
        cut.paste(im, (int(cx + radius * 1.42 * math.cos(a) - 80), int(cy + radius * math.sin(a) - 80)), im)
    d = ImageDraw.Draw(cut)
    for r, t in ((radius - 135, 7), (radius - 155, 3), (radius + 128, 5)):
        d.ellipse([cx - r * 1.42, cy - r, cx + r * 1.42, cy + r], outline=255, width=t)
    cut = np.asarray(cut) / 255.0
    worn = np.clip(1.1 - np.clip(noise(h, w, 2.4, 84) - 0.7, 0, 1) * 0.8, 0, 1)
    depth = ndimage.gaussian_filter(cut, 1.6) * worn
    colour = stone_colour(h, w, 85, 0x3B3631)
    # Blood that dried in the cuts, and ran a little.
    old = smooth(-0.9, 0.6, noise(h, w, 2.2, 86)) * depth
    runs = ndimage.uniform_filter1d(np.where(np.random.default_rng(87).random((h, w)) > 0.985, cut, 0), 120, axis=0, origin=-58) * 6
    runs = np.clip(ndimage.gaussian_filter(runs, (3, 1.4)), 0, 0.6)
    red = np.clip(old * 0.85 + runs * 0.5, 0, 1)[..., None]
    colour = colour * (1 - red) + rgb(0x64100D) * red
    out = light(relief - joint * 13 - depth * 12, colour, sun=(-0.7, -0.6, 0.42), ambient=0.34)
    # Two torches outside the picture, and dark between them.
    u, v = (x / w - 0.5) * 2, (y / h - 0.5) * 2
    torch = 1.25 * np.exp(-((u + 0.95) ** 2 * 0.9 + (v + 0.9) ** 2 * 0.75)) + 0.75 * np.exp(-((u - 1.0) ** 2 * 1.3 + (v + 0.8) ** 2 * 1.0))
    out = out * (0.30 + 0.85 * torch[..., None] * np.array([1.12, 0.97, 0.78]))
    out += (np.random.default_rng(3).random((h, w, 1)) - 0.5) / 255
    return picture(out).convert("RGB").resize((1920, 1080), Image.LANCZOS)


def doors():
    """The doors of a box: two leaves of stone with the marks of all peoples, and a channel from each to the seal in the
    middle. On the right, the light behind them: rays at (948, 0) and a glow at (948, 520), 512 pixels each."""
    w, h, n = 940, 1520, 512
    cut = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(cut)
    for i, (_, f) in enumerate(MARKS):
        x, y = (190 if i < 9 else w - 190), 152 + i % 9 * 152
        side = 1 if i < 9 else -1
        # Straight out of the mark, then down to the seal.
        elbow = (x + side * 110, y)
        d.line([(x + side * 64, y), elbow, (w / 2 - side * 60, h / 2)], fill=200, width=9, joint="curve")
        d.ellipse([x - 66, y - 66, x + 66, y + 66], fill=0, outline=190, width=5)
        im = drawn(f, 96)
        cut.paste(im, (x - 48, y - 48), im)
    cut = np.asarray(cut) / 255.0
    edge = np.minimum(box_distance(h, w // 2, 10), 40)
    edge = np.concatenate([edge, edge[:, ::-1]], axis=1)
    edge = edge + ndimage.gaussian_filter(np.random.default_rng(91).normal(0, 16, (h, w)), 5) * 0.5
    rim = smooth(0, 9, edge) * 10 - np.exp(-((edge - 30) / 3.0) ** 2) * 7
    depth = ndimage.gaussian_filter(cut, 1.8)
    colour = stone_colour(h, w, 92, 0x6A6157)
    old = (smooth(-1.2, 0.4, noise(h, w, 2.2, 93)) * depth)[..., None]
    colour = colour * (1 - old) + rgb(0x7A1410) * old
    out = light(stone_relief(h, w, 94, 0.6) + rim - depth * 13, colour, ambient=0.42)
    y, x = np.mgrid[0:h, 0:w]
    out = out * (1.12 - 0.35 * (y / h))[..., None]
    page = np.zeros((h, 948 + n, 4))
    page[:, :w] = np.dstack([np.clip(out, 0, 1), smooth(-0.5, 1.5, edge)])
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    rays = sum(np.clip(np.cos(a * k + s), 0, 1) ** p * g for k, s, p, g in ((5, 0.4, 26, 0.8), (7, 2.1, 40, 0.7), (11, 4.0, 60, 0.5), (3, 1.0, 14, 0.4)))
    fall = np.clip(1 - r, 0, 1) ** 1.5
    for top, light_of in ((0, np.clip(rays, 0, 1) * fall), (520, np.clip(1 - r, 0, 1) ** 2.2)):
        page[top:top + n, 948:] = np.dstack([np.ones((n, n, 3)), light_of])
    return Image.fromarray((np.clip(page, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


ALL = {"doors": doors, "sheet": sheet, "seals": seals, "slate": slate, "vellum": vellum, "backdrop": backdrop}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[1:] or ALL:
        im = ALL[name]()
        im.save(f"{OUT}/{name}.png", optimize=True)
        print(name, im.size, os.path.getsize(f"{OUT}/{name}.png") // 1024, "KB")
