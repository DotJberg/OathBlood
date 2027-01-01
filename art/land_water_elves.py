"""The land of the water elves: silver grass and still water, willows, lotus, halls of reed and pearl that stand on posts, and round gates for the moon."""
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
from big import crags, plot, broad_hill, hills, great_tree, trees_of, ring_grass, moss_on
from land_dwarves import grown, colour, tone
from land_tidefolk import coral, hull, ribbon_mesh
from land_saurians import crown_at

SILVER_, WILLOW, REED = (0x47593f, 0x5c6e50, 0x7b8a6a), (0x3f5636, 0x5a7148, 0x7d8f62), (0x7d7448, 0x8c8354, 0x6b633d)
STONE, NACRE, POSTS = (0x6a746e, 0x76807a, 0x5e6863, 0x828b83), (0x30463e, 0x283c37, 0x3a5148, 0x35463e), (0x6e6450, 0x7a705a, 0x605745)
SILK, LOTUS = (0x223c40, 0x3a5450, 0x52363a), (0x742f38, 0x5c2630, 0x84474a)
def pearl(k=0): return paint((0x9a9a90, 0x8f9a94, 0x9a8f8c)[k % 3], rough=0.22)
def smooth_(k=0): return paint(STONE[k % 4], kind="ashlar", grain=0.10)
def post(k=0): return paint(POSTS[k % 3], kind="leather", grain=0.8)


# ---------------------------------------------------------------- ground

def silver_grass():
    """Soft wet grass, silver where the wind turns it, with rushes in loose drifts."""
    h = 0.028 * waves(802, 0.7, 2.4); wind = np.clip(0.5 + 0.7 * waves(803, 0.8, 3.0), 0, 1); land(h, colour(0x2c3a26, 0x3a4930, 0.5 + 0.4 * waves(804, 0.4)), tint_paint(0.95)); lawn(70000, 805, SILVER_[:2], None, 0.075, height=h); lawn(22000, 806, (0x7b8a6a, 0x86937a), 0.8 * wind, 0.085, height=h); lawn(1100, 807, REED, grown(808, 0.5, 1.0, 0.6), 0.16, height=h, lean=0.25, thick=0.009); lawn(420, 809, (0x8f8f86, 0x86788a), grown(810, 0.5, 0.9, 0.8), 0.08, height=h, thick=0.013)


def boards_():
    """A walk of pale boards a hand above the wet."""
    at, edge = slabs(26, 1.1, 811); r = np.random.default_rng(812); wood = np.array([hue(h) for h in (0x716a58, 0x7c7562, 0x68614f, 0x777462)])[r.integers(4, size=at.max() + 1)[at]]; grain = np.repeat(waves(813, 0.05)[:, ::10], 10, 1)[:, :GRID]; top = np.clip(edge / 0.007 - 0.6, 0, 1); C = np.clip(wood * (1 + 0.045 * grain + 0.04 * waves(814, 0.6))[..., None], 0, 1); land(0.020 * top, blend(colour(0x26352f, 0x2f4038, 0.5 + 0.3 * waves(815, 0.4)), C, top), tint_paint(0.8)); lawn(5000, 816, SILVER_, (1 - top) * grown(817, 0.5, 1.0, 0.2), 0.07)


def lagoon():
    """Deep jade, with the sky on it and pads that drift."""
    water((0x081c1c, 0x12302f), 0x587e74, 0.42); flats(46, 823, 0.075, (0x3a5533, 0x455f3c), grown(824, 0.6, 1.0, 0.9), 0.020, 16, 0.06, 0.02)


def sandbank(): ford(0x12302f, (0x625e46, 0x767054, 0x4a4634), 0x7d9f95, STONE[:3])
def lotus_field():
    """Lotus from bank to bank. The mud below is said to be bottomless; the elves say it with pride."""
    marsh((0x343a28, 0x464c33), (0x21443f, 0x33584f), SILVER_, (0x5c7348, 0x6d8354, 0x4d633c), 14000); g = np.clip(0.75 + 0.5 * waves(832, 0.6), 0, 1); flats(620, 833, 0.075, (0x3f6440, 0x4c724a, 0x35573a, 0x5a7c50), g, 0.045, 16, 0.05, 0.03); flats(64, 834, 0.034, LOTUS, g, 0.085, 11, 0, 0.42); flats(64, 834, 0.014, (0x9a8a4a,), g, 0.100, 8)


def leaf_shade(): forest_floor((0x2c3322, 0x3d452d), SILVER_, (0x6b7040, 0x7d7d4c, 0x545f38), 16000, 40000)
def banks(): highland((0x3f4a30, 0x4f5a3b), (0x4a6040, 0x5f7450, 0x7f8f6a), STONE[:3])


# ---------------------------------------------------------------- how they build

def moon(x, y, z, r, lit=False, day=False):
    """A round window with a rim of pearl, and a stalk of reed across it."""
    place([lathe([(0, 0), (r, 0.0)], paint(0x909a9a, glow=0.32) if day else paint(0x4e4630, glow=0.14) if lit else paint(0x16282c, rough=0.15), 36, raw=True), lathe([(r * 0.96, -0.01), (r * 0.96, 0.02), (r * 1.10, 0.035), (r * 1.22, 0.02), (r * 1.24, -0.01)], pearl(1), 36, raw=True)], (x, y - 0.014, z), (90, 0, 0)); m = post(1); [tube([V((x + a, y - 0.024, z - math.sqrt(r * r - a * a))), V((x + a * 0.6, y - 0.026, z)), V((x + a * 1.5, y - 0.024, z + math.sqrt(max(0, r * r - 2.25 * a * a))))], [0.008] * 3, m, seg=6) for a in (-r * 0.45, r * 0.05, r * 0.5)]


def silk(x, y, z, wide, long, hex, seed=0):
    """A strip of silk that hangs, and stirs."""
    n, m = 9, 14; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m)); X = x + u * wide / 2 * (1 - 0.12 * v) + 0.018 * np.sin(3 * v + seed); Y = y - 0.012 - 0.016 * np.sin(5 * u + 2 * v + seed) * v; Z = z - v * long - 0.035 * np.abs(u) * (v > 0.95) * -1; i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); C = np.array(hue(hex)) * (0.92 + 0.16 * np.sin(5 * u + seed))[..., None]; C = blend(C, hue(0x9a9a90), 0.75 * ((v > 0.86) & (v < 0.92))); return solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i, i + 1, i + n + 1, i + n], 1), tint_paint(0.4), tint=np.clip(C, 0, 1).reshape(-1, 3))


