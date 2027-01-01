"""The land of the tidefolk: wet sand and tide pools, driftwood houses with roofs of shell and upturned boats, kelp that still stands as if under water, coral."""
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
from big import crags, plot, broad_hill, hills, trees_of, ring_grass
from land_dwarves import grown, colour, tone
from land_hive import scales, pellets
from land_gnawers import litter, patch_rag

MARRAM = (0x565d42, 0x69704c, 0x7f845c)  # their grass
SAND, REEF, BLEACHED = (0x564d39, 0x655b43, 0x4a4331), (0x6c675b, 0x777163, 0x605c52, 0x807868), (0x6f6a5e, 0x7c7668, 0x625d52, 0x888070, 0x6a6353)
PEARL, KELP, CORAL = (0x767a78, 0x838583, 0x6b7472, 0x807a74, 0x747e80), (0x33361b, 0x464a24, 0x5b5e2f), (0x6e3a30, 0x7b4537, 0x5f322b)
def silver(): return [paint(h, kind="leather", grain=0.85) for h in BLEACHED]
def rope(): return paint(0x6f6450, kind="leather", grain=0.6)


# ---------------------------------------------------------------- ground

def beach():
    """Sand the tide has just left: ripples, a line of weed, and shells."""
    r = ripples(401)[0]; far = waves(402, 1.0); line = np.exp(-(waves(403, 1.1, 2.8) / 0.10) ** 2) * np.clip(0.6 + 0.6 * waves(404, 0.3), 0, 1); h = 0.016 * r + 0.012 * far; C = colour(SAND[0], SAND[1], 0.5 + 0.22 * r + 0.25 * waves(405, 0.6)); C = blend(C, hue(0x3b3526), 0.42 * np.clip(-far, 0, 1)); land(h, C, tint_paint(0.75)); lawn(9000, 406, (0x2d3018, 0x3c4020, 0x4a4a28), np.clip(line * 1.2 - 0.15, 0, 1), 0.075, height=h, thick=0.010, lean=0.5); flats(330, 407, 0.013, (0x8d8672, 0x7a6a5e, 0x8a7f78, 0x6e7274), None, 0.022, 9, 0, 0.10); stones(260, 408, 0.010, REEF, height=h); lawn(2600, 409, MARRAM, grown(410, 0.6, 0.8, 0.9), 0.12, height=h)


def driftwood_way():
    """Trunks and planks the sea gave back, laid side by side on the sand."""
    at, edge = slabs(40, 1.5, 411); round_ = np.clip(edge / 0.040, 0, 1); round_ = np.sqrt(1 - (1 - round_) ** 2); r = np.random.default_rng(412); wood = np.array([hue(h) for h in (0x6c675b, 0x77705f, 0x615c50, 0x716957)])[r.integers(4, size=at.max() + 1)[at]]; grain = waves(413, 0.045); grain = np.repeat(grain[:, ::10], 10, 1)[:, :GRID]; C = np.clip(wood * (1 + 0.055 * grain + 0.05 * waves(414, 0.6))[..., None], 0, 1); C = blend(colour(SAND[0], SAND[1], 0.5 + 0.3 * waves(415, 0.4)), C, np.clip(edge / 0.006 - 0.4, 0, 1)); sand = np.clip(1.3 * waves(416, 0.6) - 1.1, 0, 1); land(0.034 * round_ * (1 - 0.6 * sand), blend(C, colour(SAND[0], SAND[1], 0.6 + 0.3 * waves(417, 0.3)), 0.9 * sand), tint_paint(0.9)); stones(160, 418, 0.008, REEF, height=0.034 * round_)


def sea(): water((0x0d2231, 0x173648), 0x47747f, 0.60)
def tide_pools():
    """A shelf of rock with the sea in its hollows: weed, mussels and small things that hold on."""
    w = waves(421, 0.60, 1.3); rock = np.clip(0.5 + 1.9 * w + 0.35 * waves(422, 0.15), 0, 1); h = 0.050 * (rock - 0.45) + 0.006 * waves(423, 0.12); C = colour(0x4f4c42, 0x625e51, 0.5 + 0.4 * waves(424, 0.3)); C = blend(C, hue(0x3b4128), 0.55 * np.clip(1.4 * waves(425, 0.35) - 0.6, 0, 1)); C = blend(C, hue(0x2c5158), 0.62 * np.clip(1.25 - 2 * rock, 0, 1)); land(h, C, tint_paint(0.55)); _, crest = ripples(53); land(-0.004 + 0.002 * crest, blend(colour(0x0f2a32, 0x1d434b, 0.5 + 0.3 * waves(426, 0.5)), hue(0x6f918f), 0.4 * crest ** 1.5), liquid())
    stones(620, 427, 0.018, (0x24272c, 0x2f3238, 0x6d675a), np.clip(4 * rock * (1 - rock), 0, 1), height=h); flats(200, 428, 0.020, (0x6e3f34, 0x7a5540, 0x5a4a58), np.clip(4 * rock * (1 - rock), 0, 1), 0.03, 11, 0, 0.32); stones(120, 429, 0.045, REEF, height=h, sink=0.4)


def kelp_flat():
    marsh((0x3b372a, 0x4e4836), (0x203a40, 0x324f52), KELP, KELP, 5000); g = np.clip(0.9 * waves(61, 0.75) + 0.45, 0, 1); S = scatter(1500, 431, g); n = S[:, 2].astype(int); r = np.random.default_rng(432); a, l, b = r.uniform(0, 6.283, 1500)[n], r.uniform(0.16, 0.42, 1500)[n], r.normal(0, 1.0, 1500)[n]; t = np.linspace(0, 1, 9)[None]; q = a[:, None] + b[:, None] * t * 1.4; X = (S[:, 0] / MANY - 0.5)[:, None] * MANY * TILE + np.cumsum(np.cos(q), 1) * l[:, None] / 9; Y = (S[:, 1] / MANY - 0.5)[:, None] * MANY * DEPTH + np.cumsum(np.sin(q), 1) * l[:, None] / 9; Z = 0.055 + 0.02 * np.sin(7 * t + b[:, None]) + 0.0002 * (n[:, None] % 90)
    ribbon_mesh(np.stack([X, Y, 0 * X + Z], -1), 0.019 * (0.35 + np.sin(math.pi * np.clip(t * 0.9 + 0.08, 0, 1))), np.array([hue(h) for h in KELP])[n % 3])


def wrack(): forest_floor((0x4a432f, 0x5b533b), (0x4a5236, 0x59613f, 0x6c734c), (0x3a3b1e, 0x4c4a28, 0x6a6250, 0x5c4a3a), 9000, 22000); flats(260, 435, 0.014, (0x8d8672, 0x7a6a5e, 0x6e7274), None, 0.05, 9, 0, 0.10)
def dunes(): highland((0x5d5540, 0x6c634a), MARRAM, REEF[:3])


def ribbon_mesh(L, half, shade, up=(0, 0, 1)):
    """Flat ribbons along the lines L (count, points, 3); `half` is half their width, `shade` a colour each."""
    d = np.gradient(L, axis=1); s = np.cross(d, np.array(up, float)); s /= np.maximum(np.linalg.norm(s, axis=-1, keepdims=True), 1e-6); w = np.broadcast_to(half, L.shape[:2])[..., None]; V_ = np.stack([L - s * w, L + s * w], 2); n, m = L.shape[:2]; i = np.arange(n)[:, None] * m * 2 + np.arange(m - 1)[None] * 2; F = np.stack([i, i + 1, i + 3, i + 2], -1).reshape(-1, 4); t = np.linspace(0.75, 1.2, m)[None, :, None, None]; C = np.broadcast_to(shade[:, None, None] * t, V_.shape); return solid(V_.reshape(-1, 3), F, tint_paint(0.5), tint=np.clip(C, 0, 1).reshape(-1, 3))


# ---------------------------------------------------------------- from the sea

def scallop(at, r, turn=(0, 0, 0), k=0):
    """A fan shell with its ribs."""
    n, m = 9, 33; t, q = np.meshgrid(np.linspace(0.0, 1, n), np.linspace(-1.25, 1.25, m), indexing="ij"); R = r * t * (1 + 0.035 * np.cos(q * 20) * t); X, Z = np.sin(q) * R, np.cos(q) * R; Y = -r * 0.34 * np.sin(math.pi * np.clip(t * 0.62 + 0.08, 0, 1)) - 0.020 * r * np.cos(q * 20) * t; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); C = hue(PEARL[k % 5]) * (0.86 + 0.18 * (np.cos(q * 20) > 0) - 0.16 * (np.sin(t * 17) > 0.75))[..., None]; return place([solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i, i + 1, i + m + 1, i + m], 1), tint_paint(0.4), tint=np.clip(C, 0, 1).reshape(-1, 3)), box((r * 0.42, r * 0.10, r * 0.16), (0, -r * 0.05, r * 0.02), paint(PEARL[k % 5]), 0.004)], at, turn)


