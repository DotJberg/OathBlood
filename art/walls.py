"""Things that join up from tile to tile: castle walls, low walls, hedges."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *
from plants import *


SIDES = {1: (1, 1), 2: (0, 1), 4: (1, -1), 8: (0, -1)}  # up the screen, right, down, left: (axis, which way along it)
LENGTH = (TILE, DEPTH)


def along(axis, u, v, z): return (u, v, z) if axis == 0 else (v, u, z)


def block(axis, u, v, z, size, mat, lean=0.0, bevel=0.012, rnd=random):
    """A stone in a wall that runs along `axis`: `u` along it, `v` across it. `lean` tips its outer face inwards, in degrees."""
    out = (1 if v > 0 else -1) * (1 if axis == 0 else -1); return box(size, along(axis, u, v, z), mat, bevel, (lean * out + rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 90 * axis + rnd.uniform(-0.7, 0.7)))


def spans(rnd, a, b, long):
    """Cuts the way from a to b into stones about `long` each: (middle, length)."""
    a, b = min(a, b), max(a, b); n = max(1, round((b - a) / long)); w = np.array([rnd.uniform(0.7, 1.35) for _ in range(n)]); w *= (b - a) / w.sum(); return [(a + w[:i].sum() + w[i] / 2, w[i]) for i in range(n)]


def grass_line(axis, a, b, v, count, seed, length=0.10, spread=0.04):
    """Grass along the foot of a wall, on both sides."""
    rnd = np.random.default_rng(seed); u, d = rnd.uniform(min(a, b), max(a, b), count), rnd.choice((-1, 1), count) * (v + np.abs(rnd.normal(0, spread, count))); x, y, _ = along(axis, u, d, 0)
    blades(np.stack([x, y, np.arange(count), rnd.uniform(0.4, 1.2, count), rnd.integers(len(GRASS), size=count)], 1), GRASS, length, seed=seed)


def pieces(sides, arm, middle):
    """One of the 16 pictures of something that joins up. `arm(axis, way, reach)` builds the half from the tile's middle to its border and `middle(sides)` what stands there.
    What lies beyond a border is the neighbour's own half, so both pictures show the same stones there and can be cut anywhere."""
    if not sides:
        for way in (-1, 1): arm(0, way, 0.44)
        return middle(0)
    made = lambda build: (before := set(bpy.context.scene.objects), build(), [o for o in bpy.context.scene.objects if o not in before])[2]
    mine = [s for s in SIDES if sides & s]; other = {1: 4, 4: 1, 2: 8, 8: 2}; arms = {s: made(lambda: arm(*SIDES[s], None)) for s in SIDES if s in mine or other[s] in mine}
    for s in mine:
        axis, way = SIDES[s]
        for o in arms[other[s]]: c = o.copy(); c.location = along(axis, way * LENGTH[axis], 0, 0); bpy.context.scene.collection.objects.link(c)
    for s in arms:
        if s not in mine:
            for o in arms[s]: bpy.data.objects.remove(o)
    middle(sides)


def straight(sides): return sides in (5, 10)
def ends(sides): return sides in (1, 2, 4, 8)


WALK, CORBEL, FOOT_HALF, TOP_HALF = 1.38, 1.27, 0.33, 0.20  # the walkway, where the overhang starts, and how thick half the wall is there and at its foot
BURG = (0x86827b, 0x928d84, 0x7a766f, 0x9b958a, 0x837d70), (0x958f84, 0x9d978b, 0x8b867b), (0x79736a, 0x6f6a61, 0x827b70)  # faces, pale edges, worn tops
SIDE = 0.12  # by how much more a wall that runs away from the camera is half as thick: seen from above it looks thinner than it is
def wall_stone(): return [masonry(*h) for h in own.get("wall", BURG)]


