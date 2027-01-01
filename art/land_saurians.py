"""The land of the saurians: hot jungle, polished stone under vines, huts with palm roofs, stepped temples, and heads of stone that look at everybody."""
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
from big import massif, plot, broad_hill, hills, trees_of, crown, ring_grass, moss_on
from land_dwarves import grown, colour, tone, embers
from land_wood_elves import ivy
from land_gnawers import big_leaves

JUNGLE, LEAF, PALM = (0x2b4620, 0x3a5a2a, 0x527338), (0x23401f, 0x31532a, 0x45693a), ((0x2f4d22, 0x3f622c), (0x3a5826, 0x4d7034), (0x4a5c28, 0x647638))
STONE, PALE, CLAY_ = (0x5e6153, 0x6a6d5d, 0x54574a, 0x727463), (0x7a7762, 0x86826b, 0x6f6c58), (0x7a4a30, 0x86543a, 0x6c4029)
THATCH, VINE = (0x6b6238, 0x7a7042, 0x5b5530), (0x2c4c24, 0x3d6330, 0x56803f)
def gold(rough=0.40): return paint(0x9a7428, metal=True, rough=rough)
def jade(): return paint(0x2f6b58, rough=0.25)
def carved(k=0): return paint(STONE[k % 4], kind="ashlar", grain=0.15)


# ---------------------------------------------------------------- ground

def jungle_floor():
    """Low broad leaves over dark earth, all of one height, for everything taller has been walked down."""
    h = 0.030 * waves(602, 0.6, 2.4); land(h, colour(0x26301a, 0x343c20, 0.5 + 0.4 * waves(603, 0.4)), tint_paint(0.95)); lawn(60000, 604, JUNGLE, None, 0.070, height=h); flats(3400, 605, 0.042, (0x2b4622, 0x335028, 0x3a552a), np.clip(0.60 + 0.5 * waves(606, 0.7), 0, 1), 0.050, 8, 0, 0.16); flats(90, 607, 0.020, (0x9a5a3a, 0x8a7a3a), grown(608, 0.5, 1, 0.8), 0.075, 7, 0, 0.3)


def temple_way():
    """Great slabs, trodden smooth, with a key pattern cut into some of them and green in the seams."""
    at, edge = slabs(10, 0.62, 611); seam = np.exp(-(edge / 0.018) ** 2); wear = waves(612, 0.5); r = np.random.default_rng(613).random(at.max() + 1)[at]; cut = np.where(r > 0.80, np.exp(-((edge - 0.075) / 0.010) ** 2) + np.exp(-((edge - 0.125) / 0.008) ** 2), 0); h = 0.005 * wear - 0.018 * seam - 0.006 * cut
    C = colour(0x676856, 0x767662, 0.5 + 0.35 * wear) * tone(at, 5, 0.09); C = blend(C, hue(0x33391f), 0.7 * seam); land(h, blend(C, hue(0x46482f), 0.5 * cut), tint_paint(0.8)); lawn(26000, 614, JUNGLE, seam * grown(615, 0.6, 1.2, -0.1), 0.055, height=h); flats(150, 616, 0.030, (0x6a5a2c, 0x7a5a30, 0x4b5a2c), None, 0.018, 8, 0, 0.16)


def river():
    """Blue-green, slow and full of eyes, with pads as wide as shields. It was brown once, and looked like mud to walk on."""
    water((0x0c2630, 0x173e48), 0x5f8f98, 0.45); drift = grown(622, 0.6, 1.0, 0.75); flats(110, 623, 0.105, (0x3f5c2a, 0x4b6a32, 0x375224), drift, 0.020, 18, 0.06, 0.02); flats(120, 624, 0.040, (0x4b6a32, 0x587438), drift, 0.026, 12, 0.08, 0.03); flats(20, 625, 0.030, (0xa07a80, 0x96897a), drift, 0.045, 11, 0, 0.35)


def shallows(): ford(0x1b3c42, (0x5c5a40, 0x706a4c, 0x45482f), 0x7fa0a0, STONE[:3])
def mangrove():
    """Mud between water and water, with the knees of roots standing up out of it."""
    marsh((0x322c1c, 0x453c26), (0x2a3020, 0x3b422c), JUNGLE, (0x4a6a34, 0x5c7a3c, 0x3d5a2c), 15000); g = grown(632, 0.6, 1.0, 0.1); S = scatter(420, 633, g); n = S[:, 2].astype(int); r = np.random.default_rng(634); q, l, k = r.uniform(0, 6.283, 420)[n], r.uniform(0.07, 0.17, 420)[n], r.uniform(0.06, 0.13, 420)[n]; t = np.linspace(0, 1, 8)[None]; X = ((S[:, 0] / MANY - 0.5) * MANY * TILE)[:, None] + np.cos(q)[:, None] * l[:, None] * t; Y = ((S[:, 1] / MANY - 0.5) * MANY * DEPTH)[:, None] + np.sin(q)[:, None] * l[:, None] * t * 1.5; strands_object(np.stack([X, Y, k[:, None] * np.sin(math.pi * t) + 0.005], -1), hair_paint(0x5a4c36), 0.017)


def leaf_mould(): forest_floor((0x252414, 0x363219), JUNGLE, (0x5a4c24, 0x6a4c28, 0x43501f, 0x334a22), 9000, 26000); flats(700, 641, 0.050, (0x2f4a24, 0x3a552a, 0x4c4c24), None, 0.07, 9, 0, 0.18)
def terraces(): highland((0x3a3a20, 0x4d4a2a), (0x34502a, 0x466434, 0x5c7a42), STONE[:3])


# ---------------------------------------------------------------- how they build

def key(x, y, z, size, mat, flip=1, axis=0): s = size; P = [(-0.5, 0.42), (0.36, 0.42), (0.36, -0.30), (-0.14, -0.30), (-0.14, 0.10), (0.10, 0.10)]; [beam((x + flip * a * s, y, z + b * s), (x + flip * c * s, y, z + d * s), s * 0.15, mat, 0.001) for (a, b), (c, d) in zip(P, P[1:])]
def trap(low, high, tall): return [(-low, 0), (low, 0), (high, tall), (-high, tall)]


def strokes(u, v, lines, w):
    """How near each place is to one of the lines: 1 on it, 0 further away than half its width `w`. A line is a row of points."""
    d = np.full(u.shape, 9.0)
    for line in lines:
        for (a, b), (c, e) in zip(line, line[1:]): t = np.clip(((u - a) * (c - a) + (v - b) * (e - b)) / max((c - a) ** 2 + (e - b) ** 2, 1e-9), 0, 1); d = np.minimum(d, np.hypot(u - a - t * (c - a), v - b - t * (e - b)))
    k = np.clip((w / 2 - d) / 0.045 + 0.5, 0, 1); return k * k * (3 - 2 * k)


def sign(kind, u, v):
    """What the saurians cut into stone, as heights over a field from -1 to 1. The eyes are slits: whoever carved them knew the owners."""
    s = lambda *lines, w: strokes(u, v, lines, w); both = lambda *lines: [*lines, *[[(-a, b) for a, b in l] for l in lines]]
    if kind == "face":
        h = np.maximum.reduce([0.45 * s([(0, 0.55), (0, -0.55)], w=1.15), 0.62 * s([(0, 0.25), (0, -0.52)], w=0.62), 0.95 * s(*both([(0.10, 0.22), (0.40, 0.40), (0.86, 0.44)]), w=0.17), 0.85 * s([(0, 0.34), (0, -0.30)], w=0.17), 0.70 * s([(-0.84, -0.86), (-0.40, -0.80), (0.40, -0.80), (0.84, -0.86)], w=0.20)]); h = np.maximum(h, 0.62 * s(*[[(a, 0.62), (a * 1.18, 0.95)] for a in np.linspace(-0.78, 0.78, 7)], w=0.17))
        return h - 0.80 * s(*both([(0.24, 0.17), (0.44, 0.245), (0.68, 0.25)]), w=0.075) - 0.5 * s(*both([(0.10, -0.36), (0.19, -0.29)]), w=0.07) - 0.75 * s([(-0.88, -0.70), *[(a, -0.50 + 0.07 * (i % 2) - 0.24 * a * a) for i, a in enumerate(np.linspace(-0.66, 0.66, 15))], (0.88, -0.70)], w=0.06) - 0.4 * s([(-0.7, 0.55), (0.7, 0.55)], w=0.06)
    if kind == "profile":
        h = np.maximum.reduce([0.75 * s([(-0.86, 0.02), (-0.40, 0.14), (0.10, 0.20), (0.42, 0.10)], w=0.38), 0.65 * s([(-0.72, -0.46), (-0.20, -0.38), (0.40, -0.18)], w=0.20), 0.60 * s([(0.50, 0.02), (0.66, -0.40), (0.52, -0.95)], w=0.48), 0.90 * s([(-0.05, 0.40), (0.42, 0.42)], w=0.13), 0.55 * s(*[[(0.52 + 0.05 * i, 0.32 - 0.10 * i), (0.60 + 0.12 * i, 0.94 - 0.26 * i)] for i in range(4)], w=0.13), 0.55 * s([(-0.9 + 0.17 * math.cos(q) * q / 6, 0.62 + 0.17 * math.sin(q) * q / 6) for q in np.linspace(1, 9, 18)], w=0.08), 0.65 * s(*[[(a, -0.10 + 0.05 * a), (a + 0.05, -0.27)] for a in (-0.72, -0.50, -0.27, -0.05)], w=0.09)])
        return h - 0.75 * s([(0.04, 0.27), (0.30, 0.30)], w=0.07) - 0.4 * s([(-0.80, 0.12), (-0.74, 0.17)], w=0.06)
    if kind == "coil":
        q = np.linspace(0.8, 15.5, 70); P = [(0.055 * a * math.cos(a), 0.055 * a * math.sin(a)) for a in q]; h = np.maximum(0.70 * s(P, w=0.20), 0.85 * s([P[-1], (P[-1][0] - 0.28, P[-1][1] + 0.10)], w=0.27)); return h * (1 - 0.30 * (np.sin(11 * np.arctan2(v, u) + 5 * np.hypot(u, v)) > 0.6))
    if kind == "sun":
        r = np.hypot(u, v); a = np.arctan2(v, u); h = np.maximum(0.65 * np.clip((0.95 - r) * 14, 0, 1) * np.clip((r - 0.62) * 14, 0, 1) * (0.55 + 0.45 * (np.cos(12 * a) > -0.35)), 0.80 * np.clip((0.50 - r) * 14, 0, 1)); return h - 0.7 * s([(-0.30, 0.10), (-0.10, 0.06)], [(0.10, 0.06), (0.30, 0.10)], [(-0.24, -0.27), (0, -0.20), (0.24, -0.27)], w=0.075)
    return np.maximum.reduce([0.75 * s([(-0.10, -0.45), (0.10, -0.42)], w=0.62), *[0.75 * s([(0.55 * a, -0.25), (0.85 * a, 0.32), (0.98 * a, 0.62)], w=0.21) for a in (-0.8, -0.25, 0.3, 0.8)], *[0.95 * s([(0.98 * a, 0.62), (0.90 * a + 0.10, 0.92)], w=0.09) for a in (-0.8, -0.25, 0.3, 0.8)]])


