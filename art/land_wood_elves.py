"""The land of the wood elves: deep moss under old trees, houses grown out of living wood, brambles, ferns and glowing fungi."""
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
from big import massif, plot, broad_hill, hills, great_tree, trees_of, ring_grass, moss_on, mound, TOWARDS, UPWARDS
from land_dwarves import caps, grown

MOSSY_, BARKS = (0x3d5224, 0x4d6730, 0x617d3e), (0x5b4b3a, 0x67563f, 0x4f4132, 0x716048)
LEAVES, FERNS, SILVER = (0x24401f, 0x3c5f2b, 0x5d8040), (0x2a4a22, 0x47702f, 0x6b9145), (0x35502c, 0x587444, 0x819a62)
GLOW, YOUNG, DIM = 0x6aa796, (0x223d1a, 0x365526, 0x4c6c35), (0x1f3619, 0x2f4a24, 0x465f33)


def moss_carpet():
    """Cushions of moss with small white flowers in drifts."""
    h = 0.030 * waves(202, 0.45, 2.4); land(h, blend(np.tile(hue(0x2b3a1a), (GRID, GRID, 1)), hue(0x3b4c22), 0.5 + 0.4 * waves(203, 0.4)), tint_paint(0.95)); lawn(110000, 204, MOSSY_, None, 0.048, height=h, thick=0.0065); lawn(3400, 205, FERNS, grown(206, 0.6, 1.0, 0.8), 0.095, height=h); lawn(900, 207, (0xb9bca2, 0xa9ae96), grown(208, 0.5, 1.0, 0.7), 0.062, height=h, thick=0.013)


def pool():
    """Dark green and still, with lilies and last year's leaves."""
    water((0x0d211a, 0x173327), 0x47705a, 0.34); drift = grown(212, 0.6, 1.0, 0.7); flats(260, 213, 0.060, (0x4a6a35, 0x567840, 0x3f5c30), drift, 0.020, 14, 0.07, 0.03); flats(420, 214, 0.022, (0x7a6430, 0x6b5a2c, 0x5f6b32), grown(215, 0.4, 0.9, 0.3), 0.012, 6)


def fern_bog(): marsh((0x2f3520, 0x454a29), (0x1f3227, 0x33483a), (0x47602c, 0x587236, 0x6d8743), FERNS, 34000); flats(70, 222, 0.017, (GLOW, 0x68ab98), grown(223, 0.5, 1.0, 0.6), 0.12, 8)
def old_floor(): forest_floor((0x272a17, 0x3a3a20), (0x334a1f, 0x40592a, 0x547038), (0x5f5a2a, 0x6e5a2c, 0x4b5229, 0x57652f), 11000, 60000); flats(46, 224, 0.016, (GLOW, 0x68ab98), grown(225, 0.5, 1.0, 0.6), 0.10, 8)


# ---------------------------------------------------------------- living wood

def bark(hexes=BARKS): return [paint(h, kind="leather", grain=0.95) for h in hexes]


def root(line, r0, r1, mat, seg=14): n = len(line); return tube([V(p) for p in line], [r0 + (r1 - r0) * i / (n - 1) for i in range(n)], mat, seg=seg)


def ivy(P, N, seed, size=0.030, greens=LEAVES): leafy(np.asarray(P, float), np.asarray(N, float), size, greens, seed)


