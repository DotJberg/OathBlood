"""Houses of several tiles that squads fight in: with the roof on, cut open above a floor, and fallen. `House` is the skeleton that all share, so every house of every land has its floors, walls and borders in the same places. A people's way of building is a class that says how a wall, a floor and a roof look."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *
from plants import *
from walls import spans
from houses import *
from clutter import sack, arch_door

STOREY, SILL, WALL, FREE = 1.1, 0.06, 0.13, 0.06  # a storey; the lowest floor; how thick a wall is; what stays free inside the border
FRONT_LOW, LOW, BACK_LOW, RISE = 0.20, 0.35, 0.78, 0.60  # the walls of an open house in front, at the sides and behind; the highest roof
SIZES = [(w, h, f) for w, h in ((2, 2), (3, 2), (2, 3), (3, 3)) for f in (1, 2)] + [(1, 1, f) for f in (1, 2, 3)] + [(2, 2, 3)]


def level(f): return SILL + f * STOREY


def _chamfered():
    """The corners and faces of a cube whose edges are cut: each corner is three points, one on every side it touches."""
    S = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]); at = lambda s, axis: 3 * int((s[0] > 0) * 4 + (s[1] > 0) * 2 + (s[2] > 0)) + axis; F = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1): F.append([at(q, a) for q in (_with({a: s, b: i, c: j}) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)))])
        for i in (-1, 1):
            for j in (-1, 1): p, q = _with({a: -1, b: i, c: j}), _with({a: 1, b: i, c: j}); F.append([at(p, b), at(p, c), at(q, c), at(q, b)])
    F += [[3 * i, 3 * i + 1, 3 * i + 2, 3 * i + 2] for i in range(8)]; signs, inset = np.repeat(S, 3, 0), 1 - np.tile(np.eye(3), (8, 1)); P = signs * (1 - 0.1 * inset)
    F = [f if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ P[f].mean(0) > 0 else f[::-1] if f[2] != f[3] else [f[0], f[2], f[1], f[1]] for f in F]; return signs, inset, np.array(F)


def _with(d): return np.array([d[i] for i in range(3)])


CUBE = _chamfered()


def many(at, size, hexes, turn=0.0, seed=0, basis=np.eye(3), kind="ashlar", grain=0.0, bevel=0.010, rough=None):
    """Any number of boxes in one mesh: a wall of stones, a floor of boards, a roof of tiles. `turn` is how many degrees each is askew, or three numbers per box; `basis` turns all; `hexes` are the colours to draw from, or one per box."""
    at, size = np.asarray(at, float).reshape(-1, 3), np.asarray(size, float); n = len(at)
    if not n: return
    rnd = np.random.default_rng(abs(seed)); size = np.broadcast_to(size, (n, 3)); signs, inset, F = CUBE; L = signs[None] * (size[:, None] / 2 - np.minimum(bevel, size.min(1) * 0.4)[:, None, None] * inset[None])
    a = np.radians(rnd.normal(0, turn, (n, 3)) if np.isscalar(turn) else np.broadcast_to(turn, (n, 3))); (cx, cy, cz), (sx, sy, sz) = np.cos(a).T, np.sin(a).T
    R_ = np.stack([np.stack([cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz], 1), np.stack([cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz], 1), np.stack([-sy, sx * cy, cx * cy], 1)], 1)
    P = np.einsum("ij,njk,nvk->nvi", basis, R_, L) + at[:, None]; C = np.array([hue(h) for h in hexes])[np.arange(n) if len(hexes) == n and n > 9 else rnd.integers(len(hexes), size=n)] * rnd.uniform(0.86, 1.12, (n, 1))
    long = np.argsort(size, 1); rest = np.take_along_axis(L, np.broadcast_to(long[:, None], L.shape), 2) + rnd.uniform(11, 19, (n, 1, 3))  # above the mud that kit.py puts at the feet of everything; the grain of wood runs along the longest side
    o = solid(P.reshape(-1, 3), (F[None] + 24 * np.arange(n)[:, None, None]).reshape(-1, 4), paint(0x808080, kind=kind, grain=grain, rough=rough, tint=True), tint=np.repeat(C, 24, 0), rest=rest.reshape(-1, 3)); o.data.shade_flat(); return o


def wooden(at, size, hexes, **more): return many(at, size, hexes, kind="leather", grain=0.8, **more)


def stonework(hexes, seed, x0, x1, y, z, high, deep=WALL, row=0.12, long=0.24, axis=0, top=None):
    """A stretch of wall in rows of stones, along x or along y. Above `top(u)` it has fallen."""
    rnd = random.Random(seed); n = max(1, round(high / row)); h = high / n; S = [(u, z + (i + 0.5) * h, w) for i in range(n) for u, w in spans(rnd, x0, x1, long) if not top or z + (i + 0.6) * h < top(u)]
    if top:
        lies = [[] for _ in range(n)]
        for u, v, w in S: i = round((v - z) / h - 0.5); (i == 0 or sum(max(0, min(u + w / 2, a + b / 2) - max(u - w / 2, a - b / 2)) for a, _, b in lies[i - 1]) > 0.45 * w) and lies[i].append((u, v, w))  # nothing hangs in the air: nearly half of each stone lies on others
        S = sum(lies, [])
    many([(u, y, v) if axis == 0 else (y, u, v) for u, v, w in S], [(w - 0.007, deep * rnd.uniform(0.94, 1.05), h - 0.006) if axis == 0 else (deep * rnd.uniform(0.94, 1.05), w - 0.007, h - 0.006) for u, v, w in S], hexes, turn=0.5, seed=seed, bevel=0.012)


# ---------------------------------------------------------------- roofs

def dim(hex, k): return sum(min(255, int(((hex >> s) & 255) * k)) << s for s in (16, 8, 0))


class Slope:
    """One side of a roof: from its eave, `length` long from the point `o` in the direction `e`, it rises along `n` for `run` until it is `rise` high."""
    def __init__(s, o, e, n, length, run, rise): s.o, s.e, s.n, s.length, s.run, s.rise = np.array(o, float), np.array(e, float), np.array(n, float), length, run, rise
    def light(s, back): return back if s.n[1] < 0 else (1 + back) / 2 if s.n[0] < 0 else 1.0  # the sides that look away from us and from the sun are darker by `back`
    def high(s, x, y): return ((x - s.o[0]) * s.n[0] + (y - s.o[1]) * s.n[1]) / s.run * s.rise
    def at(s, u, t): return s.o + np.multiply.outer(u, s.e) + np.multiply.outer(t, s.n) * s.run
    def basis(s): l = math.hypot(s.run, s.rise); up = np.array((*(s.n * s.run / l), s.rise / l)); e = np.array((*s.e, 0)); return np.stack([e, up, np.cross(e, up)], 1) if np.cross(e, up)[2] > 0 else np.stack([-e, up, np.cross(-e, up)], 1)


class Wing:
    """A roof with one ridge, along y or along x: its middle, half its width, its two ends, how high it is, and how far in the ridge ends when the ends slope too."""
    def __init__(s, axis, c, half, lo, hi, rise, hip=0.0):
        s.axis, s.c, s.half, s.lo, s.hi, s.rise, s.hip = axis, c, half, lo, hi, rise, hip; p = lambda u, v: (v, u) if axis == "y" else (u, v)
        s.slopes = [Slope(p(lo, c + k * half), p(1, 0), p(0, -k), hi - lo, half, rise) for k in (-1, 1)] + ([Slope(p(lo, c - half), p(0, 1), p(1, 0), 2 * half, hip, rise), Slope(p(hi, c - half), p(0, 1), p(-1, 0), 2 * half, hip, rise)] if hip else [])

    def high(s, x, y): u = y if s.axis == "y" else x; return np.where((u < s.lo - 1e-6) | (u > s.hi + 1e-6), -9.0, np.min([k.high(x, y) for k in s.slopes], 0))
    def ridge(s): a, b = s.lo + s.hip, s.hi - s.hip; return ((s.c, a), (s.c, b)) if s.axis == "y" else ((a, s.c), (b, s.c))


class Roof:
    """Several wings that cut into each other, above the walls' top at z."""
    def __init__(s, z, *wings): s.z, s.wings = z, wings
    def high(s, x, y, but=None): return np.max([w.high(x, y) for w in s.wings if w is not but] or [np.full(np.shape(x), -9.0)], 0)

    def shell(s, hex, drop=0.03, step=0.05):
        """What the covering lies on."""
        x0, x1 = min(k.o[0] + min(0, k.e[0] * k.length) for w in s.wings for k in w.slopes), max(k.o[0] + max(0, k.e[0] * k.length) for w in s.wings for k in w.slopes); y0, y1 = min(k.o[1] + min(0, k.e[1] * k.length) for w in s.wings for k in w.slopes), max(k.o[1] + max(0, k.e[1] * k.length) for w in s.wings for k in w.slopes)
        X, Y = np.meshgrid(np.linspace(x0, x1, int((x1 - x0) / step) + 2), np.linspace(y0, y1, int((y1 - y0) / step) + 2)); Z = s.high(X, Y); m, n = X.shape; a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([a, a + 1, a + n + 1, a + n], 1); F = F[(Z.ravel()[F] > -0.05).all(1)]
        return solid(np.stack([X, Y, s.z + Z - drop], -1).reshape(-1, 3), F, paint(hex, kind="leather", grain=0.6))

    def spots(s, k, w, U, T):
        """Those places on a slope, along it and up it, where it is the roof's surface."""
        P = k.at(U, T); return np.abs(s.high(P[:, 0], P[:, 1]) - T * k.rise) < 0.012

    def tiles(s, hexes, seed, wide=0.105, row=0.120, thick=0.020, moss=None, kind="ashlar", grain=0.0, rough=0.85, turn=1.2, back=1.0):
        rnd = np.random.default_rng(seed)
        for w in s.wings:
            for k in w.slopes:
                long = math.hypot(k.run, k.rise); n, m = math.ceil(long / row), math.ceil(k.length / wide); t, u = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(m + 1)) / m * k.length, indexing="ij"); u = u + (np.arange(n) % 2)[:, None] * 0.5 * k.length / m + rnd.normal(0, 0.006, u.shape); U, T = u.ravel(), t.ravel(); inside = (U > 0.03) & (U < k.length - 0.02); U, T = U[inside], T[inside]; U, T = (A[s.spots(k, w, U, T)] for A in (U, T)); P = k.at(U, T); B = k.basis()
                C = np.array(hexes, int)[rnd.integers(len(hexes), size=len(U))]
                if moss: C = np.where(np.sin(P[:, 0] * 2.1 + seed) + np.sin(P[:, 1] * 1.3 + 2 * seed) + np.sin(P[:, 0] * 5 + P[:, 1] * 3) + rnd.normal(0, 0.5, len(U)) - 1.5 * T > 1.0, np.array(moss)[rnd.integers(len(moss), size=len(U))], C)
                many(np.column_stack([P, s.z + T * k.rise + rnd.uniform(0, 0.007, len(U))]), (k.length / m - 0.006, long / n * 1.4, thick), [dim(int(c), k.light(back)) for c in C], turn=np.column_stack([rnd.normal(4, turn * 0.6, len(U)), rnd.normal(0, turn, len(U)), rnd.normal(0, turn, len(U))]), basis=B, seed=seed, kind=kind, grain=grain, rough=rough, bevel=0.006)

    def straw(s, hexes, seed, fat=0.085, count=1500, moss=0x565632, back=1.0, courses=0):
        """A thick coat of straw or reed, combed downwards. At the eaves its cut ends show. `courses`: how many layers one can count on a slope."""
        rnd = np.random.default_rng(seed); s.shell(hexes[-1], -fat + 0.012)
        for w in s.wings:
            for k in w.slopes:
                n = int(count * k.length * k.run); U, T = rnd.uniform(0, k.length, n), rnd.uniform(0, 1, n) ** 1.02; keep = s.spots(k, w, U, T); U, T = U[keep], T[keep]; n = len(U); l = rnd.uniform(0.10, 0.20, n); q = np.linspace(0, 1, 4)[None, :]; T_ = T[:, None] - l[:, None] * q / k.run; P = k.o + (U[:, None] + rnd.normal(0, 0.014, n)[:, None] * q)[..., None] * k.e + T_[..., None] * k.n * k.run
                S = np.dstack([P, s.z + np.maximum(T_, -0.02) * k.rise + (fat + rnd.uniform(-0.006, 0.014, n))[:, None] - 0.02 * q * q]); x, y = P[:, 0].T; patch_ = np.sin(1.7 * x + seed) + np.sin(1.1 * y + 2 * seed) + 0.6 * np.sin(4 * x + 2.3 * y); c = np.where(rnd.random(n) < 0.45 * np.clip(patch_ - 1.0, 0, 1), 3, np.clip(np.round(1 - 0.5 * patch_ + rnd.normal(0, 0.8, n)), 0, 2)).astype(int)
                low = courses > 0; c = np.where(low & ((T * max(courses, 1) + 0.04 * np.sin(6 * U)) % 1 < 0.13), 4, c)
                for i, h in enumerate((*(*hexes, moss)[:4], hexes[-1])): strands_object(S[c == i], hair_paint(dim(h, k.light(back))), 0.0055) if (c == i).any() else None
                m = int(420 * k.length); U = rnd.uniform(0, k.length, m); P = k.at(U, np.zeros(m)); h = rnd.uniform(-0.05, fat, m); d = rnd.uniform(0.02, 0.06, m); strands_object(np.stack([np.column_stack([P - k.n * (0.02 + 0.012 * i), s.z + h - d * i / 3]) for i in range(4)], 1), hair_paint(hexes[1]), 0.0065)
            (a, b), (c, d) = w.ridge(); p, q = V((a, b, s.z + w.rise + fat)), V((c, d, s.z + w.rise + fat)); tube([p, q], [0.065, 0.065], paint(hexes[-1], kind="leather", grain=0.9), seg=14, n=4); e = (q - p).normalized(); side = V((-e.y, e.x, 0)); n = round((q - p).length / 0.26)
            for i in range(n):  # split rods pinned crosswise over the ridge
                for k in (-1, 1): m = p.lerp(q, (i + 0.5) / n); beam(m + e * 0.10 * k + side * 0.26 + V((0, 0, 0.0)), m - e * 0.10 * k + V((0, 0, 0.075)), 0.018, timber(0x54432c), 0.002); beam(m - e * 0.10 * k - side * 0.26, m + e * 0.10 * k + V((0, 0, 0.075)), 0.018, timber(0x54432c), 0.002)

    def ridges(s, hexes, seed, size=(0.17, 0.12, 0.05)):
        """Caps along every ridge, and down the edges between two slopes."""
        for w in s.wings:
            (a, b), (c, d) = w.ridge(); lines = [((a, b, w.rise), (c, d, w.rise))]
            if w.hip: corner = lambda u, v: (v, u, 0.0) if w.axis == "y" else (u, v, 0.0); lines += [(corner(u, w.c + q * w.half), e) for u, e in ((w.lo, lines[0][0]), (w.hi, lines[0][1])) for q in (-1, 1)]
            for p, q in lines:
                p, q = np.array(p), np.array(q); far = np.linalg.norm(q - p)
                if far < 0.05: continue
                n = max(1, round(far / size[0])); P = p + (np.arange(n) + 0.5)[:, None] / n * (q - p); P = P[s.high(P[:, 0], P[:, 1], w) < P[:, 2] - 0.01]; e = (q - p) / far; side = np.cross((0, 0, 1), e); side /= np.linalg.norm(side)
                many(P + (0, 0, s.z + 0.022), (far / n - 0.004, *size[1:]), hexes, turn=1.0, basis=np.stack([e, side, np.cross(e, side)], 1), seed=seed, bevel=0.016)

    def edges(s, mat, thick=0.055, front=0.02):
        """The boards along the open ends of every wing."""
        for w in s.wings:
            if w.hip: continue
            for u in (w.lo - front, w.hi) if w.axis == "x" else (w.lo - front,):
                for k in (-1, 1): p = lambda v, h: (v, u, s.z + h) if w.axis == "y" else (u, v, s.z + h); beam(p(w.c + k * (w.half + 0.01), -0.035), p(w.c, w.rise - 0.02), thick, mat)

    def gable(s, w, y, mat, seed=0):
        """The wall under the end of a wing that faces the camera, down to the roof before it. Returns how high it is at x."""
        x = np.linspace(w.c - w.half, w.c + w.half, 41); top = np.maximum(w.rise * (1 - np.abs(x - w.c) / w.half) - 0.03, -0.03); low = np.maximum(s.high(x, np.full(41, y), w), -0.03); low = np.minimum(low, top)
        mesh([(a, y, s.z + b) for a, b in zip(x, top)] + [(a, y, s.z + b) for a, b in zip(x, low)], [(41 + i, 42 + i, i + 1, i) for i in range(40)], mat, smooth=False)


