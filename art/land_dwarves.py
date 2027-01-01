"""The land of the dwarves: grey rock under thin grass and frost, squat halls of hewn stone with heavy lintels, pines, mushroom beds, and ore on rails."""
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
from big import massif, plot, broad_hill, hills, great_tree, trees_of, ring_grass, moss_on, mound

THIN = (0x4a5838, 0x5a6844, 0x6e7955)  # their grass
GRANITE = (0x6f6e6a, 0x7b7a74, 0x646360, 0x868378, 0x73706c)
PALE, SLATES, COPPER, OAKEN = (0x8d897d, 0x979287, 0x827f75), (0x4b4d4e, 0x55575a, 0x424446, 0x5e5f5e, 0x4f4d49), (0x43584f, 0x4d6358, 0x3a4c44, 0x586a5e), (0x4d3826, 0x57412c, 0x432f20)
RUNES = [[((-0.35, -1), (-0.35, 1)), ((-0.35, 1), (0.45, 0.45)), ((-0.35, 0.25), (0.45, -0.3))], [((0, -1), (0, 1)), ((0, 1), (-0.5, 0.45)), ((0, 1), (0.5, 0.45))], [((-0.45, -1), (-0.45, 1)), ((0.45, -1), (0.45, 1)), ((-0.45, 0.4), (0.45, -0.4))], [((-0.4, -1), (-0.4, 1)), ((-0.4, 1), (0.4, 0.55)), ((0.4, 0.55), (-0.4, 0.05)), ((-0.4, 0.05), (0.45, -1))], [((0, -1), (0, 1)), ((-0.5, 0.2), (0.5, -0.2))], [((-0.45, -1), (0.45, 1)), ((-0.45, 1), (0.45, -1))]]


def tone(at, seed, most=0.08):
    """A little lighter or darker from plate to plate."""
    return np.random.default_rng(seed).uniform(1 - most, 1 + most, at.max() + 1)[at][..., None]


def grown(seed, big, most, low=0.0): return np.clip(most * (waves(seed, big) - low), 0, 1)
def colour(a, b, k): return blend(np.tile(hue(a), (GRID, GRID, 1)), hue(b), k)


def bald_rock():
    """Rock in worn plates, thin grass wherever a little earth holds, and frost that never quite goes."""
    at, edge = cells(64, 101, 0.06); seam = np.exp(-(edge / 0.035) ** 2); bare = np.clip(0.36 + 0.42 * waves(103, 1.0) + 0.16 * waves(110, 0.25), 0, 0.9); h = 0.014 * waves(102, 0.7) - 0.020 * seam * bare
    C = blend(colour(0x3a3e2b, 0x4a4c36, 0.5 + 0.4 * waves(105, 0.4)), colour(0x4d4f46, 0x5a5c51, 0.5 + 0.4 * waves(106, 0.25)) * tone(at, 7), bare * (1 - 0.55 * seam)); C = blend(C, hue(0x8e9591), 0.30 * grown(104, 0.7, 0.7, 0.8)); land(h, C, tint_paint(0.95))
    lawn(84000, 107, THIN, np.clip(1.05 - 1.12 * bare + 0.55 * seam, 0, 1), 0.075, height=h); lawn(2600, 108, (0x8c948a, 0x7d877c), grown(104, 0.7, 0.9, 0.7), 0.060, height=h); stones(420, 109, 0.017, GRANITE[:3], np.clip(bare, 0, 1), height=h)


def paving():
    """Hewn slabs, laid to last, a rune cut into a few."""
    at, edge = slabs(14, 0.44, 111); seam = np.exp(-(edge / 0.016) ** 2); wear = waves(112, 0.5); h = 0.004 * wear - 0.016 * seam; C = colour(0x56544c, 0x656258, 0.5 + 0.35 * wear) * tone(at, 3, 0.11); rnd = np.random.default_rng(5); g = (np.arange(GRID) + 0.5) * MANY / GRID; X, Y = np.meshgrid(g, g); cut = np.zeros((GRID, GRID))
    for i in rnd.choice(at.max() + 1, 9, replace=False):  # a stroke is dark along its middle
        k = (at == i) & (edge > 0.02); x, y = X[k], Y[k]
        if np.ptp(x) > 0.9 or np.ptp(y) > 0.9: continue
        cx, cy = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2
        for (a, b), (c, d) in RUNES[int(rnd.integers(len(RUNES)))]: p, q = np.array((cx + a * 0.085, cy + b * 0.085)), np.array((cx + c * 0.085, cy + d * 0.085)); t = np.clip(((x - p[0]) * (q - p)[0] + (y - p[1]) * (q - p)[1]) / ((q - p) @ (q - p)), 0, 1); cut[k] = np.maximum(cut[k], np.exp(-(np.hypot(x - p[0] - t * (q - p)[0], y - p[1] - t * (q - p)[1]) / 0.010) ** 2))
    C = blend(C, hue(0x2e2e27), 0.62 * seam); C = blend(C, hue(0x33322d), 0.6 * cut); land(h - 0.006 * cut, C, tint_paint(0.9)); lawn(30000, 114, THIN, seam * grown(113, 0.6, 1.1, 0.1), 0.045, height=h); stones(500, 115, 0.009, GRANITE, height=h)


def ice():
    """Flat floes on the black lake, close enough to walk from one to the next."""
    at, edge = cells(49, 121, 0.035); floe = np.clip((edge - 0.035 - 0.012 * waves(122, 0.6, 2.6)) / 0.014, 0, 1); veins = np.exp(-(cells(144, 123, 0.10)[1] / 0.006) ** 2); snow = grown(124, 0.35, 0.7, 0.1)
    C = blend(colour(0x3f5764, 0x4f6a76, 0.5 + 0.35 * waves(125, 0.5)) * tone(at, 9, 0.07), hue(0x7d9299), 0.45 * snow); C = blend(C, hue(0x8fa9b2), 0.40 * veins); land(-0.030 + 0.060 * floe + 0.004 * snow * floe, blend(np.broadcast_to(hue(0x18303c), C.shape), C, floe), tint_paint(0.45)); h, crest = ripples(53); land(0.004 * h, deep_colour((0x08121b, 0x0f2431), 0x3f6a7c, np.clip(0.4 + 0.3 * waves(126, 0.5), 0, 1), 0.22 + 0.24 * waves(127, 0.9), np.clip(0.3 + 0.5 * crest, 0, 1)), liquid(0.13))


def slush():
    """Wet snow, trodden to a grey paste, with black water in the hollows."""
    marsh((0x3c3e38, 0x5a5d58), (0x1c2a31, 0x2f4148), (0x5a6148, 0x6b7156, 0x858a78), (0x7a7752, 0x8c875f, 0x666447), 9000)


def needles():
    """Brown needles and cones under the pines, with snow blown between the trunks."""
    forest_floor((0x38322a, 0x4b4336), (0x3a4a33, 0x475839, 0x5a6849), (0x5a4630, 0x6b5438, 0x4b3a28, 0x4f5136), 9000, 26000); S = scatter(26000, 131); n = S[:, 2].astype(int); a = np.random.default_rng(132).uniform(0, 3.14, n.max() + 1)[n]; P = np.stack([(S[:, 0] / MANY - 0.5) * MANY * TILE, (S[:, 1] / MANY - 0.5) * MANY * DEPTH, 0.050 + 0.02 * (n % 7) / 7], 1); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * 0.034
    for i, h in enumerate((0x6b4f31, 0x7a5d3a, 0x54402a)): k = n % 3 == i; strands_object(P[k][:, None] + d[k][:, None] * np.array((-1, 0, 1))[None, :, None], hair_paint(h), 0.0050)
    stones(150, 133, 0.030, (0x5d432c, 0x6d5136, 0x4c3825), flat=0.8, sink=0.1)


# ---------------------------------------------------------------- how they build

def carved(x, y, z, size, which, mat, thick=0.016):
    """A rune, seen from the front."""
    for (a, b), (c, d) in RUNES[which % len(RUNES)]: beam((x + a * size, y, z + b * size), (x + c * size, y, z + d * size), thick, mat, 0.002)


def brass(): return paint(0x8a6a34, metal=True, rough=0.45)