KINDS = ("face", "profile", "coil", "sun", "claw")
def relief(x, y, z, w, h, seed, kind=None, deep=0.16, cut=0.06, stone=None, turn=0, lean=0, round_=0.30, worn=0.45, moss=0.5):
    """A block of stone with a sign on its front, `w` wide and `h` high from its foot at z. Rain has taken the edges and part of the sign, moss has the top, and a corner is gone."""
    r = np.random.default_rng(seed); kind = kind or KINDS[seed % 5]; n = max(70, int(w / 0.010)); m = max(60, int(h / 0.011)); n, m = min(n, 190), min(m, 190); q = np.linspace(-1, 1, n); t = np.linspace(-1, 1, m); U, V_ = np.meshgrid(q, t); a, b, c, d = r.uniform(0, 6.283, 4); soft = lambda f: 0.5 + 0.25 * np.sin(f * 2.1 * U + a + 1.3 * np.sin(f * V_ + b)) + 0.25 * np.sin(f * 2.7 * V_ + c + 1.1 * np.sin(f * 1.4 * U + d))
    left = np.clip(1.25 - worn * 1.5 * soft(1.6) ** 1.5, 0.12, 1); S = sign(kind, U * 1.12, V_ * 1.12) * left; fine = r.normal(0, 1, U.shape); e = np.maximum(np.abs(U), np.abs(V_)); edge = np.clip((e - (1 - round_)) / round_, 0, 1) ** 2.2; k = np.where(U * np.sign(math.sin(a)) + V_ > 1.55 + 0.05 * np.sin(9 * U), 1.0, 0.0); out = cut * S - deep * 0.55 * edge - 0.02 * soft(3.7) - 0.0015 * fine - 0.5 * deep * k; wob = 1 + 0.025 * np.sin(5 * V_ + a) + 0.012 * np.sin(13 * V_ + b); base = hue(STONE[seed % 4] if stone is None else stone)
    F = np.stack([U * w / 2 * wob * (1 - 0.05 * edge * np.abs(V_)), -deep / 2 - out, (V_ + 1) * h / 2 * (1 + 0.02 * np.sin(4 * U + c))], -1); dark_ = np.clip(1.10 * (0.42 + 0.75 * np.clip(S + 0.35 * (1 - np.clip(sign(kind, U * 1.12, V_ * 1.12), 0, 1)) + 0.10, 0, 1)), 0.35, 1.12) * (0.86 + 0.28 * soft(2.3)) * (1 + 0.05 * fine) * (0.80 + 0.20 * np.clip((V_ + 1) * 3, 0, 1)); C = base * dark_[..., None]; green = np.clip((V_ - 0.35) * 1.2 + soft(4.1) - 0.75 + 0.35 * (S < 0.15), 0, 1) * moss; C = C * (1 - green[..., None]) + hue(0x39452a) * green[..., None]
    back = F.copy(); back[..., 1] = deep / 2; back[..., 0] *= 0.94; P = np.concatenate([F.reshape(-1, 3), back.reshape(-1, 3)]); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); faces_ = [np.stack([i, i + 1, i + n + 1, i + n], 1)]; ring = np.concatenate([np.arange(n), np.arange(1, m) * n + n - 1, (m - 1) * n + np.arange(n - 2, -1, -1), np.arange(m - 2, -1, -1) * n]); faces_.append(np.stack([ring[1:], ring[:-1], ring[:-1] + n * m, ring[1:] + n * m], 1)); o = solid(P, np.concatenate(faces_), tint_paint(0.92), tint=np.clip(np.concatenate([C.reshape(-1, 3), 0.8 * C.reshape(-1, 3)]), 0.003, 1)); return place(o, (x, y, z), (lean, 0, turn))


def hang(x, y, z, long, seed, count=26, side=(0, -1, 0)):
    """One vine that hangs down, with its leaves."""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 7); sway = 0.03 * np.sin(5 * t + seed); tube([V((x + a, y, z - long * b)) for a, b in zip(sway, t)], [0.007] * 7, paint(0x3f4a26), seg=6, n=2); k = r.uniform(0, 1, count); ivy(np.column_stack([x + 0.03 * np.sin(5 * k + seed) + r.normal(0, 0.028, count), y - 0.015 - r.uniform(0, 0.03, count), z - long * k]), np.tile((side[0], side[1], 0.35), (count, 1)), seed, 0.026, VINE)


