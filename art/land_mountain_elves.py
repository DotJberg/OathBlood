"""The land of the mountain elves: pale rock above the clouds, white halls with slender towers, larches bent by the wind, and snow that stays."""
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
from big import massif, plot, broad_hill, hills, mound, trees_of, ring_grass
from land_dwarves import grown, colour, tone

ALPINE, LARCH = (0x4c5636, 0x5f6842, 0x767c52), (0x4f5a2c, 0x717636, 0x8f8c46)
MARBLE, ROCK_, SNOW_ = (0x8a8a84, 0x95958e, 0x7f8079, 0x9b9a92), (0x6f7272, 0x7a7d7b, 0x646868), (0x949b9f, 0x8a9297, 0x9ca2a4)
SLATE, WOOD_, WOOL_ = (0x43505c, 0x4d5a66, 0x3a4652, 0x55626c), (0x5f4c36, 0x6c573e, 0x53422f), (0x4a5f74, 0x8a8470, 0x5f4a52)
ICE = (0x34505c, 0x466069, 0x5f7679); DARK_ROCK = (0x34393b, 0x3e4344, 0x2c3134)
def drifted(k, X, Y, seed=0): return np.clip(blend(blend(hue(0x4d5456), hue(0x77838b), np.clip(k * 4, 0, 1)), hue(SNOW_[1]), np.clip(k * 1.6 - 0.25 + 0.16 * np.sin(17 * X + 5 * Y + seed) + 0.07 * np.sin(31 * X) * np.sin(23 * Y), 0, 1)), 0.003, 1)  # grey and wet where it thins out
def bronze_(k=0): return paint((0x7a5a30, 0x4f6b5e)[k % 2], metal=True, rough=0.5)
def marble(k=0): return paint(MARBLE[k % 4], kind="ashlar", grain=0.10)
def larchwood(k=0): return paint(WOOD_[k % 3], kind="leather", grain=0.85)
def frost(k=0): return paint(SNOW_[k % 3], rough=0.9)


# ---------------------------------------------------------------- ground

def alp():
    """Short grass that has half a year for everything, small blue flowers, and a breath of snow. The patches of old snow are details: in here the same ones would come back every fourth tile."""
    h = 0.032 * waves(702, 0.7, 2.6); snow = 0.30 * np.clip(0.4 + 0.5 * waves(703, 0.9) + 0.35 * waves(704, 0.10), 0, 1); C = colour(0x3c402b, 0x4b4e34, 0.5 + 0.4 * waves(705, 0.4)); land(h, blend(C, hue(SNOW_[1]), snow), tint_paint(0.9)); lawn(88000, 706, ALPINE, 1 - snow, 0.060, height=h); lawn(900, 707, (0x4a5c86, 0x8b8b80), grown(708, 0.5, 1.0, 0.7), 0.062, height=h, thick=0.013); stones(130, 709, 0.018, ROCK_, height=h)


def marble_way():
    """Pale slabs under trodden snow, swept every morning by whoever sang wrong the evening before."""
    at, edge = slabs(12, 0.55, 711); seam = np.exp(-(edge / 0.013) ** 2); vein = np.exp(-(waves(712, 0.35, 1.6) / 0.05) ** 2) * np.clip(0.4 + waves(713, 0.5), 0, 1); wear = waves(714, 0.6); C = colour(0x55564f, 0x62625b, 0.5 + 0.35 * wear) * tone(at, 5, 0.08); C = blend(C, hue(0x484c50), 0.45 * vein); C = blend(C, hue(0x3a3d35), 0.6 * seam); snow = np.clip(1.3 * waves(717, 0.42, 1.3) + 0.45 * waves(718, 0.08) + 0.5 * seam, 0, 1); land(0.003 * wear - 0.014 * seam * (1 - snow) + 0.010 * snow, blend(C, colour(0x6b7072, 0x7b8184, 0.5 + 0.4 * waves(719, 0.15)), 0.75 * snow), tint_paint(0.8)); lawn(9000, 715, ALPINE, seam * grown(716, 0.6, 1.0, 0.3), 0.04)


def meltwater(): water((0x0a1b23, 0x142f39), 0x587d88, 0.32)
def floes():
    """Plates of ice on the blue, close enough to jump, for elves."""
    at, edge = cells(64, 721, 0.05); floe = np.clip((edge - 0.045 - 0.014 * waves(722, 0.5, 2.6)) / 0.014, 0, 1); crack = np.exp(-(cells(196, 723, 0.10)[1] / 0.006) ** 2); snow = np.clip(0.5 + 0.8 * waves(724, 0.4), 0, 1); _, crest = ripples(53); C = blend(colour(0x47616b, 0x546e77, 0.5 + 0.3 * waves(725, 0.5)) * tone(at, 9, 0.06), hue(SNOW_[1]), 0.40 * snow); C = blend(C, hue(0x4d7484), 0.35 * crack); land(-0.030 + 0.064 * floe + 0.006 * snow * floe, blend(np.broadcast_to(hue(0x1d3a45), C.shape), C, floe), tint_paint(0.45)); h, crest = ripples(53); land(0.004 * h, deep_colour((0x0a1b23, 0x142f39), 0x587d88, np.clip(0.4 + 0.3 * waves(726, 0.5), 0, 1), 0.24 + 0.26 * waves(727, 0.9), np.clip(0.3 + 0.5 * crest, 0, 1)), liquid(0.13))


def wet_snow():
    """Snow that has begun to think about being water. Every step goes through it."""
    w = waves(731, 0.50, 1.6); pool = np.clip(2.4 * w - 0.9, 0, 1); rim = np.exp(-((2.4 * w - 0.75) / 0.35) ** 2); h = 0.045 * (1 - pool) + 0.012 * waves(732, 0.25); C = colour(0x545e63, 0x636c70, 0.5 + 0.4 * waves(733, 0.35)); C = blend(C, hue(0x5a6a76), 0.6 * rim); C = blend(C, colour(0x2a3943, 0x384956, 0.5 + 0.4 * waves(734, 0.4)), np.clip(1.6 * pool, 0, 1)); land(h * (1 - pool), C, tint_paint(0.5)); lawn(5200, 735, (0x5f5e40, 0x74704c, 0x4a4c34), grown(736, 0.5, 1.0, 0.4) * (1 - pool), 0.11, height=h); stones(110, 737, 0.026, ROCK_, height=h)


def needles(): forest_floor((0x3f3a24, 0x504a2d), ALPINE, (0x7a6a34, 0x6a5a2e, 0x8a7a3e, 0x5a5230), 20000, 30000); stones(140, 741, 0.030, ROCK_)
def heights(): highland((0x55563f, 0x65654c), ALPINE, ROCK_)


# ---------------------------------------------------------------- snow

def snow_on(things, thick=0.05, steep=0.62):
    """Snow on whatever is flat enough on top: the stone's own skin, lifted, thinner where it grows steep."""
    bpy.context.view_layer.update()
    for i, o in enumerate(things):
        me = o.data; m = np.array(o.matrix_world); P, N = np.empty(len(me.vertices) * 3), np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", P); me.vertices.foreach_get("normal", N); P, N = P.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3], N.reshape(-1, 3) @ np.linalg.inv(m[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        k = np.clip((N[:, 2] - steep + 0.10 * np.sin(7 * P[:, 0] + i) * np.sin(6 * P[:, 1]) + 0.06 * np.sin(31 * P[:, 0] + 2 * i) * np.sin(23 * P[:, 1]) + 0.03 * np.sin(47 * P[:, 0] - 29 * P[:, 2]) * np.sin(19 * P[:, 1])) / 0.30, -0.4, 1); F = [tuple(f.vertices) for f in me.polygons if (k[list(f.vertices)] > -0.05).any()]  # it dips under the stone at its rim, so the rim is no row of triangles
        if F: solid(P + N * (0.004 + 0.10 * np.minimum(k, 0))[:, None] + np.outer(thick * np.clip(k, 0, 1) * (1 + 0.25 * np.sin(5 * P[:, 0] + 2 * i)), (0, 0, 1.0)), F, tint_paint(0.9), tint=drifted(k, P[:, 0], P[:, 1], i))


