"""The land of the gnawers: old brick ruins with shacks nailed onto them, junk in heaps, weeds as high as trees, and pipes that drip."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from types import SimpleNamespace
import clay
from kit import *
import earth
from earth import *
from plants import *
from walls import *
from clutter import *
from homes import *  # last: its LOW is that of a house
from big import plot, broad_hill, hills, trees_of, ring_grass, mound
from land_dwarves import grown, colour, tone, ring_of_stones

WEEDS = (0x454a2c, 0x565b35, 0x6a6a42)
BRICK, SOOTY, CAPS_ = (0x5e4236, 0x684a3c, 0x523a31, 0x6f5444, 0x5a4a40), (0x4a3d36, 0x54463d, 0x40352f), (0x75695a, 0x7f7363, 0x6b6052)
PLANKS, TIN, RUST, RAG = (0x62584a, 0x6e6353, 0x544b3f, 0x776a55, 0x5c4c3a), (0x565a5a, 0x616462, 0x4c5050), (0x65452f, 0x744f34, 0x553a2a), (0x5a5148, 0x6b4a40, 0x4b5552)
GLASS = (0x3d5a44, 0x5b4a2c, 0x54686a)
def tin(k=0): return paint(TIN[k % 3], metal=True, rough=0.55)
def rust(k=0): return paint(RUST[k % 3], metal=True, rough=0.75)
def planks_(): return [paint(h, kind="leather", grain=0.9) for h in PLANKS]


# ---------------------------------------------------------------- ground

def litter(count, seed, long, hexes, where=None, z=0.030, thick=0.005):
    """Straw, sticks and strings lying about."""
    S = scatter(count, seed, where); n = S[:, 2].astype(int); a = np.random.default_rng(seed + 1).uniform(0, 3.14, count)[n]; P = np.stack([(S[:, 0] / MANY - 0.5) * MANY * TILE, (S[:, 1] / MANY - 0.5) * MANY * DEPTH, z + 0.015 * (n % 7) / 7], 1); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * long / 2
    for i, h in enumerate(hexes): k = n % len(hexes) == i; strands_object(P[k][:, None] + d[k][:, None] * np.array((-1, 0, 1))[None, :, None], hair_paint(h), thick)


def yard():
    """Trodden earth with old brick coming through, damp straw in drifts, and what nobody picked up again."""
    at, edge = slabs(52, 0.17, 231); old = np.clip(1.6 * waves(232, 0.8, 2.6) - 1.0, 0, 1) * np.clip(edge / 0.012, 0, 1); h = 0.020 * waves(233, 0.6) + 0.012 * old
    C = colour(0x3a3329, 0x494033, 0.5 + 0.4 * waves(234, 0.35)); C = blend(C, colour(0x523c32, 0x5d463a, 0.5 + 0.4 * waves(235, 0.2)) * tone(at, 5, 0.12), 0.75 * old); land(h, C, tint_paint(0.95)); straw = grown(236, 0.8, 0.9, 0.2)
    litter(9000, 237, 0.10, (0x6e6040, 0x7a6b48, 0x5f5338), straw, thick=0.0045); lawn(15000, 238, WEEDS, grown(239, 0.7, 0.9, 0.5), 0.075, height=h); stones(420, 240, 0.017, BRICK, height=h); flats(120, 241, 0.024, (0x7a7564, 0x6b6a60, 0x5a4a3c, 0x59655a), None, 0.022, 5, 0, 0.3)


def boardwalk():
    """Planks from everywhere, laid over broken cobbles. Some are missing."""
    at, edge = slabs(36, 1.05, 243); r = np.random.default_rng(244); gone = (r.random(at.max() + 1) < 0.10)[at]; plank = np.clip((edge - 0.010) / 0.010, 0, 1) * ~gone; cob, rim = cells(576, 245, 0.01); stone = np.clip((rim - 0.008) / 0.02, 0, 1); g = (np.arange(GRID) + 0.5) / GRID; lines = waves(246, 0.05); lines = np.repeat(lines[:, ::9], 9, 1)[:, :GRID]
    C = blend(np.tile(hue(0x2b261f), (GRID, GRID, 1)), colour(0x55524a, 0x625e54, 0.5 + 0.3 * waves(247, 0.3)) * tone(cob, 6, 0.12), stone); wood = np.array([hue(h) for h in (0x675c4a, 0x6d6250, 0x61574a, 0x73674f)])[r.integers(4, size=at.max() + 1)[at]] * (1 + 0.05 * lines)[..., None] * (1 + 0.06 * waves(248, 0.5))[..., None]; C = blend(C, np.clip(wood, 0, 1), plank); land(0.012 * stone * (1 - plank) + 0.034 * plank, C, tint_paint(0.92)); x, n = r.uniform(0, 1, 500), 500
    stones(260, 249, 0.007, (0x3a3734, 0x4a3a30), plank, height=0.034 * plank); lawn(1500, 250, WEEDS, np.clip(1 - 2 * plank, 0, 1), 0.07)


def scum(seed): return np.clip(1.5 * waves(seed, 0.55, 2.8) - 0.9, 0, 1) * np.clip(0.75 + 0.3 * waves(seed + 1, 0.08), 0, 1)
def sewage():
    """Slow, green-brown and best not looked at: scum in rafts, bottles, and boards on their way somewhere."""
    h, crest = ripples(42); s = scum(251); C = colour(0x1d2413, 0x2a3319, 0.5 + 0.3 * waves(253, 1.1, 2.6)); C = blend(C, hue(0x4f5a30), 0.42 * crest ** 1.5); C = blend(C, colour(0x3f4a22, 0x545c2e, 0.5 + 0.4 * waves(254, 0.12)), 0.8 * s); land(0.005 * h + 0.004 * s, C, liquid(0.17)); flats(420, 255, 0.012, (0x6a7040, 0x78794c, 0x5b6336), np.clip(s, 0, 1), 0.012, 10, 0, 0.05)
    S = scatter(26, 256); r = np.random.default_rng(257); kind = r.integers(3, size=26); a = r.uniform(0, 180, 26); [bottle(((x / MANY - 0.5) * MANY * TILE, (y / MANY - 0.5) * MANY * DEPTH, 0.012), int(n), 82, a[int(n)]) if kind[int(n)] else box((0.24, 0.045, 0.02), ((x / MANY - 0.5) * MANY * TILE, (y / MANY - 0.5) * MANY * DEPTH, 0.014), paint(PLANKS[int(n) % 5], kind="leather", grain=0.8), 0.004, (0, 0, a[int(n)])) for x, y, n in S if -0.2 < x < MANY + 0.2 and -0.2 < y < MANY + 0.2]


def shallow(): ford(0x2a3318, (0x4a4530, 0x5e553a, 0x4d392f), 0x6a7446, (0x5e4236, 0x5b574a, 0x6a5648)); stones(300, 259, 0.030, BRICK, sink=0.35)
def ooze():
    marsh((0x2d291d, 0x413a28), (0x29331a, 0x3a4523), (0x4c5230, 0x5c6038, 0x6c6c44), (0x66623e, 0x77704a, 0x57522f), 15000); S = scatter(260, 261, np.clip(-1.2 * waves(61, 0.75), 0, 1)); r = np.random.default_rng(262).uniform(0.010, 0.034, 260); m = paint(0x5f6b34, rough=0.25); [ball(((x / MANY - 0.5) * MANY * TILE, (y / MANY - 0.5) * MANY * DEPTH, -0.010), (r[int(n)], r[int(n)], r[int(n)] * 0.6), m) for x, y, n in S if -0.1 < x < MANY + 0.1 and -0.1 < y < MANY + 0.1]
def undergrowth(): forest_floor((0x2c261c, 0x3d3527), (0x3b4426, 0x495230, 0x59603a), (0x544a34, 0x625238, 0x453c2b, 0x4c4a2e), 9000, 48000); stones(260, 263, 0.018, BRICK); litter(2600, 264, 0.09, (0x6a5c3e, 0x5a4e36))
def tip(): highland((0x3e3629, 0x4e4434), (0x4f5432, 0x5f623c, 0x706f48), (0x5e4236, 0x6a5648, 0x5b574a)); litter(3000, 265, 0.10, (0x6e6040, 0x7a6b48))


# ---------------------------------------------------------------- things they kept

def bottle(at, i, lean=0, turn=0): o = lathe([(0.0, 0.0), (0.030, 0.002), (0.032, 0.09), (0.013, 0.125), (0.012, 0.165), (0.016, 0.168), (0.0, 0.170)], paint(GLASS[i % 3], rough=0.12), 18, raw=True); return place(o, at, (lean, 0, turn))
def lid(at, r, turn=(0, 0, 0), k=0): return place([lathe([(0.0, 0.035), (r * 0.6, 0.030), (r * 0.9, 0.014), (r, 0.006), (r, 0.0), (r * 0.9, 0.0), (0, 0.02)], tin(k) if k % 3 else rust(k), 28, raw=True), ball((0, 0, 0.046), (0.016, 0.016, 0.014), paint(0x2a2420))], at, turn)
def pot(at, r, turn=(0, 0, 0), k=0): m = rust(k) if k % 2 else paint(0x2d2b2a, metal=True, rough=0.6); return place([lathe([(0.0, 0.0), (r * 0.75, 0.01), (r, r * 0.45), (r * 0.97, r * 1.15), (r * 1.08, r * 1.2), (r * 0.94, r * 1.18), (r * 0.9, r * 0.5), (0, r * 0.12)], m, 32, raw=True), tube([V((-r, 0, r)), V((0, 0, r * 2.0)), V((r, 0, r))], [0.007] * 3, m, seg=6)], at, turn)
def candle(x, y, z, high=0.08, r=0.016): tube([V((x, y, z)), V((x, y, z + high))], [r, r * 0.9], paint(0xa89c78), seg=10, n=1); lathe([(0.0, 0.010), (r * 1.7, 0.006), (r * 2.3, 0.0)], paint(0xa89c78), 14, (x, y, z), raw=True); ball((x, y, z + high + 0.018), (0.008, 0.008, 0.018), paint(0xe89a3a, glow=2.0))
def pipe(line, r, k=0, flange=True):
    """Riveted sewer pipe, open at its end."""
    m = rust(k); n = len(line); o = tube([V(p) for p in line], [r] * n, m, seg=28, round_ends=False); a, b = V(line[-2]), V(line[-1]); d = (b - a).normalized()
    for t in ((0.06, 0.95) if flange else (0.95,)): i = min(n - 2, int(t * (n - 1))); p = V(line[i]).lerp(V(line[i + 1]), t * (n - 1) - i); e = (V(line[i + 1]) - V(line[i])).normalized(); aim(lathe([(r * 0.9, -0.03), (r * 1.22, -0.03), (r * 1.22, 0.03), (r * 0.9, 0.03)], rust(k + 1), 28, raw=True), p, e)
    aim(lathe([(r * 0.90, 0.004), (r * 0.5, 0.005), (0, 0.006)], paint(0x0d0c08, rough=1.0), 28, raw=True), b + d * 0.004, d); return o


def boot(at, size=1.0, turn=0): m = paint(0x3e2f24, kind="leather"); s = size; return place([tube([V((0, 0.02, 0.05)), V((0, 0.02, 0.16)), V((0.004, 0.02, 0.25))], [0.050, 0.048, 0.056], m, seg=18), ball((0, -0.075, 0.035), (0.046, 0.095, 0.040), m), box((0.095, 0.24, 0.018), (0, -0.045, 0.006), paint(0x211a15), 0.008), lathe([(0.050, 0.245), (0.040, 0.25), (0, 0.18)], paint(0x120e0b), 18, (0.004, 0.02, 0), raw=True)], at, (0, 0, turn))


def junk(spots, seed, big=1.0, dust=(0x3a3329, 0x4a4034, 0x54402f)):
    """Things in a heap. `spots` gives x, y, height and how steep it lies there."""
    r = random.Random(seed); wood, iron = planks_(), rust(1)
    for i, (x, y, z) in enumerate(spots):
        s = big * r.uniform(0.8, 1.2); t = (r.uniform(-38, 38), r.uniform(-30, 30), r.uniform(0, 360)); at = (x, y, z)
        match i % 13:
            case 0 | 5 | 9: box((0.42 * s, 0.075, 0.022), at, wood[r.randrange(5)], 0.004, t)
            case 1: lid(at, 0.10 * s, t, i)
            case 2 | 7: box((0.13, 0.07, 0.055), at, paint(BRICK[r.randrange(5)], kind="ashlar"), 0.008, t)
            case 3: pot(at, 0.075 * s, t, i)
            case 4: wheel(V(at) + V((0, 0, 0.03)), 0.14 * s, wood[1], iron, (70 + t[0] * 0.5, t[1] * 0.5, t[2] * 0.2))
            case 6: bottle(at, i, 60 + t[0], t[2])
            case 8: box((0.24 * s, 0.20 * s, 0.006), at, tin(i) if i % 2 else rust(i), 0.002, t)
            case 10: barrel(x, y, 0.085 * s, wood[r.randrange(5)], iron, z, tip=t[2])
            case 11: place(tube([V((0, 0, -0.17)), V((0, 0, 0.17))], [0.034, 0.034], rust(i), seg=16, n=1), at, (80 + t[0], 0, t[2]))
            case 12: box((0.20 * s, 0.17 * s, 0.17 * s), at, wood[r.randrange(5)], 0.012, t)


def heap(p, high, seed, count, power=2.2, peaks=((0.0, 0.2, 1.0),), base=(0x2c271f, 0x3d352a)):
    """A hill of junk that fills a patch: earth inside, things all over it."""
    round_ = lambda x, y: np.clip((1 - (np.abs(x / p.x) ** 2.5 + np.abs((y - p.mid) / p.deep) ** 2.5) ** 0.4 * (1.02 + 0.07 * np.sin(3 * np.arctan2((y - p.mid) / p.deep, x / p.x) + seed) + 0.05 * np.sin(7 * np.arctan2((y - p.mid) / p.deep, x / p.x) + 2 * seed))) / 0.30, 0, 1) ** 0.7
    lift = lambda x, y: round_(x, y) * high * np.max([h * np.clip(1 - np.abs((x / p.x - a) / (1.05 - abs(a) * 0.4)) ** power - np.abs(((y - p.mid) / p.deep - b) / (1.10 - abs(b) * 0.4)) ** power, 0, 1) ** 0.75 for a, b, h in peaks], 0)
    X, Y = np.meshgrid(np.linspace(-p.x, p.x, 90), np.linspace(p.y0, p.y1, 90)); Z = lift(X, Y) - 0.04 + 0.02 * np.sin(9 * X) * np.sin(7 * Y); a = (np.arange(89)[:, None] * 90 + np.arange(89)).ravel(); solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a + 1, a + 91, a + 90], 1), tint_paint(0.95), tint=blend(np.tile(hue(base[0]), (90, 90, 1)), hue(base[1]), 0.5 + 0.5 * np.sin(13 * X + 4 * Y) * np.sin(11 * Y)).reshape(-1, 3))
    rnd = np.random.default_rng(seed); x, y = rnd.uniform(-p.x + 0.12, p.x - 0.12, count * 3), rnd.uniform(p.y0 + 0.12, p.y1 - 0.12, count * 3); z = lift(x, y); k = np.flatnonzero(z > 0.03)[:count]; junk(np.column_stack([x, y, z + 0.02])[k], seed); m = 60 * count; x, y = rnd.uniform(-p.x, p.x, m), rnd.uniform(p.y0, p.y1, m); z = lift(x, y); k = z > 0.01; many(np.column_stack([x, y, z - 0.02])[k], rnd.uniform(0.02, 0.07, (m, 3))[k] * (1.6, 1, 0.5), (*BRICK, *PLANKS, *SOOTY, 0x4e5154, 0x69482f), turn=35, seed=seed, bevel=0.004)
    g = np.random.default_rng(seed + 1); n = 500 * p.W * p.H; x, y = g.uniform(-p.x, p.x, n), g.uniform(p.y0, p.y1, n); k = (np.sin(3 * x + seed) + np.sin(2.3 * y) > 0.75) & (lift(x, y) > 0.03); x, y = x[k], y[k]; blades(np.stack([x, y, np.arange(len(x)), g.uniform(0.5, 1.4, len(x)), g.integers(3, size=len(x))], 1), WEEDS, 0.14, seed=seed, base=lift(x, y)); return lift


# ---------------------------------------------------------------- how they build

def sheets(r, k, w, count, seed, size=(0.42, 0.52)):
    """Corrugated tin nailed over the holes in a roof: narrow ribs side by side."""
    rnd = np.random.default_rng(seed); B = k.basis(); at, col = [], []; long = math.hypot(k.run, k.rise)
    for j in range(count):
        wide, high = min(size[0] * rnd.uniform(0.7, 1.4), k.length - 0.12), min(size[1] * rnd.uniform(0.7, 1.3), 0.9 * long); u0, t0 = rnd.uniform(wide / 2 + 0.04, k.length - wide / 2 - 0.04), rnd.uniform(high / 2 / long + 0.02, 0.98 - high / 2 / long); n = round(wide / 0.045); u = u0 + ((np.arange(n) + 0.5) / n - 0.5) * wide; edge = np.array([(u[0], t0 - high / 2 / long), (u[-1], t0 - high / 2 / long), (u[0], t0 + high / 2 / long), (u[-1], t0 + high / 2 / long)])
        if not r.spots(k, w, edge[:, 0], edge[:, 1]).all(): continue
        P = k.at(u, 0 * u + t0); hexes = (0x4b4e4d, 0x565957) if rnd.random() < 0.5 else (0x65452f, 0x5a4a3c); many(np.column_stack([P, r.z + 0 * u + t0 * k.rise + 0.030 + 0.007 * (np.arange(n) % 2) + 0.004 * j]), (0.047, high, 0.010), hexes, basis=B, seed=j, rough=0.5, bevel=0.004)


class Shack(Timbered):
    """Nailed together from wreckage: no two boards of one length, tin over the holes, and a stovepipe that leans."""
    wreck = (*PLANKS, *RUST[:2]), (0.16, 0.44, 0.024), "leather"
    door_at, panes = (0, 1, 2), ((-0.6, 0.9), (0.3,))
    stone, wood = SOOTY, 0x4d4236; FLOOR, UPPER = (0x5f5444, 0x6b5f4d, 0x544a3c, 0x74664f), (0x6b6151, 0x5e5547, 0x776b58); edge = (0x2c241d, 0x39302a); high_foot = 0.08

    def setup(s): super().setup(); s.woods, s.wall = (0x4d4236, 0x5a4d3d, 0x40372e), paint(0x4f473c, kind="leather", grain=0.9)

    def front(s, f, z, high, cut):
        rnd = np.random.default_rng(s.seed + 7 * f); low = 0.0 if f == 0 else -0.05
        for a, b in s.runs(f, 0.27):
            box((b - a, WALL - 0.04, high), ((a + b) / 2, s.front_y + 0.02, z + high / 2), paint(0x1f1a15), 0); w = rnd.uniform(0.7, 1.35, max(2, round((b - a) / 0.135))); e = a + np.append(0, np.cumsum(w)) / w.sum() * (b - a); n = len(w); tall = high - low + (0 if cut else 0.02) - rnd.uniform(0, 0.05, n) * (not cut); wooden([((e[i] + e[i + 1]) / 2, s.front_y - 0.030 - 0.012 * (i % 2) - 0.006 * (rnd.random() < 0.3), z + low + tall[i] / 2) for i in range(n)], [(e[i + 1] - e[i] - 0.008, 0.026, tall[i]) for i in range(n)], PLANKS, turn=0.0 if cut else 1.1, seed=s.seed + f, bevel=0.005)
        wooden([(x, s.y0 + 0.03, z + high / 2) for x in s.posts(f)], (0.075, 0.075, high), s.woods, turn=0.0 if cut else 1.3, seed=s.seed + 3 + f)
        if cut: return
        if f: wooden([((i + 0.5) / (4 * s.W) * 2 * s.x1 - s.x1, s.y0 - 0.005, z - 0.075) for i in range(4 * s.W)], (0.07, 0.10, 0.07), s.woods, turn=2.5, seed=5); wooden([(0, s.y0 + 0.012, z - 0.005)], (2 * s.x1 + 0.03, 0.09, 0.07), s.woods)
        spots = s.bays(f); [s.hole(x, z + 0.62 + 0.03 * math.sin(5 * x), i + 2 * f + s.W) for i, x in enumerate(spots)]
        for i in range(2 * s.W):  # what was nailed on later
            x = s.x0 + 0.2 + rnd.random() * (2 * s.x1 - 0.4); h = rnd.uniform(0.18, 0.36)
            if min([abs(x - q) for q in spots] + [9]) < 0.26 or f == 0 and abs(x - s.door) < 0.48: continue
            if i % 2: n = 6; many([(x + (j - 2.5) * 0.045, s.y0 - 0.045 - 0.006 * (j % 2), z + h) for j in range(n)], (0.047, 0.010, 0.34), RUST[:2] if i % 4 == 1 else TIN[:2], seed=i, rough=0.5, bevel=0.004)
            else: wooden([(x, s.y0 - 0.055, z + h + 0.09 * j) for j in range(3)], (0.40, 0.020, 0.075), PLANKS, turn=(0, rnd.uniform(-9, 9), 0), seed=i + s.seed)
        if f == 0: s.doorway(z)
        elif s.W > 1: line = [V((s.x0 + 0.1, s.y0 - 0.09, z + 0.36)), V((0.0, s.y0 - 0.12, z + 0.26)), V((s.x1 - 0.1, s.y0 - 0.09, z + 0.37))]  # washing, stolen

    def hole(s, x, z, k):
        """A window made of whatever had a hole in it."""
        y = s.y0 - 0.02; lit = k % 3 == 0; pane = paint(0x7a5424, glow=0.45) if lit else paint(0x171614, rough=0.4)
        if k % 4 in (0, 3): box((0.27, 0.05, 0.27), (x, y, z), pane, 0, (0, 4, 0)); wooden([(x - 0.16, y - 0.02, z), (x + 0.16, y - 0.02, z), (x, y - 0.024, z + 0.16), (x, y - 0.024, z - 0.16), (x, y - 0.012, z)], [(0.05, 0.05, 0.38), (0.055, 0.05, 0.36), (0.40, 0.05, 0.05), (0.42, 0.06, 0.05), (0.022, 0.04, 0.30)], PLANKS[2:], turn=(0, 4, 0), seed=k)
        elif k % 4 == 1: place([lathe([(0, 0.0), (0.150, 0.0)], pane, 28, raw=True), lathe([(0.145, -0.01), (0.145, 0.045), (0.185, 0.045), (0.190, -0.01)], rust(k), 28, raw=True), box((0.30, 0.018, 0.02), (0, 0, 0.02), rust(1), 0), box((0.018, 0.30, 0.02), (0, 0, 0.02), rust(1), 0)], (x, y - 0.012, z), (90, 0, 0))
        else: box((0.30, 0.05, 0.30), (x, y, z), pane, 0); wooden([(x, y - 0.032, z + a) for a in (-0.10, 0.02, 0.12)], (0.44, 0.022, 0.062), PLANKS, turn=8, seed=k)

    def doorway(s, z):
        x, y = s.door, s.y0; box((0.54, 0.03, 1.02), (x, y + 0.055, z + 0.50), paint(0x17130f), 0); wooden([(x + (i - 1.5) * 0.120, y + 0.022, z + 0.455 + 0.012 * (i % 2)) for i in range(4)], (0.114, 0.03, 0.90), (0x5a4c3a, 0x66573f, 0x4f4334, 0x4f5a55), turn=0.8, seed=2); wooden([(x, y - 0.002, z + 0.22), (x, y - 0.002, z + 0.72), (x, y - 0.002, z + 0.47)], [(0.46, 0.024, 0.065), (0.46, 0.024, 0.065), (0.62, 0.022, 0.060)], PLANKS, turn=[(0, 2, 0), (0, -2, 0), (0, 48, 0)], seed=4); wooden([(x - 0.29, y - 0.01, z + 0.48), (x + 0.29, y - 0.01, z + 0.48), (x, y - 0.02, z + 0.99)], [(0.075, 0.09, 1.0), (0.070, 0.09, 1.02), (0.74, 0.10, 0.085)], s.woods, turn=[(0, -2, 0), (0, 1.5, 0), (0, 3, 0)], seed=6)
        lid((x + 0.02, y - 0.02, z + 0.80), 0.075, (90, 0, 0), 4); s.step(); candle(s.door + 0.36, y - 0.08, 0.02, 0.07)

    def step(s): wooden([(s.door, s.y0 - 0.03, 0.03)], (0.62, 0.17, 0.05), PLANKS, turn=1.0)

    def sides(s, z, f):
        for k in (-1, 1): box((WALL - 0.05, s.y1 - s.y0 - 0.12, LOW - 0.01), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), s.wall, 0); n = round((s.y1 - s.y0) / 0.24); y = s.y0 + (np.arange(n) + 0.5) / n * (s.y1 - s.y0); wooden([(k * (s.x1 - WALL + 0.018), v, z + LOW / 2) for v in y], (0.03, 0.232, LOW), PLANKS, seed=5 + k, bevel=0.005)

    def back(s, z, f):
        y = s.y1 - WALL; box((2 * s.x1, WALL - 0.02, BACK_LOW), (0, s.back_y + 0.01, z + BACK_LOW / 2), paint(0x1f1a15), 0); n = round(2 * s.x1 / 0.15); wooden([(s.x0 + (i + 0.5) * 2 * s.x1 / n, y - 0.008 - 0.01 * (i % 2), z + BACK_LOW / 2) for i in range(n)], (2 * s.x1 / n - 0.006, 0.03, BACK_LOW), (0x7a6d59, 0x6c604f, 0x857760, 0x615646), turn=0.5, seed=s.seed, bevel=0.005); wooden([(x, y - 0.03, z + BACK_LOW / 2) for x in s.posts(1)], (0.07, 0.06, BACK_LOW), s.woods); [window(x, z + 0.50, 0.25, 0.28, s.beam, y - 0.01, day=True) for x in s.bays(f, True)]

    def inside(s, z, f):
        from land_humans import hay
        y, wood = s.y1 - WALL, PLANKS; r = random.Random(s.seed + f)
        for i, x in enumerate(s.tiles):
            what = ("stove", "table", "loot")[(i + s.W - 1) % 3] if f == 0 else ("nest", "loot", "nest")[i % 3]
            if what == "stove": pot((x - 0.05, y - 0.22, z + 0.10), 0.165, k=0); [box((0.10, 0.09, 0.10), (x - 0.05 + a, y - 0.22 + b, z + 0.05), paint(BRICK[1], kind="ashlar"), 0.01) for a in (-0.11, 0.11) for b in (-0.08, 0.10)]; ball((x - 0.05, y - 0.22, z + 0.245), (0.140, 0.140, 0.012), paint(0x59602c, rough=0.4)); ball((x - 0.05, y - 0.24, z + 0.02), (0.07, 0.07, 0.03), paint(0xd8661c, glow=1.6)); pipe([(x + 0.18, y - 0.07, z), (x + 0.18, y - 0.07, z + BACK_LOW)], 0.05, 1, False); [lid((x + 0.42 + 0.2 * j, y - 0.05, z + 0.52), 0.08, (90, 0, 0), j) for j in range(2)]
            elif what == "table": box((0.30, 0.30, 0.24), (x, y - 0.26, z + 0.12), paint(wood[4], kind="leather", grain=0.8), 0.012); wooden([(x, y - 0.26, z + 0.255)], (0.62, 0.42, 0.03), wood, turn=0); bottle((x - 0.18, y - 0.20, z + 0.27), 0); lid((x + 0.05, y - 0.30, z + 0.27), 0.07, k=1); candle(x + 0.20, y - 0.20, z + 0.27, 0.06); [barrel(x + a, y - 0.62, 0.075, planks_()[j], rust(), z) for j, a in enumerate((-0.18, 0.20))]
            elif what == "nest": hay((x, y - 0.36), 600, (0.38, 0.30, 0.10), 5 + i, (0x7a6b48, 0x6b5c3c, 0x887850), z); patch_rag(x + 0.02, y - 0.38, z + 0.10, 0.42, 0.40, RAG[(i + f) % 3], i)
            else: junk([(x + r.uniform(-0.36, 0.40), y - r.uniform(0.10, 0.38), z + r.uniform(0.05, 0.20)) for _ in range(12)], s.seed + i, 0.8)
        s.rugs(z, f); s.way(z, f)
        for k, side in s.along(f): barrel(side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05, 0.085, planks_()[int(9 * k) % 5], rust(), z); candle(side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05, z + 0.20, 0.05)

    def rugs(s, z, f):
        """Everybody gave a patch. Nobody was asked."""
        a = 0.17; w, d = min(1.25 * s.x1, 1.9), 0.50 + 0.22 * s.H; t = 0.12 * math.sin(s.seed + 2 * f)
        def draw(u, v): p, q = u * math.cos(t) + v * math.sin(t) + 0.02 * np.sin(5 * v), v * math.cos(t) - u * math.sin(t) + 0.02 * np.sin(6 * u); i, j = np.floor(p / a + 40), np.floor(q / a + 40); x, y = (p / a) % 1, (q / a) % 1; far = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); k = chance(i, j, s.seed + f); C = shades((0x5f4238, 0x6d644f, 0x454a46, 0x74593a, 0x4c5540, 0x5a4a5a, 0x82775c), k); C = C * np.where((np.floor(4 * chance(j, i, 5)) == 0) & (np.sin(p * 90) > 0), 0.80, 1.0)[..., None]; stitch = (far < 0.10) & (far > 0.05) & (np.sin((p + q) * 150) > 0.1); C = np.where(stitch[..., None], hue(0x9a8f74), np.where((far < 0.03)[..., None], hue(0x2c2620), C)); return C * np.random.default_rng(s.seed).uniform(0.92, 1.06, u.shape)[..., None], 0.008 + 0.006 * np.sin(5 * p + 4 * q), (np.abs((i - 39.5) * a) < w / 2) & (np.abs((j - 39.5) * a) < d / 2) & ((k > 0.10) | (np.abs((i - 39.5) * a) < w / 2 - a) & (np.abs((j - 39.5) * a) < d / 2 - a))
        s.laid(z, f, w * 1.15 + 0.3, d * 1.3 + 0.3, draw, step=0.010)

    def closed(s, F):
        """Nothing here was ever plumb: the whole house leans, and its roofs sag between what holds them up."""
        before = set(bpy.context.scene.objects); super().closed(F); new = [o for o in bpy.context.scene.objects if o not in before and o.type == "MESH"]; bpy.context.view_layer.update(); top = level(F); way = 1 if s.seed % 2 else -1
        for o in new:
            n = len(o.data.vertices); P = np.empty(3 * n, np.float32); o.data.vertices.foreach_get("co", P); M = np.array(o.matrix_world); P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; x, y, z = P.T; h = np.clip((z - 0.25) / (top + 0.3), 0, 1.4); up = np.clip((z - top + 0.25) / 0.5, 0, 1); along = (y - s.y0) / (s.y1 - s.y0)
            P = np.stack([x + way * (0.065 * h ** 1.4 + 0.030 * np.sin(2.6 * z + s.seed) * h) + 0.085 * up * np.sin(1.35 * y + s.seed), y, z + up * (-0.13 * np.sin(math.pi * np.clip(along, 0, 1)) * (0.6 + 0.4 * np.sin(1.4 * x + s.seed)) + 0.055 * np.sin(2.3 * x + 1.7 * y + s.seed)) + 0.035 * np.clip(h * 3, 0, 1) * np.sin(1.25 * x + s.seed)], 1); I = np.linalg.inv(M); o.data.vertices.foreach_set("co", (P @ I[:3, :3].T + I[:3, 3]).astype(np.float32).ravel()); o.data.update()

    def chimneys(s): return ()
    def wings(s):
        """Two roofs that met by accident: a steep one of boards, and a low one of whatever was left, set against it, with a lean-to behind."""
        lo, hi, X, m = s.y0 - 0.05, s.y1 + 0.05, s.x1 + 0.05, (s.y0 + s.y1) / 2; a = Wing("y", -X + (0.98 if s.W == 2 else 1.10), 0.98 if s.W == 2 else 1.10, lo, hi, 0.80)
        return [a, Wing("y", X - 0.74, 0.74, lo, hi - 0.9, 0.44), Wing("x", hi - 0.80, 0.80, -X, X, 0.36)] if s.W == 2 else [a, Wing("x", m, (s.y1 - s.y0) / 2 + 0.05, -X + 1.6, X, 0.46), Wing("y", s.tiles[2] - 0.1, 0.50, lo, m, 0.40)]

    def cover(s, r):
        r.shell(0x1d1814); [s.lay(r, w, i) for i, w in enumerate(r.wings)]
        for w in r.wings: (a, b), (c, d) = w.ridge(); l = math.hypot(c - a, d - b); n = max(2, round(l / 0.6)); P = [(a + (c - a) * (i + 0.5) / n, b + (d - b) * (i + 0.5) / n, r.z + w.rise + 0.025) for i in range(n)]; P = [q for q in P if float(r.high(np.array(q[0]), np.array(q[1]), w)) < w.rise]; P and wooden(P, (0.16, l / n + 0.03, 0.03) if w.axis == "y" else (l / n + 0.03, 0.16, 0.03), PLANKS, turn=2.5, seed=s.seed)

    def lay(s, r, w, i):
        """What one of the roofs is covered with: boards, old tiles with holes, or tin."""
        own_ = Roof(r.z, w); own_.high = r.high; k = (i + s.seed) % 2 if i else 2
        if k == 2: own_.tiles(PLANKS, s.seed, 0.150, 0.42, 0.022, kind="leather", grain=0.9, turn=2.6)
        elif k == 1: own_.tiles((0x4c3530, 0x573c34, 0x43302c, 0x5d463c), s.seed + i, moss=(0x454a2c, 0x4e5232), turn=3.0)
        else: own_.tiles((*RUST, 0x4b4e4d, 0x565957), s.seed + i, 0.30, 0.46, 0.012, rough=0.55, turn=2.2)
        [sheets(r, q, w, round((1.6 if k == 2 else 0.8) * q.length), s.seed + 5 * i + j) for j, q in enumerate(w.slopes)]

    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); r.edges(s.beam, 0.045); rnd = random.Random(s.seed)
        for w in r.wings:
            if w.axis == "y": r.gable(w, s.y0 + 0.045, s.wall); n = 9; wooden([(w.c + (i - 4) / 4.5 * w.half * 0.92, s.y0 + 0.02, z + w.rise * (1 - abs(i - 4) / 4.5 * 0.92) / 2 - 0.02) for i in range(n)], [(w.half * 0.2, 0.026, max(0.04, w.rise * (1 - abs(i - 4) / 4.5 * 0.92) - 0.04)) for i in range(n)], PLANKS, turn=1.0, seed=3); s.hole(w.c, z + w.rise * 0.36, 1) if w.rise > 0.4 else None
        x, y = s.x1 * 0.62, s.y1 - 1.6; h = z + float(r.high(np.array(x), np.array(y))); pipe([(x, y, h - 0.1), (x + 0.02, y, h + 0.22), (x + 0.07, y - 0.02, h + 0.40)], 0.065, 0, False); aim(lathe([(0.0, 0.10), (0.12, 0.03), (0.0, 0.05)], rust(1), 20, raw=True), (x + 0.075, y - 0.02, h + 0.42), (0.05, 0, 0.18))

    def strew(s, high, seed): super().strew(high, seed); P, T_ = s.lying(high, 1.6, seed + 5, 9, 0.10, 0.0); P[:, 2] += 0.03; many(P, (0.44, 0.56, 0.014), (*TIN, *RUST), turn=T_, seed=seed, bevel=0.004, rough=0.6)


def patch_rag(x, y, z, wide, deep, hex, seed):
    """A blanket thrown down."""
    u, v = np.meshgrid(np.linspace(-1, 1, 24), np.linspace(-1, 1, 24)); P = np.stack([x + u * wide / 2 * (1 + 0.05 * np.sin(4 * v + seed)), y + v * deep / 2 * (1 + 0.07 * np.sin(5 * u)), z + 0.05 * (1 - u ** 2) * (1 - v ** 2) + 0.012 * np.sin(6 * u + 3 * v + seed) - 0.03 * (np.abs(u) ** 6 + np.abs(v) ** 6)], -1).reshape(-1, 3); a = (np.arange(23)[:, None] * 24 + np.arange(23)).ravel(); return solid(P, np.stack([a, a + 1, a + 25, a + 24], 1), paint(hex))


class OldBrick(Shack):
    """What men left behind: brick with bricked-up arches, a tiled roof with holes, and gnawers' boards over both."""
    door_at, panes = (0, 0, 0), ((0,), (-1, 1))
    stone = BRICK; tile = (0x4c3530, 0x573c34, 0x43302c, 0x5d463c)
    def posts(s, f): return [x for x in super().posts(f) if x in (s.x0 + 0.035, s.x1 - 0.035)]

    def front(s, f, z, high, cut):
        foot = -0.02 if f == 0 else z - 0.03; rnd = np.random.default_rng(s.seed + f)
        for a, b in s.runs(f, 0.27): box((b - a, WALL - 0.06, z + high - foot), ((a + b) / 2, s.front_y + 0.03, (foot + z + high) / 2), paint(0x3d322c), 0); stonework(BRICK, s.seed + f + int(9 * a), a, b, s.front_y - 0.004, foot, z + high - 0.005 - foot, WALL + 0.02, 0.078, 0.18)
        if cut: return
        if f: stonework(CAPS_, s.seed, s.x0 - 0.01, s.x1 + 0.01, s.front_y - 0.012, z - 0.07, 0.09, WALL + 0.05, 0.09, 0.34)
        for i, x in enumerate(s.bays(f)):
            k = i + 2 * f + s.W; q = np.linspace(0, math.pi, 8); many([(x + 0.185 * math.cos(a), s.y0 - 0.005, z + 0.70 + 0.17 * math.sin(a)) for a in q], (0.070, 0.05, 0.075), CAPS_, seed=k)
            if k % 3 == 1: stonework(SOOTY, k, x - 0.15, x + 0.15, s.y0 + 0.02, z + 0.42, 0.38, 0.05, 0.075, 0.15)
            else: box((0.30, 0.04, 0.40), (x, s.y0 - 0.002, z + 0.62), paint(0x7a5424, glow=0.45) if k % 3 == 0 else paint(0x151413, rough=0.4), 0.0); wooden([(x, s.y0 - 0.035, z + h) for h in (0.48, 0.60, 0.74)], (0.46, 0.022, 0.066), PLANKS, turn=7, seed=k)
        for i in range(s.W): x = rnd.uniform(s.x0 + 0.2, s.x1 - 0.2); (f or abs(x - s.door) > 0.5) and min(abs(x - q) for q in s.bays(f) or [9]) > 0.28 and many([(x + (j - 2.5) * 0.045, s.y0 - 0.045 - 0.006 * (j % 2), z + 0.30) for j in range(6)], (0.047, 0.010, 0.34), RUST[:2], seed=i, rough=0.5, bevel=0.004)
        if f == 0: s.doorway(z)

    def sides(s, z, f): [stonework(BRICK, 7 + k, s.y0 + 0.04, s.y1 - 0.04, k * (s.x1 - WALL / 2), z, LOW, WALL, 0.078, 0.18, axis=1) for k in (-1, 1)]
    def back(s, z, f): y = s.y1 - WALL; stonework((0x6f5444, 0x7a5d4c, 0x654a3d), s.seed, s.x0, s.x1, s.back_y, z, BACK_LOW, WALL, 0.078, 0.18); [window(x, z + 0.50, 0.25, 0.30, s.beam, y - 0.01, day=True) for x in s.bays(f, True)]
    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x0 - 0.05, s.x1 + 0.05, RISE - 0.06)]
    def cover(s, r): r.shell(0x1d1814); r.tiles(s.tile, s.seed, moss=(0x454a2c, 0x4e5232)); [sheets(r, k, w, round(1.3 * k.length), s.seed + 3 + j, (0.55, 0.75)) for w in r.wings for j, k in enumerate(w.slopes)]; r.ridges(s.tile[:3], s.seed)


