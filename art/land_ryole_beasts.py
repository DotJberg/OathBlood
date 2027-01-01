"""The land of the beasts of the Ryole: long wild grass full of tracks, dens under earth and ribs, nests as big as houses, and trunks on which something has sharpened its claws."""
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
from big import crags, plot, broad_hill, hills, mound, trees_of, ring_grass
from land_dwarves import grown, colour, tone
from land_ryole import armillary, flask, brass

WILD, DRY = (0x5e5528, 0x756834, 0x8f7f48), (0x8a7a4a, 0x7a6b3e, 0x6b5d35)
SOIL, BONE, ROCKS = (0x42331f, 0x54432b, 0x37291a), (0x857b66, 0x918772, 0x786e5a), (0x6b6255, 0x776d5e, 0x5e564b, 0x837968)
STICKS, FUR = (0x5a4933, 0x68563d, 0x4b3c2a, 0x766349), (0x5a4632, 0x6f6456, 0x44362a)
def bone(k=0): return paint(BONE[k % 3], kind="bone", rough=0.8)
def stick(k=0): return paint(STICKS[k % 4], kind="leather", grain=0.9)
def dirt(k=0): return paint(SOIL[k % 3], kind="ashlar", grain=0.7)
def dark(): return paint(0x120d09, rough=1.0)


# ---------------------------------------------------------------- ground

def prints(count, seed, where=None, size=0.055):
    """The marks of paws: how deep each point lies in one. They wrap around like all ground."""
    S = scatter(count, seed, where); r = np.random.default_rng(seed + 1); turn = r.uniform(0, 6.283, count)[S[:, 2].astype(int)]; g = (np.arange(GRID) + 0.5) * MANY / GRID; out = np.zeros((GRID, GRID)); parts = [(0, 0, 1.0)] + [(1.55 * math.cos(a), 1.55 * math.sin(a), 0.42) for a in (-0.75, -0.25, 0.25, 0.75)] + [(2.25 * math.cos(a), 2.25 * math.sin(a), 0.16) for a in (-0.70, -0.24, 0.24, 0.70)]
    for (x, y, _), q in zip(S, turn):
        i, j = (np.abs(g - x) < 3 * size), (np.abs(g - y) < 3 * size)
        if not i.any() or not j.any(): continue
        X, Y = np.meshgrid(g[i] - x, (g[j] - y) * DEPTH / TILE); u, v = (np.cos(q) * X + np.sin(q) * Y) / size, (-np.sin(q) * X + np.cos(q) * Y) / size; d = np.max([np.clip(1.25 - np.hypot(u - a, v - b) / k, 0, 1) for a, b, k in parts], 0); out[np.ix_(j, i)] = np.maximum(out[np.ix_(j, i)], d)
    return out


def savanna():
    """Grass to the knee of a man, or the ankle of whoever lives here, with paths that nobody made on purpose."""
    way = np.exp(-(waves(902, 1.0, 2.0) / 0.16) ** 2); h = 0.034 * waves(903, 0.6, 2.4) - 0.012 * way; land(h, colour(0x443820, 0x55472a, 0.5 + 0.4 * waves(904, 0.4)), tint_paint(0.95)); lawn(66000, 905, WILD, np.clip(1.05 - 0.55 * way, 0, 1), 0.105, height=h, lean=0.55); lawn(9000, 906, DRY, np.clip(0.7 - way, 0, 1) * np.clip(0.5 + 0.5 * waves(907, 0.7), 0, 1), 0.150, height=h, lean=0.6); stones(60, 908, 0.018, ROCKS, height=h)


def trodden():
    """Earth stamped hard by paws, hooves, and once by something with only one foot."""
    n = waves(911, 0.5, 2.4); d = prints(74, 912); h = 0.010 * n - 0.018 * d; C = colour(0x6e5d42, 0x7c6a4c, 0.5 + 0.38 * n); C = blend(C, hue(0x4a3b27), 0.50 * d); land(h, C, tint_paint(0.9)); stones(240, 913, 0.010, ROCKS, height=h); lawn(1500, 914, DRY, grown(915, 0.5, 0.9, 0.9), 0.065, height=h)


def muddy_river(): water((0x2e2415, 0x43351f), 0x7d6845, 0.38)
def crossing(): ford(0x43341f, (0x6a583b, 0x7f6b49, 0x544529), 0x9a865f, ROCKS[:3])
def wallows():
    """Mud, rolled in until it has the shape of everyone."""
    at, edge = cells(36, 921, 0.10); bowl_ = np.clip(edge / 0.30, 0, 1); rnd = np.random.default_rng(922).random(at.max() + 1)[at]; deep = bowl_ ** 0.8 * (0.45 + 0.75 * rnd); d = prints(90, 923); h = 0.030 - 0.075 * deep - 0.014 * d * (deep < 0.6) + 0.003 * waves(924, 0.12); C = colour(0x4a3a24, 0x5d4a2f, 0.5 + 0.4 * waves(925, 0.3)); C = blend(C, hue(0x33271a), 0.75 * np.clip(deep, 0, 1)); land(h, C, tint_paint(0.8)); land(-0.018 + 0.001 * ripples(63)[0], colour(0x3a3426, 0x514835, 0.5 + 0.3 * waves(926, 0.5)), tint_paint(0.25)); lawn(9000, 927, WILD, np.clip(1 - 2.4 * deep, 0, 1) * grown(928, 0.6, 1.0, 0.1), 0.11, height=h)


def scrub_floor(): forest_floor((0x3f3220, 0x50412a), WILD, (0x6a5a34, 0x7a683e, 0x574a2c, 0x5f5a30), 12000, 42000); stones(90, 931, 0.022, BONE)
def warren(): highland((0x54432b, 0x655236), WILD, ROCKS[:3])


# ---------------------------------------------------------------- parts of beasts

def tusk(line, r, k=0, n=3): return tube([V(p) for p in line], [r * (1 - 0.88 * i / (len(line) - 1)) for i in range(len(line))], bone(k), seg=14, n=n)
def claws(x, y, z, s, turn=0, count=3, mat=None, trunk=0):
    """Dark cuts with torn pale edges. `trunk` is how thick a round trunk is there, so that they lie on it."""
    for i in range(count):
        line = []
        for k in (-1, 0, 1): d = min((i - (count - 1) / 2) * 0.026 * s + 0.012 * s * k, trunk * 0.95) if trunk else (i - (count - 1) / 2) * 0.048 * s + 0.026 * s * k; line.append(V((x + d, y + (trunk - math.sqrt(trunk * trunk - d * d) if trunk else 0), z - 0.16 * s * k)))
        tube(line, [0.004, (0.014 if trunk else 0.020) * s, 0.004], paint(0x150e08, rough=1.0), seg=8); tube([a + V((0.010 * s, 0.004, -0.004 * s)) for a in line], [0.002, (0.009 if trunk else 0.013) * s, 0.002], mat or paint(0x54422d), seg=8)


def skull(x, y, z, s, seed, turn=0, tilt=0, horns=True):
    """The head of something that did not use doors."""
    m, d = bone(seed), dark(); o = [tube([V((0, 0.42, 0.34)), V((0, 0.15, 0.46)), V((0, -0.18, 0.42)), V((0, -0.52, 0.28)), V((0, -0.86, 0.20))], [(0.22, 0.20), (0.40, 0.33), (0.38, 0.29), (0.24, 0.19), (0.17, 0.12)], m, seg=26, side=(1, 0, 0)), tube([V((-0.30, 0.20, 0.14)), V((-0.22, -0.40, 0.055)), V((-0.10, -0.80, 0.05)), V((0.10, -0.80, 0.05)), V((0.22, -0.40, 0.055)), V((0.30, 0.20, 0.14))], [0.075, 0.065, 0.055, 0.055, 0.065, 0.075], m, seg=12)]
    for k in (-1, 1): o += [ball((k * 0.235, -0.31, 0.545), (0.135, 0.125, 0.105), d), tube([V((k * 0.05, -0.40, 0.60)), V((k * 0.20, -0.26, 0.735)), V((k * 0.36, -0.10, 0.70)), V((k * 0.44, 0.02, 0.52))], [0.040, 0.070, 0.062, 0.030], m, seg=12), tube([V((k * 0.12, -0.52, 0.41)), V((k * 0.32, -0.36, 0.40)), V((k * 0.42, -0.10, 0.46))], [0.040, 0.050, 0.035], m, seg=10), ball((k * 0.060, -0.84, 0.290), (0.048, 0.090, 0.050), d)] + [aim(lathe([(0.030, 0), (0.024, 0.07), (0, 0.15 if i else 0.24)], bone(1), 10, raw=True), (k * (0.115 + 0.022 * i), -0.90 + 0.11 * i, 0.17), (k * 0.10, -0.1, -1)) for i in range(4)] + ([tusk(((k * 0.30, 0.16, 0.56), (k * 0.62, 0.22, 0.66), (k * 0.86, 0.02, 0.88), (k * 0.80, -0.28, 1.06)), 0.095, 2)] if horns else [])
    e = bpy.data.objects.new("skull", None); bpy.context.collection.objects.link(e)
    for p in o: p.parent = e
    e.location, e.rotation_euler, e.scale = (x, y, z), (math.radians(tilt), 0, math.radians(turn)), (s, s, s); return e