def blanket(r, seed, much=0.0, thick=0.075, hexes=SNOW_):
    """Snow that lies on a roof in fields with soft rims; `much` from -1, nearly none, to 1, all of it."""
    x0, x1 = min(k.o[0] + min(0, k.e[0] * k.length) for w in r.wings for k in w.slopes), max(k.o[0] + max(0, k.e[0] * k.length) for w in r.wings for k in w.slopes); y0, y1 = min(k.o[1] + min(0, k.e[1] * k.length) for w in r.wings for k in w.slopes), max(k.o[1] + max(0, k.e[1] * k.length) for w in r.wings for k in w.slopes); n, m = int((x1 - x0) / 0.022), int((y1 - y0) / 0.032); X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, m)); H = r.high(X, Y)
    c = np.sin(1.9 * X + seed) + np.sin(1.3 * Y + 2 * seed) + 0.7 * np.sin(4.1 * X - 2.3 * Y + seed) + 0.35 * np.sin(9 * X + 7 * Y) + 2.6 * much + 0.42 * np.sin(46 * H) + 0.30 * np.sin(21 * X + 8 * Y + seed) * np.sin(17 * Y - 6 * X) + 0.22 * np.sin(48 * X + 9 * H) * np.sin(39 * Y); edge = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); k = np.minimum(np.clip(c * 0.62, -0.5, 1), np.clip(edge / 0.05 + 0.2, 0, 1))  # it stays longest on the ledges of the slates
    a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([a, a + 1, a + n + 1, a + n], 1); F = F[((k.ravel()[F] > 0.0) & (H.ravel()[F] > -0.01)).all(1)]
    len(F) and solid(np.stack([X, Y, r.z + H + 0.022 + thick * np.clip(k, 0, 1) * (0.85 + 0.25 * np.sin(3 * X + seed) * np.sin(2.2 * Y) + 0.05 * np.sin(16 * X) * np.sin(11 * Y))], -1).reshape(-1, 3), F, tint_paint(0.9), tint=drifted(k, X, Y, seed).reshape(-1, 3))


# ---------------------------------------------------------------- how they build

def horns(x, y, z, s, mat, up=1.0):
    """The horns of a goat: they stand over doors, on gables and on helmets."""
    for k in (-1, 1): t = np.linspace(0, 1, 14); tube([V((x + k * s * (0.10 + 0.55 * math.sin(2.1 * a)), y - 0.02 * s, z + s * up * (0.95 * a ** 0.8 - 0.35 * a ** 3))) for a in t], [s * (0.075 * (1 - 0.85 * a)) * (1.10 if i % 2 else 0.95) + 0.003 for i, a in enumerate(t)], mat, seg=10, n=1)


class Hall(Timbered):
    """White stone, windows higher than their glass-blowers, blue slate under the snow, and a slender turret to look down from."""
    wreck = SLATE, (0.14, 0.19, 0.020), "ashlar"
    door_at, panes = (0, 1, 2), ((-1, 1), (0,))
    stone, wood = MARBLE, 0x5f4c36; FLOOR, UPPER = (0x74746c, 0x7f7f77, 0x6a6b64), (0x7a674c, 0x857157, 0x6e5c43); edge = (0x3d4144, 0x494d4f)
    def setup(s): super().setup(); s.woods, s.wall, s.gold = WOOD_, marble(1), bronze_()

    def front(s, f, z, high, cut):
        for a, b in s.runs(f, 0.28): stonework(MARBLE, s.seed + int(a * 9) + f, a, b, s.front_y, -0.02 if f == 0 else z, high + (0.02 if f == 0 else 0), WALL + 0.01, 0.157, 0.42)
        for x in sorted({s.x0 + 0.055, s.x1 - 0.055, *(x + TILE / 2 for x in s.tiles[:-1])}): box((0.11, 0.11, high), (x, s.y0 + 0.030, z + high / 2), marble(3), 0.014); cut or box((0.15, 0.14, 0.05), (x, s.y0 + 0.020, z + high - 0.08), marble(1), 0.012)
        if f == 0: box((2 * s.x1 + 0.02, 0.07, 0.13), (0, s.y0 + 0.0, 0.04), paint(ROCK_[0], kind="ashlar", grain=0.2), 0.014)
        if cut: return
        if f: box((2 * s.x1 + 0.04, 0.10, 0.075), (0, s.y0 + 0.004, z), marble(1), 0.016)
        [s.tall_window(x, z + 0.24, (3 * i + 2 * f + s.W) % 4 == 0) for i, x in enumerate(s.bays(f))]
        if f == 0: s.doorway(z)

    def tall_window(s, x, z, lit, y=None, day=False, wide=0.22, high=0.68):
        """Narrow, with a round head, and bars like a feather."""
        y = s.y0 if y is None else y; a = wide / 2; q = np.linspace(0, math.pi, 13); o = [(-a, 0), (a, 0)] + [(a * math.cos(t), high - a + a * math.sin(t)) for t in q]; mesh([(x + u, y - 0.014, z + v) for u, v in o], [tuple(range(len(o)))], paint(0x909a9e, glow=0.32) if day else paint(0x9a6f30, glow=0.5) if lit else paint(0x1c2a34, rough=0.15), smooth=False); line = [V((x + u * 1.12, y - 0.022, z + v)) for u, v in o[1:]] + [V((x - a * 1.12, y - 0.022, z))]; tube(line, [0.024] * len(line), marble(3), seg=8, n=1); beam((x, y - 0.024, z), (x, y - 0.024, z + high), 0.012, s.gold, 0); [beam((x, y - 0.024, z + h), (x + k * a * 0.95, y - 0.024, z + h + 0.09), 0.010, s.gold, 0) for h in np.arange(0.06, high - 0.20, 0.13) for k in (-1, 1)]; box((wide + 0.14, 0.08, 0.040), (x, y - 0.022, z - 0.022), marble(1), 0.010); day or box((wide + 0.12, 0.07, 0.022), (x, y - 0.024, z + 0.008), frost(1), 0.010)

    def doorway(s, z):
        x, y = s.door, s.y0; q = np.linspace(0, math.pi, 13); o = [(-0.215, 0), (0.215, 0)] + [(0.215 * math.cos(t), 0.72 + 0.215 * math.sin(t)) for t in q]; place(plate(o, 0.045, paint(0x40566c, kind="leather", grain=0.5), 0.006), (x, y + 0.012, z)); line = [V((x + u * 1.18, y - 0.018, z + v)) for u, v in o[1:]] + [V((x - 0.215 * 1.18, y - 0.018, z - 0.02))]; tube([V((x + 0.215 * 1.18, y - 0.018, z - 0.02))] + line, [0.042] * (len(line) + 1), marble(3), seg=12, n=1); beam((x, y - 0.014, z + 0.02), (x, y - 0.014, z + 0.92), 0.008, paint(0x26333f), 0); [box((0.17, 0.014, 0.030), (x + k * 0.105, y - 0.016, z + h), s.gold, 0.004) for k in (-1, 1) for h in (0.20, 0.62)]; [ball((x + k * 0.045, y - 0.024, z + 0.44), 0.018, s.gold) for k in (-1, 1)]; horns(x, y - 0.04, z + 0.93, 0.26, paint(0x6f6656, kind="bone", rough=0.7)); spandrel(x, y + 0.035, z, [(u * 1.18, v) for u, v in o], STOREY - 0.02, s.arch_wall()); s.step()

    def arch_wall(s): return marble(0)
    def step(s): [box((w, 0.13 + 0.10 * i, 0.055), (s.door, s.y0 - 0.02 + 0.03 * i, 0.055 - 0.045 * i + 0.01), marble(i), 0.012) for i, w in enumerate((0.62, 0.78))]
    def floor(s, z, f):
        """Marble in two tones below, larch boards above."""
        if f: return s.boards(z, f)
        w = 0.40; n, m = max(2, round((2 * s.x1 - 2 * WALL) / w)), max(2, round((s.y1 - s.y0 - 2 * WALL) / w)); u, v = (2 * s.x1 - 2 * WALL) / n, (s.y1 - s.y0 - 2 * WALL) / m; P = [(s.x0 + WALL + (i + 0.5) * u, s.y0 + WALL + (j + 0.5) * v, z - 0.015, (i + j) % 2) for i in range(n) for j in range(m)]; [many([p[:3] for p in P if p[3] == k], (u - 0.008, v - 0.008, 0.03), h, seed=s.seed + k, bevel=0.005) for k, h in enumerate((s.FLOOR, (0x646a6e, 0x6b7175, 0x5d6367)))]; s.slab(z - 0.03, 0x33363a)

    def sides(s, z, f): [stonework(MARBLE, s.seed + 3 + k, s.y0 + 0.05, s.y1 - 0.05, k * (s.x1 - WALL / 2), z - 0.02, LOW + 0.02, WALL, 0.157, 0.42, axis=1) for k in (-1, 1)]
    def back(s, z, f): y = s.y1 - WALL; stonework(MARBLE, s.seed + 5, s.x0, s.x1, s.back_y, z - 0.02, BACK_LOW + 0.02, WALL, 0.157, 0.42); box((2 * s.x1 - 2 * WALL, 0.03, 0.10), (0, y - 0.012, z + 0.05), paint(ROCK_[0], kind="ashlar"), 0.006); [s.tall_window(x, z + 0.20, False, y, True, 0.21, 0.54) for x in s.bays(f, True)]

    def inside(s, z, f):
        y, wood = s.y1 - WALL, WOOD_
        for i, x in enumerate(s.tiles):
            what = ("hearth", "table", "loom")[(i + s.W - 1) % 3] if f == 0 else ("bed", "shelf", "bed")[i % 3]
            if what == "hearth": hearth(x, y - 0.16, z, MARBLE); shelf(x + 0.52, y - 0.10, z, wood); [cheese(x - 0.52, y - 0.18, z + 0.05 + 0.095 * j, 0.13 - 0.01 * j, j) for j in range(3)]
            elif what == "table": table(x + 0.02, y - 0.24, z, wood); bench(x + 0.02, y - 0.58, z, wood, 0.5); bale(x + 0.56, y - 0.19, z, 0.17, 1)
            elif what == "loom": loom(x - 0.18, y - 0.16, z); bale(x + 0.40, y - 0.20, z, 0.18, 0); bale(x + 0.14, y - 0.40, z, 0.13, 2)
            elif what == "bed": X = x + (0.30 if i == 0 else -0.10); bed(X, y - 0.25, z, wood, WOOL_[(i + f) % 3]); fleece(X + 0.10, y - 0.27, z + 0.265, 0.27, 0.19, i)
            else: shelf(x - 0.30, y - 0.10, z, wood); table(x + 0.32, y - 0.23, z, wood, 0.5, 0.36)
        s.rugs(z, f); s.way(z, f); [bale(side * (s.x1 - 0.26), s.y0 + (k + 1) * DEPTH - 0.05, z, 0.15, int(9 * k + 9)) for k, side in s.along(f)]

    def rugs(s, z, f):
        """Fleeces, three sewn together. The goats grew new ones."""
        mid = (s.y0 + s.y1) / 2 - 0.25; r = 0.27 + 0.05 * s.H; g = np.random.default_rng(s.seed + f)
        for i, (x, y) in enumerate(((-0.62, 0.05), (0.62, -0.10), (0.0, 0.10))[:3 if s.W > 1 else 0] or ((0.0, 0.0),)): n = int(26000 * r * r * 4); q, d = g.uniform(0, 6.283, n), np.sqrt(g.random(n)); far = r * (1 + 0.16 * np.sin(2 * q + 1.57) ** 2 + 0.10 * np.sin(5 * q + i)); blades(np.column_stack([s.tiles[-1] * 0.45 + x * r * 1.5 + far * d * np.cos(q), mid + (y + far * d * np.sin(q)) * STRETCH, np.arange(n), g.uniform(0.6, 1.2, n), g.integers(3, size=n)]), ((0x8b8878, 0x9c9988, 0xaca999), (0x7b7362, 0x8d8573, 0x9e9684))[(i + f) % 2], 0.060, seed=s.seed + i, base=np.full(n, z + 0.004))
    def cover(s, r): r.shell(0x2b3238); r.tiles(SLATE, s.seed, wide=0.125, row=0.135, thick=0.018, rough=0.7); r.ridges((0x6b5230, 0x745a36, 0x5f492b), s.seed, (0.20, 0.10, 0.05)); blanket(r, s.seed, -0.28)
    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); r.edges(marble(1), 0.055)
        for w in r.wings:
            if w.axis == "y": r.gable(w, s.y0 + 0.045, marble(1)); s.tall_window(w.c, z + 0.03, True, s.y0 + 0.04, False, 0.16, w.rise * 0.60); horns(w.c, s.y0 - 0.06, r.z + w.rise + 0.02, 0.24, bronze_())
        for x, y in s.chimneys()[:1]: turret(x, y, z + float(r.high(np.array(x), np.array(y))) - 0.35, 0.80, 0.20, s.gold)