class VatTower(Shack):
    """Three brewers' vats on top of each other. The brewer still wonders."""
    def front(s, f, z, high, cut):
        foot = -0.02 if f == 0 else z - 0.05
        for a, b in s.runs(f, 0.26): n = round((b - a) / 0.105); u = a + (np.arange(n) + 0.5) / n * (b - a); bend = 0.055 * np.cos(u / s.x1 * 1.5); box((b - a, WALL - 0.05, z + high - foot), ((a + b) / 2, s.front_y + 0.025, (foot + z + high) / 2), paint(0x1d1712), 0); wooden([(x, s.front_y - 0.02 - e, (foot + z + high) / 2) for x, e in zip(u, bend)], ((b - a) / n - 0.004, 0.05, z + high - foot), ((0x5f4c38, 0x6a5640, 0x544332), (0x5b5144, 0x675b4c, 0x4f473c), (0x5c4a3c, 0x4e4034, 0x685445))[f % 3], seed=f, bevel=0.005); [many([(x, s.front_y - 0.050 - e, z + h) for x, e in zip(u, bend)], ((b - a) / n + 0.006, 0.014, 0.055), RUST, seed=2, rough=0.5, bevel=0.003) for h in ((0.10, 0.52, high - 0.10) if not cut else (0.10,))]
        if not cut: s.doorway(z) if f == 0 else s.hole(0.0, z + 0.60, (1, 0)[f % 2])
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def wings(s): return [Wing("y", 0, s.x1 + 0.05, s.y0 - 0.05, s.y1 + 0.05, RISE, hip=(s.y1 - s.y0) / 2 - 0.05)]
    def roof(s, z): r = Roof(z, *s.wings()); r.shell(0x1d1814); r.tiles((*TIN, *RUST), s.seed, 0.15, 0.20, 0.010, rough=0.6, turn=1.2); r.edges(s.beam, 0.04); m = V((0, (s.y0 + s.y1) / 2, z + RISE)); pot(m + V((0.0, 0, 0.13)), 0.13, (180, 0, 0), 1)
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); barrel(s.x1 - 0.26, y - 0.17, 0.085, planks_()[1], rust(), z); candle(s.x1 - 0.26, y - 0.17, z + 0.20, 0.05); junk([(-0.02 + 0.12 * i, y - 0.16 - 0.06 * (i % 2), z + 0.05) for i in range(3)], 4 + f, 0.7)


