"""The land of the clockmakers: brick, slate, brass, and a lawn that is cut by the hour. Everything here is on time except the time."""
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
from land_gnawers import candle
import clay
from land_vampires import trellis

CLIPPED, BRICKS, PALE, SLATES = (0x55753a, 0x648546, 0x769354), (0x965a3e, 0xa36648, 0x884f37, 0xad7051), (0xb0a78f, 0xa1987f, 0xbcb39b), (0x59626c, 0x656e78, 0x4e5660, 0x707880)
BOX_, WALNUT = (0x26401f, 0x3f6030, 0x62834a), (0x5b3d28, 0x6a4932, 0x4e3422); HOUR = (3, 58)  # what every clock in town has shown since that night
def brass(k=0): return paint((0xa87f38, 0xb98f45, 0x8d692d)[k % 3], metal=True, rough=0.38)
def steel_(): return paint(0x3e4650, metal=True, rough=0.5)
def dressed(k=0): return paint(PALE[k % 3], kind="ashlar", grain=0.2)
def walnut(k=0): return paint(WALNUT[k % 3], kind="leather", grain=0.8)


# ---------------------------------------------------------------- ground

def lawn_():
    """A lawn in stripes, one mown away from the town hall and one towards it. Long grass is a fine of two pence."""
    y, x = np.mgrid[0:GRID, 0:GRID] / GRID * MANY; stripe = 0.5 + 0.5 * np.tanh(5 * np.sin(2 * math.pi * (x + y) * 1.0 + 0.10 * waves(921, 0.5))); h = 0.010 * waves(922, 0.8); land(h, colour(0x3b4a26, 0x4b5a30, 0.47 + 0.13 * stripe), tint_paint(0.95))
    for hexes, where, seed, lean in ((tuple(hex_mul(h, 0.96) for h in CLIPPED), 1 - stripe, 923, 0.38), (tuple(hex_mul(h, 1.02) for h in CLIPPED), stripe, 924, 0.60)): lawn(62000, seed, hexes, np.clip(where, 0, 1), 0.060, height=h, lean=lean)
    flats(150, 925, 0.012, (0xa8843e, 0x8d8a80), None, z=0.055, sides=8); lawn(260, 926, (0xb9b6a0, 0xc2b887), grown(927, 0.5, 1.0, 0.8), 0.070, thick=0.012)


def hex_mul(h, k): return int(sum(int(min(255, ((h >> s) & 255) * k)) << s for s in (16, 8, 0)))


def setts():
    """Small stones laid in fans by people who own compasses. In the middle of every fan is a brass stud, so that one knows where one is."""
    s = 1.0; r = s / 2; u = (np.arange(GRID) + 0.5) * MANY / GRID; X, Y = np.meshgrid(u, u); X = X + 0.006 * waves(931, 0.2); n = round(MANY / r); at, edge, own_, mid = np.zeros((GRID, GRID), int), np.zeros((GRID, GRID)), np.full((GRID, GRID), 99.0), np.zeros((GRID, GRID)); apart = lambda a, b: (a - b + MANY / 2) % MANY - MANY / 2
    for j in range(n):  # each point belongs to the fan whose middle lies nearest below it
        for i in range(round(MANY / s)):
            dx, dy = apart(X, i * s + (j % 2) * r), apart(Y, j * r); d = np.hypot(dx, dy); k = (d < r) & (dy > -1e-9) & (dy < own_) | ((d < r) & (dy <= -1e-9) & (own_ > 50)); rows = 7; ring = np.minimum((d / r * rows).astype(int), rows - 1); part = np.maximum(1, np.round(math.pi * (ring + 0.5) * 0.95)); q = (np.arctan2(dy, dx) + 0.13 * ring) / math.pi * part; a = np.minimum((d / r * rows) % 1, 1 - (d / r * rows) % 1) / rows * r; b = np.minimum(q % 1, 1 - q % 1) * math.pi * np.maximum(d, 0.02) / part
            own_ = np.where(k, np.maximum(dy, 0), own_); edge = np.where(k, np.minimum(a, b), edge); at = np.where(k, (np.floor(q).astype(int) + 60 * ring + 977 * (i + 7 * j)) % 9973, at); mid = np.where(k, np.exp(-(d / 0.032) ** 4), mid)
    seam = np.exp(-(edge / 0.0105) ** 2); wear = waves(932, 0.5); gone = (np.sin(at * 78.233) > 0.955) * (mid < 0.1); soot = np.clip(grown(935, 0.35, 0.8, 0.5), 0, 1); C = colour(0x5d584f, 0x756e62, 0.5 + 0.45 * wear + 0.15 * waves(936, 0.08)) * tone(at, 5, 0.26); C = blend(C, hue(0x5f4a3b), 0.60 * (np.sin(at * 12.9898) > 0.72)); C = blend(C, hue(0x3b362b), 0.45 * soot); C = blend(C, hue(0x322d22), np.maximum(0.90 * seam, 0.85 * gone)); C = blend(C, hue(0x8a6c34), 0.8 * np.clip(mid, 0, 1)); land(-0.022 * seam + 0.010 * np.clip(edge / 0.03, 0, 1) + 0.006 * np.sin(at * 3.7) + 0.008 * mid - 0.022 * gone, C, tint_paint(0.9)); lawn(3200, 933, CLIPPED, np.clip(seam * grown(934, 0.55, 1.1, 0.0), 0, 1), 0.040)


def canal(): water((0x1a2b2c, 0x2c4142), 0x86999a, 0.35, 0.09); flats(120, 941, 0.022, (0x769354, 0x8d8a5a, 0xa8843e), None, 0.012, 8, 0, 0.2)
def level_ford(): ford(0x2a4040, (0x6d675a, 0x7d7668, 0x59544a), 0x93a6a6, PALE)
def reservoir(): marsh((0x3b3828, 0x4e4a34), (0x1f2e2c, 0x334541), (0x55753a, 0x648546, 0x769354), (0x7f8a4c, 0x909a5a, 0x6c763e), 30000)
def swept_wood(): forest_floor((0x3d3a26, 0x4e4a30), CLIPPED, (0x7d6b3c, 0x8d7a48, 0x68592f, 0x6d7a3c), 6500, 60000)
def green_rise(): highland((0x55502f, 0x68613c), CLIPPED, SLATES[:3])


# ---------------------------------------------------------------- wheels, dials, pipes

def cog(x, y, z, r, teeth, mat, thick=0.05, spokes=5, turn=0.0, dark=None):
    """A toothed wheel that faces the camera, with an axle and spokes."""
    o = []
    for i in range(teeth): q = 6.283 * i / teeth + turn; o += [(r * k * math.cos(q + w), r * k * math.sin(q + w)) for w, k in ((-1.35 / teeth, 0.86), (-0.85 / teeth, 1.0), (0.85 / teeth, 1.0), (1.35 / teeth, 0.86))]
    n = len(o); a = [(math.cos(math.atan2(v, u)) * r * 0.66, math.sin(math.atan2(v, u)) * r * 0.66) for u, v in o]; P = [(u, k * thick / 2, v) for k in (-1, 1) for u, v in o + a]; F = [f for i in range(n) for j in [(i + 1) % n] for f in ((i, j, n + j, n + i), (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j), (j, i, 2 * n + i, 2 * n + j), (n + i, n + j, 3 * n + j, 3 * n + i))]; out = [mesh(P, F, mat, smooth=False)]
    out += [beam((0, 0, 0), (0.70 * r * math.cos(q), 0, 0.70 * r * math.sin(q)), r * 0.13, mat, 0.002) for q in np.arange(spokes) * 6.283 / spokes + turn]; out.append(place(lathe([(0, 0), (r * 0.18, 0), (r * 0.18, thick * 1.5), (r * 0.08, thick * 1.9), (0, thick * 1.9)], dark or mat, 18, raw=True), (0, thick * 0.6, 0), (90, 0, 0))); return place(out, (x, y, z))


def dial(r, glow=0.0, rim=None, numerals=True):
    """A clock face that lies on its back round the origin, twelve towards +y."""
    b = rim or brass(); s = steel_(); out = [lathe([(0, 0.0), (r * 0.98, 0.0), (r * 0.98, 0.012), (0, 0.012)], paint(0xb9b29c, rough=0.45, glow=glow), 64, raw=True), lathe([(r * 0.94, -0.03), (r * 1.13, -0.03), (r * 1.13, 0.05 * r + 0.02), (r * 1.04, 0.10 * r + 0.02), (r * 0.94, 0.004)], b, 64, raw=True)]; bar = lambda q, a, c, w: beam((a * r * math.sin(q), a * r * math.cos(q), 0.016), (c * r * math.sin(q), c * r * math.cos(q), 0.016), w * r, s, 0)
    out += [bar(6.283 * i / 12, 0.68, 0.88, 0.075 if i % 3 == 0 else 0.040) for i in range(12)] + ([bar(6.283 * i / 60, 0.86, 0.90, 0.014) for i in range(60)] if r > 0.4 else []); h, m = HOUR
    for q, long, w in ((6.283 * (h + m / 60) / 12, 0.50, 0.095), (6.283 * m / 60, 0.80, 0.065)): out.append(mesh([(u * math.cos(q) + v * math.sin(q), v * math.cos(q) - u * math.sin(q), z) for z in (0.024, 0.024 + 0.02 * r + 0.006) for u, v in ((-w * r, -0.14 * r), (w * r, -0.14 * r), (w * 0.5 * r, long * 0.7 * r), (0, long * r), (-w * 0.5 * r, long * 0.7 * r))], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], s, smooth=False))
    out.append(lathe([(0, 0.0), (0.07 * r, 0.0), (0.05 * r, 0.08 * r), (0, 0.09 * r)], b, 16, (0, 0, 0.02), raw=True)); return out


def clock(x, y, z, r, glow=0.10, rim=None): o = dial(r, glow, rim); [move(k, Matrix.Rotation(math.radians(90), 4, "X")) for k in flat(o)]; return place(o, (x, y, z))


def pipe(points, r=0.030, k=0, rings=True):
    """A brass pipe with round corners and a flange at every joint."""
    P = [V(p) for p in points]; Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]): d, e = (a - b).normalized(), (c - b).normalized(); Q += [b + d * 0.07, b + (d + e) * 0.022, b + e * 0.07]
    Q.append(P[-1]); tube(Q, [r] * len(Q), brass(k), seg=12, n=2)
    if rings: [tube([p + (q - p).normalized() * 0.09, p + (q - p).normalized() * 0.125], [r * 1.55] * 2, brass(k + 1), seg=12, n=1) for p, q in zip(P, P[1:])]


def gauge(x, y, z, r=0.075, k=0): o = [place(lathe([(0, 0), (r, 0), (r * 1.18, 0.02), (r * 1.18, 0.05), (r * 0.95, 0.055), (0, 0.045)], brass(k), 28, raw=True), (0, 0, 0), (90, 0, 0)), place(lathe([(0, 0.052), (r * 0.92, 0.052)], paint(0xb9b29c, rough=0.4), 28, raw=True), (0, 0, 0), (90, 0, 0)), beam((0, -0.062, 0), (r * 0.6, -0.062, r * 0.5), 0.012, paint(0x8a2a1c), 0)]; place(o, (x, y, z))


# ---------------------------------------------------------------- how they build