def turret(x, y, z, high, r, trim, spire_=0.50):
    """A round tower not much wider than the elf in it."""
    lathe([(r, 0), (r, high), (r * 1.22, high + 0.05), (r * 1.22, high + 0.09), (0, high + 0.09)], marble(1), 28, (x, y, z), raw=True); n = 28; rows = 5; V_, F, C = [], [], []; q = np.linspace(0, 6.283, n + 1)[:-1]
    for j in range(rows):
        for k, h in ((1 - j / rows, j / rows), (1 - (j + 0.94) / rows, (j + 1.0) / rows)): V_.append(np.stack([x + np.cos(q) * r * (1.38 * k + 0.02 + 0.03 * (h == j / rows)), y + np.sin(q) * r * (1.38 * k + 0.02 + 0.03 * (h == j / rows)), 0 * q + z + high + 0.09 + spire_ * h], 1)); C.append(np.repeat([hue(SLATE[(j * 3 + 1) % 4])], n, 0))
    F = [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(2 * rows - 1) for a in range(n)]; solid(np.concatenate(V_), F, tint_paint(0.7), tint=np.concatenate(C)); ball((x, y, z + high + 0.11 + spire_), 0.035, trim); tube([V((x, y, z + high + 0.10 + spire_)), V((x, y, z + high + 0.25 + spire_))], [0.012, 0.003], trim, seg=8, n=1)
    for a in (-0.9, 0.0, 0.9): p = V((x + math.sin(a) * r * 1.005, y - math.cos(a) * r * 1.005, z + high * 0.62)); place(plate([(-0.034, 0), (0.034, 0), (0.034, 0.17), (0, 0.215), (-0.034, 0.17)], 0.012, paint(0x9a6f30, glow=0.5) if a == 0 else paint(0x1c2a34, rough=0.2), 0), p, (0, 0, math.degrees(a)))


def cheese(x, y, z, r, k=0): lathe([(0, -r * 0.38), (r * 0.94, -r * 0.38), (r, -r * 0.28), (r, r * 0.28), (r * 0.94, r * 0.38), (0, r * 0.38)], paint((0x8a7440, 0x957f4a, 0x7a6236)[k % 3], rough=0.7), 32, (x, y, z), raw=True)
def bale(x, y, z, r, k=0):
    """Wool in a sack that is too small for it."""
    ball((x, y, z + r * 0.85), (r, r * 0.95, r * 0.90), paint((0x8a8778, 0x7f7c70, 0x55504a)[k % 3], kind="leather", grain=0.4)); g = np.random.default_rng(abs(k + int(90 * x))); n = 420; d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.abs(d[:, 2]) * 1.0 - 0.2; e = np.cross(d, g.normal(size=(n, 3))); P = np.array((x, y, z + r * 0.85)) + d * (r, r * 0.95, r * 0.90); t = np.linspace(0, 1, 5)[None, :, None]; strands_object(P[:, None] + e[:, None] * 0.045 * np.sin(5 * t) + d[:, None] * 0.030 * np.sin(math.pi * t), hair_paint((0x918e80, 0x868376, 0x5f5a53)[k % 3]), 0.006); [tube([V((x + r * 1.02 * math.cos(q) * c, y + r * 0.97 * math.cos(q) * v, z + r * 0.85 + r * 0.92 * math.sin(q))) for q in np.linspace(-0.6, 3.75, 24)], [0.010] * 24, paint(0x6a5638, kind="leather"), seg=6, n=1) for c, v in ((0.75, 0.66), (0.75, -0.66))]
def fleece(x, y, z, wide, deep, k=0): g = np.random.default_rng(k); n = 700; q, d = g.uniform(0, 6.283, n), np.sqrt(g.random(n)); P = np.stack([x + np.cos(q) * d * wide, y + np.sin(q) * d * deep * 1.2, z + 0.0 * q], 1); e = g.normal(size=(n, 3)) * (1, 1, 0); t = np.linspace(0, 1, 5)[None, :, None]; strands_object(P[:, None] + e[:, None] * 0.030 * np.sin(4 * t) + np.array((0, 0, 0.030)) * np.sin(math.pi * t), hair_paint(0x918e80), 0.007)
def loom(x, y, z): m = larchwood(1); [beam((x + k * 0.27, y, z), (x + k * 0.27, y + 0.06, z + 0.70), 0.045, m) for k in (-1, 1)]; [beam((x - 0.31, y + a, z + h), (x + 0.31, y + a, z + h), 0.040, m) for a, h in ((0.055, 0.68), (0.01, 0.12))]; n = 26; strands_object(np.stack([np.stack([np.full(3, x - 0.24 + 0.48 * i / (n - 1)), y - 0.01 + np.array((0.055, 0.03, 0.0)), z + np.array((0.67, 0.40, 0.12))], 1) for i in range(n)]), hair_paint(0x8a8778), 0.006); box((0.49, 0.022, 0.24), (x, y + 0.010, z + 0.25), paint(WOOL_[0], kind="leather", grain=0.3), 0.003); [box((0.49, 0.026, 0.022), (x, y + 0.010, z + h), paint(0x8a8470), 0) for h in (0.20, 0.30)]