def anvil(x, y, z, turn=0.0):
    """An anvil on its block, with a hammer left on it."""
    iron, wood = paint(0x4a4a4c, metal=True, rough=0.5), timber(0x5a4430); parts = [lathe([(0.125, 0), (0.12, 0.20), (0, 0.20)], wood, 24, raw=True), box((0.15, 0.10, 0.05), (0, 0, 0.225), iron, 0.008), box((0.10, 0.07, 0.06), (0, 0, 0.275), iron, 0.008), box((0.24, 0.10, 0.06), (0, 0, 0.33), iron, 0.010), tube([V((-0.11, 0, 0.335)), V((-0.17, 0, 0.342)), V((-0.23, 0, 0.350))], [0.040, 0.028, 0.006], iron, seg=12), box((0.07, 0.035, 0.035), (0.05, -0.01, 0.378), iron, 0.006, (0, 0, 25)), tube([V((0.05, -0.01, 0.378)), V((0.12, -0.14, 0.372))], [0.009, 0.010], wood, seg=8, n=1)]; return place(parts, (x, y, z), (0, 0, turn))


class StoneHall(Timbered):
    """A squat hall of great hewn blocks: buttresses, small deep windows, and a door under a lintel that three of them had to carry."""
    wreck = SLATES, (0.17, 0.21, 0.032), "ashlar"
    door_at = (0, 1, 1)
    stone, tile, moss, wood = GRANITE, SLATES, (0x4c5440, 0x565e46), 0x4a3524; FLOOR, UPPER = (0x5b5851, 0x625f57, 0x545149), (0x594735, 0x614e3a, 0x514030); edge = (0x2e2a26, 0x37322c)

    def setup(s): super().setup(); s.pale, s.wall, s.woods, s.gold = [paint(h, kind="ashlar", grain=0.15) for h in PALE], paint(GRANITE[0], kind="ashlar", grain=0.2), OAKEN, brass()
    def piers(s): return [s.x0 + 0.08, s.x1 - 0.08, *(x + TILE / 2 for x in s.tiles[:-1])]

    def blocks(s, x, z, high, wide=0.18, deep=WALL + 0.07, y=None):
        """A pier of single stones."""
        n = max(1, round(high / 0.20)); h = high / n; many([(x, s.y0 + deep / 2 - 0.025 if y is None else y, z + (i + 0.5) * h) for i in range(n)], [(wide + 0.03 * (i % 2), deep, h - 0.008) for i in range(n)], PALE, turn=0.5, seed=int(9 * x) + s.seed, bevel=0.016)

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z - 0.05; [stonework(s.stone, s.seed + f + int(9 * a), a, b, s.front_y, low, z + high - low, WALL, 0.165, 0.38) for a, b in s.runs(f, 0.27)]; [s.blocks(x, low, z + high - low) for x in s.piers()]
        if f and not cut: many([((i + 0.5) / (4 * s.W) * 2 * s.x1 - s.x1, s.front_y - 0.024, z - 0.05) for i in range(4 * s.W)], (2 * s.x1 / 4 / s.W - 0.006, WALL + 0.06, 0.09), PALE, seed=f, bevel=0.018)
        if cut: return
        for i, x in enumerate(s.bays(f)): s.eye(x, z + 0.62, (2 * i + f + s.W) % 3 == 0)
        if f == 0: s.doorway(z)

    def eye(s, x, z, lit, wide=0.19, high=0.27):
        """A small window deep in the wall, under a lintel far too big for it."""
        y = s.y0; box((wide, 0.04, high), (x, y + 0.012, z), paint(0x7a4f22, glow=0.35, rough=0.6) if lit else paint(0x15171a, rough=0.4), 0); [box((0.075, 0.09, high + 0.02), (x + k * (wide / 2 + 0.035), y, z), s.pale[k], 0.012) for k in (-1, 1)]; [box((0.014, 0.05, high), (x + k * 0.045, y + 0.004, z), s.iron, 0) for k in (-1, 1)]; box((wide, 0.05, 0.014), (x, y + 0.002, z), s.iron, 0)
        box((wide + 0.27, 0.11, 0.115), (x, y - 0.004, z + high / 2 + 0.06), s.pale[0], 0.020); box((wide + 0.20, 0.13, 0.05), (x, y - 0.012, z - high / 2 - 0.03), s.pale[1], 0.014)

    def doorway(s, z):
        x, y = s.door, s.y0; wooden([(x + (i - 2) * 0.094, y + 0.055, z + 0.42) for i in range(5)], (0.090, 0.05, 0.84), OAKEN, seed=2); [box((0.45, 0.035, 0.05), (x, y + 0.028, z + h), s.gold, 0.005) for h in (0.17, 0.44, 0.71)]; [ball((x + a * 0.094, y + 0.008, z + h), 0.012, s.gold) for a in (-2, -1, 0, 1, 2) for h in (0.17, 0.44, 0.71)]; ring = tube([V((x + 0.12 + 0.035 * math.cos(q), y + 0.004, z + 0.54 + 0.035 * math.sin(q))) for q in np.linspace(0, 6.283, 21)], [0.008] * 21, s.iron, seg=8, n=1)
        for k in (-1, 1): many([(x + k * (0.32 - 0.012 * i), y + 0.010, z - 0.06 + 0.305 * (i + 0.5)) for i in range(3)], [(0.17, WALL + 0.10, 0.297)] * 3, PALE, turn=0.4, seed=5 + k, bevel=0.018)
        box((0.98, WALL + 0.13, 0.19), (x, y + 0.004, z + 0.945), s.pale[1], 0.026); [carved(x + (i - 2) * 0.165, y - 0.130, z + 0.945, 0.052, i + s.W, s.gold, 0.013) for i in range(5)]; s.step()

    def step(s): box((0.80, 0.20, 0.07), (s.door, s.y0 - 0.02, 0.025), s.pale[2], 0.018)
    def sides(s, z, f): [stonework(s.stone, s.seed + k, s.y0 + WALL, s.y1, k * (s.x1 - WALL / 2), z - 0.05, LOW + 0.05, WALL, 0.165, 0.38, axis=1) for k in (-1, 1)]

    def back(s, z, f):
        y = s.y1 - WALL; stonework(s.stone, s.seed + 9, s.x0, s.x1, s.back_y, z - 0.05, BACK_LOW + 0.05, WALL, 0.165, 0.38); [s.blocks(x, z, BACK_LOW, 0.15, 0.10, y - 0.02) for x in s.piers()]
        for x in s.bays(f, True): box((0.17, 0.03, 0.27), (x, y + 0.008, z + 0.50), paint(0x8c948c, glow=0.30), 0); [box((0.012, 0.035, 0.27), (x + k * 0.04, y, z + 0.50), s.iron, 0) for k in (-1, 1)]; [box((0.06, 0.05, 0.29), (x + k * 0.115, y - 0.004, z + 0.50), s.pale[k], 0.010) for k in (-1, 1)]; box((0.38, 0.06, 0.08), (x, y - 0.006, z + 0.675), s.pale[0], 0.014); box((0.32, 0.07, 0.04), (x, y - 0.010, z + 0.345), s.pale[1], 0.010)

    def floor(s, z, f):
        if f: return s.boards(z, f)
        rnd = random.Random(s.seed); planks([(u, v, w, l) for v, l in spans(rnd, s.y0 + WALL, s.y1 - WALL, 0.60) for u, w in spans(rnd, s.x0 + WALL, s.x1 - WALL, 0.40)], z, s.FLOOR, s.light(f), s.seed, kind="ashlar", grain=0.12); s.slab(z - 0.05)

    def inside(s, z, f):
        y, wood, cask = s.y1 - WALL, OAKEN, timber(0x5d4630); wool = (0x6a4a26, 0x3f4a52, 0x5c3a30)
        for i, x in enumerate(s.tiles):
            what = ("forge", "table", "beer")[(i + s.W - 1) % 3] if f == 0 else ("bed", "shelf", "bed")[i % 3]
            if what == "forge": hearth(x, y - 0.16, z, PALE); anvil(x + 0.42, y - 0.42, z, 25); chest(x - 0.52, y - 0.17, z, timber(0x4d3826), s.gold)
            elif what == "table": table(x + 0.02, y - 0.24, z, wood); bench(x + 0.02, y - 0.58, z, wood, 0.5)
            elif what == "beer": box((0.86, 0.12, 0.10), (x + 0.06, y - 0.30, z + 0.05), timber(0x4d3826), 0.01); [barrel(x - 0.16 + 0.42 * j, y - 0.24, 0.165, cask, s.gold, z + 0.08, tip=0) for j in (0, 1)]; barrel(x + 0.06, y - 0.24, 0.135, timber(0x6a5238), s.gold, z + 0.355, tip=0)
            elif what == "bed": bed(x + (0.30 if i == 0 else -0.10), y - 0.25, z, wood, wool[(i + f) % 3], 0.74); chest(s.x1 - WALL - 0.24, y - 0.16, z, timber(0x4d3826), s.gold) if i == s.W - 1 and s.W > 2 else None
            else: shelf(x - 0.30, y - 0.10, z, wood); table(x + 0.32, y - 0.23, z, wood, 0.5, 0.36)
        s.rugs(z, f); s.way(z, f)
        for k, side in s.along(f): barrel(side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05, 0.095, cask, s.gold, z)

    def rugs(s, z, f):
        """A star of cut stone let into the floor, one ring for each clan that paid for it."""
        if f: return s.blanket(z, f, (0x54503f, 0x7a6640, 0x3f4648))
        r = 0.34 + 0.07 * min(s.W, 2) + 0.05 * s.H; m = [hue(h) for h in (0x8a8475, 0x3f4344, 0x7d6236, 0x6c6a62, 0x34383a)]
        def draw(u, v): a = np.maximum(np.maximum(np.abs(u), np.abs(v)), (np.abs(u) + np.abs(v)) * 0.7071) / r; b = np.abs(np.abs(u) - np.abs(v)) / r; star = np.minimum(np.maximum(np.abs(u), np.abs(v)) , (np.abs(u) + np.abs(v)) * 0.7071) / r; C = np.select([a > 0.90, a > 0.84, star < 0.22, star < 0.28, star < 0.56, star < 0.61], [np.broadcast_to(k, (*u.shape, 3))[..., 0] * 0 + i for i, k in enumerate((m[0], m[4], m[2], m[4], m[0], m[2]))], 6).astype(int); g = np.random.default_rng(s.seed); return np.array([m[0], m[4], m[2], m[4], m[0], m[2], m[1]])[C] * g.uniform(0.93, 1.05, u.shape)[..., None], 0.004 + 0 * u, a < 1
        s.laid(z, f, 2.05 * r, 2.05 * r, draw, grain=0.15)

    def cover(s, r): r.shell(0x2c2d2d); r.tiles(s.tile, s.seed, 0.165, 0.20, 0.030, moss=s.moss, turn=1.0); r.ridges(PALE, s.seed, (0.30, 0.17, 0.075)); r.edges(s.pale[2], 0.095, 0.035)

    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r)
        for w in r.wings:
            if w.axis != "y": continue
            r.gable(w, s.y0 + 0.045, s.wall); y, h = s.y0 + 0.035, w.rise; many([(w.c + (i - 2.5) * w.half * 0.30, y + 0.01, z + 0.03) for i in range(6)], (w.half * 0.30 - 0.006, 0.10, 0.09), PALE, seed=3, bevel=0.016); tube([V((w.c + 0.105 * math.cos(q), y - 0.015, z + h * 0.40 + 0.105 * math.sin(q))) for q in np.linspace(0, 6.283, 33)], [0.022] * 33, s.gold, seg=10, n=1); carved(w.c, y - 0.004, z + h * 0.40, 0.062, s.W + s.H, s.gold, 0.015)
        m = masonry(*s.stone); [chimney(m, x, y, z + float(r.high(np.array(x), np.array(y))) - 0.12, 0.60, i) for i, (x, y) in enumerate(s.chimneys())]