class GrownHouse(Timbered):
    """A house that was asked to grow: trunks at its corners, walls of bark between them, windows like leaves, and shingles under moss."""
    wreck = (0x5c4c39, 0x665640, 0x4f4131, 0x6f5e46), (0.14, 0.24, 0.026), "leather"
    door_at, panes = (0, 0, 2), ((-1, 1), (0,))
    stone, wood = (0x6d6d5c, 0x7a7866, 0x636455), 0x5a4733; FLOOR, UPPER = (0x7a6343, 0x745c3d, 0x816a49), (0x857656, 0x7d6e4f, 0x8d7e5d); edge = (0x33281c, 0x3d3022); tile, moss = (0x5c4c39, 0x665640, 0x4f4131, 0x6f5e46), (0x3b4628, 0x444f2d, 0x333e24)

    def setup(s): super().setup(); s.trunks, s.woods, s.wall = bark(), (0x5a4733, 0x665239, 0x4e3d2b), paint(0x5a4a38, kind="leather", grain=0.95)
    def stems(s): return [s.x0 + 0.085, s.x1 - 0.085, *(x + TILE / 2 for x in s.tiles[:-1])]

    def stem(s, x, y, z, high, r, foot, seed):
        """A trunk in the wall, which spreads into roots when it stands on the ground."""
        w = 0.02 * math.sin(seed * 3.1); tube([V((x, y, z)), V((x + w, y - 0.004, z + high * 0.35)), V((x - w, y, z + high * 0.7)), V((x, y, z + high))], [r * (1.25 if foot else 1), r, r * 0.94, r * 1.02], s.trunks[seed % 4], seg=22)
        if foot: [root(((x + k * r * 0.4, y - 0.02, 0.24), (x + k * r * 1.3, y - 0.035, 0.08), (x + k * r * 2.5, y - 0.045, -0.01)), r * 0.5, r * 0.12, s.trunks[(seed + 1) % 4], 10) for k in (-1, 1) if s.x0 - 0.05 < x + k * r * 2.5 < s.x1 + 0.05]

    def front(s, f, z, high, cut):
        for a, b in s.runs(f, 0.27): box((b - a, WALL - 0.05, high), ((a + b) / 2, s.front_y + 0.02, z + high / 2), paint(0x241c14), 0); n = max(1, round((b - a) / 0.105)); u = a + (np.arange(n) + 0.5) / n * (b - a); wooden([(x, s.front_y - 0.022 + 0.008 * math.sin(9 * x), z + high / 2 - 0.03) for x in u], [((b - a) / n + 0.006, 0.055, high + 0.06)] * n, BARKS, turn=0.7, seed=s.seed + f, bevel=0.024)
        for i, x in enumerate(s.stems()): s.stem(x, s.y0 + 0.055, -0.03 if f == 0 else z - 0.10, z + high + (0.0 if cut else 0.02) - (-0.03 if f == 0 else z - 0.10), 0.078, f == 0, i + f)
        if f and not cut: root(((s.x0 - 0.02, s.y0 + 0.01, z - 0.05), (0.2 * s.x0, s.y0 - 0.012, z - 0.02), (0.4 * s.x1, s.y0 - 0.006, z - 0.07), (s.x1 + 0.02, s.y0 + 0.01, z - 0.03)), 0.058, 0.046, s.trunks[1])
        if cut: return
        [s.leaf_window(x, z + 0.62, (3 * i + 2 * f + s.W) % 4 == 0) for i, x in enumerate(s.bays(f))]
        if f == 0: s.doorway(z)
        rnd = np.random.default_rng(s.seed + f); n = 330 * s.W; x = rnd.uniform(s.x0, s.x1, n); up = rnd.uniform(0, 1, n) ** 1.6; keep_ = (np.sin(2.6 * x + s.seed + 2 * f) + 0.6 * np.sin(6.1 * x) > 0.55 + 1.3 * up) & (np.abs(x - s.door) > (0.36 if f == 0 else 0)); x, up = x[keep_], up[keep_]; h = z + high - up * high * 0.85; ivy(np.column_stack([x, np.full(len(x), s.y0 - 0.025) - rnd.uniform(0, 0.03, len(x)), h]), np.tile((0, -1, 0.35), (len(x), 1)), s.seed + f)  # what hangs down from the eave

    def leaf_window(s, x, z, lit, y=None, day=False, size=1.0):
        """A window pointed at its top and bottom, like a leaf set on its stalk."""
        y = s.y0 if y is None else y; q = np.linspace(-1, 1, 13); side = 0.145 * size * np.cos(q * math.pi / 2) ** 0.75; line = [(-w, 0.215 * size * t) for w, t in zip(side, q)] + [(w, 0.215 * size * t) for w, t in zip(side[::-1][1:-1], q[::-1][1:-1])]; mesh([(x + a, y - 0.030, z + b) for a, b in line], [tuple(range(len(line)))[::-1]], paint(0x8f949c if day else 0x9a6a2a if lit else 0x1a2420, glow=0.30 if day else 0.45 if lit else 0.0, rough=0.4), smooth=False)
        frame = [V((x + a * 1.06, y - 0.036, z + b * 1.04)) for a, b in line]; tube(frame + [frame[0]], [0.021] * (len(frame) + 1), s.trunks[3], seg=8, n=1); beam((x, y - 0.036, z - 0.21 * size), (x, y - 0.036, z + 0.21 * size), 0.012, s.trunks[2], 0); [beam((x, y - 0.036, z + (k * 0.09 - 0.07) * size), (x + e * 0.115 * size, y - 0.036, z + (k * 0.09 + 0.02) * size), 0.009, s.trunks[2], 0) for k in (0, 1) for e in (-1, 1)]

    def doorway(s, z):
        """A round-headed hollow with a door of one slab, under a living arch."""
        x, y = s.door, s.y0; q = np.linspace(0, math.pi, 13); line = [(-0.23, 0)] + [(-0.23 * math.cos(a), 0.66 + 0.27 * math.sin(a)) for a in q] + [(0.23, 0)]; place(plate(line, 0.05, timber(0x6d5334), 0.012), (x, y + 0.02, z)); [beam((x + a, y - 0.012, z + 0.03), (x + a, y - 0.012, z + 0.80 - 3 * a * a), 0.010, timber(0x46341f), 0) for a in (-0.115, 0.0, 0.115)]; curl = [V((x + 0.02 + 0.095 * t * math.cos(5.5 * t), y - 0.02, z + 0.50 + 0.12 * t * math.sin(5.5 * t))) for t in np.linspace(0.15, 1.15, 18)]; tube(curl, [0.010] * 18, paint(0x8c9a78, metal=True, rough=0.5), seg=6, n=1)
        for k in (-1, 1): root(((x + k * 0.46, y - 0.05, -0.02), (x + k * 0.32, y - 0.01, z + 0.22), (x + k * 0.29, y, z + 0.62), (x + k * 0.17, y - 0.01, z + 0.94), (x - k * 0.06, y - 0.02, z + 1.02)), 0.066, 0.036, s.trunks[k])
        s.step()

    def step(s): box((0.62, 0.17, 0.07), (s.door, s.y0 - 0.02, 0.025), paint(s.stone[1], kind="ashlar"), 0.030)

    def sides(s, z, f):
        for k in (-1, 1): box((WALL - 0.03, s.y1 - s.y0 - 0.12, LOW), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), s.wall, 0); n = round((s.y1 - s.y0) / 0.13); y = s.y0 + (np.arange(n) + 0.5) / n * (s.y1 - s.y0); wooden([(k * (s.x1 - WALL + 0.012), v, z + LOW / 2) for v in y], (0.04, 0.128, LOW), BARKS, seed=5 + k, bevel=0.016)

    def back(s, z, f):
        y = s.y1 - WALL; box((2 * s.x1, WALL, BACK_LOW), (0, s.back_y, z + BACK_LOW / 2), paint(0x241c14), 0); n = round(2 * s.x1 / 0.115); wooden([(s.x0 + (i + 0.5) * 2 * s.x1 / n, y - 0.010, z + BACK_LOW / 2) for i in range(n)], (2 * s.x1 / n + 0.004, 0.05, BACK_LOW), (0x8a7452, 0x7f6a49, 0x957e5a), turn=0.4, seed=s.seed, bevel=0.018)
        for i, x in enumerate(s.stems()): s.stem(x, y - 0.03, z - 0.02, BACK_LOW + 0.02, 0.070, False, i)
        [s.leaf_window(x, z + 0.49, False, y - 0.03, True, 0.92) for x in s.bays(f, True)]

    def inside(s, z, f):
        y, wood = s.y1 - WALL, (0x86683f, 0x7a5e38, 0x907247); wool = (0x3f5f3a, 0x6b5a34, 0x4d5b52)
        for i, x in enumerate(s.tiles):
            what = ("loom", "table", "store")[(i + s.W - 1) % 3] if f == 0 else ("bed", "shelf", "bed")[i % 3]
            if what == "loom": s.loom(x - 0.05, y - 0.16, z); s.pot(x + 0.52, y - 0.20, z, 3)
            elif what == "table": table(x + 0.02, y - 0.24, z, wood); bench(x + 0.02, y - 0.58, z, wood, 0.5); s.pot(x + 0.56, y - 0.18, z, 4)
            elif what == "store": [basket_(x + a, y - b, r, z, i) for i, (a, b, r) in enumerate(((-0.36, 0.20, 0.15), (-0.05, 0.22, 0.13), (-0.22, 0.46, 0.11)))]; chest(x + 0.38, y - 0.17, z, timber(0x7a5e38), paint(0x8c9a78, metal=True, rough=0.5))
            elif what == "bed": bed(x + (0.30 if i == 0 else -0.10), y - 0.25, z, wood, wool[(i + f) % 3])
            else: shelf(x - 0.30, y - 0.10, z, wood); table(x + 0.32, y - 0.23, z, wood, 0.5, 0.36)
        s.rugs(z, f); s.way(z, f)
        for k, side in s.along(f): s.pot(side * (s.x1 - 0.27), s.y0 + (k + 1) * DEPTH - 0.05, z, int(9 * k + 12))

    def pot(s, x, y, z, seed): lathe([(0.055, 0), (0.095, 0.05), (0.10, 0.11), (0.075, 0.16), (0.085, 0.175), (0.07, 0.17), (0, 0.15)], paint(0x7a5a40, rough=0.8), 24, (x, y, z), raw=True); before = set(bpy.context.scene.objects); fern(0, 0, 0.19, seed, FERNS, 8); place([o for o in bpy.context.scene.objects if o not in before], (x, y, z + 0.15))
    def loom(s, x, y, z): wood = timber(0x6f5636); [beam((x + k * 0.30, y, z), (x + k * 0.27, y + 0.05, z + 0.78), 0.045, wood) for k in (-1, 1)]; [beam((x - 0.32, y + 0.03, z + h), (x + 0.32, y + 0.03, z + h), 0.040, wood) for h in (0.16, 0.74)]; strands_object(np.stack([np.stack([np.full(3, x + u), np.full(3, y + 0.01), z + np.array((0.16, 0.45, 0.74))], 1) for u in np.linspace(-0.24, 0.24, 40)]), hair_paint(0xa39a7c), 0.0045); box((0.48, 0.016, 0.26), (x, y + 0.008, z + 0.30), paint(0x44603c), 0.004); box((0.48, 0.018, 0.035), (x, y + 0.006, z + 0.36), paint(0x9a8c5a), 0.002)

    def rugs(s, z, f):
        """Moss that came in under the door and was made welcome."""
        if f: return s.blanket(z, f, (0x55613f, 0x8a825a, 0x6b4f38))
        g = np.random.default_rng(s.seed); n = 9000 * s.W; q, d = g.uniform(0, 6.283, n), np.sqrt(g.random(n)); a, b = min(0.72 * s.x1, 1.05), 0.26 + 0.12 * s.H; far = 1 + 0.16 * np.sin(3 * q + s.seed) + 0.10 * np.sin(7 * q); x, y = s.tiles[-1] * 0.45 + a * far * d * np.cos(q), (s.y0 + s.y1) / 2 - 0.25 + b * far * d * np.sin(q) * STRETCH; blades(np.column_stack([x, y, np.arange(n), g.uniform(0.4, 1.1, n), g.integers(3, size=n)]), (0x3f5226, 0x566b32, 0x71863f), 0.042, seed=s.seed, base=np.full(n, z)); k = slice(0, 26 * s.W); leafy(np.column_stack([x[k], y[k], np.full(len(x[k]), z + 0.045)]), np.tile((0, 0, 1.0), (len(x[k]), 1)), 0.050, (0x7a5a2a, 0x94712f, 0x8a4a28), s.seed, wild=0.3)

    def chimneys(s): return ()
    def cover(s, r): r.shell(0x2c2419); r.tiles(s.tile, s.seed, 0.120, 0.150, 0.024, moss=s.moss, kind="leather", grain=0.9, turn=2.2)

    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); rnd = np.random.default_rng(s.seed)
        for w in r.wings:  # a living bough along the ridge, in leaf
            (a, b), (c, d) = w.ridge(); p, q = V((a, b, z + w.rise + 0.03)), V((c, d, z + w.rise + 0.03)); wind = V((0.05, 0, 0)) if w.axis == "y" else V((0, 0.07, 0)); root((p, p.lerp(q, 0.3) + wind, p.lerp(q, 0.65) - wind, q), 0.075, 0.055, s.trunks[0], 16); n = round(1500 * (q - p).length); t = rnd.random(n); side = rnd.normal(0, 0.15, (n, 2)); k = np.sin(5.1 * t * (q - p).length + s.seed) + 0.5 * np.sin(11 * t * (q - p).length) > -0.25; P = np.array(p) + t[:, None] * np.array(q - p) + np.column_stack([side, 0.13 * np.exp(-(side ** 2).sum(1) / 0.02) + rnd.uniform(-0.03, 0.02, n)]); P[:, 2] = np.maximum(P[:, 2] - 0.02, z + r.high(P[:, 0], P[:, 1]) + 0.02); leafy(P[k], np.column_stack([side * 4, np.ones(n)])[k], 0.036, DIM, s.seed)
            if w.axis != "y": continue
            r.gable(w, s.y0 + 0.045, s.wall); [root(((w.c + e * (w.half + 0.02), s.y0 - 0.01, z - 0.02), (w.c + e * w.half * 0.5, s.y0 - 0.03, z + w.rise * 0.42), (w.c, s.y0 - 0.02, z + w.rise + 0.02)), 0.050, 0.040, s.trunks[1 + (e > 0)], 12) for e in (-1, 1)]; s.leaf_window(w.c, z + w.rise * 0.38, True, s.y0 + 0.03, size=0.62)
        r.edges(s.beam, 0.045) if r.wings[0].axis == "x" else None


