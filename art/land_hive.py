"""The land of the hive: cracked amber soil over old comb, clay mounds and paper hives, honey, resin, and stalks that are not quite plants."""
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
from big import massif, plot, broad_hill, hills, trees_of, ring_grass, mound
from land_dwarves import caps, grown, colour, tone

SEDGE = (0x4c4a24, 0x5d592c, 0x716a3a)  # their grass
OLD_CRUST = (0x5a5450, 0x67605a, 0x4c4745, 0x6f675e)  # towers nobody lives in any more: the sun has bleached them grey
CLAY, WAX, DIM_WAX, RESIN = (0x6a4f30, 0x745838, 0x5d4529, 0x7d6142), (0x836637, 0x8f7140, 0x765a30), (0x4e3a1e, 0x5a4424, 0x443219), (0x4a2810, 0x5b3214, 0x3b200d)
PAPER, SHELL, EGG = (0x6f6654, 0x7b715d, 0x625a4b, 0x857a64, 0x57503f), (0x1f2618, 0x2a3320, 0x1a1c18), (0x9c9276, 0xa89d80, 0x8d846a)
HONEY = 0x7a4710


def hexes_at(X, Y, wide, wrap=None):
    """Which cell of a honeycomb a place lies in, how far it is from the cell's wall, and how far along x and y from its middle. `wrap`: cells across and rows up, after which it all repeats."""
    up = wide * 0.866 if wrap is None else MANY * DEPTH / wrap[1]; best = np.full((2, *X.shape), 99.0); at = np.zeros(X.shape, int); off = np.zeros((2, *X.shape))
    for k in (-1, 0, 1):
        r = np.round(Y / up).astype(int) + k; c = np.round(X / wide - 0.5 * (r % 2)).astype(int)
        for j in (-1, 0, 1):
            dx, dy = X - (c + j + 0.5 * (r % 2)) * wide, (Y - r * up) * (wide * 0.866 / up); d = np.hypot(dx, dy); n = (r % wrap[1]) * 4001 + (c + j) % wrap[0] if wrap else r * 4001 + c + j; new = d < best[0]; mid = ~new & (d < best[1]); best[1] = np.where(new, best[0], np.where(mid, d, best[1])); best[0] = np.where(new, d, best[0]); at = np.where(new, n, at); off = np.where(new, np.stack([dx, dy]), off)
    at = np.unique(at, return_inverse=True)[1].reshape(X.shape); return at, (best[1] ** 2 - best[0] ** 2) / 2 / wide, off
def comb(across, rows): g = (np.arange(GRID) + 0.5) / GRID; return hexes_at(*np.meshgrid(g * MANY * TILE, g * MANY * DEPTH), MANY * TILE / across, (across, rows))


# ---------------------------------------------------------------- ground

def amber_soil():
    """Baked ground, split by the sun. Where the crust is gone, the comb of older hives shows."""
    at, edge = cells(121, 301, 0.05); crack = np.exp(-(edge / 0.012) ** 2); bare = np.clip(2.2 * waves(302, 0.9, 2.6) - 2.0, 0, 1); _, rim, _ = comb(44, 82); wall_ = np.exp(-(rim / 0.012) ** 2); h = 0.016 * waves(303, 0.6) - 0.022 * crack * (1 - bare) + 0.012 * wall_ * bare
    C = colour(0x4d3a22, 0x5c472a, 0.5 + 0.4 * waves(304, 0.4)) * tone(at, 3, 0.07); C = blend(C, hue(0x2a1e11), 0.75 * crack * (1 - bare)); C = blend(C, blend(np.tile(hue(0x3b2a14), (GRID, GRID, 1)), hue(0x6b5128), wall_), 0.8 * bare); land(h, C, tint_paint(0.95)); lawn(26000, 305, SEDGE, grown(306, 0.7, 0.9, 0.35), 0.070, height=h); stones(420, 307, 0.012, CLAY, height=h); stones(150, 311, 0.020, OLD_CRUST, height=h); stones(50, 308, 0.016, (0x7a4614, 0x6a3a10), height=h, flat=0.9)


def wax_road():
    """Wax, poured into comb and worn smooth by six feet at a time."""
    at, rim, _ = comb(20, 38); wall_ = np.exp(-(rim / 0.014) ** 2); worn = np.clip(0.55 + 0.4 * waves(311, 0.7), 0.15, 1); h = 0.008 * waves(312, 0.8) + 0.010 * wall_ * (1 - 0.6 * worn); C = colour(0x5f5029, 0x6b5d33, 0.5 + 0.35 * waves(313, 0.6)) * tone(at, 4, 0.05); C = blend(C, hue(0x453719), 0.60 * wall_ * (1 - 0.5 * worn)); C = blend(C, hue(0x75673e), 0.25 * worn); land(h, C, tint_paint(0.6, 0.35)); stones(130, 314, 0.008, CLAY, height=h)


def honey(): water((0x160b03, 0x2c1705), 0x8a5a1c, 0.50)
def thin_honey():
    """Comb that stands just under the honey, and carries."""
    at, rim, _ = comb(16, 30); wall_ = np.clip(1.25 - rim / 0.034, 0, 1); broken = np.clip(1.9 * waves(321, 0.8, 2.4) - 0.35, 0, 1); wall_ = wall_ * (1 - broken); _, crest = ripples(53); C = blend(colour(0x241205, 0x4a2b0c, 0.5 + 0.4 * waves(322, 0.5)), hue(0x6a4f28), 0.58 * wall_ * np.clip(0.75 + 0.4 * waves(324, 0.4), 0.2, 1)); C = blend(C, hue(0x9a7030), 0.22 * crest ** 1.5); land(0.009 * wall_ + 0.003 * crest, C, liquid(0.32)); stones(70, 323, 0.034, WAX, sink=0.45)


def resin_bog(): marsh((0x3b2c18, 0x523d20), (0x33200c, 0x442a11), SEDGE, (0x77703c, 0x867b48, 0x625a30), 21000); g = grown(332, 0.5, 1.0, 0.5); flats(260, 333, 0.020, (0x7a6a4c, 0x6b5c42), g, 0.10, 9)
def husks(): forest_floor((0x33281a, 0x473824), (0x44441f, 0x54532a, 0x676336), (0x5e4a28, 0x6e5a34, 0x4a3a20, 0x5d5a30), 12000, 34000); flats(240, 335, 0.020, (0x857a64, 0x77694e), grown(336, 0.5, 1.0, 0.4), 0.09, 9)
def baked(): highland((0x4d3a22, 0x604a2c), (0x57522a, 0x696334, 0x7c7342), CLAY[:3])


# ---------------------------------------------------------------- what they make

def cells_(C, r, deep, hexes, fill=0x1a1008, across=(1, 0, 0), up=(0, 0, 1), glow=0.0, thick=0.20, seed=0, tall=1.0):
    """Six-sided cells with open mouths at the places C, all in one mesh. `across` and `up` span the mouth; they are `deep`. `fill` is what one sees in them."""
    C = np.asarray(C, float).reshape(-1, 3); n = len(C); a_, b_ = np.array(across, float), np.array(up, float); out = np.cross(a_, b_); q = np.radians(np.arange(6) * 60 + 30); ring = np.cos(q)[:, None] * a_ + np.sin(q)[:, None] * b_ * tall; rnd = np.random.default_rng(seed); k = 1 - thick
    L = np.stack([ring * r - out * deep, ring * r - out * 0.012 * (deep > 0.02), ring * r * 0.95, ring * r * k, ring * r * k * 0.97 - out * min(deep * 0.8, 0.05)]).reshape(-1, 3); P = C[:, None] + L; i = np.arange(6); j = (i + 1) % 6; F = np.concatenate([np.stack([i + 6 * m, j + 6 * m, j + 6 * m + 6, i + 6 * m + 6], 1) for m in range(4)]); shade = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=n)] * rnd.uniform(0.86, 1.14, (n, 1)); T_ = np.repeat(shade[:, None], 30, 1); T_[:, 24:] *= 0.45; T_[:, 12:18] *= 1.12
    solid(P.reshape(-1, 3), (F[None] + 30 * np.arange(n)[:, None, None]).reshape(-1, 4), tint_paint(0.6), tint=np.clip(T_, 0, 1).reshape(-1, 3)).data.shade_flat(); base = (C[:, None] + ring * r * k * 0.98 - out * min(deep * 0.75, 0.045)).reshape(-1, 3); w = np.concatenate([np.array([(0, 1, 2, 3), (0, 3, 4, 5)]) + 6 * m for m in range(n)]); return solid(base, w, paint(fill, rough=0.25, glow=glow))


def pellets(P, r, hexes, seed, squash=0.75):
    """Clay carried here in a thousand mouths: small lumps, all in one mesh."""
    P = np.asarray(P, float); n = len(P); rnd = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); B = np.array([v.co for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); S = r * rnd.uniform(0.7, 1.25, (n, 1, 1)) * np.array((1.15, 1.0, squash)) * rnd.uniform(0.85, 1.15, (n, 1, 3)); C = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=n)] * rnd.uniform(0.84, 1.14, (n, 1))
    o = solid((P[:, None] + B[None] * S).reshape(-1, 3), (F[None] + len(B) * np.arange(n)[:, None, None]).reshape(-1, 3), tint_paint(0.95), tint=np.repeat(np.clip(C, 0, 1), len(B), 0)); o.data.shade_smooth(); return o


def spire(x, y, r, high, seed, z=-0.03, holes=3, hexes=CLAY):
    """A chimney of the mound: fluted clay that leans a little, with holes to breathe through."""
    rnd = random.Random(seed); a, b, c = (rnd.uniform(0, 6) for _ in range(3)); n = 15; rows = [(r * (1.18 - 0.95 * (i / n) ** 1.25) * (1 + 0.07 * math.sin(i * 1.9 + a)), high * i / n) for i in range(n)] + [(r * 0.12, high), (0, high * 1.015)]; o = lathe(rows, paint(hexes[seed % len(hexes)], kind="ashlar", grain=0.5), 56, (x, y, z), wobble=lambda q, k: 1 + (0.13 * math.sin(5 * q + a + 2.0 * k) + 0.08 * math.sin(9 * q + b) + 0.04 * math.sin(17 * q + 9 * k + c)) * (1 - 0.5 * k)); dark = paint(0x140d07, rough=1.0)
    for i in range(holes): k = 0.25 + 0.22 * i; q = rnd.uniform(-0.7, 0.7); R = r * (1.18 - 0.95 * k ** 1.25); ball((x + math.sin(q) * R * 0.97, y - math.cos(q) * R * 0.97, z + high * k), (r * 0.15, r * 0.10, r * 0.17), dark)
    return o


