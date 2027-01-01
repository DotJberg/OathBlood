"""The land of the Ryole: golden steppe and salt, trees with blue leaves, stones that do not touch the ground, and tall pale houses with folded roofs, brass ribs and thin arches."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from types import SimpleNamespace
from kit import *
import earth
from earth import *
from plants import *
from walls import *
from clutter import *
from homes import *  # last: its LOW is that of a house
from big import massif, plot, moss_on, broad_hill, hills, trees_of, ring_grass
from land_dwarves import grown, colour, tone

STEPPE = (0x6e5d2c, 0x857137, 0x9b8648)  # their grass
WHITE, PLINTH, FOLDS, BLUE = (0x8f897d, 0x99938a, 0x857f76), (0x6b6670, 0x757079, 0x615c66, 0x7d7780), (0x3d3f52, 0x47485c, 0x35374a, 0x514d5c, 0x3c4754), (0x2c4252, 0x426071, 0x5f7f8c)
LIGHT = 0x5f8794
def brass(rough=0.55): return paint(0x6e5933, metal=True, rough=rough)
def white(k=0): return paint(WHITE[k % 3], kind="ashlar", grain=0.10)
def glass(glow=0.0): return paint(0x3f5f6c if not glow else LIGHT, rough=0.12, glow=glow)


# ---------------------------------------------------------------- ground

def steppe():
    """Short golden grass that the wind combs, with a violet flower here and there."""
    h = 0.030 * waves(502, 0.7, 2.6); land(h, colour(0x4a4026, 0x594d2e, 0.5 + 0.4 * waves(503, 0.5)), tint_paint(0.95)); lawn(76000, 504, STEPPE, np.clip(0.82 + 0.3 * waves(505, 0.6), 0, 1), 0.085, height=h); lawn(1500, 506, (0x54486c, 0x655880), grown(507, 0.6, 0.9, 0.7), 0.075, height=h, thick=0.011); stones(70, 508, 0.014, PLINTH, height=h)


def sand_way():
    """Pale sand, raked in long lines by the wind, and by apprentices who had been late."""
    n = waves(511, 0.5, 3.2); y = (np.arange(GRID) + 0.5)[:, None] / GRID; rake = np.sin(2 * math.pi * 52 * y + 2.2 * n); h = 0.006 * rake + 0.010 * waves(512, 0.8); land(h, blend(colour(0x6e644e, 0x786d57, 0.5 + 0.35 * waves(513, 0.7)), hue(0x665b45), 0.30 * np.clip(-rake, 0, 1)), tint_paint(0.9)); stones(150, 514, 0.008, (0x8a8274, 0x6b6670), height=h)


def river(): water((0x281f13, 0x3b2f1e), 0x77643f, 0.42)
def sandbar(): ford(0x3a2f1f, (0x6b5e42, 0x857655, 0x574b33), 0x9a8a66, (0x8a8274, 0x787165, 0x6b6670))
def salt_pan():
    """A lake that dried: plates of salt with white seams, and brine that still stands between them and pulls at boots."""
    at, edge = cells(121, 521, 0.04); seam = np.exp(-(edge / 0.030) ** 2); wet = np.clip(1.5 * waves(522, 0.8, 1.6) + 0.10, 0, 1); C = colour(0x59554e, 0x656058, 0.5 + 0.4 * waves(523, 0.4)) * tone(at, 7, 0.06); C = blend(C, hue(0x817c70), 0.55 * seam * (1 - 0.7 * wet)); brine = colour(0x3a3b40, 0x48484c, 0.5 + 0.35 * waves(524, 0.6)); C = blend(C, brine, wet * (1 - 0.45 * seam)); land(0.030 * seam * (1 - wet) + 0.014 * (1 - wet), C, tint_paint(0.45)); stones(360, 525, 0.010, (0x858076, 0x78746a), seam * (1 - wet)); lawn(1600, 526, (0x6b4a4e, 0x7a5a58, 0x5e4046), np.clip(wet * (1 - wet) * 4, 0, 1) * grown(527, 0.5, 1, 0.2), 0.09)


def blue_litter(): forest_floor((0x443a26, 0x544930), (0x57502c, 0x686036, 0x776d42), (0x3b5262, 0x4c6675, 0x2f4454, 0x54486c), 12000, 38000)
def upland(): highland((0x564a2e, 0x655839), STEPPE, PLINTH[:3])


# ---------------------------------------------------------------- how they build

def lancet(wide, high, n=9):
    """The outline of a window that comes to a point: x and z from the middle of its sill."""
    a, s = wide / 2, high - wide * 0.95; q = np.linspace(0, math.pi / 3, n); right = [(a - 2 * a * (1 - math.cos(t)), s + wide * 0.95 * math.sin(t) / math.sin(math.pi / 3)) for t in q]; return [(-a, 0), (a, 0)] + right + [(-x, z) for x, z in right[-2::-1]]


def arch(x, y, z, wide, high, r, mat, foot=True):
    """A thin pointed arch, standing."""
    o = lancet(wide, high); line = [o[1], *o[2:], o[0]]; return tube([V((x + a, y, z + b)) for a, b in line], [r] * len(line), mat, seg=10, n=1)


class FoldedHouse(Timbered):
    """Pale plaster between brass ribs, windows that come to a point, and a roof folded out of slate like a letter."""
    wreck = FOLDS, (0.12, 0.16, 0.018), "ashlar"
    door_at, panes = (0, 1, 0), ((-0.9, 1), (0,))
    stone, wood = PLINTH, 0x5e5560; FLOOR, UPPER = (0x7f7868, 0x88816f, 0x767060), (0x756a6c, 0x7f7475, 0x6c6163); edge, high_foot = (0x3d3a48, 0x48455a), 0.13

    def setup(s): super().setup(); s.woods, s.wall = (0x5e5560, 0x6a606b, 0x524a55), white(); s.gold = brass()
    def ribs(s): return sorted({s.x0 + 0.04, s.x1 - 0.04, *(x + TILE / 2 for x in s.tiles[:-1])})

    def front(s, f, z, high, cut):
        foot = min(s.high_foot, high - 0.09) if f == 0 else 0.0
        for a, b in s.runs(f, 0.26):
            if f == 0: stonework(PLINTH, s.seed + int(a * 9), a, b, s.front_y - 0.012, -0.02, z + foot, WALL + 0.045, 0.13, 0.42)
            box((b - a, WALL - 0.03, high), ((a + b) / 2, s.front_y + 0.012, z + high / 2), white(f), 0)
        for x in s.ribs(): box((0.085, 0.09, high + (0.02 if f == 0 else 0.0)), (x, s.y0 + 0.035, z + high / 2), white(2), 0.012); cut or tube([V((x, s.y0 - 0.016, z)), V((x, s.y0 - 0.016, z + high))], [0.016, 0.016], s.gold, seg=10, n=1)
        if f and not cut: box((2 * s.x1 + 0.03, 0.09, 0.075), (0, s.y0 + 0.012, z - 0.005), paint(PLINTH[1], kind="ashlar"), 0.014); tube([V((s.x0 - 0.01, s.y0 - 0.040, z - 0.005)), V((s.x1 + 0.01, s.y0 - 0.040, z - 0.005))], [0.013, 0.013], s.gold, seg=8, n=1)
        if cut: return
        box((2 * s.x1, 0.075, 0.05), (0, s.y0 + 0.022, z + high - 0.03), white(2), 0.01); [s.lancet_window(x, z + 0.27, (3 * i + 2 * f + s.W) % 4 == 0) for i, x in enumerate(s.bays(f))]
        if f == 0: box((0.54, WALL - 0.05, high - 0.92), (s.door, s.front_y + 0.02, z + 0.92 + (high - 0.92) / 2), white(0), 0); spandrel(s.door, s.y0 + 0.040, z, lancet(0.50, 1.02), high, white(0)); s.doorway(z)

    def lancet_window(s, x, z, lit, y=None, day=False, wide=0.235, high=0.66):
        y = s.y0 if y is None else y; o = lancet(wide, high); mesh([(x + a, y - 0.012, z + b) for a, b in o], [tuple(range(len(o)))], paint(0x909a9e, glow=0.32) if day else paint(LIGHT, glow=0.50) if lit else paint(0x26343d, rough=0.15), smooth=False); m = brass() if not day else s.beam; arch(x, y - 0.020, z, wide + 0.02, high + 0.02, 0.017, m); beam((x, y - 0.022, z), (x, y - 0.022, z + high), 0.010, m, 0); [beam((x - wide / 2, y - 0.022, z + h), (x + wide / 2, y - 0.022, z + h), 0.009, m, 0) for h in (high * 0.30, high * 0.60)]; box((wide + 0.09, 0.06, 0.028), (x, y - 0.022, z - 0.018), paint(PLINTH[1], kind="ashlar"), 0.006)

    def doorway(s, z):
        x, y = s.door, s.y0; o = lancet(0.44, 0.96); place(plate(o, 0.04, paint(0x3f4a66, kind="leather", grain=0.35), 0.006), (x, y + 0.012, z)); arch(x, y - 0.022, z, 0.50, 1.02, 0.034, white(2)); arch(x, y - 0.040, z, 0.42, 0.93, 0.012, s.gold); [tube([V((x + 0.095 * math.cos(q) * k, y - 0.012, z + 0.60 + 0.095 * math.sin(q) * k)) for q in np.linspace(0, 6.283, 20)], [0.007] * 20, s.gold, seg=6, n=1) for k in (1.0, 0.55)]; ball((x, y - 0.014, z + 0.60), (0.026, 0.012, 0.026), paint(LIGHT, glow=0.7)); beam((x, y - 0.012, z + 0.02), (x, y - 0.012, z + 0.49), 0.008, s.gold, 0); ball((x + 0.13, y - 0.02, z + 0.42), 0.017, s.gold); s.step(); s.lamp(x + 0.40, y - 0.05, z + 0.80)

    def lamp(s, x, y, z, r=0.042): ball((x, y, z), (r, r, r * 1.35), paint(LIGHT, glow=0.8, rough=0.2)); [tube([V((x + r * 1.05 * math.cos(q), y + r * 1.05 * math.sin(q), z - r * 1.3)), V((x + r * 1.2 * math.cos(q), y + r * 1.2 * math.sin(q), z)), V((x, y, z + r * 1.7))], [0.006] * 3, s.gold, seg=6, n=3) for q in (0.8, 2.4, 3.9, 5.5)]
    def step(s): box((0.70, 0.18, 0.06), (s.door, s.y0 - 0.02, 0.02), paint(PLINTH[3], kind="ashlar"), 0.012)

    def floor(s, z, f):
        """Pale flags, laid across, with a ring of brass let into them."""
        s.tiles_(z, f); x, y, r = s.tiles[-1] * 0.45, (s.y0 + s.y1) / 2 - 0.25, 0.50 if s.W > 1 else 0.30; [tube([V((x + k * r * math.cos(q), y + k * r * math.sin(q), z + 0.001)) for q in np.linspace(0, 6.283, 60)], [(0.012, 0.004)] * 60, s.gold, seg=6, n=1, side=(1, 0, 0)) for k in (1.0, 0.90)]; [beam((x + r * 0.9 * math.cos(q), y + r * 0.9 * math.sin(q), z + 0.001), (x + r * 0.9 * math.cos(q + 2.356), y + r * 0.9 * math.sin(q + 2.356), z + 0.001), 0.010, s.gold, 0) for q in np.arange(8) * 0.7854 + 0.3927]

    def tiles_(s, z, f):
        w = 0.36; X, Y = np.meshgrid(np.arange(s.x0 + WALL + w / 2, s.x1 - WALL + w / 2, w), np.arange(s.y0 + WALL + w / 2, s.y1 - WALL + w / 2, w)); x, y = np.minimum(X, s.x1 - WALL - 0.02).ravel(), np.minimum(Y, s.y1 - WALL - 0.02).ravel(); rnd = np.random.default_rng(s.seed + f); l = s.light(f)(x, y); C = np.array([hue(h) for h in (s.UPPER if f else s.FLOOR)])[rnd.integers(3, size=len(x))] * l[:, None]; hexes = [int("%02x%02x%02x" % tuple(int(255 * (1.055 * v ** (1 / 2.4) - 0.055 if v > 0.0031 else 12.92 * v)) for v in np.clip(c, 0, 1)), 16) for c in C]; many(np.column_stack([x, y, np.full(len(x), z - 0.015)]), (w - 0.008, w - 0.008, 0.03), hexes, seed=s.seed + f, bevel=0.004); s.slab(z - 0.03, 0x3a3630)

    def sides(s, z, f): [box((WALL - 0.02, s.y1 - s.y0 - 0.10, LOW), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), white(1), 0) for k in (-1, 1)]
    def back(s, z, f):
        y = s.y1 - WALL; box((2 * s.x1, WALL, BACK_LOW), (0, s.back_y, z + BACK_LOW / 2), white(1), 0); box((2 * s.x1, 0.03, 0.12), (0, y - 0.010, z + 0.06), paint(PLINTH[0], kind="ashlar"), 0.006); [box((0.09, 0.06, BACK_LOW), (x, y - 0.02, z + BACK_LOW / 2), white(2), 0.01) for x in s.ribs()]; [s.lancet_window(x, z + 0.24, False, y, True, 0.23, 0.56) for x in s.bays(f, True)]

    def inside(s, z, f):
        y, wood = s.y1 - WALL, (0x5e5560, 0x6a606b, 0x524a55); cloth = (0x4a5a7a, 0x6a5a70, 0x54606a)
        for i, x in enumerate(s.tiles):
            what = ("engine", "desk", "books")[(i + s.W - 1) % 3] if f == 0 else ("bed", "books", "bed")[i % 3]
            if what == "engine": armillary(x, y - 0.26, z + 0.40, 0.20, s.gold); lathe([(0.15, 0), (0.05, 0.05), (0.035, 0.16), (0.05, 0.20), (0, 0.20)], s.gold, 28, (x, y - 0.26, z), raw=True); [flask(x + a, y - b, z, r, k) for a, b, r, k in ((0.42, 0.16, 0.085, 1), (0.58, 0.26, 0.065, 0), (-0.46, 0.18, 0.08, 0))]
            elif what == "desk": table(x + 0.02, y - 0.24, z, wood); bench(x + 0.02, y - 0.58, z, wood, 0.4); scroll(x - 0.12, y - 0.28, z + 0.295); s.lamp(x + 0.24, y - 0.16, z + 0.36, 0.035); flask(x + 0.58, y - 0.18, z, 0.085, 1)
            elif what == "books": shelf(x - 0.30, y - 0.10, z, wood); shelf(x + 0.18, y - 0.10, z, wood); [box((0.13, 0.10, 0.035), (x + 0.50, y - 0.20, z + 0.02 + 0.036 * j), paint(cloth[j % 3]), 0.004, (0, 0, 14 * j)) for j in range(5)]
            else: bed(x + (0.30 if i == 0 else -0.10), y - 0.25, z, wood, cloth[(i + f) % 3])
        s.way(z, f)
        for k, side in s.along(f): X, Y = side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05; lathe([(0.08, 0), (0.02, 0.03), (0.016, 0.22), (0.05, 0.25), (0, 0.25)], s.gold, 20, (X, Y, z), raw=True); s.lamp(X, Y, z + 0.31, 0.05)

    def chimneys(s): return ()
    def cover(s, r):
        """Small slates, blue and violet, in courses finer than anybody else's; over the seams strips of brass that rain has turned green, and wind has torn off in places."""
        r.shell(0x20212b, 0.04); r.tiles(FOLDS, s.seed, 0.095, 0.105, 0.016, moss=(0x4d5a4c, 0x5b6354, 0x605c66), rough=0.7, turn=1.6); rnd = random.Random(s.seed); green = [paint(h, rough=0.75) for h in (0x4a6259, 0x55695c, 0x3f544f)]
        for w in r.wings:
            for k in w.slopes:
                n = max(1, round(k.length / 1.05))
                for i in range(1, n):
                    for a in np.arange(0, 1, 0.125):
                        u = i / n * k.length; T = np.array([a, a + 0.12])
                        if rnd.random() < 0.80 and r.spots(k, w, np.array([u, u]), T).all(): beam(*[(*k.at(np.array(u + rnd.uniform(-0.006, 0.006)), np.array(q)), r.z + q * k.rise + 0.036) for q in T], 0.030, brass() if rnd.random() < 0.3 else rnd.choice(green), 0.004)
            (a, b), (c, d) = w.ridge(); n = max(2, round(math.hypot(c - a, d - b) / 0.42)); [tube([V((a + (c - a) * (i + e) / n, b + (d - b) * (i + e) / n, r.z + w.rise + 0.040 + rnd.uniform(-0.006, 0.006))) for e in (0.03, 0.97)], [0.034, 0.034], brass() if i % 4 == 1 else green[i % 3], seg=10, n=1) for i in range(n)]; [ball((x, y, r.z + w.rise + 0.10), (0.036, 0.036, 0.05), brass()) for x, y in ((a, b), (c, d))]

    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); r.edges(paint(PLINTH[2], kind="ashlar"), 0.045)
        for w in r.wings: w.axis == "y" and (r.gable(w, s.y0 + 0.045, s.wall), s.lancet_window(w.c, z + 0.03, True, s.y0 + 0.03, False, 0.17, w.rise * 0.62))