class PearlHall(Timbered):
    """Walls of woven reed between pale posts, round windows, and a roof ribbed like the shell of a scallop."""
    wreck = NACRE, (0.13, 0.22, 0.034), "ashlar"
    door_at, panes = (0, 0, 1), ((-1, 0, 1), (0,), (-1, 1))
    stone, wood = STONE, 0x6e6450; FLOOR, UPPER = (0x716a56, 0x7c755f, 0x67604d), (0x7f7a66, 0x757060, 0x888370); edge = (0x33403a, 0x3f4c45); deep_ = 0.17
    def setup(s): super().setup(); s.woods, s.wall = POSTS, paint(0x6f6844, kind="leather", grain=0.9)

    def weave(s, a, b, y, z0, z1, seed, axis=0):
        """Mats of split reed, over and under."""
        w, h = 0.105, 0.052; n, m = max(1, round((b - a) / w)), max(1, round((z1 - z0) / h)); P = [(a + (i + 0.5) * (b - a) / n, z0 + (j + 0.5) * (z1 - z0) / m, (i + j) % 2) for i in range(n) for j in range(m)]; many([(u, y - 0.010 * e, v) if axis == 0 else (y, u, v) for u, v, e in P], ((b - a) / n + 0.004, 0.022, (z1 - z0) / m - 0.006) if axis == 0 else (0.022, (b - a) / n + 0.004, (z1 - z0) / m - 0.006), REED, turn=0.6, seed=seed, kind="leather", grain=0.9, bevel=0.008)

    def front(s, f, z, high, cut):
        foot = min(s.deep_, high - 0.05) if f == 0 else 0.0
        if f == 0: box((2 * s.x1 - 0.04, 0.05, z + foot + 0.02), (0, s.y0 + 0.13, (z + foot) / 2 - 0.02), paint(0x101a18), 0); n = 4 * s.W + 1; [tube([V((x, s.y0 + 0.05, -0.03)), V((x, s.y0 + 0.05, z + foot))], [0.052, 0.046], post(i), seg=14, n=1) for i, x in enumerate(np.linspace(s.x0 + 0.06, s.x1 - 0.06, n)) if abs(x - s.door) > 0.33]; [wooden([((a + b) / 2, s.y0 + 0.035, z + foot)], (b - a, 0.12, 0.065), POSTS, seed=2) for a, b in s.runs(0, 0.28)]
        for a, b in s.runs(f, 0.27): box((b - a, WALL - 0.04, high - foot), ((a + b) / 2, s.front_y + 0.018, z + foot + (high - foot) / 2), s.wall, 0); s.weave(a, b, s.y0 + 0.030, z + foot + 0.03, z + high - 0.02, s.seed + f + int(9 * a) % 50)
        for i, x in enumerate(sorted({s.x0 + 0.05, s.x1 - 0.05, *(x + TILE / 2 for x in s.tiles[:-1])})): tube([V((x, s.y0 + 0.020, z + foot - 0.02)), V((x, s.y0 + 0.020, z + high))], [0.058, 0.052], post(i), seg=16, n=1); cut or ball((x, s.y0 + 0.012, z + high - 0.05), (0.075, 0.07, 0.050), pearl(i))
        if f and not cut: wooden([(0, s.y0 + 0.010, z)], (2 * s.x1 + 0.04, 0.11, 0.085), POSTS, seed=4)
        if cut: return
        wooden([(0, s.y0 + 0.008, z + high - 0.03)], (2 * s.x1, 0.09, 0.07), POSTS, seed=5); [moon(x, s.y0, z + 0.62, 0.165, (3 * i + 2 * f + s.W) % 4 == 0) for i, x in enumerate(s.bays(f))]
        f and [silk(x + TILE / 2, s.y0 - 0.055, z + 0.02, 0.20, 0.62, SILK[(i + s.W) % 2], i) for i, x in enumerate(s.tiles[:-1])]
        if f == 0: s.doorway(z)

    def doorway(s, z):
        x, y = s.door, s.y0; box((0.54, 0.03, 1.02), (x, y + 0.06, z + 0.51), paint(0x122022), 0); q = np.linspace(0, 6.283, 60); R = 0.47; c = z + 0.50; tube([V((x + 0.80 * R * math.sin(a), y - 0.020, c - 1.07 * R * math.cos(a))) for a in q if c - 1.07 * R * math.cos(a) > 0.0], [0.050] * sum(c - 1.07 * R * math.cos(a) > 0.0 for a in q), pearl(1), seg=12, n=1); [silk(x + k * 0.155, y + 0.028, z + 0.93, 0.27, 0.90, SILK[0], 2 + k) for k in (-1, 1)]; ball((x, y - 0.04, c + 1.07 * R + 0.015), 0.055, pearl(0)); spandrel(x, y + 0.015, z, [(u, 0.50 + 1.07 * R * math.sqrt(1 - (u / (0.80 * R)) ** 2)) for u in np.linspace(-0.27, 0.27, 15)], STOREY - 0.05, s.wall, 0.275); s.step()

    def step(s): wooden([(s.door, s.y0 - 0.075 + 0.06 * i, 0.03 + 0.045 * i) for i in range(2)], [(0.80, 0.10, 0.05), (0.66, 0.10, 0.05)], POSTS, seed=1)
    def sides(s, z, f): [(box((WALL - 0.05, s.y1 - s.y0 - 0.12, LOW - 0.02), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), s.wall, 0), wooden([(k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW)], (WALL, s.y1 - s.y0 - 0.06, 0.05), POSTS, seed=3), [tube([V((k * (s.x1 - WALL / 2), y, z)), V((k * (s.x1 - WALL / 2), y, z + LOW + 0.03))], [0.062, 0.058], post(i), seg=12, n=1) for i, y in enumerate(np.linspace(s.y0 + 0.08, s.y1 - 0.08, 2 * s.H + 1))]) for k in (-1, 1)]
    def back(s, z, f):
        y = s.y1 - WALL; box((2 * s.x1, WALL - 0.03, BACK_LOW), (0, s.back_y + 0.01, z + BACK_LOW / 2), s.wall, 0); s.weave(s.x0 + 0.02, s.x1 - 0.02, y + 0.012, z + 0.05, z + BACK_LOW - 0.02, s.seed); wooden([(0, y, z + h) for h in (0.03, BACK_LOW - 0.02)], (2 * s.x1, 0.06, 0.06), POSTS, seed=6); [tube([V((x, y - 0.005, z)), V((x, y - 0.005, z + BACK_LOW))], [0.050, 0.048], post(i), seg=14, n=1) for i, x in enumerate(sorted({s.x0 + 0.12, s.x1 - 0.12, *(x + TILE / 2 for x in s.tiles[:-1])}))]; [moon(x, y - 0.02, z + 0.46, 0.150, day=True) for x in s.bays(f, True)]

    def inside(s, z, f):
        y, wood = s.y1 - WALL, POSTS
        for i, x in enumerate(s.tiles):
            what = ("basin", "tea", "chests")[(i + s.W - 1) % 3] if f == 0 else ("bed", "harp", "bed")[i % 3]
            if what == "basin": lathe([(0.12, 0), (0.10, 0.12), (0.26, 0.20), (0.32, 0.26), (0.28, 0.27), (0, 0.22)], smooth_(1), 40, (x - 0.02, y - 0.34, z), raw=True); ball((x - 0.02, y - 0.34, z + 0.250), (0.27, 0.27, 0.006), paint(0x2a6064, rough=0.12)); lotus(x + 0.05, y - 0.30, z + 0.262, 0.075); rice_jar(x + 0.52, y - 0.18, 0.13, z, 0); rice_jar(x - 0.52, y - 0.17, 0.11, z, 1)
            elif what == "tea": many([(x, y - 0.32, z + 0.17)], (0.62, 0.42, 0.04), POSTS, kind="leather", grain=0.8, bevel=0.012); [box((0.05, 0.36, 0.15), (x + k * 0.24, y - 0.32, z + 0.08), post(1), 0.008) for k in (-1, 1)]; lathe([(0.03, 0), (0.065, 0.04), (0.055, 0.09), (0.02, 0.11), (0, 0.115)], paint(0x3f6a6a, rough=0.25), 24, (x - 0.08, y - 0.30, z + 0.19), raw=True); [lathe([(0.014, 0), (0.030, 0.035), (0.026, 0.035), (0, 0.012)], pearl(0), 18, (x + a, y - b, z + 0.19), raw=True) for a, b in ((0.10, 0.26), (0.18, 0.38))]; [ball((x + k * 0.22, y - 0.70, z + 0.04), (0.15, 0.15, 0.045), paint(SILK[(k + 1) // 2 * 2], rough=0.5)) for k in (-1, 1)]
            elif what == "chests": [lacquer(x + a, y - 0.18, z + b, w, k) for a, b, w, k in ((-0.32, 0, 0.42, 0), (-0.30, 0.21, 0.36, 1), (0.16, 0, 0.36, 1))]; rice_jar(x + 0.55, y - 0.17, 0.12, z, 1)
            elif what == "harp": harp(x - 0.10, y - 0.22, z); ball((x + 0.32, y - 0.36, z + 0.04), (0.16, 0.16, 0.05), paint(SILK[2], rough=0.5))
            else: X = x + (0.28 if i == 0 else -0.08); many([(X, y - 0.27, z + 0.05)], (0.92, 0.50, 0.08), POSTS, kind="leather", grain=0.8, bevel=0.02); box((0.84, 0.44, 0.07), (X, y - 0.27, z + 0.12), paint(0x8a8a7c), 0.03); box((0.52, 0.46, 0.05), (X + 0.14, y - 0.27, z + 0.15), paint(SILK[(i + f) % 3], rough=0.45), 0.02); ball((X - 0.31, y - 0.27, z + 0.17), (0.08, 0.16, 0.04), paint(0x8f8f84))
        s.rugs(z, f); s.way(z, f); [lantern(side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05, z) for k, side in s.along(f)]

    def floor(s, z, f):
        """Mats of rush, each bound in dark cloth, laid so that no four corners meet."""
        if f: return s.boards(z, f)
        w = 0.62
        def draw(X, Y): u, v = X - s.x0, (Y - s.y0) / STRETCH; j = np.floor(v / w); a = u + w * (j % 2); i = np.floor(a / (2 * w)); p, q = a - 2 * w * i, v - w * j; far = np.minimum(q, w - q); end = np.minimum(p, 2 * w - p); C = shades((0x777a56, 0x82845e, 0x6d714f), chance(i, j, s.seed)) * (0.90 + 0.14 * np.abs(np.sin(X * 105)))[..., None]; return np.where((far < 0.030)[..., None], hue(0x31473f), np.where(((end < 0.006) | (far < 0.034))[..., None], hue(0x2c2f24), C)), np.where(end < 0.006, -0.004, 0.002)
        s.paved(z, f, draw, 0.010, grain=0.0)

    def rugs(s, z, f): f and s.blanket(z, f, (0x47676a, 0x868a7a, 0x66566a))
    def chimneys(s): return ()
    def cover(s, r):
        """Rows of round tiles, glazed dark as jade once; by now half of the glaze is off and moss sits in the joints."""
        r.shell(0x141f1c, 0.04); rnd = np.random.default_rng(s.seed)
        for w in r.wings:
            for k in w.slopes:
                n = max(4, round(k.length / 0.155)); per = 9; long = math.hypot(k.run, k.rise); rows = max(3, round(long / 0.21)); f = np.array((0.0, 0.10, 0.55, 0.96)); m = 4 * rows; t = ((np.arange(rows)[:, None] + f) / rows).ravel()[:, None]; row = np.repeat(np.arange(rows), 4); V_, F, C = [], [], []
                for i in range(n):
                    u = np.linspace(0, 1, per); slip = rnd.normal(0, 0.012, rows)[row][:, None]; T = np.broadcast_to(t - 0.05 + slip, (m, per)); shift = rnd.normal(0, 0.006, rows)[row][:, None]; U = np.clip((i + u) / n * k.length + shift, 0, k.length); P = k.at(U.ravel(), T.ravel()); arch_ = np.sin(math.pi * u) ** 0.6; z = r.z + T * k.rise + 0.004 + 0.062 * arch_ + 0.026 * (1 - np.tile(f, rows))[:, None]; ok = np.abs(r.high(P[:, 0], P[:, 1]) - np.clip(T.ravel(), -0.05, 1) * k.rise) < 0.05; q = (np.arange(m - 1)[:, None] * per + np.arange(per - 1)).ravel(); q = np.stack([q, q + 1, q + per + 1, q + per], 1); F.append(q[ok[q].sum(1) > 2] + len(V_) * per * m); V_.append(np.column_stack([P, z.ravel()]))
                    X, Y = P.T.reshape(2, m, per); c = np.array([hue(h) for h in NACRE])[rnd.integers(4, size=rows)][row][:, None] * rnd.uniform(0.75, 1.15, rows)[row][:, None, None]; c = np.broadcast_to(c, (m, per, 3)); worn_ = np.sin(1.9 * X + s.seed) + np.sin(1.4 * Y + 2 * s.seed) + 0.8 * np.sin(6 * X + 4 * Y); c = blend(c, hue(0x6a6a5a), 0.55 * np.clip(worn_ - 0.7 + 0.5 * rnd.normal(size=rows)[row][:, None], 0, 1)); c = blend(c, hue(0x46502c), np.clip(-worn_ - 0.6, 0, 1) * (1 - arch_ * 0.6)); C.append((c * (0.35 + 0.65 * arch_)[None, :, None] * (0.62 + 0.38 * np.tile(np.minimum(1, f * 4 + 0.5), rows))[:, None, None]).reshape(-1, 3))
                solid(np.concatenate(V_), np.concatenate(F), tint_paint(0.5), tint=np.clip(np.concatenate(C), 0.003, 1))
            (a, b), (c, d) = w.ridge(); n = 14; e = np.linspace(-0.06, 1.06, n) if w.axis == "x" else np.linspace(-0.03, 1.0, n); tube([V((a + (c - a) * t, b + (d - b) * t, r.z + w.rise + 0.055 + 0.13 * abs(2 * t - 1) ** 5)) for t in e], [0.055] * n, smooth_(2), seg=12, n=1)
    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); r.edges(post(1), 0.055)
        for w in r.wings:
            if w.axis == "y": r.gable(w, s.y0 + 0.045, s.wall); moon(w.c, s.y0 + 0.03, z + w.rise * 0.40, w.rise * 0.21, True); wooden([(w.c, s.y0 + 0.0, z + 0.01)], (2 * w.half - 0.06, 0.10, 0.075), POSTS, seed=7)


def lotus(x, y, z, r, k=0): [place(ball((0, 0, 0), (r * 0.30, r * 0.12, r * 0.62), paint(LOTUS[(k + j) % 3], rough=0.5)), (x + math.cos(q) * r * d, y + math.sin(q) * r * d, z + r * h), (0, t, math.degrees(q))) for j, (d, h, t, n) in enumerate(((0.62, 0.30, 62, 8), (0.36, 0.48, 34, 6), (0.12, 0.55, 12, 3))) for q in np.arange(n) * 6.283 / n + 0.3 * j]; ball((x, y, z + r * 0.42), (r * 0.2, r * 0.2, r * 0.16), paint(0x9a8a3a))
def rice_jar(x, y, r, z=0.0, k=0): lathe([(r * 0.6, 0), (r, r * 0.7), (r * 1.02, r * 1.2), (r * 0.62, r * 1.85), (r * 0.60, r * 2.0), (r * 0.70, r * 2.05), (0, r * 2.0)], paint((0x3f6462, 0x6a7468, 0x4a5a6a)[k % 3], rough=0.3), 36, (x, y, z), raw=True); ball((x, y, z + 2.02 * r), (r * 0.66, r * 0.66, r * 0.16), paint(0x8a8468, kind="leather", grain=0.5))
def lacquer(x, y, z, w, k=0): m = paint((0x2f5458, 0x5a3f4a)[k % 2], rough=0.25); box((w, 0.27, 0.19), (x, y, z + 0.10), m, 0.012); box((w + 0.02, 0.29, 0.05), (x, y, z + 0.185), m, 0.018); [ball((x + a * w * 0.32, y - 0.140, z + 0.11), (0.024, 0.008, 0.024), pearl(j)) for j, a in enumerate((-1, 0, 1))]
def lantern(x, y, z): tube([V((x, y, z)), V((x, y, z + 0.46)), V((x, y - 0.06, z + 0.52))], [0.014] * 3, post(0), seg=8); ball((x, y - 0.07, z + 0.42), (0.060, 0.060, 0.075), paint(0xa89a68, glow=0.75, rough=0.5)); [lathe([(0.024, -0.01), (0.034, 0), (0.024, 0.01)], post(2), 16, (x, y - 0.07, z + h), raw=True) for h in (0.35, 0.49)]
def harp(x, y, z): t = np.linspace(0, 1, 16); m = post(1); P = [V((x - 0.20 + 0.46 * a, y, z + 0.08 + 0.62 * math.sin(math.pi * (0.18 + 0.62 * a)) * (1 - 0.15 * a))) for a in t]; tube(P, [0.026] * 16, m, seg=10, n=1); tube([V((x - 0.20, y, z + 0.30)), V((x - 0.10, y, z + 0.03)), V((x + 0.26, y, z + 0.36))], [0.035, 0.05, 0.022], m, seg=12); [beam((x - 0.14 + 0.040 * i, y, z + 0.06 + 0.032 * i), P[2 + int(1.2 * i)], 0.004, pearl(0), 0) for i in range(9)]


class ReedHouse(PearlHall):
    """Bundles of reed bent over and tied: a house that can be moved by its owners when they have quarrelled with the river."""
    door_at, panes = (0, 1, 0), ((0,), (-1, 1))
    def cover(s, r):
        r.straw(REED, s.seed, 0.10, 1500, 0x55653f); m = paint(0x7d7448, kind="leather", grain=1.0); rope_ = paint(0x4a4a3a)
        for w in r.wings:  # the bundles show on the coat like ribs
            for k in w.slopes[:2]:
                n = max(2, round(k.length / 0.62))
                for i in range(n):
                    u = (i + 0.5) / n * k.length; t = np.linspace(0.0, 1, 9); ok = r.spots(k, w, np.full(9, u), t); P = [V((*k.at(np.array(u), np.array(a)), r.z + a * k.rise + 0.115)) for a in t[ok]]
                    if len(P) > 2: tube(P, [0.055] * len(P), m, seg=10, n=1); [tube([p + V((0, 0, 0.012)), p + V((0.02 * k.n[0] + 0.001, 0.02 * k.n[1], 0.012 + 0.02 * k.rise / k.run))], [0.062, 0.062], rope_, seg=10, n=1) for p in P[1::2]]
    def front(s, f, z, high, cut):
        super().front(f, z, high, cut); m = paint(0x7d7448, kind="leather", grain=1.0)
        if not cut: [(tube([V((x + a, s.y0 - 0.020 - 0.018 * (a == 0), z - 0.03 if f else -0.03)), V((x + a, s.y0 - 0.020 - 0.018 * (a == 0), z + high))], [0.040, 0.036], m, seg=10, n=1), [ball((x, s.y0 - 0.028, z + h), (0.082, 0.050, 0.018), paint(0x4a4a3a)) for h in (0.20, 0.55, 0.90)]) for x in (s.x0 + 0.07, s.x1 - 0.07, *(x + TILE / 2 for x in s.tiles[:-1])) for a in (-0.038, 0.038, 0.0)]


class LotusTower(PearlHall):
    """One room on each floor, and at the top a flower of stone that is about to open. It has been about to for nine hundred years."""
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def front(s, f, z, high, cut):
        for a, b in s.runs(f, 0.26): stonework(STONE, s.seed + f + int(9 * a), a, b, s.front_y, -0.02 if f == 0 else z, high + (0.02 if f == 0 else 0), WALL + 0.02, 0.137, 0.30)
        if cut: return
        if f: tube([V((s.x0 - 0.02, s.y0 - 0.010, z)), V((s.x1 + 0.02, s.y0 - 0.010, z))], [0.045, 0.045], pearl(1), seg=12, n=1)
        s.doorway(z) if f == 0 else moon(0, s.y0 - 0.005, z + 0.58, 0.19, f == 1)
    def roof(s, z):
        m, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.03, (s.y1 - s.y0) / 2 + 0.03; box((2 * X, 2 * Y, 0.09), (0, m, z + 0.01), smooth_(1), 0.03)
        for j, (n, r, h, wide, lean) in enumerate(((10, 0.60, 0.52, 0.27, 0.36), (8, 0.42, 0.74, 0.25, 0.12), (5, 0.22, 0.92, 0.20, 0.0))):
            for i in range(n):
                q = (i + 0.5 * (j % 2)) / n * 6.283 + 0.157 * (j == 0) + 1.571; nu, nv = 11, 14; v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(-1, 1, nu), indexing="ij"); half = wide * np.sin(math.pi * (0.16 + 0.84 * v)) ** 0.7 * (1 - 0.25 * v); out = r * (0.72 + 0.55 * np.sin(math.pi * 0.55 * v) - 0.55 * v ** 2 * (1 - lean)) - 0.10 * u * u; c, d = math.cos(q), math.sin(q); XX = c * out - d * u * half; YY = (d * out + c * u * half) * 1.32; a = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); col = blend(np.broadcast_to(np.array(hue(NACRE[(i + j) % 3])) * 0.88, (*u.shape, 3)), hue(0x6a6456), 0.7 * np.clip(v * 1.5 - 0.6, 0, 1)); col = col * (0.92 + 0.10 * np.cos(9 * u))[..., None]
                solid(np.stack([XX, m + YY, z + 0.04 + h * v], -1).reshape(-1, 3), np.stack([a, a + 1, a + nu + 1, a + nu], 1), tint_paint(0.35), tint=np.clip(col, 0, 1).reshape(-1, 3)).modifiers.new("t", "SOLIDIFY").thickness = 0.02
        ball((0, m, z + 0.92), 0.11, pearl(0)); [silk(x, s.y0 - 0.06, z - 0.02, 0.17, 0.50, SILK[0], i) for i, x in enumerate((-0.48, 0.48))]
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); rice_jar(s.x1 - 0.27, y - 0.17, 0.12, z, f); ball((0.05, y - 0.50, z + 0.04), (0.15, 0.15, 0.045), paint(SILK[f % 3], rough=0.5))