def egg(at, r, turn=(0, 0, 0), k=0): return place(lathe([(0.0, -1.35), (0.55, -1.15), (0.92, -0.45), (0.96, 0.15), (0.72, 0.90), (0.35, 1.28), (0.0, 1.38)], paint(EGG[k % 3], kind="bone", rough=0.9), 28), at, turn, r)
def clutch(spots, r, seed): rnd = random.Random(seed); [egg((x, y, z + r * 0.9), r * rnd.uniform(0.85, 1.12), (rnd.uniform(-28, 28), rnd.uniform(-28, 28), 0) if z == 0 else (90 + rnd.uniform(-20, 20), 0, rnd.uniform(0, 180)), i) for i, (x, y, z) in enumerate(spots)]
def jar(x, y, r, z=0.0, full=True): m = paint(CLAY[1], kind="ashlar"); lathe([(r * 0.55, 0), (r * 0.95, r * 0.45), (r, r * 0.95), (r * 0.72, r * 1.55), (r * 0.60, r * 1.70), (r * 0.68, r * 1.82), (r * 0.56, r * 1.82), (r * 0.52, r * 1.62), (0, r * 1.58)], m, 32, (x, y, z), raw=True); full and ball((x, y, z + r * 1.66), (r * 0.54, r * 0.54, r * 0.07), paint(HONEY, rough=0.15)); full and tube([V((x + r * 0.2, y - r * 0.60, z + r * 1.80)), V((x + r * 0.22, y - r * 0.92, z + r * 1.25)), V((x + r * 0.22, y - r * 1.02, z + r * 0.75))], [r * 0.10, r * 0.09, r * 0.12], paint(HONEY, rough=0.15), seg=10)
def lamp(x, y, z, r=0.05): ball((x, y, z), (r, r, r * 1.2), paint(0xb8701c, glow=0.9, rough=0.3)); [tube([V((x + r * 1.02 * math.cos(q), y + r * 1.02 * math.sin(q), z - r * 0.9)), V((x + r * 1.1 * math.cos(q), y + r * 1.1 * math.sin(q), z)), V((x, y, z + r * 1.3))], [0.006] * 3, paint(RESIN[0], rough=0.4), seg=6, n=3) for q in np.linspace(0, 6.283, 6)[:-1]]


