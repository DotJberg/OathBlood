"""The game's own capitals, cut like letters in stone: strokes are narrow in the middle and flare at the ends.

    python3 art/letters.py        writes data/font/Carved.ttf and build/ui/letters.png

Every letter is a list of strokes on a grid with a cap height of 700. Small letters are small capitals.
Needs python3-fonttools.
"""
import math
import os

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

CAP = 700
SMALL = 0.8
W = 114          # a heavy stroke
T = 86           # a light one
FLARE = 1.42     # how much wider a stroke is at its end


def line(x0, y0, x1, y1, w=W, a=FLARE, b=FLARE):
    """A straight stroke. `a` and `b` say how much it flares at each end."""
    n = 14
    points = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    return ribbon(points, [w * flare(i / n, a, b) for i in range(n + 1)])


def flare(t, a, b):
    left = max(0.0, 1 - t / 0.42) ** 2.2
    right = max(0.0, 1 - (1 - t) / 0.42) ** 2.2
    return 1 + (a - 1) * left + (b - 1) * right


def arc(cx, cy, rx, ry, start, end, heavy=W, light=T, a=1.0, b=1.0):
    """Part of an ellipse, in degrees, anticlockwise from the right. Heavy at the sides, light above and below."""
    n = max(int(abs(end - start) / 7), 6)
    points, widths = [], []
    for i in range(n + 1):
        t = math.radians(start + (end - start) * i / n)
        points.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
        widths.append((light + (heavy - light) * abs(math.cos(t)) ** 1.5) * flare(i / n, a, b))
    return ribbon(points, widths)


def ribbon(points, widths):
    left, right = [], []
    for i, (x, y) in enumerate(points):
        ax, ay = points[max(i - 1, 0)]
        bx, by = points[min(i + 1, len(points) - 1)]
        d = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / d, (bx - ax) / d
        left.append((x + nx * widths[i] / 2, y + ny * widths[i] / 2))
        right.append((x - nx * widths[i] / 2, y - ny * widths[i] / 2))
    return left + right[::-1]


def curve(points, widths):
    """A smooth stroke through these points, with a width at each."""
    pts, wid = [], []
    ends = [points[0]] + points + [points[-1]]
    for i in range(len(points) - 1):
        p0, p1, p2, p3 = ends[i:i + 4]
        for k in range(9 if i == len(points) - 2 else 8):
            t = k / 8
            pts.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
            wid.append(widths[i] + (widths[i + 1] - widths[i]) * t)
    return ribbon(pts, wid)


def ring(cx, cy, rx, ry, heavy=W, light=T):
    n = 56
    turn = [2 * math.pi * i / n for i in range(n)]
    outer = [(cx + (rx + heavy / 2) * math.cos(t), cy + (ry + light / 2) * math.sin(t)) for t in turn]
    inner = [(cx + (rx - heavy / 2) * math.cos(t), cy + (ry - light / 2) * math.sin(t)) for t in turn]
    return [outer, inner[::-1], "ring"]


def dot(cx, cy, r=66):
    return [(cx, cy + r), (cx - r, cy), (cx, cy - r), (cx + r, cy)]


