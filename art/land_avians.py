"""The land of the avians: white rock, thin grass and a wind that never stops. Everything here is woven, and nearly everything flutters."""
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
from big import crags, massif, plot, broad_hill, hills, mound, trees_of, ring_grass, moss_on
from land_dwarves import grown, colour, tone
import clay

THIN, CHALK = (0x747f45, 0x8a9050, 0xa09f62), (0xb0a992, 0xc0b9a3, 0xa39b84)
REED, WICKER, DYED = (0xa98d52, 0xb99e63, 0x94773f, 0x7e6536), (0x7b5c38, 0x8d6d44, 0x6a4d2f), (0x8a3f2c, 0x2f6d6b, 0xc0a878, 0xa8742a)
CLOTHS = (0xb0a68c, 0x94713c, 0x7a4636, 0x44696a, 0x565a70, 0x757d52)
def bark_(k=0): return paint((0x8b8069, 0x9b9079, 0x7a705b)[k % 3], kind="leather", grain=0.8)
def pole(k=0): return paint((0x7b5f3e, 0x8a6d49, 0x6b5033)[k % 3], kind="leather", grain=0.8)


# ---------------------------------------------------------------- ground

def crag_lawn():
    """Grass combed flat by the wind, white stone that looks through it, and what falls off those who live here."""
    bare = np.clip(1.1 * waves(901, 0.6) - 1.05, 0, 0.55); h = 0.020 * waves(902, 0.7) + 0.012 * bare; C = blend(colour(0x59552f, 0x6b663a, 0.5 + 0.4 * waves(903, 0.3)), colour(0x7d775c, 0x8f886e, 0.5 + 0.4 * waves(904, 0.15)), bare); land(h, C, tint_paint(0.95)); lawn(82000, 905, THIN, np.clip(1.0 - 1.1 * bare, 0, 1), 0.085, height=h, lean=0.75); lawn(7000, 906, (0xb0a66e, 0xbdb27c), grown(907, 0.5, 0.9, 0.5), 0.15, height=h, lean=0.8)
    stones(210, 908, 0.018, CHALK, np.clip(bare + 0.05, 0, 1), height=h); flats(130, 909, 0.022, (0xb5ad98, 0x6a6658, 0x4f6a72), None, z=0.075, sides=6)


def shell_path():
    """Egg shells, trodden small by every child that was ever hatched here. It crunches, and it is meant to."""
    wear = waves(911, 0.5); h = 0.017 * waves(912, 0.12) + 0.020 * wear; land(h, blend(colour(0x5f5744, 0x766d57, 0.5 + 0.5 * wear), hue(0x4f4630), 0.70 * grown(913, 0.35, 0.8, 0.5)), tint_paint(0.95)); flats(21000, 914, 0.023, (0x857d69, 0x958d79, 0x716a57, 0x80735a, 0x6b746f), np.clip(1.15 - 0.9 * grown(913, 0.35, 0.8, 0.5) + 0.3 * wear, 0.05, 1), z=0.016, sides=6, notch=0.3); stones(420, 915, 0.030, tuple(dim(c, 0.78) for c in CHALK), None, height=h); lawn(3200, 916, THIN, np.clip(grown(917, 0.55, 0.9, 0.0), 0, 1), 0.075, height=h, lean=0.7)


def mountain_mere(): water((0x1f3a42, 0x35565c), 0x9fb4b4, 0.75, 0.10); flats(170, 921, 0.020, (0xb5ad98, 0x6a6658, 0x8d8a78), None, 0.012, 6, 0, 0.3)
def shell_ford(): ford(0x37575c, (0x8d866e, 0x9d967d, 0x746e58), 0x9fb0ac, CHALK)
def reed_bed(): marsh((0x4f4a2e, 0x655e3c), (0x25393a, 0x3c5352), THIN, (0xa98d52, 0xb99e63, 0x94773f), 34000)
def light_wood(): forest_floor((0x4f492c, 0x645c39), THIN, (0x94854c, 0x7c7040, 0xa89a5c, 0x6d6238), 12000, 42000)
def white_down(): highland((0x6d6748, 0x857e5e), THIN, CHALK)


# ---------------------------------------------------------------- basket work, ribbons, feathers

def rods(P, hexes, thick, seed=0):
    """Strands, each in one of some colours."""
    k = np.random.default_rng(abs(seed)).integers(len(hexes), size=len(P)); [strands_object(P[k == i], hair_paint(h, tips=1.15), thick) for i, h in enumerate(hexes) if (k == i).any()]


def weave(at, long, z0, z1, seed, hexes=WICKER, bands=(), step=0.036, apart=0.135, thick=0.021, gaps=(), closed=False):
    """A woven wall: stakes, and rods that pass before one and behind the next. `at(u, out)` is a place along it, `u` from 0 to `long`; `bands` are heights where the rods are dyed, `gaps` (u, z, half, high) stay open."""
    n = max(2, round(long / apart)); n += n % 2 if closed else 0; m = 4 * n + 1; u = np.linspace(0, long, m); rows = np.arange(z0 + step / 2, z1, step); g = np.random.default_rng(seed); out = []
    for j, z in enumerate(rows):
        x, y = at(u, thick * 0.9 * np.cos(math.pi * (u / long * n + j % 2))); out.append(np.stack([x, y, z + 0.006 * np.sin(5 * u + j) + g.normal(0, 0.002)], 1))
    P = np.array(out); dyed = np.array([next((i for i, (a, b) in enumerate(bands) if a <= z <= b), -1) for z in rows])
    def cut(Q):  # where nothing is woven, a rod ends
        for a, h, w, t in gaps:
            hit = (np.abs(u - a) / w) ** 2 + ((Q[..., 2] - h) / t) ** 2 < 1; Q = np.where(hit[..., None], np.nan, Q)
        return Q
    for i in range(-1, len(bands)):
        Q = P[dyed == i]
        if not len(Q): continue
        lines = [r[a:b] for r in cut(Q) for a, b in stretches(~np.isnan(r[:, 0]))]; full = [l for l in lines if len(l) == m]; colours = hexes if i < 0 else (DYED[i % 4],); full and rods(np.array(full), colours, thick, seed + i); [rods(np.array([l]), colours, thick, seed + int(99 * l[0, 0])) for l in lines if 2 < len(l) < m]
    s = (np.arange(n) + 0.0) / n * long if closed else np.linspace(0, long, n + 1); x, y = at(s, 0 * s); keep_ = np.array([not any(abs(a - v) < w * 0.9 for a, h, w, t in gaps if h - t < z0 + 0.05) for v in s]); L = np.stack([np.stack([x, y, np.full(len(s), z)], 1) for z in np.linspace(z0 - 0.03, z1 + 0.03, 4)], 1)[keep_]; rods(L, (0x5d4329, 0x6c5033), 0.022, 3)


def stretches(k):
    """The runs of True: where each starts and ends."""
    e = np.flatnonzero(np.diff(np.concatenate([[0], k.astype(int), [0]]))); return list(zip(e[::2], e[1::2]))


def ribbons(a, b, sag, seed, size=(0.105, 0.16), gap=0.15, hexes=CLOTHS):
    """A line of small prayer cloths between two places, all blown the same way."""
    a, b = np.array(a, float), np.array(b, float); far = np.linalg.norm(b - a); t = np.linspace(0, 1, 13)[:, None]; hang = lambda t: a + (b - a) * t - np.array((0, 0, sag)) * 4 * t * (1 - t); tube([V(p) for p in hang(t)], [0.006] * 13, paint(0x8d8266), seg=5, n=1); n = max(2, int(far / gap)); g = np.random.default_rng(seed); V_, F, C = [], [], []; u, v = np.meshgrid(np.linspace(-0.5, 0.5, 5), np.linspace(0, 1, 7)); e = (b - a) / far
    for i in range(n): c = hang((i + 0.5) / n); w = g.uniform(0, 6); blow = 0.55 * v ** 1.4 * size[1]; P = c + e * (u * size[0])[..., None]; P[..., 0] += blow * 0.8 + 0.010 * np.sin(6 * v + w); P[..., 1] += 0.022 * np.sin(5 * v + 4 * u + w) * v - 0.35 * blow; P[..., 2] -= v * size[1] * 0.86 * g.uniform(0.8, 1.15); k = 35 * i; q = (np.arange(6)[:, None] * 5 + np.arange(4)).ravel() + k; V_.append(P.reshape(-1, 3)); F.append(np.stack([q, q + 1, q + 6, q + 5], 1)); C.append(np.tile(hue(hexes[(i + seed) % len(hexes)]) * g.uniform(0.85, 1.1), (35, 1)))
    solid(np.concatenate(V_), np.concatenate(F), tint_paint(0.9), tint=np.concatenate(C))