def twigs(x, y, z, a, b, high, seed, count=900, inner=0.62, thick=0.014, lining=True):
    """A nest: sticks laid round and round, higher at the rim, soft in the middle."""
    r = np.random.default_rng(seed); q, k = r.uniform(0, 6.283, count), r.beta(2, 2, count); d = inner + (1.06 - inner) * k; Z = z + high * np.sin(math.pi * np.clip(0.10 + 0.80 * k, 0, 1)) * r.uniform(0.15, 1.05, count); long = r.uniform(0.20, 0.52, count); w = r.normal(0, 0.16, count); up = r.normal(0, 0.045, count); t = np.linspace(-1, 1, 6)[None]; A = q[:, None] + t * long[:, None] / 2; D = d[:, None] * (1 + w[:, None] * t * 0.35); P = np.stack([x + np.cos(A) * D * a, y + np.sin(A) * D * b, Z[:, None] + up[:, None] * t], -1); [strands_object(P[np.arange(count) % 4 == i], hair_paint(h), thick) for i, h in enumerate(STICKS)]
    n = 40; Q = np.linspace(0, 6.283, n + 1)[:-1]; rows = [(0.0, 0.05), (inner * 0.8, 0.08), (inner * 1.02, high * 0.55), ((1 + inner) / 2, high * 0.86), (1.0, high * 0.45), (1.03, -0.03)]; V_ = np.concatenate([np.stack([x + np.cos(Q) * a * k_, y + np.sin(Q) * b * k_, 0 * Q + z + h], 1) for k_, h in rows]); solid(V_, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)], paint(0x33281b, kind="leather", grain=0.9))
    if lining: m = int(700 * a * b); q, d = r.uniform(0, 6.283, m), np.sqrt(r.random(m)) * inner; P = np.stack([x + np.cos(q) * d * a, y + np.sin(q) * d * b, z + 0.075 + 0.04 * d + r.uniform(0, 0.03, m)], 1); e = r.normal(size=(m, 3)) * (1, 1, 0.12); t = np.linspace(-1, 1, 4)[None, :, None]; strands_object(P[:, None] + e[:, None] * 0.055 * t + np.array((0, 0, 0.02)) * (1 - t * t), hair_paint(DRY[0]), 0.008)


def eggs(spots, r, z=0.10): [place(lathe([(0.0, -1.30), (0.55, -1.12), (0.95, -0.40), (0.97, 0.20), (0.70, 0.95), (0.33, 1.32), (0.0, 1.42)], paint((0x837a66, 0x787c70, 0x8a7c68)[i % 3], kind="skin", rough=0.55), 30), (x, y, z + r * 0.92), ((-28, 34, 12)[i % 3], (22, -18, 40)[i % 3], 40 * i), r) for i, (x, y) in enumerate(spots)]
def feather(x, y, z, long, turn, k=0): n = 34; t = np.linspace(0, 1, n); q = math.radians(turn); d, s = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q), math.cos(q), 0)); w = 0.13 * long * np.sin(math.pi * np.clip(0.10 + 0.86 * t, 0, 1)) ** 0.7; mid = np.array((x, y, z)) + np.outer(t * long, d) + np.outer(0.10 * long * np.sin(2.6 * t), (0, 0, 1.0)); L = np.concatenate([np.stack([mid, mid + j * s * w[:, None] * 0.6 + d * w[:, None] * 0.5, mid + j * s * w[:, None] + d * w[:, None] * 1.1], 1) for j in (-1, 1)]); strands_object(L, hair_paint((0x4a5a6a, 0x7a6a4a, 0x5a3f34)[k % 3]), long * 0.028); tube([V(p) for p in mid[::6]], [long * 0.016] * len(mid[::6]), paint(0x8a8270), seg=6, n=1)
def pelt(x, y, z, a, b, seed, k=0): r = np.random.default_rng(seed); n = int(5200 * a * b) + 200; q, d = r.uniform(0, 6.283, n), np.sqrt(r.random(n)); e = 1 + 0.13 * np.sin(4 * q + 0.8) + 0.05 * np.sin(7 * q); P = np.stack([x + np.cos(q) * d * a * e, y + np.sin(q) * d * b * e, np.full(n, z)], 1); f = np.stack([0.5 * np.cos(q) + 0.2, 0.5 * np.sin(q) - 0.4, 0 * q], 1) + r.normal(0, 0.2, (n, 3)) * (1, 1, 0); t = np.linspace(0, 1, 4)[None, :, None]; strands_object(P[:, None] + f[:, None] * 0.085 * t + np.array((0, 0, 0.035)) * np.sin(2.4 * t), hair_paint(FUR[k % 3]), 0.008)


# ---------------------------------------------------------------- how they live