H = CAP
M = CAP / 2
LETTERS = {
    "A": (650, [line(325, H, 62, 0, T), line(318, H, 590, 0, W), line(165, 225, 490, 225, T, 1, 1)]),
    "B": (560, [line(130, 0, 130, H), arc(250, 530, 170, 135, 90, -90, W, T), arc(262, 195, 198, 160, 90, -90, W, T), line(130, 665, 255, 665, T, 1, 1), line(130, 375, 262, 375, T, 1, 1), line(130, 35, 265, 35, T, 1, 1)]),
    "C": (620, [arc(350, M, 255, 318, 48, 312, W, T, 1.6, 1.6)]),
    "D": (660, [line(130, 0, 130, H), arc(270, M, 280, 315, 90, -90, W, T), line(130, 665, 275, 665, T, 1, 1), line(130, 35, 275, 35, T, 1, 1)]),
    "E": (520, [line(130, 0, 130, H), line(130, 662, 455, 662, T, 1, 1.9), line(130, 362, 410, 362, T, 1, 1.7), line(130, 38, 470, 38, T, 1, 1.9)]),
    "F": (500, [line(130, 0, 130, H), line(130, 662, 455, 662, T, 1, 1.9), line(130, 350, 400, 350, T, 1, 1.7)]),
    "G": (670, [arc(350, M, 255, 318, 48, 318, W, T, 1.6, 1.0), line(556, 20, 556, 320, W, 1, 1.3), line(420, 312, 610, 312, T, 1.4, 1)]),
    "H": (680, [line(130, 0, 130, H), line(550, 0, 550, H), line(130, 360, 550, 360, T, 1, 1)]),
    "I": (270, [line(135, 0, 135, H)]),
    "J": (430, [line(300, 150, 300, H, W, 1, FLARE), arc(160, 150, 140, 165, 0, -88, W, T, 1, 1.6)]),
    "K": (620, [line(130, 0, 130, H), line(530, H, 150, 320, T), line(270, 440, 575, 0, W, 1, FLARE)]),
    "L": (490, [line(130, 0, 130, H), line(130, 38, 445, 38, T, 1, 1.9)]),
    "M": (820, [line(135, 0, 165, H, T), line(170, H, 412, 90, W, 1.2, 1), line(655, H, 405, 90, T, 1.2, 1), line(655, H, 690, 0, W)]),
    "N": (690, [line(130, 0, 130, H, T), line(130, H, 560, 0, W, 1.2, 1.1), line(560, 0, 560, H, T)]),
    "O": (720, [ring(360, M, 262, 318)]),
    "P": (540, [line(130, 0, 130, H), arc(250, 495, 185, 170, 90, -90, W, T), line(130, 665, 255, 665, T, 1, 1), line(130, 325, 255, 325, T, 1, 1)]),
    "Q": (720, [ring(360, M, 262, 318), line(380, 150, 640, -110, W * 0.9, 1, 1.5)]),
    "R": (600, [line(130, 0, 130, H), arc(250, 510, 172, 155, 90, -90, W, T), line(130, 665, 255, 665, T, 1, 1), line(130, 355, 255, 355, T, 1, 1), line(265, 365, 555, 0, W, 1, FLARE)]),
    "S": (520, [curve([(428, 572), (365, 648), (258, 668), (150, 612), (128, 508), (205, 410), (330, 325), (410, 215), (375, 95), (255, 32), (135, 62), (78, 150)], [118, 92, T, 96, W, W, W, W, 100, T, 96, 124])]),
    "T": (570, [line(285, 0, 285, H), line(40, 662, 530, 662, T, 1.9, 1.9)]),
    "U": (670, [line(130, 230, 130, H, W, 1, FLARE), arc(335, 235, 205, 205, 180, 360, W, T), line(540, 230, 540, H, W * 0.86, 1, FLARE)]),
    "V": (640, [line(65, H, 325, 0, W, FLARE, 1.05), line(580, H, 315, 0, T, FLARE, 1.05)]),
    "W": (900, [line(65, H, 262, 0, W, FLARE, 1.05), line(452, H, 252, 0, T, 1.1, 1.05), line(446, H, 648, 0, W, 1.1, 1.05), line(838, H, 638, 0, T, FLARE, 1.05)]),
    "X": (630, [line(75, H, 555, 0, W), line(550, H, 72, 0, T)]),
    "Y": (600, [line(62, H, 300, 320, W, FLARE, 1), line(545, H, 300, 320, T, FLARE, 1), line(300, 0, 300, 345, W, FLARE, 1)]),
    "Z": (580, [line(75, 662, 505, 662, T, 1.9, 1), line(500, 668, 85, 34, W, 1, 1), line(80, 38, 520, 38, T, 1, 1.9)]),
    "0": (600, [ring(300, M, 205, 318)]),
    "1": (400, [line(225, 0, 225, H), line(225, 675, 85, 560, T, 1, 1.5)]),
    "2": (540, [arc(265, 495, 170, 172, 160, -28, W, T, 1.6, 1), line(425, 425, 90, 40, W * 0.86, 1, 1), line(80, 38, 480, 38, T, 1, 1.9)]),
    "3": (530, [arc(250, 525, 160, 142, 145, -80, W, T, 1.6, 1), arc(250, 195, 185, 160, 80, -145, W, T, 1, 1.6)]),
    "4": (590, [line(395, 0, 395, H), line(400, H, 60, 215, T, 1, 1), line(50, 205, 540, 205, T, 1, 1.6)]),
    "5": (530, [line(145, 345, 160, 662, T, 1, 1), line(140, 662, 445, 662, T, 1, 1.9), arc(245, 225, 200, 190, 118, -140, W, T, 1, 1.6)]),
    "6": (570, [ring(295, 215, 190, 182), arc(420, 215, 315, 460, 180, 98, W, T, 1, 1.5)]),
    "7": (520, [line(60, 662, 470, 662, T, 1.9, 1), line(465, 665, 190, 0, W, 1, FLARE)]),
    "8": (560, [ring(280, 520, 150, 145), ring(280, 190, 190, 157)]),
    "9": (570, [ring(275, 485, 190, 182), arc(150, 485, 315, 460, 0, -82, W, T, 1, 1.5)]),
    ".": (230, [dot(115, 55)]), ",": (230, [dot(115, 55), line(135, 50, 70, -110, T, 1, 0.4)]),
    ":": (240, [dot(120, 75), dot(120, 440)]), "'": (180, [line(90, H, 82, 500, W, 1.1, 0.4)]),
    "-": (380, [line(60, 300, 320, 300, T, 1.7, 1.7)]), "!": (250, [line(125, 215, 125, H, W, 0.6, 1.5), dot(125, 55)]),
    "?": (470, [arc(225, 530, 150, 138, 155, -60, W, T, 1.6, 1), line(275, 425, 225, 215, W * 0.9, 1, 0.8), dot(225, 55)]),
    "&": (700, [ring(290, 545, 115, 118, W * 0.8, T), arc(270, 185, 190, 155, 95, 330, W, T), line(230, 465, 620, 0, W, 1, FLARE), line(425, 105, 560, 330, T, 1, 1.6)]),
    "/": (400, [line(330, H + 40, 70, -60, T)]), "+": (520, [line(260, 120, 260, 540, T), line(50, 330, 470, 330, T)]),
    "(": (300, [arc(330, M, 200, 440, 125, 235, W * 0.8, T, 1.2, 1.2)]), ")": (300, [arc(-30, M, 200, 440, 55, -55, W * 0.8, T, 1.2, 1.2)]),
    "%": (760, [ring(190, 520, 115, 145, W * 0.8, T), ring(570, 180, 115, 145, W * 0.8, T), line(600, H, 160, 0, T)]),
}


