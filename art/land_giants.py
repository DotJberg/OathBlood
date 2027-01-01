"""The land of the giants: heather, boulders and wind. Whatever they left lying about is a landmark for everyone else."""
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

HEATH, HEATHER, GORSE = (0x686540, 0x7d774b, 0x918857), (0x54403f, 0x745262, 0x8e6b7c), (0x3f4a2a, 0x59633a, 0x77794a)
FELL, LICHEN_, TRUNK = (0x7b7568, 0x878072, 0x6e695f, 0x918a79), (0x4e5430, 0x656a3e, 0x82814e), (0x5c4a38, 0x67543f, 0x514031, 0x6f5d47)
def fell(k=0): return paint(FELL[k % 4], kind="ashlar", grain=0.35)
def oaken(k=0): return paint(TRUNK[k % 4], kind="leather", grain=0.9)
def tarred(): return paint(0x3f3427, kind="leather", grain=0.7)


# ---------------------------------------------------------------- ground

def heath():
    """Heather in drifts, dry grass between them, and grey stones that come up a little every winter."""
    h = 0.030 * waves(821, 0.8); drift = np.clip(0.15 + 0.85 * waves(822, 0.75) + 0.25 * waves(823, 0.2), 0, 1); C = blend(colour(0x4d4530, 0x5c5138, 0.5 + 0.4 * waves(824, 0.35)), hue(0x43352f), 0.75 * drift); land(h + 0.018 * drift, C, tint_paint(0.95))
    lawn(64000, 825, HEATH, np.clip(1.05 - 0.80 * drift, 0, 1), 0.090, height=h); lawn(46000, 826, HEATHER, np.clip(drift * 1.1 - 0.10, 0, 1), 0.080, height=h + 0.018 * drift, lean=0.7, thick=0.009); lawn(9000, 827, GORSE, np.clip(drift, 0, 1), 0.085, height=h); stones(240, 828, 0.024, FELL, height=h)


def giant_paving():
    """A footpath with one flagstone to a stride. For everyone else it is a road."""
    at, edge = cells(25, 831, 0.05); seam = np.exp(-(np.maximum(edge - 0.018, 0) / 0.022) ** 2); crack = np.exp(-(cells(100, 832, 0.16)[1] / 0.008) ** 2) * np.clip(waves(833, 0.7) - 0.2, 0, 1); wear = waves(834, 0.5); crack = np.maximum(crack, np.exp(-(cells(60, 845, 0.2)[1] / 0.007) ** 2) * np.clip(waves(846, 0.6), 0, 1)); dip = np.random.default_rng(3).uniform(-0.015, 0.012, at.max() + 1)[at]
    mud = grown(831, 0.35, 0.8, 0.5); rough = waves(844, 0.10); C = colour(0x5e594c, 0x777060, 0.5 + 0.40 * wear + 0.22 * waves(835, 0.12) + 0.14 * rough) * tone(at, 9, 0.17); C = blend(C, hue(0x5f6142), 0.55 * grown(836, 0.4, 0.8, 0.8)); C = blend(C, hue(0x352e22), 0.85 * crack); C = blend(C, hue(0x51442f), 0.62 * np.clip(mud, 0, 1)); land(1.8 * dip - 0.05 * seam - 0.014 * crack + 0.007 * rough, blend(C, hue(0x473e2d), 0.9 * seam), tint_paint(0.9)); lawn(16000, 837, HEATH, np.clip(seam * (0.75 + 0.4 * waves(838, 0.5)), 0, 1), 0.075); lawn(3600, 839, HEATHER, np.clip(seam * grown(840, 0.6, 1.2, 0.4), 0, 1), 0.075); stones(260, 829, 0.012, FELL, np.clip(seam, 0.05, 1))


def loch(): water((0x1a2b36, 0x3a5361), 0xa3b7bd, 0.60, 0.12)  # grey as the sky above it, which it holds all day
def burn(): ford(0x2b424f, (0x5d5d50, 0x77766a, 0x454a48), 0xa3b7bd, FELL)
def bog(): marsh((0x473b29, 0x5c4e36), (0x263f4d, 0x4a6776), (0x747040, 0x8a8450, 0xa09862), (0x9a8a58, 0x857a4c, 0x776c42), 24000); lawn(1500, 841, (0xc3bda8, 0xb3ad98), grown(842, 0.5, 0.9, 0.4), 0.12, lean=0.4, thick=0.016)
def wood_floor(): forest_floor((0x3a3022, 0x4c402c), (0x4f5a30, 0x636c3a, 0x7a7c48), (0x6b4f30, 0x7a5c36, 0x574228, 0x66603a), 15000, 38000); lawn(9000, 843, HEATHER, grown(844, 0.6, 0.9, 0.4), 0.08, lean=0.7, thick=0.009)
def fellside(): highland((0x5a5038, 0x6c6044), (0x75713f, 0x8b844c, 0x9f955e), FELL); lawn(9000, 845, HEATHER, grown(846, 0.7, 0.9, 0.3), 0.08, lean=0.7, thick=0.009)


# ---------------------------------------------------------------- how they build

def log(a, b, r, mat, seed=0, taper=0.0, ends=True):
    """A whole trunk with its bark on: ridges along it, knots, and pale wood where it was cut."""
    a, b = np.array(a, float), np.array(b, float); g = np.random.default_rng(abs(seed)); long = np.linalg.norm(b - a); d = (b - a) / long; s = np.cross(d, (0, 0.3, 1.0) if abs(d[2]) < 0.9 else (1.0, 0, 0)); s /= np.linalg.norm(s); t = np.cross(d, s); n, m = 54, max(6, int(long / 0.05)); q, u = np.meshgrid(np.linspace(0, 6.283, n, endpoint=False), np.linspace(0, 1, m)); w = g.uniform(0, 6.283, 6)
    furrow = np.abs(np.sin(8 * q + 1.1 * np.sin(3.1 * u * long + w[0]) + 0.6 * np.sin(7 * u * long + w[1]))) ** 0.6; R_ = r * (1 - taper * u) * (1 + 0.05 * np.sin(2 * q + w[2]) + 0.035 * np.sin(3.3 * u * long + w[3]) + 0.075 * (furrow - 0.7)); P = a + d * (u * long)[..., None] + (np.cos(q) * R_)[..., None] * s + (np.sin(q) * R_)[..., None] * t
    i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); o = [solid(P.reshape(-1, 3), np.stack([i, j, j + n, i + n], 1), mat)]
    for e, c, k in ((a, -d, 1.0), (b, d, 1 - taper)) if ends else ():  # the year rings
        rr = r * k * 0.93; v, y = np.meshgrid(np.linspace(0, 6.283, 40, endpoint=False), np.linspace(0, 1, 16)); ring = 0.5 + 0.5 * np.sin(34 * y + 1.2 * np.sin(2 * v + w[4])); crack = np.exp(-((np.abs(np.angle(np.exp(1j * (v - w[5]))))) / 0.05) ** 2) * (y > 0.15); C = blend(blend(np.tile(hue(0x8a7350), (*v.shape, 1)), hue(0xa58d66), ring), hue(0x4a3a28), np.clip(crack + 0.8 * (y > 0.95), 0, 1)); Q = e + c * 0.004 + (np.cos(v) * y * rr)[..., None] * s + (np.sin(v) * y * rr)[..., None] * t; i = (np.arange(15)[:, None] * 40 + np.arange(40)).ravel(); j = (np.arange(15)[:, None] * 40 + (np.arange(40) + 1) % 40).ravel(); o.append(solid(Q.reshape(-1, 3), np.stack([i, j, j + 40, i + 40], 1), tint_paint(0.85), tint=C.reshape(-1, 3)))
    return o


