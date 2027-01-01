"""The land of the undead: barrows and grave slabs, dead yews, chapels whose roof has let go. It is tidy, in the way of people who have plenty of time."""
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
from big import crags, massif, plot, broad_hill, hills, mound, trees_of, ring_grass, moss_on, canopy, under_crown, sheet_deep, spread, trunk, UPWARDS
from land_dwarves import grown, colour, tone
from land_orcs import skull

ASHEN = (0x575a49, 0x6a6c58, 0x807f69)
STONES, PALE_, PEAT, LICHEN = (0x73756e, 0x7e8078, 0x696b65, 0x86877d, 0x777a70), (0x8d8d82, 0x979688, 0x83847b), (0x2f2d26, 0x413d33), 0x8f9468
SLATES, MOULD, BONES = (0x3f4447, 0x4a4f51, 0x363b3f, 0x53575a), (0x43483a, 0x4c5040, 0x3b4135), (0x9d9680, 0x8f8871, 0xa9a28b)
GHOST = 0x6fb8a8
def grave(k=0): return paint(PALE_[k % 3], kind="ashlar", grain=0.35)
def bone(k=0): return paint(BONES[k % 3], kind="bone", rough=0.85)
def green_bronze(k=0): return paint((0x47705f, 0x55614a)[k % 2], metal=True, rough=0.62)
def deadwood(k=0): return paint((0x4d4a43, 0x5a564b, 0x45423d)[k % 3], kind="leather", grain=0.9)


# ---------------------------------------------------------------- ground

def lychfield():
    """Thin grey grass over earth that has been dug more than once, always in the same oblong."""
    h = 0.020 * waves(801, 0.7); bare = np.clip(0.26 + 0.42 * waves(802, 0.85), 0, 0.88); C = blend(colour(*PEAT, 0.5 + 0.4 * waves(803, 0.3)), hue(0x5a5c49), 0.55 * (1 - bare)); C = np.clip(C * 1.16, 0, 1); land(h, C, tint_paint(0.95))
    lawn(82000, 804, (0x6c6f5a, 0x81836d, 0x969580), np.clip(1.08 - 0.95 * bare, 0, 1), 0.085, height=h); lawn(2600, 805, (0x9a9680, 0x8a866c), grown(806, 0.6, 0.9, 0.6), 0.17, height=h, lean=0.6, thick=0.005); stones(210, 807, 0.016, PALE_, np.clip(bare, 0, 1), height=h)


def grave_way():
    """Old grave slabs, laid face up, so that nobody has to walk alone. The names are worn away; most of them don't mind."""
    at, edge = slabs(9, 0.62, 811); seam = np.exp(-(edge / 0.020) ** 2); rnd = np.random.default_rng(812); g = (np.arange(GRID) + 0.5) * MANY / GRID; X, Y = np.meshgrid(g, g); wear = waves(813, 0.5); tilt = rnd.normal(0, 0.05, (at.max() + 1, 2)); dip = rnd.uniform(-0.016, 0.010, at.max() + 1)[at]
    row = (Y * 9 / MANY % 1) * 5; word = np.sin(37 * X + 9 * np.floor(row) + 5 * at) + 0.6 * np.sin(71 * X + 3 * at) > -0.35; cut = (np.abs(row % 1 - 0.5) < 0.16) * word * (row > 1) * (row < 4) * (edge > 0.055) * (rnd.random(at.max() + 1)[at] < 0.38) * np.clip(0.75 + 0.5 * wear, 0, 1)
    C = colour(0x58584e, 0x68675c, 0.5 + 0.3 * wear) * tone(at, 5, 0.11); C = blend(C, hue(0x4c5538), 0.90 * grown(814, 0.45, 0.8, 0.15)); C = blend(C, hue(0x38372f), 0.6 * cut); land(dip + tilt[at, 0] * 0.05 - 0.030 * seam - 0.004 * cut, blend(C, hue(0x35332a), 0.85 * seam), tint_paint(0.85)); lawn(26000, 815, ASHEN, np.clip(seam * 1.1 * np.clip(0.6 + 0.5 * waves(816, 0.6), 0, 1), 0, 1), 0.060)


def tarn():
    """Black water that gives the sky back a little darker than it was."""
    water((0x0e1213, 0x1a2121), 0x59676a, 0.30, 0.11); flats(420, 822, 0.020, (0x55513e, 0x67614a, 0x454334), None, 0.012, 8, 0, 0.2); flats(90, 823, 0.050, (0x3c4a38, 0x4a5742), np.clip(grown(824, 0.6, 0.9, 0.3), 0, 1), 0.012, 14, 0.25)


def slab_ford(): ford(0x182021, (0x46463c, 0x5a594d, 0x33322a), 0x76837f, PALE_)
def mire(): marsh((0x2d2a21, 0x403c30), (0x141918, 0x262e2a), (0x585c45, 0x6a6d52, 0x7d7c62), (0x8b8870, 0x79775f, 0x67664f), 22000)
def yew_floor(): forest_floor((0x2b2821, 0x3b372c), (0x414737, 0x50563f, 0x62664e), (0x4f4a3c, 0x5f5745, 0x403c31, 0x55574a), 14000, 40000)
def barrow_down(): highland((0x504d3d, 0x625f4b), (0x696c52, 0x7d7e63, 0x908e74), PALE_)


# ---------------------------------------------------------------- how they build

def pointed(half, high, n=9):
    """The outline of an opening with a pointed head, from its left foot up and round to its right one."""
    foot = high - half * 1.732; q = np.linspace(0, math.pi / 3, n); left = [(half - 2 * half * math.cos(a), foot + 2 * half * math.sin(a)) for a in q]; return [(-half, 0.0)] + left + [(-x, z) for x, z in left[-2::-1]] + [(half, 0.0)]


def lancet(x, y, z, half, high, frame, dark=0x0f1110, glow=0.0, bars=None, broken_=0):
    """A pointed window nobody looks out of: darkness, a stone frame, and what is left of its tracery."""
    o = pointed(half, high); mesh([(x + u, y - 0.010, z + v) for u, v in o], [tuple(range(len(o)))[::-1]], paint(dark, glow=glow, rough=0.9), smooth=False); line = [V((x + u * 1.14, y - 0.026, z + v * 1.03)) for u, v in o]; tube(line, [0.030] * len(line), frame, seg=8, n=1); box((2.7 * half, 0.075, 0.045), (x, y - 0.030, z - 0.02), frame, 0.010)
    if bars: beam((x, y - 0.024, z), (x, y - 0.024, z + high * (0.95 if not broken_ else 0.5)), 0.020, frame, 0.002); [beam((x, y - 0.024, z + high * 0.55), (x + k * half * 0.72, y - 0.024, z + high * 0.80), 0.018, frame, 0.002) for k in (-1, 1) if k != broken_]


class Torn(Roof):
    """A roof with holes: (x, y, half across, half back). In them one sees rafters, and night."""
    gaps = ()
    def out(s, x, y): return np.any([((x - a) / u) ** 2 + ((y - b) / v) ** 2 < 1 + 0.30 * np.sin(9 * x + a) * np.sin(6 * y + b) + 0.12 * np.sin(23 * x) for a, b, u, v in s.gaps] or [np.zeros(np.shape(x), bool)], 0)
    def spots(s, k, w, U, T): P = k.at(U, T); return super().spots(k, w, U, T) & ~s.out(P[:, 0], P[:, 1])
    def shell(s, *a, **b):
        o = super().shell(*a, **b); bm = bmesh.new(); bm.from_mesh(o.data); c = np.array([f.calc_center_median() for f in bm.faces]); gone = s.out(c[:, 0], c[:, 1]); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(gone)], context="FACES"); bm.to_mesh(o.data); bm.free(); return o
    def rafters(s, hexes, seed, step=0.27, thick=0.055):
        rnd = random.Random(seed); m = [paint(h, kind="leather", grain=0.9) for h in hexes]
        for w in s.wings:
            for k in w.slopes:
                for i in range(int(k.length / step)):
                    u = (i + 0.5) * step; P = k.at(np.full(24, u), np.linspace(0, 1, 24)); t = np.flatnonzero(s.out(P[:, 0], P[:, 1]) & (np.abs(s.high(P[:, 0], P[:, 1]) - np.linspace(0, 1, 24) * k.rise) < 0.02))
                    if len(t) < 2: continue
                    a, b = max(t[0] - 2, 0), min(t[-1] + 2, 23); b = b if rnd.random() < 0.7 else (a + b) // 2; put = lambda j: V((*P[j], s.z + j / 23 * k.rise - 0.06)); beam(put(a), put(b), thick, m[i % len(m)], 0.004)