def basket_(x, y, r, z, seed):
    from land_humans import basket
    basket(x, y, r, r * 1.2, ((0x6d4a2c, 0x7a5834), (0x5b2f3c, 0x6b3a48), (0x77803e, 0x68713a))[seed % 3], seed, z)


class LeafHouse(GrownHouse):
    """The younger fashion: woven walls, and a roof of leaves as long as a man."""
    door_at, panes = (0, 1, 0), ((0,), (-1, 1))
    def front(s, f, z, high, cut):
        for a, b in s.runs(f, 0.27): box((b - a, WALL - 0.05, high), ((a + b) / 2, s.front_y + 0.02, z + high / 2), paint(0x43352a), 0); withy(a, b, s.y0 + 0.055, z - 0.02, high + 0.02, s.seed + f)
        for i, x in enumerate(s.stems()): s.stem(x, s.y0 + 0.055, -0.03 if f == 0 else z - 0.10, z + high - (-0.03 if f == 0 else z - 0.10), 0.078, f == 0, i + f)
        if f and not cut: root(((s.x0 - 0.02, s.y0 + 0.01, z - 0.05), (0, s.y0 - 0.012, z - 0.02), (s.x1 + 0.02, s.y0 + 0.01, z - 0.04)), 0.058, 0.046, s.trunks[1])
        if cut: return
        [s.leaf_window(x, z + 0.60, (3 * i + 2 * f + s.W) % 4 == 0) for i, x in enumerate(s.bays(f))]; f or s.doorway(z)

    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x0 - 0.05, s.x1 + 0.05, RISE - 0.08)]
    def cover(s, r): r.shell(0x25331a); [great_leaves(r, w, k, s.seed + i) for w in r.wings for i, k in enumerate(w.slopes)]


def withy(a, b, y, z, high, seed, hexes=(0x7a6644, 0x6b5839, 0x87734f)):
    """Rods woven round stakes along x."""
    n, m = max(2, round(high / 0.027)), max(6, int((b - a) / 0.05)); u = np.linspace(a, b, m); rnd = np.random.default_rng(seed); h = z + (np.arange(n)[:, None] + 0.5) * high / n + rnd.normal(0, 0.003, (n, m)); d = y + 0.020 * np.sin(u / 0.16 * math.pi + np.arange(n)[:, None] * math.pi); S = np.stack([np.broadcast_to(u, (n, m)), d, h], -1); c = rnd.integers(3, size=n); [strands_object(S[c == i], hair_paint(hexes[i], tips=1.0), 0.020) for i in range(3) if (c == i).any()]


