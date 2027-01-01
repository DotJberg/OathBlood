"""The land of the orcs: dry red steppe, thorn trees and bones, halls of logs and hide behind palisades."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import clay
from kit import *
from earth import *
from plants import *
from walls import SIDE, along, spans, pieces, straight, ends, SIDES, LENGTH, WALK, LOW, HIGH, evenly, hedge_shape
from houses import *
from clutter import *
from types import SimpleNamespace
from big import UPWARDS, plot, ring_grass, mound, broad_hill, hills, great_tree, trunk
from homes import House, Wing, Roof, set_of_houses, wooden, many, level, SILL, WALL, LOW, BACK_LOW, STOREY, RISE

DRY = (0x6b5934, 0x7c693e, 0x8d7a4a)
LOGS, HIDE, REDSTONE = (0x5a4330, 0x664d37, 0x4e3a2a, 0x6f563e), (0x6d5139, 0x7a5f43, 0x5f4632, 0x836b50), (0x80563f, 0x8c614a, 0x714a37)
TUSK, PAINT, ROPE = 0x9f9576, 0x6c2a20, 0x8a7148


def logs(): return [paint(h, kind="leather", grain=0.9) for h in LOGS]
def tusk(at, tip, r, bend=(0, 0, 0.08), mat=None): a, b = V(at), V(tip); return tube([a, a.lerp(b, 0.5) + V(bend), b], [r, r * 0.72, r * 0.10], mat or paint(TUSK, kind="bone", rough=0.8), seg=10)


def pole(x, y, high, r, mat, low=-0.05, lean=(0, 0), seed=0):
    """An upright log, hewn to a point, never quite round."""
    d = V((lean[0], lean[1], 1)); return aim(lathe([(r, low), (r * 1.02, high * 0.5), (r * 0.95, high - 2.6 * r), (r * 0.45, high - 0.9 * r), (0.0, high)], mat, 14, wobble=lambda q, k: 1 + 0.05 * math.sin(q * 3 + seed) + 0.03 * math.sin(q * 7 + seed), raw=True), V((x, y, 0)), d)


def skull(at, size, turn=0.0, tusks=True, hex=0x82795c):
    """The skull of something with tusks, facing the camera: low brow, sunken eyes, a long jaw."""
    m, dark = paint(hex, kind="bone", rough=0.9), paint(0x17110c, rough=1.0); s = size
    parts = [ball((0, 0.02 * s, 0.60 * s), (0.36 * s, 0.46 * s, 0.27 * s), m), ball((0, -0.36 * s, 0.33 * s), (0.20 * s, 0.32 * s, 0.24 * s), m), ball((0, -0.40 * s, 0.10 * s), (0.23 * s, 0.26 * s, 0.085 * s), m)]
    for k in (-1, 1):
        parts += [tube([V((k * 0.02 * s, -0.44 * s, 0.60 * s)), V((k * 0.18 * s, -0.42 * s, 0.70 * s)), V((k * 0.36 * s, -0.22 * s, 0.66 * s))], [0.060 * s, 0.075 * s, 0.045 * s], m, seg=10), tube([V((k * 0.13 * s, -0.46 * s, 0.38 * s)), V((k * 0.33 * s, -0.32 * s, 0.42 * s)), V((k * 0.36 * s, -0.05 * s, 0.50 * s))], [0.060 * s, 0.055 * s, 0.040 * s], m, seg=10), tube([V((k * 0.20 * s, -0.40 * s, 0.10 * s)), V((k * 0.30 * s, -0.14 * s, 0.14 * s)), V((k * 0.33 * s, 0.02 * s, 0.42 * s))], [0.075 * s, 0.070 * s, 0.045 * s], m, seg=10)]
        parts += [ball((k * 0.175 * s, -0.36 * s, 0.545 * s), (0.105 * s, 0.10 * s, 0.085 * s), dark), ball((k * 0.045 * s, -0.655 * s, 0.38 * s), (0.032 * s, 0.05 * s, 0.075 * s), dark)]
    parts += [box((0.050 * s, 0.05 * s, 0.09 * s), ((i - 2.5) * 0.064 * s, -0.625 * s + 0.018 * s * abs(i - 2.5), 0.17 * s), m, 0.010 * s) for i in range(6)]
    if tusks: parts += [tusk((k * 0.20 * s, -0.58 * s, 0.12 * s), (k * 0.31 * s, -0.76 * s, 0.52 * s), 0.055 * s, (k * 0.08 * s, -0.10 * s, 0), m) for k in (-1, 1)]
    return place(parts, at, (0, 0, turn))


# ---------------------------------------------------------------- walls

def palisade_arm(axis, way, reach):
    """Two rows of pointed logs with a walkway of split trunks between them, tied with rope."""
    rnd = random.Random(60 + 2 * axis + way); wide = 1.3 * SIDE * axis; m, rope = logs(), paint(ROPE, kind="leather", grain=0.5); L = reach or LENGTH[axis] / 2; n = round(LENGTH[axis] / 2 / 0.154); step = LENGTH[axis] / 2 / n
    for v in (-1, 1):
        for i in range(n):
            u = (i + 0.5) * step
            if u < L: x, y, _ = along(axis, u * way, v * (0.205 + wide) + rnd.uniform(-0.012, 0.012), 0); pole(x, y, 1.60 + rnd.uniform(-0.08, 0.09), step * 0.52, rnd.choice(m), lean=tuple(rnd.uniform(-0.012, 0.012) for _ in range(2)), seed=i)
        for z in (0.42, 1.06):  # a rail outside, lashed on
            tube([V(along(axis, 0, v * (0.30 + wide), z)), V(along(axis, (L + 0.004) * way, v * (0.30 + wide), z))], [0.030, 0.030], m[2], seg=8, n=1, round_ends=False)
            for i in range(0, n, 2):
                u = (i + 0.5) * step
                if u < L: tube([V(along(axis, u * way + 0.045 * math.cos(q) * 0.6, v * (0.30 + wide) + 0.040 * math.sin(q) , z + 0.045 * math.cos(q))) for q in np.linspace(0, 6.283, 11)], [0.011] * 11, rope, seg=6, n=1)
    for i in range(2 * n):
        u = (i + 0.5) * step / 2
        if u < L: a, b, _ = along(axis, u * way, 0, 0); box((step / 2 - 0.006, 0.34, 0.04) if axis == 0 else (0.34 + 2 * wide, step / 2 - 0.006, 0.04), (a, b, WALK - 0.06), rnd.choice(m), 0.006, (0, 0, rnd.uniform(-1.5, 1.5)))
    box((L, 0.30, WALK - 0.12) if axis == 0 else (0.30 + 2 * wide, L, WALK - 0.12), along(axis, way * L / 2, 0, WALK / 2 - 0.06), paint(0x1b140e), 0)


def bastion(x, r, high, many, seed, trophies=True):
    """A ring of heavier logs round a corner of the wall, with tusks and a painted band."""
    rnd = random.Random(seed); m, red, rope = logs(), paint(PAINT, kind="leather", grain=0.7), paint(ROPE, kind="leather", grain=0.5)
    for i in range(many): q = i / many * 6.283 + 0.2; pole(x + math.cos(q) * r, math.sin(q) * r, high + rnd.uniform(-0.09, 0.10), math.pi * r / many * 1.05, m[rnd.randrange(4)], seed=i)
    lathe([(r, high - 0.40), (r, high - 0.36), (0, high - 0.36)], m[2], 20, (x, 0, 0), raw=True)
    out = r * (1 + 3.3 / many)  # round the outside of the logs
    for z, k in ((high * 0.30, rope), (high * 0.68, red)): tube([(x + math.cos(q) * out, math.sin(q) * out, z + 0.008 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 41)], [(0.012, 0.036) if k is red else (0.018, 0.018)] * 41, k, seg=8, n=1, round_ends=False)
    if trophies: skull((x, -r * 1.22, high * 0.72), 0.24)
    for s in (-1, 1): tusk((x + s * r * 1.05, -r * 0.55, high * 0.60), (x + s * (r * 1.05 + 0.13), -r * 0.80, high * 0.60 + 0.28), 0.032, (s * 0.05, -0.02, -0.04))


def palisade_middle(sides):
    if not sides: bastion(-0.44, 0.22, 1.66, 9, 1, False); bastion(0.44, 0.22, 1.66, 9, 2, False)
    elif ends(sides): bastion(0, 0.27 + 1.1 * SIDE * SIDES[sides][0], 1.70, 10 + 4 * SIDES[sides][0], 3, False)
    elif not straight(sides): bastion(0, 0.32 + 1.1 * SIDE, 1.88, 15, 4)


def palisade(sides): pieces(sides, palisade_arm, palisade_middle)


def barricade_arm(axis, way, reach):
    """Trunks piled on each other behind crossed stakes."""
    rnd = random.Random(20 + 2 * axis + way); m = logs(); L = reach or LENGTH[axis] / 2; end = 0 if reach else way
    for v, z, r, k, shift in ((-0.085, 0.080, 0.088, 0, 0.10), (0.085, 0.080, 0.084, 3, -0.08), (0.0, 0.225, 0.082, 1, 0.05), (0.0, 0.370, 0.076, 0, -0.12)):
        for u, w in spans(rnd, shift * way, L + shift * end, 1.0): tube([V(along(axis, (u + (t - 0.5) * (w - 0.012)) * way, v + rnd.uniform(-0.008, 0.008), z + rnd.uniform(-0.006, 0.006))) for t in (0, 0.33, 0.66, 1)], [r, r * 1.02, r * 0.97, r], m[(k + int(u * 5)) % 4], seg=16, round_ends=False)
    n = 2 if axis == 0 else 3; step = LENGTH[axis] / 2 / n
    for i in range(n):
        u = (i + 0.5) * step
        if u < L:
            for v in (-1, 1): a = V(along(axis, u * way + 0.035 * v, -0.22 * v, -0.03)); b = V(along(axis, u * way + 0.035 * v, 0.17 * v, 0.62)); d = b - a; aim(lathe([(0.028, 0), (0.026, d.length - 0.12), (0, d.length)], m[(i + (v > 0)) % 4], 10, raw=True), a, d)
    dry_line(axis, (L + 0.03) * way, 0.17, 110, 30 + 2 * axis + way)


def dry_line(axis, far, v, count, seed):
    from walls import grass_line
    grass_line(axis, 0, far, v, count, seed, 0.085)


def barricade_middle(sides):
    m = logs()
    if not sides: [pole(s * 0.47, 0.02, 0.62, 0.05, m[1], lean=(0.10 * s, -0.05)) for s in (-1, 1)]
    elif ends(sides): axis, way = SIDES[sides]; x, y, _ = along(axis, -0.06 * way, 0, 0); pole(x, y, 0.64, 0.055, m[1], lean=(0.05, -0.05)); a = along(axis, -0.18 * way, -0.16, 0.06); boulder(a, (0.11, 0.10, 0.09), 3, paint(REDSTONE[0], kind="ashlar"))
    elif not straight(sides): [pole(x, y, h, 0.062, m[i], lean=(x * 0.4, y * 0.4)) for i, (x, y, h) in enumerate(((-0.10, -0.10, 0.70), (0.10, -0.09, 0.64), (0.09, 0.10, 0.72), (-0.10, 0.10, 0.66)))]; skull((0.0, -0.10, 0.50), 0.20)


def barricade(sides): pieces(sides, barricade_arm, barricade_middle)


THORN = (0x54412f, 0x6a5540, 0x413224)


def tangle(P, count, long, seed, hexes=THORN, thick=0.0075, thorns=True):
    """Branches that twist through each other from these places, with thorns."""
    rnd = np.random.default_rng(seed); n = len(P); d = rnd.normal(size=(n, 3)) * (1, 1, 0.55) + (0, 0, 0.35); d /= np.linalg.norm(d, axis=1, keepdims=True); steps = 7; S = [P]; l = long * rnd.uniform(0.6, 1.3, n)[:, None] / steps
    for _ in range(steps - 1): d = d + rnd.normal(0, 0.38, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); S.append(S[-1] + d * l)
    S = np.stack(S, 1); S[..., 2] = np.maximum(S[..., 2], 0.01); k = rnd.integers(3, size=n)
    for c in range(3): strands_object(S[k == c], hair_paint(hexes[c]), thick)
    if thorns: j = rnd.integers(1, steps, 3 * n); i = np.tile(np.arange(n), 3); a = S[i, j]; e = rnd.normal(size=(3 * n, 3)); e /= np.linalg.norm(e, axis=1, keepdims=True); t = np.linspace(0, 1, 3)[None, :, None]; strands_object(a[:, None] + e[:, None] * t * 0.045, hair_paint(0x8a7a5a), 0.0042)
    return S


def thorns_at(axis, u, v, z, count, seed): tangle(np.stack(along(axis, u, v, z), 1), count, 0.26, seed)


def zeriba_arm(axis, way, reach):
    """A bank of cut thorn branches, as thick and as high as a hedge."""
    rnd = np.random.default_rng(10 + 2 * axis + way); L = reach or LENGTH[axis] / 2; n = int(620 * L); u = rnd.uniform(0, L, n) * way; v, z = hedge_shape(u, axis, evenly(rnd.random(n)), rnd.uniform(0.45, 0.86, n)); thorns_at(axis, u, v, np.maximum(z - 0.06, 0.02), n, 5 + 2 * axis + way)
    k = int(900 * L); u = rnd.uniform(0, L, k) * way; v, z = hedge_shape(u, axis, evenly(rnd.random(k)), rnd.uniform(0.7, 1.0, k)); leafy(np.stack(along(axis, u, v, z), 1), np.stack(along(axis, 0 * u, v / 0.2, (z - 0.35) / 0.4), 1), 0.022, (0x4e4a28, 0x6b6434, 0x867a45), 6 + axis)
    c = 14; a = np.linspace(0, math.pi, 12); U, A = np.meshgrid(np.linspace(0, L, c) * way, a, indexing="ij"); V__, Z = hedge_shape(U, axis, A, 0.62); q = (np.arange(c - 1)[:, None] * 12 + np.arange(11)).ravel(); solid(np.stack(along(axis, U, V__, Z), -1).reshape(-1, 3), np.stack([q, q + 1, q + 13, q + 12], 1), paint(0x2a2018, rough=1.0)); dry_line(axis, (L + 0.03) * way, 0.18, 90, 40 + 2 * axis + way)


def zeriba_middle(sides):
    def clump(x, r):
        rnd = np.random.default_rng(3); n = 260; q, a = rnd.uniform(0, 6.283, n), rnd.uniform(0.1, 1.5, n); P = np.stack([x + np.cos(q) * np.cos(a) * r, np.sin(q) * np.cos(a) * r, np.sin(a) ** 0.6 * HIGH * 0.80], 1); tangle(P, n, 0.24, 4); lathe([(r * 0.8, 0.02), (r * 0.75, HIGH * 0.5), (0, HIGH * 0.66)], paint(0x2a2018, rough=1.0), 20, (x, 0, 0), raw=True)
    if not sides: clump(-0.44, 0.17); clump(0.44, 0.17)
    elif not straight(sides): clump(0, 0.18 if ends(sides) else 0.21)


def zeriba(sides): pieces(sides, zeriba_arm, zeriba_middle)


# ---------------------------------------------------------------- halls

def hide(points, mat, seed, sag=0.05, n=9, stitched=True):
    """A skin stretched between four points: upper left, upper right, lower right, lower left. It sags, and its edge is ragged."""
    a, b, c, d = (V(p) for p in points); rnd = random.Random(seed); V_ = []; normal = (b - a).cross(d - a).normalized()
    for i in range(n):
        for j in range(n): u, v = j / (n - 1), i / (n - 1); e = 0.018 * math.sin(u * 17 + seed) * (v in (0, 1)) + 0.018 * math.sin(v * 15 + seed) * (u in (0, 1)); p = a.lerp(b, u).lerp(d.lerp(c, u), v); V_.append(p + normal * sag * math.sin(math.pi * u) * math.sin(math.pi * v) + (c - a).normalized() * e)
    o = mesh(V_, [(i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j) for i in range(n - 1) for j in range(n - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012; return o


def studs(at, high, r, hexes, seed=1, pointed=False):
    """Upright logs side by side in one mesh, sawn off on top, or hewn to points."""
    at = np.asarray(at, float).reshape(-1, 3); n, m = len(at), 12; rnd = np.random.default_rng(abs(seed)); q = np.arange(m) / m * 6.283; high = np.broadcast_to(high, n); rows = ((1.0, 0.0), (1.03, 0.4), (0.97, 0.80), (0.94, 1.0)) if not pointed else ((1.0, 0.0), (1.03, 0.4), (0.96, 0.72), (0.05, 1.0)); a = rnd.uniform(0, 6.283, (n, 1)); w = r * rnd.uniform(0.92, 1.06, (n, 1)) * (1 + 0.05 * np.sin(2 * q + a) + 0.03 * np.sin(5 * q + a)); turn = rnd.normal(0, 0.012, (n, 2))
    P = np.stack([np.stack([at[:, :1] + turn[:, :1] * v * high[:, None] + np.cos(q) * w * k, at[:, 1:2] + turn[:, 1:] * v * high[:, None] + np.sin(q) * w * k, np.repeat((at[:, 2] + high * v)[:, None], m, 1)], -1) for k, v in rows], 1); i = np.arange(m); F = np.concatenate([np.stack([i + m * j, (i + 1) % m + m * j, (i + 1) % m + m * j + m, i + m * j + m], 1) for j in range(3)]); C = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=n)] * rnd.uniform(0.85, 1.12, (n, 1)); size = 4 * m
    solid(P.reshape(-1, 3), (F + size * np.arange(n)[:, None, None]).reshape(-1, 4), paint(0x808080, kind="leather", grain=0.9, tint=True), tint=np.repeat(C, size, 0), rest=(P - at[:, None, None] + rnd.uniform(11, 19, (n, 1, 1, 3))).reshape(-1, 3))
    if not pointed: T_ = P[:, 3] + (0, 0, 0.001); solid(T_.reshape(-1, 3), (np.array([(0, 1, 2, 3), (0, 3, 4, 5), (0, 5, 6, 7), (0, 7, 8, 9), (0, 9, 10, 11)]) + m * np.arange(n)[:, None, None]).reshape(-1, 4), paint(0x808080, kind="leather", tint=True), tint=np.repeat(np.array(hue(0x7c6547)) * rnd.uniform(0.75, 1.05, (n, 1)), m, 0))


def pelt(points, mat, seed, n=11):
    """A skin that follows these heights: `points(u, v)` gives a place for every pair from 0 to 1. Its edge is torn."""
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); torn = 0.022; U, V_ = u + torn * np.sin(11 * v + seed) * np.where(u < 0.01, 1, np.where(u > 0.99, -1, 0)), v + torn * np.sin(13 * u + 2 * seed) * np.where(v < 0.01, 1, np.where(v > 0.99, -1, 0)); P = points(U, V_); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); o = solid(P.reshape(-1, 3), np.stack([i, i + 1, i + n + 1, i + n], 1), mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012; return o


def sign(at, size, seed=0):
    """A sign in red paint: three claws, or a star of strokes."""
    red = paint(PAINT, rough=0.95); x, y, z = at; s = size
    for a, b in (((-0.45, 0.45), (-0.30, -0.45)), ((-0.05, 0.6), (0.05, -0.6)), ((0.35, 0.45), (0.42, -0.35))) if seed % 2 else (((-0.4, 0.5), (0.4, -0.5)), ((0.4, 0.5), (-0.4, -0.5)), ((0, 0.7), (0, -0.7))): tube([V((x + a[0] * s, y, z + a[1] * s)), V((x + b[0] * s, y, z + b[1] * s))], [(0.020, 0.004), (0.014, 0.004)], red, seg=8, n=2, side=(1, 0, 0))


def drum(x, y, r, high, z=0.0, tip=None):
    """A war drum: a hollow trunk, a hide and its lacing."""
    m, skin, rope = logs()[1], paint(0x9a8462, kind="leather"), paint(0x5a4630); parts = [lathe([(r * 0.86, 0), (r * 1.0, high * 0.5), (r * 0.94, high)], m, 24), lathe([(r * 1.0, high - 0.05), (r * 0.99, high - 0.015), (r * 0.90, high + 0.006), (0, high + 0.008)], skin, 28, raw=True), lathe([(r * 0.86, -0.02), (r * 0.86, 0.004), (0, 0.004)], skin, 20, raw=True)]
    for i in range(10): a, b, c = (j * 0.6283 for j in (i, i + 0.5, i + 1)); parts += [tube([(math.cos(p) * r * 1.0, math.sin(p) * r * 1.0, high - 0.05), (math.cos(q) * r * 0.93, math.sin(q) * r * 0.93, 0.04)], [0.007, 0.007], rope, seg=5, n=3) for p, q in ((a, b), (c, b))]
    return place(parts, (x, y, z), tip or (0, 0, 0))


def shield(x, y, z, r):
    """A round shield of planks and iron."""
    m, iron = logs()[3], paint(0x5a5753, metal=True, rough=0.65); return place([lathe([(0, -0.02), (r, -0.02), (r, 0), (r * 0.6, 0.014), (0, 0.02)], paint(PAINT, kind="leather", grain=0.7), 32, raw=True), lathe([(r * 0.95, 0.008), (r * 1.03, 0.004), (r * 1.03, -0.022), (r * 0.95, -0.022)], iron, 32, raw=True), ball((0, 0, 0.02), (r * 0.25, r * 0.25, r * 0.20), iron)], (x, y, z), (90, 0, 0))


class HideHall(House):
    """The hall of a clan: upright logs below, hides laced to a frame above, and a roof of hides over crossed poles."""
    wood, FLOOR, UPPER, red, blind = 0x4a3828, (0x5a4531, 0x533f2d, 0x614b36), (0x685a48, 0x605341, 0x70614d), REDSTONE, 0x14100d; edge, cap = (0x2b1e15, 0x32241a), 0.175; turf = (0x50392a, 0x5c4432)

    def setup(s): s.hides, s.bone, s.rope, s.m = [paint(h, kind="leather") for h in HIDE], paint(TUSK, kind="bone", rough=0.85), paint(ROPE, kind="leather", grain=0.5), logs()

    def row(s, a, b, y, z, high, axis=0, r=0.080, seed=0): n = max(1, round(abs(b - a) / 0.150)); u = a + (np.arange(n) + 0.5) / n * (b - a); studs(np.column_stack([u, 0 * u + y, 0 * u + z] if axis == 0 else [0 * u + y, u, 0 * u + z]), high(u) if callable(high) else high, r, LOGS, s.seed + seed)
    def rail(s, a, b, r=0.030, k=1): tube([V(a), (V(a) + V(b)) / 2 + V((0, 0, 0.008)), V(b)], [r, r * 1.05, r * 0.95], s.m[k], seg=10)

    def front(s, f, z, high, cut):
        for a, b in s.runs(f): (s.row(a, b, s.front_y, z - 0.08, high + 0.08, seed=f) if f == 0 else s.skins(a, b, z, high)); s.rail((a, s.y0 - 0.005, z + min(0.30, high - 0.08)), (b, s.y0 - 0.005, z + min(0.30, high - 0.08)))
        if f == 0: s.rocks_()
        else: s.rail((s.x0 - 0.03, s.y0 + 0.02, z - 0.06), (s.x1 + 0.03, s.y0 + 0.02, z - 0.06), 0.052); studs([(x, s.y0 + 0.03, z - 0.10) for x in np.linspace(s.x0 + 0.05, s.x1 - 0.05, 2 * s.W + 1)], high + (0.10 if not cut else 0.09), 0.052, LOGS, s.seed)
        if cut: return
        [s.hole(x, z + 0.66) for x in s.bays(f)]; s.rail((s.x0, s.y0 - 0.005, z + 0.97), (s.x1, s.y0 - 0.005, z + 0.97))
        if f == 0: s.doorway(z)
        elif s.W > 1: [sign((x, s.y0 - 0.015, z + 0.62), 0.26, i + f) for i, x in enumerate(s.tiles) if i % 2 == 0]

    def skins(s, a, b, z, high):
        n = max(1, round((b - a) / 0.62)); box((b - a, 0.03, high), ((a + b) / 2, s.front_y + 0.04, z + high / 2), paint(0x241a12), 0)
        for i in range(n): u0, u1 = a + i * (b - a) / n - 0.02, a + (i + 1) * (b - a) / n + 0.02; hide(((u0, s.y0 + 0.035, z + high), (u1, s.y0 + 0.035, z + high), (u1, s.y0 + 0.03, z - 0.02), (u0, s.y0 + 0.03, z - 0.02)), s.hides[(2 * i + s.seed) % 4], i + s.seed, -0.012)

    def hole(s, x, z, wide=0.26, high=0.30, y=None):
        """An opening to shoot from, framed with sticks."""
        y = s.y0 - 0.012 if y is None else y; box((wide, 0.08, high), (x, y + 0.025, z), paint(s.blind, rough=1.0), 0); [tube([V((x - wide / 2 - 0.05, y, z + k * high / 2)), V((x + wide / 2 + 0.05, y, z + k * high / 2))], [0.024, 0.022], s.m[3], seg=8, n=1) for k in (-1, 1)]; [tube([V((x + k * wide / 2, y - 0.012, z - high / 2 - 0.05)), V((x + k * wide / 2, y - 0.012, z + high / 2 + 0.05))], [0.024, 0.022], s.m[0], seg=8, n=1) for k in (-1, 1)]; tube([V((x, y + 0.005, z - high / 2)), V((x, y + 0.005, z + high / 2))], [0.011, 0.011], s.m[1], seg=6, n=1)

    def doorway(s, z):
        x, y = s.door, s.y0; box((0.56, 0.05, 1.02), (x, y + 0.06, z + 0.51), paint(s.blind, rough=1.0), 0); hide(((x - 0.28, y - 0.01, z + 1.0), (x + 0.05, y - 0.01, z + 1.0), (x - 0.08, y - 0.04, z + 0.06), (x - 0.27, y - 0.01, z + 0.02)), s.hides[1], 3, -0.02)
        studs([(x + k * 0.31, y + 0.02, z - 0.08) for k in (-1, 1)], 1.12, 0.062, LOGS, 3); s.rail((x - 0.44, y - 0.01, z + 1.03), (x + 0.44, y - 0.01, z + 1.03), 0.055, 3); [tusk((x + k * 0.36, y - 0.03, z + 0.02), (x + k * 0.30, y - 0.10, z + 0.80), 0.050, (k * 0.13, -0.05, 0)) for k in (-1, 1)]; skull((x, y - 0.05, z + 0.95), 0.27)

    def rocks_(s): rnd = random.Random(s.seed); n = 5 * s.W; [boulder((x, s.y0 - 0.02, -0.01), (0.11, 0.08, 0.07), i, paint(s.red[i % 3], kind="ashlar", grain=0.3)) for i, x in enumerate(np.linspace(s.x0 + 0.05, s.x1 - 0.05, n)) if abs(x - s.door) > 0.36]

    def floor(s, z, f):
        if f: return s.boards(z, f, 0.15)
        s.dirt(s.turf, light=s.light(0)); mid = (s.y0 + s.y1) / 2; lie = lambda x, y, w, d, hex, seed: pelt(lambda u, v: np.stack([x + w * (u - 0.5) + 0.09 * np.sin(6 * v + seed), y + d * (v - 0.5) + 0.12 * np.sin(5 * u + seed), SILL + 0.012 + 0.006 * np.sin(9 * u + 5 * v)], -1), paint(hex, kind="leather"), seed)
        if s.W > 1: lie(s.tiles[0] + 0.12, mid, 0.95, 1.5, 0x4f3a28, 4)
        if s.W * s.H > 4: lie(s.tiles[-1] - 0.15, mid - 0.9, 0.85, 1.25, 0x5d4a38, 9)

    def sides(s, z, f): [s.row(s.y0 + 0.10, s.y1 - 0.05, k * (s.x1 - 0.08), z - 0.06, LOW + 0.06, 1, 0.076, k) for k in (-1, 1)]

    def back(s, z, f):
        s.row(s.x0, s.x1, s.back_y, z - 0.05, BACK_LOW + 0.05, seed=4); [s.rail((s.x0 + 0.1, s.back_y - 0.09, z + h), (s.x1 - 0.1, s.back_y - 0.09, z + h), 0.024) for h in (0.12, 0.66)]; [s.hole(x, z + 0.44, 0.24, 0.28, s.back_y - 0.095) for x in s.bays(f, True)]

    def inside(s, z, f):
        y = s.y1 - WALL - 0.05; sacks_ = [paint(h) for h in (0x6f5c40, 0x7a6547, 0x635238)]
        for i, x in enumerate(s.tiles):
            what = ("fire", "drums", "store")[(i + s.W - 1) % 3] if f == 0 else ("furs", "arms", "furs")[i % 3]
            if what == "fire": [rock((x + 0.24 * math.cos(q), y - 0.36 + 0.30 * math.sin(q), z + 0.02), 0.058, k, s.red[k % 3]) for k, q in enumerate(np.linspace(0, 5.6, 9))]; [tube([V((x, y - 0.36, z + 0.05)), V((x + 0.17 * math.cos(q), y - 0.36 + 0.2 * math.sin(q), z + 0.02))], [0.026, 0.020], paint(0x1f1712, kind="leather", grain=0.9), seg=8, n=1) for q in (0.4, 1.9, 3.4, 5.0)]; [ball((x + a, y - 0.36 + b, z + 0.05), (0.032, 0.032, 0.018), paint(0x9a4418, glow=0.8)) for a, b in ((-0.05, 0.04), (0.05, -0.03), (0, 0.08))]
            elif what == "drums": drum(x - 0.18, y - 0.24, 0.16, 0.34, z); drum(x + 0.14, y - 0.18, 0.12, 0.27, z); shield(x + 0.48, y - 0.06, z + 0.36, 0.15)
            elif what == "store": [sack(x + a, y - b, c, sacks_[j], j + i, z) for j, (a, b, c) in enumerate(((-0.40, 0.18, 0.28), (-0.14, 0.20, 0.25)))]; skull((x + 0.22, y - 0.16, z), 0.22, -10); [tube([V((x + 0.42 + 0.05 * j, y - 0.04, z + 0.02)), V((x + 0.38 + 0.08 * j, y - 0.02, z + 0.44 - 0.04 * j))], [0.018, 0.022], s.bone, seg=8, n=2) for j in range(3)]
            elif what == "furs": [pelt(lambda u, v, d=d, w=w, h=h: np.stack([x + (0.30 if i == 0 else 0) + d + w * (u - 0.5) + 0.03 * np.sin(7 * v), y - 0.52 + 0.46 * v, z + h + 0.05 * np.sin(np.pi * u) * np.sin(np.pi * v)], -1), s.hides[k], k) for k, (d, w, h) in enumerate(((0.0, 0.80, 0.015), (0.08, 0.52, 0.05)))]; tube([V((x + 0.56, y - 0.50, z + 0.08)), V((x + 0.56, y - 0.08, z + 0.08))], [0.075, 0.072], s.hides[3], seg=14, n=2)
            else: shield(x - 0.36, y - 0.06, z + 0.34, 0.17); shield(x + 0.36, y - 0.06, z + 0.36, 0.17); drum(x, y - 0.17, 0.12, 0.26, z)
        s.way(z, f); [drum(side * (s.x1 - 0.29), s.y0 + (k + 1) * DEPTH - 0.05, 0.09, 0.19, z) if k % 1 < 0.5 else sack(side * (s.x1 - 0.27), s.y0 + (k + 1) * DEPTH - 0.05, 0.26, paint(HIDE[1], kind="leather"), 3, z) for k, side in s.along(f)]

    def wings(s):
        mid, deep, half = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x1 + 0.05; lo, hi = s.y0 - 0.05, s.y1 + 0.05
        if (s.W, s.H) == (3, 2): return [Wing("x", mid, deep, -half, half, RISE), Wing("y", 0, 0.90, lo, mid, 0.54)]
        return [Wing("y", 0, half, lo, hi, RISE)] + ([Wing("x", s.y1 - 1.9, 1.7, -half, half, RISE - 0.04)] if s.W == 3 else [])

    def roof(s, z): r = Roof(z, *s.wings()); r.shell(0x2c2016); s.cover(r); s.front_gables(r, z)

    def cover(s, r, size=0.85, poles=True):
        """Hides over the roof, each a little over the next, with poles on the seams that cross above the ridge."""
        n = 0; over = lambda P, on=r: np.stack([P[..., 0], P[..., 1], r.z + np.maximum(on.high(P[..., 0], P[..., 1]), -0.02)], -1)
        for w in r.wings:
            for k in w.slopes:
                m, rows = max(1, round(k.length / size)), max(1, round(k.run / 1.05))
                for j in range(rows):
                    for i in range(-(j % 2), m):
                        n += 1; at = lambda u, v, i=i, j=j: k.o + ((i + u * 1.10 - 0.05 + 0.4 * (j % 2)) * k.length / m).clip(0, k.length)[..., None] * k.e + ((j + v * 1.12 - 0.06 * (j > 0)) / rows).clip(0, 1)[..., None] * k.n * k.run
                        pelt(lambda u, v, at=at, n=n, j=j, w=w: over(at(u, v), w) + np.stack([0 * u, 0 * u, 0.016 + 0.014 * (n % 3) + 0.020 + 0.048 * (rows - 1 - j) - 0.030 * np.sin(np.pi * u.clip(0, 1)) * np.sin(np.pi * v.clip(0, 1)) + 0.008 * np.sin(9 * u + n) * np.sin(7 * v)], -1), s.hides[random.Random(n * 31 + s.seed).randrange(4)], n)
                if poles and not w.hip:
                    for i in range(m + 1): u = min(max(i * k.length / m, 0.03), k.length - 0.03); seen = [q for q in np.linspace(0, 1, 13) if r.high(*(k.o + u * k.e + q * k.run * k.n)) - q * k.rise < 0.03]; up = lambda q: V((*(k.o + u * k.e + q * k.run * k.n), r.z + q * k.rise + 0.065 + 0.030 * (rows - 1))); len(seen) > 3 and tube([up(seen[0]), up((seen[0] + seen[-1]) / 2), up(1.10 if seen[-1] == 1 else seen[-1])], [0.034, 0.031, 0.022], s.m[(i + n) % 4], seg=9)

            if w.hip:  # poles from the four corners to the ends of the ridge
                for p, q in zip(w.ridge(), (w.lo, w.hi)): [tube([V((w.c + k * w.half, q, r.z + 0.05)), V(((w.c + k * w.half + p[0]) / 2, (q + p[1]) / 2, r.z + w.rise / 2 + 0.07)), V((*p, r.z + w.rise + 0.09))], [0.036, 0.034, 0.026], s.m[k + 1], seg=9) for k in (-1, 1)]
        w = r.wings[0]; cx, cy = (0.52 * w.half, s.y0 + 1.5) if w.axis == "y" else (-0.30 * s.x1, w.c - 0.5 * w.half)
        for i in range(3): pelt(lambda u, v, i=i: over(np.stack([cx + (i - 1) * 0.21 + (u - 0.5) * 0.11 * np.sin(np.pi * v.clip(0.06, 0.94)) + 0.05 * np.sin(3 * v + i), cy + (v - 0.5) * (1.7 - 0.35 * abs(i - 1))], -1)) + np.array((0, 0, 0.140 if s.W > 2 else 0.105)), paint(PAINT, rough=0.95), i)  # the sign of the clan, to be seen from the hills

    def front_gables(s, r, z):
        for w in r.wings:
            if w.axis != "y" or w.hip: continue
            big = w.half > 1; r.gable(w, s.y0 + 0.045, s.hides[2]); s.rail((w.c - w.half, s.y0, z + 0.01), (w.c + w.half, s.y0, z + 0.01), 0.048, 3); y = w.lo - 0.02
            for k in (-1, 1): tube([V((w.c + k * (w.half + 0.03), y, z - 0.03)), V((w.c + k * w.half * 0.5, y, z + w.rise * 0.5 + 0.02)), V((w.c - k * 0.12, y, z + w.rise + 0.17))], [0.048, 0.044, 0.030], s.m[1 + (k > 0)], seg=10); tusk((w.c + k * (w.half - 0.06), y - 0.03, z + 0.03), (w.c + k * (w.half + 0.05), y - 0.07, z + 0.44), 0.046, (k * 0.09, 0, -0.04)); tube([V((w.c + k * w.half * 0.45, s.y0 + 0.02, z)), V((w.c + k * w.half * 0.45, s.y0 + 0.02, z + w.rise * 0.52))], [0.032, 0.030], s.m[0], seg=8, n=1)
            skull((w.c, s.y0 - 0.02, z + 0.10), 0.44 if big and s.W == 3 else 0.32)

    rafters = LOGS

    def strew(s, high, seed):
        """Torn hides over snapped poles."""
        P, T_ = s.lying(high, 30, seed, 16, 0.03, 0.03); many(P, (0.10, 0.34, 0.05), LOGS, turn=T_, seed=seed, kind="leather", grain=0.9, bevel=0.012); P, _ = s.lying(high, 1.5, seed + 1, 0, 0.10, 0.0); r = random.Random(seed)
        for i, (x, y, _) in enumerate(P):
            q, a, b = r.uniform(0, 3), r.uniform(0.40, 0.75), r.uniform(0.45, 0.85)
            def over(u, v, x=x, y=y, q=q, a=a, b=b, i=i): X, Y = np.clip(x + a * (u - 0.5) * math.cos(q) - b * (v - 0.5) * math.sin(q), s.x0 + 0.10, s.x1 - 0.10), np.clip(y + b * (v - 0.5) * math.cos(q) + a * (u - 0.5) * math.sin(q), s.y0 + 0.1, s.y1 - 0.1); return np.stack([X, Y, SILL + high(X, Y) + 0.075 + 0.030 * np.sin(8 * u + i) * np.sin(6 * v + 1)], -1)
            pelt(over, s.hides[i % 4], i)

    def ruin(s):
        s.dirt((0x3a2a1f, 0x553c2a)); gap = lambda u: np.where(np.abs(u - s.door) < 0.30, 0.02, 1.0); fallen = lambda k: lambda u, h=s.ragged(k, (0.42, 0.95, 0.70, 0.70, 0.70)[k]): np.array([max(0.06, h(v) - SILL + 0.09 * math.sin(31 * v)) for v in u])
        s.row(s.x0, s.x1, s.front_y, 0, lambda u: fallen(0)(u) * gap(u)); s.row(s.x0, s.x1, s.back_y, 0, lambda u: fallen(1)(u) + 0.08); [s.row(s.y0 + 0.1, s.y1 - 0.05, k * (s.x1 - 0.08), 0, fallen(k + 3), 1, 0.076, k) for k in (-1, 1)]
        s.came_down(s.red, (0x43301f, 0x634631), False)
        skull((s.x1 - 0.30, s.y1 - 0.5, SILL), 0.24, -20); s.foot(120)


class BoneHut(HideHall):
    """Wattle between posts, a coat of dry reed, and the ribs of some beast laid over it."""
    reed, rods = (0x6b5a38, 0x7a6741, 0x54462d), (0x6a5539, 0x5d4a32, 0x755f40)

    def weave(s, a, b, y, z, high, axis=0):
        """Rods woven round stakes, as strands in one go."""
        n, m = round(high / 0.034), max(6, int(abs(b - a) / 0.05)); u = np.linspace(a, b, m); rnd = np.random.default_rng(s.seed); h = z + (np.arange(n)[:, None] + 0.5) * high / n + rnd.normal(0, 0.003, (n, m)); d = y + 0.020 * np.sin(u / 0.16 * math.pi + np.arange(n)[:, None] * math.pi); U = np.broadcast_to(u, (n, m)); S = np.stack([U, d, h] if axis == 0 else [d, U, h], -1); c = rnd.integers(3, size=n); [strands_object(S[c == i], hair_paint(s.rods[i], tips=1.0), 0.019) for i in range(3) if (c == i).any()]

    def front(s, f, z, high, cut):
        for a, b in s.runs(f): box((b - a, 0.05, high - 0.02), ((a + b) / 2, s.front_y + 0.02, z + high / 2), paint(0x2a2018), 0); s.weave(a, b, s.y0 + 0.055, z, high); studs([(x, s.y0 + 0.045, z - 0.06) for x in np.linspace(a + 0.05, b - 0.05, max(2, round((b - a) / 0.75) + 1))], high + 0.09, 0.052, LOGS, s.seed + f)
        if f == 0: s.rocks_()
        else: s.rail((s.x0 - 0.03, s.y0 + 0.01, z - 0.05), (s.x1 + 0.03, s.y0 + 0.01, z - 0.05), 0.055)
        if not cut: [s.hole(x, z + 0.66) for x in s.bays(f)]; f == 0 and s.doorway(z)

    def sides(s, z, f): [(s.weave(s.y0 + 0.08, s.y1 - 0.05, k * (s.x1 - 0.06), z, LOW, 1), box((0.05, s.y1 - s.y0 - 0.1, LOW - 0.01), (k * (s.x1 - 0.06), (s.y0 + s.y1) / 2, z + LOW / 2), paint(0x5d4a32, kind="leather", grain=0.9), 0), studs([(k * (s.x1 - 0.06), y, z - 0.05) for y in np.linspace(s.y0 + 0.06, s.y1 - 0.06, 3 * s.H + 1)], LOW + 0.05, 0.052, LOGS, 5)) for k in (-1, 1)]
    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x0 - 0.05, s.x1 + 0.05, RISE - 0.08)]

    def cover(s, r):
        r.straw(s.reed, s.seed, count=1300); w = r.wings[0]; h = r.z + w.rise + 0.10; tube([V((w.lo - 0.02, w.c, h)), V((0, w.c, h + 0.03)), V((w.hi + 0.02, w.c, h))], [0.050, 0.062, 0.050], s.bone, seg=12, n=8); n = 5 * s.W // 2
        rnd = random.Random(s.seed); gone = rnd.randrange(1, n - 1)
        for i in range(n):
            if i == gone: continue
            x = w.lo + 0.22 + (w.hi - w.lo - 0.44) * i / (n - 1) + rnd.uniform(-0.09, 0.09); far = rnd.choice((1.0, 0.94, 0.86, 0.60)); lean = rnd.uniform(-0.10, 0.13); k = rnd.uniform(0.75, 1.15); tube([V((x, w.c, h)), V((x + lean * 0.5 + rnd.uniform(-0.03, 0.03), w.c - w.half * 0.45 * far, h + 0.02 - w.rise * 0.36 * far)), V((x + lean, w.c - w.half * 0.90 * far, h - w.rise * 0.86 * far))], [0.050 * k, 0.044 * k, 0.016 if far > 0.7 else 0.036], paint(rnd.choice((0x857b5f, 0x766c52, 0x6b6249)), kind="bone", rough=0.9), seg=10); ball((x, w.c, h + 0.05), (0.045, 0.07, 0.07), s.bone)
        skull((s.door, w.c - w.half * 0.98, r.z + 0.10), 0.46)

    def front_gables(s, r, z): s.rail((s.x0 - 0.05, s.y0, z + 0.0), (s.x1 + 0.05, s.y0, z + 0.0), 0.045, 3)


class LogTower(HideHall):
    """A lookout of whole logs laid across each other, under a pointed roof of hides with spikes round it."""
    def front(s, f, z, high, cut):
        n = max(2, round(high / 0.157)); h = high / n
        for a, b in s.runs(f): box((b - a, 0.06, high - 0.04), ((a + b) / 2, s.front_y, z + high / 2), paint(0x1b140e), 0); [tube([V((a, s.front_y, z + (i + 0.5) * h)), V(((a + b) / 2, s.front_y - 0.006, z + (i + 0.5) * h)), V((b, s.front_y, z + (i + 0.5) * h))], [h * 0.53, h * 0.55, h * 0.52], s.m[(i * 3 + f) % 4], seg=14, round_ends=False) for i in range(n)]
        studs([(k * (s.x1 - 0.055), s.y0 + 0.01, z - 0.08) for k in (-1, 1)], high + 0.10, 0.062, LOGS, 2 + f)
        if f == 0: s.rocks_()
        else: s.rail((s.x0 - 0.02, s.y0 - 0.02, z - 0.02), (s.x1 + 0.02, s.y0 - 0.02, z - 0.02), 0.045, 0); [tube([V((k * (s.x1 - 0.055) + math.cos(q) * 0.074, s.y0 + 0.01 + math.sin(q) * 0.074, z + 0.10 + 0.028 * j)) for q in np.linspace(0, 6.283, 13)], [0.013] * 13, s.rope, seg=6, n=1) for k in (-1, 1) for j in range(3)]
        if cut: return
        [s.hole(x, z + 0.66, 0.30, 0.32) for x in s.bays(f)]; s.doorway(z) if f == 0 else shield(0.44, s.y0 - 0.03, z + 0.50, 0.15) if f == 1 else skull((-0.44, s.y0 - 0.03, z + 0.44), 0.20)

    def wings(s): return [Wing("y", 0, s.x1 + 0.05, s.y0 - 0.05, s.y1 + 0.05, RISE, hip=(s.y1 - s.y0) / 2 - 0.05)]

    def roof(s, z):
        super().roof(z); studs([(x, s.y0 + 0.02, z - 0.16) for x in np.linspace(s.x0 + 0.05, s.x1 - 0.05, 8)], np.tile((0.34, 0.27), 4), 0.052, LOGS, 9, True); s.rail((s.x0, s.y0 - 0.05, z - 0.07), (s.x1, s.y0 - 0.05, z - 0.07), 0.028); mid = (s.y0 + s.y1) / 2
        pole(0, mid, z + RISE + 0.34, 0.034, s.m[1], low=z + RISE - 0.1); skull((0, mid - 0.06, z + RISE + 0.06), 0.26)


# ---------------------------------------------------------------- what grows

DUSTY = (0x3f4024, 0x5c5a30, 0x7b7443)


def thorn_tree(x, y, height, seed, greens=DUSTY, bark=0x5a4836, spread=0.30, dead=False):
    """A twisted trunk that parts low, and a flat crown above it like a table."""
    rnd = np.random.default_rng(seed); skin = paint(bark, kind="leather", grain=0.8); h = height; r = h * 0.024; fork = V((x + rnd.normal(0, 0.05), y + rnd.normal(0, 0.03), h * 0.40)); tube([V((x, y, -0.03)), V((x + rnd.uniform(-0.09, 0.09), y, h * 0.16)), V((x + rnd.uniform(-0.07, 0.07), y, h * 0.29)), fork], [r * 1.5, r * 1.05, r * 0.95, r * 0.85], skin, seg=12)
    for q in rnd.uniform(0, 6.283) + np.array((0, 2.1, 4.1)): tube([V((x, y, r)), V((x + math.cos(q) * r * 3.2, y + math.sin(q) * r * 3.2, -0.015))], [r * 0.6, r * 0.15], skin, seg=8)
    P, N, tips = [], [], []; many = 6
    for i in range(many):
        q = i / many * 6.283 + rnd.uniform(-0.3, 0.3); reach = h * spread * rnd.uniform(0.62, 1.0) * (0.35 if i == 0 else 1); tip = V((x + math.cos(q) * reach, y + math.sin(q) * reach * 0.9, h * rnd.uniform(0.84, 0.95))); mid = fork.lerp(tip, 0.5) + V((math.cos(q) * 0.06, math.sin(q) * 0.06, -0.05 * h)); tube([fork - V((0, 0, 0.03)), mid, tip], [r * 0.62, r * 0.42, r * 0.14], skin, seg=8)
        for j in range(3): a = q + (j - 1) * 0.6; e = tip + V((math.cos(a) * 0.17, math.sin(a) * 0.17, rnd.uniform(-0.01, 0.10))); tube([mid.lerp(tip, 0.35 + 0.2 * j), e], [r * 0.24, r * 0.06], skin, seg=6, n=3); tips += [e, mid.lerp(tip, 0.45 + 0.2 * j).lerp(e, 0.6), tip]
        if not dead: k = 620; s = h * spread * rnd.uniform(0.40, 0.56); a, d = rnd.uniform(0, 6.283, k), np.sqrt(rnd.random(k)); P.append(np.stack([tip.x + np.cos(a) * d * s, tip.y + np.sin(a) * d * s, tip.z + 0.03 + rnd.normal(0, 0.030, k) + 0.07 * (1 - d * d)], 1)); N.append(np.stack([np.cos(a) * d * 0.5, np.sin(a) * d * 0.5, 0 * d + 1], 1))
    if dead: tangle(np.array([tuple(p) for p in tips]), len(tips), 0.24, seed, thick=0.0085, thorns=False)
    else: leafy(np.concatenate(P), np.concatenate(N), 0.026, greens, seed + 1); Q = np.concatenate(P)[::16] - (0, 0, 0.05); tangle(Q, len(Q), 0.17, seed, thick=0.006)


def spurge(x, y, height, seed, green=(0x4a5432, 0x5a6239)):
    """A tree without leaves: ribbed fingers that all reach up from one stem."""
    rnd = np.random.default_rng(seed); m = [paint(h, rough=0.85, kind="bone") for h in green]; r = 0.050; ribs = lambda q, k: 1 + 0.16 * math.cos(q * 5)
    def finger(line, s, mat): o = tube(line, [r * s] * (len(line) - 1) + [r * s * 0.72], mat, seg=30, n=6); return o
    finger([V((x, y, -0.03)), V((x + 0.01, y, height * 0.45)), V((x, y, height))], 1.15, m[0])
    for i in range(11): q, u = i * 2.4 + rnd.uniform(-0.2, 0.2), 0.28 + 0.045 * i; l = height * rnd.uniform(0.13, 0.19) * (1.25 - 0.4 * u); b = V((x + math.cos(q) * l, y + math.sin(q) * l * 0.9, height * u + l * 0.40)); finger([V((x, y, height * u)), b, b + V((math.cos(q) * 0.03, math.sin(q) * 0.03, height * rnd.uniform(0.17, 0.30)))], 0.86, m[i % 2])
    for q in rnd.uniform(0, 6.283, 3): tube([V((x, y, 0.05)), V((x + math.cos(q) * 0.14, y + math.sin(q) * 0.14, -0.01))], [0.045, 0.01], m[0], seg=8)


def thorn_bush(x, y, size, seed): rnd = np.random.default_rng(seed); n = int(420 * size); q, a = rnd.uniform(0, 6.283, n), rnd.uniform(0, 1.4, n); tangle(np.stack([x + np.cos(q) * np.cos(a) * size * 0.6, y + np.sin(q) * np.cos(a) * size * 0.6, np.sin(a) * size * 0.8], 1), n, size, seed); k = 160; d = rnd.normal(size=(k, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.abs(d[:, 2]); leafy(d * size * 0.95 + (x, y, 0), d, 0.020, DUSTY, seed)


def grove(trees, seed, low=()):
    for i, (kind, x, y, h, *more) in enumerate(trees): kind(x, y, h, seed + i, **(more[0] if more else {}))
    tufts(300, seed, 0.9, 1.0, 0.11, DRY, 0.1); rnd = random.Random(seed)
    for i, (x, y, s) in enumerate(low): thorn_bush(x, y, s, seed + i)
    for i in range(5): rock((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.7, 0.4), 0.01), rnd.uniform(0.03, 0.07), seed + i, REDSTONE[i % 3])


def forest(): grove(((thorn_tree, -0.32, 0.50, 2.55), (thorn_tree, 0.38, 0.80, 2.70), (thorn_tree, 0.50, -0.30, 2.25, dict(spread=0.24))), 5, ((-0.60, -0.46, 0.17),))
def forest_2(): grove(((thorn_tree, -0.36, 0.72, 2.75), (thorn_tree, 0.40, 0.22, 2.40, dict(dead=True, bark=0x6a5c4a))), 25, ((-0.50, -0.36, 0.20), (0.60, 0.80, 0.18), (0.24, -0.62, 0.13)))
def forest_3(): grove(((spurge, -0.40, 0.42, 2.25), (thorn_tree, 0.26, 0.90, 2.75), (spurge, 0.54, 0.02, 1.80)), 45, ((-0.10, -0.50, 0.15), (-0.62, -0.30, 0.13)))


# ---------------------------------------------------------------- cover

def shelves(columns, seed, hexes=REDSTONE):
    """Columns of sandstone that the wind has cut into shelves: (x, y, radius, height)."""
    m = [paint(h, kind="ashlar", grain=0.3) for h in hexes]; rnd = random.Random(seed)
    for x, y, r, high in columns:
        z = 0.0; i = 0
        while z < high:
            h = rnd.uniform(0.11, 0.20) * (0.7 + r); s = r * (1.06 - 0.32 * (z / high) ** 1.6) * rnd.uniform(0.90, 1.06); a = rnd.uniform(0, 6); o = lathe([(0, z), (s * 0.90, z), (s, z + h * 0.35), (s * 0.97, z + h * 0.80), (s * 0.86, z + h), (0, z + h)], m[(i + int(r * 10)) % 3], 26, (0, 0, 0), wobble=lambda q, k, a=a: 1 + 0.11 * math.sin(2 * q + a) + 0.07 * math.sin(3 * q + 2 * a) + 0.05 * math.sin(7 * q + a) + 0.03 * math.sin(13 * q), raw=True); place(o, (x + rnd.uniform(-0.02, 0.02), y + rnd.uniform(-0.02, 0.02), 0)); z += h * 0.96; i += 1
    return m, rnd


def redrock(seed=6):
    m, rnd = shelves(((-0.30, 0.24, 0.34, 1.05), (0.30, 0.32, 0.40, 1.38), (0.02, -0.06, 0.26, 0.55), (0.56, -0.04, 0.19, 0.42), (-0.58, -0.04, 0.17, 0.34)), seed)
    for i in range(9): crag((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.55, -0.28), 0.02), rnd.uniform(0.03, 0.07), i + seed, m[i % 3])
    grass_round(((-0.30, 0.24, 0.36), (0.30, 0.32, 0.42), (0.02, -0.06, 0.28), (0.56, -0.04, 0.2), (-0.58, -0.04, 0.18)), seed)


def carcass(seed=7):
    """The ribs and skull of something enormous."""
    m = paint(TUSK, kind="bone", rough=0.85); parts = [tube([V((-0.70, 0, 0.62)), V((-0.25, 0, 0.92)), V((0.30, 0, 0.98)), V((0.74, 0, 0.66))], [0.035, 0.060, 0.060, 0.040], m, seg=12)]
    for i in range(6):
        x = -0.50 + 0.20 * i; top = 0.70 + 0.27 * math.sin((i + 0.8) / 6.4 * math.pi); wide = 0.30 + 0.12 * math.sin((i + 0.8) / 6.4 * math.pi); parts.append(ball((x, 0, top + 0.05), (0.035, 0.05, 0.09), m))
        for s in (-1, 1): parts.append(tube([V((x, 0, top)), V((x + 0.01, s * wide * 0.85, top * 0.96)), V((x + 0.02, s * wide * 1.12, top * 0.50)), V((x + 0.03, s * wide * (0.62 if i % 4 else 0.9), 0.02 if i % 4 else top * 0.30))], [0.036, 0.036, 0.030, 0.014], m, seg=10))
    place(parts, (-0.06, 0.34, -0.02), (0, 0, -52))
    skull((0.34, -0.22, -0.03), 0.60, -14); s = [paint(h, kind="ashlar", grain=0.3) for h in REDSTONE]; boulder((-0.44, -0.24, 0.05), (0.21, 0.18, 0.19), seed, s[0], 1.0); boulder((-0.66, -0.02, 0.04), (0.13, 0.13, 0.14), seed + 1, s[1], 1.0); grass_round(((0.30, -0.18, 0.36), (-0.44, -0.24, 0.22), (-0.1, -0.1, 0.12)), seed)


def totems(seed=8):
    """Two stones set up by a clan, with its sign, tusks and a skull on top."""
    rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.3) for h in REDSTONE]; rope = paint(ROPE, kind="leather", grain=0.5)
    for x, y, w, h, t, s in ((-0.32, 0.18, 0.27, 1.25, -3, 1), (0.34, 0.22, 0.24, 1.02, 4, 0)):
        n = 8; rings = ((1.05, 0), (1.0, 0.3), (0.94, 0.7), (0.82, 0.93), (0.55, 1.0)); V_ = [(math.cos(i / n * 6.283 + 0.39) * w * r * (1 + 0.07 * math.sin(i * 2.3 + x)), math.sin(i / n * 6.283 + 0.39) * w * 0.72 * r, h * z) for r, z in rings for i in range(n)]
        o = mesh(V_, [(n * k + i, n * k + (i + 1) % n, n * k + n + (i + 1) % n, n * k + n + i) for k in range(4) for i in range(n)] + [tuple(range(4 * n, 5 * n))], m[s], smooth=False); place(o, (x, y, -0.02), (0, t, 0)); bevelled(o, 0.02, 2); sign((x + 0.01, y - w * 0.72 - 0.012, h * 0.52), 0.26, s); skull((x - math.sin(math.radians(-t)) * h, y - 0.02, h - 0.03), 0.30 - 0.05 * s, 6 * t)
        c = x + math.sin(math.radians(t)) * h * 0.76; tube([V((c + math.cos(q) * w * 0.93, y + math.sin(q) * w * 0.70, h * 0.76 + 0.01 * math.sin(3 * q))) for q in np.linspace(0, 6.283, 25)], [0.016] * 25, rope, seg=6, n=1); [tusk((c + k * w * 0.84, y - 0.10, h * 0.76), (c + k * (w + 0.10), y - 0.20, h * 0.76 + 0.30), 0.034, (k * 0.07, 0, -0.05)) for k in (-1, 1)]
    boulder((0.02, -0.24, 0.06), (0.26, 0.18, 0.18), seed, m[2], 1.0); boulder((0.60, -0.10, 0.05), (0.15, 0.14, 0.16), seed + 2, m[0], 1.0); skull((-0.42, -0.34, 0.0), 0.20, 20); grass_round(((-0.32, 0.18, 0.28), (0.34, 0.22, 0.25), (0.02, -0.24, 0.27), (0.60, -0.10, 0.16)), seed)


def war_drums(seed=1):
    """Drums and rolled hides, put down on the march."""
    m, hides, rope = logs(), [paint(h, kind="leather") for h in HIDE], paint(ROPE, kind="leather", grain=0.5); drum(-0.36, 0.08, 0.21, 0.50); drum(0.06, 0.14, 0.17, 0.42); drum(-0.10, -0.34, 0.12, 0.28, 0.12, (88, 0, 40))
    for x, y, z, l, t, k in ((0.46, 0.10, 0.095, 0.44, 86, 0), (0.60, -0.02, 0.090, 0.42, 94, 1), (0.52, 0.04, 0.25, 0.42, 88, 3)):
        a = math.radians(t); d = V((math.cos(a) * l / 2, math.sin(a) * l / 2, 0)); tube([V((x, y, z)) - d, V((x, y, z)) + d], [0.095, 0.092], hides[k], seg=18, n=3); [tube([V((x, y, z)) + d * u + V((math.cos(q) * 0.099, 0, math.sin(q) * 0.099)) for q in np.linspace(0, 6.283, 15)], [0.010] * 15, rope, seg=6, n=1) for u in (-0.55, 0.55)]; mesh([V((x, y - 0.004, z)) - d + V((math.cos(q) * r, 0, math.sin(q) * r)) for q, r in ((j * 0.45, 0.02 + 0.0026 * j) for j in range(28))] + [V((x, y - 0.004, z)) - d + V((math.cos(q) * (r + 0.010), 0, math.sin(q) * (r + 0.010))) for q, r in ((j * 0.45, 0.02 + 0.0026 * j) for j in range(28))], [(j, j + 1, 29 + j, 28 + j) for j in range(27)], paint(0x3f2d1e))
    [tusk((-0.36 + s * 0.20, 0.02, 0.34), (-0.36 + s * 0.36, -0.06, 0.58), 0.030, (s * 0.06, 0, -0.04)) for s in (-1, 1)]; skull((0.30, -0.30, 0.0), 0.21, -10); grass_round(((-0.36, 0.08, 0.22), (0.06, 0.14, 0.19), (0.52, 0.0, 0.18), (-0.1, -0.34, 0.14), (0.30, -0.30, 0.10)), seed)


def cage(seed=2):
    """A cage of poles for whatever was caught, empty now, and a basket of bones."""
    m, rope = logs(), paint(ROPE, kind="leather", grain=0.5); rnd = random.Random(seed); w, d, h = 0.36, 0.20, 0.55; Y = 0.10; X = -0.16
    for i in range(5): box((0.145, 2 * d, 0.03), (X + (i - 2) * 0.150, Y, 0.035), m[i % 4], 0.005)
    for s in (-1, 1):
        for i in range(8): x = X + (i / 7 * 2 - 1) * w; tube([V((x, Y + s * d, 0)), V((x + rnd.uniform(-0.008, 0.008), Y + s * d, h))], [0.017, 0.015], m[i % 4], seg=8, n=1)
        for i in range(1, 4): y = Y - d + i * d / 2; tube([V((X + s * w, y, 0)), V((X + s * w, y, h))], [0.017, 0.015], m[i % 4], seg=8, n=1)
        for z in (0.05, h): tube([V((X - w - 0.06, Y + s * d, z)), V((X + w + 0.06, Y + s * d, z))], [0.026, 0.024], m[0], seg=8, n=1); tube([V((X + s * w, Y - d - 0.05, z)), V((X + s * w, Y + d + 0.05, z))], [0.026, 0.024], m[2], seg=8, n=1)
        for t in (-1, 1): tube([V((X + s * w + math.cos(q) * 0.034, Y + t * d + math.sin(q) * 0.03, h + 0.02 * math.sin(q))) for q in np.linspace(0, 6.283, 12)], [0.012] * 12, rope, seg=6, n=1)
    for i in range(9): tube([V((X - w + i * w / 4, Y - d - 0.03, h + 0.028)), V((X - w + i * w / 4, Y + d + 0.03, h + 0.028))], [0.017, 0.016], m[i % 4], seg=8, n=1)
    lathe([(0.10, 0), (0.15, 0.13), (0.165, 0.27), (0.155, 0.27), (0.10, 0.16), (0, 0.16)], paint(0x6b5436, kind="leather", grain=0.9), 40, (0.44, 0.02, 0), wobble=lambda q, k: 1 + 0.03 * math.sin(q * 16 + math.floor(k * 9) * math.pi)); skull((0.41, 0.0, 0.17), 0.16, 12); skull((0.50, 0.05, 0.17), 0.14, -20); bone = paint(TUSK, kind="bone", rough=0.85); [tube([V((0.36 + 0.05 * i, 0.09, 0.2)), V((0.33 + 0.09 * i, 0.10, 0.42 - 0.03 * i))], [0.013, 0.015], bone, seg=8, n=1) for i in range(3)]
    boulder((0.16, -0.34, 0.03), (0.15, 0.12, 0.12), seed, paint(REDSTONE[1], kind="ashlar", grain=0.3), 1.0); drum(0.52, -0.32, 0.105, 0.22); grass_round(((X - 0.2, Y - 0.1, 0.14), (X + 0.2, Y - 0.1, 0.14), (0.44, 0.02, 0.16), (0.16, -0.34, 0.15)), seed)


def war_sledge(seed=3):
    """A sledge that carried meat and spoils, turned on its side against the wind."""
    m, hides, bone = logs(), [paint(h, kind="leather") for h in HIDE], paint(TUSK, kind="bone", rough=0.85); parts = [box((1.04, 0.034, 0.115), (0, 0, 0.07 + 0.122 * i), m[i % 4], 0.006, (0, 0.8 * (i % 2) - 0.4, 0)) for i in range(5)]
    for z in (0.05, 0.56): parts += [tube([V((-0.62, 0.05, z)), V((0.40, 0.05, z)), V((0.62, 0.0, z)), V((0.70, -0.12, z))], [0.036, 0.036, 0.032, 0.020], m[2], seg=10)]
    place(parts, (-0.08, 0.16, 0.0), (-9, 0, 4)); hide(((-0.60, 0.13, 0.70), (0.02, 0.13, 0.69), (0.05, -0.10, 0.20), (-0.58, -0.10, 0.22)), hides[1], 2, 0.05); shield(0.32, -0.02, 0.26, 0.20)
    sack(-0.36, -0.30, 0.30, hides[3], 1); sack(-0.60, -0.16, 0.26, hides[0], 2, lying=True); [tube([V((-0.10 + 0.05 * i, -0.36 + 0.05 * i, 0.03)), V((0.16 + 0.04 * i, -0.42 + 0.03 * i, 0.03))], [0.022, 0.018], bone, seg=8, n=2) for i in range(3)]; skull((0.46, -0.34, 0.0), 0.22, -18); grass_round(((-0.36, -0.30, 0.18), (-0.6, -0.16, 0.16), (0.32, -0.05, 0.16), (0.46, -0.34, 0.12), (0.0, 0.0, 0.14)), seed)


def millet(front=False): wheat(front, (0x927a52, 0x9d8459, 0x836d49), 0.80, 2350, 27, ears=(0x9a7650, 0xab8860, 0x876546), big=1.35)


def cracked(seed=1):
    """Earth that dried and split: each plate reaches halfway to the next one."""
    rnd = np.random.default_rng(seed); patch(0.72, 0.84, (0x3c271d, 0x452e22), seed, 1800); pts = np.array([(x * 0.105 + 0.05 * (y % 2), y * 0.115) for x in range(-4, 5) for y in range(-4, 5)]) + rnd.normal(0, 0.026, (81, 2)); tone = [paint(h, rough=0.95, kind="ashlar") for h in (0x65432f, 0x6e4a36, 0x5c3c2b)]
    for i, p in enumerate(pts):
        if np.hypot(*(p / (0.30, 0.36))) > 1 + rnd.uniform(-0.15, 0.1): continue
        cell = [p + 0.085 * np.array((math.cos(q), math.sin(q))) for q in np.arange(12) * 0.5236]
        for o in pts:
            n = o - p; far = np.hypot(*n)
            if not 0 < far < 0.2: continue
            n, new = n / far, []; d = [(c - p) @ n - far / 2 + 0.0065 for c in cell]
            for j, c in enumerate(cell):
                if d[j] <= 0: new.append(c)
                if d[j] * d[j - 1] < 0: new.insert(len(new) - (d[j] <= 0), c + (cell[j - 1] - c) * d[j] / (d[j] - d[j - 1]))
            cell = new
        k = len(cell); high = 0.012 + 0.005 * rnd.random()
        if k > 2: mesh([(*c, z) for z in (0.003, high) for c in cell], [tuple(range(k, 2 * k))] + [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], tone[i % 3], smooth=False)


def lost_arrows(seed=2):
    rnd = np.random.default_rng(seed); cluster(70, 0.6, 0.8, seed, GRASS, 0.08)
    for i, (x, y) in enumerate(((-0.12, 0.10), (0.05, -0.02), (0.17, 0.14), (-0.02, -0.22))): d = V((rnd.uniform(-0.5, 0.5), 0.35, 1)).normalized(); tube([V((x, y, 0)), V((x, y, 0)) + d * 0.26], [0.0065, 0.006], paint(0x7a6444), seg=6, n=1); [place(plate([(0, 0), (0.020, 0.012), (0.020, 0.060), (0, 0.065)], 0.003, paint(0x6a2a20), 0), V((x, y, 0)) + d * 0.20, (0, math.degrees(math.atan2(d.x, d.z)), k * 120)) for k in range(3)]


def old_skull(seed=3): cluster(90, 0.6, 0.7, seed, GRASS, 0.08); skull((-0.03, 0.02, -0.01), 0.17, 18, hex=0x7d745a); bone = paint(0x8f8569, kind="bone", rough=0.85); [tube([V((a, b, 0.015)), V((c, d, 0.015))], [0.012, 0.010], bone, seg=8, n=1) for a, b, c, d in ((0.10, -0.08, 0.24, 0.04), (-0.22, -0.14, -0.10, -0.20), (0.16, 0.14, 0.22, 0.24))]


def ashes(seed=4): patch(0.52, 0.62, (0x2b2521, 0x3a332d, 0x4a423a, 0x231e1a), seed, 1500, 0.022); [tube([V((math.cos(q) * 0.03, math.sin(q) * 0.03, 0.02)), V((math.cos(q) * l, math.sin(q) * l, 0.02))], [0.018, 0.012], paint(0x1c1714, kind="leather", grain=0.9), seg=8, n=2) for q, l in ((0.3, 0.17), (1.9, 0.14), (3.3, 0.18), (4.9, 0.13))]; [rock((math.cos(q) * 0.21, math.sin(q) * 0.25, 0.012), 0.032, i, REDSTONE[i % 3]) for i, q in enumerate(np.linspace(0, 5.6, 8))]


def dead_bush(seed=5): rnd = np.random.default_rng(seed); n = 60; tangle(np.stack([rnd.normal(0, 0.03, n), rnd.normal(0, 0.03, n), np.full(n, 0.01)], 1), n, 0.24, seed, thick=0.0058); cluster(60, 0.4, 0.5, seed, GRASS, 0.08)


def charred(seed=6):
    """Thorn trees after a fire."""
    black = paint(0x2c2622, kind="leather", grain=0.9); rnd = random.Random(seed)
    for x, y, h, r in ((-0.40, 0.42, 0.42, 0.065), (0.36, 0.58, 0.30, 0.075), (0.50, -0.20, 0.24, 0.055), (-0.52, -0.30, 0.20, 0.050)): lathe([(r * 1.6, -0.02), (r * 1.05, h * 0.2), (r * 0.9, h * 0.8), (r * 0.7, h), (r * 0.3, h * 0.82), (0, h * 0.8)], black, 16, (x, y, 0), wobble=lambda q, k: 1 + 0.12 * math.sin(3 * q + x * 9) + 0.10 * math.sin(7 * q) * (k > 0.6), raw=True); [tube([V((x, y, 0.05)), V((x + math.cos(a) * r * 2.6, y + math.sin(a) * r * 2.6, -0.01))], [r * 0.6, 0.012], black, seg=8) for a in (0.4, 2.2, 4.3)]
    tube([V((-0.30, 0.0, 0.06)), V((0.05, 0.10, 0.075)), V((0.36, 0.14, 0.05))], [0.060, 0.055, 0.030], black, seg=12); tube([V((0.05, 0.10, 0.10)), V((0.12, -0.06, 0.22))], [0.028, 0.006], black, seg=8); patch(1.0, 1.3, (0x2f2823, 0x3d332b), seed, 900, 0.024); tufts(170, 45, 0.9, 1.0, 0.09, DRY)


def burnt_palisade(seed=7):
    """What an axe and a fire left of a palisade."""
    m = logs(); black = paint(0x2c2622, kind="leather", grain=0.9); rnd = random.Random(seed)
    for i in range(6): h = (0.62, 0.48, 0.70, 0.30, 0.16, 0.36)[i]; x = -0.60 + 0.155 * i; lathe([(0.078, -0.03), (0.076, h * 0.7), (0.060, h), (0.03, h * 0.88), (0, h * 0.86)], black if i % 2 else m[i % 4], 14, (x, 0.44, 0), wobble=lambda q, k, i=i: 1 + 0.06 * math.sin(3 * q + i) + 0.16 * math.sin(5 * q + i) * (k > 0.55), raw=True)
    for x, y, z, l, t, tip, k in ((-0.05, 0.10, 0.08, 1.15, 12, 2, 0), (0.12, -0.08, 0.20, 1.00, -28, 7, 1), (-0.18, -0.26, 0.07, 0.80, 34, 0, 2), (0.30, 0.22, 0.17, 0.90, 63, -8, 3), (0.32, -0.42, 0.06, 0.55, -8, 0, 0)): o = tube([V((-l / 2, 0, 0)), V((l / 2 - 0.16, 0, 0)), V((l / 2, 0, 0))], [0.072, 0.066, 0.008], black if k == 2 else m[k], seg=14, n=3, round_ends=False); place(o, (x, y, z), (0, tip, t))
    for i in range(8): boulder((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.55, 0.2), 0.01), (rnd.uniform(0.04, 0.08),) * 3, i, paint(REDSTONE[i % 3], kind="ashlar"))
    skull((0.52, 0.02, 0.0), 0.18, -20); patch(1.1, 1.2, (0x3a2d24, 0x2f2822), seed, 700, 0.024); grass_round(((-0.3, 0.42, 0.2), (0.0, 0.0, 0.3), (0.3, -0.2, 0.2)), seed)


# ---------------------------------------------------------------- big things

def needles(W, H, high, seed, peaks):
    """A field of stone needles, so close that nobody gets through."""
    p = plot(W, H); rnd = random.Random(seed); C = []; nx, ny = round(W * 2.4), round(H * 2.6)
    for j in range(ny):
        for i in range(nx): u, v = ((i + 0.5 + 0.25 * (j % 2 * 2 - 1) + rnd.uniform(-0.2, 0.2)) / nx * 2 - 1) * 0.94, ((j + 0.5 + rnd.uniform(-0.2, 0.2)) / ny * 2 - 1) * 0.94; h = max(0.24, high * max(s * max(0, 1 - 0.95 * math.hypot(u - a, 0.8 * (v - b))) for a, b, s in peaks)) * rnd.uniform(0.75, 1.1); r = rnd.uniform(0.27, 0.36) * (1 + 0.2 * h / high); C.append((min(max(u * p.x, -p.x + r * 1.1), p.x - r * 1.1), min(max(p.mid + v * p.deep, p.y0 + r * 1.2), p.y1 - r * 1.2), r, h))
    m, _ = shelves(C, seed); [crag((rnd.uniform(-p.x + 0.1, p.x - 0.1), p.y0 + rnd.uniform(0.0, 0.25), 0.02), rnd.uniform(0.03, 0.09), i, m[i % 3]) for i in range(10 * W)]; ring_grass(p, seed); [thorn_bush(k * (p.x - 0.25), p.y0 + 0.25, 0.15, 5 + k) for k in (-1, 1)]


def skull_heap(seed=2):
    """What a clan boasts with: the heads of its enemies' beasts round a pole."""
    p = plot(2, 2); rnd = random.Random(seed); m = logs(); lift, inner = mound(SimpleNamespace(**{**vars(p), "x": p.x - 0.1, "deep": p.deep - 0.15}), 0.95, seed, DRY + (0x9d8956,), (0x4a3022, 0x5a3c2a), REDSTONE, slope=0.95, power=2.2)
    for i in range(82):
        t = math.sqrt((i + 0.5) / 82) * 0.90; q = i * 2.39996 + rnd.uniform(-0.12, 0.12)
        if math.sin(3 * q + 5 * t) > 0.80: continue  # bare earth between them
        x, y = math.cos(q) * t * (p.x - 0.18), p.mid + math.sin(q) * t * (p.deep - 0.35); s = rnd.uniform(0.26, 0.48) * (1.15 - 0.3 * t); sunk = rnd.choice((0.02, 0.10, 0.22, 0.34)) * s; o = flat(skull((0, 0, 0), s, 0, i % 3 == 0, rnd.choice((0x7a7156, 0x857b5f, 0x6b6249, 0x5a5040, 0x4f4636))))
        if i % 4 == 1: [bpy.data.objects.remove(k) for k in o[1:]]; o = o[:1]  # only the crown is left
        place(o, (x, y, float(lift(np.array(x), np.array(y))) + 0.05 - sunk), (rnd.uniform(-42, 30), rnd.uniform(-38, 38), rnd.uniform(-75, 75)))
    g = np.random.default_rng(seed); n = 900; q, t = g.uniform(0, 6.283, n), np.sqrt(g.random(n)) * 0.92; x, y = np.cos(q) * t * (p.x - 0.18), p.mid + np.sin(q) * t * (p.deep - 0.35); many(np.column_stack([x, y, lift(x, y) + 0.03]), g.uniform(0.02, 0.07, (n, 3)) * (1.3, 1.3, 0.8), (0x4a3022, 0x5a3c2a, 0x3c281d), turn=g.uniform(0, 360, (n, 3)), seed=seed, bevel=0.01); [tube([V((a, b, z)), V((a + c, b + d, z + 0.02))], [0.028, 0.022], paint(0x766c52, kind="bone", rough=0.9), seg=8) for a, b, c, d in g.uniform((-0.9, p.mid - 1.4, -0.3, -0.2), (0.9, p.mid + 0.6, 0.3, 0.2), (16, 4)) for z in (float(lift(np.array(a), np.array(b))) + 0.08,)]
    y = p.mid; pole(0, y, 1.95, 0.075, m[0], low=0.6); skull((0, y - 0.10, 1.62), 0.62, 0); [tusk((k * 0.10, y - 0.05, 1.55), (k * 0.52, y - 0.12, 2.0), 0.055, (k * 0.16, 0, -0.10), paint(TUSK, kind="bone", rough=0.85)) for k in (-1, 1)]; rag(-0.46, y - 0.02, 1.42, 0.36, 0.72, seed); rag(0.46, y - 0.02, 1.42, 0.36, 0.62, seed + 1); tube([V((-0.72, y, 1.44)), V((0, y - 0.02, 1.47)), V((0.72, y, 1.43))], [0.035, 0.04, 0.035], m[2], seg=10)
    for i in range(7): k = 1 if i % 2 else -1; pole(k * (p.x - 0.14), p.y0 + 0.3 + i * 0.68, rnd.uniform(0.6, 0.85), 0.045, m[i % 4], lean=(k * 0.22, -0.05), seed=i)
    ring_grass(p, seed)