class Chapel(Timbered):
    """A chapel somebody still sweeps: grey stone, pointed windows without glass, a green bell, and half a roof."""
    door_at, panes = (0, 0, 1), ((-0.74, 0.74), (0,))
    plaster = 0x7f7d6c; stone, wood, tile, moss, shutter = STONES, 0x453d32, SLATES, MOULD, 0x3c4a42; worn = (0x8d8c80, 0x99978a); edge = (0x33352f, 0x3d3f38)
    FLOOR, UPPER = (0x6d6d63, 0x787769, 0x62635b), (0x5a5243, 0x645b4a, 0x504939); wreck = SLATES, (0.13, 0.18, 0.020), "ashlar"; rafters = (0x4d463c, 0x403a31)
    def setup(s): super().setup(); s.pale = grave(1)

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z
        for a, b in s.runs(f, 0.27): stonework(s.stone, s.seed + int(a * 9) + f, a, b, s.front_y, low, z + high - low, WALL + 0.01, 0.125, 0.30)
        for x in sorted({s.x0 + 0.085, s.x1 - 0.085, *(x + TILE / 2 for x in s.tiles[:-1])}):  # buttresses, thinner the higher they get
            for j, (d, h0, h1) in enumerate(((0.17, low, z + high * 0.52), (0.12, z + high * 0.52, z + high)) if not cut else ((0.13, low, z + high),)): d = d - 0.035 * f; n = max(1, round((h1 - h0) / 0.14)); many([(x, s.y0 - d / 2 + 0.06, h0 + (i + 0.5) * (h1 - h0) / n) for i in range(n)], [(0.17 + 0.02 * (i % 2), d + 0.06, (h1 - h0) / n - 0.006) for i in range(n)], PALE_, turn=0.4, seed=s.seed + j, bevel=0.012); cut or place(box((0.19, 0.12, 0.035), (0, 0, 0), grave(j), 0.008), (x, s.y0 - d + 0.075, h1 + 0.015), (24, 0, 0))
        if cut: return
        many([((i + 0.5) / (4 * s.W) * 2 * s.x1 - s.x1, s.y0 + 0.010, z + high - 0.05) for i in range(4 * s.W)], (2 * s.x1 / (4 * s.W) - 0.005, 0.10, 0.060), PALE_, seed=f, bevel=0.014)
        for i, x in enumerate(s.bays(f)): lit = (3 * i + 2 * f + s.W) % 5 == 1; lancet(x, s.y0, z + 0.22, 0.135, 0.68, s.pale, 0x2d5a50 if lit else 0x0f1110, 0.7 if lit else 0.0, True, (-1, 1, 0)[i % 3])
        if f == 0: s.doorway(z)

    def doorway(s, z):
        """Two leaves of green bronze. One stands open a hand's breadth, as it has since the last funeral."""
        x, y = s.door, s.y0; o = pointed(0.275, 0.98); spandrel(x, y + 0.005, z, o[1:-1], STOREY - 0.09, paint(STONES[1], kind="ashlar"), 0.31); mesh([(x + u, y + 0.035, z + v) for u, v in o], [tuple(range(len(o)))[::-1]], paint(0x0c0d0c, rough=1.0), smooth=False)
        for k, turn in ((-1, 0), (1, 38)): place([plate([(0, 0), (-k * 0.235, 0), (-k * 0.235, 0.90), (-k * 0.12, 0.76), (0, 0.50)][::-k], 0.030, green_bronze(), 0.006), *[box((0.10, 0.012, 0.11), (-k * 0.115, -0.020, h), green_bronze(1), 0.010) for h in (0.13, 0.34, 0.55)]], (x + k * 0.245, y + 0.020, z), (0, 0, -k * turn))
        for w, m in ((1.12, s.pale), (1.34, grave(0))): line = [V((x + u * w, y - 0.020 + 0.012 * (w > 1.2), z + v * (1 + 0.35 * (w - 1)))) for u, v in o]; tube(line, [0.036] * len(line), m, seg=10, n=1)
        s.step(); [candle(x + a, y - 0.10 + b, 0.05, h) for a, b, h in ((-0.40, 0.0, 0.10), (-0.46, -0.05, 0.06), (0.43, -0.02, 0.08))]

    def step(s): [box((w, 0.14, 0.055), (s.door, s.y0 - 0.02 + 0.03 * i, 0.055 - 0.045 * i + 0.01), grave(i), 0.014) for i, w in enumerate((0.66, 0.82))]

    def wings(s):
        """A tall nave with its gable to the front; what is wider than two tiles has aisles under lower roofs."""
        mid, deep, half = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.04, s.x1 + 0.04; lo, hi = s.y0 - 0.04, s.y1 + 0.04
        if s.W == 2: return [Wing("y", 0, half, lo, hi, 0.98)] + ([Wing("x", s.y1 - 1.25, 1.15, -half, half, 0.80)] if s.H > 2 else [])
        return [Wing("y", 0, 1.10, lo, hi, 1.10), Wing("x", mid if s.H == 2 else mid + deep / 2, deep if s.H == 2 else deep / 2 + 0.02, -half, half, 0.62)] + ([Wing("x", mid - deep / 2, deep / 2, -half, half, 0.50)] if s.H > 2 else [])

    def cover(s, r): r.shell(0x23221e); r.tiles(s.tile, s.seed, wide=0.115, row=0.125, thick=0.017, moss=s.moss, rough=0.75, turn=2.2); r.ridges((0x5d6059, 0x696b63, 0x52554f), s.seed, (0.19, 0.10, 0.05)); r.rafters((0x4d463c, 0x574e41), s.seed)
    def holes(s): return [(-0.78, s.y1 - 1.25, 0.42, 0.62), (0.70, s.y0 + 1.75, 0.34, 0.46)] if s.W == 2 else [(-1.72, s.y1 - 1.0, 0.36, 0.56), (0.62, s.y1 - 1.35, 0.32, 0.72)] + ([(1.72, s.y0 + 1.2, 0.36, 0.55)] if s.H > 2 else [])

    def roof(s, z):
        r = Torn(z, *s.wings()); r.gaps = s.holes(); s.cover(r); w = r.wings[0]; y = s.y0 + 0.02; r.gable(w, y + 0.03, paint(STONES[1], kind="ashlar", grain=0.2)); k_ = w.half * 2; n = round(w.rise / 0.125)
        for i in range(n):  # the gable's courses, as far as the slope lets them go
            h = (i + 0.5) / n * w.rise; reach = w.half * (1 - (h + 0.03) / w.rise) - 0.05; reach > 0.05 and stonework(STONES, s.seed + i, w.c - reach, w.c + reach, y + 0.055, z + h - w.rise / n / 2, w.rise / n, 0.09, 0.125, 0.28)
        for k in (-1, 1): m = round(math.hypot(w.half, w.rise) / 0.20); many([(w.c + k * w.half * (1 - (i + 0.5) / m) * 1.02, y - 0.01, z + (i + 0.5) / m * w.rise + 0.045) for i in range(m)], (math.hypot(w.half, w.rise) / m - 0.006, 0.16, 0.075), PALE_, turn=[(0, k * math.degrees(math.atan2(w.rise, w.half)), 0)] * m, seed=s.seed + k, bevel=0.014)
        s.rose(w.c, y - 0.005, z + w.rise * 0.34, min(0.25, w.rise * 0.23)); s.bellcote(w.c, s.y0 + 0.07, z + w.rise - 0.02)

    def rose(s, x, y, z, r):
        """The round window. Three of its eight petals are left."""
        q = np.linspace(0, 6.283, 33); mesh([(x + r * math.cos(a), y - 0.012, z + r * math.sin(a)) for a in q[:-1]], [tuple(range(32))], paint(0x0f1110, rough=1.0), smooth=False); tube([V((x + r * 1.06 * math.cos(a), y - 0.030, z + r * 1.06 * math.sin(a))) for a in q], [0.036] * 33, grave(2), seg=10, n=1); tube([V((x + r * 0.26 * math.cos(a), y - 0.030, z + r * 0.26 * math.sin(a))) for a in q], [0.018] * 33, grave(0), seg=8, n=1)
        for i in (0, 1, 2, 4, 5, 7): a = i * math.pi / 4; beam((x + r * 0.26 * math.cos(a), y - 0.028, z + r * 0.26 * math.sin(a)), (x + r * math.cos(a), y - 0.028, z + r * math.sin(a)), 0.022, grave(i), 0.003)

    def bellcote(s, x, y, z):
        [box((0.085, 0.15, 0.36), (x + k * 0.155, y, z + 0.14), grave(k + 1), 0.012) for k in (-1, 1)]; box((0.46, 0.18, 0.055), (x, y, z + 0.34), grave(0), 0.012); place(plate([(-0.21, 0), (0.21, 0), (0, 0.17)], 0.15, grave(1), 0.012), (x, y, z + 0.365)); aim(lathe([(0.0, 0.17), (0.038, 0.165), (0.060, 0.11), (0.070, 0.04), (0.098, 0.0), (0.086, 0.0), (0.0, 0.07)], green_bronze(), 26, raw=True), (x + 0.012, y - 0.04, z + 0.115), (0.14, 0, 1)); beam((x, y, z + 0.54), (x, y, z + 0.80), 0.026, green_bronze()); ball((x, y, z + 0.70), (0.050, 0.050, 0.050), green_bronze()); aim(lathe([(0.030, 0), (0.0, 0.14)], green_bronze(), 10, raw=True), (x, y, z + 0.78), (0, 0, 1))


def candle(x, y, z, high=0.09, r=0.017, flame=True):
    """It has burned since the funeral, and the flame has gone the wrong colour."""
    tube([V((x, y, z)), V((x, y, z + high))], [r * 1.05, r * 0.9], paint(0xa59d84), seg=10, n=1); lathe([(0.0, 0.010), (r * 1.7, 0.006), (r * 2.4, 0.0)], paint(0xa59d84), 14, (x, y, z), raw=True)
    if flame: ball((x, y, z + high + r * 1.6), (r * 0.60, r * 0.60, r * 1.75), paint(GHOST, glow=1.6))


ELM = (0x4a3f33, 0x574a3b, 0x3f362d)
def coffin(at, long=1.15, turn=0, lid=True, tilt=(0, 0), k=0):
    """Six boards, wide at the shoulders. Whoever lies in one with an open lid is out."""
    o = [(-0.13, -0.5), (0.13, -0.5), (0.215, 0.18), (0.13, 0.5), (-0.13, 0.5), (-0.215, 0.18)]; o = [(a * long, b * long) for a, b in o]; m = [paint(h, kind="leather", grain=0.85) for h in ELM]; high = 0.26 * long; parts = []
    for i, (a, b) in enumerate(zip(o, o[1:] + o[:1])): d = math.atan2(b[1] - a[1], b[0] - a[0]); parts.append(box((math.hypot(b[0] - a[0], b[1] - a[1]) + 0.012, 0.030, high), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, high / 2), m[(i + k) % 3], 0.004, (0, 0, math.degrees(d))))
    parts.append(plate_flat(o, 0.02, 0.03, paint(0x15130f, rough=1.0) if not lid else m[0]))
    if not lid: parts.append(place(plate_flat([(a * 0.86, b * 0.90) for a, b in o], 0.0, 0.04, paint(0x6f6a58)), (0, 0, 0.07))); parts.append(box((0.22 * long, 0.16 * long, 0.05), (0, 0.36 * long, 0.13), paint(0x8b8571), 0.02))
    top = [plate_flat([(a * 1.07, b * 1.04) for a, b in o], 0.0, 0.035, m[(k + 1) % 3]), box((0.045, 0.72 * long, 0.014), (0, 0, 0.040), green_bronze(), 0.003), box((0.24 * long, 0.045, 0.014), (0, 0.18 * long, 0.040), green_bronze(), 0.003)]
    parts += [place(flat(top), (0, 0, high))] if lid else [place(flat(top), (0.36 * long, -0.02, 0.10), (0, 62, 8))]
    return place(flat(parts), at, (*tilt, turn))


def plate_flat(o, z, thick, mat): return box_of([(a, b) for a, b in o], z, z + thick, mat)
def box_of(o, z0, z1, mat): n = len(o); return mesh([(a, b, z0) for a, b in o] + [(a, b, z1) for a, b in o], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, smooth=False)
CLAY_ = (0x6d5a48, 0x5d5348, 0x77684f)
def urn(x, y, z, high, k=0, lid=True, lean=0):
    """Somebody, in a jar. The lid is on because of the draught."""
    h = high; m = paint(CLAY_[k % 3], rough=0.8, kind="ashlar", grain=0.2); o = [lathe([(0, 0), (0.20 * h, 0), (0.22 * h, 0.04 * h), (0.14 * h, 0.10 * h), (0.30 * h, 0.38 * h), (0.34 * h, 0.56 * h), (0.27 * h, 0.74 * h), (0.15 * h, 0.82 * h), (0.21 * h, 0.90 * h), (0.17 * h, 0.89 * h), (0, 0.80 * h)], m, 32, raw=True), lathe([(0.325 * h, 0.44 * h), (0.350 * h, 0.47 * h), (0.350 * h, 0.52 * h), (0.340 * h, 0.55 * h)], paint(PALE_[k % 3]), 32, raw=True)]
    if lid: o.append(lathe([(0.23 * h, 0.89 * h), (0.20 * h, 0.94 * h), (0.05 * h, 1.02 * h), (0.07 * h, 1.08 * h), (0, 1.13 * h)], m, 24, raw=True))
    return place(o, (x, y, z), (0, lean, 0))