class TrunkHall(Timbered):
    """Whole trunks, one on the other, and the giants' own door. The one the rest of us use was cut into it for the cat."""
    door_at, panes = (0, 0, 1), ((0,),); FLOOR, UPPER = (0x66523c, 0x705b43, 0x5b4935), (0x6f5b43, 0x7a654b, 0x634f3a); wood = 0x5c4a38; stone = FELL; worn = (0xa19476, 0x978a6d); edge = (0x3a2e22, 0x44372a); turf = HEATH
    wreck = (0x5c4a38, 0x67543f, 0x6a6540), (0.12, 0.40, 0.05), "leather"; rafters = TRUNK

    def closed(s, F): s.F = F; super().closed(F)
    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z; n = max(1, round((z + high - low) / 0.36)); h = (z + high - low) / n; half = 0.60 if not cut else 0.29
        for i in range(n):
            for a, b in s.runs(f, half - s.wide) if f == 0 else [(s.x0, s.door - half), (s.door + half, s.x1)] if not cut else [(s.x0, s.x1)]:
                if b - a > 0.12: y = s.front_y - 0.045 + 0.02 * math.sin(3 * i + f); log((a + 0.02, y, low + (i + 0.5) * h), (b - 0.02, y, low + (i + 0.5) * h), h * 0.54, oaken(i + f), s.seed + 7 * i + f + int(9 * a), ends=False)
            for x in sorted({s.x0 + 0.10, s.x1 - 0.10, *(x + TILE / 2 for x in s.tiles[:-1] if s.W > 2 and abs(x + TILE / 2 - s.door) > half + 0.15)}):  # the ends of the trunks that run back
                if (i + f) % 2 == 0 and not cut: log((x, s.y0 + 0.20, low + (i + 1.0) * h), (x, s.y0 - 0.13, low + (i + 1.0) * h), h * 0.40, oaken(i + 1), s.seed + i + int(9 * x))
        if cut: return
        for i, x in enumerate(s.bays(f)): abs(x - s.door) > 0.3 and s.big_window(x, z + 0.24, (3 * i + 2 * f + s.W) % 3 == 0)
        if f == 0: s.doorway(z)

    def big_window(s, x, z, lit):
        """One window, for one eye."""
        w, h, y = 0.62, 0.56, s.y0 - 0.12; box((w, 0.03, h), (x, y + 0.02, z + h / 2), paint(0x9a6a2c, glow=0.55) if lit else paint(0x191b1c, rough=0.3), 0); [log((x + k * w / 2, y, z - 0.05), (x + k * w / 2, y, z + h + 0.05), 0.055, oaken(3), int(9 * x) + k) for k in (-1, 1)]; [log((x - w / 2 - 0.10, y - 0.01, z + v), (x + w / 2 + 0.10, y - 0.01, z + v), 0.055, oaken(2), int(9 * x) + int(9 * v)) for v in (0, h)]; tube([V((x, y - 0.01, z)), V((x, y - 0.01, z + h))], [0.026] * 2, oaken(0), seg=8, n=2); tube([V((x - w / 2, y - 0.01, z + h * 0.55)), V((x + w / 2, y - 0.01, z + h * 0.55))], [0.026] * 2, oaken(0), seg=8, n=2)

    def doorway(s, z):
        x, y, high, w = s.door, s.y0 - 0.02, s.F * STOREY + (0.14 if s.F == 1 else -0.12), 1.10; board = w / 4
        wooden([(x + (i - 1.5) * board, y + 0.03, z + 0.86 + (high - 0.86) / 2) for i in range(4)], (board - 0.012, 0.07, high - 0.86), (0x6d573c, 0x7a6346, 0x634e35), turn=0.3, seed=3, bevel=0.012); wooden([(x + k * (0.24 + 0.155), y + 0.03, z + 0.43) for k in (-1, 1)], (0.30, 0.07, 0.86), (0x6d573c, 0x7a6346), turn=0.2, seed=5, bevel=0.012)
        for h in (0.94,) + ((high - 0.34,) if s.F > 1 else ()): box((w + 0.02, 0.022, 0.085), (x, y - 0.014, z + h), s.iron, 0.006); [ball((x + a, y - 0.030, z + h), (0.026, 0.018, 0.026), s.iron) for a in np.linspace(-0.46, 0.46, 5)]
        if s.F > 1: c = V((x + 0.34, y - 0.05, z + 1.42)); tube([c + V((0.095 * math.cos(q), -0.012, 0.115 * math.sin(q) - 0.10)) for q in np.linspace(0, 6.283, 25)], [0.020] * 25, s.iron, seg=8, n=1); ball(c, (0.045, 0.035, 0.045), s.iron)  # out of everybody's reach
        [log((x + k * (w / 2 + 0.06), y - 0.02, z - 0.06), (x + k * (w / 2 + 0.06), y - 0.02, z + high + 0.02), 0.085, oaken(k + 1), 50 + k) for k in (-1, 1)]; log((x - w / 2 - 0.24, y - 0.05, z + high + 0.03), (x + w / 2 + 0.24, y - 0.05, z + high + 0.03), 0.105, oaken(0), 53)
        wooden([(x + (i - 1) * 0.145, y + 0.055, z + 0.41) for i in range(3)], (0.140, 0.03, 0.80), (0x8a7049, 0x7c6440), turn=0.4, seed=2); wooden([(x + k * 0.245, y - 0.018, z + 0.42) for k in (-1, 1)] + [(x, y - 0.022, z + 0.85)], [(0.055, 0.06, 0.86)] * 2 + [(0.60, 0.07, 0.06)], s.worn, turn=0.6, seed=4); ball((x + 0.14, y + 0.030, z + 0.42), (0.020, 0.016, 0.020), s.iron); s.step()

    def step(s): boulder((s.door, s.y0 - 0.12, 0.02), (0.44, 0.15, 0.05), 4, fell(1), 1.0, 0.05, facets=6)

    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.07, -s.x1 - 0.06, s.x1 + 0.06, RISE + 0.06)]

    def cover(s, r):
        """Heather thatch in thick layers, dark as peat, held down by stones on ropes. One trunk is the ridge, and at both ends the rafters cross above it."""
        r.straw((0x5d4a37, 0x6e5943, 0x826b50, 0x2a2018), s.seed, 0.10, 1700, 0x6f5f45, back=0.68, courses=5); z = lambda x, y: r.z + float(r.high(np.array(x), np.array(y))); y0 = s.y0 - 0.06; peeled = paint(0x9c8b69, kind="leather", grain=0.8); (a, b), (c, d) = r.wings[0].ridge(); top = r.z + r.wings[0].rise
        log((s.x0 - 0.16, y0, r.z - 0.02), (s.x1 + 0.16, y0, r.z - 0.02), 0.10, peeled, 61); log((a - 0.20, b, top + 0.14), (c + 0.20, b, top + 0.14), 0.14, oaken(2), 62)
        for k in (-1, 1):
            x = k * (s.x1 + 0.07)
            for e in (-1, 1): v = s.y1 + 0.05 if e > 0 else y0; log((x + 0.03 * e, v, r.z + 0.10), (x + 0.03 * e, b - 0.42 * e, top + 0.16 + 0.42 * r.wings[0].rise / r.wings[0].half + 0.16), 0.075, peeled, 64 + k + 3 * e)
        for i, x in enumerate(np.linspace(s.x0 + 0.42, s.x1 - 0.42, 2 * s.W - 1)):  # a rope over the ridge, with a stone on its end
            if abs(x - s.door) < 0.45 and s.F == 1: continue
            x = x + 0.10 * math.sin(5 * i + s.seed); hang = 0.22 + 0.14 * ((i * 7) % 3) / 2; L = [V((x, b, top + 0.24)), V((x, (b + y0) / 2, z(x, (b + y0) / 2) + 0.13)), V((x, y0 - 0.10, r.z + 0.13)), V((x, y0 - 0.14, r.z - hang + 0.16))]; tube(L, [0.022] * 4, tarred(), seg=8); boulder((x, y0 - 0.16, r.z - hang), (0.15, 0.13, 0.165), i, fell(i), 1.0, 0.08, facets=7); tube([V((x + 0.158 * math.cos(q), y0 - 0.16 + 0.10 * math.sin(q), r.z - hang + 0.02)) for q in np.linspace(3.0, 6.4, 10)], [0.018] * 10, tarred(), seg=7, n=1)

    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); x, y = s.x1 - 0.72, (s.y0 + s.y1) / 2 + 0.5; h = z + float(r.high(np.array(x), np.array(y))); [boulder((x + 0.03 * math.sin(5 * i), y, h + 0.14 + 0.19 * i), (0.30 - 0.03 * i, 0.30 - 0.03 * i, 0.13), i, fell(i), 1.0, 0.08, facets=8) for i in range(4)]; ball((x, y, h + 0.80), (0.15, 0.15, 0.02), paint(0x14110f, rough=1.0))


def hide(k=0): return paint((0x7c5c3c, 0x8a6a48, 0x6a4c30)[k % 3], kind="leather", grain=0.6)
def crumbs(x, y, n, r, hexes, seed, size=0.02, z=0.012): g = np.random.default_rng(seed); many(np.column_stack([g.normal(x, r, n), g.normal(y, r, n), np.full(n, z)]), g.uniform(0.6, 1.5, (n, 1)) * size, hexes, turn=40, seed=seed, bevel=0.004)


def big_rooms(s, z, f):
    """One pair of shoes fills a room, and one loaf feeds a street. Those who live here now have moved in between the furniture."""
    y = s.y1 - WALL; small = (0x6d573c, 0x7a6346, 0x5c4a34)
    for i, x in enumerate(s.tiles):
        what = ("fire", "bread", "mug")[(i + s.W - 1) % 3] if f == 0 else ("mitten", "cheese", "mitten")[i % 3]
        if what == "fire":
            [boulder((x + a, y - 0.20 + b, z + 0.08), (0.17, 0.17, 0.14), i, fell(i), 1.0, 0.08, facets=8) for i, (a, b) in enumerate(((-0.36, 0.05), (-0.24, -0.20), (0.02, -0.28), (0.28, -0.18), (0.38, 0.06)))]; log((x - 0.26, y - 0.12, z + 0.08), (x + 0.24, y - 0.06, z + 0.09), 0.075, paint(0x2b211a, kind="leather", grain=0.9), 5); [ball((x + a, y - 0.16 + b, z + 0.05), (0.05, 0.05, 0.03), paint(0xb4541c, glow=1.0)) for a, b in ((-0.1, 0), (0.05, -0.03), (0.16, 0.02), (-0.02, 0.06))]
        elif what == "bread": loaf(x, y - 0.26, z, 0.44, 0.24, 6); [ladder_(x + 0.44, y - 0.42, z, x + 0.30, y - 0.18, z + 0.34)]; crumbs(x - 0.1, y - 0.56, 14, 0.12, (0xa8895a, 0x8d6c42), 3, 0.05, z + 0.02)
        elif what == "mug": tankard(x - 0.06, y - 0.27, z, 0.21, 0.42, 1); bench(x + 0.40, y - 0.22, z, small, 0.30)
        elif what == "cheese": cheese(x - 0.02, y - 0.27, z, 0.30, 0.20); many([(x + 0.44, y - 0.16, z + 0.09)], (0.20, 0.18, 0.17), small, seed=3)
        else: mitten(x + (0.10 if i == 0 else -0.05), y - 0.34, z, 1 if i else -1)
    s.rugs(z, f); s.way(z, f)
    for i, (k, side) in enumerate(s.along(f)):
        x, v = side * (s.x1 - 0.27), s.y0 + (k + 1) * DEPTH - 0.05; ball((x, v, z + 0.09), (0.12, 0.13, 0.10), paint((0x8a3f24, 0x6f7a34)[i % 2], rough=0.5)) if i % 3 != 1 else sack(x, v, 0.28, paint(0x7a6b4c), i, z); i % 3 != 1 and tube([V((x, v, z + 0.18)), V((x + 0.02, v, z + 0.25))], [0.014, 0.010], oaken(2), seg=6, n=1)


def ladder_(x0, y0, z0, x1, y1, z1): m = timber(0x7a6546); a, b = V((x0, y0, z0)), V((x1, y1, z1)); s = V((0.05, 0.05, 0)); [beam(tuple(a + s * k), tuple(b + s * k), 0.020, m, 0) for k in (-1, 1)]; [beam(tuple(a.lerp(b, t) - s), tuple(a.lerp(b, t) + s), 0.014, m, 0) for t in np.linspace(0.1, 0.9, 6)]
def cheese(x, y, z, r, high):
    """A wheel with one piece out of it, holes to live in, and a red rind on the ground."""
    n = 40; q = np.linspace(0.3, 6.283 - 0.75, n); o = [(0.0, 0.0)] + [(r * math.cos(a - 0.4), r * math.sin(a - 0.4) * 1.1) for a in q]; m = paint(0xb08f48, rough=0.65); k = len(o); mesh([(x + a, y + b, z) for a, b in o] + [(x + a, y + b, z + high) for a, b in o], [tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m, smooth=False); g = np.random.default_rng(int(99 * r)); [ball((x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), z + high), (r * w, r * w, 0.008), paint(0x6e5526)) for a, w in zip(g.uniform(0.3, 5.0, 7), g.uniform(0.05, 0.13, 7))]
    tube([V((x + r * 1.01 * math.cos(a - 0.4), y + r * 1.11 * math.sin(a - 0.4), z + high * 0.5)) for a in q], [(high * 0.52, 0.012)] * n, paint(0x7d4a26, rough=0.6), seg=8, n=1, side=(0, 0, 1))