class Workshop(Timbered):
    """Brick below, and above it a roof like a saw, whose steep sides are glass: there is work to be done, and it needs light."""
    door_at, panes = (0, 0, 1), ((0,),); stone, wood = PALE, 0x5b3d28; FLOOR, UPPER = (0x7d5b3e, 0x8a6747, 0x725236), (0x86674a, 0x7a5c41, 0x927253); edge = (0x54301f, 0x5f3827); worn = (0xa8a08c, 0xb3ab97); wreck = SLATES, (0.12, 0.17, 0.02), "ashlar"; rafters = (0x3e4650, 0x5b3d28)

    def courses(s, a, b, z, high, y, seed):
        """Bricks, with a pale row every so often."""
        b - a > 0.03 and stonework(BRICKS, seed, a, b, y, z, high, WALL, 0.068, 0.165)

    def front(s, f, z, high, cut):
        low = -0.02 if f == 0 else z; y = s.front_y
        for i, (a, b) in enumerate(s.runs(f)): s.courses(a, b, low, z + high - low, y, s.seed + 9 * i + f); f or box((b - a, WALL + 0.05, 0.15), ((a + b) / 2, y - 0.004, 0.055), dressed(1), 0.014)
        if cut: return
        box((2 * s.x1 + 0.02, WALL + 0.05, 0.05), (0, y - 0.006, z + high - 0.03), dressed(f), 0.012); box((2 * s.x1, WALL + 0.02, 0.040), (0, y - 0.004, z + 0.20), dressed(2), 0.008) if f else None
        if f == 0: box((0.66, WALL, 0.10), (s.door, y, z + high - 0.05), dressed(1), 0); s.doorway(z)
        for x in sorted({s.x0 + 0.05, s.x1 - 0.05, *(t + TILE / 2 for t in s.tiles[:-1])}): box((0.17, WALL + 0.06, z + high - low), (x, y - 0.008, (low + z + high) / 2), paint(BRICKS[2], kind="ashlar"), 0.010); [box((0.19, WALL + 0.085, 0.055), (x, y - 0.010, h), dressed(j), 0.010) for j, h in enumerate(np.arange(z + 0.14, z + high - 0.05, 0.24))]
        for i, x in enumerate(s.bays(f)): s.sash(x, y - WALL / 2, z + 0.26, 0.43, 0.64, (3 * i + 2 * f + s.W) % 4 != 1)
        if f == 0: s.trimmings(z)

    def sash(s, x, y, z, half, high, lit, seg=True):
        """A wide window of small panes under a flat arch, with someone's work behind it."""
        o = [(half, 0), (half, high * 0.80)] + [(half * math.cos(q), high * 0.80 + high * 0.20 * math.sin(q)) for q in np.linspace(0, math.pi, 13)] + [(-half, high * 0.80), (-half, 0)]; mesh([(x + u, y - 0.010, z + v) for u, v in o], [tuple(range(len(o)))], paint(0xb8843a, glow=0.55) if lit else paint(0x27303a, rough=0.15), smooth=False); m = steel_(); top = lambda u: high * (0.80 + 0.20 * math.sqrt(max(0, 1 - (u / half) ** 2)))
        [beam((x + u, y - 0.018, z), (x + u, y - 0.018, z + top(u)), 0.014 if i % 2 else 0.024, m, 0) for i, u in enumerate(np.linspace(-half, half, 7)[1:-1])]; [beam((x - half, y - 0.018, z + h * high), (x + half, y - 0.018, z + h * high), 0.014, m, 0) for h in (0.27, 0.54, 0.80)]; w = [V((x + u * 1.07, y - 0.02, z + v * 1.03)) for u, v in o[1:-1]]; tube(w, [0.036] * len(w), dressed(0), seg=8, n=1); box((2 * half + 0.16, 0.09, 0.05), (x, y - 0.03, z - 0.02), dressed(1), 0.010)
        if lit: k = int(9 * abs(x) + 5 * z) % 3; cog(x - 0.16, y - 0.013, z + 0.13, 0.12, 12, paint(0x4a3218), 0.004, 5, 0.2 * k); cog(x + 0.05, y - 0.013, z + 0.08, 0.075, 9, paint(0x4a3218), 0.004, 4)

    def doorway(s, z):
        """Walnut, with a brass handle for each of the two halves. Above it the time, as far as is known."""
        x, y = s.door, s.y0; wooden([(x + k * 0.115, y + 0.045, z + 0.42) for k in (-1, 1)], (0.222, 0.05, 0.84), WALNUT, seed=3); [box((0.14, 0.02, h), (x + k * 0.115, y + 0.018, z + v), walnut(1), 0.006) for k in (-1, 1) for h, v in ((0.24, 0.20), (0.30, 0.58))]; [ball((x + k * 0.032, y + 0.008, z + 0.42), (0.020, 0.020, 0.030), brass(1)) for k in (-1, 1)]; [box((0.10, 0.16, 0.90), (x + k * 0.29, y - 0.015, z + 0.43), dressed(k + 1), 0.014) for k in (-1, 1)]; box((0.76, 0.20, 0.07), (x, y - 0.02, z + 0.905), dressed(0), 0.014); s.step()

    def trimmings(s, z):
        """Pipes that carry warmth to those who asked for it, and a gauge that says how much they got."""
        x, y = s.x1 - 0.14, s.y0 - 0.055; t = level(s.F) - 0.12; pipe([(x, y, -0.03), (x, y, t), (x - 0.30, y, t), (x - 0.30, y, t + 0.30)], 0.030, 0); pipe([(x - 0.085, y - 0.01, -0.03), (x - 0.085, y - 0.01, z + 0.18), (s.door + 0.42, y - 0.01, z + 0.18), (s.door + 0.42, y - 0.01, -0.03)], 0.022, 1); gauge(x, y - 0.03, z + 0.60); lathe([(0.0, 0), (0.020, 0), (0.020, 0.03), (0, 0.03)], brass(), 12, (x - 0.30, y, t + 0.30), raw=True)
        if s.W > 1: clock(s.door, s.y0 - 0.085, z + 1.13 if s.F > 1 else z + 1.20, 0.215 if s.F > 1 else 0.25)

    def step(s): [box((w, 0.15, 0.05), (s.door, s.y0 - 0.02 - 0.05 * i, 0.05 - 0.04 * i), dressed(i), 0.012) for i, w in enumerate((0.72, 0.84))]
    def closed(s, F): s.F = F; super().closed(F)
    def sides(s, z, f): y = (s.y0 + s.y1) / 2; [stonework(BRICKS, 5 + k, s.y0 + WALL * 0.5, s.y1 - WALL * 0.5, k * (s.x1 - WALL / 2), z, LOW, WALL - 0.02, 0.070, 0.165, axis=1) for k in (-1, 1)]
    def back(s, z, f): stonework(BRICKS, 7, s.x0, s.x1, s.back_y, z, BACK_LOW, WALL - 0.02, 0.070, 0.165); box((2 * s.x1 - 0.1, 0.06, 0.07), (0, s.back_y - WALL / 2, z + 0.03), walnut(), 0.006); [(box((0.60, 0.02, 0.40), (x, s.back_y - WALL / 2 - 0.004, z + 0.50), paint(0x9fb0b8, glow=0.25), 0), [beam((x + u, s.back_y - WALL / 2 - 0.02, z + 0.30), (x + u, s.back_y - WALL / 2 - 0.02, z + 0.70), 0.014, steel_(), 0) for u in np.linspace(-0.30, 0.30, 6)], beam((x - 0.3, s.back_y - WALL / 2 - 0.02, z + 0.5), (x + 0.3, s.back_y - WALL / 2 - 0.02, z + 0.5), 0.014, steel_(), 0)) for x in s.tiles]

    def roof(s, z):
        """Slate, steep enough for the rain, with a few windows in it and a glass lantern along the ridge. Two of them are lit: somebody is always finishing something."""
        mid, half = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05; w = Wing("x", mid, half, -s.x1 - 0.05, s.x1 + 0.05, RISE + 0.04); r = Roof(z, w); r.shell(0x23262b); r.tiles(SLATES, s.seed, wide=0.13, row=0.145, thick=0.020, rough=0.6, turn=0.9, back=0.62); r.ridges((0x5a5f66, 0x4c5158), s.seed, (0.20, 0.13, 0.05)); r.edges(steel_(), 0.07); m = steel_(); g = random.Random(s.seed); front = w.slopes[0]; tilt = math.degrees(math.atan2(w.rise, half)); up = lambda y: z + (y - (mid - half)) / half * w.rise
        spots = [(x, T) for T in ((0.34,) if s.H == 2 else (0.24, 0.60)) for x in s.tiles]; lit = set(g.sample(range(len(spots)), min(2, len(spots))))
        for j, (x, T) in enumerate(spots):  # a window that lies in the slates, three panes wide
            y = mid - half + T * half; a, b = 0.34, 0.24 * STRETCH; at = lambda u, v, h=0.035: (x + u, y + v, up(y + v) + h); [mesh([at(-a + 2 * a * i / 3 + 0.012, -b + b * k + 0.015), at(-a + 2 * a * (i + 1) / 3 - 0.012, -b + b * k + 0.015), at(-a + 2 * a * (i + 1) / 3 - 0.012, b * k - 0.015), at(-a + 2 * a * i / 3 + 0.012, b * k - 0.015)], [(0, 1, 2, 3)], paint(0xb8843a, glow=0.5) if j in lit and (i + k) % 3 == 1 else paint((0x36444e, 0x2f3b45, 0x415059)[(i + k + j) % 3], rough=0.15), smooth=False) for i in range(3) for k in range(2)]
            [beam(at(p, q, 0.045), at(u, v, 0.045), t, m, 0) for p, q, u, v, t in ((-a, -b, a, -b, 0.055), (-a, b, a, b, 0.055), (-a, -b, -a, b, 0.050), (a, -b, a, b, 0.050), (-a, 0, a, 0, 0.022), (-a / 3, -b, -a / 3, b, 0.022), (a / 3, -b, a / 3, b, 0.022))]
        L, top = 0.30 * s.W + 0.10, z + w.rise - 0.02; box((2 * L, 0.50, 0.22), (0, mid, top + 0.10), paint(0x2a2f36), 0.01); n = 4 * s.W; [box((2 * L / n - 0.03, 0.02, 0.15), (-L + (i + 0.5) * 2 * L / n, mid - 0.255, top + 0.11), paint(0xb8843a, glow=0.45) if i % 5 == 2 else paint((0x3b4a55, 0x33404a)[i % 2], rough=0.15), 0) for i in range(n)]; copper = [paint(h, metal=True, rough=0.6) for h in (0x5e7468, 0x6b5a3e)]
        mesh([(-L - 0.06, mid - 0.33, top + 0.20), (L + 0.06, mid - 0.33, top + 0.20), (L + 0.06, mid + 0.33, top + 0.20), (-L - 0.06, mid + 0.33, top + 0.20), (-L - 0.06, mid, top + 0.40), (L + 0.06, mid, top + 0.40)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (0, 3, 2, 1)], copper[0], smooth=False); tube([V((-L - 0.08, mid, top + 0.41)), V((L + 0.08, mid, top + 0.41))], [0.030] * 2, copper[1], seg=10, n=1)
        x, y = (-s.x1 + 0.34) if s.W > 1 else 0.40, mid + 0.30 * half; stonework(BRICKS, 3, x - 0.17, x + 0.17, y, z + 0.20, 1.05, 0.34, 0.068, 0.165); [box((0.42, 0.42, 0.05), (x, y, z + h), dressed(1), 0.012) for h in (0.95, 1.24)]; [lathe([(0.055, 0), (0.050, 0.22), (0.068, 0.24), (0.045, 0.24)], brass(k), 16, (x + a, y, z + 1.26), raw=True) for k, a in enumerate((-0.08, 0.08))]
        if s.W > 1: x = s.x1 - 0.40; beam((x, mid, top), (x, mid, top + 0.55), 0.028, m, 0); s.key(x, mid, top + 0.52, 0.30)

    def key(s, x, y, z, w): place([place(tube([V((0.62 * w + 0.26 * w * math.cos(q), 0, 0.30 * w * math.sin(q))) for q in np.linspace(0, 6.283, 25)], [0.075 * w] * 25, brass(1), seg=9, n=1)), beam((0.38 * w, 0, 0), (-0.85 * w, 0, 0), 0.11 * w, brass(1), 0.002), box((0.09 * w, 0.07 * w, 0.30 * w), (-0.62 * w, 0, -0.16 * w), brass(1), 0.002), box((0.09 * w, 0.07 * w, 0.24 * w), (-0.80 * w, 0, -0.13 * w), brass(1), 0.002)], (x, y, z), (0, 0, 14))