class SodHall(StoneHall):
    """The older way: logs on a foot of boulders, and a roof on which the goats graze."""
    door_at, panes = (0, 0, 2), ((0,), (-1, 1))
    turf = (0x4c5533, 0x60663f, 0x75774c)

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z - 0.05; foot = min(high, 0.30) if f == 0 else 0.0; top = z + high; n = max(1, round((top - z - foot) / 0.115)); h = (top - z - foot) / n
        for a, b in s.runs(f, 0.27): box((b - a, 0.05, high), ((a + b) / 2, s.front_y + 0.02, z + high / 2), paint(0x1d1712), 0); f == 0 and stonework(s.stone, s.seed + int(9 * a), a, b, s.front_y - 0.012, low, z + foot - low, WALL + 0.03, 0.15, 0.30); foot + 0.05 < high and wooden([((a + b) / 2, s.front_y - 0.01, z + foot + (i + 0.5) * h) for i in range(n)], [(b - a + 0.03 * (i % 2), WALL, h - 0.004) for i in range(n)], (0x57432f, 0x634d36, 0x4c3a29, 0x6b553c), seed=s.seed + f, bevel=0.036)
        if not cut: [s.blocks(x, low, 0.62 if f == 0 else 0.16) for x in s.piers()]; wooden([(x, s.y0 + 0.02, z + high / 2 + 0.1) for x in s.piers()], (0.13, 0.10, high - 0.2), OAKEN, seed=4); f and wooden([(0, s.y0 - 0.002, z)], (2 * s.x1 + 0.02, 0.11, 0.12), OAKEN)
        else: [s.blocks(x, low, z + high - low) for x in s.piers()]
        if cut: return
        for i, x in enumerate(s.bays(f)): s.eye(x, z + 0.64, (2 * i + f + s.W) % 3 == 0)
        if f == 0: s.doorway(z)

    def back(s, z, f):
        super().back(z, f); eyes = s.bays(f, True); e = sorted([s.x0] + [x + k * 0.145 for x in eyes for k in (-1, 1)] + [s.x1]); gaps = [(a, b) for a, b in zip(e, e[1:]) if b - a > 0.05 and not any(a < x < b for x in eyes)]
        wooden([((a + b) / 2, s.y1 - WALL - 0.012, z + 0.055 + 0.11 * i) for a, b in gaps for i in range(7)], [(b - a, 0.05, 0.106) for a, b in gaps for i in range(7)], (0x57432f, 0x634d36, 0x4c3a29), bevel=0.03)
    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x0 - 0.05, s.x1 + 0.05, RISE - 0.10)]

    def cover(s, r):
        """Turf on birch bark, held by a log along the eave."""
        r.shell(0x3a3a24, -0.05); rnd = np.random.default_rng(s.seed)
        for w in r.wings:
            for k in w.slopes:
                n = int(3600 * k.length * k.run); U, T = rnd.uniform(0, k.length, n), rnd.uniform(0, 1, n); keep_ = r.spots(k, w, U, T); U, T = U[keep_], T[keep_]; P = k.at(U, T); n = len(U); f = np.sin(1.9 * P[:, 0] + s.seed) + np.sin(1.5 * P[:, 1]) + 0.5 * np.sin(5 * P[:, 0] + 2 * P[:, 1]) + rnd.normal(0, 0.7, n) + (0.9 if k.n[1] > 0 else -0.5); blades(np.column_stack([P, np.arange(n), rnd.uniform(0.5, 1.3, n), np.digitize(f, (-0.5, 0.9))]), s.turf, 0.085, seed=s.seed, base=r.z + T * k.rise + 0.045)
                a = k.at(np.array((-0.02, k.length + 0.02)), np.array((-0.02, -0.02))); tube([V((*a[0], r.z + 0.045)), V((*a[1], r.z + 0.045))], [0.060, 0.060], timber(0x5d4832), seg=14, n=3)
            (a, b), (c, d) = w.ridge(); tube([V((a - 0.06, b, r.z + w.rise + 0.07)), V((c + 0.06, d, r.z + w.rise + 0.07))], [0.055, 0.055], timber(0x5d4832), seg=14, n=3)
        x = rnd.uniform(s.x0 + 0.2, s.x1 - 0.2, 26 * s.W); y = rnd.uniform(s.y0 + 0.1, s.y1 - 0.2, len(x)); h = r.z + r.high(x, y) + 0.05; bloom(x, y, h + 0.075, (0x9a9478, 0x8c7a42, 0x84889a), 0.026, s.seed)
        for i in range(3 * s.W): x, y = rnd.uniform(s.x0 + 0.1, s.x1 - 0.1), s.y0 + rnd.uniform(0.12, 0.5); boulder((x, y, r.z + float(r.high(np.array(x), np.array(y))) + 0.05), rnd.uniform(0.05, 0.09), i, s.pale[i % 3], 1.0)


class RoundTower(StoneTower):
    """The watch over a mine: thick stone under a cap of green copper."""
    stone, pale, slate = GRANITE, PALE, COPPER; FLOOR, UPPER, edge = StoneHall.FLOOR, StoneHall.UPPER, StoneHall.edge

    def roof(s, z): super().roof(z); [box((0.13, WALL + 0.10, 0.10), ((i - 1.5) * 0.36, s.front_y - 0.03, z - 0.06), s_, 0.016) for i, s_ in zip(range(4), masonry(*PALE, PALE[0]))]