def spade(at, turn=0, lean=12, fork=False): w = paint(0x5d4b38, kind="leather", grain=0.8); i = paint(0x4c4a46, metal=True, rough=0.7); return place([tube([V((0, 0, 0.26)), V((0, 0, 1.02))], [0.017, 0.015], w, seg=8, n=1), box((0.13, 0.024, 0.024), (0, 0, 1.03), w, 0.006), plate([(-0.085, 0.30), (-0.080, 0.05), (0, -0.02), (0.080, 0.05), (0.085, 0.30)], 0.012, i, 0.003)], at, (0, lean, turn))
def wreath(at, r, turn=(0, 0, 0), seed=1):
    """Leaves tied into a ring. They were green for a week."""
    g = np.random.default_rng(seed); n = 260; q = g.uniform(0, 6.283, n); P = np.stack([r * np.cos(q), 0 * q, r * np.sin(q)], 1) + g.normal(0, r * 0.13, (n, 3)); N = g.normal(size=(n, 3)) + (0, -0.8, 0); parts = [tube([V((r * math.cos(a), 0, r * math.sin(a))) for a in np.linspace(0, 6.283, 25)], [r * 0.10] * 25, paint(0x38382a), seg=8, n=1)]
    before = set(bpy.context.scene.objects); leafy(P, N / np.linalg.norm(N, axis=1, keepdims=True), r * 0.15, (0x3b412c, 0x525840, 0x6d6a4e), seed); parts += [o for o in bpy.context.scene.objects if o not in before]; parts += [ball((r * math.cos(a), -r * 0.14, r * math.sin(a)), r * 0.10, paint((0x7b7466, 0x5c3a4a)[i % 2])) for i, a in enumerate(np.linspace(0.3, 5.9, 7))]
    return [place(o, at, turn) for o in parts]


def lantern(x, y, z, s=1.0): m = green_bronze(1); return place([lathe([(0.055, 0), (0.060, 0.015), (0.045, 0.02)], m, 6, raw=True), lathe([(0.040, 0.02), (0.044, 0.115)], paint(GHOST, glow=0.9), 6, raw=True), lathe([(0.060, 0.115), (0.030, 0.155), (0, 0.17)], m, 6, raw=True), tube([V((0.035 * math.cos(q), 0, 0.185 + 0.035 * math.sin(q))) for q in np.linspace(0, 6.283, 13)], [0.005] * 13, m, seg=5, n=1)], (x, y, z), (0, 0, 0), s)


def stone_bier(x, y, z):
    """A stone to lie on, and somebody under a sheet who is only resting."""
    box((1.04, 0.44, 0.22), (x, y, z + 0.11), grave(1), 0.014); box((1.12, 0.52, 0.05), (x, y, z + 0.245), grave(0), 0.012); m = paint(0x8d8877, rough=0.95); t = np.linspace(-0.46, 0.46, 15); r = np.interp(t, (-0.46, -0.36, -0.27, -0.16, 0.05, 0.34, 0.41, 0.46), (0.045, 0.085, 0.060, 0.125, 0.105, 0.070, 0.085, 0.040)); tube([V((x + a, y, z + 0.27 + 0.55 * b)) for a, b in zip(t, r)], [(b, b * 1.25) for b in r], m, seg=18, n=2, side=(0, 0, 1)); [tube([V((x + a, y - 0.16, z + 0.28)), V((x + a, y, z + 0.28 + 1.62 * b)), V((x + a, y + 0.16, z + 0.28))], [0.012] * 3, paint(0x5a4f40), seg=6) for a, b in ((-0.20, 0.088), (0.08, 0.100), (0.30, 0.078))]; candle(x - 0.50, y - 0.19, z + 0.27, 0.12, 0.018); candle(x + 0.50, y + 0.17, z + 0.27, 0.07, 0.018)


def rooms(s, z, f):
    """What the dead keep in their rooms: beds with a lid, relatives in jars, one good table, and candles."""
    y = s.y1 - WALL; wood = ELM
    for i, x in enumerate(s.tiles):
        what = ("altar", "jars", "table")[(i + s.W - 1) % 3] if f == 0 else ("bed", "jars", "bed")[i % 3]
        if what == "altar": box((0.78, 0.36, 0.32), (x, y - 0.22, z + 0.16), grave(0), 0.014); box((0.90, 0.44, 0.06), (x, y - 0.22, z + 0.35), grave(1), 0.014); skull((x, y - 0.20, z + 0.38), 0.20, 10, False, BONES[0]); [candle(x + a, y - 0.16 + b, z + 0.38, h, 0.018) for a, b, h in ((-0.34, 0.02, 0.15), (-0.26, -0.06, 0.09), (0.30, 0.0, 0.13), (0.37, -0.07, 0.07))]
        elif what == "table": stone_bier(x, y - 0.27, z); spade((x + 0.62, y - 0.06, z), 0, 6)
        elif what == "bed": coffin((x + (0.28 if i == 0 else -0.12), y - 0.36, z), 0.95, 90, False, k=i)
        else: many([(x, y - 0.11, z + h) for h in (0.06, 0.40)], (0.80, 0.20, 0.03), wood, seed=i, kind="leather", grain=0.8); [urn(x + (j - 1.5) * 0.19, y - 0.11, z + 0.075, 0.24, j + i) for j in range(4)]; [urn(x + (j - 1) * 0.24, y - 0.11, z + 0.415, 0.20, j) for j in range(3)]
    s.rugs(z, f); s.way(z, f)
    for i, (k, side) in enumerate(s.along(f)): x, v = side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05; urn(x, v, z, 0.34, i) if (i + f) % 2 else (candle(x, v, z, 0.16, 0.022), candle(x + 0.06, v - 0.09, z, 0.08, 0.020))


def vault_floor(s, z, f):
    """Flagstones as long as a man, and for a reason."""
    if f: return s.boards(z, f, 0.21)
    rnd = random.Random(s.seed); planks([(u, v, w, l) for u, w in spans(rnd, s.x0 + WALL, s.x1 - WALL, 0.50) for v, l in spans(rnd, s.y0 + WALL, s.y1 - WALL, 1.25)], z, (0x5f6059, 0x6b6b61, 0x54564f, 0x74736a), s.light(f), s.seed, 0.03, "ashlar", 0.35); s.slab(z - 0.05, 0x23241f)


def faded(s, z, f):
    """Downstairs the lid of the family vault, upstairs what the moths have left."""
    if f: return s.blanket(z, f, (0x3d3b3a, 0x5f5b50, 0x2f2d2c))
    w, d = 0.62, 1.02
    def draw(u, v):
        half = np.interp(v, (-d / 2, 0.18, d / 2), (0.17, 0.30, 0.19)); far = np.minimum((half - np.abs(u)), d / 2 - np.abs(v)); cut = ((far > 0.040) & (far < 0.056)) | ((np.abs(u) < 0.020) & (v > -0.34) & (v < 0.36)) | ((np.abs(v - 0.17) < 0.020) & (np.abs(u) < 0.15)) | (np.abs(np.hypot(u, v - 0.17) - 0.105) < 0.012); g = np.random.default_rng(s.seed); k = 0.5 + 0.25 * np.sin(5 * u + 3 * v) + g.normal(0, 0.08, u.shape); return np.where(cut[..., None], hue(0x33342f), blend(np.broadcast_to(hue(0x7f7e72), (*u.shape, 3)), hue(0x94917f), k)), np.where(cut, 0.006, 0.026) * np.clip(far / 0.012, 0, 1), far > 0
    s.laid(z, f, w + 0.04, d + 0.04, draw, grain=0.3)
Chapel.inside, Chapel.rugs, Chapel.floor = rooms, faded, vault_floor


class WatchTower(StoneTower): stone, pale, slate = STONES, PALE_, SLATES; inside, rugs, floor = rooms, faded, vault_floor


def thatched(r, hexes, seed, long=0.30, count=9000):
    """Old thatch, layer over layer, on every slope of a roof."""
    g = np.random.default_rng(seed); m = [hair_paint(h) for h in hexes]
    for k in (k for w in r.wings for k in w.slopes):
        n = int(count * k.length * k.run / 1.4); U, T = g.uniform(0, k.length, n), g.uniform(0, 1.03, n); step = (T * k.run / 0.24) % 1; a, b = k.at(U, T), k.at(U + g.normal(0, 0.03, n), T - long / k.run); up = 0.030 + 0.060 * step; z = lambda t: r.z + t * k.rise; keep = np.abs(r.high(a[:, 0], a[:, 1]) - np.clip(T, 0, 1) * k.rise) < 0.05
        A, B = np.column_stack([a, z(T) + up]), np.column_stack([b, z(T - long / k.run) + up * 0.6]); t = np.linspace(0, 1, 4)[None, :, None]; S = (A[:, None] * (1 - t) + B[:, None] * t)[keep]; shade = np.clip(np.round(1 + 0.7 * np.sin(2.1 * A[:, 0] + seed) * np.sin(1.7 * A[:, 1]) + g.normal(0, 0.7, n)), 0, len(m) - 1)[keep]; [strands_object(S[shade == c], m[c], 0.011) for c in range(len(m)) if (shade == c).any()]