def mitten(x, y, z, way=1, s=1.0): m = paint(0x64706a, kind="leather", grain=0.3); c = paint(0x8c8468, kind="leather", grain=0.3); place([boulder((0, 0, 0.12), (0.42, 0.27, 0.14), 4, m, 1.0, 0.03, facets=0), boulder((-0.02 * way, -0.24, 0.10), (0.20, 0.12, 0.10), 6, m, 1.0, 0.03, facets=0), *[tube([V((-way * (0.36 + 0.055 * i), 0.22 * math.cos(q), 0.12 + 0.12 * math.sin(q))) for q in np.linspace(0, 6.283, 19)], [0.034] * 19, c, seg=8, n=1) for i in range(4)]], (x, y, z), (0, 0, 0), s)
def adzed(s, z, f):
    """Three trees make a floor. The nails are as thick as an arm."""
    rnd = random.Random(s.seed + 10 * f); B = [(u, v, w, l) for u, w in spans(rnd, s.x0 + WALL, s.x1 - WALL, 0.56) for v, l in spans(rnd, s.y0 + WALL, s.y1 - WALL, 3.4)]; planks(B, z, s.UPPER if f else s.FLOOR, s.light(f), s.seed + f, 0.05, grain=1.0); s.slab(z - 0.05); m = paint(0x2f2c29, metal=True, rough=0.75); [ball((u + k * w * 0.26, v + e * (l / 2 - 0.17), z + 0.002), (0.034, 0.046, 0.014), m) for u, v, w, l in B for k in (-1, 1) for e in (-1, 1)]


def woven(s, z, f):
    """His handkerchief, checked, and big enough for a tent. It has been washed."""
    w, d = min(1.25 * s.x1, 2.2), 0.55 + 0.30 * s.H; t = 0.10 + 0.05 * math.sin(s.seed); a, b, c = (hue(h) for h in ((0x62543a, 0x3f4830, 0x4f332a), (0x55534a, 0x383f4a, 0x574627))[f % 2]); far = lambda p: np.abs((p / 0.36) % 1 - 0.5)
    def draw(u, v): p, q = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t); e = 0.03 * np.sin(4 * q + s.seed) + 0.02 * np.sin(5 * p); g = np.random.default_rng(s.seed); C = np.broadcast_to(a, (*u.shape, 3)); C = blend(C, b, 0.55 * (far(p) < 0.17)); C = blend(C, b, 0.55 * (far(q) < 0.17)); C = blend(C, c, 0.6 * ((far(p) > 0.46) | (far(q) > 0.46))); fold = np.sin(3.1 * p + 5.3 * q + s.seed); return C * (g.uniform(0.92, 1.06, u.shape) * (1 + 0.14 * fold))[..., None], 0.012 + 0.010 * fold, (np.abs(p) < w / 2 + e) & (np.abs(q) < d / 2 + e)
    s.laid(z, f, w * 1.2 + 0.1, d * 1.4 + 0.1, draw)
TrunkHall.inside, TrunkHall.rugs, TrunkHall.floor = big_rooms, woven, adzed


class Tun(TrunkHall):
    """A cask from the feast, stood on its end. It took a year before it stopped smelling, and nobody was in a hurry."""
    STAVES = (0x6a543a, 0x775f43, 0x5e4a33, 0x6f5a40)
    def closed(s, F):
        top = level(F) + 0.42; a, b, c = s.x1 - 0.03, (s.y1 - s.y0) / 2 - 0.02, (s.y0 + s.y1) / 2; n = 30; q = (np.arange(n) + 0.5) / n * 6.283; bulge = lambda h: 1.0 - 0.075 * (2 * h / top - 1) ** 2
        for i, t in enumerate(q):
            w = 6.283 / n * math.hypot(a * math.sin(t), b * math.cos(t)); Z = np.linspace(-0.02, top, 9); P = [V((a * bulge(h) * math.cos(t), c + b * bulge(h) * math.sin(t), h)) for h in Z]; tube(P, [(w * 0.56, 0.035)] * 9, paint(s.STAVES[(i * 7) % 4], kind="leather", grain=0.9), seg=12, n=1, side=tuple(V((-a * math.sin(t), b * math.cos(t), 0)).normalized()), round_ends=False)
        for h in [0.10, 0.24] + [level(f) - 0.02 for f in range(1, F)] + [top - 0.30, top - 0.10]: tube([V(((a * bulge(h) + 0.045) * math.cos(t), c + (b * bulge(h) + 0.045) * math.sin(t), h)) for t in np.linspace(0, 6.283, 61)], [(0.050, 0.012)] * 61, s.iron, seg=8, n=1, side=(0, 0, 1))
        m = 9; [box((2 * a * 0.90 * math.sqrt(max(0.02, 1 - ((i + 0.5) / m * 2 - 1) ** 2)), 2 * b * 0.92 / m - 0.012, 0.05), (0, c - b * 0.92 + (i + 0.5) * 2 * b * 0.92 / m, top - 0.15 + 0.006 * (i % 2)), paint(s.STAVES[(i * 5 + 1) % 4], kind="leather", grain=0.9), 0.008) for i in range(m)]; ball((0, c, top - 0.24), (a * 0.93, b * 0.93, 0.03), paint(0x1a1510))
        log((0.28, c + 0.55, top - 0.14), (0.28, c + 0.55, top + 0.02), 0.13, oaken(3), 4); boulder((-0.25, c - 0.45, top - 0.02), (0.20, 0.22, 0.12), 3, fell(2), 1.0, 0.08, facets=8); rnd = np.random.default_rng(s.seed); k = 900; u, v = rnd.normal(-0.15, 0.32, k), rnd.normal(0.1, 0.42, k); ok = (u / a) ** 2 + (v / b) ** 2 < 0.62; blades(np.column_stack([u, c + v, np.arange(k), rnd.uniform(0.5, 1.2, k), rnd.integers(3, size=k)])[ok], HEATH, 0.10, seed=3, base=np.full(ok.sum(), top - 0.13))
        y = s.y0 - 0.02
        for f in range(1, F): s.big_window_round(0.0, y, level(f) + 0.52, f % 2 == 1)
        wooden([((i - 1.5) * 0.125, y + 0.010, SILL + 0.46) for i in range(4)], (0.120, 0.05, 0.92), (0x8a7049, 0x7c6440), turn=0.4, seed=2); wooden([(k * 0.285, y - 0.02, SILL + 0.47) for k in (-1, 1)] + [(0, y - 0.03, SILL + 0.97)], [(0.075, 0.09, 0.98)] * 2 + [(0.74, 0.10, 0.09)], s.worn, turn=0.6, seed=4); ball((0.17, y - 0.03, SILL + 0.46), (0.022, 0.018, 0.022), s.iron); s.step(); s.foot()
    def big_window_round(s, x, y, z, lit): place([lathe([(0, 0.0), (0.20, 0.0)], paint(0x9a6a2c, glow=0.55) if lit else paint(0x191b1c, rough=0.3), 30, raw=True), lathe([(0.195, -0.02), (0.195, 0.05), (0.255, 0.05), (0.260, -0.02)], oaken(3), 30, raw=True), box((0.40, 0.028, 0.03), (0, 0, 0.02), s.iron, 0), box((0.028, 0.40, 0.03), (0, 0, 0.02), s.iron, 0)], (x, y - 0.005, z), (90, 0, 0))