# ---------------------------------------------------------------- what grows

FROSTED, FIR, JUNIPER = (0x1d2d28, 0x6d7f74), (0x182a22, 0x4d6552), (0x22332c, 0x3d5447, 0x647a68)


def forest(): woods(((pine, -0.42, 0.46, 2.85, dict(greens=FROSTED)), (pine, 0.24, 0.94, 3.30, dict(greens=FIR)), (pine, 0.54, -0.02, 2.45, dict(greens=FROSTED)), (pine, -0.58, -0.52, 1.05, dict(clear=0.10, wide=0.26, greens=FIR))), 14, ((0.24, -0.64, 0.11),))
def forest_2(): woods(((pine, -0.26, 0.86, 3.40, dict(greens=FIR, wide=0.17)), (pine, 0.46, 0.44, 2.90, dict(greens=FROSTED, wide=0.18)), (pine, -0.56, 0.02, 2.20, dict(greens=FROSTED)), (pine, 0.20, -0.56, 0.95, dict(clear=0.08, wide=0.28, greens=FROSTED))), 34); boulder((0.56, -0.44, 0.07), (0.22, 0.20, 0.20), 3, paint(GRANITE[1], kind="ashlar", grain=0.25), 1.0)


def forest_3():
    """A dead pine between living ones, broken off in some storm."""
    bark = paint(0x6d675d, kind="leather", grain=0.8); woods(((pine, -0.46, 0.66, 3.05, dict(greens=FIR)), (pine, 0.52, 0.90, 2.80, dict(greens=FROSTED))), 54, ((-0.52, -0.44, 0.13),)); tube([V((0.20, 0.02, -0.02)), V((0.18, 0.03, 0.9)), V((0.22, 0.05, 1.95))], [0.085, 0.062, 0.034], bark, seg=14); rnd = random.Random(3)
    for i in range(13): z = 0.62 + 0.10 * i; q = i * 2.4; l = rnd.uniform(0.12, 0.42) * (1 - z / 2.8); tube([V((0.19, 0.03, z)), V((0.19 + math.cos(q) * l * 0.6, 0.03 + math.sin(q) * l * 0.6, z + 0.02)), V((0.19 + math.cos(q) * l, 0.03 + math.sin(q) * l, z - 0.07))], [0.018, 0.012, 0.004], bark, seg=7)


def caps(x, y, high, wide, hexes, seed, stem=0x9a9078):
    """Mushrooms at these places, all in one mesh: a stem, gills in the shade, and a cap with a paler rim."""
    rnd = np.random.default_rng(seed); n, m = len(x), 22; P = np.array([(0.30, 0.0, 0), (0.20, 0.25, 0), (0.17, 0.80, 0), (0.55, 0.835, 1), (0.97, 0.80, 1), (1.0, 0.825, 3), (0.93, 0.885, 2), (0.70, 0.95, 2), (0.36, 0.99, 2), (0.0, 1.0, 2)]); q = np.linspace(0, 2 * math.pi, m, endpoint=False); lean = rnd.normal(0, 0.07, (n, 2))
    r = P[None, :, None, 0] * wide[:, None, None] * (1 + 0.07 * np.sin(3 * q[None, None] + rnd.uniform(0, 6, (n, 1, 1))) * (P[None, :, None, 2] > 0)); h = np.where(P[:, 1] < 0.8, P[None, :, 1] * (high - wide * 0.42)[:, None] / 0.8, (high - wide * 0.42)[:, None] + (P[None, :, 1] - 0.8) / 0.2 * (wide * 0.42)[:, None])[..., None]; tilt = (h / high[:, None, None]) ** 2 * high[:, None, None]
    V_ = np.stack([x[:, None, None] + r * np.cos(q) + lean[:, 0, None, None] * tilt, y[:, None, None] + r * np.sin(q) + lean[:, 1, None, None] * tilt, np.broadcast_to(h + r * np.sin(q) * lean[:, 1, None, None] * 1.5, r.shape)], -1); shade = np.array([hue(c) for c in hexes])[rnd.integers(len(hexes), size=n)] * rnd.uniform(0.85, 1.15, (n, 1)); part = np.stack([np.tile(hue(stem), (n, 1)), np.tile(hue(0x4b4236), (n, 1)), shade, shade * 1.35], 1)
    C = np.repeat(part[:, P[:, 2].astype(int)][:, :, None], m, 2); C = C * (0.90 + 0.16 * (np.sin(q * 5 + rnd.uniform(0, 6, (n, 1)))[:, None] * np.sin(9 * P[None, :, None, 0]) > 0.55))[..., None]; a = (np.arange(n)[:, None, None] * len(P) * m + np.arange(len(P) - 1)[None, :, None] * m); b = np.arange(m)[None, None]; F = np.stack([a + b, a + (b + 1) % m, a + m + (b + 1) % m, a + m + b], -1).reshape(-1, 4); return solid(V_.reshape(-1, 3), F, tint_paint(0.6), tint=np.clip(C, 0, 1).reshape(-1, 3))


def mushroom_bed(front=False, seed=23):
    """What dwarves farm: mushrooms as high as a dwarf's chest, on black earth."""
    x, y, l, n = field(0.72, 210, seed, front); rnd = np.random.default_rng(seed); w = rnd.uniform(0.085, 0.175, 210)[n]; caps(x, y, l * rnd.uniform(0.70, 1.08, 210)[n], w, (0x5a4230, 0x665039, 0x4c382b, 0x6d5c44), seed)
    if not front: soil((0x2b2620, 0x3a332a)); u, v, s, k = field(0.16, 260, seed + 1, front); caps(u, v, s * 1.0, np.full(len(u), 0.040), (0x8a7a5c, 0x74644a), seed + 1)


# ---------------------------------------------------------------- what stands in rows

HEWN = GRANITE, PALE, (0x5f5e59, 0x6a6862, 0x555450)


def hewn_arm(axis, way, reach):
    """A low wall of squared blocks under broad flat ones."""
    rnd = random.Random(120 + 2 * axis + way); face, pale = masonry(*GRANITE), masonry(*PALE); L = (reach or LENGTH[axis] / 2); end = 0 if reach else way; box((L, 0.16, 0.40) if axis == 0 else (0.16, L, 0.40), along(axis, way * L / 2, 0, 0.20), paint(0x35342f, kind="ashlar"), 0)
    for i, (h, half) in enumerate(((0.145, 0.150), (0.135, 0.140), (0.130, 0.130))):
        z = (0, 0.145, 0.280)[i] + h / 2
        for v in (-1, 1):
            shift = 0.10 * math.sin(i * 2.4 + axis + v)
            for u, w in spans(rnd, shift * way, L + shift * end, 0.29): block(axis, u * way, v * (half - 0.055), z, (w - 0.007, 0.12, h - 0.006), rnd.choice(face), rnd=rnd)
    for u, w in spans(rnd, 0.08 * way, L + 0.08 * end, 0.36): block(axis, u * way, 0.001, 0.455, (w - 0.008, 0.33, 0.085), rnd.choice(pale), bevel=0.018, rnd=rnd)
    grass_line(axis, 0, (L + 0.03) * way, 0.15, 150, 130 + 2 * axis + way)


def hewn_middle(sides):
    if not sides: loose(0, 1, 0.44, GRANITE, 1); loose(0, -1, -0.44, GRANITE, 2)
    elif ends(sides): axis, way = SIDES[sides]; loose(axis, -way, 0, GRANITE, 3)
    elif not straight(sides): pale = masonry(*PALE); [box((0.36 - 0.02 * i, 0.36 - 0.02 * i, 0.165), (0, 0, 0.083 + 0.17 * i), pale[i], 0.016, (0, 0, i - 1)) for i in range(3)]; box((0.42, 0.42, 0.07), (0, 0, 0.545), pale[1], 0.02); mesh([(-0.17, -0.17, 0.58), (0.17, -0.17, 0.58), (0.17, 0.17, 0.58), (-0.17, 0.17, 0.58), (0, 0, 0.68)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], pale[2], smooth=False)


# ---------------------------------------------------------------- what lies about