# ---------------------------------------------------------------- what grows

def trails(S, seed, greens=WILLOW, each=46, leaf=0.024):
    """Willow twigs that hang from the places S (x, y, z, how long), with narrow leaves along them."""
    r = np.random.default_rng(seed); S = np.asarray(S, float); n = len(S); t = np.linspace(0, 1, 7)[None]; a = r.uniform(0, 6.283, (n, 1)); line = lambda t: np.stack([S[:, :1] + 0.045 * np.sin(3.2 * t + a) * t, S[:, 1:2] - 0.03 * t, S[:, 2:3] - S[:, 3:4] * t], -1); strands_object(line(t), hair_paint(0x6b6a3f), 0.0045); u = r.uniform(0.02, 1, (n, each)); P = line(u) + r.normal(0, 0.014, (n, each, 3)); N = np.stack([r.normal(0, 0.8, (n, each)), np.full((n, each), -0.8), r.uniform(0.1, 0.9, (n, each))], -1); leafy(P.reshape(-1, 3), N.reshape(-1, 3), leaf, greens, seed, wild=0.4)


def willow(x, y, high, seed, greens=WILLOW, wide=0.30):
    """A trunk that divides early, boughs that rise and give up, and curtains of leaves nearly to the ground."""
    rnd = random.Random(seed); m = paint(0x5f5642, kind="leather", grain=0.95); fork = high * 0.36; tube([V((x, y, -0.02)), V((x + 0.03, y, fork * 0.5)), V((x + 0.01, y, fork))], [high * 0.036, high * 0.028, high * 0.026], m, seg=16); [tube([V((x, y, 0.12)), V((x + 0.16 * math.cos(q), y + 0.16 * math.sin(q), -0.01))], [0.045, 0.012], m, seg=8, n=2) for q in (0.5, 2.0, 3.4, 5.0)]; S = []
    for i in range(11):
        q = i * 2.399 + seed; far = high * wide * rnd.uniform(0.55, 1.0) * (0.55 + 0.45 * (i % 3 > 0)); top = high * rnd.uniform(0.80, 0.98) * (1.0 - 0.14 * far / (high * wide)); a, b, c = V((x + 0.01, y, fork)), V((x + 0.55 * far * math.cos(q), y + 0.55 * far * math.sin(q), top)), V((x + far * math.cos(q), y + far * math.sin(q), top - high * 0.09)); tube([a, a.lerp(b, 0.55) + V((0, 0, 0.06)), b, c], [high * 0.017, high * 0.012, high * 0.007, 0.004], m, seg=8)
        for j in range(17): t = rnd.uniform(0.25, 1.05); p = a.lerp(b, 0.45 + 0.55 * min(1, t / 0.6)) if t < 0.6 else b.lerp(c, (t - 0.6) / 0.4); z = p.z + rnd.uniform(-0.02, 0.10); S.append((p.x + rnd.gauss(0, 0.075), p.y + rnd.gauss(0, 0.075), z, min(z - rnd.uniform(0.35, 0.75), high * rnd.uniform(0.26, 0.55))))
        for j in range(16): p = a.lerp(b, rnd.uniform(0.7, 1.0)).lerp(c, rnd.uniform(0, 0.8)); z = p.z + rnd.uniform(0.05, 0.15); S.append((p.x + rnd.gauss(0, 0.11), p.y + rnd.gauss(0, 0.11), z, z - rnd.uniform(0.14, 0.34)))  # its crown
    trails(S, seed, greens)