class Cottage(Timbered):
    """The keeper's cottage: field stones under limewash that comes off in maps, thatch gone grey, and nobody has closed the shutters since."""
    door_at, panes = (0, 1, 2), ((0,), (-0.7, 0.7)); stone, wood = (0x6d6b60, 0x797668, 0x625f55, 0x827f70), 0x3a342c; worn = Chapel.worn; edge = Chapel.edge; FLOOR, UPPER = (0x5a5243, 0x645b4a, 0x504939), Chapel.UPPER; wreck = (0x6b6753, 0x77725b, 0x57523f), (0.05, 0.40, 0.03), "leather"; inside, rugs, floor = rooms, faded, vault_floor
    STRAW_ = (0x57533f, 0x6d6850, 0x837d62, 0x777a5c)

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z
        for a, b in s.runs(f, 0.28): stonework(s.stone, s.seed + int(a * 9) + f, a, b, s.front_y, low, z + high - low, WALL, 0.150, 0.26)
        if cut: return
        n, m = int(150 * s.W), 90; X, Z = np.meshgrid(np.linspace(s.x0 + 0.01, s.x1 - 0.01, n), np.linspace(low + 0.05, z + high, m)); g = np.random.default_rng(s.seed + f); q = g.uniform(0, 6.283, 6); lumps = np.sin(3.1 * X + q[0]) * np.sin(5 * Z + q[1]) + 0.6 * np.sin(7.3 * X + q[2]) * np.sin(9 * Z + q[3]) + 0.35 * np.sin(17 * X + 11 * Z + q[4]) + 0.25 * np.sin(29 * X - 23 * Z); wash = (lumps < 0.62) & ((np.abs(X - s.door) > 0.33) | (f > 0)); k = np.clip(0.55 + 0.25 * lumps + 0.35 * (Z - z) / high, 0, 1)
        skin(X, s.y0 - 0.020 + 0.006 * np.sin(9 * X) * np.sin(8 * Z), Z, blend(blend(np.tile(hue(0x7b796b), (*X.shape, 1)), hue(0x9b9888), k), hue(0x5f644d), np.clip(0.8 - 3 * (Z - low), 0, 0.7) * (f == 0)), paint(0x808080, kind="ashlar", tint=True, rough=0.95), keep=wash)
        for i, x in enumerate(s.bays(f)): s.hole(x, z + 0.34, (2 * i + 3 * f + s.W) % 4, i)
        if f: wooden([(0, s.y0 - 0.02, z - 0.01)], (2 * s.x1 + 0.04, 0.09, 0.085), s.woods, turn=0.5)
        if f == 0: s.doorway(z)

    def hole(s, x, z, k, i):
        y = s.y0 - 0.022; box((0.32, 0.03, 0.36), (x, y + 0.010, z + 0.18), paint(0x2d5a50, glow=0.65) if k == 1 else paint(0x0e0f0e, rough=1.0), 0); wooden([(x, y - 0.012, z + 0.38), (x, y - 0.016, z - 0.02), (x - 0.18, y - 0.010, z + 0.18), (x + 0.18, y - 0.010, z + 0.18)], [(0.46, 0.06, 0.055), (0.48, 0.09, 0.045), (0.045, 0.05, 0.38), (0.045, 0.05, 0.38)], s.woods, turn=1.5, seed=i); k == 1 and beam((x, y - 0.012, z), (x, y - 0.012, z + 0.36), 0.020, s.beam, 0)
        side = 1 if i % 2 else -1; place([box((0.17, 0.022, 0.36), (0, 0, 0), paint((0x4a544c, 0x57544a)[i % 2], kind="leather", grain=0.9), 0.004), *[box((0.17, 0.012, 0.03), (0, -0.016, h), s.beam, 0) for h in (-0.11, 0.11)]], (x + side * 0.30, y - 0.030, z + 0.17), (0, side * (14 if k == 0 else 2), 0))

    def doorway(s, z):
        x, y = s.door, s.y0 - 0.01; box((0.52, 0.03, 0.98), (x, y + 0.055, z + 0.48), paint(0x0e0f0e, rough=1.0), 0); wooden([(x + (i - 1.5) * 0.118, y + 0.030, z + 0.47) for i in range(4)], (0.112, 0.03, 0.92), (0x47433a, 0x524d41, 0x3d3a33), turn=0.6, seed=2); wooden([(x - 0.28, y, z + 0.48), (x + 0.28, y, z + 0.48), (x, y - 0.01, z + 1.0)], [(0.085, 0.10, 1.0), (0.085, 0.10, 1.0), (0.78, 0.12, 0.10)], s.woods, turn=[(0, 1.5, 0), (0, -1, 0), (0, 2, 0)], seed=4)
        wreath((x + 0.01, y - 0.02, z + 0.70), 0.115, seed=5); s.step(); k = -1 if x > 0 else 1; spade((x + k * 0.46, y - 0.10, 0.0), 0, -5 * k); lantern(x - k * 0.42, y - 0.09, 0.0, 1.15)

    def sides(s, z, f): [stonework(s.stone, 7 + k, s.y0 + 0.04, s.y1 - 0.04, k * (s.x1 - WALL / 2), z, LOW, WALL, 0.150, 0.26, axis=1) for k in (-1, 1)]
    def back(s, z, f): stonework(s.stone, s.seed, s.x0, s.x1, s.back_y, z, BACK_LOW, WALL, 0.150, 0.26); [window(x, z + 0.50, 0.25, 0.30, s.beam, s.y1 - WALL - 0.01, day=True) for x in s.bays(f, True)]
    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.14, s.x0 - 0.10, s.x1 + 0.10, 0.92, hip=0.75), *([Wing("y", s.tiles[0] + 0.1, 0.62, s.y0 - 0.14, (s.y0 + s.y1) / 2, 0.62)] if s.W > 2 else [])]

    def roof(s, z):
        z -= 0.05; r = Roof(z, *s.wings()); r.shell(0x35322a); thatched(r, s.STRAW_, s.seed); w = r.wings[0]; (a, b), (c, d) = w.ridge(); top = z + w.rise + 0.05; n = 14 * s.W; many([(a + (c - a) * (i + 0.5) / n, b, top) for i in range(n)], ((c - a) / n + 0.03, 0.24, 0.09), s.STRAW_[:3], turn=6, seed=s.seed, kind="leather", grain=0.9, bevel=0.03); [beam((a + (c - a) * t - 0.10, b - 0.20, top - 0.04), (a + (c - a) * t + 0.10, b + 0.16, top + 0.05), 0.022, s.beam, 0) for t in np.linspace(0.08, 0.92, 4 * s.W)]
        for w in r.wings[1:]: r.gable(w, s.y0 - 0.02, paint(0x8a8777, kind="ashlar")); s.hole(w.c, z + 0.10, 0, 1)
        x, y = s.x1 - 0.55, s.y1 - 1.5; h = z + float(r.high(np.array(x), np.array(y))) - 0.2; [stonework(s.stone, 5 * i + k, x - 0.17 + 0.012 * i, x + 0.17 + 0.012 * i, y + k * 0.13, h + 0.13 * i, 0.13, 0.13, 0.13, 0.19) for i in range(6) for k in (-1, 1)]; box((0.26, 0.32, 0.02), (x + 0.07, y, h + 0.77), paint(0x12100e, rough=1.0), 0)


# ---------------------------------------------------------------- what grows, or did

def yew(x, y, high, seed, alive=0.55, greens=(0x1f2a1c, 0x34422c, 0x4c5a3c)):
    """A churchyard yew: many stems that grew into one, hollow, grey, and only here and there still convinced."""
    g = np.random.default_rng(seed); bark = [deadwood(k) for k in range(3)]; tips = []; R_ = high * 0.060
    def limb(a, d, long, r, left):
        P = [np.array(a, float)]; d = np.array(d, float); n = 5
        for i in range(n): d = d + g.normal(0, 0.24, 3) * (1, 1, 0.7) + (0, 0, 0.05); d /= np.linalg.norm(d); P.append(P[-1] + d * long / n)
        tube([V(p) for p in P], [r * (1 - 0.55 * i / n) if left else r * (1 - 0.93 * i / n) for i in range(n + 1)], bark[int(g.integers(3))], seg=9 if left > 1 else 6, n=2)
        if not left: tips.append((P[-1], P[2])); return
        for i in range(2 if left > 1 else 3): e = d + g.normal(0, 0.75, 3) * (1, 1, 0.55); limb(P[-1 - (i > 0) * int(g.integers(1, 3))], e / np.linalg.norm(e), long * g.uniform(0.55, 0.85), r * 0.45, left - 1)
    for i in range(7):  # the stems wind about each other
        q0 = i / 7 * 6.283 + g.uniform(-0.2, 0.2); t = np.linspace(0, 1, 9); reach = R_ * (1.25 - 0.45 * t + 0.95 * np.clip(t - 0.62, 0, 1) * 2 + 0.55 * np.exp(-t / 0.10)); q = q0 + 1.5 * t + 0.25 * np.sin(5 * t + i); top = high * g.uniform(0.34, 0.50); L = [(x + reach[j] * math.cos(q[j]), y + reach[j] * math.sin(q[j]) * 1.15, top * t[j] - 0.03) for j in range(9)]; tube([V(p) for p in L], list(R_ * (0.62 - 0.26 * t + 0.10 * np.exp(-t / 0.10))), deadwood(i), seg=12, n=2)
        d = np.array(L[-1]) - np.array(L[-3]); d = d / np.linalg.norm(d) * (1, 1, 0.8) + (0.42 * math.cos(q[-1]), 0.42 * math.sin(q[-1]), 0.12); limb(L[-1], d / np.linalg.norm(d), high * g.uniform(0.17, 0.24), R_ * 0.40, 2)
    P, N = [], []
    for k, (a, b) in enumerate(tips):
        if (math.sin(2.1 * a[0] + 1.3 * a[2] * 3 + seed) + g.normal(0, 0.35)) < 1 - 2 * alive: continue
        m = 230; d = g.normal(size=(m, 3)) * (1, 1, 0.38); c = (a + b) / 2; P.append(c + d * high * 0.040 * (1 + 0.5 * g.random((m, 1))) - np.outer(np.abs(d[:, 0]) * 0.02, (0, 0, 1))); N.append(d + (0, -0.2, 0.7))
    if P: leafy(np.concatenate(P), np.concatenate(N) / np.linalg.norm(np.concatenate(N), axis=1, keepdims=True), 0.021, greens, seed, wild=0.7)


def headstone(x, y, high, turn=0, lean=(0, 0), seed=0, kind=None):
    """A leaning stone: round, pointed or a cross. The dead keep them straight, the ground does not agree."""
    kind = seed % 3 if kind is None else kind; w = high * 0.30; m = paint(PALE_[seed % 3], kind="ashlar", grain=0.5)
    if kind == 2: o = [box((w * 0.56, 0.085, high), (0, 0, high / 2 - 0.03), m, 0.018), box((w * 1.75, 0.080, w * 0.52), (0, 0, high * 0.70), m, 0.018), tube([V((w * 0.62 * math.cos(a), 0, high * 0.70 + w * 0.62 * math.sin(a))) for a in np.linspace(0, 6.283, 25)], [0.030] * 25, m, seg=8, n=1)]
    else: line = [(-w, -0.05), (w, -0.05), (w, high - w)] + ([(w * math.cos(a), high - w + w * math.sin(a)) for a in np.linspace(0.2, 2.94, 11)] if kind == 0 else [(w * 0.55, high - w * 0.30), (0, high)] + [(-w * 0.55, high - w * 0.30)]) + [(-w, high - w)]; o = [plate(line, 0.10, m, 0.016)]; dark = paint(0x55564d, rough=1.0); o += [box((w * (1.25 - 0.3 * (i % 2)), 0.006, 0.014), (0, -0.054, high * (0.62 - 0.11 * i)), dark, 0) for i in range(3)]
    return place(flat(o), (x, y, 0), (*lean, turn))


def forest(): woods(((yew, -0.36, 0.62, 2.70), (yew, 0.40, 0.92, 3.00, dict(alive=0.25)), (yew, 0.36, -0.30, 1.95, dict(alive=0.75))), 203, (), (), ASHEN); headstone(-0.42, -0.36, 0.42, 14, (-6, 9), 1); headstone(-0.02, 0.10, 0.36, -10, (7, -12), 0)


