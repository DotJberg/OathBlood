"""The land of the vampires: a park gone wild behind iron railings, wet slate, roses nobody cut, and the lights on in every room."""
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
from land_hive import pellets
from land_gnawers import candle
from land_undead import plate_flat, box_of
import clay

PARK, YEW_, ROSE_ = (0x46573a, 0x596b47, 0x708057), (0x17231a, 0x273a2a, 0x42583f), (0x5a1d30, 0x6e293e, 0x431524)
BRICK, TRIM, VIOLET = ((0x4d3a3e, 0x584347, 0x433236, 0x624c4e), (0x43353e, 0x4d3e48, 0x392d36, 0x574753), (0x57433f, 0x624d47, 0x4b3936, 0x6d5850)), (0x9d9588, 0x8f887c, 0xaaa294), (0x3d3e48, 0x484955, 0x34353e, 0x52525e)
LEAVES_ = (0x24361f, 0x3b5230, 0x5b6d42)
def ember(): return paint(0x99602c, glow=0.50)
def wrought(): return paint(0x23242a, metal=True, rough=0.55)
def trim(k=0): return paint(TRIM[k % 3], kind="ashlar", grain=0.2)
def ebony(k=0): return paint((0x2d2423, 0x38302c)[k % 2], kind="leather", grain=0.7)


# ---------------------------------------------------------------- ground

def park():
    """A lawn that was once cut on Tuesdays. Rose petals blow over it from somewhere."""
    h = 0.018 * waves(841, 0.7); land(h, colour(0x2f3424, 0x3f4230, 0.5 + 0.4 * waves(842, 0.4)), tint_paint(0.9)); tall = np.clip(waves(843, 0.8) - 0.5, 0, 1); lawn(90000, 844, (0x4e6041, 0x62754f, 0x79895f), None, 0.092, height=h); lawn(9000, 845, (0x6f7a52, 0x808860, 0x59694a), tall, 0.16, height=h, lean=0.55); flats(650, 846, 0.017, (*ROSE_, 0x5a3a2a), np.clip(grown(847, 0.55, 0.9, 0.55), 0, 1), z=0.085, sides=7)
    lawn(900, 848, (0x8f9484, 0x7f8576), grown(849, 0.5, 1.0, 0.8), 0.095, thick=0.011)


def wet_slate():
    """Slate, always just after rain. Nobody has ever seen it rain."""
    at, edge = cells(144, 851, 0.03); seam = np.exp(-(edge / 0.020) ** 2); wear = waves(852, 0.5); layer = np.sin(9 * waves(853, 0.6) + at); pool = np.clip(2.2 * waves(854, 0.8) - 1.3 - 1.2 * seam, 0, 1); C = colour(0x55585c, 0x6a6d71, 0.5 + 0.30 * wear + 0.12 * layer) * tone(at, 4, 0.10); C = blend(C, hue(0x5d5a68), 0.35 * grown(855, 0.4, 0.8, 0.5)); C = blend(C, blend(colour(0x3f444a, 0x72777c, np.clip(0.5 + 0.5 * waves(856, 0.7, 3.0, 2.0), 0, 1)), hue(0x888d91), 0.25 * ripples(857)[1]), 0.75 * pool)
    land((-0.024 * seam + 0.004 * layer) * (1 - pool), blend(C, hue(0x2d3029), 0.8 * seam * (1 - pool)), tint_paint(0.38)); lawn(8000, 858, PARK, np.clip(seam * grown(859, 0.5, 1.1, 0.0), 0, 1) * (pool < 0.05), 0.055); flats(260, 860, 0.017, ROSE_, None, z=0.010, sides=7)


def lily_pond(): water((0x0f1312, 0x1b2220), 0x59625f, 0.35, 0.12); flats(300, 862, 0.055, (0x33452f, 0x40553a, 0x2a3828), np.clip(grown(863, 0.45, 0.8, 0.4), 0, 1), 0.012, 14, 0.25); flats(130, 864, 0.020, (0x9d9588, 0x8a7a86), np.clip(grown(863, 0.45, 0.8, 0.4), 0, 1), 0.020, 7, 0, 0.3)
def stepping(): ford(0x1c2220, (0x3d3b38, 0x504d48, 0x2f2d2b), 0x7b8380, (0x85888c, 0x74787c, 0x93969a))
def sunken_garden(): marsh((0x2c2a22, 0x3d3a2e), (0x141a18, 0x28312d), (0x46573a, 0x596b47, 0x708057), (0x7d7f62, 0x6a6d52, 0x8a8a6e), 24000)
def copper_floor(): forest_floor((0x2a2422, 0x3a312e), PARK, (0x563238, 0x643c40, 0x47282f, 0x6d5347), 15000, 26000)
def deer_park(): highland((0x4a4636, 0x5a5644), (0x5d6c48, 0x708057, 0x838e66), (0x74787c, 0x85888c, 0x63676c))


# ---------------------------------------------------------------- how they build

def arched(half, high, n=11): return [(half, 0.0)] + [(half * math.cos(q), high - half * 0.8 + half * 0.8 * math.sin(q)) for q in np.linspace(0, math.pi, n)] + [(-half, 0.0)]


def tall_light(x, y, z, half, high, lit, k=0, balcony=False):
    """A high window with a round head, drawn curtains, and an ember light behind them that never moves."""
    o = arched(half, high); mesh([(x + u, y - 0.012, z + v) for u, v in o], [tuple(range(len(o)))], ember() if lit else paint(0x15141b, rough=0.18), smooth=False); line = [V((x + u * 1.16, y - 0.022, z + v * 1.03)) for u, v in o]; tube(line, [0.027] * len(line), trim(k), seg=8, n=1); box((half * 2.9, 0.085, 0.045), (x, y - 0.026, z - 0.02), trim(k + 1), 0.010); box((0.075, 0.060, 0.11), (x, y - 0.034, z + high + 0.025), trim(k + 2), 0.012); m = wrought()
    if lit: [mesh([(x + s * half * 0.98, y - 0.016, z), (x + s * half * 0.62, y - 0.016, z), (x + s * half * 0.36, y - 0.016, z + high * 0.86), (x + s * half * 0.80, y - 0.016, z + high * 0.86)][::-s], [(0, 1, 2, 3)], paint(0x33202c), smooth=False) for s in (-1, 1)]
    beam((x, y - 0.022, z), (x, y - 0.022, z + high), 0.013, m, 0); [beam((x - half, y - 0.022, z + high * h), (x + half, y - 0.022, z + high * h), 0.011, m, 0) for h in (0.30, 0.56, 0.80)]
    if balcony: w = half + 0.12; box((2 * w + 0.06, 0.20, 0.04), (x, y - 0.10, z - 0.04), trim(k), 0.010); [beam((x - w, y - 0.19, z + h), (x + w, y - 0.19, z + h), 0.017, m, 0) for h in (0.0, 0.21)]; [tube([V((x + u, y - 0.19, z)), V((x + u, y - 0.225, z + 0.08)), V((x + u, y - 0.19, z + 0.21))], [0.007] * 3, m, seg=5, n=3) for u in np.linspace(-w, w, 9)]