class Dolmen(TrunkHall):
    """Standing stones with one on top. The giants meant it as a stool, and still turn up now and then to sit on it."""
    door_at, panes = (0, 0, 2), ((0,),); wreck = (0x7b7568, 0x878072, 0x656a3e), (0.16, 0.22, 0.08), "ashlar"
    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z; g = random.Random(s.seed + f)
        if cut: return [stonework(s.stone, s.seed + int(9 * a), a, b, s.front_y, low, z + high - low, WALL + 0.02, 0.19, 0.40) for a, b in s.runs(f, 0.29)]
        for a, b in (s.runs(f, 0.33) if f == 0 else [(s.x0, s.x1)]):
            box((b - a - 0.08, WALL - 0.08, z + high - low - 0.04), ((a + b) / 2, s.front_y + 0.05, (low + z + high) / 2), paint(0x2e2a22, rough=1.0), 0); n = max(1, round((b - a) / 0.62)); w = np.array([g.uniform(0.75, 1.3) for _ in range(n)]); w *= (b - a) / w.sum(); e = a + np.append(0, np.cumsum(w))
            for i in range(n): u, v = e[i], e[i + 1]; h = z + high - low; parts = (1,) if g.random() < 0.55 else (0.42, 0.58); y0 = low; [(fieldstone(((u + v) / 2, s.front_y - 0.02 + g.uniform(-0.02, 0.02), y0 + h * sum(parts[:j]) + h * p / 2), ((v - u) * 1.04, 0.36, h * p * 1.05), fell(int(9 * u) + j + f), g)) for j, p in enumerate(parts)]
        for i, x in enumerate(s.bays(f)): (f or abs(x - s.door) > 0.6) and s.slot(x, z + 0.40, (3 * i + 2 * f + s.W) % 3 != 1)
        if f == 0: s.doorway(z)

    def slot(s, x, z, lit): y = s.y0 - 0.115; box((0.40, 0.04, 0.24), (x, y + 0.02, z + 0.12), paint(0x9a6a2c, glow=0.55) if lit else paint(0x16140f, rough=1.0), 0); g = random.Random(int(9 * x)); [fieldstone((x, y, z + h), (0.58, 0.16, 0.11), fell(i), g) for i, h in enumerate((-0.04, 0.28))]; [fieldstone((x + k * 0.24, y, z + 0.12), (0.13, 0.15, 0.26), fell(2 + k), g) for k in (-1, 1)]

    def doorway(s, z):
        """A hide for a door, and it had room to spare on the animal."""
        x, y = s.door, s.y0 - 0.05; g = random.Random(5); box((0.60, 0.04, 1.04), (x, y + 0.10, z + 0.50), paint(0x100e0b, rough=1.0), 0); [fieldstone((x + k * 0.37, y - 0.01, z + 0.48), (0.20, 0.30, 1.06), fell(2 + k), g, 0) for k in (-1, 1)]; fieldstone((x, y - 0.03, z + 1.06), (1.08, 0.36, 0.20), fell(1), g)
        n, m = 26, 26; U, W_ = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m)); X = x - 0.05 + U * 0.23 * (1 - 0.25 * W_ * (U > 0)); skin(X, y - 0.045 - 0.022 * np.sin(6 * U + 1) * W_, z + 0.97 - 0.90 * W_ + 0.05 * np.abs(U) ** 3 * W_, blend(np.tile(hue(0x7c5c3c), (*U.shape, 1)), hue(0xa98d66), np.clip(0.5 + 0.6 * np.sin(3 * U + 2) * np.sin(4 * W_), 0, 1)), paint(0x808080, kind="leather", grain=0.4, tint=True, rough=0.95)); s.step()

    def sides(s, z, f): [stonework(s.stone, 7 + k, s.y0 + 0.04, s.y1 - 0.04, k * (s.x1 - WALL / 2), z, LOW, WALL + 0.02, 0.19, 0.40, axis=1) for k in (-1, 1)]
    def back(s, z, f): stonework(s.stone, s.seed, s.x0, s.x1, s.back_y, z, BACK_LOW, WALL + 0.02, 0.19, 0.40); [window(x, z + 0.50, 0.25, 0.30, s.beam, s.y1 - WALL - 0.02, day=True) for x in s.bays(f, True)]
    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2, s.x0, s.x1, 0.30)]

    def roof(s, z):
        mid, half = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2; top = []; caps = ((0, s.x1 + 0.12, 0.0),) if s.W == 2 else ((-0.72, 1.62, 0.0), (1.46, 0.98, 0.10))
        for i, (c, w, up) in enumerate(caps):  # each a grid over its outline, with cracked edges: a rock as flat as a table
            n, m = int(110 * w), 260; U, W_ = np.meshgrid(*(np.sin(np.linspace(-1, 1, k) * math.pi / 2) for k in (n, m))); b = half + 0.16; X, Y = c + U * w, mid + W_ * b; wob = 0.035 * np.sign(np.sin(3.1 * X + i)) * np.abs(np.sin(3.1 * X + i)) ** 0.3 + 0.02 * np.sin(7 * X + 5 * Y + i); e = np.minimum((1 - np.abs(U)) * w, (1 - np.abs(W_)) * b) + wob * np.clip(1.0 - 4 * np.minimum(1 - np.abs(U), 1 - np.abs(W_)), 0, 1); H = z + up - 0.05 + 0.42 * np.clip(e / 0.075, 0, 1) ** 0.75 + 0.05 * np.sin(1.7 * X + i) * np.sin(1.3 * Y) + 0.018 * np.sin(6 * X) * np.sin(4 * Y + 1); crack = np.exp(-((X - c - 0.25 * w * np.sin(1.6 * Y + i) - 0.05 * np.sin(9 * Y)) / 0.022) ** 2) * (np.abs(Y - mid) > 0.25); H = H - 0.05 * crack  # close together at the edges, so that they are cut and not draped
            k = np.clip(0.5 + 0.3 * np.sin(1.9 * X + 1) * np.sin(1.5 * Y) + 0.2 * np.sin(8 * X + 5 * Y), 0, 1); lich = np.clip(np.sin(2.6 * X + 3 + i) + np.sin(2.1 * Y + 1) + 0.6 * np.sin(9 * X) * np.sin(7 * Y) - 0.6, 0, 1); C = blend(blend(np.tile(hue(FELL[2]), (*U.shape, 1)), hue(FELL[3]), k), hue(0x6c6e4a), 0.60 * lich); C = blend(C, hue(0x3a362c), 0.8 * crack); side = np.clip(1 - e / 0.085, 0, 1); C = blend(C, blend(np.tile(hue(0x4c493f), (*U.shape, 1)), hue(0x68645a), 0.5 + 0.5 * np.sin(55 * H + 2 * X)), 0.9 * np.clip(3 * side, 0, 1)); skin(X, Y, H, C, paint(0x808080, kind="ashlar", tint=True, rough=0.93)); top.append((X, Y, H, e))
        X, Y, H, e = (np.concatenate([t[j].ravel() for t in top]) for j in range(4)); g = np.random.default_rng(s.seed); f = np.sin(2.2 * X + s.seed) + np.sin(1.7 * Y + 1) + g.normal(0, 0.3, len(X)); k = g.choice(np.flatnonzero((f > 0.55) & (e > 0.16)), 5200 * s.W); blades(np.column_stack([X[k] + g.normal(0, 0.012, len(k)), Y[k] + g.normal(0, 0.012, len(k)), np.arange(len(k)), g.uniform(0.5, 1.3, len(k)), g.integers(3, size=len(k))]), HEATH, 0.085, seed=s.seed, base=H[k]); k = k[f[k] > 1.15]; blades(np.column_stack([X[k], Y[k], np.arange(len(k)), g.uniform(0.6, 1.3, len(k)), g.integers(3, size=len(k))]), HEATHER, 0.10, seed=s.seed + 1, base=H[k])
        g = random.Random(s.seed); [fieldstone((c + d * w * 0.55, s.y0 + 0.02, z - 0.02), (0.34, 0.30, 0.16), fell(j), g) for c, w, _ in caps for j, d in enumerate((-1, 0.1, 1))]; [boulder((s.x0 + 0.62 + 0.03 * i, s.y1 - 1.15, z + 0.46 + 0.17 * i), (0.27 - 0.045 * i, 0.27 - 0.045 * i, 0.12), i, fell(i), 1.0, 0.08, facets=8) for i in range(4)]


# ---------------------------------------------------------------- what grows