def great_leaves(r, w, k, seed, long=0.95, wide=0.36, hexes=((0x26391f, 0x324a28), (0x2c4023, 0x3a512c), (0x3c4524, 0x495230), (0x22331d, 0x2d4425))):
    """Leaves laid over each other like tiles on one slope, each with its middle rib and a wavy rim."""
    rnd = np.random.default_rng(seed); rows = max(2, round(k.run / (long * 0.42))); n = math.ceil(k.length / (wide * 0.62)); V_, F, C = [], [], []; nu, nv = 9, 12
    for j in range(rows):
        for i in range(n + 1):
            c = np.clip((i + 0.5 * (j % 2)) * k.length / n + rnd.normal(0, 0.02), 0.12, k.length - 0.12); foot = j / rows - 0.03; a, b = hexes[rnd.integers(4)]; l, o = long * rnd.uniform(0.9, 1.1), rnd.normal(0, 0.05); shade = rnd.uniform(0.85, 1.12)
            v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(-1, 1, nu), indexing="ij"); half = wide / 2 * np.sin(math.pi * np.clip(v * 0.90 + 0.06, 0, 1)) ** 0.6 * (1 + 0.05 * np.sin(24 * v + i)); U = np.clip(c + u * half + o * (1 - v), -0.03, k.length + 0.03); T = np.clip(foot + v * l / k.run, -0.05, 1.0); P = k.at(U.ravel(), T.ravel()); lift = 0.030 + 0.010 * ((i * 7 + j * 3) % 5) + 0.016 * (rows - j) * 0 + 0.045 * np.abs(u).ravel() ** 1.5 * (1 - 0.5 * v.ravel()) + 0.05 * (1 - v.ravel()) ** 3; z = r.z + T.ravel() * k.rise + lift
            m = len(V_) * nu * nv; V_.append(np.column_stack([P, z])); q = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel() + m; q = np.stack([q, q + 1, q + nu + 1, q + nu], 1); F.append(q[(r.high(P[:, 0], P[:, 1]) - T.ravel() * k.rise < 0.02)[q - m].all(1)]); rib = np.exp(-(u / 0.10) ** 2) + 0.35 * (np.sin(26 * (v - 0.35 * np.abs(u))) > 0.80); col = (hue(a) + (hue(b) - hue(a)) * (0.5 + 0.5 * np.abs(u))[..., None]) * shade; col = col + (hue(0x5f6b40) - col) * np.clip(0.5 * rib, 0, 1)[..., None]; C.append(col.reshape(-1, 3))
    o = solid(np.concatenate(V_), np.concatenate(F), tint_paint(0.55), tint=np.clip(np.concatenate(C), 0, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008; return o


class HollowOak(GrownHouse):
    """A watch post in a trunk that is dead above and alive below."""
    def setup(s): super().setup(); s.slate = LEAVES
    def front(s, f, z, high, cut):
        low = -0.03 if f == 0 else z - 0.08; top = z + high
        for a, b in s.runs(f, 0.26): n = max(1, round((b - a) / 0.15)); u = a + (np.arange(n) + 0.5) / n * (b - a); box((b - a, WALL - 0.05, high), ((a + b) / 2, s.front_y + 0.03, z + high / 2), paint(0x1d1712), 0); [tube([V((x, s.front_y + 0.005, low)), V((x + 0.012 * math.sin(7 * x + f), s.front_y - 0.012, (low + top) / 2)), V((x, s.front_y, top))], [0.098 if f == 0 else 0.088, 0.088, 0.088], s.trunks[i % 4], seg=16) for i, x in enumerate(u)]
        f == 0 and [root(((x, s.y0 + 0.03, 0.42), (x + 0.02, s.y0 - 0.005, 0.14), (x + 0.05 * k, s.y0 - 0.05, -0.02)), 0.075, 0.030, s.trunks[k], 12) for k, x in ((0, s.x0 + 0.10), (1, s.x0 + 0.27), (-1, s.x1 - 0.27), (2, s.x1 - 0.10))]
        if cut: return
        s.doorway(z) if f == 0 else s.leaf_window(0, z + 0.60, f == 1, s.y0 - 0.02, size=1.15)

    def wings(s): return [Wing("y", 0, s.x1 + 0.05, s.y0 - 0.05, s.y1 + 0.05, RISE, hip=(s.y1 - s.y0) / 2 - 0.05)]
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def roof(s, z):
        r = Roof(z, *s.wings()); r.shell(0x25331a); [great_leaves(r, w, k, s.seed + i, 0.70, 0.30) for w in r.wings for i, k in enumerate(w.slopes)]; m = V((0, (s.y0 + s.y1) / 2, z + RISE)); root((m - V((0, 0, 0.1)), m + V((0.02, 0, 0.08)), m + V((0.08, -0.02, 0.17))), 0.035, 0.008, s.trunks[0]); rnd = np.random.default_rng(4); d = rnd.normal(0, 0.10, (260, 3)) * (1, 1.2, 0.5); leafy(np.array(m) + d + (0, 0, 0.07), d + (0, 0, 0.1), 0.034, LEAVES, 5)

    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); s.pot(s.x1 - 0.27, y - 0.17, z, 3); basket_(0.10, y - 0.18, 0.12, z, 1 + f)


# ---------------------------------------------------------------- what grows

OLD = dict(greens=(0x21381b, 0x3a5a2a, 0x5a7a3c), bark=0x4f4433, thick=0.036, spread=0.23, clear=0.40)


def mossy(x, y, high, seed, r=0.10):
    """Moss that climbs a trunk."""
    rnd = np.random.default_rng(seed); n = 700; q, z = rnd.uniform(0, 6.283, n), high * rnd.random(n) ** 1.7; R = r * (1 + 0.7 * np.exp(-z / 0.12)); P = np.column_stack([x + np.cos(q) * R, y + np.sin(q) * R, z + 0.01]); leafy(P, np.column_stack([np.cos(q), np.sin(q), 0.4 + 0 * q]), 0.018, MOSSY_, seed)


def forest(): woods(((tree, -0.34, 0.60, 2.95, OLD), (tree, 0.46, 0.86, 3.10, OLD), (tree, 0.50, -0.28, 2.25, dict(greens=YOUNG, bark=0x4f4433))), 63, (), ((-0.62, -0.42, 0.20), (-0.20, -0.62, 0.18), (0.10, 0.08, 0.17), (0.64, 0.30, 0.18))); mossy(-0.34, 0.60, 0.9, 1, 0.115); mossy(0.46, 0.86, 0.9, 2, 0.12)
def forest_2():
    """Slender silver trees, close together."""
    look = dict(greens=SILVER, bark=0x9a9a8c, spread=0.14, thick=0.016, clear=0.44, leaf=0.026, clumps=15); woods(((tree, -0.52, 0.72, 3.05, look), (tree, 0.02, 0.98, 3.30, look), (tree, 0.54, 0.52, 2.95, look), (tree, -0.28, 0.02, 2.65, look), (tree, 0.42, -0.36, 2.35, look)), 73, (), ((-0.58, -0.50, 0.17), (0.02, -0.55, 0.15)))
def forest_3():
    """A tree that split and grew round itself, with fungi on its bark."""
    m = bark()[0]; woods(((tree, 0.50, 0.90, 3.00, OLD), (tree, -0.52, 0.80, 2.70, dict(greens=YOUNG, bark=0x4f4433))), 83, ((0.60, -0.40, 0.16),), ((-0.60, -0.45, 0.20), (0.22, -0.60, 0.17)))
    for i in range(3): q = i * 2.1; tube([V((-0.02 + 0.13 * math.cos(q + 1.9 * t), 0.10 + 0.13 * math.sin(q + 1.9 * t), 1.45 * t - 0.02)) for t in np.linspace(0, 1, 9)], [0.085 - 0.004 * j for j in range(9)], bark()[i], seg=14)
    rnd = np.random.default_rng(3); d = rnd.normal(size=(3600, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); leafy(np.array((0.0, 0.10, 1.78)) + d * (0.52, 0.52, 0.42) * (rnd.uniform(0.6, 1.05, 3600) * (1 + 0.2 * np.sin(d @ np.array((3, 5, 2)) * 2)))[:, None], d, 0.031, YOUNG, 9); [lathe([(0.0, -0.012), (0.075, -0.004), (0.080, 0.006), (0.05, 0.022), (0, 0.028)], paint(h), 20, (0.02 + 0.10 * math.cos(q), -0.02, z), raw=True) for q, z, h in ((-0.6, 0.42, 0x9a8a62), (0.4, 0.55, 0x8a7a55), (1.6, 0.66, 0xa3956f))]; mossy(-0.02, 0.10, 0.8, 5, 0.16)


def flax(front=False, seed=27):
    """Tall blue flax, which they weave their shirts from."""
    x, y, l, n = field(0.80, 1500, seed, front); rnd = np.random.default_rng(seed); lean = rnd.normal((0.03, 0), 0.05, (1500, 2))[n] + leaning(x, y, seed); t = np.linspace(0, 1, 5)[None, :, None]; P = np.stack([x, y, 0 * x], 1); T_ = P + np.column_stack([lean * l[:, None], l]); S = P[:, None] * (1 - t) + T_[:, None] * t; shade = rnd.integers(3, size=1500)[n]; [strands_object(S[shade == c], hair_paint(h, tips=1.2), 0.0065) for c, h in enumerate((0x50693a, 0x5f7a45, 0x6f8a52))]
    k = np.repeat(np.arange(len(x)), 6); u = rnd.uniform(0.25, 0.95, len(k)); q = rnd.uniform(0, 6.283, len(k)); C = P[k] * (1 - u[:, None]) + T_[k] * u[:, None] + np.column_stack([np.cos(q), np.sin(q), 0 * q]) * 0.026; leafy(C, np.column_stack([np.cos(q), np.sin(q), 1.2 + 0 * q]), 0.028, (0x3f5a30, 0x587640, 0x7a9558), seed, wild=0.3); b = rnd.random(len(x)) < 0.62; bloom(T_[b, 0], T_[b, 1], T_[b, 2] + 0.01, (0x5a6d9a, 0x6a7ca6, 0x4f6190), 0.027, seed, heart=0xb0a878)
    if not front: soil((0x353420, 0x45432a))


# ---------------------------------------------------------------- what stands in rows

def winding(axis, k, seed):
    """Where the root number k of a root wall runs: across, how high and how thick, at `u` along the way. The same at both borders of a tile, so the next one goes on."""
    r = random.Random(97 * k + seed + 7 * axis); a, b, c, d = (r.uniform(0, 6.283) for _ in range(4)); m, n = r.choice((1, 2)), r.choice((1, 2, 3)); mid = 0.055 + 0.082 * k; w = 2 * math.pi / LENGTH[axis]
    return lambda u: (0.090 * math.sin(m * w * u + a) * (1.1 - 0.12 * k) + 0.03 * math.sin(n * w * u + b), max(0.035, mid + 0.055 * math.sin(n * w * u + c)), 0.078 * (1 + 0.16 * math.sin(m * w * u + d)) * (1 - 0.045 * k))


def root_arm(axis, way, reach):
    L = (reach or LENGTH[axis] / 2) + 0.02; m = bark(); n = max(5, round(L / 0.09)); tops = []
    for k in range(6):
        go = winding(axis, k, 5); U = np.linspace(0, L, n); fade = lambda u: 1 if not reach else max(0.0, 1 - max(0, u - 0.55 * L) / (0.45 * L)) ** 0.5; pts = [(u, *go(u * way)) for u in U]; tube([V(along(axis, u * way, v, z * fade(u) - 0.05 * (1 - fade(u)))) for u, v, z, _ in pts], [r * (0.35 + 0.65 * fade(u)) for u, _, _, r in pts], m[k % 4], seg=14, n=2); tops += [(u * way, v, z * fade(u) + r * 0.8) for u, v, z, r in pts if k > 2 and fade(u) > 0.7]
    rnd = np.random.default_rng(12 + axis); P = np.array(tops)[rnd.integers(len(tops), size=round(900 * L))] + rnd.normal(0, 0.030, (round(900 * L), 3)); P = P[(P[:, 0] * way > 0) & (P[:, 0] * way < L)]; leafy(np.stack(along(axis, P[:, 0], P[:, 1], P[:, 2]), 1), np.tile((0, 0, 1.0), (len(P), 1)), 0.021, MOSSY_, 13); grass_line(axis, 0, (L + 0.01) * way, 0.13, 150, 230 + 2 * axis + way)


def root_middle(sides):
    if sides and not straight(sides) and not ends(sides): boulder((0, 0, 0.16), (0.20, 0.20, 0.36), 7, bark()[1], 1.0); mossy(0, 0, 0.46, 9, 0.18)
    elif ends(sides): axis, way = SIDES[sides]; m = bark(); [root((along(axis, 0.02 * way, 0.05 * k, 0.40 - 0.06 * abs(k)), along(axis, -0.14 * way, 0.09 * k, 0.20), along(axis, -0.30 * way, 0.14 * k, -0.03)), 0.075, 0.020, m[k]) for k in (-1, 0, 1)]


def bramble(sides):
    """A hedge of briars in flower, with long shoots that no one dares to cut."""
    hedge(sides, (0x26351d, 0x3f5529, 0x5f7a3c), (0xb09a9e, 0.045)); thorn = paint(0x5a3f34, kind="leather", grain=0.6); arms = [SIDES[s] for s in SIDES if sides & s] or [(0, 1), (0, -1)]
    for axis, way in arms:
        for i in range(3): u, v = (0.08 + 0.27 * i) * LENGTH[axis] / 1.54 * 0.9, (-1) ** (i + axis); a = along(axis, u * way, 0.10 * v, 0.66); b = along(axis, (u + 0.13 + 0.03 * i) * way, 0.17 * v, 0.80 + 0.04 * (i % 2)); c = along(axis, (u + 0.24) * way, 0.27 * v, 0.62); u + 0.24 < LENGTH[axis] / 2 and tube([V(a), V(b), V(c)], [0.011, 0.009, 0.004], thorn, seg=6)


def ivied(sides):
    """The old wall of the elves: green stone, half given back to the ivy."""
    wall(sides, ((0x73755f, 0x7f806a, 0x676a55, 0x888a73, 0x6e7260), (0x868870, 0x8f917a, 0x7b7e67), (0x63664f, 0x5a5d48, 0x6c7058)))
    for axis, way in [SIDES[s] for s in SIDES if sides & s] or [(0, 1), (0, -1)]:
        rnd = np.random.default_rng(31 + axis); n = 2600; u = rnd.uniform(0, LENGTH[axis] / 2, n); v = rnd.choice((-1, 1), n); z = 1.36 * rnd.random(n) ** 1.3; w = 2 * math.pi * u * way / LENGTH[axis]; k = (np.sin(2 * w + 1.5 * v) + 0.7 * np.sin(5 * w + v) + 0.35 * np.sin(17 * w + 9 * z) > 0.25 + 1.0 * z) & (u < (LENGTH[axis] / 2 if sides else 0.30)); u, v, z = u[k], v[k], z[k]; half = FOOT_HALF + 0.07 * axis + (TOP_HALF - FOOT_HALF - 0.07 * axis) * z / CORBEL + rnd.uniform(0.005, 0.045, len(u)); leafy(np.stack(along(axis, u * way, v * half, z), 1), np.stack(along(axis, 0 * u, v * 1.0, 0.35 + 0 * u), 1), 0.031, LEAVES, 33)


# ---------------------------------------------------------------- what lies about

def green_rocks(): rocks_group((0x6d6e5c, 0x7a7a66, 0x616354), 37, rock=hollowed, at=((-0.30, 0.18, 0.44, (0.38, 0.34, 0.86)), (0.30, 0.20, 0.34, (0.42, 0.36, 0.62)), (0.06, -0.24, 0.12, (0.32, 0.22, 0.26)), (0.62, -0.20, 0.08, (0.17, 0.17, 0.22)))); bpy.context.view_layer.update(); moss_on(rocks_in(), 420, MOSSY_, 5, 0.040, 0.55); fern(-0.56, -0.36, 0.17, 2, FERNS); fern(0.62, -0.42, 0.15, 3, FERNS)


def toadstools(seed=38):
    """Fungi as high as a man, to stand behind."""
    [toadstool(*w) for w in ((-0.30, 0.20, 1.22, 0.42, 38, RUST, BONE_, 0), (0.33, 0.28, 0.98, 0.36, 41, OCHRE, BONE_, 2), (0.08, -0.20, 0.66, 0.20, 43, RUST, BONE_, 1))]; g = np.random.default_rng(seed); n = 13; q = g.uniform(3.3, 6.1, n); caps(np.cos(q) * g.uniform(0.35, 0.62, n), 0.05 + np.sin(q) * g.uniform(0.3, 0.6, n), g.uniform(0.10, 0.28, n), g.uniform(0.04, 0.09, n), (0x46331f, 0x5a4529), seed + 1); fern(-0.62, -0.22, 0.17, 4, FERNS); fern(0.58, -0.18, 0.16, 5, FERNS); grass_round(((-0.30, 0.16, 0.16), (0.32, 0.24, 0.14), (0.06, -0.20, 0.12)), seed)


def green_man(seed=39):
    """Old stones with a face in the largest, which the moss keeps covering."""
    standing_stones((0x757663, 0x7f806b, 0x696b59), seed); dark = paint(0x33362a, rough=1.0); [tube([V((-0.32 + k * 0.045, -0.075, 1.02)), V((-0.32 + k * 0.095, -0.072, 1.05)), V((-0.32 + k * 0.145, -0.055, 1.00))], [0.014, 0.018, 0.010], dark, seg=8) for k in (-1, 1)]; tube([V((-0.32, -0.085, 0.98)), V((-0.325, -0.105, 0.86)), V((-0.32, -0.085, 0.80))], [0.016, 0.026, 0.014], paint(0x757663, kind="ashlar"), seg=10); tube([V((-0.40, -0.075, 0.685)), V((-0.32, -0.090, 0.70)), V((-0.24, -0.070, 0.68))], [0.010, 0.016, 0.010], dark, seg=8); bpy.context.view_layer.update(); moss_on([o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.vertices) > 40][:3], 380, MOSSY_, seed, 0.045, 0.30); fern(0.02, 0.02, 0.18, 3, FERNS); fern(0.62, -0.10, 0.15, 6, FERNS)


def chest(x, y, z, w, d, h, turn, seed, open_=False):
    """A crate of planks between four posts, with a rope about it. Pale wood, so that nobody takes it for something that grows."""
    r = random.Random(seed); boards = [timber(c) for c in (0x9a7c50, 0x8a6c44, 0xa88a5c)]; post, cord = timber(0x5d4630), paint(0xb09a6c, kind="leather", grain=0.6); n = max(3, round(h / 0.12)); k = h / n
    parts = [box((w - 0.05, d - 0.05, h - 0.06), (0, 0, h / 2 - 0.02), paint(0x2a2016), 0)] + [box((w + r.uniform(-0.01, 0.02), 0.028, k - 0.014), (0, q * d / 2, k * (i + 0.5)), boards[r.randrange(3)], 0.006) for i in range(n) for q in (-1, 1)] + [box((0.028, d, k - 0.014), (q * w / 2, 0, k * (i + 0.5)), boards[r.randrange(3)], 0.006) for i in range(n) for q in (-1, 1)] + [box((0.055, 0.055, h + 0.03), (a * w / 2, b * d / 2, h / 2), post, 0.01) for a in (-1, 1) for b in (-1, 1)]
    if not open_: parts += [box((w + 0.05, d / 4 - 0.012, 0.03), (0, (i - 1.5) * d / 4, h + 0.015), boards[(i + seed) % 3], 0.006) for i in range(4)]
    top = h + 0.045; a, b = w / 2 + 0.035, d / 2 + 0.035; loop = lambda P: tube([V(q) for q in P], [0.017] * len(P), cord, seg=8, n=1)
    parts += [loop(((-a, -b, h * 0.55), (a, -b, h * 0.53), (a, b, h * 0.55), (-a, b, h * 0.55), (-a, -b, h * 0.55)))] + ([] if open_ else [loop(((0, -b, 0.02), (0.01, -b, top), (0, b, top), (0, b, 0.02))), ball((0.01, -b - 0.01, h * 0.54), 0.036, cord)])
    place(parts, (x, y, z), (0, 0, turn))


def harvest(seed=1):
    """Crates of nuts and berries roped for the road, and baskets still to be packed."""
    chest(-0.34, 0.10, 0, 0.58, 0.48, 0.42, 5, 1); chest(0.34, 0.12, 0, 0.52, 0.46, 0.36, -8, 2); chest(-0.24, 0.10, 0.47, 0.42, 0.36, 0.26, -11, 3); [basket_(x, y, r, 0, i) for i, (x, y, r) in enumerate(((-0.18, -0.36, 0.145), (0.24, -0.34, 0.155), (0.60, -0.30, 0.11)))]
    grass_round(((-0.42, 0.0, 0.26), (0.34, 0.02, 0.24), (-0.18, -0.36, 0.17), (0.24, -0.34, 0.17), (0.60, -0.30, 0.13)), 41)


def arrows(seed=2):
    """What the bowyers left: staves in a roped bundle, a crate of arrows, a quiver."""
    m, pale = bark(), [paint(h, kind="leather", grain=0.8) for h in (0x957c50, 0x86703f, 0xa38a5e)]; cord = paint(0xb09a6c, kind="leather", grain=0.6); rnd = random.Random(seed); chest(-0.38, 0.14, 0, 0.60, 0.46, 0.44, 7, 5); chest(0.34, 0.16, 0, 0.50, 0.42, 0.32, -6, 6, open_=True)
    for j in range(26):  # the arrows stand in it with their feathers up
        x, y = 0.34 + rnd.uniform(-0.19, 0.19), 0.16 + rnd.uniform(-0.15, 0.15); tip = V((x + rnd.uniform(-0.03, 0.03), y, 0.52 + rnd.uniform(-0.03, 0.03))); tube([V((x, y, 0.2)), tip], [0.007, 0.007], pale[j % 3], seg=5, n=1); [box((0.004, 0.034, 0.085), tip - V((0, 0, 0.05)), paint((0xb8b4a0, 0x8a3f30, 0x9c957c)[j % 3]), 0, (0, 0, t)) for t in (20, 110)]
    for i in range(12): a, r = i * 2.4, 0.075 * math.sqrt(i / 12); tube([V((-0.66, -0.34 + r * math.cos(a), 0.09 + r * math.sin(a))), V((0.30 + rnd.uniform(-0.05, 0.05), -0.40 + r * math.cos(a), 0.09 + r * math.sin(a)))], [0.020, 0.014], pale[i % 3], seg=8, n=1)
    [tube([V((x, -0.365 - 0.05 * (x > 0) * 0.5 + 0.105 * math.cos(q), 0.09 + 0.105 * math.sin(q))) for q in np.linspace(0, 6.283, 21)], [0.016] * 21, cord, seg=8, n=1) for x in (-0.46, 0.08)]
    place(tube([V((0, 0, 0)), V((0, 0, 0.36))], [0.075, 0.090], paint(0x6b4a2c, kind="leather"), seg=22, n=1), (0.42, -0.34, 0.09), (0, 82, 14)); grass_round(((-0.38, 0.05, 0.27), (0.34, 0.08, 0.24), (-0.2, -0.40, 0.12), (0.6, -0.34, 0.12)), 42)


def pods(seed=3):
    """Logs tied with rope, a crate on top of them, and nuts in an open one."""
    m, cord = bark(), paint(0xb09a6c, kind="leather", grain=0.6); end = paint(0xa88a5c, kind="leather", grain=0.5)
    for i, (y, z) in enumerate(((0.32, 0.11), (0.10, 0.11), (-0.12, 0.11), (0.21, 0.30), (-0.01, 0.30))): x = -0.20 + 0.03 * (i % 3); root(((x - 0.52, y, z), (x, y + 0.01, z + 0.01), (x + 0.52, y, z)), 0.112, 0.104, m[i % len(m)], 20); [tube([V((x + k * 0.515, y, z)), V((x + k * 0.535, y, z))], [0.092, 0.090], end, seg=20, n=1) for k in (-1, 1)]
    [tube([V((x, a, b)) for a, b in ((-0.25, 0.02), (-0.245, 0.14), (-0.13, 0.36), (0.0, 0.42), (0.21, 0.42), (0.36, 0.34), (0.44, 0.14))], [0.018] * 7, cord, seg=8) for x in (-0.50, 0.10)]
    chest(-0.18, 0.12, 0.42, 0.40, 0.34, 0.24, 9, 8); chest(0.58, 0.02, 0, 0.34, 0.40, 0.28, -10, 9, open_=True); [ball((0.58 + rnd_x, 0.02 + rnd_y, 0.27), 0.042, paint(0x7a5834, rough=0.5)) for rnd_x, rnd_y in ((0.09 * math.cos(i * 2.4) * math.sqrt(i / 8), 0.12 * math.sin(i * 2.4) * math.sqrt(i / 8)) for i in range(12))]; grass_round(((-0.5, -0.12, 0.16), (0.1, -0.12, 0.16), (0.58, -0.08, 0.2)), 43)


def fern_tuft(): fern(-0.06, 0.06, 0.24, 1, FERNS, 11); fern(0.14, -0.16, 0.16, 2, FERNS); cluster(90, 0.7, 0.8, 1, GRASS, 0.07)
def glowing(seed=5): cluster(80, 0.6, 0.7, seed, GRASS, 0.06); g = np.random.default_rng(seed); caps(g.normal(0, 0.12, 9), g.normal(0, 0.15, 9), g.uniform(0.07, 0.15, 9), g.uniform(0.026, 0.045, 9), (0x4f7a72, 0x5a877c), seed, 0x9fb5a4); [ball((x, y, 0.02), 0.009, paint(GLOW, glow=0.8)) for x, y in g.normal(0, 0.17, (12, 2))]
def leaf_heap(seed=6): g = np.random.default_rng(seed); n = 700; q, r = g.uniform(0, 6.28, n), np.abs(g.normal(0, 0.17, n)); leafy(np.column_stack([np.cos(q) * r, np.sin(q) * r * 1.4, 0.02 + 0.07 * np.exp(-(r / 0.15) ** 2) * g.random(n)]), np.tile((0, 0, 1.0), (n, 1)), 0.030, (0x4a3a20, 0x5f4a27, 0x655c30), seed); cluster(60, 0.8, 0.9, seed, GRASS, 0.07)
def antler(seed=7):
    m = paint(0x9a8d6e, kind="bone", rough=0.8); parts = [tube([V((-0.26, 0.04, 0.03)), V((-0.08, 0.10, 0.07)), V((0.12, 0.05, 0.09)), V((0.28, -0.08, 0.05))], [0.022, 0.019, 0.015, 0.004], m, seg=10)] + [tube([V(a), V(b), V(c)], [0.014, 0.010, 0.003], m, seg=8) for a, b, c in (((-0.16, 0.08, 0.06), (-0.17, -0.02, 0.10), (-0.10, -0.12, 0.09)), ((0.0, 0.08, 0.08), (0.0, -0.04, 0.13), (0.07, -0.13, 0.11)), ((0.14, 0.04, 0.09), (0.20, 0.12, 0.12), (0.31, 0.15, 0.09)))]; cluster(120, 0.8, 0.8, seed, GRASS, 0.07)


# ---------------------------------------------------------------- big things

RUST, OCHRE, BONE_ = (0x2c1a10, 0x5a3722), (0x3d2e18, 0x7a6236), (0x574c38, 0x857a60)  # what mushrooms wear
GREENSTONE = (0x6d6e5c, 0x7a7a66, 0x616354, 0x74745f)
pile = lambda W, H, high, seed, peaks=(), **k: massif(W, H, high, seed, GREENSTONE, hollowed, moss=MOSSY_, much=2.2, **k)


def fallen_giant(seed=51):
    """The trunk of a great tree that fell before anybody's grandmother was born. Things live in it."""
    p = plot(3, 2); rnd = np.random.default_rng(seed); a, b, c = rnd.uniform(0, 6, 3); m = bark(); y, r = p.mid + 0.15, 0.80; n, k = 90, 72; X, Q = np.meshgrid(np.linspace(-p.x + 0.12, p.x - 0.42, n), np.linspace(0, 2 * math.pi, k, endpoint=False), indexing="ij"); t = (X - X.min()) / np.ptp(X); R = r * (1.06 - 0.20 * t) * (1 + 0.07 * np.sin(3 * Q + a + X) + 0.035 * np.sin(7 * Q + b)) * (1 - 0.055 * (1 - np.abs(np.sin(11 * Q + 2.2 * np.sin(1.7 * X) + c))) ** 2); e = 0.10 * np.sin(5 * Q) + 0.07 * np.sin(11 * Q + 1); X = X + e * (np.maximum(0, 1 - 8 * t) * -1 + np.maximum(0, 8 * t - 7)); Z = R * np.sin(Q) + r * 0.80; Y = y + 1.25 * R * np.cos(Q)
    q = (np.arange(n - 1)[:, None] * k + np.arange(k)).ravel(); w = (np.arange(n - 1)[:, None] * k + (np.arange(k) + 1) % k).ravel(); log = solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([q, w, w + k, q + k], 1), m[0]); s = np.linspace(1, 0.72, 7); end = X[-1]; ring = lambda f, d: np.stack([end - d, y + (Y[-1] - y) * f, (Z[-1] - r * 0.80) * f + r * 0.80], 1); V_ = np.concatenate([ring(1, 0), ring(0.80, -0.0), ring(0.74, 0.25), ring(0.66, 0.9), ring(0.0, 0.95)]); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(4) for j in range(k)]; C = np.repeat([hue(0x8d7650), hue(0x6d5838), hue(0x3a2c1c), hue(0x120d09), hue(0x0a0806)], k, 0); solid(V_, F, tint_paint(0.95), tint=C)
    bpy.context.view_layer.update(); moss_on([log], 15000, (0x46602b, 0x587438, 0x6b8745), seed, 0.060, 0.62); [root(((-p.x + 0.30, y + v, 0.7 + z), (-p.x + 0.16, y + v * 1.6, 0.8 + 1.6 * z), (-p.x + 0.10, y + v * 2.2, 0.75 + 1.9 * z)), 0.15, 0.03, m[i % 4]) for i, (v, z) in enumerate(((-0.5, 0.3), (0.0, 0.5), (0.5, 0.35), (-0.55, -0.15), (0.6, -0.1)))]; [root(((x, y - 0.6, 1.0), (x + 0.12, y - 0.85, 1.35), (x + 0.30, y - 0.95, 1.75)), 0.085, 0.02, m[2]) for x in (0.55,)]
    [lathe([(0.0, -0.02), (0.17 * g, -0.008), (0.18 * g, 0.010), (0.11 * g, 0.045), (0, 0.055)], paint(h), 26, (x, y - 1.0 + 0.02 * i, z), raw=True) for i, (x, z, g, h) in enumerate(((-0.55, 0.62, 1.0, 0x9a8a62), (-0.38, 0.78, 0.8, 0xa3956f), (-0.62, 0.86, 0.7, 0x8a7a55), (0.95, 0.55, 0.9, 0x9a8a62), (1.10, 0.70, 0.7, 0xa3956f)))]; patch(4.2, 4.4, (0x33351c, 0x41401f, 0x3a4a22), seed, 7000, 0.05, shape=lambda u, v: (u, v + p.mid)); [fern(x, yy, g, i, FERNS) for i, (x, yy, g) in enumerate(((-1.7, p.y0 + 0.5, 0.30), (-0.9, p.y0 + 0.75, 0.26), (0.2, p.y0 + 0.6, 0.30), (1.2, p.y0 + 0.75, 0.24), (1.95, p.y0 + 0.5, 0.28), (0.7, p.y0 + 0.35, 0.18)))]; g = np.random.default_rng(2); caps(g.uniform(-2, 2, 14), p.y0 + g.uniform(0.15, 0.6, 14), g.uniform(0.10, 0.24, 14), g.uniform(0.04, 0.08, 14), (0x4f2e21, 0x5f3f2b), 6); ring_grass(p, seed, 90)