class HerdHouse(Hall):
    """Where the goats' people live: larch beams on a foot of stone, a balcony of carved boards, and the winter still on the roof."""
    door_at, panes = (0, 0, 1), ((0,),)
    def arch_wall(s): return larchwood(1)
    def front(s, f, z, high, cut):
        foot = min(0.34, high - 0.05) if f == 0 else 0.0
        for a, b in s.runs(f, 0.28):
            if f == 0: stonework((*ROCK_, 0x868885), s.seed + int(a * 9), a, b, s.front_y - 0.010, -0.02, z + foot, WALL + 0.04, 0.115, 0.26)
            n = max(1, round((high - foot) / 0.118)); wooden([((a + b) / 2, s.front_y + 0.010, z + foot + (i + 0.5) / n * (high - foot)) for i in range(n)], (b - a, WALL - 0.02, (high - foot) / n - 0.006), WOOD_, turn=0.25, seed=s.seed + f, bevel=0.022)
        for x in sorted({s.x0 + 0.06, s.x1 - 0.06, *(x + TILE / 2 for x in s.tiles[:-1])}): n = round((high - foot) / 0.118); wooden([(x, s.y0 - 0.005, z + foot + (i + 0.5) * 0.118) for i in range(n) if i % 2 == 0], (0.105, 0.09, 0.105), WOOD_[1:], seed=3, bevel=0.022)
        if cut: return
        for i, x in enumerate(s.bays(f)): lit = (3 * i + 2 * f + s.W) % 4 == 0; window(x, z + 0.64, 0.25, 0.27, s.beam, s.y0 + 0.040, lit, None); [place(plate([(-0.07, -0.15), (0.07, -0.15), (0.07, 0.15), (-0.07, 0.15)], 0.022, paint(WOOL_[0], kind="leather", grain=0.6), 0.004), (x + k * 0.235, s.y0 - 0.022, z + 0.64)) for k in (-1, 1)]; [ball((x + k * 0.235, s.y0 - 0.036, z + 0.64), (0.026, 0.008, 0.042), paint(0x8a8470)) for k in (-1, 1)]
        if f == 0: s.doorway(z)
        else: n = 9 * s.W; wooden([(s.x0 + (i + 0.5) * 2 * s.x1 / n, s.y0 - 0.075, z + 0.10) for i in range(n)], (2 * s.x1 / n - 0.018, 0.028, 0.27), WOOD_, turn=0.5, seed=2); [beam((s.x0 - 0.01, s.y0 - 0.080, z + h), (s.x1 + 0.01, s.y0 - 0.080, z + h), 0.052, larchwood(1)) for h in (-0.045, 0.25)]; box((2 * s.x1, 0.07, 0.030), (0, s.y0 - 0.082, z + 0.285), frost(0), 0.014)
    def sides(s, z, f): [wooden([(k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + (i + 0.5) * LOW / 3) for i in range(3)], (WALL - 0.01, s.y1 - s.y0 - 0.04, LOW / 3 - 0.004), WOOD_, turn=0.1, seed=s.seed + k, bevel=0.022) for k in (-1, 1)]
    def back(s, z, f): y = s.y1 - WALL; n = 7; wooden([(0, s.back_y, z + (i + 0.5) * BACK_LOW / n) for i in range(n)], (2 * s.x1, WALL, BACK_LOW / n - 0.005), WOOD_, turn=0.1, seed=s.seed, bevel=0.022); [window(x, z + 0.48, 0.25, 0.30, s.beam, y - 0.02, day=True) for x in s.bays(f, True)]
    def floor(s, z, f): s.boards(z, f)
    FLOOR = (0x6c5a42, 0x77644a, 0x61503a)
    def cover(s, r): r.shell(0x352b20); r.tiles((0x5a4c3a, 0x665743, 0x4e4132), s.seed, wide=0.15, row=0.17, thick=0.025, kind="leather", grain=0.8); blanket(r, s.seed, 0.22, 0.10)
    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); r.edges(larchwood(1), 0.075)
        for w in r.wings:
            if w.axis == "y": n = round(w.half * 2 / 0.13); r.gable(w, s.y0 + 0.045, larchwood(0)); window(w.c, z + w.rise * 0.34, 0.18, 0.17, s.beam, s.y0 + 0.04, True); [beam((w.c + k * 0.05, s.y0 - 0.075, z + w.rise - 0.06), (w.c - k * 0.13, s.y0 - 0.075, z + w.rise + 0.16), 0.040, larchwood(1)) for k in (-1, 1)]
        m = masonry(*ROCK_); [chimney(m, x, y, z + float(r.high(np.array(x), np.array(y))) - 0.06, 0.48, i) for i, (x, y) in enumerate(s.chimneys()[:1])]