def bent_pine(x, y, high, seed, greens=(0x24331f, 0x42542e, 0x667440), bend=0.36):
    """An old pine on a windy hill. All it owns, it keeps on the side away from the sea."""
    g = np.random.default_rng(seed); skin = [paint(h, kind="leather", grain=0.95) for h in (0x6b5340, 0x7a5a42)]; t = np.linspace(0, 1, 11); wig = g.uniform(0, 6.283, 2); stem = lambda a: np.array((x + bend * high * (0.18 * a + 0.72 * a ** 2.6) + 0.030 * high * math.sin(7 * a + wig[0]), y + 0.030 * high * math.sin(5 * a + wig[1]), high * (0.94 * a - 0.12 * a ** 3))); tube([V(stem(a)) - V((0, 0, 0.03 * (a == 0))) for a in t], [high * (0.036 * (1 - 0.72 * a) + 0.020 * math.exp(-a / 0.05)) for a in t], skin[0], seg=14, n=3)
    for q in np.arange(5) * 1.2566 + g.uniform(0, 1): tube([V(stem(0.05)), V(stem(0)) + V((0.055 * high * math.cos(q), 0.065 * high * math.sin(q), 0.02)), V(stem(0)) + V((0.11 * high * math.cos(q), 0.13 * high * math.sin(q), -0.03))], [high * 0.026, high * 0.017, 0.006], skin[0], seg=8)
    P, N = [], []
    for i in range(15):
        a = 0.40 + 0.60 * (i / 14) ** 0.8; q = g.normal(0, 0.85) if i % 5 else g.normal(3.1, 0.4); long = high * (0.34 - 0.20 * (a - 0.4)) * g.uniform(0.7, 1.1) * (1.0 if math.cos(q) > 0 else 0.34); d = np.array((math.cos(q), 0.9 * math.sin(q), 0.10)); root = stem(a); e = root + d * long + (0, 0, long * 0.12); mid = (root + e) / 2 + (0, 0, -0.05 * long); tube([V(root), V(mid), V(e)], [high * 0.013, high * 0.010, high * 0.004], skin[1], seg=8)
        for c, s in ((e, 1.0), (mid + d * 0.1 * long + (0, 0, 0.10 * long), 0.75), (e + (g.normal(0, 0.08 * high), g.normal(0, 0.10 * high), 0.015 * high), 0.8)):
            m = int(620 * s); v = g.normal(size=(m, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); v[:, 2] = np.where(v[:, 2] < -0.25, -v[:, 2], v[:, 2]); P.append(c + v * np.array((0.105, 0.115, 0.040)) * high * s * (g.uniform(0.7, 1.08, m) * (1 + 0.20 * np.sin(v @ g.normal(0, 4, 3) + i)))[:, None]); N.append(v * (0.6, 0.6, 1.3))
    N = np.concatenate(N); leafy(np.concatenate(P), N / np.linalg.norm(N, axis=1, keepdims=True), 0.022, greens, seed, wild=0.6)


def forest(): woods(((bent_pine, -0.62, 0.70, 2.75), (bent_pine, -0.05, 0.98, 3.10), (bent_pine, -0.10, -0.24, 2.15)), 221, (), ((0.52, -0.40, 0.16),), HEATH); [boulder((x, y, z), s, i, fell(i), 1.0, 0.12, facets=9) for i, (x, y, z, s) in enumerate(((0.44, 0.02, 0.08, (0.24, 0.24, 0.20)), (-0.58, -0.44, 0.05, (0.17, 0.17, 0.13))))]
def barley(front=False): wheat(front, (0x8f8352, 0xa1935d, 0x7c7146), 1.04, 2700, 33, ears=(0xac9c66, 0xb8a872, 0x978754), big=1.7)


# ---------------------------------------------------------------- walls

def megalith_arm(axis, way, reach):
    """A wall for stepping over: one stone to a stride, set down where it was wanted."""
    g = random.Random(70 + 2 * axis + way); L = reach or LENGTH[axis] / 2; n = 1 if axis == 0 else 2; o = []
    for i in range(n):
        a, b = L * i / n, L * (i + 1) / n; u, w = (a + b) / 2, (b - a) * (0.99 if not reach else 0.92); h = 0.56 * g.uniform(0.92, 1.08); o.append(fieldstone(along(axis, u * way, g.uniform(-0.02, 0.02), h * 0.44), (w, 0.42 * g.uniform(0.92, 1.06), h * 1.02), fell(i + axis + way), g, 90 * axis)); v = (b - 0.01) * way; [fieldstone(along(axis, v, k * 0.17, 0.05), (0.17, 0.13, 0.12), fell(i + 2 + k), g, 40 * k) for k in (-1, 1) if b < L - 0.05 or reach]
    bpy.context.view_layer.update(); moss_on(o, 190, LICHEN_, 70 + axis + way, 0.040, 0.70); grass_line(axis, 0, (L + 0.03) * way, 0.20, 150, 730 + 2 * axis + way)


def megalith_middle(sides):
    if straight(sides) and sides: return
    g = random.Random(75)
    for x in ((-0.44, 0.44) if not sides else (0,)): o = [fieldstone((x, 0, 0.32), (0.46, 0.44, 0.72), fell(1), g, 12), *[fieldstone((x + a, b, 0.05), (0.20, 0.17, 0.13), fell(i), g, 40 * i) for i, (a, b) in enumerate(((0.24, -0.20), (-0.22, -0.23), (0.05, 0.28)))]]; bpy.context.view_layer.update(); moss_on(o[:1], 170, LICHEN_, 76, 0.040, 0.66)


def stride_wall(sides): pieces(sides, megalith_arm, megalith_middle)


# ---------------------------------------------------------------- big things

def tankard(x, y, z, r, high, k=0):
    """Staves, three hoops, a handle, and ale with a head on it."""
    n = 16; iron = paint(0x3a3835, metal=True, rough=0.65); q = (np.arange(n) + 0.5) / n * 6.283; many(np.column_stack([x + np.cos(q) * r, y + np.sin(q) * r, np.full(n, z + high / 2)]), (0.045, 6.283 * r / n * 0.98, high), (0x6a543a, 0x775f43, 0x5e4a33), turn=np.column_stack([0 * q, 0 * q, np.degrees(q)]), kind="leather", grain=0.8, seed=k, bevel=0.01); [tube([V((x + (r + 0.028) * math.cos(a), y + (r + 0.028) * math.sin(a), z + high * h)) for a in np.linspace(0, 6.283, 33)], [0.018] * 33, iron, seg=6, n=1) for h in (0.12, 0.52, 0.90)]
    tube([V((x + r * 0.98, y - 0.03, z + high * 0.82)), V((x + r * 1.75, y - 0.06, z + high * 0.80)), V((x + r * 1.80, y - 0.06, z + high * 0.32)), V((x + r * 1.0, y - 0.03, z + high * 0.22))], [0.040] * 4, oaken(1), seg=10); g = np.random.default_rng(k); m = 60; a, d = g.uniform(0, 6.283, m), np.sqrt(g.random(m)) * r * 0.86; [ball((x + math.cos(u) * v, y + math.sin(u) * v, z + high * 0.93), (w, w, w * 0.7), paint(0xb8ab8a, rough=0.8)) for u, v, w in zip(a, d, g.uniform(0.03, 0.065, m))]


def platter(x, y, z, r, k=0): lathe([(0, 0.0), (r * 0.62, 0.0), (r, 0.075), (r * 1.02, 0.095), (r * 0.94, 0.095), (r * 0.62, 0.030), (0, 0.028)], paint((0x6e6a62, 0x7a5e44)[k % 2], metal=k % 2 == 0, rough=0.55), 48, (x, y, z), raw=True)
def loaf(x, y, z, a, b, turn=0): o = [boulder((0, 0, b * 0.42), (a, b * 1.1, b * 0.78), 5, paint(0x7d5a34, kind="leather", grain=0.35), 1.0, 0.04, facets=0)]; o += [tube([V((u - 0.05, -b * 0.75, b * 0.95)), V((u, 0, b * 1.17)), V((u + 0.05, b * 0.75, b * 0.95))], [0.012, 0.045, 0.012], paint(0xa8895a, kind="leather", grain=0.3), seg=8) for u in np.linspace(-a * 0.5, a * 0.5, 4)]; place(o, (x, y, z), (0, 0, turn))
def long_bone(a, b, r, mat):
    a, b = V(a), V(b); s = (b - a).cross(V((0, 0, 1))).normalized() * r * 0.8; return [tube([a, a.lerp(b, 0.12), a.lerp(b, 0.3), a.lerp(b, 0.7), a.lerp(b, 0.88), b], [r * 1.1, r * 1.3, r * 0.75, r * 0.75, r * 1.3, r * 1.1], mat, seg=12, n=3), *[ball(p + s * k, (r * 1.05, r * 1.05, r * 0.95), mat) for p in (a, b) for k in (-1, 1)]]


def the_table(seed=241):
    """The giants' table. The first pact was signed here, by the ones who could see over the edge."""
    p = plot(3, 2); y0, y1 = p.mid - 1.36, p.mid + 1.62; top, t = 1.16, 0.26; g = random.Random(seed); n, m = 150, 110; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m)); a, b, mid = 2.02, (y1 - y0) / 2, (y0 + y1) / 2; U, W_ = X * a, mid + Y * b; e = np.minimum((1 - np.abs(X)) * a, (1 - np.abs(Y)) * b) - 0.045 * (1 + np.sin(5 * U + 2) * np.sin(4 * W_) + 0.5 * np.sin(13 * U - 9 * W_)); cut = (np.abs(U - 0.55 - 0.05 * np.sin(3 * W_)) < 0.028)
    H = top - t + t * np.clip(e / 0.085, 0, 1) ** 0.45 + 0.010 * np.sin(4 * U) * np.sin(3 * W_) - 0.10 * cut; k = np.clip(0.5 + 0.3 * np.sin(1.7 * U + 1) * np.sin(1.3 * W_) + 0.2 * np.sin(6 * U + 4 * W_), 0, 1); C = blend(blend(np.tile(hue(0x86806f), (*U.shape, 1)), hue(0x9b9482), k), hue(0x6f7350), 0.55 * np.clip(np.sin(2.3 * U + 4) + np.sin(1.9 * W_ + 1) - 0.7, 0, 1)); C = blend(C, hue(0x3c382e), 0.9 * cut); C = blend(C, hue(0x5f594b), 0.6 * (e < 0.03))
    skin(U, W_, H, C, paint(0x808080, kind="ashlar", tint=True, rough=0.92), keep=e > -0.01); box((2 * a - 0.16, 2 * b - 0.18, 0.10), (0, mid, top - t + 0.03), paint(0x4d483d, kind="ashlar"), 0.02)
    [fieldstone((x, y, top / 2 - 0.12), (0.62, 0.52, top - 0.08), fell(i), g, 20 * i) for i, (x, y) in enumerate(((-1.52, y0 + 0.40), (1.50, y0 + 0.42), (0.05, y0 + 0.55), (-1.5, y1 - 0.4), (1.5, y1 - 0.4)))]
    z = top + 0.005; tankard(-1.42, mid + 0.62, z, 0.27, 0.62, 1); tankard(1.60, mid - 0.45, z, 0.24, 0.54, 2); platter(-0.98, mid - 0.62, z, 0.50, 0); [long_bone((-1.26, mid - 0.70 + 0.2 * i, z + 0.12 + 0.03 * i), (-0.70, mid - 0.66 + 0.14 * i, z + 0.13 + 0.02 * i), 0.050, paint(0x9d9074, kind="bone", rough=0.8)) for i in range(2)]; platter(1.02, mid + 0.70, z, 0.46, 1); loaf(1.02, mid + 0.72, z + 0.05, 0.36, 0.25, 24)
    # The pact itself, held down by an inkwell, a quill as long as a lance, and somebody's knife
    u, v = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(-1, 1, 60)); c, s_ = math.cos(-0.12), math.sin(-0.12); w, l = 0.47, 0.72; x, y = u * w, v * l; Z = z + 0.012 + 0.12 * np.clip(np.abs(v) - 0.86, 0, 1) ** 1.0 * (1 + 0.4 * np.sin(3 * u)) + 0.006 * np.sin(5 * x) * np.sin(4 * y); line = (np.abs((v * 9) % 1 - 0.5) < 0.17) & (np.abs(u) < 0.72 - 0.25 * (np.floor(v * 9) % 3 == 0)) & (v < 0.72) & (v > -0.42) & (np.sin(47 * u + 5 * np.floor(v * 9)) > -0.75); P_ = blend(np.tile(hue(0xb3a47c), (*u.shape, 1)), hue(0x8d7a52), 0.6 * np.clip(np.maximum(np.abs(u), np.abs(v)) * 6 - 5, 0, 1) + 0.15 * np.sin(3 * u) * np.sin(4 * v)); P_ = blend(P_, hue(0x4a3a28), 0.65 * line); skin(0.10 + c * x - s_ * y, mid - 0.02 + s_ * x + c * y, Z, P_, tint_paint(0.9)); [ball((0.10 + a_, mid - 0.52 + 0.02 * i, z + 0.025), (0.060, 0.075, 0.022), paint(0x7d1f1c, rough=0.4)) for i, a_ in enumerate((-0.26, -0.06, 0.14, 0.32))]
    lathe([(0.0, 0), (0.125, 0), (0.15, 0.07), (0.12, 0.17), (0.075, 0.20), (0.085, 0.23), (0.055, 0.23), (0, 0.18)], paint(0x2c333a, rough=0.3), 30, (0.84, mid - 0.16, z), raw=True); q0, q1 = np.array((0.84, mid - 0.16, z + 0.16)), np.array((1.22, mid + 0.02, z + 1.02)); tq = np.linspace(0, 1, 34); stem = q0 + (q1 - q0) * tq[:, None] + np.outer(np.sin(3.14 * tq), (-0.05, 0, 0.03)); tube([V(r_) for r_ in stem], [0.016 * (1 - 0.7 * i) for i in tq], paint(0xa9a084, kind="bone"), seg=7, n=1); d = (q1 - q0) / np.linalg.norm(q1 - q0); side = np.cross(d, (0.2, -1, 0.3)); side /= np.linalg.norm(side); S = [np.stack([stem[i] + (d * 0.55 + side * k * 0.75) * 0.15 * math.sin(math.pi * min(1, (tq[i] - 0.28) / 0.74)) ** 0.6 * j / 3 for j in range(4)]) for i in np.repeat(np.arange(10, 34), 7) for k in (-1, 1)]; strands_object(np.array(S) + np.random.default_rng(1).normal(0, 0.006, (len(S), 1, 3)), hair_paint(0xa39d8c), 0.010)
    m1 = paint(0x7d8184, metal=True, rough=0.4); place([plate([(-0.52, -0.045), (0.36, -0.07), (0.52, 0.0), (0.38, 0.055), (-0.52, 0.045)], 0.018, m1, 0.004), log((-0.80, 0, 0), (-0.50, 0, 0), 0.055, oaken(0), 3)], (0.15, y0 + 0.42, z + 0.045), (90, 0, 7))
    x = -0.62; r_ = timber(0x7a6546); [beam((x + k * 0.13, y0 - 0.42, 0), (x + k * 0.12, y0 + 0.06, top + 0.16), 0.045, r_, 0.004) for k in (-1, 1)]; [beam((x - 0.13, y0 - 0.42 + 0.48 * a_ / 1.32, a_), (x + 0.13, y0 - 0.42 + 0.48 * a_ / 1.32, a_), 0.032, r_, 0.003) for a_ in np.arange(0.14, 1.2, 0.17)]  # how everyone else got up
    log((1.12, y0 - 0.52, -0.02), (1.14, y0 - 0.52, 0.46), 0.33, oaken(2), 9); log((-1.72, y0 - 0.48, -0.02), (-1.72, y0 - 0.48, 0.40), 0.30, oaken(1), 10); patch(4.2, 4.6, (0x4d4530, 0x5c5138, 0x43392a), seed, 5200, 0.045, shape=lambda u, v: (u, v + p.mid)); ring_grass(p, seed, 110)


def rowan(x, y, h, seed): tree(x, y, h, seed, greens=(0x47542a, 0x64713a, 0x85894c), bark=0x7d776a, spread=0.20, clear=0.40, clumps=13, each=560, leaf=0.026, thick=0.020, fruit=(0xa8421e, 60))
def forest_2(): woods(((bent_pine, -0.48, 0.56, 2.60), (rowan, 0.36, 0.86, 2.75)), 224, (), ((-0.40, -0.40, 0.16), (0.56, -0.30, 0.18)), HEATH); boulder((0.28, -0.22, 0.16), (0.34, 0.32, 0.34), 7, fell(3), 1.0, 0.10, facets=10); boulder((-0.06, -0.42, 0.05), (0.15, 0.15, 0.12), 8, fell(1), 1.0, 0.10, facets=8)
def forest_3(): woods(((bent_pine, -0.52, 0.94, 3.20), (bent_pine, -0.42, 0.06, 2.30, dict(bend=0.42)), (bent_pine, 0.14, 0.62, 1.70)), 227, (), ((0.44, -0.44, 0.17),), HEATH); log((-0.30, -0.44, 0.10), (0.42, -0.20, 0.09), 0.115, oaken(1), 8, 0.2)