class StoneHut(Timbered):
    """Walls of polished blocks that lean a little inwards, a band of keys along them, and a deep roof of palm leaves."""
    wreck = (*STONE, *PALE), (0.30, 0.27, 0.075), "ashlar"
    door_at, panes = (0, 0, 1), ((0,), (-1, 1))
    stone, wood = STONE, 0x5c4a30; FLOOR, UPPER = (0x625f4c, 0x6c6955, 0x585544), (0x6f6040, 0x7a6a48, 0x645638); edge, moss = (0x2b2c22, 0x34362a), (0x3a4a28, 0x46582f, 0x323f22)
    def setup(s): super().setup(); s.woods, s.wall, s.gold = (0x5c4a30, 0x6a5739, 0x4e3f28), carved(1), gold()

    def front(s, f, z, high, cut):
        for a, b in s.runs(f, 0.30): stonework(STONE, s.seed + int(a * 9) + f, a, b, s.front_y, -0.02 if f == 0 else z, high + (0.02 if f == 0 else 0), WALL + 0.02, 0.178, 0.34)
        if f == 0: box((2 * s.x1 + 0.02, 0.05, 0.10), (0, s.y0 - 0.005, 0.03), carved(2), 0.012)
        if cut: return
        band = z + high - 0.13; [box((b - a, 0.03, 0.19), ((a + b) / 2, s.y0 - 0.010, band), paint(0x86826b, kind="ashlar"), 0.006) for a, b in ((s.x0, s.x1),)]; n = round(2 * s.x1 / 0.215); [key(s.x0 + (i + 0.5) * 2 * s.x1 / n, s.y0 - 0.028, band, 0.14, paint(0x6a3f2a if f == 0 else 0x3f5f4e), 1 if i % 2 else -1) for i in range(n)]
        if f: box((2 * s.x1 + 0.05, 0.10, 0.07), (0, s.y0 - 0.005, z), carved(3), 0.014)
        [s.slot(x, z + 0.36, (3 * i + 2 * f + s.W) % 4 == 0) for i, x in enumerate(s.bays(f))]
        if f == 0: s.doorway(z)
        r = random.Random(s.seed + f); [hang(x, s.y0 - 0.045, z + high + 0.02, r.uniform(0.20, 0.62), s.seed + i + 10 * f) for i in range(3 * s.W) for x in (r.uniform(s.x0 + 0.05, s.x1 - 0.05),) if f or abs(x - s.door) > 0.42]

    def slot(s, x, z, lit, y=None, day=False, tall=0.42):
        """A window narrower above than below, with a shell of gold leaf round it."""
        y = s.y0 if y is None else y; place(plate(trap(0.155, 0.115, tall + 0.05), 0.03, paint(0x86826b, kind="ashlar"), 0.006), (x, y - 0.004, z - 0.02)); mesh([(x + a, y - 0.024, z + b) for a, b in trap(0.115, 0.080, tall)], [(0, 1, 2, 3)], paint(0x8f958a if day else 0x9a5a20 if lit else 0x16180f, glow=0.30 if day else 0.55 if lit else 0.0), smooth=False); box((0.36, 0.06, 0.05), (x, y - 0.022, z - 0.035), carved(3), 0.01); [beam((x + k, y - 0.030, z), (x + k * 0.72, y - 0.030, z + tall), 0.018, timber(0x5c4a30), 0.002) for k in (-0.045, 0.045)]

    def doorway(s, z):
        x, y = s.door, s.y0; mesh([(x + a, y + 0.01, z + b) for a, b in trap(0.27, 0.215, 0.92)], [(0, 1, 2, 3)], paint(0x12130d), smooth=False); [beam((x + k * 0.325, y - 0.01, z - 0.02), (x + k * 0.255, y - 0.01, z + 0.94), 0.105, carved(3), 0.016) for k in (-1, 1)]; relief(x, y - 0.04, z + 0.93, 0.84, 0.34, s.seed, None if s.W < 3 else "coil", 0.12, 0.045)
        n = 17; r = np.random.default_rng(s.seed); L = np.stack([np.stack([np.full(7, x + (i - 8) * 0.030) + 0.004 * np.sin(np.arange(7) + i), np.full(7, y - 0.02), z + 0.91 - np.linspace(0, 1, 7) * r.uniform(0.62, 0.80)], 1) for i in range(n)]); strands_object(L, hair_paint(0x7a4a30), 0.0095); strands_object(L[1::3] + (0, -0.012, 0), hair_paint(0x4a7a68), 0.010); [ball(tuple(l[-1]), 0.014, s.gold) for l in L[::2]]; s.step()  # a curtain of beads for a door

    def step(s): box((0.78, 0.20, 0.07), (s.door, s.y0 - 0.02, 0.025), paint(PALE[1], kind="ashlar"), 0.014)
    def floor(s, z, f):
        """Flags of polished stone below, split bamboo above."""
        if f: return s.boards(z, f)
        w = 0.44; X, Y = np.meshgrid(np.arange(s.x0 + WALL + w / 2, s.x1 - WALL + w / 2, w), np.arange(s.y0 + WALL + w / 2, s.y1 - WALL + w / 2, w)); x, y = np.minimum(X, s.x1 - WALL - 0.02).ravel(), np.minimum(Y, s.y1 - WALL - 0.02).ravel(); many(np.column_stack([x, y, np.full(len(x), z - 0.015)]), (w - 0.010, w - 0.010, 0.03), s.FLOOR, seed=s.seed, bevel=0.007, turn=0.3); s.slab(z - 0.03, 0x2b2c1e)

    def sides(s, z, f): [stonework(STONE, s.seed + 3 + k, s.y0 + 0.05, s.y1 - 0.05, k * (s.x1 - WALL / 2), z - 0.02, LOW + 0.02, WALL, 0.178, 0.40, axis=1) for k in (-1, 1)]
    def back(s, z, f):
        y = s.y1 - WALL; stonework(STONE, s.seed + 5, s.x0, s.x1, s.back_y, z - 0.02, BACK_LOW + 0.02, WALL, 0.178, 0.36); box((2 * s.x1 - 2 * WALL, 0.03, 0.13), (0, y - 0.012, z + 0.10), paint(0x86826b, kind="ashlar"), 0.006); n = round(2 * s.x1 / 0.20); [key(s.x0 + (i + 0.5) * 2 * s.x1 / n, y - 0.030, z + 0.10, 0.095, paint(0x6a3f2a), 1 if i % 2 else -1) for i in range(1, n - 1)]; [s.slot(x, z + 0.27, False, y, True, 0.36) for x in s.bays(f, True)]

    def inside(s, z, f):
        y, wood = s.y1 - WALL, s.woods; cloth = (0x7a4a30, 0x3f6a58, 0x7a6a38)
        for i, x in enumerate(s.tiles):
            what = ("fire", "table", "jars")[(i + s.W - 1) % 3] if f == 0 else ("mats", "jars", "mats")[i % 3]
            if what == "fire": lathe([(0.24, 0), (0.27, 0.05), (0.25, 0.11), (0.19, 0.11), (0.17, 0.07), (0, 0.06)], carved(0), 8, (x, y - 0.30, z), raw=True); g = random.Random(s.seed); [ball((x + g.uniform(-0.12, 0.12), y - 0.30 + g.uniform(-0.12, 0.12), z + 0.085), 0.030, paint(0x9a4418 if j % 3 else 0x2a1d15, glow=1.0 if j % 3 else 0)) for j in range(15)]; [big_jar(x + a, y - b, r, z, j) for j, (a, b, r) in enumerate(((0.50, 0.16, 0.12), (-0.50, 0.18, 0.13)))]
            elif what == "table": box((0.66, 0.42, 0.05), (x, y - 0.26, z + 0.24), carved(3), 0.014); [box((0.12, 0.34, 0.22), (x + k * 0.20, y - 0.26, z + 0.11), carved(0), 0.012) for k in (-1, 1)]; bowl(x - 0.15, y - 0.28, z + 0.265, 0.075, 0); bowl(x + 0.12, y - 0.22, z + 0.265, 0.095, 1); [cushion(x + a, y - 0.66, z, 0.15, cloth[j]) for j, a in enumerate((-0.2, 0.2))]
            elif what == "jars": [big_jar(x + a, y - b, r, z, j) for j, (a, b, r) in enumerate(((-0.44, 0.17, 0.13), (-0.16, 0.15, 0.115), (0.10, 0.17, 0.13), (-0.28, 0.42, 0.10)))]; basket(x + 0.42, y - 0.18, z, 0.15)
            else: X = x + (0.30 if i == 0 else -0.10); many([(X, y - 0.25, z + 0.03)], (0.86, 0.46, 0.05), (0x8a7d50,), kind="leather", grain=1.0); [box((0.84, 0.05, 0.004), (X, y - 0.25 + a, z + 0.058), paint(cloth[(i + f) % 3]), 0) for a in (-0.16, 0.16)]; tube([V((X - 0.34, y - 0.42, z + 0.09)), V((X - 0.34, y - 0.08, z + 0.09))], [0.055, 0.055], paint(cloth[(i + f + 1) % 3]), seg=16)
        s.rugs(z, f); s.way(z, f)
        for k, side in s.along(f): X, Y = side * (s.x1 - 0.25), s.y0 + (k + 1) * DEPTH - 0.05; brazier(X, Y, z, 0.10)

    def rugs(s, z, f):
        """The sun, in stone, for the cold months."""
        if f: return s.blanket(z, f, (0x55644c, 0x8a7a4a, 0x6e4430))
        r = 0.34 + 0.07 * min(s.W, 2) + 0.05 * s.H; m = [hue(h) for h in (0x8f7d4c, 0x6f4430, 0x3f5c4e, 0x7c795f, 0x33382c)]
        def draw(u, v): q = np.arctan2(v, u); far = np.hypot(u, v) / r; ray = np.abs((q / 6.283 * 12) % 1 - 0.5) * 2; k = np.select([far < 0.20, far < 0.25, far < 0.36, far < 0.40, far < 0.42 + 0.38 * np.round(ray * 4) / 4, far < 0.84, far < 0.90], [0, 4, 1, 4, 0, 2, 4], 3); return np.array(m)[k] * np.random.default_rng(s.seed).uniform(0.92, 1.06, u.shape)[..., None], 0.004 + 0.006 * (k != 4), far < 1
        s.laid(z, f, 2.05 * r, 2.05 * r, draw, grain=0.2)

    def chimneys(s): return ()
    def roof(s, z):
        """Two broad steps of stone and a flat top with a low rim, where they lie in the sun. A comb of carved slabs stands along its back."""
        m, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.03, (s.y1 - s.y0) / 2 + 0.03; up = 0.20; r = random.Random(s.seed); tops = [(1.0, 1.0, z), (1 - 0.17 / X, 1 - 0.26 / Y, z + up)]
        for i, (a, b, h) in enumerate(tops):
            a, b = a * X, b * Y; box((2 * a - 0.03, 2 * b - 0.03, up), (0, m, h + up / 2), carved(i), 0.012); stonework(STONE, s.seed + i, -a, a, m - b + 0.05, h, up - 0.05, 0.12, up - 0.05, 0.36); [stonework(STONE, s.seed + 7 + i, m - b, m + b, k * (a - 0.05), h, up - 0.05, 0.12, up - 0.05, 0.36, axis=1) for k in (-1, 1)]; n = round(2 * a / 0.42); many([(-a + (j + 0.5) / n * 2 * a, m - b + 0.12, h + up - 0.02) for j in range(n)] + [(k * (a - 0.10), m - b + 0.24 + (j + 0.5) / (2 * n) * (2 * b - 0.24), h + up - 0.02) for k in (-1, 1) for j in range(2 * n)], [(2 * a / n - 0.012, 0.27, 0.06)] * n + [(0.22, (2 * b - 0.24) / (2 * n) - 0.012, 0.06)] * 4 * n, (*PALE, STONE[1]), turn=0.7, seed=s.seed + i, bevel=0.016)
        a, b, h = X - 0.34, Y - 0.50, z + 2 * up; g = np.random.default_rng(s.seed); U, W = np.meshgrid(np.linspace(-a - 0.05, a + 0.05, 60 * s.W), np.linspace(m - b - 0.05, m + b + 0.05, 80 * s.H)); stain = 0.5 + 0.25 * np.sin(2.1 * U + s.seed) + 0.25 * np.sin(1.6 * W + 2 * np.sin(1.3 * U)); crack = np.exp(-(np.abs(np.sin(1.7 * U + 0.8 * np.sin(2.9 * W) + s.seed) + 0.6 * np.sin(2.3 * W + 1.1 * np.sin(3.7 * U))) / 0.020) ** 2); skin(U, W, h + 0.004 + 0.0 * stain, blend(np.tile(hue(0x2b2e1c), (*U.shape, 1)), hue(0x3f4126), stain)); rows = max(2, round(2 * b / 0.62)); F_ = [(u, m - b + (j + 0.5) / rows * 2 * b, w) for j in range(rows) for u, w in spans(r, -a, a, 0.62) if r.random() > 0.04]; many([(u, v, h - 0.008 + r.uniform(-0.008, 0.008)) for u, v, w in F_], [(w - 0.020, 2 * b / rows - 0.026, 0.05) for u, v, w in F_], (0x5b5844, 0x676349, 0x4e4e3c, 0x716b53, 0x5a5f48), turn=0.8, seed=s.seed + 4, bevel=0.018, grain=0.25); [stonework((*PALE, *STONE), s.seed + 20 + k, m - b, m + b, k * a, h - 0.05, 0.16, 0.13, 0.16, 0.30, axis=1, top=lambda v, k=k: h + 0.16 - 0.16 * (math.sin(2.3 * v + 3 * k + s.seed) > 0.72)) for k in (-1, 1)]; stonework((*PALE, *STONE), s.seed + 30, -a, a, m - b, h - 0.05, 0.12, 0.13, 0.12, 0.30, top=lambda v: h + 0.12 - 0.12 * (math.sin(3.1 * v + s.seed) > 0.75))
        e = -(1 if s.seed % 2 == 0 else -1) * a * 0.30; f = m - 0.42 * b; stonework((*PALE, *STONE), s.seed + 40, e - 0.36, e + 0.36, f - 0.44, h - 0.05, 0.13, 0.13, 0.13, 0.26); stonework((*PALE, *STONE), s.seed + 41, e - 0.36, e + 0.36, f + 0.44, h - 0.05, 0.13, 0.13, 0.13, 0.26); [stonework((*PALE, *STONE), s.seed + 42, f - 0.50, f + 0.50, e + k * 0.36, h - 0.05, 0.13, 0.13, 0.13, 0.30, axis=1) for k in (-1, 1)]; box((0.62, 0.78, 0.02), (e, f, h + 0.030), paint(0x100e0a, rough=1.0), 0); [beam((e + k * 0.12, f - 0.10, h - 0.02), (e + k * 0.12, f + 0.36, h + 0.50), 0.045, timber(0x5c4a30), 0.006) for k in (-1, 1)]; [beam((e - 0.16, f - 0.10 + 0.46 * q, h - 0.02 + 0.52 * q), (e + 0.16, f - 0.10 + 0.46 * q, h - 0.02 + 0.52 * q), 0.032, timber(0x6a5739), 0.004) for q in (0.25, 0.5, 0.75)]  # the way up, and the light of the room below
        n = round(2 * a / 0.52); [relief(-a + (j + 0.5) / n * 2 * a, m + b - 0.05, h - 0.06, 2 * a / n - 0.02, 0.52 - 0.18 * abs(2 * (j + 0.5) / n - 1) - (0.16 if (j + s.seed) % 4 == 1 else 0), s.seed + 3 * j, None, 0.20, 0.05) for j in range(n)]; s.shade(h, m, a, b); spots = [(r.uniform(-X, X), m - Y - 0.045, z + up) for _ in range(3 * s.W)] + [(r.uniform(-a, a), m - b - 0.30, z + 2 * up) for _ in range(3 * s.W)]; [hang(u, v, w, r.uniform(0.14, 0.44), s.seed + i, 22) for i, (u, v, w) in enumerate(spots) if abs(u - s.door) > 0.45]
        c = 1100 * s.W * s.H; x, y = g.uniform(-X, X, c), g.uniform(m - Y, m + Y, c); high = np.where((np.abs(x) < a) & (np.abs(y - m) < b), h - 0.03, np.where((np.abs(x) < X - 0.17) & (np.abs(y - m) < Y - 0.26), h, z + up)); ok = np.sin(2.1 * x + s.seed) + np.sin(1.5 * y + 2) + 0.5 * np.sin(5 * x - 3 * y) + g.normal(0, 0.3, c) > 1.25; ivy(np.column_stack([x, y, high + 0.03])[ok], np.tile((0, -0.3, 0.95), (int(ok.sum()), 1)), s.seed, 0.034, VINE)

    def shade(s, h, m, a, b):
        """Poles with palm leaves over them for the noon, jars that catch the rain, and mats."""
        r = random.Random(s.seed); k = -1 if s.seed % 2 else 1; x0, x1 = sorted((k * (a - 0.12), k * (a - 0.12) - k * min(1.05, 0.9 * a))); y0, y1 = m - 0.15 * b, m + 0.62 * b; y1 = min(y1, y0 + 1.7); [beam((x, y, h - 0.05), (x + 0.02, y, h + 0.46), 0.05, timber(0x5c4a30), 0.004) for x in (x0, x1) for y in (y0, y1)]; [beam((x, y0 - 0.12, h + 0.45), (x, y1 + 0.12, h + 0.45), 0.045, timber(0x6a5739), 0.004) for x in (x0, x1)]; n = round((y1 - y0) / 0.13); [frond(np.array(((x0 if i % 2 else x1), y0 - 0.10 + (y1 - y0 + 0.2) * i / n, h + 0.50 + 0.03 * (i % 3))), np.array(((1 if i % 2 else -1), r.uniform(-0.12, 0.12), 0.05)), (x1 - x0) * r.uniform(0.95, 1.15), i, ((0x6a6238, 0x5a5430), (0x77693a, 0x655c34))[i % 2], 0.08) for i in range(n + 1)]
        [big_jar(-k * (a - 0.22 - 0.02 * i), m + b * (0.35 - 0.30 * i), 0.13 - 0.02 * i, h - 0.05, i) for i in range(2)]; many([(-k * (a - 0.62), m - 0.35 * b, h - 0.025)], (0.52, 0.95, 0.03), (0x7d7046,), turn=[(0, 0, 9)], kind="leather", grain=1.0)

    def strew(s, high, seed):
        super().strew(high, seed); P, T_ = s.lying(high, 0.8, seed + 5, 5, 0.12, 0.0); r = random.Random(seed)
        for i, p in enumerate(P[:3 * s.W * s.H]): q = r.uniform(0, 6.283); l = 0.55; e = high(p[0] + l * math.cos(q), p[1] + l * math.sin(q)) - high(p[0], p[1]); frond(p + (0, 0, 0.08), np.array((math.cos(q), math.sin(q), 0.3 * e + 0.08)), l, i, ((0x6a6238, 0x5a5430), (0x77693a, 0x655c34))[i % 2], 0.10)