class Mound(House):
    """Clay carried in mouths and set with spit: thick walls full of small lumps, cells for windows, and spires that breathe."""
    door_at, panes = (0, 0, 2), ((0,), (-0.8, 0.9))
    FLOOR, UPPER, wood = WAX, DIM_WAX, 0x5a3a1c; edge, earth_ = (0x4a3520, 0x553d25), (0x4d3a22, 0x5c472a); lumps = CLAY

    def setup(s): s.wall = paint(s.lumps[2], kind="ashlar", grain=0.5)
    def crust(s, a, b, z, high, y, seed, keepout=()):
        """The lumps on one stretch of the front."""
        r = 0.050; n, m = max(2, round((b - a) / (r * 1.55))), max(2, round(high / (r * 1.25))); U, H_ = np.meshgrid(np.arange(n) + 0.5, np.arange(m) + 0.5); U = (U + 0.5 * (np.arange(m)[:, None] % 2) - 0.25) / n * (b - a) + a; H_ = H_ / m * high; rnd = np.random.default_rng(seed); P = np.column_stack([U.ravel() + rnd.normal(0, 0.008, U.size), np.full(U.size, y) - 0.012 * np.sin(5 * U.ravel()) + rnd.normal(0, 0.006, U.size), z + H_.ravel() + rnd.normal(0, 0.006, U.size)]); k = np.ones(len(P), bool)
        for x, h, w, t in keepout: k &= ((P[:, 0] - x) / w) ** 2 + ((P[:, 2] - h) / t) ** 2 > 1
        P = P[k & (P[:, 0] > a) & (P[:, 0] < b)]; pellets(P, r, s.lumps, seed)

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z - 0.04; gaps = [] if cut else [(x, z + 0.63, 0.20, 0.20) for x in s.bays(f)] + ([(s.door, z + 0.42, 0.33, 0.62)] if f == 0 else [])
        for a, b in s.runs(f, 0.29 if cut else 0.24): box((b - a, WALL - 0.03, z + high - low), ((a + b) / 2, s.front_y + 0.015, (low + z + high) / 2), s.wall, 0); s.crust(a, b, low, z + high - low, s.y0 + 0.030, s.seed + f + int(9 * a), gaps)
        if cut: return
        if f: pellets(np.column_stack([np.linspace(s.x0, s.x1, 26 * s.W), np.full(26 * s.W, s.y0 + 0.01), z - 0.03 + 0.012 * np.sin(np.arange(26 * s.W) * 0.7)]), 0.062, s.lumps, 3)
        for i, x in enumerate(s.bays(f)): s.comb_window(x, z + 0.63, (3 * i + 2 * f + s.W) % 4 == 0)
        if f == 0: box((0.60, WALL - 0.03, high - 0.92), (s.door, s.front_y + 0.015, z + 0.92 + (high - 0.92) / 2), s.wall, 0); s.crust(s.door - 0.30, s.door + 0.30, z + 0.92, high - 0.92, s.y0 + 0.030, 8, gaps); s.doorway(z)

    def comb_window(s, x, z, lit, y=None, day=False):
        """Seven cells of wax. Whoever is at home has a lamp behind it."""
        y = s.y0 + 0.012 if y is None else y; r = 0.066; at = [(x, y - 0.03, z)] + [(x + math.cos(q) * r * 1.732, y - 0.03, z + math.sin(q) * r * 1.732) for q in np.radians(np.arange(6) * 60)]; cells_(at, r, 0.09, WAX, 0x8f949c if day else 0xa8681c if lit else 0x1a1209, glow=0.30 if day else 0.55 if lit else 0.0, seed=int(9 * x) % 7, thick=0.22)

    def doorway(s, z):
        """A round hole with a rim of resin, and a curtain of threads."""
        x, y = s.door, s.y0; q = np.linspace(-0.62, math.pi + 0.62, 26); line = [V((x + 0.265 * math.cos(a), y - 0.012, z + 0.52 + 0.46 * math.sin(a))) for a in q]; line = [V((x + 0.235, y - 0.012, z))] + line + [V((x - 0.235, y - 0.012, z))]; mesh([(p.x, y + 0.045, p.z) for p in line], [tuple(range(len(line)))[::-1]], paint(0x120b06, rough=1.0), smooth=False); tube(line, [0.050 + 0.008 * math.sin(i * 1.7) for i in range(len(line))], paint(RESIN[1], rough=0.35), seg=14, n=2); rnd = random.Random(4); [beam((x + u, y + 0.02, z + 0.52 + 0.44 * math.sqrt(max(0, 1 - (u / 0.25) ** 2))), (x + u + rnd.uniform(-0.01, 0.01), y + 0.015, z + rnd.uniform(0.10, 0.42)), 0.013, paint(PAPER[i % 5]), 0) for i, u in enumerate(np.linspace(-0.21, 0.21, 11))]; lamp(x + 0.40, y - 0.05, z + 0.80, 0.045); spandrel(x, y + 0.040, z, [(p.x - x, p.z - z) for p in line], STOREY - 0.02, s.wall); s.step()

    def step(s): ball((s.door, s.y0 - 0.03, 0.0), (0.34, 0.10, 0.05), paint(WAX[0], rough=0.5))

    def floor(s, z, f):
        """Capped comb, walked smooth."""
        X, Y = np.meshgrid(np.arange(s.x0 + WALL - 0.02, s.x1 - WALL + 0.02, 0.014), np.arange(s.y0 + WALL - 0.02, s.y1 - WALL + 0.02, 0.016)); at, rim, _ = hexes_at(X + 3, Y + 3, 0.225); wall_ = np.exp(-(rim / 0.009) ** 2); rnd = np.random.default_rng(s.seed + f); C = np.array([hue(h) for h in (s.UPPER if f else s.FLOOR)])[rnd.integers(3, size=at.max() + 1)[at]] * rnd.uniform(0.92, 1.08, at.max() + 1)[at][..., None]; C = blend(C, hue(0x2e1f0d), 0.55 * wall_) * s.light(f)(X, Y)[..., None]; n, m = X.shape; a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); solid(np.stack([X, Y, z - 0.006 * wall_ + 0.004 * np.sin(3 * X) * np.sin(2 * Y)], -1).reshape(-1, 3), np.stack([a, a + 1, a + m + 1, a + m], 1), paint(0x808080, kind="ashlar", tint=True, rough=0.6), tint=np.clip(C, 0, 1).reshape(-1, 3)); s.slab(z - 0.05)

    def sides(s, z, f): [(box((WALL - 0.03, s.y1 - s.y0 - 0.1, LOW), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), s.wall, 0), pellets([(k * (s.x1 - WALL + 0.022), y, z + h) for h in np.arange(0.04, LOW, 0.075) for y in np.arange(s.y0 + 0.08, s.y1 - 0.05, 0.095)], 0.045, s.lumps, 5 + k)) for k in (-1, 1)]
    def back(s, z, f):
        y = s.y1 - WALL; box((2 * s.x1, WALL, BACK_LOW), (0, s.back_y, z + BACK_LOW / 2), paint(0x7a5f3c, kind="ashlar", grain=0.5), 0); n = round(2 * s.x1 / 0.5) + 1; [tube([V((x, y - 0.01, z)), V((x + 0.01, y - 0.03, z + BACK_LOW * 0.5)), V((x, y - 0.005, z + BACK_LOW))], [0.075, 0.045, 0.070], paint(CLAY[i % 4], kind="ashlar", grain=0.5), seg=14) for i, x in enumerate((s.x0 + 0.06, *(t + TILE / 2 for t in s.tiles[:-1]), s.x1 - 0.06))]; [s.comb_window(x, z + 0.47, False, y - 0.03, True) for x in s.bays(f, True)]

    def inside(s, z, f):
        y = s.y1 - WALL; r = random.Random(s.seed + f)
        for i, x in enumerate(s.tiles):
            what = ("pantry", "garden", "eggs")[(i + s.W - 1) % 3] if f == 0 else ("bed", "pantry", "bed")[i % 3]; x += 0.12 if i == 0 else 0
            if what == "pantry": [jar(x + a, y - b, c, z) for a, b, c in ((-0.30, 0.18, 0.125), (0.0, 0.16, 0.14), (0.30, 0.18, 0.12), (0.14, 0.42, 0.095))]
            elif what == "garden": ball((x, y - 0.27, z), (0.42, 0.24, 0.09), paint(0x2f2413)); g = np.random.default_rng(4 + i); n = 26; q, d = g.uniform(0, 6.283, n), np.sqrt(g.random(n)); caps(x + np.cos(q) * d * 0.34, y - 0.27 + np.sin(q) * d * 0.18, z + g.uniform(0.14, 0.25, n), g.uniform(0.035, 0.065, n), (0x7a705a, 0x8a7c62, 0x6b6150), 5)
            elif what == "eggs": ball((x, y - 0.25, z), (0.40, 0.23, 0.07), paint(RESIN[1], rough=0.4)); clutch([(x + a, y - 0.25 + b, z + 0.01) for a, b in ((-0.24, 0.02), (-0.08, 0.09), (0.08, 0.05), (0.24, 0.03), (-0.15, -0.10), (0.02, -0.09), (0.18, -0.10))], 0.082, 6 + i)
            else: tube([V((x - 0.30, y - 0.26, z + 0.10)), V((x, y - 0.27, z + 0.12)), V((x + 0.32, y - 0.26, z + 0.10))], [(0.10, 0.07), (0.19, 0.12), (0.12, 0.08)], paint(PAPER[1 + i % 2], kind="leather", grain=0.5), seg=24, side=(0, 1, 0)); ball((x - 0.02, y - 0.30, z + 0.20), (0.22, 0.10, 0.055), paint(0x231a12, rough=1.0))
        s.rugs(z, f); s.way(z, f)
        for k, side in s.along(f): lamp(side * (s.x1 - 0.24), s.y0 + (k + 1) * DEPTH - 0.05, z + 0.16, 0.075); lathe([(0.10, 0), (0.05, 0.03), (0.04, 0.08), (0.07, 0.10), (0, 0.10)], paint(RESIN[1], rough=0.4), 20, (side * (s.x1 - 0.24), s.y0 + (k + 1) * DEPTH - 0.05, z), raw=True)

    def rugs(s, z, f):
        """A wing, big enough to sleep on."""
        x, y, l = s.tiles[-1] * 0.45, (s.y0 + s.y1) / 2 - 0.25, 0.8 * s.x1 + 0.45; wing_(x, y, z + 0.012, l, 24 + 40 * f)

    def tops(s):
        """The rounded tops, two to three on each tile, in no order; the highest stands well back."""
        r = random.Random(s.seed + 5); deep = s.y1 - s.y0; n = round(deep / 1.05); out = []
        for j in range(n):
            for i in range(s.W): k = (j + 0.5) / n; big = 0.55 + 0.45 * math.sin(math.pi * min(1, k * 1.25)) if (i + j) % 2 else 0.55; a = r.uniform(0.62, 0.82) * (0.85 + 0.25 * big); out.append((s.tiles[i] * 0.84 + (0.22 if j % 2 else -0.22) + r.uniform(-0.1, 0.1), s.y0 + deep * (0.05 + 0.88 * k) + r.uniform(-0.1, 0.1), a, a * 1.15, r.uniform(0.60, 0.80) * big))
        return out

    def coat(s, X, Y, Z, D):
        """Relief and colour of the clay: gutters that rain has washed, pale tops, dark seams."""
        g = np.random.default_rng(s.seed); lump = g.normal(0, 1, X.shape); near = np.argmax(D, -1); t = np.array(s.tops())[near]; q = np.arctan2(X - t[..., 0], t[..., 1] - Y); wash = np.abs(np.sin(6.5 * q + near + 0.8 * np.sin(5 * Z + near))) ** 0.7; H = 0.055 * wash * np.clip(Z * 4, 0, 1) + 0.022 * np.sin(4.1 * X + 1.7 * np.sin(3.3 * Y)) + 0.007 * lump; return H, colour_(0x3b2a17, s.lumps[3], np.clip(0.18 + 0.50 * Z / 0.7 + 0.42 * (wash - 0.5) + 0.07 * lump, 0, 1))

    def core(s, z): box((2 * s.x1 - 0.34, s.y1 - s.y0 - 0.30, z - 0.05), (0, (s.y0 + s.y1) / 2 - 0.05, (z - 0.05) / 2), paint(0x1d1712), 0)
    def roof(s, z):
        r = Domes(z, s, s.tops(), 0.13, s.seed); X, Y = np.meshgrid(np.arange(s.x0 - 0.03, s.x1 + 0.03, 0.024), np.arange(s.y0 - 0.04, s.y1 + 0.03, 0.024)); D = r.each(X, Y); Z = r.high(X, Y); H, C = s.coat(X, Y, Z, D); skin(X, Y, z + 0.02 + Z + H, C, keep=r.inside(X, Y) > -0.01); s.lie(r, z); s.buttresses(z)

    def lie(s, r, z):
        """Lumps on the clay, breathing holes that look to the front, and here and there a chimney."""
        g = np.random.default_rng(s.seed + 1); k = 900 * s.W * s.H; x, y = g.uniform(s.x0, s.x1, k), g.uniform(s.y0, s.y1, k); ok = r.inside(x, y) > 0.03; x, y = x[ok], y[ok]; pellets(np.column_stack([x, y, z + 0.045 + r.high(x, y)]), 0.026, s.lumps, s.seed + 2); dark = paint(0x140d07, rough=1.0); rnd = random.Random(s.seed)
        for i, (x, y, a, b, h) in enumerate(s.tops()):
            if h > 0.52: spire(x, y + 0.05, 0.15 + 0.10 * h, 0.42 + 0.2 * rnd.random(), i + s.seed, z + h - 0.10, 2, s.lumps)
            for q in (rnd.uniform(-0.8, -0.2), rnd.uniform(0.2, 0.8))[:1 + i % 2]: u, v = x + math.sin(q) * a * 0.72, y - math.cos(q) * b * 0.72; float(r.inside(np.array(u), np.array(v))) > 0.15 and place([ball((0, 0, 0), (0.060, 0.030, 0.072), dark), tube([V((0.066 * math.cos(w), -0.010, 0.080 * math.sin(w))) for w in np.linspace(0, 6.283, 13)], [0.020] * 13, s.wall, seg=8, n=1)], (u, v, z + 0.075 + float(r.high(np.array(u), np.array(v)))))

    def buttresses(s, z):
        """Clay piled against the walls from outside, broad at the foot, thin where it runs into the roof."""
        rnd = random.Random(s.seed + 3); spots = [(k * (s.x1 - 0.04), s.y0 + 0.05, 0.17) for k in (-1, 1)] + [(x + TILE / 2, s.y0 + 0.02, 0.14) for x in s.tiles[:-1]]
        for i, (x, y, w) in enumerate(spots):
            a = rnd.uniform(0, 6); line = [V((x + rnd.uniform(-0.03, 0.03), y - 0.09 * (1 - t) ** 1.5 + 0.13 * t ** 3, -0.05 + (z + 0.17) * t)) for t in np.linspace(0, 1, 7)]; tube(line, [(w * (1.25 - 0.55 * t) * (1 + 0.09 * math.sin(7 * t + a)), w * (0.95 - 0.35 * t)) for t in np.linspace(0, 1, 7)], s.wall, seg=20, side=(1, 0, 0))
            g = np.random.default_rng(i + s.seed); n = int(150 * z); t, q = g.uniform(0, 1, n), g.uniform(-1.5, 1.5, n); P = np.array([line[0].lerp(line[-1], v) for v in t]); rad = w * (1.25 - 0.55 * t); pellets(np.column_stack([P[:, 0] + np.sin(q) * rad * 0.97, np.interp(t, np.linspace(0, 1, 7), [p.y for p in line]) - np.cos(q) * rad * 0.74, P[:, 2]]), 0.046, s.lumps, i)

    def ruin(s):
        s.dirt((0x3b2c18, 0x4b3920))
        for k, (y, runs) in enumerate(((s.front_y, s.runs(0)), (s.back_y, [(s.x0, s.x1)]))): [s.stump(a, b, y, k, 0) for a, b in runs]
        [s.stump(s.y0 + WALL, s.y1 - WALL, k * (s.x1 - WALL / 2), k + 3, 1) for k in (-1, 1)]; s.came_down(s.lumps, (0x4a3820, 0x66502f), False); rnd = np.random.default_rng(s.seed); n = 60 * s.W * s.H; x, y = rnd.uniform(s.x0 + 0.15, s.x1 - 0.15, n), rnd.uniform(s.y0 + 0.15, s.y1 - 0.15, n); e = np.minimum(np.minimum(x - s.x0, s.x1 - x), np.minimum(y - s.y0, s.y1 - y)); k = rnd.random(n) < np.clip(1.1 - 1.9 * e, 0.10, 1); pellets(np.column_stack([x, y, 0 * x + SILL + 0.02])[k], 0.060, s.lumps, 4); cells_(np.column_stack([x, y, 0 * x + SILL + 0.03])[~k][:9 * s.W], 0.075, 0.03, DIM_WAX, 0x120b06, across=(1, 0, 0), up=(0, 0.9, 0.35), seed=2); s.foot(120); s.weeds(); s.step()

    def stump(s, a, b, at, k, axis):
        top = s.ragged(k, (0.40, 0.95, 0.70, 0.70, 0.70)[k]); r = 0.055; u = np.arange(a + r, b - r / 2, r * 1.6); P = np.array([(x, v, h) for x in u for v in (-0.045, 0.045) for h in np.arange(0, top(x), r * 1.3)]); x, v, h = P.T; pellets(np.column_stack([x, at + v, h] if axis == 0 else [at + v, x, h]), r, s.lumps, 11 + k)
    rafters = (0x5a3a1c, 0x6a4a28)
    def weeds(s): Timbered.weeds(s)

    def strew(s, high, seed):
        """Clay, back to the lumps it was made of, and some of the comb."""
        P, _ = s.lying(high, 170, seed, 0, 0.02, 0.05); g = np.random.default_rng(seed); pellets(P[g.random(len(P)) < 0.5], 0.050, s.lumps, seed); k = P[g.random(len(P)) < 0.35]; pellets(k, 0.082, s.lumps, seed + 1); P, T_ = s.lying(high, 7, seed + 2, 16, 0.12, 0.0); many(P + (0, 0, 0.05), (0.24, 0.17, 0.13), s.lumps, turn=T_, seed=seed, bevel=0.035, grain=0.4)


def colour_(a, b, k): return hue(a) + (hue(b) - hue(a)) * np.asarray(k)[..., None]