GORSE_ = (0x2f3c1f, 0x4a5a2c, 0x6b743c)
def boot(seed=242):
    """The left one. He came back for it years later, but by then there was a tree in it, and he is fond of trees."""
    p = plot(2, 2); y = p.mid - 0.05; x = 0.42; patch(2.9, 4.4, (0x4d4530, 0x5c5138, 0x43392a), seed, 4200, 0.045, shape=lambda u, v: (u, v + p.mid))
    def shape(P):
        egg, limb, melt, cut_ = clay.egg, clay.limb, clay.melt, clay.carve; Q = P * (1, 1 / 1.30, 1); a = np.sin(9 * Q[:, 2] + 2.5 * np.sin(2 * Q[:, 0] + 1)) * np.exp(-((Q[:, 2] - 0.95) / 0.30) ** 2)
        d = limb(Q, [(x, 0.02, 0.35), (x + 0.02, 0.02, 1.0), (x - 0.03, 0, 1.55), (x - 0.06, 0, 1.95)], [0.50, 0.47, 0.54, 0.60]); d = melt(d, egg(Q, (x + 0.08, 0.02, 0.34), (0.53, 0.50, 0.40)), 0.10); d = melt(d, limb(Q, [(x, 0, 0.42), (-0.30, -0.02, 0.38), (-0.78, -0.03, 0.30)], [0.46, 0.42, 0.38]), 0.16); d = d + 0.022 * a
        d = np.maximum(d, 0.075 - Q[:, 2]); sole = np.maximum(melt(egg(Q, (x + 0.05, 0.02, 0.06), (0.60, 0.55, 0.40)), limb(Q, [(x, 0, 0.06), (-0.80, -0.03, 0.06)], [0.52, 0.47]), 0.12), np.maximum(Q[:, 2] - 0.12, -0.03 - Q[:, 2])); d = np.minimum(d, sole)
        d = np.maximum(d, Q[:, 2] - 1.95 - 0.07 * np.sin(3 * Q[:, 0] + 1) - 0.02 * np.sin(17 * Q[:, 0] + 9 * Q[:, 1])); return cut_(d, limb(Q, [(x - 0.06, 0, 2.3), (x - 0.03, 0, 1.5)], [0.52, 0.45]), 0.03)
    V_, F, _ = clay.sculpt(shape, (-1.35, -1.05, -0.05), (1.35, 1.10, 2.15), 0.024, ("giant boot", 2)); g = np.random.default_rng(seed); n = len(V_); k = np.clip(0.5 + 0.35 * np.sin(2.3 * V_[:, 0] + 1) * np.sin(2.9 * V_[:, 2]) + 0.15 * np.sin(11 * V_[:, 0] + 7 * V_[:, 2]) + g.normal(0, 0.05, n), 0, 1); C = blend(np.tile(hue(0x5a4029), (n, 1)), hue(0x80603f), k); C = blend(C, hue(0x3a2c20), 0.85 * (V_[:, 2] < 0.125)); moss = np.clip(1.4 * np.sin(1.7 * V_[:, 0] + 2.5) * np.sin(3 * V_[:, 1] + 1) - 0.2 + 0.3 * np.sin(13 * V_[:, 0] + 9 * V_[:, 1]), 0, 1) * (V_[:, 2] < 1.0) * (V_[:, 2] > 0.2); C = blend(C, hue(0x5a6434), 0.7 * moss); solid(V_ + np.array((0, y, 0)), F, paint(0x808080, kind="leather", grain=0.5, tint=True, rough=0.9), tint=np.clip(C, 0.003, 1))
    rope = paint(0x9a8a64, kind="leather", grain=0.5)
    for i in range(6): z = 0.72 + 0.20 * i; fx = x - 0.40 - 0.03 * i + 0.10 * max(0, 2 - i); w = 0.24; [ball((fx + 0.05, y + a * w * 1.25, z), (0.045, 0.045, 0.045), paint(0x3a3834, metal=True, rough=0.6)) for a in (-1, 1)]
    for i in range(5): z = 0.74 + 0.20 * i; fx = x - 0.44 - 0.03 * i; q = np.linspace(-1, 1, 7); tube([V((x + 0.02 + 0.49 * math.sin(a * 0.9 - 0.75), y - 0.62 * math.cos(a * 0.9 - 0.75) - 0.035, z + 0.09 * a)) for a in q], [0.026] * 7, rope, seg=7, n=2)
    tube([V((x - 0.30, y - 0.62, 0.72)), V((x - 0.45, y - 0.85, 0.35)), V((x - 0.30, y - 1.05, 0.03)), V((x + 0.35, y - 1.15, 0.03)), V((x + 0.80, y - 0.95, 0.03))], [0.028] * 5, rope, seg=8, n=5)
    ball((x - 0.05, y, 1.80), (0.50, 0.64, 0.06), paint(0x3a3022, rough=1.0)); before = set(bpy.context.scene.objects); rowan(x - 0.05, y + 0.05, 2.45, 12); [setattr(o.location, "z", o.location.z + 1.62) for o in bpy.context.scene.objects if o not in before]; r = np.random.default_rng(4); m = 700; q, d = r.uniform(0, 6.283, m), np.sqrt(r.random(m)); blades(np.column_stack([x - 0.05 + np.cos(q) * d * 0.50, y + np.sin(q) * d * 0.62, np.arange(m), r.uniform(0.6, 1.4, m), r.integers(3, size=m)]), HEATH, 0.13, seed=3, base=np.full(m, 1.83))
    d_ = (-0.62, y - 0.52); box((0.30, 0.03, 0.02), (d_[0], d_[1], 0.02), paint(0x2a2018), 0); [boulder((a, y + b, 0.06), (0.20, 0.18, 0.14), i, fell(i), 1.0, 0.10, facets=8) for i, (a, b) in enumerate(((-1.15, 1.25), (1.12, -1.35), (1.18, 1.10), (-1.10, -1.45)))]; ring_grass(p, seed, 110)


def chopping(seed=243):
    """His axe, where he left it. He only meant to go in for a moment, and giants have long moments."""
    p = plot(2, 1); y = p.mid + 0.05; c = -0.42; log((c, y, -0.05), (c + 0.02, y + 0.04, 0.80), 0.80, oaken(1), 21, 0.0); lathe([(0.77, 0.80), (0.76, 0.812), (0, 0.812)], paint(0x8a7350, kind="leather", grain=0.8), 60, (c + 0.02, y + 0.04, 0), wobble=lambda q, k: 1 + 0.03 * math.sin(3 * q) + 0.02 * math.sin(7 * q), raw=True); [tube([V((c + 0.02 + r * math.cos(q) * (1 + 0.03 * math.sin(3 * q)), y + 0.04 + r * math.sin(q), 0.815)) for q in np.linspace(0, 6.283, 41)], [0.007] * 41, paint(0x5f4b30), seg=5, n=1) for r in (0.10, 0.22, 0.34, 0.45, 0.57, 0.68)]
    m = paint(0x7d8184, metal=True, rough=0.4); d = paint(0x4a4a48, metal=True, rough=0.7); at = V((c - 0.10, y, 1.38)); t = 160; place([plate([(-0.13, -0.12), (0.13, -0.12), (0.17, 0.18), (0.45, 0.56), (0.24, 0.63), (0.0, 0.66), (-0.24, 0.63), (-0.45, 0.56), (-0.17, 0.18)][::-1], 0.11, d, 0.02), plate([(0.45, 0.56), (0.27, 0.65), (0.0, 0.70), (-0.27, 0.65), (-0.45, 0.56), (-0.36, 0.46), (0.0, 0.55), (0.36, 0.46)][::-1], 0.055, m, 0.01), box((0.32, 0.22, 0.26), (0, 0, -0.02), d, 0.03)], tuple(at), (0, t, 0)); u = V((math.cos(math.radians(20)), 0, math.sin(math.radians(20)))); log(tuple(at - u * 0.24), tuple(at + u * 1.42 + V((0, -0.10, 0.05))), 0.070, oaken(3), 22); [tube([at + u * (0.95 + 0.055 * i) + V((-0.084 * math.sin(math.radians(20)) * math.sin(q), 0.084 * math.cos(q) - 0.07, 0.084 * math.cos(math.radians(20)) * math.sin(q) + 0.03)) for q in np.linspace(0, 6.283, 13)], [0.022] * 13, hide(i), seg=6, n=1) for i in range(6)]
    log((0.62, y - 0.30, 0.20), (1.36, y - 0.12, 0.20), 0.21, oaken(0), 23); log((0.55, y + 0.42, 0.24), (1.30, y + 0.62, 0.24), 0.25, oaken(1), 24); log((0.68, y + 0.10, 0.52), (1.30, y + 0.24, 0.52), 0.19, oaken(2), 25); g = np.random.default_rng(seed); many(np.column_stack([g.normal(0.0, 0.50, 34), y - 0.98 + g.normal(0, 0.09, 34), np.full(34, 0.03)]), g.uniform(0.6, 1.4, (34, 1)) * np.array((0.17, 0.07, 0.035)), (0xa58d66, 0xb39a70, 0x8a7350), turn=25, seed=seed, kind="leather", grain=0.7, bevel=0.006); ring_grass(p, seed, 130)