class Den(Timbered):
    """A burrow above the ground: earth and sticks between leaning trunks, ribs over a back of grass, and a door between two tusks."""
    door_at, panes = (0, 1, 1), ((0,), (-1, 1))
    stone, wood = ROCKS, 0x5a4933; FLOOR, UPPER = (0x5c4a30, 0x68553a, 0x4f3f29), (0x655640, 0x716149, 0x594b37); edge = (0x33271a, 0x3e3021)
    def setup(s): super().setup(); s.woods, s.wall = STICKS[:3], dirt(1)

    def thatch(s, a, b, z, high, seed, count=95):
        """Branches pushed into the earth of the front, all of them roughly the same way."""
        r = np.random.default_rng(seed); n = int(count * (b - a) * high) + 4; L = r.uniform(0.22, 0.50, n); x = r.uniform(a + 0.10, b - 0.10, n); h = r.uniform(0.05, high - 0.04, n); w = r.normal(0, 0.24, n); L = np.minimum(L, 2 * np.minimum(x - a, b - x) + 0.05); t = np.linspace(-0.5, 0.5, 5)[None]; Y = np.full((n, 5), s.y0 - 0.002) - r.uniform(0, 0.030, n)[:, None] - 0.02 * np.cos(3 * t); P = np.stack([x[:, None] + t * L[:, None], Y, z + np.clip(h[:, None] + np.sin(w)[:, None] * t * L[:, None], 0.01, high)], -1); [strands_object(P[np.arange(n) % 4 == i], hair_paint(c), 0.017) for i, c in enumerate(STICKS)]

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z - 0.02
        for a, b in s.runs(f, 0.29): box((b - a, WALL - 0.02, z + high - low), ((a + b) / 2, s.front_y + 0.012, (low + z + high) / 2), dirt(1), 0.02); s.thatch(a, b, z if f else 0.0, high + (0 if f else z), s.seed + f + int(9 * a) % 40, 95 if not cut else 200)
        if f == 0: r = random.Random(s.seed); [boulder((x, s.y0 + 0.035, 0.02), (r.uniform(0.09, 0.14), 0.065, r.uniform(0.08, 0.13)), i, paint(ROCKS[i % 4], kind="ashlar", grain=0.2), 1.0) for i, x in enumerate(np.linspace(s.x0 + 0.10, s.x1 - 0.10, 7 * s.W)) if abs(x - s.door) > 0.40]
        if cut: return
        for i, x in enumerate(sorted({s.x0 + 0.07, s.x1 - 0.07, *(x + TILE / 2 for x in s.tiles[:-1])})): w = 0.05 * (-1) ** i; tube([V((x - w * 0.5, s.y0 + 0.02, low)), V((x + w * 0.3, s.y0 - 0.010, z + high * 0.5)), V((x, s.y0 + 0.02, z + high + 0.01))], [0.085, 0.070, 0.066], stick(i), seg=14); i % 2 == f % 2 and claws(x + 0.01, s.y0 - 0.075, z + 0.62, 0.9)
        if f: tube([V((x, s.y0 + 0.0 + 0.012 * math.sin(3 * x), z + 0.018 * math.sin(2.3 * x))) for x in np.linspace(s.x0 - 0.02, s.x1 + 0.02, 12 * s.W)], [0.060] * (12 * s.W), stick(1), seg=12, n=1)
        [s.hole(x, z + 0.62, (3 * i + 2 * f + s.W) % 4 == 0, i + f) for i, x in enumerate(s.bays(f))]
        if f == 0: box((0.62, WALL - 0.02, high - 0.90), (s.door, s.front_y + 0.012, z + 0.90 + (high - 0.90) / 2), dirt(1), 0.01); s.thatch(s.door - 0.32, s.door + 0.32, z + 0.93, high - 0.95, 4); s.doorway(z)

    def hole(s, x, z, lit, k, y=None, day=False):
        """A hole to look out of."""
        y = s.y0 if y is None else y; q = np.linspace(0, 6.283, 22); w = 1 + 0.10 * np.sin(3 * q + k); mesh([(x + 0.165 * math.cos(a) * e, y - 0.034, z + 0.140 * math.sin(a) * e) for a, e in zip(q[:-1], w)], [tuple(range(21))], paint(0x8f949c, glow=0.30) if day else paint(0x8a4f1c, glow=0.5) if lit else dark(), smooth=False); tube([V((x + 0.175 * math.cos(a) * e, y - 0.040, z + 0.150 * math.sin(a) * e)) for a, e in zip(q, w)], [0.030 + 0.006 * math.sin(5 * a) for a in q], stick(k + 1), seg=10, n=1)

    def doorway(s, z):
        x, y = s.door, s.y0; q = np.linspace(0, math.pi, 15); mesh([(x + 0.30, y + 0.02, 0.0), *[(x + 0.30 * math.cos(a), y + 0.02, z + 0.42 + 0.50 * math.sin(a)) for a in q], (x - 0.30, y + 0.02, 0.0)], [tuple(range(17))], dark(), smooth=False); [tusk(((x + k * 0.42, y - 0.08, -0.05), (x + k * 0.43, y - 0.06, 0.45), (x + k * 0.27, y - 0.07, 0.88), (x - k * 0.05, y - 0.08, 1.10)), 0.080, (k + 1) // 2) for k in (-1, 1)]; r = np.random.default_rng(s.seed); [pelt_strip(x + a, y - 0.005, z + 0.90 - 0.9 * a * a, 0.13, r.uniform(0.44, 0.62), i) for i, a in enumerate((-0.18, -0.06, 0.06, 0.18))]; s.step()

    def step(s): patch_((s.door, s.y0 - 0.02), 0.36, 0.14, s.seed)
    def floor(s, z, f):
        """Earth, pressed smooth by sleeping, scratched by dreaming."""
        g, h = np.arange(s.x0 + WALL - 0.02, s.x1 - WALL + 0.03, 0.020), np.arange(s.y0 + WALL - 0.02, s.y1 - WALL + 0.03, 0.028); X, Y = np.meshgrid(g, h); hexes = s.UPPER if f else s.FLOOR; k = 0.5 + 0.25 * np.sin(2.1 * X + s.seed) * np.sin(1.7 * Y + 1) + 0.15 * np.sin(6 * X + 3 * Y) + 0.10 * np.random.default_rng(s.seed).normal(0, 0.6, X.shape); C = blend(np.broadcast_to(np.array(hue(hexes[0])), (*X.shape, 3)), hue(hexes[1]), k); r = np.random.default_rng(s.seed + 3); scratch = np.zeros(X.shape)
        for _ in range(5 * s.W * s.H):
            x, y, q = r.uniform(s.x0 + 0.3, s.x1 - 0.3), r.uniform(s.y0 + 0.4, s.y1 - 0.4), r.uniform(0, 3.14)
            for e in (-1, 0, 1): u, v = np.cos(q) * (X - x) + np.sin(q) * (Y - y), -np.sin(q) * (X - x) + np.cos(q) * (Y - y) - 0.07 * e; scratch = np.maximum(scratch, np.exp(-(v / 0.014) ** 2) * (np.abs(u) < 0.18))
        C = blend(C, hue(hexes[2]), 0.7 * scratch) * s.light(f)(X, Y)[..., None]; n, m = X.shape; a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); solid(np.stack([X, Y, z - 0.004 + 0.004 * np.sin(3 * X) * np.sin(2 * Y) - 0.006 * scratch], -1).reshape(-1, 3), np.stack([a, a + 1, a + m + 1, a + m], 1), tint_paint(0.95), tint=np.clip(C, 0, 1).reshape(-1, 3)); s.slab(z - 0.05, 0x2a2015)

    def sides(s, z, f):
        for k in (-1, 1): x = k * (s.x1 - WALL / 2); box((WALL - 0.02, s.y1 - s.y0 - 0.08, LOW), (x, (s.y0 + s.y1) / 2, z + LOW / 2), dirt(1), 0.03); [tube([V((x + 0.02 * math.sin(5 * y + j), y, z + LOW + 0.012 * math.sin(7 * y + j))) for y in np.linspace(s.y0 + 0.05, s.y1 - 0.05, 9 * s.H)], [0.034] * (9 * s.H), stick(j + k), seg=8, n=1) for j in range(2)]; r = np.random.default_rng(s.seed + k); n = 46 * s.H; t = np.linspace(-0.5, 0.5, 4)[None]; y = r.uniform(s.y0 + 0.3, s.y1 - 0.3, n); strands_object(np.stack([np.full((n, 4), x - k * (WALL / 2 + 0.004)), y[:, None] + t * 0.42, z + r.uniform(0.04, LOW - 0.03, n)[:, None] + t * r.normal(0, 0.08, n)[:, None]], -1), hair_paint(STICKS[1]), 0.016)

    def back(s, z, f):
        y = s.y1 - WALL; box((2 * s.x1, WALL, BACK_LOW), (0, s.back_y, z + BACK_LOW / 2), dirt(1), 0.02); r = np.random.default_rng(s.seed); n = int(120 * s.W); L = r.uniform(0.25, 0.55, n); x = r.uniform(s.x0 + 0.25, s.x1 - 0.25, n); h = r.uniform(0.05, BACK_LOW - 0.04, n); w = r.normal(0, 0.25, n); t = np.linspace(-0.5, 0.5, 4)[None]; P = np.stack([x[:, None] + t * L[:, None], np.full((n, 4), y - 0.008) - r.uniform(0, 0.02, n)[:, None], z + np.clip(h[:, None] + w[:, None] * t * L[:, None], 0.01, BACK_LOW)], -1); [strands_object(P[np.arange(n) % 4 == i], hair_paint(c), 0.016) for i, c in enumerate(STICKS)]; [tube([V((X, y - 0.02, z)), V((X + 0.03, y - 0.05, z + BACK_LOW * 0.5)), V((X, y, z + BACK_LOW + 0.03))], [0.075, 0.060, 0.050], bone(i), seg=12) for i, X in enumerate((s.x0 + 0.08, *(t_ + TILE / 2 for t_ in s.tiles[:-1]), s.x1 - 0.08))]; [s.hole(x_, z + 0.46, False, i, y - 0.01, True) for i, x_ in enumerate(s.bays(f, True))]

    def inside(s, z, f):
        y = s.y1 - WALL
        for i, x in enumerate(s.tiles):
            what = ("bones", "nest", "hoard")[(i + s.W - 1) % 3] if f == 0 else ("nest", "bones", "nest")[i % 3]
            if what == "nest": twigs(x + (0.14 if i == 0 else 0), y - 0.44, z, 0.44, 0.40, 0.20, s.seed + i, 260, 0.66, 0.013); pelt(x + (0.14 if i == 0 else 0), y - 0.46, z + 0.10, 0.22, 0.18, i, i)
            elif what == "bones": bones(x + 0.05, y - 0.26, z, 0.24, s.seed + i); skull(x + 0.46, y - 0.20, z, 0.26, i, 20, horns=False); lathe([(0.20, 0), (0.25, 0.08), (0.24, 0.14), (0.20, 0.14), (0, 0.09)], paint(ROCKS[0], kind="ashlar", grain=0.3), 24, (x - 0.42, y - 0.26, z), wobble=lambda q, k: 1 + 0.06 * math.sin(3 * q), raw=True); ball((x - 0.42, y - 0.26, z + 0.115), (0.19, 0.19, 0.006), paint(0x3f3c30, rough=0.12))
            else: hoard(x, y - 0.26, z, s.seed)
        s.rugs(z, f); s.way(z, f); [bones(side * (s.x1 - 0.30), s.y0 + (k + 1) * DEPTH - 0.05, z, 0.12, k) for k, side in s.along(f)]

    def rugs(s, z, f): mid = (s.y0 + s.y1) / 2 - 0.30; pelt(s.tiles[-1] * 0.45, mid, z + 0.006, 0.30 * s.x1 + 0.12, 0.17 * (s.y1 - s.y0), s.seed, f)
    def chimneys(s): return ()
    def tops(s): m, d = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2; return ((-0.05, m + 0.12 * d, s.x1 * 1.02, d * 0.92, 0.92), (s.door, s.y0 + 0.18, 0.62, 0.85, 0.36))
    def core(s, z): box((2 * s.x1 - 0.30, s.y1 - s.y0 - 0.28, z - 0.05), (0, (s.y0 + s.y1) / 2 - 0.05, (z - 0.05) / 2), paint(0x1d1712), 0)

    def weave(s, r, z, count, thick, seed, wild=0.16, lift=0.05):
        """Branches laid round every top of the roof, each over the one before."""
        g = np.random.default_rng(seed); n = int(count * s.W * s.H); x, y = g.uniform(s.x0, s.x1, n), g.uniform(s.y0, s.y1, n); T_ = np.array(s.tops(), float); k = np.argmin(((x[:, None] - T_[:, 0]) / T_[:, 2]) ** 2 + ((y[:, None] - T_[:, 1]) / T_[:, 3]) ** 2 - 0.6 * T_[:, 4], 1); X, Y, a, b, _ = T_[k].T; q, d = np.arctan2((y - Y) / b, (x - X) / a), np.hypot((x - X) / a, (y - Y) / b); t = np.linspace(-0.5, 0.5, 8)[None]; long = g.uniform(0.30, 0.85, n)[:, None] / np.maximum(0.30, d * np.sqrt(a * b))[:, None]; A = q[:, None] + long * t; D = d[:, None] * (1 + g.normal(0, wild, n)[:, None] * 2 * t); P = np.stack([X[:, None] + a[:, None] * D * np.cos(A), Y[:, None] + b[:, None] * D * np.sin(A)], -1); ok = r.inside(P[..., 0], P[..., 1]).min(1) > -0.05; P = P[ok]; m = len(P)
        Z = z + r.high(P[..., 0], P[..., 1]) + lift + g.uniform(-0.02, 0.06, m)[:, None] + 0.025 * np.cos(3 * t); S = np.dstack([P, Z]); [strands_object(S[np.arange(m) % 4 == i], hair_paint(c), thick) for i, c in enumerate(STICKS)]

    def briars(s, r, z, many_):
        """Canes as thick as an arm, thrown over the whole and hooked into it, with their thorns on."""
        g = random.Random(s.seed); w, d = s.x1 - s.x0, s.y1 - s.y0
        for i in range(many_):
            k = i % 2 * 2 - 1; v = s.y0 + d * (i + 0.6) / (many_ + 0.6); p = V((k * (s.x1 - 0.06), v, 0)); q = V((-k * g.uniform(0.0, 0.8) * s.x1, v + g.uniform(-0.9, 0.9), 0)); q.y = min(s.y1 - 0.15, max(s.y0 + 0.10, q.y)); bend = g.uniform(-0.25, 0.35); line = []
            for t in np.linspace(0, 1, 12): c = p.lerp(q, t); c.y += bend * math.sin(math.pi * t); line.append(V((c.x, c.y, z + max(0.0, float(r.high(np.array(c.x), np.array(c.y)))) + 0.10 + 0.05 * math.sin(5 * t + i))))
            tube(line, [0.044 * (1 - 0.75 * t) + 0.004 for t in np.linspace(0, 1, 12)], stick(i), seg=10, n=2)
            for j in range(1, 10): e = (line[j + 1] - line[j]).normalized(); side = V((e.y, -e.x, 0.5)) * (1 if j % 2 else -1); side.z = 0.5; aim(lathe([(0.016, 0), (0.008, 0.035), (0, 0.085)], stick(i + 1), 6, raw=True), line[j], side)

    def roof(s, z):
        r = Domes(z, s, s.tops(), 0.16, s.seed); X, Y = np.meshgrid(np.linspace(s.x0, s.x1, 40 * s.W), np.linspace(s.y0, s.y1, 60 * s.H)); skin(X, Y, z + r.high(X, Y) + 0.01, np.tile(hue(0x20170e), (*X.shape, 1)), keep=r.inside(X, Y) > 0.0); s.weave(r, z, 620, 0.021, s.seed); s.briars(r, z, 4 + 3 * s.H); s.trim(r, z)

    def trim(s, r, z):
        """Grass has seeded itself in the lee, and a skull says who lives here."""
        g = np.random.default_rng(s.seed); n = 900 * s.W * s.H; x, y = g.uniform(s.x0, s.x1, n), g.uniform(s.y0, s.y1, n); k = (np.sin(2.3 * x + s.seed) + np.sin(1.9 * y + 1) + g.normal(0, 0.3, n) > 0.9) & (r.inside(x, y) > 0.05); x, y = x[k], y[k]; blades(np.column_stack([x, y, np.arange(len(x)), g.uniform(0.5, 1.2, len(x)), g.integers(3, size=len(x))]), (0x4f4a24, 0x655c2e, 0x7d703e), 0.12, seed=s.seed, base=z + r.high(x, y) + 0.05, lean=0.6); skull(s.door, s.y0 - 0.02, z + 0.16, 0.36, s.seed, 0, 16)

    def strew(s, high, seed):
        """The branches of the roof, as they fell."""
        P, _ = s.lying(high, 62, seed, 0, 0.02, 0.06); g = np.random.default_rng(seed); n = len(P); q, l = g.uniform(0, 6.283, n), g.uniform(0.14, 0.38, n); t = np.linspace(-1, 1, 7)[None]; X, Y = P[:, :1] + np.cos(q)[:, None] * l[:, None] * t, P[:, 1:2] + np.sin(q)[:, None] * l[:, None] * t + g.normal(0, 0.05, (n, 1)) * t * t; X, Y = np.clip(X, s.x0 + 0.1, s.x1 - 0.1), np.clip(Y, s.y0 + 0.1, s.y1 - 0.1); L = np.stack([X, Y, SILL + high(X, Y) + g.uniform(0.01, 0.07, (n, 1)) + g.normal(0, 0.03, (n, 1)) * t], -1); [strands_object(L[np.arange(n) % 4 == i], hair_paint(c), 0.019) for i, c in enumerate(STICKS)]
        for i in range(0, min(n, 30 * s.W * s.H), 5): tube([V(v) + V((0, 0, 0.03)) for v in L[i][::2]], [0.036, 0.034, 0.028, 0.014], stick(i), seg=10, n=2)


def pelt_strip(x, y, z, wide, long, seed): r = np.random.default_rng(seed); n = 170; u, v = r.uniform(-0.5, 0.5, n), r.uniform(0, 1, n); P = np.stack([x + u * wide, np.full(n, y) - r.uniform(0, 0.02, n), z - v * long], 1); t = np.linspace(0, 1, 4)[None, :, None]; box((wide * 0.92, 0.012, long), (x, y + 0.010, z - long / 2), paint(FUR[seed % 3], kind="leather"), 0.004); strands_object(P[:, None] + t * np.array((0.0, -0.012, -0.13)) + r.normal(0, 0.010, (n, 1, 3)) * t, hair_paint(FUR[seed % 3]), 0.009)
def patch_(at, a, b, seed): ball((at[0], at[1], 0.0), (a, b, 0.045), dirt(1)); stones_ = random.Random(seed); [crag((at[0] + stones_.uniform(-a, a) * 0.8, at[1] - b * 0.6, 0.02), 0.025, i, paint(ROCKS[i % 4], kind="ashlar")) for i in range(4)]
def bones(x, y, z, r, seed):
    """What is left after dinner."""
    g = random.Random(seed)
    for i in range(int(70 * r)): q, d = g.uniform(0, 6.283), r * math.sqrt(g.random()); l = g.uniform(0.09, 0.20) * (0.7 + r); a = g.uniform(0, 3.14); c = V((x + math.cos(q) * d, y + math.sin(q) * d * 0.9, z + 0.02 + (r - d) * g.uniform(0, 0.55))); e = V((math.cos(a) * l / 2, math.sin(a) * l / 2, g.uniform(-0.02, 0.02))); w = l * 0.075; tube([c - e, c, c + e], [w, w * 0.75, w], bone(i), seg=8, n=1); [ball(c + e * k + V((0, 0, 0)), w * 1.45, bone(i)) for k in (-1, 1)]
def hoard(x, y, z, seed):
    """Things from the Ryole's houses that shone, moved, or smelled of someone who was kind once."""
    g = random.Random(seed); [ball((x + g.gauss(0, 0.20), y + g.gauss(0, 0.10), z + 0.03), g.uniform(0.018, 0.032), brass()) for _ in range(26)]; armillary(x - 0.28, y + 0.02, z + 0.17, 0.15, brass(0.55)); flask(x + 0.18, y + 0.04, z, 0.095, 1); flask(x + 0.38, y - 0.04, z, 0.070, 0); place(box((0.36, 0.24, 0.20), (0, 0, 0.10), paint(0x5a4a58, kind="leather", grain=0.5), 0.014), (x + 0.02, y + 0.10, z), (0, 0, 12)); [feather(x + a, y - 0.12, z + 0.03, 0.26, t, i) for i, (a, t) in enumerate(((-0.10, 20), (0.22, -35)))]


class Nest(Den):
    """Branches carried here one by one by something with wings, and woven over until it kept the rain out."""
    door_at, panes = (0, 0, 2), ((-1, 1), (0,))
    def tops(s): m, d = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2; return ((-0.20 * s.x1, m + 0.10 * d, 0.92 * s.x1, 0.95 * d, 0.95), (0.66 * s.x1, m - 0.42 * d, 0.52, 0.50 * d, 0.50), (0.60 * s.x1, m + 0.62 * d, 0.60, 0.42 * d, 0.66))  # one heap that grew, with two later ones leaning on it
    def trim(s, r, z):
        """What they moulted stuck in the branches."""
        g = random.Random(s.seed); s.weave(r, z, 90, 0.030, s.seed + 1, 0.5, 0.09); [feather(x + g.uniform(-0.4, 0.4), y - b * g.uniform(0.3, 0.75), z + h * 0.75 + 0.10, g.uniform(0.28, 0.42), g.uniform(-150, -30), i) for i, (x, y, a, b, h) in enumerate(s.tops() * 2)]


class NestTower(Den):
    """The stump of a tree older than the river, hollowed out by claws. The top is taken."""
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def front(s, f, z, high, cut):
        if cut: return super().front(f, z, high, cut)
        low = -0.02 if f == 0 else z - 0.02; n = 11; m = [paint(h, kind="leather", grain=0.95) for h in (0x5a4933, 0x64523a, 0x50402c)]; w = 2 * s.x1 / n; box((2 * s.x1, WALL - 0.03, z + high - low), (0, s.front_y + 0.03, (low + z + high) / 2), paint(0x2a2016), 0)
        for i in range(n):
            x = s.x0 + (i + 0.5) * w
            if f == 0 and abs(x - s.door) < 0.28: low_ = z + 0.93
            else: low_ = low
            r = random.Random(17 * i + s.seed); tube([V((x + r.uniform(-0.012, 0.012), s.y0 + 0.045 - (0.04 if h == 0 and f == 0 and low_ == low else 0), low_ + (z + high - low_) * h)) for h in np.linspace(0, 1, 5)], [w * r.uniform(0.56, 0.68) for _ in range(5)], m[r.randrange(3)], seg=14)
        [claws(x, s.y0 - 0.062, z + h, 1.25, count=4) for x, h in (((-0.38, 0.72),) if f % 2 == 0 else ((0.40, 0.80), (-0.42, 0.40)))]
        s.doorway(z) if f == 0 else s.hole(0, z + 0.60, f == 1, f, s.y0 - 0.035)
    def roof(s, z):
        m, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.03, (s.y1 - s.y0) / 2 + 0.03; box((2 * X - 0.04, 2 * Y - 0.04, 0.10), (0, m, z + 0.0), stick(1), 0.04); twigs(0, m, z + 0.03, X + 0.05, Y + 0.02, 0.42, s.seed, 1500, 0.60, 0.018); eggs(((-0.17, m + 0.12), (0.18, m + 0.20), (0.02, m - 0.22)), 0.19, z + 0.13); [feather(x, m - Y + 0.05, z + 0.40, 0.42, t, i) for i, (x, t) in enumerate(((-0.35, -120), (0.42, -70)))]
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); bones(s.x1 - 0.32, y - 0.20, z, 0.15, f); pelt(0.08, y - 0.62, z + 0.006, 0.26, 0.30, f, f)
    def rugs(s, z, f): pass