def rag(x, y, z, wide, long, seed, hex=PAINT):
    """A torn banner that hangs from its upper edge."""
    pelt(lambda u, v: np.stack([x + (u - 0.5) * wide * (1 - 0.12 * v), y - 0.03 * np.sin(7 * u + seed) * v - 0.05 * v, z - v * long * (1 + 0.16 * np.sin(9 * u + seed) * (v > 0.95))], -1), paint(hex, grain=0.4), seed)


def great_ribs(seed=7):
    """The skeleton of a beast as long as a hall, with drifted sand and boulders between its ribs."""
    p = plot(3, 2); before = set(bpy.context.scene.objects); m = paint(TUSK, kind="bone", rough=0.85); n = 11; spine = lambda t: V((-1.75 + 3.3 * t, p.mid + 0.55 - 0.9 * math.sin(t * 2.2), 0.55 + 0.95 * math.sin(math.pi * min(1, t * 1.05 + 0.08)) ** 0.8)); tube([spine(t) for t in np.linspace(0, 1, 9)], [0.05, 0.09, 0.12, 0.13, 0.13, 0.12, 0.11, 0.10, 0.09], m, seg=12)
    for i in range(n):
        t = 0.10 + 0.80 * i / (n - 1); a, e = spine(t), (spine(t + 0.02) - spine(t - 0.02)).normalized(); side = V((e.y, -e.x, 0)).normalized(); w = 0.62 + 0.62 * math.sin(math.pi * t); ball(a + V((0, 0, 0.10)), (0.07, 0.09, 0.17), m)
        for k in (-1, 1): b = i in (3, 8) and k > 0; pts = [a, a + side * k * w * 0.85 + V((0, 0, 0.02)), a + side * k * w * 1.18 - V((0, 0, a.z * 0.5))] + ([] if b else [a + side * k * w * 0.92 - V((0, 0, a.z + 0.03))]); pts = [V((min(max(q.x, -p.x + 0.05), p.x - 0.05), min(max(q.y, p.y0 + 0.1), p.y1 - 0.1), q.z)) for q in pts]; tube(pts, [0.075, 0.075, 0.060, 0.035][:len(pts)], m, seg=11)
    skull((1.55, p.y0 + 0.95, 0.02), 1.12, 14); [tusk((1.55 + k * 0.36, p.y0 + 1.15, 0.80), (1.55 + k * 0.66, p.y0 + 1.35, 1.30), 0.10, (k * 0.16, 0, -0.06), m) for k in (-1, 1)]; st = [paint(h, kind="ashlar", grain=0.3) for h in REDSTONE]; rnd = random.Random(seed)
    for i, t in enumerate(np.linspace(0.02, 0.95, 13)): a = spine(t); s = rnd.uniform(0.34, 0.52); boulder((min(max(a.x + rnd.uniform(-0.2, 0.2), -p.x + s), p.x - s), min(max(a.y + (i % 3 - 1) * 0.85, p.y0 + s * 1.4), p.y1 - s * 1.4), 0.12), (s, s * 1.4, s * rnd.uniform(0.7, 1.1)), i + seed, st[i % 3], 1.0)
    patch(4.4, 5.0, (0x5a3a28, 0x6a4733, 0x50331f), seed, 6000, 0.05, shape=lambda x, y: (np.clip(x, -p.x, p.x), np.clip(y + p.mid, p.y0, p.y1))); [thorn_bush(x, y, 0.17, i) for i, (x, y) in enumerate(((-1.9, p.y0 + 0.5), (0.35, p.y0 + 0.35), (2.0, p.y1 - 0.7)))]; ring_grass(p, seed)