def wing_(x, y, z, long, turn, hexes=(0x6b6a50, 0x8a8565), vein=0x3d3420):
    """The wing of something large: clear skin between dark veins."""
    q = np.linspace(0, 1, 26); top = 0.20 * np.sin(math.pi * q ** 0.75) ** 0.8; low = -0.16 * np.sin(math.pi * q ** 1.35) ** 0.8; U = np.linspace(0, 1, 9); G = np.stack([np.stack([q - 0.5, top * (1 - u) + low * u, 0.02 * np.sin(5 * q + 4 * u)], 1) for u in U]) * long; k = 0.5 + 0.5 * np.sin(9 * G[..., 0] / long + 5 * G[..., 1] / long); a = (np.arange(8)[:, None] * 26 + np.arange(25)).ravel(); parts = [solid(G.reshape(-1, 3), np.stack([a, a + 1, a + 27, a + 26], 1), tint_paint(0.25), tint=colour_(*hexes, k).reshape(-1, 3))]; m = paint(vein, rough=0.6)
    parts += [tube([V(p) + V((0, 0, 0.006)) for p in G[i][::5]], [0.010 * long * (1.6 if i in (0, 2) else 1)] * 6, m, seg=6, n=3) for i in (0, 2, 4, 6, 8)] + [tube([V(p) + V((0, 0, 0.006)) for p in G[i:i + 3, j + (i % 4)]], [0.006 * long] * 3, m, seg=5, n=2) for i in (0, 2, 4, 6) for j in (4, 8, 12, 16, 20)]; return place(parts, (x, y, z), (0, 0, turn))


def scales(r, hexes, seed, long, wide, which, lift=0.05, shade=None):
    """Round scales over a whole roof, each row over the one below. `which(u, v, number)` gives the colour of each place on a scale, `shade` how bright it is: u runs across from -1 to 1, v up from 0 to 1."""
    rnd = np.random.default_rng(seed); C_ = np.array([hue(h) for h in hexes]); nu, nv = 15, 14
    for w in r.wings:
        for k in w.slopes:
            run = math.hypot(k.run, k.rise); rows = max(2, round(run / (long * 0.55))); n = math.ceil(k.length / (wide * 0.72)); V_, F, C = [], [], []; v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(-1, 1, nu), indexing="ij"); a = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); q = np.stack([a, a + 1, a + nu + 1, a + nu], 1)
            for j in range(rows + 1):
                for i in range(n + 1):
                    U = np.clip((i + 0.5 * (j % 2)) * k.length / n + u * wide * 0.52, -0.03, k.length + 0.03).ravel(); T = np.clip(j / rows - 0.04 + (long * (v + 0.30 * np.abs(u) ** 2.2 * (1 - v)) + rnd.normal(0, 0.01)) / run, -0.05, 1.0).ravel(); P = k.at(U, T); ok = np.abs(r.high(P[:, 0], P[:, 1]) - np.clip(T, 0, 1) * k.rise) < 0.03; F.append(q[ok[q].all(1)] + len(V_) * nu * nv)
                    V_.append(np.column_stack([P, r.z + T * k.rise + 0.026 + 0.006 * (i % 2) + lift * (1 - v.ravel()) * (1 - 0.6 * np.abs(u.ravel()))])); C.append((C_[which(u, v, rnd.integers(len(hexes)))] * rnd.uniform(0.86, 1.08) * (1 if shade is None else shade(u, v)[..., None])).reshape(-1, 3))
            solid(np.concatenate(V_), np.concatenate(F), tint_paint(0.95), tint=np.clip(np.concatenate(C), 0, 1)).modifiers.new("t", "SOLIDIFY").thickness = 0.008


class PaperHive(Mound):
    """Chewed wood, layer over layer: walls in grey bands and a roof of paper scales."""
    door_at, panes = (0, 1, 1), ((-0.9, 0.7), (0.2,))
    lumps = PAPER; edge = (0x3f3828, 0x4a4230)
    def crust(s, a, b, z, high, y, seed, keepout=()):
        n, m = max(8, int((b - a) / 0.02)), max(10, int(high / 0.012)); U, H_ = np.meshgrid(np.linspace(a, b, n), np.linspace(0, high, m)); band = (z + H_) / 0.085 + 0.35 * np.sin(3.1 * U + seed) + 0.25 * np.sin(7.3 * U + 1.7 * np.floor((z + H_) / 0.085)); k = np.floor(band).astype(int); t = band - k; rnd = np.random.default_rng(5); shade = np.array([hue(h) for h in PAPER])[rnd.integers(5, size=400)[k % 400]]; fine = 0.93 + 0.07 * np.sin(band * 19); P = np.stack([U, y - 0.030 + 0.030 * t - 0.010 * np.sin(4 * U), z + H_], -1); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([i, i + 1, i + n + 1, i + n], 1); Q = P.reshape(-1, 3)[F].mean(1); keep_ = np.ones(len(F), bool)
        for x, h, w, l in keepout: keep_ &= ((Q[:, 0] - x) / w * 1.1) ** 2 + ((Q[:, 2] - h) / l * 1.1) ** 2 > 1
        solid(P.reshape(-1, 3), F[keep_], tint_paint(0.95), tint=np.clip(shade * (fine * (0.70 + 0.32 * t))[..., None], 0, 1).reshape(-1, 3))

    def coat(s, X, Y, Z, D):
        """Sheets of paper, one over the other, their torn edges in rings round every top."""
        g = np.random.default_rng(s.seed); near = np.argmax(D, -1); band = Z / 0.082 + 0.45 * np.sin(3.7 * X + near) + 0.35 * np.sin(4.9 * Y + 2 * near) + 0.10 * np.sin(23 * X + 17 * Y); k = np.floor(band).astype(int); t = band - k; shade = np.array([hue(h) for h in PAPER])[g.integers(5, size=600)[(k + 37 * near) % 600]]; return 0.034 * (1 - t) - 0.01, shade * ((0.66 + 0.36 * np.clip(t * 5, 0, 1)) * (0.95 + 0.05 * np.sin(band * 25)) * np.clip(0.80 + 0.35 * Z, 0, 1.05))[..., None]

    def lie(s, r, z):
        """A hole or two to fly in and out, with a rim of wax."""
        for i, (x, y, a, b, h) in enumerate(s.tops()):
            if h > 0.5 or i == 0: u, v = x + (0.1 if i % 2 else -0.1), y - b * 0.66; h_ = z + 0.05 + float(r.high(np.array(u), np.array(v))); place([ball((0, 0, 0), (0.085, 0.04, 0.095), paint(0x140d07, rough=1.0)), tube([V((0.092 * math.cos(w), -0.012, 0.10 * math.sin(w))) for w in np.linspace(0, 6.283, 15)], [0.024] * 15, paint(DIM_WAX[1], rough=0.6), seg=8, n=1)], (u, v, h_))
    def buttresses(s, z): [tube([V((k * (s.x1 - 0.05), s.y0 + 0.05 - 0.05 * math.sin(3 * t), -0.04 + (z + 0.10) * t)) for t in np.linspace(0, 1, 6)], [0.13 * (1 + 0.12 * math.sin(9 * t + k)) for t in np.linspace(0, 1, 6)], paint(PAPER[1]), seg=18) for k in (-1, 1)]


class Chimney(Mound):
    """A single tall spire of the mound, hollow, with a sentry's room on each floor."""
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def front(s, f, z, high, cut):
        super().front(f, z, high, cut); low = -0.03 if f == 0 else z - 0.05
        if not cut: [tube([V((x, s.y0 + 0.02, low)), V((x + 0.01, s.y0 - 0.02, (low + z + high) / 2)), V((x, s.y0 + 0.02, z + high))], [0.105 if f == 0 else 0.092, 0.080, 0.092], paint(CLAY[i], kind="ashlar", grain=0.5), seg=18) for i, x in enumerate((s.x0 + 0.07, s.x1 - 0.07))]
    def tops(s): m = (s.y0 + s.y1) / 2; return ((0.02, m + 0.1, 0.62, 0.95, 0.62), (-0.32, m - 0.55, 0.42, 0.55, 0.34), (0.34, m + 0.65, 0.40, 0.50, 0.42), (0.34, m - 0.65, 0.40, 0.42, 0.24))
    def lie(s, r, z): super().lie(r, z); m = (s.y0 + s.y1) / 2; [spire(x, m + y, a, h, i + 3, z + 0.12, 2) for i, (x, y, a, h) in enumerate(((-0.34, -0.45, 0.20, 0.50), (0.34, 0.65, 0.20, 0.62)))]
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); jar(s.x1 - 0.28, y - 0.18, 0.115, z); lamp(0.08, y - 0.12, z + 0.10, 0.06)


# ---------------------------------------------------------------- stalks

def parasol(x, y, high, seed, wide=0.42, hexes=(0x6b5f50, 0x776954, 0x5c5044)):
    """A stalk with one soft roof on top."""
    toadstool(x, y, high, wide, seed, (0x3b3226, 0x75684f), (0x4f4736, 0x857a60), (0, 1)[seed % 2])


def horsetail(x, y, high, seed, greens=(0x3f4a22, 0x55602e, 0x6b743c)):
    """Older than trees: joints, with a wheel of needles at every one."""
    rnd = np.random.default_rng(seed); n = max(7, round(high / 0.20)); m = [paint(h, kind="leather", grain=0.5) for h in (0x5d6236, 0x6b6c40)]; lean = rnd.normal(0, 0.05, 2); at = lambda t: V((x + lean[0] * t * high, y + lean[1] * t * high, t * high)); r = 0.052 * high / 2.6; P, Q, S_ = [], [], []
    for i in range(n):
        a, b = at(i / n), at((i + 1) / n); k = 1 - 0.80 * i / n; tube([a, a.lerp(b, 0.9), b], [r * k, r * k * 0.94, r * k * 1.02], m[i % 2], seg=14, n=2); lathe([(r * k * 1.02, -0.025), (r * k * 1.25, 0.0), (r * k * 1.0, 0.02)], paint(0x2c2413), 16, tuple(b), raw=True)
        if i < 1: continue
        c = 26; q = np.arange(c) / c * 6.283 + rnd.uniform(0, 1); l = high * 0.155 * (1.15 - 0.85 * abs(i / n - 0.35)) * rnd.uniform(0.85, 1.1, c) * (1.0 if i < n - 1 else 0.6); t = np.linspace(0, 1, 6)[None, :, None]; d = np.stack([np.cos(q), np.sin(q), 0 * q], 1); S_.append(np.array(b)[None, None] + d[:, None] * l[:, None, None] * t + np.array((0, 0, 1.0))[None, None] * l[:, None, None] * (0.75 * t - 0.75 * t ** 2.2))
    S = np.concatenate(S_); c = rnd.integers(3, size=len(S)); [strands_object(S[c == i], hair_paint(greens[i], tips=1.15), 0.013) for i in range(3)]
    if seed % 2: top = at(1); lathe([(0.0, -0.02), (0.030, 0.0), (0.042, 0.07), (0.030, 0.15), (0.0, 0.18)], paint(0x6b5230, kind="ashlar"), 20, tuple(top))