def thistles(front=False, seed=21):
    """Thistles, gone to seed long ago. It is the one crop that nobody had to tell to grow here."""
    n0 = 150; x, y, l, n = field(0.86, n0, seed, front); g = np.random.default_rng(seed + 1); bend = g.normal(0, 0.10, (n0, 2))[n]; t = np.linspace(0, 1, 6)[None, :, None]; foot = np.stack([x, y, 0 * x], 1); tip = foot + np.stack([bend[:, 0], bend[:, 1], l * 0.95], 1); way = lambda a: foot + (tip - foot) * np.stack([a ** 1.6, a ** 1.6, a], 1); S = foot[:, None] + (tip - foot)[:, None] * np.stack([t[..., 0] ** 1.6, t[..., 0] ** 1.6, t[..., 0]], -1); strands_object(S, hair_paint(0x6a6b4e), 0.013)
    heads, L, D = [tip], [], []; k = len(x)
    for a in (0.40, 0.55, 0.70, 0.82):  # side shoots, each with a head of its own
        q = g.uniform(0, 6.283, n0)[n]; b = way(np.full(k, a)); e = b + np.stack([np.cos(q) * 0.13, np.sin(q) * 0.13, 0.13 + 0 * q], 1) * g.uniform(0.6, 1.2, n0)[n][:, None]; u = np.linspace(0, 1, 5)[None, :, None]; strands_object(b[:, None] + (e - b)[:, None] * np.concatenate([u ** 0.7, u ** 0.7, u ** 1.5], -1), hair_paint(0x6f6e50), 0.008); heads.append(e)
    for a in np.linspace(0.06, 0.80, 11):  # leaves, all points
        q = g.uniform(0, 6.283, n0)[n]; b = way(np.full(k, a)); r = 0.20 * (1.15 - a); u = np.linspace(0, 1, 5)[None, :, None]; d = np.stack([np.cos(q), np.sin(q), 0.4 + 0 * q], 1) * r; m = b[:, None] + d[:, None] * u - np.array((0, 0, 0.12)) * u ** 2; L.append(m)
        for v in (0.35, 0.65): c = b + d * v - np.array((0, 0, 0.12 * v * v)); s_ = np.stack([-np.sin(q), np.cos(q), 0.35 + 0 * q], 1) * r * 0.42; D += [np.stack([c + s_ * w * j / 3 + d * 0.10 * j / 3 for j in range(4)], 1) for w in (-1, 1)]
    strands_object(np.concatenate(L), hair_paint(0x5e6249), 0.017); strands_object(np.concatenate(D), hair_paint(0x747558, tips=1.4), 0.008); H = np.concatenate(heads); m = len(H); w = np.concatenate([g.random(n0)[n] for _ in heads]); up = np.array((0, -0.15, 1.0)); strands_object(np.stack([H + up * z for z in (-0.024, -0.008, 0.010, 0.022)], 1), hair_paint(0x55583f), 0.036)
    fluff = np.flatnonzero(w < 0.50); c = np.repeat(fluff, 60); d = g.normal(size=(len(c), 3)); d[:, 2] = np.abs(d[:, 2] + 0.35) * 0.9; d /= np.linalg.norm(d, axis=1, keepdims=True); strands_object(np.stack([H[c] + up * 0.016 + d * z for z in (0.0, 0.022, 0.042, 0.056)], 1), hair_paint(0xb0ab98), 0.0040)
    c = np.repeat(np.flatnonzero(w >= 0.50), 26); d = g.normal(0, 0.35, (len(c), 3)) + up; strands_object(np.stack([H[c] + up * 0.014 + d * z for z in (0.0, 0.015, 0.030, 0.042)], 1), hair_paint(0x77436f, tips=1.5), 0.0062)
    if not front: soil((0x35322a, 0x454136))


# ---------------------------------------------------------------- walls

def long_bone(a, b, r, mat):
    """A thigh bone from a to b, with its knuckles."""
    a, b = V(a), V(b); return tube([a, a.lerp(b, 0.10), a.lerp(b, 0.24), a.lerp(b, 0.5), a.lerp(b, 0.76), a.lerp(b, 0.90), b], [r * 1.45, r * 1.55, r * 0.95, r * 0.80, r * 0.95, r * 1.55, r * 1.45], mat, seg=12, n=3)


GRAVE_WALL = (0x74766c, 0x808176, 0x696b63, 0x8a8a7d, 0x7a7e66, 0x84857a)
def grave_arm(axis, way, reach):
    """Field stones, and where they ran short of stones, what the field had more of."""
    low_arm(axis, way, reach, GRAVE_WALL); g = random.Random(60 + axis * 2 + way); L = (reach or LENGTH[axis] / 2) - (0.10 if reach else 0.0)
    for i, u in enumerate(np.arange(0.17, L - 0.06, 0.24)): v = 0.13 * (1 if i % 2 else -1); [long_bone(along(axis, (u + d) * way, k * 0.205, z), along(axis, (u + d) * way, k * 0.02, z), 0.022, bone(i + j)) for j, (d, z) in enumerate(((0.0, 0.17), (0.085, 0.30))) for k in (-1, 1)]
    for i, u in enumerate(np.arange(0.12, L - 0.20, 0.36)): h = LOW_WALL + 0.035; long_bone(along(axis, u * way, g.uniform(-0.05, 0.05), h), along(axis, (u + 0.32) * way, g.uniform(-0.05, 0.05), h + 0.008), 0.024, bone(i))


LOW_WALL = 0.50
def grave_middle(sides):
    low_middle(sides, GRAVE_WALL)
    if not straight(sides) and sides: z = 0.585 if not ends(sides) else 0.50; skull((0, -0.02, z), 0.27, (sides * 23) % 50 - 25, False, BONES[0]); candle(0.0, 0.02, z + 0.22, 0.07, 0.018)


def bone_wall(sides): pieces(sides, grave_arm, grave_middle)


# ---------------------------------------------------------------- big things

def hand_of_glory(seed=231):
    """Somebody large was buried here and has asked a question. Until it is answered, people put candles on the fingers."""
    p = plot(2, 2); g = random.Random(seed); y = p.mid - 0.05; m = [bone(k) for k in range(3)]; low = SimpleNamespace(**{**vars(p), "x": p.x - 0.18, "deep": p.deep - 0.35}); patch(2.9, 4.7, (0x35322a, 0x454136, 0x2c2a23), seed, 5200, 0.05, shape=lambda u, v: (u, v + p.mid)); lift, _ = mound(low, 0.30, seed, ASHEN + (0x8f8c74,), PEAT, STONES, slope=0.95, power=2.2); z = 0.28
    def shaft(a, b, r, k, knob=1.45): a, b = V(a), V(b); return tube([a, a.lerp(b, 0.06), a.lerp(b, 0.17), a.lerp(b, 0.34), a.lerp(b, 0.55), a.lerp(b, 0.78), a.lerp(b, 0.92), b], [r * 0.9, r * knob, r * 1.12, r * 0.80, r * 0.76, r * 0.98, r * knob * 0.95, r * 0.75], m[k % 3], seg=18, n=4)
    shaft((-0.20, y + 0.02, -0.2), (-0.13, y, 0.86), 0.110, 0); shaft((0.17, y + 0.10, -0.2), (0.13, y + 0.06, 0.82), 0.090, 1)  # the forearm
    for i, (a, b, c, r) in enumerate(((-0.20, 0, 0.98, 0.120), (-0.02, -0.03, 1.00, 0.130), (0.16, 0.02, 0.96, 0.115), (-0.16, -0.02, 1.15, 0.110), (0.02, 0.0, 1.17, 0.120), (0.19, 0.02, 1.13, 0.105), (-0.33, -0.05, 1.10, 0.095))): boulder((a, y + b, c), (r * 1.10, r * 1.10, r), seed + i, m[i % 3], 1.0, 0.10, facets=7)
    for i, (x0, lean, bones_, back) in enumerate(((-0.20, -0.20, (0.52, 0.40, 0.27, 0.19), 0.10), (-0.05, -0.04, (0.55, 0.45, 0.30, 0.20), 0.13), (0.10, 0.10, (0.52, 0.42, 0.28, 0.19), 0.12), (0.22, 0.26, (0.46, 0.34, 0.22, 0.16), 0.08))):
        at = np.array((x0, y + 0.0, 1.24)); d = np.array((lean, back, 1.0)); r = 0.066 - 0.006 * (i == 3)
        for j, l in enumerate(bones_): d = d / np.linalg.norm(d); e = at + d * l; shaft(at, e, r * (1 - 0.13 * j), i + j, 1.5 if j < 3 else 1.15); at = e + d * 0.030; d = d + np.array((lean * 0.10, (-0.16, -0.24, -0.42)[min(j, 2)] - 0.05 * i, 0)) * (1.0 if j else 0.6)
        candle(at[0], at[1] - 0.01, at[2] - 0.04, 0.10, 0.030)
    at = np.array((-0.34, y - 0.05, 1.12)); d = np.array((-0.92, -0.12, 0.62))
    for j, l in enumerate((0.42, 0.33, 0.24)): d = d / np.linalg.norm(d); e = at + d * l; shaft(at, e, 0.074 * (1 - 0.12 * j), j, 1.5 if j < 2 else 1.15); at = e + d * 0.03; d = d + (0.16, -0.08, 0.34)
    candle(at[0], at[1], at[2] - 0.04, 0.10, 0.030)
    for i in range(46): q, t = g.uniform(0, 6.283), g.uniform(0.18, 0.62); x_, y_ = math.cos(q) * t, y + math.sin(q) * t * 1.3; r = g.uniform(0.04, 0.13) * (1.2 - t); boulder((x_, y_, float(lift(np.array(x_), np.array(y_))) + r * 0.3), (r, r, r * 0.8), i, paint((*PEAT, 0x4d473a)[i % 3], rough=1.0), 1.0, 0.3)
    [headstone(x, p.y0 + v, h, t, l, i, k) for i, (x, v, h, t, l, k) in enumerate(((-0.95, 0.75, 0.62, 12, (-6, -12), 0), (0.92, 0.95, 0.56, -14, (5, 14), 2), (-1.08, 2.30, 0.60, 20, (0, -16), 1), (1.10, 2.55, 0.66, -10, (-4, 10), 0), (0.30, 0.42, 0.40, -6, (-20, 4), 1)))]
    for i in range(15): x_ = g.uniform(-0.75, 0.75); v = g.uniform(0.35, 1.25); candle(x_, p.y0 + v, float(lift(np.array(x_), np.array(p.y0 + v))) - 0.01, g.uniform(0.05, 0.15), g.uniform(0.018, 0.028), i % 4 > 0)
    ring_grass(p, seed, 90)


def forest_2(): woods(((yew, -0.30, 0.80, 3.05, dict(alive=0.02)), (yew, 0.42, 0.44, 2.35, dict(alive=0.7)), (yew, -0.46, -0.20, 1.85, dict(alive=0.35))), 206, (), (), ASHEN); headstone(0.16, -0.38, 0.46, -12, (-4, 12), 0); headstone(0.55, -0.42, 0.32, 9, (10, -9), 1)
def forest_3(): woods(((yew, -0.40, 0.42, 2.45, dict(alive=0.8)), (yew, 0.32, 0.86, 3.10, dict(alive=0.10))), 209, (), (), ASHEN); headstone(0.28, -0.24, 0.62, 8, (-6, -10), 2); headstone(-0.20, -0.42, 0.38, -14, (6, 8), 0); candle(0.10, -0.40, 0, 0.10)


def slab_stone(at, size, seed, mat, flat=1.0, rough=0.0): return broken(at, (size[0] * 1.05, size[1] * 0.62, size[2] * 1.12), seed, mat, 0.6, 0.07, 1, 40)  # tall flat stones that lean on each other, like the graves of giants