class ClockTower(Workshop):
    """It strikes for those who forget. Lately it is they who remind it."""
    def trimmings(s, z): x, y = s.x1 - 0.14, s.y0 - 0.055; pipe([(x, y, -0.03), (x, y, level(s.F) - 0.1)], 0.030, 0); gauge(x, y - 0.03, z + 0.60)
    def roof(s, z):
        y, m = (s.y0 + s.y1) / 2, steel_(); a, d, up = s.x1 - 0.02, (s.y1 - s.y0) / 2 - 0.02, 0.92; stonework(BRICKS, 8, -a, a, s.y0 + 0.08, z, up, WALL, 0.068, 0.165); box((2 * a - 0.05, 2 * d - 0.1, up), (0, y + 0.05, z + up / 2), paint(BRICKS[2], kind="ashlar"), 0)
        for h in (0.02, up): box((2 * a + 0.14, 2 * d + 0.14, 0.07), (0, y, z + h), dressed(1), 0.014)
        [box((0.13, 0.13, up), (k * (a - 0.05), s.y0 + 0.02, z + up / 2), dressed(0), 0.014) for k in (-1, 1)]; clock(0, s.y0 - 0.005, z + up * 0.50, 0.36, 0.22); r = Roof(z + up + 0.03, Wing("y", 0, a + 0.09, y - d - 0.09, y + d + 0.09, 1.15, hip=d + 0.02)); r.shell(0x2c3036); r.tiles(SLATES, s.seed, wide=0.105, row=0.115, thick=0.016, rough=0.6); r.ridges((0x8d8a80, 0x7d7a72), s.seed, (0.16, 0.07, 0.04)); top = z + up + 1.15
        lathe([(0.10, 0), (0.05, 0.05), (0.035, 0.14), (0.075, 0.20), (0.03, 0.27), (0.012, 0.42), (0, 0.44)], brass(1), 20, (0, y, top - 0.02), raw=True); s.key(0.0, y, top + 0.42, 0.24)


def works(s, z, f):
    """A bench at every wall, and a chair for whoever has been told to sit down for a moment. It is dusty."""
    y = s.y1 - WALL
    for i, x in enumerate(s.tiles):
        what = ("stove", "bench", "clocks")[(i + s.W - 1) % 3] if f == 0 else ("bed", "drawing", "bed")[i % 3]
        if what == "stove": lathe([(0.17, 0.06), (0.21, 0.09), (0.21, 0.14), (0.18, 0.17), (0.18, 0.46), (0.21, 0.49), (0.14, 0.56), (0, 0.58)], paint(0x33363a, metal=True, rough=0.6), 32, (x, y - 0.26, z), raw=True); box((0.17, 0.03, 0.13), (x, y - 0.44, z + 0.30), paint(0xb8642a, glow=0.8), 0.006); [beam((x + a, y - 0.46, z + 0.235), (x + a, y - 0.46, z + 0.365), 0.014, steel_(), 0) for a in (-0.05, 0, 0.05)]; pipe([(x, y - 0.24, z + 0.56), (x, y - 0.24, z + 0.80), (x, y - 0.02, z + 0.80)], 0.045, 2, False); s.W > 1 and box((0.36, 0.24, 0.20), (x + 0.48, y - 0.18, z + 0.10), walnut(2), 0.01)
        elif what == "bench":
            many([(x, y - 0.36 + 0.12 * j, z + 0.36) for j in range(3)] + [(x + a, y - 0.24 + b, z + 0.17) for a in (-0.42, 0.42) for b in (-0.13, 0.13)], [(1.00, 0.115, 0.05)] * 3 + [(0.07, 0.07, 0.34)] * 4, WALNUT, turn=0.3, kind="leather", grain=0.8, seed=i); [place(cog(0, 0, 0, r, n, brass(k), 0.03, 5, 0.2), (x + a, y - 0.24 + b, z + 0.40), (-90, 0, 0)) for k, (a, b, r, n) in enumerate(((-0.10, -0.04, 0.10, 12), (0.07, 0.06, 0.065, 9), (0.33, -0.05, 0.085, 11)))]; box((0.10, 0.12, 0.12), (x - 0.36, y - 0.34, z + 0.44), steel_(), 0.012); beam((x - 0.36, y - 0.48, z + 0.46), (x - 0.36, y - 0.36, z + 0.46), 0.022, steel_(), 0); candle(x + 0.18, y - 0.14, z + 0.385, 0.07)
            box((0.86, 0.025, 0.26), (x, y - 0.03, z + 0.74), walnut(1), 0.004); [beam((x + a, y - 0.055, z + 0.64), (x + a + 0.02 * (j % 2), y - 0.055, z + 0.64 + h), w, m_, 0) for j, (a, h, w, m_) in enumerate(((-0.34, 0.20, 0.022, steel_()), (-0.24, 0.17, 0.034, walnut()), (-0.13, 0.21, 0.020, brass(1)), (0.0, 0.15, 0.040, steel_()), (0.13, 0.20, 0.024, walnut()), (0.24, 0.18, 0.030, brass()), (0.34, 0.20, 0.020, steel_())))]; box((0.20, 0.20, 0.03), (x + 0.02, y - 0.62, z + 0.22), walnut(2), 0.008); [beam((x + 0.02 + a, y - 0.62 + b, z), (x + 0.02 + a, y - 0.62 + b, z + 0.21), 0.026, walnut(), 0) for a in (-0.07, 0.07) for b in (-0.07, 0.07)]
        elif what == "clocks": many([(x, y - 0.11, z + h) for h in (0.06, 0.42)], (0.90, 0.20, 0.035), WALNUT, seed=i, kind="leather", grain=0.8); [(box((w, 0.13, h), (x + a, y - 0.12, z + b + h / 2), walnut(j), 0.012), clock(x + a, y - 0.195, z + b + h * 0.60, w * 0.36)) for j, (a, b, w, h) in enumerate(((-0.33, 0.08, 0.20, 0.27), (-0.07, 0.08, 0.17, 0.22), (0.24, 0.08, 0.26, 0.29), (-0.28, 0.44, 0.24, 0.24), (0.05, 0.44, 0.18, 0.28), (0.33, 0.44, 0.20, 0.22)))]
        elif what == "drawing": box((0.70, 0.46, 0.03), (x, y - 0.32, z + 0.46), walnut(1), 0.006, (24, 0, 0)); box((0.56, 0.35, 0.006), (x, y - 0.325, z + 0.478), paint(0xa59d84), 0.001, (24, 0, 0)); place([k for k in flat([tube([V((0.10 * r * math.cos(q), 0.10 * r * math.sin(q), 0)) for q in np.linspace(0, 6.283, 25)], [0.004] * 25, steel_(), seg=5, n=1) for r in (0.5, 1.0, 1.3)])], (x - 0.05, y - 0.325, z + 0.486), (24, 0, 0)); [beam((x + a, y - 0.32, z), (x + a, y - 0.30, z + 0.44), 0.045, walnut()) for a in (-0.28, 0.28)]
        else: bed(x + (0.30 if i == 0 else -0.10), y - 0.25, z, WALNUT, (0x5a6248, 0x6a5a40)[i % 2]); clock(x + (0.30 if i == 0 else -0.10) - 0.30, y - 0.02, z + 0.62, 0.11)
    s.rugs(z, f); s.way(z, f)
    for i, (k, side) in enumerate(s.along(f)):
        x, v = side * (s.x1 - 0.27), s.y0 + (k + 1) * DEPTH - 0.05
        if (i + f) % 3 == 1: [tube([V((x, v + a, z)), V((x, v + a, z + h))], [r, r * 0.95], brass(j), seg=14, n=1) for j, (a, h, r) in enumerate(((-0.12, 0.34, 0.05), (0.0, 0.42, 0.055), (0.13, 0.28, 0.05)))]
        else: box((0.24, 0.36, 0.16), (x, v, z + 0.08), walnut(i), 0.010); place(cog(0, 0, 0, 0.12, 12, brass(i), 0.03, 5, 0.1 * i), (x, v - 0.02, z + 0.19), (-82, 0, 20 * i))
def plates(s, z, f):
    """Iron plates in the middle, where things are dropped, and tiles along the walls, where people walk."""
    if f: return s.boards(z, f, 0.12)
    x0, x1, y0, y1 = s.x0 + WALL, s.x1 - WALL, s.y0 + WALL, s.y1 - WALL; edge = 0.24; nx, ny = max(1, round((x1 - x0 - 2 * edge) / 0.52)), max(1, round((y1 - y0 - 2 * edge * STRETCH) / STRETCH / 0.52)); w, h = (x1 - x0 - 2 * edge) / nx, ((y1 - y0) / STRETCH - 2 * edge) / ny; c = 0.12
    def draw(X, Y):
        u, v = X - x0, (Y - y0) / STRETCH; far = np.minimum(np.minimum(u, x1 - X), np.minimum(v, (y1 - Y) / STRETCH)); a, b = u - edge, v - edge; i, j = np.floor(a / w), np.floor(b / h); p, q = a - i * w, b - j * h; d = np.minimum(np.minimum(p, w - p), np.minimum(q, h - q)); rivet = np.hypot(np.minimum(p, w - p) - 0.05, np.minimum(q, h - q) - 0.05); g = np.random.default_rng(s.seed); tread = np.abs(np.sin(24 * (p + q))) * np.abs(np.sin(24 * (p - q))) > 0.86; worn = np.sin(2.3 * X + s.seed) * np.sin(1.7 * Y)
        iron = blend(shades((0x4b4d4e, 0x535556, 0x444647, 0x5a5550), chance(i, j, s.seed)), hue(0x6b4a34), 0.5 * np.clip(worn - 0.35, 0, 1) + 0.35 * np.exp(-(d / 0.03) ** 2)) * (1 + 0.14 * tread + g.normal(0, 0.03, X.shape))[..., None]; iron = np.where((d < 0.007)[..., None], hue(0x17181a), iron); iron = np.where((rivet < 0.017)[..., None], hue(0x7c7a72), iron); m, n = np.floor(u / c), np.floor(v / c); joint = np.minimum(np.minimum(u % c, c - u % c), np.minimum(v % c, c - v % c)) < 0.006
        tile = np.where(((m + n) % 2 == 0)[..., None], shades((0x7a4a36, 0x844f3a, 0x6e4231), chance(m, n, 2)), shades((0x8b8068, 0x958a72, 0x817660), chance(m, n, 3))); tile = np.where(joint[..., None], hue(0x3a3128), tile); inner = far > edge; return np.where(inner[..., None], iron, tile), np.where(inner, 0.004 * tread + 0.010 * (rivet < 0.017) - 0.006 * (d < 0.007), -0.004 * joint)
    s.paved(z, f, draw, 0.012, grain=0.15)


def ruled_rug(s, z, f):
    """Rails let into the floor, from the door to a turntable, for whatever is too heavy to be carried to its owner."""
    if f: return s.blanket(z, f, (0x4c5844, 0x8a7d5a, 0x5c4032))
    y0 = s.y0 + WALL; r = 0.27; long = (0.42 * (s.y1 - s.y0)) / STRETCH; d = long + 2 * r
    def draw(u, v): w = v + d / 2; on = w < long + 0.02; far = np.hypot(u, w - long - r); rail = on & (np.abs(np.abs(u) - 0.17) < 0.017) | (far < r) & (np.abs(np.abs(u) - 0.17) < 0.017); wood = on & (np.abs(u) < 0.25) & ((w / 0.17) % 1 < 0.52); rim_ = np.abs(far - r + 0.022) < 0.022; g = np.random.default_rng(s.seed); C = np.where(rail[..., None], hue(0x5a5853), np.where(rim_[..., None], hue(0x8a6d3a), np.where(wood[..., None], hue(0x4a3423), hue(0x3b3a37)))) * g.uniform(0.92, 1.06, u.shape)[..., None]; return C, np.where(rail, 0.014, np.where(rim_, 0.010, 0.003)), wood | rail | (far < r)
    s.laid(z, f, 2 * r + 0.02, d, draw, (s.door, y0 + d / 2 * STRETCH + 0.02))
Workshop.inside, Workshop.rugs, Workshop.floor = works, ruled_rug, plates