def armillary(x, y, z, r, mat, core=True):
    """Rings within rings, for asking the sky questions."""
    for i, (a, b, k) in enumerate(((80, 0, 1.0), (20, 35, 0.93), (55, -50, 0.86), (0, 0, 0.98))): place(tube([V((k * r * math.cos(q), k * r * math.sin(q), 0)) for q in np.linspace(0, 6.283, 49)], [r * 0.045] * 49, mat, seg=8, n=1, side=(0, 0, 1)), (x, y, z), (a, b, 0))
    core and ball((x, y, z), r * 0.30, paint(0x48626a, glow=0.05, rough=0.35))


def flask(x, y, z, r, k=0): ball((x, y, z + r * 0.95), (r, r, r * 0.95), paint((0x3a5560, 0x466a76)[k % 2], rough=0.14, glow=(0.0, 0.0)[k % 2])); lathe([(r * 0.30, r * 1.75), (r * 0.26, r * 2.25), (r * 0.36, r * 2.30), (r * 0.30, r * 2.45), (0, r * 2.45)], brass(), 18, (x, y, z), raw=True)
def scroll(x, y, z, turn=8): m = paint(0x9a9480); place([box((0.24, 0.16, 0.004), (0, 0, 0), m, 0), tube([V((-0.12, -0.08, 0.012)), V((-0.12, 0.08, 0.012))], [0.012, 0.012], m, seg=8, n=1), tube([V((0.12, -0.08, 0.012)), V((0.12, 0.08, 0.012))], [0.012, 0.012], m, seg=8, n=1), *[box((0.15, 0.004, 0.002), (0, -0.05 + 0.025 * i, 0.003), paint(0x4a4a5a), 0) for i in range(5)]], (x, y, z), (0, 0, turn))