def supper(seed=244):
    """The pot. It holds an ox, the ox's cart, and whatever was on the cart. It has gone cold, but only just."""
    p = plot(3, 3); y = p.mid + 0.1; g = random.Random(seed); patch(4.2, 7.0, (0x2c2620, 0x3a3228, 0x4d4530), seed, 9500, 0.05, shape=lambda u, v: (u, v + p.mid)); patch(2.6, 3.6, (0x211d1a, 0x2c2622, 0x57524a), seed + 1, 5200, 0.05, z=0.010, shape=lambda u, v: (u, v + y))
    for i in range(13): q = i / 13 * 6.283 + 0.1; boulder((1.42 * math.cos(q), y + 1.95 * math.sin(q), 0.12), (0.30, 0.32, 0.25), seed + i, fell(i), 1.0, 0.10, facets=9)
    [log((1.15 * math.cos(q), y + 1.5 * math.sin(q), 0.13), (0.22 * math.cos(q + 0.3), y + 0.3 * math.sin(q + 0.3), 0.30), 0.145, paint((0x2b211a, 0x3f3023)[i % 2], kind="leather", grain=0.9), 30 + i) for i, q in enumerate((0.3, 1.4, 2.6, 3.7, 4.5, 5.5))]; [ball((g.gauss(0, 0.42), y + g.gauss(-0.1, 0.5), 0.10 + 0.08 * g.random()), (0.09, 0.09, 0.06), paint((0xb4541c, 0x8e3414, 0xc8702a)[i % 3], glow=0.9)) for i in range(34)]
    iron = paint(0x2b2b2c, metal=True, rough=0.65); r = 1.02; z = 0.55; o = lathe([(0, 0), (0.55 * r, 0.03), (0.90 * r, 0.26), (1.0 * r, 0.62), (0.93 * r, 1.02), (0.86 * r, 1.12), (0.95 * r, 1.20), (0.98 * r, 1.25), (0.86 * r, 1.25), (0.80 * r, 1.10), (0, 1.00)], iron, 72, raw=True); o.location = (0, y, z); o.scale.y = 1.22; stew = ball((0, y, z + 1.09), (0.83 * r, 1.0 * r, 0.03), paint(0x6d4c22, rough=0.35)); G = np.random.default_rng(5)
    for i in range(30): q, d = G.uniform(0, 6.283), math.sqrt(G.random()) * 0.72; k = i % 4; at = (d * math.cos(q), y + 1.2 * d * math.sin(q), z + 1.12); s_ = G.uniform(0.06, 0.13); (ball(at, (s_, s_, s_ * 0.5), paint(0xa4551e, rough=0.5)) if k == 0 else ball(at, (s_ * 0.9, s_ * 1.2, s_ * 0.5), paint(0x9d8f62, rough=0.6)) if k == 1 else ball(at, (s_ * 0.4, s_ * 0.4, 0.02), paint(0x8a6a34, rough=0.3)) if k == 2 else ball(at, (s_ * 1.1, s_ * 0.6, 0.02), paint(0x5a6a2c, rough=0.6)))
    log((0.36, y + 0.25, z + 1.10), (1.30, y + 0.95, z + 2.05), 0.085, oaken(3), 44); [tube([V((k * 0.98 * r, y - 0.02, z + 1.02)), V((k * 1.20 * r, y - 0.05, z + 0.98)), V((k * 1.18 * r, y - 0.05, z + 0.70)), V((k * 1.0 * r, y - 0.02, z + 0.66))], [0.050] * 4, iron, seg=10) for k in (-1, 1)]
    x, v = -1.42, p.y0 + 1.05; [long_bone((x + 0.08 * i, v - 0.30 + 0.28 * i, 0.12 + 0.05 * i), (x + 0.95 - 0.1 * i, v - 0.05 + 0.22 * i, 0.12), 0.085, paint((0x9d9074, 0xa99c80)[i % 2], kind="bone", rough=0.8)) for i in range(3)]; log((1.30, p.y0 + 1.15, -0.02), (1.30, p.y0 + 1.15, 0.56), 0.36, oaken(2), 45); ladder_(0.70, p.y0 + 1.45, 0.0, 0.52, y - 1.10, z + 1.25); ring_grass(p, seed, 90)