def frond(at, d, long, seed, hexes, droop=0.0, flat=True):
    """One palm leaf as ribbons: `d` is where it points."""
    from land_tidefolk import ribbon_mesh
    n = 13; side = np.cross(d, (0, 0, 1.0)); side = side / max(np.linalg.norm(side), 1e-6); up = np.cross(side, d); t = np.linspace(0.12, 1, n); mid = at + np.outer(t, d) * long - np.outer(droop * long * t * t, (0, 0, 1.0)); L = []
    for k in (-1, 1): w = 0.34 * long * np.sin(math.pi * np.clip(0.12 + 0.86 * t, 0, 1)) ** 0.7; q = np.linspace(0, 1, 4)[None, :, None]; L.append(mid[:, None] + q * (k * side * w[:, None] + d * w[:, None] * 0.75)[:, None] - q ** 2 * np.array((0, 0, 1.0)) * (w * (0.16 if flat else 0.50))[:, None, None])
    L = np.concatenate(L); half = 0.020 * long / 0.6 * np.array((0.9, 1.0, 0.7, 0.08))[None]; ribbon_mesh(L, half, np.array([hue(hexes[(i + seed) % len(hexes)]) for i in range(len(L))]), tuple(up)); tube([V(at), *[V(p) for p in mid[::4]]], [0.014 * long / 0.6] * 2 + [0.008] * (len(mid[::4]) - 1), paint(0x6a7038), seg=6, n=2)


def big_jar(x, y, r, z=0.0, k=0): lathe([(r * 0.45, 0), (r * 0.92, r * 0.6), (r, r * 1.1), (r * 0.74, r * 1.75), (r * 0.52, r * 1.95), (r * 0.66, r * 2.12), (r * 0.50, r * 2.10), (0, r * 1.7)], paint(CLAY_[k % 3], kind="ashlar"), 32, (x, y, z), raw=True); [tube([V((x + rr * r * math.cos(q), y + rr * r * math.sin(q), z + h * r)) for q in np.linspace(0, 6.283, 30)], [r * 0.045] * 30, paint((0x86826b, 0x2f5c4e)[(k + j) % 2]), seg=6, n=1) for j, (rr, h) in enumerate(((1.0, 1.02), (0.94, 1.32)))]
def bowl(x, y, z, r, k=0): lathe([(r * 0.4, 0), (r, r * 0.55), (r * 0.92, r * 0.55), (0, r * 0.2)], paint(CLAY_[k % 3]), 24, (x, y, z), raw=True); g = random.Random(k); [ball((x + g.uniform(-0.45, 0.45) * r, y + g.uniform(-0.45, 0.45) * r, z + r * 0.55), r * 0.26, paint((0x8a3a22, 0xa07a2a, 0x5a6a2a)[i % 3], rough=0.5)) for i in range(7)]
def cushion(x, y, z, r, hex): ball((x, y, z + 0.045), (r, r, 0.05), paint(hex, kind="leather", grain=0.3))
def basket(x, y, z, r, fruit=True):
    lathe([(r * 0.80, 0), (r, r * 0.6), (r * 1.04, r * 1.0), (r * 0.92, r * 1.0), (0, r * 0.55)], paint(0x7a6a40, kind="leather", grain=0.95), 28, (x, y, z), wobble=lambda q, k: 1 + 0.025 * math.sin(22 * q), raw=True); g = random.Random(int(x * 90))
    if fruit: [ball((x + math.cos(i * 2.4) * r * 0.6 * math.sqrt(i / 13), y + math.sin(i * 2.4) * r * 0.6 * math.sqrt(i / 13), z + r * (1.12 - 0.022 * i)), r * 0.21, paint((0x9a4a22, 0xa8802a, 0x5f7a2c)[g.randrange(3)], rough=0.45)) for i in range(14)]