def ore(x, y, wide, deep, high, count, seed, z=0.0, hexes=(0x4a4440, 0x5a514a, 0x6a4a36), shine=0.14):
    """A heap of broken ore with a glint of metal in it."""
    rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.3) for h in hexes]; gold = paint(0x7d6032, metal=True, rough=0.5); place(ball((0, 0, 0), (wide * 0.44, deep * 0.44, high * 0.92), m[0]), (x, y, z)) if high > 0.2 else None
    for i in range(count): q, r = i * 2.4, math.sqrt((i + 0.5) / count); s = 0.028 + 0.075 * rnd.random() ** 2.2 * (1.3 - 0.5 * r); crag((x + math.cos(q) * r * wide / 2, y + math.sin(q) * r * deep / 2, z + high * (1 - r * r) + s * 0.4), s, seed + i, gold if rnd.random() < shine else rnd.choice(m))


def rails(x0, y0, x1, y1, z=0.0):
    """Two iron rails on sleepers from one place to another."""
    a, b = V((x0, y0, 0)), V((x1, y1, 0)); d = (b - a).normalized(); side = V((-d.y, d.x, 0)); long = (b - a).length; turn = math.degrees(math.atan2(d.y, d.x)); wood = [timber(h) for h in OAKEN]; iron = paint(0x55504a, metal=True, rough=0.6)
    for i in range(max(2, round(long / 0.24))): p = a.lerp(b, (i + 0.5) / max(2, round(long / 0.24))); box((0.09, 0.62, 0.045), (p.x, p.y, z + 0.022), wood[i % 3], 0.008, (0, 0, turn + 2 * math.sin(7 * i)))
    for k in (-1, 1): p = (a + b) / 2 + side * k * 0.20; box((long, 0.035, 0.05), (p.x, p.y, z + 0.068), iron, 0.006, (0, 0, turn))


def mine_cart(x, y, turn, seed, tilt=(0, 0), fill=True, z=0.09):
    """A tub of oak and iron on four small wheels."""
    wood, iron = [timber(h) for h in (0x5d4630, 0x6a5138, 0x513c29)], paint(0x4a4744, metal=True, rough=0.55); parts = []; b, t = np.array((0.27, 0.17)), np.array((0.36, 0.24)); z0, z1 = 0.13, 0.50
    for i in range(3):
        l, h = b + (t - b) * i / 3, b + (t - b) * (i + 1) / 3; u, v = z0 + (z1 - z0) * i / 3, z0 + (z1 - z0) * (i + 1) / 3 - 0.006; c = [[(s * q[0], w * q[1], e) for s, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, e in ((l, u), (h, v))]; parts.append(mesh(c[0] + c[1], [(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)], wood[i], smooth=False))
    parts += [box((2 * t[0] * 0.94, 2 * t[1] * 0.92, 0.02), (0, 0, z1 - 0.10), paint(0x14110f), 0), box((2 * b[0] + 0.12, 2 * b[1], 0.05), (0, 0, z0 - 0.02), wood[2], 0.008)] + [beam((s * b[0], w * b[1], z0 - 0.02), (s * (t[0] + 0.006), w * (t[1] + 0.006), z1 + 0.01), 0.045, iron) for s in (-1, 1) for w in (-1, 1)] + [box((2 * t[0] + 0.05, 0.035, 0.05), (0, w * t[1], z1), iron, 0.008) for w in (-1, 1)] + [box((0.035, 2 * t[1] + 0.05, 0.05), (s * t[0], 0, z1), iron, 0.008) for s in (-1, 1)]
    parts += [place(lathe([(0.03, -0.03), (0.095, -0.028), (0.095, 0.0), (0.082, 0.012), (0.03, 0.02), (0, 0.02)], iron, 28, raw=True), (s * 0.19, w * 0.215, 0.095), (90 * (1 if w < 0 else -1), 0, 0)) for s in (-1, 1) for w in (-1, 1)]; before = set(bpy.context.scene.objects); fill and ore(0, 0, 0.62, 0.40, 0.12, 34, seed, z1 - 0.06); parts += [o for o in bpy.context.scene.objects if o not in before]; return place(flat(parts), (x, y, z), (*tilt, turn))


def ore_cart(): rails(-0.77, -0.06, 0.60, 0.16); mine_cart(-0.10, 0.06, 9, 3); ore(0.42, -0.34, 0.50, 0.50, 0.10, 26, 40); ore(-0.52, -0.40, 0.32, 0.36, 0.06, 13, 70); grass_round(((-0.40, -0.16, 0.18), (0.42, -0.34, 0.24), (-0.52, -0.40, 0.17), (0.2, -0.12, 0.2)), 31)


def beer(seed=32):
    """Kegs bound with brass, stacked as only a dwarf stacks them, and one that is being emptied."""
    wood, gold = [timber(h) for h in (0x5d4630, 0x6a5138, 0x513c29)], brass(); [box((0.96, 0.09, 0.07), (-0.10, y, 0.035), wood[2], 0.01) for y in (-0.12, 0.22)]; [barrel(-0.42 + 0.31 * i, 0.04, 0.150, wood[i], gold, 0.06, tip=(-2, 3, 1)[i]) for i in range(3)]; [barrel(-0.26 + 0.31 * i, 0.06, 0.135, wood[1 - i], gold, 0.31, tip=(2, -3)[i]) for i in (0, 1)]
    barrel(0.55, 0.02, 0.150, wood[0], gold); lathe([(0.045, 0), (0.05, 0.08), (0.048, 0.10), (0.040, 0.10), (0.036, 0.02), (0, 0.02)], paint(0x6d6a64, metal=True, rough=0.5), 20, (0.53, -0.02, 0.36), raw=True); barrel(0.30, -0.44, 0.105, wood[1], gold, tip=62); grass_round(((-0.4, -0.2, 0.12), (0.0, -0.2, 0.12), (0.55, 0.02, 0.18), (0.30, -0.44, 0.16)), seed)


def smithy(seed=33):
    """An anvil, a chest of tools and bars of iron, set down as a breastwork."""
    anvil_ = anvil(0, 0, 0, 0); place(anvil_, (0.40, -0.06, 0), (0, 0, 15), 1.35); wood, gold, iron = timber(0x5d4630), brass(), [paint(h, metal=True, rough=0.5) for h in (0x5a5a5c, 0x4c4b4c)]; box((0.70, 0.36, 0.34), (-0.34, 0.10, 0.17), wood, 0.014, (0, 0, -5)); lid = [box((0.72, 0.38, 0.10), (0, 0, 0.05), wood, 0.045), *[box((0.045, 0.40, 0.12), (a, 0, 0.055), gold, 0.006) for a in (-0.24, 0.24)]]; place(lid, (-0.34, 0.10, 0.34), (0, 0, -5)); [box((0.045, 0.385, 0.34), (-0.34 + a, 0.10 - a * 0.087, 0.17), gold, 0.006, (0, 0, -5)) for a in (-0.24, 0.24)]
    for row in range(3):
        for i in range(4 - row): box((0.24, 0.075, 0.055), (-0.10 + 0.0 * row, -0.42 + (i - (3 - row) / 2) * 0.083, 0.028 + 0.058 * row), iron[(i + row) % 2], 0.014, (0, 0, 4 * row - 4))
    beam((-0.62, -0.16, 0.05), (-0.42, -0.30, 0.03), 0.028, timber(0x6a5138)); box((0.20, 0.08, 0.08), (-0.64, -0.14, 0.05), iron[1], 0.010, (0, 0, 55)); ore(0.60, 0.26, 0.24, 0.30, 0.06, 10, 90, hexes=(0x1c1b1c, 0x262426, 0x141314), shine=0); grass_round(((-0.34, -0.02, 0.24), (0.40, -0.06, 0.20), (-0.10, -0.42, 0.17), (-0.6, -0.2, 0.12)), seed)


def basalt(seed=22, at=((-0.30, 0.22, 1.0), (0.36, 0.26, 0.78), (0.10, -0.14, 0.45)), x0=-0.66, x1=0.66, y0=-0.45, y1=0.62, high=1.35, r=0.115):
    """Six-sided columns, as if somebody had built them. Nobody did."""
    rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in (0x55565a, 0x616166, 0x4a4b50, 0x6b6a69)]; tops = []
    for j in range(int((y1 - y0) / (r * 1.5)) + 1):
        for i in range(int((x1 - x0) / (r * 1.74)) + 1):
            x, y = x0 + (i + 0.5 * (j % 2)) * r * 1.74, y0 + j * r * 1.5; h = high * max(s * max(0, 1 - math.hypot((x - a) / (x1 - x0) * 2, (y - b) / (y1 - y0) * 1.6) * 0.95) for a, b, s in at) * rnd.uniform(0.70, 1.14)
            if h < 0.10 or rnd.random() < 0.05: continue
            q = np.arange(6) * math.pi / 3 + math.pi / 6; w = 0.28 if rnd.random() < 0.3 else 0.07; t = rnd.uniform(-w, w), rnd.uniform(-w, w); k_ = [r * rnd.uniform(0.86, 1.0) for _ in q]; gone = [rnd.uniform(0.3, 0.9) * r if rnd.random() < 0.18 else 0 for _ in q]; o = mesh([(x + math.cos(a) * c, y + math.sin(a) * c, 0) for a, c in zip(q, k_)] + [(x + math.cos(a) * c, y + math.sin(a) * c, max(0.04, h + math.cos(a) * t[0] * r * 4 + math.sin(a) * t[1] * r * 4 - e)) for a, c, e in zip(q, k_, gone)], [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)] + [tuple(range(6, 12))], rnd.choice(m), smooth=False); bevelled(o, 0.010, 1); tops.append(o)
    [place(lathe([(r * 0.93, 0), (r * 0.93, l), (0, l + 0.02)], m[i], 6, raw=True), (x0 + (x1 - x0) * u, y0 - 0.10 - 0.06 * i, r * 0.80), (90 + 2 * i, 0, w)) for i, (u, l, w) in enumerate(((0.16, 0.34, 62), (0.74, 0.27, 118)))]  # two that came down
    for i in range(16): x = rnd.uniform(x0, x1); crag((x, y0 - rnd.uniform(0.02, 0.22), 0.02), rnd.uniform(0.03, 0.08), i, m[i % 4])
    bpy.context.view_layer.update(); moss_on(tops[::2], 16, FROST, seed, 0.030); grass_round([(x0 + (x1 - x0) * i / 5, y0, 0.12) for i in range(6)], seed)