def shelled(line, w, side, seed, wide=1.0, chalk=(0x3a3126, 0x6b604d, 0x918770), every=0.42):
    """What a snail leaves: a tube along `line`, as thick as `w` says, with sharp ribs of chalk, fine bands of growth between them, and the stains of a hundred tides."""
    L, w = np.array([tuple(p) for p in line], float), np.asarray(w, float); r = np.random.default_rng(seed); at = np.linspace(0, len(L) - 1, max(260, 4 * len(L))); L, w = np.stack([np.interp(at, np.arange(len(L)), L[:, i]) for i in range(3)], 1), np.interp(at, np.arange(len(w)), w); d = np.linalg.norm(np.diff(L, axis=0), axis=1); phase = np.append(0, np.cumsum(d / np.maximum(0.5 * (w[1:] + w[:-1]) * every, 1e-4)))[:, None]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.array(side, float) - (T @ np.array(side, float))[:, None] * T; N /= np.linalg.norm(N, axis=1, keepdims=True); B = np.cross(T, N); m = 72; q = np.linspace(0, 6.283, m, endpoint=False)[None]
    a, b, c = r.uniform(0, 6.283, 3); bent = phase + 0.35 * np.cos(q) ** 2 + 0.06 * np.sin(5 * q + a); rib = np.abs(np.cos(bent * math.pi)) ** 7 * (0.75 + 0.25 * np.sin(1.7 * phase + b)); fine = np.sin(bent * 2 * math.pi * 6); knob = rib * np.exp(-((np.abs(np.angle(np.exp(1j * q))) - 0.85) / 0.17) ** 2); gone = np.clip(np.sin(0.9 * phase + 3 * np.cos(q + c)) + np.sin(2.3 * phase + 2 * q) - 1.2, 0, 1); k = 1 + 0.115 * rib * (1 - 0.8 * gone) + 0.10 * knob + 0.008 * fine + 0.02 * np.sin(3 * q + phase); P = L[:, None] + w[:, None, None] * k[..., None] * (np.cos(q)[..., None] * N[:, None] * wide + np.sin(q)[..., None] * B[:, None])
    stain = np.clip(0.5 + 0.35 * np.sin(0.8 * phase + 2 * q + a) + 0.25 * np.sin(2.1 * phase - 3 * q + b), 0, 1); s_ = np.clip(0.30 + 0.62 * rib + 0.10 * fine + 0.18 * (stain - 0.5) + r.normal(0, 0.035, rib.shape) + 0.25 * gone, 0, 1)[..., None]; C = np.where(s_ < 0.5, hue(chalk[0]) + (hue(chalk[1]) - hue(chalk[0])) * 2 * s_, hue(chalk[1]) + (hue(chalk[2]) - hue(chalk[1])) * (2 * s_ - 1)); C = blend(C, hue(0x3b4129), 0.55 * np.clip(stain * 1.6 - 0.9, 0, 1) * (1 - rib)); n = len(L); i = (np.arange(n - 1)[:, None] * m + np.arange(m)).ravel(); j = (np.arange(n - 1)[:, None] * m + (np.arange(m) + 1) % m).ravel(); return solid(P.reshape(-1, 3), np.stack([i, i + m, j + m, j], 1), tint_paint(0.85), tint=np.clip(C, 0.003, 1).reshape(-1, 3))


def solid_tint(o, dark, pale, r):
    """Colours a turned part from its hollow to its rim."""
    k = np.array([min(1, math.hypot(*v.co[:2]) / r) ** 6 for v in o.data.vertices])[:, None]; C = hue(dark) + (hue(pale) - hue(dark)) * k; o.data.attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.column_stack([C, np.ones(len(C))]).ravel().astype(np.float32))


def whorl(at, r, high, turns=4.0, turn=(0, 0, 0), seed=0):
    """A shell wound like a staircase, widest at its foot."""
    n = round(turns * 22); t = np.linspace(0, 1, n); q = t * turns * 2 * math.pi + seed; k = (1 - t) ** 1.0; R = r * 0.60 * k; w = r * 0.42 * k + r * 0.02; z = high * (1 - (1 - t) ** 1.15) * 0.92 + r * 0.30; return place([shelled([(math.cos(a) * b, math.sin(a) * b, c) for a, b, c in zip(q, R, z)], w, (0, 0, 1), int(10 * seed) + 3)], at, turn)


def coral(x, y, high, seed, hexes=CORAL, spread=0.62, thick=None, z=0.0, depth=4):
    """Branches that fork and fork again, all of one height at last."""
    rnd = random.Random(seed); m = paint(hexes[seed % len(hexes)], kind="skin", rough=0.85); r0 = thick or high * 0.040; tips = []
    def grow(a, d, l, r, left):
        b = a + d * l; tube([a, a.lerp(b, 0.5) + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * l * 0.07, b], [r, r * 0.86, r * 0.78], m, seg=10, n=3)
        if left == 0: tips.append((tuple(b), r * 1.05)); return
        for i in range(2 if left < depth else 3): e = (d + V((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.1, 0.35))) * spread).normalized(); e.z = max(e.z, 0.25); grow(b, e.normalized(), l * rnd.uniform(0.70, 0.92), r * 0.74, left - 1)
    grow(V((x, y, z - 0.03)), V((0, 0, 1)), high * 0.27, r0, depth); pale = hue(0x9a8474); P = np.array([p for p, _ in tips]); pellets(P, tips[0][1] * 1.02, (0x7d6455, 0x6f574a), seed, 1.0)


def kelp(x, y, high, seed, hexes=KELP):
    """Weed that has never been told it left the water: stems that stand and sway, held up by their own bladders."""
    rnd = np.random.default_rng(seed); m = paint(0x55512a, rough=0.5); L, w, c = [], [], []; balls = []; many = 3
    for j in range(many):
        a, b, top = rnd.uniform(0, 6.283), rnd.uniform(0.03, 0.09), high * rnd.uniform(0.82, 1.0); at = lambda t: np.array((x + (j - 1) * 0.05 + b * math.sin(5.5 * t + a) * (0.3 + t) + (j - 1) * 0.10 * t, y + 0.04 * math.cos(4 * t + a), top * t)); tube([V(at(t)) for t in np.linspace(-0.01, 1, 12)], [0.022 * (1 - 0.6 * t) for t in np.linspace(0, 1, 12)], m, seg=8, n=3); n = round(top / 0.105)
        for i in range(2, n):
            t = i / n; q = 2.4 * i + a; p = at(t); l = high * 0.17 * (1.15 - 0.6 * abs(t - 0.45)) * rnd.uniform(0.8, 1.2); d = np.array((math.cos(q), 0.8 * math.sin(q), 0)); u = np.linspace(0, 1, 11)[:, None]; L.append(p + d * l * u * (0.95 - 0.25 * u) + np.array((0, 0, 1.0)) * l * (0.85 * u - 0.25 * u ** 2) + np.array((-d[1], d[0], 0)) * 0.05 * l * np.sin(7 * u + i)); w.append(l * 0.115 * np.sin(math.pi * np.clip(u[:, 0] * 0.94 + 0.04, 0, 1)) ** 0.7 * (1 + 0.14 * np.sin(19 * u[:, 0] + i))); c.append(hue(hexes[rnd.integers(3)]) * rnd.uniform(0.85, 1.2)); balls.append(p + d * l * 0.04)
    ribbon_mesh(np.array(L), np.array(w), np.array(c), (0.15, -0.55, 0.8)); pellets(np.array(balls), 0.021, (0x6a662f, 0x77713a), seed, 1.0); [tube([V((x, y, 0.03)), V((x + math.cos(q) * 0.09, y + math.sin(q) * 0.09, 0.03)), V((x + math.cos(q) * 0.17, y + math.sin(q) * 0.17, -0.01))], [0.020, 0.014, 0.006], m, seg=6) for q in np.linspace(0, 6.283, 7)[:-1]]


def float_(x, y, z, r=0.05, k=0): ball((x, y, z), (r, r, r * 0.92), paint((0x5b7a72, 0x7c4a38, 0x7d7050)[k % 3], rough=0.25)); lathe([(r * 0.3, 0), (r * 0.22, r * 0.25), (0, r * 0.25)], rope(), 12, (x, y, z + r * 0.85), raw=True)


# ---------------------------------------------------------------- how they build