class GlassHouse(FoldedHouse):
    """The same walls under a roof of panes, for those who work by daylight and those who grow things in winter."""
    door_at, panes = (0, 0, 2), ((-1, 0, 1), (0,))
    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x0 - 0.05, s.x1 + 0.05, RISE - 0.06)]
    def cover(s, r):
        r.shell(0x1f2a30, 0.06); rnd = np.random.default_rng(s.seed)
        for w in r.wings:
            for k in w.slopes:
                n, m = round(k.length / 0.255), round(math.hypot(k.run, k.rise) / 0.34); U, T = np.meshgrid((np.arange(n) + 0.5) / n * k.length, (np.arange(m) + 0.5) / m); U, T = U.ravel(), T.ravel(); P = k.at(U, T); many(np.column_stack([P, r.z + T * k.rise + 0.004]), (k.length / n - 0.02, math.hypot(k.run, k.rise) / m - 0.02, 0.012), (0x2c3c44, 0x35474f, 0x26343c, 0x4a585a, 0x39483f, 0x1b2226), basis=k.basis(), turn=1.1, seed=s.seed, rough=0.28, bevel=0.002)
                for i in range(n + 1): u = i / n * k.length; a, b = k.at(np.array(u), np.array(-0.01)), k.at(np.array(u), np.array(1.0)); beam((*a, r.z + 0.014), (*b, r.z + k.rise + 0.014), 0.030 if i % 3 == 0 else 0.018, brass(), 0.002)
                for j in range(m + 1): a, b = k.at(np.array(0.0), np.array(j / m)), k.at(np.array(k.length), np.array(j / m)); beam((*a, r.z + j / m * k.rise + 0.012), (*b, r.z + j / m * k.rise + 0.012), 0.020, brass(), 0.002)
            (a, b), (c, d) = w.ridge(); tube([V((a, b, r.z + w.rise + 0.03)), V((c, d, r.z + w.rise + 0.03))], [0.032, 0.032], brass(), seg=12, n=1); n = 2 * s.W; [(tube([V((a + (c - a) * (i + 0.5) / n, b, r.z + w.rise)), V((a + (c - a) * (i + 0.5) / n, b, r.z + w.rise + 0.16))], [0.012, 0.008], brass(), seg=8, n=1), ball((a + (c - a) * (i + 0.5) / n, b, r.z + w.rise + 0.18), 0.026, brass())) for i in range(n)]