def wall_arm(axis, way, reach):
    """Half a tile of castle wall: a leaning face of cut stone, corbels under an overhang, and a walkway between two rows of merlons."""
    rnd = random.Random(60 + 2 * axis + way); stone, pale, worn = wall_stone(); L = reach or LENGTH[axis] / 2; rows = (0.17, 0.16, 0.15, 0.14, 0.13, 0.13, 0.13, 0.13, 0.13); wide = SIDE * axis; foot, crest = FOOT_HALF + 0.07 * axis + wide, TOP_HALF + wide; lean = math.degrees(math.atan2(foot - crest, CORBEL)); end = 0 if reach else way
    box((L, 0.30, WALK - 0.05) if axis == 0 else (0.30 + 2 * wide, L, WALK - 0.05), along(axis, way * L / 2, 0, WALK / 2 - 0.025), paint(0x3d3a36, kind="ashlar"), 0)
    for i, h in enumerate(rows):
        z = sum(rows[:i]) + h / 2; jut = 0.13 * math.sin(i * 2.4 + axis); half = foot + (crest - foot) * z / CORBEL
        for v in (-1, 1):
            shift = 0.13 * math.sin(i * 2.4 + axis + v)
            for u, w in spans(rnd, shift * way, L + shift * end, 0.25): block(axis, u * way, v * (half - 0.07 + rnd.uniform(-0.004, 0.006)), z, (w - 0.007, 0.14, h - 0.006), rnd.choice(stone), lean, rnd=rnd)
    step = LENGTH[axis] / (4 if axis == 0 else 6); n = round(LENGTH[axis] / 2 / step)
    for v in (-1, 1):
        for i in range(2 * n):
            u = (i + 0.5) * step / 2
            if u < L: block(axis, u * way, v * (0.225 + wide), CORBEL - 0.045, (0.075, 0.10, 0.09), rnd.choice(worn), rnd=rnd)
        shift = 0.1 * v
        for u, w in spans(rnd, shift * way, L + shift * end, 0.34): block(axis, u * way, v * (0.20 + wide), CORBEL + 0.04, (w - 0.007, 0.16, 0.08), rnd.choice(pale), rnd=rnd)
        for u, w in spans(rnd, -shift * way, L - shift * end, 0.26): block(axis, u * way, v * (0.225 + wide), WALK + 0.03, (w - 0.007, 0.10, 0.14), rnd.choice(stone), rnd=rnd)
        for i in range(n):
            u = (i + 0.5) * step
            if u < L: merlon(axis, u * way, v * (0.225 + wide), WALK + 0.10, step * 0.58, rnd, pale)
    for v in (-1, 1) if axis else (0.001,):
        for u, w in spans(rnd, 0.06 * way, L + 0.06 * end, 0.24): block(axis, u * way, v * (0.175 + wide) / 2 if axis else v, WALK - 0.025, (w - 0.008, 0.175 + wide - 0.008 if axis else 0.35, 0.05), rnd.choice(worn), bevel=0.008, rnd=rnd)
    if axis == 0 and way > 0: slit(step * 1.5, -(FOOT_HALF + (TOP_HALF - FOOT_HALF) * 0.85 / CORBEL), 0.84, lean)
    grass_line(axis, 0, (L + 0.03) * way, foot, 150, 70 + 2 * axis + way)


def merlon(axis, u, v, z, wide, rnd, pale, deep=0.10, high=0.17, x=0, y=0):
    place([block(axis, u, v, z + high / 2, (wide, deep, high), rnd.choice(pale), rnd=rnd), block(axis, u, v, z + high + 0.012, (wide + 0.025, deep + 0.025, 0.032), rnd.choice(pale), rnd=rnd)], (x, y, 0))


def slit(x, y, z, lean):
    """An arrow slit with a stone frame."""
    dark, frame = paint(0x14120f, rough=1.0), masonry(0x9d978b)[0]
    for s in (-1, 1): box((0.05, 0.05, 0.30), (x + s * 0.045, y + 0.012, z), frame, 0.008, (-lean, 0, 0))
    box((0.042, 0.05, 0.27), (x, y + 0.014, z), dark, 0, (-lean, 0, 0))