def moon_circle(seed=52):
    """Seven stones round a pool that shows the sky even by day."""
    p = plot(3, 3); m = [paint(h, kind="ashlar", grain=0.25) for h in GREENSTONE]; patch(4.3, 7.0, (0x34451f, 0x405427, 0x4d6430, 0x3a3f1f), seed, 12000, 0.05, shape=lambda u, v: (u, v + p.mid)); out = []
    stones_ = ((0.20, 1.02, 1.35, 0.30, None), (1.05, 0.97, 2.05, -5, "moon"), (2.02, 1.0, 1.70, 7, "root"), (2.95, 0.98, 1.85, -4, "horn"), (3.75, 1.0, 1.10, 13, "bars"), (4.95, 0.96, 0.95, -9, None), (5.75, 1.02, 2.10, 3, "leaf"))
    for i, (q, r, h, lean, sign) in enumerate(stones_):  # no two alike: tall, squat, leaning, one broken off
        x, y = 1.74 * r * math.cos(q), p.mid + 2.75 * r * math.sin(q); w = 0.40 - 0.05 * (i % 3); o = place(boulder((0, 0, h * 0.42), (w, w * 0.85, h * 0.62), seed + 3 * i, m[i % 4], 1.0, 0.16), (x, y, 0), (0, lean, 0)); out.append(o); sign and carve(o, (x + math.sin(math.radians(lean)) * h * 0.6, y - 0.2, h * 0.60), 0.17 + 0.03 * (i % 2), SIGNS[sign], (0x151a17, 0x7d8a78), 0.024, lean)
    ringed = [(1.0 + 0.05 * math.sin(5 * a) + 0.05 * math.sin(3 * a), a) for a in (0.1, 0.42, 0.65, 1.2, 1.5, 1.72, 2.3, 2.52, 2.9, 3.5, 3.72, 4.0, 4.6, 4.78, 5.5, 5.75)]; out += [boulder((1.02 * r * math.cos(a), p.mid + 1.56 * r * math.sin(a), 0.04), (0.12 + 0.10 * abs(math.sin(5 * i)), 0.13 + 0.07 * abs(math.sin(3 * i)), 0.09 + 0.06 * abs(math.sin(7 * i))), seed + 20 + i, m[i % 4], 1.0) for i, (r, a) in enumerate(ringed)]; pond(0, p.mid, 0.96, 1.48, seed, (0x03090b, 0x0a1c22), 0x7f9fa0, around=((-0.55, p.mid - 0.7, 0.05),)); w = np.random.default_rng(seed)
    for i, v in enumerate(np.linspace(-0.93, 0.93, 10)):  # the moon lies in it, though it is day, and every ripple takes a piece of it along
        l, r_ = 0.20 - 0.22 * math.sqrt(1 - v * v), 0.29 - 0.16 * math.sqrt(max(0.0, 1 - (v / 0.92) ** 2)); c, half = (l + r_) / 2 + 0.030 * math.sin(2.1 * i), max(0.02, (r_ - l) / 2) * w.uniform(0.65, 1.0); u = np.linspace(-1, 1, 15); thin = 0.027 * w.uniform(0.6, 1.1) * (1 - u * u); y = p.mid + 0.35 + 0.34 * v + 0.010 * np.sin(5 * u + i); solid(np.concatenate([np.stack([c + half * u, y + k * thin, 0 * u + 0.050], 1) for k in (-1, 1)]), [(j, j + 1, 16 + j, 15 + j) for j in range(14)], paint((0x6d8582, 0x809893, 0x5b7270)[i % 3], rough=0.25))
    bpy.context.view_layer.update(); moss_on(out, 170, MOSSY_, seed, 0.045, 0.5); tree(-0.15, p.y1 - 0.75, 2.5, 5, **dict(OLD, greens=SILVER, bark=0x8a8a7a, spread=0.26, thick=0.030)); [fern(x, p.mid + y, g, i, FERNS) for i, (x, y, g) in enumerate(((-1.5, -1.2, 0.30), (1.45, -1.0, 0.28), (0.7, -2.6, 0.30), (-0.7, -2.7, 0.26), (1.9, 0.9, 0.28), (-1.95, 0.8, 0.28)))]; bush(-1.3, p.mid + 2.6, 0.30, 4, LEAVES); bush(1.35, p.mid + 2.7, 0.28, 6, LEAVES); ring_grass(p, seed, 90)