class RedHouse(Timbered):
    """A row of narrow fronts that lean on each other, each under its own steep gable: they were built by relatives."""
    plaster = 0x625460; door_at, panes = (0, 0, 1), ((-1, 1),); stone, wood, tile, moss = BRICK[0], 0x2f2624, VIOLET, (0x3f4436, 0x4a4f3e, 0x363b30); FLOOR, UPPER = (0x8d8779, 0x2d2b2e, 0x8d8779), (0x4f3428, 0x5a3c2e, 0x452d24); worn = (0x989082, 0xa39b8c); edge = (0x241b1b, 0x2e2323); wreck = VIOLET, (0.12, 0.17, 0.02), "ashlar"; rafters = (0x2f2624, 0x3d312c)
    GABLES = (("steep", 1.20), ("steps", 0.94), ("bell", 1.06))
    def kind(s, i): return (i + 1 + s.seed) % 3 if s.W == 3 else (0, 2)[i % 2] if s.W == 2 else 0
    def set_back(s, i): return (0.035, 0.0, 0.055)[s.kind(i)]

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z; gap = 0.27 + (s.wide if cut else 0)
        for i, t in enumerate(s.tiles):
            a, b = max(s.x0, t - TILE / 2), min(s.x1, t + TILE / 2); y = s.front_y + s.set_back(i) * (not cut); hexes = BRICK[s.kind(i)]
            for u, v in ([(a, s.door - gap), (s.door + gap, b)] if f == 0 and t == s.door else [(a, b)]): v - u > 0.03 and stonework(hexes, s.seed + 9 * i + f + int(9 * u), u, v, y, low, z + high - low, WALL, 0.066, 0.155)
            if f == 0: box((b - a, WALL + 0.05, 0.15), ((a + b) / 2, y - 0.004, 0.055), trim(1), 0.014) if t != s.door else [box((v - u, WALL + 0.05, 0.15), ((u + v) / 2, y - 0.004, 0.055), trim(1), 0.014) for u, v in ((a, s.door - gap), (s.door + gap, b)) if v - u > 0.03]
            if cut: continue
            many([(x, y - WALL / 2 - 0.008, low + (j + 0.5) * 0.132) for x in (a + 0.06, b - 0.06) for j in range(int((z + high - low) / 0.132))], [(0.10 + 0.035 * (j % 2), 0.05, 0.125) for x in (0, 1) for j in range(int((z + high - low) / 0.132))], TRIM, turn=0.3, seed=i, bevel=0.010)  # pale stones up the corners
            box((b - a + 0.01, WALL + 0.07, 0.055), ((a + b) / 2, y - 0.006, z + high - 0.03), trim(i), 0.014)
            for k in (-1, 1) if not (f == 0 and t == s.door) else (): lit = (3 * i + 2 * f + k + s.W) % 4 != 1; tall_light(t + k * TILE * 0.235, y - WALL / 2, z + 0.24, 0.135, 0.64, lit, i + k, f > 0 and s.kind(i) == 1)
            if f and t == s.door: pass
        if not cut and f == 0: s.doorway(z)
        if not cut: [tube([V((x, s.y0 - 0.045, low)), V((x, s.y0 - 0.045, z + high))], [0.024] * 2, wrought(), seg=8, n=1) for x in (t + TILE / 2 for t in s.tiles[:-1])]

    def doorway(s, z):
        """Black, polished, and it opens before one has knocked."""
        x, y = s.door, s.y0 + s.set_back(s.tiles.index(s.door)); m = wrought(); o = arched(0.20, 1.02); box((0.60, WALL - 0.02, STOREY - 0.10), (x, y + WALL / 2 + 0.03, z + (STOREY - 0.10) / 2), paint(BRICK[0][2], kind="ashlar"), 0); mesh([(x + u, y + 0.020, z + v) for u, v in o], [tuple(range(len(o)))], ember(), smooth=False); wooden([(x + k * 0.096, y + 0.010, z + 0.40) for k in (-1, 1)], (0.186, 0.040, 0.80), (0x1d1819, 0x231d1e), turn=0.0, seed=1, bevel=0.012); [box((0.110, 0.014, h), (x + k * 0.096, y - 0.014, z + c), ebony(1), 0.010) for k in (-1, 1) for c, h in ((0.19, 0.24), (0.56, 0.34))]; [ball((x + k * 0.028, y - 0.022, z + 0.40), (0.014, 0.014, 0.014), paint(0x8f7a3c, metal=True, rough=0.35)) for k in (-1, 1)]
        for q in np.linspace(0.4, 2.74, 5): beam((x, y + 0.008, z + 0.82), (x + 0.20 * math.cos(q), y + 0.008, z + 0.84 + 0.17 * math.sin(q)), 0.011, m, 0)
        box((0.42, 0.03, 0.035), (x, y + 0.004, z + 0.815), trim(0), 0.006); [box((0.10, 0.16, 0.98), (x + k * 0.27, y - 0.02, z + 0.46), trim(k + 1), 0.016) for k in (-1, 1)]; [box((0.14, 0.20, 0.06), (x + k * 0.27, y - 0.03, z + 0.96), trim(k), 0.012) for k in (-1, 1)]; box((0.74, 0.22, 0.06), (x, y - 0.03, z + 1.045), trim(2), 0.014); place(plate([(-0.36, 0), (0.36, 0), (0.0, 0.17)], 0.10, trim(1), 0.012), (x, y - 0.05, z + 1.07)); s.step(); [s.lamp(x + k * 0.43, y - 0.10, z + 0.70) for k in (-1, 1)]

    def lamp(s, x, y, z): m = wrought(); beam((x, y + 0.10, z + 0.10), (x, y - 0.02, z + 0.10), 0.014, m, 0); lathe([(0.030, -0.07), (0.044, 0.05)], paint(0xb8702c, glow=0.9), 6, (x, y - 0.02, z), raw=True); lathe([(0.055, 0.05), (0.030, 0.08), (0, 0.11)], m, 6, (x, y - 0.02, z), raw=True); lathe([(0.034, -0.085), (0.034, -0.065)], m, 6, (x, y - 0.02, z), raw=True)
    def step(s): [box((w, 0.15, 0.055), (s.door, s.y0 - 0.02 + 0.03 * i, 0.055 - 0.045 * i + 0.01), trim(i), 0.012) for i, w in enumerate((0.72, 0.88))]
    def rise(s, i): return s.GABLES[s.kind(i)][1] - 0.10
    def wings(s): return [Wing("y", t, TILE / 2 + (0.0 if s.W > 1 else 0.02), s.y0 + 0.10, s.y1 + 0.03, s.rise(i)) for i, t in enumerate(s.tiles)]
    def cover(s, r): r.shell(0x24242a); r.tiles(VIOLET, s.seed, wide=0.105, row=0.115, thick=0.016, moss=s.moss, rough=0.45, turn=1.0); r.ridges((0x5f5a5a, 0x6b6665), s.seed, (0.16, 0.08, 0.04))

    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); m = wrought()
        for i, t in enumerate(s.tiles):
            k, y, half, rise = s.kind(i), s.front_y + s.set_back(i), TILE / 2 - (0.03 if s.W > 1 else 0.05), s.GABLES[s.kind(i)][1]; rows = round(rise / 0.066); wide = {0: lambda h: half * (1 - h) + 0.05, 1: lambda h: half * (1 - math.floor(h * 5) / 5) * 0.98, 2: lambda h: half * (0.20 + 0.80 * (1 - h) ** 2.1 if h < 0.80 else 0.20)}[k]; B, S = [], []
            for j in range(rows): h = (j + 0.5) / rows; w = wide(h); n = max(1, round(2 * w / 0.155)); e = np.linspace(-w, w, n + 1) if j % 2 or n < 2 else np.concatenate([[-w], np.linspace(-w, w, n + 1)[:-1] + w / n, [w]]); B += [(t + (a + b) / 2, y, z + h * rise) for a, b in zip(e, e[1:])]; S += [(b - a - 0.006, WALL, rise / rows - 0.006) for a, b in zip(e, e[1:])]
            many(B, S, BRICK[k], turn=0.4, seed=s.seed + i, bevel=0.010); L = [(wide(h), h * rise) for h in np.linspace(0, 0.999, 26)]
            for d in (-1, 1):  # a coping of pale stone along its outline
                if k == 1: [box((half / 5 + 0.05, WALL + 0.06, 0.055), (t + d * (half * (1 - (j + 0.5) / 5) - 0.01), y, z + (j + 1) * rise / 5 + 0.01), trim(j), 0.012) for j in range(5)]
                else: tube([V((t + d * u, y, z + v + 0.02)) for u, v in L], [(0.036, WALL / 2 + 0.025)] * len(L), trim(1), seg=10, n=1, side=(0, 1, 0))
            top = z + rise; o = [(0.12 * math.cos(q), 0.12 * math.sin(q)) for q in np.linspace(0, 6.283, 25)]; h = z + rise * (0.34 if k != 2 else 0.30); mesh([(t + a, y - WALL / 2 - 0.012, h + b) for a, b in o[:-1]], [tuple(range(24))], ember(), smooth=False); tube([V((t + 1.18 * a, y - WALL / 2 - 0.018, h + 1.18 * b)) for a, b in o], [0.026] * 25, trim(0), seg=8, n=1); [beam((t + 0.12 * math.cos(q), y - WALL / 2 - 0.020, h + 0.12 * math.sin(q)), (t - 0.12 * math.cos(q), y - WALL / 2 - 0.020, h - 0.12 * math.sin(q)), 0.010, m, 0) for q in (0.785, 2.356)]
            beam((t, y, top - 0.02), (t, y, top + 0.34), 0.020, m, 0); ball((t, y, top + 0.09), (0.034, 0.034, 0.034), m); k == 0 and s.bat(t, y, top + 0.30, 0.26); k and tube([V((t - 0.045, y, top + 0.20)), V((t, y, top + 0.36)), V((t + 0.045, y, top + 0.20))], [0.010, 0.012, 0.010], m, seg=6)
        c = masonry(*BRICK[1])
        for i, t in enumerate(s.tiles[:-1] or [0.0]): x, yy = t + TILE / 2 if s.W > 1 else 0.36, s.y1 - 1.15; box((0.34, 0.42, 1.05), (x, yy, z + 0.45), c[0], 0.012); [box((0.40, 0.50, 0.05), (x, yy, z + h), trim(1), 0.012) for h in (0.80, 0.98)]; [lathe([(0.055, 0), (0.045, 0.20), (0.062, 0.22), (0.040, 0.22)], paint(0x564349, kind="ashlar"), 16, (x + a, yy, z + 0.98), raw=True) for a in (-0.09, 0.09)]

    def bat(s, x, y, z, w): place(plate([(0, -0.10), (0.05, 0.0), (0.16, -0.10), (0.24, -0.03), (0.36, -0.10), (0.42, 0.06), (0.36, 0.20), (0.20, 0.13), (0.08, 0.12), (0.06, 0.22), (0.02, 0.15), (-0.02, 0.15), (-0.06, 0.22), (-0.08, 0.12), (-0.20, 0.13), (-0.36, 0.20), (-0.42, 0.06), (-0.36, -0.10), (-0.24, -0.03), (-0.16, -0.10), (-0.05, 0.0)], 0.05, wrought(), 0), (x, y, z), (0, 0, 12), w / 0.42)


PLUM, SHEET, LACQUER = 0x4a2a3c, 0x9a958c, 0x1f1a1c
def lacquer(k=0): return paint((LACQUER, 0x2b2326)[k % 2], kind="leather", rough=0.35, grain=0.3)
def gilt(): return paint(0x8f7a3c, metal=True, rough=0.4)


def candelabra(x, y, z, high=0.42, arms=2): m = gilt(); lathe([(0, 0), (0.060, 0), (0.050, 0.02), (0.014, 0.05), (0.018, high * 0.5), (0.010, high), (0.026, high + 0.01), (0, high + 0.012)], m, 18, (x, y, z), raw=True); [tube([V((x, y, z + high * 0.55)), V((x + k * 0.05, y, z + high * 0.50)), V((x + k * 0.10, y, z + high * 0.60)), V((x + k * 0.10, y, z + high * 0.82))], [0.009] * 4, m, seg=7) for k in (-1, 1)]; [candle(x + a, y, z + h, 0.07, 0.013) for a, h in ((0, high + 0.012), (-0.10, high * 0.82), (0.10, high * 0.82))]
def throne(x, y, z, turn=0): m = lacquer(1); c = paint(PLUM, rough=0.9); return place([box((0.30, 0.30, 0.05), (0, 0, 0.19), m, 0.008), box((0.26, 0.26, 0.05), (0, -0.01, 0.23), c, 0.02), *[box((0.04, 0.04, 0.19), (a, b, 0.095), m, 0.004) for a in (-0.125, 0.125) for b in (-0.12, 0.12)], place(plate([(-0.15, 0), (0.15, 0), (0.15, 0.44), (0.0, 0.60), (-0.15, 0.44)], 0.035, m, 0.006), (0, 0.14, 0.17)), place(plate([(-0.105, 0), (0.105, 0), (0.105, 0.26), (0.0, 0.35), (-0.105, 0.26)], 0.02, c, 0.006), (0, 0.118, 0.27))], (x, y, z), (0, 0, turn))
def sheeted(x, y, z, r, high, seed=1): return place(lathe([(r * 1.10, 0), (r * 1.02, high * 0.12), (r * 0.90, high * 0.55), (r * 0.84, high * 0.88), (r * 0.60, high), (0, high * 1.02)], paint(SHEET, rough=0.95), 80, wobble=lambda q, k: 1 + (0.09 * math.sin(7 * q + seed) + 0.05 * math.sin(13 * q + 2 * seed)) * max(0.0, 1 - k * 1.1) + 0.10 * math.cos(2 * q + seed), raw=True), (x, y, z), (0, 0, 0))


def casket(at, long=1.05, turn=0, lid=True):
    """Lacquer without, plum velvet within: a bed for somebody who is particular about the curtains."""
    o = [(-0.13, -0.5), (0.13, -0.5), (0.215, 0.18), (0.13, 0.5), (-0.13, 0.5), (-0.215, 0.18)]; o = [(a * long, b * long) for a, b in o]; high = 0.25 * long; grow = lambda k, j=None: [(a * k, b * (j or k)) for a, b in o]; parts = [plate_flat(grow(1.0), 0, high, lacquer()), plate_flat(grow(1.05, 1.03), 0.02, 0.05, gilt())]
    if lid: parts += [plate_flat(grow(1.07, 1.04), high, high + 0.03, lacquer(1)), plate_flat(grow(0.80, 0.88), high + 0.03, high + 0.06, lacquer()), box((0.05, 0.62 * long, 0.012), (0, 0, high + 0.065), gilt(), 0.003)]
    else: parts += [plate_flat(grow(0.86, 0.92), high, high + 0.004, paint(PLUM, rough=0.95)), box((0.24 * long, 0.16 * long, 0.05), (0, 0.36 * long, high + 0.02), paint(0x8d8590), 0.02), place(flat([plate_flat(grow(1.07, 1.04), 0, 0.03, lacquer(1)), box((0.05, 0.62 * long, 0.012), (0, 0, 0.035), gilt(), 0.003)]), (0.33 * long, 0, 0.10), (0, 62, 0))]
    return place(flat(parts), at, (0, 0, turn))


def piano(x, y, z):
    """It is tuned every autumn, by someone new."""
    o = [(-0.34, 0.0), (0.34, 0.0), (0.34, 0.30), (0.20, 0.48), (0.10, 0.74), (-0.10, 0.86), (-0.28, 0.82), (-0.34, 0.68)]; parts = [plate_flat(o, 0.20, 0.32, lacquer()), box((0.62, 0.10, 0.03), (0, -0.05, 0.255), lacquer(1), 0.004), box((0.56, 0.075, 0.012), (0, -0.055, 0.277), paint(0x9d9588), 0.002), *[box((0.012, 0.045, 0.012), (-0.25 + 0.040 * i, -0.035, 0.288), paint(0x151214), 0.001) for i in range(13) if i % 7 not in (2, 6)], *[lathe([(0.030, 0), (0.022, 0.05), (0.030, 0.20)], lacquer(1), 12, (a, b, 0), raw=True) for a, b in ((-0.28, 0.04), (0.28, 0.04), (-0.16, 0.72))], place(plate_flat([(a, b) for a, b in o], 0, 0.018, lacquer(1)), (-0.10, 0.0, 0.42), (0, -28, 0)), box((0.30, 0.02, 0.13), (0, 0.06, 0.40), lacquer(1), 0.004), box((0.20, 0.006, 0.12), (0, 0.045, 0.40), paint(0x9d9588), 0.001)]; place(flat(parts), (x, y - 0.92, z)); box((0.30, 0.16, 0.04), (x, y - 1.18, z + 0.19), paint(PLUM), 0.014); [box((0.03, 0.03, 0.18), (x + a, y - 1.18 + b, z + 0.09), lacquer(1), 0.003) for a in (-0.12, 0.12) for b in (-0.05, 0.05)]