def brazier(x, y, z, r): lathe([(r * 0.7, 0), (r * 0.35, r * 0.5), (r * 0.35, r * 1.6), (r, r * 2.2), (r * 0.9, r * 2.3), (0, r * 2.05)], gold(0.5), 24, (x, y, z), raw=True); embers(x, y, z + r * 2.0, r * 0.88, r * 0.88, r * 0.45, 60, 7 + int(abs(x) * 50), 0.8)


class Temple(StoneHut):
    """A house for the sun: the same walls under a roof of steps, with a stair for those who bring it something."""
    door_at, panes = (0, 1, 1), ((-1, 0, 1),)
    def roof(s, z):
        m, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.03, (s.y1 - s.y0) / 2 + 0.03; n, up = 4, (RISE - 0.10) / 4
        for i in range(n):
            k = 1 - 0.21 * i; a, b = X * k, Y * k; box((2 * a - 0.03, 2 * b - 0.03, up), (0, m, z + (i + 0.5) * up), carved(1), 0.012); front = m - b; stonework(STONE, s.seed + i, -a, a, front + 0.05, z + i * up, up - 0.055, 0.12, up / 2, 0.32); box((2 * a + 0.05, 2 * b + 0.05, 0.055), (0, m, z + (i + 1) * up - 0.022), paint(PALE[i % 3], kind="ashlar", grain=0.1), 0.014)
            q = max(2, round(2 * a / 0.30)); many([(x, y, z + (i + 1) * up + 0.002) for x in -a + (np.arange(q) + 0.5) / q * 2 * a for y in (np.arange(max(2, round(2 * b / 0.45))) + 0.5) / max(2, round(2 * b / 0.45)) * 2 * b + m - b], (2 * a / q - 0.012, 2 * b / max(2, round(2 * b / 0.45)) - 0.012, 0.016), (*PALE, STONE[3], STONE[1]), seed=s.seed + i, bevel=0.004)
        for i in range(2 * n): t = i / 2; y1 = m - Y * (1 - 0.21 * math.floor(t)) - 0.02 + (0.21 * Y * 0.5 if i % 2 else 0); box((0.62, 0.26, up / 2 + 0.02), (0, y1 + 0.02, z + (i + 0.5) * up / 2 + 0.018), paint(PALE[i % 3], kind="ashlar"), 0.010)
        brazier(0, m, z + n * up, 0.17); r = random.Random(s.seed); [hang(x, m - Y * (1 - 0.21 * i) - 0.045, z + (i + 1) * up, r.uniform(0.12, up + 0.06), s.seed + 7 * i + j, 16) for i in range(n) for j in range(3 * s.W - i) for x in (r.uniform(-0.93, 0.93) * X * (1 - 0.21 * i),) if abs(x) > 0.40]
        g = np.random.default_rng(s.seed); c = 900 * s.W * s.H; x, y = g.uniform(-X, X, c), g.uniform(m - Y, m + Y, c); d = np.maximum(np.abs(x) / X, np.abs(y - m) / Y); i = np.clip(np.floor((1 - d) / 0.21), 0, n - 1); ok = (np.sin(2.1 * x + s.seed) + np.sin(1.5 * y + 2) + g.normal(0, 0.3, c) > 1.05) & (np.abs(x) > 0.4); ivy(np.column_stack([x, y, z + (i + 1) * up + 0.03])[ok], np.tile((0, -0.3, 0.95), (int(ok.sum()), 1)), s.seed, 0.034, VINE)


class SunTower(StoneHut):
    """One room on each floor, and a fire on top that is not allowed to go out."""
    def bays(s, f, back=False): return [0.16] if back else super().bays(f)
    def roof(s, z):
        m, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.04, (s.y1 - s.y0) / 2 + 0.04
        for i, (k, h) in enumerate(((1.0, 0.0), (0.80, 0.17), (0.60, 0.34))): box((2 * X * k, 2 * Y * k, 0.13), (0, m, z + h + 0.065), carved(i), 0.012); box((2 * X * k + 0.05, 2 * Y * k + 0.05, 0.05), (0, m, z + h + 0.15), paint(PALE[i], kind="ashlar"), 0.012)
        [aim(lathe([(0.05, 0), (0.06, 0.12), (0.02, 0.26), (0, 0.27)], carved(3), 12, raw=True), (a * (X - 0.10), m + b * (Y - 0.14), z + 0.16), (a * 0.25, b * 0.25, 1)) for a in (-1, 1) for b in (-1, 1)]; brazier(0, m, z + 0.50, 0.20); r = random.Random(s.seed); [hang(x, m - Y - 0.045, z + 0.12, r.uniform(0.2, 0.55), i) for i, x in enumerate((-0.52, -0.38, 0.30, 0.55))]
    def inside(s, z, f): y = s.y1 - WALL; s.way(z, f); big_jar(s.x1 - 0.27, y - 0.17, 0.12, z, f); cushion(0.05, y - 0.55, z, 0.14, (0x7a4a30, 0x3f6a58, 0x7a6a38)[f % 3])


# ---------------------------------------------------------------- what grows

def palm(x, y, high, seed, fronds=12, long=0.80, hexes=PALM, nuts=True):
    """A ringed trunk that leans a little, and a crown of arching leaves."""
    rnd = random.Random(seed); lean = rnd.uniform(-0.12, 0.12); t = np.linspace(0, 1, 26); P = [V((x + lean * a * a, y + 0.03 * math.sin(3 * a), (high - 0.35) * a - 0.02)) for a in t]; tube(P, [(0.052 - 0.020 * a) * (1.10 if i % 2 else 0.95) + 0.03 * max(0, 0.06 - a) * 10 for i, a in enumerate(t)], paint(0x64553c, kind="leather", grain=0.9), seg=14, n=1); top = np.array(P[-1])
    dead = rnd.randint(2, 4); blow = rnd.uniform(0, 6.283)
    for i in range(fronds): q = i * 2.399 + seed + rnd.uniform(-0.45, 0.45); q += 0.35 * math.sin(blow - q); e = 0.75 - 0.95 * (i / fronds); d = np.array((math.cos(q) * math.cos(e), math.sin(q) * math.cos(e), math.sin(e))); frond(top, d / np.linalg.norm(d), long * rnd.uniform(0.62, 1.18), i, hexes[i % 3] if i < fronds - dead else (0x6a5a34, 0x584a2c), rnd.uniform(0.28, 0.85), False)
    nuts and [ball(top + (0.06 * math.cos(q), 0.06 * math.sin(q) - 0.02, -0.05), (0.036, 0.036, 0.044), paint(0x5a4a26 if q < 3 else 0x7a6a30, rough=0.6)) for q in np.arange(5) * 1.2566]


def giant(x, y, high, seed, **look):
    """A jungle tree: buttress roots, a bare trunk, a crown like an umbrella, and vines down to where one can grasp them."""
    tree(x, y, high, seed, **{**dict(greens=(0x1f3a1c, 0x305226, 0x487038), bark=0x6a6250, spread=0.25, clear=0.58, thick=0.030), **look}); rnd = random.Random(seed); bark = paint(0x6a6250, kind="leather", grain=0.9); [tube([V((x + 0.02 * math.cos(q), y + 0.02 * math.sin(q), 0.42)), V((x + 0.10 * math.cos(q), y + 0.10 * math.sin(q), 0.13)), V((x + 0.24 * math.cos(q), y + 0.24 * math.sin(q), -0.01))], [(0.022, 0.05), (0.018, 0.05), (0.010, 0.02)], bark, seg=8) for q in np.arange(5) * 1.2566 + seed]; [hang(x + rnd.uniform(-0.42, 0.42), y - rnd.uniform(0.0, 0.25), high * rnd.uniform(0.66, 0.74), high * rnd.uniform(0.20, 0.42), seed + i, 30) for i in range(5)]


def plume(x, y, size, seed, n=9): big_leaves([(x, y, 0.01, i * 2.399 + seed, size * (1 - 0.35 * (i % 3) / 3)) for i in range(n)], (0x2c4c24, 0x3a5e2c, 0x4a6f36), seed, 1, 0.42)
def forest(): woods(((giant, -0.36, 0.62, 2.95), (palm, 0.44, 0.88, 3.00), (palm, 0.50, -0.24, 2.10, dict(long=0.62))), 133, (), (), JUNGLE); plume(-0.52, -0.44, 0.36, 1); plume(0.10, 0.10, 0.30, 2)
def forest_2(): woods(((palm, -0.44, 0.52, 2.75), (palm, 0.12, 0.95, 3.20), (palm, 0.55, 0.36, 2.60, dict(long=0.66)), (palm, -0.12, -0.26, 2.00, dict(long=0.60))), 134, (), (), JUNGLE); plume(0.56, -0.48, 0.32, 3); plume(-0.60, -0.42, 0.26, 4)
def forest_3(): woods(((giant, 0.34, 0.80, 3.10), (palm, -0.48, 0.60, 2.55)), 135, (), (), JUNGLE); [plume(x, y, r, i) for i, (x, y, r) in enumerate(((-0.42, -0.34, 0.46), (0.40, -0.36, 0.42), (0.02, 0.02, 0.38), (0.66, 0.20, 0.28)))]
def maize(front=False): wheat(front, (0x3a5a26, 0x4a6c30, 0x5c7e3c), 0.88, 2300, 59, ears=(0x8a7030, 0x9a7f3a, 0x6f5a2a), big=1.8)
def broad_hedge(sides): hedge(sides, (0x23401f, 0x37592a, 0x527838), (0x9a4a3a, 0.050))
def vine_wall(sides):
    wall(sides, ((0x5e6153, 0x6a6d5d, 0x54574a, 0x727463, 0x62644f), (0x7a7762, 0x86826b, 0x6f6c58), (0x474a3c, 0x505344, 0x3f4235)))