class StarTower(FoldedHouse):
    """One room on each floor, and a brass eye at the top that is never quite closed."""
    def wings(s): return [Wing("y", 0, s.x1 + 0.05, s.y0 - 0.05, s.y1 + 0.05, RISE, hip=(s.y1 - s.y0) / 2 - 0.05)]
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def roof(s, z):
        m, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.03, (s.y1 - s.y0) / 2 + 0.03; box((2 * X, 2 * Y, 0.09), (0, m, z + 0.01), paint(PLINTH[1], kind="ashlar"), 0.02); n = 16; rows = [(1.0, 0.05), (0.98, 0.20), (0.86, 0.42), (0.62, 0.62), (0.32, 0.74), (0.10, 0.78)]; q = np.linspace(0, 6.283, n + 1)[:-1] + 0.196; sq = (np.abs(np.cos(q)) ** 3 + np.abs(np.sin(q)) ** 3) ** (-1 / 3)
        P = np.concatenate([np.stack([np.cos(q) * sq * k * (X - 0.04) * (1 - 0.035 * (np.arange(n) % 2)), m + np.sin(q) * sq * k * (Y - 0.06) * (1 - 0.035 * (np.arange(n) % 2)), 0 * q + z + h], 1) for k, h in rows]); F = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n) if not (j in (11, 12) and i < 4)]); C = np.array([hue(FOLDS[(j * 3 + i) % 5]) for i in range(len(rows)) for j in range(n)]); solid(P, F, tint_paint(0.5), tint=C).data.shade_flat(); [tube([V(P[i * n + j]) + V((0, 0, 0.008)) for i in range(len(rows))], [0.012] * len(rows), brass(), seg=6, n=2) for j in range(n)]; aim(lathe([(0.0, 0.0), (0.17, 0.0), (0.17, 0.42), (0.21, 0.44), (0.21, 0.78), (0.24, 0.80), (0.24, 0.86), (0.19, 0.86), (0.0, 0.80)], brass(), 32, raw=True), (0, m - 0.05, z + 0.24), (0.12, -0.75, 0.62)); aim(lathe([(0.19, 0.86), (0.12, 0.885), (0.0, 0.895)], paint(0x16263a, rough=0.06), 32, raw=True), (0, m - 0.05, z + 0.24), (0.12, -0.75, 0.62)); ball((0, m, z + 0.80), (0.05, 0.05, 0.07), brass())
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); flask(s.x1 - 0.27, y - 0.17, z, 0.09, 1); [box((0.13, 0.10, 0.035), (0.06, y - 0.16, z + 0.02 + 0.036 * j), paint((0x4a5a7a, 0x6a5a70, 0x54606a)[j % 3]), 0.004, (0, 0, 14 * j)) for j in range(4)]


# ---------------------------------------------------------------- what grows

AZURE = dict(greens=BLUE, bark=0x7d776c, spread=0.21, clear=0.44, thick=0.024)
def hover(x, y, z, r, seed): return boulder((x, y, z), (r, r * 0.9, r * 1.15), seed, paint(PLINTH[seed % 4], kind="ashlar", grain=0.2), 1.0)
def forest(): woods(((tree, -0.36, 0.60, 2.80, AZURE), (tree, 0.42, 0.90, 3.10, dict(AZURE, greens=(0x31385a, 0x4a5276, 0x69708f))), (tree, 0.48, -0.26, 2.25, AZURE)), 123, (), (), STEPPE)
def forest_2(): look = dict(AZURE, spread=0.105, clear=0.24, thick=0.016, clumps=22, each=560, leaf=0.026); woods(((tree, -0.50, 0.55, 2.95, look), (tree, -0.02, 0.95, 3.30, look), (tree, 0.50, 0.60, 3.00, dict(look, greens=(0x31385a, 0x4a5276, 0x69708f))), (tree, 0.20, -0.25, 2.45, look)), 124, (), (), STEPPE)
def forest_3(): woods(((tree, -0.44, 0.82, 2.95, AZURE), (tree, 0.50, 0.60, 2.65, dict(AZURE, greens=(0x31385a, 0x4a5276, 0x69708f)))), 125, (), (), STEPPE); [hover(x, y, z, r, i) for i, (x, y, z, r) in enumerate(((-0.10, -0.30, 0.62, 0.20), (0.26, -0.42, 0.36, 0.11), (-0.42, -0.45, 0.30, 0.09), (0.06, -0.18, 1.05, 0.10)))]
def violets(front=False): wheat(front, (0x4c5638, 0x5a6442, 0x67704e), 0.76, 3300, 47, ears=(0x4c465c, 0x59526a, 0x676078), big=1.55)
def clipped(sides): hedge(sides, (0x2f4350, 0x47616e, 0x627e88), (0x8d8a94, 0.040))
def pale_wall(sides): wall(sides, ((0x77717a, 0x827b84, 0x6c6670, 0x8a848c, 0x747079), (0x8d877c, 0x979186, 0x827c72), (0x5b5664, 0x65606f, 0x514c5a)))


def pane_arm(axis, way, reach):
    """A parapet of pale stone with a brass rail, and a pane of light set into every field."""
    L = reach or LENGTH[axis] / 2; put = lambda u, v, z, size, mat, b=0.0: box(size if axis == 0 else (size[1], size[0], size[2]), along(axis, u * way, v, z), mat, b); put(L / 2, 0, 0.05, (L + 0.004, 0.27, 0.13), paint(PLINTH[0], kind="ashlar")); put(L / 2, 0, 0.29, (L + 0.004, 0.13, 0.36), white(1)); put(L / 2, 0, 0.485, (L + 0.004, 0.23, 0.065), paint(PLINTH[3], kind="ashlar")); tube([V(along(axis, 0, 0, 0.535)), V(along(axis, (L + 0.01) * way, 0, 0.535))], [0.024, 0.024], brass(), seg=10, n=1); n = 2 if axis == 0 else 3; step = LENGTH[axis] / 2 / n
    for i in range(n + 1): u = i * step; u <= L + 0.01 and put(u, 0, 0.27, (0.10, 0.21 + 0.003 * way, 0.46 + 0.002 * way), white(2), 0.012)  # the neighbour's pillar stands in the same place: no two faces in one plane
    for i in range(n):
        u = (i + 0.5) * step
        if u + step * 0.4 > L or axis: continue
        put(u, -0.062, 0.285, (step * 0.62, 0.014, 0.22), paint(0x4f7888, rough=0.12, glow=0.06)); [put(u, -0.070, 0.285 + k * 0.115, (step * 0.68, 0.018, 0.018), brass()) for k in (-1, 1)]; [put(u + k * step * 0.33, -0.070, 0.285, (0.018, 0.018, 0.24), brass()) for k in (-1, 1)]
    grass_line(axis, 0, (L + 0.03) * way, 0.16, 120, 290 + 2 * axis + way)