def skin(X, Y, Z, C, mat=None, keep=None):
    """One surface over a grid of places, each with a colour. `keep` leaves places out."""
    n, m = X.shape; a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); F = np.stack([a, a + 1, a + m + 1, a + m], 1)
    if keep is not None: F = F[keep.ravel()[F].all(1)]
    return solid(np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat or tint_paint(0.95), tint=np.clip(C, 0.003, 1).reshape(-1, 3))


def chance(i, j, seed=0): return (np.sin(i * 12.9898 + j * 78.233 + seed * 3.7) * 43758.5453) % 1  # one number from 0 to 1 for each tile of a floor
def shades(hexes, k): return np.array([hue(h) for h in hexes])[np.minimum((k * len(hexes)).astype(int), len(hexes) - 1)]


class Domes:
    """A roof without a ridge: rounded tops that run into each other, each (x, y, radius across, radius back, height), above the walls' top at z. Its edge swings in and out."""
    def __init__(s, z, house, tops, notch=0.10, seed=0): s.z, s.h, s.tops, s.notch, s.seed = z, house, np.array(tops, float), notch, seed

    def inside(s, x, y):
        """How far inside the edge a place is. The front stays straight, for the wall stands under it."""
        h, w = s.h, lambda u: s.notch * (0.5 + 0.5 * np.sin(4.3 * u + s.seed) * np.cos(1.7 * u + 2 * s.seed)); return np.minimum(np.minimum(x - h.x0 - w(y), h.x1 - w(y + 9) - x), np.minimum(y - h.y0 + 0.04, h.y1 - w(x + 5) - y))

    def each(s, x, y): X, Y, a, b, h = s.tops.T; d = ((x[..., None] - X) / a) ** 2 + ((y[..., None] - Y) / b) ** 2; return h * np.clip(1 - d ** 1.25, 0, 1) ** 0.75
    def high(s, x, y):
        """How high the roof is; the seams between two tops are soft."""
        x, y = np.asarray(x, float), np.asarray(y, float); return (s.each(x, y) ** 5).sum(-1) ** 0.2 - 0.30 * np.clip(1 - s.inside(x, y) / 0.16, 0, 1) ** 2