FROST = (0x7d8780, 0x8e9690, 0x6b7668)


def rune_stone(seed=24):
    """A slab with the names of a clan cut into it, taller than any of them was."""
    m = [paint(h, kind="ashlar", grain=0.25) for h in GRANITE]; n = 28; q = np.linspace(0, 1, n); edge = [(-0.31 - 0.03 * math.sin(3 * t), 1.30 * t) for t in np.linspace(0, 1, 9)] + [(-0.30 + 0.60 * t, 1.30 + 0.17 * math.sin(math.pi * t) + 0.02 * math.sin(9 * t)) for t in np.linspace(0.1, 0.9, 7)] + [(0.31 + 0.025 * math.sin(4 * t), 1.34 * t) for t in np.linspace(1, 0, 9)]; o = plate(edge, 0.24, m[1], 0.03); parts = [o]; dark = paint(0x2f2e2c, rough=1.0)
    before = set(bpy.context.scene.objects); [carved((j - 1) * 0.165, -0.123, 1.16 - 0.215 * i, 0.066, 3 * i + j + i * i, dark, 0.017) for i in range(4) for j in range(3)]; tube([V((0.275 * math.cos(a), -0.122, 0.80 + 0.52 * math.sin(a))) for a in np.linspace(-0.4, math.pi + 0.4, 40)], [0.011] * 40, brass(), seg=8, n=1); parts += [x for x in bpy.context.scene.objects if x not in before]; place(parts, (-0.06, 0.16, -0.02), (-4, 2, -5))
    boulder((0.50, 0.14, 0.10), (0.26, 0.26, 0.34), seed, m[0], 1.0); boulder((-0.56, 0.02, 0.07), (0.20, 0.22, 0.24), seed + 1, m[2], 1.0); boulder((0.28, -0.30, 0.03), (0.20, 0.17, 0.13), seed + 2, m[3], 1.0); lathe([(0.03, 0), (0.05, 0.04), (0.055, 0.09), (0.045, 0.09), (0.03, 0.02), (0, 0.02)], brass(), 20, (-0.16, -0.24, 0), raw=True); grass_round(((-0.06, 0.12, 0.34), (0.50, 0.14, 0.26), (-0.56, 0.02, 0.2), (0.28, -0.30, 0.2)), seed)


def granite(): rocks_group(GRANITE, 27, rock=tor, at=((-0.22, 0.18, 0.40, (0.46, 0.40, 0.90)), (0.42, 0.06, 0.25, (0.33, 0.30, 0.52)), (0.05, -0.26, 0.08, (0.26, 0.20, 0.20)), (-0.62, -0.14, 0.05, (0.17, 0.17, 0.17)))); bpy.context.view_layer.update(); moss_on(rocks_in(), 60, FROST, 5, 0.035)
def small_caps(seed=3): cluster(70, 0.6, 0.7, seed, GRASS, 0.07); g = np.random.default_rng(seed); caps(g.normal(0, 0.13, 11), g.normal(0, 0.17, 11), g.uniform(0.07, 0.16, 11), g.uniform(0.030, 0.058, 11), (0x6d4a33, 0x7b573a, 0x84684a), seed)
def coal(): patch(0.62, 0.66, (0x1e1d1e, 0x2a282a, 0x36332f), 5, 900, 0.022); ore(0.0, 0.0, 0.36, 0.42, 0.02, 15, 6, hexes=(0x1c1b1c, 0x262426, 0x141314), shine=0)
def lost_rail(): rails(-0.36, 0.10, 0.30, -0.12); cluster(110, 0.8, 0.6, 7, GRASS, 0.09)
def snow_patch(): from land_mountain_elves import mesh_disc; mesh_disc(-0.04, 0.05, 0.32, 0.36, 0.045, 8); mesh_disc(0.26, -0.30, 0.10, 0.09, 0.025, 3); cluster(50, 0.8, 0.9, 8, GRASS, 0.07)
def rune_slab(): box((0.42, 0.60, 0.05), (0, 0, 0.005), paint(PALE[2], kind="ashlar", grain=0.25), 0.02, (2, -2, 14)); parts = []; before = set(bpy.context.scene.objects); carved(0, 0, 0, 0.13, 3, paint(0x3a3834, rough=1.0), 0.022); place([o for o in bpy.context.scene.objects if o not in before], (0, 0, 0.034), (-90, 0, 14)); cluster(130, 0.8, 1.0, 9, GRASS, 0.075)


# ---------------------------------------------------------------- big things

def mine(seed=41):
    """A gate into the mountain: hewn posts, a lintel with the mine's name, and rails that come out of the dark."""
    p = plot(2, 2); inner = SimpleNamespace(**{**vars(p), "x": p.x - 0.10, "y0": p.y0 + 1.05, "deep": p.deep - 0.55, "mid": p.mid + 0.50}); mound(inner, 1.25, seed, (0x3f4a30, 0x515c3c, 0x656e4a, 0x787f59), (0x3c3a33, 0x55534a), GRANITE, slope=0.62, power=2.6); rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in GRANITE]; pale = [paint(h, kind="ashlar", grain=0.15) for h in PALE]; y = p.y0 + 1.35; out = []
    for i, (x, yy, r, h) in enumerate(((-1.10, y + 0.15, 0.36, 0.95), (1.12, y + 0.10, 0.36, 1.05), (-1.18, y - 0.45, 0.26, 0.50), (1.20, y - 0.50, 0.24, 0.42), (-0.85, y + 0.75, 0.42, 1.25), (0.90, y + 0.80, 0.42, 1.35), (0.10, y + 1.15, 0.50, 1.50), (-1.12, y + 1.6, 0.34, 0.9), (1.12, y + 1.7, 0.34, 0.8), (0.0, y + 2.0, 0.50, 1.15))): out.append(boulder((x, yy, h * 0.32), (r, r * 1.35, h * 0.80), seed + i, m[i % 5], 1.0))
    box((1.02, 0.06, 1.02), (0, y + 0.10, 0.51), paint(0x0a0909, rough=1.0), 0); stonework(GRANITE, seed, -1.02, -0.50, y + 0.02, 0, 1.05, 0.22, 0.16, 0.34); stonework(GRANITE, seed + 1, 0.50, 1.02, y + 0.02, 0, 1.05, 0.22, 0.16, 0.34); many([(k * 0.54, y - 0.06, 0.17 + 0.335 * i) for k in (-1, 1) for i in range(3)], (0.25, 0.32, 0.328), PALE, turn=0.5, seed=2, bevel=0.022)
    box((1.58, 0.36, 0.28), (0, y - 0.07, 1.14), pale[1], 0.035); [carved((i - 3) * 0.19, y - 0.262, 1.14, 0.070, i + 2, brass(), 0.018) for i in range(7)]; box((1.10, 0.30, 0.14), (0, y - 0.04, 1.35), pale[0], 0.03); [beam((k * 0.36, y - 0.02, 0), (k * 0.36, y - 0.02, 0.98), 0.09, timber(OAKEN[0])) for k in (-1, 1)]
    # Nobody gets in: it is rock in the rules, so its mouth is boarded up.
    [box((0.98, 0.035, 0.15), (0.02 * (i % 2), y - 0.09, 0.16 + 0.21 * i), timber(OAKEN[i % 2]), 0.008, (0, (3, -4, 2, -3)[i], 0)) for i in range(4)]; box((1.25, 0.035, 0.13), (0, y - 0.125, 0.50), timber(OAKEN[1]), 0.008, (0, 38, 0))
    rails(0.0, y + 0.05, 0.0, p.y0 + 0.06); mine_cart(0.0, p.y0 + 0.62, 90, 4); lamp = paint(0xc07a2c, glow=1.6); [(box((0.07, 0.07, 0.10), (k * 0.54, y - 0.28, 0.80), lamp, 0.01), box((0.10, 0.10, 0.03), (k * 0.54, y - 0.28, 0.865), brass(), 0.006), box((0.10, 0.10, 0.02), (k * 0.54, y - 0.28, 0.745), brass(), 0.004)) for k in (-1, 1)]; ore(0.86, p.y0 + 0.42, 0.66, 0.70, 0.16, 46, 9); barrel(-0.80, p.y0 + 0.55, 0.13, timber(0x5d4630), brass()); barrel(-1.08, p.y0 + 0.40, 0.11, timber(0x6a5138), brass())
    bpy.context.view_layer.update(); moss_on(out, 120, FROST, seed, 0.045); ring_grass(p, seed, 90)