def pane_middle(sides):
    if not straight(sides) or not sides:
        for x in ((-0.44, 0.44) if not sides else (0,)): box((0.276, 0.276, 0.56), (x, 0, 0.27), white(2), 0.016); box((0.33, 0.33, 0.07), (x, 0, 0.565), paint(PLINTH[3], kind="ashlar"), 0.014); ball((x, 0, 0.655), 0.068, brass())


# ---------------------------------------------------------------- what lies about

def floating(seed=67):
    """Stones that were asked to rise during a lecture. Nobody has asked them to come down."""
    for i, (x, y, z, r, h) in enumerate(((-0.26, 0.18, 0.70, 0.33, 0.52), (0.36, 0.26, 0.82, 0.28, 0.44), (0.12, -0.16, 0.40, 0.19, 0.28), (-0.60, -0.06, 0.36, 0.12, 0.18), (0.62, -0.10, 0.44, 0.10, 0.15))): boulder((x, y, z), (r, r, h), seed + i, paint(PLINTH[i % 4], kind="ashlar", grain=0.2), 1.0)
    q = np.linspace(0, 6.283, 60); tube([V((0.60 * math.cos(a), 0.08 + 0.52 * math.sin(a), 0.012)) for a in q], [(0.020, 0.010)] * 60, brass(), seg=6, n=1); tube([V((0.50 * math.cos(a), 0.08 + 0.43 * math.sin(a), 0.010)) for a in q], [(0.010, 0.006)] * 60, paint(0x3f5f68, rough=0.5), seg=6, n=1); [crag((0.6 * math.cos(a), 0.08 + 0.5 * math.sin(a), 0.03), 0.05, i, paint(PLINTH[i % 4], kind="ashlar")) for i, a in enumerate((0.4, 1.7, 3.0, 3.9, 5.2))]; patch(1.0, 1.0, (0x4a4026, 0x594d2e, 0x3f3722), seed, 900, 0.03); grass_round(((0, 0.08, 0.62),) * 2, seed)


def pale_rocks(): rocks_group(PLINTH[:3], 77, rock=wind_cut, at=((0.10, 0.18, 0.50, (0.52, 0.42, 0.95)), (-0.48, 0.02, 0.25, (0.27, 0.25, 0.50)), (0.56, -0.20, 0.10, (0.20, 0.19, 0.27))))
def old_sphere(seed=69):
    """A sphere of rings, taller than a man, fallen out of use and half out of its stand."""
    g = brass(0.55); armillary(0.0, 0.20, 0.72, 0.50, g, core=False); ball((0, 0.20, 0.72), 0.13, paint(0x4f7888, rough=0.15, glow=0.08)); lathe([(0.34, 0), (0.32, 0.10), (0.20, 0.14), (0.14, 0.24), (0.17, 0.28), (0, 0.28)], paint(PLINTH[1], kind="ashlar"), 8, (0, 0.20, 0), raw=True); beam((-0.50, 0.44, 0.98), (0.50, -0.04, 0.46), 0.030, g); [box((0.30, 0.16, 0.13), (x, y, 0.06), paint(PLINTH[i], kind="ashlar"), 0.02, (0, 0, t)) for i, (x, y, t) in enumerate(((-0.52, 0.02, 20), (0.54, 0.08, -35), (0.30, -0.26, 60)))]; tube([V((-0.40 + 0.18 * math.cos(q), -0.22 + 0.18 * math.sin(q), 0.025 + 0.02 * math.sin(q))) for q in np.linspace(0, 4.6, 24)], [0.018] * 24, g, seg=8, n=1); grass_round(((0, 0.15, 0.34), (-0.52, 0, 0.16), (0.54, 0.05, 0.18), (0.3, -0.26, 0.16)), seed)


def case(x, y, z, w, d, h, turn=0, k=0): m, g = paint((0x5a4a58, 0x4a526a, 0x6a6058)[k % 3], kind="leather", grain=0.5), brass(); return place([box((w, d, h), (0, 0, h / 2), m, 0.014), *[box((w + 0.012, 0.022, 0.022), (0, e * d / 2, v), g, 0.004) for e in (-1, 1) for v in (0.012, h - 0.012, h * 0.70)], *[box((0.024, 0.024, h + 0.01), (a * w / 2, b * d / 2, h / 2), g, 0.005) for a in (-1, 1) for b in (-1, 1)], box((0.05, 0.02, 0.06), (0, -d / 2 - 0.008, h * 0.68), g, 0.005)], (x, y, z), (0, 0, turn))
def baggage(seed=1): case(-0.42, 0.14, 0, 0.44, 0.32, 0.32, 4, 0); case(0.10, 0.16, 0, 0.50, 0.30, 0.28, -5, 1); case(-0.16, 0.16, 0.33, 0.38, 0.26, 0.22, 9, 2); case(0.56, 0.02, 0, 0.26, 0.26, 0.38, 14, 0); aim(lathe([(0.045, 0), (0.045, 0.34), (0.060, 0.35), (0.060, 0.62), (0.072, 0.63), (0.072, 0.67), (0, 0.66)], brass(), 24, raw=True), (-0.50, -0.26, 0.075), (1, -0.12, 0.05)); [scroll(0.24, -0.24, 0.02, 24), scroll(0.44, -0.32, 0.02, -30)]; flask(0.64, -0.24, 0, 0.075, 1); grass_round(((-0.42, 0.08, 0.24), (0.10, 0.1, 0.25), (0.56, 0, 0.17), (-0.2, -0.28, 0.2)), 81)
def carboys(seed=2):
    """Caught daylight, for the cannon. It is packed in straw, and there is a list of who may touch it."""
    from land_humans import hay
    for i, (x, y, r) in enumerate(((-0.46, 0.14, 0.185), (-0.04, 0.18, 0.195), (0.38, 0.14, 0.185), (0.62, -0.18, 0.12), (-0.24, -0.24, 0.13))): lathe([(r * 0.95, 0), (r * 1.08, r * 0.5), (r * 1.12, r * 0.85), (r * 1.02, r * 0.85), (0, r * 0.4)], paint(0x6a5838, kind="leather", grain=0.9), 28, (x, y, 0), wobble=lambda q, k: 1 + 0.02 * math.sin(24 * q), raw=True); flask(x, y, 0.25 * r, r, (i + 1) % 2)
    hay((0.16, -0.30), 160, (0.20, 0.13, 0.05), 5); grass_round(((-0.46, 0.1, 0.2), (-0.04, 0.14, 0.2), (0.38, 0.1, 0.2), (0.62, -0.18, 0.13), (-0.24, -0.24, 0.14)), 82)