class DriftHouse(Timbered):
    """Silver driftwood set upright on a foot of reef stone, scallops for shutters, and a roof of shells laid like tiles."""
    wreck = BLEACHED, (0.13, 0.50, 0.032), "leather"
    door_at, panes = (0, 0, 0), ((-1, 1), (0,))
    stone, wood = REEF, 0x5d574b; FLOOR, UPPER = (0x6b6454, 0x776f5d, 0x605a4c), (0x7a7363, 0x6e6859, 0x857d6b); edge = (0x3a3730, 0x464239)

    def setup(s): super().setup(); s.woods, s.wall = BLEACHED[:3], paint(0x4c4a42, kind="leather", grain=0.8)

    def front(s, f, z, high, cut):
        rnd = np.random.default_rng(s.seed + f); foot = min(0.20, high - 0.12) if f == 0 else 0.0
        for a, b in s.runs(f, 0.27):
            if f == 0: stonework(REEF, s.seed + int(9 * a), a, b, s.front_y - 0.012, -0.02, z + foot, WALL + 0.045, 0.10)
            box((b - a, WALL - 0.05, high), ((a + b) / 2, s.front_y + 0.02, z + high / 2), paint(0x24221d), 0); n = max(2, round((b - a) / 0.105)); u = a + (np.arange(n) + 0.5) / n * (b - a); w = (b - a) / n; [tube([V((x, s.front_y - 0.010, z + foot - 0.02)), V((x + rnd.normal(0, 0.006), s.front_y - 0.022, z + (foot + high) / 2)), V((x, s.front_y - 0.010, z + high))], [w * rnd.uniform(0.50, 0.60), w * rnd.uniform(0.48, 0.56), w * 0.53], silver_[int(rnd.integers(5))], seg=12, n=3) for silver_ in (silver(),) for x in u]
        if f: wooden([(0, s.y0 + 0.012, z - 0.01)], (2 * s.x1 + 0.03, 0.09, 0.085), s.woods); tube([V((x, s.y0 - 0.045, z - 0.012 + 0.010 * (i % 2))) for i, x in enumerate(np.linspace(s.x0, s.x1, 30 * s.W))], [0.018] * (30 * s.W), rope(), seg=8, n=1)
        if cut: return
        for i, x in enumerate(s.bays(f)): s.shell_window(x, z + 0.66, (3 * i + 2 * f + s.W) % 4 == 0, i + f)
        if f == 0:
            s.doorway(z)

    def shell_window(s, x, z, lit, k, y=None):
        y = s.y0 if y is None else y; place([lathe([(0, 0), (0.135, 0.0)], paint(0x8a6a34, glow=0.45) if lit else paint(0x161c1f, rough=0.3), 30, raw=True), lathe([(0.130, -0.02), (0.130, 0.035), (0.165, 0.045), (0.180, 0.03), (0.182, -0.02)], paint(REEF[1], kind="ashlar"), 30, raw=True)], (x, y - 0.045, z), (90, 0, 0)); beam((x, y - 0.052, z - 0.13), (x, y - 0.052, z + 0.13), 0.014, s.beam, 0); beam((x - 0.13, y - 0.052, z), (x + 0.13, y - 0.052, z), 0.014, s.beam, 0); [scallop((x + e * 0.215, y - 0.045, z - 0.06), 0.125, (0, 0, 0), k + (e > 0)) for e in (-1, 1)]

    def doorway(s, z):
        x, y = s.door, s.y0; box((0.50, 0.03, 0.98), (x, y + 0.05, z + 0.49), paint(0x171a1b), 0); wooden([(x + (i - 1.5) * 0.118, y + 0.020, z + 0.47) for i in range(4)], (0.112, 0.035, 0.94), (0x4e6a68, 0x587472, 0x456060), turn=0.4, seed=2); wooden([(x, y - 0.004, z + h) for h in (0.22, 0.72)], (0.46, 0.022, 0.055), BLEACHED, seed=3); [tube([V((x + k * 0.36, y - 0.02, -0.02)), V((x + k * 0.33, y - 0.03, z + 0.55)), V((x + k * 0.20, y - 0.03, z + 0.98)), V((x - k * 0.02, y - 0.035, z + 1.09))], [0.050, 0.042, 0.034, 0.018], paint(0x8a8472, kind="bone", rough=0.8), seg=14) for k in (-1, 1)]; ball((x + 0.17, y - 0.006, z + 0.48), 0.024, paint(PEARL[1], rough=0.2)); s.step()  # the door stands under the jaw of a whale

    def step(s): ball((s.door, s.y0 - 0.03, 0.0), (0.34, 0.11, 0.055), paint(REEF[1], kind="ashlar"))

    def sides(s, z, f):
        m = silver(); rnd = random.Random(s.seed)
        for k in (-1, 1): box((WALL - 0.05, s.y1 - s.y0 - 0.12, LOW - 0.01), (k * (s.x1 - WALL / 2), (s.y0 + s.y1) / 2, z + LOW / 2), s.wall, 0); n = round((s.y1 - s.y0) / 0.15); [tube([V((k * (s.x1 - WALL + 0.02), s.y0 + (i + 0.5) / n * (s.y1 - s.y0), z - 0.02)), V((k * (s.x1 - WALL + 0.02), s.y0 + (i + 0.5) / n * (s.y1 - s.y0), z + LOW))], [0.075, 0.075], rnd.choice(m), seg=10, n=1) for i in range(n)]

    def back(s, z, f):
        m = [paint(h, kind="leather", grain=0.85) for h in (0x857e6d, 0x918977, 0x787263)]; y = s.y1 - WALL; box((2 * s.x1, WALL - 0.02, BACK_LOW), (0, s.back_y + 0.01, z + BACK_LOW / 2), paint(0x24221d), 0); n = round(2 * s.x1 / 0.12); [tube([V((s.x0 + (i + 0.5) * 2 * s.x1 / n, y, z - 0.01)), V((s.x0 + (i + 0.5) * 2 * s.x1 / n, y, z + BACK_LOW))], [s.x1 / n * 1.04] * 2, m[(i * 7) % 3], seg=12, n=1) for i in range(n)]; [window(x, z + 0.50, 0.26, 0.30, s.beam, y - 0.03, day=True) for x in s.bays(f, True)]

    def inside(s, z, f):
        y, wood = s.y1 - WALL, BLEACHED
        for i, x in enumerate(s.tiles):
            what = ("basin", "table", "nets")[(i + s.W - 1) % 3] if f == 0 else ("bed", "nets", "bed")[i % 3]
            if what == "basin": lathe([(0.24, 0), (0.29, 0.10), (0.32, 0.23), (0.28, 0.25), (0.25, 0.20), (0, 0.20)], paint(REEF[0], kind="ashlar"), 36, (x - 0.05, y - 0.34, z), raw=True); ball((x - 0.05, y - 0.34, z + 0.215), (0.26, 0.26, 0.008), paint(0x2a5660, rough=0.15)); coral(x - 0.16, y - 0.28, 0.24, 3, z=z + 0.20, depth=3); [pellets([(x + 0.08, y - 0.44, z + 0.225)], 0.035, (0x7a5540,), 1, 0.5)]; float_(x + 0.46, y - 0.14, z + 0.06, 0.06, 0); float_(x + 0.58, y - 0.24, z + 0.05, 0.05, 1)
            elif what == "table": table(x + 0.02, y - 0.24, z, wood); bench(x + 0.02, y - 0.58, z, wood, 0.5); scallop((x + 0.12, y - 0.26, z + 0.31), 0.09, (-85, 0, 20), 1); jar_(x + 0.58, y - 0.18, 0.10, z)
            elif what == "nets": [jar_(x + a, y - b, c, z) for a, b, c in ((-0.40, 0.18, 0.12), (-0.14, 0.16, 0.10))]; net_heap(x + 0.26, y - 0.24, z, 0.26, i); float_(x + 0.10, y - 0.34, z + 0.05, 0.05, i)
            else:  # they sleep in a clam
                [lathe([(0, 0.02), (0.30, 0.04), (0.40, 0.13), (0.415, 0.16), (0.37, 0.14), (0, 0.10)], paint(PEARL[3], rough=0.4), 44, (x, y - 0.38, z), wobble=lambda q, k: 1 + 0.05 * math.cos(9 * q) * k, raw=True), scallop((x, y - 0.06, z + 0.08), 0.42, (8, 0, 0), i + 1)]; ball((x, y - 0.38, z + 0.11), (0.33, 0.31, 0.07), paint((0x5d6a48, 0x4f6462)[i % 2])); ball((x, y - 0.20, z + 0.17), (0.17, 0.08, 0.05), paint(0x8a8470))
        s.rugs(z, f); s.way(z, f)
        for k, side in s.along(f): jar_(side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05, 0.095, z)

    def floor(s, z, f):
        """The tide comes in twice a day and sweeps."""
        if f: return s.boards(z, f)
        def draw(X, Y): g = np.random.default_rng(s.seed); v = Y / STRETCH; k = np.sin(26 * v + 2.2 * np.sin(1.9 * X + s.seed) + 1.1 * np.sin(4.3 * X)); C = blend(np.broadcast_to(hue(0x6c6047), (*X.shape, 3)), hue(0x867a5c), 0.5 + 0.32 * k + 0.18 * np.sin(1.3 * X + Y) + g.normal(0, 0.07, X.shape)); return blend(C, hue(0x575442), 0.55 * np.clip(np.sin(1.1 * X + s.seed) * np.sin(0.9 * Y) - 0.3, 0, 1)), 0.008 * k
        s.paved(z, f, draw, 0.014, grain=0.25)

    def rugs(s, z, f):
        """A picture of the great whorl, in shells. It is never finished."""
        if f: return s.blanket(z, f, (0x466060, 0x858268, 0x5a4a44))
        r = 0.30 + 0.06 * min(s.W, 2) + 0.05 * s.H; n = 330; t = np.sqrt(np.linspace(0.015, 1, n)); q = 15.5 * t; g = np.random.default_rng(s.seed); far = r * t; many(np.column_stack([s.tiles[-1] * 0.45 + far * np.cos(q) + g.normal(0, 0.007, n), (s.y0 + s.y1) / 2 - 0.25 + (far * np.sin(q) + g.normal(0, 0.007, n)) * STRETCH, np.full(n, z + 0.012)]), np.column_stack([g.uniform(0.030, 0.046, n), g.uniform(0.045, 0.070, n), np.full(n, 0.022)]), (0xa39a86, 0x8f7a6c, 0x5d7f7c, 0xb0a792), turn=40, seed=s.seed, bevel=0.008)

    def chimneys(s): return ()
    def boats(s):
        """Whose keels lie side by side over the rooms: the middle of each, half its width, and how high it is."""
        return [(0.0, s.x1 + 0.05, 0.74)] if s.W < 3 else [(s.x0 + TILE - 0.02, TILE + 0.02, 0.76), (s.x1 - TILE / 2 + 0.03, TILE / 2 + 0.02, 0.50)]

    def core(s, z):
        for x, half, high in s.boats(): w, H_ = half * 0.92, bow(np.linspace(0, 1, 24)); y = s.y0 + 0.06 + np.linspace(0, 1, 24) * (s.y1 - s.y0 - 0.12); mesh([(x + k * w * b, v, h) for k, h in ((-1, 0.0), (-1, z), (1, z), (1, 0.0)) for b, v in zip(H_, y)], [(j * 24 + i, j * 24 + i + 1, (j + 1) * 24 + i + 1, (j + 1) * 24 + i) for j in range(3) for i in range(23)], paint(0x1d1a16), smooth=False)
    def roof(s, z): [keel_up(x, half, s.y0 - 0.07, s.y1 + 0.04, z, high, s.seed + 5 * i, s.wall) for i, (x, half, high) in enumerate(s.boats())]

    def strew(s, high, seed): super().strew(high, seed); P, T_ = s.lying(high, 26, seed + 5, 22, 0.05, 0.05); P[:, 2] += 0.02; many(P, (0.13, 0.12, 0.030), PEARL[:3], turn=T_, seed=seed, bevel=0.014)