def spoon(seed=6):
    """A spoon. Two children crossed the loch in it once, and it handled well."""
    m = paint(0x8a6d48, kind="leather", grain=0.9); n, k = 60, 26; U, W_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, k)); L = -1.38 + 2.72 * U; bowl = np.clip(1 - np.abs((U - 0.23) / 0.23) ** 2.3, 0, 1) ** 0.5; half = np.maximum(0.52 * bowl, 0.075 + 0.055 * np.clip((U - 0.88) / 0.10, 0, 1)) * np.clip((1.0 - U) / 0.02, 0.2, 1); deep = 0.30 * bowl
    def side(d): Z = 0.36 + 0.20 * np.clip(U - 0.46, 0, 1) - deep * (1 - np.abs(W_) ** 2.4) - d * (0.9 - 0.75 * np.abs(W_) ** 4) * (1 - 0.6 * (deep > 0.02) * np.abs(W_) ** 2); return np.stack([L, 0.05 + W_ * half * 1.25, Z], -1).reshape(-1, 3)
    a = (np.arange(k - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([a, a + 1, a + n + 1, a + n], 1); c = n * k; rim = [(i, i + 1, c + i + 1, c + i) for i in range(n - 1)] + [((k - 1) * n + i, c + (k - 1) * n + i, c + (k - 1) * n + i + 1, (k - 1) * n + i + 1) for i in range(n - 1)] + [(j * n + e, c + j * n + e, c + (j + 1) * n + e, (j + 1) * n + e)[::1 if e else -1] for j in range(k - 1) for e in (0, n - 1)]; place(solid(np.concatenate([side(0), side(0.085)]), np.concatenate([F, F[:, ::-1] + c, np.array(rim)]), m), (0, 0.05, 0.02), (0, 3, 6))
    place([ball((-0.76, 0.03, 0.155), (0.40, 0.44, 0.02), paint(0x39372c, rough=0.12)), box((0.05, 1.02, 0.045), (-0.60, 0.05, 0.40), timber(0x6d573c), 0.006), box((0.13, 0.13, 0.10), (-0.92, 0.12, 0.19), timber(0x5c4a34), 0.01)], (0, 0.05, 0.02), (0, 3, 6)); beam((-0.75, -0.62, 0.02), (0.10, -0.52, 0.05), 0.030, timber(0x7a6346)); box((0.22, 0.10, 0.02), (-0.83, -0.63, 0.03), timber(0x7a6346), 0.006, (0, 0, 6))
    [boulder((x, y, 0.09), (0.20, 0.17, 0.14), i, fell(i), 1.0, 0.1, facets=8) for i, (x, y) in enumerate(((0.62, 0.06), (0.86, -0.18)))]; fern(1.20, -0.36, 0.20, 3); grass_round(((-0.76, -0.40, 0.4), (-0.4, 0.4, 0.4), (0.62, 0.0, 0.2), (1.1, 0.2, 0.2)), seed)


def edge_stone(i, x, y, turn, g, p): boulder((x, y, 0.09), (g.uniform(0.17, 0.27), 0.17, g.uniform(0.16, 0.27)), 70 + i, fell(i), 1.0, 0.08, facets=9)  # set down one by one, by somebody with large hands
def hill_look(): return dict(edge=edge_stone, step=0.52, turf=(0x7b7550, 0x958d63, 0xaea578, 0xb8af86), soil_=(0x40362a, 0x54483a), stone=FELL[:3], rock=tor)
def balanced(seed=2):
    """Somebody very large was bored here, and patient."""
    z = 0.0
    for i, (r, h, dx) in enumerate(((0.52, 0.30, 0.0), (0.40, 0.24, 0.05), (0.44, 0.17, -0.06), (0.28, 0.20, 0.04), (0.16, 0.14, 0.0), (0.09, 0.08, 0.02))): boulder((dx, 0.14, z + h * 0.80), (r, r * 0.92, h), seed + i, fell(i), 1.0, 0.07, facets=9); z += h * 1.56
    bpy.context.view_layer.update(); moss_on(rocks_in()[:3], 170, LICHEN_, 7, 0.040, 0.7); grass_round(((0, 0.05, 0.5), (0.1, -0.1, 0.4)), seed); boulder((0.52, -0.34, 0.06), (0.16, 0.15, 0.12), 9, fell(3), 1.0, 0.1, facets=8)


def tooth(seed=3):
    """A milk tooth. The hole is where the good intentions stopped."""
    def shape(P): Q = P * (1, 1 / 1.15, 1); M = np.column_stack([np.abs(Q[:, 0]), np.abs(Q[:, 1]), Q[:, 2]]); d = clay.melt(clay.block(Q, (0, 0, 0.84), (0.40, 0.37, 0.27), 0.20), clay.egg(M, (0.21, 0.19, 1.06), (0.20, 0.19, 0.14)), 0.09); d = clay.melt(d, clay.limb(M, [(0.19, 0.16, 0.66), (0.25, 0.20, 0.36), (0.27, 0.21, -0.08)], [0.20, 0.15, 0.09]), 0.12); return clay.carve(d, clay.egg(Q, (-0.13, -0.22, 1.18), (0.12, 0.11, 0.14)), 0.03) + 0.006 * np.sin(15 * Q[:, 0] + 3 * Q[:, 2]) * np.sin(13 * Q[:, 1])
    V_, F, _ = clay.sculpt(shape, (-0.62, -0.62, -0.06), (0.62, 0.62, 1.32), 0.016, ("giant tooth", 2)); k = np.clip((0.75 - V_[:, 2]) * 1.8 + 0.2 * np.sin(9 * V_[:, 0] + 5 * V_[:, 2]), 0, 1); C = blend(np.tile(hue(0x92855f), (len(V_), 1)), hue(0x5c4a31), 0.9 * k); hole = np.exp(-(((V_ - np.array((-0.13, -0.24, 1.14))) ** 2).sum(1) / 0.020)); C = blend(C, hue(0x2a2018), np.clip(1.2 * hole, 0, 1)); place(solid(V_, F, paint(0x808080, tint=True, rough=0.42), tint=np.clip(C, 0.003, 1)), (0.0, 0.14, -0.06), (-6, 9, 14)); [boulder((x, y, 0.06), (0.17, 0.15, 0.13), i, fell(i), 1.0, 0.1, facets=8) for i, (x, y) in enumerate(((-0.52, -0.20), (0.54, -0.10), (0.30, -0.38)))]; grass_round(((-0.2, 0.0, 0.25), (0.25, 0.0, 0.25), (-0.5, -0.2, 0.18), (0.5, -0.1, 0.18)), seed)


def lunch(seed=1): cheese(-0.24, 0.12, 0, 0.44, 0.32); loaf(0.40, -0.10, 0.0, 0.32, 0.24, 62); crumbs(0.05, -0.42, 22, 0.13, (0xb08f48, 0xa8895a, 0x8d6c42), 3, 0.045, 0.02); grass_round(((-0.24, 0.08, 0.46), (0.40, -0.12, 0.34)), seed)
def turnips(seed=2):
    """A sack for one hand, theirs."""
    sack(-0.24, 0.16, 0.66, paint(0x7a6b4c), 3); m = paint(0x9a8a78, rough=0.6)
    for i, (x, y, r) in enumerate(((0.32, 0.18, 0.23), (0.50, -0.18, 0.20), (0.10, -0.26, 0.21))): place([lathe([(0, 0), (0.12 * r, 0.05 * r), (0.70 * r, 0.75 * r), (r, 1.25 * r), (0.80 * r, 1.75 * r), (0.22 * r, 1.98 * r), (0, 1.98 * r)], m, 28, raw=True), lathe([(1.004 * r, 1.22 * r), (0.93 * r, 1.55 * r), (0.60 * r, 1.88 * r), (0.2 * r, 1.99 * r)], paint(0x6d4460, rough=0.6), 28, raw=True), *[tube([V((0, 0, 1.95 * r)), V((0.4 * r * math.cos(q), 0.4 * r * math.sin(q), 2.7 * r)), V((0.9 * r * math.cos(q), 0.9 * r * math.sin(q), 3.0 * r))], [(0.02, 0.012), (0.10 * r / 0.2 * 0.4, 0.008), (0.012, 0.004)], paint(0x5f7034), seg=8) for q in (0.5, 1.9, 3.1, 4.4, 5.6)]], (x, y, 0.0), (12 * (-1) ** i, 16 * (i - 1), 0))
    grass_round(((-0.24, 0.1, 0.40), (0.32, 0.14, 0.2), (0.5, -0.2, 0.2), (0.1, -0.3, 0.2)), seed)


def buttons(seed=3):
    """From one shirt. The thread was sold as rope."""
    for i, (x, y, z, r, t) in enumerate(((-0.38, 0.12, 0.0, 0.34, (0, 0, 0)), (-0.34, 0.14, 0.085, 0.30, (0, 3, 40)), (-0.42, 0.10, 0.165, 0.31, (2, -4, 10)), (0.16, -0.24, 0.0, 0.27, (0, 0, 20)), (-0.02, 0.30, 0.30, 0.29, (62, 0, 20)))):
        place([lathe([(0, 0.035), (0.66 * r, 0.035), (0.76 * r, 0.070), (0.94 * r, 0.070), (r, 0.045), (r, 0.015), (0.92 * r, 0), (0, 0)], paint((0x9d8f72, 0x5c4a38, 0x7a4a34, 0x5a6660, 0x8a7a5a)[i], kind="bone" if i % 4 == 0 else "leather", rough=0.55, grain=0.3), 48, raw=True), *[ball((a * 0.20 * r, b * 0.20 * r, 0.036), (0.085 * r, 0.085 * r, 0.008), paint(0x1c1712)) for a in (-1, 1) for b in (-1, 1)]], (x, y, z), t)
    x, y = 0.48, 0.16; [lathe([(0, h), (0.23, h), (0.24, h + 0.02), (0.23, h + 0.05), (0, h + 0.05)], oaken(1), 32, (x, y, 0), raw=True) for h in (0.0, 0.46)]; lathe([(0.17, 0.05), (0.19, 0.25), (0.17, 0.46)], paint(0x54603f), 32, (x, y, 0), raw=True); q = np.linspace(0, 6.283 * 13, 260); tube([V((x + (0.182 + 0.012 * math.sin(3 * a)) * math.cos(a), y + (0.182 + 0.012 * math.sin(3 * a)) * math.sin(a), 0.07 + 0.37 * a / q[-1])) for a in q], [0.016] * 260, paint(0x748052, kind="leather", grain=0.4), seg=6, n=1); tube([V((x - 0.12, y - 0.15, 0.12)), V((x - 0.10, y - 0.45, 0.02)), V((x + 0.10, y - 0.52, 0.02)), V((x + 0.16, y - 0.42, 0.02))], [0.015] * 4, paint(0x748052), seg=6); grass_round(((-0.38, 0.06, 0.36), (0.16, -0.26, 0.28), (x, y - 0.04, 0.25)), seed)


def spirit(seed=1):
    """What giants warm themselves with. One spoon of it, theirs, burns for an evening; the cask has never been near a fire yet."""
    y = 0.16; r, h = 0.40, 0.96; n = 18; prof = lambda t: r * (1 - 0.16 * (2 * t - 1) ** 2); iron = paint(0xb4b6b8, metal=True, rough=0.35)
    for i in range(n): q = (i + 0.5) / n * 6.283; T = np.linspace(0, 1, 9); tube([V((prof(t) * math.cos(q), y + prof(t) * math.sin(q), h * t)) for t in T], [(prof(0.5) * 3.3 / n, 0.030)] * 9, paint((0x6a543a, 0x775f43, 0x5e4a33)[i % 3], kind="leather", grain=0.8), seg=8, n=1, side=(-math.sin(q), math.cos(q), 0), round_ends=False)
    lathe([(prof(1) + 0.01, h - 0.10), (prof(1) + 0.01, h - 0.05), (0, h - 0.05)], oaken(1), 36, (0, y, 0), raw=True); lathe([(0, h - 0.04), (0.06, h - 0.04), (0.05, h + 0.04), (0, h + 0.04)], oaken(3), 14, (0.12, y, 0), raw=True)
    for t, w, m in ((0.07, 0.028, iron), (0.24, 0.024, iron), (0.76, 0.024, iron), (0.93, 0.028, iron), (0.50, 0.105, paint(DANGER, rough=0.7))): tube([V(((prof(t) + 0.028) * math.cos(q), y + (prof(t) + 0.028) * math.sin(q), h * t)) for q in np.linspace(0, 6.283, 49)], [(w, 0.012)] * 49, m, seg=8, n=1, side=(0, 0, 1))
    b = V((0.0, y - r - 0.02, 0.22)); tube([b, b + V((0, -0.14, 0))], [0.032, 0.028], paint(0xa07a36, metal=True, rough=0.35), seg=10, n=1); tube([b + V((0, -0.10, 0)), b + V((0, -0.10, 0.09))], [0.012, 0.012], paint(0xa07a36, metal=True, rough=0.35), seg=8, n=1); box((0.13, 0.024, 0.024), tuple(b + V((0, -0.10, 0.095))), paint(0xa07a36, metal=True, rough=0.35), 0.006); [ball((0.0, b.y - 0.13, 0.15 - 0.06 * i), (0.012, 0.012, 0.018), paint(0xc88a34, rough=0.1)) for i in range(2)]
    ball((0.0, b.y - 0.13, 0.006), (0.20, 0.16, 0.008), paint(0x7a5626, rough=0.08)); keg(-0.52, -0.12, 0.165, 0, seed=3); keg(0.53, 0.02, 0.170, 1, seed=4); keg(0.46, -0.34, 0.140, 2, seed=5); warning(-0.62, 0.22, 0.98, 3, 4); grass_round(((0, y - 0.05, 0.42), (-0.52, -0.16, 0.16), (0.53, -0.02, 0.16), (0.46, -0.36, 0.14)), 54)


def footprint(seed=1):
    """It has been here since before the flowers in it."""
    q = np.linspace(0, 6.283, 60, endpoint=False); patch(0.56, 0.95, (0x5d5238, 0x544731, 0x4b3f2c), seed, 1500, 0.020); o = [(0.115 * math.cos(a) * (1.25 if math.sin(a) > 0.1 else 0.9 if math.sin(a) < -0.5 else 1.0), 0.26 * math.sin(a), 0.034) for a in q]; mesh([(0, 0, 0.030)] + o, [(0, i + 1, (i + 1) % 60 + 1) for i in range(60)], paint(0x17120d, rough=0.9)); [ball((x, 0.30 - 0.8 * abs(x + 0.03), 0.034), (r, r * 1.4, 0.006), paint(0x17120d, rough=0.9)) for x, r in ((-0.12, 0.034), (-0.055, 0.030), (0.01, 0.027), (0.065, 0.024), (0.115, 0.020))]; cluster(40, 0.5, 0.9, seed, HEATH, 0.07)
def heather_tuft(seed=2): cluster(240, 0.62, 0.7, seed, HEATHER, 0.12, thick=0.010); cluster(90, 0.8, 0.9, seed + 1, GORSE, 0.08)
def cones(seed=3): g = np.random.default_rng(seed); [place(lathe([(0, 0), (0.030, 0.012), (0.036, 0.036), (0.026, 0.066), (0, 0.090)], paint((0x6a4c2c, 0x5a3f26)[i % 2], kind="leather", grain=0.8), 14, wobble=lambda q, k: 1 + 0.12 * math.sin(7 * q + 3 * k), raw=True), (g.normal(0, 0.14), g.normal(0, 0.18), 0.03), (80, 0, g.uniform(0, 360))) for i in range(7)]; cluster(70, 0.7, 0.8, seed, HEATH, 0.08)
def one_button(seed=4): r = 0.13; place([lathe([(0, 0.020), (0.66 * r, 0.020), (0.76 * r, 0.036), (0.94 * r, 0.036), (r, 0.022), (r, 0), (0, 0)], paint(0x8f8266, kind="bone", rough=0.55), 40, raw=True), *[ball((a * 0.20 * r, b * 0.20 * r, 0.021), (0.085 * r, 0.085 * r, 0.004), paint(0x1c1712)) for a in (-1, 1) for b in (-1, 1)]], (0, 0, 0.01), (7, 5, 20)); cluster(130, 0.6, 0.7, seed, HEATH, 0.08)
def lost_wool(seed=5): g = np.random.default_rng(seed); [boulder((g.normal(0, 0.09), g.normal(0, 0.10), 0.03), (0.05, 0.05, 0.035), i, paint(0xa39b86, kind="leather", grain=0.2), 1.0, 0.3, facets=0) for i in range(8)]; cluster(110, 0.6, 0.8, seed, HEATH, 0.10)


BLACK_EARTH = (0x3a3022, 0x50432f, 0x63543a)
CALEDON = dict(greens=(0x24331f, 0x42542e, 0x667440), bark=0x6b5340, ground=(0x3a3022, 0x4c402c, 0x55562f, 0x64603a))
GROUNDS = {"plain": heath, "road": giant_paving, "water": loch, "ford": burn, "marsh": bog, "forest": wood_floor, "hill": fellside}
THINGS = {**set_of_houses(TrunkHall, Tun), **set_of_houses(Dolmen, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"),
          "rocks-2x1": chopping, "rocks-2x2": lambda: crags(2, 2, 1.6, 245, FELL, ((-0.1, 0.3, 1.0), (0.5, 0.0, 0.7)), LICHEN_, rock=tor), "rocks-2x2b": boot, "rocks-3x2": lambda: crags(3, 2, 1.7, 246, FELL, ((0.35, 0.3, 1.0), (-0.45, 0.2, 0.75)), LICHEN_, rock=tor), "rocks-3x2b": the_table, "rocks-3x3": lambda: crags(3, 3, 2.1, 247, FELL, ((-0.1, 0.35, 1.0), (0.6, 0.05, 0.62), (-0.6, -0.25, 0.55)), LICHEN_, rock=tor), "rocks-3x3b": supper,
          **trees_of("great-tree", 2, 2, seed=64, **CALEDON), **trees_of("great-tree", 3, 3, seed=69, **CALEDON), **hills(241, **hill_look()), "crates-2x1": spoon, "forest": forest, "forest-2": forest_2, "forest-3": forest_3,
          "rocks": lambda: rocks_group(FELL, 6, rock=tor), "rocks-2": balanced, "rocks-3": tooth, "crates": lunch, "crates-2": turnips, "crates-3": buttons, "powder": spirit, "crops": barley, "crops-front": lambda: barley(True), "rubble": lambda: rubble(0x7b7568, 0x5c4a38),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, BLACK_EARTH, TRUNK[:3])) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lambda n: wall(n, (FELL, (0x8d8676, 0x979080, 0x827b6c), (0x6a6456, 0x625c4f, 0x746d5e)))), ("low-wall", stride_wall), ("hedge", lambda n: hedge(n, GORSE_, (0xa88a34, 0.045)))) for n in range(16)},
          "detail-1": footprint, "detail-2": heather_tuft, "detail-3": cones, "detail-4": one_button, "detail-5": lost_wool, "detail-6": lambda: pebbles(FELL, 6), "detail-7": lambda: dry_grass((0x9a8f5c, 0xaa9e6a, 0x857a4a), 7), "detail-8": lambda: puddle((0x2a241c, 0x5a5a52), BLACK_EARTH, 8)}