def idol_head(P):
    """The skin of the idol's head, by distance: a hewn block that grew a brow, cheeks, a broad nose and an underjaw."""
    egg, limb, melt = clay.egg, clay.limb, clay.melt; Q = clay.mirror(P)
    d = melt(clay.block(Q, (0, 0.28, 0.72), (0.84, 0.64, 0.74), 0.26), egg(Q, (0, 0.28, 1.28), (0.80, 0.64, 0.40)), 0.20)
    d = melt(d, egg(Q, (0.56, -0.30, 0.52), (0.24, 0.20, 0.17)), 0.12); d = melt(d, egg(Q, (0, -0.32, 0.06), (0.70, 0.38, 0.19)), 0.10)
    d = clay.carve(d, egg(Q, (0.39, -0.46, 0.80), (0.23, 0.22, 0.12), (0, -14, 0)), 0.06); d = clay.carve(d, egg(Q, (0, -0.56, 0.31), (0.50, 0.36, 0.14)), 0.05)
    d = melt(d, limb(Q, [(0, -0.42, 0.95), (0.30, -0.50, 1.00), (0.62, -0.42, 1.13), (0.84, -0.12, 1.16)], [0.13, 0.15, 0.13, 0.08]), 0.07)
    d = melt(d, limb(Q, [(0, -0.42, 0.94), (0, -0.54, 0.74), (0, -0.60, 0.60)], [0.08, 0.11, 0.13]), 0.06); d = melt(d, egg(Q, (0.14, -0.54, 0.57), (0.10, 0.11, 0.08)), 0.05); d = clay.carve(d, egg(Q, (0.085, -0.70, 0.55), (0.045, 0.07, 0.04)), 0.02)
    d = melt(d, limb(Q, [(0.80, 0.10, 0.74), (1.02, 0.12, 0.86), (1.24, 0.16, 1.12)], [0.17, 0.13, 0.03], flat=((0, 1, 0), 0.6)), 0.08)
    return d + 0.010 * np.sin(9 * P[:, 0] + 3 * P[:, 2]) * np.sin(8 * P[:, 1] + 1) * np.sin(10 * P[:, 2])  # hewn by hand, never quite even