def glyph_arm(axis, way, reach):
    """A low wall of big blocks with a key cut into every other one, round stones along its top."""
    L = reach or LENGTH[axis] / 2; put = lambda u, v, z, size, mat, b=0.0: box(size if axis == 0 else (size[1], size[0], size[2]), along(axis, u * way, v, z), mat, b); put(L / 2, 0, 0.05, (L + 0.004, 0.31, 0.13), carved(2)); step = LENGTH[axis] / 2 / (2 if axis == 0 else 3); n = 2 if axis == 0 else 3
    for i in range(n):
        u = (i + 0.5) * step
        if u - step / 2 > L: continue
        w = min(step - 0.012, L - (i * step)); w > 0.02 and put(i * step + w / 2, 0, 0.27, (w, 0.24, 0.33), carved(i + axis), 0.018)
        if axis == 0 and u + 0.12 < L: key(u * way, -0.125, 0.27, 0.19, paint(0x3a3d30), 1 if i % 2 else -1)
    put(L / 2, 0, 0.455, (L + 0.004, 0.29, 0.06), paint(PALE[0], kind="ashlar"), 0.0); [ball(tuple(along(axis, u * way, 0, 0.515)), (0.062, 0.062, 0.050), carved(3)) for i in range(2 * n) for u in ((i + 0.5) * step / 2,) if u + 0.05 < L]; grass_line(axis, 0, (L + 0.03) * way, 0.17, 150, 390 + 2 * axis + way)


def glyph_middle(sides):
    if not straight(sides) or not sides:
        for x in ((-0.42, 0.42) if not sides else (0,)): box((0.32, 0.32, 0.54), (x, 0, 0.26), carved(1), 0.02); box((0.38, 0.38, 0.07), (x, 0, 0.555), paint(PALE[1], kind="ashlar"), 0.016); relief(x, -0.17, 0.08, 0.30, 0.42, int(5 * x) + 3, ("claw", "face")[x > 0], 0.05, 0.035)


# ---------------------------------------------------------------- what lies about

def head(x, y, s, seed, sunk=0.0, turn=0, kind="face"):
    """The head of a lizard king, cut from one block, as they still make them for everyone who wins twice. The rain has been at it longer than the masons."""
    a = math.radians(turn); at = lambda u, v: (x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a))); m = paint(STONE[seed % 4], kind="ashlar", grain=0.25); o = place(boulder((0, 0, 0), (0.56 * s, 0.50 * s, 0.62 * s), seed, m, 1.0, 0.10, 9), (*at(0, 0.22), 0.52 * s - sunk), (0, 0, turn)); return [o, relief(*at(0, -0.20), -0.04 * s - sunk, 0.98 * s, 1.12 * s, seed, kind, 0.46 * s, 0.13 * s, turn=turn, lean=-7, round_=0.42, worn=0.55)]


def king(seed=78): head(0.0, 0.22, 1.02, seed, 0.06, 14); r = random.Random(seed); [hang(x, y, z, l, i, 26) for i, (x, y, z, l) in enumerate(((-0.36, -0.10, 0.92, 0.5), (0.20, -0.20, 0.88, 0.32), (0.45, -0.02, 0.92, 0.62)))]; plume(-0.56, -0.26, 0.30, 1); plume(0.60, -0.16, 0.26, 2); grass_round(((-0.3, 0.0, 0.25), (0.3, 0.05, 0.28), (0.05, -0.38, 0.25)), seed)
def wet_rocks(): rocks_group(STONE[:3], 87, rock=karst, at=((0.18, 0.20, 0.50, (0.44, 0.36, 1.00)), (-0.40, 0.14, 0.30, (0.32, 0.30, 0.66)), (-0.10, -0.24, 0.14, (0.28, 0.22, 0.34)), (0.62, -0.10, 0.10, (0.17, 0.17, 0.30)))); bpy.context.view_layer.update(); moss_on(rocks_in(), 380, (0x33502a, 0x426636, 0x557c44), 5, 0.040, 0.05); plume(0.50, -0.36, 0.26, 3)
def stele(seed=79):
    """A standing stone that tells of a victory, or of a very large meal. The signs are the same."""
    box((0.86, 0.46, 0.14), (0, 0.16, 0.05), carved(2), 0.03); box((0.66, 0.30, 1.32), (0, 0.18, 0.74), carved(1), 0.035); box((0.74, 0.36, 0.10), (0, 0.18, 1.42), paint(PALE[0], kind="ashlar"), 0.025); relief(0, 0.02, 0.88, 0.62, 0.52, seed, "profile", 0.07, 0.045); d = paint(0x3a3d30)
    for j in range(3): [key((i - 1) * 0.185, 0.026, 0.80 - 0.20 * j, 0.135, d, 1 if (i + j) % 2 else -1) if (i * 2 + j) % 3 else ball(((i - 1) * 0.185, 0.030, 0.80 - 0.20 * j), (0.055, 0.02, 0.055), d) for i in range(3)]
    hang(-0.30, 0.0, 1.42, 0.75, 1, 34); hang(0.33, 0.0, 1.42, 0.45, 2, 24); bowl(-0.18, -0.24, 0, 0.11, 0); bowl(0.16, -0.28, 0, 0.09, 1); many([(0.52, -0.14, 0.05), (0.62, 0.10, 0.06), (-0.58, -0.05, 0.05)], (0.20, 0.15, 0.12), STONE, turn=22, seed=3, bevel=0.02); grass_round(((-0.35, 0.02, 0.18), (0.38, 0.05, 0.2), (0, -0.08, 0.3)), seed)


def jars(seed=1): [big_jar(x, y, r, 0, i) for i, (x, y, r) in enumerate(((-0.46, 0.16, 0.20), (-0.02, 0.22, 0.22), (0.42, 0.16, 0.19), (-0.24, -0.20, 0.13), (0.62, -0.16, 0.12)))]; bowl(0.18, -0.24, 0, 0.12, 2); grass_round(((-0.46, 0.12, 0.2), (-0.02, 0.18, 0.22), (0.42, 0.12, 0.19), (-0.24, -0.22, 0.14), (0.62, -0.18, 0.13), (0.18, -0.26, 0.12)), 91)
def market(seed=2): basket(-0.44, 0.12, 0, 0.21); basket(0.02, 0.18, 0, 0.19); basket(0.42, 0.06, 0, 0.17); [frond(np.array((x, y, 0.03)), np.array((math.cos(q), math.sin(q), 0.0)), 0.55, i, (0x5a6a2c, 0x6a7034)) for i, (x, y, q) in enumerate(((-0.60, -0.28, 0.1), (0.05, -0.34, 0.35)))]; [ball((x, y, 0.055), (0.060, 0.055, 0.055), paint((0x9a4a22, 0xa8802a, 0x5a4a26)[i % 3], rough=0.5)) for i, (x, y) in enumerate(((-0.30, -0.24), (-0.14, -0.30), (0.24, -0.25), (0.36, -0.34), (0.60, -0.20)))]; grass_round(((-0.44, 0.08, 0.2), (0.02, 0.14, 0.2), (0.42, 0.02, 0.18)), 92)
def tribute(seed=3):
    """What the last village gave, sorted: feathers, jade, and gold that was somebody's ears."""
    box((0.60, 0.40, 0.24), (-0.36, 0.14, 0.13), carved(1), 0.03); relief(-0.36, -0.09, 0.02, 0.54, 0.22, 3, "coil", 0.06, 0.03); g = random.Random(seed); [ball((-0.36 + g.uniform(-0.22, 0.22), 0.14 + g.uniform(-0.12, 0.12), 0.27), g.uniform(0.022, 0.040), gold() if i % 3 else jade()) for i in range(34)]; big_jar(0.16, 0.20, 0.17, 0, 1); hexes = (0x3a6a8a, 0x8a3a2a, 0x3f7a4a, 0x9a7a2a)
    for i in range(12): a = (i - 5.5) * 0.13; frond(np.array((0.16 + 0.02 * a, 0.20, 0.34)), np.array((math.sin(a), 0.1, math.cos(a))), 0.42, i, (hexes[i % 4],))
    lathe([(0.0, -0.022), (0.17, -0.022), (0.19, 0.0), (0.17, 0.022), (0.10, 0.030), (0, 0.045)], gold(), 36, raw=True); o = bpy.context.scene.objects[-1]; aim(o, (0.55, 0.05, 0.18), (0.15, -0.9, 0.42)); [ball((x, y, 0.03), 0.030, jade()) for x, y in ((0.40, -0.24), (0.50, -0.30), (0.30, -0.30))]; grass_round(((-0.36, 0.0, 0.3), (0.16, 0.16, 0.17), (0.55, 0.05, 0.16)), 93)