def spandrel(x, y, z, hole, top, mat, half=0.29):
    """The wall round a door with a round or pointed head. `hole` is the outline of the door, from the middle of its sill."""
    high = {}
    for a, b in hole: high[round(a, 4)] = max(b, high.get(round(a, 4), 0))
    u = sorted(high); line = [(-half, -0.02), (u[0], -0.02)] + [(a, high[a]) for a in u] + [(u[-1], -0.02), (half, -0.02)]; n = len(line)
    mesh([(x + a, y, z + b) for a, b in line] + [(x + a, y, z + top) for a, _ in line], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1) if line[i][0] < line[i + 1][0]], mat, smooth=False)


# ---------------------------------------------------------------- things in the rooms

LINEN, WOOL = 0x8f8772, (0x5f3a34, 0x3f4c58, 0x55593a)


def table(x, y, z, wood, wide=0.62, deep=0.42):
    many([(x, y - deep / 2 + (i + 0.5) * deep / 3, z + 0.36) for i in range(3)], (wide, deep / 3 - 0.006, 0.035), wood, turn=0.3, kind="leather", grain=0.8, seed=int(9 * x)); many([(x + a * (wide / 2 - 0.05), y + b * (deep / 2 - 0.05), z + 0.17) for a in (-1, 1) for b in (-1, 1)], (0.045, 0.045, 0.34), wood, kind="leather", grain=0.8)
    lathe([(0, 0), (0.030, 0), (0.036, 0.05), (0.022, 0.09), (0.026, 0.11)], paint(0x6d4a34, rough=0.6), 16, (x - wide * 0.25, y, z + 0.378), raw=True); lathe([(0, 0.004), (0.055, 0.008), (0.075, 0.022), (0.07, 0.024), (0.05, 0.014), (0, 0.012)], paint(0x6a5638), 20, (x + wide * 0.18, y - 0.04, z + 0.378), raw=True)


def planks(B, z, hexes, light, seed, high=0.03, kind="leather", grain=0.45):
    """Floor boards: the middle, width and length of each. `light` says how bright the floor is from place to place."""
    rnd = np.random.default_rng(seed); B = np.array(B); n, m = len(B), 26; t = np.linspace(-0.5, 0.5, m); prof = np.array([(-0.5, -high), (-0.5, -0.006), (-0.44, 0), (-0.15, 0), (0.15, 0), (0.44, 0), (0.5, -0.006), (0.5, -high)]); k = len(prof)
    X = np.broadcast_to(B[:, None, None, 0] + prof[None, None, :, 0] * (B[:, None, None, 2] - 0.006), (n, m, k)); Y = np.broadcast_to(B[:, None, None, 1] + t[None, :, None] * (B[:, None, None, 3] - 0.007), (n, m, k)); Z = z + rnd.uniform(-0.003, 0.003, (n, 1, 1)) + np.broadcast_to(prof[None, None, :, 1], (n, m, k))
    C = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=n)] * rnd.uniform(0.93, 1.07, (n, 1)); C = C[:, None, None] * light(X, Y)[..., None]; a = (np.arange(n)[:, None, None] * m * k + np.arange(m - 1)[None, :, None] * k + np.arange(k - 1)[None, None]).ravel(); rest = np.stack([X + 3.7 * np.arange(n)[:, None, None], Z, Y + 20], -1)
    solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a + 1, a + k + 1, a + k], 1), paint(0x808080, kind=kind, grain=grain, rough=0.9, tint=True), tint=C.reshape(-1, 3), rest=rest.reshape(-1, 3)).data.shade_flat()


def rug(x, y, z, wide, deep, hexes, seed=0, light=lambda x, y: 1 + 0 * x):
    """A woven rug: a field, two borders and fringes, in colours close to the floor's."""
    n, m = int(wide / 0.018), int(deep / 0.026); u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m)); rnd = np.random.default_rng(seed); edge = np.minimum((1 - np.abs(u)) * wide, (1 - np.abs(v)) * deep / 1.35) / 2; X = x + u * wide / 2 + 0.012 * np.sin(4 * v + seed); Y = y + v * deep / 2 + 0.018 * np.sin(3 * u + seed); a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
    field = np.abs((u * wide / 0.42) % 1 - 0.5) + np.abs((v * deep / 1.35 / 0.42) % 1 - 0.5); which = np.where((edge > 0.05) & (edge < 0.10), 1, np.where((edge > 0.115) & (edge < 0.13), 2, np.where((edge > 0.13) & (field < 0.22), 1, 0))); C = np.array([hue(h) for h in hexes])[which] * (light(X, Y) * (1 - 0.10 * (np.sin(3.1 * u + seed) * np.sin(2.3 * v) > 0.55)) * rnd.uniform(0.93, 1.07, (m, n)))[..., None]
    solid(np.stack([X, Y, z + 0.012 + 0.004 * np.sin(5 * u + 3 * v)], -1).reshape(-1, 3), np.stack([a, a + 1, a + n + 1, a + n], 1), paint(0x808080, tint=True, rough=0.95), tint=C.reshape(-1, 3)); n = int(wide / 0.022); q = np.linspace(-wide / 2, wide / 2, n); strands_object(np.concatenate([np.stack([np.stack([x + q + rnd.normal(0, 0.004, n) * i, np.full(n, y + k * (deep / 2 + 0.030 * i)), np.full(n, z + 0.010)], 1) for i in range(3)], 1) for k in (-1, 1)]), hair_paint(0x857a60), 0.0050)


def bench(x, y, z, wood, wide=0.6): many([(x, y, z + 0.20)] + [(x + a * (wide / 2 - 0.07), y, z + 0.095) for a in (-1, 1)], [(wide, 0.15, 0.03)] + [(0.04, 0.13, 0.19)] * 2, wood, kind="leather", grain=0.8)


def bed(x, y, z, wood, cloth, long=0.98):
    """A bed along the wall, long enough for who sleeps in it."""
    y -= 0.05
    many([(x, y, z + 0.11), (x - long / 2, y, z + 0.19), (x + long / 2, y, z + 0.15)], [(long, 0.55, 0.12), (0.05, 0.57, 0.40), (0.05, 0.57, 0.30)], wood, kind="leather", grain=0.8); box((long - 0.06, 0.51, 0.08), (x, y, z + 0.20), paint(LINEN), 0.03); box((long * 0.62, 0.54, 0.09), (x + long * 0.16, y, z + 0.215), paint(cloth), 0.035); box((0.20, 0.38, 0.07), (x - long / 2 + 0.15, y, z + 0.26), paint(LINEN), 0.03)