class SpireTower(Hall):
    """One room on each floor, and a roof that is mostly point."""
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def roof(s, z):
        m, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.03, (s.y1 - s.y0) / 2 + 0.03; box((2 * X + 0.02, 2 * Y + 0.02, 0.10), (0, m, z + 0.01), marble(1), 0.02); [box((0.10, 0.10, 0.15), (x, y, z + 0.12), marble(3), 0.014) for x, y in [(a * (X - 0.07), m + b * (Y - 0.09)) for a in (-1, 1) for b in (-1, 1)] + [(0.0, m - Y + 0.07)]]; [tube([V((x0, y0, z + 0.17)), V((x1, y1, z + 0.17))], [0.022, 0.022], bronze_(), seg=8, n=1) for x0, y0, x1, y1 in ((-X + 0.07, m - Y + 0.08, X - 0.07, m - Y + 0.08), (-X + 0.07, m - Y + 0.08, -X + 0.07, m + Y - 0.08), (X - 0.07, m - Y + 0.08, X - 0.07, m + Y - 0.08))]
        n, rows = 32, 9; q = np.linspace(0, 6.283, n + 1)[:-1]; V_, C = [], []; prof = lambda h: (1 - h) ** 1.25 * np.array((0.66, 0.98)); high = 1.02
        for j in range(rows):
            for h, wider in ((j / rows, 0.022), ((j + 0.96) / rows, 0.0)): a, b = np.array(prof(h)) + 0.012 + wider; V_.append(np.stack([np.cos(q) * a, m + np.sin(q) * b, 0 * q + z + 0.06 + high * h], 1)); C.append(np.array([hue(SLATE[(j * 5 + i // 2) % 4]) for i in range(n)]))
        solid(np.concatenate(V_), [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(2 * rows - 1) for a in range(n)], tint_paint(0.7), tint=np.concatenate(C)); tube([V((0, m, z + high - 0.06)), V((0, m, z + high + 0.22))], [0.030, 0.006], bronze_(), seg=10, n=1); ball((0, m, z + high + 0.02), 0.045, bronze_()); g = np.random.default_rng(s.seed)
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); bale(s.x1 - 0.28, y - 0.19, z, 0.15, f); cheese(0.08, y - 0.20, z + 0.05, 0.12)


# ---------------------------------------------------------------- what grows

def larch(x, y, high, seed, greens=LARCH, bend=0.34, snow=0.0):
    """A larch that has listened to one wind all its life: the trunk leans away, and so do all its boughs."""
    rnd = np.random.default_rng(seed); m = paint(0x6a5642, kind="leather", grain=0.9); t = np.linspace(0, 1, 14); stem = lambda a: np.array((x + bend * high * 0.40 * a ** 1.9, y + 0.02 * math.sin(4 * a), high * (a - 0.06 * a ** 3))); tube([V(stem(a)) - V((0, 0, 0.02)) for a in t], [high * 0.024 * (1 - 0.86 * a) + 0.004 for a in t], m, seg=12, n=2); [tube([V(stem(0.03)), V(stem(0.0)) + V((0.13 * math.cos(q), 0.13 * math.sin(q), 0.0))], [0.032, 0.010], m, seg=8, n=2) for q in (0.4, 2.2, 3.6, 5.0)]; P, N = [], []
    for i in range(30):
        a = 0.24 + 0.74 * i / 29; q = rnd.normal(0, 1.05) if i % 4 else rnd.uniform(0, 6.283); long = high * 0.25 * (1.05 - a) ** 0.65 * rnd.uniform(0.7, 1.15) * (1.0 if math.cos(q) > 0 else 0.45); d = np.array((math.cos(q), math.sin(q), 0)); root = stem(a); e = root + d * long + (0.05, 0, long * 0.10); mid = (root + e) / 2 + (0, 0, long * 0.14); tube([V(root), V(mid), V(e)], [0.013 * (1.2 - a), 0.010 * (1.2 - a), 0.003], m, seg=6, n=2); k = int(230 * long / 0.35) + 40; u = rnd.uniform(0.18, 1.04, k)[:, None]; L = root * (1 - u) ** 2 + 2 * u * (1 - u) * (2 * mid - (root + e) / 2) + e * u * u; wide = long * 0.24 * np.sin(math.pi * np.clip(0.15 + 0.80 * u, 0, 1)); off = rnd.normal(size=(k, 3)) * np.concatenate([wide, wide, 0.030 + 0 * wide], 1); P.append(L + off); N.append(np.tile((0.1, -0.15, 0.95), (k, 1)))
    leafy(np.concatenate(P), np.concatenate(N), 0.021, greens, seed, wild=0.7)


def cushion(x, y, r, seed, hexes=(0x4a5a34, 0x5c6c40, 0x6f7d50)): bush(x, y, r, seed, hexes)
def forest(): woods(((larch, -0.46, 0.56, 2.70), (larch, 0.18, 0.92, 3.05), (larch, 0.30, -0.24, 2.20)), 143, ((-0.60, -0.40, 0.12),), (), ALPINE)
def forest_2(): look = dict(greens=(0x2f4034, 0x4a5e48, 0x687a5c)); woods(((pine, -0.44, 0.50, 2.85, look), (pine, 0.10, 0.95, 3.20, look), (larch, 0.42, 0.20, 2.35), (pine, -0.10, -0.32, 1.85, look)), 144, ((0.58, -0.48, 0.12),), (), ALPINE); snow_on([ball((x, y, 0.0), (r, r * 1.2, 0.045), frost()) for x, y, r in ((-0.50, -0.42, 0.17), (0.35, -0.10, 0.13))], 0.02)
def forest_3(): woods(((larch, -0.52, 0.70, 2.90, dict(greens=(0x5a5c2a, 0x847a34, 0xa08c42))), (larch, 0.16, 0.36, 2.50)), 145, (), (), ALPINE); stones_ = [boulder((x, y, z), s, i, paint(ROCK_[i], kind="ashlar", grain=0.25), 1.0) for i, (x, y, z, s) in enumerate(((0.50, -0.30, 0.10, (0.24, 0.26, 0.30)), (-0.10, -0.42, 0.07, (0.18, 0.18, 0.20))))]; snow_on(stones_, 0.045)
def barley(front=False): wheat(front, (0x7f7a48, 0x8f8852, 0x6e6b40), 0.70, 3000, 69, ears=(0x9a8f58, 0xa69a62, 0x877c4a), big=1.35)
def juniper(sides): hedge(sides, (0x34463a, 0x4c6050, 0x6a7c68), (0x8f979b, 0.040))
def white_wall(sides): wall(sides, ((0x83847e, 0x8e8e87, 0x787973, 0x96958d, 0x808179), (0x95948b, 0x9e9c93, 0x8a897f), (0x5f6568, 0x686e71, 0x565c5f)))


def rail_arm(axis, way, reach):
    """A balustrade of white stone, with small round posts, and the snow nobody has wiped off it."""
    L = reach or LENGTH[axis] / 2; put = lambda u, v, z, size, mat, b=0.0: box(size if axis == 0 else (size[1], size[0], size[2]), along(axis, u * way, v, z), mat, b); put(L / 2, 0, 0.06, (L + 0.004, 0.27, 0.16), paint(ROCK_[0], kind="ashlar", grain=0.2)); put(L / 2, 0, 0.165, (L + 0.004, 0.22, 0.05), marble(1)); put(L / 2, 0, 0.475, (L + 0.004, 0.25, 0.075), marble(1)); put(L / 2, 0.02, 0.518, (L + 0.004, 0.17, 0.026), frost(1)); n = 5 if axis == 0 else 8; step = LENGTH[axis] / 2 / n
    for i in range(n):
        u = (i + 0.5) * step
        if u + 0.05 < L or not reach: lathe([(0.045, 0.18), (0.030, 0.21), (0.052, 0.29), (0.030, 0.38), (0.045, 0.44)], marble(3), 16, tuple(along(axis, u * way, 0, 0)), raw=True)
    put(L / 2, 0.03, 0.31, (L + 0.004, 0.03, 0.27), paint(0x4a4f50)); grass_line(axis, 0, (L + 0.03) * way, 0.15, 110, 490 + 2 * axis + way)


def rail_middle(sides):
    if not straight(sides) or not sides:
        for x in ((-0.44, 0.44) if not sides else (0,)): box((0.28, 0.28, 0.54), (x, 0, 0.26), marble(1), 0.018); box((0.34, 0.34, 0.07), (x, 0, 0.555), marble(3), 0.016); ball((x, 0, 0.60), (0.13, 0.13, 0.055), frost(0)); horns(x, -0.15, 0.20, 0.19, bronze_())


# ---------------------------------------------------------------- what lies about

def snowy_rocks(): rocks_group((*ROCK_[:2], 0x858886), 97, rock=slate, at=((-0.18, 0.16, 0.40, (0.50, 0.38, 0.92)), (0.42, 0.10, 0.20, (0.32, 0.30, 0.42)), (0.08, -0.28, 0.06, (0.34, 0.20, 0.16)), (-0.62, -0.18, 0.04, (0.18, 0.18, 0.12)))); snow_on(rocks_in(), 0.055)
def crystal(x, y, z, r, high, lean, seed, k=0):
    """One crystal, cloudy and cracked: six sides of six widths, a point that sits askew, and now and then no point."""
    g = np.random.default_rng(seed + round(900 * high)); n, m = 96, 40; q, t = np.meshgrid(np.linspace(0, 6.283, n, endpoint=False), np.linspace(0, 1, m) ** 0.9); a = np.arange(6) * 1.0472 + seed + g.uniform(-0.16, 0.16, 6); reach = g.uniform(0.72, 1.0, 6); start = g.uniform(0.55, 0.86, 6)
    c = np.cos(q[..., None] - a); far = np.where(c > 0.12, reach * (1 - np.clip((t[..., None] - start) / (1.02 - start), 0, 1)) / np.maximum(c, 0.12), 9); R_ = far.min(-1) * (1 - 0.10 * t) * (1 - 0.035 * np.clip(np.sin(60 * t * high + 3 * far.argmin(-1)), 0, 1)); X, Y, Z = R_ * r * np.cos(q), R_ * r * np.sin(q), t * high
    if g.random() < 0.35: Z = np.minimum(Z, high * 0.74 + 0.55 * X + 0.25 * Y + 0.03 * r * np.sin(40 * X / r))  # snapped
    w = lambda f, s_: np.sin(f * X / r + 1.7 * np.sin(f * Z / r * 0.6 + s_) + s_) + np.sin(f * 0.8 * Z / r + 1.3 * np.sin(f * Y / r + s_)); crack = np.exp(-(w(2.1, seed) / 0.10) ** 2) + 0.7 * np.exp(-(w(4.3, seed + 2) / 0.12) ** 2); milk = np.clip(0.5 + 0.35 * w(1.3, seed + 4), 0, 1); face_ = np.array(g.uniform(0.70, 1.15, 6))[far.argmin(-1)]
    C = blend(blend(hue(DARK_ROCK[2]), hue(ICE[k % 3]), np.clip(Z / high * 2.4 - 0.15 + 0.25 * w(3, 1), 0, 1)), hue(0x7c8c8c), 0.35 * milk * np.clip(Z / high * 2, 0, 1)) * face_[..., None]; C = blend(C, hue(0x98a5a4), 0.55 * np.clip(crack, 0, 1) * np.clip(Z / high * 3, 0, 1)); i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); return aim(solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i, j, j + n, i + n], 1), tint_paint(0.30), tint=np.clip(C, 0.003, 1).reshape(-1, 3)), (x, y, z), lean)


def mother_rock(stones_): return [split_stone((x, y, h * 0.42), (r, r * 1.1, h), 11 * i + 3, paint(DARK_ROCK[i % 3], kind="ashlar", grain=0.3)) for i, (x, y, r, h) in enumerate(stones_)]


def crystals(seed=88):
    """Dark rock that split, and what had been growing inside it."""
    o = mother_rock(((-0.06, 0.34, 0.42, 0.34), (0.38, 0.14, 0.30, 0.24), (-0.46, 0.04, 0.27, 0.22), (0.06, -0.22, 0.30, 0.13))); [crystal(x, y, z, r, h, (a, b, 1), i, i) for i, (x, y, z, r, h, a, b) in enumerate(((0.0, 0.12, 0.05, 0.19, 1.30, -0.05, -0.04), (0.24, 0.04, 0.05, 0.14, 0.98, 0.32, -0.10), (-0.25, 0.04, 0.05, 0.15, 0.86, -0.38, -0.10), (0.12, -0.08, 0.06, 0.09, 0.46, 0.22, -0.45), (-0.12, -0.08, 0.06, 0.08, 0.42, -0.30, -0.5), (0.46, -0.02, 0.05, 0.07, 0.40, 0.7, -0.25), (-0.46, 0.0, 0.10, 0.06, 0.32, -0.7, -0.4), (0.14, 0.30, 0.10, 0.10, 1.05, 0.20, 0.05)))]
    snow_on(o, 0.04, 0.72); grass_round(((-0.4, 0.0, 0.25), (0.4, -0.05, 0.25), (0, -0.2, 0.25)), seed)


def cairn(seed=89):
    """Stones that travellers pile up, one for each time they were wrong about the way."""
    g = random.Random(seed); o = [boulder((g.uniform(-0.03, 0.03) * (7 - i), 0.18 + g.uniform(-0.02, 0.02) * (7 - i), 0.12 + 0.165 * i), ((0.46 - 0.052 * i), (0.40 - 0.045 * i), 0.13), i, paint((*ROCK_, *MARBLE)[(i * 3) % 7], kind="ashlar", grain=0.25), 1.0) for i in range(7)]; snow_on(o, 0.03, 0.8); m = larchwood(1); beam((0.02, 0.24, 1.0), (0.06, 0.24, 1.85), 0.036, m); [place(plate([(-0.10, 0), (0.10, 0), (0.08, -0.17), (0.0, -0.13), (-0.08, -0.17)], 0.008, paint(WOOL_[(0, 1, 2)[i]], kind="leather"), 0), (0.055 + 0.24 * (i - 1), 0.20, 1.60 - 0.05 * abs(i - 1)), (0, 6 * (i - 1), 0)) for i in range(3)]; tube([V((-0.42, 0.22, 1.50)), V((0.05, 0.21, 1.62)), V((0.52, 0.22, 1.50))], [0.007] * 3, paint(0x6a5638), seg=6); horns(0.0, 0.0, 0.98, 0.30, paint(0x6f6656, kind="bone")); [boulder((x, y, 0.05), (r, r, r * 0.7), i, paint(ROCK_[i % 3], kind="ashlar"), 1.0) for i, (x, y, r) in enumerate(((-0.52, 0.0, 0.13), (0.50, -0.05, 0.15), (0.20, -0.24, 0.10)))]; grass_round(((0, 0.0, 0.4), (-0.52, 0, 0.13), (0.5, -0.05, 0.15)), seed)


def wool(seed=1): bale(-0.42, 0.14, 0, 0.25, 0); bale(0.10, 0.18, 0, 0.27, 1); bale(0.56, 0.06, 0, 0.20, 2); bale(-0.16, 0.12, 0.36, 0.20, 0); grass_round(((-0.42, 0.06, 0.24), (0.1, 0.1, 0.26), (0.56, 0.0, 0.2)), 111)
def cheeses(seed=2): box((0.80, 0.34, 0.05), (-0.12, 0.16, 0.13), larchwood(1), 0.01); [box((0.05, 0.32, 0.12), (x, 0.16, 0.06), larchwood(0), 0.01) for x in (-0.44, 0.20)]; [cheese(x, 0.16, z, r, i) for i, (x, z, r) in enumerate(((-0.32, 0.22, 0.17), (0.06, 0.22, 0.17), (-0.32, 0.345, 0.16), (0.06, 0.345, 0.155), (-0.13, 0.47, 0.17), (-0.13, 0.595, 0.15)))]; cheese(0.52, -0.02, 0, 0.21, 1); aim(bpy.context.scene.objects[-1], (0.52, -0.04, 0.20), (0.35, -0.9, 0.25)); lathe([(0.10, 0), (0.13, 0.10), (0.13, 0.26), (0.07, 0.34), (0.09, 0.40), (0, 0.38)], bronze_(), 28, (-0.60, -0.14, 0), raw=True); lathe([(0.08, 0), (0.105, 0.08), (0.105, 0.20), (0.055, 0.27), (0.07, 0.31), (0, 0.30)], bronze_(), 28, (0.30, -0.24, 0), raw=True); grass_round(((-0.12, 0.05, 0.4), (0.52, -0.05, 0.2), (-0.6, -0.16, 0.14), (0.3, -0.26, 0.12)), 112)
def climbing(seed=3):
    """Everything for the way up: skis, ropes, poles, and a horn to say that one has arrived."""
    wood = larchwood(1); [place(plate([(-0.042, 0), (0.042, 0), (0.042, 1.02), (0.0, 1.14), (-0.042, 1.02)], 0.018, larchwood(i), 0.005, 0.0), (x, 0.26, 0.0), (-11, t, 0)) for i, (x, t) in enumerate(((-0.52, 5), (-0.40, -3), (-0.27, 7), (-0.16, -5)))]; beam((-0.70, 0.40, 0.74), (0.05, 0.40, 0.74), 0.05, wood); [beam((x, 0.40, 0), (x, 0.40, 0.76), 0.05, wood) for x in (-0.68, 0.03)]; box((0.44, 0.30, 0.24), (0.42, 0.14, 0.12), wood, 0.014); [tube([V((0.42 + r * math.cos(q), 0.14 + 0.8 * r * math.sin(q), 0.27 + 0.030 * j)) for q in np.linspace(0, 6.283, 30)], [0.020] * 30, paint(0x7a6a48, kind="leather", grain=0.7), seg=8, n=1) for j, r in enumerate((0.15, 0.155, 0.145, 0.15))]; t = np.linspace(0, 1, 18); tube([V((0.10 + 0.42 * a, -0.24 - 0.06 * math.sin(3 * a), 0.05 + 0.16 * a * a)) for a in t], [0.012 + 0.055 * a ** 2 for a in t], paint(0x857a62, kind="bone", rough=0.5), seg=16, n=1, round_ends=False); bale(-0.40, -0.12, 0, 0.13, 2); grass_round(((-0.35, 0.2, 0.36), (0.42, 0.05, 0.25), (0.3, -0.24, 0.24), (-0.4, -0.16, 0.13)), 113)


def edelweiss(seed=1): cluster(120, 0.7, 0.8, seed, ALPINE, 0.06); g = random.Random(seed); [([ball((x + 0.020 * math.cos(q), y + 0.028 * math.sin(q), 0.062), (0.015, 0.020, 0.006), paint(0x9a9a8c)) for q in np.arange(6) * 1.047], ball((x, y, 0.068), 0.011, paint(0x8a7a3a))) for x, y in ((g.uniform(-0.2, 0.2), g.uniform(-0.25, 0.25)) for _ in range(9))]
def snow_patch(seed=2, a=0.34, b=0.40, birds=True): mesh_disc(0.0, 0.0, a, b, 0.045, seed); birds and [ball((x + e * 0.018, y, 0.050), (0.014, 0.030, 0.012), paint(0x59666f)) for x, y in ((-0.14, -0.18), (-0.05, -0.02), (0.02, 0.12), (0.12, 0.26)) for e in (-1, 1)]; cluster(70, 0.9, 1.0, seed, ALPINE, 0.07)
def mesh_disc(x, y, a, b, high, seed):
    """A drift of old snow, thin and torn at its rim."""
    n, m = 110, 26; q, t = np.meshgrid(np.linspace(0, 6.283, n, endpoint=False), np.linspace(0.001, 1, m)); e = 1 + 0.16 * np.sin(2 * q + seed) + 0.12 * np.sin(3 * q + 2 * seed) + 0.07 * np.sin(7 * q + seed) + 0.05 * np.sin(17 * q + 3 * seed); X, Y = np.cos(q) * a * e * t, np.sin(q) * b * e * t; k = np.clip(1.15 - t ** 2 + 0.22 * np.sin(14 * X + seed) * np.sin(10 * Y) * t + 0.14 * np.sin(33 * X - 21 * Y) * t - 0.14, 0, 1); i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); return solid(np.stack([x + X, y + Y, high * k * (1 + 0.15 * np.sin(9 * X + 13 * Y)) - 0.004 + 0.012 * (k > 0)], -1).reshape(-1, 3), np.stack([i, j, j + n, i + n], 1)[(k.ravel()[np.stack([i, j, j + n, i + n], 1)] > 0.02).all(1)], tint_paint(0.9), tint=drifted(k, X, Y, seed).reshape(-1, 3))