# ---------------------------------------------------------------- what grows

THORN = (0x4a4f28, 0x626636, 0x7f7f4c)
def acacia(x, y, high, seed, greens=THORN, wide=0.24):
    """A trunk that forks low and carries its leaves in flat trays. As high up as something could reach, the bark is gone."""
    rnd = random.Random(seed); r = np.random.default_rng(seed); m = paint(0x5f4c36, kind="leather", grain=0.95); fork = high * 0.40; a = V((x, y, -0.02)); b = V((x + 0.05, y, fork)); tube([a, a.lerp(b, 0.5) + V((-0.03, 0, 0)), b], [high * 0.034, high * 0.026, high * 0.024], m, seg=16); [tube([V((x, y, 0.10)), V((x + 0.17 * math.cos(q), y + 0.17 * math.sin(q), -0.01))], [0.045, 0.012], m, seg=8, n=2) for q in (0.3, 1.9, 3.5, 5.0)]; claws(x + 0.01, y - high * 0.029, fork * 0.62, 1.0, count=3, trunk=high * 0.029); P, N = [], []
    for i in range(6):
        q = i * 2.399 + seed; far = high * wide * (0.45 + 0.55 * (i % 3) / 2); top = high * (0.94 - 0.055 * i); c = V((x + 0.05 + far * math.cos(q), y + far * math.sin(q), top)); tube([b, b.lerp(c, 0.5) + V((0, 0, -0.05 * high)), c], [high * 0.017, high * 0.011, 0.006], m, seg=8); n = 900; d, e = np.sqrt(r.random(n)), r.uniform(0, 6.283, n); w = high * rnd.uniform(0.125, 0.165); P.append(np.stack([c.x + np.cos(e) * d * w, c.y + np.sin(e) * d * w, c.z + 0.05 * (1 - d * d) + r.normal(0, 0.022, n)], 1)); N.append(np.stack([np.cos(e) * d * 0.5, np.sin(e) * d * 0.5 - 0.1, np.ones(n)], 1))
    leafy(np.concatenate(P), np.concatenate(N), 0.021, greens, seed, wild=0.5)