# ---------------------------------------------------------------- weeds, seen from below

def hogweed(x, y, high, seed, hexes=(0x4e5a30, 0x5c683a), white=(0x9a9a82, 0x88896f)):
    """A weed that has outgrown the houses: a hollow stem, ragged leaves, and flowers like umbrellas."""
    rnd = np.random.default_rng(seed); m = paint(hexes[0], kind="leather", grain=0.4); top = V((x + rnd.normal(0, 0.10), y + rnd.normal(0, 0.05), high * 0.86)); mid = V((x + rnd.normal(0, 0.03), y, high * 0.45)); tube([V((x, y, -0.02)), mid, top], [0.042, 0.034, 0.020], m, seg=12)
    def umbel(at, up, r):
        n = 16; tips = []
        for i in range(n): q, d = i * 2.4, math.sqrt((i + 0.5) / n); e = at + up * r * 0.75 + V((math.cos(q) * d * r, math.sin(q) * d * r, -0.18 * r * d * d)); tube([at, at.lerp(e, 0.6) + V((0, 0, 0.05 * r)), e], [0.006, 0.005, 0.003], m, seg=5, n=2); tips.append(e)
        k = 34; T = np.repeat(np.array([tuple(t) for t in tips]), k, 0); d = rnd.normal(0, 1, (len(T), 3)) * (r * 0.105, r * 0.105, 0.010); leafy(T + d, np.tile((0, 0, 1.0), (len(T), 1)), 0.017, white + (0x6f7550,), seed, wild=0.3)
    umbel(top, V((0, 0, 1)), 0.34 * high / 2.6 * rnd.uniform(0.9, 1.1))
    for i in range(3): q = rnd.uniform(0, 6.283); a = V((x, y, 0)).lerp(top, 0.55 + 0.13 * i); a.z = high * (0.55 + 0.12 * i); b = a + V((math.cos(q) * 0.24, math.sin(q) * 0.22, 0.22)); tube([a, a.lerp(b, 0.5) + V((0, 0, -0.03)), b], [0.016, 0.013, 0.010], m, seg=8); umbel(b, V((0, 0, 1)), 0.19 * high / 2.6)
    big_leaves([(x, y, high * h, q, 0.55 * high / 2.6 * s) for h, q, s in ((0.10, rnd.uniform(0, 6), 1.1), (0.16, rnd.uniform(0, 6), 1.1), (0.24, rnd.uniform(0, 6), 1.0), (0.34, rnd.uniform(0, 6), 0.9), (0.46, rnd.uniform(0, 6), 0.7), (0.12, rnd.uniform(0, 6), 1.1))], (0x34451f, 0x44562a, 0x546638), seed)