def library(seed=3):
    """Books on the move, with a chair for whoever has to guard them."""
    rnd = random.Random(seed); col = (0x4a5a7a, 0x6a4a5a, 0x54606a, 0x6a5f48, 0x3f4a4a)
    for x, y, n in ((-0.52, 0.12, 8), (-0.24, 0.16, 11), (0.05, 0.13, 9), (0.34, 0.16, 12), (0.60, 0.06, 6), (-0.36, -0.20, 4), (0.20, -0.24, 5)):
        for j in range(n): w, d = rnd.uniform(0.21, 0.27), rnd.uniform(0.16, 0.20); t = rnd.uniform(-14, 14); z = 0.024 + 0.049 * j; place([box((w, d, 0.046), (0, 0, 0), paint(col[rnd.randrange(5)]), 0.006), box((w - 0.02, 0.006, 0.030), (0.0, -d / 2 - 0.0005, 0), paint(0x9a9480), 0)], (x, y, z), (0, 0, t))
    scroll(-0.06, -0.30, 0.02, 15); scroll(0.48, -0.34, 0.02, -22); grass_round(((-0.52, 0.08, 0.16), (-0.24, 0.1, 0.16), (0.05, 0.08, 0.16), (0.34, 0.1, 0.16), (0.6, 0.02, 0.15)), 83)


def lens(seed=1): cluster(90, 0.6, 0.7, seed, STEPPE, 0.07); place([lathe([(0, 0.016), (0.075, 0.010), (0.095, 0), (0, -0.01)], paint(0x6f9aa8, rough=0.08, glow=0.05), 32, raw=True), tube([V((0.098 * math.cos(q), 0.098 * math.sin(q), 0)) for q in np.linspace(0, 6.283, 33)], [0.012] * 33, brass(), seg=8, n=1), tube([V((0.10, 0, 0)), V((0.27, 0.02, 0))], [0.013, 0.016], brass(), seg=8, n=1)], (-0.06, 0.02, 0.05), (14, -8, 25))
def papers(seed=2): cluster(80, 0.6, 0.7, seed, STEPPE, 0.07); scroll(-0.10, 0.08, 0.035, 20); scroll(0.12, -0.10, 0.035, -50); scroll(0.02, -0.24, 0.03, 80)
def risen(seed=3): cluster(130, 0.7, 0.8, seed, STEPPE, 0.085); [crag((x, y, z), r, i, paint(PLINTH[i % 4], kind="ashlar")) for i, (x, y, z, r) in enumerate(((-0.06, 0.04, 0.14, 0.055), (0.10, -0.04, 0.10, 0.034), (0.02, 0.12, 0.21, 0.026), (-0.17, -0.09, 0.07, 0.024)))]
def gear(seed=4): cluster(90, 0.6, 0.7, seed, STEPPE, 0.07); n = 14; o = [(r * math.cos(q), r * math.sin(q)) for i in range(n) for r, q in ((0.115, (i - 0.25) / n * 6.283), (0.145, (i - 0.16) / n * 6.283), (0.145, (i + 0.16) / n * 6.283), (0.115, (i + 0.25) / n * 6.283))]; place([plate(o, 0.022, brass(0.55), 0.003), place(lathe([(0.03, -0.016), (0.045, -0.016), (0.045, 0.016), (0.03, 0.016)], brass(), 20, raw=True), (0, 0, 0), (90, 0, 0))], (0, 0.02, 0.045), (76, 10, 20))
def blue_leaves(seed=5): g = np.random.default_rng(seed); n = 520; q, r = g.uniform(0, 6.28, n), np.abs(g.normal(0, 0.17, n)); leafy(np.column_stack([np.cos(q) * r, np.sin(q) * r * 1.4, 0.02 + 0.05 * np.exp(-(r / 0.15) ** 2) * g.random(n)]), np.tile((0, 0, 1.0), (n, 1)), 0.030, (0x2f4454, 0x46606e, 0x54486c), seed); cluster(60, 0.8, 0.9, seed, STEPPE, 0.07)


# ---------------------------------------------------------------- big things

def arcade(seed=81):
    """What is left of a gallery: arches so thin that they should have fallen first."""
    p = plot(3, 2); m = [white(i) for i in range(3)]; rnd = random.Random(seed); y = p.mid + 0.25; patch(4.3, 4.3, (0x4a4026, 0x594d2e, 0x6b6660), seed, 6000, 0.05, shape=lambda u, v: (u, v + p.mid)); stonework(PLINTH, seed, -p.x + 0.05, p.x - 0.05, y, -0.02, 0.24, 0.62, 0.13, 0.45)
    for i, x in enumerate((-1.68, -0.56, 0.56, 1.68)): h = (2.0, 2.0, 2.0, 1.15)[i]; [box((0.24, 0.24, 0.12), (x, y + k, 0.28), m[1], 0.02) for k in (0,)]; lathe([(0.095, 0.30), (0.080, 0.45), (0.075, h * 0.72), (0.12, h * 0.78), (0.12, h * 0.82), (0, h * 0.82)], m[i % 3], 24, (x, y, 0), raw=True)
    for i, x in enumerate((-1.12, 0.0)): [arch(x, y + d, 1.55, 1.12, 1.02, 0.055, m[1]) for d in (-0.07, 0.07)]; arch(x, y - 0.13, 1.58, 1.0, 0.90, 0.016, brass())
    tube([V((0.56, y, 1.60)), V((0.62, y, 1.95)), V((0.78, y, 2.20))], [0.075, 0.065, 0.045], m[2], seg=12)
    for i, (x, v, z, r, h) in enumerate(((1.10, 0.9, 1.35, 0.26, 0.34), (1.50, 0.4, 0.95, 0.20, 0.26), (1.15, -0.1, 0.55, 0.15, 0.2), (-1.7, -0.7, 0.45, 0.15, 0.2), (0.25, 0.85, 0.75, 0.24, 0.30))): boulder((x, p.mid + v, z), (r, r, h), seed + i, paint(PLINTH[i % 4], kind="ashlar", grain=0.2), 1.0)
    many([(rnd.uniform(-1.9, 1.9), p.y0 + rnd.uniform(0.2, 1.4), 0.08) for _ in range(24)], [(rnd.uniform(0.15, 0.42), rnd.uniform(0.12, 0.26), rnd.uniform(0.10, 0.18)) for _ in range(24)], (*PLINTH, *WHITE), turn=np.array([(rnd.uniform(-16, 16), rnd.uniform(-16, 16), rnd.uniform(0, 180)) for _ in range(24)]), seed=seed); [aim(lathe([(0.075, 0), (0.078, 0.8), (0, 0.8)], m[0], 24, raw=True), (-0.9, p.y0 + 0.75, 0.10), (1, -0.25, 0.02))]; tree(-1.55, p.y1 - 0.55, 2.5, 4, **AZURE); bush(1.55, p.y1 - 0.5, 0.30, 5, BLUE); ring_grass(p, seed, 100)