def leaf_boat(seed=53):
    """A long sledge grown from one bent root, with roped crates on it."""
    p = plot(2, 1); m = bark(); [root(((-1.30, 0.05 + k * 0.30, 0.36), (-1.15, 0.05 + k * 0.32, 0.06), (0.0, 0.05 + k * 0.33, 0.045), (0.95, 0.05 + k * 0.30, 0.06), (1.24, 0.05 + k * 0.20, 0.42), (1.05, 0.05 + k * 0.12, 0.64)), 0.050, 0.026, m[k], 12) for k in (-1, 1)]; wooden([(-1.0 + 0.155 * i, 0.05, 0.15) for i in range(13)], (0.145, 0.70, 0.032), (0x7a6644, 0x6b5839, 0x87734f), turn=0.6, seed=seed); [root(((x, 0.05 + k * 0.33, 0.06), (x, 0.05 + k * 0.38, 0.26), (x + 0.02, 0.05 + k * 0.36, 0.48)), 0.026, 0.018, m[2], 8) for x in (-0.95, -0.35, 0.25, 0.80) for k in (-1, 1)]; [root(((-1.0, 0.05 + k * 0.37, 0.40), (-0.1, 0.05 + k * 0.39, 0.37), (0.86, 0.05 + k * 0.36, 0.42)), 0.024, 0.020, m[1], 8) for k in (-1, 1)]
    chest(-0.68, 0.05, 0.17, 0.50, 0.52, 0.40, 3, 11); chest(-0.10, 0.05, 0.17, 0.54, 0.52, 0.34, -4, 12); chest(-0.40, 0.06, 0.60, 0.42, 0.38, 0.24, 9, 13); [basket_(x, y, g, 0.16, i) for i, (x, y, g) in enumerate(((0.50, 0.10, 0.15), (0.72, -0.06, 0.11)))]; basket_(0.95, -0.62, 0.15, 0, 1); basket_(0.62, -0.66, 0.12, 0, 0); [ball((0.75 + 0.07 * i, -0.86 + 0.03 * (i % 2), 0.028), 0.028, paint(0x7a5834, rough=0.6)) for i in range(4)]; fern(-1.22, -0.55, 0.20, 3, FERNS); grass_round(((-0.9, -0.30, 0.10), (-0.4, -0.32, 0.10), (0.1, -0.32, 0.10), (0.95, -0.62, 0.17), (0.62, -0.66, 0.14)), seed)