def bell(seed=3): cluster(90, 0.6, 0.7, seed, ALPINE, 0.07); aim(lathe([(0.03, 0.12), (0.055, 0.11), (0.065, 0.05), (0.082, 0.0), (0.072, 0.0), (0.0, 0.06)], bronze_(), 28, raw=True), (-0.02, 0.0, 0.07), (0.8, -0.2, 0.45)); tube([V((0.08, 0.0, 0.12)), V((0.20, 0.08, 0.03)), V((0.14, 0.20, 0.02)), V((-0.02, 0.16, 0.03))], [(0.022, 0.006)] * 4, paint(0x5a4030, kind="leather"), seg=8)
def horn(seed=4): cluster(90, 0.6, 0.7, seed, ALPINE, 0.07); t = np.linspace(0, 1, 26); tube([V((-0.18 + 0.34 * a, 0.10 * math.sin(3.4 * a) - 0.03, 0.035)) for a in t], [0.040 * (1 - 0.88 * a) * (1.10 if i % 2 else 0.94) + 0.003 for i, a in enumerate(t)], paint(0x6f6656, kind="bone", rough=0.7), seg=12, n=1)
def small_crystal(seed=5): cluster(80, 0.6, 0.7, seed, ALPINE, 0.07); [crystal(x, y, -0.01, r, h, (a, b, 1), i, i) for i, (x, y, r, h, a, b) in enumerate(((0, 0.02, 0.035, 0.21, 0.05, 0), (0.07, 0.0, 0.026, 0.14, 0.4, -0.1), (-0.07, 0.01, 0.028, 0.15, -0.45, 0), (0.0, -0.07, 0.02, 0.10, 0.05, -0.5)))]