class CuckooHouse(Workshop):
    """Walnut, carved on Sundays, under a deep roof. At noon the weights come down, a small door opens, and somebody comes out and says so."""
    door_at, panes = (0, 1, 2), ((0,),); CREAM = 0xa99b7c
    def front(s, f, z, high, cut):
        if cut: return super().front(f, z, high, cut)
        low = -0.02 if f == 0 else z; y = s.front_y
        if f == 0:
            for i, (a, b) in enumerate(s.runs(f)): s.courses(a, b, low, 0.42 + z - low, y, s.seed + 9 * i); box((b - a, WALL + 0.05, 0.12), ((a + b) / 2, y - 0.004, 0.04), dressed(1), 0.014); box((b - a, WALL + 0.05, 0.05), ((a + b) / 2, y - 0.004, z + 0.42), dressed(0), 0.012)
        for a, b in s.runs(f): box((b - a, WALL - 0.04, high), ((a + b) / 2, y + 0.018, z + high / 2), paint(s.CREAM, kind="ashlar"), 0)
        T = sorted({s.x0 + 0.05, s.x1 - 0.05, *(t + TILE / 2 for t in s.tiles[:-1]), *((s.door - 0.36, s.door + 0.36) if f == 0 else ())}); foot = 0.44 if f == 0 else 0.0; wooden([(x, s.y0 + 0.016, z + (foot + high) / 2) for x in T], (0.10, 0.09, high - foot), WALNUT, seed=s.seed + f); wooden([(0, s.y0 + 0.004, z + high - 0.04)], (2 * s.x1 + 0.04, 0.11, 0.09), WALNUT)
        if f: wooden([(0, s.y0 - 0.02, z + 0.02)], (2 * s.x1 + 0.06, 0.15, 0.09), WALNUT); n = 11 * s.W; [place(plate([(-0.062, 0), (0.062, 0), (0.045, -0.07), (0, -0.115), (-0.045, -0.07)], 0.02, walnut(1), 0.004), ((i + 0.5) / n * 2 * s.x1 - s.x1, s.y0 - 0.085, z + 0.0)) for i in range(n)]
        for i, x in enumerate(s.bays(f)):
            s.sash(x, y - WALL / 2 + 0.012, z + 0.30, 0.25, 0.54, (3 * i + 2 * f + s.W) % 4 != 1)
            for k in (-1, 1): box((0.20, 0.03, 0.54), (x + k * 0.41, s.y0 - 0.010, z + 0.56), paint((0x4c5f3a, 0x55693f)[i % 2], kind="leather", grain=0.6), 0.008); [ball((x + k * 0.41 + d * 0.022, s.y0 - 0.026, z + 0.63), (0.026, 0.004, 0.026), paint(0x1f1a14)) for d in (-1, 1)]; ball((x + k * 0.41, s.y0 - 0.026, z + 0.605), (0.028, 0.004, 0.034), paint(0x1f1a14))
        if f == 0: box((0.66, WALL - 0.02, 0.10), (s.door, y, z + high - 0.05), walnut(), 0); s.doorway(z)

    def wings(s):
        mid, deep, half = (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.06, s.x1 + 0.08; lo, hi = s.y0 - 0.16, s.y1 + 0.05
        return [Wing("y", 0, half, lo, hi, 1.22)] if s.W == 2 else [Wing("x", mid, deep, -half, half, 1.05), Wing("y", 0, 1.22, lo, mid, 1.02)]

    def roof(s, z):
        r = Roof(z, *s.wings()); r.shell(0x2c3036); r.tiles(SLATES, s.seed, wide=0.115, row=0.125, thick=0.018, rough=0.6, turn=0.8); r.ridges((0x6a4932, 0x5b3d28), s.seed, (0.17, 0.10, 0.05)); r.edges(walnut(1), 0.075); w = r.wings[-1]; y = s.y0 + 0.03; r.gable(w, y + 0.015, paint(s.CREAM, kind="ashlar")); a, h = w.half, w.rise; c = w.c
        n = 9
        for k in (-1, 1):  # the carving under the eaves: one leaf after another
            for i in range(n): t = (i + 0.5) / n; place(plate([(-0.075, 0.03), (0.075, 0.03), (0.055, -0.07), (0.0, -0.14), (-0.055, -0.07)], 0.026, walnut(i), 0.005), (c + k * a * (1 - t), w.lo - 0.02, z + h * t - 0.05), (0, k * math.degrees(math.atan2(h, a)), 0))
        wooden([(c, y - 0.02, z + 0.02)], (2 * a - 0.16, 0.10, 0.09), WALNUT); [beam((c + k * a * 0.62, y - 0.01, z + 0.05), (c + k * a * 0.36, y - 0.01, z + h * 0.60), 0.06, walnut(), 0.004) for k in (-1, 1)]; clock(c, y - 0.05, z + 0.40, 0.29, 0.20); dz = z + 0.40 + 0.33
        box((0.24, 0.05, 0.25), (c, y - 0.02, dz + 0.125), paint(0x1f1712), 0.004); [box((0.105, 0.02, 0.23), (c + k * 0.155, y - 0.085, dz + 0.125), walnut(1), 0.004, (0, 0, k * -58)) for k in (-1, 1)]; box((0.34, 0.16, 0.03), (c, y - 0.08, dz), walnut(2), 0.006); ball((c, y - 0.13, dz + 0.085), (0.052, 0.080, 0.055), paint(0x8d8a5a)); ball((c, y - 0.18, dz + 0.150), (0.040, 0.042, 0.040), paint(0x8d8a5a)); lathe([(0.014, 0), (0, 0.05)], brass(1), 8, raw=True).matrix_world = Matrix.Translation((c, y - 0.215, dz + 0.148)) @ Matrix.Rotation(math.radians(90), 4, "X")
        for i, x in enumerate((c - 0.10, c + 0.10) if s.W == 2 else (c - TILE / 2, c + TILE / 2)):  # the weights, on their chains
            v = s.y0 - 0.13; low = SILL + (0.50, 0.24)[i] + (0.35 if s.F > 1 else 0); tube([V((x, v, low + 0.34)), V((x, v, z - 0.02))], [0.012] * 2, brass(2), seg=6, n=1); [ball((x, v, h_), (0.019, 0.019, 0.022), brass(2)) for h_ in np.arange(low + 0.36, z - 0.03, 0.065)]; lathe([(0, 0), (0.035, 0.02), (0.075, 0.10), (0.080, 0.17), (0.055, 0.28), (0.02, 0.34), (0, 0.35)], paint(0x6d4d2c, metal=True, rough=0.5), 20, (x, v, low), wobble=lambda q, k: 1 + 0.09 * math.cos(9 * q + 30 * k), raw=True)
        x, yy = (s.x1 * 0.55, s.y1 - 1.1); hz = float(r.high(np.array(x), np.array(yy))); stonework(BRICKS, 3, x - 0.16, x + 0.16, yy, z + hz - 0.15, 0.62, 0.32, 0.068, 0.165); box((0.40, 0.40, 0.05), (x, yy, z + hz + 0.48), dressed(1), 0.012); [lathe([(0.055, 0), (0.050, 0.20), (0.068, 0.22), (0.045, 0.22)], brass(k), 16, (x + b, yy, z + hz + 0.50), raw=True) for k, b in enumerate((-0.08, 0.08))]


# ---------------------------------------------------------------- what grows

def clipped(x, y, shapes, stem_h, seed, r=0.034):
    """A tree cut to measure, in an iron ring, with a stake that is no longer needed. Each shape: ("ball" | "cone" | "cube", middle, half as wide, half as high)."""
    g = np.random.default_rng(seed); top = max(c + h for _, c, w, h in shapes); tube([V((x, y, -0.02)), V((x + 0.01, y, stem_h * 0.5)), V((x, y, top * 0.9))], [r * 1.25, r, r * 0.8], paint(0x5d4c38, kind="leather", grain=0.8), seg=12); m = steel_(); [tube([V((x + k * math.cos(q), y + k * 1.0 * math.sin(q), 0.02)) for q in np.linspace(0, 6.283, 33)], [0.020] * 33, m, seg=7, n=1) for k in (0.30, 0.17)]; [beam((x + 0.17 * math.cos(q), y + 0.17 * math.sin(q), 0.02), (x + 0.30 * math.cos(q), y + 0.30 * math.sin(q), 0.02), 0.018, m, 0) for q in np.arange(10) * 0.628]
    [beam((x + k * 0.11, y - 0.02, 0), (x + k * 0.11, y - 0.02, stem_h * 0.85), 0.024, walnut(), 0) for k in (-1, 1)]; beam((x - 0.13, y - 0.02, stem_h * 0.78), (x + 0.13, y - 0.02, stem_h * 0.78), 0.020, brass(), 0)
    for i, (kind, c, w, h) in enumerate(shapes):
        n = int(14500 * w * (w + h) * (1.3 if kind == "cube" else 1)); d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); wild = 1 + 0.035 * g.normal(size=(n, 1)) + 0.10 * (g.random((n, 1)) < 0.02); dark = paint(0x16240f, rough=1.0)
        if kind == "ball": P, N = d * (w, w, h) * wild, d; ball((x, y, c), (w * 0.90, w * 0.90, h * 0.90), dark)
        elif kind == "cone": t = 1 - np.sqrt(g.random(n)); q = g.uniform(0, 6.283, n); k = 1 - 0.96 * t; P = np.column_stack([w * k * np.cos(q), w * k * np.sin(q), h * (2 * t - 1)]) * np.column_stack([wild, wild, 0 * wild + 1]); N = np.column_stack([np.cos(q), np.sin(q), 0 * q + w / h / 2 + 0.2]); lathe([(0, -h), (w * 0.9, -h), (w * 0.04, h * 0.93)], dark, 24, (x, y, c), raw=True)
        else: a = np.abs(d).argmax(1); P = d / np.abs(d).max(1, keepdims=True) * (0.985 + 0.02 * g.normal(size=(n, 1))); P = np.where(np.arange(3) == a[:, None], P, g.uniform(-1, 1, (n, 3))); N = np.where(np.arange(3) == a[:, None], np.sign(d), 0) + 0.25 * d; P = P * (w, w, h) * wild; box((w * 1.82, w * 1.82, h * 1.82), (x, y, c), dark, 0.03)
        leafy(P + (x, y, c), N / np.linalg.norm(N, axis=1, keepdims=True), 0.019, BOX_ if i % 2 == 0 else (0x2e4a24, 0x486a36, 0x6d8e52), seed + i, wild=0.45)


def forest():
    """The wood. It is inspected."""
    clipped(-0.38, 0.86, (("cube", 1.95, 0.36, 0.42),), 1.50, 311); clipped(0.42, 0.62, (("ball", 1.28, 0.33, 0.33), ("ball", 1.86, 0.23, 0.23), ("ball", 2.25, 0.13, 0.13)), 0.94, 312); clipped(-0.42, -0.16, (("cone", 1.02, 0.35, 0.72),), 0.32, 313); clipped(0.36, -0.36, (("ball", 0.92, 0.29, 0.29),), 0.62, 314); tufts(240, 315, length=0.06, hexes=CLIPPED)


def beans(front=False):
    """Beans on wires. They grow to the right, as is usual, and are ripe: green ones would vanish on the lawn."""
    def pods(P, g):
        k = P[(P[:, 2] > 0.25) & (P[:, 2] < 0.95)]; c = k[g.choice(len(k), min(len(k), 46 * (1 if front else 4)), replace=False)] + (0, -0.05, 0); t = np.linspace(0, 1, 5)[None, :, None]; d = np.column_stack([g.normal(0.04, 0.03, len(c)), g.normal(-0.02, 0.01, len(c)), -g.uniform(0.13, 0.20, len(c))]); strands_object(np.concatenate([c[:, None] + d[:, None] * t] * 1), hair_paint(0x8fa050, tips=1.2), 0.0135); f = k[g.choice(len(k), min(len(k), 60 * (1 if front else 4)), replace=False)] + (0, -0.06, 0.02); bloom(f[:, 0], f[:, 1], f[:, 2], (0xa8462c, 0xb85a38), 0.030, 5, petals=4)
    trellis(front, 63, (0x7d7430, 0xb09c48, 0xd2bd6c), 0.036, 1.02, 900, pods, post=0x5b3d28, wire=0xa87f38)


# ---------------------------------------------------------------- walls