def bow(t): return (0.95 + 0.05 * np.sin(math.pi * np.minimum(1, t / 0.5))) * np.maximum(1 - np.clip((t - 0.42) / 0.58, 0, 1) ** 2.4, 0.0) ** 0.60
def keel_up(x, half, y0, y1, z, high, seed, wall):
    """A ship turned over: its flat stern to the front, its bow at the back. Where planks are gone one sees the ribs; what was under water is still black with tar and grown over."""
    rnd = random.Random(seed); g = np.random.default_rng(seed); n = 72; t = np.linspace(0, 1, n); W_, H_ = np.maximum(half * bow(t), 0.02), high * (0.30 + 0.70 * bow(t)) * (1 - 0.06 * t); Y = y0 + t * (y1 - y0); rows = round(13 * half / 1.45) + 3; at = lambda a, k, f=1.0, e=0.0: np.stack([x + k * (np.cos(a) ** 0.85 * W_ * f + e), Y, z - 0.05 + np.sin(a) ** 0.95 * H_ * f + e * 0.6], -1); q = np.linspace(0, math.pi / 2, 14)
    for k in (-1, 1): G = np.stack([at(a, k, 0.955) for a in q]); skin(G[..., 0], G[..., 1], G[..., 2], np.tile(hue(0x15120e), (*G.shape[:2], 1)))
    ribs = [paint(h, kind="leather", grain=0.85) for h in (0x6a6353, 0x5a5346)]; [tube([V(at(a, k, 0.975)[i]) for a in np.linspace(0, math.pi / 2, 9)], [0.034] * 9, ribs[i % 2], seg=8, n=1) for k in (-1, 1) for i in range(4, n - 5, max(4, round(0.36 / (y1 - y0) * n)))]
    for k in (-1, 1):
        for j in range(rows):
            a0, a1 = (min(1, v / rows) * math.pi / 2 for v in (j, j + 1.14)); A, B_ = at(a0, k, 1.0, 0.020), at(a1, k, 1.0, 0.002); cuts = [0, *sorted(rnd.sample(range(9, n - 12), 1 + (y1 - y0 > 6) + rnd.randint(0, 1))), n - 1]
            for a, b in zip(cuts, cuts[1:]):
                if 2 < j < rows - 2 and a and b < n - 1 and rnd.random() < 0.38: b = a + max(3, (b - a) // 3)  # a plank that broke off
                hexes = (0x2b2823, 0x322d27, 0x3b2f27, 0x26262a) if (j + 0.5) / rows > 0.52 + 0.03 * math.sin(a) else (*BLEACHED, 0x565047); s_ = slice(a, b + 1); c = b - a + 1; jag = np.zeros((c, 3)); jag[-1, 1] = rnd.uniform(-0.05, 0.05); P = np.concatenate([A[s_], B_[s_] + jag]); F = [(i, i + 1, i + c + 1, i + c) for i in range(c - 1)]; mesh([V(p) for p in P], F if k > 0 else [f[::-1] for f in F], paint(hexes[rnd.randrange(len(hexes))], kind="leather", grain=0.85)).modifiers.new("t", "SOLIDIFY").thickness = 0.020
    m = paint(0x4a4234, kind="leather", grain=0.85); keel = at(math.pi / 2, 1); tube([V(p) + V((0, 0, 0.03)) for p in keel[::4]] + [V((x, y1 + 0.02, z + 0.10)), V((x, y1 + 0.03, z - 0.10))], [(0.045, 0.065)] * len(keel[::4]) + [(0.045, 0.05), (0.04, 0.04)], m, seg=10, n=2, side=(1, 0, 0)); [tube([V(p) for p in at(0.0, k, 1.0, 0.022)[::3]], [0.040] * len(keel[::3]), m, seg=8, n=1) for k in (-1, 1)]
    h = np.linspace(0, 0.97, 7); lap = [(np.arcsin(np.clip((a + b) / 2, 0, 1) ** (1 / 0.95)), (a + b) / 2) for a, b in zip(h, h[1:])]; wooden([(x, y0 + 0.03 - 0.008 * (i % 2), z - 0.05 + v * H_[0]) for i, (a, v) in enumerate(lap)], [(2 * W_[0] * math.cos(a) ** 0.85 - 0.02, 0.05, H_[0] / 6.4) for a, _ in lap], (0x5f584a, 0x6a6353, 0x524c40), turn=0.6, seed=seed); edge = np.stack([[x + k * math.cos(a) ** 0.85 * W_[0], y0 - 0.005, z - 0.05 + math.sin(a) ** 0.95 * H_[0]] for k, Q in ((-1, q), (1, q[::-1])) for a in Q]); tube([V(p) for p in edge], [0.040] * len(edge), m, seg=8, n=1)
    beam((x, y0 - 0.035, z - 0.02), (x, y0 - 0.055, z + high * 0.62), 0.05, m); box((0.15 + 0.10 * half, 0.030, high * 0.50), (x + 0.10 + 0.05 * half, y0 - 0.05, z + high * 0.46), ribs[1], 0.008); wooden([(x + 0.08, y0 - 0.070, z + high * v) for v in (0.30, 0.60)], (0.24 + 0.08 * half, 0.012, 0.035), (0x2a2420,), seed=1)  # the rudder still hangs there
    c = int(330 * half * (y1 - y0)); i, a, k = g.integers(2, n - 3, c), g.uniform(0.5, 1.5, c), g.choice((-1, 1), c); P = np.stack([x + k * (np.cos(a) ** 0.85 * W_[i] + 0.015), Y[i], z - 0.03 + np.sin(a) ** 0.95 * H_[i]], 1); ok = np.sin(3.1 * P[:, 1] + seed) + np.sin(4 * a + 2 * k) + g.normal(0, 0.35, c) > 0.75; pellets(P[ok], 0.024, (0x6d6a5e, 0x5c5a50, 0x24272c, 0x7d7a6e), seed, 0.7)
    n_ = int(26 * (y1 - y0)); i, k = g.integers(3, n - 6, n_), g.choice((-1, 1), n_); a0 = g.uniform(0.75, 1.5, n_); u = np.linspace(0, 1, 9)[None]; a = a0[:, None] - u * g.uniform(0.25, 0.6, n_)[:, None]; L = np.stack([x + k[:, None] * (np.cos(a) ** 0.85 * W_[i][:, None] + 0.030), Y[i][:, None] + 0.05 * np.sin(5 * u + i[:, None]) - 0.12 * u, z - 0.02 + np.sin(a) ** 0.95 * H_[i][:, None]], -1); ribbon_mesh(L, 0.020 * (0.4 + np.sin(math.pi * np.clip(u * 0.9 + 0.08, 0, 1))), np.array([hue(v) for v in KELP])[g.integers(3, size=n_)])
    for v in (0.24, 0.55):  # ropes that hold it down when it blows
        i = int(v * n); line = [V(at(a, k, 1.0, 0.045)[i]) + V((0, 0.03 * math.sin(3 * a), 0)) for k, Q in ((-1, q), (1, q[::-1])) for a in Q]; tube(line, [0.017] * len(line), rope(), seg=8, n=1)


def jar_(x, y, r, z=0.0, tip=None): o = lathe([(r * 0.40, 0), (r * 0.80, r * 0.5), (r, r * 1.2), (r * 0.75, r * 1.9), (r * 0.42, r * 2.25), (r * 0.40, r * 2.55), (r * 0.58, r * 2.68), (r * 0.44, r * 2.66), (0, r * 2.3)], paint(0x74553f, kind="ashlar"), 32, raw=True); h = [tube([V((k * r * 0.42, 0, r * 2.45)), V((k * r * 0.95, 0, r * 2.25)), V((k * r * 0.85, 0, r * 1.75))], [r * 0.10] * 3, paint(0x74553f, kind="ashlar"), seg=8) for k in (-1, 1)]; return place([o, *h], (x, y, z)) if tip is None else place([o, *h], (x, y, z + r), (90, 0, tip))
def net_heap(x, y, z, r, seed): g = np.random.default_rng(seed); ball((x, y, z), (r * 0.9, r * 0.8, r * 0.42), paint(0x4a4436)); q = g.uniform(0, 6.283, (260, 1)) + np.linspace(0, 1.4, 7)[None] * g.choice((-1, 1), (260, 1)); d = np.sqrt(g.random((260, 1))) * (1 + 0.2 * np.sin(np.linspace(0, 6, 7)))[None]; d = np.minimum(d, 1.08); strands_object(np.stack([x + np.cos(q) * d * r, y + np.sin(q) * d * r * 0.9, z + 0.015 + r * 0.46 * np.sqrt(np.clip(1.0 - d ** 2, 0, 1)) + 0.008 * np.sin(9 * q)], -1), hair_paint(0x746a52), 0.008)


def hull(at_, long, wide, deep, seed, hexes=BLEACHED, rows=9, upturned=False, sheer=0.12, stern=0.0, thick=0.022):
    """A clinker-built boat along x, keel down, or up. Each plank overlaps the next."""
    n = 40; t = np.linspace(-1, 1, n); w = (1 - np.abs(t) ** 2.6) ** 0.62; w = np.where(t < 0, np.maximum(w, stern * (1 - np.abs(t) ** 14)), w); rnd = random.Random(seed); out = []
    for k in (-1, 1):
        for j in range(rows):
            P = []
            for e, a in enumerate((j / rows, (j + 1.12) / rows)):
                a = min(a, 1.0) * math.pi / 2; y = np.cos(a) ** 0.75 * w * wide; z = -np.sin(a) ** 1.1 * deep * (0.45 + 0.55 * w) + sheer * np.abs(t) ** 2.2 + 0.012 * (e == 0) * 0; P.append(np.stack([t * long / 2 * (1 - 0.06 * math.sin(a)), k * (y + 0.014 * (e == 0)), z], 1))
            V_ = np.concatenate(P); F = [(i, i + 1, i + n + 1, i + n) for i in range(n - 1)]; F = F if k > 0 else [f[::-1] for f in F]; o = mesh([V(p) for p in V_], F, paint(hexes[(j * 2 + (k > 0) + rnd.randrange(2)) % len(hexes)], kind="leather", grain=0.85)); o.modifiers.new("t", "SOLIDIFY").thickness = thick; out.append(o)
    m = paint(hexes[2], kind="leather", grain=0.85); out += [tube([V((x * long / 2, k * b * wide, sheer * abs(x) ** 2.2 + 0.01)) for x, b in zip(t, w)], [0.026] * n, m, seg=8, n=1) for k in (-1, 1)]; out += [tube([V((x * long / 2, 0, -deep * (0.45 + 0.55 * b) + sheer * abs(x) ** 2.2 - 0.02)) for x, b in zip(t, w)], [(0.030, 0.045)] * n, m, seg=8, n=1)]
    bpy.context.view_layer.update(); return place(out, at_, (180, 0, 0) if upturned else (0, 0, 0))


class HullHouse(DriftHouse):
    """When a ship is too old to float, they turn it over and move in."""
    door_at, panes = (0, 1, 1), ((0,), (-1, 1))
    def wings(s): return [Wing("x", (s.y0 + s.y1) / 2, (s.y1 - s.y0) / 2 + 0.05, s.x0 - 0.05, s.x1 + 0.05, RISE)]

    def roof(s, z):
        y0, y1, x0, x1 = s.y0 - 0.05, s.y1 + 0.05, s.x0 - 0.05, s.x1 + 0.05; rows = 15 * s.H; n = 60; m, h = (y0 + y1) / 2, (y1 - y0) / 2; X = np.linspace(x0, x1, n); u = (X - x0) / (x1 - x0) * 2 - 1; end = (1 - np.abs(u) ** 7) ** 0.5; top = lambda v: RISE * (1 - np.abs(v) ** 2.3) ** 0.62; rnd = random.Random(s.seed); hexes = (*BLEACHED, 0x545c5a, 0x5e6764)
        for j in range(rows):
            v0, v1 = j / rows * 2 - 1, (j + 1) / rows * 2 - 1; out_, in_ = (v0, v1 + 0.02) if v0 < 0 else (v1, v0 - 0.02); cuts = [0, *sorted(rnd.sample(range(10, n - 10), s.W - 1)), n - 1]
            for a, b in zip(cuts, cuts[1:]):
                k = slice(a, b + 1); P = np.concatenate([np.stack([X[k], 0 * X[k] + m + v * h * (0.80 + 0.20 * end[k]), z - 0.04 + max(0.0, top(min(1, abs(v)) * (1 if v >= 0 else -1))) * (0.30 + 0.70 * end[k]) + lift], 1) for v, lift in ((out_, 0.030), (in_, 0.004))]); c = b - a + 1; F = [(i, i + 1, i + c + 1, i + c) for i in range(c - 1)]; mesh([V(p) for p in P], F if v0 < 0 else [f[::-1] for f in F], paint(hexes[rnd.randrange(7)], kind="leather", grain=0.85)).modifiers.new("t", "SOLIDIFY").thickness = 0.018
        keel = [V((x, m, z - 0.03 + RISE * (0.30 + 0.70 * e))) for x, e in zip(X, end)]; tube(keel, [(0.045, 0.055)] * n, paint(0x4a463c, kind="leather", grain=0.85), seg=10, n=1); r = np.random.default_rng(s.seed); q = r.integers(0, 3, 200 * s.W); x = r.uniform(x0 + 0.1, x1 - 0.1, len(q)); v = r.uniform(-0.95, 0.95, len(q)); k = np.sin(3 * x + s.seed) + np.sin(4 * v) > 0.5; pellets(np.column_stack([x, m + v * h, z + 0.0 + top(v) * (0.30 + 0.70 * (1 - np.abs((x - x0) / (x1 - x0) * 2 - 1) ** 7) ** 0.5)])[k], 0.026, (0x7d7a6e, 0x6c6a60), s.seed, 0.6); beam((x0 + 0.02, s.y0 - 0.02, z + 0.005), (x1 - 0.02, s.y0 - 0.02, z + 0.005), 0.075, s.beam)
        for i in range(s.W): x = s.tiles[i]; float_(x + 0.42, s.y0 - 0.10, z - 0.10, 0.052, i); beam((x + 0.42, s.y0 - 0.08, z - 0.05), (x + 0.42, s.y0 - 0.06, z + 0.02), 0.010, rope(), 0)


class WhorlTower(DriftHouse):
    """A snail the size of a tower left this. The stone below it is their own work."""
    def front(s, f, z, high, cut):
        foot = -0.02 if f == 0 else z - 0.03
        for a, b in s.runs(f, 0.26): stonework(REEF, s.seed + f + int(9 * a), a, b, s.front_y, foot, z + high - foot, WALL + 0.02, 0.135, 0.27)
        if cut: return
        if f: tube([V((x, s.y0 - 0.020, z - 0.012 + 0.010 * (i % 2))) for i, x in enumerate(np.linspace(s.x0, s.x1, 40))], [0.026] * 40, rope(), seg=8, n=1)
        s.doorway(z) if f == 0 else s.shell_window(0, z + 0.62, f == 1, f, s.y0 + 0.02)
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def roof(s, z):
        m = (s.y0 + s.y1) / 2; box((2 * s.x1 + 0.08, s.y1 - s.y0 + 0.08, 0.08), (0, m, z + 0.0), paint(REEF[2], kind="ashlar"), 0.02); g = np.random.default_rng(s.seed); X, Y = s.x1 + 0.03, (s.y1 - s.y0) / 2 + 0.03; pellets(np.column_stack([g.uniform(-X, X, 900), m + g.uniform(-Y, Y, 900), np.full(900, z + 0.045)]), 0.046, (*REEF, 0x24272c, 0x8d8672), s.seed, 0.6); o = whorl((0, m, z - 0.10), 0.80, 0.95, 4.2, seed=0.8); bpy.context.view_layer.update(); barnacles(o, 200, 4, 0.030, z + 0.5)
        for x in o: x.scale.y = 1.42; x.location.y = m
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); jar_(s.x1 - 0.27, y - 0.17, 0.10, z); net_heap(0.08, y - 0.22, z, 0.17, f)