def contours(strokes):
    for s in strokes:
        if s[-1] == "ring":
            yield s[0]
            yield s[1]
        else:
            yield s


def area(c):
    return sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c)))


def glyph(strokes, scale=1.0, bold=1.0):
    pen = TTGlyphPen(None)
    for s in strokes:
        parts = [s[0], s[1]] if s[-1] == "ring" else [s]
        for k, c in enumerate(parts):
            c = [(x * scale, y * scale) for x, y in c]
            # Outer shapes all turn the same way, so where strokes cross there is no hole.
            if (area(c) > 0) != (k == 1):
                c = c[::-1]
            pen.moveTo((round(c[0][0]), round(c[0][1])))
            for x, y in c[1:]:
                pen.lineTo((round(x), round(y)))
            pen.closePath()
    return pen.glyph()


def build(path):
    glyphs, widths, table = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}, {".notdef": (400, 0), "space": (260, 0)}, {32: "space"}
    for ch, (width, strokes) in LETTERS.items():
        name = f"u{ord(ch):04x}"
        glyphs[name] = glyph(strokes)
        widths[name] = (width, 0)
        table[ord(ch)] = name
        if ch.isalpha():
            small = f"u{ord(ch.lower()):04x}"
            glyphs[small] = glyph(strokes, SMALL)
            widths[small] = (round(width * SMALL), 0)
            table[ord(ch.lower())] = small
    table[0x2019] = table[ord("'")]
    f = FontBuilder(1000, isTTF=True)
    f.setupGlyphOrder(list(glyphs))
    f.setupCharacterMap(table)
    f.setupGlyf(glyphs)
    f.setupHorizontalMetrics({n: (w, f.font["glyf"][n].xMin if hasattr(f.font["glyf"][n], "xMin") else 0) for n, (w, _) in widths.items()})
    f.setupHorizontalHeader(ascent=820, descent=-180)
    f.setupNameTable({"familyName": "Blood Carved", "styleName": "Regular"})
    f.setupOS2(sTypoAscender=820, sTypoDescender=-180, usWinAscent=820, usWinDescent=180)
    f.setupPost()
    f.save(path)


if __name__ == "__main__":
    os.makedirs("build/ui", exist_ok=True)
    build("data/font/Carved.ttf")
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1500, 620), (30, 27, 24))
    d = ImageDraw.Draw(im)
    big, mid, tiny = (ImageFont.truetype("data/font/Carved.ttf", n) for n in (120, 44, 24))
    d.text((20, 10), "BLOOD", font=big, fill=(230, 220, 195))
    d.text((20, 150), "Blood  The Broken Seal", font=mid, fill=(230, 220, 195))
    d.text((20, 220), "ABCDEFGHIJKLMNOPQRSTUVWXYZ", font=mid, fill=(230, 220, 195))
    d.text((20, 290), "0123456789 .,:'-!?&/+()%", font=mid, fill=(230, 220, 195))
    d.text((20, 360), "The Burning of Greenhold  Kings' War  Victory  Your armies", font=mid, fill=(230, 220, 195))
    d.text((20, 430), "Collection  Boxes  Play the computer  Open a box: 100  Quick random army  Join with a code", font=tiny, fill=(230, 220, 195))
    im.save("build/ui/letters.png")