def tower(x, high, foot, top, y=0.0, many=3, slits=1):
    """A square tower on the wall's middle, a little higher and wider than the wall. `many` merlons on each side."""
    rnd = random.Random(int(high * 100)); stone, pale, worn = wall_stone(); neck = high - 0.12; n = round(neck / 0.145); lean = math.degrees(math.atan2(foot - top, neck)); box((2 * top - 0.12, 2 * top - 0.12, high - 0.03), (x, y, high / 2 - 0.015), paint(0x3d3a36, kind="ashlar"), 0)
    for i in range(n):
        z = (i + 0.5) * neck / n; half = foot + (top - foot) * z / neck
        for axis in (0, 1):
            for v in (-1, 1):
                quoin = 0.0 if (i + axis) % 2 else 0.13  # the corner stones lie crosswise, course by course
                for u, w in spans(rnd, -half + quoin, half - quoin, 0.24): o = block(axis, u, v * (half - 0.07), z, (w - 0.007, 0.14, neck / n - 0.006), rnd.choice(stone), lean, rnd=rnd); place(o, (x, y, 0))
    over = top + 0.055
    for axis in (0, 1):
        for v in (-1, 1):
            for i in range(5): place(block(axis, (i - 2) * over * 0.42, v * (top + 0.02), neck - 0.045, (0.075, 0.10, 0.09), rnd.choice(worn), rnd=rnd), (x, y, 0))
            for u, w in spans(rnd, -over, over, 0.3): place(block(axis, u, v * (over - 0.08), neck + 0.04, (w - 0.007, 0.16, 0.08), rnd.choice(pale), rnd=rnd), (x, y, 0)); place(block(axis, u, v * (over - 0.05), high + 0.03, (w - 0.007, 0.10, 0.14), rnd.choice(stone), rnd=rnd), (x, y, 0))
            for i in np.linspace(-1, 1, many):
                if axis == 0 or abs(i) < 1: merlon(axis, i * (over - 0.085), v * (over - 0.05), high + 0.10, 0.17, rnd, pale, x=x, y=y)
    for i in range(3):
        for u, w in spans(rnd, -over + 0.1, over - 0.1, 0.22): box((w - 0.008, (2 * over - 0.2) / 3 - 0.008, 0.05), (x + u, y + (i - 1) * (2 * over - 0.2) / 3, high - 0.025), rnd.choice(worn), 0.008)
    if slits: slit(x, y - (foot + (top - foot) * 0.95 / neck), 0.95, lean); grass_line(0, x - foot, x + foot, foot, 90, 75)


def wall_middle(sides):
    if not sides: tower(-0.44, 1.52, 0.36, 0.25); tower(0.44, 1.52, 0.36, 0.25)
    elif ends(sides): a = SIDE * SIDES[sides][0]; tower(0, 1.56, 0.40 + a, 0.29 + a)
    elif not straight(sides): tower(0, 1.78, 0.44 + SIDE, 0.33 + SIDE)


def wall(sides, hexes=BURG): own["wall"] = hexes; pieces(sides, wall_arm, wall_middle)


# ---------------------------------------------------------------- low walls