# ---------------------------------------------------------------- what grows

def forest(): woods(((kelp, -0.44, 0.58, 2.70), (kelp, 0.08, 0.92, 3.05), (kelp, 0.50, 0.42, 2.60), (kelp, -0.12, -0.16, 2.15), (kelp, 0.54, -0.40, 1.60)), 113, (), (), MARRAM)
def forest_2(): woods(((coral, -0.32, 0.55, 2.55, dict(thick=0.085)), (coral, 0.44, 0.80, 2.70, dict(thick=0.090, hexes=(0x7d6a4a, 0x6e5c40))), (coral, 0.40, -0.30, 1.55, dict(thick=0.055))), 114, (), (), MARRAM)
def forest_3(): woods(((kelp, -0.46, 0.80, 2.95), (coral, 0.32, 0.62, 2.40, dict(thick=0.080, hexes=(0x5f4c5e, 0x6b586a))), (kelp, -0.36, -0.12, 2.20), (kelp, 0.58, -0.34, 1.85)), 115, (), (), MARRAM)
def sea_wheat(front=False): wheat(front, (0x37503f, 0x456249, 0x55714f), 0.80, 2900, 39, ears=(0x6f7450, 0x7c8059, 0x5f6644), big=1.25)
def reef_wall(sides): wall(sides, ((0x716b5e, 0x7c7567, 0x655f53, 0x857d6d, 0x6d6a62), (0x837c6c, 0x8d8574, 0x777061), (0x575349, 0x615c50, 0x4d4a42)))


def surf_arm(axis, way, reach):
    """Round stones from the surf with a bleached trunk on top, lashed down, and shells set between."""
    from walls import low_arm
    low_arm(axis, way, reach, REEF); L = (reach or LENGTH[axis] / 2); w = lambda u: 0.022 * math.sin(2 * math.pi * u * way / LENGTH[axis] * 2 + 1); U = np.linspace(0, L - (0.15 if reach else 0), 8); tube([V(along(axis, u * way, w(u), 0.545 + 0.5 * w(u + 0.2))) for u in U], [0.078 + 0.3 * abs(w(u)) for u in U], silver()[1], seg=16, n=3, round_ends=bool(reach))
    for u in np.arange(0.24, L - 0.1, 0.5): line = [V(along(axis, u * way, 0.115 * math.cos(q), 0.545 + 0.105 * math.sin(q))) for q in np.linspace(-0.6, math.pi + 0.6, 12)]; [tube([p + V(along(axis, d, 0, 0)) for p in line], [0.014] * 12, rope(), seg=6, n=1) for d in (-0.022, 0.006)]
    if axis == 0: [scallop((u * way, -0.165, 0.10 + 0.05 * i), 0.13, (-6, 14 * (-1) ** i, 0), i + (way > 0)) for i, u in enumerate(np.arange(0.40, L - 0.15, 0.44))]


def surf_middle(sides):
    from walls import low_middle
    low_middle(sides, REEF); sides and not straight(sides) and not ends(sides) and whorl((0, 0, 0.52), 0.15, 0.20, 3.4, seed=1)


def buckthorn(sides): hedge(sides, (0x39483c, 0x54655a, 0x75857a), (0x8a5a2a, 0.055))


# ---------------------------------------------------------------- what lies about

def barnacles(o, count, seed, r=0.028, high=0.38):
    """Shells that hold on to the foot of a stone."""
    from big import TOWARDS
    P = []
    for x in o: M = x.matrix_world; g = np.random.default_rng(seed + len(P)); v = g.integers(len(x.data.vertices), size=count); P += [tuple(M @ x.data.vertices[i].co) for i in v]
    P = np.array(P); P = P[(P[:, 2] < high) & (P[:, 2] > 0.01)]; pellets(P, r, (0x24272c, 0x2f3238, 0x7d7a6e, 0x3a3a40), seed, 0.9)