def small(count, seed, spread=(0.62, 0.55), mid=0.0): g = np.random.default_rng(seed); caps(g.uniform(-spread[0], spread[0], count), mid + g.uniform(-spread[1], spread[1], count), g.uniform(0.10, 0.34, count), g.uniform(0.04, 0.10, count), (0x6b5f50, 0x776954, 0x5c5044), seed, 0x8a7d62)
def forest(): woods(((parasol, -0.34, 0.52, 2.35, dict(wide=0.52)), (parasol, 0.40, 0.88, 2.90, dict(wide=0.58)), (parasol, 0.46, -0.22, 1.75, dict(wide=0.38))), 103, (), (), SEDGE); small(9, 104, (0.66, 0.35), -0.35)
def forest_2(): woods(((horsetail, -0.42, 0.55, 2.75), (horsetail, 0.10, 0.95, 3.10), (horsetail, 0.52, 0.35, 2.60), (horsetail, -0.05, -0.20, 2.15), (horsetail, 0.60, -0.45, 1.30), (horsetail, -0.62, -0.38, 1.20)), 105, (), (), SEDGE)
def forest_3():
    """Two kinds, with a web between them."""
    woods(((parasol, -0.40, 0.62, 2.60, dict(wide=0.54)), (horsetail, 0.42, 0.88, 3.00), (horsetail, 0.55, -0.10, 2.30)), 107, (), (), SEDGE); small(6, 108, (0.60, 0.25), -0.48); c = V((0.06, 0.42, 1.32)); m = hair_paint(0x9a967f); q = np.linspace(0, 6.283, 14)[:-1]; R = lambda a: 0.44 + 0.06 * math.sin(3 * a); at = lambda a, k: (c.x + math.cos(a) * R(a) * k, c.y - 0.1 * math.cos(a) * k, c.z + math.sin(a) * R(a) * k); strands_object(np.array([[at(a, k) for k in np.linspace(0, 1.25, 5)] for a in q]), m, 0.0045); strands_object(np.array([[at(a + (b - a) * t, k * (1 - 0.10 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 5)] for a, b in zip(q, np.append(q[1:], 6.283)) for k in np.linspace(0.15, 1.0, 9)]), m, 0.0035)


def clover(front=False, seed=29):
    """What the bees keep: clover to a man's chest, heavy with nectar."""
    x, y, l, n = field(0.72, 330, seed, front); rnd = np.random.default_rng(seed); lean = rnd.normal((0.02, 0), 0.05, (330, 2))[n] + leaning(x, y, seed); t = np.linspace(0, 1, 5)[None, :, None]; P = np.stack([x, y, 0 * x], 1); T_ = P + np.column_stack([lean * l[:, None], l]); c = rnd.integers(3, size=330)[n]; S = P[:, None] * (1 - t) + T_[:, None] * t; [strands_object(S[c == i], hair_paint(h), 0.011) for i, h in enumerate((0x4f5a2c, 0x5c6634, 0x454f28))]; m = 90; k = np.repeat(np.arange(len(x)), m); d = rnd.normal(size=(len(k), 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.abs(d[:, 2]) * 1.0 - 0.25; r = rnd.uniform(0.050, 0.068, 330)[n][k][:, None]; leafy(T_[k] + d * r * (1, 1, 1.15), d + (0, 0, 0.6), 0.020, (0x50373d, 0x63464d, 0x7a5c5d), seed, wild=0.25)
    k = np.repeat(np.arange(len(x)), 9); u = np.tile(np.repeat((0.35, 0.58, 0.80), 3), len(x)); q = np.tile(np.arange(3) * 2.094, 3 * len(x)) + np.repeat(rnd.uniform(0, 6.283, 3 * len(x)), 3); C = P[k] * (1 - u[:, None]) + T_[k] * u[:, None] + np.column_stack([np.cos(q), np.sin(q), 0 * q + 0.1]) * 0.066; leafy(C, np.column_stack([0.3 * np.cos(q), 0.3 * np.sin(q), 1 + 0 * q]), 0.062, (0x37451f, 0x48582a, 0x5b6b36), seed + 1, wild=0.18)
    if not front: soil((0x3a2b18, 0x4a3820))


# ---------------------------------------------------------------- what stands in rows

def comb_arm(axis, way, reach):
    """A breastwork of comb, three cells high, sealed with resin on top."""
    L = reach or LENGTH[axis] / 2; r = LENGTH[axis] / (10 if axis == 0 else 16) / 1.732; step = r * 1.732; box(*(((L, 0.18, 0.50), (L / 2 * way, 0, 0.24)) if axis == 0 else ((0.18, L, 0.50), (0, L / 2 * way, 0.24))), paint(DIM_WAX[1], kind="ashlar"), 0); rows = 4; up = 0.50 / (rows * 1.5 * 0.0891) * 0.0891 * 1.0
    for side in ((-1,) if axis == 0 else (-1, 1)):
        at = [(along(axis, (i + 0.5 * (j % 2)) * step * way, side * (0.095 + 0.012 * math.sin(3 * i + 5 * j)), 0.055 + j * 0.125)) for j in range(rows) for i in range(0, 12) if (i + 0.5 * (j % 2)) * step <= L + 0.001 and (i > 0 or j % 2 or way > 0)]
        if axis == 0: cells_(at, step / 1.732, 0.06, WAX, 0x2a1808, seed=way + 5, tall=0.125 / 1.5 / (step / 1.732)); full = [p for i, p in enumerate(at) if (i * 7 + way) % 5 == 0]; full and cells_([(x, y - 0.004, z) for x, y, z in full], step / 1.732 * 0.8, 0.02, WAX, HONEY, seed=2, tall=0.125 / 1.5 / (step / 1.732), thick=0.1)
    n = max(5, round(L / 0.10)); U = np.linspace(0, L, n); w = lambda u: math.sin(2 * math.pi * u * way / LENGTH[axis] * 3 + 1) + 0.6 * math.sin(2 * math.pi * u * way / LENGTH[axis] * 5); tube([V(along(axis, u * way, 0.008 * w(u), 0.515 + 0.006 * w(u + 0.2))) for u in U], [(0.135 + 0.010 * w(u), 0.050) for u in U], paint(RESIN[1], rough=0.4), seg=20, n=2, side=along(axis, 0, 1, 0), round_ends=bool(reach)); rnd = random.Random(axis + way)
    if axis == 0: [tube([V((u * way, -0.105, 0.51)), V((u * way, -0.128, 0.42)), V((u * way, -0.122, 0.34 - 0.10 * rnd.random()))], [0.030, 0.020, 0.024], paint(RESIN[0], rough=0.35), seg=10) for u in np.arange(0.12, L, 0.23)]
    pellets([along(axis, rnd.uniform(0.02, L - 0.02) * way, side * rnd.uniform(0.12, 0.17), 0.015) for side in (-1, 1) for _ in range(round(22 * L))], 0.034, CLAY, 7 + axis); grass_line(axis, 0, L * way, 0.17, 90, 270 + 2 * axis + way)


def comb_middle(sides):
    if sides and not straight(sides) and not ends(sides): lathe([(0.17, 0), (0.165, 0.30), (0.185, 0.52), (0.15, 0.60), (0, 0.62)], paint(RESIN[1], rough=0.4), 6, (0, 0, 0), raw=True)


def wall_(sides): wall(sides, ((0x6e5434, 0x785d3b, 0x624a2d, 0x826743, 0x6b5638), (0x806c40, 0x8b764a, 0x755f36), (0x54402a, 0x5d4730, 0x4b3823)))
def webbed(sides):
    """A thicket that the spinners have tied together."""
    hedge(sides, (0x34381b, 0x4b4f27, 0x656637), (0x8f8a6e, 0.045)); thread = hair_paint(0x9a967f)
    for axis, way in [SIDES[s] for s in SIDES if sides & s] or [(0, 1), (0, -1)]:
        rnd = np.random.default_rng(40 + axis + way); n = 34; u = rnd.uniform(0.04, LENGTH[axis] / 2 - 0.12, n); v = rnd.choice((-1, 1), n) * 0.20; b = u + rnd.uniform(-0.10, 0.10, n); P = np.stack([np.stack(along(axis, (u * (1 - t) + b * t) * way, v * (1 - t) - v * t, 0.42 + 0.33 * math.sin(math.pi * t) ** 0.5 + 0 * u), 1) for t in np.linspace(0, 1, 7)], 1); strands_object(P, thread, 0.004); [egg(along(axis, (0.25 + 0.3 * axis) * way, 0, 0.72), 0.050, (90, 0, 90 * (1 - axis) + 12), i) for i in range(1) if sides]


# ---------------------------------------------------------------- what lies about

def ochre_rocks(): rocks_group(OLD_CRUST[:3], 47, rock=termite_clay, at=((-0.06, 0.24, 0.50, (0.38, 0.32, 1.10)), (0.40, 0.12, 0.30, (0.29, 0.26, 0.72)), (-0.48, 0.02, 0.25, (0.26, 0.24, 0.56)), (0.10, -0.24, 0.12, (0.20, 0.18, 0.34)), (0.64, -0.22, 0.06, (0.13, 0.13, 0.20))))
def old_comb(seed=48):
    """Three slabs of comb out of a hive that is long gone, one behind the other, as thick as an arm and broken where the rain got in."""
    r = 0.098; rnd = random.Random(seed); clay = paint(CLAY[2], kind="ashlar", grain=0.5)
    for k, (x0, y0, wide, high, turn, lean) in enumerate(((-0.22, 0.36, 0.52, 1.18, 14, -6), (0.34, 0.14, 0.40, 0.86, -20, -11), (-0.44, -0.08, 0.28, 0.46, 24, -24))):
        at = [(x, 0.0, z) for j in range(9) for i in range(-4, 5) for x, z in [((i + 0.5 * (j % 2)) * r * 1.732, 0.04 + j * r * 1.5)] if z < high * (1 - 0.55 * abs(x / wide) ** 2.4) - 0.12 * math.sin(7 * x + k) and abs(x) < wide]; before = set(bpy.context.scene.objects); full = [p for p in at if rnd.random() < 0.12]; rest = [p for p in at if p not in full]; cells_(rest, r, 0.14, DIM_WAX if k % 2 else WAX, 0x140c06, seed=k, thick=0.24); full and cells_(full, r, 0.10, DIM_WAX, 0x5a3410, seed=2, thick=0.24)
        edge = {}
        for x, _, z in at: edge[round(x, 3)] = max(z, edge.get(round(x, 3), 0))
        U = sorted(edge); solid(np.array([(u, 0.13 + 0.02 * math.sin(9 * u + 5 * h), edge[u] * h + (0.03 if h else -0.05)) for h in np.linspace(0, 1, 8) for u in U]), [(j * len(U) + i, j * len(U) + i + 1, (j + 1) * len(U) + i + 1, (j + 1) * len(U) + i) for j in range(7) for i in range(len(U) - 1)], clay).modifiers.new("t", "SOLIDIFY").thickness = 0.09
        tube([V((u, 0.06, edge[u] + 0.055)) for u in U], [0.075 + 0.02 * math.sin(3 * i) for i in range(len(U))], clay, seg=12, n=2); tube([V((-wide * 1.05, 0.05, 0.0)), V((0, 0.02, 0.03)), V((wide * 1.05, 0.05, 0.0))], [0.09, 0.12, 0.08], clay, seg=14); place([o for o in bpy.context.scene.objects if o not in before], (x0, y0, 0), (lean, 0, turn))
    pellets([(rnd.uniform(-0.75, 0.75), rnd.uniform(-0.50, 0.05), 0.015) for _ in range(60)], 0.038, CLAY, 4); cells_([(0.34, -0.36, 0.045), (0.34 + r * 1.732, -0.36, 0.045), (0.34 + r * 0.866, -0.36 + r * 1.5, 0.045)], r, 0.05, DIM_WAX, 0x140c06, across=(1, 0, 0), up=(0, 1, 0), seed=3); grass_round(((-0.35, 0.20, 0.35), (0.35, 0.05, 0.30), (-0.44, -0.12, 0.22)), seed)


def amber(seed=49):
    """Drops of resin as high as a man, gone hard long ago. Something had been resting in the largest."""
    skin = paint(0x9a5a16, rough=0.12, kind="skin"); core = paint(0x5a2f0c, rough=0.2)
    for i, (x, y, r, h) in enumerate(((-0.18, 0.18, 0.40, 1.22), (0.40, 0.20, 0.27, 0.80), (-0.60, -0.02, 0.18, 0.44), (0.26, -0.24, 0.20, 0.38))): lathe([(0.0, 0.0), (r * 1.10, 0.0), (r * 1.02, h * 0.22), (r * 0.98, h * 0.45), (r * 0.72, h * 0.74), (r * 0.30, h * 0.95), (0, h)], paint((0x5e350d, 0x6a3e11, 0x542f0c, 0x643c0b)[i], rough=0.12), 48, (x, y, -0.02), wobble=lambda q, k, i=i: 1 + 0.06 * math.sin(3 * q + i) + 0.03 * math.sin(7 * q + 4 * k))
    dark = paint(0x24160a, rough=0.5); y = -0.215; body = [((-0.18, y + 0.02, 0.62), (0.075, 0.03, 0.11)), ((-0.18, y - 0.015, 0.47), (0.055, 0.03, 0.06)), ((-0.18, y - 0.028, 0.385), (0.045, 0.03, 0.042))]; [ball(c, r, dark) for c, r in body]; [tube([V((-0.18 + k * 0.04, y - 0.015, 0.48 + d)), V((-0.18 + k * 0.14, y - 0.005, 0.53 + 2.2 * d)), V((-0.18 + k * 0.17, y + 0.012, 0.47 + 3.4 * d))], [0.010, 0.008, 0.004], dark, seg=6) for k in (-1, 1) for d in (-0.02, 0.01, 0.04)]; [tube([V((-0.18 + k * 0.02, y - 0.03, 0.35)), V((-0.18 + k * 0.06, y - 0.03, 0.29)), V((-0.18 + k * 0.10, y - 0.025, 0.27))], [0.007, 0.005, 0.003], dark, seg=6) for k in (-1, 1)]
    [ball((-0.18 + a, 0.18 - 0.36 * 1.0 + 0.02, h), (0.03, 0.012, 0.06), paint(0xc08a44, rough=0.1)) for a, h in ((-0.17, 0.80),)]; rnd = random.Random(2); [ball((rnd.uniform(-0.65, 0.65), rnd.uniform(-0.45, -0.25), 0.015), rnd.uniform(0.02, 0.05), paint((0x7d4712, 0x8c5216)[i % 2], rough=0.15)) for i in range(9)]; grass_round(((-0.18, 0.12, 0.40), (0.40, 0.15, 0.27), (-0.6, -0.02, 0.18), (0.26, -0.24, 0.2)), seed)


def brood(seed=1):
    """Eggs, laid in a rampart of chewed clay. The nurses will be back at any moment."""
    rnd = random.Random(seed); pellets([(0.72 * math.cos(q) * k, 0.02 + 0.42 * math.sin(q) * k, 0.03 + 0.055 * j) for j in range(3) for q in np.linspace(0, 6.283, 40) for k in (1.0 - 0.05 * j,)], 0.058, CLAY, seed); ball((0, 0.02, 0.0), (0.64, 0.36, 0.08), paint(RESIN[1], rough=0.4)); clutch([(x + rnd.uniform(-0.02, 0.02), y, 0.0) for x, y in ((-0.48, 0.05), (-0.27, 0.18), (-0.05, 0.22), (0.18, 0.19), (0.42, 0.10), (-0.34, -0.10), (-0.12, -0.02), (0.10, -0.02), (0.30, -0.08), (-0.02, -0.20))], 0.145, seed); clutch([(-0.16, 0.12, 0.27), (0.08, 0.12, 0.28)], 0.135, 3); grass_round([(0.70 * math.cos(q), 0.44 * math.sin(q), 0.05) for q in np.linspace(3.3, 6.1, 6)], 61)


def casks(seed=2):
    """Honey, put by for a bad summer."""
    [jar(x, y, r) for x, y, r in ((-0.48, 0.14, 0.185), (-0.06, 0.18, 0.205), (0.38, 0.12, 0.19), (0.62, -0.18, 0.115), (-0.26, -0.24, 0.13))]; r = 0.082; cells_([(0.10 + (i + 0.5 * (j % 2)) * r * 1.732, -0.24, 0.07 + j * r * 1.5) for j in range(3) for i in range(3)], r, 0.12, WAX, HONEY, seed=4); ball((-0.05, -0.42, 0.0), (0.16, 0.08, 0.014), paint(HONEY, rough=0.12)); grass_round(((-0.48, 0.1, 0.19), (-0.06, 0.12, 0.2), (0.38, 0.08, 0.2), (0.62, -0.18, 0.12), (-0.26, -0.24, 0.13)), 62)


def clay_balls(seed=3):
    """What the boulder-rollers practise with."""
    for i, (x, y, r) in enumerate(((-0.34, 0.12, 0.30), (0.26, 0.16, 0.26), (0.60, -0.14, 0.15), (0.02, -0.26, 0.16), (-0.62, -0.26, 0.10))): ball((x, y, r * 0.96), r, paint(CLAY[i % 4], kind="ashlar", grain=0.5)); g = np.random.default_rng(i); d = g.normal(size=(int(1500 * r), 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); pellets(np.array((x, y, r * 0.96)) + d * r * 0.985, 0.030, CLAY, i)
    grass_round(((-0.34, 0.08, 0.24), (0.26, 0.12, 0.22), (0.60, -0.14, 0.14), (0.02, -0.26, 0.15)), 63)


def fire_sacs(seed=4):
    """Bladders out of the bombardiers, taut and ready: veined skin, with a dull glow where it is thin. The red band, the rag and the black powder are the same as with everyone."""
    vein, band = paint(0x2a0f0a, rough=0.6), paint(DANGER, rough=0.9); deep, ember = hue(0x3f1710), hue(0x9a4416)
    for i, (x, y, r, z) in enumerate(((-0.40, 0.14, 0.185, 0), (0.0, 0.20, 0.195, 0), (0.40, 0.14, 0.180, 0), (-0.20, 0.18, 0.145, 0.33), (0.10, -0.26, 0.165, 0), (-0.48, -0.22, 0.125, 0))):
        full = i == 4; top = 0.66 if full else 0.93; h = r * 2.3; n, m = 72, 44; t, q = np.meshgrid(np.linspace(0, top, m), np.linspace(0, 6.283, n, endpoint=False), indexing="ij"); out = lambda v: r * np.sin(math.pi * np.clip(v, 0, 1) ** 0.85) ** 0.62 * (1.0 - 0.18 * v); lump = lambda q, v: 1 + 0.05 * np.sin(3 * q + i) + 0.045 * np.sin(5 * q + 7 * v + 2 * i) + 0.03 * np.sin(11 * q - 9 * v)
        R_ = out(t) * lump(q, t); web = np.minimum(np.abs(np.sin(2.5 * q + 1.3 * np.sin(6 * t + i))), np.abs(np.sin(9 * t + 1.7 * np.sin(2 * q + i)))); C = blend(np.tile(deep, (m, n, 1)), ember, np.clip(1.3 * web ** 1.5 * np.sin(math.pi * t) * (0.65 + 0.35 * np.sin(2 * q + i)), 0, 1)); f = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); g_ = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); parts = [solid(np.stack([np.cos(q) * R_, np.sin(q) * R_, h * t], -1).reshape(-1, 3), np.stack([f, g_, g_ + n, f + n], 1), tint_paint(0.45), tint=C.reshape(-1, 3))]
        spot = lambda q, v, k=1.02: V((math.cos(q) * float(out(v)) * float(lump(q, v)) * k, math.sin(q) * float(out(v)) * float(lump(q, v)) * k, h * v)); parts += [tube([spot(a + 0.22 * math.sin(5 * v + a), v) for v in np.linspace(0.04, top - 0.03, 7)], [0.010, 0.012, 0.011, 0.010, 0.008, 0.006, 0.004], vein, seg=6) for a in np.linspace(-3.0, -0.1, 6)]
        q1 = np.linspace(0, 6.283, 49); parts.append(tube([spot(a, 0.40 + 0.015 * math.sin(4 * a + i), 1.03) for a in q1], [(0.010, 0.050 * r / 0.18)] * 49, band, seg=8, n=1, round_ends=False))
        if full: parts += powder_heap(float(out(top)) * 0.90, h * (top - 0.03), i); parts.append(tube([spot(a, top - 0.005) for a in q1], [0.020] * 49, paint(0x4a2018, rough=0.6), seg=8, n=1, round_ends=False))
        else: parts.append(lathe([(float(out(top)) * 1.02, h * top), (r * 0.17, h * 0.97), (r * 0.27, h * 1.06), (r * 0.12, h * 1.04), (0, h * 1.0)], paint(0x4a2018, rough=0.6), 20, wobble=lambda q, k: 1 + 0.10 * math.sin(5 * q), raw=True)); parts.append(tube([V((r * 0.19 * math.cos(a), r * 0.19 * math.sin(a), h * 0.97)) for a in np.linspace(0, 6.283, 13)], [0.012] * 13, paint(0x6f6248), seg=6, n=1))
        place(flat(parts), (x, y, z), (0, 4 * (-1) ** i, 0))
    spilled(0.32, -0.44, 5); warning(0.62, -0.08, 0.92, 3, 6); grass_round(((-0.40, 0.1, 0.18), (0.0, 0.12, 0.19), (0.40, 0.1, 0.18), (0.10, -0.28, 0.15), (-0.48, -0.22, 0.12)), 64)


def lost_wing(seed=1): cluster(100, 0.7, 0.8, seed, SEDGE, 0.07); wing_(0.0, 0.0, 0.03, 0.52, 35)
def anthill(seed=2): g = np.random.default_rng(seed); n = 420; q, d = g.uniform(0, 6.283, n), np.abs(g.normal(0, 0.12, n)); pellets(np.column_stack([np.cos(q) * d, np.sin(q) * d * 1.3, 0.10 * np.exp(-(d / 0.10) ** 2) + 0.004]), 0.014, CLAY, seed); ball((0, -0.03, 0.098), (0.024, 0.024, 0.010), paint(0x120b06)); cluster(60, 0.7, 0.8, seed, SEDGE, 0.07)
def shed(seed=3):
    """A skin that somebody grew out of."""
    cluster(90, 0.7, 0.8, seed, SEDGE, 0.07); m = [paint(h, rough=0.35) for h in (0x6b5226, 0x7a6030)]; [ball((-0.13 + 0.062 * i, 0.02 * math.sin(i), 0.045), (0.042, 0.055 * (1 - 0.10 * abs(i - 2)), 0.042), m[i % 2]) for i in range(5)]; [tube([V((-0.10 + 0.06 * i, k * 0.04, 0.04)), V((-0.10 + 0.07 * i, k * 0.10, 0.075)), V((-0.12 + 0.085 * i, k * 0.15, 0.005))], [0.007, 0.006, 0.003], m[1], seg=6) for i in range(3) for k in (-1, 1)]
def beads(seed=4): cluster(90, 0.6, 0.7, seed, SEDGE, 0.06); g = np.random.default_rng(seed); [ball((x, y, 0.012), r, paint((0x7d4712, 0x9a5a16)[i % 2], rough=0.12)) for i, (x, y, r) in enumerate(zip(g.normal(0, 0.11, 11), g.normal(0, 0.14, 11), g.uniform(0.012, 0.036, 11)))]
def spores(seed=5): cluster(70, 0.6, 0.7, seed, SEDGE, 0.06); g = np.random.default_rng(seed); caps(g.normal(0, 0.12, 10), g.normal(0, 0.15, 10), g.uniform(0.06, 0.16, 10), g.uniform(0.024, 0.050, 10), (0x6b5f50, 0x776954), seed, 0x8a7d62)
def fallen_cells(seed=6): cluster(80, 0.6, 0.7, seed, SEDGE, 0.06); r = 0.050; cells_([(x * r * 1.732, y * r * 1.5, 0.03) for x, y in ((-1, 0), (0, 0), (0.5, 1), (-0.5, 1), (1, 0), (-0.5, -1), (2.6, -1.6), (-2.4, 1.9))], r, 0.03, WAX, 0x1a1008, across=(1, 0, 0), up=(0, 1, 0), seed=seed)


# ---------------------------------------------------------------- big things

def mounds(W, H, seed, many, high):
    """A city of spires, all of one clay."""
    p = plot(W, H); rnd = random.Random(seed); patch(W * TILE * 0.95, H * DEPTH * 0.95, (0x4d3a22, 0x5c472a, 0x3f2f1b), seed, 3500 * W * H, 0.05, shape=lambda u, v: (u, v + p.mid)); put = []
    for i, (a, b, k) in enumerate(many): r = 0.42 * (0.6 + 0.5 * k); x, y = a * (p.x - r * 0.9), p.mid + b * (p.deep - r * 1.1); spire(x, y, r, high * k, seed + i, holes=3); put.append((x, y, r)); [spire(x + math.cos(q) * r * 1.05, y + math.sin(q) * r * 1.0, r * rnd.uniform(0.42, 0.60), high * k * rnd.uniform(0.30, 0.58), seed + 9 * i + j, holes=1) for j, q in enumerate((3.5 + rnd.uniform(-0.3, 0.3), 5.7 + rnd.uniform(-0.3, 0.3), 1.2))]
    g = np.random.default_rng(seed); n = 260 * W * H; k = g.integers(len(put), size=n); q, d = g.uniform(0, 6.283, n), np.abs(g.normal(0, 0.22, n)); P = np.array(put)[k]; x, y = P[:, 0] + np.cos(q) * (P[:, 2] * 1.3 + d), P[:, 1] + np.sin(q) * (P[:, 2] * 1.3 + d); ok = (np.abs(x) < p.x) & (y > p.y0) & (y < p.y1); pellets(np.column_stack([x, y, 0 * x + 0.015])[ok], 0.040, CLAY, seed); ring_grass(p, seed, 80); return p


def royal_nest(seed=72):
    """The nursery of a brood-mother: a ring of clay as high as a man, roofed by nothing, full to the rim."""
    p = plot(2, 2); m = p.mid + 0.1; g = np.random.default_rng(seed)
    for j in range(11): z = 0.06 + 0.075 * j; k = 1.0 - 0.10 * abs(j - 5) / 5 - 0.015 * j; q = np.linspace(0, 6.283, 84, endpoint=False) + 0.04 * (j % 2); pellets(np.column_stack([1.13 * k * np.cos(q), m + 1.85 * k * np.sin(q), z + 0.05 * np.sin(3 * q + 1) * j / 10]), 0.075, CLAY, seed + j)
    q = np.linspace(0, 6.283, 48, endpoint=False); solid(np.concatenate([np.stack([1.10 * k * np.cos(q), m + 1.8 * k * np.sin(q), 0 * q + h], 1) for k, h in ((0.02, 0.50), (0.5, 0.52), (0.98, 0.58))]), [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(2) for j in range(48)], paint(RESIN[1], rough=0.4)); at = []
    for x, y in g.uniform((-0.92, -1.55), (0.92, 1.5), (900, 2)):
        if (x / 0.88) ** 2 + (y / 1.48) ** 2 < 1 and all(math.hypot(x - a, (y - b) * 0.8) > 0.27 for a, b in at): at.append((x, y))
    [egg((x, m + y, 0.62), 0.155 * g.uniform(0.85, 1.1), (g.uniform(-35, 35), g.uniform(-35, 35), 0), i) for i, (x, y) in enumerate(at)]; [tube([V((k * 1.12, m - 0.7 + 0.7 * i, 0.70)), V((k * 1.02, m - 0.7 + 0.7 * i, 1.12)), V((k * 0.62, m - 0.65 + 0.7 * i, 1.34 + 0.08 * i))], [0.085, 0.060, 0.018], paint(RESIN[i % 3], rough=0.4), seg=14) for k in (-1, 1) for i in range(3)]; q = g.uniform(3.3, 6.1, 110); d = 1.10 + np.abs(g.normal(0, 0.10, 110)); pellets(np.column_stack([1.13 * d * np.cos(q), m + 1.85 * d * np.sin(q), np.full(110, 0.015)]), 0.042, CLAY, 3); ring_grass(p, seed, 90)


def dead_beetle(seed=73):
    """The shell of a stag beetle older than the war. Ferns have moved into it."""
    p = plot(3, 2); y = p.mid + 0.15; skin = [paint(h, rough=0.30, kind="skin") for h in SHELL]; q = np.linspace(0, 1, 40); a = np.linspace(-0.10, math.pi + 0.10, 40); T, A = np.meshgrid(q, a, indexing="ij")
    for k in (-1, 1):  # the two halves of its back, a little apart
        half = np.sin(math.pi * np.clip(T, 0, 1) ** 0.72 * 0.98 + 0.02) ** 0.5; B = np.where(k > 0, A / math.pi * 1.52 + 0.05, math.pi - (A / math.pi * 1.52 + 0.05)); X = -1.55 + 2.35 * T; ridge = 0.018 * np.cos(B * 26) * half; R = half * (1.30 + ridge); Y = y + np.cos(B) * R * 1.15 + 0.05 * np.sign(np.cos(B)); Z = np.maximum(-0.02, np.sin(B) * half * (1.12 + ridge)); n, m = X.shape; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i, i + 1, i + m + 1, i + m], 1), skin[k > 0]).modifiers.new("t", "SOLIDIFY").thickness = 0.03
    ball((1.05, y, 0.42), (0.42, 1.02, 0.50), skin[2]); ball((1.55, y, 0.34), (0.32, 0.55, 0.32), skin[0]); [ball((1.62, y + k * 0.44, 0.42), (0.08, 0.08, 0.09), paint(0x5a3a14, rough=0.2)) for k in (-1, 1)]
    for k in (-1, 1): jaw = [V((1.78, y + k * 0.24, 0.34)), V((2.02, y + k * 0.52, 0.42)), V((2.14, y + k * 0.42, 0.52)), V((2.12, y + k * 0.12, 0.56))]; tube(jaw, [0.10, 0.085, 0.060, 0.018], skin[1], seg=18); tube([jaw[1] + V((0.02, -k * 0.04, 0.0)), jaw[1] + V((0.10, -k * 0.20, 0.05))], [0.05, 0.01], skin[1], seg=10); [tube([V((x, y + k * 0.95, 0.40)), V((x - 0.12, y + k * 1.42, 0.62)), V((x - 0.30, y + k * 1.62, 0.02))], [0.070, 0.055, 0.026], skin[2], seg=12) for x in (-0.55, 0.20, 0.95) if k < 0 or x < 0.5]
    patch(4.3, 4.3, (0x3f2f1b, 0x4d3a22, 0x43431f), seed, 6500, 0.05, shape=lambda u, v: (u, v + p.mid)); g = np.random.default_rng(seed); n = 1500; x, v = g.uniform(-1.4, 0.7, n), g.normal(0, 0.09, n); top = 1.10 * np.sin(math.pi * np.clip((x + 1.55) / 2.35, 0, 1) ** 0.72 * 0.98 + 0.02) ** 0.5; blades(np.stack([x, y + v, np.arange(n), g.uniform(0.5, 1.2, n), g.integers(3, size=n)], 1), SEDGE, 0.13, seed=seed, base=top - 0.03 - np.abs(v) * 0.2); [fern(x, yy, s, i, (0x3a4a20, 0x52602d, 0x6b763e)) for i, (x, yy, s) in enumerate(((-1.7, p.y0 + 0.4, 0.28), (-0.4, p.y0 + 0.35, 0.24), (1.7, p.y0 + 0.35, 0.26), (0.7, p.y0 + 0.5, 0.22)))]; n = 16; caps(g.uniform(-1.9, 1.9, n), p.y0 + g.uniform(0.15, 0.7, n), g.uniform(0.10, 0.28, n), g.uniform(0.04, 0.09, n), (0x6b5f50, 0x776954), 5, 0x8a7d62); ring_grass(p, seed, 90)