def reeds_(x, y, high, seed, count=17):
    """Giant reed: jointed stems, long leaves and a plume that every wind wants to comb."""
    r = np.random.default_rng(seed); m = [paint(h, kind="leather", grain=0.3) for h in (0x6d7a48, 0x7d8452, 0x5f6e42)]; L, half, col, plume = [], [], [], []
    for i in range(count):
        a, b = r.normal(0, 0.13, 2); h = high * r.uniform(0.66, 1.0); top = np.array((x + a * 1.7 + r.normal(0, 0.07), y + b * 1.3, h)); foot = np.array((x + a, y + b, -0.01)); tube([V(foot), V((foot + top) / 2 + (0.02, 0, 0)), V(top)], [0.015, 0.012, 0.005], m[i % 3], seg=8, n=3)
        for j in range(7): t = 0.16 + 0.11 * j + r.uniform(-0.03, 0.03); q = r.uniform(0, 6.283); p = foot + (top - foot) * t; s_ = np.linspace(0, 1, 7)[:, None]; long = r.uniform(0.28, 0.46); L.append(p + s_ * np.array((math.cos(q) * long * 0.8, math.sin(q) * long * 0.6, long * 0.75)) - s_ ** 2.2 * np.array((0, 0, long * 0.85))); half.append(0.015 * np.sin(math.pi * np.clip(0.18 + 0.82 * s_[:, 0], 0, 1))); col.append(hue(((0x4f6a3e, 0x63784a, 0x7a8757))[r.integers(3)]))
        n = 46; t = r.uniform(0, 1, n)[:, None]; root_ = top - (0, 0, 0.02) + t * (0.02, 0, 0.26); d = np.stack([r.uniform(0.0, 0.10, n), r.normal(0, 0.03, n), r.uniform(0.0, 0.05, n)], 1) * (1.15 - t); plume.append(np.stack([root_, root_ + d * 0.6 + (0, 0, 0.02), root_ + d * 1.2 - (0, 0, 0.012)], 1))
    ribbon_mesh(np.array(L), np.array(half), np.array(col)); strands_object(np.concatenate(plume), hair_paint(0x8a8068), 0.0075)