def surf_rocks(): rocks_group(REEF[:3], 57, rock=pitted, at=((0.22, 0.20, 0.36, (0.52, 0.42, 0.78)), (-0.36, 0.14, 0.22, (0.40, 0.34, 0.50)), (0.02, -0.26, 0.10, (0.30, 0.20, 0.24)), (0.62, -0.18, 0.08, (0.17, 0.17, 0.20)))); bpy.context.view_layer.update(); o = rocks_in(); barnacles(o, 260, 3); g = np.random.default_rng(4); n = 26; q = g.uniform(3.4, 6.0, n); L = np.stack([np.stack([0.75 * math.cos(a) * (0.55 + 0.45 * t) + 0.05 * np.sin(6 * t + a), 0.05 + 0.55 * math.sin(a) * (0.55 + 0.45 * t), 0.17 * (1 - t) + 0.03], 1) for a in q for t in (np.linspace(0, 1, 9),)]); ribbon_mesh(L, 0.020, np.array([hue(h) for h in KELP])[g.integers(3, size=n)])


def clam(seed=58):
    """A clam that could hold a cow, open a hand's breadth. There is a pearl. Nobody has reached in twice."""
    n, m = 14, 61
    for up in (False, True):
        t, q = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, math.pi, m), indexing="ij"); wave = np.cos(q * 9); R = t ** 0.8 * (1 + 0.075 * wave * t ** 2); X, Y = np.cos(q) * R * 0.70, -np.sin(q) * R * 0.56; Z = 0.34 * (1 - t ** 2.4) * 1.0 + 0.055 * wave * t ** 3; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); g = np.random.default_rng(seed + up); lump = 0.5 + 0.5 * np.sin(23 * q + 9 * t) * np.sin(31 * t - 7 * q); Z = Z + 0.018 * np.sin(t * 40 + 2 * np.sin(3 * q)) * t + 0.022 * lump * t + g.normal(0, 0.004, t.shape); C = np.clip(hue(0x5f5c54) * (0.62 + 0.30 * (0.5 + 0.5 * wave) + 0.22 * np.sin(t * 40 + 2 * np.sin(3 * q)) * t + 0.20 * lump + g.normal(0, 0.05, t.shape))[..., None], 0, 1); C = blend(C, hue(0x35392a), 0.6 * np.clip(1.5 * np.sin(5 * q + 7 * t) * t - 0.4, 0, 1)); o = solid(np.stack([X, Y, Z if up else -Z], -1).reshape(-1, 3), np.stack([i, i + 1, i + m + 1, i + m], 1) if not up else np.stack([i, i + m, i + m + 1, i + 1], 1), tint_paint(0.7), tint=C.reshape(-1, 3)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.035; place(o, (0, 0.42, 0.40), (-34, 0, 0) if up else (4, 0, 0))
    bpy.context.view_layer.update(); barnacles([o for o in bpy.context.scene.objects if o.type == "MESH"], 260, 5, 0.026, 0.95); ball((0, 0.16, 0.35), (0.55, 0.34, 0.08), paint(0x2c2826, kind="skin", rough=0.35)); [tube([V((0.54 * math.cos(q) * (1 + 0.03 * math.sin(9 * q + j)), 0.15 - (0.33 + 0.035 * j) * math.sin(q), 0.39 - 0.035 * j + 0.016 * math.sin(13 * q + j))) for q in np.linspace(0.15, 2.99, 40)], [0.030] * 40, paint((0x443c37, 0x37302d)[j], kind="skin", rough=0.35), seg=8, n=1) for j in (0, 1)]; ball((0.10, -0.04, 0.42), 0.060, paint(0x86847a, rough=0.25)); g = np.random.default_rng(seed); pellets(np.column_stack([g.uniform(-0.65, 0.65, 40), g.uniform(-0.40, -0.1, 40), np.full(40, 0.02)]), 0.034, REEF, 2); coral(-0.62, 0.30, 0.62, 4, depth=3); coral(0.66, 0.36, 0.50, 6, depth=3, hexes=(0x7d6a4a,)); grass_round(((-0.4, 0.1, 0.28), (0.4, 0.1, 0.28), (0, -0.05, 0.3)), seed)


def anchor(seed=59):
    """An anchor from a ship that nobody misses, by now."""
    m = paint(0x4a3d34, metal=True, rough=0.75); parts = [tube([V((0, 0, 0.06)), V((0, 0, 1.25))], [0.062, 0.046], m, seg=16, n=1), tube([V((math.sin(a) * 0.52, 0, 0.52 - 0.50 * math.cos(a))) for a in np.linspace(-1.30, 1.30, 15)], [0.034 + 0.030 * math.cos(a) for a in np.linspace(-1.30, 1.30, 15)], m, seg=14, n=2), tube([V((-0.36, 0, 1.10)), V((0.36, 0, 1.10))], [0.036, 0.036], m, seg=12, n=1), tube([V((0.085 * math.sin(q), 0, 1.33 + 0.085 * math.cos(q))) for q in np.linspace(0, 6.283, 22)], [0.020] * 22, m, seg=8, n=1)] + [place(plate([(-0.09, -0.06), (0.0, 0.17), (0.09, -0.06)], 0.05, m, 0.01), (k * 0.50, 0, 0.40), (0, -k * 28, 0)) for k in (-1, 1)] + [ball((k * 0.36, 0, 1.10), 0.052, m) for k in (-1, 1)]
    place(parts, (-0.05, 0.14, -0.04), (-12, 17, -10)); P = [V((0.32 + 0.07 * i * math.cos(0.5 * i) * 0.4 - 0.055 * i, -0.02 - 0.030 * i + 0.05 * math.sin(i * 0.9), 0.035)) for i in range(13)]; [place(tube([V((0.030 * math.cos(q), 0.052 * math.sin(q), 0)) for q in np.linspace(0, 6.283, 13)], [0.013] * 13, m, seg=6, n=1), p, (0 if i % 2 else 70, 0, 60 * math.sin(i))) for i, p in enumerate(P)]; [boulder((x, y, 0.05), (r, r, r * 0.8), i, paint(REEF[i % 4], kind="ashlar"), 1.0) for i, (x, y, r) in enumerate(((-0.38, 0.22, 0.24), (0.42, 0.24, 0.26), (0.05, 0.36, 0.22), (-0.58, -0.10, 0.12)))]; coral(0.62, 0.02, 0.36, 5, depth=3); g = np.random.default_rng(seed); pellets(np.column_stack([-0.05 + g.normal(0, 0.05, 40), 0.10 + g.normal(0, 0.04, 40), g.uniform(0.05, 0.45, 40)]), 0.024, (0x7d7a6e, 0x24272c), 5); grass_round(((-0.38, 0.2, 0.22), (0.42, 0.2, 0.24), (0, 0.1, 0.2)), seed)


def pots(seed=1):
    """Lobster pots, a net and its floats."""
    m = silver()[0]
    def pot(x, y, z, t): q = np.linspace(0, math.pi, 9); hoops = [[(0.24 * k, 0.15 * math.cos(a), 0.19 * math.sin(a) ** 0.8) for a in q] for k in (-1, -0.33, 0.33, 1)]; parts = [tube([V(p) for p in h], [0.012] * 9, m, seg=6) for h in hoops] + [beam((-0.25, 0.15 * math.cos(a), 0.19 * math.sin(a) ** 0.8), (0.25, 0.15 * math.cos(a), 0.19 * math.sin(a) ** 0.8), 0.014, m, 0) for a in np.linspace(0, math.pi, 8)] + [box((0.50, 0.30, 0.02), (0, 0, 0.0), m, 0.004), ball((0, 0, 0.06), (0.10, 0.06, 0.04), paint(0x5a2f28))]; return place(parts, (x, y, z), (0, 0, t))
    pot(-0.38, 0.12, 0.01, 6); pot(0.14, 0.14, 0.01, -5); pot(-0.12, 0.13, 0.21, 12); net_heap(0.50, -0.08, 0, 0.27, 3); [float_(x, y, 0.055, 0.056, i) for i, (x, y) in enumerate(((0.30, -0.26), (0.48, -0.34), (0.68, -0.26), (0.40, -0.05), (-0.52, -0.22)))]; [jar_(-0.30, -0.24, 0.085), jar_(-0.10, -0.34, 0.075, tip=70)]; grass_round(((-0.38, 0.05, 0.24), (0.14, 0.06, 0.24), (0.50, -0.1, 0.25), (-0.3, -0.24, 0.1)), 71)


def dinghy(seed=2):
    """A small boat, kept keel up when it isn't needed."""
    hull((-0.06, 0.12, 0.05), 1.36, 0.30, 0.40, seed, upturned=True, sheer=0.05); [box((0.16, 0.05, 0.07), (x, -0.10, 0.03), silver()[2], 0.01) for x in (-0.4, 0.3)]; [place([tube([V((0, 0, 0)), V((0, 0, 0.92))], [0.016, 0.014], silver()[1], seg=8, n=1), box((0.085, 0.016, 0.28), (0, 0, 1.0), silver()[3], 0.008)], (0.52 + 0.08 * i, -0.24, 0.0), (-16, -32 - 6 * i, 0)) for i in range(2)]; float_(-0.50, -0.32, 0.055, 0.055, 1); float_(-0.36, -0.36, 0.05, 0.05, 0); jar_(-0.62, -0.18, 0.085); [scallop((0.12 + 0.15 * i, -0.36, 0.02), 0.075, (-70, 0, 40 * i), i) for i in range(3)]; grass_round(((-0.45, 0, 0.24), (0, -0.05, 0.26), (0.40, 0, 0.24)), 72)


def amphorae(seed=3):
    """What came up in the nets: jars from a wreck, some of them still sealed."""
    [jar_(x, y, r) for x, y, r in ((-0.46, 0.14, 0.165), (-0.12, 0.18, 0.18), (0.24, 0.13, 0.165), (0.60, 0.06, 0.13))]; jar_(-0.28, -0.24, 0.12, tip=62); jar_(0.34, -0.26, 0.11, tip=-50); from_ = np.random.default_rng(seed); lathe([(0.13, 0), (0.17, 0.07), (0.18, 0.15), (0.165, 0.15), (0, 0.11)], silver()[4], 30, (0.04, -0.20, 0), raw=True); q = from_.uniform(0, 6.283, 24); d = np.sqrt(from_.random(24)) * 0.14; pellets(np.column_stack([0.04 + np.cos(q) * d, -0.20 + np.sin(q) * d, 0.135 + 0.02 * from_.random(24)]), 0.030, (0x8a8880, 0x7a7a78, 0x908a80), 2, 1.0); grass_round(((-0.46, 0.1, 0.17), (-0.12, 0.12, 0.18), (0.24, 0.1, 0.17), (0.6, 0.03, 0.14), (0.04, -0.2, 0.18)), 73)


def shells(seed=1): cluster(40, 0.6, 0.7, seed, MARRAM, 0.07); g = random.Random(seed); [scallop((g.uniform(-0.2, 0.2), g.uniform(-0.24, 0.24), 0.02), g.uniform(0.04, 0.085), (-75 + g.uniform(-10, 10), 0, g.uniform(0, 360)), i) for i in range(7)]; whorl((0.05, 0.02, 0.03), 0.055, 0.13, 3.5, (78, 0, 40), seed=1); whorl((-0.16, -0.14, 0.02), 0.035, 0.08, 3.5, (80, 0, 160), seed=2)
def starfish(seed=2):
    cluster(30, 0.6, 0.7, seed, MARRAM, 0.07)
    for x, y, r, t, h in ((-0.03, 0.03, 0.14, 0.2, 0x7a4632), (0.17, -0.15, 0.08, 1.0, 0x6e5540)): m = paint(h, kind="skin", rough=0.8); [tube([V((x, y, 0.028)), V((x + math.cos(q) * r * 0.55, y + math.sin(q) * r * 0.55, 0.024)), V((x + math.cos(q + 0.1) * r, y + math.sin(q + 0.1) * r, 0.010))], [r * 0.24, r * 0.17, r * 0.05], m, seg=10) for q in t + np.arange(5) * 1.2566]
def weed(seed=3): g = np.random.default_rng(seed); n = 34; q = g.uniform(0, 6.283, n); t = np.linspace(0, 1, 12)[None]; L = np.stack([np.cos(q)[:, None] * 0.25 * t + 0.04 * np.sin(8 * t + q[:, None]), np.sin(q)[:, None] * 0.30 * t + 0.04 * np.cos(7 * t + q[:, None]), 0.02 + 0.03 * np.sin(math.pi * t) + 0.0008 * np.arange(n)[:, None]], -1); ribbon_mesh(L, 0.014 * (0.4 + np.sin(math.pi * np.clip(t, 0, 1))), np.array([hue(h) for h in KELP])[g.integers(3, size=n)]); pellets(np.column_stack([g.normal(0, 0.1, 16), g.normal(0, 0.12, 16), np.full(16, 0.04)]), 0.014, (0x6a662f,), 2, 1.0)
def crab(seed=4):
    cluster(40, 0.6, 0.7, seed, MARRAM, 0.07); m = paint(0x6e3a2a, kind="skin", rough=0.5); ball((0, 0, 0.055), (0.095, 0.070, 0.040), m); [tube([V((k * 0.07, 0.03 - 0.035 * i, 0.05)), V((k * 0.14, 0.05 - 0.045 * i, 0.075)), V((k * 0.19, 0.05 - 0.055 * i, 0.004))], [0.012, 0.010, 0.004], m, seg=6) for k in (-1, 1) for i in range(4)]; [(tube([V((k * 0.07, -0.05, 0.055)), V((k * 0.12, -0.11, 0.06)), V((k * 0.07, -0.15, 0.06))], [0.016, 0.014, 0.018], m, seg=8), ball((k * 0.055, -0.165, 0.062), (0.030, 0.038, 0.022), m), ball((k * 0.028, -0.068, 0.095), 0.010, paint(0x14110f, rough=0.2))) for k in (-1, 1)]
def message(seed=5): cluster(60, 0.6, 0.7, seed, MARRAM, 0.07); g = paint(0x4c6a58, rough=0.12); place(lathe([(0.0, 0.0), (0.052, 0.002), (0.055, 0.16), (0.022, 0.215), (0.020, 0.275), (0.026, 0.28), (0.0, 0.282)], g, 22, raw=True), (-0.10, 0.04, 0.05), (88, 0, 62)); place(lathe([(0.018, 0), (0.018, 0.05), (0, 0.05)], paint(0x7a6444), 12, raw=True), (0.14, 0.17, 0.05), (88, 0, 122)); ball((0.02, 0.10, 0.06), (0.05, 0.030, 0.022), paint(0x9a8f70))


# ---------------------------------------------------------------- big things

def stack(W, H, high, seed, peaks): p = crags(W, H, high, seed, rock=pitted, hexes=REEF, peaks=peaks, moss=None); bpy.context.view_layer.update(); barnacles(rocks_in(), 90, seed, 0.034); return p


def ammonite(seed=62):
    """A shell with a hundred chambers, stood up by the tide against the dunes. Their elders are still counting."""
    p = plot(2, 2); g = np.random.default_rng(seed); patch(2.8, 4.8, SAND, seed, 5200, 0.05, shape=lambda u, v: (u, v + p.mid)); turns = 2.6; n = 150; t = np.linspace(0, 1, n); q = -t * turns * 2 * math.pi + 0.7; R = 0.94 * np.exp(-1.05 * t * turns * 0.72); w = R * 0.36; c = V((0.02, p.mid + 0.05, 1.05)); line = [V((c.x + math.cos(a) * b, c.y + 0.10 * math.sin(a) * b, c.z + math.sin(a) * b)) for a, b in zip(q, R)]; o = shelled(line, w, (0, -1, 0), seed, 1.15, every=0.34); bpy.context.view_layer.update(); barnacles([o], 620, seed, 0.034, 0.95); a = q[0]; d = (line[0] - line[1]).normalized(); aim(lathe([(w[0] * 1.02, -0.04), (w[0] * 1.13, 0.01), (w[0] * 1.09, 0.05), (w[0] * 0.95, 0.03), (w[0] * 0.80, -0.10), (0, -0.30)], tint_paint(0.8), 48, raw=True, wobble=lambda q, k: 1 + 0.035 * math.sin(5 * q) + 0.03 * math.sin(11 * q + 1)), line[0], d); solid_tint(bpy.context.scene.objects[-1], 0x2a231b, 0x857a63, w[0])
    ball((c.x, c.y + 0.2, 0.05), (1.10, 1.0, 0.22), paint(SAND[1], kind="ashlar")); [boulder((x, p.mid + y, h * 0.3), (r, r * 1.3, h * 0.8), i, paint(REEF[i % 4], kind="ashlar", grain=0.25), 1.0) for i, (x, y, r, h) in enumerate(((-0.95, 0.9, 0.38, 0.75), (0.95, 0.95, 0.36, 0.85), (0.0, 1.35, 0.44, 0.95), (-1.05, -0.35, 0.26, 0.40), (1.08, -0.45, 0.26, 0.42)))]; coral(-0.80, p.mid - 1.15, 0.85, 3); coral(0.95, p.mid - 1.35, 0.65, 5, hexes=(0x7d6a4a,)); pellets(np.column_stack([g.uniform(-1.2, 1.2, 160), p.mid + g.uniform(-2.0, 1.6, 160), np.full(160, 0.02)]), 0.040, (*REEF, 0x24272c), 3); [scallop((g.uniform(-1.0, 1.0), p.y0 + g.uniform(0.15, 0.5), 0.02), 0.10, (-72, 0, 50 * i), i) for i in range(6)]; ring_grass(p, seed, 80)


def whale(seed=63):
    """What is left of the whale whose jaw stands over every door."""
    p = plot(3, 2); y = p.mid + 0.05; bone = [paint(h, kind="bone", rough=0.8) for h in (0x8a8370, 0x7f7866, 0x958d78)]; patch(4.3, 4.4, SAND, seed, 8000, 0.05, shape=lambda u, v: (u, v + p.mid)); X = np.linspace(-1.75, 1.05, 15); arch = lambda t: 0.30 + 0.25 * math.sin(math.pi * t); [(ball((x, y + 0.45, arch(i / 14) + 0.75 * math.sin(math.pi * min(1, i / 11)) ** 0.8), (0.085, 0.13, 0.11), bone[i % 3]), box((0.04, 0.05, 0.30), (x, y + 0.45, arch(i / 14) + 0.17 + 0.75 * math.sin(math.pi * min(1, i / 11)) ** 0.8), bone[(i + 1) % 3], 0.015)) for i, x in enumerate(X)]
    for i, x in enumerate(X[3:14]):
        k = math.sin(math.pi * (i + 1.6) / 13) ** 0.7; top = arch((i + 3) / 14) + 0.75 * math.sin(math.pi * min(1, (i + 3) / 11)) ** 0.8
        for e in (-1, 1):
            if (i, e) in ((4, -1), (8, 1)): continue
            tube([V((x, y + 0.45 + e * 0.06, top)), V((x + 0.05, y + 0.45 + e * 0.75 * k, top * 0.92)), V((x + 0.03, y + 0.45 + e * 1.10 * k, top * 0.45)), V((x - 0.05, y + 0.45 + e * 0.95 * k, -0.03))], [0.058, 0.054, 0.046, 0.036], bone[i % 3], seg=12)
    tube([V((1.02, y + 0.35, 0.40)), V((1.25, y + 0.35, 0.46)), V((1.50, y + 0.33, 0.42)), V((1.80, y + 0.30, 0.28)), V((2.12, y + 0.24, 0.12))], [(0.26, 0.24), (0.50, 0.36), (0.46, 0.32), (0.26, 0.18), (0.10, 0.06)], bone[0], seg=24); [tube([V((1.62, y + 0.35 + k * 0.42, 0.32)), V((2.00, y + 0.35 + k * 0.40, 0.20)), V((2.16, y + 0.35 + k * 0.10, 0.10))], [0.13, 0.10, 0.05], bone[1], seg=14) for k in (-1, 1)]; ball((1.42, y - 0.06, 0.52), (0.12, 0.07, 0.10), paint(0x1a1815, rough=1.0)); g = np.random.default_rng(seed); pellets(np.column_stack([g.uniform(-1.9, 1.9, 150), g.uniform(p.y0 + 0.1, p.y1 - 0.3, 150), np.full(150, 0.02)]), 0.040, (*REEF, 0x24272c), 3); coral(-1.75, p.y0 + 0.65, 0.75, 7); coral(0.25, y - 0.55, 0.60, 8, hexes=(0x5f4c5e,)); [float_(-0.5 + 0.14 * i, p.y0 + 0.45 + 0.03 * i, 0.06, 0.06, i) for i in range(4)]; tube([V((-0.7, p.y0 + 0.42, 0.02)), V((-0.2, p.y0 + 0.50, 0.03)), V((0.6, p.y0 + 0.38, 0.02))], [0.016] * 3, rope(), seg=8); ring_grass(p, seed, 80)


def garden(seed=64):
    """A pool with everything the reef has, kept by lantern light."""
    p = plot(3, 3); g = np.random.default_rng(seed); patch(4.2, 7.0, (*SAND, 0x3f3a2c), seed, 9000, 0.05, shape=lambda u, v: (u, v + p.mid)); stems = ((-0.75, 0.9, 1.55, CORAL[0]), (0.75, 1.25, 1.75, 0x6b5a40), (0.05, 0.1, 1.05, 0x4f4050), (-0.85, -0.85, 0.80, 0x6b4f35), (0.95, -0.45, 1.00, CORAL[2]), (0.2, -1.35, 0.62, 0x5a4a5a)); pond(0, p.mid, 1.42, 2.22, seed, (0x04100f, 0x0c2a30), 0x6f9298, wave=0.055, around=[(x, p.mid + y, 0.05 + 0.035 * h) for x, y, h, _ in stems] + [(-0.15, p.mid + 1.75, 0.12), (1.25, p.mid + 0.75, 0.10)])
    for i in range(34):  # rocks in heaps, with sand and shingle between them where one can get down to the water
        a = (0.35, 1.25, 2.2, 3.3, 4.05, 5.6)[i % 6] + g.normal(0, 0.17); s_ = g.choice((0.09, 0.14, 0.20, 0.32)); r = 1.05 + 0.07 * g.random() + 0.10 * s_; pitted((1.44 * r * math.cos(a), p.mid + 2.24 * r * math.sin(a), s_ * 0.25), (s_ * 1.2, s_ * 1.35, s_ * g.uniform(0.6, 1.3)), i, paint(REEF[i % 4], kind="ashlar", grain=0.2), 1.0, holes=70)
    n = 420; a = g.uniform(0, 6.283, n); d = 1.03 + np.abs(g.normal(0, 0.05, n)); pellets(np.column_stack([1.44 * d * np.cos(a), p.mid + 2.24 * d * np.sin(a), np.full(n, 0.015)]), 0.040, (*REEF, 0x24272c, 0x3a3a34), 9); [coral(x, p.mid + y, h, i + 2, hexes=(c,), thick=h * 0.042, depth=4) for i, (x, y, h, c) in enumerate(stems)]; kelp(-0.15, p.mid + 1.75, 2.1, 5); kelp(1.25, p.mid + 0.75, 1.7, 6)
    [(tube([V((x, p.mid + y, 0)), V((x + 0.02, p.mid + y, 0.85)), V((x - k * 0.12, p.mid + y, 1.12)), V((x - k * 0.26, p.mid + y, 1.04))], [0.045, 0.036, 0.026, 0.018], silver()[1], seg=12), ball((x - k * 0.27, p.mid + y, 0.92), (0.070, 0.070, 0.085), paint(0x76744a, glow=0.30, rough=0.3)), lathe([(0.06, 0.09), (0.05, 0.13), (0, 0.14)], paint(0x4a4640), 16, (x - k * 0.27, p.mid + y, 0.92), raw=True)) for x, y, k in ((-1.85, -1.6, -1), (1.85, -1.7, 1))]; pellets(np.column_stack([g.uniform(-1.9, 1.9, 200), p.mid + g.uniform(-3.2, -2.3, 200), np.full(200, 0.02)]), 0.042, (*REEF, 0x24272c), 3); whorl((-0.95, p.y0 + 0.55, 0.0), 0.22, 0.42, 3.8, (10, 20, 0), seed=1); [scallop((0.5 + 0.28 * i, p.y0 + 0.35 + 0.08 * (i % 2), 0.02), 0.14, (-68, 0, 40 * i), i) for i in range(4)]; ring_grass(p, seed, 80)


def fishing_boat(seed=65):
    """A boat drawn up on the sand with the morning's catch."""
    hull((-0.10, 0.10, 0.40), 2.45, 0.44, 0.40, seed, sheer=0.14, rows=8); m = silver(); [box((0.13, 0.78, 0.03), (x, 0.10, 0.33), m[i], 0.006) for i, x in enumerate((-0.75, -0.10, 0.50))]; box((2.0, 0.55, 0.02), (-0.10, 0.10, 0.16), paint(0x2d2a24), 0.0); net_heap(-0.43, 0.10, 0.26, 0.27, 2); g = np.random.default_rng(seed); [place(ball((0, 0, 0), (0.10, 0.032, 0.028), paint((0x6a7478, 0x7a8284, 0x596468)[i % 3], rough=0.3)), (0.20 + g.uniform(-0.18, 0.18), 0.10 + g.uniform(-0.2, 0.2), 0.30 + 0.05 * (i % 3)), (0, 0, g.uniform(0, 180))) for i in range(22)]
    [box((0.10, 0.10, 0.34), (x, -0.36, 0.13), m[2], 0.01, (22, 0, 0)) for x in (-0.6, 0.45)]; place([tube([V((-1.0, 0, 0)), V((0.9, 0, 0))], [0.018, 0.016], m[1], seg=8, n=1), box((0.30, 0.10, 0.018), (1.0, 0, 0), m[3], 0.008)], (-0.10, -0.16, 0.50), (0, -3, 4)); lobster = [jar_(0.98, -0.52, 0.10), jar_(1.18, -0.40, 0.085)]; float_(-1.10, -0.50, 0.06, 0.06, 0); float_(-0.94, -0.58, 0.055, 0.055, 1); grass_round(((-0.9, -0.25, 0.2), (-0.3, -0.35, 0.2), (0.4, -0.35, 0.2), (0.98, -0.52, 0.12)), seed)


KNOLL = dict(rock=pitted, turf=(0x454a34, 0x575e42, 0x6d7350, 0x858a62), soil_=(0x564d39, 0x6b614a), stone=REEF[:3])
SALT = dict(greens=(0x2a3a2c, 0x43553e, 0x627256), bark=0x5f584a, ground=(0x453f2e, 0x564d39, 0x4a5036, 0x5a5a3e))
BIG = {"rocks-2x1": lambda: stack(2, 1, 1.0, 91, ((0.35, 0.2, 1.0), (-0.5, 0.1, 0.8))), "rocks-2x2": lambda: stack(2, 2, 1.65, 93, ((-0.15, 0.35, 1.0), (0.55, 0.05, 0.6))), "rocks-2x2b": ammonite, "rocks-3x2": lambda: stack(3, 2, 1.7, 95, ((-0.40, 0.30, 1.0), (0.55, 0.25, 0.85))), "rocks-3x2b": whale, "rocks-3x3": lambda: stack(3, 3, 2.0, 98, ((0.10, 0.35, 1.0), (-0.60, 0.05, 0.62), (0.60, -0.25, 0.55))), "rocks-3x3b": garden,
       **trees_of("great-tree", 2, 2, seed=74, **SALT), **trees_of("great-tree", 3, 3, seed=79, **SALT), **hills(101, **KNOLL), "crates-2x1": fishing_boat}
GROUNDS = {"plain": beach, "road": driftwood_way, "water": sea, "ford": tide_pools, "marsh": kelp_flat, "forest": wrack, "hill": dunes}
THINGS = {**set_of_houses(DriftHouse, WhorlTower), **set_of_houses(HullHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": surf_rocks, "rocks-2": clam, "rocks-3": anchor, "crates": pots, "crates-2": dinghy, "crates-3": amphorae, "crops": sea_wheat, "crops-front": lambda: sea_wheat(True), "rubble": lambda: rubble(0x7c7567, 0x6f6a5e, PEARL[:3]),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", reef_wall), ("low-wall", lambda n: pieces(n, surf_arm, surf_middle)), ("hedge", buckthorn)) for n in range(16)},
          "detail-1": shells, "detail-2": starfish, "detail-3": weed, "detail-4": crab, "detail-5": message, "detail-6": lambda: fallen_branch(0x7c7668, 8), "detail-7": lambda: puddle((0x2a4e56, 0x4a6c70), SAND, 9), "detail-8": lambda: pebbles(REEF, 10)}
