"""The land of the humans: meadows, orchards and tilled fields, thatched farms and brick towns."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *
from plants import *
from walls import hedge, spans, fieldstone
import homes, clutter
from houses import *
from clutter import *
from big import FIELD_HILL, broad_hill, hills

BIRCH, POPLAR, APPLE = (0x3a4a22, 0x5f7434, 0x84934f), (0x2b3d1e, 0x4a622e, 0x6c8045), (0x2c3e1d, 0x4c652f, 0x6e8145)
TRIM = (0xa59b85, 0x978d78, 0xaea48e)


def forest(): woods(((tree, -0.34, 0.60, 2.90, dict(spread=0.23, thick=0.030)), (tree, 0.46, 0.92, 2.70, dict(greens=BIRCH, bark=0x9a968a, spread=0.15, thick=0.017, clear=0.36, leaf=0.026)), (tree, 0.52, -0.22, 2.35, dict(greens=BIRCH, bark=0x9a968a, spread=0.15, thick=0.017, clear=0.38, leaf=0.026))), 53, ((-0.62, -0.40, 0.15),), ((-0.20, -0.62, 0.15), (0.10, 0.10, 0.16)))
def poplars(): woods(tuple((tree, x, y, h, dict(greens=POPLAR, spread=0.105, clear=0.20, thick=0.017, clumps=22, each=560, leaf=0.026)) for x, y, h in ((-0.46, 0.40, 3.10), (0.06, 0.86, 3.35), (0.54, 0.30, 2.95))), 61, ((0.30, -0.55, 0.15), (-0.62, -0.50, 0.12)), ((-0.20, -0.40, 0.14),))
def orchard(): woods(((tree, -0.38, 0.42, 2.25, dict(greens=APPLE, spread=0.26, clear=0.40, clumps=14, fruit=(0x8f3326, 26), thick=0.030)), (tree, 0.42, 0.74, 2.35, dict(greens=APPLE, spread=0.26, clear=0.40, clumps=14, fruit=(0x8f3326, 24), thick=0.030))), 71); apples(9, 4, False)


def chapel(seed=4):
    """What stands of a village chapel: one wall with its pointed window."""
    rnd = random.Random(seed); m, pale = masonry(0x8f897b, 0x9d9583, 0x837c6d, 0xa39a86), masonry(*TRIM); Y, r = 0.16, 0.20; row = 0.125; tops = lambda x: 1.52 - 0.95 * max(0, x - 0.18) ** 1.1 - 1.5 * max(0, -x - 0.42) + 0.06 * math.sin(x * 23)
    inside_ = lambda x, z: abs(x) < r and 0.52 < z < 0.98 or z >= 0.98 and math.hypot(abs(x) + r * 0.6, z - 0.98) < r * 1.6
    for i in range(13):
        z = (i + 0.5) * row
        for u, w in spans(rnd, -0.68, 0.68, 0.22):
            for a, b in ((u - w / 2, u + w / 2),):
                if z > tops(u): continue
                if inside_(a + 0.02, z) and inside_(b - 0.02, z): continue
                if inside_(u, z) or inside_(a + 0.02, z) or inside_(b - 0.02, z): e = np.linspace(a, b, 40); e = [x for x in e if not inside_(x, z)]; a, b = min(e), max(e)
                if b - a > 0.03: box((b - a - 0.007, 0.20, row - 0.006), ((a + b) / 2, Y, z), rnd.choice(m), 0.014, (rnd.uniform(-0.8, 0.8), 0, rnd.uniform(-1, 1)))
    for s in (-1, 1):
        for i in range(4): box((0.07, 0.25, 0.11), (s * (r + 0.01), Y, 0.575 + 0.115 * i), pale[i % 3], 0.010)
        for i in range(4): a = 0.12 + i * 0.29; box((0.075, 0.25, 0.115), (s * (math.cos(a) * r * 1.62 - r * 0.6), Y, 0.98 + math.sin(a) * r * 1.62), pale[(i + 1) % 3], 0.010, (0, -s * math.degrees(a), 0))
    box((0.52, 0.28, 0.05), (0, Y, 0.50), pale[0], 0.012); [box((0.025, 0.05, 0.62), (0, Y, 0.82), pale[1], 0.004)]
    for i in range(16): x = rnd.uniform(-0.66, 0.68); s = rnd.uniform(0.07, 0.15); box((s * 1.4, s, s * 0.8), (x, rnd.uniform(-0.55, -0.05), 0.04), rnd.choice(m), 0.014, (rnd.uniform(-25, 25), rnd.uniform(-25, 25), rnd.uniform(0, 180)))
    bush(-0.50, -0.10, 0.17, 5); grass_round([(x / 4, 0.05, 0.12) for x in range(-2, 3)] + [(0.4, -0.3, 0.2), (-0.1, -0.35, 0.2)], seed)
    rnd = np.random.default_rng(2); P = np.stack([-0.52 + rnd.normal(0, 0.09, 900), np.full(900, Y - 0.115) - np.abs(rnd.normal(0, 0.02, 900)), rnd.uniform(0.0, 0.95, 900) ** 1.0], 1); leafy(P[np.abs(P[:, 0] + 0.52) < 0.20 - 0.14 * P[:, 2]], np.tile((0, -1.0, 0.3), ((np.abs(P[:, 0] + 0.52) < 0.20 - 0.14 * P[:, 2]).sum(), 1)), 0.030, OAK, 6)  # ivy


def wayside_cross(seed=5):
    """A stone cross on its steps, where two villages meet, with field stones heaped round it."""
    m = masonry(*TRIM); rnd = random.Random(seed)
    for i, (s, z) in enumerate(((0.66, 0.05), (0.46, 0.14))): box((s, s * 1.25, 0.10), (0.04, 0.24, z), m[i], 0.018, (0, 0, 3))
    parts = [box((0.20, 0.16, 0.30), (0, 0, 0.33), m[2], 0.025), box((0.13, 0.11, 1.00), (0, 0, 0.94), m[0], 0.022), box((0.50, 0.105, 0.13), (0, 0, 1.16), m[0], 0.022)]; ring = tube([(math.cos(q) * 0.17, 0, 1.16 + math.sin(q) * 0.17) for q in np.linspace(0, 6.283, 33)], [(0.030, 0.032)] * 33, m[1], seg=8, n=1, round_ends=False); place(parts + [ring], (0.04, 0.24, 0), (2, -4, 3))
    g = [paint(h, kind="stone", grain=0.2) for h in ROCK]
    for i, (x, y, z, s) in enumerate(((-0.48, 0.16, 0.14, (0.28, 0.26, 0.40)), (0.52, 0.10, 0.12, (0.25, 0.26, 0.36)), (-0.30, -0.20, 0.08, (0.22, 0.18, 0.22)), (0.30, -0.22, 0.06, (0.19, 0.16, 0.18)))): boulder((x, y, z), s, seed + i, g[i % 3], 1.0)
    grass_round(((-0.48, 0.16, 0.28), (0.52, 0.10, 0.25), (-0.30, -0.20, 0.22), (0.30, -0.22, 0.19)), seed)


def sunflowers(front=False, seed=17):
    """Tall flowers with heavy heads, all turned the same way."""
    count = 236; x, y, l, n = field(0.74, count, seed, front); rnd = np.random.default_rng(seed); lean = rnd.normal(0, 0.03, (count, 2))[n]; t = np.linspace(0, 1, 5)[None, :, None]; P = np.stack([x, y, 0 * x], 1); T_ = P + np.column_stack([lean, l]); strands_object(P[:, None] * (1 - t) + T_[:, None] * t, hair_paint(0x5a6a35), 0.016)
    A, N = [], []
    for j in range(9): z = l * (0.22 + 0.075 * j); q = n * 2.4 + j * 2.1; r = 0.075; A.append(np.stack([x + np.cos(q) * r, y + np.sin(q) * r, z], 1)); N.append(np.stack([np.cos(q) * 0.5, np.sin(q) * 0.5, 0 * q + 1], 1))
    leafy(np.concatenate(A), np.concatenate(N), 0.075, OAK, seed, wild=0.22); bloom(T_[:, 0], T_[:, 1], T_[:, 2] + 0.03, (0x7d6426, 0x86702f, 0x6f5722), 0.085, seed, petals=11, heart=0x33241a, up=(-0.15, -0.75, 0.65))
    if not front: soil()


def hay(P0, count, size, seed, hexes=STRAW, z=0.0):
    """A heap of straw: a dome with stalks on it. `size` is (half width, half depth, height)."""
    rnd = np.random.default_rng(seed); o = ball((P0[0], P0[1], z), (size[0] * 0.93, size[1] * 0.93, size[2] * 0.95), paint(hexes[2], kind="leather", grain=0.8)); d = rnd.normal(size=(count, 3)); d[:, 2] = np.abs(d[:, 2]); d /= np.linalg.norm(d, axis=1, keepdims=True); c = np.array((P0[0], P0[1], z)) + d * np.array(size) * rnd.uniform(0.93, 1.03, count)[:, None]; a = np.cross(d, rnd.normal(size=(count, 3))); a /= np.linalg.norm(a, axis=1, keepdims=True); a[:, 2] -= 0.35; t = np.linspace(-0.5, 0.5, 4)[None, :, None]; S = c[:, None] + a[:, None] * t * rnd.uniform(0.08, 0.17, count)[:, None, None] - d[:, None] * (t * t) * 0.03; k = rnd.integers(3, size=count); [strands_object(S[k == i], hair_paint(hexes[i]), 0.0042) for i in range(3)]; return o


def hay_cart(seed=8):
    """A farm cart whose axle broke under its load of hay."""
    m = [paint(h, kind="leather", grain=0.8) for h in WOOD]; iron = paint(0x3a3634, metal=True, rough=0.6); parts = [box((0.98, 0.46, 0.04), (0, 0, 0.24), m[0], 0.006)]
    for s in (-1, 1): parts += [box((0.98, 0.028, 0.055), (0, s * 0.24, 0.28 + 0.10 * i), m[i % 3], 0.005) for i in range(2)] + [box((0.035, 0.03, 0.26), (x, s * 0.26, 0.33), m[1], 0.005) for x in (-0.44, -0.15, 0.15, 0.44)]
    parts += [beam((0.45, s * 0.14, 0.25), (1.02, s * 0.10, 0.20), 0.032, m[2]) for s in (-1, 1)]; place(parts, (-0.12, 0.06, -0.02), (4, 9, 4)); wheel((-0.30, -0.26, 0.22), 0.22, m[2], iron, (4, 0, 4)); wheel((0.34, -0.42, 0.04), 0.21, m[2], iron, (82, 0, 0)); hay((-0.14, 0.08), 3600, (0.46, 0.27, 0.30), seed, z=0.32); hay((-0.52, -0.32), 1300, (0.20, 0.20, 0.13), seed + 1); hay((0.02, -0.40), 700, (0.16, 0.14, 0.07), seed + 2); grass_round(((-0.30, -0.30, 0.1), (0.34, -0.42, 0.22), (0.3, 0.1, 0.16)), seed)


def woodpile(seed=9):
    """Split logs stacked for the winter between two posts, and the block they were split on."""
    rnd = random.Random(seed); bark, cut = [paint(h, kind="leather", grain=0.8) for h in (0x54483a, 0x5f4c38, 0x483a2c)], [paint(h, kind="leather", grain=0.4) for h in (0x9a7c50, 0x8b6d44, 0xa5885c)]
    def log(x, y, z, r, long=0.34):
        k = rnd.random(); n = 14; V_ = [((math.cos(q) * r if k < 0.4 or math.sin(q) > -0.3 else math.cos(q) * r * 0.8), s * long / 2, (math.sin(q) * r if k < 0.4 else max(math.sin(q), -0.25) * r)) for s in (-1, 1) for q in np.linspace(0, 6.283, n, endpoint=False)]; o = mesh(V_, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], rnd.choice(bark)); e = mesh([(a * 0.97, b - 0.002 if b < 0 else b + 0.002, c * 0.97) for a, b, c in V_], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], rnd.choice(cut), smooth=False); place([o, e], (x, y + rnd.uniform(-0.02, 0.02), z), (0, rnd.uniform(0, 360), rnd.uniform(-3, 3)))
    box((1.16, 0.26, 0.52), (-0.06, 0.12, 0.27), paint(0x1d1712), 0)
    for row in range(6):
        for i in range(12 - row % 2): log(-0.60 + 0.098 * (i + 0.5 * (row % 2)), 0.10, 0.055 + 0.094 * row, 0.050)
    for s in (-1, 1): stake(-0.06 + s * 0.63, 0.02, 0.72, bark[1], (0.04 * s, 0), 0.028); stake(-0.06 + s * 0.63, 0.22, 0.70, bark[0], (0.04 * s, 0), 0.028)
    lathe([(0.0, 0.0), (0.125, 0.0), (0.12, 0.20), (0, 0.20)], bark[0], 20, (0.40, -0.34, 0), raw=True); lathe([(0.112, 0.206), (0, 0.212)], cut[0], 20, (0.40, -0.34, 0), raw=True)
    for i in range(7): log(rnd.uniform(-0.55, 0.20), rnd.uniform(-0.45, -0.18), 0.045, 0.042, 0.26)
    grass_round(((0.40, -0.34, 0.14), (-0.3, -0.1, 0.12), (0.2, -0.1, 0.12), (-0.6, -0.1, 0.1)), seed)


def basket(x, y, r, high, fill, seed, z=0.0):
    """A woven basket heaped with something round."""
    rnd = random.Random(seed); lathe([(r * 0.75, 0), (r * 0.92, high * 0.5), (r, high), (r * 0.93, high), (r * 0.7, high * 0.6), (0, high * 0.6)], paint(0x86693f, kind="leather", grain=0.9), 48, (x, y, z), wobble=lambda q, k: 1 + 0.030 * math.sin(q * 16 + math.floor(k * 9) * math.pi) * (k < 0.75), n=5); tube([(x + math.cos(q) * r, y + math.sin(q) * r, z + high) for q in np.linspace(0, 6.283, 25)], [0.013] * 25, paint(0x74592f, kind="leather"), seg=6, n=1)
    for i in range(22): q, d = i * 2.4, r * 0.80 * math.sqrt((i + 0.5) / 22); ball((x + math.cos(q) * d, y + math.sin(q) * d, z + high + 0.035 * (1 - (d / r) ** 2) - 0.004 + 0.008 * rnd.random()), 0.031 * rnd.uniform(0.9, 1.1), paint(rnd.choice(fill), rough=0.75))


def market(seed=10):
    """A stall that was knocked over: its table on edge, baskets and churns."""
    m = [paint(h, kind="leather", grain=0.8) for h in WOOD]; parts = [box((1.04, 0.03, 0.135), (0, 0, 0.08 + 0.142 * i), m[i % 3], 0.006) for i in range(4)] + [box((0.05, 0.05, 0.55), (x, 0.04, 0.30), m[1], 0.006) for x in (-0.38, 0.38)] + [beam((x, 0.05, 0.40), (x, 0.42, 0.34), 0.040, m[2]) for x in (-0.44, 0.44)]; place(parts, (-0.04, 0.14, 0), (-10, 0, -4))
    basket(-0.44, -0.16, 0.155, 0.19, (0x7a3528, 0x86492f, 0x7d6f38), 1); basket(-0.10, -0.24, 0.145, 0.17, (0x5f7434, 0x6d7f3f), 2); basket(0.24, -0.14, 0.15, 0.20, (0x7d5733, 0x8a653d), 3); tin = paint(0x7d8184, metal=True, rough=0.55)
    for x, y in ((0.52, -0.06), (0.58, -0.36)): lathe([(0, 0), (0.085, 0), (0.088, 0.20), (0.055, 0.27), (0.052, 0.32), (0.066, 0.335), (0.066, 0.36), (0, 0.365)], tin, 28, (x, y, 0), raw=True)
    apples(6, 11, False); grass_round(((-0.44, -0.16, 0.17), (-0.10, -0.24, 0.16), (0.24, -0.14, 0.16), (0.55, -0.2, 0.15)), seed)


def apples(count=12, seed=1, grass=True):
    rnd = np.random.default_rng(seed)
    for i in range(count): x, y = rnd.normal(0, 0.16), rnd.normal(-0.30 * (not grass), 0.18); ball((x, y, 0.022), 0.026, paint((0x8a3527, 0x93512f, 0x7f7536)[i % 3], rough=0.8))
    if grass: cluster(110, 0.6, 0.8, seed, GRASS, 0.08)


def molehills(seed=2):
    for i, (x, y, r) in enumerate(((-0.13, 0.10, 0.10), (0.14, 0.02, 0.075), (0.0, -0.22, 0.055))): patch(r * 4.2, r * 5, (0x4d3a26, 0x5b4630, 0x3f3020), seed + i, 700, 0.022); rnd = np.random.default_rng(seed + i); [ball((x + rnd.normal(0, r * 0.45), y + rnd.normal(0, r * 0.45), 0.01), rnd.uniform(0.25, 0.5) * r, paint((0x4d3a26, 0x5b4630, 0x3f3020)[j % 3], rough=1.0)) for j in range(12)]
    cluster(70, 0.7, 0.9, seed, GRASS, 0.08)


def straw(seed=3):
    rnd = np.random.default_rng(seed); n = 260; x, y, a, l = rnd.normal(0, 0.15, n), rnd.normal(0, 0.20, n), rnd.uniform(0, 3.14, n), rnd.uniform(0.05, 0.13, n); t = np.linspace(-0.5, 0.5, 3)[None, :]; S = np.stack([x[:, None] + np.cos(a)[:, None] * l[:, None] * t, y[:, None] + np.sin(a)[:, None] * l[:, None] * t, 0.02 + 0 * t + rnd.uniform(0, 0.03, n)[:, None]], -1); strands_object(S[:150], hair_paint(STRAW[0]), 0.004); strands_object(S[150:], hair_paint(STRAW[2]), 0.004)


def mushrooms(caps=(0x8a6a48, 0x9a7a55), seed=4):
    cluster(120, 0.5, 0.7, seed, GRASS, 0.07); rnd = np.random.default_rng(seed)
    for i in range(9): x, y, r = rnd.normal(0, 0.10), rnd.normal(0, 0.14), rnd.uniform(0.018, 0.036); lathe([(r * 0.35, 0), (r * 0.28, r * 1.3), (0, r * 1.3)], paint(0xa39a82), 12, (x, y, 0), raw=True); lathe([(0.0, r * 1.25), (r * 0.98, r * 1.2), (r, r * 1.35), (r * 0.7, r * 1.75), (0, r * 1.95)], paint(caps[i % 2], rough=0.8), 18, (x, y, 0))


class Farm(homes.Timbered):
    """A farmhouse of whitewashed clay under a thick coat of straw."""
    plaster, wood, shutter, high_foot = 0xaca182, 0x4a3625, 0x4d5a60, 0.24; straw = (0x75643f, 0x86734a, 0x635435)

    def posts(s, f): return [x for x in super().posts(f) if x not in s.tiles]
    def wings(s): return [homes.Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x0 - 0.05, s.x1 + 0.05, homes.RISE - 0.10)]
    def chimneys(s): return ((s.x1 - 0.45, s.y1 - 1.5),)
    def cover(s, r): r.straw(s.straw, s.seed)


GROUNDS = {"plain": lambda: plain((0x434a1f, 0x57522e), (0x55742f, 0x658437, 0x769044), (0xc9c4a4, 0xb7a85e), 100000, 0.085), "road": lambda: road((0x62533e, 0x706049, 0x504431), (0x7d7465, 0x6d6456, 0x8a806f), weeds=26000), "forest": lambda: forest_floor((0x3c3620, 0x57482a), (0x40592a, 0x4c6630, 0x5e7136), (0x7a5a2c, 0x86622e, 0x64502a, 0x6f6c34))}
THINGS = {**homes.set_of_houses(Farm, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), "forest": forest, "forest-2": poplars, "forest-3": orchard,
          "rocks": lambda: rocks_group((0x8a8576, 0x949080, 0x7c786a), 21, "stone"), "rocks-2": chapel, "rocks-3": wayside_cross, **{f"hedge-{n}": (lambda n=n: hedge(n, (0x26381b, 0x41592b, 0x688043), (0xb5ad98, 0.10))) for n in range(16)},
          "crops": lambda: wheat(weeds=((0x8f3a2a, 0x7f3226, 0x4f5f86), 47)), "crops-front": lambda: wheat(True, weeds=((0x8f3a2a, 0x7f3226, 0x4f5f86), 47)), "crops-2": sunflowers, "crops-front-2": lambda: sunflowers(True),
          "crates": hay_cart, "crates-2": woodpile, "crates-3": market, **hills(21, **FIELD_HILL), "rubble": lambda: rubble(0x978f7e, 0x33291f, (0x8a4433, 0x7c3d2f, 0x96503c)),
          "detail-1": lambda: flowers((0x8f3a2a, 0x9a4630), 11, 24, 0.12, 0.024, 0x1d1712), "detail-2": lambda: flowers((0xb8b19a, 0xaaa489), 12, 34, 0.07, 0.019), "detail-3": molehills, "detail-4": straw, "detail-5": lambda: apples(12), "detail-6": mushrooms, "detail-7": lambda: ruts(seed=17), "detail-8": lambda: puddle(seed=12)}