def salon(s, z, f):
    """The rooms are dusted on Fridays. Under the sheets stands what they had before, and before that."""
    y = s.y1 - WALL; wood = (0x2d2423, 0x38302c, 0x241d1d)
    for i, x in enumerate(s.tiles):
        what = ("fire", "piano", "table")[(i + s.W - 1) % 3] if f == 0 else ("casket", "books", "casket")[i % 3]
        if what == "fire": hearth(x, y - 0.16, z, TRIM); box((0.36, 0.03, 0.40), (x, y - 0.03, z + 0.80), gilt(), 0.01); box((0.29, 0.034, 0.33), (x, y - 0.034, z + 0.80), paint(0x241d20), 0.004); ball((x, y - 0.052, z + 0.84), (0.045, 0.008, 0.060), paint(0x9a8c80)); place(plate([(-0.09, 0), (0.09, 0), (0.05, 0.11), (-0.05, 0.11)], 0.008, paint(PLUM), 0), (x, y - 0.055, z + 0.665)); candelabra(x + 0.25, y - 0.12, z + 0.57, 0.16); s.W > 1 and throne(x - 0.52, y - 0.34, z, 24)
        elif what == "table": table(x, y - 0.26, z, wood, 0.80, 0.44); box((0.26, 0.45, 0.008), (x, y - 0.26, z + 0.382), paint(PLUM), 0.002); candelabra(x, y - 0.22, z + 0.385, 0.20); [lathe([(0.026, 0), (0.005, 0.008), (0.005, 0.045), (0.024, 0.065), (0.022, 0.10)], paint(0x5a1d30, rough=0.15), 14, (x + a, y - 0.34, z + 0.382), raw=True) for a in (-0.24, 0.25)]; throne(x + 0.56, y - 0.22, z, -62)
        elif what == "piano": piano(x - 0.05, y, z)
        elif what == "casket": casket((x + (0.28 if i == 0 else -0.10), y - 0.34, z), 1.0, 90, i > 0); candelabra(x + (0.05 if i else 0.92) * (1 if s.W > 1 else 0.2), y - 0.10, z, 0.52)
        else: many([(x + a, y - 0.10, z + 0.40) for a in (-0.44, 0.0, 0.44)] + [(x, y - 0.10, z + h) for h in (0.03, 0.27, 0.51, 0.76)], [(0.035, 0.20, 0.80)] * 3 + [(0.90, 0.20, 0.03)] * 4, wood, kind="leather", grain=0.6); g = np.random.default_rng(s.seed); n = 60; many([(x - 0.40 + 0.80 * ((j % 20) + 0.5) / 20, y - 0.115, z + 0.05 + 0.24 * (j // 20) + 0.085) for j in range(n)], np.column_stack([np.full(n, 0.034), np.full(n, 0.13), g.uniform(0.13, 0.18, n)]), (0x4a2a3c, 0x3a3f36, 0x54443a, 0x2f3038, 0x6a5a44), turn=1.2, seed=3)
    s.rugs(z, f); s.way(z, f)
    for i, (k, side) in enumerate(s.along(f)): x, v = side * (s.x1 - 0.27), s.y0 + (k + 1) * DEPTH - 0.05; sheeted(x, v, z, 0.16, 0.36 + 0.05 * (i % 2), i + f) if (i + f) % 3 != 1 else candelabra(x, v, z, 0.50)


def chequer(s, z, f):
    """Black squares and less black squares. It is always somebody's move."""
    if f: return s.boards(z, f)
    a, b = TILE / 5, TILE / 5 * 1.32; x0, x1, y0, y1 = s.x0 + WALL, s.x1 - WALL, s.y0 + WALL, s.y1 - WALL; n, m = round((x1 - x0) / a), round((y1 - y0) / b); a, b = (x1 - x0) / n, (y1 - y0) / m; [planks([(x0 + (i + 0.5) * a, y0 + (j + 0.5) * b, a, b) for i in range(n) for j in range(m) if (i + j) % 2 == k], z, hexes, s.light(f), s.seed + k, 0.03, "ashlar", 0.1) for k, hexes in enumerate(((0x514c57, 0x59535f, 0x4a4550), (0x2f2c34, 0x37333c, 0x29262d)))]; s.slab(z - 0.05)


def carpets(s, z, f):
    """One long carpet from the door to the far wall: nobody comes in unannounced."""
    if f: return s.blanket(z, f, (0x3f2a38, 0x80735c, 0x2f2a36))
    y0, y1 = s.y0 + WALL + 0.10, s.y1 - WALL - 0.78; w, d = 0.60, (y1 - y0) / STRETCH; a, b, c = hue(0x33181f), hue(0x6b5730), hue(0x241219)
    def draw(u, v): far = np.minimum(w / 2 - np.abs(u), d / 2 - np.abs(v)); g = np.random.default_rng(s.seed); k = np.abs((v / 0.30) % 1 - 0.5) * 0.30 + np.abs(u); C = np.where(((far > 0.035) & (far < 0.050))[..., None], b, np.where(((far > 0.05) & (np.abs(k - 0.10) < 0.012))[..., None], 0.5 * (a + b), np.where((far < 0.035)[..., None], c, a))); return C * g.uniform(0.90, 1.08, u.shape)[..., None], 0.004 + 0.003 * np.sin(4 * v), far > 0
    s.laid(z, f, w + 0.03, d + 0.03, draw, (s.door, (y0 + y1) / 2))
RedHouse.inside, RedHouse.rugs, RedHouse.floor = salon, carpets, chequer


class Manor(RedHouse):
    """The old part of the family lives behind grey stone under one great slate roof, with a turret at each corner to look out of, and ivy to go down by."""
    door_at, panes = (0, 1, 1), ((-1, 1),); stone = (0x66626a, 0x716d75, 0x5b5760, 0x7b767d); wood = 0x2b2628
    def set_back(s, i): return 0.0

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z
        for a, b in s.runs(f, 0.27): stonework(s.stone, s.seed + int(9 * a) + f, a, b, s.front_y, low, z + high - low, WALL, 0.155, 0.36); f == 0 and box((b - a, WALL + 0.06, 0.17), ((a + b) / 2, s.front_y - 0.004, 0.065), trim(1), 0.014)
        if cut: return
        box((2 * s.x1 + 0.02, WALL + 0.08, 0.06), (0, s.front_y - 0.008, z + high - 0.03), trim(f), 0.014)
        for i, x in enumerate(s.bays(f)): tall_light(x, s.y0, z + 0.24, 0.150, 0.66, (3 * i + 2 * f + s.W) % 4 not in (1, 2), i, f > 0 and abs(x - s.door) < 0.5)
        if f == 0: s.doorway(z)
        g = np.random.default_rng(s.seed + f); n = 1500; side = -1 if s.door >= 0 else 1; u = np.abs(g.normal(0, 0.24, n)); h = g.random(n) * high; k = np.sin(9 * u + 4 * (z + h)) * np.sin(6 * (z + h) + 2) + g.normal(0, 0.4, n) > -0.45; k &= u < 0.50 - 0.20 * f; P = np.column_stack([side * (s.x1 - 0.02 - u), s.y0 - 0.02 - 0.03 * g.random(n), z + h])[k]; leafy(P, np.tile((0.0, -1.0, 0.35), (len(P), 1)), 0.030, LEAVES_, s.seed + f, wild=0.4)

    def wings(s): d = (s.y1 - s.y0) / 2 + 0.05; w = s.x1 + 0.05; return [Wing("x", (s.y0 + s.y1) / 2, d, -w, w, 1.30, hip=w * 0.62)] if s.W > 2 else [Wing("y", 0, w, s.y0 - 0.05, s.y1 + 0.05, 1.35, hip=d * 0.70)]
    def turret(s, x, z):
        y = s.y0 + 0.13; r = 0.215; m = paint(s.stone[1], kind="ashlar"); lathe([(0.02, -0.98), (0.07, -0.94), (0.11, -0.84), (0.20, -0.72), (r, -0.68), (r, -0.64), (r - 0.02, -0.62)], trim(1), 36, (x, y, z), raw=True); n = 6
        for j in range(n): q = (np.arange(9) + 0.5 * (j % 2)) / 9 * 6.283; many(np.column_stack([x + (r - 0.045) * np.cos(q), y + (r - 0.045) * np.sin(q), np.full(9, z - 0.62 + (j + 0.5) * 0.155)]), (0.075, 0.150, 0.149), s.stone, turn=np.column_stack([0 * q, 0 * q, np.degrees(q)]), seed=j, bevel=0.010)
        lathe([(r, 0.29), (r + 0.045, 0.31), (r + 0.045, 0.35), (r, 0.36)], trim(0), 36, (x, y, z), raw=True); box((0.13, 0.05, 0.36), (x, y - r + 0.012, z - 0.12), trim(0), 0.008); box((0.070, 0.05, 0.28), (x, y - r + 0.002, z - 0.12), ember() if x > 0 else paint(0x15141b), 0); [beam((x - 0.035, y - r - 0.026, z + h), (x + 0.035, y - r - 0.026, z + h), 0.010, wrought(), 0) for h in (-0.18, -0.08)]; box((0.17, 0.07, 0.035), (x, y - r - 0.005, z - 0.31), trim(1), 0.008); top = 0.95; k = 9
        for j in range(k): t = j / k; R_ = (r + 0.075) * (1 - t); c = max(5, round(6.283 * R_ / 0.115)); q = (np.arange(c) + 0.5 * (j % 2)) / c * 6.283; many(np.column_stack([x + R_ * np.cos(q), y + R_ * np.sin(q), np.full(c, z + 0.36 + top * (t + 0.5 / k))]), np.array((0.018, 6.283 * R_ / c - 0.006, top / k * 1.25)), VIOLET, turn=np.column_stack([0 * q, np.full(c, -math.degrees(math.atan2(r + 0.075, top))), np.degrees(q)]), seed=j + 3, bevel=0.005, rough=0.45)
        lathe([(r + 0.05, 0.36), (0.0, 0.36 + top)], paint(0x24242a), 24, (x, y, z), raw=True); lathe([(0.03, -0.04), (0.012, 0.06), (0.030, 0.10), (0.010, 0.14), (0, 0.30)], wrought(), 10, (x, y, z + 0.36 + top), raw=True)

    def roof(s, z):
        r = Roof(z, *s.wings()); s.cover(r); m = wrought(); w = r.wings[0]; (ax, ay), (bx, by) = w.ridge(); top = z + w.rise; n = max(3, round(math.hypot(bx - ax, by - ay) / 0.13)); [tube([V((ax + (bx - ax) * t, ay + (by - ay) * t, top)), V((ax + (bx - ax) * t, ay + (by - ay) * t, top + (0.24 if i % 3 == 0 else 0.15)))], [0.011, 0.007], m, seg=6, n=1) for i, t in enumerate(np.linspace(0, 1, n + 1))]; beam((ax, ay, top + 0.09), (bx, by, top + 0.09), 0.014, m, 0)
        for i, x in enumerate([t for t in s.tiles if s.W > 2 or t == s.tiles[1]] if s.W > 2 else [0.0]):  # dormers with round heads
            y = s.y0 + 0.30; h = 0.62; high_ = float(r.high(np.array(x), np.array(y + 0.05))); base = z + min(0.32, high_); box((0.40, 0.60, h), (x, y + 0.31, base + h / 2 - 0.1), paint(s.stone[2], kind="ashlar"), 0.01); tall_light(x, y, base + 0.04, 0.120, 0.42, i % 2 == 0, i); o = [(0.27 * math.cos(q), 0.20 * math.sin(q)) for q in np.linspace(0, math.pi, 13)]; X, T = np.meshgrid(np.linspace(0, math.pi, 13), np.linspace(-0.05, 0.75, 6)); skin(x + 0.27 * np.cos(X), y + T, base + h - 0.12 + 0.20 * np.sin(X), np.tile(hue(VIOLET[1]), (*X.shape, 1)), paint(0x808080, tint=True, rough=0.45, kind="ashlar")); tube([V((x + a, y - 0.05, base + h - 0.12 + b)) for a, b in o], [0.030] * 13, trim(i), seg=8, n=1); mesh([(x + a * 0.96, y - 0.02, base + h - 0.12 + b * 0.96) for a, b in o], [tuple(range(13))], paint(s.stone[0], kind="ashlar"), smooth=False)
        [s.turret(k * (s.x1 - 0.13), z) for k in (-1, 1)]; c = masonry(*BRICK[1]); x, y = (s.x1 * 0.45, (s.y0 + s.y1) / 2 + 0.35); box((0.36, 0.44, 0.95), (x, y, z + 1.0), c[0], 0.012); [box((0.42, 0.52, 0.05), (x, y, z + h), trim(1), 0.012) for h in (1.32, 1.48)]; [lathe([(0.055, 0), (0.045, 0.20), (0.062, 0.22), (0.040, 0.22)], paint(0x564349, kind="ashlar"), 16, (x + a, y, z + 1.48), raw=True) for a in (-0.09, 0.09)]


# ---------------------------------------------------------------- what grows

def cypress(x, y, high, seed, greens=YEW_, wide=0.105):
    """A black flame. Somebody clipped it for a century, and then only one side."""
    g = np.random.default_rng(seed); n = int(5200 * high * wide / 0.28); t, q = g.random(n) ** 0.85, g.uniform(0, 6.283, n); body = lambda t: np.interp(t, (0, 0.05, 0.22, 0.45, 0.70, 0.88, 1.0), (0.45, 0.80, 1.0, 0.92, 0.62, 0.30, 0.03)); twist = 1 + 0.13 * np.sin(5 * q + 9 * t + seed) + 0.08 * np.sin(3 * q - 14 * t) + 0.10 * np.clip(np.sin(7 * t + q + seed) - 0.5, 0, 1); r = high * wide * body(t) * twist * g.uniform(0.80, 1.05, n); lean = 0.03 * high * np.sin(2.2 * t + seed) * t; z = high * (0.07 + 0.93 * t); N = np.stack([np.cos(q), np.sin(q), 0.75 + 0 * q], 1); leafy(np.stack([x + lean + r * np.cos(q), y + r * np.sin(q), z], 1), N / np.linalg.norm(N, axis=1, keepdims=True), 0.024, greens, seed, wild=0.45, tone=0.9 * (twist - 1.0))
    h = np.linspace(0, 0.95, 14); lathe([(high * wide * 0.80 * float(body(a)), high * (0.07 + 0.93 * a)) for a in h], paint(0x111a13, rough=1.0), 24, (x, y, 0), raw=True); tube([V((x, y, -0.03)), V((x, y, high * 0.14))], [high * 0.020, high * 0.016], ebony(1), seg=9, n=1)


def rose_bush(x, y, r, high, seed, count=11, greens=LEAVES_, z=0.0, hexes=ROSE_):
    """Roses that nobody has cut: long bent canes, and flowers as large as fists."""
    g = np.random.default_rng(seed); m = 9; q = g.uniform(0, 6.283, m); T_ = np.linspace(0, 1, 9); L = [np.stack([x + np.cos(a) * r * k * T_, y + np.sin(a) * r * 1.15 * k * T_, z + high * k2 * np.sin(2.3 * T_)], 1) for a, k, k2 in zip(q, g.uniform(0.6, 1.25, m), g.uniform(0.7, 1.15, m))]; [tube([V(p) for p in l], [0.011 * (1 - 0.7 * t) for t in T_], paint(0x4a4630, kind="leather"), seg=6, n=1) for l in L]; n = int(5200 * r); k = g.integers(m, size=n); t = g.uniform(0.15, 1, n); A = np.array(L); P = A[k, (t * 8).astype(int)] + g.normal(0, 0.20 * r, (n, 3)) * (1, 1, 0.8); P[:, 2] = np.maximum(P[:, 2], z + 0.02); N = g.normal(size=(n, 3)) + (0, -0.3, 1.2); leafy(P, N / np.linalg.norm(N, axis=1, keepdims=True), 0.026, greens, seed)
    k = g.integers(m, size=count); C = A[k, g.integers(3, 9, count)] + g.normal(0, 0.12 * r, (count, 3)) + (0, -0.05, 0.05); roses(C, 0.052, seed, hexes)


def roses(C, size, seed, hexes=ROSE_):
    """Full flowers, petal over petal."""
    g = np.random.default_rng(seed); C = np.asarray(C, float); [bloom(C[:, 0], C[:, 1] - 0.010 * i, C[:, 2] + 0.012 * i, tuple(int(h) for h in hexes), size * k, seed + i, petals=p, heart=0x2c0d18, up=(0, -0.7, 0.8)) for i, (k, p) in enumerate(((1.0, 6), (0.74, 5), (0.46, 4)))]


def forest():
    for x, y, h, s in ((-0.44, 0.72, 2.95, 1), (0.08, 0.98, 3.30, 2), (0.50, 0.42, 2.55, 3), (-0.12, 0.02, 2.05, 4)): cypress(x, y, h, s)
    rose_bush(0.36, -0.42, 0.34, 0.42, 5, 13); rose_bush(-0.50, -0.34, 0.26, 0.30, 6, 8); tufts(260, 243)


def trellis(front, seed, greens, leaf, high, each, hang=None, rows=4, post=0x43362c, wire=0x4a4a4c, thin=0.8, fill=0.17):
    """Rows of something that climbs, on posts and wires, from one side of the tile to the other; `front` is the row nearest the camera. `hang(P)` adds what grows on it."""
    g = np.random.default_rng(seed); spots = []
    for r in range(rows):
        y = -DEPTH / 2 + DEPTH * (r + 0.42) / rows; n = int(each * TILE); u = g.uniform(-TILE / 2 - 0.07, TILE / 2 + 0.07, n); w = 6.283 * u / TILE; top = high * (0.92 + 0.07 * np.sin(2 * w + r) + 0.05 * np.sin(5 * w + 2 * r)); h = 0.10 * high + (top - 0.10 * high) * g.random(n) ** thin; P = np.stack([u, y + g.normal(0, fill * 0.45, n) * (1.15 - 0.4 * h / high), h], 1); keep_ = np.sin(3 * w + 1.7 * r + 4 * h) + np.sin(7 * w - 5 * h) + g.normal(0, 0.5, n) > -1.15; P = P[keep_]; N = g.normal(size=(len(P), 3)) * (0.7, 0.5, 0.6) + (0, -0.75, 0.65); spots.append((P, N / np.linalg.norm(N, axis=1, keepdims=True)))
        if front and r: break
        [beam((x, y + 0.02, -0.02), (x, y + 0.02, high * 1.06), 0.042, timber(post), 0.006) for x in (-TILE / 4, TILE / 4)]; [tube([V((-TILE / 2 - 0.03, y + 0.02, high * k)), V((0, y + 0.02, high * k - 0.012)), V((TILE / 2 + 0.03, y + 0.02, high * k))], [0.006] * 3, paint(wire, metal=True, rough=0.6), seg=5, n=3) for k in (0.42, 0.72, 0.98)]
        [tube([V((x, y, -0.02)), V((x + 0.03, y - 0.02, 0.18 * high)), V((x - 0.02, y + 0.01, 0.42 * high))], [0.026, 0.019, 0.013], ebony(1), seg=8) for x in np.linspace(-TILE / 2 + 0.13, TILE / 2 - 0.13, 5)]
    if front: spots = spots[:1]
    P, N = (np.concatenate(a) for a in zip(*spots)); leafy(P, N, leaf, greens, seed + 1, wild=0.6)
    if hang: hang(P, g)
    if not front: soil((0x33291f, 0x443729))


def vines(front=False):
    """Black grapes. The wine is served to guests; the family does not drink wine."""
    def grapes(P, g):
        low = P[(P[:, 2] < 0.72) & (P[:, 2] > 0.24)]; c = low[g.choice(len(low), min(len(low), 17 * (1 if front else 4)), replace=False)]; B = [np.stack([a + g.normal(0, 0.024, 26) * k, b - 0.075 + g.normal(0, 0.018, 26) * k, z - 0.135 * t], 1) for a, b, z in c for t in [np.linspace(0, 1, 26)] for k in [1.25 - 0.95 * t]]; pellets(np.concatenate(B), 0.019, (0x241a30, 0x33233f, 0x1c1526, 0x4a3a58), 7, 1.0)
    trellis(front, 61, (0x37431f, 0x586030, 0x86643a), 0.040, 0.88, 1050, grapes)


# ---------------------------------------------------------------- walls

def fence_arm(axis, way, reach):
    """Black railings with spear points on a kerb of dressed stone. They lean outwards: they were not put up against visitors."""
    L = reach or LENGTH[axis] / 2; m = wrought(); put = lambda u, v, z, size, mat, b=0.0: box(size if axis == 0 else (size[1], size[0], size[2]), along(axis, u * way, v, z), mat, b); put(L / 2, 0, 0.05, (L + 0.004, 0.25, 0.14), trim(1)); put(L / 2, 0, 0.13, (L + 0.004, 0.20, 0.05), trim(0)); [put(L / 2, 0, z, (L + 0.004, 0.022, 0.030), m) for z in (0.22, 0.50)]; n = round(L / 0.096); step = L / n
    for i in range(n):
        u = (i + 0.5) * step; big = i % 4 == 1; h = 0.68 if big else 0.61; at = lambda z, v=0.0: V(along(axis, u * way, v, z)); tube([at(0.12), at(h - 0.03)], [0.0125] * 2, m, seg=6, n=1); aim(lathe([(0.0, 0.0), (0.026, 0.030), (0.010, 0.075), (0.0, 0.11)], m, 8, raw=True), at(h - 0.05), (0, 0, 1)); big or tube([at(0.36) + V(along(axis, 0.034 * math.cos(q), 0, 0.034 * math.sin(q))) for q in np.linspace(0, 6.283, 13)], [0.007] * 13, m, seg=5, n=1)
    grass_line(axis, 0, (L + 0.03) * way, 0.14, 150, 860 + 2 * axis + way, 0.12)
    if way > 0: g = np.random.default_rng(87 + axis); n = 420; u = np.abs(g.normal(0.0, 0.20, n)) % L; P = np.stack(along(axis, u + 0.10, g.normal(-0.02, 0.040, n), 0.06 + 0.50 * g.random(n) * np.clip(1 - u / 0.6, 0.1, 1)), 1); N = g.normal(size=(n, 3)) + (0, -0.6, 0.6); leafy(P, N / np.linalg.norm(N, axis=1, keepdims=True), 0.024, LEAVES_, 88); roses(P[P[:, 2] > 0.20][:7] + (0, -0.05, 0.02), 0.045, 89)


def fence_middle(sides):
    if straight(sides) and sides: return
    for x in ((-0.44, 0.44) if not sides else (0,)):
        stonework(BRICK[1], 3, x - 0.145, x + 0.145, -0.115, 0.0, 0.62, 0.06, 0.066, 0.145); box((0.28, 0.24, 0.62), (x, 0.02, 0.31), paint(BRICK[1][1], kind="ashlar"), 0.006); box((0.36, 0.36, 0.13), (x, 0, 0.05), trim(1), 0.014); box((0.37, 0.37, 0.06), (x, 0, 0.645), trim(0), 0.014); lathe([(0.0, 0), (0.075, 0), (0.045, 0.035), (0.040, 0.07), (0.105, 0.12), (0.130, 0.20), (0.118, 0.205), (0.0, 0.17)], trim(2), 28, (x, 0, 0.67), raw=True); g = np.random.default_rng(5); n = 130; P = np.column_stack([x + g.normal(0, 0.060, n), g.normal(0, 0.060, n), 0.88 + 0.06 * g.random(n)]); N = g.normal(size=(n, 3)) + (0, 0, 1); leafy(P, N / np.linalg.norm(N, axis=1, keepdims=True), 0.026, LEAVES_, 6); roses(P[:4] + (0, -0.05, 0.03), 0.045, 7)


def railings(sides): pieces(sides, fence_arm, fence_middle)


# ---------------------------------------------------------------- big things

def rose_house(seed=251):
    """The glasshouse. It was built to keep the roses in, and held for some years. Then they came out through the front."""
    p = plot(3, 2); m, y0, y1 = p.mid + 0.02, p.mid - 1.62, p.mid + 1.70; a, b, foot, wall_, rise = 1.92, (y1 - y0) / 2, 0.30, 0.92, 0.95; iron, g = paint(0x3c4644, metal=True, rough=0.6), np.random.default_rng(seed); patch(4.4, 4.9, (0x2f3424, 0x3f4230, 0x3a2a26), seed, 5600, 0.045, shape=lambda u, v: (u, v + p.mid)); box((2 * a - 0.1, 2 * b - 0.1, 0.05), (0, m, 0.03), paint(0x211c17), 0)
    for u, v, y in ((-a, 0.15, y0), (1.05, a, y0), (-a, a, y1)): stonework(BRICK[0], seed, u, v, y, -0.02, foot, 0.14, 0.066, 0.155); box((v - u + 0.03, 0.19, 0.05), ((u + v) / 2, y, foot + 0.01), trim(0), 0.012)
    for x in (-a, a): stonework(BRICK[0], seed + 1, y0, y1, x, -0.02, foot, 0.14, 0.066, 0.155, axis=1); box((0.19, y1 - y0 + 0.1, 0.05), (x, m, foot + 0.01), trim(1), 0.012)
    # The panes: one shape from the front wall over the top to the back wall, with the ribs between them
    arc = [(y0, foot), (y0, (foot + wall_) / 2), (y0, wall_)] + [(m - b * math.cos(q), wall_ + rise * math.sin(q)) for q in np.linspace(0, math.pi, 13)[1:-1]] + [(y1, wall_), (y1, foot)]; col = np.linspace(-a, a, 15); whole, blood = [], []; hole = lambda x, z, y: 1.7 * math.exp(-((x - 0.80) / 0.85) ** 2 - ((y - y0 - 0.7) / 1.6) ** 4) + 0.9 * math.exp(-((x + 1.25) / 0.45) ** 2 - ((y - y0) / 0.9) ** 2) + 0.18
    for i in range(len(arc) - 1):
        for x0, x1 in zip(col, col[1:]):
            (ya, za), (yb, zb) = arc[i], arc[i + 1]; c = ((x0 + x1) / 2, (za + zb) / 2, (ya + yb) / 2)
            if g.random() < hole(*c): continue
            e = 0.012; whole.append([(x0 + e, ya, za), (x1 - e, ya, za), (x1 - e, yb, zb), (x0 + e, yb, zb)])
    for x in (-a, a):  # the two ends
        for i in range(2, len(arc) - 3): (ya, za), (yb, zb) = arc[i], arc[i + 1]; g.random() > 0.22 and whole.append([(x, ya, foot), (x, yb, foot), (x, yb, zb), (x, ya, za)])
    V_ = np.array(whole).reshape(-1, 3); k = np.repeat(g.uniform(0.16, 0.40, len(whole)), 4) + np.tile((-0.08, -0.08, 0.10, 0.10), len(whole)); o = solid(V_, np.arange(len(V_)).reshape(-1, 4), film_paint(0x9db4b0), tint=np.clip(np.repeat(k[:, None], 3, 1), 0.02, 1)); o.data.shade_flat()
    torn = lambda x: 0.15 < x < 1.6  # here the front came down: the ribs end in the air, bent
    for j, x in enumerate(col): k = 5 + j % 3 if torn(x) else 0; w = arc[k:]; tube([V((x + (0.10 * math.sin(5 * j) if torn(x) and i == 0 else 0), y, z - (0.16 if torn(x) and i == 0 else 0))) for i, (y, z) in enumerate(w)], [0.030 if j % 7 == 0 else 0.014] * len(w), iron, seg=6, n=2)
    for i in range(6): x = 0.25 + 0.24 * i; tube([V((x, y0 + 0.05, 0.02)), V((x + 0.12 * math.sin(3 * i), y0 - 0.12, 0.26)), V((x + 0.30 * math.sin(2 * i + 1), y0 - 0.36 - 0.05 * (i % 3), 0.06))], [0.014] * 3, iron, seg=6, n=4)
    P = g.uniform((0.0, y0 - 0.55, 0.012), (1.6, y0 + 0.9, 0.03), (60, 3)); T = P[:, None] + np.array([(0, 0, 0), (0.09, 0.02, 0), (0.05, 0.14, 0.01)])[None] * g.uniform(0.4, 1.3, (60, 1, 1)) * np.where(g.random((60, 1, 1)) < 0.5, 1, -1); solid(T.reshape(-1, 3), np.arange(180).reshape(-1, 3), film_paint(0x9db4b0), tint=np.full((180, 3), 0.42))
    for i in (2, 4, 6, 8, 10, 12, 14): y, z = arc[i]; [tube([V((u, y, z)), V((v, y, z))], [0.026 if i in (2, 14, 8) else 0.012] * 2, iron, seg=6, n=1) for u, v in (((-a, 0.12), (1.62, a)) if i < 8 else ((-a, a),))]
    lathe([(0.0, 0.62), (0.05, 0.50), (0.13, 0.44), (0.34, 0.24), (0.40, 0.02), (0.36, 0.0)], paint(0x53605d, metal=True, rough=0.6), 8, (-0.27, m, wall_ + rise - 0.02), raw=True); beam((-0.27, m, wall_ + rise + 0.5), (-0.27, m, wall_ + rise + 0.95), 0.022, iron, 0); [beam((x, m, wall_ + rise + 0.02), (x, m, wall_ + rise + 0.15), 0.016, iron, 0) for x in np.linspace(-a, a, 29) if abs(x + 0.27) > 0.42]
    for x, v, r, h, z, n in ((-1.35, -0.75, 0.50, 0.85, 0.05, 15), (-0.55, 0.35, 0.62, 1.10, 0.05, 15), (0.55, -0.55, 0.60, 1.05, 0.05, 18), (1.25, 0.55, 0.62, 1.25, 0.05, 18), (0.95, -0.10, 0.72, 0.95, 1.02, 34), (0.95, -1.55, 0.42, 0.72, 0.30, 18), (-1.42, -1.62, 0.36, 0.50, 0.45, 14), (1.95, -0.6, 0.34, 0.55, 0.05, 12), (-0.95, -2.05, 0.28, 0.32, 0.0, 9), (0.55, -1.75, 0.60, 0.80, 0.0, 26), (1.25, -1.95, 0.42, 0.55, 0.0, 16)): rose_bush(x, m + v, r, h, seed + n + int(9 * x), n, z=z)
    ring_grass(p, seed, 90)


def shorn(V_, N, seed, greens=YEW_, each=1.0, leaf=0.022):
    """Clipped leaves over any shape: its points and which way they look."""
    g = np.random.default_rng(seed); k = g.random(len(V_)) < each; P = V_[k] + N[k] * g.normal(0.004, 0.010, (k.sum(), 1)); leafy(P, N[k], leaf, greens, seed, wild=0.38)


def turned_yew(x, y, prof, seed, greens=YEW_, s=1.0, z=0.0, dense=2100):
    """A clipped tree with the outline of something from a lathe."""
    A = np.array(prof, float) * s; g = np.random.default_rng(seed); d = np.hypot(*np.diff(A, axis=0).T); area = d * (A[1:, 0] + A[:-1, 0]) * 3.1416; n = int(area.sum() * dense); i = g.choice(len(d), n, p=area / area.sum()); t = g.random(n); r = A[i, 0] + (A[i + 1, 0] - A[i, 0]) * t; h = A[i, 1] + (A[i + 1, 1] - A[i, 1]) * t; q = g.uniform(0, 6.283, n); dr, dz = np.diff(A, axis=0)[i].T; l = np.hypot(dr, dz); N = np.column_stack([np.cos(q) * dz / l, np.sin(q) * dz / l, -dr / l]); shorn(np.column_stack([x + r * np.cos(q), y + r * np.sin(q), z + h]), N, seed, greens); lathe([(max(0, a - 0.02), b) for a, b in A], paint(greens[0], rough=1.0), 32, (x, y, z), raw=True)


BASE = [(0.40, 0.02), (0.42, 0.12), (0.36, 0.20), (0.38, 0.26), (0.26, 0.36)]
PAWN, BISHOP = [*BASE, (0.17, 0.62), (0.15, 0.80), (0.25, 0.86), (0.15, 0.92), (0.22, 1.02), (0.25, 1.14), (0.20, 1.27), (0.0, 1.34)], [*BASE, (0.18, 0.80), (0.16, 1.15), (0.27, 1.22), (0.17, 1.30), (0.25, 1.50), (0.24, 1.64), (0.13, 1.88), (0.05, 1.94), (0.07, 2.02), (0.0, 2.08)]
ROOK = [*BASE, (0.24, 0.80), (0.23, 1.10), (0.36, 1.26), (0.36, 1.58), (0.26, 1.58), (0.25, 1.46), (0.0, 1.45)]; QUEEN = [*BASE, (0.19, 0.95), (0.16, 1.45), (0.29, 1.53), (0.17, 1.62), (0.21, 1.82), (0.33, 2.12), (0.22, 2.08), (0.12, 2.20), (0.09, 2.30), (0.0, 2.36)]
PRIVET = (0x53613c, 0x6d7b4e, 0x8a9464)


def knight_yew(x, y, s, seed, greens, turn=1):
    def shape(P):
        egg, limb, melt = clay.egg, clay.limb, clay.melt; b = np.maximum(np.hypot(P[:, 0], P[:, 1]) - np.interp(P[:, 2], (0, 0.12, 0.20, 0.26, 0.40, 0.55), (0.40, 0.42, 0.36, 0.38, 0.28, 0.26)), np.maximum(P[:, 2] - 0.55, -P[:, 2])); d = melt(b, limb(P, [(0.06, 0, 0.45), (0.16, 0, 0.85), (0.08, 0, 1.25), (-0.06, 0, 1.45)], [0.26, 0.24, 0.20, 0.17]), 0.08); d = melt(d, limb(P, [(-0.04, 0, 1.46), (-0.26, 0, 1.30), (-0.42, 0, 1.14)], [0.17, 0.135, 0.105]), 0.06); d = melt(d, limb(P, [(0.24, 0, 0.75), (0.27, 0, 1.05), (0.14, 0, 1.50)], [0.08, 0.10, 0.08]), 0.04); A = P * (1, 1, 1); A[:, 1] = np.abs(A[:, 1]); return melt(d, limb(A, [(0.03, 0.08, 1.52), (0.05, 0.10, 1.76)], [0.065, 0.02]), 0.03)
    V_, F, _ = clay.sculpt(shape, (-0.60, -0.50, -0.02), (0.50, 0.50, 1.85), 0.028, ("yew knight", 1)); V_ = V_ * (turn, 1, 1) * s; F = F if turn > 0 else np.asarray(F)[:, ::-1]; T = V_[np.asarray(F)[:, :3]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; at = np.array((x, y, 0)); solid(V_ * 0.985 + at, F, paint(greens[0], rough=1.0)); g = np.random.default_rng(seed); k = g.integers(len(T), size=int(9500 * s * s)); shorn(T[k].mean(1) + g.normal(0, 0.008, (len(k), 3)) + at, n[k], seed, greens)


def yew_chess(seed=253):
    """They clip the pieces at night and play by day, or the other way round. It has been White's move since the old gardener."""
    p = plot(3, 3); a, b = 4.35 / 4, 7.0 / 5; patch(4.6, 7.6, (0x2f3424, 0x3f4230, 0x35392a), seed, 8000, 0.045, shape=lambda u, v: (u, v + p.mid)); C = [(-4.35 / 2 + (i + 0.5) * a, p.mid - 3.5 + (j + 0.5) * b, (i + j) % 2) for i in range(4) for j in range(5)]
    for k, hexes in enumerate(((0x6a665b, 0x737064, 0x5f5c52), (0x33343a, 0x3b3c43, 0x2b2c32))): S = [(x + u * a / 4, y + v * b / 4, 0.022) for x, y, c in C if c == k for u in (-1, 1) for v in (-1, 1)]; many(S, (a / 2 - 0.02, b / 2 - 0.02, 0.05), hexes, turn=0.7, seed=seed + k, bevel=0.012)
    at = lambda i, j: C[i * 5 + j][:2]
    turned_yew(*at(1, 4), QUEEN, 1); turned_yew(*at(3, 4), ROOK, 2, s=1.05); knight_yew(*at(2, 3), 1.05, 3, YEW_, 1); turned_yew(*at(0, 3), PAWN, 4, s=1.05); turned_yew(*at(3, 2), PAWN, 5, s=1.05)
    turned_yew(*at(0, 1), BISHOP, 6, PRIVET); knight_yew(*at(2, 1), 1.0, 7, PRIVET, -1); turned_yew(*at(1, 2), PAWN, 8, PRIVET); turned_yew(*at(3, 0), PAWN, 9, PRIVET)
    x, y = at(1, 0); m = [timber(h) for h in (0x4d3f36, 0x5a4a3e)]; [beam((x + k * 0.16, y - 0.10, 0.04), (x + k * 0.11, y + 0.28, 1.05), 0.035, m[0]) for k in (-1, 1)]; [beam((x - 0.15 + 0.04 * t, y - 0.10 + 0.38 * t, 0.04 + 1.0 * t), (x + 0.15 - 0.04 * t, y - 0.10 + 0.38 * t, 0.04 + 1.0 * t), 0.028, m[1]) for t in (0.15, 0.36, 0.57, 0.78, 0.97)]; [beam((x + k * 0.11, y + 0.28, 1.05), (x + k * 0.15, y + 0.62, 0.04), 0.030, m[1]) for k in (-1, 1)]
    g = np.random.default_rng(seed); q = [at(i, j) for i, j in ((0, 1), (2, 1), (3, 0), (1, 2))]; P = np.array([(u + g.normal(0, 0.26), v - 0.30 + g.normal(0, 0.18), 0.052) for u, v in q for _ in range(60)]); leafy(P, np.tile((0, 0, 1.0), (len(P), 1)), 0.022, PRIVET, 4); ring_grass(p, seed, 110)


GREY = (0x74727a, 0x807e85, 0x68666e)
def grey(k=0): return paint(GREY[k % 3], kind="ashlar", grain=0.35)
def gargoyle(at, s, seed=1, turn=0, m=None):
    """It sits on the edge and watches who comes. The birds do not sit on it."""
    def shape(P):
        egg, limb, melt = clay.egg, clay.limb, clay.melt; M = P.copy(); M[:, 0] = np.abs(M[:, 0]); d = limb(P, [(0, 0.10, 0.18), (0, 0.06, 0.45), (0, -0.05, 0.66)], [0.20, 0.17, 0.13]); d = melt(d, egg(P, (0, -0.15, 0.80), (0.125, 0.15, 0.125)), 0.05); d = melt(d, limb(P, [(0, -0.22, 0.77), (0, -0.33, 0.73)], [0.075, 0.055]), 0.03); d = melt(d, limb(M, [(0.10, 0.10, 0.16), (0.25, -0.08, 0.34), (0.20, -0.14, 0.05), (0.21, -0.25, 0.03)], [0.12, 0.10, 0.06, 0.05]), 0.04); d = melt(d, limb(M, [(0.13, -0.02, 0.55), (0.19, -0.14, 0.33), (0.07, -0.26, 0.05), (0.07, -0.33, 0.03)], [0.075, 0.06, 0.05, 0.045]), 0.03); d = melt(d, limb(M, [(0.075, -0.08, 0.88), (0.12, 0.02, 1.06)], [0.045, 0.012]), 0.02); d = clay.carve(d, egg(M, (0.052, -0.275, 0.835), (0.030, 0.030, 0.024)), 0.012); return d + 0.004 * np.sin(23 * P[:, 0]) * np.sin(19 * P[:, 2])
    V_, F, _ = clay.sculpt(shape, (-0.42, -0.45, -0.03), (0.42, 0.40, 1.10), 0.014, ("gargoyle", 1)); m = m or grey(0); w = [(0, 0), (0.12, 0.30), (0.34, 0.52), (0.62, 0.46), (0.56, 0.24), (0.60, 0.04), (0.46, 0.08), (0.38, -0.08), (0.26, 0.02), (0.14, -0.14)]; wing = lambda k: place(plate([(k * a, b) for a, b in w][::k], 0.045, m, 0.012), (k * 0.08, 0.14, 0.52), (0, 0, k * 22)); return place(flat([solid(V_, F, m), wing(1), wing(-1), *[tube([V((k * 0.10, 0.115, 0.52)), V((k * 0.10 + k * a * 0.95, 0.10 + a * 0.36, 0.52 + b))], [0.022, 0.010], m, seg=8, n=1) for k in (-1, 1) for a, b in ((0.34, 0.50), (0.56, 0.24), (0.36, -0.02))]]), at, (0, 0, turn), s)


def dry_fountain(seed=252):
    """It ran until the wine merchant complained."""
    p = plot(2, 2); y = p.mid; patch(3.1, 5.0, (0x4a4c4e, 0x5a5c5e, 0x3f4230), seed, 5200, 0.045, shape=lambda u, v: (u, v + p.mid)); r, k = 1.22, 1.30; n = 22
    for j, (rad, z, h, d) in enumerate(((r + 0.06, 0.06, 0.12, 0.30), (r, 0.24, 0.24, 0.20), (r + 0.03, 0.40, 0.09, 0.32))): q = (np.arange(n) + 0.5 * (j % 2)) / n * 6.283; keep_ = np.ones(n, bool); keep_[[15, 16]] = j < 1; many(np.column_stack([rad * np.cos(q), y + k * rad * np.sin(q), np.full(n, z)])[keep_], np.column_stack([np.full(n, d), 6.283 * rad / n * np.hypot(np.sin(q), k * np.cos(q)) - 0.012, np.full(n, h)])[keep_], (GREY, TRIM, TRIM)[j], turn=np.column_stack([0 * q, 0 * q, np.degrees(np.arctan2(np.sin(q), k * np.cos(q)))])[keep_], seed=j, bevel=0.022)
    ball((0, y, 0.09), (r - 0.08, k * (r - 0.08), 0.03), paint(0x3c3a36, rough=0.9)); g = np.random.default_rng(seed); m = 900; q, d = g.uniform(0, 6.283, m), np.sqrt(g.random(m)) * (r - 0.14); P = np.column_stack([d * np.cos(q), y + k * d * np.sin(q), 0.125 + 0.02 * g.random(m)]); leafy(P, np.tile((0, 0, 1.0), (m, 1)), 0.040, (0x4a3530, 0x6d5347, 0x86705a), 3, wild=0.35)
    lathe([(0.34, 0.08), (0.36, 0.22), (0.24, 0.30), (0.16, 0.48), (0.20, 0.72), (0.15, 0.88), (0.30, 0.96), (0.66, 1.08), (0.74, 1.18), (0.70, 1.20), (0.58, 1.12), (0, 1.06)], grey(1), 60, (0, y, 0), wobble=lambda q, t: 1 + 0.025 * math.cos(12 * q), raw=True); lathe([(0.16, 1.04), (0.12, 1.18), (0.15, 1.38), (0.12, 1.46), (0.26, 1.52), (0.32, 1.58), (0, 1.58)], grey(2), 48, (0, y, 0), raw=True); gargoyle((0, y + 0.04, 1.56), 0.86, 1, 0, grey(0))
    [tube([V((0.74 * math.cos(q), y + 0.74 * math.sin(q), 1.17)), V((0.76 * math.cos(q), y + 0.76 * math.sin(q), 1.0)), V((0.75 * math.cos(q), y + 0.75 * math.sin(q), 0.86))], [0.020, 0.014, 0.004], paint(0x5f6a52, rough=0.8), seg=8) for q in (3.9, 4.3, 4.6, 5.2, 5.6)]; rose_bush(-1.05, y - 1.35, 0.42, 0.55, 5, 12); rose_bush(1.15, y + 0.55, 0.34, 0.62, 8, 9); [box((0.24, 0.30, 0.12), (x, v, 0.05), trim(1), 0.02, (8, -6, t)) for x, v, t in ((-0.05, y - 1.98, 24), (0.38, y - 1.90, -30))]; ring_grass(p, seed, 90)


def coach(seed=254):
    """It arrived in the night with nobody on the box. The horses were let go; they were glad of it."""
    p = plot(2, 1); y = p.mid + 0.05; m, d, gold = lacquer(), lacquer(1), gilt(); iron = wrought(); z = 0.42; w = 0.40; body = [(-0.46, 0.10), (-0.30, 0.0), (0.30, 0.0), (0.46, 0.10), (0.56, 0.42), (0.52, 0.86), (0.44, 0.94), (-0.44, 0.94), (-0.52, 0.86), (-0.56, 0.42)]; X = 0.18
    place([plate(body, 2 * w, m, 0.02), *[tube([V((a * 1.01, k * (w + 0.005), b)) for a, b in body + body[:1]], [0.016] * 11, gold, seg=6, n=1) for k in (-1, 1)]], (X, y, z)); f = y - w - 0.012
    for a, b, lit in ((-0.32, 0.17, True), (0.0, 0.24, False), (0.32, 0.17, True)): place([plate([(-b / 2, 0.50), (b / 2, 0.50), (b / 2, 0.80), (-b / 2, 0.80)], 0.02, ember() if lit else paint(0x15141b, rough=0.2), 0.004)], (X + a, f, z)); lit and [mesh([(X + a + s * b * 0.5, f - 0.014, z + 0.50), (X + a + s * b * 0.18, f - 0.014, z + 0.50), (X + a + s * b * 0.06, f - 0.014, z + 0.80), (X + a + s * b * 0.5, f - 0.014, z + 0.80)][::-s], [(0, 1, 2, 3)], paint(PLUM), smooth=False) for s in (-1, 1)]; tube([V((X + a + u * b / 2, f - 0.016, z + v)) for u, v in ((-1, 0.50), (1, 0.50), (1, 0.80), (-1, 0.80), (-1, 0.50))], [0.013] * 5, gold, seg=6, n=1)
    [tube([V((X + a, f - 0.004, z + 0.04)), V((X + a, f - 0.004, z + 0.90))], [0.010] * 2, gold, seg=6, n=1) for a in (-0.17, 0.17)]; place(plate([(0, -0.10), (0.05, 0.0), (0.16, -0.10), (0.24, -0.03), (0.36, -0.10), (0.42, 0.06), (0.36, 0.20), (0.20, 0.13), (0.08, 0.12), (0.06, 0.22), (0.02, 0.15), (-0.02, 0.15), (-0.06, 0.22), (-0.08, 0.12), (-0.20, 0.13), (-0.36, 0.20), (-0.42, 0.06), (-0.36, -0.10), (-0.24, -0.03), (-0.16, -0.10), (-0.05, 0.0)], 0.05, gold, 0), (X, f - 0.010, z + 0.28), (0, 0, 0), 0.26)
    box((1.10, 2 * w + 0.10, 0.05), (X, y, z + 0.965), d, 0.02); [beam((X - 0.52, y + k * (w + 0.02), z + 1.06), (X + 0.52, y + k * (w + 0.02), z + 1.06), 0.014, gold, 0) for k in (-1, 1)]; box((0.52, 0.40, 0.20), (X + 0.10, y + 0.02, z + 1.09), paint(0x4a3a34, kind="leather", grain=0.6), 0.02); [box((0.03, 0.41, 0.21), (X + 0.10 + a, y + 0.02, z + 1.09), gold, 0.004) for a in (-0.16, 0.16)]
    [beam((-0.98, y + k * 0.24, 0.40), (0.98, y + k * 0.24, 0.40), 0.045, d, 0.006) for k in (-1, 1)]; [tube([V((X + s * 0.42, y + k * 0.30, z + 0.10)), V((X + s * 0.72, y + k * 0.30, z + 0.02)), V((X + s * 0.80, y + k * 0.28, z + 0.32))], [0.022, 0.020, 0.018], iron, seg=8) for s in (-1, 1) for k in (-1, 1)]; [wheel((x, y + k * 0.50, r), r, d, iron, (0, 9 * x, 0)) for x, r in ((-0.74, 0.32), (0.84, 0.44)) for k in (-1, 1)]
    box((0.34, 0.66, 0.06), (-0.66, y, z + 0.52), paint(PLUM), 0.025); box((0.06, 0.66, 0.26), (-0.50, y, z + 0.64), d, 0.012); box((0.30, 0.60, 0.05), (-0.94, y, z + 0.14), d, 0.012, (0, 28, 0)); box((0.30, 0.56, 0.44), (-0.66, y, z + 0.27), m, 0.02); [beam((-1.02, y, 0.38), (-1.42, y - 0.30, 0.05), 0.045, d)]
    for x in (-0.44,): [s_ for s_ in (lathe([(0.030, -0.07), (0.046, 0.06)], paint(0xb8702c, glow=0.9), 6, (x, y - w - 0.08, z + 0.66), raw=True), lathe([(0.056, 0.06), (0.030, 0.10), (0, 0.13)], iron, 6, (x, y - w - 0.08, z + 0.66), raw=True), lathe([(0.0, -0.13), (0.036, -0.07)], iron, 6, (x, y - w - 0.08, z + 0.66), raw=True))]
    grass_round(((-0.74, y - 0.50, 0.14), (0.84, y - 0.50, 0.16), (0.1, y - 0.3, 0.3)), seed); rose_bush(1.26, y - 0.62, 0.22, 0.34, 3, 6)


def cellar(seed=5):
    """The good years, on a low rack. The label says only: *guests*."""
    m = [paint(h, kind="leather", grain=0.8) for h in (0x54443a, 0x5f4d41, 0x483a32)]; iron = wrought(); y = 0.08; [beam((-1.22, y + k * 0.22, 0.05), (1.22, y + k * 0.22, 0.05), 0.075, m[2]) for k in (-1, 1)]
    for i, x in enumerate((-0.82, -0.02, 0.78)):
        T = np.linspace(-1, 1, 9); r = 0.265; prof = lambda t: r * (1 - 0.17 * t * t); n = 16
        place([*[tube([V((prof(t) * math.cos(q), 0.44 * t, prof(t) * math.sin(q))) for t in T], [(prof(0) * 3.3 / n, 0.022)] * 9, m[(j + i) % 3], seg=8, n=1, side=(-math.sin(q), 0, math.cos(q)), round_ends=False) for j, q in enumerate((np.arange(n) + 0.5) / n * 6.283)], *[tube([V(((prof(t) + 0.018) * math.cos(q), 0.44 * t, (prof(t) + 0.018) * math.sin(q))) for q in np.linspace(0, 6.283, 33)], [(0.026, 0.008)] * 33, iron, seg=6, n=1, side=(0, 1, 0)) for t in (-0.90, -0.45, 0.45, 0.90)], box((0.36, 0.02, 0.36), (0, -0.40, 0), m[1], 0.004, (0, 45, 0)), place(lathe([(0, 0), (prof(1) - 0.01, 0), (prof(1) - 0.01, 0.02), (0, 0.02)], m[1], 30, raw=True), (0, -0.41, 0), (90, 0, 0)), tube([V((0, -0.42, -0.12)), V((0, -0.52, -0.12))], [0.020, 0.016], gilt(), seg=8, n=1)], (x, y, 0.34), (0, 8 * i, (3, -4, 2)[i]))
    ball((0.79, -0.44, 0.006), (0.11, 0.08, 0.006), paint(0x33101e, rough=0.08)); [place(lathe([(0, 0), (0.040, 0.004), (0.042, 0.13), (0.016, 0.17), (0.015, 0.23), (0, 0.23)], paint(h, rough=0.15), 18, raw=True), (x, v, z_), t) for x, v, z_, h, t in ((-0.40, -0.42, 0, 0x22302a, (0, 0, 0)), (-0.28, -0.46, 0, 0x2c2430, (0, 0, 0)), (0.30, -0.50, 0.042, 0x22302a, (84, 0, 50)))]; grass_round(((-0.82, -0.32, 0.26), (0, -0.32, 0.26), (0.78, -0.32, 0.26)), seed)


def trunks(seed=1):
    """Travelling trunks. Two have air holes."""
    hexes = (0x3a2f33, 0x4d3c33, 0x3c4440)
    for i, (x, y, z, w, d, h, t) in enumerate(((-0.16, 0.20, 0, 0.86, 0.56, 0.42, 4), (0.42, -0.24, 0, 0.60, 0.46, 0.30, -9), (-0.20, 0.20, 0.44, 0.66, 0.46, 0.28, -5))):
        c = paint(hexes[i], kind="leather", grain=0.4, rough=0.6); b = gilt(); X, T = np.meshgrid(np.linspace(0, math.pi, 13), (-0.5, 0.5)); place([box((w, d, h * 0.72), (0, 0, h * 0.36), c, 0.012), place(plate([(d / 2 * math.cos(q), h * 0.26 * math.sin(q)) for q in np.linspace(0, math.pi, 13)], w, c, 0.012), (0, 0, h * 0.72), (0, 0, 90)), *[box((0.045, d + 0.014, h * 0.74), (k * w * 0.34, 0, h * 0.37), paint(0x2a2222, kind="leather"), 0.004) for k in (-1, 1)], *[box((0.07, 0.07, 0.07), (k * (w / 2 - 0.025), -d / 2 + 0.025, v), b, 0.012) for k in (-1, 1) for v in (0.035, h * 0.68)], box((0.11, 0.02, 0.11), (0, -d / 2 - 0.006, h * 0.68), b, 0.006), *[ball((k * 0.05 * w / 0.6 + s_ * w * 0.18, -d / 2 - 0.002, h * 0.30), (0.012, 0.006, 0.012), paint(0x0f0d0d)) for k in (-1, 0, 1) for s_ in (-1, 1) if i != 1]], (x, y, z), (0, 0, t))
    place([lathe([(0, 0), (0.115, 0), (0.12, 0.012), (0.085, 0.014), (0.082, 0.19), (0.090, 0.20), (0, 0.20)], lacquer(1), 28, raw=True), lathe([(0.0865, 0.016), (0.0855, 0.05)], paint(PLUM), 28, raw=True)], (0.46, -0.22, 0.375), (0, 0, 0)); grass_round(((-0.16, 0.0, 0.44), (0.42, -0.36, 0.32)), seed)


def bottles(seed=2):
    """Crates of the good year, in straw. Somebody has begun."""
    m = [paint(h, kind="leather", grain=0.85) for h in (0x5f4d41, 0x54443a, 0x6b5849)]
    for i, (x, y, z, t) in enumerate(((-0.26, 0.20, 0, 5), (0.40, 0.10, 0, -8), (-0.22, 0.22, 0.36, -4))):
        w, d, h = 0.60, 0.46, 0.33; parts = [box((w - 0.04, d - 0.04, h * 0.80), (0, 0, h * 0.40), paint(0x1c1816), 0)] + [box((w, 0.024, h / 3 - 0.012), (0, k * d / 2, (j + 0.5) * h / 3), m[(i + j) % 3], 0.004) for k in (-1, 1) for j in range(3)] + [box((0.024, d, h / 3 - 0.012), (k * w / 2, 0, (j + 0.5) * h / 3), m[(i + j + 1) % 3], 0.004) for k in (-1, 1) for j in range(3)] + [box((0.05, 0.03, h), (k * (w / 2 - 0.03), -d / 2 - 0.014, h / 2), m[2], 0.004) for k in (-1, 1)]
        if i: parts += [lathe([(0, 0), (0.042, 0.004), (0.044, 0.10), (0.016, 0.15), (0.015, 0.22), (0, 0.22)], paint((0x22302a, 0x2c2430, 0x33302a)[(a + b) % 3], rough=0.15), 16, (-0.20 + 0.133 * a, -0.12 + 0.12 * b, h * 0.62), raw=True) for a in range(4) for b in range(3) if (a * 3 + b + i) % 5]
        place(flat(parts), (x, y, z), (0, 0, t))
    g = np.random.default_rng(seed); cluster(110, 0.9, 0.5, seed, (0x8a7c54, 0x9a8c62, 0x776a48), 0.08, middle=-0.20); [place(lathe([(0, 0), (0.042, 0.004), (0.044, 0.10), (0.016, 0.15), (0.015, 0.22), (0, 0.22)], paint(0x22302a, rough=0.15), 16, raw=True), (x, y, z), t) for x, y, z, t in ((0.0, -0.30, 0, (0, 0, 0)), (0.18, -0.40, 0.044, (86, 0, 62)))]; ball((0.36, -0.36, 0.006), (0.09, 0.06, 0.006), paint(0x33101e, rough=0.08)); grass_round(((-0.26, 0.02, 0.34), (0.40, -0.10, 0.34)), seed)


def ball_night(seed=3):
    """From the last ball: a chair, a harp under its sheet, and one candle still going."""
    sheeted(-0.22, 0.20, 0, 0.30, 0.66, 3); throne(0.40, 0.06, 0, -28); candelabra(0.12, -0.30, 0, 0.34); [box((0.17, 0.12, 0.004), (x, y, 0.012), paint(0x9d9588), 0.001, (0, 0, t)) for x, y, t in ((-0.30, -0.36, 20), (-0.14, -0.44, -14), (0.44, -0.36, 48))]; grass_round(((-0.22, 0.04, 0.34), (0.40, -0.04, 0.2)), seed)


def carboys(seed=1):
    """Lamp oil for four hundred lamps, in glass, in wicker, in the park. A long way from the house, on the butler's advice."""
    wick = [paint(h, kind="leather", grain=0.7) for h in (0x7a6646, 0x6a573b)]
    for i, (x, y, r) in enumerate(((-0.40, 0.20, 0.25), (0.06, 0.28, 0.27), (0.50, 0.16, 0.24), (-0.16, -0.20, 0.23), (0.28, -0.24, 0.22))):
        lathe([(0, 0.01), (0.90 * r, 0.02), (1.0 * r, 0.5 * r), (0.98 * r, 1.25 * r), (0.70 * r, 1.75 * r), (0.26 * r, 2.05 * r), (0.22 * r, 2.45 * r), (0.30 * r, 2.50 * r), (0.30 * r, 2.58 * r), (0, 2.58 * r)], paint((0x8a6a2c, 0x7c5f28, 0x93743a)[i % 3], rough=0.10), 40, (x, y, 0), raw=True); lathe([(0.20 * r, 2.56 * r), (0.18 * r, 2.80 * r), (0, 2.80 * r)], paint(0x6b5540), 12, (x, y, 0), raw=True)
        for j in range(5): z = (0.10 + 0.20 * j) * r; q = np.linspace(0, 6.283, 49); tube([V((x + (1.045 + 0.03 * math.cos(12 * a + j * math.pi)) * r * math.cos(a), y + (1.045 + 0.03 * math.cos(12 * a + j * math.pi)) * r * math.sin(a), z)) for a in q], [(0.105 * r, 0.012)] * 49, wick[j % 2], seg=6, n=1, side=(0, 0, 1))
        tube([V((x + 1.05 * r * math.cos(a), y + 1.05 * r * math.sin(a), 1.12 * r)) for a in np.linspace(0, 6.283, 33)], [(0.13 * r, 0.012)] * 33, paint(DANGER, rough=0.7), seg=6, n=1, side=(0, 0, 1))
        [tube([V((x + k * 1.05 * r, y, 0.95 * r)), V((x + k * 1.32 * r, y - 0.01, 1.10 * r)), V((x + k * 1.05 * r, y, 1.22 * r))], [0.014] * 3, wick[0], seg=7) for k in (-1, 1)]
    ball((0.42, -0.50, 0.006), (0.15, 0.10, 0.006), paint(0x7a5a26, rough=0.06)); warning(-0.62, -0.02, 0.98, 4, -4); grass_round(((-0.40, 0.10, 0.26), (0.5, 0.06, 0.24), (-0.16, -0.30, 0.22), (0.28, -0.34, 0.2)), seed)


def dancer(seed=2):
    """A gentleman of stone, offering his hand. His face has been kissed away by the rain."""
    m = grey(1); z = 0.40; x0, y = 0.0, 0.16; box((0.70, 0.74, 0.12), (x0, y, 0.06), trim(1), 0.018); box((0.56, 0.58, 0.24), (x0, y, 0.23), grey(2), 0.014); box((0.66, 0.68, 0.07), (x0, y, 0.375), trim(0), 0.016)
    def shape(P):
        egg, limb, melt = clay.egg, clay.limb, clay.melt; q = np.arctan2(P[:, 1], P[:, 0]); cloak = np.hypot(P[:, 0], P[:, 1] - 0.05) - np.interp(P[:, 2], (0, 0.08, 0.55, 0.80, 0.92, 1.00), (0.27, 0.25, 0.17, 0.165, 0.10, 0.03)) * (1 + 0.07 * np.sin(8 * q) * np.clip(1.2 - P[:, 2], 0, 1)); d = np.maximum(cloak * 0.8, np.maximum(-P[:, 2], P[:, 2] - 1.0)); d = clay.carve(d, limb(P, [(0, -0.33, -0.1), (0, -0.30, 0.45), (0, -0.23, 0.72)], [0.17, 0.12, 0.05]), 0.03); d = np.minimum(d, limb(P, [(-0.06, -0.06, 0), (-0.05, -0.02, 0.5)], [0.05, 0.07])); d = np.minimum(d, limb(P, [(0.07, -0.13, 0), (0.04, -0.04, 0.5)], [0.05, 0.07])); d = melt(d, egg(P, (0, -0.02, 0.72), (0.13, 0.10, 0.20)), 0.02); d = melt(d, egg(P, (-0.01, -0.045, 1.09), (0.080, 0.092, 0.115)), 0.02); d = np.minimum(d, np.maximum(np.abs(np.hypot(P[:, 0], P[:, 1] - 0.02) - np.interp(P[:, 2], (0.90, 1.12), (0.11, 0.185))) - 0.016, np.maximum(np.maximum(0.90 - P[:, 2], P[:, 2] - 1.02 - 0.9 * (P[:, 1] + 0.08)), P[:, 2] - 1.14))); return melt(d, limb(P, [(0.14, 0, 0.86), (0.27, -0.10, 0.76), (0.40, -0.26, 0.82), (0.45, -0.32, 0.83)], [0.065, 0.050, 0.038, 0.030]), 0.02)
    V_, F, _ = clay.sculpt(shape, (-0.40, -0.42, -0.02), (0.55, 0.40, 1.24), 0.012, ("stone dancer", 1)); solid(V_ * 1.02 + np.array((x0, y, z)), F, m); roses(np.array([(x0 + 0.47, y - 0.36, z + 0.90)]), 0.065, 4); tube([V((x0 + 0.47, y - 0.34, z + 0.88)), V((x0 + 0.46, y - 0.34, z + 0.70))], [0.007] * 2, paint(0x3b5230), seg=5, n=1); rose_bush(-0.46, -0.22, 0.24, 0.36, 5, 7); rose_bush(0.46, 0.05, 0.20, 0.28, 6, 5); grass_round(((0, -0.12, 0.40),), seed)


def spiral_yew(seed=3):
    """A corkscrew of yew in an urn. The shears are where the last gardener was."""
    y = 0.14; g = np.random.default_rng(seed); n = 11000; t = g.random(n); L = lambda t: 0.36 * (1 - 0.86 * t); H = lambda t: 0.62 + 1.55 * t; a = 6.283 * 3.4 * t; q = g.uniform(0, 6.283, n); r = 0.150 * (1 - 0.55 * t); out = L(t) * 0.62 + r * np.cos(q) * 1.15; P = np.column_stack([out * np.cos(a), y + out * np.sin(a), H(t) + r * np.sin(q) * 0.75]); N = np.column_stack([np.cos(q) * np.cos(a), np.cos(q) * np.sin(a), np.sin(q)]); shorn(P, N, seed, YEW_); T = np.linspace(0, 1, 90); tube([V((L(k) * 0.62 * math.cos(6.283 * 3.4 * k), y + L(k) * 0.62 * math.sin(6.283 * 3.4 * k), H(k))) for k in T], [0.125 * (1 - 0.55 * k) for k in T], paint(YEW_[0], rough=1.0), seg=10, n=1); tube([V((0, y, 0.40)), V((0, y, 2.15))], [0.045, 0.015], ebony(1), seg=9, n=1)
    lathe([(0.22, 0), (0.23, 0.05), (0.11, 0.10), (0.10, 0.16), (0.24, 0.24), (0.32, 0.42), (0.30, 0.46), (0.36, 0.51), (0.35, 0.54), (0.27, 0.51), (0, 0.49)], trim(0), 48, (0, y, 0), wobble=lambda q, k: 1 + 0.02 * math.cos(14 * q) * (0.3 < k < 0.7), raw=True); m = wrought(); w = ebony(0); place([plate([(-0.018, 0), (0.018, 0), (0.010, 0.24), (0.0, 0.26)], 0.008, m, 0), beam((0, 0, 0), (0.05, 0, -0.18), 0.026, w)], (0.40, -0.26, 0.20), (0, 168, 10)); place([plate([(-0.018, 0), (0.018, 0), (0.0, 0.26)], 0.008, m, 0), beam((0, 0, 0), (-0.06, 0, -0.18), 0.026, w)], (0.41, -0.255, 0.20), (0, 196, 10)); leafy(np.column_stack([g.normal(0, 0.24, 90), -0.22 + g.normal(0, 0.12, 90), np.full(90, 0.02)]), np.tile((0, 0, 1.0), (90, 1)), 0.022, YEW_, 4); grass_round(((0, 0.0, 0.26),), seed)


COPPER = (0x26181c, 0x3e262c, 0x583e42)
def beech(x, y, h, seed): tree(x, y, h, seed, greens=COPPER, bark=0x6a676a, spread=0.215, clear=0.34, clumps=17, each=700, leaf=0.030, thick=0.028)
def forest_2(): woods(((beech, 0.02, 0.62, 3.0), (cypress, -0.54, 0.10, 1.9)), 244, (), (), PARK); turned_yew(0.50, -0.24, [(0.18, 0.02), (0.24, 0.14), (0.23, 0.28), (0.13, 0.40), (0.0, 0.45)], 5); rose_bush(-0.18, -0.44, 0.28, 0.34, 6, 9)
def forest_3(): woods(((cypress, -0.42, 0.90, 2.9), (beech, 0.34, 0.86, 2.5), (cypress, 0.06, 0.18, 2.15)), 247, (), (), PARK); turned_yew(0.50, -0.20, [(0.22, 0.02), (0.28, 0.16), (0.27, 0.32), (0.16, 0.46), (0.0, 0.52)], 5); turned_yew(-0.50, -0.26, [(0.20, 0.02), (0.26, 0.16), (0.25, 0.30), (0.14, 0.42), (0.0, 0.47)], 6)


def petals(seed=1): cluster(70, 0.6, 0.8, seed, PARK, 0.08); g = np.random.default_rng(seed); n = 38; leafy(np.column_stack([g.normal(0, 0.15, n), g.normal(0, 0.20, n), np.full(n, 0.022)]), np.tile((0, 0, 1.0), (n, 1)), 0.026, ROSE_, seed, wild=0.4); roses(np.array([(0.02, -0.05, 0.05)]), 0.060, 3)
def lost_mask(seed=2): cluster(120, 0.6, 0.8, seed, PARK, 0.08); m = paint(0x8f887c, rough=0.4); place([plate([(-0.15, 0.03), (-0.10, -0.05), (-0.03, -0.02), (0.03, -0.02), (0.10, -0.05), (0.15, 0.03), (0.17, 0.10), (0.06, 0.07), (0, 0.055), (-0.06, 0.07), (-0.17, 0.10)], 0.016, m, 0.004, 0.0), *[ball((k * 0.075, -0.010, 0.022), (0.030, 0.004, 0.014), paint(0x1a1518)) for k in (-1, 1)]], (0, 0, 0.05), (-62, 0, 14)); tube([V((0.15, 0.02, 0.05)), V((0.22, -0.05, 0.02)), V((0.18, -0.14, 0.015)), V((0.26, -0.20, 0.012))], [0.007] * 4, paint(PLUM), seg=6)
def pawn_lost(seed=3): cluster(120, 0.6, 0.8, seed, PARK, 0.08); place(lathe([(0, 0), (0.050, 0), (0.052, 0.015), (0.036, 0.03), (0.018, 0.075), (0.030, 0.085), (0.016, 0.092), (0.030, 0.115), (0.020, 0.140), (0, 0.146)], paint(0x9a8f7c, kind="bone", rough=0.4), 24, raw=True), (-0.05, 0, 0.05), (78, 0, 60))
def candle_stub(seed=4): cluster(90, 0.6, 0.8, seed, PARK, 0.07); candle(0, 0, 0.0, 0.10, 0.024); candle(0.08, -0.04, 0.0, 0.05, 0.020); lathe([(0.0, 0.006), (0.07, 0.004), (0.09, 0.0)], paint(0xa89c78), 18, (0.03, -0.02, 0.004), raw=True)
def cards(seed=5): cluster(90, 0.6, 0.8, seed, PARK, 0.06); g = np.random.default_rng(seed); [box((0.075, 0.105, 0.004), (0.05 * i - 0.12, g.normal(0, 0.06), 0.022 + 0.005 * i), paint((0x9d9588, 0x3c3044)[i % 3 == 1]), 0.001, (g.normal(0, 6), g.normal(0, 6), g.uniform(-50, 50))) for i in range(6)]


SOIL_ = (0x33291f, 0x443729, 0x55463a)
def coping(i, x, y, turn, g, p): place(box((0.37, 0.15, 0.20), (0, 0, 0), paint(TRIM[i % 3], kind="ashlar", grain=0.35), 0.02), (x, y, 0.09), (g.uniform(-4, 4), 0, turn + g.uniform(-4, 4)))  # the park wall gave out at knee height
PARK_STONE = (0x5c5a62, 0x68666e, 0x504e56, 0x74727a)
MOSS_ = (0x3f4e34, 0x4d5d3f, 0x5e6d4a)
GROUNDS = {"plain": park, "road": wet_slate, "water": lily_pond, "ford": stepping, "marsh": sunken_garden, "forest": copper_floor, "hill": deer_park}
THINGS = {**set_of_houses(RedHouse, RedHouse), **set_of_houses(Manor, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"),
          "rocks-2x1": coach, "rocks-2x2": lambda: crags(2, 2, 1.6, 255, PARK_STONE, ((0.1, 0.3, 1.0), (-0.5, 0.0, 0.7)), MOSS_, rock=slate), "rocks-2x2b": dry_fountain, "rocks-3x2": lambda: crags(3, 2, 1.7, 256, PARK_STONE, ((-0.35, 0.3, 1.0), (0.45, 0.2, 0.75)), MOSS_, rock=slate), "rocks-3x2b": rose_house, "rocks-3x3": lambda: crags(3, 3, 2.1, 257, PARK_STONE, ((0.1, 0.35, 1.0), (-0.6, 0.05, 0.62), (0.6, -0.25, 0.55)), MOSS_, rock=slate), "rocks-3x3b": yew_chess,
          **trees_of("great-tree", 2, 2, seed=74, greens=COPPER, bark=0x625e62, ground=SOIL_[:2] + PARK[:2]), **trees_of("great-tree", 3, 3, seed=79, greens=COPPER, bark=0x625e62, ground=SOIL_[:2] + PARK[:2]), **hills(251, coping, 0.40, turf=(0x5f6b48, 0x7a8258, 0x969a6e, 0xa5a67c), soil_=SOIL_[:2], stone=PARK_STONE[:3], rock=slate), "crates-2x1": cellar, "forest": forest, "forest-2": forest_2, "forest-3": forest_3,
          "rocks": lambda: rocks_group(PARK_STONE, 6, rock=slate), "rocks-2": dancer, "rocks-3": spiral_yew, "crates": trunks, "crates-2": bottles, "crates-3": ball_night, "powder": carboys, "crops": vines, "crops-front": lambda: vines(True), "rubble": lambda: rubble(0x58434a, 0x3a302c, VIOLET),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, SOIL_, (0x43362c, 0x4d4034, 0x392e26))) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lambda n: wall(n, (BRICK[0], TRIM, (0x3c3034, 0x46383d, 0x33292d)))), ("low-wall", railings), ("hedge", lambda n: hedge(n, YEW_, (0x5a2034, 0.030)))) for n in range(16)},
          "detail-1": petals, "detail-2": lost_mask, "detail-3": pawn_lost, "detail-4": candle_stub, "detail-5": cards, "detail-6": lambda: pebbles(PARK_STONE, 6), "detail-7": lambda: dry_grass((0x7f8468, 0x8e9276, 0x6b7056), 7), "detail-8": lambda: puddle((0x23292b, 0x565d60), SOIL_, 8)}
