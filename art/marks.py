"""The marks of the peoples and the small icons, as flat shapes on a grid of 100 by 100.

`mark(name, size)` and `icon(name, size)` give a mask: a PIL picture of one channel, white on black.
"""
import math

from PIL import Image, ImageDraw

BIG = 1024


class Pen:
    """Draws white shapes, and cuts holes when `ink` is 0."""

    def __init__(self):
        self.im = Image.new("L", (BIG, BIG), 0)
        self.d = ImageDraw.Draw(self.im)
        self.k = BIG / 100

    def p(self, points):
        return [(x * self.k, y * self.k) for x, y in points]

    def poly(self, points, ink=255):
        self.d.polygon(self.p(points), fill=ink)

    def mirror(self, points, ink=255):
        self.poly(points, ink)
        self.poly([(100 - x, y) for x, y in points], ink)

    def disc(self, x, y, r, ink=255, ry=None):
        ry = r if ry is None else ry
        self.d.ellipse(self.p([(x - r, y - ry), (x + r, y + ry)]), fill=ink)

    def bar(self, x0, y0, x1, y1, w, ink=255, w1=None):
        """A line with cut ends, as wide as `w` at the first end and `w1` at the other."""
        w1 = w if w1 is None else w1
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d / 2, (x1 - x0) / d / 2
        self.poly([(x0 + nx * w, y0 + ny * w), (x1 + nx * w1, y1 + ny * w1), (x1 - nx * w1, y1 - ny * w1), (x0 - nx * w, y0 - ny * w)], ink)

    def path(self, points, w, ink=255, w1=None):
        """A bent line with round joints that may get thinner."""
        w1 = w if w1 is None else w1
        n = len(points) - 1
        for i in range(n):
            a, b = w + (w1 - w) * i / n, w + (w1 - w) * (i + 1) / n
            self.bar(*points[i], *points[i + 1], a, ink, b)
            if i:
                self.disc(*points[i], a / 2, ink)

    def bow(self, cx, cy, rx, ry, a0, a1, w, ink=255, w1=None, n=40):
        """Part of an ellipse, in degrees, clockwise from the right as the screen goes."""
        self.path([(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], w, ink, w1)

    def rect(self, x0, y0, x1, y1, ink=255):
        self.d.rectangle(self.p([(x0, y0), (x1, y1)]), fill=ink)

    def star(self, x, y, r, points=5, inner=0.42, turn=-90, ink=255):
        self.poly([(x + (r if i % 2 == 0 else r * inner) * math.cos(math.radians(turn + 180 * i / points)), y + (r if i % 2 == 0 else r * inner) * math.sin(math.radians(turn + 180 * i / points))) for i in range(points * 2)], ink)

    def get(self, size):
        return self.im.resize((size, size), Image.LANCZOS)


def curve(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


# ---- The marks of the peoples ----

def humans(p):
    """A tower: they stand together behind walls."""
    p.poly([(28, 90), (32, 42), (68, 42), (72, 90)])
    p.poly([(22, 44), (22, 14), (36, 14), (36, 24), (43, 24), (43, 14), (57, 14), (57, 24), (64, 24), (64, 14), (78, 14), (78, 44)])
    p.rect(22, 42, 78, 47, 0)
    p.poly([(41, 90), (41, 70), *curve((41, 70), (50, 54), (59, 70)), (59, 90)], 0)


def wood_elves(p):
    """An oak leaf with its vein."""
    left = [(50, 6), (39, 17), (42, 26), (28, 27), (24, 37), (33, 43), (17, 50), (18, 61), (31, 63), (25, 73), (32, 80), (47, 76), (47, 95)]
    p.poly(left + [(100 - x, y) for x, y in left[::-1]])
    p.bar(50, 22, 50, 80, 3, 0, 6)
    for y in (42, 57, 70):
        p.bar(50, y + 6, 36, y - 5, 4.5, 0, 2)
        p.bar(50, y + 6, 64, y - 5, 4.5, 0, 2)


def orcs(p):
    """A jaw with a boar's tusks."""
    p.mirror(curve((30, 66), (2, 52), (14, 6)) + curve((14, 6), (24, 38), (44, 52)))
    p.poly([(12, 60), *curve((12, 60), (50, 84), (88, 60)), *curve((88, 60), (84, 97), (50, 97)), *curve((50, 97), (16, 97), (12, 60))])
    for x in (41, 50, 59):
        p.poly([(x - 4.5, 74), (x, 52), (x + 4.5, 74)])


def dwarves(p):
    """A hammer, head up."""
    p.poly([(16, 14), (72, 14), (88, 24), (88, 34), (72, 46), (16, 46)])
    p.rect(26, 14, 31, 46, 0)
    p.poly([(43, 46), (57, 46), (59, 92), (41, 92)])
    p.rect(41, 80, 59, 84, 0)


def water_elves(p):
    """A drop with the river in it."""
    p.poly(curve((50, 4), (84, 46), (82, 64)) + [(82, 64)] + [(50 + 32 * math.cos(math.radians(a)), 64 + 31 * math.sin(math.radians(a))) for a in range(0, 181, 6)] + curve((18, 64), (16, 46), (50, 4)))
    for y in (52, 68):
        p.path([(14 + i * 2, y + 5 * math.sin(i * 0.36)) for i in range(38)], 6.5, 0)


def mountain_elves(p):
    """Two peaks under the sun."""
    p.poly([(4, 88), (38, 28), (55, 58), (66, 42), (96, 88)])
    p.poly([(38, 28), (28, 46), (35, 52), (40, 45), (45, 52), (49, 47)], 0)
    p.poly([(38, 19), (26, 41), (34, 46), (40, 38), (46, 46), (52, 43)])
    p.disc(73, 23, 12)


def ryole(p):
    """The gate, and the light inside it."""
    p.poly([(14, 92), (14, 46), *curve((14, 46), (16, 6), (50, 6)), *curve((50, 6), (84, 6), (86, 46)), (86, 92)])
    p.poly([(27, 92), (27, 48), *curve((27, 48), (29, 19), (50, 19)), *curve((50, 19), (71, 19), (73, 48)), (73, 92)], 0)
    p.poly([(50, 28), (61, 58), (50, 88), (39, 58)])


def ryole_beasts(p):
    """Four claws."""
    for x, top, low in ((16, 20, 74), (36, 8, 88), (57, 8, 88), (77, 20, 74)):
        p.poly(curve((x + 12, top), (x + 14, (top + low) / 2), (x - 6, low)) + curve((x - 6, low), (x - 2, (top + low) / 2), (x, top + 4)))


def tidefolk(p):
    """A trident."""
    p.rect(45, 30, 55, 95)
    p.poly([(50, 3), (60, 26), (55, 34), (45, 34), (40, 26)])
    p.mirror([(12, 12), (25, 28), (22, 34), *curve((22, 34), (22, 56), (46, 56)), (46, 68), *curve((46, 68), (10, 68), (12, 12))])
    p.rect(35, 76, 65, 82)


def gnawers(p):
    """A rat's face: ears, whiskers, teeth."""
    p.disc(18, 30, 16, ry=17)
    p.disc(82, 30, 16, ry=17)
    p.mirror([(0, 16), (14, 25), (0, 30)], 0)
    p.disc(22, 33, 6, 0, ry=7)
    p.disc(78, 33, 6, 0, ry=7)
    p.poly([(20, 44), *curve((20, 44), (30, 24), (50, 26)), *curve((50, 26), (70, 24), (80, 44)), *curve((80, 44), (66, 58), (60, 76)), (50, 82), *curve((40, 76), (34, 58), (20, 44))])
    p.mirror([(28, 43), (45, 53), (34, 54)], 0)
    p.poly([(43, 73), (57, 73), (50, 79)], 0)
    p.mirror([(42, 79), (49, 83), (49, 99), (43, 96)])
    p.mirror([(36, 60), (3, 51), (3, 57), (38, 69)])
    p.mirror([(39, 69), (7, 74), (9, 80), (41, 77)])


def saurians(p):
    """The sun with a slit in it, like an eye."""
    for i in range(12):
        a = math.radians(i * 30)
        w = 0.17
        p.poly([(50 + 31 * math.cos(a - w), 50 + 31 * math.sin(a - w)), (50 + 47 * math.cos(a), 50 + 47 * math.sin(a)), (50 + 31 * math.cos(a + w), 50 + 31 * math.sin(a + w))])
    p.disc(50, 50, 29)
    p.poly(curve((50, 26), (62, 50), (50, 74)) + curve((50, 74), (38, 50), (50, 26)), 0)


def hive(p):
    """A beetle from above."""
    for y0, y1, y2 in ((38, 26, 14), (54, 54, 56), (68, 80, 92)):
        p.path([(40, y0), (17, y1), (8, y2)], 6.5)
        p.path([(60, y0), (83, y1), (92, y2)], 6.5)
    p.disc(50, 62, 25, ry=31)
    p.disc(50, 26, 13, ry=11)
    p.path(curve((46, 20), (32, 14), (38, 3)), 5, w1=3)
    p.path(curve((54, 20), (68, 14), (62, 3)), 5, w1=3)
    p.rect(48, 40, 52, 95, 0)
    p.bow(50, 34, 27, 7, 15, 165, 4.5, 0)


def undead(p):
    """A hand of bones, out of the earth."""
    p.poly([(2, 96), *curve((2, 96), (26, 80), (50, 82)), *curve((50, 82), (74, 80), (98, 96))])
    p.poly([(36, 58), (66, 58), (60, 84), (42, 84)])
    p.poly([(28, 44), (71, 44), (75, 58), (64, 68), (38, 68), (27, 60)])
    for x0, x1, y1 in ((33, 26, 15), (45, 43, 5), (57, 60, 6), (68, 76, 17)):
        x, y = (x0 + x1) / 2, (46 + y1) / 2 + 3
        p.bar(x0, 46, x, y, 8, w1=7)
        p.bar(x, y, x1, y1 - 2, 10.5, w1=3.5)
    p.bar(32, 60, 21, 49, 8.5, w1=7)
    p.bar(21, 49, 7, 34, 10.5, w1=3.5)


def vampires(p):
    """A bat."""
    p.disc(50, 48, 11, ry=21)
    p.poly([(39, 38), (37, 14), (46, 26), (54, 26), (63, 14), (61, 38)])
    p.mirror([(48, 36), *curve((48, 36), (32, 38), (24, 14)), *curve((24, 14), (2, 28), (0, 70)), *curve((0, 70), (12, 54), (20, 70)), *curve((20, 70), (28, 58), (35, 76)), *curve((35, 76), (42, 64), (50, 90))])
    p.disc(45.5, 36, 2.6, 0)
    p.disc(54.5, 36, 2.6, 0)


def giants(p):
    """The print of a bare foot, deep enough to crack the ground."""
    p.poly([*curve((22, 50), (24, 34), (50, 38)), *curve((50, 38), (80, 42), (75, 60)), *curve((75, 60), (68, 70), (68, 80)), *curve((68, 80), (64, 99), (48, 98)), *curve((48, 98), (32, 97), (35, 80)), *curve((35, 80), (36, 68), (22, 50))])
    for x, y, r, ry in ((24, 21, 12.5, 14.5), (46, 16, 8, 11), (62, 19, 7.4, 10), (76, 27, 6.8, 9), (88, 39, 6.2, 8)):
        p.disc(x, y, r, ry=ry)


def sporelings(p):
    """A toadstool."""
    p.poly([*curve((3, 56), (4, 6), (50, 4)), *curve((50, 4), (96, 6), (97, 56)), *curve((97, 56), (50, 72), (3, 56))])
    p.poly([(37, 62), (63, 62), *curve((63, 62), (60, 82), (72, 97)), (28, 97), *curve((28, 97), (40, 82), (37, 62))])
    for x, y, r in ((31, 33, 10), (60, 22, 8), (74, 44, 9)):
        p.disc(x, y, r, 0)
    p.path(curve((36, 68), (50, 72), (64, 68)), 4, 0)


def clockmakers(p):
    """The key that winds a machine."""
    for x in (29, 71):
        p.disc(x, 27, 25, ry=22)
        p.disc(x, 27, 12.5, 0, ry=10.5)
    p.rect(43, 20, 57, 97)
    p.rect(56, 64, 78, 75)
    p.rect(56, 84, 72, 95)


def avians(p):
    """A crested head with a hooked beak."""
    p.poly([*curve((22, 94), (30, 74), (24, 56)), *curve((24, 56), (18, 26), (46, 22)), *curve((46, 22), (66, 20), (70, 34)), *curve((70, 34), (92, 36), (95, 56)), (92, 66), *curve((92, 66), (84, 52), (66, 54)), *curve((66, 54), (62, 74), (80, 94))])
    for a, b, c in (((40, 26), (34, 12), (20, 8)), ((30, 34), (20, 24), (6, 24)), ((25, 46), (14, 42), (2, 46))):
        p.poly([a, *curve(a, b, c), c, *curve(c, (b[0] + 2, b[1] + 11), (a[0] - 3, a[1] + 11))])
    p.disc(54, 37, 4.6, 0)
    p.path([(71, 46), (92, 50)], 3, 0, w1=2)
    p.path(curve((36, 94), (46, 80), (42, 64)), 4, 0, w1=2)
    p.path(curve((52, 94), (56, 82), (52, 70)), 4, 0, w1=2)


MARKS = [("humans", humans), ("wood-elves", wood_elves), ("orcs", orcs), ("dwarves", dwarves), ("water-elves", water_elves), ("mountain-elves", mountain_elves), ("ryole", ryole), ("ryole-beasts", ryole_beasts), ("tidefolk", tidefolk), ("gnawers", gnawers), ("saurians", saurians), ("hive", hive),
         ("undead", undead), ("vampires", vampires), ("giants", giants), ("sporelings", sporelings), ("clockmakers", clockmakers), ("avians", avians)]


# ---- Icons ----

def sword(p):
    p.poly([(50, 3), (58, 14), (56, 62), (44, 62), (42, 14)])
    p.poly([(24, 60), (76, 60), (72, 69), (28, 69)])
    p.rect(46, 69, 54, 86)
    p.disc(50, 90, 7)


def swords(p):
    for s in (1, -1):
        def m(q):
            return [((x if s == 1 else 100 - x), y) for x, y in q]
        p.poly(m([(88, 5), (91, 18), (36, 73), (27, 64)]), 255)
        p.poly(m([(20, 57), (43, 80), (37, 85), (15, 63)]))
        p.poly(m([(24, 70), (30, 76), (15, 91), (9, 85)]))


def spear(p):
    p.poly([(50, 2), (62, 26), (54, 36), (46, 36), (38, 26)])
    p.rect(47, 34, 53, 97)
    p.poly([(36, 42), (64, 42), (60, 48), (40, 48)])


def arrow(p):
    p.poly([(94, 6), (88, 34), (80, 28), (72, 20), (66, 12)])
    p.bar(80, 20, 18, 82, 6)
    p.poly([(30, 62), (38, 70), (22, 92), (20, 80), (8, 78)])


def bow(p):
    p.bow(22, 50, 52, 46, -78, 78, 9)
    p.path([(33, 5), (30, 50), (33, 95)], 2.6)
    p.rect(12, 47, 84, 53)
    p.poly([(96, 50), (80, 41), (80, 59)])


def hoof(p):
    p.bow(50, 44, 32, 36, 125, 415, 19)
    for a in (150, 195, 235, 305, 345, 30):
        p.disc(50 + 32 * math.cos(math.radians(a)), 44 + 36 * math.sin(math.radians(a)), 3.6, 0)
    p.poly([(22, 70), (38, 70), (34, 92), (16, 92)])
    p.poly([(78, 70), (62, 70), (66, 92), (84, 92)])


def wheel(p):
    p.disc(50, 50, 45)
    p.disc(50, 50, 34, 0)
    for a in range(0, 180, 45):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.bar(50 - 38 * c, 50 - 38 * s, 50 + 38 * c, 50 + 38 * s, 8)
    p.disc(50, 50, 13)
    p.disc(50, 50, 5, 0)


def boulder(p):
    """A throwing arm and its stone."""
    p.poly([(8, 92), (30, 58), (40, 58), (62, 92), (50, 92), (35, 68), (20, 92)])
    p.bar(20, 74, 82, 28, 8)
    p.poly([(74, 12), (90, 8), (98, 22), (92, 36), (78, 36), (70, 26)])


def crown(p):
    p.poly([(10, 78), (6, 26), (28, 50), (50, 14), (72, 50), (94, 26), (90, 78)])
    p.rect(12, 83, 88, 93)
    p.disc(50, 62, 6, 0)


def flame(p):
    p.poly(curve((52, 3), (58, 26), (76, 42), 10) + curve((76, 42), (94, 66), (72, 88), 10) + curve((72, 88), (50, 104), (28, 88), 10) + curve((28, 88), (8, 68), (26, 44), 10) + curve((26, 44), (34, 54), (38, 54), 8) + curve((38, 54), (36, 24), (52, 3), 10))
    p.poly(curve((52, 50), (56, 62), (62, 68)) + curve((62, 68), (68, 84), (50, 90)) + curve((50, 90), (32, 84), (40, 68)) + curve((40, 68), (48, 62), (52, 50)), 0)


def fang(p):
    """A monster's jaws."""
    p.poly([(6, 20), (94, 20), (88, 36), (78, 60), (70, 36), (62, 48), (55, 36), (50, 44), (45, 36), (38, 48), (30, 36), (22, 60), (12, 36)])
    p.poly([(14, 88), (86, 88), (82, 74), (74, 54), (66, 72), (58, 60), (50, 72), (42, 60), (34, 72), (26, 54), (18, 74)])


def wing(p):
    p.poly(curve((6, 74), (18, 20), (94, 8)) + [(82, 26), (90, 28), (76, 42), (82, 46), (66, 56), (70, 62), (52, 68), (54, 76), (34, 78)] + curve((34, 78), (18, 80), (6, 92)))
    for a, b in (((34, 62), (72, 30)), ((30, 70), (62, 48))):
        p.bar(*a, *b, 3, 0)


def drop(p):
    p.poly(curve((50, 4), (82, 46), (80, 64)) + [(50 + 30 * math.cos(math.radians(a)), 64 + 31 * math.sin(math.radians(a))) for a in range(0, 181, 6)] + curve((20, 64), (18, 46), (50, 4)))
    p.bow(50, 64, 18, 19, 95, 165, 5.5, 0)


def person(p):
    p.disc(50, 24, 17)
    p.poly([(20, 94), *curve((20, 94), (18, 48), (50, 46)), *curve((50, 46), (82, 48), (80, 94))])


def cuirass(p):
    p.poly([(26, 8), (40, 18), (60, 18), (74, 8), (92, 28), (80, 44), (76, 66), (72, 92), (28, 92), (24, 66), (20, 44), (8, 28)])
    p.rect(48.5, 26, 51.5, 80, 0)
    p.path(curve((26, 52), (38, 62), (47, 54)), 3.5, 0)
    p.path(curve((74, 52), (62, 62), (53, 54)), 3.5, 0)


def shield(p):
    p.poly([(12, 12), (50, 5), (88, 12), (88, 48), *curve((88, 48), (84, 80), (50, 97)), *curve((50, 97), (16, 80), (12, 48))])
    p.rect(46, 18, 54, 84, 0)
    p.rect(20, 40, 80, 47, 0)


def ward(p):
    p.bow(50, 58, 40, 46, 180, 360, 9)
    p.bow(50, 58, 25, 29, 180, 360, 6)
    p.rect(6, 64, 94, 72)
    p.disc(50, 53, 8)
    p.rect(20, 80, 80, 86)


def shell(p):
    p.poly([(50, 94), (30, 88), (5, 46), *curve((5, 46), (50, -26), (95, 46)), (70, 88)])
    for x in (18, 34, 50, 66, 82):
        p.bar(50, 88, x, 14 + abs(x - 50) * 0.42, 2.5, 0, 4.5)


def tide(p):
    p.poly(curve((4, 88), (4, 18), (56, 12)) + curve((56, 12), (90, 12), (92, 44)) + curve((92, 44), (80, 28), (64, 34)) + curve((64, 34), (46, 44), (62, 62)) + curve((62, 62), (76, 74), (96, 72)) + [(96, 88)])


def boot(p):
    p.poly([(26, 6), (60, 6), (60, 50), (90, 66), (94, 84), (22, 84), (24, 60)])
    p.rect(22, 88, 95, 95)
    p.rect(24, 16, 62, 21, 0)


def eye(p):
    p.poly(curve((3, 50), (50, 4), (97, 50)) + curve((97, 50), (50, 96), (3, 50)))
    p.disc(50, 50, 21, 0)
    p.disc(50, 50, 13)


def shut_eye(p):
    p.path(curve((4, 36), (50, 92), (96, 36)), 10)
    for x0, y0, x1, y1 in ((16, 52, 5, 66), (36, 63, 29, 82), (64, 63, 71, 82), (84, 52, 95, 66)):
        p.bar(x0, y0, x1, y1, 9)


def coin(p):
    p.disc(50, 50, 46)
    p.disc(50, 50, 38, 0)
    p.disc(50, 50, 34)
    p.poly(curve((50, 24), (68, 46), (66, 58)) + [(50 + 16 * math.cos(math.radians(a)), 58 + 16 * math.sin(math.radians(a))) for a in range(0, 181, 10)] + curve((34, 58), (32, 46), (50, 24)), 0)


def lens(p):
    p.disc(40, 40, 34)
    p.disc(40, 40, 23, 0)
    p.bar(62, 62, 92, 92, 14)


def lock(p):
    p.bow(50, 42, 22, 28, 180, 360, 10)
    p.rect(23, 40, 33, 54)
    p.rect(67, 40, 77, 54)
    p.rect(14, 48, 86, 94)
    p.disc(50, 66, 8, 0)
    p.poly([(46, 68), (54, 68), (57, 84), (43, 84)], 0)


def copy(p):
    p.rect(30, 6, 90, 72)
    p.rect(38, 14, 82, 64, 0)
    p.rect(6, 24, 68, 96, 0)
    p.rect(10, 28, 68, 94)


def cards(p):
    for turn in (-26, -6, 14):
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        at = lambda x, y: (46 + x * c - y * q, 104 + x * q + y * c)
        for grow, ink in ((4, 0), (0, 255)):
            p.poly([at(-24 - grow, -92 - grow), at(24 + grow, -92 - grow), at(24 + grow, -22 + grow), at(-24 - grow, -22 + grow)], ink)
    p.poly([at(0, -76), at(12, -57), at(0, -38), at(-12, -57)], 0)


def pencil(p):
    p.poly([(70, 6), (94, 30), (34, 90), (6, 95), (10, 66)])
    p.bar(60, 16, 84, 40, 4, 0)


def bin(p):
    p.rect(10, 16, 90, 26)
    p.rect(36, 6, 64, 18)
    p.poly([(18, 32), (82, 32), (76, 96), (24, 96)])
    for x in (37, 50, 63):
        p.rect(x - 2.5, 42, x + 2.5, 86, 0)


def warn(p):
    p.poly([(50, 5), (97, 92), (3, 92)])
    p.poly([(44, 34), (56, 34), (53, 66), (47, 66)], 0)
    p.disc(50, 77, 5.5, 0)


def check(p):
    p.path([(10, 54), (38, 82), (90, 18)], 15)


def cross(p):
    p.bar(14, 14, 86, 86, 15)
    p.bar(86, 14, 14, 86, 15)


def right(p):
    p.poly([(26, 6), (78, 50), (26, 94), (26, 66), (44, 50), (26, 34)])


def left(p):
    p.poly([(74, 6), (22, 50), (74, 94), (74, 66), (56, 50), (74, 34)])


def gear(p):
    for a in range(0, 360, 45):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.bar(50 + 26 * c, 50 + 26 * s, 50 + 47 * c, 50 + 47 * s, 22, w1=15)
    p.disc(50, 50, 34)
    p.disc(50, 50, 14, 0)


def book(p):
    p.poly([(4, 18), *curve((4, 18), (28, 6), (48, 20)), (48, 92), *curve((48, 92), (28, 78), (4, 88))])
    p.poly([(96, 18), *curve((96, 18), (72, 6), (52, 20)), (52, 92), *curve((52, 92), (72, 78), (96, 88))])
    for y in (34, 48, 62):
        p.bar(13, y, 40, y + 4, 4, 0)
        p.bar(87, y, 60, y + 4, 4, 0)


def scales(p):
    p.rect(47, 8, 53, 88)
    p.rect(28, 88, 72, 95)
    p.bar(12, 24, 88, 24, 6)
    p.disc(50, 12, 7)
    for x in (18, 82):
        p.path([(x, 24), (x - 14, 58)], 3)
        p.path([(x, 24), (x + 14, 58)], 3)
        p.poly([(x - 17, 58), (x + 17, 58), *curve((x + 17, 58), (x, 84), (x - 17, 58))])


def hourglass(p):
    p.rect(18, 5, 82, 14)
    p.rect(18, 86, 82, 95)
    p.poly([(26, 16), (74, 16), (70, 34), (54, 50), (70, 66), (74, 84), (26, 84), (30, 66), (46, 50), (30, 34)])
    p.poly([(35, 24), (65, 24), (62, 32), (38, 32)], 0)
    p.poly([(50, 58), (62, 68), (64, 77), (36, 77), (38, 68)], 0)


def shrine(p):
    p.poly([(50, 3), (66, 34), (50, 62), (34, 34)])
    p.rect(20, 78, 80, 87)
    p.rect(8, 89, 92, 97)
    p.poly([(30, 66), (70, 66), (74, 76), (26, 76)])


def flag(p):
    p.rect(18, 4, 26, 97)
    p.poly([(28, 8), (88, 14), (72, 32), (88, 50), (28, 56)])


def skull(p):
    p.disc(50, 40, 37)
    p.rect(30, 62, 70, 92)
    p.disc(35, 43, 10, 0)
    p.disc(65, 43, 10, 0)
    p.poly([(50, 54), (56, 66), (44, 66)], 0)
    for x in (40, 50, 60):
        p.rect(x - 1.5, 78, x + 1.5, 93, 0)


def star(p):
    p.star(50, 54, 50)


def chest(p):
    p.poly([(8, 44), *curve((8, 44), (10, 10), (50, 10)), *curve((50, 10), (90, 10), (92, 44))])
    p.rect(8, 49, 92, 92)
    p.rect(20, 20, 26, 92, 0)
    p.rect(74, 20, 80, 92, 0)
    p.disc(50, 50, 15, 0)
    p.disc(50, 50, 10)


def link(p):
    """Two people far apart."""
    p.disc(20, 34, 12)
    p.disc(80, 34, 12)
    p.poly([(2, 84), *curve((2, 84), (2, 50), (20, 50)), *curve((20, 50), (38, 50), (38, 84))])
    p.poly([(62, 84), *curve((62, 84), (62, 50), (80, 50)), *curve((80, 50), (98, 50), (98, 84))])
    for x in (42, 50, 58):
        p.disc(x, 34, 3)


def mix(p):
    """Two paths that swap places."""
    for up in (1, -1):
        y0, y1 = 50 + 24 * up, 50 - 24 * up
        if up < 0:
            p.path([(28, y0), *curve((28, y0), (46, y0), (50, 50)), *curve((50, 50), (54, y1), (72, y1))], 24, 0)
        p.path([(4, y0), (28, y0), *curve((28, y0), (46, y0), (50, 50)), *curve((50, 50), (54, y1), (72, y1)), (78, y1)], 11)
        p.poly([(74, y1 - 18), (98, y1), (74, y1 + 18)])


def keep(p):
    """A tower with a gate."""
    p.poly([(20, 97), (24, 40), (76, 40), (80, 97)])
    p.rect(12, 18, 88, 42)
    for x in (12, 37.5, 63):
        p.rect(x, 4, x + 25, 20)
    p.rect(33, 0, 41, 18, 0)
    p.rect(59, 0, 67, 18, 0)
    p.disc(50, 74, 12, 0)
    p.rect(38, 74, 62, 98, 0)


def stronger(p):
    """Two chevrons up: it hits harder. Upside down it is weaker."""
    for y in (0, 40):
        p.poly([(50, 6 + y), (92, 42 + y), (92, 62 + y), (50, 28 + y), (8, 62 + y), (8, 42 + y)])


def weaker(p):
    for y in (0, 40):
        p.poly([(50, 54 + y), (92, 18 + y), (92, -2 + y), (50, 32 + y), (8, -2 + y), (8, 18 + y)])


def smoke(p):
    for x, y, r in ((30, 60, 24), (52, 40, 28), (74, 60, 22)):
        p.disc(x, y, r)
    p.rect(30, 58, 74, 84)
    p.bow(46, 52, 13, 12, 150, 400, 6, 0)


def snow(p):
    for a in range(0, 180, 60):
        c, s = math.cos(math.radians(a + 30)), math.sin(math.radians(a + 30))
        p.bar(50 - 47 * c, 50 - 47 * s, 50 + 47 * c, 50 + 47 * s, 11)
        for e in (-1, 1):
            for t in (-1, 1):
                b = math.radians(a + 30 + t * 48)
                x, y = 50 + e * 25 * c, 50 + e * 25 * s
                p.bar(x, y, x + e * 19 * math.cos(b), y + e * 19 * math.sin(b), 9)


def cloven(p):
    """A shield split in two."""
    shield(p)
    p.rect(20, 18, 80, 84, 255)
    p.poly([(12, 60), (0, 100), (100, 100), (88, 60), (84, 72), (50, 97), (16, 72)], 0)
    p.path([(66, 0), (46, 34), (58, 52), (38, 100)], 13, 0)


def plaque(p):
    """The shield without its cross: the ground of a badge."""
    p.poly([(12, 12), (50, 5), (88, 12), (88, 48), *curve((88, 48), (84, 80), (50, 97)), *curve((50, 97), (16, 80), (12, 48))])


def doorway(p):
    """A door that stands open in its frame."""
    p.poly([(14, 94), (14, 40), *curve((14, 40), (16, 4), (50, 4)), *curve((50, 4), (84, 4), (86, 40)), (86, 94), (74, 94), (74, 40), *curve((74, 40), (72, 16), (50, 16)), *curve((50, 16), (28, 16), (26, 40)), (26, 94)])
    p.poly([(26, 34), (56, 46), (56, 99), (26, 94)])
    p.disc(48, 70, 4.5, 0)


def climb(p):
    """Over the sill: an arrow that jumps a low wall."""
    p.rect(24, 50, 72, 61)
    p.rect(31, 66, 65, 98)
    p.path(curve((8, 74), (10, 12), (46, 12)) + curve((46, 12), (80, 12), (84, 44)), 13)
    p.poly([(64, 42), (100, 40), (86, 72)])


def stairs(p):
    p.poly([(6, 96), (6, 78), (30, 78), (30, 60), (53, 60), (53, 42), (76, 42), (76, 24), (98, 24), (98, 96)])


def upstairs(p):
    """Steps, and the arrow up."""
    stairs(p)
    p.poly([(26, 2), (48, 26), (33, 26), (33, 48), (19, 48), (19, 26), (4, 26)])


def downstairs(p):
    stairs(p)
    p.poly([(26, 50), (48, 26), (33, 26), (33, 4), (19, 4), (19, 26), (4, 26)])


ICONS = [sword, swords, spear, arrow, bow, hoof, wheel, boulder, crown, flame, fang, wing, drop, person, cuirass, shield, ward, shell, tide, boot, eye, coin, lens, lock, copy, pencil, bin, warn, check, cross, right, left, gear, book, scales, hourglass, shrine, flag, skull, star, chest, link, mix, cards, keep, stronger, weaker, smoke, snow, cloven, plaque, doorway, climb, upstairs, downstairs, shut_eye]


def drawn(f, size):
    p = Pen()
    f(p)
    return p.get(size)


if __name__ == "__main__":
    sheet = Image.new("L", (1560, 860), 28)
    for i, (_, f) in enumerate(MARKS):
        sheet.paste(drawn(f, 120), (10 + i * 129, 10))
        sheet.paste(drawn(f, 24), (58 + i * 129, 140))
    for i, f in enumerate(ICONS):
        sheet.paste(drawn(f, 88), (10 + i % 15 * 103, 190 + i // 15 * 135))
        sheet.paste(drawn(f, 24), (40 + i % 15 * 103, 285 + i // 15 * 135))
    sheet.save("build/ui/marks.png")