def limb(p, d, long, thick, rnd, mat, depth=2):
    """A dead branch: it bends, forks and ends in twigs."""
    line = [V(p)]; d = V(d).normalized()
    for i in range(4): d = (d + V((rnd.uniform(-0.38, 0.38), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.12, 0.34)))).normalized(); line.append(line[-1] + d * long / 4)
    tube(line, [thick * (1 - 0.80 * i / 4) + 0.003 for i in range(5)], mat, seg=8, n=2)
    if depth: [limb(line[i], d + V((k * rnd.uniform(0.5, 1.1), rnd.uniform(-0.5, 0.3), rnd.uniform(0.0, 0.7))), long * rnd.uniform(0.42, 0.62), thick * (0.62 - 0.12 * i), rnd, mat, depth - 1) for i, k in ((1, rnd.choice((-1, 1))), (2, -1), (3, 1))]


def scratched(x, y, high, seed):
    """A dead trunk that everyone has used, and a nest on it."""
    rnd = random.Random(seed); m = paint(0x6a5a45, kind="leather", grain=0.95); top = high * 0.72; line = [V((x, y, -0.02)), V((x + rnd.uniform(0.03, 0.08), y, top * 0.45)), V((x + rnd.uniform(-0.05, 0.05), y, top))]; tube(line, [high * 0.046, high * 0.031, high * 0.026], m, seg=16); [tube([V((x, y, 0.12)), V((x + 0.20 * math.cos(q), y + 0.18 * math.sin(q), -0.01))], [0.055, 0.012], m, seg=8, n=2) for q in (0.2, 2.0, 3.3, 4.9)]; [limb(line[1].lerp(line[2], t), (k, rnd.uniform(-0.4, 0.3), u), high * l, high * 0.017, rnd, m) for k, t, u, l in ((-1, 0.10, 0.45, 0.22), (1, 0.32, 0.55, 0.27), (-1, 0.52, 0.75, 0.24), (1, 0.70, 0.35, 0.17), (-1, 0.86, 0.20, 0.16))]; [claws(x + 0.02, y - high * 0.034, top * h, 1.35, count=4, mat=paint(0x5d4a33), trunk=high * 0.034) for h in (0.30, 0.50)]; twigs(x + 0.02, y, top - 0.03, 0.30, 0.30, 0.17, seed, 330, 0.62, 0.012); eggs(((x - 0.06, y), (x + 0.09, y + 0.02)), 0.075, top + 0.06)