def tombs(seed=221):
    """Two chest tombs and an obelisk. Of one the lid has been moved, from the inside."""
    p = plot(2, 1); y = p.mid
    for i, (x, v, t, k) in enumerate(((-0.92, y + 0.05, 5, 0), (0.12, y - 0.10, -4, 1))): place([box((0.60, 1.40, 0.62), (0, 0, 0.31), grave(k), 0.02), box((0.74, 1.54, 0.10), (0, 0, 0.05), grave(k + 1), 0.02), *[box((0.10, 0.03, 0.40), (a, -0.71, 0.34), grave(2), 0.01) for a in (-0.24, 0, 0.24)], *[box((0.03, 0.12, 0.40), (c * 0.31, a, 0.34), grave(2), 0.01) for a in (-0.5, 0, 0.5) for c in (-1, 1)], box((0.50, 1.30, 0.02), (0, 0, 0.625), paint(0x0e0f0e, rough=1.0), 0), box((0.76, 1.56, 0.11), (0.0 if k else 0.20, 0.0 if k else -0.10, 0.69 if k else 0.71), grave(k + 1), 0.025, (0, 0 if k else 3, 0 if k else 14))], (x, v, 0), (0, 0, t))
    [long_bone((-0.92 + 0.05 * i, y - 0.60 + 0.1 * i, 0.74), (-1.18 + 0.03 * i, y - 0.74 + 0.1 * i, 0.72), 0.020, bone(i)) for i in range(4)]; skull((0.12, y - 0.40, 0.74), 0.24, 20, False, BONES[1]); [candle(0.12 + a, y - 0.72 + b, 0.74, h, 0.022) for a, b, h in ((-0.22, 0.02, 0.12), (0.24, 0.05, 0.16), (0.16, -0.02, 0.07))]
    x = 1.05; box((0.62, 0.72, 0.16), (x, y + 0.1, 0.08), grave(0), 0.02); box((0.48, 0.54, 0.24), (x, y + 0.1, 0.28), grave(1), 0.02); place(lathe([(0.29, 0), (0.20, 1.02), (0, 1.20)], grave(2), 4, raw=True, smooth=False), (x, y + 0.1, 0.38), (2, 3, 45)); wreath((x, y - 0.20, 0.44), 0.17, (-12, 0, 0), 3); ring_grass(p, seed, 130)


def long_ship(seed=232):
    """He was buried in his ship, so that he could leave. The mound has gone down round it since; he has not."""
    p = plot(3, 2); y = p.mid; m = [deadwood(k) for k in range(3)]; g = random.Random(seed); lift, _ = mound(p, 0.34, seed, ASHEN + (0x8f8c74,), PEAT, STONES, slope=0.75, power=2.1); X = lambda t: -1.85 + 3.7 * t; wide = lambda t: 0.98 * max(0.0, 1 - abs(2 * t - 1) ** 2.4) ** 0.62; keel = lambda t: 0.10 + 1.15 * abs(2 * t - 1) ** 5
    side = lambda t, k, h: V((X(t), y + k * (0.10 + wide(t) * math.sin(h * 1.45) * 1.25), keel(t) + (1.02 + 0.55 * abs(2 * t - 1) ** 3 - keel(t)) * h ** 1.3))
    for j, h in enumerate((0.35, 0.52, 0.68, 0.84, 1.0)):  # her planks, with gaps where the years went in
        for k in (-1, 1):
            cuts = ((0.04, 0.36), (0.38, 0.62), (0.64, 0.97)) if j % 2 else ((0.03, 0.48), (0.50, 0.97))
            for i, (a, b) in enumerate(cuts):
                if k < 0 and (j, i) in ((2, 0), (3, 1), (1, 1)): a, b = (a, a + (b - a) * 0.45) if j % 2 else (a + (b - a) * 0.6, b)
                T = np.linspace(a, b, 16); P = [side(t, k, h - 0.075) for t in T] + [side(t, k, h + 0.075) for t in T]; o = mesh(P, [(r, r + 1, r + 17, r + 16) for r in range(15)], m[(i + j) % 3]); o.modifiers.new("t", "SOLIDIFY").thickness = 0.040
    for t in np.linspace(0.12, 0.88, 11): [tube([side(t, k, h) + V((0, -k * 0.03, 0)) for h in (0.12, 0.35, 0.6, 0.85, 1.08 + 0.10 * g.random())], [0.045, 0.045, 0.040, 0.036, 0.026], m[1], seg=8, n=3) for k in (-1, 1)]
    for e, d in ((0.0, -1), (1.0, 1)):  # stem and stern; one of them still has its head
        q = np.linspace(0, 1, 12); L = [V((X(e) + d * (-0.20 + 0.50 * a - 0.16 * a ** 3), y, 0.35 + 1.55 * a ** 0.9)) for a in q]; L += [L[-1] + V((-d * 0.10, 0, 0.12)), L[-1] + V((-d * 0.26, 0, 0.10)), L[-1] + V((-d * 0.32, 0, -0.04)), L[-1] + V((-d * 0.20, 0, -0.10))]; tube(L if d < 0 else L[:9], [0.105 - 0.055 * i / 16 for i in range(len(L if d < 0 else L[:9]))], m[0], seg=12, n=2, side=(0, 1, 0)); 
    a = V((X(0) + 0.14, y, 2.02)); [tube([a + V((0.05 * i, -0.09, 0.06 - 0.02 * i)), a + V((0.05 * i - 0.10, -0.12, 0.20 - 0.02 * i))], [0.022, 0.004], bone(i), seg=6, n=1) for i in range(3)]
    tube([V((0.0, y, 0.1)), V((0.03, y, 0.9)), V((0.10, y - 0.02, 1.75))], [0.085, 0.075, 0.060], m[2], seg=12); [beam((0.10 + 0.03 * i, y - 0.02 + 0.03 * j, 1.70), (0.12 + 0.05 * i, y - 0.02 + 0.03 * j, 1.86 + 0.05 * ((i + j) % 2)), 0.022, m[1], 0) for i in (-1, 0, 1) for j in (-1, 1)]; box((1.15, 1.1, 0.05), (0.2, y, 0.42), m[1], 0.01)
    coffin((0.72, y - 0.05, 0.44), 1.15, 78, True, k=1); skull((-0.55, y - 0.15, 0.44), 0.26, 20, False, BONES[0]); [candle(-0.8 + 0.16 * i, y - 0.25 + 0.1 * (i % 2), 0.44, 0.08 + 0.03 * (i % 3), 0.024) for i in range(5)]
    for i, t in enumerate((0.20, 0.33, 0.46, 0.59, 0.72)): c = side(t, -1, 0.95); r = 0.215; place([lathe([(0, 0.045), (r * 0.25, 0.040), (r * 0.30, 0.012), (r * 0.94, 0.0), (r, 0.012), (r, -0.02), (0, -0.02)], paint((0x4f5f58, 0x6d6656, 0x57454d)[i % 3], kind="leather", grain=0.5), 32, raw=True), lathe([(0, 0.075), (r * 0.18, 0.060), (r * 0.27, 0.015)], green_bronze(i), 20, raw=True)], tuple(c + V((0, -0.05, -0.02))), (74, 0, 9 * math.sin(3 * i)))
    for i in range(16): q = i / 16 * 6.283 + 0.12; x, v = math.cos(q) * (p.x - 0.20), y + math.sin(q) * (p.deep - 0.26); h = 0.34 + 0.20 * abs(math.cos(q)); broken((x, v, h * 0.35), (0.14, 0.12, h * 0.75), seed + i, paint(STONES[i % 5], kind="ashlar", grain=0.3), 0.6, 0.06, 0, 30)
    ring_grass(p, seed, 90)


def mourner(at, high, seed=1, turn=0):
    """A stone woman under a veil. It is said that she only weeps when it rains."""
    m = paint(PALE_[1], kind="ashlar", grain=0.45); h = high; fold = lambda q, k: 1 + 0.05 * math.sin(9 * q + seed) + 0.035 * math.sin(17 * q + 1)
    o = [lathe([(0.23 * h, 0), (0.21 * h, 0.05 * h), (0.150 * h, 0.35 * h), (0.120 * h, 0.55 * h), (0.150 * h, 0.70 * h), (0.105 * h, 0.80 * h), (0, 0.84 * h)], m, 72, wobble=fold, raw=True), ball((0.0, -0.035 * h, 0.865 * h), (0.080 * h, 0.092 * h, 0.105 * h), m), lathe([(0.17 * h, 0.60 * h), (0.150 * h, 0.72 * h), (0.105 * h, 0.86 * h), (0.092 * h, 0.95 * h), (0, 1.0 * h)], m, 60, (0, 0.015 * h, 0), wobble=lambda q, k: (1 + 0.05 * math.sin(11 * q)) * (1.0 if math.sin(q) > -0.55 else 0.72), raw=True)]
    o += [tube([V((k * 0.135 * h, 0, 0.68 * h)), V((k * 0.150 * h, -0.10 * h, 0.55 * h)), V((k * 0.02 * h, -0.17 * h, 0.66 * h)), V((k * 0.015 * h, -0.13 * h, 0.79 * h))], [0.042 * h, 0.046 * h, 0.034 * h, 0.026 * h], m, seg=12) for k in (-1, 1)]; return place(flat(o), at, (6, 0, turn))