def bead_string(a, b, sag, seed, r=0.020, hexes=(0x2f6d6b, 0xb8ab8c, 0x8a3f2c, 0xa8742a)): a, b = np.array(a, float), np.array(b, float); n = max(3, int(np.linalg.norm(b - a) / (2.1 * r))); t = (np.arange(n) + 0.5) / n; [ball(a + (b - a) * u - np.array((0, 0, 4 * sag * u * (1 - u))), (r * (1.25 if i % 4 == 0 else 0.85),) * 3, paint(hexes[(i // 1 + seed) % 4], rough=0.35)) for i, u in enumerate(t)]


def plume(root, along_, long, hexes=(0x5a5f66, 0x8f8a7a), seed=0, wide=0.13, bend=0.12, across=None):
    """One feather, its two halves of a dark and a pale colour towards the tip."""
    root, d = np.array(root, float), np.array(along_, float); d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0.35)) if across is None else np.array(across, float); s /= np.linalg.norm(s); up = np.cross(s, d); n = 46; t = np.linspace(0.08, 1, n); w = wide * long * np.sin(math.pi * np.clip(0.06 + 0.90 * t, 0, 1)) ** 0.65; mid = root + np.outer(t * long, d) + np.outer(bend * long * t ** 2, up); g = np.random.default_rng(abs(seed)); w = w * np.where(g.random(n) < 0.06, 0.7, 1)
    for part, h in ((t < 0.62, hexes[0]), (t >= 0.62, hexes[1])): [strands_object(np.stack([mid, mid + j * s * w[:, None] * 0.6 + d * w[:, None] * 0.55, mid + j * s * w[:, None] + d * w[:, None] * 1.2], 1)[part], hair_paint(h), long * 0.022) for j in (-1, 1)]
    q = np.concatenate([[0], t]); tube([V(root + d * a * long + up * bend * long * a * a) for a in q[::6]], [long * 0.014 * (1.15 - a) for a in q[::6]], paint(0xb3a888, rough=0.5), seg=6, n=1)


def shell_egg(c, r, seed=0, broken=0.0, hexes=(0xb7ad93, 0x7d6f58), lean=(0, 0, 0)):
    """An egg, taller than wide and speckled. A broken one ends in a jagged rim at that share of its height, and is white inside."""
    g = np.random.default_rng(seed); m, k = 60, 34; w = g.uniform(0, 6, 4); top = broken or 1.0; q, t = np.meshgrid(np.linspace(0, 6.283, m, endpoint=False), np.linspace(0, 1, k)); jag = 1 + (0.12 * np.sin(5 * q + w[0]) + 0.10 * np.abs(np.sin(8.5 * q + w[1])) - 0.05) * (broken > 0); h = np.clip(t * top * jag, 0, 1); a = np.arccos(1 - 2 * h); R_ = r * np.sin(a) * (1 - 0.16 * h ** 1.5); X, Y, Z = R_ * np.cos(q), R_ * np.sin(q), 2.62 * r * h; dots = np.clip(1.7 * np.sin(9 * q + 7 * h + w[2]) * np.sin(17 * h + 5 * q + w[3]) - 0.65, 0, 1) + (g.random(q.shape) < 0.05); C = blend(np.tile(hue(hexes[0]), (*q.shape, 1)), hue(hexes[1]), np.clip(dots, 0, 1) * 0.8); i = (np.arange(k - 1)[:, None] * m + np.arange(m)).ravel(); j = (np.arange(k - 1)[:, None] * m + (np.arange(m) + 1) % m).ravel(); F = np.stack([i, j, j + m, i + m], 1); o = [solid(np.stack([X, Y, Z], -1).reshape(-1, 3), F, tint_paint(0.55), tint=C.reshape(-1, 3))]
    if broken: o.append(solid(np.stack([X * 0.95, Y * 0.95, Z * 0.985 + 0.05 * r], -1).reshape(-1, 3), F[:, ::-1], paint(0xb0aa9c, rough=0.7)))
    return place(o, c, lean)


def twigs(P, D, long, thick, hexes, seed, sag=0.0):
    """Sticks through the places P in the directions D, each bent a little."""
    g = np.random.default_rng(seed); n = len(P); D = D / np.linalg.norm(D, axis=1, keepdims=True); l = long * g.uniform(0.55, 1.25, n)[:, None]; u = np.linspace(-0.5, 0.5, 5); w = g.normal(0, 0.05, (n, 3)) * long; rods(np.stack([P + D * l * a + w * (1 - 4 * a * a) - np.array((0, 0, sag)) * 4 * a * a for a in u], 1), hexes, thick, seed)


# ---------------------------------------------------------------- how they build

class ReedHouse(Timbered):
    """Baskets, large and small, that lean on each other: every family begins with one, and weaves the next when somebody hatches."""
    door_at, panes = (0, 0, 1), ((0,),); FLOOR, UPPER = (0x9a8250, 0x8c7546, 0xa78f5c), (0x8c7546, 0x7f693f, 0x99814f); wood = 0x6b5033; edge = (0x5a4229, 0x674d30); worn = (0xb0a27c, 0xa3956f); wreck = REED, (0.05, 0.34, 0.03), "leather"; rafters = (0x6b5033, 0x7b5f3e); low = 0.17

    def baskets(s):
        """Each (x, y, half as wide, half as deep, how much higher than the wall, how high its roof is)."""
        rows, out = s.H, []; W = {1: (((0.0, 0.70),),) * 2, 2: (((-0.52, 0.95), (0.84, 0.64)), ((0.52, 0.95), (-0.86, 0.60))), 3: (((0.0, 0.92), (-1.50, 0.74), (1.50, 0.74)), ((-1.06, 1.18), (1.12, 1.12)))}[s.W]
        for j in range(rows):
            for i, (x, a) in enumerate(W[j % 2]): b = min(a * 1.45, 1.38); y = s.y0 + (b if j == 0 else 1.30 + 2.28 * j); y = min(y, s.y1 - b); out.append((x, y, a, b, (0.0 if i == 0 else -0.24) + 0.10 * j, a * (0.80 if i else 0.92)))
        return out

    def bulge(s, z): return 1.0 - 0.05 * np.cos(math.pi * 2 * (z % STOREY) / STOREY)
    def ring(s, k):
        """The outline of a basket: it starts at the back, where nobody sees the seam."""
        x, y, a, b, *_ = k; return lambda u, out: (x + (a - 0.03 + out) * np.sin(u / a + math.pi), y - (b - 0.03 + out) * np.cos(u / a + math.pi))

    def facing(s, k, x): u = np.clip((x - k[0]) / k[2], -0.99, 0.99); return k[1] - k[3] * math.sqrt(1 - u * u)
    def closed(s, F): s.F = F; super().closed(F)
    def core(s, z): pass

    def front(s, f, z, high, cut):
        if cut:
            for a, b in s.runs(f, 0.29): box((b - a, WALL - 0.05, high), ((a + b) / 2, s.front_y, z + high / 2), paint(0x4a3521), 0); weave(lambda u, out, a=a: (a + u, s.front_y - 0.035 - out), b - a, z, z + high - 0.02, s.seed + f)
            return
        if f: return
        for i, k in enumerate(s.baskets()):
            x, y, a, b, more, _ = k; top = level(s.F) + more; long = 2 * math.pi * a; hole = [(math.pi * a + a * math.asin(max(-0.95, min(0.95, (w - x) / a))), h, r, t) for w, h, r, t in s.holes(i, k)]; m, n = 60, 14; q, t = np.meshgrid(np.linspace(0, 6.283, m), np.linspace(0, 1, n)); skin(x + (a - 0.055) * np.sin(q), y - (b - 0.07) * np.cos(q), s.low + (top - s.low) * t, np.tile(hue(0x3c2b1a), (*q.shape, 1)))
            weave(s.ring(k), long, s.low, top, s.seed + i, WICKER if (i + s.W) % 2 else REED[1:], [(level(g) + 0.86, level(g) + 0.86 + 0.077) for g in range(s.F)] + [(s.low + 0.04, s.low + 0.10)], gaps=hole, closed=True)
            c = max(6, int(a * 9)); w = (np.arange(c) + 0.5) / c * 6.283; [beam((x + (a - 0.10) * math.sin(q), y - (b - 0.14) * math.cos(q), -0.04), (x + (a - 0.08) * math.sin(q), y - (b - 0.11) * math.cos(q), s.low + 0.05), 0.055, pole(j), 0.004) for j, q in enumerate(w)]
            for h in (s.low, top): tube([V((x + (a + 0.004) * math.sin(q), y - (b + 0.006) * math.cos(q), h)) for q in np.linspace(math.pi, 3 * math.pi, 41)], [0.034] * 41, paint(0x7b5f3e, kind="leather", grain=0.9), seg=8, n=1)
            for j, (u, h, r, t) in enumerate(s.holes(i, k)): door = i == 0 and j == 0; s.mouth(u, s.facing(k, u) - 0.02, h, r, t, door or (i + j + s.W) % 3 != 1, door)
        s.doorway(z)

    def foot(s, count=170):
        """Grass round the feet of the baskets, but not before the door."""
        g = np.random.default_rng(s.seed); X, Y = [], []
        for x, y, a, b, *_ in s.baskets()[:s.W if s.W != 1 else 1]: n = int(count * a); q = g.uniform(-1.25, 1.25, n); X.append(x + a * 1.02 * np.sin(q)); Y.append(y - b * 1.02 * np.cos(q) - np.abs(g.normal(0, 0.05, n)))
        x, y = np.concatenate(X), np.concatenate(Y); k = np.abs(x - s.door) > 0.33; s.grass(x[k], y[k])

    def holes(s, i, k):
        """The door and the windows of one basket: (x, height, half as wide, half as high)."""
        x, y, a, b, *_ = k
        if y - b > s.y0 + 0.1: return []
        d = [(s.door, s.low + 0.46, 0.225, 0.43)] if i == 0 else []; at = [x + a * 0.50] if i == 0 and s.W > 1 else [x]
        return d + [(u, level(f) + 0.54, 0.135, 0.165) for f in range(s.F) for u in (at if f == 0 else [x - a * 0.36, x + a * 0.36] if a > 0.8 else [x]) if not (i == 0 and f == 0 and s.W == 1)]

    def mouth(s, x, y, z, r, t, lit, door):
        """A round opening with a rim of twisted reed, and beads in it instead of a door."""
        q = np.linspace(0, 6.283, 31); mesh([(x + r * math.cos(a), y + 0.055, z + t * math.sin(a)) for a in q[:-1]], [tuple(range(30))], paint(0xb07a34, glow=0.32) if lit else paint(0x17110b), smooth=False); tube([V((x + (r + 0.012) * math.cos(a), y - 0.022, z + (t + 0.012) * math.sin(a))) for a in q], [0.034 + 0.006 * math.sin(14 * a) for a in q], paint(REED[0], kind="leather", grain=0.9), seg=9, n=1); g = random.Random(int(99 * x)); n = 8 if door else 3
        for i in range(n): u = (i + 0.5) / n * 2 - 1; h = t * math.sqrt(max(0.02, 1 - u * u)); bead_string((x + u * r * 0.92, y + 0.012, z + h * 0.94), (x + u * r * 0.92, y + 0.004, z - h * (0.80 if door else 0.05) * g.uniform(0.7, 1)), 0, i, 0.014)

    def doorway(s, z):
        """The ladder has two rungs, for guests."""
        x, y = s.door, s.y0; [beam((x + k * 0.17, y - 0.17, -0.03), (x + k * 0.15, y + 0.03, s.low + 0.08), 0.040, pole(1), 0.004) for k in (-1, 1)]; [beam((x - 0.20, y - 0.13 + 0.10 * i, 0.05 + 0.10 * i), (x + 0.20, y - 0.13 + 0.10 * i, 0.05 + 0.10 * i), 0.034, pole(0), 0.004) for i in range(2)]
        for i, (k, l) in enumerate(((-0.62, 0.34), (-0.20, 0.42), (0.20, 0.42), (0.62, 0.34))): plume((x + 0.42 * k, y - 0.035, z + 0.98), (k, -0.25, 1.0), l, ((0x3b5560, 0x9a917c), (0x7a3a2a, 0xa09478))[i % 2], i)

    def roof(s, z):
        """Thatch, combed down and round, with a woven knot on top through which the smoke goes, and lines of cloths from knot to knot."""
        K = s.baskets(); tops = []; order = np.argsort([k[4] + k[5] for k in K]); G = np.random.default_rng(s.seed)
        for i in order:
            x, y, a, b, more, h = K[i]; base = z + more; out = 1.05; form = lambda d: h * (1 - np.clip(d, 0, 2) ** 1.35) ; m, n = 70, 24; q, d = np.meshgrid(np.linspace(0, 6.283, m), np.linspace(0.02, out, n)); wob = lambda q, d: 0.020 * np.sin(5 * q + i) * d; skin(x + d * a * np.cos(q), y + d * b * np.sin(q), base + form(d) + wob(q, d), blend(np.tile(hue(0x5e4a26), (*q.shape, 1)), hue(0x84693a), 0.5 + 0.5 * np.sin(24 * d)))
            c = int(6200 * a * b * 1.35); e, q = np.sqrt(G.uniform(0.01, 1.0, c)) * out * 0.97, G.uniform(0, 6.283, c); l = G.uniform(0.12, 0.24, c) / a; u = np.linspace(0, 1, 4)[None]; r = e[:, None] + l[:, None] * u; turn = q[:, None] + 0.10 * u * G.normal(0.3, 0.5, c)[:, None]; r = np.minimum(r, out + 0.05); step_ = 0.030 * (1 - (e * 5.0) % 1.0); P = np.stack([x + r * a * np.cos(turn), y + r * b * np.sin(turn), base + form(r) + wob(turn, r) + (0.030 + step_ + G.uniform(0, 0.012, c))[:, None] - 0.03 * u ** 2], -1); worn_ = np.sin(2.1 * x + 3 * q) + np.sin(4 * e + i) > 1.0; rods(P[~worn_], REED, 0.0075, i); worn_.any() and rods(P[worn_], (0x6f6a3c, 0x7e7648), 0.0075, i)
            for w, dyed in ((0.36, DYED[(i + s.W) % 4]), (0.42, 0xb8a878), (0.74, DYED[(i + 1) % 4])): tube([V((x + w * a * math.cos(q), y + w * b * math.sin(q), base + form(w) + 0.062)) for q in np.linspace(0, 6.283, 41)], [0.019] * 41, paint(dyed, kind="leather", grain=0.9), seg=7, n=1)
            top = base + h; tops.append((x, y, top + 0.40, a)); lathe([(0.17 * a + 0.05, -0.10), (0.15 * a + 0.04, 0.05), (0.10 * a + 0.06, 0.12)], paint(WICKER[1], kind="leather", grain=0.9), 24, (x, y, top), raw=True); w = np.arange(26) * 2.4; twigs(np.column_stack([x + (0.10 * a + 0.05) * np.cos(w), y + (0.10 * a + 0.05) * np.sin(w), np.full(26, top + 0.12)]), np.column_stack([-np.sin(w), np.cos(w), 0.5 + 0 * w]), 0.24, 0.014, WICKER, i)
            beam((x + 0.05, y + 0.05, top - 0.1), (x, y, top + 0.44), 0.030, pole(i), 0.004); [plume((x, y - 0.02, top + 0.34), (math.sin(t), -0.1, math.cos(t) * 0.9 + 0.3), 0.30, ((0x4a5560, 0x9a917c), (0x7a3a2a, 0xa09478))[i % 2], j) for j, t in enumerate((-0.7, 0.0, 0.7))] if a > 0.8 else None
        tops.sort(key=lambda t: t[1])
        for i, (p, q) in enumerate(zip(tops, tops[1:])): ribbons((p[0], p[1], p[2] - 0.02), (q[0], q[1], q[2] - 0.02), 0.16, i + s.seed)

    def sides(s, z, f): [(box((WALL - 0.05, s.y1 - s.y0 - 0.12, LOW), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), paint(0x4a3521), 0), weave(lambda u, out, k=k: (k * (s.x1 - WALL + 0.02) - k * out, s.y0 + 0.06 + u), s.y1 - s.y0 - 0.12, z, z + LOW, 5 + k)) for k in (-1, 1)]
    def back(s, z, f):
        y = s.back_y; box((2 * s.x1, WALL - 0.05, BACK_LOW), (0, y, z + BACK_LOW / 2), paint(0x4a3521), 0); weave(lambda u, out: (s.x0 + u, y - 0.05 - out), 2 * s.x1, z, z + BACK_LOW - 0.02, 7, REED[1:], [(z + 0.56, z + 0.63)])
        for x in s.bays(f, True): s.mouth(x, y - 0.12, z + 0.44, 0.14, 0.17, False, False)


class NestTower(ReedHouse):
    """One basket on another, and on top of it whoever keeps watch has made a bed."""
    def baskets(s): return [(0.0, (s.y0 + s.y1) / 2, 0.66, 1.06, 0.0, 0.0)]
    def roof(s, z):
        y = (s.y0 + s.y1) / 2; great_nest(0, y, z - 0.02, 0.60, 0.96, 0.30, s.seed, 420, 0.42, 0.017); [shell_egg((a, y + b, z + 0.10), 0.105, i, 0, lean=(6 * i, 9 * i - 8, 0)) for i, (a, b) in enumerate(((-0.14, -0.05), (0.13, 0.05), (0.0, 0.30)))]
        for k in (-1, 1): beam((k * 0.62, y + 0.30, z - 0.1), (k * 0.66, y + 0.30, z + 1.02), 0.036, pole(1), 0.004); plume((k * 0.66, y + 0.28, z + 0.94), (0.3 * k, -0.1, 1), 0.34, (0x3b5560, 0x9a917c), k)
        ribbons((-0.66, y + 0.30, z + 0.98), (0.66, y + 0.30, z + 0.98), 0.14, s.seed)


def great_nest(x, y, z, a, b, high, seed, count, long, thick, hexes=(0x6e553a, 0x86694a, 0x54402c, 0x9a8460, 0x8b8069)):
    """A ring of sticks, laid by something with a beak and a plan."""
    g = np.random.default_rng(seed); q = g.uniform(0, 6.283, count); h = g.random(count) ** 0.8; out = 0.80 + 0.24 * h + g.normal(0, 0.035, count); P = np.column_stack([x + np.cos(q) * a * out, y + np.sin(q) * b * out, z + 0.03 + high * h]); D = np.column_stack([-np.sin(q) * a, np.cos(q) * b, 0 * q]) / a + g.normal(0, 0.28, (count, 3)) * (1, 1, 0.8); twigs(P, D, long, thick, hexes, seed)
    m, n = 60, 16; w, t = np.meshgrid(np.linspace(0, 6.283, m), np.linspace(0, 1, n)); r = np.interp(t, (0, 0.6, 0.82, 1), (0, 0.72, 0.90, 1.02)); Z = np.interp(t, (0, 0.6, 0.82, 1), (0.10, 0.22, 0.95, 0.0)); skin(x + r * a * np.cos(w), y + r * b * np.sin(w), z + high * Z * 0.9, np.tile(hue(0x3a2c1c), (*w.shape, 1))); c = count * 2; q, e = g.uniform(0, 6.283, c), np.sqrt(g.random(c)) * 0.78; P = np.column_stack([x + np.cos(q) * a * e, y + np.sin(q) * b * e, z + high * np.interp(e, (0, 0.72, 0.8), (0.12, 0.24, 0.5))]); twigs(P, np.column_stack([-np.sin(q), np.cos(q), 0.1 * g.normal(size=c)]) + g.normal(0, 0.4, (c, 3)) * (1, 1, 0.3), long * 0.5, 0.008, (0xa79663, 0xb9aa7a, 0x8d7b4c), seed + 1)


def limestone(k=0): return paint(CHALK[k % 3], kind="ashlar", grain=0.3)
def basket(x, y, z, r, high, k=0, lid=False):
    """A round basket of coiled reed."""
    m = [paint(h, kind="leather", grain=0.7) for h in ((WICKER, REED[:3], (0x7e6536, 0x8a7140, 0x6f582e))[k % 3])]; n = max(4, round(high / 0.036)); R_ = lambda t: r * (0.80 + 0.26 * math.sin(2.4 * t + 0.25)); [tube([V((x + R_(j / n) * math.cos(q), y + R_(j / n) * math.sin(q), z + 0.018 + high * j / n)) for q in np.linspace(0, 6.283, 33)], [0.021] * 33, paint(DYED[k % 4], kind="leather", grain=0.7) if j == round(n * 0.6) else m[j % 3], seg=7, n=1, side=(0, 0, 1)) for j in range(n + 1)]; lathe([(R_(0) * 0.97, 0.01), (R_(0.5) * 0.97, high * 0.5), (R_(1) * 0.97, high * 0.97)], paint(0x3c2b1a), 28, (x, y, z), raw=True)
    if lid: [tube([V((x + a * math.cos(q), y + a * math.sin(q), z + high + 0.02 + (R_(1) - a) * 0.45)) for q in np.linspace(0, 6.283, 33)], [0.021] * 33, m[i % 3], seg=7, n=1, side=(0, 0, 1)) for i, a in enumerate(np.arange(0.02, R_(1) + 0.03, 0.036))]; ball((x, y, z + high + 0.05 + R_(1) * 0.45), (0.035, 0.035, 0.035), paint(DYED[(k + 1) % 4], rough=0.5))


def fire_bowl(x, y, z):
    """In a house of straw the fire lives in a bowl, and somebody always sits beside it."""
    [boulder((x + 0.20 * math.cos(q), y + 0.24 * math.sin(q), z + 0.05), (0.10, 0.11, 0.10), i, paint(CHALK[i % 3], kind="ashlar", grain=0.25), 1.0, 0.1) for i, q in enumerate((0.5, 2.6, 4.7))]; lathe([(0, 0.10), (0.16, 0.12), (0.29, 0.22), (0.33, 0.31), (0.30, 0.31), (0.24, 0.22), (0, 0.19)], paint(0x7a4a32, kind="ashlar", grain=0.4), 40, (x, y, z), raw=True); g = random.Random(3); [ball((x + g.uniform(-0.17, 0.17), y + g.uniform(-0.19, 0.19), z + 0.235), (0.05, 0.05, 0.03), paint((0xb4541c, 0x2b211b, 0x8a3c16)[i % 3], glow=(0.9, 0.0, 0.5)[i % 3])) for i in range(16)]; [tube([V((x - 0.16 * math.cos(t), y - 0.18 * math.sin(t), z + 0.26)), V((x + 0.16 * math.cos(t), y + 0.18 * math.sin(t), z + 0.28))], [0.028, 0.024], paint(0x33271d, kind="leather", grain=0.9), seg=9, n=1) for t in (0.4, 1.9)]


def reed_floor(s, z, f):
    """Woven tight, like a basket, and it creaks like one."""
    a, b = 0.115, 0.030
    def draw(X, Y): i = np.floor(X / a); V_ = Y / STRETCH; W_ = V_ + 0.010 * np.sin(math.pi * X / a) * np.where(i % 2 == 0, 1, -1); j = np.floor(W_ / b); t = np.abs((W_ / b) % 1 - 0.5) * 2; over = np.sin(math.pi * ((X / a + j) % 2) / 2) ; k = 0.62 * (1 - t ** 2) + 0.38 * over; C = blend(np.broadcast_to(hue(0x3f301d), (*X.shape, 3)), shades((0x8a7142, 0x7c6439, 0x94804f) if f else (0x7d673e, 0x6f5935, 0x887147), chance(np.floor(X / 0.7 + chance(0, j)), j, s.seed)), 0.25 + 0.85 * k); return C, 0.010 * k
    s.paved(z, f, draw, 0.011, grain=0.0)


def roosts(s, z, f):
    """A perch for every guest, a nest for every child, and nothing on the floor that rolls."""
    y = s.y1 - WALL; wood = (0x7b5f3e, 0x8a6d49, 0x6b5033)
    for i, x in enumerate(s.tiles):
        what = ("fire", "loom", "baskets")[(i + s.W - 1) % 3] if f == 0 else ("nest", "baskets", "nest")[i % 3]
        if what == "fire": fire_bowl(x, y - 0.28, z); s.W > 1 and [beam((x - 0.72, y - 0.16, z + 0.40), (x - 0.40, y - 0.16, z + 0.40), 0.040, pole(1)), *[beam((x + a, y - 0.16, z), (x + a, y - 0.16, z + 0.42), 0.036, pole(0)) for a in (-0.70, -0.42)]]; basket(x + 0.50, y - 0.16, z, 0.11, 0.16, 1)
        elif what == "loom": [beam((x + k * 0.34, y - 0.10, z), (x + k * 0.34, y - 0.05, z + 0.86), 0.045, pole(k)) for k in (-1, 1)]; [beam((x - 0.40, y - 0.08, z + h), (x + 0.40, y - 0.08, z + h), 0.045, pole(1)) for h in (0.14, 0.82)]; n, m = 40, 44; U, W_ = np.meshgrid(np.linspace(-0.30, 0.30, n), np.linspace(0, 1, m)); band = np.floor(W_ * 9 + 0.6 * np.abs(((U / 0.15) % 1) - 0.5)).astype(int) % 5; skin(x + U, y - 0.11 + 0 * U, z + 0.16 + 0.44 * W_, np.array([hue(h) for h in (0x7a4636, 0xb0a68c, 0x44696a, 0x94713c, 0xb0a68c)])[band], tint_paint(0.95)); P = np.stack([np.stack([np.full(24, 0) + x + np.linspace(-0.30, 0.30, 24), np.full(24, y - 0.10), np.full(24, z + h)], 1) for h in (0.58, 0.70, 0.82)], 1); strands_object(P, hair_paint(0xb0a68c), 0.005); basket(x + 0.55, y - 0.20, z, 0.12, 0.15, 0); [ball((x + 0.55 + a, y - 0.20 + b, z + 0.17), (0.05, 0.05, 0.05), paint(DYED[j])) for j, (a, b) in enumerate(((-0.05, 0), (0.05, 0.03), (0, -0.05)))]
        elif what == "baskets": basket(x - 0.34, y - 0.20, z, 0.17, 0.34, 0, True); basket(x + 0.06, y - 0.18, z, 0.15, 0.42, 1, True); basket(x + 0.40, y - 0.20, z, 0.16, 0.26, 2); ball((x + 0.40, y - 0.20, z + 0.25), (0.14, 0.14, 0.04), paint(0xb99148, rough=0.9))
        else: c = x + (0.32 if i == 0 else -0.10); great_nest(c, y - 0.42, z, 0.44, 0.40, 0.20, s.seed + i, 150, 0.32, 0.014); shell_egg((c - 0.08, y - 0.42, z + 0.05), 0.10, i, 0, lean=(8, -12, 0)); ball((c + 0.14, y - 0.40, z + 0.09), (0.18, 0.18, 0.05), paint(CLOTHS[(i + f) % 6]))
    s.rugs(z, f); s.way(z, f); ribbons((s.x0 + 0.3, y - 0.05, z + 0.86), (s.x1 - 0.2, y - 0.05, z + 0.86), 0.05, s.seed, (0.075, 0.11), 0.13)
    for i, (k, side) in enumerate(s.along(f)):
        x, v = side * (s.x1 - 0.27), s.y0 + (k + 1) * DEPTH - 0.05
        if (i + f) % 2: basket(x, v, z, 0.13, 0.24, i, True)
        else: [beam((x, v + k_ * 0.22, z), (x, v + k_ * 0.22, z + 0.36), 0.034, pole(i)) for k_ in (-1, 1)]; beam((x, v - 0.28, z + 0.36), (x, v + 0.28, z + 0.36), 0.038, pole(1)); plume((x, v - 0.1, z + 0.03), (0.5 * -side, -0.5, 0.05), 0.22, seed=i)
def woven_rug(s, z, f):
    """Two round mats of plaited reed. The smaller one belongs to a child and is defended."""
    r = 0.36 + 0.06 * min(s.W, 2) + 0.04 * s.H; mats = ((0.0, 0.0, r, (0x6f6240, 0x5f5232, 0x4b3223)), (-0.80 * r, -0.72 * r, 0.52 * r, (0x6a5e3f, 0x3d4d49, 0x5b4f30))) if s.W > 1 else ((0.0, 0.0, 0.8 * r, (0x6f6240, 0x5f5232, 0x4b3223)),)
    for i, (x, y, r_, hexes) in enumerate(mats):
        a, b, c = (hue(h) for h in hexes)
        def draw(u, v): q = np.arctan2(v, u); far = np.hypot(u, v) / r_; n = np.floor(far * r_ / 0.036); braid = np.sin(q * np.maximum(n, 1) * 6 + 3 * n) * 0.5 + 0.5; t = np.abs((far * r_ / 0.036) % 1 - 0.5) * 2; C = np.where((n % 5 == 3)[..., None], b, a); C = np.where((far > 0.86)[..., None], c, C) * (0.72 + 0.20 * braid + 0.16 * (1 - t ** 2))[..., None]; return C, 0.008 + 0.006 * (1 - t ** 2) + 0.012 * i, far < 1 + 0.012 * np.sin(9 * q)
        s.laid(z, f, 2.1 * r_, 2.1 * r_, draw, (s.tiles[-1] * 0.45 + x, (s.y0 + s.y1) / 2 - 0.25 + y * STRETCH))
ReedHouse.inside, ReedHouse.rugs, ReedHouse.floor = roosts, woven_rug, reed_floor


class RockHouse(ReedHouse):
    """The oldest nests are in the rock itself. Every window was once somebody's first look down."""
    door_at, panes = (0, 1, 2), ((-0.38, 0.38), (0.0,)); stone = CHALK; wreck = CHALK, (0.14, 0.18, 0.09), "ashlar"
    def core(s, z): return House.core(s, z)
    def front(s, f, z, high, cut):
        if cut: return [stonework(CHALK, s.seed + int(9 * a), a, b, s.front_y, -0.02 if f == 0 else z, high + (0.02 if f == 0 else 0), WALL, 0.17, 0.36) for a, b in s.runs(f, 0.29)]
        low = -0.03 if f == 0 else z - 0.01; holes = [(x, z + 0.58, 0.150, 0.185) for x in s.bays(f)] + ([(s.door, z + 0.46, 0.235, 0.44)] if f == 0 else []); n, m = int(90 * s.W), 66; U, H_ = np.meshgrid(np.linspace(s.x0 - 0.02, s.x1 + 0.02, n), np.linspace(low, z + high + 0.01, m)); g = H_ + 0.05 * np.sin(1.3 * U + 1) + 0.02 * np.sin(5 * U); bed_ = (g / 0.235) % 1; layer = np.floor(g / 0.235); jut = 0.045 * np.sin(layer * 2.4 + 1) + 0.03 * np.sin(2.1 * U + layer); ledge = np.exp(-((bed_ - 0.04) / 0.07) ** 2); crack = np.exp(-(np.sin(2.3 * U + 1.9 * layer + 0.3 * np.sin(9 * H_)) / 0.035) ** 2); Y = s.y0 + 0.02 - jut - 0.03 * np.sin(math.pi * bed_) + 0.045 * ledge + 0.04 * crack + 0.008 * np.sin(17 * U) * np.sin(13 * H_)
        C = blend(np.tile(hue(0x938b73), (*U.shape, 1)), hue(0xc0b9a3), np.clip(0.55 + 0.25 * np.sin(layer * 3.1) + 0.2 * np.sin(4 * U + 7 * H_) - 0.1 * bed_, 0, 1)); C = blend(C, hue(0x5d563f), 0.75 * np.clip(ledge + 0.9 * crack, 0, 1)); C = blend(C, hue(0x7d8448), 0.55 * np.clip(np.sin(2.7 * U + layer) * 1.8 - 1.0, 0, 1) * (bed_ > 0.75)); keep_ = np.ones(U.shape, bool)
        for x, h, r, t in holes: keep_ &= ((U - x) / (r + 0.01)) ** 2 + ((H_ - h) / (t + 0.01)) ** 2 > 1
        skin(U, Y, H_, C, tint_paint(0.95), keep=keep_); box((2 * s.x1 - 0.06, 0.02, high), (0, s.y0 + 0.10, z + high / 2), paint(0x2c2618), 0)
        for i, (x, h, r, t) in enumerate(holes): s.mouth(x, s.y0 - 0.02, h, r, t, t > 0.3 or (3 * i + 2 * f + s.W) % 4 != 1, t > 0.3)
        g = np.random.default_rng(s.seed + f)
        for i, (x, h, r, t) in enumerate(holes):
            if t < 0.3 and i % 2 == f % 2: q = g.uniform(0, 6.283, 46); e = g.uniform(0.6, 1.05, 46); twigs(np.column_stack([x + 0.24 * e * np.cos(q), s.y0 - 0.09 + 0.11 * e * np.sin(q), h - t - 0.05 + 0.05 * g.random(46)]), np.column_stack([-np.sin(q), 0.6 * np.cos(q), 0.1 * g.normal(size=46)]), 0.24, 0.013, WICKER, i)
        if f == 0: s.doorway(z)
        if f: ribbons((s.x0 + 0.05, s.y0 - 0.14, z + 0.12), (s.x1 - 0.05, s.y0 - 0.14, z + 0.10), 0.10, s.seed, (0.085, 0.13), 0.14)

    def foot(s, count=170): return House.foot(s, count)
    def sides(s, z, f): [stonework(CHALK, 7 + k, s.y0 + 0.04, s.y1 - 0.04, k * (s.x1 - WALL / 2), z, LOW, WALL, 0.17, 0.36, axis=1) for k in (-1, 1)]
    def back(s, z, f):
        stonework(CHALK, s.seed, s.x0, s.x1, s.back_y, z, BACK_LOW, WALL, 0.17, 0.36)
        for x in s.bays(f, True): s.mouth(x, s.back_y - WALL / 2 - 0.055, z + 0.44, 0.13, 0.16, False, False)

    def roof(s, z):
        """Thatch pulled low over the rock, like a hat in the wind. On the ridge lives somebody small who was here first."""
        mid = (s.y0 + s.y1) / 2; r = Roof(z, Wing("x", mid, (s.y1 - s.y0) / 2 + 0.08, -s.x1 - 0.07, s.x1 + 0.07, 0.62, hip=0.80)); r.straw((0x93793f, 0xa88d50, 0xbda263, 0x53411f), s.seed, 0.095, 1700, 0x8a7b52, back=0.60, courses=5); top = z + 0.62 + 0.10
        nx = 0.28 if s.W == 2 else -0.72; great_nest(nx, mid, top, 0.27, 0.36, 0.15, s.seed, 230, 0.27, 0.013); [shell_egg((nx + a, mid + b, top + 0.09), 0.060, i, 0, lean=(9 * i - 6, 10 - 9 * i, 0)) for i, (a, b) in enumerate(((-0.07, 0.03), (0.06, 0.05), (0.02, -0.08)))]
        P = (s.x1 - 0.55, mid + 0.02, top); beam((P[0], P[1], P[2] - 0.05), (P[0], P[1], P[2] + 0.62), 0.036, pole(1)); [plume((P[0], P[1], P[2] + 0.58), (math.sin(t), -0.1, math.cos(t)), 0.26, ((0x4a5560, 0x9a917c), (0x7a3a2a, 0xa09478))[i % 2], i) for i, t in enumerate((-0.5, 0.1, 0.7))]; ribbons((P[0], P[1], P[2] + 0.56), (s.x0 + 0.62, s.y0 + 0.15, z + 0.30), 0.12, 2)


# ---------------------------------------------------------------- what grows

def hanging_nest(top, long, r, seed):
    """The weavers' children learn on these. The hole is below, so that nothing falls in but themselves."""
    x, y, z = top; c = z - long - r; tube([V((x, y, z)), V((x + 0.01, y, c + r))], [0.008, 0.012], paint(0x8b7a4a), seg=6, n=2); lathe([(0.02, r * 1.25), (r * 0.55, r * 0.95), (r * 0.93, r * 0.2), (r * 0.85, -r * 0.6), (r * 0.42, -r * 0.95)], paint(0x5e4a26, rough=1.0), 20, (x, y, c)); g = np.random.default_rng(seed); n = 260; d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); e = np.cross(d, g.normal(size=(n, 3))); e /= np.linalg.norm(e, axis=1, keepdims=True); t = np.linspace(-0.8, 0.8, 7)[None, :, None]; P = (d[:, None] * np.cos(t) + e[:, None] * np.sin(t)) * np.array((r, r, r * 1.15)); rods(P + (x, y, c), REED, 0.0085, seed); ball((x - r * 0.25, y - r * 0.86, c - r * 0.10), (r * 0.36, r * 0.22, r * 0.40), paint(0x17110b))


def weaver_tree(x, y, high, seed, spread=0.28, nests=5):
    g = random.Random(seed); tree(x, y, high, seed, (0x5f6b34, 0x7d8646, 0xa09f5c), 0x8b8069, spread, 0.46, 10, 0.024, 0.030, 430)
    for i in range(nests): q = 6.283 * (i + 0.3 * g.random()) / nests + 0.4; r = high * spread * g.uniform(0.60, 0.95); hanging_nest((x + math.cos(q) * r, y + math.sin(q) * r - 0.12, high * g.uniform(0.54, 0.66)), g.uniform(0.05, 0.22), g.uniform(0.085, 0.120), seed + i)


def forest():
    """Trees that were asked. Most of them said yes."""
    weaver_tree(-0.32, 0.62, 2.75, 281, 0.25, 6); weaver_tree(0.42, 0.30, 2.25, 283, 0.24, 5); weaver_tree(-0.10, -0.22, 1.65, 285, 0.26, 4); tufts(330, 286, hexes=THIN); [plume((x, y, 0.03), (a, b, 0.12), 0.22, k, i) for i, (x, y, a, b, k) in enumerate(((0.42, -0.45, 1, 0.3, (0x4a5560, 0x9a917c)), (-0.55, -0.35, -0.6, -0.5, (0x7a3a2a, 0xa09478))))]


def millet(front=False, seed=29):
    """Millet, for everybody. Theft from this field is an honoured sport with rules."""
    x, y, l, n = field(0.86, 1500, seed, front); g = np.random.default_rng(seed); c = len(x); lean = g.normal((0.06, -0.02), 0.05, (c, 2)) + leaning(x, y, seed); t = np.linspace(0, 1, 6)[None]; S = np.stack([x[:, None] + lean[:, :1] * t * l[:, None], y[:, None] + lean[:, 1:] * t * l[:, None], l[:, None] * 0.88 * t], -1); rods(S, (0x8b8a4a, 0x9c9654, 0x777a40), 0.0068, seed); tip = S[:, -1]; q = g.uniform(-0.9, 0.9, c); d = np.column_stack([np.cos(q) * np.where(g.random(c) < 0.8, 1, -1), np.sin(q) * 0.6 - 0.35, 0 * q]); u = np.linspace(0, 1, 7)[None]; long = g.uniform(0.15, 0.24, c)[:, None]
    H = tip[:, None] + d[:, None] * (0.55 * long * np.sin(1.7 * u))[..., None] + np.array((0, 0, 1.0)) * (long * (0.42 * np.sin(2.2 * u) - 0.55 * u ** 2))[..., None]; k = g.integers(3, size=c); [strands_object(H[k == i], hair_paint(h, tips=1.2), 0.030) for i, h in enumerate((0xa9803a, 0xb99148, 0x94702f))]
    m = 26; a = g.integers(1, 6, (c, m)); base = np.take_along_axis(H, a[..., None].repeat(3, 2), 1); e = g.normal(size=(c, m, 3)); e /= np.linalg.norm(e, axis=2, keepdims=True); W = (base[:, :, None] + e[:, :, None] * np.linspace(0.010, 0.050, 3)[None, None, :, None]).reshape(-1, 3, 3); strands_object(W, hair_paint(0xc4a45c), 0.0050); v = g.integers(1, 4, c); b = S[np.arange(c), v]; f = np.column_stack([np.cos(q * 3), np.sin(q * 3), 0 * q]); L = b[:, None] + f[:, None] * (0.24 * u)[..., None] + np.array((0, 0, 1.0)) * (0.16 * np.sin(2.4 * u))[..., None]; strands_object(L, hair_paint(0x848a48), 0.013)
    if not front: soil((0x574a2f, 0x6a5b3b))


# ---------------------------------------------------------------- walls

def hurdle_arm(axis, way, reach):
    """Hurdles of reed between poles, with a string of beads that tells the wind where to stop."""
    L = reach or LENGTH[axis] / 2; put = lambda u, v, z: V(along(axis, u * way, v, z)); long = L - (0.03 if reach else 0); weave(lambda u, out: tuple(along(axis, u * way, out + 0.0, 0)[:2]), long, 0.05, 0.50, 60 + 2 * axis + way, WICKER if axis else REED[1:], [(0.36, 0.42)], thick=0.024)
    for u in ([L * 0.52] if axis == 0 else [L * 0.36, L * 0.74]) + ([L - 0.02] if reach else []): tube([put(u, 0, -0.03), put(u + 0.01, 0, 0.40), put(u, 0, 0.66)], [0.034, 0.031, 0.027], pole(axis), seg=10, n=2); a = put(u, 0, 0.64); plume(a, (0.35, -0.25, 1), 0.24, ((0x3b5560, 0x9a917c), (0x7a3a2a, 0xa09478))[int(9 * u) % 2], int(9 * u))
    tube([put(0, 0, 0.515), put(long / 2, 0, 0.525), put(long, 0, 0.515)], [0.034] * 3, paint(REED[0], kind="leather", grain=0.9), seg=9, n=2); grass_line(axis, 0, (L + 0.03) * way, 0.09, 110, 950 + 2 * axis + way, 0.10)
    s = -1; u0, u1 = (0.05, L * 0.52) if axis == 0 else (0.05, L * 0.36); bead_string(put(u0, s * 0.055, 0.47), put(u1, s * 0.055, 0.47), 0.10, axis, 0.017)


def hurdle_middle(sides):
    if straight(sides) and sides: return
    for x in ((-0.44, 0.44) if not sides else (0,)): tube([V((x, 0, -0.03)), V((x + 0.01, 0, 0.4)), V((x, 0, 0.80))], [0.050, 0.044, 0.038], pole(1), seg=12, n=2); [tube([V((x + 0.052 * math.cos(q), 0.052 * math.sin(q), h)) for q in np.linspace(0, 6.283, 13)], [0.015] * 13, paint(DYED[i % 4], kind="leather", grain=0.8), seg=7, n=1) for i, h in enumerate((0.60, 0.63, 0.66))]; [plume((x, 0, 0.76), (math.sin(t), -0.2, math.cos(t)), 0.32, ((0x3b5560, 0x9a917c), (0x7a3a2a, 0xa09478), (0x3b5560, 0x9a917c))[i], i) for i, t in enumerate((-0.6, 0, 0.6))]


def hurdles(sides): pieces(sides, hurdle_arm, hurdle_middle)


# ---------------------------------------------------------------- big things

def roc_nest(seed=291):
    """The great roc was hatched here, and one brother, who is not spoken of. The third egg has been warm since the spring."""
    p = plot(3, 2); y = p.mid + 0.02; patch(4.5, 4.9, (0x59552f, 0x8d876f, 0xa29b82), seed, 5200, 0.045, shape=lambda u, v: (u, v + p.mid)); g = np.random.default_rng(seed); chalk = [paint(h, kind="ashlar", grain=0.3) for h in CHALK]
    for i, (a, b, s, f) in enumerate(((-1.62, -1.25, 0.42, 0.7), (1.55, -1.35, 0.48, 0.8), (-1.75, 0.75, 0.46, 1.1), (1.80, 0.60, 0.40, 1.0), (0.15, 1.90, 0.55, 0.9), (0.55, -1.95, 0.26, 0.6))): tor((a, y + b, 0.12), (s, s * 1.2, s * f), seed + i, chalk[i % 3])
    great_nest(0, y, 0.02, 1.70, 1.98, 0.74, seed, 1500, 1.15, 0.036); great_nest(0, y, 0.30, 1.72, 2.0, 0.46, seed + 5, 700, 0.75, 0.022)
    shell_egg((0.62, y + 0.50, 0.18), 0.43, 3, 0, lean=(4, 14, 0)); shell_egg((-0.62, y + 0.62, 0.16), 0.46, 5, 0.52, lean=(-5, -12, 20)); shell_egg((-0.05, y - 0.72, 0.18), 0.40, 8, 0.36, lean=(10, 8, 70))
    for i, (a, b, r, w) in enumerate(((-0.95, -0.45, 0.13, 0.5), (0.55, -0.55, 0.11, 0.45), (-0.42, -0.28, 0.09, 0.4), (0.95, -0.25, 0.08, 0.5), (0.95, -2.12, 0.12, 0.4), (-0.75, -2.18, 0.09, 0.45))): shell_egg((a, y + b, 0.16 if b > -1.5 else 0.0), r, 20 + i, w, lean=(30 * i, 160 + 25 * i, 0) if i % 2 else (20, 10, 0))
    for i, (a, b, tx, long, k) in enumerate(((-1.30, 1.05, -0.45, 1.25, 0), (-1.02, 1.42, -0.12, 1.45, 1), (1.32, 1.05, 0.40, 1.20, 0), (1.52, -0.55, 0.62, 0.85, 1), (-1.60, -0.45, -0.72, 0.80, 0))): plume((a, y + b, 0.45), (tx, -0.05, 1), long, ((0x4a5560, 0xa39a84), (0x6b4a34, 0xa89c80))[k], seed + i, 0.14)
    P = [(-1.95, 1.75, 1.95), (0.35, 2.15, 2.35), (1.98, 1.35, 1.80), (-1.98, -1.30, 1.25), (1.98, -1.60, 1.15)]
    for i, (a, b, h) in enumerate(P): tube([V((a, y + b, -0.05)), V((a * 0.99, y + b, h * 0.5)), V((a, y + b, h))], [0.050, 0.044, 0.034], pole(i), seg=10, n=2); [plume((a, y + b, h - 0.03), (math.sin(t), -0.1, math.cos(t)), 0.34, (0x3b5560, 0x9a917c), i) for t in (-0.5, 0.3)]
    q = lambda i, k=0.0: (P[i][0], y + P[i][1], P[i][2] - 0.08 - k); ribbons(q(0), q(1), 0.30, 1, (0.15, 0.22), 0.20); ribbons(q(1), q(2), 0.28, 3, (0.15, 0.22), 0.20); ribbons(q(0), q(3), 0.30, 2, (0.13, 0.19), 0.19); ribbons(q(2), q(4), 0.30, 4, (0.13, 0.19), 0.19); ring_grass(p, seed, 90)


def needle(seed=292):
    """A white rock with a lodger on top, who does not want to be disturbed and says so."""
    p = plot(2, 1); y = p.mid + 0.08; ledges((-0.30, y), ((0.80, 0.72, 0.42), (0.66, 0.62, 0.42), (0.56, 0.54, 0.40)), seed); ledges((0.88, y - 0.10), ((0.46, 0.52, 0.34), (0.36, 0.40, 0.26)), seed + 3); great_nest(-0.32, y + 0.02, 1.16, 0.58, 0.62, 0.26, seed, 300, 0.42, 0.017); [shell_egg((-0.32 + a, y + b, 1.24), 0.115, i, 0, lean=(5, 9 - 14 * i, 0)) for i, (a, b) in enumerate(((-0.12, 0.0), (0.14, 0.08)))]; [plume((0.10, y + 0.12, 1.24), (0.7, -0.1, 0.8), 0.40, (0x3b5560, 0x9a917c), 2)]; beam((0.90, y, 0.5), (0.92, y, 1.45), 0.040, pole(1)); ribbons((0.14, y - 0.10, 1.30), (0.92, y, 1.42), 0.12, 5); ring_grass(p, seed, 110)


def ledges(at, layers, seed, hexes=(0xa39b84, 0xb0a992, 0xc0b9a3, 0x989079), z=0.0, grassy=True):
    """White rock in beds, one on the other, each cracked across and a little smaller or larger than the one below. Returns the height of every ledge."""
    g = np.random.default_rng(seed); out = []
    for i, (a, b, h) in enumerate(layers):
        n = max(5, int((a + b) * 4.6)); q0 = g.uniform(0, 6); dx, dy = g.normal(0, 0.04, 2) * a; m = [paint(k, kind="ashlar", grain=0.3) for k in hexes]
        for j in range(n): q = q0 + 6.283 * j / n; broken((at[0] + dx + a * 0.66 * math.cos(q), at[1] + dy + b * 0.66 * math.sin(q), z + h * 0.48), (a * 0.44, b * 0.46, h * 0.56), int(seed + 31 * i + j), m[(i + j) % 4], 0.0, 0.10, 1)
        broken((at[0] + dx, at[1] + dy, z + h * 0.50), (a * 0.72, b * 0.72, h * 0.55), seed + 31 * i + 29, m[(i + 2) % 4], 0.0, 0.10, 1); z += h; out.append(z)
        if grassy: c = int(620 * (a + b)); q, d = g.uniform(0, 6.283, c), g.uniform(0.62, 1.0, c); blades(np.column_stack([at[0] + dx + a * d * np.cos(q), at[1] + dy + b * d * np.sin(q), np.arange(c), g.uniform(0.4, 1.2, c), g.integers(3, size=c)])[np.sin(3 * q + i) > -0.1], THIN, 0.085, seed=seed + i, base=np.full(c, z - 0.03)[np.sin(3 * q + i) > -0.1])
    return out


def wind_harp(seed=293):
    """It plays by itself. In a storm it can be heard as far as the giants, who hum along."""
    p = plot(2, 2); y = p.mid; ledges((0.0, y), ((1.18, 1.75, 0.46), (0.88, 1.25, 0.42)), seed); z = 0.86; m = pole(1); a = [V((-0.70, y + 0.10, z - 0.1)), V((-0.86, y + 0.05, z + 0.75)), V((-0.55, y, z + 1.45)), V((0.05, y - 0.02, z + 1.70)), V((0.72, y, z + 1.92))]; tube(a, [0.090, 0.080, 0.070, 0.060, 0.035], paint(0x9b9079, kind="leather", grain=0.7), seg=14); b = [V((-0.72, y + 0.08, z)), V((0.0, y - 0.02, z + 0.12)), V((0.62, y - 0.04, z + 0.52)), V((0.80, y, z + 1.05))]; tube(b, [0.10, 0.12, 0.095, 0.050], paint(0x8b8069, kind="leather", grain=0.7), seg=14); beam((0.80, y, z + 1.0), (0.72, y, z + 1.92), 0.060, m)
    from kit import spline
    T1, T2 = [V(q[:3]) for q in spline([tuple(q) for q in a[1:]], 12)], [V(q[:3]) for q in spline([tuple(q) for q in b], 12)]; n = 13; string = paint(0xc0b48e, rough=0.4)
    for i in range(n): t = (i + 0.6) / n; tube([T1[int(t * (len(T1) - 1))], T2[int(t * (len(T2) - 1))]], [0.0075] * 2, string, seg=6, n=1)
    [bead_string(tuple(T1[int(t * (len(T1) - 1))]), tuple(T1[int(t * (len(T1) - 1))] - V((0, 0.06, 0.34 + 0.1 * (i % 2)))), 0, i, 0.024) for i, t in enumerate((0.1, 0.34, 0.62, 0.86))]; [plume(tuple(a[-1]), (math.sin(t), -0.1, math.cos(t)), 0.46, ((0x3b5560, 0x9a917c), (0x7a3a2a, 0xa09478))[i % 2], i) for i, t in enumerate((-0.2, 0.5, 1.1))]; [plume((-0.70, y - 0.02, z + 1.30), (math.sin(t), -0.2, math.cos(t)), 0.34, ((0x7a3a2a, 0xa09478), (0x3b5560, 0x9a917c))[i % 2], i) for i, t in enumerate((-1.3, -0.7))]
    ribbons(tuple(a[-1] - V((0, 0, 0.1))), (1.22, y - 1.30, 0.75), 0.10, 3); beam((1.22, y - 1.30, -0.03), (1.22, y - 1.30, 0.80), 0.040, pole(0)); [shell_egg((x, v, 0), r, i, 0.4, lean=(12, 160 * i, 0)) for i, (x, v, r) in enumerate(((-0.95, y - 1.75, 0.10), (-0.70, y - 1.95, 0.08)))]; ring_grass(p, seed, 100)


def great_cliff(seed=294):
    """Every ledge has a family, and every family looks down on the next. That is not meant unkindly; it is the view."""
    p = plot(3, 3); y = p.mid + 0.45; top = ledges((0.10, y + 0.15), ((2.02, 2.65, 0.52), (1.72, 2.15, 0.55), (1.30, 1.62, 0.58), (0.92, 1.12, 0.52)), seed); ledges((-1.45, p.mid - 2.25), ((0.62, 0.70, 0.36), (0.42, 0.48, 0.24)), seed + 9)
    N = ((0.12, y + 0.20, top[3] - 0.04, 0.66, 0.22), (-1.05, y - 0.95, top[1] - 0.05, 0.42, 0.18), (1.12, y - 1.05, top[1] - 0.05, 0.46, 0.18), (0.10, y - 1.95, top[0] - 0.05, 0.44, 0.17), (1.45, y + 0.35, top[1] - 0.05, 0.38, 0.17), (-1.45, p.mid - 2.25, 0.56, 0.36, 0.16))
    for i, (a, b, z, r, h) in enumerate(N): great_nest(a, b, z, r, r * 1.10, h, seed + i, int(520 * r), 0.36, 0.015); [shell_egg((a + r * 0.30 * math.cos(2.2 * j + i), b + r * 0.3 * math.sin(2.2 * j + i), z + 0.05), 0.085 + 0.05 * (i == 0), 10 * i + j, 0.5 * (i % 3 == 2 and j == 1), lean=(6 * j, 9 - 8 * j, 0)) for j in range((3, 2, 2, 3, 1, 2)[i])]
    for a, b, z0, z1, l in ((0.62, y - 2.62, 0.0, top[0], 0.24), (-0.42, y - 1.78, top[0], top[1], 0.22), (0.58, y - 1.32, top[1], top[2], 0.20)): [beam((a + k * 0.13, b - l, z0 - 0.02), (a + k * 0.12, b + l, z1 + 0.22), 0.036, pole(k)) for k in (-1, 1)]; [beam((a - 0.15, b - l + 2 * l * t, z0 + (z1 + 0.22 - z0) * t), (a + 0.15, b - l + 2 * l * t, z0 + (z1 + 0.22 - z0) * t), 0.028, pole(1)) for t in np.linspace(0.10, 0.92, 6)]
    P = [(0.62, y + 0.9, top[3] + 1.0), (-1.85, y - 1.0, top[0] + 1.05), (1.98, y - 1.1, top[0] + 1.0), (-1.95, p.mid - 2.6, 1.3), (2.0, p.mid - 2.7, 1.15)]; foot = (top[3] - 0.2, top[0] - 0.3, top[0] - 0.3, 0, 0); [(beam((a, b, f), (a, b, h), 0.045, pole(i)), [plume((a, b, h - 0.03), (math.sin(t), -0.1, math.cos(t)), 0.34, ((0x3b5560, 0x9a917c), (0x7a3a2a, 0xa09478))[i % 2], i) for t in (-0.4, 0.4)]) for i, ((a, b, h), f) in enumerate(zip(P, foot))]; at = lambda i: (P[i][0], P[i][1], P[i][2] - 0.06); [ribbons(at(i), at(j), 0.26, i + 2 * j, (0.125, 0.18), 0.18) for i, j in ((0, 1), (0, 2), (1, 3), (2, 4))]
    g = np.random.default_rng(seed); [shell_egg((g.uniform(-0.9, 1.5), p.mid - 2.6 + g.uniform(-0.5, 0.3), 0), g.uniform(0.06, 0.10), i, 0.45, lean=(20, 170 * (i % 2), 0)) for i in range(5)]; ring_grass(p, seed, 100)


def glider(seed=5):
    """For the children, until the feathers come. The adults use it only after a wedding."""
    y = 0.06; n = 15
    for k in (-1, 1):
        tip = V((k * 1.28, y + 0.30, 0.34)); root = V((k * 0.10, y + 0.16, 0.40)); mid = V((k * 0.62, y + 0.40, 0.50)); tube([root, mid, tip], [0.034, 0.030, 0.018], pole(1), seg=9); L = [root.lerp(mid, t * 2) if t < 0.5 else mid.lerp(tip, t * 2 - 1) for t in np.linspace(0, 1, n)]; E = [p + V((k * (0.02 + 0.22 * t ** 2), -0.72 + 0.34 * t ** 2, -0.14 - 0.02 * t)) for p, t in zip(L, np.linspace(0, 1, n))]; U = np.array([[list(a.lerp(b, w) + V((0, 0, 0.03 * math.sin(3.1 * w)))) for w in np.linspace(0, 1, 9)] for a, b in zip(L, E)]); j = (np.arange(n) + 0) % 4; C = np.repeat(np.array([hue(h) for h in (0xb0a68c, 0xa89c80, 0x7a4636, 0xb0a68c)])[j][:, None], 9, 1); skin(U[..., 0], U[..., 1], U[..., 2], C, tint_paint(0.95)); [tube([a + V((0, 0, 0.012)), a.lerp(b, 0.5) + V((0, 0, 0.045)), b + V((0, 0, 0.012))], [0.010, 0.009, 0.006], pole(0), seg=6, n=2) for a, b in list(zip(L, E))[::2]]; [plume(tuple(L[-1].lerp(E[-1], t)), (k * 1.0, -0.35 - 0.4 * t, 0.02), 0.26, ((0x3b5560, 0x9a917c), (0x7a3a2a, 0xa09478))[i % 2], i) for i, t in enumerate((0.1, 0.4, 0.7))]
    tube([V((0, y + 0.42, 0.40)), V((0, y - 0.10, 0.36)), V((0, y - 0.78, 0.22))], [0.042, 0.040, 0.026], pole(2), seg=10); [plume((0, y - 0.72, 0.23), (t, -1, 0.05), 0.32, (0x3b5560, 0x9a917c), i) for i, t in enumerate((-0.45, 0, 0.45))]; [(beam((x - 0.12, v, 0), (x + 0.02, v, 0.36), 0.036, pole(0)), beam((x + 0.12, v, 0), (x - 0.02, v, 0.36), 0.036, pole(2))) for x, v in ((-0.55, y + 0.26), (0.55, y + 0.26), (0.0, y - 0.40))]; grass_round(((-0.55, y, 0.3), (0.55, y, 0.3), (0, y - 0.4, 0.25)), seed)


def market(seed=1): basket(-0.32, 0.18, 0, 0.27, 0.50, 0, True); basket(0.26, 0.24, 0, 0.25, 0.42, 1, True); basket(0.50, -0.18, 0, 0.19, 0.26, 2); basket(-0.02, -0.24, 0, 0.21, 0.24, 1); ball((-0.02, -0.24, 0.235), (0.19, 0.19, 0.05), paint(0xb99148, rough=0.9)); [ball((0.50 + a, -0.18 + b, 0.27), (0.06, 0.06, 0.055), paint((0x8a3f2c, 0x94713c, 0x7a5a34)[i % 3], rough=0.5)) for i, (a, b) in enumerate(((-0.08, 0), (0.06, 0.05), (0.03, -0.08), (-0.03, 0.09)))]; grass_round(((-0.32, 0.06, 0.28), (0.26, 0.10, 0.26), (0.5, -0.26, 0.2), (0, -0.32, 0.2)), seed)
def feather_bales(seed=2):
    """Moulted, sorted, bundled. The barrow folk pay in silver for the grey ones."""
    for i, (x, y, z, k) in enumerate(((-0.34, 0.20, 0.02, 0), (0.30, 0.22, 0.02, 1), (-0.02, 0.20, 0.27, 0), (0.12, -0.26, 0.02, 1))): h = ((0x4a5560, 0x9a917c), (0x6b4a34, 0xa89c80))[k]; g = np.random.default_rng(i + seed); [plume((x - 0.30, y + 0.12 * math.cos(q) * r, z + 0.13 + 0.11 * math.sin(q) * r), (1, 0.10 * math.cos(q) * r, 0.10 * math.sin(q) * r), 0.60 * g.uniform(0.85, 1.1), h, 9 * i + j, 0.10, 0.03) for j, (q, r) in enumerate(zip(g.uniform(0, 6.283, 15), np.sqrt(g.random(15))))]; ball((x + 0.0, y, z + 0.13), (0.26, 0.11, 0.10), paint(h[0])); [tube([V((x + a, y + 0.135 * math.cos(q), z + 0.13 + 0.125 * math.sin(q))) for q in np.linspace(0, 6.283, 19)], [0.016] * 19, paint(DYED[(i + j) % 4]), seg=6, n=1) for j, a in enumerate((-0.12, 0.06))]
    grass_round(((-0.34, 0.08, 0.32), (0.30, 0.10, 0.32), (0.12, -0.34, 0.3)), seed)
def egg_crate(seed=3):
    """Not to be stacked, dropped, warmed or spoken to."""
    [box((0.92, 0.05, 0.07), (-0.05, 0.15 + k * 0.30, 0.05 + 0.13 * j), (pole(j + (k > 0))), 0.012) for k in (-1, 1) for j in range(3)]; [box((0.05, 0.62, 0.07), (-0.05 + k * 0.44, 0.15, 0.10 + 0.13 * j), pole(j), 0.012) for k in (-1, 1) for j in range(3)]; great_nest(-0.05, 0.15, 0.04, 0.40, 0.26, 0.22, seed, 120, 0.26, 0.010, REED); [shell_egg((-0.05 + a, 0.15 + b, 0.12), 0.115, i, 0, h, lean=(6 * i - 8, 11 - 7 * i, 0)) for i, (a, b, h) in enumerate(((-0.24, 0.05, (0xb7ad93, 0x7d6f58)), (0.02, 0.10, (0x8fa09a, 0x55605c)), (0.26, 0.04, (0xb7ad93, 0x7d6f58)), (-0.08, -0.12, (0xa58d70, 0x6a4d34)), (0.18, -0.14, (0x8fa09a, 0x55605c))))]; basket(0.58, -0.22, 0, 0.17, 0.24, 2, True); grass_round(((-0.05, -0.18, 0.46), (0.58, -0.30, 0.18)), seed)


def fire_eggs(seed=1):
    """Laid by something in the south that nests in chimneys. They are kept cool, turned twice a day, and apologised to."""
    x, y = 0.0, 0.10; great_nest(x, y, 0.0, 0.56, 0.42, 0.24, seed, 260, 0.36, 0.013, REED); g = np.random.default_rng(seed)
    for i, (a, b, r, up) in enumerate(((-0.28, 0.10, 0.17, 0.10), (0.06, 0.16, 0.19, 0.12), (0.34, 0.04, 0.16, 0.10), (-0.12, -0.14, 0.16, 0.10), (0.20, -0.18, 0.15, 0.10))):
        shell_egg((x + a, y + b, up), r, i, 0, (0x6a2a1a, 0x2e1712), lean=(5 * i - 9, 10 - 6 * i, 0)); q0 = g.uniform(3.6, 5.6)
        for j in range(3): q = q0 + 0.5 * j; t = np.linspace(0.25, 0.80, 7); tube([V((x + a + 1.01 * r * math.sin(math.acos(1 - 2 * h)) * (1 - 0.16 * h ** 1.5) * math.cos(q + 0.16 * math.sin(9 * h + j)), y + b + 1.01 * r * math.sin(math.acos(1 - 2 * h)) * (1 - 0.16 * h ** 1.5) * math.sin(q + 0.16 * math.sin(9 * h + j)), up + 2.62 * r * h)) for h in t], [0.004, 0.008, 0.010, 0.009, 0.010, 0.007, 0.003], paint(0xe07a24, glow=1.6), seg=6, n=1)
    tube([V((x + 0.62 * math.cos(q), y + 0.47 * math.sin(q), 0.13 + 0.01 * math.sin(7 * q))) for q in np.linspace(0, 6.283, 61)], [(0.050, 0.014)] * 61, paint(DANGER, rough=0.8), seg=8, n=1, side=(0, 0, 1)); tube([V((-0.05, y - 0.49, 0.13)), V((-0.10, y - 0.53, 0.02))], [(0.040, 0.008)] * 2, paint(DANGER, rough=0.8), seg=6, n=1); [ball((x + a, y + b, 0.60 + 0.12 * i), (0.012, 0.012, 0.012), paint(0xe07a24, glow=1.6)) for i, (a, b) in enumerate(((0.02, 0.1), (0.12, 0.12), (0.05, 0.1)))]; warning(-0.66, 0.02, 0.98, 6, -4); grass_round(((x, y - 0.12, 0.60),), seed)


def perch_post(seed=2):
    """Where the news is read. Bad news from the lower branch."""
    ledges((0.0, 0.16), ((0.56, 0.52, 0.34), (0.40, 0.38, 0.26)), seed); tube([V((0, 0.16, 0.4)), V((0.02, 0.16, 1.3)), V((0.0, 0.16, 2.0))], [0.095, 0.080, 0.060], pole(1), seg=14); [tube([V((0.012, 0.16, h)), V((k * l * 0.6, 0.13, h + 0.05)), V((k * l, 0.12, h + 0.16))], [0.046, 0.040, 0.026], pole(i), seg=9) for i, (k, h, l) in enumerate(((-1, 1.10, 0.48), (1, 1.36, 0.46), (-1, 1.66, 0.34)))]; [tube([V((0.0 + 0.092 * math.cos(q), 0.16 + 0.092 * math.sin(q), h)) for q in np.linspace(0, 6.283, 17)], [0.020] * 17, paint(DYED[i % 4], kind="leather", grain=0.8), seg=7, n=1) for i, h in enumerate((0.86, 0.895, 0.93, 1.50, 1.535))]; [plume((0.0, 0.14, 1.94), (math.sin(t), -0.15, math.cos(t)), 0.46, ((0x3b5560, 0x9a917c), (0x7a3a2a, 0xa09478))[i % 2], i) for i, t in enumerate((-1.0, -0.5, 0.0, 0.5, 1.0))]; [bead_string((k * l, 0.10, h), (k * l, 0.09, h - 0.34), 0, i, 0.022) for i, (k, h, l) in enumerate(((-1, 1.24, 0.46), (1, 1.50, 0.44), (-1, 1.80, 0.32)))]; hanging_nest((0.30, 0.10, 1.40), 0.08, 0.11, 3); grass_round(((0, 0.0, 0.46),), seed)
def great_shell(seed=3):
    """Somebody was in a hurry to see the world. The rain has used the rest ever since."""
    boulder((-0.18, 0.26, 0.40), (0.42, 0.36, 0.66), 4, paint(CHALK[0], kind="ashlar", grain=0.35), 1.0, 0.10, facets=11); boulder((0.38, 0.20, 0.20), (0.27, 0.27, 0.36), 9, paint(CHALK[1], kind="ashlar", grain=0.35), 1.0, 0.10, facets=10); great_nest(-0.18, 0.24, 0.94, 0.27, 0.25, 0.12, seed, 150, 0.26, 0.012); shell_egg((-0.18, 0.22, 0.98), 0.15, 4, 0.60, lean=(-4, 9, 0)); shell_egg((0.40, -0.26, 0.02), 0.15, 7, 0.34, lean=(20, 150, 40)); [shell_egg((x, y, 0.0), r, i, 0.3, lean=(14, 160, 30 * i)) for i, (x, y, r) in enumerate(((-0.48, -0.30, 0.11), (0.10, -0.40, 0.08)))]; g = np.random.default_rng(seed); q = g.uniform(0, 6.283, 90); e = g.uniform(0.75, 1.1, 90); twigs(np.column_stack([-0.06 + 0.60 * e * np.cos(q), 0.14 + 0.52 * e * np.sin(q), 0.03 + 0.12 * g.random(90)]), np.column_stack([-np.sin(q), np.cos(q), 0.1 * g.normal(size=90)]), 0.40, 0.018, WICKER, 3); plume((0.02, 0.26, 1.02), (0.5, -0.1, 1), 0.46, (0x4a5560, 0xa39a84), 3); grass_round(((-0.06, -0.06, 0.6), (0.5, -0.3, 0.2)), seed)


def wind_pine(x, y, h, seed): tree(x, y, h, seed, (0x47562c, 0x65743c, 0x8a9050), 0x8b8069, 0.24, 0.44, 11, 0.022, 0.030, 520)
def forest_2(): woods(((wind_pine, -0.36, 0.78, 2.75), (wind_pine, 0.44, 0.40, 2.10)), 294, (), ((-0.10, -0.42, 0.17),), THIN); hanging_nest((-0.62, 0.52, 1.55), 0.10, 0.11, 2); hanging_nest((0.70, 0.22, 1.25), 0.08, 0.10, 3); boulder((0.12, -0.24, 0.13), (0.28, 0.26, 0.28), 5, limestone(1), 1.0, 0.09, facets=10)
def forest_3(): weaver_tree(0.30, 0.72, 2.85, 296, 0.24, 6); weaver_tree(-0.46, 0.18, 2.0, 298, 0.25, 4); tufts(330, 297, hexes=THIN); [shell_egg((x, y, 0), r, i, 0.4, lean=(16, 150 * i, 0)) for i, (x, y, r) in enumerate(((0.18, -0.40, 0.09), (0.34, -0.30, 0.07)))]; boulder((-0.10, -0.40, 0.07), (0.18, 0.18, 0.16), 6, limestone(0), 1.0, 0.09, facets=9)


def one_feather(seed=1): cluster(130, 0.6, 0.8, seed, THIN, 0.09); plume((-0.16, 0.02, 0.05), (1, 0.25, 0.10), 0.36, (0x3b5560, 0x9a917c), 2, 0.15)
def half_egg(seed=2): cluster(110, 0.6, 0.8, seed, THIN, 0.08); shell_egg((-0.04, 0, 0), 0.085, 3, 0.45, lean=(10, 12, 0)); shell_egg((0.13, -0.06, 0.02), 0.07, 4, 0.3, lean=(14, 165, 0))
def lost_beads(seed=3): cluster(110, 0.6, 0.8, seed, THIN, 0.07); g = np.random.default_rng(seed); q = np.linspace(0, 4.6, 19); [ball((0.13 * math.cos(a) + 0.02 * math.sin(3 * a), 0.18 * math.sin(a), 0.022), (0.021 if i % 4 else 0.028,) * 3, paint((0x2f6d6b, 0xb8ab8c, 0x8a3f2c, 0xa8742a)[i % 4], rough=0.35)) for i, a in enumerate(q)]
def prayer_stick(seed=4): cluster(130, 0.6, 0.8, seed, THIN, 0.09); beam((0, 0, -0.02), (0.02, 0, 0.42), 0.018, pole(1)); ribbons((0.02, 0, 0.40), (0.20, -0.02, 0.36), 0.0, 1, (0.085, 0.12), 0.09)
def fallen_nest(seed=5): cluster(90, 0.6, 0.8, seed, THIN, 0.08); great_nest(0, 0, 0, 0.13, 0.15, 0.07, seed, 90, 0.14, 0.007); [shell_egg((a, b, 0.02), 0.032, i) for i, (a, b) in enumerate(((-0.03, 0.01), (0.035, 0.02)))]


def chalk_edge(i, x, y, turn, g, p): g.random() > 0.10 and tor((x, y, 0.07), (g.uniform(0.14, 0.23), 0.14, g.uniform(0.13, 0.24)), 70 + i, paint(CHALK[i % 3], kind="ashlar", grain=0.25), 1.0)  # what the rain has left of it
CHALK_EARTH = (0x5a5136, 0x736a4a, 0x8f866a)
HIGH = dict(greens=(0x4c5a2e, 0x6d7a40, 0x949a58), bark=0x857a62, ground=(*CHALK_EARTH[:2], *THIN[:2]))
GROUNDS = {"plain": crag_lawn, "road": shell_path, "water": mountain_mere, "ford": shell_ford, "marsh": reed_bed, "forest": light_wood, "hill": white_down}
THINGS = {**set_of_houses(ReedHouse, NestTower), **set_of_houses(RockHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"),
          "rocks-2x1": needle, "rocks-2x2": lambda: crags(2, 2, 1.6, 295, CHALK, ((-0.1, 0.3, 1.0), (0.5, 0.0, 0.7)), THIN, rock=tor), "rocks-2x2b": wind_harp, "rocks-3x2": lambda: crags(3, 2, 1.7, 296, CHALK, ((0.35, 0.3, 1.0), (-0.45, 0.2, 0.75)), THIN, rock=tor), "rocks-3x2b": roc_nest, "rocks-3x3": lambda: crags(3, 3, 2.1, 297, CHALK, ((-0.1, 0.35, 1.0), (0.6, 0.05, 0.62), (-0.6, -0.25, 0.55)), THIN, rock=tor), "rocks-3x3b": great_cliff,
          **trees_of("great-tree", 2, 2, seed=94, **HIGH), **trees_of("great-tree", 3, 3, seed=99, **HIGH), **hills(291, chalk_edge, 0.42, turf=(0x8f8f66, 0xabaa82, 0xc4c09c, 0xcfcaa8), soil_=CHALK_EARTH[:2], stone=CHALK, rock=tor), "crates-2x1": glider, "forest": forest, "forest-2": forest_2, "forest-3": forest_3,
          "rocks": lambda: rocks_group(CHALK, 6, rock=tor), "rocks-2": perch_post, "rocks-3": great_shell, "crates": market, "crates-2": feather_bales, "crates-3": egg_crate, "powder": fire_eggs, "crops": millet, "crops-front": lambda: millet(True), "rubble": lambda: rubble(0xa39b84, 0x7b5f3e),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, CHALK_EARTH, WICKER)) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lambda n: wall(n, (CHALK, (0xb5ad98, 0xc0b9a3, 0xa89f88), (0x857e68, 0x928a73, 0x787159)))), ("low-wall", hurdles), ("hedge", lambda n: hedge(n, (0x47522c, 0x66713c, 0x8a8c50), (0xaaa28c, 0.04)))) for n in range(16)},
          "detail-1": one_feather, "detail-2": half_egg, "detail-3": lost_beads, "detail-4": prayer_stick, "detail-5": fallen_nest, "detail-6": lambda: pebbles(CHALK, 6), "detail-7": lambda: dry_grass((0xb0a66e, 0xbdb27c, 0x9a9058), 7), "detail-8": lambda: puddle((0x3a5054, 0x7a9092), CHALK_EARTH, 8)}