def thorns(x, y, r, seed): bush(x, y, r, seed, THORN); g = random.Random(seed); [tube([V((x, y, 0.02)), V((x + math.cos(q) * r * 0.8, y + math.sin(q) * r * 0.8, r * 1.2)), V((x + math.cos(q) * r * 1.45, y + math.sin(q) * r * 1.3, r * g.uniform(0.7, 1.3)))], [0.014, 0.010, 0.002], stick(i), seg=6) for i, q in enumerate(np.linspace(0, 6.283, 9)[:-1])]
def forest(): woods(((acacia, -0.34, 0.62, 2.75), (acacia, 0.42, 0.88, 3.05), (acacia, 0.48, -0.26, 2.10)), 163, (), (), WILD); thorns(-0.52, -0.42, 0.16, 1)
def forest_2(): woods(((scratched, -0.40, 0.55, 2.95), (acacia, 0.30, 0.92, 3.05), (scratched, 0.46, 0.05, 2.45)), 164, (), (), WILD); thorns(-0.30, -0.44, 0.19, 2); thorns(0.60, -0.52, 0.14, 3)
def forest_3(): woods(((acacia, 0.10, 0.76, 3.10, dict(wide=0.28)), (acacia, -0.50, 0.05, 2.20)), 165, (), (), WILD); [thorns(x, y, r, i) for i, (x, y, r) in enumerate(((0.45, -0.30, 0.22), (-0.10, -0.50, 0.16)))]; bones(0.10, -0.12, 0, 0.13, 5)
def wild_grain(front=False): wheat(front, (0x7a6a38, 0x8c7a44, 0x66592e), 0.86, 3300, 89, ears=(0x8a7448, 0x9a8354, 0x75603a), big=1.45)
def thorn_hedge(sides): hedge(sides, (0x474a28, 0x5f6236, 0x7c7a4c), (0x8a5f42, 0.030))
def rough_wall(sides): wall(sides, ((0x685f51, 0x73695a, 0x5c5447, 0x7d7362, 0x6e6455), (0x7d7362, 0x877c6a, 0x726855), (0x4c4437, 0x554c3e, 0x423b30)))


def rampart_arm(axis, way, reach):
    """Earth thrown up by digging, with tusks set along it that point at visitors."""
    L = (reach or LENGTH[axis] / 2) + 0.006; n, m = 40, 17; u = np.linspace(0, L, n); q = np.linspace(-1, 1, m); per = 2 * math.pi / LENGTH[axis]; U, Q = np.meshgrid(u, q); high = 0.47 + 0.025 * np.cos(2 * per * U) + 0.015 * np.cos(5 * per * U); Z = high * np.cos(Q * math.pi / 2) ** 0.62 - 0.02 + 0.010 * np.cos(9 * per * U) * np.sin(5 * Q); W = Q * (0.245 + 0.012 * np.cos(3 * per * U)); P = np.stack([U * way, W, Z], -1) if axis == 0 else np.stack([W, U * way, Z], -1); a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); C = blend(np.broadcast_to(np.array(hue(SOIL[0])), (*U.shape, 3)), hue(SOIL[1]), 0.5 + 0.4 * np.cos(6 * per * U + 4 * Q)); solid(P.reshape(-1, 3), np.stack([a, a + 1, a + n + 1, a + n], 1), tint_paint(0.95), tint=C.reshape(-1, 3)); step = LENGTH[axis] / 2 / (3 if axis == 0 else 4)
    for i in range(3 if axis == 0 else 4):
        t = (i + 0.5) * step
        if t + 0.04 > L: continue
        k = 1 if (i % 2) ^ (way > 0) else -1; p = lambda v, z, e=0.0: tuple(along(axis, (t + e) * way, v, z)); s_ = -1 if axis == 0 else k; tusk((p(0.05 * -s_, 0.30), p(0.10 * s_, 0.50, 0.01), p(0.22 * s_, 0.64, 0.0)), 0.044, i); boulder(p(-0.20 if axis == 0 else 0.20 * k, 0.05), (0.09, 0.09, 0.09), i, paint(ROCKS[i % 4], kind="ashlar", grain=0.2), 1.0)
    g = np.random.default_rng(3 + axis + way); c = int(260 * L); t, v = g.uniform(0, L, c), g.uniform(-0.75, 0.75, c); z = 0.46 * np.cos(v * math.pi / 2) ** 0.62 - 0.03; S = np.stack([t * way, v * 0.245], 1) if axis == 0 else np.stack([v * 0.245, t * way], 1); blades(np.column_stack([S, np.arange(c), g.uniform(0.5, 1.1, c), g.integers(3, size=c)]), WILD, 0.10, seed=5, base=z); grass_line(axis, 0, (L + 0.03) * way, 0.24, 150, 690 + 2 * axis + way)


def rampart_middle(sides):
    if not straight(sides) or not sides: [(boulder((x, 0, 0.20), (0.27, 0.27, 0.36), 7, paint(ROCKS[1], kind="ashlar", grain=0.25), 1.0), skull(x, -0.10, 0.44, 0.27, 1, 0, 8, horns=False)) for x in ((-0.42, 0.42) if not sides else (0,))]


# ---------------------------------------------------------------- what lies about

def marked_rocks(): rocks_group(ROCKS[:3], 117, rock=split_stone, at=((-0.12, 0.16, 0.44, (0.56, 0.46, 0.56)), (0.48, -0.06, 0.20, (0.28, 0.26, 0.27)), (-0.50, -0.26, 0.10, (0.18, 0.17, 0.16)), (0.14, -0.34, 0.07, (0.13, 0.12, 0.11)))); gouges(rocks_in()[0], (-0.14, 0.0, 0.62), 0.24, 4); gouges(rocks_in()[1], (0.48, -0.2, 0.26), 0.14, 3); thorns(0.60, -0.30, 0.12, 4)
def gouges(o, at, size, count):
    """Where claws went into a stone, or into something harder than that."""
    r = random.Random(count); carve(o, at, size, [[(-0.9 + 1.8 * i / (count - 1) + 0.22 * t + r.uniform(-0.03, 0.03), (0.95 - 0.25 * (i % 2)) * (1 - 2 * t)) for t in np.linspace(0, 1, 9)] for i in range(count)], (0x14110d, 0x8a806c), 0.027)


def great_ribs(seed=118):
    """Half a rib cage that nobody has moved. Everyone knows whose it is, and nobody says it aloud."""
    r = random.Random(seed)
    for i, (y, w, h, left, right) in enumerate(((0.72, 0.56, 1.50, 1.0, 0.70), (0.44, 0.62, 1.52, 0.86, 1.0), (0.16, 0.64, 1.38, 1.0, 0.90), (-0.12, 0.62, 1.18, 0.55, 1.0), (-0.38, 0.54, 0.94, 0.92, 0.50))):  # how much is left of each
        for k, l in ((-1, left), (1, right)):
            t = np.linspace(0, l, 9); P = [V((k * w * (1.0 + 0.16 * math.sin(math.pi * v) - 0.88 * v ** 3) + r.uniform(-0.012, 0.012), y - 0.10 * v + 0.05 * k, -0.06 + h * math.sin(v * 1.45) + r.uniform(-0.01, 0.01))) for v in t]; tube(P, [(0.092 * (1.15 - 0.66 * v) * (1 + 0.14 * math.sin(11 * v + i + k)), 0.058 * (1.15 - 0.62 * v)) for v in t], bone(i + k), seg=16, side=(0, 1, 0)); c = P[-1]
            if l < 1: [aim(lathe([(0.020, 0), (0.014, 0.03), (0, 0.05 + 0.03 * j)], bone(i), 6, raw=True), c + V((r.uniform(-0.03, 0.03), r.uniform(-0.02, 0.02), -0.01)), P[-1] - P[-2] + V((r.uniform(-0.01, 0.01), 0, 0))) for j in range(4)]; ball(c, (0.030, 0.026, 0.018), paint(0x2c2418))
        ball((0.02 * i, y + 0.02, 0.06), (0.105, 0.120, 0.085), bone(i)); aim(lathe([(0.045, 0), (0.030, 0.10), (0.012, 0.19), (0, 0.20)], bone(i + 1), 10, raw=True), (0.02 * i, y + 0.03, 0.11), (0.05, 0.35, 1))
    tube([V((0.10, -0.42, 0.04)), V((0.34, -0.50, 0.09)), V((0.60, -0.42, 0.05))], [(0.050, 0.030), (0.044, 0.028), (0.020, 0.014)], bone(1), seg=12, side=(0, 1, 0)); boulder((-0.52, -0.40, 0.05), (0.14, 0.13, 0.11), 2, paint(ROCKS[1], kind="ashlar", grain=0.2), 1.0); patch(1.3, 1.5, (*SOIL, 0x655236), seed, 1700, 0.032); grass_round(((-0.6, 0.0, 0.16), (0.6, 0.0, 0.16), (-0.5, -0.4, 0.16), (0, 0.1, 0.45)), seed, 0.13)


def old_skull(seed=119): skull(0.0, 0.34, -0.03, 0.86, 1, 18, 4); [boulder((x, y, 0.06), (r, r, r), i, paint(ROCKS[i], kind="ashlar", grain=0.2), 1.0) for i, (x, y, r) in enumerate(((-0.50, 0.16, 0.20), (0.52, 0.40, 0.18)))]; thorns(-0.56, -0.20, 0.13, 3); patch(1.2, 1.3, (*SOIL, 0x655236), seed, 1100, 0.032); grass_round(((0, 0.0, 0.42), (-0.5, 0.1, 0.2)), seed, 0.11)