def rail_arm(axis, way, reach):
    """A brick foot, two iron rails, and on top the main pipe: walls ought to be useful."""
    L = reach or LENGTH[axis] / 2; m = steel_(); put = lambda u, v, z, size, mat, b=0.0: box(size if axis == 0 else (size[1], size[0], size[2]), along(axis, u * way, v, z), mat, b); g = random.Random(95 + axis + way); u0, u1 = (0, L * way) if way > 0 else (L * way, 0); stonework(BRICKS, 96 + 2 * axis + way, u0, u1, 0.0, -0.02, 0.27, 0.20, 0.068, 0.165, axis=axis); put(L / 2, 0, 0.27, (L + 0.004, 0.25, 0.055), dressed(0), 0.0); [put(L / 2, 0, z, (L + 0.004, 0.026, 0.026), m) for z in (0.37, 0.45)]; at = lambda u, z, v=0.0: V(along(axis, u * way, v, z)); tube([at(-0.0, 0.56), at(L, 0.56)], [0.040] * 2, brass(0), seg=14, n=1)
    for u in ((L * 0.5,) if axis == 0 else (L * 0.30, L * 0.70)): tube([at(u, 0.27), at(u, 0.62)], [0.022] * 2, m, seg=8, n=1); ball(at(u, 0.65), (0.042,) * 3, brass(1)); tube([at(u - 0.05, 0.56), at(u + 0.05, 0.56)], [0.056] * 2, brass(2), seg=14, n=1)
    if axis == 0 and way > 0: gauge(L * 0.74, -0.03, 0.60, 0.072, 1)
    if reach: tube([at(L - 0.02, 0.27), at(L - 0.02, 0.58)], [0.040] * 2, brass(0), seg=12, n=1)
    grass_line(axis, 0, (L + 0.03) * way, 0.14, 100, 960 + 2 * axis + way, 0.07)


def rail_middle(sides):
    if straight(sides) and sides: return
    for x in ((-0.44, 0.44) if not sides else (0,)): stonework(BRICKS, 4, x - 0.14, x + 0.14, -0.11, -0.02, 0.60, 0.06, 0.068, 0.165); box((0.27, 0.24, 0.62), (x, 0.02, 0.29), paint(BRICKS[1], kind="ashlar"), 0.006); [box((w, w, h), (x, 0, z), dressed(k), 0.014) for k, (w, h, z) in enumerate(((0.36, 0.10, 0.04), (0.37, 0.065, 0.63)))]; lathe([(0.10, 0), (0.05, 0.03), (0.045, 0.06)], brass(2), 20, (x, 0, 0.66), raw=True); ball((x, 0, 0.80), (0.105,) * 3, brass(1))


def pipe_wall(sides): pieces(sides, rail_arm, rail_middle)


# ---------------------------------------------------------------- big things

def old_face(r, seed):
    """What the weather did to a clock face: grime from the rim inwards, rust under the numerals, and cracks from where the ladder fell on it."""
    g = np.random.default_rng(seed); n, m = 420, 170; q, t = np.meshgrid(np.linspace(0, 6.2832, n), np.linspace(0.0, 0.985, m)); X, Y = t * np.sin(q), t * np.cos(q); cloud = 0.5 + 0.25 * np.sin(4.1 * X + 2 * Y + 1) * np.sin(3.3 * Y - 1.7 * X) + 0.16 * np.sin(11 * X + 5 * np.sin(6 * Y)) * np.sin(9 * Y + 2); C = blend(np.tile(hue(0x8f8664), (*q.shape, 1)), hue(0x55492f), np.clip(1.1 * cloud - 0.15 + 0.8 * np.clip(t - 0.70, 0, 1) / 0.3, 0, 1)); drip = np.zeros(q.shape)
    for i in range(12): a, b = 0.78 * math.sin(6.283 * i / 12), 0.78 * math.cos(6.283 * i / 12); drip = np.maximum(drip, np.exp(-((X - a - 0.012 * np.sin(20 * Y)) / 0.030) ** 2) * np.clip((b - Y) / 0.05, 0, 1) * np.clip(1 - (b - Y) / g.uniform(0.2, 0.55), 0, 1))
    C = blend(C, hue(0x5a331b), 0.75 * drip); o = [solid(np.stack([X * r, Y * r, 0.0135 + 0 * X], -1).reshape(-1, 3), np.stack([(np.arange(m - 1)[:, None] * n + np.arange(n - 1) + k).ravel() for k in (0, n, n + 1, 1)], 1), paint(0x808080, tint=True, rough=0.8), tint=np.clip(C, 0.003, 1).reshape(-1, 3))]; dark = paint(0x15120c, rough=1.0); hit = V((0.34, 0.30, 0))
    def crack(p, a, long, w, left):
        for _ in range(6):
            a += g.normal(0, 0.30); e = p + V((math.cos(a), math.sin(a), 0)) * long / 6
            if e.length > 0.95: return
            o.append(beam((p.x * r, p.y * r, 0.016), (e.x * r, e.y * r, 0.016), w * r, dark, 0)); left and g.random() < 0.4 and crack(e, a + g.choice((-0.8, 0.8)), long * 0.5, w * 0.6, left - 1); p = e
    for i in range(6): crack(hit, 1.05 * i + g.uniform(-0.2, 0.2), (1.35, 0.6, 1.5, 1.0, 0.7, 1.2)[i], 0.016, 2)
    a = np.linspace(0, 6.283, 10)[:-1]; o.append(mesh([((hit.x + 0.11 * k * math.cos(u)) * r, (hit.y + 0.11 * k * math.sin(u)) * r, 0.018) for u, k in zip(a, (1, 0.6, 1.2, 0.8, 1.3, 0.7, 1.1, 0.6, 0.9))], [tuple(range(9))], dark, smooth=False)); return o


def great_clock(seed=301):
    """The town's clock, taken down to see what was wrong with it. Nothing was wrong with it. Nobody has dared to write that down."""
    p = plot(3, 2); y, g = p.mid, random.Random(seed); m = steel_(); patch(4.4, 4.7, (0x4a4a34, 0x6b6350, 0x3b4a26), seed, 4200, 0.042, shape=lambda u, v: (u, v + p.mid)); wooden([(-0.2 + 0.02 * (i % 2), y - 1.65 + 0.27 * i, 0.03) for i in range(13)], (3.75, 0.25, 0.06), WALNUT, turn=0.4, seed=seed)
    # The dial leans on its trestle, face to us
    d = V((0.10, -0.66, 0.75)); c = V((-0.42, y + 0.25, 1.02)); R_ = 1.32; o = [*dial(R_, 0.0, brass(1)), *old_face(R_, seed)]; o += [lathe([(R_ * 0.98, -0.30), (R_ * 1.13, -0.30), (R_ * 1.13, -0.02)], brass(2), 72, raw=True), lathe([(0, -0.30), (R_ * 1.1, -0.30)], walnut(), 48, raw=True)]
    q = d.to_track_quat("Z", "Y").to_matrix().to_4x4(); [move(k, Matrix.Translation(c) @ q) for k in flat(o)]
    for k in (-1, 1): beam((c.x + k * 0.85, c.y + 1.45, 0.0), (c.x + k * 0.70, c.y + 0.55, 2.0), 0.12, walnut(1), 0.01); beam((c.x + k * 0.85, c.y + 1.45, 0.05), (c.x + k * 0.8, c.y - 0.9, 0.10), 0.12, walnut(2), 0.01); beam((c.x + k * 0.85, c.y - 1.05, 0.03), (c.x + k * 0.85, c.y - 1.05, 0.34), 0.14, walnut(), 0.01)
    beam((c.x - 1.0, c.y - 1.02, 0.16), (c.x + 1.0, c.y - 1.02, 0.16), 0.14, walnut(1), 0.01)
    # What was inside it
    for x, v, r, n, k, t in ((1.52, 0.95, 0.70, 26, 0, -8), (1.30, 0.20, 0.46, 18, 2, 6), (1.78, -0.45, 0.34, 14, 1, -14)): place(cog(0, 0, 0, r, n, brass(k), 0.10, 6 if r > 0.5 else 5, 0.1, m), (x, y + v, r * 0.97 + 0.05), (-14 + t * 0.3, 0, t))
    for x, v, r, n, k in ((0.62, -1.62, 0.36, 16, 1), (-1.62, -1.72, 0.30, 14, 2), (1.42, -1.55, 0.22, 11, 0)): place(cog(0, 0, 0, r, n, brass(k), 0.07, 5, 0.3, m), (x, y + v, 0.12), (-86, 0, 10 * k))
    q = np.linspace(0, 6.283 * 5, 120); tube([V((0.0 + (0.05 + 0.0145 * a) * math.cos(a), y - 1.88 + (0.05 + 0.0145 * a) * math.sin(a) * 1.0, 0.10 + 0.006 * a)) for a in q], [(0.008, 0.045)] * 120, paint(0x46586c, metal=True, rough=0.35), seg=6, n=1, side=(0, 0, 1)); Workshop.key(None, -0.95, y - 2.02, 0.10, 0.62)
    lathe([(0.0, 0.62), (0.10, 0.60), (0.17, 0.48), (0.21, 0.24), (0.33, 0.04), (0.36, 0.0), (0.33, 0.0)], brass(1), 40, (-1.92, y - 0.75, 0.05)); lathe([(0.05, 0.62), (0.05, 0.72), (0, 0.74)], m, 12, (-1.92, y - 0.75, 0.05), raw=True)
    ladder(0.98, 0.05, walnut(1), y + 0.72, 1.75, 0.55); beam((1.02, y + 1.9, 0), (1.02, y + 1.9, 2.55), 0.11, walnut(), 0.01); beam((1.10, y + 1.9, 2.45), (-0.55, y + 1.35, 2.62), 0.10, walnut(2), 0.01); beam((1.02, y + 1.9, 1.85), (0.40, y + 1.68, 2.48), 0.07, walnut(1), 0.01); tube([V((-0.50, y + 1.35, 2.58)), V((-0.42, y + 0.98, 2.10))], [0.014] * 2, paint(0x8d8266), seg=6, n=1); cog(1.02, y + 1.80, 1.55, 0.20, 12, m, 0.05)
    box((0.62, 0.42, 0.30), (0.98, y - 0.95, 0.20), walnut(2), 0.012); [cog(0.80 + 0.17 * i, y - 1.0 + 0.05 * i, 0.40 + 0.03 * i, 0.10 + 0.02 * (i % 2), 10, brass(i), 0.03) for i in range(3)]; [lathe([(0.03, 0), (0.03, 0.28), (0.05, 0.30), (0.02, 0.36)], brass(i), 14, (-1.75 + 0.14 * i, y + 1.45, 0.05), raw=True) for i in range(3)]; ring_grass(p, seed, 70)


TIN, TIN_DARK = 0x54694a, 0xa1977c
def tin(h, rough=0.42): return paint(h, metal=False, rough=rough, kind="ashlar", grain=0.15)
def big_key(at, w, turn=(0, 0, 0)): b = brass(1); return place(flat([tube([V((0, 0, -0.1 * w)), V((0, 0, 0.50 * w))], [0.075 * w] * 2, b, seg=14, n=1), *[tube([V((k * (0.06 + 0.30 * (1 - math.cos(q)) / 1) * w, 0, (0.72 + 0.26 * math.sin(q)) * w)) for q in np.linspace(-math.pi, math.pi, 25)], [0.070 * w] * 25, b, seg=10, n=1) for k in (-1, 1)], ball((0, 0, 0.60 * w), (0.13 * w, 0.10 * w, 0.13 * w), b)]), at, turn)