def shed_skin(seed=1): cluster(90, 0.7, 0.8, seed, JUNGLE, 0.07); n = 26; t = np.linspace(0, 1, n); P = [V((-0.24 + 0.48 * a, 0.07 * math.sin(7 * a), 0.020)) for a in t]; tube(P, [(0.040 * math.sin(math.pi * min(1, 0.12 + 0.86 * a)) ** 0.6 * (1.08 if i % 2 else 0.94), 0.012) for i, a in enumerate(t)], paint(0x8a8a68, rough=0.4), seg=10, n=1)  # what someone grew out of
def eggs_(seed=2): cluster(150, 0.7, 0.8, seed, (0x5a5a30, 0x6a6638, 0x3a5a2a), 0.10); [ball((x, y, 0.05), (0.050, 0.050, 0.062), paint((0x8d8a70, 0x7f8468)[i % 2], rough=0.6)) for i, (x, y) in enumerate(((-0.06, 0.03), (0.05, 0.05), (0.0, -0.07), (0.10, -0.05), (-0.10, -0.08)))]
def orchid(seed=3): plume(0, 0, 0.20, seed, 7); g = random.Random(seed); m = paint(0x55682f); [(tube([V((0, 0, 0.02)), V((a * 0.5, 0.0, 0.16)), V((a, -0.02, 0.22))], [0.006, 0.005, 0.004], m, seg=6), flower_((a, -0.03, 0.22), 0.034, i)) for i, a in enumerate((-0.10, 0.02, 0.12))]
def flower_(at, r, k=0): x, y, z = at; [ball((x + r * math.cos(q), y - 0.004, z + r * math.sin(q)), (r * 0.62, r * 0.22, r * 0.62), paint((0x9a5a6a, 0xa8854a, 0x8a5a7a)[k % 3])) for q in np.arange(5) * 1.2566 + 1.57]; ball((x, y - 0.012, z), r * 0.32, paint(0x9a7a2a))
def shard_head(seed=4): cluster(100, 0.7, 0.8, seed, JUNGLE, 0.08); relief(0.0, 0.05, -0.05, 0.42, 0.34, 6, "face", 0.14, 0.05, turn=16, lean=-24); many([(0.20, -0.08, 0.03), (-0.20, -0.06, 0.03)], (0.10, 0.08, 0.06), STONE, turn=25, seed=2)
def broken_jar(seed=5): cluster(80, 0.7, 0.8, seed, JUNGLE, 0.07); o = lathe([(0.055, 0), (0.115, 0.08), (0.125, 0.14), (0.10, 0.20), (0.09, 0.20), (0.115, 0.14), (0.0, 0.03)], paint(CLAY_[1], kind="ashlar"), 28, raw=True); aim(o, (-0.06, 0.02, 0.09), (0.85, -0.35, 0.05)); many([(0.17, -0.05, 0.02), (0.12, 0.10, 0.02), (0.22, 0.04, 0.02)], (0.08, 0.06, 0.018), CLAY_, turn=20, seed=3)


# ---------------------------------------------------------------- big things

def heads(seed=101):
    """Two kings side by side, up to their chins in the ground. Both were asked to share."""
    p = plot(2, 2); patch(2.8, 4.7, (0x26301a, 0x343c20, 0x3a3f24), seed, 4800, 0.05, shape=lambda u, v: (u, v + p.mid)); head(-0.60, p.mid + 0.75, 1.42, seed, 0.10, 10); head(0.66, p.mid - 0.25, 1.10, seed + 3, 0.26, -16, "sun"); [plume(x, p.y0 + v, r, i) for i, (x, v, r) in enumerate(((-1.10, 0.75, 0.40), (-0.35, 0.45, 0.34), (1.15, 0.55, 0.34), (0.35, 0.35, 0.26)))]; [hang(x, y, z, l, i, 34) for i, (x, y, z, l) in enumerate(((-1.02, p.mid + 0.28, 1.05, 0.75), (-0.20, p.mid + 0.22, 1.10, 0.6), (1.05, p.mid - 0.45, 0.80, 0.5)))]; palm(1.12, p.y1 - 0.55, 2.2, 3, long=0.62); ring_grass(p, seed, 110)