def dinner(seed=1): bones(-0.28, 0.10, 0, 0.40, seed); bones(0.36, 0.12, 0, 0.30, 7); skull(0.48, 0.20, 0.08, 0.34, 1, -25, horns=False); skull(-0.44, 0.06, 0.12, 0.28, 2, 30); beam((-0.62, 0.42, 0), (-0.56, 0.42, 0.66), 0.045, stick(0)); beam((0.62, 0.44, 0), (0.58, 0.44, 0.66), 0.045, stick(1)); beam((-0.64, 0.42, 0.63), (0.66, 0.44, 0.63), 0.040, stick(2)); [pelt_strip(x, 0.40, 0.62, 0.20, 0.34, i) for i, x in enumerate((-0.30, 0.02, 0.32))]; grass_round(((-0.28, 0.0, 0.36), (0.36, 0.0, 0.3)), 131, 0.10)
def treasures(seed=2): twigs(-0.02, 0.10, 0, 0.62, 0.50, 0.18, seed, 420, 0.70, 0.015, False); hoard(-0.02, 0.10, 0.07, seed); hoard(0.10, 0.02, 0.07, 5); lathe([(0.05, 0), (0.05, 0.30), (0.07, 0.31), (0.07, 0.36), (0, 0.34)], brass(0.5), 20, (0.30, 0.20, 0.10), raw=True); grass_round(((-0.4, -0.15, 0.24), (0.3, -0.18, 0.26)), 132, 0.10)
def nursery(seed=3): twigs(0.0, 0.10, 0, 0.68, 0.56, 0.30, seed, 780, 0.62, 0.016); eggs(((-0.18, 0.14), (0.16, 0.18), (-0.02, -0.08), (0.24, -0.04)), 0.135, 0.07); [feather(x, y, z, 0.32, t, i) for i, (x, y, z, t) in enumerate(((-0.52, -0.22, 0.24, -110), (0.44, -0.30, 0.20, -60)))]; grass_round(((-0.4, -0.12, 0.3), (0.35, -0.12, 0.3), (0, -0.3, 0.25)), 133, 0.10)


def track(seed=1):
    cluster(60, 0.9, 1.0, seed, WILD, 0.08); m = paint(0x35291b, rough=1.0)
    for x, y, t in ((-0.09, -0.16, 10), (0.08, 0.16, -4)): q = math.radians(t + 90); [ball((x + d * math.cos(q + a), y + d * math.sin(q + a) * 1.3, 0.004), (r, r * 1.3, 0.006), m) for d, a, r in ((0, 0, 0.062), (0.092, -0.75, 0.026), (0.105, -0.25, 0.027), (0.105, 0.25, 0.027), (0.092, 0.75, 0.026), (0.142, -0.62, 0.009), (0.156, -0.21, 0.009), (0.156, 0.21, 0.009), (0.142, 0.62, 0.009))]
def lost_feather(seed=2): cluster(110, 0.7, 0.8, seed, WILD, 0.08); feather(-0.17, -0.06, 0.05, 0.38, 28, 0)
def eggshell(seed=3): cluster(100, 0.7, 0.8, seed, WILD, 0.08); m = paint(0x837a66, kind="skin", rough=0.55); o = lathe([(0.0, 0.0), (0.07, 0.014), (0.112, 0.07), (0.116, 0.12), (0.108, 0.12), (0.10, 0.07), (0, 0.016)], m, 26, wobble=lambda q, k: 1 + 0.05 * math.sin(7 * q) * k, raw=True); aim(o, (-0.05, 0.03, 0.02), (0.45, -0.25, 1)); many([(0.13, -0.08, 0.02), (0.19, 0.04, 0.02), (0.06, -0.16, 0.02)], (0.07, 0.055, 0.010), (0x837a66, 0x918873), turn=25, seed=2)
def gnawed(seed=4): cluster(90, 0.6, 0.7, seed, WILD, 0.08); bones(0, 0, 0, 0.11, seed); tube([V((-0.17, 0.02, 0.035)), V((0, 0.05, 0.04)), V((0.17, 0.10, 0.035))], [0.026, 0.018, 0.026], bone(1), seg=10); [ball((x, y, 0.038), 0.032, bone(1)) for x, y in ((-0.18, 0.045), (-0.19, 0.0), (0.18, 0.125), (0.19, 0.08))]
def dug(seed=5): g = np.random.default_rng(seed); n = 520; q, d = g.uniform(0, 6.283, n), np.abs(g.normal(0.15, 0.05, n)); many(np.column_stack([np.cos(q) * d, np.sin(q) * d * 1.3, 0.05 * np.exp(-((d - 0.15) / 0.05) ** 2) * g.random(n)]), 0.030, SOIL, turn=60, seed=seed, bevel=0.006); ball((0, 0.01, 0.006), (0.105, 0.13, 0.008), dark()); cluster(80, 0.9, 1.0, seed, WILD, 0.09)  # something small lived here until this morning


# ---------------------------------------------------------------- big things

def eyrie(seed=131):
    """The nest of the mother of all of them. She is out. She is not far."""
    p = plot(2, 2); patch(2.8, 4.6, (*SOIL, 0x655236), seed, 4200, 0.05, shape=lambda u, v: (u, v + p.mid)); [boulder((x, p.mid + v, 0.16), (r, r * 1.25, h), i, paint(ROCKS[i % 4], kind="ashlar", grain=0.25), 1.0) for i, (x, v, r, h) in enumerate(((-0.85, -1.25, 0.36, 0.42), (0.80, -1.35, 0.38, 0.46), (0.0, -1.55, 0.34, 0.36), (-1.02, 0.0, 0.32, 0.5), (1.02, 0.1, 0.32, 0.5), (-0.7, 1.45, 0.4, 0.6), (0.7, 1.5, 0.4, 0.6)))]; twigs(0, p.mid, 0.28, 1.28, 1.95, 0.62, seed, 3400, 0.62, 0.026); eggs([(x, p.mid + v) for x, v in ((-0.32, 0.30), (0.34, 0.42), (0.02, -0.38), (0.52, -0.42))], 0.30, 0.42); [feather(x, p.mid + v, z, l, t, i) for i, (x, v, z, l, t) in enumerate(((-0.95, -1.05, 0.86, 0.85, -125), (0.90, -1.15, 0.82, 0.75, -50), (0.15, -1.75, 0.62, 0.6, -95)))]; bones(-0.95, p.y0 + 0.42, 0, 0.26, 3); bones(0.90, p.y0 + 0.40, 0, 0.22, 4); ring_grass(p, seed, 130, 0.14)


def giant_skull(seed=132):
    """The head of the last of the great ones. Families have been raised in it."""
    p = plot(3, 2); patch(4.3, 4.6, (*SOIL, 0x655236), seed, 6200, 0.05, shape=lambda u, v: (u, v + p.mid)); skull(0.12, p.mid + 0.80, -0.10, 2.05, 1, 14, 3, horns=False); [tusk((V((0.12 + k * 0.62, p.mid + 1.10, 0.95)), V((0.12 + k * 1.15, p.mid + 1.20, 1.15)), V((0.10 + k * 1.52, p.mid + 0.75, 1.55)), V((0.10 + k * 1.42, p.mid + 0.25, 1.95))), 0.19, 2) for k in (-1, 1)]; [boulder((x, p.mid + v, 0.10), (r, r * 1.2, r * 1.1), i, paint(ROCKS[i % 4], kind="ashlar", grain=0.25), 1.0) for i, (x, v, r) in enumerate(((-1.62, 0.1, 0.34), (1.70, -0.3, 0.32), (-1.35, 1.4, 0.36), (1.45, 1.45, 0.36), (-1.72, -1.05, 0.24)))]; twigs(-1.18, p.y0 + 0.80, 0, 0.46, 0.50, 0.24, 5, 420, 0.62, 0.016); eggs(((-1.26, p.y0 + 0.82), (-1.06, p.y0 + 0.86)), 0.12, 0.06); thorns(1.25, p.y0 + 0.50, 0.24, 6); bones(0.95, p.y0 + 0.35, 0, 0.2, 6); ring_grass(p, seed, 140, 0.14)