def hearth(x, y, z, stone):
    """A fireplace at the wall, with embers."""
    many([(x + a * 0.25, y, z + 0.06 + 0.12 * i) for a in (-1, 1) for i in range(4)] + [(x, y - 0.02, z + 0.53)], [(0.13, 0.30, 0.115)] * 8 + [(0.72, 0.36, 0.08)], stone, turn=1.0, bevel=0.014); box((0.38, 0.05, 0.46), (x, y + 0.12, z + 0.24), paint(0x17120f), 0); box((0.62, 0.46, 0.03), (x, y - 0.06, z + 0.012), paint(stone[0], kind="ashlar"), 0.01)
    for i, t in enumerate((20, -25, 5)): place(tube([V((-0.13, 0, 0)), V((0.13, 0, 0))], [0.028, 0.026], paint(0x2a1d15, kind="leather", grain=0.9), seg=10, n=1), (x, y - 0.02, z + 0.06 + 0.03 * i), (0, 0, t))
    [ball((x + a, y - 0.05 + b, z + 0.055), (0.03, 0.03, 0.018), paint(0x9a4418, glow=0.8)) for a, b in ((-0.06, 0), (0.03, 0.03), (0.08, -0.02))]


def chest(x, y, z, wood, iron): box((0.40, 0.26, 0.20), (x, y, z + 0.10), wood, 0.012); box((0.42, 0.28, 0.07), (x, y, z + 0.235), wood, 0.03); [box((0.03, 0.285, 0.275), (x + a, y, z + 0.138), iron, 0.004) for a in (-0.13, 0.13)]


def shelf(x, y, z, wood, high=0.66):
    """Shelves at the wall with jars and bread on them."""
    many([(x, y, z + h) for h in (0.10, 0.36, high)] + [(x + a * 0.27, y, z + high / 2) for a in (-1, 1)], [(0.54, 0.17, 0.025)] * 3 + [(0.03, 0.18, high)] * 2, wood, kind="leather", grain=0.8); rnd = random.Random(int(100 * x))
    for h in (0.11, 0.37): [lathe([(0, 0), (0.030, 0), (0.042, 0.045), (0.024, 0.095), (0.030, 0.115), (0, 0.11)], paint(rnd.choice((0x6d4a34, 0x596050, 0x7a6440, 0x4e4a48)), rough=0.7), 16, (x - 0.19 + 0.125 * i, y - 0.01, z + h), raw=True) for i in range(4) if rnd.random() < 0.8]


# ---------------------------------------------------------------- the house