def idol(seed=3):
    """The god of the clan, hewn from the red rock: brow, tusks and a mouth that burns, above steps and poles with skulls."""
    p = plot(3, 3); red, dark, glow = [paint(h, kind="ashlar", grain=0.35) for h in REDSTONE], paint(0x17100c, rough=1.0), paint(0xa8481a, glow=1.0); y = p.mid + 0.7; rnd = random.Random(seed); m = logs(); bone = paint(TUSK, kind="bone", rough=0.85)
    for j, (a, b, h) in enumerate(((p.x - 0.05, p.deep - 0.1, 0.24), (p.x - 0.42, p.deep - 0.75, 0.24), (p.x - 0.80, p.deep - 1.4, 0.22))): z = 0.24 * j; n = 13 - 2 * j; many([(x, p.mid + 0.25 * j + v, z + h / 2) for v in np.linspace(-b + 0.35, b - 0.35, max(3, 10 - 2 * j)) for x in (np.arange(n) + 0.5) / n * 2 * a - a], (2 * a / n - 0.012, (2 * b) / max(3, 10 - 2 * j) - 0.012 + 0.08, h), REDSTONE, turn=0.6, seed=j, bevel=0.03)
    y = p.mid + 0.8; z = 0.70; before = set(bpy.context.scene.objects); at = lambda *q: V((q[0], y + q[1], z + q[2]))
    V_, F, _ = clay.sculpt(idol_head, (-1.35, -0.95, -0.12), (1.35, 1.05, 1.80), 0.018, ("idol", 1)); solid(V_ + np.array((0, y, z)), F, red[1])
    for k in (-1, 1): ball(at(k * 0.39, -0.30, 0.80), (0.21, 0.10, 0.11), dark); ball(at(k * 0.36, -0.375, 0.79), (0.085, 0.045, 0.05), glow); tusk(at(k * 0.50, -0.66, 0.20), at(k * 0.84, -0.92, 0.96), 0.13, (k * 0.20, -0.12, -0.04), bone); tusk(at(k * 0.62, 0.2, 1.30), at(k * 1.18, 0, 1.68), 0.13, (k * 0.17, 0, -0.14), bone)
    ball(at(0, -0.28, 0.30), (0.50, 0.12, 0.15), dark); [ball(at(x, -0.40 + 0.25 * x * x, 0.24 + 0.02 * math.sin(9 * x)), (0.08, 0.05, 0.05), glow) for x in np.linspace(-0.34, 0.34, 7)]
    for x, up in ((-0.33, 1), (-0.20, -1), (-0.11, 1), (0.02, -1), (0.12, 1), (0.23, -1), (0.34, 1)): aim(lathe([(0.055, -0.03), (0.050, 0.04), (0.0, 0.17)], bone, 12, raw=True), at(x, -0.60 + 0.5 * x * x, 0.31 + 0.13 * up), (0.1 * x, -0.12, -up))
    sign(at(0, -0.66, 1.20), 0.17, 1); face = [o for o in bpy.context.scene.objects if o not in before]; hinge = V((0, y - 0.4, z)); place(face, -hinge); place(face, hinge, (-27, 0, 0))  # he looks up, or his brow would hide his eyes from here
    for k in (-1, 1):
        for i, v in enumerate((p.y0 + 0.75, p.mid - 0.3, p.mid + 1.6)): x = k * (p.x - 0.42); pole(x, v, 1.35 + 0.15 * i, 0.055, m[i], low=0.2, lean=(k * 0.06, 0), seed=i); skull((x + k * 0.05, v - 0.03, 1.22 + 0.15 * i), 0.34, k * -14); rag(x + k * 0.06, v - 0.05, 1.18 + 0.15 * i, 0.30, 0.50, i + k)
        x, v = k * 0.95, p.mid - 1.15; lathe([(0.10, 0), (0.13, 0.05), (0.08, 0.15), (0.10, 0.25), (0.30, 0.38), (0.32, 0.44), (0.28, 0.44), (0, 0.38)], red[1], 30, (x, v, 0.48), raw=True); [ball((x + 0.15 * math.cos(q), v + 0.15 * math.sin(q), 0.90), (0.08, 0.08, 0.05), glow) for q in (0, 2, 4)]; [lathe([(0.07, 0), (0.05, 0.12), (0, 0.32)], paint(0xb8621e, glow=1.2), 10, (x + 0.09 * math.cos(q), v + 0.09 * math.sin(q), 0.88), raw=True) for q in (1, 3, 5)]
    [skull((x, p.y0 + 0.45, 0.24), 0.26, 20 * x) for x in (-1.2, -0.7, 0.75, 1.3)]; ring_grass(p, seed)