def fieldstone(at, size, mat, rnd, turn=0.0):
    """A stone from the field: a rounded block, never quite straight. `size` is its length, depth and height."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); B = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); square = np.sign(B) * np.abs(B) ** 0.36; square /= np.abs(square).max(0)
    lump = 1 + 0.09 * np.sin(B @ np.array([rnd.gauss(0, 2) for _ in range(3)]) + rnd.uniform(0, 6)) + 0.06 * np.sin(B @ np.array([rnd.gauss(0, 5) for _ in range(3)])) + 0.035 * np.sin(B @ np.array([rnd.gauss(0, 11) for _ in range(3)])); return place(solid(square * lump[:, None] * np.array(size) / 2, F, mat), at, (rnd.uniform(-4, 4), rnd.uniform(-4, 4), turn + rnd.uniform(-4, 4)))


FIELD = (0x8f897b, 0x9d9583, 0x837c6d, 0xa39a86, 0x86836f, 0x968a78)
LOW = 0.50


def low_arm(axis, way, reach, stone):
    """Stones from the field, laid dry: three rows with two faces, and flat ones across the top."""
    rnd = random.Random(20 + 2 * axis + way); mats = masonry(*stone); L = reach or LENGTH[axis] / 2; core = L - (0.22 if reach else 0.02); box((core, 0.14, LOW - 0.10) if axis == 0 else (0.14, core, LOW - 0.10), along(axis, way * (core + 0.02) / 2, 0, LOW / 2 - 0.05), paint(0x35322b, kind="ashlar"), 0)
    for i, (h, half) in enumerate(((0.155, 0.150), (0.135, 0.135), (0.120, 0.122))):
        for v in (-1, 1):
            shift = 0.07 * math.sin(i * 2.4 + axis + 1.5 * v); z = (0, 0.150, 0.280)[i] + h / 2
            for u, w in spans(rnd, shift * way, L + (shift * way if not reach else -0.06 * i), 0.19): fieldstone(along(axis, u * way, v * (half - 0.065), z), (w * 1.03, 0.15, h * rnd.uniform(1.0, 1.12)), rnd.choice(mats), rnd, 90 * axis)
    for u, w in spans(rnd, 0.05 * way, L + (0.05 * way if not reach else -0.16), 0.23): fieldstone(along(axis, u * way, rnd.uniform(-0.01, 0.01), LOW - 0.045), (w * 1.02, 0.27 * rnd.uniform(0.95, 1.08), 0.10 * rnd.uniform(0.9, 1.2)), rnd.choice(mats), rnd, 90 * axis)
    grass_line(axis, 0, (L + 0.03) * way, 0.15, 170, 30 + 2 * axis + way)


def loose(axis, way, from_, stone, seed):
    """Where a low wall ends: its last stones, a few of them fallen."""
    rnd = random.Random(seed); mats = masonry(*stone)
    for u, v, z, k in ((0.06, -0.07, 0.07, 1.1), (0.05, 0.08, 0.07, 1.0), (0.02, 0.0, 0.20, 1.0), (0.20, -0.02, 0.05, 0.9), (0.27, 0.12, 0.035, 0.6), (0.17, -0.20, 0.035, 0.7), (0.34, -0.10, 0.03, 0.5)): fieldstone(along(axis, from_ + way * u, v, z), (0.17 * k, 0.15 * k, 0.13 * k), rnd.choice(mats), rnd, rnd.uniform(0, 90))


def low_middle(sides, stone):
    if not sides: loose(0, 1, 0.42, stone, 1); loose(0, -1, -0.42, stone, 2)
    elif ends(sides): axis, way = SIDES[sides]; loose(axis, -way, 0, stone, 3)
    elif not straight(sides):  # a pier with a big flat stone on it
        rnd = random.Random(4); mats = masonry(*stone); box((0.24, 0.24, 0.48), (0, 0, 0.24), paint(0x35322b, kind="ashlar"), 0)
        for i in range(4):
            for q in range(4): a = (q + 0.5 * (i % 2)) * math.pi / 2 + 0.78; fieldstone((math.cos(a) * 0.125, math.sin(a) * 0.125, 0.065 + 0.125 * i), (0.20, 0.18, 0.135), rnd.choice(mats), rnd, math.degrees(a))
        fieldstone((0, 0, 0.535), (0.40, 0.38, 0.10), mats[1], rnd, 8)


def low_wall(sides, stone=FIELD): pieces(sides, lambda *a: low_arm(*a, stone), lambda s: low_middle(s, stone))


def remnant(way, top, seed, stone=FIELD, step=0.17):
    """What is left of a wall of field stones, along `way(t)` for t from 0 to 1, as high as `top(t)`, with a few stones fallen beside it."""
    from clutter import grass_round
    rnd = random.Random(seed); mats = masonry(*stone); P = [V((*way(t), 0)) for t in np.linspace(0, 1, 200)]; far = np.append(0, np.cumsum([(b - a).length for a, b in zip(P, P[1:])])); feet = []
    for row, half in enumerate((0.085, 0.072, 0.060, 0.0)):
        z = 0.07 + 0.135 * row; u = step * (0.3 + 0.35 * (row % 2))
        while u < far[-1]:
            t = u / far[-1]; i = min(int(np.searchsorted(far, u)), 198); p, d = P[i], (P[i + 1] - P[i]).normalized(); side = V((-d.y, d.x, 0)); turn = math.degrees(math.atan2(d.y, d.x)); long = step * rnd.uniform(0.95, 1.3)
            if z < top(t): [fieldstone(p + side * k * half + V((0, 0, z)), (long, 0.17 if half else 0.27, 0.145 if half else 0.10), rnd.choice(mats), rnd, turn) for k in ((-1, 1) if half else (0,))]
            if not row: feet.append((p.x, p.y, 0.16))
            u += long * 0.97
    for _ in range(9): p, k = P[rnd.randrange(200)], rnd.choice((-1, 1)); g = rnd.uniform(0.45, 1.0); fieldstone((p.x + rnd.uniform(-0.12, 0.12), p.y + k * rnd.uniform(0.20, 0.34), 0.05 * g), (0.16 * g, 0.14 * g, 0.11 * g), rnd.choice(mats), rnd, rnd.uniform(0, 90))
    grass_round(feet, seed)


def low_wall_bend(): remnant(lambda t: (-0.62 + 1.16 * math.sin(1.45 * t), 0.36 - 0.78 * t ** 1.6), lambda t: 0.56 - 0.30 * max(0, t - 0.55) / 0.45 - 0.35 * max(0, 0.12 - t) / 0.12, 5)


def low_wall_gap():
    """Two stumps of a wall, and between them the hurdle that closed the gap."""
    remnant(lambda t: (-0.70 + 0.42 * t, 0.05), lambda t: 0.56 - 0.18 * (t > 0.75), 6); remnant(lambda t: (0.36 + 0.36 * t, 0.02 - 0.06 * t), lambda t: 0.44 - 0.16 * (t > 0.5), 7); wood = [paint(h, kind="leather", grain=0.85) for h in (0x6b5a43, 0x5c4c38, 0x786650)]; rnd = random.Random(3); parts = []
    for i in range(5): x = -0.26 + 0.135 * i; parts.append(tube([V((x, 0, 0)), V((x + rnd.uniform(-0.01, 0.01), 0, 0.50 + 0.03 * (i % 2)))], [0.022, 0.017], wood[i % 3], seg=9, n=2))
    for j in range(7): z = 0.09 + 0.055 * j; parts.append(tube([V((-0.32 + 0.0675 * k, (0.024 if (k // 2 + j) % 2 else -0.024) * (k % 2 == 1) * 1.2, z + rnd.uniform(-0.004, 0.004))) for k in range(10)], [0.019] * 10, wood[(j + 1) % 3], seg=7, n=3))
    place(parts, (0.02, 0.02, 0), (-9, 3, 0))

# ---------------------------------------------------------------- hedges

HIGH = 0.75
HEDGE = (0x22341a, 0x3a5428, 0x638040)


def hedge_shape(u, axis, a, spread=1.0):
    """A clipped hedge gone a little wild: where the point at angle `a` round its middle lies (0 at the ground on one side, pi on the other)."""
    t = 2 * math.pi * u / LENGTH[axis]; half = 0.195 * (1 + 0.07 * np.sin(2 * t + 1 + axis) + 0.05 * np.sin(5 * t)); high = HIGH * (1 + 0.035 * np.sin(3 * t + 2) + 0.03 * np.sin(4 * t + axis)); c, s = np.cos(a), np.sin(a); return np.sign(c) * np.abs(c) ** 0.45 * half * spread, 0.03 + np.abs(s) ** 0.55 * (high - 0.03) * spread


def evenly(k):
    """Angles for `hedge_shape` that lie evenly along its outline, for shares k of the whole way round."""
    a = np.linspace(0, math.pi, 600); v, z = hedge_shape(0 * a, 0, a); way = np.append(0, np.cumsum(np.hypot(np.diff(v), np.diff(z)))); return np.interp(k, way / way[-1], a)


def hedge_arm(axis, way, reach, greens, flecks=None):
    rnd = np.random.default_rng(10 + 2 * axis + way); L = reach or LENGTH[axis] / 2; n = int(4200 * L); u, a = rnd.uniform(0, L, n) * way, evenly(rnd.random(n)); v, z = hedge_shape(u, axis, a, rnd.uniform(0.90, 1.05, n)); P = np.stack(along(axis, u, v, z), 1); N = np.stack(along(axis, 0 * u, v / 0.2, (z - 0.35) / 0.4), 1); leafy(P, N, 0.033, greens, 5 + axis, flecks=flecks)
    m, k = 12, 16; U, A = np.meshgrid(np.linspace(0, L, m) * way, np.linspace(0, math.pi, k), indexing="ij"); v, z = hedge_shape(U, axis, A, 0.90); q = (np.arange(m - 1)[:, None] * k + np.arange(k - 1)).ravel(); solid(np.stack(along(axis, U, v, z - 0.03), -1).reshape(-1, 3), np.stack([q, q + 1, q + k + 1, q + k], 1), paint(greens[0], rough=1.0))
    grass_line(axis, 0, (L + 0.03) * way, 0.18, 130, 40 + 2 * axis + way)


def hedge_end(x, greens, size=1.0, flecks=None):
    rnd = np.random.default_rng(8); n = 1700; q, a = rnd.uniform(0, 6.283, n), evenly(rnd.random(n) ** 0.8 / 2); r, z = np.cos(a) ** 0.45 * 0.20 * size * rnd.uniform(0.9, 1.06, n), 0.03 + np.sin(a) ** 0.55 * (HIGH - 0.02) * (0.5 + 0.5 * size) * rnd.uniform(0.92, 1.04, n)
    leafy(np.stack([x + r * np.cos(q), r * np.sin(q), z], 1), np.stack([np.cos(q), np.sin(q), (z - 0.35) / 0.4], 1), 0.033, greens, 9, flecks=flecks); a = np.linspace(0, math.pi / 2, 9); lathe([(max(math.cos(t), 0) ** 0.45 * 0.165 * size, 0.08 + math.sin(t) ** 0.55 * HIGH * 0.8) for t in a], paint(greens[0], rough=1.0), 24, (x, 0, 0), raw=True)


def hedge(sides, greens=HEDGE, flecks=None):
    def middle(s):
        if not s: hedge_end(-0.44, greens, 1.0, flecks); hedge_end(0.44, greens, 1.0, flecks)
        elif not straight(s): hedge_end(0, greens, 1.0 if ends(s) else 1.12, flecks)
    pieces(sides, lambda *a: hedge_arm(*a, greens, flecks), middle)