def crypt(seed=233):
    """The family lies inside, in order of importance. They were walled up in the end, all but the roof, and it was the roof."""
    p = plot(3, 3); g = random.Random(seed); y = p.mid + 0.75; w, d, high = 1.45, 1.75, 1.55; patch(4.3, 7.0, (0x35322a, 0x454136, 0x4c4f3d), seed, 9000, 0.05, shape=lambda u, v: (u, v + p.mid))
    [box((2 * w + 0.70 - 0.24 * i, 2 * d + 0.90 - 0.40 * i, 0.13), (0, y - 0.20, 0.065 + 0.13 * i), grave(i), 0.02) for i in range(3)]; z = 0.39; f = y - d + 0.35
    box((2 * w - 0.1, 2 * d - 0.5, high), (0, y + 0.15, z + high / 2), paint(0x14130f, rough=1.0), 0); stonework(STONES, seed + 5, -w, w, f, z, high, 0.18, 0.185, 0.42); [stonework(STONES, seed + 3 + k, f, y + d - 0.1, k * (w - 0.06), z, high, 0.18, 0.185, 0.42, axis=1) for k in (-1, 1)]
    o = pointed(0.36, 1.20); line = [V((u * 1.12, f - 0.12, z + v * 1.03)) for u, v in o]; tube(line, [0.055] * len(line), grave(2), seg=10, n=1)
    [boulder((g.uniform(-0.55, 0.60), f - g.uniform(0.18, 0.50), z + 0.05), (g.uniform(0.09, 0.19), g.uniform(0.08, 0.15), g.uniform(0.07, 0.15)), i, grave(i), 1.0, 0.12, facets=8) for i in range(13)]  # walled up in a hurry, from the outside
    for x in (-1.22, -0.58, 0.58, 1.22): v = f - 0.55; box((0.36, 0.36, 0.09), (x, v, z + 0.045), grave(0), 0.015); lathe([(0.155, 0.09), (0.165, 0.13), (0.140, 0.17), (0.118, high - 0.20), (0.15, high - 0.13), (0.17, high - 0.09)], grave(1 + (x > 0)), 72, (x, v, z), wobble=lambda q, k: 1 - 0.05 * (0.5 + 0.5 * math.cos(q * 14)), raw=True); box((0.38, 0.38, 0.09), (x, v, z + high - 0.045), grave(2), 0.015)
    t = z + high; box((2 * w + 0.34, 2 * d + 0.42, 0.16), (0, y - 0.24, t + 0.08), grave(1), 0.02); box((2 * w + 0.46, 2 * d + 0.54, 0.07), (0, y - 0.24, t + 0.19), grave(0), 0.02); t += 0.22; rise = 0.62; half = w + 0.25; near, far = y - d - 0.50, y + d + 0.02
    place(plate([(-half + 0.08, 0), (half - 0.08, 0), (0, rise - 0.04)], 0.12, grave(2), 0.01), (0, near + 0.16, t)); skull((0, near + 0.05, t + 0.10), 0.34, 0, False, PALE_[0]); [place(plate([(k * 0.20, 0.10), (k * 0.75, 0.05), (k * 0.86, 0.13), (k * 0.62, 0.20), (k * 0.50, 0.17), (k * 0.36, 0.27)][::k], 0.05, grave(1), 0.01), (0, near + 0.08, t)) for k in (-1, 1)]
    rows, cols = 7, 11; whole = lambda k, i, j: k < 0 or ((i - 2.6) / 2.7) ** 2 + ((j - 4.6) / 3.1) ** 2 > 1 + 0.35 * math.sin(3 * i + 5 * j); [beam((0.0, v, t + rise - 0.02), (half - 0.05, v, t - 0.02), 0.075, deadwood(i), 0.01) for i, v in enumerate(np.linspace(near + 0.9, near + 2.9, 5)) if i != 2]; many([(0.02 + 0.36 * half * (i % 3), near + 1.0 + 0.27 * i, t + 0.05) for i in range(7)], (0.34, 0.27, 0.06), STONES, turn=[(20 * i, 14, 31 * i) for i in range(7)], seed=4, bevel=0.012); many([(k * half * (1 - (i + 0.5) / rows), near + (j + 0.5 + 0.25 * (i % 2)) * (far - near) / cols, t + rise * (i + 0.5) / rows + 0.02) for k in (-1, 1) for i in range(rows) for j in range(cols) if whole(k, i, j)], (math.hypot(half, rise) / rows + 0.05, (far - near) / cols - 0.01, 0.06), (*STONES, 0x6d7259), turn=[(0, k * math.degrees(math.atan2(rise, half)), 0) for k in (-1, 1) for i in range(rows) for j in range(cols) if whole(k, i, j)], seed=seed, bevel=0.012); many([(0, near + (j + 0.5) * (far - near) / 9, t + rise + 0.03) for j in range(9)], (0.24, (far - near) / 9 - 0.01, 0.11), PALE_, seed=2, bevel=0.03)
    q = np.random.default_rng(seed); n = 9000; a, b = q.random(n), q.random(n); on = np.sin(5.1 * a + 2.2 * b + 1) + np.sin(9 * b + 3 * a) + 1.5 * (1 - a) > 0.75; u = -half * a[on]; v = near + b[on] * (far - near); leafy(np.column_stack([u, v, t + rise * (1 - a[on]) + 0.08 + 0.03 * q.random(on.sum())]), np.tile((-0.4, -0.2, 1.0), (on.sum(), 1)), 0.040, (0x222c1c, 0x3b4a2c, 0x5a6844), 8)  # ivy, over one slope and down the front
    n = 5200; a, b = q.uniform(-w - 0.2, w + 0.2, n), q.random(n); on = b < 0.38 + 0.36 * np.sin(2.3 * a + 0.6) + 0.22 * np.sin(6.1 * a) + 0.35 * (a < -0.8); leafy(np.column_stack([a[on], np.full(on.sum(), near - 0.07) + 0.05 * q.random(on.sum()), t + 0.10 - 1.35 * b[on]]), np.tile((0, -1.0, 0.35), (on.sum(), 1)), 0.040, (0x222c1c, 0x3b4a2c, 0x5a6844), 9)
    [urn(k * (half - 0.02), near + 0.18, t, 0.50, i) for i, k in enumerate((-1, 1)) if k < 0]; mourner((-1.20, p.y0 + 1.10, 0.30), 1.22, 1, 12); box((0.62, 0.66, 0.30), (-1.20, p.y0 + 1.10, 0.15), grave(0), 0.02)
    [headstone(x, p.y0 + v, h, q, l, i, k) for i, (x, v, h, q, l, k) in enumerate(((1.10, 0.85, 0.66, -10, (-6, 9), 0), (1.62, 1.35, 0.72, 6, (4, -9), 2), (0.62, 0.50, 0.50, 5, (-10, -6), 1), (1.66, 2.6, 0.60, -14, (0, 13), 0), (-1.72, 0.55, 0.50, 12, (5, 10), 1)))]; [candle(g.uniform(-0.5, 0.5), p.y0 + g.uniform(0.75, 1.5), 0.0, g.uniform(0.06, 0.15), g.uniform(0.018, 0.028), i % 4 > 0) for i in range(9)]; ring_grass(p, seed, 90)


def barrow_stone(i, x, y, turn, g, p): boulder((x, y, 0.06), (g.uniform(0.10, 0.15), 0.12, g.uniform(0.13, 0.21)), 60 + i, paint(PALE_[i % 3], kind="ashlar", grain=0.35), 1.0, 0.12)
def barrows(): return hills(231, barrow_stone, turf=(0x595a42, 0x6f6d50, 0x86835f, 0x9a9672), soil_=(0x37342b, 0x49453a), stone=STONES[:3], rock=slab_stone)  # every hill here is somebody's


# ---------------------------------------------------------------- small things

def coffins(seed=1):
    """Three, stacked, in the sizes most people are."""
    coffin((-0.02, 0.24, 0), 1.10, 90, True, k=0); coffin((0.04, -0.12, 0), 1.05, 86, True, k=1); coffin((-0.04, 0.10, 0.31), 1.02, 96, True, k=2); spade((0.66, 0.02, 0), 20, -8); grass_round(((-0.3, 0.1, 0.36), (0.3, 0.1, 0.36), (0, -0.2, 0.3)), seed)
def urns(seed=2): [urn(x, y, 0, h, i, i != 3, l) for i, (x, y, h, l) in enumerate(((-0.42, 0.18, 0.62, 0), (0.02, 0.26, 0.70, 0), (0.44, 0.14, 0.58, 0), (-0.18, -0.20, 0.50, 0), (0.28, -0.24, 0.44, 0)))]; place([urn(0, 0, 0, 0.42, 1, False)], (0.56, -0.40, 0.13), (0, 82, 40)); patch(0.5, 0.4, (0x77756b, 0x8a877b, 0x66645b), 4, 700, 0.02, shape=lambda u, v: (u + 0.34, v - 0.52)); grass_round(((-0.42, 0.16, 0.2), (0.02, 0.22, 0.22), (0.44, 0.12, 0.2), (-0.18, -0.22, 0.16)), seed)


def digger(seed=3):
    """A barrow full of earth, and what one needs besides. He will be back; he always is."""
    m = [paint(h, kind="leather", grain=0.85) for h in ELM]; place([box((0.62, 0.44, 0.03), (0, 0, 0.26), m[0], 0.004), *[box((0.66, 0.026, 0.20), (0, k * 0.23, 0.35), m[1], 0.004, (k * 14, 0, 0)) for k in (-1, 1)], box((0.026, 0.44, 0.20), (-0.32, 0, 0.35), m[2], 0.004), *flat([wheel((-0.46, 0, 0.17), 0.17, m[1], paint(0x3a3634, metal=True, rough=0.7), (0, 0, 0))]), *[beam((-0.46, k * 0.14, 0.18), (0.72, k * 0.25, 0.36), 0.038, m[2], 0.004) for k in (-1, 1)], *[beam((0.24, k * 0.20, 0.26), (0.28, k * 0.22, 0.0), 0.036, m[0], 0.004) for k in (-1, 1)], boulder((-0.02, 0, 0.40), (0.30, 0.21, 0.15), 5, paint(0x413a2d, rough=1.0), 1.0, 0.16)], (-0.12, 0.10, 0), (0, 0, -14))
    spade((0.10, -0.02, 0.32), 30, 24); lantern(0.52, -0.26, 0, 1.4); sack(0.52, 0.22, 0.26, paint(0x6b6654), 3); grass_round(((-0.5, 0.2, 0.14), (0.2, -0.1, 0.12), (0.52, 0.2, 0.18)), seed)


def bier(seed=5):
    """A hearse without a horse. It came by itself, and it is in no hurry."""
    m = [paint(h, kind="leather", grain=0.6) for h in (0x2c2926, 0x38332e, 0x25221f)]; iron = paint(0x3a3634, metal=True, rough=0.7); y = 0.10; box((1.95, 0.62, 0.07), (0, y, 0.32), m[0], 0.01); box((1.80, 0.52, 0.10), (0, y, 0.41), m[1], 0.015); [wheel((x, y + k * 0.42, r), r, m[1], iron, (0, 8 * x, 0)) for x, r in ((-0.66, 0.27), (0.70, 0.23)) for k in (-1, 1)]; place([coffin((0, 0, 0), 1.30, 0, True, k=1)], (0.0, y, 0.46), (0, 0, 90))
    P = [(x, y + k * 0.29) for x in (-0.88, 0.88) for k in (-1, 1)]; [lathe([(0.030, 0), (0.022, 0.06), (0.032, 0.11), (0.022, 0.16), (0.036, 0.20), (0, 0.24)], m[2], 14, (a, b, 0.42), raw=True) for a, b in P]
    [lantern(a, b - 0.07, 0.50, 0.9) for a, b in P[::2]]; [beam((0.95, y + k * 0.20, 0.32), (1.36, y + k * 0.22, 0.10), 0.040, m[1]) for k in (-1, 1)]; wreath((0.10, y - 0.35, 0.44), 0.12, (-20, 0, 0), 4); grass_round(((-0.66, y - 0.42, 0.14), (0.70, y - 0.42, 0.14), (-0.66, y + 0.4, 0.14), (0.7, y + 0.4, 0.14)), seed)