def dead_giant(W, H, part="", seed=6):
    """A dead tree as large as a hall. It stands: a black trunk, and bare boughs that claw at the sky; cages and banners hang from them."""
    if part: return great_tree(W, H, part, DUSTY, 0x3d342c, seed, ground=(0x4a3022, 0x553826, 0x5c4c2e, 0x40291d))
    p = plot(W, H); r = 0.62 if W > 2 else 0.42; y = p.mid + 0.30 * p.deep; skin = paint(0x342b25, kind="leather", grain=0.95); rnd = np.random.default_rng(seed); high = 1.15 + 0.40 * W; top = V((0.03, y - 0.03, high * 0.62)); trunk(p, r, high * 0.62 + 0.20, skin, seed, y, taper=0.36); ball((0, y, high * 0.62 + 0.18), (r * 0.66, r * 0.68, r * 0.42), skin); twigs, hang = [], []
    def bough(at, way, long, thick, depth):
        pts, radii, steps, way = [at], [thick], 6, way / np.linalg.norm(way)
        for i in range(steps):
            way = way + rnd.normal(0, 0.20, 3) + (0, 0, 0.10 if i > 2 else -0.02); way = way / np.linalg.norm(way); at = at + way * long / steps; at = np.array((np.clip(at[0], -p.x - 0.05, p.x + 0.05), np.clip(at[1], p.y0 + 0.2, p.y1), at[2])); k = (i + 1) / steps; pts.append(at); radii.append(thick * (1 - 0.90 * k ** 0.8))
            if depth and 0 < i < steps - 1:
                for side in (-1, 1) if i % 2 else (rnd.choice((-1, 1)),): bough(at, way + np.cross(way, (0.2, -0.8, 0.5)) * side * rnd.uniform(0.6, 1.1) + (0, 0, 0.12), long * (0.62 - 0.07 * i) * rnd.uniform(0.8, 1.2), radii[-1] * 0.62, depth - 1)
            if depth == 2 and i == 3 and abs(at[0]) > r * 1.4: hang.append(V(at))
        if depth == 0: twigs.append(tuple(at))
        tube([V(q) for q in pts], radii, skin, seg=12 if depth == 2 else 8, n=3)
    n = W + 4
    for i in range(n): g = (i + 0.5) / n * 2 - 1 + rnd.uniform(-0.08, 0.08); bough(np.array(top) + (g * r * 0.45, 0, 0.25 - 0.10 * (i % 2)), np.array((1.25 * g, 0.35 * (-1) ** i, 1.15 - 0.75 * abs(g))), (0.62 + 0.42 * abs(g)) * p.x * 1.1, r * rnd.uniform(0.32, 0.46), 2)
    tangle(np.array(twigs), len(twigs), 0.26, seed, (0x2f2620, 0x44382d, 0x3a2f27), 0.0085, False); m, iron = logs(), paint(0x33302e, metal=True, rough=0.8)
    for i, h in enumerate(hang[1::2]):  # a cage on a chain
        z = h.z - 0.62; tube([h, V((h.x, h.y, z + 0.38))], [0.012, 0.012], iron, seg=6, n=1); [tube([V((h.x + 0.17 * math.cos(q), h.y + 0.17 * math.sin(q), z - 0.10)), V((h.x + 0.20 * math.cos(q), h.y + 0.20 * math.sin(q), z + 0.12)), V((h.x, h.y, z + 0.40))], [0.013] * 3, iron, seg=6, n=4) for q in np.linspace(0, 5.5, 8)]; [tube([V((h.x + 0.19 * math.cos(q), h.y + 0.19 * math.sin(q), z + v)) for q in np.linspace(0, 6.283, 17)], [0.016] * 17, iron, seg=6, n=1) for v in (-0.10, 0.14)]; lathe([(0, 0), (0.17, 0), (0.17, 0.02), (0, 0.02)], m[1], 16, (h.x, h.y, z - 0.11), raw=True); skull((h.x, h.y - 0.02, z - 0.08), 0.19, 12 * i)
    for i, h in enumerate(hang[::2]): rag(h.x, h.y, h.z - 0.03, 0.34, 0.80, i + seed); rag(h.x + 0.24, h.y + 0.05, h.z, 0.18, 0.5, i + 9)
    ring_grass(p, seed, 60)