class House:
    """W tiles wide, H deep. The ground point is the origin, in the middle of the front row; a tile's front border lies 0.44 of a tile before that point, for the game stands things at 0.56."""
    door_at, panes = (0, 0, 1), ((-1, 1),)  # on which tile the door is, for each width; where the windows of a tile are, taken in turns
    FLOOR, UPPER = (0x69533b, 0x634d37, 0x6f5840), (0x6b5f4c, 0x645846, 0x716552); wood = 0x553c27; edge, cap = (0x32241a, 0x3a2b1e), WALL + 0.015; earth_ = (0x4a3b29, 0x55442f)

    def __init__(s, W, H, seed=0):
        s.W, s.H, s.seed = W, H, seed + 10 * W + H; s.rnd = random.Random(s.seed); s.x1 = W * TILE / 2 - FREE; s.x0 = -s.x1; s.y0 = -0.44 * DEPTH + FREE; s.y1 = (H - 0.44) * DEPTH - FREE; s.front_y, s.back_y = s.y0 + WALL / 2, s.y1 - WALL / 2
        s.tiles = [(i - (W - 1) / 2) * TILE for i in range(W)]; s.door = s.tiles[s.door_at[W - 1]]; s.beam = timber(s.wood); s.iron = paint(0x33302e, metal=True, rough=0.7); s.setup()

    def setup(s): pass
    def step(s): pass
    wide = 0.0  # how much wider the gap is where the walls are cut away
    worn = (0x8c8168, 0x988c70)  # the doorstep, trodden pale: here is the way in

    def threshold(s, z):
        """What shows from far away where one gets in: a pale, trodden sill in the gap and a post on each side of it, higher than the cut wall."""
        cut = 0.06 * math.sin(s.seed * 2.3); many([(s.door - 0.185 + cut / 2, s.front_y - 0.05, z + 0.004), (s.door + 0.185 + cut / 2, s.front_y - 0.045, z + 0.007)], [(0.365 + cut, WALL + 0.24, 0.035), (0.365 - cut, WALL + 0.22, 0.035)], s.worn[:2], turn=1.6, seed=s.seed, bevel=0.016); wooden([(s.door + k * 0.405, s.front_y - 0.01, z + 0.21) for k in (-1, 1)], (0.085, WALL + 0.03, 0.44), (s.wood,), turn=1.0, seed=3)

    def along(s, f):
        """Where low things stand at the side walls: how far back, and on which side. The middle stays free for squads."""
        return [(-0.52 + 0.58 * i, 1 if (i + f) % 2 else -1) for i in range(int((s.H - 0.62) / 0.58) + 1)] if s.W > 1 else []

    def bays(s, f, back=False): return [x + k * TILE / 4 for i, x in enumerate(s.tiles) if f or back or x != s.door for k in ((0,) if s.W == 1 else (-1, 1) if back else s.panes[(i + f) % len(s.panes)])]

    def runs(s, f, half=0.29):
        """The front wall from left to right, with a gap for the door on the ground."""
        half += s.wide; return [(s.x0, s.door - half), (s.door + half, s.x1)] if f == 0 else [(s.x0, s.x1)]

    def light(s, f):
        """How bright a floor is from place to place: in the shadow of the walls, most of all the front and the left one, sunny below some of the windows, and brightest where the day falls in through the door."""
        soft = lambda d, w: np.clip(0.5 - d / w, 0, 1); suns = [x for i, x in enumerate(s.bays(f, True)) if (i + f) % 3 == 1]
        def at(x, y):
            away = lambda d, w: np.clip(d / w, 0, 1) ** 0.7; k = (0.42 + 0.58 * away(x - s.x0 - WALL, 0.42)) * (0.60 + 0.40 * away(s.x1 - WALL - x, 0.24)) * (0.45 + 0.55 * away(y - s.y0 - WALL, 0.55)) * (0.66 + 0.34 * away(s.y1 - WALL - y, 0.34))
            if f == 0: d = y - s.y0; u = x - s.door - 0.16 * d; k = 0.80 * k; k = k + (1.0 * soft(d - 1.75, 1.2) + 0.10 * (d < 2.7)) * soft(np.abs(u) - 0.34 - 0.06 * d, 0.10) * (1.95 - k)
            for w in suns: d = s.y1 - WALL - y; u = x - w - 0.28 * d; k = k + 0.26 * soft(np.abs(u) - 0.15, 0.10) * soft(np.abs(d - 1.22) - 0.38, 0.22)
            return k
        return at

    def boards(s, z, f=0, wide=0.17):
        """A floor of planks that run from front to back; upstairs of another wood."""
        rnd = random.Random(s.seed + 10 * f); planks([(u, v, w, l) for u, w in spans(rnd, s.x0 + WALL, s.x1 - WALL, wide) for v, l in spans(rnd, s.y0 + WALL, s.y1 - WALL, 1.7)], z, s.UPPER if f else s.FLOOR, s.light(f), s.seed + f); s.slab(z - 0.05)

    def paved(s, z, f, draw, step=0.020, grain=0.3):
        """A floor without boards: `draw(X, Y)` gives the colour of each place and how far it stands out."""
        X, Y = np.meshgrid(np.arange(s.x0 + WALL - 0.02, s.x1 - WALL + 0.02, step), np.arange(s.y0 + WALL - 0.02, s.y1 - WALL + 0.02, step * 1.4)); C, D = draw(X, Y); skin(X, Y, z + D, C * s.light(f)(X, Y)[..., None], paint(0x808080, kind="ashlar", grain=grain, tint=True, rough=0.95)); s.slab(z - 0.05)

    def laid(s, z, f, wide, deep, draw, at=None, step=0.008, grain=0.0):
        """Something flat on the floor, by itself where the common house has its rug. `draw(u, v)`, both from its middle and as long as they look from above, gives colour, height, and which places belong to it."""
        x, y = at or (s.tiles[-1] * 0.45, (s.y0 + s.y1) / 2 - 0.25); u, v = np.meshgrid(np.arange(-wide / 2, wide / 2 + step, step), np.arange(-deep / 2, deep / 2 + step, step)); C, D, K = draw(u, v); X, Y = x + u, y + v * STRETCH
        skin(X, Y, z + 0.010 + D, C * s.light(f)(X, Y)[..., None], paint(0x808080, kind="ashlar", grain=grain, tint=True, rough=0.95) if grain else None, K)

    def blanket(s, z, f, hexes, at=None):
        """A plain blanket somebody left on the floor: crooked, frayed, with stripes near its ends."""
        w, d = min(0.95 * s.x1, 1.5), 0.62 + 0.18 * s.H; t = 0.16 * math.sin(s.seed); a, b, c = (hue(h) for h in hexes)
        def draw(u, v): p, q = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t); e = 0.016 * np.sin(7 * q + s.seed) + 0.010 * np.sin(19 * p); g = np.random.default_rng(s.seed); far = w / 2 - np.abs(p); C = np.where((((far > 0.09) & (far < 0.15)) | ((far > 0.18) & (far < 0.20)))[..., None], b, np.where(((far > 0.21) & (far < 0.25))[..., None], c, a)) * (g.uniform(0.90, 1.08, u.shape) * (1 - 0.13 * (np.sin(5 * p + 3 * q + s.seed) > 0.7)))[..., None]; return C, 0.006 + 0.006 * np.sin(6 * p + 2 * q), (np.abs(p) < w / 2 + e) & (np.abs(q) < d / 2 + e)
        s.laid(z, f, w * 1.2 + 0.1, d * 1.35 + 0.1, draw, at)

    def slab(s, z, hex=0x1d1712): box((2 * s.x1 - 0.06, s.y1 - s.y0 - 0.06, 0.02), (0, (s.y0 + s.y1) / 2, z), paint(hex), 0)
    def core(s, z): box((2 * s.x1 - 0.10, s.y1 - s.y0 - 0.12, z - 0.05), (0, (s.y0 + s.y1) / 2 + 0.03, (z - 0.05) / 2), paint(0x1d1712), 0)

    def open(s, F):
        """The plan of one floor, laid on the ground whichever floor it is."""
        z, f = level(0), F - 1; s.wide = 0.09; s.floor(z, f); s.front(f, z, FRONT_LOW, True); s.sides(z, f); s.back(z, f); s.inside(z, f); s.cut(z, f); f or s.foot()

    def cut(s, z, f):
        """The walls end on one straight line, in a dark beam."""
        y, l = (s.y0 + s.y1) / 2, s.y1 - s.y0; R_ = s.runs(f); wooden([((a + b) / 2, s.front_y, z + FRONT_LOW) for a, b in R_] + [(k * (s.x1 - WALL / 2), y, z + LOW) for k in (-1, 1)] + [(0, s.back_y, z + BACK_LOW)], [(b - a, s.cap, 0.045) for a, b in R_] + [(s.cap, l, 0.045)] * 2 + [(2 * s.x1 + 0.01, s.cap, 0.05)], s.edge, seed=4); f == 0 and (s.step(), s.threshold(z))

    def closed(s, F): s.seed += 37 * (F - 1); [s.front(f, level(f), STOREY, False) for f in range(F)]; s.core(level(F)); s.roof(level(F)); s.foot()
    def floor(s, z, f): s.boards(z, f)

    def way(s, z, f):
        """The ladder up from the ground, and upstairs the hatch it comes through: a pale frame, and light from below, for it is the only way in."""
        x, y = -s.x1 + WALL + 0.24, s.y1 - WALL - 0.02
        if f == 0: return ladder(x - 0.10, z, s.beam, y, 0.98, 0.20)
        x += 0.09; y -= 0.72; box((0.44, 0.62, 0.02), (x, y - 0.36, z + 0.002), paint(0x1a130c), 0); box((0.40, 0.40, 0.02), (x, y - 0.44, z + 0.004), paint(0x7a5a34, glow=0.16), 0); wooden([(x, y - 0.36 + k * 0.33, z + 0.02) for k in (-1, 1)] + [(x + k * 0.25, y - 0.36, z + 0.02) for k in (-1, 1)], [(0.58, 0.075, 0.055)] * 2 + [(0.075, 0.60, 0.055)] * 2, s.worn, seed=s.seed); pale = timber(s.worn[0]); [beam((x + k * 0.11, y - 0.56, z), (x + k * 0.10, y - 0.12, z + 0.46), 0.036, pale, 0.004) for k in (-1, 1)]; [beam((x - 0.11, y - 0.56 + 0.44 * t, z + 0.46 * t), (x + 0.11, y - 0.56 + 0.44 * t, z + 0.46 * t), 0.030, pale, 0.003) for t in (0.22, 0.50, 0.78)]

    def foot(s, count=170):
        """Grass at the foot of the front, but not before the door."""
        rnd = np.random.default_rng(s.seed); n = int(count * s.W); x = rnd.uniform(s.x0 - 0.03, s.x1 + 0.03, n); y = s.y0 - 0.02 - np.abs(rnd.normal(0, 0.05, n)); k = np.abs(x - s.door) > 0.33; s.grass(x[k], y[k])

    def grass(s, x, y, length=0.10): n = len(x); rnd = np.random.default_rng(s.seed); blades(np.stack([x, y, np.arange(n), rnd.uniform(0.4, 1.2, n), rnd.integers(3, size=n)], 1), GRASS, length, seed=s.seed)

    def ragged(s, k, most=0.5):
        """How high what is left of a wall is, along it: torn up and down, and in the back and one side broken through."""
        r = random.Random(s.seed + 7 * k); a, b, c = (r.uniform(0, 6) for _ in range(3)); u0, u1 = (s.x0, s.x1) if k < 2 else (s.y0, s.y1); hole, half = u0 + (u1 - u0) * r.uniform(0.25, 0.75), r.uniform(0.16, 0.26) if k in (1, 3) and s.W > 1 else 0.0; g = most / 0.5
        return lambda u: SILL + max(0.04, min(most, g * (0.23 + 0.15 * math.sin(1.9 * u + a) + 0.12 * math.sin(4.3 * u + b) + 0.08 * math.sin(11 * u + c))) * (min(1.0, max(0.0, (abs(u - hole) - half) / 0.30)) if half else 1.0))

    wreck, rafters = None, None  # of what a fallen roof lies there: colours, the size of a piece, the kind of paint; and of what its beams are

    def heaps(s):
        """Where the house has come down: high in one or two corners, low along the walls, nothing much in the middle of a tile, so that squads stand clear of it. Returns its height over the floor."""
        r = random.Random(s.seed + 70); X, m, Y = s.x1 - 0.10, (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 - 0.10; small = s.W == 1; corners = [c for c in ((-1, 1), (1, 1), (1, -1), (-1, -1)) if c[1] > 0 or abs(c[0] * X - s.door) > 1.1]; r.shuffle(corners); corners.sort(key=lambda c: -c[1]); B = []
        for a, b in corners[:1 if small else 2] if len(corners) < 3 or r.random() < 0.5 else (corners[0], corners[-1]): B.append((a * X, m + b * Y, r.uniform(0.62, 0.72) if small else r.uniform(0.95, 1.20), r.uniform(0.95, 1.3) if small else r.uniform(1.3, 1.7), r.uniform(0.50, 0.66)))
        for a in np.arange(-X + 0.4, X, 1.05): B.append((a + r.uniform(-0.3, 0.3), m + Y, r.uniform(0.5, 0.8), r.uniform(0.50, 0.75), r.uniform(0.18, 0.36)))
        for k in (-1, 1):
            for b in np.arange(s.y0 + 0.7, s.y1 - 0.5, 1.25): r.random() < 0.85 and B.append((k * X, b + r.uniform(-0.3, 0.3), r.uniform(0.34, 0.52), r.uniform(0.5, 0.9), r.uniform(0.16, 0.32)))
        for a in np.arange(-X + 0.4, X, 1.0): abs(a - s.door) > 0.75 and B.append((a, s.y0 + 0.12, r.uniform(0.4, 0.6), r.uniform(0.30, 0.45), r.uniform(0.12, 0.20)))
        rows = [k * DEPTH + 0.06 * DEPTH for k in range(s.H)]
        def high(x, y):
            x, y = np.asarray(x, float), np.asarray(y, float); H = np.zeros(np.broadcast(x, y).shape)
            for a, b, u, v, h in B: d = np.hypot((x - a) / u, (y - b) / v) * (1 + 0.14 * np.sin(4 * np.arctan2((y - b) / v, (x - a) / u) + 9 * a)); H = np.maximum(H, h * np.clip(1 - d, 0, 1) ** 0.85)
            free = np.min([np.hypot((x - a) / (0.5 * TILE), (y - b) / (0.5 * DEPTH)) for a in s.tiles for b in rows], 0); return np.minimum(H * (1 + 0.16 * np.sin(6.3 * x + s.seed) * np.sin(5.1 * y)), np.minimum(0.05 + 0.62 * np.clip((free - 0.45) / 0.55, 0, 1), 0.12 + 0.8 * np.clip(y - s.y0 - 0.12, 0, 9)))  # low behind the front wall, where one would look under it
        return high

    def lying(s, high, density, seed, wild=14, low=0.03, stray=0.03):
        """Places on the heaps, thick where they are high, and how things lie there: (x, y, z), and three turns for each that follow the slope."""
        r = np.random.default_rng(seed); n = int(density * (s.x1 - s.x0) * (s.y1 - s.y0)); x, y = r.uniform(s.x0 + 0.15, s.x1 - 0.15, n), r.uniform(s.y0 + 0.15, s.y1 - 0.15, n); H = high(x, y); k = r.random(n) < np.where(H > low, np.clip(0.25 + H / 0.10, 0, 1), stray); x, y, H = x[k], y[k], H[k]; n = len(x); e = 0.05
        N = np.stack([(high(x - e, y) - high(x + e, y)) / 2 / e, (high(x, y - e) - high(x, y + e)) / 2 / e, np.ones(n)], 1) + np.column_stack([r.normal(0, math.radians(wild), (n, 2)) * np.where(H > low, 1, 0.3)[:, None], np.zeros(n)]); N /= np.linalg.norm(N, axis=1, keepdims=True); q = r.uniform(0, 6.283, n); U = np.stack([np.cos(q), np.sin(q), 0 * q], 1); U -= N * (U * N).sum(1, keepdims=True); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(N, U)
        return np.column_stack([x, y, SILL + H + r.uniform(0.0, 0.035, n) * (H > low)]), np.degrees(np.stack([np.arctan2(W[:, 2], N[:, 2]), -np.arcsin(np.clip(U[:, 2], -1, 1)), np.arctan2(U[:, 1], U[:, 0])], 1))

    def strew(s, high, seed):
        """What the roof was made of, on top of it all."""
        hexes, size, kind = s.wreck or (s.tile, (0.17, 0.24, 0.028), "ashlar"); P, T_ = s.lying(high, 2.1 / (size[0] * size[1]), seed); r = np.random.default_rng(seed); many(P, np.array(size) * np.column_stack([r.uniform(0.55, 1.1, len(P)), r.uniform(0.35, 1.05, len(P)), np.ones(len(P))]), hexes, turn=T_, seed=seed, kind=kind, grain=0.8 if kind == "leather" else 0.1, bevel=0.006)

    def came_down(s, stone=None, dust=(0x4d4131, 0x6a5b46), pieces=True):
        """The house itself, lying in its own walls."""
        high, stone, r = s.heaps(), stone or s.stone, random.Random(s.seed + 71); n = 40 * s.W; X, Y = np.meshgrid(np.linspace(s.x0 + 0.08, s.x1 - 0.08, n), np.linspace(s.y0 + 0.08, s.y1 - 0.08, 56 * s.H)); H = high(X, Y); H[0] = 0; g = np.random.default_rng(s.seed); k = np.clip(0.5 + 0.3 * np.sin(5 * X + s.seed) * np.sin(4 * Y) + g.normal(0, 0.22, X.shape), 0, 1); skin(X, Y, SILL - 0.045 + 1.02 * H + 0.012 * g.normal(0, 1, X.shape) * (H > 0.03), blend(np.tile(hue(dust[0]), (*X.shape, 1)), hue(dust[1]), k))
        s.strew(high, s.seed + 1); P, T_ = s.lying(high, 9, s.seed + 2, 24, 0.05, 0.05); z = g.uniform(0.09, 0.20, (len(P), 1)); P[:, 2] += 0.02; many(P, z * np.array((1.35, 1.0, 0.8)), stone, turn=T_, seed=s.seed + 3, bevel=0.016)
        spots = [(x, y) for x, y in zip(g.uniform(s.x0 + 0.3, s.x1 - 0.3, 900), g.uniform(s.y0 + 0.4, s.y1 - 0.4, 900)) if float(high(x, y)) > (0.26 if s.W > 1 else 0.20)]; r.shuffle(spots); z = lambda x, y: SILL + float(high(x, y)); wood = [timber(h) for h in s.rafters or s.woods]; black = timber(0x2c2521); put = []
        for x, y in spots:  # pieces of wall that fell in one, and the beams across them
            if not pieces or len(put) >= max(1, s.W * s.H // 2) or any(math.hypot(x - a, y - b) < 1.2 for a, b in put): continue
            put.append((x, y)); q = r.uniform(-0.6, 0.6); tilt = r.uniform(18, 38); c, d = math.cos(q), math.sin(q); e, f = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); R_ = np.array(((c, -d, 0), (d, c, 0), (0, 0, 1))) @ np.array(((1, 0, 0), (0, e, -f), (0, f, e))); L = [((i - 1 + 0.5 * (j % 2)) * 0.21, (j - 1) * 0.115, 0) for j in range(3) for i in range(3 - j % 2 * (r.random() < 0.7))]; many(np.array(L) @ R_.T + (x, y, z(x, y) + 0.07), (0.20, 0.108, WALL), stone, turn=0.6, basis=R_, seed=s.seed + len(put), bevel=0.012)
        for i, (x, y) in enumerate(spots[-(s.W + s.H + 1 if s.W > 1 else 2):]):
            left = 1 if x < 0 else -1; l = r.uniform(1.0, 1.55) if s.W > 1 else r.uniform(0.6, 0.9); q = r.uniform(-1.25, 1.25); u, v = x + left * l * math.cos(q), y + l * math.sin(q); u, v = min(max(u, s.x0 + 0.2), s.x1 - 0.2), min(max(v, s.y0 + 0.3), s.y1 - 0.2); beam((x, y, z(x, y) + 0.10), (u, v, z(u, v) + 0.045), r.uniform(0.075, 0.10), black if r.random() < 0.3 else wood[i % len(wood)], 0.010)
        for x, y in spots[len(spots) // 2:][:3 * s.W * s.H]: l, q = r.uniform(0.2, 0.42), r.uniform(0, 3.14); u, v = l * math.cos(q), l * math.sin(q); a, b = (min(max(x - u, s.x0 + 0.1), s.x1 - 0.1), y - v), (min(max(x + u, s.x0 + 0.1), s.x1 - 0.1), y + v); beam((*a, z(*a) + 0.05), (*b, z(*b) + 0.08), 0.042, wood[int(9 * l) % len(wood)], 0.005)

    def rubble_(s, hexes, count, seed, size=0.13, flat=1.0, kind="ashlar"):
        """Broken stones, tiles or boards on the floor, close along the walls and thin where people stand."""
        rnd = np.random.default_rng(seed); n = int(count * s.W * s.H); x, y = rnd.uniform(s.x0 + 0.1, s.x1 - 0.1, n), rnd.uniform(s.y0 + 0.1, s.y1 - 0.1, n); edge = np.minimum(np.minimum(x - s.x0, s.x1 - x), np.minimum(y - s.y0, s.y1 - y) * 0.6); k = rnd.random(n) < np.clip(1.2 - 2.4 * edge, 0.07, 1); n = k.sum(); S = size * rnd.uniform(0.5, 1.3, (n, 1)) * np.array((1.3, 1.0, 0.8 * flat))
        many(np.column_stack([x[k], y[k], SILL + S[:, 2] * 0.4]), S, hexes, turn=np.column_stack([rnd.normal(0, 14 * flat, (n, 2)), rnd.uniform(0, 180, n)]), seed=seed, kind=kind, bevel=0.012)

    def dirt(s, hexes, seed=3, light=None):
        """Trodden earth or ash inside the walls."""
        X, Y = np.meshgrid(np.linspace(s.x0 + 0.05, s.x1 - 0.05, 30 * s.W), np.linspace(s.y0 + 0.05, s.y1 - 0.05, 44 * s.H)); m, n = X.shape; a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); k = np.clip(0.5 + 0.22 * np.sin(2.3 * X + seed) + 0.22 * np.sin(1.7 * Y + 2 * seed) + 0.15 * np.sin(5 * X + 3 * Y), 0, 1)[..., None] + np.random.default_rng(seed).normal(0, 0.10, (m, n, 1)); C = np.clip((hue(hexes[0]) * (1 - k) + hue(hexes[1]) * k) * (light(X, Y)[..., None] if light else 1), 0.004, 1)
        solid(np.stack([X, Y, SILL - 0.02 + 0.012 * np.sin(3 * X + Y) * np.sin(2 * Y)], -1).reshape(-1, 3), np.stack([a, a + 1, a + n + 1, a + n], 1), paint(0x808080, kind="ashlar", tint=True, rough=0.95), tint=C.reshape(-1, 3))

    def fallen(s, hexes, count, seed, thick=0.085, char=0.35):
        """Beams that came down, along the walls and across the corners."""
        rnd = random.Random(seed); black = (0x2c2521, 0x352c26)
        for i in range(count):
            left = i % 2 * 2 - 1; l = rnd.uniform(0.7, 1.25); t = left * rnd.uniform(35, 80) + 90; x = left * (s.x1 - 0.18 - abs(math.cos(math.radians(t))) * l / 2 - rnd.uniform(0, 0.12)); y = s.y0 + 0.45 + (s.y1 - s.y0 - 0.8) * (i + rnd.uniform(0.2, 0.8)) / count
            wooden([(x, y, SILL + 0.07 + 0.10 * rnd.random())], (l, thick, thick), black if rnd.random() < char else hexes, turn=(0, rnd.uniform(-9, 9), t), seed=i)


def set_of_houses(kind, tower, sizes=SIZES, letter=""):
    """The pictures of one design: every size with its roof, open and fallen."""
    make = lambda W, H: (tower if (W, H) == (1, 1) else kind)(W, H); out = {}
    for W, H, F in sizes: out[f"house-{W}x{H}-{F}{letter}"] = lambda W=W, H=H, F=F: make(W, H).closed(F); out[f"open-{W}x{H}-{F}{letter}"] = lambda W=W, H=H, F=F: make(W, H).open(F)
    if not letter: out.update({f"ruin-{W}x{H}": lambda W=W, H=H: make(W, H).ruin() for W, H in dict.fromkeys((w, h) for w, h, _ in sizes)})
    return out


# ---------------------------------------------------------------- the common houses: timber frames with tiled roofs, and a tower of stone

STONE_, TILES, MOSSY = (0x857f72, 0x918a7a, 0x79736a, 0x979080, 0x7e7a68), (0x663d32, 0x5c362c, 0x70473a, 0x543128, 0x644136), (0x5c4b35, 0x625638, 0x5b4231)


class Timbered(House):
    """Oak posts and plaster on a stone foot."""
    plaster, stone, tile, shutter, moss = 0xa89b7d, STONE_, TILES, 0x4a5a50, MOSSY; high_foot = 0.16

    def setup(s): s.wall, s.cloth = paint(s.plaster, kind="ashlar"), paint(s.shutter, kind="leather", grain=0.5); s.woods = (s.wood, 0x5d442d, 0x4d3622); s.lintel = 0.0

    def posts(s, f): return sorted({s.x0 + 0.035, s.x1 - 0.035, *(x + TILE / 2 for x in s.tiles[:-1]), *(x for x in s.tiles if f or x != s.door)} | ({s.door - 0.325 - s.wide, s.door + 0.325 + s.wide} if f == 0 else set()))

    def front(s, f, z, high, cut):
        y, foot = s.y0 + 0.035, min(s.high_foot, high - 0.09)
        for a, b in s.runs(f):
            if f == 0: stonework(s.stone, s.seed + int(a * 9), a, b, s.front_y - 0.012, -0.02, z + foot, WALL + 0.045, 0.09)
            box((b - a, WALL - 0.03, high), ((a + b) / 2, s.front_y + 0.012, z + high / 2), s.wall, 0); wooden([((a + b) / 2, y, z + h) for h in ([foot + 0.03 if f == 0 else 0.03] + [0.42, high - 0.04] * (not cut))], (b - a, 0.072, 0.07), s.woods, seed=s.seed + f)
        wooden([(x, y - 0.004, z + high / 2 + 0.04 * (f == 0)) for x in s.posts(f)], (0.075, 0.075, high - 0.08 * (f == 0)), s.woods, seed=s.seed + 3 + f)
        if f and not cut: n = 5 * s.W; wooden([((i + 0.5) / n * 2 * s.x1 - s.x1, s.y0 - 0.005, z - 0.075) for i in range(n)], (0.075, 0.09, 0.075), s.woods, seed=5); wooden([(0, y - 0.018, z - 0.005)], (2 * s.x1 + 0.03, 0.09, 0.075), s.woods)
        if cut: return
        for i, x in enumerate(s.bays(f)):
            window(x, z + 0.665, 0.28, 0.32, s.beam, s.y0 + 0.052, (3 * i + 2 * f + s.W) % 5 == 0, s.cloth); k = 1 if i % 2 else -1; low = foot + 0.05 if f == 0 else 0.06; beam((x - k * 0.33, y + 0.002, z + low), (x + k * 0.33, y + 0.002, z + 0.40), 0.05, s.beam)
        if f == 0: s.doorway(z)

    def doorway(s, z):
        """A plank door a little higher than a man, and the step before it."""
        wooden([(s.door + (i - 2) * 0.108, s.y0 + 0.055, z + 0.49) for i in range(5)], (0.103, 0.04, 0.98), (0x5e4a33, 0x544129, 0x67523a), seed=2); [box((0.50, 0.03, 0.035), (s.door, s.y0 + 0.032, z + h), s.iron, 0.004) for h in (0.24, 0.76)]; ball((s.door + 0.19, s.y0 + 0.02, z + 0.50), (0.022, 0.022, 0.022), s.iron); wooden([(s.door, s.y0 + 0.028, z + 1.02)], (0.76, 0.085, 0.085), s.woods); s.step()

    def step(s): box((0.66, 0.17, 0.07), (s.door, s.y0 - 0.02, 0.025), paint(s.stone[1], kind="ashlar"), 0.018)

    def sides(s, z, f):
        for k in (-1, 1): box((WALL - 0.02, s.y1 - s.y0 - 0.12, LOW), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), s.wall, 0); wooden([(k * (s.x1 - WALL / 2), s.y0 + 0.05, z + LOW / 2)], (WALL, 0.10, LOW), s.woods)

    def back(s, z, f):
        y = s.back_y; box((2 * s.x1, WALL - 0.03, BACK_LOW), (0, y, z + BACK_LOW / 2), s.wall, 0); wooden([(0, y - 0.05, z + 0.03)], (2 * s.x1, 0.055, 0.06), s.woods); wooden([(x, y - 0.052, z + BACK_LOW / 2) for x in s.posts(1)], (0.07, 0.06, BACK_LOW), s.woods); [window(x, z + 0.50, 0.27, 0.34, s.beam, y - 0.02, day=True) for x in s.bays(f, True)]

    def inside(s, z, f):
        y, wood, stuff = s.y1 - WALL, (0x5f4830, 0x6a5137, 0x553f29), [paint(h) for h in (0x7a6b4c, 0x857553, 0x6e6044)]; crate, wool = timber(0x634a30), WOOL[f % 3]
        for i, x in enumerate(s.tiles):
            what = ("hearth", "table", "store")[(i + s.W - 1) % 3] if f == 0 else ("bed", "shelf", "bed")[i % 3]
            if what == "hearth": hearth(x, y - 0.16, z, s.stone); shelf(x + 0.52, y - 0.10, z, wood) if s.W > 1 else None; sack(x - 0.50, y - 0.18, 0.26, stuff[1], i, z)
            elif what == "table": table(x + 0.02, y - 0.24, z, wood); bench(x + 0.02, y - 0.58, z, wood, 0.5); barrel(x + 0.56, y - 0.16, 0.10, timber(0x634a2e), s.iron, z)
            elif what == "store": [sack(x + a, y - b, c, stuff[j], j + i, z) for j, (a, b, c) in enumerate(((-0.42, 0.16, 0.28), (-0.16, 0.20, 0.30), (-0.30, 0.42, 0.24)))]; chest(x + 0.35, y - 0.17, z, crate, s.iron)
            elif what == "bed": bed(x + (0.30 if i == 0 else -0.10), y - 0.25, z, wood, WOOL[(i + f) % 3]); chest(s.x1 - WALL - 0.24, y - 0.16, z, crate, s.iron) if i == s.W - 1 and s.W > 2 else None
            else: shelf(x - 0.30, y - 0.10, z, wood); table(x + 0.32, y - 0.23, z, wood, 0.5, 0.36)
        s.rugs(z, f); s.way(z, f)
        for i, (k, side) in enumerate(s.along(f)):
            x, v = side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05
            if (i + f) % 3 == 0: barrel(x, v, 0.085, timber(0x634a2e), s.iron, z)
            elif (i + f) % 3 == 1: sack(x, v, 0.25, stuff[i % 3], i + 3, z)
            else: many([(x, v, z + 0.17), (x, v - 0.24, z + 0.08), (x, v + 0.24, z + 0.08)], [(0.17, 0.62, 0.03), (0.15, 0.04, 0.16), (0.15, 0.04, 0.16)], wood, seed=i, kind="leather", grain=0.8)


    def rugs(s, z, f):
        l = s.light(f); mid = (s.y0 + s.y1) / 2 - 0.25
        if f == 0: rug(s.tiles[-1] * 0.45, mid, z, 0.62 * s.x1 + 0.35, 0.40 * (s.y1 - s.y0), (0x67462f, 0x776040, 0x4c4a40), s.seed, l)
        else: [rug(x, y, z, w, d, c, s.seed + i, l) for i, (x, y, w, d, c) in enumerate(((s.tiles[0] + 0.62, s.y1 - 1.55, 0.86, 1.0, (0x59605a, 0x77705c, 0x6a4c3c)), (s.tiles[-1] - 0.05, mid - 0.7, 0.80, 1.7, (0x6e5038, 0x807052, 0x515850)))[:2 if s.W > 2 or s.H > 2 else 1])]

    def wings(s):
        mid, deep, half = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x1 + 0.05; lo, hi = s.y0 - 0.05, s.y1 + 0.05
        if s.W == 2: return [Wing("y", 0, half, lo, hi, RISE)] + ([Wing("x", s.y1 - 1.35, 1.40, -half, half, RISE - 0.02)] if s.H > 2 else [])
        if s.H == 2: return [Wing("x", mid, deep, -half, half, RISE), Wing("y", s.door, 0.86 if s.door == 0 else 0.78, lo, mid, 0.52)]
        return [Wing("x", mid, deep, -half, half, RISE)] + [Wing("y", x, 0.80, lo, mid, 0.55) for x in (s.tiles[0], s.tiles[2])]

    def chimneys(s): return {(2, 2): ((0.75, s.y1 - 1.1),), (3, 2): ((-1.55, s.y1 - 1.6),), (2, 3): ((-0.70, 1.0), (0.80, s.y1 - 0.8)), (3, 3): ((-1.0, s.y1 - 2.2), (1.35, s.y1 - 1.9))}[s.W, s.H]

    def roof(s, z):
        r = Roof(z, *s.wings()); r.shell(0x3a241d); s.cover(r); r.edges(s.beam)
        for w in r.wings:
            if w.axis != "y": continue
            r.gable(w, s.y0 + 0.045, s.wall); y, h, a = s.y0 + 0.035, w.rise, w.half; wooden([(w.c, y, z + 0.005)], (2 * a - 0.12, 0.085, 0.07), s.woods); [beam((w.c + k * a * 0.52, y, z + 0.02), (w.c + k * a * 0.30, y, z + h * 0.62), 0.05, s.beam) for k in (-1, 1)]; wooden([(w.c, y, z + h * 0.62)], (a * 0.74, 0.07, 0.055), s.woods); window(w.c, z + h * 0.32, 0.19, 0.16, s.beam, s.y0 + 0.06)
        m = masonry(*s.stone); [chimney(m, x, y, z + float(r.high(np.array(x), np.array(y))) - 0.12, 0.55, i) for i, (x, y) in enumerate(s.chimneys())]

    def cover(s, r): r.tiles(s.tile, s.seed, moss=s.moss); r.ridges(s.tile[:3], s.seed)

    def ruin(s):
        s.dirt((0x473b2d, 0x665742)); s.walls_left(0.10); rnd = random.Random(s.seed); [wooden([(x + rnd.uniform(-0.02, 0.02), y, SILL + h / 2)], (0.085, 0.085, h), (0x2c2521, 0x40332a) if rnd.random() < 0.6 else s.woods, turn=(rnd.uniform(-5, 5), rnd.uniform(-7, 7), 0), seed=int(9 * x)) for y in (s.y0 + 0.07, s.y1 - 0.07) for x in s.posts(1) if abs(x - s.door) > 0.2 for h in (rnd.uniform(0.20, 0.45) if y < 0 else rnd.uniform(0.35, 1.0),)]
        s.came_down(); s.foot(120); s.weeds(); s.step()

    def walls_left(s, row, half=0.29):
        for k, y, high, runs in ((0, s.front_y, 0.40, s.runs(0, half)), (1, s.back_y, 0.95, [(s.x0, s.x1)])): [stonework(s.stone, s.seed + k, a, b, y, -0.02, high + 0.10, WALL + 0.02, row, top=s.ragged(k, high)) for a, b in runs]
        for k, x in enumerate((s.x0 + WALL / 2, s.x1 - WALL / 2)): stonework(s.stone, s.seed + 5 + k, s.y0 + WALL, s.y1 - WALL, x, -0.02, 0.82, WALL + 0.02, row, axis=1, top=s.ragged(k + 2, 0.70))

    def weeds(s): rnd = np.random.default_rng(s.seed + 1); n = 60 * s.W * s.H; x, y = rnd.uniform(s.x0 + 0.1, s.x1 - 0.1, n), rnd.uniform(s.y0 + 0.1, s.y1 - 0.1, n); k = np.sin(3 * x + s.seed) + np.sin(2.1 * y) > 0.9; s.grass(x[k], y[k])