def quarry(seed=42):
    """A rough mountain side with a small fresh cut in it, and the crane that lifts the blocks out."""
    p = plot(3, 2); rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in GRANITE]; pale = [paint(h, kind="ashlar", grain=0.2) for h in PALE]
    # Crags of every size about the cut, tall at the back: nothing here is level, so nobody takes it for a floor.
    big = [tor((u * p.x, p.mid + v * p.deep, h * 0.30), (r * 1.08, r * 1.42, h * 0.86), seed + 13 * i, m[i % len(m)]) for i, (u, v, r, h) in enumerate(((-0.42, 0.38, 0.92, 1.95), (0.42, 0.50, 0.78, 1.60), (-0.80, -0.20, 0.52, 1.15), (0.84, 0.05, 0.44, 0.95), (0.02, 0.02, 0.50, 1.15), (-0.78, -0.68, 0.34, 0.60), (0.90, -0.42, 0.26, 0.42), (-0.52, -0.50, 0.30, 0.55), (0.88, 0.72, 0.36, 0.70), (-0.90, 0.72, 0.30, 0.55)))]
    [crag((rnd.uniform(-p.x + 0.12, p.x - 0.12), p.y0 + 2 * p.deep * rnd.random() ** 1.6 * 0.95 + 0.05, 0.02), rnd.uniform(0.03, 0.11), i, m[i % len(m)]) for i in range(150)]
    bpy.context.view_layer.update(); moss_on(big, 420, FROST, seed); patch(4.2, 3.6, (0x5b5a54, 0x6a6861, 0x4b4a45), seed, 6000, 0.045, shape=lambda x, y: (x, y + p.mid))
    for i, (x, y, z, w, h, t, l) in enumerate(((-0.42, 1.30, 0.40, 0.46, 0.86, 8, -9), (-0.02, 1.22, 0.30, 0.38, 0.66, -5, -12), (0.34, 1.32, 0.46, 0.42, 0.98, 4, -8), (-0.55, 0.50, 0.15, 0.48, 0.30, 24, 0), (0.02, 0.36, 0.13, 0.40, 0.27, -17, 6))): box((w, 0.34, h), (x, p.y0 + y, z), pale[i % 3], 0.03, (l, 3 * (i % 3) - 3, t))
    wood, iron, rope = timber(0x5d4630), paint(0x4a4744, metal=True, rough=0.55), paint(0x8a7a58, kind="leather", grain=0.6); x, y = 0.95, p.y0 + 1.25; beam((x, y, 0), (x, y, 2.05), 0.12, wood); [beam((x + a, y + b, 0), (x, y, 1.15), 0.075, wood) for a, b in ((-0.45, 0.25), (0.45, 0.25), (0.0, -0.55))]; tip = V((x - 1.25, y - 0.35, 1.95)); beam((x + 0.42, y + 0.12, 1.62), tip, 0.095, wood); beam((x, y, 2.05), tip.lerp(V((x, y, 1.75)), 0.35), 0.03, rope); beam(tip, tip + V((0, 0, -0.95)), 0.022, rope)
    b = tip + V((0, 0, -1.12)); box((0.46, 0.40, 0.29), b, pale[1], 0.018, (2, 3, 10)); [beam(b + V((k * 0.2, 0, 0.14)), tip + V((0, 0, -0.80)), 0.020, rope) for k in (-1, 1)]; w = V((x + 0.46, y + 0.14, 0.62)); parts = [tube([(0, math.cos(q) * 0.50, math.sin(q) * 0.50) for q in np.linspace(0, 6.283, 41)], [(0.032, 0.05)] * 41, wood, seg=8, n=1, round_ends=False)] + [box((0.05, 0.96, 0.045), (0, 0, 0), wood, 0.004, (a, 0, 0)) for a in (0, 45, 90, 135)] + [box((0.30, 0.035, 0.045), (0.15, math.cos(q) * 0.49, math.sin(q) * 0.49), wood, 0.004, (math.degrees(q), 0, 0)) for q in np.arange(16) * math.pi / 8]; place(parts, w, (0, 0, 62)); [crag((rnd.uniform(-p.x + 0.1, p.x - 0.1), p.y0 + rnd.uniform(0.05, 0.75), 0.03), rnd.uniform(0.03, 0.09), i, pale[i % 3]) for i in range(34)]


def ring_of_stones(x, y, r0, r1, z0, z1, hexes, seed, row=0.17, deep=0.20, skip=None):
    """A round tower of blocks, from half its width at the foot to that at its top."""
    rnd = np.random.default_rng(seed); at, size, turn = [], [], []; n = round((z1 - z0) / row); h = (z1 - z0) / n
    for i in range(n):
        r = r0 + (r1 - r0) * (i + 0.5) / n; m = max(8, round(2 * math.pi * r / 0.34)); q = (np.arange(m) + 0.5 * (i % 2) + rnd.uniform(-0.08, 0.08, m)) / m * 2 * math.pi
        for a in q:
            c = (x + math.cos(a) * (r - deep / 2), y + math.sin(a) * (r - deep / 2), z0 + (i + 0.5) * h)
            if skip and skip(*c): continue
            at.append(c); size.append((2 * math.pi * r / m * 1.0 - 0.008, deep, h - 0.007)); turn.append((0, 0, math.degrees(a) + 90))
    many(at, size, hexes, turn=np.array(turn), seed=seed, bevel=0.016, grain=0.2); lathe([(r0 - deep, z0), (r1 - deep, z1 - 0.05), (0, z1 - 0.05)], paint(0x2a2724), 40, (x, y, 0), raw=True)


def embers(x, y, z, a, b, high, count, seed, hot):
    """Coals in a bed: black on top, and red to orange where the draught gets at them. `hot` is how much of them burns."""
    g = random.Random(seed); black = [paint(h, rough=1.0) for h in (0x17130f, 0x241d18, 0x3a332c)]; red = [paint(h, glow=e) for h, e in ((0x5a1606, 0.5), (0x8a2a08, 0.9), (0xb8490e, 1.3))]; ball((x, y, z), (a, b, max(0.02, high * 0.75)), paint(0x7a2206, glow=0.7))
    for i in range(count): q, r = i * 2.4, math.sqrt((i + 0.5) / count); s = g.uniform(0.026, 0.070) * min(1, 0.45 + a); w = math.sin(5 * r * math.cos(q) + seed) + math.sin(4 * r * math.sin(q) + 2 * seed) + g.gauss(0, 0.5); crag((x + math.cos(q) * r * a, y + math.sin(q) * r * b, z + high * (1 - r * r) + s * 0.3), s, seed + i, red[min(2, int(3 * g.random() * (0.5 + 0.5 * hot)))] if w > 1.6 - 3.0 * hot and g.random() < 0.62 else g.choice(black))