def war_wagon(seed=2):
    """A wagon of logs on solid wheels with a ram at its front, stuck and left behind."""
    p = plot(2, 1); m, hides, rope, iron = logs(), [paint(h, kind="leather") for h in HIDE], paint(ROPE, kind="leather", grain=0.5), paint(0x4a4744, metal=True, rough=0.75); y, D_ = 0.26, 0.66; parts = [tube([V((-0.92, (i - 1.5) * D_ / 4, 0)), V((0.70, (i - 1.5) * D_ / 4, 0))], [0.080, 0.078], m[i % 4], seg=14, n=3, round_ends=False) for i in range(4)]
    disc = lambda x, yy, tip=(90, 0, 0): place([lathe([(0, -0.05), (0.29, -0.05), (0.31, -0.03), (0.31, 0.03), (0.29, 0.05), (0, 0.05)], m[1], 36, raw=True), lathe([(0.30, -0.055), (0.325, -0.05), (0.325, 0.05), (0.30, 0.055)], iron, 36, raw=True), lathe([(0, -0.09), (0.07, -0.09), (0.08, 0), (0.07, 0.09), (0, 0.09)], iron, 16, raw=True), box((0.10, 0.50, 0.125), (0, 0, 0), m[3], 0.01), box((0.44, 0.07, 0.115), (0, 0.12, 0), m[3], 0.01), box((0.44, 0.07, 0.115), (0, -0.12, 0), m[3], 0.01)], (x, yy, -0.05), tip)
    parts += [disc(-0.58, -D_ / 2 - 0.09), disc(0.38, -D_ / 2 - 0.09), disc(-0.58, D_ / 2 + 0.09), disc(0.38, D_ / 2 + 0.09)]; place(parts, (-0.08, y, 0.36), (0, -4, 0))
    studs([(x, y - D_ / 2 + 0.03, 0.38) for x in np.linspace(-0.92, 0.40, 10)], np.tile((0.46, 0.38), 5), 0.062, LOGS, 5, True); studs([(x, y + D_ / 2 - 0.03, 0.38) for x in np.linspace(-0.92, 0.40, 10)], 0.52, 0.062, LOGS, 6, True); tube([V((-0.98, y - D_ / 2 - 0.05, 0.58)), V((0.46, y - D_ / 2 - 0.05, 0.55))], [0.030, 0.030], m[2], seg=9)
    tube([V((-0.5, y, 0.66)), V((0.3, y, 0.60)), V((1.02, y - 0.05, 0.50))], [0.115, 0.12, 0.125], m[0], seg=16); [tube([V((x, y - 0.02 + 0.135 * math.cos(q), z + 0.135 * math.sin(q))) for q in np.linspace(0, 6.283, 15)], [0.020] * 15, iron, seg=7, n=1) for x, z in ((0.55, 0.578), (0.86, 0.527))]; skull((1.13, y - 0.16, 0.27), 0.52, 62); [tusk((0.98, y + k * 0.12, 0.58), (1.36, y + k * 0.30, 0.82), 0.055, (0.05, k * 0.10, -0.08)) for k in (-1, 1)]
    drum(-0.62, y + 0.05, 0.17, 0.30, 0.46); [shield(x, y - D_ / 2 - 0.08, 0.62, 0.17) for x in (-0.30, 0.10)]; rag(-0.80, y - D_ / 2 - 0.08, 0.80, 0.30, 0.50, 3); boulder((0.62, y - 0.72, 0.06), (0.24, 0.24, 0.20), 4, paint(REDSTONE[0], kind="ashlar", grain=0.3), 1.0); place([skull((0, 0, 0), 0.24)], (-0.55, y - 0.80, 0), (0, 0, 15)); sack(-1.12, y - 0.62, 0.28, hides[1], 3); tube([V((-0.30, y - 0.85, 0.05)), V((0.25, y - 0.72, 0.05))], [0.055, 0.050], m[2], seg=12)
    grass_round(((-0.66, y - 0.45, 0.16), (0.30, y - 0.45, 0.16), (0.62, y - 0.72, 0.24), (-0.55, y - 0.80, 0.14), (-1.12, y - 0.62, 0.18), (-0.2, y - 0.2, 0.3)), seed)