def burrows(seed=133):
    """A town, seen from above by its enemies and from below by everyone else."""
    p = plot(3, 3); lift, inner = mound(SimpleNamespace(**{**vars(p), "x": p.x - 0.10, "deep": p.deep - 0.25, "mid": p.mid - 0.10}), 2.55, seed, (0x4f4722, 0x655a2e, 0x7d6f3e, 0x928452), SOIL[:2], None, slope=0.62, power=2.3, crest=0.50); g = random.Random(seed)
    for i, (x, v, r) in enumerate(((-0.95, -1.75, 0.36), (0.55, -2.05, 0.42), (1.25, -0.75, 0.32), (-0.20, -0.95, 0.34), (-1.30, 0.15, 0.30), (0.55, 0.45, 0.30))):
        y = p.mid + v; z = float(lift(np.array(x), np.array(y))); q = np.linspace(0, math.pi, 16); z -= 0.16; y -= 0.16; mesh([(x + r * math.cos(a), y - 0.16, z - 0.12 + r * 1.65 * math.sin(a) ** 0.8) for a in q], [tuple(range(16))], dark(), smooth=False); [tube([V((x + r * (1.06 + 0.07 * j) * math.cos(a) * (1 + 0.06 * math.sin(3 * a + j + i)), y - 0.13 - 0.03 * j - 0.10 * math.sin(a), z - 0.12 + r * (1.72 + 0.10 * j) * math.sin(a) * (1 + 0.07 * math.sin(4 * a + 2 * j + i)))) for a in np.linspace(-0.1 - 0.2 * (j % 2), 3.2 + 0.25 * ((j + i) % 2), 12)], [0.040 - 0.006 * j + 0.010 * math.sin(3 * a) for a in q[:12]], stick(i + j), seg=10, n=2) for j in range(3)]; many([(x + g.uniform(-r, r) * 1.2, y - 0.34 - g.uniform(0, 0.42), max(0.0, float(lift(np.array(x), np.array(y - 0.45)))) + 0.02) for _ in range(46)], [(g.uniform(0.04, 0.11),) * 3 for _ in range(46)], SOIL, turn=60, seed=i, bevel=0.012)
        if i % 2 == 0: [tusk(((x + k * r * 1.12, y - 0.20, z - 0.12), (x + k * r * 1.24, y - 0.28, z + r * 1.0), (x + k * r * 0.62, y - 0.32, z + r * 2.0)), 0.060, i) for k in (-1, 1)]
    [split_stone((x, p.mid + v, h * 0.35), (r, r, h), i, paint(ROCKS[i % 3], kind="ashlar", grain=0.25)) for i, (x, v, r, h) in enumerate(((-0.35, -2.55, 0.34, 0.40), (0.05, -2.75, 0.22, 0.22), (1.35, -1.75, 0.36, 0.46), (-1.55, -1.10, 0.34, 0.44), (0.15, 1.35, 0.42, 0.50)))]; scratched(-1.45, p.y1 - 0.75, 2.6, 4); thorns(1.50, p.y1 - 0.80, 0.26, 7); bones(1.55, p.y0 + 0.55, 0, 0.24, 8); skull(-1.62, p.y0 + 0.70, 0, 0.42, 1, 25); ring_grass(p, seed, 140, 0.14)


def burst_cage(seed=134):
    """A cage of the Ryole's best brass, tested at the academy. It held for one morning."""
    g, wood = brass(0.5), paint(0x5e5560, kind="leather", grain=0.8); x0, x1, y0, y1, z0, z1 = -0.85, 0.72, -0.18, 0.42, 0.22, 1.02; box((x1 - x0 + 0.16, y1 - y0 + 0.12, 0.09), ((x0 + x1) / 2, (y0 + y1) / 2, z0 - 0.05), wood, 0.016); [wheel((x, y, 0.21), 0.21, timber(0x5e5560), g, (0, 8, 0)) for x in (-0.55, 0.42) for y in (y0 - 0.10, y1 + 0.10)]; [beam((x0, y, z1), (x1 if y > 0 else 0.10, y, z1), 0.045, g) for y in (y0, y1)]; [beam((x, y, z0), (x, y, z1), 0.050, g) for x, y in ((x0, y0), (x0, y1), (x1, y1))]; beam((x0, y0, z1), (x0, y1, z1), 0.045, g); beam((x1, y1, z1), (x1 + 0.10, 0.10, z1 - 0.08), 0.045, g); n = 11
    for i in range(1, n): x = x0 + (x1 - x0) * i / n; tube([V((x, y1, z0)), V((x, y1, z1))], [0.016] * 2, g, seg=8, n=1); b = np.exp(-((x - 0.28) / 0.26) ** 2); s_ = 1 if x > 0.28 else -1; tube([V((x, y0, z0)), V((x + 0.20 * s_ * b, y0 - 0.30 * b, z0 + 0.36)), V((x + 0.26 * s_ * b, y0 - 0.46 * b, z1 - 0.22 * b))], [0.016] * 3, g, seg=8, n=5)
    [tube([V((x0, y0 + (y1 - y0) * i / 4, z0)), V((x0, y0 + (y1 - y0) * i / 4, z1))], [0.016] * 2, g, seg=8, n=1) for i in range(1, 4)]; place([beam((-0.26, 0, 0), (0.26, 0, 0), 0.04, g), beam((-0.26, 0.42, 0), (0.26, 0.42, 0), 0.04, g), *[beam((-0.26 + 0.104 * i, 0, 0), (-0.26 + 0.104 * i, 0.42, 0), 0.028, g) for i in range(6)]], (1.02, -0.62, 0.05), (6, 4, 24)); [feather(x, y, z, 0.34, t, i) for i, (x, y, z, t) in enumerate(((-0.30, 0.10, z0 + 0.02, 15), (0.10, -0.62, 0.03, -20)))]; pelt(-0.45, 0.12, z0 + 0.005, 0.24, 0.15, 3, 1); flask(-1.10, -0.42, 0, 0.09, 0); [claws(x, y0 - 0.075, 0.18, 0.55, count=3) for x in (-0.55, 0.0)]; grass_round(((-0.55, -0.3, 0.13), (0.42, -0.3, 0.13), (1.02, -0.5, 0.3), (-1.1, -0.44, 0.11)), seed, 0.10)


def bone_edge(i, x, y, turn, g, p):
    """Ribs, bent inwards over the edge, and long bones laid between them: somebody lives up here."""
    q = math.radians(turn - 90); o = V((math.cos(q), math.sin(q), 0)); t = V((-o.y, o.x, 0)); a = V((x, y, 0.05)); h = g.uniform(0.34, 0.48)
    tube([a, a + o * 0.10 + V((0, 0, h * 0.55)), a - o * 0.06 + V((0, 0, h))], [0.050, 0.044, 0.010], bone(i), seg=10, n=4) if i % 2 else tube([a - t * 0.21, a - t * 0.15, a + t * 0.15, a + t * 0.21], [0.066, 0.036, 0.036, 0.066], bone(i + 1), seg=10, n=3)
KNOLL = dict(edge=bone_edge, step=0.27, rock=split_stone, turf=(0x837645, 0x9c8d58, 0xb2a26c, 0xc0b07c), soil_=(0x4a3a24, 0x625036), stone=ROCKS[:3])
pile = lambda *a, **k: crags(*a, rock=split_stone, hexes=ROCKS, moss=WILD, **k)
OLD_ = dict(greens=(0x3d4322, 0x575b30, 0x757444), bark=0x5f4c36, ground=(0x3f3220, 0x50412a, 0x5a5230, 0x6a5a34))
BIG = {"rocks-2x1": lambda: pile(2, 1, 1.0, 151, peaks=((0.35, 0.2, 1.0), (-0.5, 0.1, 0.8))), "rocks-2x2": lambda: pile(2, 2, 1.5, 153, peaks=((-0.15, 0.35, 1.0), (0.55, 0.05, 0.72))), "rocks-2x2b": eyrie, "rocks-3x2": lambda: pile(3, 2, 1.65, 155, peaks=((-0.30, 0.30, 1.0), (0.55, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": giant_skull, "rocks-3x3": lambda: pile(3, 3, 1.95, 158, peaks=((0.10, 0.35, 1.0), (-0.60, 0.05, 0.62), (0.60, -0.25, 0.55))), "rocks-3x3b": burrows,
       **trees_of("great-tree", 2, 2, seed=124, **OLD_), **trees_of("great-tree", 3, 3, seed=129, **OLD_), **hills(151, **KNOLL), "crates-2x1": burst_cage}
GROUNDS = {"plain": savanna, "road": trodden, "water": muddy_river, "ford": crossing, "marsh": wallows, "forest": scrub_floor, "hill": warren}
THINGS = {**set_of_houses(Den, NestTower), **set_of_houses(Nest, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": marked_rocks, "rocks-2": great_ribs, "rocks-3": old_skull, "crates": dinner, "crates-2": treasures, "crates-3": nursery, "crops": wild_grain, "crops-front": lambda: wild_grain(True), "rubble": lambda: rubble(0x6b6255, 0x5a4933, (0x54432b, 0x857b66, 0x68563d)),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", rough_wall), ("low-wall", lambda n: pieces(n, rampart_arm, rampart_middle)), ("hedge", thorn_hedge)) for n in range(16)},
          "detail-1": track, "detail-2": lost_feather, "detail-3": eggshell, "detail-4": gnawed, "detail-5": dug, "detail-6": lambda: thorns(0, 0.02, 0.13, 8), "detail-7": lambda: pebbles(ROCKS, 118), "detail-8": lambda: puddle((0x4a4230, 0x655a42), (0x4a3a24, 0x5d4a2f, 0x3a2c1b), 119)}