def tin_knight(seed=302):
    """He led the parade for one hour and eleven minutes. The key still turns a little, most evenings."""
    p = plot(2, 2); y = p.mid; g, c, b, d = paint(0x5f7d52, metal=True, rough=0.30), paint(0xb5aa88, metal=True, rough=0.30), brass(1), steel_(); patch(3.0, 4.4, (0x4a4a34, 0x5b5538, 0x3b4a26), seed, 3600, 0.040, shape=lambda u, v: (u, v + p.mid)); o = []
    for k in (-1, 1):
        o += [lathe([(0.17, 0.16), (0.19, 0.40), (0.17, 0.62), (0.20, 0.66), (0.20, 0.72), (0.18, 0.76), (0.21, 1.02)], g if k < 0 else c, 30, (k * 0.24, 0, 0), raw=True), box((0.34, 0.60, 0.20), (k * 0.24, -0.08, 0.10), d, 0.07), lathe([(0.205, 0.66), (0.215, 0.69), (0.205, 0.72)], b, 30, (k * 0.24, 0, 0), raw=True)]
        o += [ball((k * 0.60, 0, 1.82), (0.21, 0.21, 0.19), c if k < 0 else g), tube([V((k * 0.62, 0.0, 1.78)), V((k * 0.72, -0.05, 1.42)), V((k * 0.78, -0.10, 1.12))], [0.125, 0.115, 0.10], g if k < 0 else c, seg=18), ball((k * 0.79, -0.11, 1.02), (0.13, 0.12, 0.13), b)]
    torso = lathe([(0.0, 0.94), (0.40, 0.96), (0.44, 1.04), (0.38, 1.22), (0.44, 1.52), (0.50, 1.78), (0.44, 1.94), (0.20, 2.02), (0, 2.02)], g, 60, raw=True); torso.scale.y = 0.78; belt = lathe([(0.40, 1.16), (0.415, 1.19), (0.415, 1.27), (0.40, 1.30)], b, 60, raw=True); belt.scale.y = 0.80; sash = lathe([(0.455, 1.50), (0.485, 1.52), (0.505, 1.60), (0.49, 1.62)], c, 60, raw=True); sash.scale.y = 0.80; o += [torso, belt, sash]
    o += [lathe([(0.20, 1.98), (0.24, 2.04), (0.33, 2.10), (0.35, 2.32), (0.33, 2.52), (0.22, 2.68), (0.07, 2.76), (0, 2.77)], c, 48, raw=True), lathe([(0.355, 2.26), (0.375, 2.29), (0.355, 2.32)], b, 48, raw=True), box((0.44, 0.05, 0.06), (0, -0.33, 2.38), paint(0x15120f), 0.004), *[tube([V((0, 0.02 + 0.03 * i, 2.74)), V((0, 0.16 + 0.05 * i, 3.00 - 0.03 * i)), V((0.02 * i, 0.42 + 0.03 * i, 2.92 - 0.06 * i)), V((0.03 * i, 0.55, 2.66 - 0.08 * i))], [0.05, 0.09, 0.08, 0.02], paint((0x9a7a3c, 0xa88a48, 0x86692f)[i], rough=0.9), seg=10) for i in range(3)]]
    G = random.Random(seed); o += [ball((0.47 * math.cos(q) * 1.0, 0.375 * math.sin(q) * 1.0, h), (0.020, 0.020, 0.020), b) for h in (1.06, 1.74) for q in np.linspace(0.2, 6.1, 16)]; o += [lathe([(0.14, 0), (0.16, 0.03), (0.09, 0.05)], b, 28, raw=True)]; move(o[-1], Matrix.Translation((0, 0.345, 1.52)) @ Matrix.Rotation(math.radians(-90), 4, "X")); o += flat([big_key((0, 0.36, 1.52), 0.86, (-90, 0, 0))])
    place(flat(o), (-1.02, y + 0.98, 0.46), (90, 0, 52)); s_ = tin(0x9a9a92, 0.3); place([plate([(-0.07, 0), (0.07, 0), (0.055, 1.15), (0.0, 1.32), (-0.055, 1.15)], 0.03, s_, 0.008), box((0.42, 0.08, 0.08), (0, 0, -0.02), b, 0.02), tube([V((0, 0, -0.04)), V((0, 0, -0.26))], [0.036, 0.036], walnut(), seg=10, n=1), ball((0, 0, -0.30), (0.06, 0.06, 0.06), b)], (-0.62, y - 1.42, 0.05), (-88, 0, 62))
    [place(cog(0, 0, 0, r, n, brass(i), 0.05, 5, 0.2), (x, y + v, 0.06), (-86, 0, 0)) for i, (x, v, r, n) in enumerate(((-1.18, -0.35, 0.20, 13), (-0.92, -0.72, 0.12, 9), (1.20, 0.62, 0.16, 11)))]; q = np.linspace(0, 6.283 * 6, 130); tube([V((1.05 + 0.012 * a + 0.0, y + 1.25 + 0.10 * math.sin(a), 0.11 + 0.10 * math.cos(a))) for a in q], [0.014] * 130, steel_(), seg=6, n=1); ring_grass(p, seed, 100)


def bell_yard(seed=303):
    """The new bell. It has been one week from finished since that night, and the crane man has been one hour from lunch."""
    p = plot(3, 3); y = p.mid; patch(4.3, 7.0, (0x5b5644, 0x6b6350, 0x4a4a34), seed, 7000, 0.042, shape=lambda u, v: (u, v + p.mid)); m = steel_(); bx, by, z = 0.55, y - 0.55, 0.42; r, h = 1.05, 1.50; prof = [(1.0, 0.0), (0.985, 0.05), (0.86, 0.16), (0.70, 0.42), (0.62, 0.68), (0.585, 0.84), (0.50, 0.94), (0.30, 0.995), (0.0, 1.0)]; T = np.linspace(0, 1, 60); d = np.append(0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))); A, B = np.interp(T, d / d[-1], [a for a, _ in prof]) * r, np.interp(T, d / d[-1], [b for _, b in prof]) * h
    n = 160; q = np.linspace(0, 6.283, n); Q, I = np.meshgrid(q, np.arange(60)); gone = (np.cos(Q - 5.35) > 0.62 + 0.10 * np.sin(I * 0.55) - 0.05 * (I % 12 < 6)) & (I < 47); C = blend(np.tile(hue(0x8d692d), (*Q.shape, 1)), hue(0xb98f45), np.clip(0.5 + 0.4 * np.sin(3 * Q) + 0.2 * np.sin(I * 0.5), 0, 1)); skin(bx + A[I] * np.cos(Q), by + A[I] * np.sin(Q) * 1.22, z + B[I], C, paint(0x808080, metal=True, rough=0.38, tint=True), keep=~gone); skin(bx + A[I] * 0.95 * np.cos(Q), by + A[I] * 0.95 * np.sin(Q) * 1.22, z + B[I] * 0.97, C * 0.45, paint(0x808080, metal=True, rough=0.7, tint=True), keep=~gone)
    [tube([V((bx + a * k * math.cos(t), by + a * k * math.sin(t) * 1.22, z + b)) for t in np.linspace(0, 6.283, 65)], [w] * 65, brass(1), seg=8, n=1) for a, b, k, w in ((r, 0.03, 1.0, 0.040), (0.72 * r, 0.40 * h, 1.0, 0.020), (0.59 * r, 0.84 * h, 1.0, 0.026))]; [tube([V((bx + a * 0.97 * math.cos(t), by + a * 0.97 * math.sin(t) * 1.22, z + b)) for a, b in zip(A[:50:4], B[:50:4])], [0.022] * len(A[:50:4]), walnut(i), seg=7, n=1) for i, t in enumerate(np.linspace(4.55, 6.15, 6))]; lathe([(0.09, 0), (0.10, 0.10), (0.05, 0.16)], brass(2), 20, (bx, by, z + h - 0.01), raw=True); tube([V((bx + 0.11 * math.cos(t), by, z + h + 0.20 + 0.11 * math.sin(t))) for t in np.linspace(0, 6.283, 21)], [0.030] * 21, m, seg=8, n=1)
    [box((0.34, 0.40, 0.40), (bx + a, by + b, 0.20), walnut(i), 0.012) for i, (a, b) in enumerate(((-0.72, -0.30), (0.72, -0.30), (0.0, 0.90)))]
    cx, cy = -1.25, y + 1.05; [beam((cx + a, cy + b, 0), (cx + a * 0.55, cy + b * 0.55, 2.75), 0.13, walnut(i), 0.010) for i, (a, b) in enumerate(((-0.55, -0.75), (0.55, -0.75), (-0.55, 0.75), (0.55, 0.75)))]; [beam((cx - w, cy - w * 1.36, h_), (cx + w, cy - w * 1.36, h_), 0.09, walnut(1), 0.006) for w, h_ in ((0.52, 0.45), (0.42, 1.45), (0.33, 2.40))]; [beam((cx - w, cy - w * 1.36, h0), (cx + w, cy - w * 1.36, h1), 0.055, walnut(2), 0.004) for w, h0, h1 in ((0.46, 0.5, 1.4), (0.36, 2.35, 1.5))]; box((0.95, 1.15, 0.10), (cx, cy, 2.80), walnut(), 0.012)
    top = V((cx, cy, 3.0)); tip = V((bx, by, 3.45)); back = V((cx - 0.75, cy + 0.85, 2.85)); beam(tuple(back), tuple(tip), 0.15, walnut(1), 0.010); beam((cx, cy, 2.8), (cx, cy, 3.75), 0.13, walnut(2), 0.010); [tube([V((cx, cy, 3.72)), V(e)], [0.020] * 2, m, seg=7, n=1) for e in (tip, back)]; box((0.50, 0.55, 0.42), tuple(back + V((0.05, -0.05, -0.18))), walnut(2), 0.02); [box((0.06, 0.58, 0.45), tuple(back + V((0.05 + k * 0.16, -0.05, -0.18))), m, 0.008) for k in (-1, 1)]; place(cog(0, 0, 0, 0.20, 14, brass(0), 0.06, 5), tuple(tip + V((0, -0.05, 0.02))), (0, 0, -40)); [tube([tip + V((k * 0.05, 0, -0.1)), V((bx + k * 0.03, by, z + h + 0.30))], [0.014] * 2, paint(0x8d8266), seg=6, n=1) for k in (-1, 1)]
    w, wx, wy = 0.80, cx - 0.02, cy - 1.12; [tube([V((wx + w * math.cos(t), wy + k * 0.20, 0.95 + w * math.sin(t))) for t in np.linspace(0, 6.283, 41)], [0.045] * 41, walnut(1), seg=8, n=1) for k in (-1, 1)]; [box((0.05, 0.42, 0.06), (wx + w * math.cos(t), wy, 0.95 + w * math.sin(t)), walnut(i), 0.004, (0, -math.degrees(t), 0)) for i, t in enumerate(np.linspace(0, 6.283, 29)[:-1])]; [beam((wx - w * math.cos(t), wy + k * 0.20, 0.95 - w * math.sin(t)), (wx + w * math.cos(t), wy + k * 0.20, 0.95 + w * math.sin(t)), 0.045, walnut(2), 0) for t in (0.3, 1.35, 2.4) for k in (-1, 1)]; tube([V((wx, wy - 0.34, 0.95)), V((wx, wy + 0.6, 0.95))], [0.055] * 2, m, seg=12, n=1); tube([V((wx + 0.1, wy + 0.32, 0.95)), V((cx + 0.1, cy, 2.95))], [0.014] * 2, paint(0x8d8266), seg=6, n=1)
    ladder(1.62, 0.0, walnut(1), by + 0.4, 1.75, 0.55); [plate_stack(a, y + b, k) for k, (a, b) in enumerate(((1.35, -2.75), (-1.45, -1.45)))]; box((0.42, 0.34, 0.30), (-0.25, y - 2.75, 0.15), walnut(2), 0.02); box((0.34, 0.20, 0.13), (-0.25, y - 2.75, 0.40), m, 0.02); place(plate([(0, 0), (0.22, 0.05), (0, 0.11)], 0.12, m, 0.01), (-0.09, y - 2.75, 0.355)); beam((-0.36, y - 2.82, 0.50), (-0.02, y - 2.72, 0.52), 0.032, walnut(), 0); box((0.09, 0.14, 0.09), (-0.36, y - 2.82, 0.50), m, 0.01); ring_grass(p, seed, 80)


def plate_stack(x, y, k):
    """Sheets of brass, bent for the bell and waiting."""
    [box((0.62, 0.46, 0.022), (x + 0.02 * (i % 2), y, 0.05 + 0.035 * i), brass(i + k), 0.004, (0, 0, 5 * (i % 3) - 4 + 20 * k)) for i in range(5)]; [beam((x - 0.2 + 0.4 * i, y - 0.26, 0.015), (x - 0.2 + 0.4 * i, y + 0.26, 0.015), 0.04, walnut(), 0) for i in range(2)]