# ---------------------------------------------------------------- big things

def broken_arch(seed=111):
    """A gate from when there was a road here. It leads to exactly the same place as before."""
    p = plot(2, 2); y = p.mid + 0.35; patch(2.8, 4.6, (0x4b4e34, 0x5f6260, 0x3c402b), seed, 4200, 0.05, shape=lambda u, v: (u, v + p.mid)); [stonework(MARBLE, seed + k, k * 0.86 - 0.28, k * 0.86 + 0.28, y, -0.02, 1.30 if k < 0 else 1.22, 0.50, 0.165, 0.32) for k in (-1, 1)]; [box((0.70, 0.62, 0.11), (k * 0.86, y, h), marble(3), 0.02) for k, h in ((-1, 1.32), (1, 1.24), (-1, 0.05), (1, 0.05))]; n = 13
    for i in range(n):
        q = math.pi * (1 - (i + 0.5) / n)
        if 6 < i < 10: continue
        place(box((0.24, 0.46, 0.30), (0, 0, 0), marble(i), 0.02), (0.72 * math.cos(q), y, 1.36 + 0.60 * math.sin(q)), (0, 90 - math.degrees(q), 0))
    horns(-0.86, y - 0.30, 0.72, 0.42, bronze_(1)); horns(0.86, y - 0.30, 0.66, 0.42, bronze_(1)); g = random.Random(seed); o = [place(box((0.34, 0.28, 0.24), (0, 0, 0), marble(i), 0.02), (x, p.y0 + v, 0.11), (g.uniform(-20, 20), g.uniform(-16, 16), t)) for i, (x, v, t) in enumerate(((0.35, 0.95, 30), (0.72, 0.60, -25), (0.05, 0.55, 70), (-0.55, 0.75, 12)))]; o += [boulder((x, p.y0 + v, 0.08), (r, r * 1.2, r), i, paint(ROCK_[i % 3], kind="ashlar", grain=0.25), 1.0) for i, (x, v, r) in enumerate(((-1.10, 1.0, 0.26), (1.12, 1.30, 0.28), (-1.05, 3.9, 0.30), (1.0, 4.0, 0.34)))]; snow_on(o, 0.045); [mesh_disc(x, y + d, a, b, 0.06, i) for i, (x, d, a, b) in enumerate(((-0.10, 1.10, 0.80, 0.55), (-0.30, -0.95, 0.50, 0.42)))]; [place(mesh_disc(0, 0, 0.30, 0.26, 0.07, k + 3), (k * 0.86, y, h)) for k, h in ((-1, 1.375), (1, 1.295))]; larch(-0.95, p.y1 - 0.55, 2.2, 5); ring_grass(p, seed, 90)


def crystal_crag(seed=112):
    """The mountain's own treasure. Dwarves are shown round on request, and searched afterwards."""
    p = plot(3, 2); patch(4.3, 4.6, (0x4b4e34, 0x5f6260, 0x6f7272), seed, 5200, 0.05, shape=lambda u, v: (u, v + p.mid)); C = ((-0.10, 0.55, 0.40, 2.15, -0.05, 0.04), (0.48, 0.45, 0.30, 1.70, 0.24, 0.0), (-0.68, 0.40, 0.33, 1.55, -0.30, 0.0), (0.98, 0.15, 0.24, 1.20, 0.50, -0.05), (-1.18, 0.10, 0.24, 1.05, -0.55, -0.05), (0.20, -0.25, 0.22, 1.05, 0.12, -0.25), (-0.42, -0.30, 0.20, 0.86, -0.24, -0.30), (0.75, -0.50, 0.15, 0.66, 0.45, -0.35), (-0.95, -0.60, 0.13, 0.55, -0.5, -0.4), (0.10, -0.85, 0.12, 0.48, 0.0, -0.6)); [crystal(x, p.mid + y, 0.10, r * 0.82, h, (a, b, 1), i, i) for i, (x, y, r, h, a, b) in enumerate(C)]; mother_rock([(x, p.mid + v, r, h) for x, v, r, h in ((-0.15, 0.75, 0.62, 0.95), (0.62, 0.62, 0.52, 0.70), (-0.85, 0.45, 0.48, 0.62), (0.30, -0.10, 0.46, 0.42), (-0.50, -0.25, 0.46, 0.40), (0.95, -0.35, 0.36, 0.32), (-1.10, -0.55, 0.34, 0.28), (0.10, -0.80, 0.36, 0.22))])
    o = [split_stone((x, p.mid + v, h * 0.40), (r, r * 1.2, h), seed + i, paint(DARK_ROCK[i % 3], kind="ashlar", grain=0.3)) for i, (x, v, r, h) in enumerate(((-1.55, 0.75, 0.46, 0.72), (1.55, 0.60, 0.48, 0.66), (-1.62, -0.55, 0.36, 0.38), (1.50, -0.60, 0.42, 0.44), (0.55, 1.35, 0.60, 0.80), (-0.65, 1.40, 0.62, 0.74), (0.40, -0.75, 0.30, 0.30), (-0.45, -0.95, 0.30, 0.28), (1.0, -1.25, 0.26, 0.24), (-1.15, -1.20, 0.28, 0.26)))]; snow_on(o, 0.06); g = random.Random(seed); [crystal(g.uniform(-1.7, 1.7), p.y0 + g.uniform(0.25, 0.8), 0.0, g.uniform(0.03, 0.06), g.uniform(0.10, 0.24), (g.uniform(-0.8, 0.8), g.uniform(-0.8, 0.2), 1), i, i) for i in range(16)]; ring_grass(p, seed, 100)