def pyramid(seed=102):
    """A temple of five steps, with a stair up the middle, a fire at the top, and the forest halfway up."""
    p = plot(3, 2); n, up = 5, 0.34; X, Y, m = p.x - 0.08, p.deep - 0.22, p.mid + 0.10; r = random.Random(seed)
    for i in range(n):
        k = 1 - 0.165 * i; a, b = X * k, Y * k; box((2 * a - 0.02, 2 * b - 0.02, up), (0, m, (i + 0.5) * up), carved(1), 0.01); stonework(STONE, seed + i, -a, a, m - b + 0.05, i * up - (0.02 if i == 0 else 0), up - 0.05, 0.12, up / 2, 0.36); [stonework(STONE, seed + 9 + i, m - b, m + b, k_ * (a - 0.05), i * up, up - 0.05, 0.12, up / 2, 0.36, axis=1) for k_ in (-1, 1)]; box((2 * a + 0.04, 2 * b + 0.04, 0.055), (0, m, (i + 1) * up - 0.022), paint(PALE[i % 3], kind="ashlar", grain=0.1), 0.014)
        q = round(2 * a / 0.36); w = max(2, round(2 * b / 0.5)); many([(x, y, (i + 1) * up + 0.002) for x in -a + (np.arange(q) + 0.5) / q * 2 * a for y in m - b + (np.arange(w) + 0.5) / w * 2 * b], (2 * a / q - 0.014, 2 * b / w - 0.014, 0.016), (*PALE, STONE[3], STONE[1]), seed=seed + i, bevel=0.004)
    for i in range(2 * n): y1 = m - Y * (1 - 0.165 * (i // 2)) + (0.165 * Y * 0.5 if i % 2 else 0); box((0.80, 0.34, up / 2 + 0.02), (0, y1 + 0.02, (i + 0.5) * up / 2), paint(PALE[i % 3], kind="ashlar"), 0.012)
    [(box((0.16, 0.30, up * 0.9), (k * 0.50, m - Y * (1 - 0.165 * i) - 0.02, (i + 0.5) * up), carved(3), 0.02), ) for i in range(n) for k in (-1, 1)]; [relief(k * 1.18, m - Y - 0.03, 0.0, 0.86, up * (1.9 if k < 0 else 1.5), 7 + k, ("profile", "face")[k > 0], 0.14, 0.06) for k in (-1, 1)]; brazier(0, m, n * up, 0.22)
    g = np.random.default_rng(seed); c = 9000; x, y = g.uniform(-X, X, c), g.uniform(m - Y, m + Y, c); d = np.maximum(np.abs(x) / X, np.abs(y - m) / Y); i = np.clip(np.floor((1 - d) / 0.165), 0, n - 1); ok = (np.sin(1.9 * x + seed) + np.sin(1.5 * y + 2) + g.normal(0, 0.3, c) > 0.85) & (np.abs(x) > 0.62); ivy(np.column_stack([x, y, (i + 1) * up + 0.03])[ok], np.tile((0, -0.3, 0.95), (int(ok.sum()), 1)), seed, 0.038, VINE); [hang(x, m - Y * (1 - 0.165 * j) - 0.05, (j + 1) * up, r.uniform(0.15, 0.32), 9 * j + e, 20) for j in range(n) for e in range(6) for x in (r.uniform(-0.95, 0.95) * X * (1 - 0.165 * j),) if abs(x) > 0.66]
    [plume(x, p.y0 + 0.30, 0.34, i) for i, x in enumerate((-1.75, -0.75, 0.80, 1.80))]; ring_grass(p, seed, 100)


def ball_court(seed=103):
    """The old court. The ring is still up there, the ball lies where it fell."""
    p = plot(3, 3); m = p.mid; X, Y = p.x - 0.06, p.deep - 0.16; rnd = random.Random(seed); g = np.random.default_rng(seed); at, edge = [], 0
    for y in np.arange(m - Y + 0.75, m + Y - 0.3, 0.46): [at.append((x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05))) for x in np.arange(-0.82, 0.9, 0.41) if rnd.random() < 0.80]
    many(at, [(rnd.uniform(0.30, 0.44), rnd.uniform(0.34, 0.50), 0.14) for _ in at], (STONE[0], STONE[2], STONE[3], 0x5d5c49), seed=seed, bevel=0.03, turn=5.0); patch(2.6, 6.6, (0x26301a, 0x343c20, 0x3a3f24), seed, 7000, 0.05, shape=lambda u, v: (u, v + m))
    ruin = lambda k, high: lambda v: high * (0.90 + 0.10 * math.sin(1.7 * v + 2 * k) + 0.06 * math.sin(5.1 * v + k)) - (0.62 * math.exp(-((v - m - 1.0 * k) / 0.45) ** 2))
    for k in (-1, 1):  # each side: a wall as high as two fighters, thick as a man is tall, and a bench before it that is already a wall
        for i, (off, w, high) in enumerate(((0.24, 0.48, 1.95), (0.68, 0.40, 1.05))):
            x, top = k * (X - off), ruin(k + i, high); n = 16; V_ = np.linspace(m - Y + 0.05, m + Y - 0.05, n + 1); [box((w - 0.10, V_[j + 1] - V_[j] + 0.01, h), (x, (V_[j] + V_[j + 1]) / 2, h / 2), carved(2), 0) for j in range(n) for h in (top((V_[j] + V_[j + 1]) / 2) - 0.14,)]; stonework(STONE, seed + i + 5 * k, m - Y, m + Y, x - k * (w / 2 - 0.05), 0, high * 1.15, 0.14, 0.21, 0.42, axis=1, top=top); stonework((*PALE, *STONE), seed + i + 9 * k, x - w / 2, x + w / 2, m - Y + 0.05, 0, high * 1.1, 0.16, 0.21, 0.24, top=lambda u, top=top: top(m - Y))
            [many([(x + rnd.uniform(-0.05, 0.05) , V_[j] + (V_[1] - V_[0]) / 2, top(V_[j] + 0.2) - 0.09)], (w + 0.03, V_[1] - V_[0] - 0.02, 0.15), (PALE[j % len(PALE)], STONE[j % 4]), turn=2.0, seed=j, bevel=0.03) for j in range(n)]
        relief(k * (X - 0.46), m - Y - 0.05, 0, 0.94, 1.30 + 0.12 * k, seed + k, ("profile", "face")[k > 0], 0.26, 0.09, worn=0.6, round_=0.36)
        aim(lathe([(0.13, -0.07), (0.27, -0.06), (0.29, 0.0), (0.27, 0.06), (0.13, 0.07), (0.11, 0.0), (0.13, -0.07)], paint(PALE[1], kind="ashlar", grain=0.2), 36, raw=True), (k * (X - 0.66), m + 0.15, 1.42), (0.0, 1, 0.12))  # the ring, out from the wall, on its edge
        [hang(k * (X - rnd.uniform(0.1, 0.45)), m - Y - 0.10, 1.7, rnd.uniform(0.3, 0.8), i + 3 * k + 3, 34) for i in range(3)]
    top = lambda u: 1.95 - 0.35 * abs(u) - 0.12 * math.sin(5 * u); stonework(STONE, seed, -1.0, 1.0, m + Y - 0.30, 0.0, 2.1, 0.20, 0.21, 0.40, top=top); box((1.9, 0.34, 1.45), (0, m + Y - 0.16, 0.72), carved(2), 0.02); relief(0.0, m + Y - 0.44, 0.45, 1.05, 1.10, seed + 5, "sun", 0.16, 0.08, worn=0.4); [box((1.7 - 0.3 * i, 0.30, 0.20), (0, m + Y - 0.58 - 0.24 * (2 - i), 0.10 + 0.17 * i), carved(i), 0.03) for i in range(3)]
    stonework(STONE, seed + 3, -0.92, 0.92, m - Y + 0.10, 0, 0.62, 0.30, 0.20, 0.36, top=lambda u: 0.60 - 0.34 * math.exp(-((u - 0.2) / 0.28) ** 2)); [boulder((x, m + v, 0.06), (s_ * 1.2, s_, s_), i, carved(i), 1.0) for i, (x, v, s_) in enumerate(((0.62, -1.9, 0.20), (0.30, -2.25, 0.14), (-0.66, 0.9, 0.22), (-0.35, 1.25, 0.12), (0.7, 1.9, 0.18), (0.15, -3.45, 0.16)))]; boulder((-0.25, m - 0.9, 0.17), 0.21, 5, carved(3), 1.0, 0.05, 0)
    c = 6000; x, y = g.uniform(-0.95, 0.95, c), g.uniform(m - Y, m + Y, c); ok = np.sin(2.9 * x + 1) + np.sin(1.3 * y + 2) + g.normal(0, 0.3, c) > 0.75; ivy(np.column_stack([x, y, 0.10 + 0 * x])[ok], np.tile((0, -0.2, 1.0), (int(ok.sum()), 1)), seed, 0.042, VINE); [plume(x, m + v, r, i) for i, (x, v, r) in enumerate(((-0.75, -2.6, 0.34), (0.72, -0.4, 0.36), (-0.70, 2.0, 0.34), (0.45, -2.95, 0.26)))]
    for k in (-1, 1): c = 3600; x, y = k * (X - g.uniform(0, 0.9, c)), g.uniform(m - Y, m + Y, c); h = np.array([ruin(k + i, (1.95, 1.05)[i])(v) for i, v in zip((np.abs(x) < X - 0.48).astype(int), y)]); ok = np.sin(3.1 * y + k) + np.sin(4 * x) + g.normal(0, 0.35, c) > 0.95; ivy(np.column_stack([x, y, h + 0.02])[ok], np.tile((0, -0.2, 1.0), (int(ok.sum()), 1)), seed + k, 0.042, VINE)
    palm(-0.30, p.y1 - 0.12, 2.9, 5, long=0.72); ring_grass(p, seed, 100)


def idol_cart(seed=104):
    """A dugout with a king's head in it, waiting for the river to rise, or for someone to ask where it goes."""
    from land_tidefolk import hull
    hull((0, 0.08, 0.02), 2.6, 0.40, 0.30, seed, hexes=(0x5c4a30, 0x6a5739, 0x4e3f28), rows=3, sheer=0.16, thick=0.05); box((2.0, 0.50, 0.03), (0, 0.08, 0.12), timber(0x4a3a26), 0); head(-0.15, 0.10, 0.62, seed, -0.13, 8, kind="profile"); big_jar(0.52, 0.06, 0.13, 0.13, 1); basket(0.80, 0.08, 0.14, 0.12); [tube([V((-0.44 + 0.55 * k, -0.22, 0.34)), V((-0.15 + 0.1 * k, -0.10, 0.80)), V((-0.05 + 0.35 * k, 0.36, 0.34))], [0.014] * 3, paint(0x7a6a44, kind="leather", grain=0.6), seg=8) for k in (0, 1)]; [beam((-0.9, -0.62 - 0.1 * i, 0.03), (0.35, -0.70 + 0.12 * i, 0.04), 0.035, timber(0x6a5739)) for i in (0, 1)]; [ball((0.40, -0.68 + 0.22 * i, 0.035), (0.16, 0.07, 0.02), timber(0x6a5739)) for i in (0, 1)]; plume(1.10, -0.50, 0.28, 2); grass_round(((-0.8, -0.18, 0.2), (0.0, -0.25, 0.3), (0.8, -0.18, 0.2)), seed)


KNOLL = dict(rock=karst, turf=(0x2b4620, 0x3a5a2a, 0x4f7036, 0x648444), soil_=(0x47341f, 0x5f492d), stone=STONE[:3])
pile = lambda W, H, high, seed, peaks=(), **k: massif(W, H, high, seed, STONE, karst, moss=(0x33502a, 0x426636, 0x557c44), **k)
def draped(W, H, seed):
    """The crown of a jungle giant, with vines over its edge."""
    from big import great_tree
    great_tree(W, H, greens=GIANT["greens"], bark=GIANT["bark"], seed=seed); p = plot(W, H); r = random.Random(seed); at = lambda u, v, w: crown_at(p, u, v, w)
    for i in range(7 * W): q = r.uniform(3.4, 6.0); a = at(0.82 * math.cos(q), 0.80 * math.sin(q), 0.62); hang(a[0], a[1] - 0.05, a[2], r.uniform(0.35, 0.8), seed + i, 38)


def crown_at(p, u, v, w): from big import UPWARDS, TOWARDS, sheet_deep; B = (p.y1 - p.y0) / 2 * sheet_deep() + 0.14; z = B * UPWARDS[2] + 0.30; return np.array((0, (p.mid * sheet_deep() - z * UPWARDS[2]) / sheet_deep(), z)) + u * (p.x + 0.14) * np.array((1.0, 0, 0)) + v * B * UPWARDS + w * 1.15 * TOWARDS
GIANT = dict(greens=(0x1c3519, 0x2c4c23, 0x426a34), bark=0x6a6250, ground=(0x26301a, 0x343c20, 0x3a3f24, 0x4a4a26))
BIG = {"rocks-2x1": lambda: pile(2, 1, 1.0, 121, peaks=((-0.35, 0.2, 1.0), (0.5, 0.1, 0.8))), "rocks-2x2": lambda: pile(2, 2, 1.55, 123, peaks=((0.15, 0.35, 1.0), (-0.55, 0.05, 0.72))), "rocks-2x2b": heads, "rocks-3x2": lambda: pile(3, 2, 1.7, 125, peaks=((-0.40, 0.30, 1.0), (0.45, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": pyramid, "rocks-3x3": lambda: pile(3, 3, 2.0, 128, peaks=((-0.10, 0.35, 1.0), (0.60, 0.05, 0.62), (-0.60, -0.25, 0.55))), "rocks-3x3b": ball_court,
       **trees_of("great-tree", 2, 2, seed=94, **GIANT), **trees_of("great-tree", 3, 3, seed=99, **GIANT), "great-tree-2x2": lambda: draped(2, 2, 94), "great-tree-3x3": lambda: draped(3, 3, 99), **hills(121, **KNOLL), "crates-2x1": idol_cart}
GROUNDS = {"plain": jungle_floor, "road": temple_way, "water": river, "ford": shallows, "marsh": mangrove, "forest": leaf_mould, "hill": terraces}
THINGS = {**set_of_houses(StoneHut, SunTower), **set_of_houses(Temple, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"), **BIG, "forest": forest, "forest-2": forest_2, "forest-3": forest_3, "rocks": wet_rocks, "rocks-2": king, "rocks-3": stele, "crates": jars, "crates-2": market, "crates-3": tribute, "crops": maize, "crops-front": lambda: maize(True), "rubble": lambda: rubble(0x6a6d5d, 0x5c4a30, THATCH),
          **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", vine_wall), ("low-wall", lambda n: pieces(n, glyph_arm, glyph_middle)), ("hedge", broad_hedge)) for n in range(16)},
          "detail-1": orchid, "detail-2": shed_skin, "detail-3": eggs_, "detail-4": shard_head, "detail-5": broken_jar, "detail-6": lambda: (plume(-0.06, 0.05, 0.24, 6), plume(0.16, -0.14, 0.15, 7)), "detail-7": lambda: pebbles(STONE, 98), "detail-8": lambda: puddle((0x3a3a22, 0x57563a), (0x3a301c, 0x483d25, 0x2f2817), 99)}