def engine(seed=304):
    """The two o'clock engine. It has been standing here since two minutes to four."""
    p = plot(2, 1); y = p.mid + 0.05; m, g = steel_(), paint(0x46593c, metal=True, rough=0.4); [beam((-1.36, y + k * 0.34, 0.03), (1.36, y + k * 0.34, 0.03), 0.06, m, 0.004) for k in (-1, 1)]; many([(x, y, 0.0) for x in np.arange(-1.25, 1.3, 0.28)], (0.13, 1.0, 0.05), WALNUT, turn=0.8, seed=seed, kind="leather", grain=0.8); box((2.35, 0.56, 0.10), (0.0, y, 0.40), m, 0.015)
    body = [lathe([(0, 0), (0.30, 0.0), (0.34, 0.03), (0.34, 1.42), (0.30, 1.46), (0, 1.46)], g, 48, raw=True), *[lathe([(0.342, t), (0.358, t + 0.01), (0.358, t + 0.05), (0.342, t + 0.06)], brass(1), 48, raw=True) for t in (0.10, 0.50, 0.92, 1.34)]]; place(body, (-1.02, y, 0.80), (0, 90, 0)); lathe([(0, 0), (0.24, 0), (0.24, 0.02), (0.05, 0.05), (0, 0.05)], m, 36, raw=True).matrix_world = Matrix.Translation((-1.03, y, 0.80)) @ Matrix.Rotation(math.radians(-90), 4, "Y")
    lathe([(0.12, 0), (0.10, 0.06), (0.10, 0.40), (0.17, 0.50), (0.18, 0.53), (0.13, 0.53), (0.09, 0.42)], m, 28, (-0.76, y, 1.10), raw=True); lathe([(0.15, 0), (0.15, 0.10), (0.11, 0.19), (0.04, 0.23), (0, 0.24)], brass(1), 28, (-0.20, y, 1.10), raw=True); [lathe([(0.022, 0), (0.022, 0.10), (0.036, 0.11), (0.030, 0.17), (0, 0.18)], brass(), 14, (0.12 + 0.12 * i, y, 1.12), raw=True) for i in range(2)]
    box((0.62, 0.72, 0.42), (0.80, y, 0.65), g, 0.02); [beam((0.80 + a * 0.28, y + b * 0.32, 0.8), (0.80 + a * 0.28, y + b * 0.32, 1.42), 0.045, brass(2), 0.004) for a in (-1, 1) for b in (-1, 1)]; X, T = np.meshgrid(np.linspace(0.44, 1.16, 12), np.linspace(-1, 1, 15)); skin(X, y + 0.42 * T, 1.52 - 0.12 * T ** 2, np.tile(hue(0x3e4650), (*X.shape, 1)), paint(0x808080, metal=True, rough=0.5, tint=True)); clock(0.80, y - 0.375, 0.68, 0.145, 0.15); gauge(0.42, y - 0.34, 0.92, 0.07)
    for x, r in ((-0.78, 0.22), (-0.24, 0.30), (0.42, 0.30), (0.98, 0.22)):
        for k in (-1, 1): place(cog(0, 0, 0, r, 40, m if r < 0.25 else brass(0), 0.05, 6, 0.2 * x, m), (x, y + k * 0.36, r + 0.05))
    beam((-0.24, y - 0.45, 0.24), (0.42, y - 0.45, 0.24), 0.045, brass(1), 0.006); pipe([(-0.98, y - 0.30, 0.55), (0.42, y - 0.36, 0.55), (0.42, y - 0.36, 0.86)], 0.022, 1, False); [boulder((1.02 + 0.04 * i, y + 0.10 * (i % 3) - 0.1, 0.90 + 0.03 * (i % 2)), 0.07, i, paint(0x23201d, rough=0.6), 1.0, 0.1, facets=7) for i in range(5)]; ring_grass(p, seed, 90)


def wheel_trolley(seed=5):
    """The wheel for the great clock, on its way. It has right of way."""
    y = 0.08; many([(x, y, 0.27) for x in np.linspace(-1.12, 1.12, 9)], (0.245, 0.78, 0.055), WALNUT, turn=0.4, seed=seed, kind="leather", grain=0.8); [beam((-1.22, y + k * 0.38, 0.22), (1.22, y + k * 0.38, 0.22), 0.07, steel_(), 0.004) for k in (-1, 1)]; [wheel((x, y + k * 0.42, 0.13), 0.13, steel_(), brass(1), (0, 9 * x, 0)) for x in (-0.80, 0.80) for k in (-1, 1)]; place(cog(0, 0, 0, 0.60, 30, brass(1), 0.09, 6, 0.1, steel_()), (-0.36, y + 0.02, 0.36), (-88, 0, 8)); place(cog(0, 0, 0, 0.28, 16, brass(2), 0.07, 5, 0.2, steel_()), (0.68, y - 0.06, 0.36), (-88, 0, 0)); [lathe([(0.055, 0), (0.055, 0.12), (0.03, 0.13)], brass(i), 16, (0.95 + 0.02 * i, y + 0.12 + 0.14 * i - 0.1, 0.30), raw=True) for i in range(2)]; [tube([V((-0.85 + 0.40 * i, y - 0.40, 0.25)), V((-0.72 + 0.40 * i, y, 0.47)), V((-0.60 + 0.40 * i, y + 0.40, 0.25))], [0.013] * 3, paint(0x8d8266), seg=6) for i in range(2)]; beam((1.22, y, 0.25), (1.44, y - 0.18, 0.06), 0.035, steel_(), 0); grass_round(((-0.8, y - 0.4, 0.2), (0.8, y - 0.4, 0.2)), seed)


def wood_box(x, y, z, w, d, h, turn=0, k=0, open_=False):
    m = [walnut(k + i) for i in range(3)]; parts = [box((w - 0.03, d - 0.03, h - (0.10 if open_ else 0.01)), (0, 0, (h - (0.10 if open_ else 0.01)) / 2), paint(0x2a1f16), 0), *[box((w, 0.026, h / 3 - 0.008), (0, s_ * d / 2, (j + 0.5) * h / 3), m[(j + (s_ > 0)) % 3], 0.004) for s_ in (-1, 1) for j in range(3)], *[box((0.026, d, h / 3 - 0.008), (s_ * w / 2, 0, (j + 0.5) * h / 3), m[(j + 1 + (s_ > 0)) % 3], 0.004) for s_ in (-1, 1) for j in range(3)], *[box((0.055, 0.02, h), (s_ * (w / 2 - 0.04), -d / 2 - 0.018, h / 2), m[2], 0.003) for s_ in (-1, 1)], *[ball((s_ * (w / 2 - 0.04), -d / 2 - 0.030, h * t), (0.013, 0.008, 0.013), brass(1)) for s_ in (-1, 1) for t in (0.17, 0.5, 0.83)]]
    if not open_: parts += [box((w + 0.02, d / 3 - 0.006, 0.026), (0, (j - 1) * d / 3, h + 0.012), m[j], 0.004) for j in range(3)]
    return place(flat(parts), (x, y, z), (0, 0, turn))


def parts(seed=1):
    """Parts. The list of what is in them is in the third one."""
    wood_box(-0.30, 0.20, 0, 0.66, 0.50, 0.42, 4, 0, True); wood_box(0.42, 0.16, 0, 0.54, 0.46, 0.36, -7, 1); wood_box(0.40, 0.18, 0.385, 0.42, 0.36, 0.26, 9, 2); [place(cog(0, 0, 0, r, n, brass(i), 0.04, 5, 0.3 * i), (x, y, z), t) for i, (x, y, z, r, n, t) in enumerate(((-0.42, 0.26, 0.42, 0.17, 13, (-24, 10, 20)), (-0.16, 0.22, 0.40, 0.14, 11, (-30, -14, -16)), (-0.30, 0.06, 0.40, 0.11, 10, (-62, 0, 8)), (-0.02, -0.32, 0.05, 0.16, 12, (-84, 0, 0))))]; grass_round(((-0.30, -0.04, 0.36), (0.42, -0.06, 0.3)), seed)


def coils(seed=2):
    """Springs under tension. Please walk past slowly."""
    for i, (x, y, r, h, k) in enumerate(((-0.36, 0.20, 0.26, 0.42, 0), (0.24, 0.24, 0.24, 0.50, 1), (0.50, -0.20, 0.17, 0.30, 2))): turns = round(h / 0.052); q = np.linspace(0, 6.283 * turns, 26 * turns); [lathe([(0, z), (r + 0.05, z), (r + 0.05, z + 0.035), (0, z + 0.035)], walnut(k), 32, (x, y, 0), raw=True) for z in (0.0, h + 0.04)]; tube([V((x + r * 0.86 * math.cos(a), y + r * 0.86 * math.sin(a), 0.055 + (h - 0.04) * a / q[-1])) for a in q], [0.027] * len(q), (paint(0xa0603a, metal=True, rough=0.4), steel_(), brass(1))[k], seg=7, n=1); lathe([(0.06, h + 0.07), (0.05, h + 0.14), (0, h + 0.15)], brass(k), 16, (x, y, 0), raw=True)
    q = np.linspace(0, 6.283 * 4, 100); tube([V((-0.10 + (0.03 + 0.007 * a) * math.cos(a), -0.28 + (0.03 + 0.007 * a) * math.sin(a), 0.035)) for a in q], [(0.032, 0.007)] * 100, paint(0x46586c, metal=True, rough=0.35), seg=6, n=1, side=(0, 0, 1)); grass_round(((-0.36, 0.06, 0.28), (0.24, 0.08, 0.27), (0.5, -0.28, 0.2)), seed)


def faces(seed=3):
    """Dials in straw. All of them are right, twice a day."""
    wood_box(-0.14, 0.18, 0, 0.86, 0.52, 0.34, 3, 1, True); cluster(130, 0.9, 0.5, seed, (0x9a8c5c, 0xaa9c68, 0x857a4c), 0.09, middle=0.10); g = np.random.default_rng(seed); n = 260; blades(np.column_stack([-0.14 + g.uniform(-0.38, 0.38, n), 0.18 + g.uniform(-0.21, 0.21, n), np.arange(n), g.uniform(0.6, 1.3, n), g.integers(3, size=n)]), (0x9a8c5c, 0xaa9c68, 0x857a4c), 0.10, seed=4, base=np.full(n, 0.24)); [place(dial(0.19, 0.0, brass(i)), (-0.38 + 0.24 * i, 0.20, 0.36), (62, 0, 10 * i - 10)) for i in range(3)]; place(dial(0.17, 0.0, brass(1)), (0.52, -0.22, 0.03), (6, 4, -30)); wood_box(0.54, 0.24, 0, 0.32, 0.36, 0.26, -8, 2); grass_round(((-0.14, -0.08, 0.44), (0.5, 0.02, 0.2)), seed)