def frozen_fall(seed=113):
    """A waterfall that stopped in the middle of a sentence."""
    p = plot(3, 3); patch(4.3, 7.0, (0x4b4e34, 0x5f6260, 0x3c402b), seed, 6500, 0.05, shape=lambda u, v: (u, v + p.mid)); g = random.Random(seed); m = p.mid
    wall_ = [(-1.55, 2.3, 0.62, 1.70), (-0.85, 2.6, 0.70, 2.15), (0.0, 2.75, 0.75, 2.30), (0.85, 2.6, 0.70, 2.10), (1.55, 2.3, 0.60, 1.60), (-1.70, 1.1, 0.46, 1.05), (1.70, 1.0, 0.46, 0.95), (-1.62, 0.0, 0.40, 0.62), (1.62, -0.1, 0.42, 0.55), (-1.55, -1.1, 0.34, 0.40), (1.55, -1.2, 0.36, 0.38), (-1.0, -1.9, 0.32, 0.30), (1.0, -2.0, 0.32, 0.30)]; o = [boulder((x, m + v, h * 0.35), (r, r * 1.3, h * 0.75), seed + i, paint(ROCK_[i % 3], kind="ashlar", grain=0.25), 1.0) for i, (x, v, r, h) in enumerate(wall_)]; snow_on(o, 0.07)
    deep, light = (0x07141a, 0x14303a), 0x7f979b; pond(0, m - 0.2, 1.45, 1.95, seed, deep, light, foam=((0.05, m + 1.28, 0.62), (-0.5, m + 1.2, 0.34)))
    stream([(0.05, m + 2.55, 2.02, 0.40), (0.05, m + 1.98, 1.92, 0.44), (0.02, m + 1.72, 1.30, 0.46), (0.06, m + 1.58, 0.70, 0.50), (0.05, m + 1.42, 0.05, 0.58)], seed, deep, light, 0.62); stream([(-0.55, m + 2.35, 1.62, 0.12), (-0.60, m + 1.92, 1.50, 0.15), (-0.62, m + 1.70, 0.80, 0.16), (-0.60, m + 1.50, 0.05, 0.20)], seed + 1, deep, light, 0.5)
    for i in range(64):  # where it froze: thick at the lip, broken off below at every length
        side = -1 if i % 2 else 1; x = side * g.uniform(0.40, 0.98) if i % 5 else g.uniform(-0.45, 0.5); top = 1.98 - 0.42 * abs(x) + g.uniform(-0.16, 0.08); long = top * (g.uniform(0.25, 0.92) if i % 5 else g.uniform(0.10, 0.28)); r = g.uniform(0.022, 0.070) * (0.5 + 0.5 * long / top); far = 1.62 + 0.30 * abs(x) + g.uniform(-0.06, 0.10); s_ = np.linspace(0, 1, 9); bump = [r * (1 - 0.85 * a ** 1.6) * g.uniform(0.80, 1.22) for a in s_]; tube([V((x + 0.012 * math.sin(7 * a + i), m + far + 0.10 * (1 - a) + 0.30 * (a == 0), top - long * a)) for a in s_], bump, paint((*ICE, 0x7d8e90, 0x263d47)[i % 5], rough=0.22), seg=9, n=1)
    snow_on([boulder((x, m + v, h * 0.3), (r, r, h), 40 + i, paint((*ICE[1:], 0x7d8e90)[i % 3], kind="ashlar", grain=0.35, rough=0.4), 1.0, rough=0.3) for i, (x, v, r, h) in enumerate(((-0.92, 1.45, 0.24, 0.34), (0.85, 1.42, 0.26, 0.38), (1.12, 1.12, 0.17, 0.18), (-1.15, 1.08, 0.16, 0.16), (0.60, 1.20, 0.13, 0.14), (-0.70, 1.14, 0.11, 0.10)))], 0.035)
    for i in range(15): a = g.choice((g.uniform(2.3, 4.2), g.uniform(-1.0, 0.8))); d = g.uniform(0.72, 0.95); r = g.uniform(0.09, 0.34); place(plate([(r * g.uniform(0.7, 1.1) * math.cos(b), r * g.uniform(0.7, 1.1) * math.sin(b)) for b in np.arange(5) * 1.2566 + np.array([g.uniform(-0.4, 0.4) for _ in range(5)])], 0.030, paint((0x4b6872, 0x66797c, 0x7a888a)[i % 3], rough=0.35), 0.006), (1.42 * d * math.cos(a), m - 0.2 + 1.9 * d * math.sin(a), 0.045), (90 + g.uniform(-3, 3), 0, g.uniform(0, 360)))
    [mesh_disc(x, m + v, a, b, 0.07, i) for i, (x, v, a, b) in enumerate(((-1.10, -1.55, 0.42, 0.45), (1.30, 0.55, 0.30, 0.45), (0.45, -2.35, 0.50, 0.28)))]; larch(-1.40, p.y1 - 0.30, 2.1, 7); ring_grass(p, seed, 90)


def sledge(seed=114):
    """The winter sledge, loaded for the summer. Someone has to be early."""
    m = larchwood(1); [tube([V((-1.15, k * 0.30, 0.035)), V((0.70, k * 0.30, 0.035)), V((1.05, k * 0.30, 0.12)), V((1.22, k * 0.30, 0.34)), V((1.10, k * 0.30, 0.48))], [0.034] * 5, m, seg=10) for k in (-1, 1)]; [box((0.05, 0.05, 0.22), (x, k * 0.30, 0.15), larchwood(0), 0.008) for x in (-0.95, -0.35, 0.25, 0.75) for k in (-1, 1)]; wooden([(-0.12, -0.27 + 0.135 * i, 0.275) for i in range(5)], (1.95, 0.125, 0.035), WOOD_, turn=0.4, seed=1); bale(-0.75, 0.02, 0.29, 0.25, 0); bale(-0.22, 0.05, 0.29, 0.24, 1); [cheese(0.28, 0.04, 0.35 + 0.115 * i, 0.17 - 0.01 * i, i) for i in range(3)]; box((0.32, 0.36, 0.24), (0.66, 0.0, 0.41), larchwood(2), 0.014); horns(1.12, 0.0, 0.42, 0.24, bronze_()); [tube([V((-0.95 + 0.9 * i, -0.30, 0.28)), V((-0.72 + 0.6 * i, -0.06, 0.80)), V((-0.60 + 0.5 * i, 0.32, 0.28))], [0.012] * 3, paint(0x7a6a48), seg=6) for i in (0, 1)]; [place(plate([(-0.040, 0), (0.040, 0), (0.040, 0.95), (0.0, 1.06), (-0.040, 0.95)], 0.016, larchwood(i), 0.004), (-0.55 + 0.14 * i, -0.62 + 0.03 * i, 0.02), (90, 0, 78 + 6 * i)) for i in (0, 1)]; bale(1.10, -0.56, 0, 0.17, 2); mesh_disc(-0.95, -0.55, 0.24, 0.22, 0.04, 3); grass_round(((-0.9, -0.32, 0.12), (0.2, -0.32, 0.14), (1.10, -0.6, 0.17)), seed)


def slate_edge(i, x, y, turn, g, p): place(box((g.uniform(0.24, 0.34), 0.07, g.uniform(0.30, 0.46)), (0, 0, 0), paint(DARK_ROCK[i % 3], kind="ashlar", grain=0.35), 0.012), (x, y, 0.13), (g.uniform(4, 16), g.uniform(-7, 7), turn + g.uniform(-9, 9)))  # slates on edge: they keep the goats' snow off the path
KNOLL = dict(edge=slate_edge, step=0.27, rock=slate, turf=(0x71715a, 0x878669, 0x9b987d, 0xaca893), soil_=(0x57534a, 0x6d695e), stone=ROCK_)
def pile(W, H, high, seed, peaks): p = massif(W, H, high, seed, (*ROCK_, 0x858886), slate, moss=None); snow_on(rocks_in(), 0.07); return p
GOLDEN = dict(greens=(0x4a5228, 0x6c6e32, 0x8c8442), bark=0x6a5642, ground=(0x3f3a24, 0x504a2d, 0x5a5636, 0x6a6238))
BIG = {"rocks-2x1": lambda: pile(2, 1, 1.0, 131, ((0.35, 0.2, 1.0), (-0.5, 0.1, 0.8))), "rocks-2x2": lambda: pile(2, 2, 1.6, 133, ((-0.15, 0.35, 1.0), (0.55, 0.05, 0.72))), "rocks-2x2b": broken_arch, "rocks-3x2": lambda: pile(3, 2, 1.75, 135, ((-0.30, 0.30, 1.0), (0.55, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": crystal_crag, "rocks-3x3": lambda: pile(3, 3, 2.1, 138, ((0.10, 0.35, 1.0), (-0.60, 0.05, 0.62), (0.60, -0.25, 0.55))), "rocks-3x3b": frozen_fall,
       **trees_of("great-tree", 2, 2, seed=104, **GOLDEN), **trees_of("great-tree", 3, 3, seed=109, **GOLDEN), **hills(131, **KNOLL), "crates-2x1": sledge}
GROUNDS = {"plain": alp, "road": marble_way, "water": meltwater, "ford": floes, "marsh": wet_snow, "forest": needles, "hill": heights}
THINGS = {**set_of_houses(Hall, SpireTower), **set_of_houses(HerdHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": snowy_rocks, "rocks-2": crystals, "rocks-3": cairn, "crates": wool, "crates-2": cheeses, "crates-3": climbing, "trench": lambda: trench(earth=(0x3a3832, 0x4d4a42, 0x5e5b51), wood=(0x4d3826, 0x57412c, 0x432f20)), "trench-front": lambda: trench(True, earth=(0x3a3832, 0x4d4a42, 0x5e5b51), wood=(0x4d3826, 0x57412c, 0x432f20)), "crops": barley, "crops-front": lambda: barley(True), "rubble": lambda: rubble(0x8a8a84, 0x5f4c36, SLATE),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", white_wall), ("low-wall", lambda n: pieces(n, rail_arm, rail_middle)), ("hedge", juniper)) for n in range(16)},
          "detail-1": edelweiss, "detail-2": snow_patch, "detail-3": bell, "detail-4": horn, "detail-5": small_crystal, "detail-6": lambda: flowers((0x4a5c86, 0x5a6c96), 97, 26, 0.09, 0.022), "detail-7": lambda: snow_patch(5, 0.50, 0.46, False), "detail-8": lambda: snow_patch(11, 0.42, 0.66, False)}