def gas_jars(seed=1):
    """What comes out of a grave if one waits: caught in clay, sealed with wax and marked with red. One of them has a crack."""
    for i, (x, y, h, lean) in enumerate(((-0.42, 0.18, 0.64, 0), (0.0, 0.24, 0.72, 0), (0.42, 0.16, 0.62, 0), (-0.20, -0.22, 0.54, 0), (0.24, -0.26, 0.50, 7))):
        r = h * 0.36; place([lathe([(0, 0), (0.62 * r, 0), (0.95 * r, 0.30 * h), (r, 0.52 * h), (0.80 * r, 0.76 * h), (0.40 * r, 0.86 * h), (0.40 * r, 0.93 * h)], paint(CLAY_[i % 3], kind="ashlar", grain=0.3), 36, raw=True), lathe([(0.96 * r, 0.40 * h), (1.03 * r, 0.42 * h), (1.03 * r, 0.56 * h), (0.97 * r, 0.58 * h)], paint(DANGER, rough=0.9), 36, raw=True), lathe([(0.52 * r, 0.88 * h), (0.55 * r, 0.93 * h), (0.42 * r, 1.0 * h), (0, 1.02 * h)], paint(0x3f5a4c, rough=0.4), 24, wobble=lambda q, k: 1 + 0.07 * math.sin(5 * q), raw=True)], (x, y, 0), (0, lean, 0))
        if i == 4: tube([V((x - 0.03, y - r * 0.98, 0.42 * h)), V((x + 0.02, y - r * 0.96, 0.62 * h)), V((x - 0.01, y - r * 0.80, 0.74 * h))], [0.012, 0.018, 0.006], paint(GHOST, glow=1.8), seg=6)
    g = np.random.default_rng(3); [ball((0.24 + g.normal(0, 0.09), -0.44 + g.normal(0, 0.05), 0.10 + 0.09 * i), (0.030 * (1 - 0.07 * i),) * 3, paint(GHOST, glow=0.8)) for i in range(7)]; patch(0.5, 0.5, (0x3c5a4c, 0x4d6e5c, 0x31463c), 6, 600, 0.022, z=0.008, shape=lambda u, v: (u + 0.28, v - 0.50)); warning(-0.62, -0.10, 0.92, 2, -5); grass_round(((-0.42, 0.14, 0.2), (0, 0.2, 0.24), (0.42, 0.12, 0.2), (-0.2, -0.24, 0.18)), 54)


def lost_wreath(seed=1): wreath((0, 0, 0.03), 0.15, (90, 0, 20), 7); cluster(70, 0.7, 0.8, seed, ASHEN, 0.08)
def ribs(seed=2): cluster(110, 0.7, 0.9, seed, ASHEN, 0.09); [tube([V((x, -0.10, 0.0)), V((x + 0.01, -0.09, 0.09)), V((x + 0.02, 0.0, 0.12 - 0.01 * i)), V((x + 0.02, 0.09, 0.06))], [0.010, 0.011, 0.010, 0.005], bone(i), seg=7) for i, x in enumerate(np.linspace(-0.16, 0.14, 6))]
def grave_light(seed=3): candle(0, 0.02, 0, 0.09, 0.024); candle(0.08, -0.03, 0, 0.05, 0.020); candle(-0.07, -0.05, 0, 0.03, 0.018, False); cluster(60, 0.7, 0.8, seed, ASHEN, 0.07)
def fallen_stone(seed=4): headstone(0, 0, 0.42, 25, (-84, 0), 1, 0); cluster(150, 0.8, 0.9, seed, ASHEN, 0.08)
def small_cross(seed=5): w = deadwood(1); beam((0, 0.05, -0.02), (0.03, 0.05, 0.34), 0.030, w, 0.004); beam((-0.10, 0.045, 0.22), (0.13, 0.045, 0.24), 0.028, w, 0.004); cluster(90, 0.6, 0.6, seed, ASHEN, 0.08)
def pale_caps(seed=6): g = np.random.default_rng(seed); [clutter_cap(g.normal(0, 0.13), g.normal(0, 0.16), g.uniform(0.04, 0.09), g.uniform(0.018, 0.036)) for _ in range(13)]; cluster(70, 0.6, 0.7, seed, ASHEN, 0.06)
def clutter_cap(x, y, h, r): lathe([(r * 0.30, 0), (r * 0.24, h)], paint(0xa09a84), 10, (x, y, 0), raw=True); lathe([(0, h - 0.004), (r, h - 0.006), (r * 0.8, h + r * 0.5), (0, h + r * 0.75)], paint(0x9d9a8b, rough=0.7), 16, (x, y, 0), raw=True)


LICH = (0x4a4f3a, 0x62664c, 0x7f8262)

def bare_crown(p, r, skin, seed):
    """Boughs that turned away from something, again and again. No leaf has been seen on them; the rags are not leaves."""
    A, B, mid, at = canopy(p, 0.06); g = random.Random(seed); drops = []; rags = []; patch(2, 2, (0x26231d, 0x322e25, 0x3d3a2e, 0x4a4b3b), seed, 3000 * p.W * p.H, 0.030, shape=spread(p, seed, 0.75, 2.2)); trunk(p, r * 1.05, mid[2] - 0.1, skin, seed, mid[1], taper=0.30); spot = lambda u, v, w: V(at(np.array(u), np.array(v), np.array(w)))
    def grow(u, v, w, q, long, thick, left):
        n = 7; stop = g.random(); bend = g.choice((-1, 1)) * g.uniform(0.10, 0.34); way, widths, step = [(u, v, w)], [thick], long / n
        for i in range(n):
            q += bend * (1 if i % 4 < 2 else -1.5) + g.uniform(-0.22, 0.22); q += 0.9 * math.sin(math.atan2(-v, -u) - q) * max(0, (abs(u) ** 2.6 + abs(v) ** 2.6) ** (1 / 2.6) - 0.66 - 0.22 * stop) / 0.20
            u, v, w = max(-1.05, min(1.05, u + step * math.cos(q))), max(-1.05, min(1.05, v + step * math.sin(q))), min(0.8, w + g.uniform(-0.05, 0.07)); way.append((u, v, w)); widths.append(thick * (1 - 0.80 * (i + 1) / n))
            if left and i >= 1 and (i % 2 or g.random() < 0.45): k = g.choice((-1, 1)); grow(u, v, w, q + k * g.uniform(0.55, 1.25), long * g.uniform(0.42, 0.68), widths[-1] * 0.72, left - 1)
        tube([spot(*a) for a in way], widths, skin, seg=10 if left else 6, n=3); drops.extend(way); left == 1 and g.random() < 0.16 and rags.append(way[4])
    for i in range(8): q = i * 0.785 + g.uniform(-0.22, 0.22); grow(0.05 * math.cos(q), 0.05 * math.sin(q), 0.25, q, g.uniform(0.82, 1.02), r * g.uniform(0.27, 0.40), 3 if p.W > 2 else 2)
    ball(mid, (r * 0.72, r * 0.62, r * 0.55), skin)
    for i, a in enumerate(rags): c = spot(*a); l = g.uniform(0.22, 0.42); place(plate([(-0.035, 0), (0.035, 0), (0.045, -l * 0.7), (0.012, -l * 0.86), (-0.03, -l)], 0.006, paint((0x77736a, 0x5f5648, 0x6a4a42)[i % 3], kind="cloth"), 0.0), c, (0, g.uniform(-9, 9), g.uniform(-30, 30)))
    D = np.array(drops); P = at(D[:, 0], D[:, 1], D[:, 2]); P[:, 1] += P[:, 2] * UPWARDS[2] / UPWARDS[1]; k = np.random.default_rng(seed); P = np.repeat(P, 30, 0) + k.normal(0, 0.09, (len(P) * 30, 3)); P[:, 2] = 0.5; own["shade"] = P


OLD_YEW = dict(greens=(0x1c261b, 0x33412d, 0x56644a), bark=0x5e574c, ground=(0x2b2821, 0x3b372c, 0x4c4f3d, 0x55574a), top=bare_crown)
def weeping(seed=2): box((0.70, 0.70, 0.16), (0, 0.14, 0.08), grave(0), 0.02, (0, 0, 4)); box((0.54, 0.54, 0.26), (0, 0.14, 0.29), grave(1), 0.02, (0, 0, 4)); mourner((0, 0.16, 0.42), 1.10, seed); wreath((0.02, -0.18, 0.24), 0.13, (-14, 0, 0), 9); [candle(x, y, 0.0, h, 0.022) for x, y, h in ((-0.34, -0.36, 0.10), (-0.24, -0.42, 0.06), (0.36, -0.34, 0.13))]; headstone(0.56, -0.18, 0.40, -16, (-6, 14), 1); grass_round(((0, 0.1, 0.42), (0.56, -0.2, 0.14)), seed)
def wheel_cross(seed=3): boulder((0, 0.12, 0.06), (0.52, 0.44, 0.20), 4, grave(0), 1.0, 0.08); headstone(0.0, 0.12, 1.50, 8, (-3, 5), 2, 2); headstone(-0.52, -0.16, 0.52, 14, (-8, -10), 0); headstone(0.54, -0.24, 0.46, -10, (4, 12), 1); grass_round(((0, 0.06, 0.45), (-0.52, -0.18, 0.18), (0.54, -0.26, 0.16)), seed)


BURIED = (0x35322a, 0x48443a, 0x585445)
GROUNDS = {"plain": lychfield, "road": grave_way, "water": tarn, "ford": slab_ford, "marsh": mire, "forest": yew_floor, "hill": barrow_down}
THINGS = {**set_of_houses(Chapel, WatchTower), **set_of_houses(Cottage, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"),
          "rocks-2x1": tombs, "rocks-2x2": lambda: crags(2, 2, 1.55, 234, STONES, ((0.1, 0.3, 1.0), (-0.5, 0.0, 0.7)), LICH, rock=slab_stone), "rocks-2x2b": hand_of_glory, "rocks-3x2": lambda: crags(3, 2, 1.65, 235, STONES, ((-0.4, 0.3, 1.0), (0.45, 0.2, 0.8)), LICH, rock=slab_stone), "rocks-3x2b": long_ship, "rocks-3x3": lambda: crags(3, 3, 2.05, 236, STONES, ((0.1, 0.3, 1.0), (-0.6, 0.05, 0.65), (0.6, -0.2, 0.6)), LICH, rock=slab_stone), "rocks-3x3b": crypt,
          **trees_of("great-tree", 2, 2, seed=54, **OLD_YEW), **trees_of("great-tree", 3, 3, seed=59, **OLD_YEW), **barrows(), "crates-2x1": bier, "forest": forest, "forest-2": forest_2, "forest-3": forest_3,
          "rocks": lambda: rocks_group(STONES, 5, rock=slab_stone), "rocks-2": weeping, "rocks-3": wheel_cross, "crates": coffins, "crates-2": urns, "crates-3": digger, "powder": gas_jars, "crops": thistles, "crops-front": lambda: thistles(True), "rubble": lambda: rubble(0x73756e, 0x453d32, SLATES),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, BURIED, ELM)) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lambda n: wall(n, (STONES, PALE_, (0x63645b, 0x5b5d54, 0x6d6e64)))), ("low-wall", bone_wall), ("hedge", lambda n: hedge(n, (0x202a20, 0x37442f, 0x55624a), (0x77705f, 0.030)))) for n in range(16)},
          "detail-1": lost_wreath, "detail-2": ribs, "detail-3": grave_light, "detail-4": fallen_stone, "detail-5": small_cross, "detail-6": pale_caps, "detail-7": lambda: fallen_branch(0x55514a, 7), "detail-8": lambda: puddle((0x1c2322, 0x46524f), (0x35322a, 0x454136, 0x2c2a23), 8)}