def boiler(seed=1):
    """The needle has been in the red since the autumn. It is a very well made boiler."""
    y = 0.18; g = paint(0x5d6468, metal=True, rough=0.45); [beam((x, v, 0), (x * 0.9, y + (v - y) * 0.9, 0.16), 0.06, steel_(), 0.004) for x in (-0.22, 0.22) for v in (y - 0.20, y + 0.20)]; lathe([(0, 0.10), (0.20, 0.12), (0.31, 0.22), (0.33, 0.34), (0.33, 0.86), (0.30, 0.98), (0.18, 1.07), (0, 1.09)], g, 48, (0, y, 0), raw=True)
    lathe([(0.335, 0.48), (0.350, 0.49), (0.350, 0.68), (0.335, 0.69)], paint(DANGER, rough=0.7), 48, (0, y, 0), raw=True); [(lathe([(0.332, h), (0.352, h + 0.01), (0.352, h + 0.05), (0.332, h + 0.06)], brass(1), 48, (0, y, 0), raw=True), [ball((0.355 * math.cos(q), y + 0.355 * math.sin(q), h + 0.03), (0.013, 0.013, 0.013), steel_()) for q in np.linspace(0, 6.283, 25)[:-1]]) for h in (0.30, 0.84)]
    gauge(0.0, y - 0.35, 0.585, 0.135, 1); lathe([(0.07, 1.06), (0.06, 1.16), (0.09, 1.18), (0.09, 1.21), (0, 1.22)], brass(), 20, (0, y, 0), raw=True); pipe([(0.30, y, 0.72), (0.54, y, 0.72), (0.54, y, 0.0)], 0.036, 0); pipe([(-0.30, y, 0.40), (-0.52, y, 0.40), (-0.52, y, 0.95)], 0.030, 1); place(tube([V((0.09 * math.cos(q), 0, 0.09 * math.sin(q))) for q in np.linspace(0, 6.283, 21)], [0.014] * 21, paint(DANGER, rough=0.6), seg=7, n=1), (-0.52, y - 0.05, 0.72)); [ball((-0.52 + 0.03 * i, y, 1.02 + 0.09 * i), (0.05 + 0.02 * i,) * 3, paint(0xa9aca8, rough=1.0)) for i in range(3)]
    [box((0.17, 0.05, 0.022), (a, y - 0.52, 0.02), dressed(i), 0.004) for i, a in enumerate((-0.1, 0.1))]; lathe([(0, 0), (0.11, 0), (0.14, 0.17), (0.12, 0.17), (0.10, 0.02)], steel_(), 20, (0.36, -0.28, 0), raw=True); warning(-0.66, -0.10, 0.98, 7, 4); grass_round(((0, y - 0.18, 0.34), (0.54, y - 0.06, 0.1), (0.36, -0.36, 0.14)), seed)


def street_clock(seed=2):
    """For those outside. It agrees with the others."""
    y = 0.16; m = steel_(); [box((w, w * 1.1, h), (0, y, z), dressed(i), 0.016) for i, (w, h, z) in enumerate(((0.80, 0.12, 0.06), (0.62, 0.46, 0.33), (0.72, 0.08, 0.60)))]; box((0.40, 0.02, 0.26), (0, y - 0.345, 0.34), brass(2), 0.008); lathe([(0.17, 0.64), (0.13, 0.72), (0.085, 0.80), (0.075, 1.25), (0.10, 1.30), (0.075, 1.34), (0.12, 1.44)], m, 28, (0, y, 0), wobble=lambda q, k: 1 + 0.03 * math.cos(10 * q), raw=True); box((0.62, 0.46, 0.62), (0, y, 1.74), walnut(1), 0.03); clock(0, y - 0.245, 1.74, 0.245, 0.25); place(dial(0.20, 0.2), (0.32, y, 1.74), (90, 0, 90)); r = lathe([(0.46, 2.04), (0.44, 2.09), (0.24, 2.20), (0.10, 2.36), (0.03, 2.40), (0.012, 2.58), (0, 2.60)], brass(0), 4, raw=True); r.location.y = y; r.rotation_euler.z = math.radians(45); [tube([V((k * 0.09, y, 1.10)), V((k * 0.30, y, 1.14)), V((k * 0.30, y, 1.36)), V((k * 0.16, y, 1.40))], [0.020] * 4, m, seg=7) for k in (-1, 1)]; clipped_ball(-0.46, -0.30, 0.17, 3); clipped_ball(0.46, -0.30, 0.17, 4); grass_round(((0, y - 0.18, 0.44),), seed)
def clipped_ball(x, y, r, seed): g = np.random.default_rng(seed); n = int(26000 * r * r); d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.abs(d[:, 2]) * 1.0; leafy(d * r * g.uniform(0.95, 1.05, (n, 1)) + (x, y, r * 0.55), d, 0.018, BOX_, seed, wild=0.45); ball((x, y, r * 0.55), r * 0.9, paint(0x16240f, rough=1.0))


def armillary(seed=3):
    """Where everything is, or was, at two minutes to four."""
    y, z = 0.16, 1.18; lathe([(0.36, 0), (0.36, 0.09), (0.28, 0.12), (0.20, 0.20), (0.17, 0.50), (0.22, 0.58), (0.30, 0.62), (0.30, 0.68), (0, 0.68)], dressed(1), 8, (0, y, 0), raw=True); lathe([(0.10, 0.68), (0.05, 0.74), (0.04, 0.80)], brass(2), 20, (0, y, 0), raw=True); ring = lambda r, t, k, w=0.030: place(tube([V((r * math.cos(q), r * math.sin(q), 0)) for q in np.linspace(0, 6.283, 65)], [(w, 0.011)] * 65, brass(k), seg=8, n=1, side=(0, 0, 1)), (0, y, z), t); ring(0.44, (90, 0, 0), 1, 0.034); ring(0.42, (0, 0, 0), 0); ring(0.40, (24, 14, 0), 2); ring(0.38, (90, 0, 62), 0); ring(0.36, (-52, 20, 10), 1); beam((-0.27, y, z - 0.40), (0.27, y, z + 0.40), 0.020, steel_(), 0); ball((0, y, z), (0.095,) * 3, brass(1)); [ball((0.26 * math.cos(q), y + 0.26 * math.sin(q), z + h), (r,) * 3, paint(c, rough=0.3)) for q, h, r, c in ((3.6, 0.05, 0.045, 0x4c6a5c), (5.2, -0.08, 0.036, 0x9a6a3c), (0.6, 0.10, 0.030, 0xa9a290))]; [clipped_ball(x, -0.26, 0.15, i + 5) for i, x in enumerate((-0.44, 0.44))]; grass_round(((0, y - 0.1, 0.36),), seed)


def forest_2(): clipped(-0.36, 0.72, (("ball", 1.95, 0.48, 0.46),), 1.42, 321, 0.042); clipped(0.46, 0.44, (("cone", 1.35, 0.36, 0.95),), 0.42, 322); clipped(-0.20, -0.24, (("cube", 0.86, 0.26, 0.26),), 0.58, 323); [clipped_ball(x, y, r, i) for i, (x, y, r) in enumerate(((0.28, -0.42, 0.17), (-0.60, -0.42, 0.14)))]; tufts(240, 324, length=0.06, hexes=CLIPPED)
def forest_3(): clipped(0.30, 0.84, (("cube", 1.30, 0.40, 0.24), ("cube", 1.88, 0.29, 0.22), ("cube", 2.38, 0.18, 0.18)), 1.02, 325, 0.040); clipped(-0.46, 0.42, (("ball", 1.55, 0.36, 0.36),), 1.18, 326); clipped(0.42, -0.24, (("cone", 0.80, 0.27, 0.58),), 0.24, 327); clipped(-0.26, -0.40, (("ball", 0.50, 0.19, 0.19), ("ball", 0.82, 0.12, 0.12)), 0.32, 328); tufts(240, 329, length=0.06, hexes=CLIPPED)


def lost_cog(seed=1): cluster(120, 0.6, 0.8, seed, CLIPPED, 0.06); place(cog(0, 0, 0, 0.13, 12, brass(0), 0.03, 5, 0.1), (-0.05, 0.03, 0.04), (-82, 6, 0)); place(cog(0, 0, 0, 0.07, 9, brass(2), 0.025, 4), (0.13, -0.08, 0.03), (-86, 0, 10))
def lost_spring(seed=2): cluster(120, 0.6, 0.8, seed, CLIPPED, 0.06); q = np.linspace(0, 6.283 * 7, 150); tube([V((-0.17 + 0.0078 * a, 0.02 + 0.05 * math.sin(a), 0.055 + 0.05 * math.cos(a))) for a in q], [0.009] * 150, steel_(), seg=6, n=1)
def lost_key(seed=3): cluster(120, 0.6, 0.8, seed, CLIPPED, 0.06); place(big_key((0, 0, 0), 0.30), (-0.08, 0.08, 0.035), (90, 0, 40))
def flower_bed(seed=4): g = np.random.default_rng(seed); q = np.arange(12) / 12 * 6.283; bloom(0.17 * np.cos(q), 0.24 * np.sin(q), np.full(12, 0.07), (0xb0a68c, 0x9a7a3c), 0.034, 5); bloom(np.zeros(1), np.zeros(1), np.full(1, 0.09), (0x8a5a34,), 0.045, 6); cluster(150, 0.62, 0.86, seed, CLIPPED, 0.06); tube([V((0.26 * math.cos(a), 0.36 * math.sin(a), 0.015)) for a in np.linspace(0, 6.283, 41)], [0.013] * 41, brass(2), seg=6, n=1)
def screws(seed=5): cluster(90, 0.6, 0.8, seed, CLIPPED, 0.05); g = np.random.default_rng(seed); [place([lathe([(0, 0), (0.022, 0), (0.024, 0.014), (0.010, 0.018), (0.009, 0.085), (0, 0.10)], brass(i), 10, raw=True)], (g.normal(0, 0.13), g.normal(0, 0.17), 0.028), (84, 0, g.uniform(0, 360))) for i in range(7)]


def brick_edge(i, x, y, turn, g, p): place(box((0.135, 0.24, 0.17 if i % 8 else 0.25), (0, 0, 0), paint(BRICKS[i % 4] if i % 8 else PALE[1], kind="ashlar", grain=0.3), 0.012), (x, y, 0.07), (0, 0, turn))  # counted
GARDEN = (0x3b3024, 0x4e4030, 0x62523c)
TOWN_ROCK = (0x666b6e, 0x74797b, 0x595e62, 0x7f8382)
LIME = dict(greens=(0x2e4a24, 0x4c7036, 0x769452), bark=0x5d4c38, ground=(*GARDEN[:2], *CLIPPED[:2]))
GROUNDS = {"plain": lawn_, "road": setts, "water": canal, "ford": level_ford, "marsh": reservoir, "forest": swept_wood, "hill": green_rise}
THINGS = {**set_of_houses(Workshop, ClockTower), **set_of_houses(CuckooHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"),
          "rocks-2x1": engine, "rocks-2x2": lambda: crags(2, 2, 1.6, 305, TOWN_ROCK, ((-0.1, 0.3, 1.0), (0.5, 0.0, 0.7)), CLIPPED, rock=tor), "rocks-2x2b": tin_knight, "rocks-3x2": lambda: crags(3, 2, 1.7, 306, TOWN_ROCK, ((0.35, 0.3, 1.0), (-0.45, 0.2, 0.75)), CLIPPED, rock=tor), "rocks-3x2b": great_clock, "rocks-3x3": lambda: crags(3, 3, 2.1, 307, TOWN_ROCK, ((-0.1, 0.35, 1.0), (0.6, 0.05, 0.62), (-0.6, -0.25, 0.55)), CLIPPED, rock=tor), "rocks-3x3b": bell_yard,
          **trees_of("great-tree", 2, 2, seed=104, **LIME), **trees_of("great-tree", 3, 3, seed=109, **LIME), **hills(301, brick_edge, 0.155, turf=(0x7f8c50, 0x99a263, 0xb0b47a, 0xbdbe8a), soil_=GARDEN[:2], stone=TOWN_ROCK[:3], rock=tor), "crates-2x1": wheel_trolley, "forest": forest, "forest-2": forest_2, "forest-3": forest_3,
          "rocks": lambda: rocks_group(TOWN_ROCK, 6, rock=tor), "rocks-2": street_clock, "rocks-3": armillary, "crates": parts, "crates-2": coils, "crates-3": faces, "powder": boiler, "crops": beans, "crops-front": lambda: beans(True), "rubble": lambda: rubble(0x8d5a40, 0x5b3d28, SLATES),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, GARDEN, WALNUT)) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lambda n: wall(n, (BRICKS, PALE, (0x7a5240, 0x855c48, 0x6f4a39)))), ("low-wall", pipe_wall), ("hedge", lambda n: hedge(n, BOX_, (0xaaa68c, 0.012)))) for n in range(16)},
          "detail-1": lost_cog, "detail-2": lost_spring, "detail-3": lost_key, "detail-4": flower_bed, "detail-5": screws, "detail-6": lambda: pebbles(TOWN_ROCK, 6), "detail-7": lambda: flowers((0xb8b19a, 0xa8925a), 7), "detail-8": lambda: puddle((0x2c3a3c, 0x7a8a8a), GARDEN, 8)}