def forest(): woods(((willow, -0.18, 0.62, 3.00), (willow, 0.46, 0.10, 2.35, dict(wide=0.24))), 153, (), (), SILVER_); reeds_(-0.56, -0.38, 1.0, 3, 6)
def forest_2(): woods(((reeds_, -0.42, 0.56, 2.55), (reeds_, 0.10, 0.92, 2.90), (reeds_, 0.52, 0.36, 2.45), (reeds_, -0.10, -0.22, 2.00, dict(count=13)), (reeds_, 0.52, -0.42, 1.45, dict(count=9))), 154, (), (), SILVER_)
def forest_3(): woods(((willow, 0.26, 0.72, 3.10, dict(greens=(0x4a5f3a, 0x6b7c4c, 0x8c9864))), (reeds_, -0.52, 0.40, 2.10, dict(count=13)), (reeds_, -0.40, -0.36, 1.50, dict(count=9))), 155, ((0.54, -0.46, 0.15),), (), SILVER_)
def rice(front=False): wheat(front, (0x56704a, 0x688058, 0x47603f), 0.64, 3200, 79, ears=(0x8a8656, 0x7d7c4e, 0x969064), big=1.2)
def rushes(sides): hedge(sides, (0x3b5440, 0x587158, 0x7c9078), (0x9a9a90, 0.045))
def lagoon_wall(sides): wall(sides, ((0x65706a, 0x707b74, 0x59645f, 0x7b857d, 0x6a746c), (0x848c84, 0x8e958c, 0x787f78), (0x47534f, 0x505d58, 0x3f4a47)))


def bundle(a, b, r, seed, hexes=REED):
    """Reed in a thick roll, with its stalks showing."""
    a, b = np.array(a, float), np.array(b, float); m = paint(hexes[2], kind="leather", grain=1.0); tube([V(a), V(b)], [r * 0.95] * 2, m, seg=18, n=1, round_ends=False); g = np.random.default_rng(seed); n = int(190 * r / 0.12); q = g.uniform(0, 6.283, n); up = np.array((0, 0, 1.0)); e = (b - a) / np.linalg.norm(b - a); s_ = np.cross(e, up); c = np.cos(q)[:, None] * s_ + np.sin(q)[:, None] * up; t = np.linspace(0, 1, 3)[None, :, None]; [strands_object((a + c * r)[k][:, None] + t * (b - a), hair_paint(h), 0.0085) for i, h in enumerate(hexes) for k in (np.arange(n) % 3 == i,)]


def roll_arm(axis, way, reach):
    """Three rolls of reed, two below and one above, staked and tied: soft to look at, and arrows stay in it."""
    L = (reach or LENGTH[axis] / 2) + 0.006; at = lambda u, v, z: tuple(along(axis, u * way, v, z)); [bundle(at(0, v, z), at(L, v, z), 0.128, 7 + i + 3 * axis) for i, (v, z) in enumerate(((-0.115, 0.13), (0.115, 0.13), (0.0, 0.345)))]; n = 2 if axis == 0 else 3; step = LENGTH[axis] / 2 / n
    for i in range(n):
        u = (i + 0.5) * step
        if u + 0.05 > L: continue
        c = 0.345; tube([V(at(u, 0.140 * math.cos(q), c + 0.140 * math.sin(q))) for q in np.linspace(0, 6.283, 22)], [0.014] * 22, paint(0x3f5f5e, kind="leather"), seg=6, n=1); [tube([V(at(u + 0.02, k * 0.235, -0.02)), V(at(u + 0.02, k * 0.215, 0.46))], [0.026, 0.022], post(i), seg=10, n=1) for k in (-1, 1)]
    grass_line(axis, 0, (L + 0.03) * way, 0.25, 150, 590 + 2 * axis + way)


def roll_middle(sides):
    if not straight(sides) or not sides:
        for x in ((-0.44, 0.44) if not sides else (0,)): tube([V((x, 0, -0.02)), V((x, 0, 0.56))], [0.155, 0.135], post(1), seg=20, n=1); lathe([(0.19, 0.50), (0.20, 0.54), (0.17, 0.57), (0, 0.57)], smooth_(3), 28, (x, 0, 0), raw=True); lotus(x, 0, 0.57, 0.12)


# ---------------------------------------------------------------- what lies about

def coral_rocks(): rocks_group(STONE[:3], 107, rock=river_stone, at=((-0.22, 0.20, 0.42, (0.46, 0.40, 0.66)), (0.28, 0.30, 0.28, (0.36, 0.32, 0.46)), (0.50, -0.04, 0.14, (0.28, 0.25, 0.24)), (-0.48, -0.10, 0.12, (0.26, 0.22, 0.20)), (0.16, -0.30, 0.07, (0.24, 0.18, 0.14)), (-0.60, -0.20, 0.06, (0.18, 0.16, 0.12)))); bpy.context.view_layer.update(); moss_on(rocks_in(), 200, (0x4a6040, 0x5f7450, 0x7f8f6a), 5, 0.04, 0.05); [coral(x, y, h, i + 5, hexes=((0x6b5450, 0x5c4542), (0x7a8f88, 0x6b807a))[i % 2], z=z, depth=3) for i, (x, y, z, h) in enumerate(((-0.56, -0.24, 0.10, 0.44), (0.16, -0.32, 0.05, 0.38), (0.58, -0.10, 0.12, 0.40), (-0.02, 0.05, 0.62, 0.30)))]
def moon_gate(seed=108):
    """A ring of stone. On one night of the year the moon stands exactly in it, and everybody has to stay up."""
    voussoirs(0.20, 0.70, 0.55, 0.115, seed, gone=(7, 8, 9)); box((0.96, 0.44, 0.16), (0, 0.20, 0.06), smooth_(3), 0.045, (0, 1.2, 0)); box((0.62, 0.34, 0.10), (-0.02, 0.20, 0.17), smooth_(0), 0.035, (0, -1, 2)); [box((0.22, 0.27, 0.24), at, smooth_(i), 0.04, turn) for i, (at, turn) in enumerate((((0.50, -0.20, 0.10), (12, 24, 30)), ((-0.42, -0.24, 0.08), (0, 74, -18)), ((-0.16, -0.36, 0.07), (8, 10, 50))))]; [o.__setitem__("rock", 1) for o in bpy.context.scene.objects if o.type == "MESH"]; bpy.context.view_layer.update(); moss_on(rocks_in(), 170, (0x3f4c28, 0x4d5a30, 0x35432a), 5, 0.035, 0.62); reeds_(0.66, 0.30, 0.85, 4, 5); grass_round(((-0.4, 0.05, 0.25), (0.4, 0.05, 0.25), (0, -0.02, 0.3), (0.5, -0.2, 0.14), (-0.42, -0.24, 0.14)), seed)


def heron(x, y, z, s, m, dark, turn=0):
    """A heron of stone, that has not moved since it was made. The living ones do it nearly as well."""
    o = [tube([V((k * 0.055, 0.0, 0.0)), V((k * 0.055, 0.015, 0.34)), V((k * 0.045, 0.02, 0.66))], [0.020, 0.016, 0.026], m, seg=10) for k in (-1, 1)]; o.append(tube([V((-0.34, 0.03, 0.60)), V((-0.16, 0.02, 0.74)), V((0.06, 0.0, 0.84)), V((0.20, 0, 0.92))], [(0.03, 0.02), (0.13, 0.12), (0.15, 0.14), (0.06, 0.06)], m, seg=20)); o.append(tube([V((0.16, 0, 0.90)), V((0.30, 0, 1.02)), V((0.22, 0, 1.18)), V((0.16, 0, 1.32)), V((0.24, 0, 1.42))], [0.065, 0.045, 0.036, 0.032, 0.046], m, seg=14)); o.append(tube([V((0.24, 0, 1.42)), V((0.40, 0, 1.40)), V((0.58, 0, 1.35))], [0.046, 0.024, 0.005], dark, seg=12)); o.append(tube([V((0.22, 0, 1.46)), V((0.08, 0, 1.46)), V((-0.06, 0, 1.38))], [0.018, 0.012, 0.003], dark, seg=8)); o.append(ball((0.265, -0.040, 1.435), 0.012, paint(0x1a1f1e))); [o.append(tube([V((-0.05, k * 0.12, 0.84)), V((-0.22, k * 0.13, 0.72)), V((-0.42, k * 0.07, 0.56))], [(0.05, 0.03), (0.075, 0.03), (0.01, 0.01)], dark, seg=12)) for k in (-1, 1)]; e = bpy.data.objects.new("heron", None); bpy.context.collection.objects.link(e)
    for p in o: p.parent = e
    e.location, e.rotation_euler, e.scale = (x, y, z), (0, 0, math.radians(turn)), (s, s, s); return e