class StoneTower(Timbered):
    """A watchtower one tile wide, with thick walls and a steep cap of slates."""
    stone, pale, slate = (0x7d7a74, 0x88847b, 0x726f69, 0x918c81, 0x7b776a), (0x948e81, 0x9c9688, 0x8a8478), (0x4f545b, 0x464a50, 0x595d62, 0x41454b)

    def corners(s, z, high, y, sides=(-1, 1)): n = round(high / 0.135); h = high / n; many([(k * (s.x1 - 0.085 - 0.02 * (i % 2)), y, z + (i + 0.5) * h) for k in sides for i in range(n)], [(0.17 + 0.05 * (i % 2), WALL + 0.035, h - 0.007) for k in sides for i in range(n)], s.pale, turn=0.5, seed=s.seed, bevel=0.014)

    @property
    def wreck(s): return s.slate, (0.15, 0.20, 0.022), "ashlar"

    def front(s, f, z, high, cut):
        for a, b in s.runs(f, 0.32): stonework(s.stone, s.seed + f + int(9 * a), a, b, s.front_y, z - 0.06, high + 0.06, WALL, 0.125)
        s.corners(z - 0.06, high + 0.06, s.front_y - 0.006)
        if f and not cut: many([((i + 0.5) / 6 * 2 * s.x1 - s.x1, s.front_y - 0.022, z - 0.055) for i in range(6)], (2 * s.x1 / 6 - 0.006, WALL + 0.05, 0.07), s.pale, seed=f, bevel=0.016)
        if f == 0 and not cut: arch_door(s.door, s.y0 + 0.02, z, 0.62, 1.06, masonry(*s.pale), [timber(h) for h in (0x5e4a33, 0x544129, 0x67523a)], s.iron); s.step()
        elif not cut: box((0.30, 0.06, 0.50), (0, s.y0 + 0.012, z + 0.66), paint(s.pale[0], kind="ashlar"), 0.012); box((0.15, 0.05, 0.38), (0, s.y0 - 0.006, z + 0.66), paint(0x15110e), 0); box((0.40, 0.11, 0.05), (0, s.y0 - 0.01, z + 0.40), paint(s.pale[2], kind="ashlar"), 0.012); [box((0.018, 0.055, 0.38), (0, s.y0 - 0.010, z + 0.66), s.iron, 0)]

    def sides(s, z, f):
        for k in (-1, 1): x = k * (s.x1 - WALL / 2); stonework(s.stone, s.seed + k, s.y0 + WALL, s.y1, x, z - 0.05, LOW + 0.05, axis=1)

    def back(s, z, f):
        stonework(s.stone, s.seed + 9, s.x0, s.x1, s.back_y, z - 0.05, BACK_LOW + 0.05); y = s.back_y - WALL / 2; box((0.28, 0.05, 0.44), (0.16, y, z + 0.50), paint(s.pale[1], kind="ashlar"), 0.010); box((0.15, 0.05, 0.33), (0.16, y - 0.012, z + 0.50), paint(0x8c948c, glow=0.30), 0)

    def inside(s, z, f):
        y = s.y1 - WALL; barrel(s.x1 - 0.27, y - 0.15, 0.09, timber(0x634a2e), s.iron, z); s.way(z, f)
        if f: chest(0.10, y - 0.17, z, timber(0x634a30), s.iron)
        else: sack(0.14, y - 0.16, 0.24, paint(0x7a6b4c), 1, z)

    def roof(s, z):
        many([((i + 0.5) / 6 * 2 * s.x1 - s.x1, s.front_y - 0.022, z - 0.03) for i in range(6)], (2 * s.x1 / 6 - 0.006, WALL + 0.05, 0.07), s.pale, seed=7, bevel=0.016); r = Roof(z, Wing("y", 0, s.x1 + 0.05, s.y0 - 0.05, s.y1 + 0.05, RISE, hip=(s.y1 - s.y0) / 2 - 0.05)); r.shell(0x2c2e31); r.tiles(s.slate, s.seed, 0.13, 0.15, moss=(0x4f5340, 0x585a48)); r.ridges(s.slate[:2], s.seed, (0.12, 0.09, 0.04))
        lathe([(0.045, -0.04), (0.05, 0.02), (0.016, 0.06), (0.014, 0.16), (0.036, 0.19), (0.036, 0.215), (0.010, 0.25), (0, 0.33)], s.iron, 16, (0, (s.y0 + s.y1) / 2, z + RISE), raw=True)

    def ruin(s): s.dirt((0x464038, 0x625a4d)); s.walls_left(0.125, 0.32); s.came_down(s.stone + s.pale); s.foot(120); s.weeds(); s.step()


HOUSES = set_of_houses(Timbered, StoneTower)