def furnace(seed=43):
    """The great furnace: it never goes out, and the mountain pays for it in coal."""
    p = plot(3, 3); gold, iron = brass(), paint(0x4a4744, metal=True, rough=0.55); x, y = -0.35, p.mid + 0.35; pale = [paint(h, kind="ashlar", grain=0.15) for h in PALE]; patch(4.4, 7.0, (0x3a3835, 0x47443f, 0x2f2d2b, 0x56524a), seed, 11000, 0.050, shape=lambda a, b: (a, b + p.mid)); mouth = lambda a, b, z: b < y and abs(a - x) < 0.44 and z < 0.92
    ring_of_stones(x, y, 1.42, 1.12, 0, 1.10, GRANITE, seed, skip=mouth); ring_of_stones(x, y, 1.18, 0.72, 1.10, 2.15, HEWN[2], seed + 1); ring_of_stones(x, y, 0.86, 0.86, 2.15, 2.36, (0x4a463f, 0x38342f, 0x5d574d, 0x2b2825), seed + 2, 0.20, 0.24); [tube([(x + math.cos(q) * r, y + math.sin(q) * r, z) for q in np.linspace(0, 6.283, 61)], [(0.026, 0.045)] * 61, gold, seg=8, n=1, round_ends=False) for r, z in ((1.145, 1.12), (0.94, 1.66))]; embers(x, y, 2.29, 0.60, 0.60, 0.05, 130, seed + 8, 0.30)
    f = y - 1.36; box((0.80, 0.05, 0.88), (x, f + 0.42, 0.44), paint(0x1a0f0a), 0); embers(x, f + 0.16, 0.02, 0.42, 0.36, 0.34, 150, seed + 7, 0.62); ore(x + 0.10, f - 0.42, 0.62, 0.40, 0.07, 46, 77, hexes=(0x1c1b1c, 0x3a332e, 0x4a3a30), shine=0); many([(x + k * 0.52, f + 0.04, 0.16 + 0.31 * i) for k in (-1, 1) for i in range(3)], (0.24, 0.40, 0.302), (0x4f4a43, 0x625c52, 0x3f3b36), turn=0.4, seed=3, bevel=0.022); box((1.50, 0.46, 0.27), (x, f + 0.04, 1.07), paint(0x59534a, kind="ashlar", grain=0.25), 0.035); [carved(x + (i - 2) * 0.24, f - 0.205, 1.07, 0.075, i + 1, gold, 0.019) for i in range(5)]
    x2, y2 = 1.45, p.mid + 1.5; ring_of_stones(x2, y2, 0.62, 0.50, 0, 1.55, GRANITE, seed + 5); lathe([(0.55, 1.50), (0.52, 1.60), (0.40, 1.85), (0.16, 2.02), (0.14, 2.20), (0.18, 2.24), (0, 2.24)], paint(COPPER[1], metal=True, rough=0.6), 40, (x2, y2, 0), raw=True); tube([V((x2 - 0.3, y2 - 0.1, 1.25)), V((0.75, y2 - 0.2, 1.42)), V((0.35, y + 0.4, 1.35))], [0.11, 0.11, 0.11], paint(0x6a4a34, metal=True, rough=0.5), seg=18)
    ore(1.45, p.y0 + 1.25, 1.35, 2.0, 0.42, 330, 9, hexes=(0x1c1b1c, 0x2b292a, 0x121112, 0x38342f), shine=0); ore(-1.65, p.y0 + 0.95, 1.0, 1.4, 0.30, 90, 14); rails(-0.2, p.y0 + 0.08, -0.28, f - 0.15); mine_cart(-0.22, p.y0 + 1.05, 90, 6); [box((0.34, 0.11, 0.08), (0.56 + 0.05 * (i // 4), p.y0 + 0.40 + 0.125 * (i % 4), 0.04 + 0.085 * (i // 4)), iron, 0.016) for i in range(8)]; ring_grass(p, seed, 60)


def ore_train():
    """Two tubs on a length of rail, coupled, one of them off the track."""
    p = plot(2, 1); rails(-p.x + 0.02, 0.22, p.x - 0.02, 0.30); mine_cart(-0.66, 0.24, 2, 8); mine_cart(0.55, 0.05, -14, 11, (12, 4), z=0.05); beam((-0.28, 0.25, 0.20), (0.16, 0.16, 0.18), 0.026, paint(0x4a4744, metal=True, rough=0.55)); ore(0.30, -0.52, 0.75, 0.55, 0.10, 40, 21); ore(-1.10, -0.35, 0.42, 0.50, 0.08, 18, 23); grass_round(((-0.9, -0.05, 0.16), (-0.4, -0.05, 0.16), (0.30, -0.52, 0.32), (-1.10, -0.35, 0.22), (1.1, 0.0, 0.15)), 44)


def kerb(i, x, y, turn, g, p): post = i % 6 == 0; place(box((0.23, 0.23, 0.31) if post else (0.39, 0.19, 0.24), (0, 0, 0), paint(PALE[i % 3], kind="ashlar", grain=0.2), 0.03), (x, y, 0.13 if post else 0.10), (0, 0, turn))  # cut to measure, with a thicker one at every sixth
ALP = dict(edge=kerb, step=0.40, rock=tor, turf=(0x6f7450, 0x878a62, 0x9c9d76, 0xacab86), soil_=(0x3f3e35, 0x57554b), stone=GRANITE[:3])
cliff = lambda W, H, high, seed, peaks=(), **k: massif(W, H, high, seed, GRANITE, tor, moss=FROST, **k)
BIG = {"rocks-2x1": lambda: basalt(25, ((-0.55, 0.30, 1.0), (0.70, 0.25, 0.75)), -1.36, 1.36, -0.72, 0.95, 1.15, 0.15), "rocks-2x2": lambda: cliff(2, 2, 1.55, 23, peaks=((0.15, 0.35, 1.0), (-0.55, 0.05, 0.72))), "rocks-2x2b": mine, "rocks-3x2": lambda: cliff(3, 2, 1.7, 25, peaks=((0.40, 0.30, 1.0), (-0.45, 0.25, 0.80), (-0.75, -0.3, 0.5))), "rocks-3x2b": quarry, "rocks-3x3": lambda: cliff(3, 3, 2.1, 28, peaks=((-0.10, 0.35, 1.0), (0.60, 0.05, 0.62), (-0.60, -0.25, 0.55))), "rocks-3x3b": furnace,
       **{k: f for W, H, s in ((2, 2, 14), (3, 3, 19)) for k, f in trees_of("great-tree", W, H, seed=s, greens=(0x1a2a22, 0x33493a, 0x566b56), bark=0x4f463c, ground=(0x3b3126, 0x4a3d2e, 0x57472f, 0x3f4433)).items()}, **hills(41, **ALP), "crates-2x1": ore_train}

GROUNDS = {"plain": bald_rock, "road": paving, "water": lambda: water((0x08121b, 0x0f2431), 0x2c6580, 0.42), "ford": ice, "marsh": slush, "forest": needles, "hill": lambda: highland((0x4b4a42, 0x5e5c53), (0x55603f, 0x66704e, 0x7c8468), GRANITE[:3])}
THINGS = {**set_of_houses(StoneHall, RoundTower), **set_of_houses(SodHall, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": granite, "rocks-2": basalt, "rocks-3": rune_stone, "crates": ore_cart, "crates-2": beer, "crates-3": smithy, "crops": mushroom_bed, "crops-front": lambda: mushroom_bed(True), "trench": lambda: trench(earth=(0x3a3832, 0x4d4a42, 0x5e5b51), wood=OAKEN), "trench-front": lambda: trench(True, earth=(0x3a3832, 0x4d4a42, 0x5e5b51), wood=OAKEN), "rubble": lambda: rubble(0x7b7a74, 0x3a2c20, (0x4b4d4e, 0x55575a, 0x424446)),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lambda n: wall(n, HEWN)), ("low-wall", lambda n: pieces(n, hewn_arm, hewn_middle)), ("hedge", lambda n: hedge(n, JUNIPER, (0x5a6478, 0.07)))) for n in range(16)},
          "detail-1": snow_patch, "detail-2": lambda: pebbles(GRANITE[:3], 24), "detail-3": small_caps, "detail-4": coal, "detail-5": lost_rail, "detail-6": rune_slab, "detail-7": lambda: dry_grass((0x7d8068, 0x8c8d74, 0x6b7058), 26), "detail-8": lambda: puddle((0x5d7078, 0x7d9097), (0x4b4a43, 0x5a5850, 0x3e3d38), 27)}