def stone_heron(seed=109): lathe([(0.46, 0), (0.44, 0.12), (0.34, 0.16), (0.32, 0.26), (0, 0.27)], smooth_(1), 10, (0, 0.18, 0), raw=True); heron(-0.03, 0.18, 0.26, 0.98, smooth_(3), smooth_(0), -14); boulder((-0.52, 0.0, 0.08), (0.18, 0.18, 0.18), 3, smooth_(0), 1.0); boulder((0.50, -0.10, 0.07), (0.16, 0.16, 0.16), 4, smooth_(2), 1.0); reeds_(-0.60, 0.22, 0.95, 2, 6); coral(0.60, 0.12, 0.36, 7, hexes=(0x6b5450,), depth=3); grass_round(((0, 0.05, 0.42), (-0.52, 0, 0.18), (0.5, -0.1, 0.16)), seed)


def rice_store(seed=1): rice_jar(-0.44, 0.16, 0.21, 0, 0); rice_jar(0.02, 0.20, 0.22, 0, 1); rice_jar(0.46, 0.12, 0.18, 0, 2); [sack(x, y, s, paint(h), i, 0.0) for i, (x, y, s, h) in enumerate(((-0.20, -0.18, 0.26, 0x7d7a62), (0.24, -0.20, 0.24, 0x858268)))]; grass_round(((-0.44, 0.12, 0.22), (0.02, 0.16, 0.22), (0.46, 0.08, 0.19), (-0.2, -0.2, 0.16), (0.24, -0.22, 0.15)), 121)
def silks(seed=2):
    """Bolts of silk on their way to people who will spill soup on them."""
    lacquer(-0.36, 0.14, 0, 0.56, 0); lacquer(0.26, 0.16, 0, 0.50, 1); lacquer(-0.34, 0.14, 0.21, 0.44, 1); [tube([V((0.06, 0.06 + 0.11 * i, 0.27)), V((0.50, 0.06 + 0.11 * i, 0.27))], [0.052, 0.052], paint(SILK[i], rough=0.35), seg=18, n=1, round_ends=False) for i in range(3)]; [tube([V((0.10, 0.115 + 0.11 * i, 0.36)), V((0.46, 0.115 + 0.11 * i, 0.36))], [0.052, 0.052], paint((0x7d8a7c, 0x4a6f86)[i], rough=0.35), seg=18, n=1, round_ends=False) for i in range(2)]; [tube([V((-0.30 + 0.04 * i, -0.24 - 0.10 * i, 0.055)), V((0.18 + 0.04 * i, -0.20 - 0.10 * i, 0.055))], [0.054, 0.054], paint(SILK[(i + 1) % 3], rough=0.35), seg=18, n=1, round_ends=False) for i in range(2)]; lantern(0.62, -0.06, 0); grass_round(((-0.36, 0.0, 0.3), (0.26, 0.02, 0.28), (-0.04, -0.3, 0.26)), 122)
def fish_baskets(seed=3):
    for i, (x, y, r) in enumerate(((-0.42, 0.14, 0.23), (0.10, 0.18, 0.22), (0.54, 0.04, 0.17))): lathe([(r * 0.85, 0), (r, r * 0.5), (r * 0.80, r * 1.05), (r * 0.62, r * 1.25), (r * 0.70, r * 1.35), (r * 0.58, r * 1.33), (0, r * 0.8)], paint(REED[i], kind="leather", grain=1.0), 32, (x, y, 0), wobble=lambda q, k: 1 + 0.03 * math.sin(20 * q), raw=True); [tube([V((x + c * r * 0.98 * math.cos(q), y + c * r * 0.98 * math.sin(q), h * r)) for q in np.linspace(0, 6.283, 30)], [0.012] * 30, paint(0x4a4a34), seg=6, n=1) for c, h in ((0.98, 0.35), (0.93, 0.80))]
    [place([ball((0, 0, 0), (0.11, 0.030, 0.045), paint((0x6f8488, 0x7d8a84, 0x86706a)[i % 3], rough=0.25)), mesh([(0.09, 0, 0), (0.17, 0, 0.045), (0.17, 0, -0.045)], [(0, 1, 2)], paint(0x55696c), smooth=False)], (x, y, 0.05), (80, 0, t)) for i, (x, y, t) in enumerate(((-0.12, -0.20, 15), (0.06, -0.27, -10), (0.24, -0.20, 30), (0.02, -0.12, 170)))]; beam((-0.62, -0.32, 0.03), (0.44, -0.40, 0.03), 0.030, post(1)); grass_round(((-0.42, 0.08, 0.23), (0.1, 0.12, 0.22), (0.54, 0.0, 0.17)), 123)


def lily(seed=1): cluster(80, 0.8, 0.9, seed, SILVER_, 0.07); [ball((x, y, 0.016), (r, r * 1.05, 0.008), paint((0x3f6440, 0x4c724a)[i % 2])) for i, (x, y, r) in enumerate(((-0.08, 0.04, 0.12), (0.11, -0.05, 0.10), (0.02, 0.16, 0.08)))]; lotus(-0.02, 0.02, 0.02, 0.085)
def dragonfly(seed=2): cluster(130, 0.6, 0.7, seed, SILVER_, 0.09); tube([V((0, 0, 0)), V((0.02, 0, 0.14)), V((0.05, 0, 0.27))], [0.006, 0.005, 0.004], post(0), seg=6); tube([V((0.0, -0.02, 0.285)), V((0.09, -0.02, 0.300)), V((0.17, -0.02, 0.310))], [0.016, 0.011, 0.006], paint(0x2f6a78, rough=0.25), seg=10); ball((-0.015, -0.02, 0.285), 0.020, paint(0x3f7a5a, rough=0.2)); [place(ball((0, 0, 0), (0.024, 0.095, 0.003), paint(0x8fa39f, rough=0.15)), (0.02 + 0.045 * j, -0.02 + k * 0.09, 0.305), (0, 0, k * (12 - 24 * j))) for k in (-1, 1) for j in (0, 1)]
def pearl_shell(seed=3): cluster(80, 0.6, 0.7, seed, SILVER_, 0.06); from land_tidefolk import scallop; scallop((0, 0.04, 0.01), 0.13, (-20, 0, 8), 1); scallop((0, -0.02, 0.02), 0.13, (-86, 0, 8), 3); ball((0.0, -0.07, 0.045), 0.026, pearl(0))
def frog(seed=4): cluster(110, 0.7, 0.8, seed, SILVER_, 0.07); m = paint(0x4a7040, rough=0.35); ball((0, 0.02, 0.055), (0.062, 0.085, 0.045), m); ball((0, -0.05, 0.080), (0.048, 0.045, 0.034), m); [(ball((k * 0.030, -0.062, 0.110), 0.016, m), ball((k * 0.032, -0.074, 0.112), 0.009, paint(0x14160f)), ball((k * 0.068, 0.06, 0.030), (0.026, 0.055, 0.026), m), ball((k * 0.060, -0.055, 0.014), (0.022, 0.03, 0.010), m)) for k in (-1, 1)]
def tuft_(seed=5): reeds_(0, 0, 0.62, seed, 7); cluster(80, 0.6, 0.7, seed, SILVER_, 0.07)


# ---------------------------------------------------------------- big things

def pool_(p, x, y, a, b, seed, around=()):
    """Still water, deep jade, with stones at its rim: here a few together, there none."""
    pond(x, y, a, b, seed, (0x061414, 0x14302d), 0x5c8076, around=around); rnd = random.Random(seed); k = round((a + b) * 6.5)
    for i, t in enumerate(np.linspace(0, 6.283, k + 1)[:-1]):
        if math.sin(2 * t + seed) + 0.6 * math.sin(5 * t) > -0.35: s = rnd.uniform(0.6, 1.25); boulder((x + math.cos(t) * a * 1.04, y + math.sin(t) * b * 1.04, 0.04), (0.17 * s, 0.20 * s, 0.14 * s), seed + i, smooth_(i), 1.0)