def root_edge(i, x, y, turn, g, p):
    """Roots of the great trees go round it, over and under each other."""
    q = math.radians(turn); t = V((math.cos(q), math.sin(q), 0)); o = V((t.y, -t.x, 0)); a = V((x, y, 0.0)); k = 1 if i % 2 else -1; h = g.uniform(0.13, 0.22); r = g.uniform(0.055, 0.085)
    root([a - t * 0.52 + o * 0.07 * k + V((0, 0, -0.03)), a - t * 0.22 - o * 0.03 * k + V((0, 0, h * 0.8)), a + t * 0.10 + o * 0.04 * k + V((0, 0, h)), a + t * 0.54 - o * 0.08 * k + V((0, 0, -0.03))], r, r * 0.55, paint((0x8a7654, 0x78664a, 0x9a8662)[i % 3], kind="leather", grain=0.95))
KNOLL = dict(edge=root_edge, step=0.36, rock=hollowed, turf=(0x54653a, 0x6e804b, 0x8a9862, 0xa0aa78), soil_=(0x3b2d1c, 0x54402a), stone=GREENSTONE[:3])
WOOD = dict(greens=(0x1c3218, 0x355426, 0x567a3a), bark=0x4f4433, ground=(0x2e3318, 0x3b4420, 0x475727, 0x4c4a24))
BIG = {"rocks-2x1": lambda: pile(2, 1, 1.0, 31, peaks=((0.35, 0.2, 1.0), (-0.5, 0.1, 0.8))), "rocks-2x2": lambda: pile(2, 2, 1.55, 33, peaks=((-0.15, 0.35, 1.0), (0.55, 0.05, 0.72))), "rocks-2x2b": lambda: (great_toadstools()), "rocks-3x2": lambda: pile(3, 2, 1.7, 35, peaks=((-0.30, 0.30, 1.0), (0.55, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": fallen_giant, "rocks-3x3": lambda: pile(3, 3, 2.0, 38, peaks=((0.10, 0.35, 1.0), (-0.60, 0.05, 0.62), (0.60, -0.25, 0.55)), birches=((-0.62, 0.62, 2.2, 5), (0.70, 0.45, 1.9, 6))), "rocks-3x3b": moon_circle,
       **trees_of("great-tree", 2, 2, seed=24, **WOOD), **trees_of("great-tree", 3, 3, seed=29, **WOOD), **hills(51, **KNOLL), "crates-2x1": leaf_boat}


def great_toadstools(seed=54):
    """A stand of fungi higher than a house door, their caps like roofs."""
    p = plot(2, 2); patch(2.8, 4.6, (0x33351c, 0x41401f, 0x3a4a22), seed, 5200, 0.05, shape=lambda u, v: (u, v + p.mid)); [toadstool(*w) for w in ((-0.58, p.mid + 0.55, 1.95, 0.78, 54, RUST, BONE_, 0), (0.62, p.mid + 0.95, 1.72, 0.66, 55, OCHRE, BONE_, 2), (0.50, p.mid - 0.75, 1.20, 0.52, 56, OCHRE, BONE_, 0), (-0.72, p.mid - 0.95, 1.02, 0.32, 57, RUST, BONE_, 1), (-0.02, p.mid + 1.75, 1.60, 0.42, 58, RUST, BONE_, 1), (0.0, p.mid - 1.55, 0.58, 0.28, 59, OCHRE, BONE_, 2))]
    g = np.random.default_rng(seed); n = 40; q = g.uniform(0, 6.283, n); caps(np.cos(q) * g.uniform(0.7, 1.25, n), p.mid + np.sin(q) * g.uniform(1.2, 2.1, n), g.uniform(0.12, 0.36, n), g.uniform(0.05, 0.11, n), (0x46331f, 0x5a4529), 7); [fern(x, y, s, i, FERNS) for i, (x, y, s) in enumerate(((-1.1, p.y0 + 0.4, 0.26), (0.9, p.y0 + 0.45, 0.28), (1.1, p.mid + 0.1, 0.24), (-0.1, p.mid - 0.2, 0.24)))]; ring_grass(p, seed, 100)


GROUNDS = {"plain": moss_carpet, "road": lambda: stepping(121, 211, (0x5f5c49, 0x6f6b56), (0x3a3d22, 0x4a4a2a), 0.034, MOSSY_, 0.014), "water": pool, "ford": lambda: ford(0x15362b, (0x4c5237, 0x656a47, 0x333a26), 0x6f9a80, (0x66705a, 0x596350, 0x788068)), "marsh": fern_bog, "forest": old_floor, "hill": lambda: highland((0x3a3f22, 0x4b4d2b), (0x4a6129, 0x5b7534, 0x708a42), GREENSTONE[:3])}
THINGS = {**set_of_houses(GrownHouse, HollowOak), **set_of_houses(LeafHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": green_rocks, "rocks-2": toadstools, "rocks-3": green_man, "crates": harvest, "crates-2": arrows, "crates-3": pods, "crops": flax, "crops-front": lambda: flax(True), "rubble": lambda: rubble(0x74755f, 0x4a3a29, (0x5c4c39, 0x4a6030, 0x4f4131)),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", ivied), ("low-wall", lambda n: pieces(n, root_arm, root_middle)), ("hedge", bramble)) for n in range(16)},
          "detail-1": fern_tuft, "detail-2": lambda: flowers((0xb8bba4, 0xa6ab94), 41, 30, 0.09, 0.020), "detail-3": glowing, "detail-4": leaf_heap, "detail-5": lambda: fallen_branch(0x4f4433, 45, LEAVES), "detail-6": antler, "detail-7": lambda: flowers((0x6a6f9a, 0x7a7ca4), 47, 26, 0.12, 0.018), "detail-8": lambda: puddle((0x2f4a42, 0x4a6458), (0x3a3820, 0x46432a, 0x2f2f1b), 48)}