def funnel(seed=74):
    """The pit of an antlion: a rim of thrown-up clay as high as a man, steep sand down to the dark, and jaws that reach up out of it and have time."""
    p = plot(3, 3); m = p.mid + 0.1; a = np.linspace(0, 2 * math.pi, 240); t = np.linspace(0, 1, 110); T, A = np.meshgrid(t, a, indexing="ij"); wild = lambda q: 1 + 0.045 * np.sin(3 * q + 1) + 0.035 * np.sin(5 * q + 2) + 0.018 * np.sin(11 * q); rim = lambda q: 1.02 + 0.13 * np.sin(2 * q + 2.2) + 0.10 * np.sin(5 * q) + 0.06 * np.sin(9 * q + 1); lip = 0.66
    def high(t, q): down = 0.03 + (t / lip) ** 1.15 * 0.93; out = np.clip((1 - t) / (1 - lip), 0, 1); return np.where(t < lip, down, 0.96 * (out ** 0.75) * (1 + 0.05 * np.sin(17 * q + 9 * t))) * rim(q)
    slide = np.sin(30 * T + 2.4 * np.sin(4 * A) + 1.3 * np.sin(9 * A)); gully = np.abs(np.sin(8.5 * A + 0.8 * np.sin(7 * T))) ** 0.6; X, Y = np.cos(A) * T * wild(A) * p.x * 0.99, m + np.sin(A) * T * wild(A) * (p.deep - 0.1); within = T < lip; Z = high(T, A) + np.where(within, 0.020 * slide * np.clip(3 * T, 0, 1), 0.05 * gully * np.clip((1 - T) * 9, 0, 1)); g = np.random.default_rng(seed); k = np.where(within, np.clip(0.02 + 0.95 * (T / lip) ** 1.7 + 0.10 * slide * (T / lip), 0, 1), np.clip(0.45 + 0.35 * gully - 0.25 * (T - lip) / (1 - lip), 0, 1)) + g.normal(0, 0.03, T.shape); skin(X, Y, Z, colour_(0x0d0804, 0x6f5533, np.clip(k, 0, 1)))
    n = 5200; q, r = g.uniform(0, 6.283, n), g.uniform(0.60, 1.02, n) ** 0.9; pellets(np.column_stack([np.cos(q) * r * wild(q) * p.x * 0.99, m + np.sin(q) * r * wild(q) * (p.deep - 0.1), np.maximum(0.01, high(np.minimum(r, 1), q))]), 0.040, CLAY, seed); n = 60; q = np.linspace(0, 6.283, n, endpoint=False) + g.normal(0, 0.05, n); rock = [paint(h, kind="ashlar", grain=0.3) for h in CLAY]
    for i, v in enumerate(q):  # the crest is lumps the size of a head, thrown out from below
        f = lip + g.uniform(-0.02, 0.10); s_ = g.uniform(0.07, 0.19); boulder((math.cos(v) * f * wild(v) * p.x, m + math.sin(v) * f * wild(v) * (p.deep - 0.1), float(high(np.array(f), v)) + s_ * 0.1), (s_ * 1.2, s_, s_ * 1.1), seed + i, rock[i % 4], 1.0)
    dark = [paint(h, rough=0.45, kind="leather", grain=0.4) for h in (0x2b1b0e, 0x3a2412)]; ball((0, m + 0.20, 0.16), (0.40, 0.42, 0.30), dark[1]); [tube([V((u, m + 0.0, 0.40)), V((u * 1.2, m - 0.10, 0.52 + 0.02 * i))], [0.012, 0.003], dark[0], seg=5, n=2) for i, u in enumerate(np.linspace(-0.3, 0.3, 11))]
    for k in (-1, 1):  # jaws, each as long as a fighter
        line = [V((k * 0.20, m - 0.08, 0.20)), V((k * 0.62, m - 0.22, 0.52)), V((k * 0.80, m - 0.45, 0.98)), V((k * 0.56, m - 0.66, 1.38)), V((k * 0.12, m - 0.74, 1.52 + 0.05 * k))]; tube(line, [0.150, 0.130, 0.105, 0.070, 0.010], dark[0], seg=22)
        for v, l in ((1.35, 0.26), (2.1, 0.34), (2.8, 0.22)): i = int(v); at = line[i].lerp(line[i + 1], v - i); tube([at, at + V((-k * l * 0.6, -0.04, 0.02)), at + V((-k * l, -0.05, 0.09))], [0.055, 0.035, 0.005], dark[0], seg=12)
        ball((k * 0.27, m - 0.16, 0.36), 0.050, paint(0x120b06, rough=0.15)); [tube([V((k * 0.35, m + 0.1, 0.2)), V((k * (0.75 + 0.2 * j), m + 0.05 + 0.35 * j, 0.62)), V((k * (0.98 + 0.12 * j), m + 0.02 + 0.45 * j, 0.45))], [0.06, 0.045, 0.012], dark[1], seg=12) for j in (0, 1)]
    bone = [paint(h, kind="bone", rough=0.9) for h in (0x857a60, 0x776c54)]; at = lambda v, f: V((math.cos(v) * f * p.x, m + math.sin(v) * f * (p.deep - 0.1), float(high(np.array(f), v)) + 0.03))  # what is left of others, half in the sand, on one side more than on the other
    for i in range(6): v = 3.75 + 0.11 * i; tube([at(v, 0.58), at(v, 0.50) + V((0, -0.05, 0.16)), at(v + 0.02, 0.38) + V((0, -0.08, 0.13)), at(v + 0.05, 0.30)], [0.030, 0.030, 0.024, 0.008], bone[i % 2], seg=10)
    tube([at(3.6, 0.47), at(4.0, 0.60), at(4.5, 0.57)], [0.045, 0.05, 0.03], bone[1], seg=10); c = at(5.35, 0.52); ball(c + V((0, 0, 0.08)), (0.15, 0.18, 0.13), bone[0]); [ball(c + V((e * 0.06, -0.155, 0.08)), (0.036, 0.03, 0.042), paint(0x120b06)) for e in (-1, 1)]; c = at(0.35, 0.50); beam(c, c + V((-0.32, -0.12, 0.55)), 0.045, timber(0x5a4329), 0.01); ring_grass(p, seed, 90)