def orb(c, r):
    """A ball of old glass: deep, with clouds in it, and a light somewhere that is nearly out."""
    q, t = np.meshgrid(np.linspace(0, 6.283, 72), np.linspace(0, math.pi, 40)); X, Y, Z = np.sin(t) * np.cos(q), np.sin(t) * np.sin(q), np.cos(t); w = np.sin(3 * X + 2 * np.sin(2.5 * Z + 1) + 1) + np.sin(5 * Z + 2 * np.sin(3 * X)) + 0.5 * np.sin(11 * X + 7 * Z); C = blend(blend(hue(0x0e1b22), hue(0x33535c), np.clip(0.45 + 0.3 * w, 0, 1)), hue(0x86a4a2), 0.75 * np.clip(1 - np.hypot(X + 0.15, Z + 0.25) * 1.6, 0, 1) * np.clip(0.8 + 0.3 * w, 0, 1)); i = (np.arange(39)[:, None] * 72 + np.arange(71)).ravel(); return place(solid(np.stack([X, Y, Z], -1).reshape(-1, 3) * r, np.stack([i, i + 72, i + 73, i + 1], 1), tint_paint(0.10), tint=np.clip(C, 0.003, 1).reshape(-1, 3)), c)


def dais(x, y, tiers, seed, long=1.0, hexes=PLINTH):
    """Steps of cut blocks round a middle, chipped and settled. `tiers` are (radius, foot, height), `long` stretches them in depth."""
    g = np.random.default_rng(seed); at, size, turn = [], [], []
    for j, (r, z, h) in enumerate(tiers):
        inner = tiers[j + 1][0] - 0.12 if j + 1 < len(tiers) else 0.0; n = round(6.283 * r * (1 + long) / 2 / 0.44); a = np.linspace(0, 6.283, 720); arc = np.append(0, np.cumsum(np.hypot(np.diff(np.cos(a)), long * np.diff(np.sin(a))))); q = np.interp((np.arange(n) + 0.5 * (j % 2) + g.uniform(-0.12, 0.12, n)) / n * arc[-1] % arc[-1], arc, a); d = min(r - inner, 0.42)
        for b in q:
            if g.random() < 0.05: continue
            nx, ny = np.cos(b) * long, np.sin(b); l = math.hypot(nx, ny); nx, ny = nx / l, ny / l; at.append((x + r * np.cos(b) - nx * d / 2, y + r * long * np.sin(b) - ny * d / 2, z + h / 2 + g.normal(0, 0.008))); size.append((arc[-1] * r / n - 0.012, d * g.uniform(0.93, 1.04), h)); turn.append((g.normal(0, 1.1), g.normal(0, 1.1), math.degrees(math.atan2(ny, nx)) + 90))
        R0 = r - d + 0.06
        for u in np.arange(-R0, R0, 0.36):  # flags within
            for v in np.arange(-R0 * long, R0 * long, 0.46): ((u + 0.18) / R0) ** 2 + ((v + 0.23) / R0 / long) ** 2 < 1.0 and ((u + 0.18) / max(inner, 0.01)) ** 2 + ((v + 0.23) / max(inner, 0.01) / long) ** 2 > 0.6 and (at.append((x + u + 0.18, y + v + 0.23, z + h / 2 - 0.012 + g.normal(0, 0.006))), size.append((0.345, 0.445, h)), turn.append((g.normal(0, 0.8), g.normal(0, 0.8), g.normal(0, 1.2))))
        core = lathe([(r - 0.10, z), (r - 0.10, z + h - 0.04), (0, z + h - 0.04)], paint(0x3a3630), 40, raw=True, smooth=False); core.scale.y, core.location = long, (x, y, 0)
    o = many(at, size, hexes, turn=np.array(turn), seed=seed, bevel=0.028, grain=0.25); o["rock"] = 1; bpy.context.view_layer.update(); moss_on([o], 260, (0x57502c, 0x686036, 0x4d5434), seed, 0.04, 0.9); return o


def orrery(seed=82):
    """The old academy's sphere, on its three legs. It still turns a little every night."""
    p = plot(2, 2); g = brass(0.5); y = p.mid + 0.25; patch(2.8, 4.7, (0x4a4026, 0x594d2e, 0x6b6660), seed, 4800, 0.05, shape=lambda u, v: (u, v + p.mid)); dais(0, y, ((1.22, 0.0, 0.16), (1.00, 0.16, 0.16), (0.78, 0.32, 0.14)), seed, 1.25)
    c = V((0, y, 1.62)); armillary(*c, 0.98, g, core=False); [tube([V((0.78 * math.cos(a), y + 0.78 * math.sin(a), 0.44)), V((0.70 * math.cos(a), y + 0.70 * math.sin(a), 0.80)), V((0.88 * math.cos(a), y + 0.80 * math.sin(a), 1.22))], [0.075, 0.050, 0.040], g, seg=12) for a in (0.5, 2.6, 4.71)]; orb(c, 0.25); [ball(c + V((d * math.cos(a), d * math.sin(a), h)), r, paint(h_, rough=0.35)) for d, a, h, r, h_ in ((0.52, 5.3, 0.10, 0.085, 0x7a5a3a), (0.66, 3.9, -0.20, 0.105, 0x5a6a5a), (0.74, 0.9, 0.22, 0.07, 0x7a7484))]
    rnd = random.Random(seed); [hover(x, p.mid + v, z, r, i) for i, (x, v, z, r) in enumerate(((-1.05, -1.35, 0.35, 0.18), (1.05, -1.15, 0.50, 0.15), (0.75, -1.65, 0.28, 0.10), (-0.70, -1.75, 0.22, 0.08), (1.08, 1.7, 0.6, 0.18)))]; [flask(x, p.y0 + v, 0, r, i) for i, (x, v, r) in enumerate(((-0.25, 0.35, 0.10), (0.02, 0.28, 0.08)))]; ring_grass(p, seed, 100)