def giants(name, W, H): full = f"{name}-{W}x{H}"; return {full: lambda: dead_giant(W, H), f"{full}-open": lambda: dead_giant(W, H, "open"), f"{full}-stump": lambda: dead_giant(W, H, "stump")}


BIG = {"rocks-2x1": lambda: needles(2, 1, 1.0, 4, ((-0.4, 0.2, 1.0), (0.5, 0.2, 0.8))), "rocks-2x2": lambda: needles(2, 2, 1.55, 3, ((0.2, 0.35, 1.0), (-0.55, 0.0, 0.75))), "rocks-2x2b": skull_heap, "rocks-3x2": lambda: needles(3, 2, 1.65, 7, ((-0.45, 0.3, 1.0), (0.4, 0.3, 0.85), (0.8, -0.2, 0.55))), "rocks-3x2b": great_ribs, "rocks-3x3": lambda: needles(3, 3, 2.15, 9, ((0.1, 0.4, 1.0), (-0.6, 0.1, 0.65), (0.6, -0.2, 0.6))), "rocks-3x3b": idol,
       **giants("great-tree", 2, 2), **giants("great-tree", 3, 3), "crates-2x1": war_wagon}
RED, DUST = (0x5c3a28, 0x6f4a33), (0x67452f, 0x735039, 0x553829)
def stakes(i, x, y, turn, g, p):
    """Sharpened stakes that lean outwards, and now and then a tusk."""
    q = math.radians(turn - 90); o = V((math.cos(q), math.sin(q), 0)); a = V((x, y, -0.03)); big = i % 7 == 3; h = g.uniform(0.50, 0.58) if big else g.uniform(0.30, 0.44); r = 0.075 if big else 0.050
    tube([a - o * 0.05, a + o * 0.03 + V((0, 0, h * 0.62)), a + o * (0.02 if big else 0.13) + V((0, 0, h))], [r, r * (0.7 if big else 0.95), 0.008], paint(0xc4b48e, kind="bone", rough=0.8) if big else paint((0x9a7c54, 0x866a46, 0xa88a60)[i % 3], kind="leather", grain=0.9), seg=9, n=3)