def leaf_(x, y, z, r, seed, dish=0.0, lean=(0, 0)):
    """A leaf of the lotus: veins from the middle, a slit, a rim that waves and browns. With `dish` it stands up on its stalk like a bowl."""
    g = random.Random(seed); n, m = 48, 9; q, t = np.meshgrid(np.linspace(0.10, 6.18, n) + g.uniform(0, 6), np.linspace(0.03, 1, m)); e = 1 + 0.05 * np.sin(3 * q + seed) + 0.03 * np.sin(8 * q + seed); X, Y = r * e * t * np.cos(q), r * e * t * np.sin(q); Z = dish * r * t ** 2 + (0.02 + 0.10 * dish) * r * t ** 3 * np.sin(5 * q + seed) + X * lean[0] + Y * lean[1]; vein = np.abs(np.sin(6.5 * q)) ** 0.35; C = np.broadcast_to(np.array(hue((0x34502f, 0x3f5c36, 0x2c4530, 0x4d5a30)[seed % 4])), (m, n, 3)) * (0.55 + 0.45 * vein)[..., None]; C = blend(C, hue(0x5f4a2a), 0.75 * np.clip((t - 0.80) * 5 + 0.6 * np.sin(2 * q + 3 * seed) - 0.3, 0, 1)); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); solid(np.stack([x + X, y + Y, z + Z], -1).reshape(-1, 3), np.stack([i, i + 1, i + n + 1, i + n], 1), tint_paint(0.45), tint=np.clip(C, 0.003, 1).reshape(-1, 3))
    if z > 0.12: tube([V((x + 0.05, y + 0.04, 0.0)), V((x + 0.02, y, z * 0.6)), V((x, y, z))], [0.016, 0.013, 0.011], paint(0x3f5230), seg=7)


def pads(spots): [leaf_(x, y, 0.046 + 0.005 * (i % 4), r, 7 * i + round(90 * r)) for i, (x, y, r) in enumerate(spots)]


def voussoirs(y, C, R, r, seed, gone=(), ends=0.30):
    """A ring of cut stones, each worn in its own way; `gone` are those that fell out."""
    g = random.Random(seed); n = round(6.283 * R / 0.27); a0, a1 = -math.pi / 2 + ends, 1.5 * math.pi - ends; w = (a1 - a0) / n
    for i in range(n):
        if i in gone: continue
        a = a0 + (i + 0.5) * w; k = g.uniform(0.90, 1.06); box((r * 2 * k, r * 2.5 * g.uniform(0.94, 1.06), w * (R + r * 0.8) * 0.985), ((R + g.uniform(-0.012, 0.012)) * math.cos(a), y + g.uniform(-0.012, 0.012), C + R * math.sin(a)), smooth_(g.randrange(4)), 0.022 + 0.018 * g.random(), (0, -math.degrees(a) + g.uniform(-1.6, 1.6), g.uniform(-1.5, 1.5)))


def lotus_pond(seed=121):
    """The oldest lotus stand. It opens for eclipses, and for one gardener."""
    p = plot(2, 2); y = p.mid; patch(2.8, 4.6, (0x2c3a26, 0x3a4930, 0x46543a), seed, 4200, 0.05, shape=lambda u, v: (u, v + p.mid)); g = random.Random(seed)
    heap = ((0.10, 0.62, 0.46, 0.62), (-0.36, 0.34, 0.32, 0.38), (0.48, 0.20, 0.30, 0.34)); pool_(p, 0, y, 1.12, 1.85, seed, around=[(x, y + v, r) for x, v, r, _ in heap]); [boulder((x, y + v, h * 0.45), (r, r * 1.05, h), seed + i, smooth_(i), 1.0, rough=0.10) for i, (x, v, r, h) in enumerate(heap)]; bpy.context.view_layer.update(); moss_on(rocks_in(), 260, (0x3f4c28, 0x4d5a30, 0x35432a), 5, 0.04, 0.55)
    pads([(math.cos(q) * d * 0.95, y + math.sin(q) * d * 1.55, g.uniform(0.11, 0.21)) for q, d in ((1.3, 0.86), (2.2, 0.84), (3.0, 0.78), (3.9, 0.84), (4.5, 0.90), (5.0, 0.62), (5.6, 0.84), (0.2, 0.84))])
    for i, (x, v, h, r) in enumerate(((-0.62, 0.72, 0.92, 0.30), (-0.20, 1.02, 1.22, 0.33), (0.38, 1.10, 1.05, 0.30), (0.74, 0.66, 0.84, 0.29), (-0.74, 0.02, 0.58, 0.27), (0.02, -0.14, 0.50, 0.28), (0.72, -0.16, 0.52, 0.25), (-0.34, -0.52, 0.34, 0.24), (0.42, -0.72, 0.30, 0.22))): leaf_(x, y + v, h, r, seed + 5 * i, 0.32, (g.uniform(-0.25, 0.25), g.uniform(0.0, 0.35)))
    for i, (x, v, h, r) in enumerate(((-0.44, 0.40, 1.00, 0.15), (0.16, 0.30, 0.86, 0.17), (0.56, 0.86, 1.22, 0.14), (-0.30, -0.30, 0.60, 0.13))): tube([V((x + 0.04, y + v + 0.03, 0)), V((x, y + v, h + 0.05))], [0.016, 0.012], paint(0x3f5230), seg=7); lotus(x, y + v, h, r, i)
    for x, v, h in ((-0.05, 0.70, 1.02), (0.88, 0.30, 0.90), (-0.86, 0.36, 0.86)): tube([V((x + 0.03, y + v, 0)), V((x, y + v, h))], [0.013, 0.010], paint(0x4f4a2c), seg=7); lathe([(0.012, 0), (0.05, 0.07), (0.058, 0.09), (0, 0.082)], paint(0x4a3f28, rough=0.9), 14, (x, y + v, h), raw=True)  # what is left of last year's
    reeds_(-1.05, p.y1 - 0.45, 1.5, 3, 9); reeds_(1.08, p.y1 - 0.60, 1.3, 4, 8); ring_grass(p, seed, 90)


def stranded(seed=122):
    """A pearl-ship that followed a flood too far inland. Its captain still lives aboard and denies it."""
    p = plot(3, 2); y = p.mid + 0.30; patch(4.3, 4.6, (0x3a4930, 0x5f5c44, 0x6f6a50), seed, 6200, 0.05, shape=lambda u, v: (u, v + p.mid)); W = (0x6b7f78, 0x778a82, 0x5f726c, 0x82908a, 0x4c6a6c); hull((-0.05, y, 0.88), 3.5, 0.92, 0.80, seed, hexes=W, rows=10, sheer=0.42, thick=0.03); box((2.6, 1.42, 0.03), (-0.05, y, 0.72), post(1), 0); wooden([(-0.05, y - 0.62 + 0.155 * i, 0.74) for i in range(9)], (2.65, 0.150, 0.03), POSTS, turn=0.2, seed=2); neck = [V((-1.72, y, 1.20)), V((-1.86, y, 1.62)), V((-1.70, y, 1.98)), V((-1.82, y, 2.16)), V((-1.98, y, 2.08))]; tube(neck, [0.13, 0.095, 0.075, 0.080, 0.022], pearl(1), seg=18); ball((-1.84, y - 0.07, 2.17), 0.018, paint(0x14201f))
    tube([V((1.62, y, 1.20)), V((1.82, y, 1.55)), V((1.72, y, 1.82)), V((1.58, y, 1.72))], [0.11, 0.080, 0.055, 0.025], pearl(1), seg=16); tube([V((0.10, y, 0.70)), V((0.16, y, 1.75)), V((0.28, y, 2.70))], [0.065, 0.052, 0.028], post(0), seg=14); beam((-0.62, y - 0.02, 2.28), (1.05, y + 0.02, 2.46), 0.045, post(2)); n, m = 20, 16; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); torn = 0.80 + 0.10 * np.sin(9 * u) + 0.07 * np.sin(23 * u); X = -0.56 + 1.52 * u + 0.05 * np.sin(4 * v); Z = 2.27 + 0.17 * u - v * 1.15 * torn; Y = y - 0.06 - 0.24 * np.sin(math.pi * v) * (0.6 + 0.4 * np.sin(math.pi * u)); a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); C = blend(np.broadcast_to(np.array(hue(0x6f8a84)), (*u.shape, 3)) * (0.9 + 0.12 * np.sin(25 * u))[..., None], hue(0x3f6a70), 0.8 * (np.hypot((u - 0.5) * 1.3, v - 0.45) < 0.24)); solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a + 1, a + n + 1, a + n], 1), tint_paint(0.6), tint=np.clip(C, 0, 1).reshape(-1, 3))
    [moon(x, y - 0.90, 0.62, 0.095, i == 1) for i, x in enumerate((-0.75, -0.05, 0.65))]; [beam((x, y - 1.15, 0.0), (x + 0.06, y - 0.80, 0.52), 0.07, post(i)) for i, x in enumerate((-1.0, 0.30, 0.95))]; wooden([(1.05, p.y0 + 0.62 + 0.14 * i, 0.06 + 0.10 * i) for i in range(6)], (0.42, 0.13, 0.035), POSTS, seed=3); [beam((1.05 + k * 0.19, p.y0 + 0.55, 0.0), (1.05 + k * 0.19, p.y0 + 1.40, 0.62), 0.045, post(1)) for k in (-1, 1)]; [boulder((x, p.y0 + v, 0.08), (r, r * 1.2, r), i, smooth_(i), 1.0) for i, (x, v, r) in enumerate(((-1.65, 0.80, 0.28), (-1.20, 0.45, 0.20), (1.72, 1.10, 0.28)))]; [coral(x, p.y0 + v, h, i + 3, hexes=((0x6b5450,), (0x7a8f88,))[i % 2]) for i, (x, v, h) in enumerate(((-1.45, 0.50, 0.60), (0.10, 0.45, 0.50), (1.60, 0.62, 0.62)))]; rice_jar(-0.55, p.y0 + 0.45, 0.15, 0, 0); reeds_(1.75, p.y1 - 0.4, 1.6, 6, 10); reeds_(-1.70, p.y1 - 0.4, 1.4, 7, 9); ring_grass(p, seed, 90)