def big_leaves(at, hexes, seed, lobes=5, wide=0.62):
    """Large leaves on stalks: (x, y, z, which way, how long)."""
    rnd = np.random.default_rng(seed); V_, F, C = [], [], []; nu, nv = 13, 16
    for i, (x, y, z, q, long) in enumerate(at):
        v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(-1, 1, nu), indexing="ij"); half = long * wide / 2 * np.sin(math.pi * np.clip(v * 0.94 + 0.05, 0, 1)) ** 0.7 * (1 - 0.34 * np.abs(np.sin(lobes * math.pi * v)) ** 3 * np.abs(u)); run = 0.18 * long + v * long * 0.85; up = z + long * (0.62 * np.sin(1.9 * run / long) - 0.75 * (run / long) ** 2 * 0.55) - 0.16 * long * np.abs(u) * (1 - v) * -1 - 0.10 * long * u * u; X = x + np.cos(q) * run - np.sin(q) * u * half; Y = y + np.sin(q) * run + np.cos(q) * u * half
        m = len(V_) * nu * nv; V_.append(np.stack([X, Y, np.maximum(up, 0.02)], -1).reshape(-1, 3)); a = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel() + m; F.append(np.stack([a, a + 1, a + nu + 1, a + nu], 1)); vein = np.exp(-(u / 0.07) ** 2) + 0.6 * (np.sin(lobes * 2 * math.pi * (v - 0.25 * np.abs(u))) > 0.9); c = blend(np.tile(hue(hexes[rnd.integers(len(hexes))]) * rnd.uniform(0.85, 1.15), (nv, nu, 1)), hue(0x7a8455), 0.45 * vein); C.append(c.reshape(-1, 3)); tube([V((x, y, z)), V((X[0, nu // 2], Y[0, nu // 2], up[0, nu // 2]))], [0.010, 0.008], paint(0x5c683a), seg=6, n=1)
    return solid(np.concatenate(V_), np.concatenate(F), tint_paint(0.7), tint=np.clip(np.concatenate(C), 0, 1))


ELDER = dict(greens=(0x33401f, 0x4a5a2e, 0x63703e), bark=0x584c3e, spread=0.24, clear=0.34, thick=0.028)
def forest(): woods(((tree, -0.38, 0.62, 2.70, ELDER), (hogweed, 0.42, 0.72, 2.85), (hogweed, 0.52, -0.22, 2.25)), 93, ((-0.60, -0.40, 0.17),), (), WEEDS)
def forest_2(): woods(((hogweed, -0.44, 0.52, 2.55), (hogweed, 0.10, 0.92, 3.00), (hogweed, 0.52, 0.30, 2.45), (hogweed, -0.10, -0.32, 2.05)), 94, ((0.55, -0.50, 0.15),), (), WEEDS)
def forest_3():
    """A dead tree, hung with shoes."""
    from land_orcs import thorn_tree
    woods(((tree, 0.44, 0.86, 2.85, ELDER), (hogweed, 0.54, -0.20, 2.10)), 95, ((0.10, -0.55, 0.14),), (), WEEDS); thorn_tree(-0.34, 0.24, 2.60, 7, bark=0x5b5044, dead=True, spread=0.26); rope = paint(0x7a6c4c, kind="leather", grain=0.6)
    for i, (x, y, z, l) in enumerate(((-0.72, 0.10, 2.0, 0.42), (-0.42, -0.02, 2.1, 0.60), (-0.05, 0.10, 2.02, 0.36))): beam((x, y, z), (x, y, z - l), 0.008, rope, 0); boot((x, y, z - l - 0.24), 1, 40 * i)
    pot((-0.60, -0.42, 0.0), 0.11, (0, 0, 0), 1)


def kale(front=False, seed=28):
    """Cabbages on long stalks, watered from the sewer. They grow, and nobody asks why so well."""
    x, y, l, n = field(0.62, 120, seed, front, 0.10); rnd = np.random.default_rng(seed); m = [paint(h, kind="leather", grain=0.5) for h in (0x6a6a4a, 0x5c5e42)]; k = l > 0.15; x, y, l, n = x[k], y[k], l[k], n[k]; lean = leaning(x, y, seed, 0.25); at = []
    for i in range(len(x)): z = l[i]; top = (x[i] + lean[i, 0] * z, y[i] + lean[i, 1] * z, z); tube([V((x[i], y[i], -0.01)), V(top)], [0.018, 0.016], m[i % 2], seg=8, n=1); q0 = 2.1 * int(n[i]); at += [(top[0], top[1], z - 0.10 + 0.026 * j, q0 + 2.4 * j, (0.27, 0.27, 0.25, 0.22, 0.18, 0.14, 0.10)[j]) for j in range(7)]
    big_leaves(at, (0x2c3a2c, 0x374634, 0x43523c, 0x3a3640), seed, 4, 0.85)
    if not front: soil((0x2c271c, 0x3b3426))


# ---------------------------------------------------------------- what stands in rows

def barricade_arm(axis, way, reach):
    """Doors, bed ends, planks and lids, nailed to posts, with bricks at their feet."""
    L = reach or LENGTH[axis] / 2; rnd = random.Random(60 + 2 * axis + way); wood = planks_(); put = lambda u, v, z, size, mat, turn=0.0: box((size[0], size[1], size[2]) if axis == 0 else (size[1], size[0], size[2]), along(axis, u * way, v, z), mat, 0.005, (0, turn, 0) if axis == 0 else (turn, 0, 0))
    n = 3 if axis == 0 else 5; [put((i + 0.5) / n * LENGTH[axis] / 2, 0.0, 0.29 + 0.02 * (i % 2), (0.065, 0.07, 0.60 + 0.04 * (i % 2)), wood[2 + i % 2], 2 * (-1) ** i) for i in range(n) if (i + 0.5) / n * LENGTH[axis] / 2 < L]
    for side in (-1, 1):
        for row in range(4):
            u = 0.0; h = 0.125
            while u < L - 0.02: w = rnd.uniform(0.38, 0.75); w = L - u if L - u - w < 0.2 else w; put(u + w / 2, side * (0.052 + 0.008 * (row % 2)), 0.085 + row * 0.128 + rnd.uniform(-0.006, 0.006), (w - 0.006, 0.026, h - 0.006), wood[rnd.randrange(5)], rnd.uniform(-1.2, 1.2) if w < 0.6 else 0); u += w
    put(L / 2, 0, 0.545, (L - 0.01, 0.15, 0.035), wood[1])
    for i in range(2 if axis == 0 else 3):  # what else came to hand
        u = (0.22 + 0.34 * i) * (1.0 if axis == 0 else 1.05)
        if u > L - 0.15: continue
        if (i + axis) % 2: [put(u + (j - 2.5) * 0.046, -0.086 - 0.006 * (j % 2), 0.28, (0.048, 0.010, 0.40), (rust if way > 0 else tin)(j % 2)) for j in range(6)]
        elif axis == 0: lid((u * way, -0.080, 0.30), 0.125, (90, 0, 0), 1 + way)
        else: put(u, -0.09, 0.30, (0.26, 0.02, 0.34), paint(0x4c5852, kind="leather", grain=0.6))
    for i in range(7): u = rnd.uniform(0.05, L - 0.05); put(u, rnd.choice((-1, 1)) * rnd.uniform(0.13, 0.19), 0.03, (0.13, 0.07, 0.055), paint(BRICK[i % 5], kind="ashlar"), rnd.uniform(-12, 12))
    grass_line(axis, 0, L * way, 0.16, 110, 260 + 2 * axis + way)


def barricade_middle(sides):
    wood = planks_()
    if sides and not straight(sides): [barrel(0, 0, 0.125, wood[4], rust()), lid((0, 0, 0.30), 0.12, k=1)] if not ends(sides) else box((0.10, 0.10, 0.64), (0, 0, 0.31), wood[2], 0.008, (2, -2, 0))
    elif not sides: [box((0.09, 0.09, 0.62), (k * 0.47, 0, 0.30), wood[2], 0.008, (0, 3 * k, 0)) for k in (-1, 1)]


def nettles(sides): hedge(sides, (0x2f3a20, 0x46522b, 0x5f6a3c), (0x7a7458, 0.030)); m = paint(0x6a4a40); [patch_rag(x, y, 0.70, 0.22, 0.26, RAG[i % 3], i) for i, (x, y) in enumerate(((0.30, 0.02),) if sides & 2 else ((-0.32, 0.03),) if sides & 8 else ())]
def brick_wall(sides): wall(sides, ((0x5f4639, 0x694e40, 0x563f34, 0x735847, 0x5f4f44), (0x756757, 0x7f7060, 0x6a5e50), (0x4c3b32, 0x44352e, 0x564539)))


# ---------------------------------------------------------------- what lies about

def heaped(seed=41): p = SimpleNamespace(W=1, H=1, x=0.70, y0=-0.42, y1=0.86, mid=0.22, deep=0.64); heap(p, 0.95, seed, 62, 2.0, ((0.05, 0.1, 1.0), (-0.5, -0.1, 0.6))); grass_round(((-0.35, 0.0, 0.32), (0.35, 0.0, 0.32), (0, -0.05, 0.36)), seed)


def corner(seed=42):
    """The corner of a house that is not there any more, with its window."""
    top = lambda x: 1.18 - 0.55 * np.clip((x + 0.55) / 1.15, 0, 1) - 0.07 * np.sin(17 * x); stonework(BRICK, seed, -0.62, -0.30, 0.16, -0.02, 1.2, 0.17, 0.078, 0.18, top=top); stonework(BRICK, seed + 1, -0.30, 0.02, 0.16, -0.02, 0.42, 0.17, 0.078, 0.18); stonework(BRICK, seed + 2, 0.02, 0.60, 0.16, -0.02, 1.2, 0.17, 0.078, 0.18, top=top); stonework(CAPS_, seed, -0.36, 0.08, 0.14, 0.42, 0.06, 0.22, 0.06, 0.44); stonework(BRICK, seed + 3, 0.24, 0.80, -0.54, -0.02, 1.2, 0.17, 0.078, 0.18, axis=1, top=lambda y: 0.95 - 0.35 * (y - 0.2) - 0.05 * np.sin(13 * y)); wooden([(-0.14, 0.05, 0.60), (-0.10, 0.05, 0.76)], (0.52, 0.025, 0.07), PLANKS, turn=9, seed=1)
    rnd = random.Random(seed); many([(rnd.uniform(-0.55, 0.65), rnd.uniform(-0.42, 0.02), rnd.uniform(0.02, 0.07)) for _ in range(34)], (0.13, 0.07, 0.055), BRICK, turn=30, seed=3); junk([(-0.42, -0.16, 0.05), (0.40, -0.10, 0.06), (0.10, -0.24, 0.05), (0.55, -0.26, 0.05)], seed, 0.9); grass_round(((-0.45, 0.05, 0.2), (0.4, 0.05, 0.25), (0, 0.05, 0.2)), seed)


def outlet(seed=43):
    """A sewer pipe that comes out of the ground and drips."""
    r = 0.33; boulder((-0.1, 0.55, 0.10), (0.62, 0.40, 0.55), seed, paint(0x3f382c, kind="ashlar"), 1.0); pipe([(-0.05, 0.75, 0.36), (0.02, 0.35, 0.37), (0.06, -0.10, 0.35)], r, 0); stonework(BRICK, seed, -0.60, -0.36, 0.20, -0.02, 0.62, 0.20, 0.078, 0.18); stonework(BRICK, seed + 1, 0.42, 0.70, 0.20, -0.02, 0.50, 0.20, 0.078, 0.18); pipe([(-0.46, 0.05, 0.0), (-0.47, 0.05, 0.40), (-0.42, 0.10, 0.86), (-0.20, 0.25, 0.95)], 0.055, 1, False); slime = paint(0x39441a, rough=0.35); tube([V((0.06, -0.08, 0.14)), V((0.06, -0.18, 0.06)), V((0.08, -0.34, 0.012))], [(0.13, 0.03), (0.09, 0.035), (0.14, 0.012)], slime, seg=16, side=(1, 0, 0)); puddle((0x3a4718, 0x5a6828), (0x332d20, 0x433b2a, 0x2a2519), seed)
    for o in list(bpy.context.scene.objects)[-3:]: o.location.y -= 0.42; o.location.x += 0.08
    [ball((0.06 + 0.13 * math.cos(i * 2.4), -0.45 + 0.10 * math.sin(i * 2.4), 0.012), (0.018, 0.018, 0.012), slime) for i in range(7)]; grass_round(((-0.48, 0.1, 0.18), (0.56, 0.1, 0.2)), seed)


def loot(seed=1):
    """Yesterday's work: a clock, a chest, candlesticks, half a shop."""
    wood, gold = planks_(), paint(0x8a6a34, metal=True, rough=0.45); place([box((0.24, 0.17, 0.62), (0, 0, 0.31), paint(0x4f3524, kind="leather", grain=0.6), 0.012), box((0.29, 0.21, 0.05), (0, 0, 0.63), paint(0x5d402c, kind="leather", grain=0.6), 0.012), place(lathe([(0, 0.01), (0.085, 0.01), (0.09, 0), (0.095, 0.0), (0.095, 0.02)], paint(0xa89c80), 28, raw=True), (0, -0.090, 0.49), (90, 0, 0)), beam((0, -0.105, 0.49), (0.0, -0.105, 0.555), 0.010, paint(0x1a1512), 0), beam((0, -0.105, 0.49), (0.045, -0.105, 0.47), 0.010, paint(0x1a1512), 0)], (-0.34, 0.12, 0), (0, -7, 8)); chest(0.05, 0.10, 0, wood[4], gold)
    junk([(0.42, 0.10, 0.06), (0.55, 0.05, 0.09), (0.36, -0.14, 0.05), (-0.58, -0.10, 0.05), (0.55, -0.20, 0.05), (0.48, 0.14, 0.22), (0.05, 0.12, 0.32), (0.12, 0.08, 0.36), (0.44, 0.06, 0.32)], 5, 1.05); sack(-0.10, -0.24, 0.34, paint(0x6f6248), 3); sack(-0.44, -0.24, 0.28, paint(0x5d5644), 4, lying=True); [candle(x, y, 0.0, h) for x, y, h in ((0.20, -0.34, 0.10), (0.27, -0.38, 0.06))]; grass_round(((-0.34, 0.0, 0.16), (0.05, 0, 0.2), (0.45, 0, 0.2), (-0.1, -0.24, 0.18)), 51)


def soup(seed=2):
    """The soup, on its bricks. It was soup once."""
    r = 0.33; pot((-0.16, 0.10, 0.13), r, k=0); ball((-0.16, 0.10, 0.13 + r * 1.05), (r * 0.91, r * 0.91, 0.02), paint(0x59602c, rough=0.35)); [ball((-0.16 + 0.2 * math.cos(q), 0.10 + 0.2 * math.sin(q), 0.13 + r * 1.09), (0.03, 0.03, 0.018), paint(0x70763c, rough=0.3)) for q in (0.4, 1.8, 3.0, 4.4, 5.5)]; box((0.045, 0.03, 0.62), (0.02, 0.16, 0.66), paint(PLANKS[1], kind="leather", grain=0.8), 0.01, (14, 24, 0)); [box((0.13, 0.10, 0.12), (-0.16 + 0.24 * math.cos(q), 0.10 + 0.24 * math.sin(q), 0.06), paint(BRICK[i % 5], kind="ashlar"), 0.01, (0, 0, math.degrees(q))) for i, q in enumerate(np.linspace(0, 6.283, 7)[:-1])]; ball((-0.16, 0.05, 0.02), (0.16, 0.16, 0.03), paint(0xc8581a, glow=1.0)); barrel(0.42, 0.14, 0.135, planks_()[4], rust()); lid((0.42, 0.14, 0.33), 0.15, (4, 6, 0), 1); barrel(0.62, -0.16, 0.10, planks_()[2], rust(1)); [lid((0.28 + 0.12 * i, -0.30 - 0.04 * i, 0.012), 0.062, k=i + 1) for i in range(3)]; bottle((-0.56, -0.16, 0), 0); bottle((-0.62, -0.05, 0), 1); bottle((-0.50, -0.30, 0.03), 2, 88, 40); grass_round(((-0.16, 0.0, 0.32), (0.42, 0.10, 0.17), (0.62, -0.16, 0.13)), 52)


def bathtub(seed=3):
    """A tin bath, full of everything but water."""
    r = lambda q, k: 1 + 0.0 * q; o = lathe([(0.0, 0.03), (0.20, 0.03), (0.255, 0.12), (0.285, 0.34), (0.310, 0.36), (0.275, 0.355), (0.24, 0.13), (0, 0.06)], tin(1), 48, raw=True); o.scale.x = 1.85; o.location = (-0.05, 0.08, 0.05); [ball((-0.05 + a * 0.40, 0.08 + b * 0.15, 0.03), (0.035, 0.035, 0.05), rust()) for a in (-1, 1) for b in (-1, 1)]; rnd = random.Random(seed); junk([(-0.05 + rnd.uniform(-0.40, 0.40), 0.08 + rnd.uniform(-0.15, 0.17), 0.30 + rnd.uniform(0.0, 0.12)) for _ in range(20)], 9, 0.9); boot((0.60, -0.22, 0), 1.1, 200); boot((0.42, -0.34, 0), 1.0, 130); sack(-0.58, -0.22, 0.27, paint(0x6f6248), 6); wheel((-0.20, -0.33, 0.045), 0.20, planks_()[1], rust(), (86, 0, 0)); grass_round(((-0.40, 0.0, 0.2), (0.0, -0.02, 0.22), (0.32, 0, 0.2), (-0.2, -0.33, 0.2), (0.5, -0.3, 0.16)), 53)


def bomb(x, y, r, z=0.0, seed=1, turn=0):
    """A bomb of the powder-runners: cast in a hole in the ground, rough and rusty, with a seam, a red band, and a rope for a fuse."""
    shell = lambda B: 1 + 0.030 * np.exp(-(B[:, 0] / 0.05) ** 2) - 0.05 * np.clip(np.sin(B @ np.array((7, 3, 5)) + seed) * np.sin(B @ np.array((-4, 8, 3)) + 2 * seed), 0.4, 1); o = [boulder((0, 0, r * 0.96), (r, r, r), seed, paint((0x35312d, 0x3d332b, 0x2f2f30)[seed % 3], kind="ashlar", grain=0.9, rough=0.95), 1.0, 0.05, facets=0, more=shell)]
    at = lambda v, k: (r * k * math.cos(v), r * (0.96 + k * math.sin(v))); rope = paint(0x6f6248, kind="leather", grain=0.9); o += [lathe([at(-0.10, 0.98)] + [at(v, 1.045) for v in np.linspace(-0.08, 0.40, 6)] + [at(0.42, 0.98)], paint(DANGER, rough=0.95), 40, wobble=lambda q, k: 1 + 0.018 * math.sin(5 * q + seed) + 0.012 * math.sin(11 * q), raw=True), lathe([(r * 0.34, r * 1.82), (r * 0.31, r * 2.04), (r * 0.20, r * 2.06), (0, r * 1.98)], paint(0x4a3f36, kind="ashlar", grain=0.9), 14, wobble=lambda q, k: 1 + 0.06 * math.sin(3 * q + seed), raw=True)]
    line = [V((0, 0, r * 1.98)), V((r * 0.12, -0.02, r * 2.45)), V((r * 0.55, -0.10, r * 2.55)), V((r * 1.02, -0.16, r * 1.95)), V((r * 1.18, -0.16, r * 1.25))]; o += [tube([p + V((0.007 * math.cos(6 * i + k), 0, 0.007 * math.sin(6 * i + k))) for i, p in enumerate(line)], [0.013] * 5, rope, seg=7) for k in (0, 3.14)]
    return place(o, (x, y, z), (0, 0, turn))


def bombs(seed=1):
    """Their own way with powder."""
    for i, (x, y, r, z, t) in enumerate(((-0.42, 0.16, 0.190, 0, 20), (-0.02, 0.20, 0.185, 0, -30), (-0.22, 0.18, 0.160, 0.31, -10), (-0.46, -0.22, 0.130, 0, 35))): bomb(x, y, r, z, i + 1, t)
    keg(0.40, 0.16, 0.170, 0, seed=3); keg(0.10, -0.24, 0.160, 1, seed=4, full=True); spilled(0.30, -0.42, 3); warning(0.62, -0.10, 0.92, 2, 7); grass_round(((-0.42, 0.1, 0.18), (-0.02, 0.14, 0.18), (0.40, 0.14, 0.16), (0.10, -0.26, 0.15), (-0.46, -0.22, 0.12)), 54)


def fish_bone(seed=1): cluster(70, 0.6, 0.7, seed, WEEDS, 0.07); m = paint(0x9a937c, kind="bone", rough=0.8); tube([V((-0.20, 0.0, 0.02)), V((0.0, 0.02, 0.03)), V((0.17, -0.01, 0.02))], [0.008, 0.008, 0.006], m, seg=6); [tube([V((x, 0.005 + k * 0.004, 0.025)), V((x + 0.025, k * 0.05 * (1.2 - abs(x) * 3), 0.030)), V((x + 0.05, k * 0.09 * (1.2 - abs(x) * 3), 0.012))], [0.005, 0.004, 0.002], m, seg=5, n=2) for x in np.linspace(-0.12, 0.12, 9) for k in (-1, 1)]; ball((-0.235, 0.0, 0.03), (0.055, 0.042, 0.022), m); ball((-0.245, -0.015, 0.05), (0.010, 0.010, 0.006), paint(0x171310)); mesh([(0.17, -0.01, 0.02), (0.26, 0.06, 0.02), (0.235, -0.01, 0.022), (0.26, -0.08, 0.02)], [(0, 1, 2), (0, 2, 3)], m, smooth=False)
def shards(seed=2): cluster(70, 0.6, 0.7, seed, WEEDS, 0.07); bottle((-0.06, 0.06, 0.03), 0, 88, 60); bottle((0.10, -0.08, 0.03), 1, 88, -30); g = np.random.default_rng(seed); [mesh([(x, y, 0.012), (x + 0.03, y + 0.01, 0.018), (x + 0.012, y + 0.035, 0.012)], [(0, 1, 2)], paint(GLASS[i % 3], rough=0.15), smooth=False) for i, (x, y) in enumerate(g.normal(0, 0.12, (12, 2)))]
def lost_boot(seed=3): cluster(120, 0.7, 0.8, seed, WEEDS, 0.08); boot((0.0, 0.0, 0.0), 1, 70)
def straw_(seed=4): from land_humans import hay; hay((0, 0), 300, (0.17, 0.24, 0.05), seed, (0x7a6b48, 0x6b5c3c, 0x887850)); cluster(60, 0.7, 0.9, seed, WEEDS, 0.07)
def candle_end(seed=5): lid((0.0, 0.02, 0.0), 0.10, k=1); candle(0.0, 0.02, 0.035, 0.06, 0.020); candle(0.055, -0.03, 0.02, 0.03, 0.016); cluster(60, 0.6, 0.7, seed, WEEDS, 0.06); [ball((x, y, 0.012), (0.014, 0.010, 0.010), paint(0x9a8a4a)) for x, y in ((0.14, -0.08), (0.17, -0.04), (-0.13, -0.09))]
def bricks(seed=6): cluster(90, 0.7, 0.8, seed, WEEDS, 0.07); g = np.random.default_rng(seed); many(np.column_stack([g.normal(0, 0.13, 11), g.normal(0, 0.16, 11), g.uniform(0.02, 0.05, 11)]), (0.13, 0.07, 0.055), BRICK, turn=22, seed=seed)
def weed(seed=7): big_leaves([(0, 0, 0.01, q, 0.24) for q in (0.3, 1.5, 2.6, 3.7, 4.9, 5.8)] + [(0, 0, 0.03, q, 0.15) for q in (0.9, 3.0, 5.2)], (0x34451f, 0x44562a, 0x546638), seed); cluster(50, 0.6, 0.6, seed, WEEDS, 0.07)


# ---------------------------------------------------------------- big things

def pipes(seed=61):
    """Drain pipes that somebody meant to lay."""
    p = plot(2, 1); [pipe([(-1.30 + 0.05 * i, y, z), (0.0, y, z), (1.18 + 0.06 * i, y, z)], 0.27, i) for i, (y, z) in enumerate(((-0.25, 0.28), (0.36, 0.28), (0.06, 0.76)))]; [pipe([(1.0, -0.55, 0.13), (1.32, -0.70, 0.13)], 0.12, 1)]; [box((0.10, 0.16, 0.16), (x, -0.56, 0.07), planks_()[2], 0.02, (0, 0, 0)) for x in (-0.8, 0.5)]; g = random.Random(seed); junk([(g.uniform(-1.2, 1.2), g.uniform(p.y0 + 0.1, -0.60), 0.03) for _ in range(13)], seed, 0.8); ring_grass(p, seed, 70)


def tip_(W, H, high, seed, count, peaks): p = plot(W, H); heap(p, high, seed, count, 2.4, peaks); ring_grass(p, seed, 100); return p


def grating(seed=62):
    """The great gate of the sewer: an arch of brick in a bank, iron bars, and a green light behind."""
    p = plot(2, 2); inner = SimpleNamespace(**{**vars(p), "x": p.x - 0.05, "y0": p.y0 + 1.05, "deep": p.deep - 0.55, "mid": p.mid + 0.50}); mound(inner, 1.20, seed, WEEDS + (0x7a7852,), (0x3a3328, 0x4b4233), BRICK, slope=0.5, power=2.6); y = p.y0 + 1.25; R = 0.56; c = 0.52
    box((1.10, 0.05, 1.10), (0, y + 0.14, 0.55), paint(0x10140a, rough=1.0), 0); [stonework(BRICK, seed + (k > 0), min(k * 1.22, k * R), max(k * 1.22, k * R), y, -0.02, 1.36, 0.26, 0.078, 0.18) for k in (-1, 1)]; x = np.linspace(-R, R, 24); [many([(u, y, (c + math.sqrt(max(0, R * R - u * u)) + 1.36) / 2)], (0.05, 0.26, 1.36 - c - math.sqrt(max(0, R * R - u * u))), SOOTY, seed=i) for i, u in enumerate(x)]
    a = np.linspace(0, math.pi, 19); at = [(math.cos(t) * (R + 0.06), y - 0.04, c + math.sin(t) * (R + 0.06)) for t in a]; [box((0.17, 0.30, 0.092), at[i], paint(CAPS_[i % 3], kind="ashlar"), 0.012, (0, -math.degrees(a[i]), 0)) for i in range(19)]; stonework(CAPS_, seed, -1.28, 1.28, y - 0.02, 1.36, 0.10, 0.34, 0.10, 0.36); bars = rust(1); [tube([V((u, y - 0.02, 0)), V((u, y - 0.02, c + math.sqrt(R * R - u * u)))], [0.022, 0.022], bars, seg=8, n=1) for u in np.linspace(-0.42, 0.42, 6) if not 0.0 < u < 0.2]; [tube([V((-R, y - 0.02, h)), V((R, y - 0.02, h))], [0.020, 0.020], bars, seg=8, n=1) for h in (0.30, 0.86)]
    patch(1.7, 2.6, (0x14130c, 0x1d1b11, 0x26241a), seed, 5200, 0.045, shape=lambda u, v: (u, v + p.y0 + 0.75)); stream([(0.0, y + 0.16, 0.10, 0.42), (0.02, y - 0.12, 0.07, 0.40), (0.08, y - 0.50, 0.035, 0.30), (0.02, p.y0 + 0.40, 0.030, 0.36), (0.10, p.y0 + 0.06, 0.022, 0.20)], seed, (0x070904, 0x151a09), 0x3a4224, 0.02, rough=0.75, slow=0.92); [candle(k * 0.80, y - 0.25, 0.0, 0.16, 0.03) for k in (-1, 1)]; g = random.Random(seed); junk([(g.choice((-1, 1)) * g.uniform(0.5, 1.15), g.uniform(p.y0 + 0.15, y - 0.4), 0.04) for _ in range(24)], seed); [pipe([(k * 1.02, y - 0.05, 1.0), (k * 1.02, y - 0.22, 0.98), (k * 1.02, y - 0.30, 0.90)], 0.10, k, False) for k in (-1, 1)]; ring_grass(p, seed, 90)


def lost_ship(seed=63):
    """A river barge that the flood left here, on its side, with a stovepipe and lights in it by now."""
    p = plot(3, 2); wood = planks_(); y = p.mid + 0.1; n, k = 46, 13; X = np.linspace(-p.x + 0.10, p.x - 0.25, n); t = np.linspace(-1, 1, n); wide = (1 - np.abs(t) ** 3.2) ** 0.5
    for j in range(k):  # her planks, from the rail that lies on the ground to the one in the air
        q = -0.35 + 1.95 * j / (k - 1); q2 = -0.35 + 1.95 * (j + 1) / (k - 1); ends_ = []
        for a in (q, q2): R = 1.15 * wide + 0.05; ends_.append(np.stack([X, y - np.cos(a) * R * 1.35 + 0.3 * (1 - wide), 0.05 + np.maximum(0, np.sin(a)) * R * 0.98 + 0.18 * (1 - wide)], 1))
        gap = 0.012; a, b = ends_; seg = [(0, 17), (17, 31), (31, n - 1)] if j % 2 else [(0, 11), (11, 24), (24, 38), (38, n - 1)]
        for i, (u, v) in enumerate(seg):
            if (i * 5 + j * 3) % 17 == 4: continue
            P = np.concatenate([a[u:v + 1], a[u:v + 1] * (1 - 0.94) + b[u:v + 1] * 0.94]); m = v - u + 1; o = mesh([V(p_) for p_ in P], [(r, r + 1, r + m + 1, r + m) for r in range(m - 1)], paint(PLANKS[(i + j) % 5], kind="leather", grain=0.9)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.035
    P = np.concatenate([np.stack([X, y + 0 * X, 0.02 + 0 * X], 1), np.stack([X, y - 0.05 + 0 * X, 1.02 * wide * 1.05], 1)]); mesh([V(q) for q in P], [(r, r + 1, r + n + 1, r + n) for r in range(n - 1)], paint(0x17130f), smooth=False)
    for i, (x, z, k_) in enumerate(((-0.9, 0.52, 1), (0.0, 0.58, 1), (0.95, 0.50, 1))): place([lathe([(0, 0.0), (0.15, 0.0)], paint(0x8a5c24, glow=0.6) if i != 1 else paint(0x151413), 28, raw=True), lathe([(0.145, -0.02), (0.145, 0.05), (0.19, 0.05), (0.19, -0.02)], rust(i), 28, raw=True)], (x, y - 1.30, z), (68, 0, 0))
    beam((-0.25, y + 0.35, 0.9), (0.95, y + 1.0, 1.95), 0.10, wood[1]); beam((0.2, y + 0.8, 1.62), (0.95, y + 0.35, 1.45), 0.06, wood[2]); patch_rag(0.62, y + 0.62, 1.32, 0.5, 0.55, 0x6b6555, 4); pipe([(-1.1, y + 0.1, 0.8), (-1.1, y + 0.1, 1.35), (-1.02, y + 0.05, 1.55)], 0.075, 0, False); patch(4.2, 4.2, (0x332d22, 0x433a2c, 0x3a3f24), seed, 6000, 0.05, shape=lambda u, v: (u, v + p.mid)); g = random.Random(seed); junk([(g.uniform(-p.x + 0.2, p.x - 0.2), g.uniform(p.y0 + 0.12, p.y0 + 0.75), 0.04) for _ in range(34)], seed); [box((0.5, 0.10, 0.05), (1.75, p.y0 + 0.9 + 0.2 * i, 0.10 + 0.16 * i), wood[i], 0.01) for i in range(4)]; [beam((x, p.y0 + 0.78, 0.0), (x, p.y0 + 1.66, 0.66), 0.045, wood[2]) for x in (1.56, 1.94)]; dark = np.concatenate([np.stack([X, y - R, 0.03 + 0 * X], 1) for R in (1.30 * wide, -1.30 * wide)]); mesh([V(q) for q in dark], [(r, r + 1, r + n + 1, r + n) for r in range(n - 1)], paint(0x14110d), smooth=False); ring_grass(p, seed, 90)


def rat_idol(P):
    """The skin of the idol, by distance: a rat that sits hunched, its hands in its lap."""
    egg, limb, block, melt, cut_ = clay.egg, clay.limb, clay.block, clay.melt, clay.carve; Q = clay.mirror(P)
    d = melt(egg(Q, (0, 0.16, 0.58), (0.62, 0.52, 0.72)), egg(Q, (0, 0.10, 1.10), (0.56, 0.40, 0.36)), 0.22); d = melt(d, limb(Q, [(0.30, 0.0, 0.35), (0.66, -0.42, 0.62), (0.56, -0.58, 0.30), (0.50, -0.62, 0.05)], [0.24, 0.23, 0.17, 0.14]), 0.09); d = melt(d, limb(Q, [(0.50, -0.58, 0.07), (0.50, -0.90, 0.05)], [0.13, 0.08]), 0.05)
    d = melt(d, egg(Q, (0, 0.04, 1.56), (0.35, 0.37, 0.33)), 0.12); d = melt(d, limb(P, [(0, 0.30, 1.55), (0, 0.42, 1.20), (0, 0.45, 0.80)], [0.20, 0.24, 0.24]), 0.12)
    face = melt(egg(Q, (0, -0.15, 1.52), (0.27, 0.28, 0.23)), limb(Q, [(0, -0.30, 1.48), (0, -0.48, 1.41), (0, -0.62, 1.36)], [0.20, 0.150, 0.080]), 0.08); face = melt(face, limb(Q, [(0.09, -0.40, 1.38), (0.17, -0.30, 1.40)], [0.10, 0.09]), 0.06); face = melt(face, limb(Q, [(0.04, -0.40, 1.625), (0.15, -0.37, 1.70), (0.27, -0.20, 1.75)], [0.045, 0.060, 0.045]), 0.04); face = cut_(face, limb(Q, [(0.10, -0.42, 1.575), (0.21, -0.35, 1.615)], [0.040, 0.052]), 0.02); face = cut_(face, limb(Q, [(0, -0.64, 1.27), (0.09, -0.48, 1.27), (0.19, -0.32, 1.33)], [0.024, 0.024, 0.014]), 0.02); d = np.minimum(d, face)
    d = np.minimum(d, block(Q, (0.032, -0.60, 1.20), (0.026, 0.022, 0.095), 0.01)); ear = egg(Q, (0.36, 0.06, 1.86), (0.21, 0.075, 0.25), (0, 28, -18)); ear = cut_(ear, egg(Q, (0.36, -0.02, 1.87), (0.13, 0.07, 0.19), (0, 28, -18)), 0.02); ear = np.maximum(ear, np.where(P[:, 0] < 0, P[:, 2] - 1.88 - 0.10 * np.sin(23 * P[:, 0]), -9.0)); d = melt(d, ear, 0.05)
    d = melt(d, limb(Q, [(0.52, 0.04, 1.12), (0.72, -0.22, 0.86), (0.52, -0.60, 0.80), (0.24, -0.70, 0.78)], [0.17, 0.145, 0.11, 0.095]), 0.05); d = melt(d, limb(P, [(0.3, 0.6, 0.12), (0.95, 0.25, 0.10), (0.98, -0.45, 0.09), (0.45, -1.02, 0.06), (-0.15, -1.08, 0.04)], [0.13, 0.12, 0.10, 0.07, 0.02]), 0.03)
    fold = np.sin(15 * np.arctan2(P[:, 0], 0.3 - P[:, 1]) + 2.2 * np.sin(2.2 * P[:, 2])); d = d + 0.014 * fold * np.clip(1.25 - P[:, 2], 0, 1) * (P[:, 1] > -0.55); crack = P[:, 0] - 0.16 + 0.10 * np.sin(5 * P[:, 2]) + 0.04 * np.sin(17 * P[:, 2]); d = d + 0.045 * np.exp(-(crack / 0.013) ** 2) * (P[:, 2] > 0.95) * (P[:, 1] > -0.4)
    return d + 0.010 * np.sin(11 * P[:, 0] + 2) * np.sin(9 * P[:, 1]) * np.sin(10 * P[:, 2] + 1) + 0.012 * np.clip(np.sin(19 * P[:, 0] + 5 * P[:, 2]) * np.sin(21 * P[:, 2] + 7 * P[:, 1]) - 0.4, 0, 1)


def hero(seed=64):
    """The one they do not name. Older than the sewer that was built round it; the rain has had its face, and they still bring it candles."""
    p = plot(3, 3); g = random.Random(seed); y = p.mid + 0.25; patch(4.2, 7.0, (0x26221a, 0x332d22, 0x3a3f24), seed, 11000, 0.05, shape=lambda u, v: (u, v + p.mid)); rough = lambda k: lambda u: 0.62 - 0.16 * max(0.0, math.sin(2.1 * u + k)) - 0.05 * math.sin(9 * u + k)
    box((2.7, 3.7, 0.42), (0, y + 0.1, 0.21), paint(SOOTY[0], kind="ashlar"), 0.05); stonework((*SOOTY, *CAPS_[:1]), seed, -1.45, 1.45, y - 1.80, -0.02, 0.66, 0.34, 0.16, 0.38, top=rough(0)); [stonework(SOOTY, seed + k + 3, y - 1.75, y + 1.95, k * 1.36, -0.02, 0.66, 0.32, 0.16, 0.38, axis=1, top=rough(k + 2)) for k in (-1, 1)]; many([(g.uniform(-1.2, 1.2), y + g.uniform(-1.6, 1.8), 0.44) for _ in range(70)], [(g.uniform(0.22, 0.45), g.uniform(0.25, 0.5), 0.12) for _ in range(70)], SOOTY, turn=6, seed=seed, bevel=0.03); [boulder((x, y + v, s_ * 0.4), (s_ * 1.2, s_, s_), i, paint(SOOTY[i % len(SOOTY)], kind="ashlar", grain=0.2), 1.0) for i, (x, v, s_) in enumerate(((-1.2, -2.15, 0.26), (1.05, -2.25, 0.20), (1.7, -1.1, 0.24), (-1.72, 0.3, 0.28), (0.55, -2.45, 0.13), (1.65, 1.5, 0.30)))]
    s_ = 1.28; z = 0.44; V_, F, _ = clay.sculpt(rat_idol, (-1.25, -1.25, -0.10), (1.25, 0.85, 2.25), 0.021, ("rat idol", 3)); P = V_ * s_ + np.array((0, y + 0.35, z)); r = np.random.default_rng(seed); n = len(P); a = 0.6 + 0.8 * np.sin(1.3 * P[:, 0] + 0.7) * np.sin(1.1 * P[:, 2]); w = P[:, 0] * np.cos(a) + P[:, 2] * np.sin(a); hewn = np.clip(np.abs(np.sin(26 * w + 1.5 * np.sin(4 * P[:, 2]))) * -3.2 + 1.0, 0, 1) * np.clip(1.2 * np.sin(5.3 * P[:, 0] + 2 * np.sin(3 * P[:, 2])) + 1.2 * np.sin(4.1 * P[:, 2] + P[:, 1]) + 0.5, 0, 1); pits = r.random(n) < 0.035; P[:, 1] += 0.016 * hewn + 0.010 * pits + r.normal(0, 0.003, n); wet = np.clip(np.sin(3.1 * P[:, 0] + 1) * np.sin(1.9 * P[:, 2]) + 0.6 * np.sin(9 * P[:, 0] + 3 * np.sin(2 * P[:, 2])) * np.sin(1.1 * P[:, 2]), 0, 1); C = hue(0x57513f) * (0.72 + 0.20 * np.sin(5 * P[:, 0] + 3 * P[:, 2])[:, None] * 0.5 + 0.22 * np.clip((P[:, 2:3] - z) / 2.6, 0, 1) + r.normal(0, 0.075, (n, 1))); C = blend(C, hue(0x231f18), 0.62 * hewn); C = blend(C, hue(0x15120d), 0.7 * pits); C = blend(C, hue(0x1f1c16), 0.65 * wet); C = blend(C, hue(0x3c4424), 0.55 * np.clip(np.sin(4 * P[:, 0] + 2) + np.sin(5 * P[:, 1] + P[:, 2]) - 0.9, 0, 1)); L = (P - np.array((0, y + 0.35, z))) / s_; sunk = np.minimum(np.linalg.norm((np.abs(L[:, :1]), L[:, 1:2], L[:, 2:3]) - np.array((0.155, -0.40, 1.595))[:, None, None], axis=0)[:, 0] / 0.075, np.where((L[:, 1] < -0.3) & (L[:, 1] > -0.63), np.abs(L[:, 2] - 1.275 - 0.4 * np.maximum(np.abs(L[:, 0]) - 0.09, 0)) / 0.022, 9)); C = blend(C, hue(0x0d0b08), 0.88 * np.clip(1.6 - sunk, 0, 1)); C = blend(C, hue(0x5a3420), 0.45 * np.clip(np.sin(7 * P[:, 0]) * np.sin(2.3 * P[:, 2] + 2) - 0.45, 0, 1)); solid(P, F, tint_paint(0.9), tint=np.clip(C, 0.003, 1))
    at = lambda *q: V((q[0] * s_, y + 0.35 + q[1] * s_, z + q[2] * s_)); iron = rust(0); c = at(0, -0.74, 0.60); lathe([(0.0, -0.20), (0.18, -0.17), (0.28, 0.0), (0.24, 0.13), (0.28, 0.16), (0.24, 0.16), (0.21, 0.10), (0, 0.08)], paint(0x25211d, metal=True, rough=0.8), 32, tuple(c), raw=True); ball(c + V((0, 0, 0.10)), (0.20, 0.20, 0.02), paint(0x120d08)); [ball(c + V((g.uniform(-0.13, 0.13), g.uniform(-0.13, 0.13), 0.12)), 0.035, paint(0x7a3413, glow=0.5)) for _ in range(5)]
    chain = [at(math.sin(a) * 0.60, -0.34 - 0.30 * math.cos(a), 1.02 - 0.12 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 24)]; [place(tube([V((0.030 * math.cos(q), 0.050 * math.sin(q), 0)) for q in np.linspace(0, 6.283, 11)], [0.012] * 11, iron, seg=6, n=1), tuple(v), (75 if i % 2 else 15, 0, 90 - 57 * a)) for i, (v, a) in enumerate(zip(chain, np.linspace(-1.5, 1.5, 24)))]
    wax = paint(0x7d7458, kind="skin", rough=0.6); spots = [(g.gauss(-0.55, 0.22), y - 1.72 + g.uniform(-0.12, 0.35), 0.52) for _ in range(9)] + [(g.gauss(0.75, 0.16), y - 1.70 + g.uniform(-0.1, 0.3), 0.50) for _ in range(6)]; [(candle(a, b, h - 0.04, g.uniform(0.06, 0.20), g.uniform(0.020, 0.032)), ball((a, b, h - 0.03), (0.07, 0.07, 0.03), wax), tube([V((a, b - 0.02, h - 0.02)), V((a + 0.01, y - 1.99, h - 0.10)), V((a + 0.02, y - 2.0, h - g.uniform(0.2, 0.42)))], [0.030, 0.026, 0.012], wax, seg=8)) for a, b, h in spots]
    junk([(k * g.uniform(0.9, 1.75), p.y0 + g.uniform(0.25, 1.1), 0.05) for k in (-1, 1) for _ in range(9)] + [(g.uniform(1.5, 1.9), y + g.uniform(-0.6, 1.4), 0.05) for _ in range(8)], seed); hogweed(-1.65, p.y1 - 0.5, 2.3, 4); big_leaves([(x, v, 0.02, q, 0.34) for x, v, q in ((1.6, p.y1 - 0.9, 0.4), (1.7, p.y1 - 0.8, 2.0), (-1.7, y - 0.9, 3.6), (-1.6, y - 1.0, 5.0))], (0x2f3a20, 0x46522b, 0x5f6a3c), seed); ring_grass(p, seed, 90)


def bombard(seed=65):
    """A gun that somebody forged from staves and hoops and too much hope, roped to a sledge. They stand behind it, and to the side."""
    wood, iron = planks_(), paint(0x2f2b27, metal=True, rough=0.8); g = random.Random(seed); [tube([V((-1.12, k * 0.27, 0.10)), V((0.75, k * 0.28, 0.09)), V((1.12, k * 0.27, 0.24))], [(0.075, 0.095)] * 2 + [(0.05, 0.06)], wood[2 + (k > 0)], seg=8, side=(0, 1, 0)) for k in (-1, 1)]; wooden([(x, 0, 0.20) for x in (-0.92, -0.45, 0.10, 0.62)], (0.15, 0.80, 0.09), PLANKS, turn=2.5, seed=1); parts = []; n = 16
    for i in range(n): q = i / n * 6.283; w = 0.030 * math.sin(3.7 * i); parts.append(tube([V((0.205 * math.cos(q), 0.205 * math.sin(q), z_)) for z_ in (0.0, 0.5, 1.02 + w)], [0.044, 0.044, 0.042], paint((0x2f2b27, 0x3a322b, 0x453528)[i % 3], metal=True, rough=0.8), seg=8, n=2, round_ends=False))
    parts += [lathe([(0.0, -0.42), (0.06, -0.42), (0.13, -0.34), (0.165, -0.10), (0.19, 0.02), (0, 0.02)], iron, 28, raw=True, wobble=lambda q, k: 1 + 0.03 * math.sin(5 * q)), lathe([(0.17, 0.02), (0.17, 1.0), (0.0, 0.55)], paint(0x0c0a08, rough=1.0), 28, raw=True)]
    for i, z_ in enumerate((0.02, 0.15, 0.30, 0.43, 0.60, 0.74, 0.90, 1.0)): parts.append(tube([V((0.262 * math.cos(q) * (1 + 0.012 * math.sin(3 * q + i)), 0.262 * math.sin(q), z_ + 0.008 * math.sin(2 * q + i))) for q in np.linspace(0, 6.283, 33)], [(0.030 if i < 7 else 0.042)] * 33, rust(i % 3) if i % 3 == 1 else iron, seg=8, n=1))
    aim(parts, (-0.52, 0, 0.44), (1, -0.02, 0.17)); wooden([(0.42, 0, 0.36), (0.42, -0.02, 0.27), (-0.62, 0, 0.28)], [(0.20, 0.56, 0.10), (0.24, 0.64, 0.09), (0.22, 0.50, 0.09)], PLANKS, turn=3, seed=2); rope_ = paint(0x6b5f45, kind="leather", grain=0.6); [tube([V((x, -0.33, 0.12)), V((x + 0.02, -0.27, 0.48)), V((x + 0.03, 0.0, 0.76 + 0.05 * (x > 0))), V((x + 0.02, 0.27, 0.48)), V((x, 0.33, 0.12))], [0.020] * 5, rope_, seg=8) for x in (-0.30, -0.25, 0.20, 0.25)]
    [ball((x, v, r * 0.9), r, paint(SOOTY[i % len(SOOTY)], kind="ashlar", grain=0.3)) for i, (x, v, r) in enumerate(((0.92, -0.42, 0.14), (1.16, -0.30, 0.13), (1.05, -0.60, 0.13)))]; beam((-1.05, -0.52, 0.04), (0.10, -0.62, 0.06), 0.035, wood[1]); ball((0.16, -0.625, 0.065), (0.10, 0.07, 0.07), paint(0x3c3428, kind="leather", grain=0.9)); barrel(-1.12, -0.24 - 0.22, 0.12, wood[0], iron); sack(-0.86, -0.62, 0.24, paint(0x5c5140), 3); grass_round(((-0.62, -0.38, 0.2), (0.30, -0.38, 0.2), (-1.10, -0.5, 0.13), (1.0, -0.5, 0.2)), seed)


KNOLL = dict(turf=(0x3a3f24, 0x4b5030, 0x5f623c, 0x74734a), soil_=(0x362f24, 0x4a4132), stone=(0x5e4236, 0x5b574a, 0x6a5648))
SICK = dict(greens=(0x2b3519, 0x434f29, 0x5f6838), bark=0x51463a, ground=(0x2e281d, 0x3d3527, 0x3f452a, 0x494a2e))
BIG = {"rocks-2x1": pipes, "rocks-2x2": lambda: tip_(2, 2, 1.55, 71, 150, ((-0.15, 0.25, 1.0), (0.5, -0.1, 0.7))), "rocks-2x2b": grating, "rocks-3x2": lambda: tip_(3, 2, 1.65, 73, 220, ((-0.3, 0.2, 1.0), (0.5, 0.1, 0.8), (0.1, -0.4, 0.5))), "rocks-3x2b": lost_ship, "rocks-3x3": lambda: tip_(3, 3, 2.0, 75, 300, ((0.05, 0.25, 1.0), (-0.55, -0.1, 0.62), (0.55, -0.25, 0.55))), "rocks-3x3b": hero,
       **trees_of("great-tree", 2, 2, seed=44, **SICK), **trees_of("great-tree", 3, 3, seed=49, **SICK), **hills(81, **KNOLL), "crates-2x1": bombard}
GROUNDS = {"plain": yard, "road": boardwalk, "water": sewage, "ford": shallow, "marsh": ooze, "forest": undergrowth, "hill": tip}
THINGS = {**set_of_houses(Shack, VatTower), **set_of_houses(OldBrick, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": heaped, "rocks-2": corner, "rocks-3": outlet, "crates": loot, "crates-2": soup, "crates-3": bathtub, "powder": bombs, "crops": kale, "crops-front": lambda: kale(True), "rubble": lambda: rubble(0x5e4236, 0x5a4d3d, (0x4c3530, 0x573c34, 0x63686a)),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, (0x3a3329, 0x4a4034, 0x2e281f), PLANKS[:3])) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", brick_wall), ("low-wall", lambda n: pieces(n, barricade_arm, barricade_middle)), ("hedge", nettles)) for n in range(16)},
          "detail-1": fish_bone, "detail-2": shards, "detail-3": lost_boot, "detail-4": straw_, "detail-5": candle_end, "detail-6": bricks, "detail-7": weed, "detail-8": lambda: puddle((0x3a4718, 0x5a6828), (0x332d20, 0x433b2a, 0x2a2519), 7)}