def sundial(seed=83):
    """A dial for giants on its hill of steps, laid out by surveyors. The shadow is right. The hours are their own."""
    p = plot(3, 3); m = p.mid; tiers = ((1.95, 0.0, 0.24), (1.62, 0.24, 0.24), (1.29, 0.48, 0.24), (0.96, 0.72, 0.24)); dais(0, m, tiers, seed, 1.5, (*PLINTH, 0x80796e, 0x746e66)); top = 0.965; at = lambda a, k, h=top: V((math.cos(a) * k * 0.96, m + math.sin(a) * k * 1.44, h))
    [beam(at(a, 0.70), at(a, 0.93), 0.050 if i % 3 == 0 else 0.024, brass(), 0.004) for i, a in enumerate(np.linspace(0, 6.283, 25)[:-1]) if i not in (5, 14, 20)]; [tube([at(a, 0.66) for a in np.linspace(b, b + 1.75, 24)], [(0.022, 0.012)] * 24, brass(), seg=6, n=1) for b in (0.2, 2.3, 4.4)]
    hours = [split_stone((1.78 * math.cos(a), m + 2.68 * math.sin(a), 0.26), (0.17, 0.17, h), seed + i, paint(PLINTH[i % 4], kind="ashlar", grain=0.25)) for i, (a, h) in enumerate(((0.35, 0.62), (1.05, 0.72), (2.1, 0.66), (2.8, 0.60), (3.5, 0.50), (4.15, 0.30), (5.3, 0.46), (5.95, 0.56)))]  # one for each hour that is still kept
    n = 9
    for i in range(n):  # the hand, built in courses, each shorter than the one below
        h = 0.27; z = top + 0.13 + i * h; a, b = m - 1.12 + 2.05 * (i / n) ** 1.05, m + 1.12; k = 0.36 - 0.022 * i; c = max(1, round((b - a) / 0.55)); many([(0.006 * math.sin(5 * i), a + (b - a) * (j + 0.5) / c, z) for j in range(c)], (k, (b - a) / c - 0.010, h - 0.006), (*WHITE, 0x7b756d), turn=0.7, seed=seed + i, bevel=0.024, grain=0.2)
    tube([V((0, m - 1.20, top + 0.22)), V((0, m + 0.98, top + 0.32 + n * 0.27))], [0.045, 0.035], brass(), seg=10, n=1); ball((0, m + 1.02, top + 0.42 + n * 0.27), 0.10, brass()); moss_on(hours, 24, (0x57502c, 0x686036, 0x4d5434), seed, 0.04, 0.6)
    [hover(x, m + v, z, r, i) for i, (x, v, z, r) in enumerate(((-0.95, 0.9, 1.75, 0.24), (1.00, 0.4, 1.60, 0.20)))]; tree(-1.62, p.y1 - 0.45, 2.3, 7, **AZURE); tree(1.65, p.y1 - 0.40, 2.0, 8, **AZURE); ring_grass(p, seed, 90)


def skiff(seed=84):
    """A sky-skiff that has come down for repairs, and hangs a hand above its trestles out of habit."""
    from land_tidefolk import hull
    hull((-0.05, 0.10, 0.62), 2.5, 0.42, 0.30, seed, hexes=(0x8a8478, 0x958f84, 0x7f796e, 0x4a526a, 0x8f897d), rows=6, sheer=0.20, thick=0.02); g = brass(); box((1.9, 0.52, 0.02), (-0.05, 0.10, 0.46), paint(0x4a4550), 0); [box((0.14, 0.72, 0.03), (x, 0.10, 0.58), paint(0x5e5560, kind="leather", grain=0.7), 0.006) for x in (-0.7, 0.45)]; armillary(-0.15, 0.10, 0.74, 0.17, g); [(beam((x, -0.22, 0.0), (x, 0.0, 0.27), 0.05, timber(0x6a606b)), beam((x, 0.40, 0.0), (x, 0.18, 0.27), 0.05, timber(0x6a606b)), beam((x, -0.12, 0.26), (x, 0.32, 0.26), 0.055, timber(0x524a55))) for x in (-0.70, 0.60)]; aim(lathe([(0.05, 0), (0.05, 0.30), (0.075, 0.32), (0.075, 0.36), (0, 0.34)], g, 20, raw=True), (0.72, -0.10, 0.80), (0.8, -0.5, 0.15)); case(-1.05, -0.60, 0, 0.36, 0.26, 0.26, 12, 1); flask(1.02, -0.52, 0, 0.11, 1); flask(1.22, -0.42, 0, 0.08, 0); scroll(-0.60, -0.72, 0.02, -12); grass_round(((-0.70, -0.22, 0.08), (0.60, -0.22, 0.08), (-1.05, -0.6, 0.2), (1.02, -0.52, 0.12)), seed)


def white_edge(i, x, y, turn, g, p):
    """The white kerb of whatever stood here. Some of its lamps still burn."""
    lathe([(0.11, 0), (0.11, 0.26), (0.085, 0.30), (0, 0.30)], white(i), 20, (x, y, 0), raw=True) and ball((x, y, 0.33), (0.065,) * 3, glass(0.6 if g.random() < 0.6 else 0.0)) if i % 7 == 0 else g.random() > 0.06 and place(box((0.345, 0.14, 0.20), (0, 0, 0), white(i), 0.045), (x, y, 0.07), (0, 0, turn))
KNOLL = dict(edge=white_edge, step=0.35, rock=wind_cut, turf=(0x857845, 0x9f9058, 0xb4a56c, 0xc2b47e), soil_=(0x4a4026, 0x625535), stone=PLINTH[:3])
pile = lambda W, H, high, seed, peaks=(), **k: massif(W, H, high, seed, PLINTH, wind_cut, moss=STEPPE, **k)
SKYTREE = dict(greens=(0x263a4a, 0x3d5969, 0x597a88), bark=0x7d776c, ground=(0x443a26, 0x544930, 0x5a502e, 0x4a5562))
BIG = {"rocks-2x1": lambda: pile(2, 1, 1.0, 111, peaks=((0.35, 0.2, 1.0), (-0.5, 0.1, 0.8))), "rocks-2x2": lambda: pile(2, 2, 1.55, 113, peaks=((-0.15, 0.35, 1.0), (0.55, 0.05, 0.72))), "rocks-2x2b": orrery, "rocks-3x2": lambda: pile(3, 2, 1.7, 115, peaks=((-0.30, 0.30, 1.0), (0.55, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": arcade, "rocks-3x3": lambda: pile(3, 3, 2.0, 118, peaks=((0.10, 0.35, 1.0), (-0.60, 0.05, 0.62), (0.60, -0.25, 0.55))), "rocks-3x3b": sundial,
       **trees_of("great-tree", 2, 2, seed=84, **SKYTREE), **trees_of("great-tree", 3, 3, seed=89, **SKYTREE), **hills(111, **KNOLL), "crates-2x1": skiff}
GROUNDS = {"plain": steppe, "road": sand_way, "water": river, "ford": sandbar, "marsh": salt_pan, "forest": blue_litter, "hill": upland}
THINGS = {**set_of_houses(FoldedHouse, StarTower), **set_of_houses(GlassHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": pale_rocks, "rocks-2": floating, "rocks-3": old_sphere, "crates": baggage, "crates-2": carboys, "crates-3": library, "crops": violets, "crops-front": lambda: violets(True), "rubble": lambda: rubble(0x757079, 0x5e5560, (0x484a6b, 0x606282, 0x8f897d)),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", pale_wall), ("low-wall", lambda n: pieces(n, pane_arm, pane_middle)), ("hedge", clipped)) for n in range(16)},
          "detail-1": lambda: flowers((0x574a74, 0x665a82), 87, 28, 0.11, 0.020), "detail-2": lens, "detail-3": papers, "detail-4": risen, "detail-5": gear, "detail-6": blue_leaves, "detail-7": lambda: pebbles(PLINTH, 88), "detail-8": lambda: puddle((0x4a4a58, 0x6a6a74), (0x5a4d34, 0x685b40, 0x4a4026), 89)}