def moon_pool(seed=123):
    """The great gate, the pool before it, and a heron who has waited for something longer than anyone remembers."""
    p = plot(3, 3); m = p.mid; patch(4.3, 7.0, (0x2c3a26, 0x3a4930, 0x46543a), seed, 6500, 0.05, shape=lambda u, v: (u, v + p.mid)); pool_(p, 0, m - 0.55, 1.62, 2.25, seed); y = m + 2.35; box((2.6, 0.86, 0.20), (0, y, 0.09), smooth_(1), 0.04); box((2.1, 0.70, 0.16), (0, y, 0.26), smooth_(3), 0.035); voussoirs(y, 1.36, 1.06, 0.18, seed); [ball((1.06 * math.cos(a), y - 0.235, 1.36 + 1.06 * math.sin(a)), (0.060, 0.030, 0.060), pearl(i)) for i, a in ((0, 0.35), (1, 1.57), (2, 2.4))]; rnd = random.Random(seed); pads([(math.cos(t) * d * 1.35, m - 0.55 + math.sin(t) * d * 1.9, rnd.uniform(0.12, 0.24)) for t, d in ((0.3, 0.8), (0.8, 0.85), (2.5, 0.82), (3.0, 0.70), (3.7, 0.84), (4.3, 0.80), (5.6, 0.82), (6.1, 0.60), (3.4, 0.50))]); [lotus(x, m + v, 0.05, r, i) for i, (x, v, r) in enumerate(((-0.95, -1.15, 0.20), (1.05, -0.05, 0.17), (-0.75, 0.55, 0.15), (0.70, -1.75, 0.16)))]; lathe([(0.34, 0), (0.32, 0.12), (0.24, 0.16), (0, 0.17)], smooth_(1), 12, (0.10, m - 0.75, 0.02), raw=True); heron(0.10, m - 0.75, 0.18, 1.25, smooth_(3), smooth_(0), -16); [stone_lamp(k * 1.68, p.y0 + 0.70) for k in (-1, 1)]; willow(-1.45, p.y1 - 0.62, 2.5, 4, wide=0.22); reeds_(1.65, p.y1 - 0.50, 1.7, 5, 12); ring_grass(p, seed, 90)


def stone_lamp(x, y): lathe([(0.17, 0), (0.15, 0.07), (0.07, 0.10), (0.06, 0.40), (0.15, 0.46), (0, 0.46)], smooth_(1), 8, (x, y, 0), raw=True); box((0.17, 0.17, 0.17), (x, y, 0.545), paint(0xa89a68, glow=0.6), 0.01); [box((0.035, 0.035, 0.18), (x + a * 0.085, y + b * 0.085, 0.545), smooth_(0), 0.004) for a in (-1, 1) for b in (-1, 1)]; lathe([(0.23, 0.63), (0.20, 0.68), (0.06, 0.78), (0.03, 0.84), (0, 0.85)], smooth_(3), 8, (x, y, 0), raw=True)
def punt(seed=124): hull((0, 0.10, 0.17), 2.75, 0.34, 0.19, seed, hexes=(0x6b7f78, 0x5f726c, 0x778a82), rows=4, sheer=0.26, thick=0.022); box((2.2, 0.44, 0.02), (0, 0.10, 0.09), post(1), 0); rice_jar(-0.62, 0.10, 0.14, 0.10, 0); rice_jar(-0.28, 0.12, 0.13, 0.10, 1); lacquer(0.12, 0.10, 0.10, 0.36, 1); [tube([V((0.36, 0.02 + 0.10 * i, 0.16)), V((0.72, 0.02 + 0.10 * i, 0.16))], [0.048] * 2, paint(SILK[i], rough=0.35), seg=16, n=1, round_ends=False) for i in range(2)]; tube([V((1.12, 0.10, 0.36)), V((1.22, 0.10, 0.80)), V((1.06, 0.08, 0.94))], [0.018] * 3, post(0), seg=8); ball((1.05, 0.07, 0.83), (0.070, 0.070, 0.090), paint(0xa89a68, glow=0.7)); beam((-1.15, -0.42, 0.03), (1.05, -0.60, 0.03), 0.032, post(1)); reeds_(-1.22, 0.36, 0.95, 3, 6); pads([(0.75, -0.42, 0.10)]); grass_round(((-0.8, -0.16, 0.22), (0.0, -0.20, 0.3), (0.8, -0.16, 0.22)), seed)


KNOLL = dict(rock=river_stone, turf=(0x3f5236, 0x566a48, 0x6c7f5a, 0x8a9874), soil_=(0x4a4334, 0x625945), stone=STONE[:3])
pile = lambda *a, **k: crags(*a, rock=river_stone, hexes=STONE, moss=(0x4a6040, 0x5f7450, 0x7f8f6a), **k)
LOOK = dict(greens=(0x35492e, 0x4d633e, 0x6c7f54), bark=0x5f5642, ground=(0x2c3322, 0x3d452d, 0x46543a, 0x5a6040))
def weeping(W, H, seed):
    """The crown of the great willow, with its curtains over the edge."""
    great_tree(W, H, seed=seed, **LOOK); p = plot(W, H); r = random.Random(seed); S = []
    for i in range(130 * W): q, d = r.uniform(0, 6.283), math.sqrt(r.random()) * 0.92; a = crown_at(p, d * math.cos(q), d * math.sin(q) * 0.96 + 0.03, 0.62 + 0.42 * math.sqrt(max(0, 1 - 0.85 * d * d))); S.append((a[0], a[1] - 0.04, a[2], r.uniform(0.30, 0.62)))
    trails(S, seed, WILLOW, 34, 0.028)


BIG = {"rocks-2x1": lambda: pile(2, 1, 1.0, 141, peaks=((-0.35, 0.2, 1.0), (0.5, 0.1, 0.8))), "rocks-2x2": lambda: pile(2, 2, 1.5, 143, peaks=((0.15, 0.35, 1.0), (-0.55, 0.05, 0.72))), "rocks-2x2b": lotus_pond, "rocks-3x2": lambda: pile(3, 2, 1.65, 145, peaks=((-0.40, 0.30, 1.0), (0.45, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": stranded, "rocks-3x3": lambda: pile(3, 3, 1.95, 148, peaks=((-0.10, 0.35, 1.0), (0.60, 0.05, 0.62), (-0.60, -0.25, 0.55))), "rocks-3x3b": moon_pool,
       **trees_of("great-tree", 2, 2, seed=114, **LOOK), **trees_of("great-tree", 3, 3, seed=119, **LOOK), "great-tree-2x2": lambda: weeping(2, 2, 114), "great-tree-3x3": lambda: weeping(3, 3, 119), **hills(141, **KNOLL), "crates-2x1": punt}
GROUNDS = {"plain": silver_grass, "road": boards_, "water": lagoon, "ford": sandbank, "marsh": lotus_field, "forest": leaf_shade, "hill": banks}
THINGS = {**set_of_houses(PearlHall, LotusTower), **set_of_houses(ReedHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": coral_rocks, "rocks-2": moon_gate, "rocks-3": stone_heron, "crates": rice_store, "crates-2": silks, "crates-3": fish_baskets, "crops": rice, "crops-front": lambda: rice(True), "rubble": lambda: rubble(0x76807a, 0x6e6450, NACRE[:3]),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lagoon_wall), ("low-wall", lambda n: pieces(n, roll_arm, roll_middle)), ("hedge", rushes)) for n in range(16)},
          "detail-1": lily, "detail-2": dragonfly, "detail-3": pearl_shell, "detail-4": frog, "detail-5": tuft_, "detail-6": lambda: flowers((0x8f8f86, 0x86788a), 107, 28, 0.11, 0.020), "detail-7": lambda: pebbles(STONE, 108), "detail-8": lambda: puddle((0x2f5a58, 0x4c7872), (0x3a4530, 0x4a563c, 0x2e3826), 109)}