def rolled(seed=75):
    """A ball of clay on its runners, and honey for those who push."""
    ball((-0.42, 0.10, 0.50), 0.50, paint(CLAY[1], kind="ashlar", grain=0.5)); g = np.random.default_rng(seed); d = g.normal(size=(1500, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); pellets(np.array((-0.42, 0.10, 0.50)) + d * 0.492, 0.036, CLAY, seed); m = [timber(h) for h in (0x5d4526, 0x6a5130)]; [tube([V((-1.30, -0.02 + k * 0.26, 0.05)), V((-0.42, 0.0 + k * 0.28, 0.035)), V((0.45, 0.02 + k * 0.26, 0.06))], [0.050, 0.055, 0.045], m[k > 0], seg=12) for k in (-1, 1)]; [jar(x, y, r) for x, y, r in ((0.62, 0.16, 0.20), (1.02, 0.12, 0.185), (0.86, -0.32, 0.13), (1.20, -0.30, 0.10))]; clutch([(-1.12, -0.42, 0.0), (-0.94, -0.52, 0.0)], 0.10, 4); grass_round(((-0.42, -0.1, 0.42), (0.62, 0.1, 0.2), (1.02, 0.08, 0.2), (0.86, -0.32, 0.14), (-1.05, -0.46, 0.18)), seed)


KNOLL = dict(rock=termite_clay, turf=(0x41401f, 0x54522a, 0x696436, 0x7f7646), soil_=(0x4a3820, 0x5f492b), stone=CLAY[:3])
TREE = dict(greens=(0x35381a, 0x51522a, 0x6f6b3a), bark=0x57432c, ground=(0x33281a, 0x473824, 0x48471f, 0x54502a))
pile = lambda W, H, high, seed, peaks=(), **k: massif(W, H, high, seed, OLD_CRUST, termite_clay, moss=SEDGE, **k)
BIG = {"rocks-2x1": lambda: mounds(2, 1, 81, ((-0.55, 0.1, 0.9), (0.45, 0.2, 1.0)), 1.15), "rocks-2x2": lambda: mounds(2, 2, 82, ((-0.35, 0.30, 1.0), (0.55, 0.05, 0.80), (-0.35, -0.55, 0.55), (0.45, 0.80, 0.70)), 1.75), "rocks-2x2b": royal_nest, "rocks-3x2": lambda: pile(3, 2, 1.7, 85, peaks=((-0.30, 0.30, 1.0), (0.55, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": dead_beetle, "rocks-3x3": lambda: mounds(3, 3, 83, ((0.0, 0.25, 1.0), (-0.62, 0.05, 0.72), (0.62, -0.10, 0.76), (-0.30, -0.60, 0.52), (0.35, -0.70, 0.44), (0.55, 0.75, 0.66), (-0.60, 0.72, 0.60)), 2.35), "rocks-3x3b": funnel,
       **trees_of("great-tree", 2, 2, seed=64, **TREE), **trees_of("great-tree", 3, 3, seed=69, **TREE), **hills(91, **KNOLL), "crates-2x1": rolled}
GROUNDS = {"plain": amber_soil, "road": wax_road, "water": honey, "ford": thin_honey, "marsh": resin_bog, "forest": husks, "hill": baked}
THINGS = {**set_of_houses(Mound, Chimney), **set_of_houses(PaperHive, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": ochre_rocks, "rocks-2": old_comb, "rocks-3": amber, "crates": brood, "crates-2": casks, "crates-3": clay_balls, "powder": fire_sacs, "crops": clover, "crops-front": lambda: clover(True), "rubble": lambda: rubble(0x745838, 0x4a2810, (0x836637, 0x6f6654)),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, (0x4d3a22, 0x604a2c, 0x3b2b18), RESIN)) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", wall_), ("low-wall", lambda n: pieces(n, comb_arm, comb_middle)), ("hedge", webbed)) for n in range(16)},
          "detail-1": lost_wing, "detail-2": anthill, "detail-3": shed, "detail-4": beads, "detail-5": spores, "detail-6": fallen_cells, "detail-7": lambda: flowers((0x74525a, 0x8d6c6c), 77, 24, 0.12, 0.022), "detail-8": lambda: puddle((0x4a2a0a, 0x7a4c16), (0x3f2f1b, 0x4d3a22, 0x352713), 78)}