MESA = dict(edge=stakes, step=0.19, turf=(0x8a7446, 0xa28a56, 0xb69e68, 0xc4ae7a), soil_=(0x5a3a28, 0x74503a), stone=REDSTONE)
GROUNDS = {"plain": lambda: plain(RED, DRY, (0x9a8a58, 0x8f7c4e), 52000, 0.085, bare=0.42), "road": lambda: road((0x775b45, 0x856a53, 0x674d39), (0x917661, 0x7d6254, 0xa0866f), (0x7c693e, 0x8d7a4a), 4000), "forest": lambda: forest_floor((0x4a3022, 0x5f412e), (0x5c4f2e, 0x6d5f37, 0x7d6d40), (0x6a4a2c, 0x7a5a38, 0x54402a, 0x6b5a34), 9000, 26000), "hill": lambda: highland((0x633f2b, 0x774f38), (0x74603a, 0x857046, 0x96814f), REDSTONE)}
THINGS = {**BIG, **set_of_houses(HideHall, LogTower), **set_of_houses(BoneHut, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), "forest": forest, "forest-2": forest_2, "forest-3": forest_3,
          **{f"{k}-{n}": (lambda b=b, n=n: b(n)) for k, b in (("wall", palisade), ("low-wall", barricade), ("hedge", zeriba)) for n in range(16)}, "rocks": redrock, "rocks-2": carcass, "rocks-3": totems, "crates": war_sledge, "crates-2": war_drums, "crates-3": cage, "crops": millet, "crops-front": lambda: millet(True),
          **hills(31, **MESA), "rubble": burnt_palisade, "stumps": charred,
          "detail-1": cracked, "detail-2": lost_arrows, "detail-3": old_skull, "detail-4": ashes, "detail-5": dead_bush, "detail-6": lambda: pebbles(REDSTONE, 24), "detail-7": lambda: dry_grass((0x8a7a4a, 0x9a8a58, 0x746238), 36, 0.15), "detail-8": lambda: ruts((0x5a3a28, 0x4c3022, 0x684634), 27)}
