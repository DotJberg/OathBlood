"""The land of the sporelings: moss, leaf mould and rain. What fell down here was moved into, and what grew out of it got a door."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from types import SimpleNamespace
from kit import *
import earth, plants
from earth import *
from plants import *
from walls import *
from clutter import *
from homes import *  # last: its LOW is that of a house
from big import crags, massif, plot, broad_hill, hills, mound, trees_of, ring_grass, moss_on, canopy, under_crown, sheet_deep, spread, trunk, UPWARDS
from land_dwarves import grown, colour, tone, caps
from land_hive import pellets
from land_giants import log
from land_gnawers import candle
import clay

MOULD_ = (0x4a3922, 0x60492b, 0x775c36)  # dead grass: a roof in the green of the ground is no roof from above
MOSSES, MOULDS, LITTER = (0x3c4a20, 0x54662c, 0x748440), (0x35291c, 0x4a3a27, 0x5b4830), (0x7a5a30, 0x634626, 0x8a6c3c, 0x55402a)
BARKS, PITH, GILLS = (0x54432f, 0x614e38, 0x483a29, 0x6d5a42), (0x8c7650, 0xa48d64), 0xc88a3c
SPECIES = ((0x4c1a26, 0x743840, 0xb5a98a), (0x7c5a34, 0xa58252, 0x5e4327), (0x5a3f62, 0x86688a, None), (0x9a8960, 0xb5a880, None), (0x5c3a24, 0x875f3c, None), (0x99601f, 0xb98a42, 0xb9a674))  # dark, light, what sits on top
def barky(k=0): return paint(BARKS[k % 4], kind="leather", grain=0.95)


# ---------------------------------------------------------------- ground

def moss_floor():
    """Moss in cushions, last year's leaves between them, and a cap or two that has just looked out."""
    lump = np.abs(waves(871, 0.35)) ** 0.7; mould = np.clip(1.5 * waves(872, 0.65) - 0.75, 0, 1); h = 0.045 * lump * (1 - mould) + 0.012 * waves(873, 0.8); C = blend(colour(0x303c1a, 0x46562a, np.clip(0.2 + 0.7 * lump, 0, 1)), colour(MOULDS[0], MOULDS[1], 0.5 + 0.4 * waves(874, 0.2)), mould); land(h, C, tint_paint(0.95)); lawn(125000, 875, MOSSES, np.clip(1.05 - 1.1 * mould, 0, 1), 0.034, height=h, lean=0.8, thick=0.0075)
    lawn(6500, 876, (0x5f7034, 0x7c8a48), np.clip(grown(877, 0.5, 0.9, 0.4) * (1 - mould), 0, 1), 0.10, height=h, lean=0.6); flats(5200, 878, 0.026, LITTER, np.clip(mould * 1.2 + 0.03, 0, 1), z=0.030, sides=8); S = scatter(150, 879, np.clip(mould * 0.9 + 0.08, 0, 1)); g = np.random.default_rng(3); n = S[:, 2].astype(int); caps((S[:, 0] / MANY - 0.5) * MANY * TILE, (S[:, 1] / MANY - 0.5) * MANY * DEPTH, g.uniform(0.05, 0.09, n.max() + 1)[n], g.uniform(0.022, 0.040, n.max() + 1)[n], (0xa89a78, 0x8e7a56, 0x9a4a34), 5)


def rounds(count, seed, small, large):
    """Discs that lie close and don't overlap much, without a seam: the nearest one's number, and how far out on it each point is."""
    g = np.random.default_rng(seed); apart = lambda a, b: (a - b + MANY / 2) % MANY - MANY / 2; D = []
    for r in np.linspace(large, small, count):
        for _ in range(60):
            x, y = g.uniform(0, MANY, 2)
            if all(math.hypot(apart(x, a), apart(y, b)) > (r + c) * 1.02 for a, b, c in D): D.append((x, y, r)); break
    u = (np.arange(GRID) + 0.5) * MANY / GRID; X, Y = np.meshgrid(u, u); at, far = np.zeros((GRID, GRID), int), np.full((GRID, GRID), 9.0); turn = np.zeros((GRID, GRID))
    for i, (a, b, r) in enumerate(D): q = np.arctan2(apart(Y, b), apart(X, a)); d = np.hypot(apart(X, a), apart(Y, b)) / r / (1 + 0.05 * np.sin(2 * q + i) + 0.03 * np.sin(5 * q + 2 * i)); k = d < far; far, at, turn = np.where(k, d, far), np.where(k, i, at), np.where(k, q, turn)
    return at, far, turn


def log_path():
    """Rounds sawn from fallen trunks and laid in the mud. It is the only dry thing here, and it is not very dry."""
    at, d, q = rounds(430, 881, 0.045, 0.27); on = np.clip((1.0 - d) / 0.10, 0, 1); ring = 0.5 + 0.5 * np.sin(24 * d + 1.5 * np.sin(2 * q + at) + at); crack = np.exp(-(np.angle(np.exp(1j * (q - at * 1.7))) / 0.05) ** 2) * (d > 0.12); wear = waves(882, 0.5); C = colour(PITH[0], 0x9a8862, 0.35 + 0.35 * ring + 0.2 * wear) * tone(at, 4, 0.12); C = blend(C, hue(0x5a4830), np.clip(0.75 * crack + 0.8 * (d > 0.93), 0, 1)); C = C * 0.52; C = blend(C, hue(0x434c25), 0.45 * grown(883, 0.35, 0.8, 0.7))
    h = 0.030 * on - 0.010 * crack * on; land(h, blend(colour(MOULDS[0], MOULDS[1], 0.5 + 0.4 * waves(884, 0.2)), C, on), tint_paint(0.85)); lawn(26000, 885, MOSSES, np.clip((d > 1.0) * (0.55 + 0.6 * waves(886, 0.5)), 0, 1), 0.040, lean=0.8, thick=0.0075); flats(700, 887, 0.022, LITTER, None, z=0.035, sides=8)


def rain_pond(): water((0x182f2c, 0x3a5c50), 0xa6bfae, 0.55, 0.12); flats(2600, 888, 0.018, (0x5d7030, 0x748440, 0x4a5c26), np.clip(grown(889, 0.4, 0.8, 0.2), 0, 1), 0.012, 7, 0, 0.1); flats(240, 890, 0.028, LITTER, None, 0.014, 8, 0, 0.2)
def sawn_ford(): ford(0x2e4f47, (0x4f5540, 0x676a4c, 0x374234), 0xa6bfae, (0x7f7256, 0x6d6148, 0x928566))
def sop(): marsh((0x4a3c26, 0x5f4e32), (0x24483e, 0x487062), (0x5f7332, 0x788a40, 0x92a056), (0x7c7440, 0x8d8450, 0x686236), 26000); lawn(2200, 891, (0x8a9452, 0x9da562), grown(892, 0.5, 0.9, 0.3), 0.06, thick=0.010)
def deep_mould(): forest_floor((0x2c2217, 0x40321f), MOSSES, (*LITTER, 0x9a7440), 22000, 30000); S = scatter(320, 893, None); g = np.random.default_rng(5); n = S[:, 2].astype(int); caps((S[:, 0] / MANY - 0.5) * MANY * TILE, (S[:, 1] / MANY - 0.5) * MANY * DEPTH, g.uniform(0.06, 0.11, n.max() + 1)[n], g.uniform(0.026, 0.050, n.max() + 1)[n], (0xa89a78, 0x8e7a56, 0x74383e), 6)
def moss_down(): highland((0x3f351f, 0x55482c), MOSSES, (0x6a6a58, 0x7b7b66, 0x5a5a4a))


# ---------------------------------------------------------------- caps, large and small

def big_cap(x, y, z, a, b, high, kind, seed, tilt=(0.0, 0.0), droop=0.10):
    """The cap of a large mushroom, a across and b back: warped, streaked, torn at its rim, with warts if its kind has them, and gills below."""
    dark, light, wart = SPECIES[kind % len(SPECIES)]; g = np.random.default_rng(seed); w = g.uniform(0, 6.283, 6); n, m = 150, 44; q, t = np.meshgrid(np.linspace(0, 6.283, n, endpoint=False), np.linspace(0.002, 1, m)); edge = 1 + 0.045 * np.sin(2 * q + w[0]) + 0.035 * np.sin(3 * q + w[1]) + 0.018 * np.sin(7 * q + w[2]) - 0.10 * sum(np.exp(-(np.angle(np.exp(1j * (q - s))) / 0.05) ** 2) for s in w[3:5]); bites = [(g.uniform(0, 6.283), g.uniform(0.07, 0.17)) for _ in range(6)]; edge = edge - sum(1.15 * np.sqrt(np.clip(c * c - np.angle(np.exp(1j * (q - s))) ** 2, 0, None)) * (1 + 0.10 * np.sin(47 * q)) for s, c in bites); eaten = np.clip((t - 0.93) / 0.03, 0, 1) * np.clip(sum(np.abs(np.angle(np.exp(1j * (q - s)))) < c * 0.97 for s, c in bites), 0, 1)
    form = lambda t, q: high * ((1 - np.clip(t, 0, 1) ** 2.3) ** 0.72 + 0.035 * np.sin(3 * q + w[5]) * t - droop * np.clip(t - 0.86, 0, 1) / 0.14 * 0.6); r = t * edge; X, Y = np.cos(q) * r * a, np.sin(q) * r * b; Z = form(t, q) + tilt[0] * X + tilt[1] * Y; k = np.clip(0.95 * t ** 1.8 + 0.12 * np.sin(29 * q + 3 * np.sin(4 * t)) * t + 0.10 * np.sin(5 * q + 7 * t + w[0]), 0, 1); C = blend(np.broadcast_to(hue(dark), (*k.shape, 3)), hue(light), k); C = blend(C, hue(0x3a2c1c), np.clip((t - 0.955) / 0.03, 0, 1) * 0.6); C = blend(C, C.mean(-1, keepdims=True) * np.array((1.05, 1.0, 0.86)), 0.30); damp = np.clip(1.3 * np.sin(2.6 * X / a + w[1] + 0.8 * np.sin(4 * q)) * np.sin(2.9 * Y / b + w[2]) + 0.25 * np.sin(9 * q + 11 * t) - 0.35, 0, 1); C = C * (1 - 0.42 * damp)[..., None]; dirt = np.clip(2.2 * np.sin(31 * q + 9 * t + w[0]) * np.sin(23 * t + 5 * q + w[3]) - 1.45, 0, 1) + 0.6 * np.clip(t - 0.72, 0, 1) / 0.28 * np.clip(np.sin(13 * q + w[4]), 0, 1); C = blend(C, hue(0x3b3020), 0.55 * np.clip(dirt, 0, 1)); C = blend(C, hue(0xa39573), 0.8 * eaten)
    i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); solid(np.stack([x + X, y + Y, z + Z], -1).reshape(-1, 3), np.stack([i, i + n, j + n, j], 1), tint_paint(0.97), tint=np.clip(C, 0.003, 1).reshape(-1, 3))
    s = np.linspace(1, 0.15, 14)[:, None]; e, zr = edge[-1], Z[-1]; gill = np.abs(np.sin(46 * q[0])); U, V_ = np.cos(q[0]) * e * s * a, np.sin(q[0]) * e * s * b; W_ = zr * s + (1 - s) * (high * 0.05) - 0.012 - 0.06 * high * np.sin(3.1 * s) * (0.5 + 0.5 * gill); i = (np.arange(13)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(13)[:, None] * n + (np.arange(n) + 1) % n).ravel(); solid(np.stack([x + U, y + V_, z + W_], -1).reshape(-1, 3), np.stack([i, j, j + n, i + n], 1), tint_paint(0.8), tint=np.tile((hue(0x3a2a18) + (hue(0x9a8458) - hue(0x3a2a18)) * gill[:, None])[None], (14, 1, 1)).reshape(-1, 3))
    if wart: c = int(46 * a * b) + 14; u, v = g.uniform(0, 6.283, c), np.sqrt(g.uniform(0.0, 0.86, c)); E = np.interp(u, q[0], e); r_ = a * 0.052 * (1.25 - 0.65 * v) * g.uniform(0.6, 1.5, c); B = np.column_stack([np.cos(u) * v * E * a, np.sin(u) * v * E * b]); many(np.column_stack([x + B[:, 0], y + B[:, 1], z + form(v, u) + B @ np.array(tilt) + 0.006]), np.column_stack([r_ * 1.8, r_ * 1.8, r_ * 0.45]), (wart,), turn=np.column_stack([g.normal(0, 12, (c, 2)) + np.column_stack([-34 * v ** 3 * np.sin(u), 34 * v ** 3 * np.cos(u)]) * (1, 1), g.uniform(0, 180, c)]), seed=seed, bevel=0.02 * a, kind="cloth")


def stem(x, y, z0, z1, r, seed, ring=True, mat=None):
    g = np.random.default_rng(seed); w = g.uniform(0, 6, 3); n, m = 60, 20; q, t = np.meshgrid(np.linspace(0, 6.283, n, endpoint=False), np.linspace(0, 1, m)); R_ = r * (1.0 + 0.55 * np.exp(-t / 0.12) - 0.12 * t) * (1 + 0.05 * np.sin(3 * q + w[0]) + 0.02 * np.sin(13 * q)); dx = 0.10 * r * np.sin(3 * t + w[1]); k = np.clip(0.35 + 0.5 * t + 0.18 * np.sin(17 * q + 2 * t), 0, 1); C = blend(np.broadcast_to(hue(0x7b6c50), (*k.shape, 3)), hue(0xb0a382), k); i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); o = solid(np.stack([x + dx + R_ * np.cos(q), y + R_ * np.sin(q), z0 + (z1 - z0) * t], -1).reshape(-1, 3), np.stack([i, j, j + n, i + n], 1), mat or tint_paint(0.85), tint=C.reshape(-1, 3))
    if not ring: return o
    h = z0 + (z1 - z0) * 0.70; lathe([(r * 0.9, r * 0.25), (r * 1.25, r * 0.10), (r * 1.62, -r * 0.30)], paint(0xa39676, rough=0.9), 48, (x, y, h), wobble=lambda q, k: 1 + 0.08 * math.sin(5 * q + w[2]), raw=True)


def shelf_(at, out, r, seed, kind=1, thick=0.30):
    """A bracket: half a disc that grows out of wood at `at` in the direction `out`, in bands of brown and cream."""
    g = np.random.default_rng(seed); n, m = 40, 14; q, t = np.meshgrid(np.linspace(-1.62, 1.62, n), np.linspace(0, 1, m)); o = math.atan2(out[1], out[0]); R_ = r * t * (1 + 0.06 * np.sin(4 * q + seed) + 0.04 * np.sin(9 * q)); band = 0.5 + 0.5 * np.sin(15 * t + 0.6 * np.sin(3 * q + seed)); dark, light, _ = SPECIES[kind]; C = blend(np.broadcast_to(hue(dark), (*t.shape, 3)), hue(light), np.clip(0.75 * band + 0.3 * t, 0, 1)); C = blend(C, hue(0xb9ab88), np.clip((t - 0.86) / 0.08, 0, 1)); X, Y = at[0] + R_ * np.cos(q + o), at[1] + R_ * np.sin(q + o); Z = at[2] + r * thick * (0.55 * (1 - t ** 1.8) + 0.05 * np.sin(5 * q)); a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a + n, a + n + 1, a + 1], 1), tint_paint(0.7), tint=C.reshape(-1, 3))
    s = np.linspace(1, 0, 6)[:, None]; q0 = q[0][None]; R_ = r * s * (1 + 0.06 * np.sin(4 * q0 + seed) + 0.04 * np.sin(9 * q0)); a = (np.arange(5)[:, None] * n + np.arange(n - 1)).ravel(); solid(np.stack([at[0] + R_ * np.cos(q0 + o), at[1] + R_ * np.sin(q0 + o), at[2] - r * thick * 0.75 * (1 - s ** 2.0) + 0 * q0], -1).reshape(-1, 3), np.stack([a, a + n, a + n + 1, a + 1], 1), paint(0xa39470, rough=0.95))


# ---------------------------------------------------------------- how they build

class StumpHouse(Timbered):
    """A stump that was large enough, hollowed out from below, with whatever has come up through its top as a roof. By night there is light between the gills."""
    door_at, panes = (0, 0, 1), ((-0.85, 0.85), (0.1,)); FLOOR, UPPER = (0x7c6543, 0x866f4b, 0x71593a), (0x8c7650, 0x7d6844, 0x968058); plaster = 0x8a7a58; stone, wood = MOULDS, 0x54432f; edge = (0x35281b, 0x413223); worn = (0xa8956e, 0x9a8660); wreck = (0x4c1a26, 0x8c7650, 0x614e38, 0xa58252), (0.16, 0.20, 0.03), "leather"; rafters = BARKS

    def hide(s, a, b, low, top, y, seed, flare, gaps=()):
        """Bark: deep furrows that wind upwards, moss on the side of the rain, and roots where it meets the ground."""
        n, m = max(12, int((b - a) / 0.012)), max(6, int((top - low) / 0.03)); U, H_ = np.meshgrid(np.linspace(a, b, n), np.linspace(low, top, m)); w = U + 0.05 * np.sin(4.1 * H_ + 2 * U) + 0.02 * np.sin(11 * H_ + 7 * U); f = np.abs(np.sin(17 * w + 0.7 * np.sin(5 * U + seed))) ** 0.55; g = np.abs(np.sin(6.2 * w + 1.3 + seed)) ; foot = np.clip(1 - (H_ - low) / 0.42, 0, 1) ** 2 if flare else 0 * H_; Y = y - 0.030 * f - 0.045 * g - foot * (0.05 + 0.15 * g ** 2)
        C = blend(np.tile(hue(0x2a2015), (*U.shape, 1)), hue(BARKS[1]), np.clip(0.1 + 1.0 * f, 0, 1)); C = blend(C, hue(BARKS[3]), 0.5 * np.clip(np.sin(9 * U + 3 * H_) * f, 0, 1)); C = blend(C, hue(MOSSES[1]), 0.75 * np.clip(1.15 * np.sin(2.6 * U + 1.4 * H_ + seed) + 0.5 * np.sin(13 * U + 6 * H_) - 0.55 + 1.0 * foot, 0, 1) * (0.4 + 0.6 * f)); keep_ = np.ones(U.shape, bool)
        for x, z, r in gaps: keep_ &= np.hypot(U - x, H_ - z) > r
        skin(U, Y, H_, C, tint_paint(0.95), keep=keep_); return Y

    def front(s, f, z, high, cut):
        low = -0.03 if f == 0 else z - 0.01; holes = [] if cut else [(x, z + 0.60, 0.185) for x in s.bays(f)] + ([(s.door, z + 0.48, 0.52)] if f == 0 else [])
        for a, b in s.runs(f, 0.29 if cut else 0.05 * 0) if cut else [(s.x0, s.x1)]: box((b - a, WALL - 0.05, high), ((a + b) / 2, s.front_y + 0.045, z + high / 2), paint(0x1c140d), 0); s.hide(a, b, low, z + high, s.front_y - 0.005, s.seed % 7, f == 0, holes)
        if cut: return
        for i, x in enumerate(s.bays(f)): s.bull(x, z + 0.60, 0.185, (3 * i + 2 * f + s.W) % 4 != 1, i + f)
        if f == 0: s.doorway(z)
        g = random.Random(s.seed + f)
        for i in range(3 * s.W):  # brackets, as a stair for those who are small enough
            x = g.uniform(s.x0 + 0.1, s.x1 - 0.1); h = z + g.uniform(0.15, high - 0.05); all(math.hypot(x - a, (h - c)) > r + 0.17 for a, c, r in holes) and shelf_((x, s.front_y - 0.05, h), (0, -1), g.uniform(0.08, 0.16), i + s.seed, g.choice((1, 4, 3)))

    def bull(s, x, z, r, lit, k=0, y=None):
        """A round window with a rim the bark has grown over, under the cap of a small mushroom."""
        y = s.y0 - 0.005 if y is None else y; q = np.linspace(0, 6.283, 29); mesh([(x + r * 1.05 * math.cos(a), y + 0.06, z + r * 1.05 * math.sin(a)) for a in q[:-1]], [tuple(range(28))], paint(0xd8923a, glow=1.1) if lit else paint(0x15120d, rough=0.3), smooth=False); tube([V((x + r * math.cos(a), y - 0.030, z + r * math.sin(a))) for a in q], [0.034] * 29, paint(BARKS[3], kind="leather", grain=0.9), seg=10, n=1); [beam((x + r * math.cos(a), y + 0.03, z + r * math.sin(a)), (x - r * math.cos(a), y + 0.03, z - r * math.sin(a)), 0.016, barky(2), 0) for a in ((0.3, 1.87) if k % 2 else (1.571, 0.0))]; big_cap(x, y + 0.05, z + r + 0.02, r * 1.30, r * 0.75, r * 0.55, (4, 1, 2)[k % 3], 9 + k, (0, 0.35))

    def doorway(s, z):
        """Round, a little crooked, and never locked: the lock grew shut."""
        x, y = s.door, s.y0 - 0.02; r = 0.49; q = np.linspace(-1.35, math.pi + 1.35, 41); c = z + 0.47; o = [(r * math.cos(a), max(r * math.sin(a), -0.47)) for a in q]; mesh([(x + u, y + 0.05, c + v) for u, v in o], [tuple(range(len(o)))], paint(0xd8923a, glow=1.0), smooth=False)
        for i in range(5):  # the leaf of the door, a hand's breadth ajar
            u = (i - 2) * 0.140 - 0.10; h = math.sqrt(max(0.03, 0.485 ** 2 - u * u)); lo = max(-0.465, -h); box((0.134, 0.045, h - lo), (x + u, y + 0.020, c + (h + lo) / 2), paint((0x5f6a34, 0x6b763c, 0x545e2e)[i % 3], kind="leather", grain=0.8), 0.008)
        tube([V((x + (r + 0.03) * math.cos(a), y - 0.025, c + max((r + 0.03) * math.sin(a), -0.48))) for a in q], [0.055 + 0.010 * math.sin(5 * a) for a in q], paint(BARKS[3], kind="leather", grain=0.9), seg=12, n=1); ball((x + 0.18, y - 0.015, c - 0.02), (0.024, 0.020, 0.024), paint(0x9a7a3c, metal=True, rough=0.4)); big_cap(x + 0.02, y - 0.06, c + r + 0.02, 0.60, 0.27, 0.18, 0 if s.kind != 0 else 1, 4, (0.05, 0.35)); s.step(); k = -1 if s.W < 3 else 1; stem(x + k * 0.66, y - 0.09, -0.02, 0.30, 0.030, 3, False); big_cap(x + k * 0.66, y - 0.09, 0.27, 0.115, 0.13, 0.11, 5, 6)

    def dormer(s, x, y, a, b, z, h, u, t, lit=True):
        """A window in a cap, `u` across and `t` out from its middle, under a small cap of its own."""
        px, py = x + u * a, y - b * math.sqrt(max(0.02, t * t - u * u)); r = math.hypot(u, (py - y) / b); pz = z + h * (1 - r ** 2.3) ** 0.72 - 0.03 * (py - y); lathe([(0.26, -0.30), (0.25, 0.30), (0, 0.32)], paint(PITH[0], rough=0.9), 28, (px, py + 0.12, pz), raw=True); s.bull(px, pz + 0.13, 0.165, lit, 1, y=py - 0.21)

    def chimney(s, x, y, a, b, z, h, u, v):
        """Clay, a little out of true, with a hat against the rain. Nothing that merely grew has one."""
        pz = z + h * (1 - math.hypot(u, v) ** 2.3) ** 0.72; clay = paint(0x8a5a3c, kind="ashlar", grain=0.5); lathe([(0.17, -0.20), (0.15, 0.36), (0.20, 0.38), (0.20, 0.46), (0.12, 0.46), (0.10, 0.30), (0, 0.30)], clay, 24, (x + u * a, y + v * b, pz), raw=True); ball((x + u * a, y + v * b, pz + 0.40), (0.11, 0.11, 0.03), paint(0x0d0a08))

    kind = 0
    def step(s): lathe([(0, 0), (0.44, 0), (0.44, 0.05), (0, 0.05)], paint(PITH[0], kind="leather", grain=0.8), 40, (s.door, s.y0 - 0.02, 0.0), raw=True)
    def spots(s):
        """Where the caps of the roof stand: (x, y, across, back, how high up, how round, which kind). The largest is off the middle, and the small ones fill what it leaves."""
        a, d, y0, X = 0.0, s.y1 - s.y0, s.y0, s.x1
        if s.W == 1: return ((0.0, y0 + 0.5 * d, 0.92, 1.36, 0.34, 0.66, 0), (0.50, y0 + 0.12 * d, 0.34, 0.40, 0.16, 0.24, 1))
        if s.W == 2: return ((0.30, y0 + 0.40 * d, 1.42, 1.55 + 0.3 * (s.H > 2), 0.46, 0.80, 0), (-0.98, y0 + 0.66 * d, 0.74, 1.05, 0.30, 0.46, 1), (-1.02, y0 + 0.16 * d, 0.56, 0.62, 0.16, 0.34, 3), (0.70, y0 + 0.90 * d, 0.90, 0.80, 0.22, 0.46, 4)) + (((-0.55, y0 + 0.92 * d, 0.95, 0.80, 0.26, 0.50, 5),) if s.H > 2 else ())
        return ((-0.72, y0 + 0.46 * d, 1.55, 1.75, 0.50, 0.86, 0), (1.10, y0 + 0.60 * d, 1.16, 1.40, 0.36, 0.66, 1), (1.62, y0 + 0.17 * d, 0.62, 0.70, 0.18, 0.38, 2), (0.66, y0 + 0.15 * d, 0.50, 0.56, 0.20, 0.32, 3), (-1.95, y0 + 0.88 * d, 0.55, 0.70, 0.22, 0.40, 4), (0.30, y0 + 0.93 * d, 0.60, 0.66, 0.22, 0.36, 5)) + (((-1.45, y0 + 0.86 * d, 1.00, 1.00, 0.36, 0.56, 1), (-2.0, y0 + 0.13 * d, 0.50, 0.56, 0.18, 0.34, 5)) if s.H > 2 else ())

    def roof(s, z):
        """The top of the stump, with its year rings and its moss, and what stands on it."""
        n, m = 46 * s.W, 60 * s.H; U, V_ = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m)); mid, X, Y = (s.y0 + s.y1) / 2, s.x1 + 0.05, (s.y1 - s.y0) / 2 + 0.05; x, y = U * X, mid + V_ * Y; e = np.minimum((1 - np.abs(U)) * X, (1 - np.abs(V_)) * Y) - 0.035 * (1 + np.sin(9 * x + 3 * y)); d = np.hypot(x + 0.3, (y - mid) / STRETCH); ring = 0.5 + 0.5 * np.sin(21 * d + 1.4 * np.sin(2.1 * np.arctan2(y - mid, x)) + np.sin(3 * x)); moss = np.clip(np.sin(1.9 * x + s.seed) + np.sin(1.5 * y + 1) + 0.6 * np.sin(6 * x + 4 * y) + 0.3, 0, 1); C = blend(blend(np.tile(hue(PITH[0]), (*x.shape, 1)), hue(0x6a5436), ring), hue(0x3a2c1c), 0.9 * moss); C = blend(C, hue(BARKS[0]), np.clip(1 - e / 0.06, 0, 1)); Z = z + 0.05 + 0.03 * np.sin(3 * x) * np.sin(2 * y) - 0.09 * np.clip(1 - e / 0.05, 0, 1); skin(x, y, Z, C, tint_paint(0.95), keep=e > -0.03)
        g = np.random.default_rng(s.seed); c = 9000 * s.W * s.H // 2; a, b = g.uniform(-X, X, c), g.uniform(mid - Y, mid + Y, c); k = np.sin(1.9 * a + s.seed) + np.sin(1.5 * b + 1) + 0.6 * np.sin(6 * a + 4 * b) + 0.3 > 0.25; blades(np.column_stack([a, b, np.arange(c), g.uniform(0.5, 1.3, c), g.integers(3, size=c)])[k], MOULD_, 0.055, seed=s.seed, base=np.full(k.sum(), z + 0.05))
        glow = paint(GILLS, glow=0.85)
        for i, (x, y, a, b, up, high, kind) in enumerate(s.spots()):
            r = min(a, b) * 0.46; lathe([(r, 0), (r * 0.92, up)], glow, 40, (x, y, z), raw=True); c = max(10, int(a * 26)); q = np.arange(c) / c * 6.283; many(np.column_stack([x + np.cos(q) * r * 1.25, y + np.sin(q) * r * 1.25, np.full(c, z + up * 0.5)]), (r * 0.62, 0.022, up), (0x9a8458, 0x84704a), turn=np.column_stack([0 * q, 0 * q, np.degrees(q)]), seed=i, bevel=0.004, kind="cloth"); big_cap(x, y, z + up, a, b, high, kind, s.seed + i, (0.03 * math.sin(3 * i), -0.05))
            if i == 0: s.dormer(x, y, a, b, z + up, high, 0.10, 0.60); s.chimney(x, y, a, b, z + up, high, -0.45, 0.25)


def toad(x, y, z, high, wide, seed, kind=1): stem(x, y, z, z + high - wide * 0.3, wide * 0.24, seed, False); big_cap(x, y, z + high - wide * 0.42, wide, wide * 1.12, wide * 0.42, kind, seed)
def glow_jar(x, y, z, s=1.0): place([lathe([(0, 0), (0.05, 0), (0.06, 0.04), (0.055, 0.11), (0.035, 0.13)], paint(0xb8903c, glow=0.8), 20, raw=True), lathe([(0.042, 0.12), (0.046, 0.15), (0, 0.155)], barky(1), 18, raw=True)], (x, y, z), (0, 0, 0), s)


def puffball_oven(x, y, z):
    """An old puffball, dried hard. It bakes well and coughs a little."""
    lathe([(0.24, 0), (0.33, 0.10), (0.35, 0.24), (0.30, 0.40), (0.18, 0.51), (0.07, 0.54), (0.06, 0.50)], paint(0x8b7a58, kind="ashlar", grain=0.7), 44, (x, y, z), wobble=lambda q, k: 1 + 0.03 * math.sin(5 * q) + 0.02 * math.sin(11 * q + 4 * k)); ball((x, y - 0.30, z + 0.15), (0.15, 0.10, 0.12), paint(0x1a1009, rough=1.0)); ball((x, y - 0.375, z + 0.08), (0.10, 0.04, 0.035), paint(0xb4561c, glow=1.0)); [ball((x + 0.16 * math.cos(q), y - 0.36 - 0.02 * math.sin(q), z + 0.13 + 0.14 * math.sin(q)), (0.030, 0.030, 0.034), paint((0x6a5a40, 0x766548)[i % 2], kind="ashlar")) for i, q in enumerate(np.linspace(-0.3, 3.44, 9))]; [ball((x + a, y - 0.42 + b, z + 0.015), (0.05, 0.05, 0.018), paint(0x3a3026)) for a, b in ((-0.10, 0), (0.06, -0.04), (0.14, 0.03))]


def trodden_moss(s, z, f):
    """Earth, packed by small feet, and moss wherever they do not go."""
    if f: return s.boards(z, f)
    bare = lambda X, Y: np.clip(1.6 * np.minimum(np.minimum(X - s.x0, s.x1 - X), np.minimum(Y - s.y0, s.y1 - Y) / 1.6) - 0.12 + 0.24 * np.sin(2.7 * X + s.seed) + 0.20 * np.sin(1.9 * Y + 1.3 * X) + 0.8 * np.exp(-((X - s.door) / 0.34) ** 2) * (Y < s.y0 + 1.7), 0, 1)
    def draw(X, Y): g = np.random.default_rng(s.seed); k = 0.5 + 0.25 * np.sin(2.3 * X + 1.1 * Y) + 0.2 * np.sin(5.1 * X - 2 * Y) + g.normal(0, 0.10, X.shape); C = blend(np.broadcast_to(hue(0x4b3a27), (*X.shape, 3)), hue(0x6d5739), k); return blend(blend(np.broadcast_to(hue(0x3a4422), (*X.shape, 3)), hue(0x4b5529), k), C, bare(X, Y) * 2.2 - 0.5), 0.010 * np.sin(3 * X) * np.sin(2.2 * Y)
    s.paved(z, f, draw, grain=0.5); g = np.random.default_rng(s.seed); n = 5200 * s.W * s.H; x, y = g.uniform(s.x0 + WALL, s.x1 - WALL, n), g.uniform(s.y0 + WALL, s.y1 - WALL, n); k = g.random(n) > 2.2 * bare(x, y) + 0.05; x, y = x[k], y[k]; blades(np.column_stack([x, y, np.arange(len(x)), g.uniform(0.4, 1.1, len(x)), g.integers(3, size=len(x))]), MOSSES, 0.040, seed=s.seed, base=np.full(len(x), z))


def soft_wall(s, z, f):
    """The wall is alive, a little damp, and gives when one leans on it."""
    X, Z = np.meshgrid(np.arange(s.x0, s.x1 + 0.02, 0.015), np.linspace(0, BACK_LOW, 34)); rib = np.abs(np.sin(13 * X + 0.6 * np.sin(4 * Z + 2 * X) + s.seed)) ** 0.6; g = np.random.default_rng(s.seed); box((2 * s.x1, WALL - 0.05, BACK_LOW), (0, s.back_y + 0.02, z + BACK_LOW / 2), paint(0x4a3c28), 0)
    C = blend(np.broadcast_to(hue(0x5d4c33), (*X.shape, 3)), hue(0x9a8762), 0.15 + 0.75 * rib + 0.10 * np.sin(3 * X)); C = blend(C, hue(0x4b5a2c), 0.8 * np.clip(1.3 - Z / 0.16 + 0.6 * np.sin(5 * X + s.seed), 0, 1)) * g.uniform(0.94, 1.05, X.shape)[..., None]; skin(X, s.y1 - WALL + 0.01 - 0.030 * rib - 0.05 * np.sin(Z / BACK_LOW * 3.14) * (0.7 + 0.3 * np.sin(2.1 * X + s.seed)), z + Z, C); [s.bull(x, z + 0.44, 0.13, True, i, s.y1 - WALL - 0.06) for i, x in enumerate(s.bays(f, True))]


def burrow(s, z, f):
    """Everybody sits on somebody's cousin. Nobody mentions it."""
    y = s.y1 - WALL; wood = BARKS[:3]
    for i, x in enumerate(s.tiles):
        what = ("fire", "table", "jars")[(i + s.W - 1) % 3] if f == 0 else ("bed", "jars", "bed")[i % 3]
        if what == "fire": puffball_oven(x, y - 0.26, z); toad(x - 0.50, y - 0.30, z, 0.24, 0.17, 3, 4); s.W > 1 and [glow_jar(x + 0.44 + 0.14 * j, y - 0.12, z, 1.2) for j in range(2)]
        elif what == "table": stem(x, y - 0.32, z, z + 0.30, 0.10, 4, False); lathe([(0, 0.30), (0.34, 0.30), (0.38, 0.33), (0.36, 0.37), (0, 0.38)], paint(PITH[0], kind="leather", grain=0.7), 40, (x, y - 0.32, z), wobble=lambda q, k: 1 + 0.04 * math.sin(3 * q), raw=True); glow_jar(x + 0.05, y - 0.28, z + 0.38); [lathe([(0, 0), (0.035, 0), (0.05, 0.04), (0.045, 0.045), (0, 0.02)], paint(0x6a4a34), 16, (x + a, y - 0.40, z + 0.38), raw=True) for a in (-0.18, 0.20)]; [toad(x + a, y - 0.34 + b, z, 0.23, 0.15, 5 + j, (4, 1)[j]) for j, (a, b) in enumerate(((-0.55, 0.02), (0.55, -0.06)))]
        elif what == "jars": many([(x, y - 0.11, z + h) for h in (0.06, 0.38, 0.70)], (0.84, 0.20, 0.035), wood, seed=i, kind="leather", grain=0.8); [glow_jar(x + (j - 1.5) * 0.20, y - 0.11, z + h, 1.0 + 0.2 * ((i + j) % 2)) if (j + k) % 3 == 0 else lathe([(0, 0), (0.055, 0), (0.065, 0.06), (0.04, 0.13), (0.045, 0.15), (0, 0.15)], paint((0x6a4a34, 0x5a5f3c, 0x7a6440)[(j + k) % 3], rough=0.6), 18, (x + (j - 1.5) * 0.20, y - 0.11, z + h), raw=True) for k, h in enumerate((0.08, 0.40)) for j in range(4)]
        else:
            c = x + (0.32 if i == 0 else -0.10); ball((c, y - 0.33, z + 0.06), (0.50, 0.30, 0.14), paint(0x40321f, rough=1.0)); g = np.random.default_rng(i); n = 2600; q, d = g.uniform(0, 6.283, n), np.sqrt(g.random(n)); blades(np.column_stack([c + 0.48 * d * np.cos(q), y - 0.33 + 0.28 * d * np.sin(q), np.arange(n), g.uniform(0.5, 1.2, n), g.integers(3, size=n)]), MOSSES, 0.045, seed=i, base=z + 0.05 + 0.14 * np.sqrt(1 - d ** 2)); ball((c + 0.16, y - 0.34, z + 0.15), (0.32, 0.27, 0.07), paint((0x6a4038, 0x54603a)[i % 2])); stem(c - 0.52, y - 0.16, z, z + 0.62, 0.05, i, False); big_cap(c - 0.40, y - 0.22, z + 0.60, 0.32, 0.30, 0.15, (1, 4)[i % 2], i)
    s.rugs(z, f); s.way(z, f)
    for i, (k, side) in enumerate(s.along(f)): x, v = side * (s.x1 - 0.27), s.y0 + (k + 1) * DEPTH - 0.05; toad(x, v, z, 0.26 + 0.05 * (i % 2), 0.17, i, (1, 4, 3)[(i + f) % 3]) if (i + f) % 2 else (sack(x, v, 0.26, paint(0x6e6044), i, z))
def moss_rug(s, z, f):
    """A slice of a bracket that grew for a hundred years: one ring a year, if anybody wants to count."""
    r = 0.34 + 0.07 * min(s.W, 2) + 0.05 * s.H; a, b, c = (hue(h) for h in ((0x594930, 0x6f6146, 0x402d1b), (0x4f422d, 0x65573e, 0x3d2924))[f % 2])
    def draw(u, v): q = np.arctan2(v, u); far = np.hypot(u, v) / (r * (1 + 0.05 * np.sin(3 * q + s.seed) + 0.03 * np.sin(7 * q))); ring = far * 7 + 0.25 * np.sin(4 * q + s.seed); C = blend(np.broadcast_to(a, (*u.shape, 3)), b, 0.5 + 0.5 * np.sin(6.283 * ring)); C = blend(C, c, np.clip((far - 0.90) * 14, 0, 1) + 0.35 * (far < 0.10)); return C * np.random.default_rng(s.seed).uniform(0.94, 1.05, u.shape)[..., None], 0.022 * np.clip((1 - far) / 0.06, 0, 1), far < 1
    s.laid(z, f, 2.3 * r, 2.3 * r, draw)
StumpHouse.inside, StumpHouse.rugs, StumpHouse.floor, StumpHouse.back = burrow, moss_rug, trodden_moss, soft_wall


class CapHouse(StumpHouse):
    """One mushroom, hollowed with a spoon by three generations. It has gone on growing: the stairs get a step every spring."""
    door_at, panes = (0, 1, 2), ((0.1,), (-0.85, 0.85)); FLESH = (0x8f8264, 0xb0a382)
    def hide(s, a, b, low, top, y, seed, flare, gaps=()):
        """The stem: pale, in fine folds from top to bottom, dirty where the rain splashes, fat at its foot."""
        n, m = max(12, int((b - a) / 0.014)), max(6, int((top - low) / 0.03)); U, H_ = np.meshgrid(np.linspace(a, b, n), np.linspace(low, top, m)); f = np.abs(np.sin(15 * U + 0.5 * np.sin(3 * H_ + seed))) ** 0.7; foot = np.clip(1 - (H_ - low) / 0.55, 0, 1) ** 1.6 if flare else 0 * H_; Y = y - 0.022 * f - 0.045 * np.abs(np.sin(2.1 * U + seed)) - 0.10 * foot; C = blend(np.tile(hue(s.FLESH[0]), (*U.shape, 1)), hue(s.FLESH[1]), np.clip(0.25 + 0.6 * f + 0.15 * np.sin(2.6 * U + 2 * H_), 0, 1)); net = np.clip(np.sin(19 * U + 9 * H_) * np.sin(19 * U - 9 * H_) * 2 - 0.9, 0, 1); C = blend(C, hue(0x6d5a3e), 0.55 * net); C = blend(C, hue(0x4c5526), 0.75 * np.clip(1.25 * foot + 0.3 * np.sin(7 * U + 5 * H_) - 0.25, 0, 1)); keep_ = np.ones(U.shape, bool)
        for x, z, r in gaps: keep_ &= np.hypot(U - x, H_ - z) > r
        skin(U, Y, H_, C, tint_paint(0.9), keep=keep_); return Y

    def roof(s, z):
        """The cap, wide enough to stand under when it rains, which is to say always."""
        d, mid = s.y1 - s.y0, (s.y0 + s.y1) / 2; K = ((0.0, mid + 0.05, 1.86, d / 2 + 0.36, 1.18, 1 if s.seed % 2 else 2),) if s.W == 2 else ((-0.62, mid + 0.08, 1.92, d / 2 + 0.34, 1.22, 1), (1.42, mid - 0.15, 1.14, d / 2 + 0.05, 0.78, 4)); box((2 * s.x1 - 0.1, d - 0.1, 0.05), (0, mid, z), paint(0x3a3a20), 0)
        n = int(2600 * s.x1 * d); g = np.random.default_rng(s.seed); blades(np.column_stack([g.uniform(-s.x1 + 0.03, s.x1 - 0.03, n), g.uniform(s.y0 + 0.02, s.y1 - 0.03, n), np.arange(n), g.uniform(0.5, 1.3, n), g.integers(3, size=n)]), MOULD_, 0.07, seed=s.seed, base=np.full(n, z + 0.02))  # dead grass wherever the caps leave room
        for i, (x, y, a, b, h, kind) in enumerate(K):
            up = 0.14 if i == 0 else -0.02; lathe([(0.80, 0), (0.86, up)], paint(GILLS, glow=0.75), 48, (0, 0, 0), raw=True).matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((a * 0.86, b * 0.86, 1, 1)); big_cap(x, y, z + up, a, b, h, kind, s.seed + i, (0.0, -0.03), 0.16)
            s.dormer(x, y, a, b, z + up, h, (0.12, -0.10)[i], 0.62, i == 0 or s.H == 2)  # one to a cap: two are eyes
            if i == 0: s.chimney(x, y, a, b, z + up, h, -0.50, 0.20)
        toad(K[0][0] + 0.55 * K[0][2], K[0][1] + 0.2, z + K[0][4] * 0.80, 0.36, 0.17, 5, 3)


# ---------------------------------------------------------------- what grows

def tall_cap(x, y, high, wide, seed, kind=0): r = wide * 0.17; h = wide * (0.62, 0.40, 0.95, 0.50, 0.80, 0.60)[kind]; stem(x, y, -0.03, high - h * 0.85, r, seed); big_cap(x, y, high - h, wide, wide * 1.12, h, kind, seed, (0.05 * math.sin(seed), 0.03 * math.cos(3 * seed)))


def forest():
    """Nobody planted it. It was not here on Monday."""
    for i, (x, y, h, w, k) in enumerate(((-0.36, 0.86, 2.70, 0.60, 0), (0.40, 0.62, 2.15, 0.50, 1), (-0.50, 0.04, 1.55, 0.36, 4), (0.24, -0.16, 1.15, 0.30, 0), (0.60, -0.30, 0.66, 0.17, 2), (-0.10, -0.42, 0.52, 0.15, 5), (-0.62, -0.40, 0.40, 0.12, 0))): tall_cap(x, y, h, w, 271 + i, k)
    [fern(x, y, r, i) for i, (x, y, r) in enumerate(((-0.30, -0.56, 0.18), (0.46, 0.02, 0.17)))]; tufts(420, 272, hexes=MOSSES)


def cap_bed(front=False, seed=27):
    """Beds of small caps on dung, four to a field. They are not relatives. It was checked."""
    g = np.random.default_rng(seed); T_ = TILE / 2; P = []
    for r in range(1 if front else 4):
        y = -DEPTH / 2 + DEPTH * (r + 0.44) / 4; n, m = 90, 26; U, V_ = np.meshgrid(np.linspace(-T_ - 0.06, T_ + 0.06, n), np.linspace(-1, 1, m)); w = 6.283 * U / TILE; half = 0.225 * (1 + 0.07 * np.sin(3 * w + r)); clod = 0.012 * np.sin(17 * w + 9 * V_ + r) * np.sin(23 * V_ + 5 * w); Z = 0.17 * np.clip(1 - np.abs(V_) ** 2.6, 0, 1) ** 0.8 + clod - 0.01 * (np.abs(V_) > 0.97); skin(U, y + V_ * half, Z, blend(np.tile(hue(0x2a2018), (*U.shape, 1)), hue(0x4a3a28), np.clip(0.5 + 30 * clod, 0, 1)))
        c = 150; u, v = g.uniform(-T_ - 0.02, T_ + 0.02, c), g.uniform(-0.82, 0.82, c); P.append(np.column_stack([u, y + v * 0.22, 0.17 * np.clip(1 - np.abs(v) ** 2.6, 0, 1) ** 0.8 - 0.01, g.choice((0.6, 0.85, 1.0, 1.3), c)])); s = 240; u, v, q = g.uniform(-T_, T_, s), g.uniform(-1.05, 1.05, s), g.uniform(0, 3.14, s); z = 0.17 * np.clip(1 - np.abs(v) ** 2.6, 0, 1) ** 0.8 + 0.012; d = np.column_stack([np.cos(q), np.sin(q), 0 * q]) * g.uniform(0.03, 0.08, s)[:, None]; c_ = np.column_stack([u, y + v * 0.225, z]); strands_object(np.stack([c_ - d, c_, c_ + d], 1), hair_paint(0x94804e), 0.0055)
    P = np.concatenate(P); red = g.random(len(P)) < 0.30
    for k, hexes in ((red, (0x5e2832, 0x74383e)), (~red, (0xa89a76, 0x98855e, 0xb3a684))):
        o = caps(P[k, 0], P[k, 1], 0.155 * P[k, 3], 0.062 * P[k, 3], hexes, seed + int(red[0]) + len(hexes)); V_ = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", V_); V_ = V_.reshape(-1, 3); V_[:, 2] += np.repeat(P[k, 2], len(V_) // k.sum()); o.data.vertices.foreach_set("co", V_.ravel())
    if not front: soil((0x33281c, 0x443626))


# ---------------------------------------------------------------- walls

def bracket_arm(axis, way, reach):
    """A trunk that fell just where a wall was wanted, and the shelves that have come out on both sides of it."""
    L = reach or LENGTH[axis] / 2; g = random.Random(90 + 2 * axis + way); at = lambda u, v, z: along(axis, u * way, v, z); end = L if not reach else L - 0.02; o = log(at(-0.02, 0, 0.20), at(end + (0.02 if not reach else 0), 0, 0.20), 0.200, barky(axis), 5 + axis, ends=bool(reach)); bpy.context.view_layer.update(); n = int(4600 * L); r = np.random.default_rng(91 + axis + way); u, v = r.uniform(0, end, n), np.clip(r.normal(0, 0.085, n), -0.17, 0.17); k = np.sin(5 * u + axis) + np.sin(13 * u + 30 * v) + 0.6 > 0; P = np.stack(at(u, v, 0), 1) if False else np.column_stack([*along(axis, u * way, v, 0 * u)][:2]); blades(np.column_stack([P, np.arange(n), r.uniform(0.5, 1.2, n), r.integers(3, size=n)])[k], MOSSES, 0.045, seed=92, base=(0.20 + np.sqrt(0.202 ** 2 - v ** 2))[k])
    m = 6 if axis == 0 else 9
    for i in range(m): u = (i + 0.5) / m * (end - 0.04) + 0.02; s = -1 if (i + axis) % 2 else 1; [shelf_(at(u + 0.03 * j, s * 0.17, 0.12 + 0.105 * j + 0.03 * (i % 3)), (0, s) if axis == 0 else (s, 0), (0.15, 0.125, 0.10)[j] * g.uniform(0.85, 1.15), 9 * i + j + axis, (1, 5, 3, 1, 4)[(i + j) % 5]) for j in range(3 if i % 3 else 2)]
    for i in range(3 if axis == 0 else 5): u = (i + 0.35) / (3 if axis == 0 else 5) * end; h = g.uniform(0.13, 0.20); a, b, _ = at(u, g.uniform(-0.04, 0.04), 0); stem(a, b, 0.37, 0.36 + h, 0.018, i, False); big_cap(a, b, 0.34 + h, 0.070 + 0.02 * (i % 2), 0.080 + 0.02 * (i % 2), 0.065, (0, 3, 0, 2, 0)[i], i)
    grass_line(axis, 0, (L + 0.03) * way, 0.17, 120, 930 + 2 * axis + way, 0.08)


def bracket_middle(sides):
    if straight(sides) and sides: return
    for x in ((-0.44, 0.44) if not sides else (0,)): log((x, 0, -0.03), (x, 0, 0.50), 0.215, barky(2), 8, 0.12); [shelf_((x + 0.18 * math.cos(q), 0.18 * math.sin(q), 0.18 + 0.12 * i), (math.cos(q), math.sin(q)), 0.13, i, (1, 5, 3)[i % 3]) for i, q in enumerate((-2.2, -1.3, -0.5))]; stem(x, 0, 0.46, 0.60, 0.085, 4, False); big_cap(x, 0, 0.56, 0.27, 0.30, 0.21, 0, 5, (0, -0.05))


def shelf_wall(sides): pieces(sides, bracket_arm, bracket_middle)


# ---------------------------------------------------------------- big things

def fallen_giant(seed=273):
    """An oak that fell in the wood, long before there was a wood folk to thank it. Eleven families live in it, and one snail."""
    p = plot(3, 2); y, r = p.mid + 0.10, 0.86; g = random.Random(seed); patch(4.5, 4.9, (*MOULDS, 0x3c4a20), seed, 6500, 0.050, shape=lambda u, v: (u, v + p.mid)); a, b = np.array((-1.50, y - 0.62, 0.72)), np.array((1.95, y + 0.62, 0.60)); o = log(a, b, r, barky(0), seed, 0.18); [bpy.data.objects.remove(k) for k in o[1:]]
    d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); t = np.cross(s, d); q = np.linspace(0, 6.283, 61)[:-1]; n = len(q); R_ = lambda k, x: k * r * (1 + 0.05 * np.sin(2 * q + 1) + 0.05 * np.sin(5 * q + x)); rag = 0.10 * np.sin(3 * q + 1) + 0.07 * np.sin(8 * q); rows = [(0.98, -0.02, 0, BARKS[0]), (0.90, -0.05, 1, 0xa48d64), (0.80, -0.04, 1, 0x8c7650), (0.74, 0.08, 0, 0x4a3822), (0.64, 0.9, 0, 0x1a120b), (0.02, 1.2, 0, 0x0e0906)]
    P = np.concatenate([a + np.outer(np.cos(q) * R_(k, x), s) + np.outer(np.sin(q) * R_(k, x), t) + np.outer(x + rag * w, d) for k, x, w, _ in rows]); i = (np.arange(len(rows) - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(len(rows) - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); solid(P, np.stack([i, i + n, j + n, j], 1), tint_paint(0.9), tint=np.concatenate([np.tile(hue(h), (n, 1)) for *_, h in rows]))
    at = lambda u, w, out=1.0: a + d * u + (s * math.cos(w) + t * math.sin(w)) * r * (1 - 0.18 * u / 3.7) * out  # `w` is the angle round the trunk: 1.57 is its top, 3.14 the side towards the camera
    bpy.context.view_layer.update(); G = np.random.default_rng(seed); n = 26000; u, w = G.uniform(0.0, 3.62, n), G.normal(1.75, 0.55, n); k = np.sin(3 * u + 1) + np.sin(5 * w + 2 * u) + 0.5 * np.sin(11 * u) + 0.7 * np.cos(w - 1.6) > 0.1; Q = np.array([at(x, v, 1.0) for x, v in zip(u[k], w[k])]); blades(np.column_stack([Q[:, :2], np.arange(len(Q)), G.uniform(0.5, 1.3, len(Q)), G.integers(3, size=len(Q))]), MOSSES, 0.060, seed=seed, base=Q[:, 2] - 0.01)
    side = lambda w: s * math.cos(w) + t * math.sin(w)
    for i in range(44):  # shelves, in steps along its flank
        u = 0.25 + 3.3 * ((i * 0.618) % 1); w = (2.15, 2.6, 3.05, 3.4)[i % 4] + 0.12 * math.sin(5 * i); shelf_(at(u, w, 0.93), side(w) * (1, 1, 0), g.uniform(0.12, 0.26), i, (1, 5, 3, 4, 1)[i % 5])
    for i, (u, w, h, wide, kind) in enumerate(((0.55, 1.75, 0.62, 0.42, 0), (1.05, 1.35, 0.42, 0.30, 0), (0.18, 1.45, 0.34, 0.20, 0), (1.75, 1.85, 0.50, 0.34, 1), (2.15, 1.50, 0.72, 0.40, 1), (2.75, 1.80, 0.44, 0.30, 2), (3.10, 1.45, 0.58, 0.30, 2), (3.45, 1.85, 0.28, 0.18, 2), (1.42, 1.75, 0.20, 0.12, 5), (2.45, 1.95, 0.20, 0.12, 5))): c = at(u, w, 0.96); stem(c[0], c[1], c[2] - 0.05, c[2] + h - wide * 0.4, wide * 0.17, i); big_cap(c[0], c[1], c[2] + h - wide * 0.5, wide, wide * 1.1, wide * (0.62, 0.42, 0.95, 0.5, 0.8, 0.6)[kind], kind, seed + i)
    for i, (u, w) in enumerate(((0.95, 2.72), (1.85, 2.80), (2.75, 2.70))): c = at(u, w, 1.02); f = side(w); o_ = [ball((0, 0, 0), (0.115, 0.115, 0.02), paint(0xb8782c, glow=0.8)), tube([V((0.13 * math.cos(q_), 0.13 * math.sin(q_), 0.01)) for q_ in np.linspace(0, 6.283, 25)], [0.030] * 25, barky(3), seg=8, n=1), beam((-0.12, 0, 0.012), (0.12, 0, 0.012), 0.014, barky(2), 0), beam((0, -0.12, 0.012), (0, 0.12, 0.012), 0.014, barky(2), 0)]; place(o_, (0, 0, 0)); [k_ for k_ in [aim(o_, tuple(c), tuple(f))]]
    c = a + d * 0.35; ball(tuple(c + (0, 0, -0.10)), (0.075, 0.075, 0.09), paint(0xd89038, glow=1.6)); tube([V(c + (0, 0, 0.55)), V(c + (0, 0, -0.02))], [0.008] * 2, barky(2), seg=5, n=1); c = a - d * 0.30; [lathe([(0, 0), (0.19 - 0.02 * i, 0), (0.19 - 0.02 * i, 0.07), (0, 0.07)], paint(PITH[i % 2], kind="leather", grain=0.8), 30, (c[0] - 0.02 * i + 0.13 * i, c[1] - 0.05 - 0.0 * i, 0.07 * i), raw=True) for i in range(2)]
    for i, (x, v, h, w, k) in enumerate(((-1.75, 1.55, 0.75, 0.30, 0), (-1.35, 1.75, 0.45, 0.18, 0), (1.70, -0.85, 0.55, 0.22, 4), (1.35, -1.15, 0.32, 0.14, 4), (1.95, -0.55, 0.30, 0.12, 4), (0.45, -1.15, 0.26, 0.11, 2), (0.62, -1.35, 0.18, 0.08, 2))): tall_cap(x, p.mid + v, h, w, seed + 20 + i, k)
    [fern(x, p.mid + v, h, i) for i, (x, v, h) in enumerate(((-0.30, -1.25, 0.26), (0.95, -1.0, 0.24), (1.75, 1.35, 0.26), (-0.5, 1.45, 0.24)))]; ring_grass(p, seed, 90)


def snail(x, y, s, seed, turn=0, load=False):
    """The post. It has never lost a letter, and has never delivered one on the day."""
    before = set(bpy.context.scene.objects); T = np.linspace(0, 1, 9); tube([V((-1.05 + 2.0 * t, 0.03 * math.sin(5 * t), 0.085 + 0.05 * math.sin(3.1 * t) + 0.10 * max(0, t - 0.8) / 0.2)) for t in T], [(0.16 * math.sin(3.1 * min(1, 0.10 + 0.86 * t)) ** 0.6 + 0.02, 0.05 + 0.08 * math.sin(3.1 * min(1, 0.08 + t)) ** 0.7) for t in T], paint(0x8a7c5e, kind="skin", rough=0.35), seg=18, side=(0, 1, 0)); ball((0.98, 0, 0.21), (0.15, 0.13, 0.12), paint(0x94866a, kind="skin", rough=0.35)); [(tube([V((1.04, k * 0.05, 0.29)), V((1.12, k * 0.09, 0.42)), V((1.17, k * 0.12, 0.50))], [0.020, 0.014, 0.012], paint(0x94866a, kind="skin", rough=0.35), seg=9), ball((1.175, k * 0.122, 0.51), (0.026, 0.026, 0.026), paint(0x1c1712, rough=0.2))) for k in (-1, 1)]
    n, m = 220, 22; t, q = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 6.283, m)); a = 6.283 * 2.6 * t + 0.6; k = np.exp(-2.35 * t); R_, r = 0.27 * k, 0.215 * k; out = R_ + r * np.cos(q); X, Z, Y = -0.12 + out * np.cos(-a), 0.45 + out * np.sin(-a), r * np.sin(q) * 1.15 - 0.10 * t; C = blend(np.tile(hue(0x54331f), (*t.shape, 1)), hue(0xa58252), np.clip(0.5 + 0.5 * np.sin(60 * t + 0.6 * np.sin(3 * q)) * 0.6 + 0.3 * np.cos(2 * q), 0, 1)); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([i, i + 1, i + n + 1, i + n], 1)
    for f in (1, -1): solid(np.stack([X, Y * f + 0.02, Z], -1).reshape(-1, 3), F[:, ::f], paint(0x808080, tint=True, rough=0.35), tint=C.reshape(-1, 3))
    ball((-0.12, 0.03, 0.45), (0.21, 0.17, 0.21), paint(0x6a452a, rough=0.4))
    if load: leather = paint(0x5a4030, kind="leather", grain=0.5); [box((0.36, 0.13, 0.24), (-0.10, k * 0.36, 0.30), leather, 0.03) for k in (-1, 1)]; [box((0.37, 0.05, 0.13), (-0.10, k * 0.415, 0.38), paint(0x6d5140, kind="leather", grain=0.5), 0.02) for k in (-1, 1)]; [box((0.12, 0.09, 0.006), (-0.16 + 0.09 * j, -0.36, 0.44 + 0.03 * j), paint(0xa89a78), 0.001, (70, 0, 20 * j - 20)) for j in range(3)]; tube([V((-0.10, 0.36 * math.cos(q), 0.32 + 0.38 * max(0, math.sin(q)))) for q in np.linspace(0, math.pi, 13)], [(0.035, 0.012)] * 13, leather, seg=8, n=1)
    o = [k for k in bpy.context.scene.objects if k not in before]; return place(o, (x, y, 0), (0, 0, turn), s)


def snail_post(seed=5): snail(0.0, 0.06, 1.12, seed, 7, True); toad(-1.22, -0.30, 0, 0.22, 0.12, 3, 0); toad(-1.08, -0.42, 0, 0.14, 0.08, 4, 0); grass_round(((-0.4, -0.12, 0.4), (0.5, -0.08, 0.4), (-1.15, -0.32, 0.2)), seed); [ball((x, -0.02 + 0.03 * math.sin(5 * x), 0.004), (0.06, 0.09, 0.004), paint(0x8f957c, rough=0.05)) for x in (-1.36, -1.27, -1.18)]


def snag(seed=263):
    """What is left of the tallest tree in the wood. The upper half lies beside it and has the better tenants."""
    p = plot(2, 1); y = p.mid + 0.1; o = log((-0.62, y + 0.05, -0.05), (-0.68, y + 0.10, 1.35), 0.46, barky(0), seed, 0.22); n = 26
    for i in range(n): q = 6.283 * i / n; h = 0.18 + 0.34 * abs(math.sin(2.6 * q + 1)) + 0.10 * math.sin(7 * q); place(plate([(-0.055, -0.15), (0.055, -0.15), (0.04, h * 0.6), (0.0, h)], 0.05, barky(i), 0.006), (-0.68 + 0.42 * math.cos(q), y + 0.10 + 0.45 * math.sin(q), 1.32), (0, 0, math.degrees(q) + 90))
    for i in range(5): q = -2.8 + 0.62 * i * 1.0; tube([V((-0.64 + 0.40 * math.cos(q), y + 0.42 * math.sin(q), 0.42)), V((-0.64 + 0.60 * math.cos(q), y + 0.70 * math.sin(q), 0.12)), V((-0.64 + 0.86 * math.cos(q), y + 1.05 * math.sin(q), -0.03))], [0.13, 0.10, 0.04], barky(i), seg=10)
    [shelf_((-0.65 + 0.42 * math.cos(q), y + 0.08 + 0.42 * math.sin(q), h), (math.cos(q), math.sin(q)), r, i, k) for i, (q, h, r, k) in enumerate(((-1.9, 0.55, 0.26, 1), (-1.45, 0.76, 0.30, 5), (-1.8, 0.98, 0.24, 3), (-1.1, 1.12, 0.20, 1), (-0.7, 0.62, 0.22, 4), (-2.4, 1.18, 0.18, 5), (-0.9, 0.90, 0.17, 1)))]
    log((-0.12, y - 0.32, 0.30), (1.38, y + 0.35, 0.27), 0.30, barky(1), seed + 1, 0.16); bpy.context.view_layer.update(); [toad(a, y + b, z, h, w, i, k) for i, (a, b, z, h, w, k) in enumerate(((0.28, -0.10, 0.52, 0.62, 0.27, 0), (0.62, 0.02, 0.52, 0.42, 0.20, 0), (0.95, 0.18, 0.50, 0.56, 0.24, 0), (1.22, 0.24, 0.46, 0.30, 0.13, 0), (0.86, -0.62, 0, 0.30, 0.14, 2), (1.05, -0.70, 0, 0.20, 0.10, 2), (-1.20, -0.80, 0, 0.36, 0.17, 3)))]; [shelf_((0.55 + 0.32 * i, y - 0.30 + 0.14 * i, 0.26 + 0.07 * (i % 2)), (0.4, -1), 0.17, i + 20, (1, 3, 5)[i]) for i in range(3)]; fern(-0.12, y - 0.72, 0.22, 4); ring_grass(p, seed, 130)


def cart_ring(seed=262):
    """A pedlar left his cart for a moment to look at a mushroom. That was in the spring of the wet year; the ring has closed since."""
    p = plot(2, 2); y = p.mid; patch(2.6, 4.2, (*MOULDS, 0x3c4a20), seed, 5200, 0.045, shape=lambda u, v: (u, v + p.mid)); w = [paint(h, kind="leather", grain=0.85) for h in (0x5f5138, 0x6d5e42, 0x4f432e)]; iron = paint(0x5a4030, metal=True, rough=0.8)
    place([*[box((1.35, 0.17, 0.05), (0, (i - 1.5) * 0.18, 0.40), w[i % 3], 0.004) for i in range(4)], *[box((1.40, 0.04, 0.12), (0, k * 0.38, 0.50 + 0.14 * j), w[(j + k) % 3], 0.004) for k in (-1, 1) for j in range(2)], *[box((0.05, 0.05, 0.42), (x, k * 0.41, 0.56), w[2], 0.004) for x in (-0.6, 0, 0.6) for k in (-1, 1)], *flat([wheel((-0.10, k * 0.55, 0.40), 0.42, w[1], iron, (0, 20, 0)) for k in (-1, 1)]), *[beam((0.65, k * 0.26, 0.42), (1.35, k * 0.22, 0.62), 0.05, w[0]) for k in (-1, 1)]], (0.02, y - 0.10, -0.20), (6, 13, 16)); G = np.random.default_rng(seed); n = 2600; u, v = G.normal(-0.02, 0.36, n), G.normal(y - 0.05, 0.22, n); blades(np.column_stack([u, v, np.arange(n), G.uniform(0.5, 1.2, n), G.integers(3, size=n)]), MOSSES, 0.06, seed=3, base=0.24 - 0.22 * u); [toad(a, y + b, z, h, r, i, k) for i, (a, b, z, h, r, k) in enumerate(((-0.30, 0.02, 0.28, 0.40, 0.20, 1), (0.10, -0.06, 0.20, 0.28, 0.14, 1), (0.36, 0.10, 0.12, 0.46, 0.22, 1)))]
    for i in range(15): q = 6.283 * i / 15 + 0.2; back = 0.5 + 0.5 * math.sin(q); h = 0.42 + 1.25 * back ** 1.2 + 0.18 * math.sin(5 * i); r = 0.17 + 0.19 * back + 0.03 * math.sin(3 * i); tall_cap(1.12 * math.cos(q) * (1 + 0.04 * math.sin(4 * i)), y + 1.78 * math.sin(q), h, r, seed + i, (0, 0, 4, 0, 1)[i % 5])
    [fern(a, y + b, 0.20, i) for i, (a, b) in enumerate(((-0.75, -0.95), (0.78, -0.80)))]; ring_grass(p, seed, 120)


def puffball(seed=265):
    """It was the size of a cabbage on Friday. The council has forbidden sneezing within forty yards."""
    p = plot(3, 3); y = p.mid + 0.35; patch(4.3, 6.8, (*MOULDS, 0x3c4a20), seed, 8200, 0.05, shape=lambda u, v: (u, v + p.mid)); g = np.random.default_rng(seed); a, b, h = 1.82, 2.45, 2.35; n, m = 260, 130; q, t = np.meshgrid(np.linspace(0, 6.283, n, endpoint=False), np.linspace(0.0, 1.0, m)); u = t * math.pi * 0.93; R_ = np.sin(u) ** 0.88 * (1 + 0.025 * np.sin(3 * q + 1) + 0.05 * np.abs(np.sin(4.5 * q)) * np.clip(t - 0.72, 0, 1) / 0.28); H_ = 0.46 + 0.54 * np.cos(u); bump = np.abs(np.sin(24 * q) * np.sin(38 * t)) ** 0.7 * np.clip(1.15 - t, 0, 1); mouth_ = np.exp(-(t / 0.075) ** 4); k = np.clip(0.55 + 0.3 * np.sin(2 * q + 5 * t) + 0.25 * bump - 0.3 * t, 0, 1); C = blend(np.tile(hue(0x86775a), (*t.shape, 1)), hue(0xb5a98a), k); C = blend(C, hue(0x5e4a2c), 0.75 * np.clip(np.sin(3 * q + 2) * np.sin(7 * t + q) * 1.6 - 0.75, 0, 1)); C = blend(C, hue(0x2a1c10), mouth_); C = blend(C, hue(0x4f5a2c), np.clip((t - 0.86) / 0.12, 0, 1) * 0.8); s_ = 1 + 0.020 * bump; i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); solid(np.stack([a * R_ * s_ * np.cos(q), y + b * R_ * s_ * np.sin(q), h * H_ * s_ - 0.22 * mouth_ + 0.02], -1).reshape(-1, 3), np.stack([i, i + n, j + n, j], 1), tint_paint(0.9), tint=np.clip(C, 0.003, 1).reshape(-1, 3))
    q = np.linspace(0, 6.283, 28, endpoint=False); many(np.column_stack([0.27 * np.cos(q), y + 0.36 * np.sin(q), np.full(28, h * 0.985)]), np.column_stack([np.full(28, 0.05), np.full(28, 0.07), g.uniform(0.10, 0.26, 28)]), (0x9a8a68, 0x86775a), turn=np.column_stack([22 * np.sin(q), 22 * np.cos(q) * -1, np.degrees(q)]) + g.normal(0, 6, (28, 3)), seed=3, kind="cloth", bevel=0.02); c = 160; z = g.random(c) ** 1.5; pellets(np.column_stack([g.normal(0.10 + 0.5 * z, 0.10 + 0.24 * z), y + g.normal(0, 0.16 + 0.2 * z), h + 0.12 + 0.62 * z]), 0.018, (0x7a5a30, 0x94703c, 0x634626), 6, 1.0)
    rope = paint(0x94804e, kind="leather", grain=0.5); at = lambda q, t: V((a * 1.025 * math.sin(t * math.pi * 0.93) ** 0.88 * math.cos(q), y + b * 1.025 * math.sin(t * math.pi * 0.93) ** 0.88 * math.sin(q), h * 1.02 * (0.46 + 0.54 * math.cos(t * math.pi * 0.93)) + 0.03))
    for t in (0.26, 0.50): tube([at(q, t) for q in np.linspace(0, 6.283, 73)], [0.026] * 73, rope, seg=7, n=1)
    for i in range(12): q = 6.283 * i / 12 + 0.26; tube([at(q, t) for t in np.linspace(0.26, 0.74, 14)] + [V((a * 1.22 * math.cos(q), y + b * 1.18 * math.sin(q), 0.05))], [0.022] * 15, rope, seg=7, n=1); e = (a * 1.22 * math.cos(q), y + b * 1.18 * math.sin(q)); beam((e[0], e[1], -0.04), (e[0] * 1.03, e[1] + 0.03 * math.sin(q), 0.22), 0.055, barky(i))
    ladder(0.72, 0.02, timber(0x6d5e42), y - b * 0.62, 1.95, 0.80); x, v = -0.62, y - b * 1.03; m = [paint(k, kind="leather", grain=0.8) for k in (0x6d5a42, 0x7b6a4e)]; box((0.66, 0.05, 0.36), (x, v - 0.15, 0.62), m[1], 0.01, (0, 4, 0)); [beam((x + k * 0.22, v - 0.12, 0), (x + k * 0.22, v - 0.12, 0.66), 0.05, m[0]) for k in (-1, 1)]; [box((0.44 - 0.10 * j, 0.008, 0.030), (x, v - 0.18, 0.70 - 0.075 * j), paint(0x2a2015), 0, (0, 4, 0)) for j in range(3)]
    for i, (u, v, r) in enumerate(((-1.62, -2.05, 0.30), (-1.20, -2.45, 0.20), (1.72, -1.72, 0.26), (1.45, -2.25, 0.36), (1.02, -2.55, 0.17), (-1.95, -1.35, 0.17), (-1.85, 2.2, 0.32))): baby(u, p.mid + v, r, i)
    [fern(u, p.mid + v, 0.26, i) for i, (u, v) in enumerate(((-0.1, -2.7), (1.98, 0.6), (-2.0, 0.4)))]; ring_grass(p, seed, 100)


def baby(x, y, r, seed, ripe=False, z=0.0):
    """A puffball, white and firm, or brown, open on top and full of what one must not breathe."""
    g = np.random.default_rng(seed); m = paint(0x8d7650 if ripe else 0xafa384, rough=0.9, kind="cloth"); o = lathe([(0.45 * r, 0), (0.55 * r, 0.10 * r), (0.95 * r, 0.62 * r), (1.0 * r, 1.0 * r), (0.80 * r, 1.48 * r), (0.40 * r, 1.74 * r), (0.16 * r, 1.80 * r), *([(0.13 * r, 1.66 * r), (0, 1.60 * r)] if ripe else [(0, 1.81 * r)])], m, 44, (x, y, z), wobble=lambda q, k: 1 + 0.03 * math.sin(3 * q + seed) + 0.05 * abs(math.sin(4 * q)) * max(0, 0.25 - k) * 4, raw=True); n = int(60 + 200 * r); q, t = g.uniform(0, 6.283, n), g.uniform(0.35, 0.95, n); R_ = np.interp(t, (0, 0.34, 0.55, 0.82, 0.96, 1), np.array((0.5, 0.95, 1.0, 0.80, 0.40, 0.16)) * r); pellets(np.column_stack([x + R_ * np.cos(q), y + R_ * np.sin(q), z + 1.80 * r * t]), 0.030 * r ** 0.5, (0x7b6545, 0x8d7650) if ripe else (0x9a8c6c, 0xb8ad90), seed, 0.8); return o


def ripe_ones(seed=1):
    """Ripe. One of them has begun without waiting for anybody."""
    spots = ((-0.40, 0.18, 0.25), (0.08, 0.26, 0.29), (0.52, 0.12, 0.23), (-0.16, -0.24, 0.23), (0.28, -0.26, 0.19))
    for i, (x, y, r) in enumerate(spots): baby(x, y, r, i, True); tube([V((x + 1.03 * r * math.cos(q), y + 1.03 * r * math.sin(q), 0.98 * r)) for q in np.linspace(0, 6.283, 41)], [(0.16 * r + 0.012, 0.016)] * 41, paint(DANGER, rough=0.7), seg=7, n=1, side=(0, 0, 1)); tube([V((x - 0.04, y - 1.05 * r, 1.0 * r)), V((x - 0.06, y - 1.12 * r, 0.75 * r))], [(0.022, 0.006)] * 2, paint(DANGER, rough=0.7), seg=6, n=1)
    g = np.random.default_rng(seed); n = 110; t = g.random(n); pellets(np.column_stack([0.08 + 0.10 * t + g.normal(0, 0.03 + 0.09 * t), 0.24 + g.normal(0, 0.04 + 0.05 * t), 0.52 + 0.34 * t]), 0.013, (0x7a5a30, 0x94703c, 0x5e4327), 3, 1.0); warning(-0.66, 0.0, 0.98, 5, 5); grass_round(tuple((x, y - 0.06, r) for x, y, r in spots), seed)


def harvest(seed=1):
    """Baskets of caps, picked this morning, under protest."""
    for i, (x, y, r, h) in enumerate(((-0.28, 0.18, 0.31, 0.38), (0.38, 0.12, 0.27, 0.32), (0.08, -0.26, 0.23, 0.24))):
        n = 14; q = np.linspace(0, 6.283, 4 * n + 1); lathe([(r * 0.80, 0.0), (r * 0.98, h)], paint(0x3a2a18), 30, (x, y, 0), raw=True); [tube([V((x + (r * (0.82 + 0.18 * z / h) + 0.012 * math.cos(2 * n * a / 2 + j * math.pi)) * math.cos(a), y + (r * (0.82 + 0.18 * z / h) + 0.012 * math.cos(2 * n * a / 2 + j * math.pi)) * math.sin(a), z)) for a in q], [0.017] * len(q), paint((0x7b5c38, 0x8d6d44, 0x6a4d2f)[j % 3], kind="leather", grain=0.6), seg=6, n=1) for j, z in enumerate(np.arange(0.02, h + 0.01, 0.034))]; tube([V((x + r * math.cos(a), y, h + r * 0.95 * math.sin(a))) for a in np.linspace(0, math.pi, 17)], [0.020] * 17, paint(0x7b5c38, kind="leather", grain=0.6), seg=7, n=1)
        g = random.Random(i + seed); [big_cap(x + g.uniform(-0.55, 0.55) * r, y + g.uniform(-0.6, 0.5) * r, h - 0.02 + 0.03 * j, r * 0.36, r * 0.38, r * 0.24, ((1, 4), (0, 0), (2, 3))[i][j % 2], 10 * i + j, (g.uniform(-0.3, 0.3), g.uniform(-0.2, 0.3))) for j in range(6)]
    big_cap(0.52, -0.36, 0.03, 0.10, 0.11, 0.07, 1, 3, (0.2, 0.2)); grass_round(((-0.28, 0.08, 0.32), (0.38, 0.02, 0.28), (0.08, -0.32, 0.24)), seed)


def rain_barrels(seed=2):
    """Rain, by year. The wet one was the best and the most."""
    iron = paint(0x4a4038, metal=True, rough=0.8); [barrel(x, y, r, timber(h), iron, 0.0) for x, y, r, h in ((-0.34, 0.20, 0.215, 0x5f5138), (0.20, 0.26, 0.225, 0x6d5e42), (0.52, -0.12, 0.17, 0x54432f))]; [ball((x, y, z), (r, r, 0.012), paint(0x2c3a34, rough=0.05)) for x, y, r, z in ((0.20, 0.26, 0.17, 0.66),)]; [shelf_((-0.34 + 0.20 * math.cos(q), 0.20 + 0.20 * math.sin(q), h), (math.cos(q), math.sin(q)), 0.10, i, (1, 5, 3)[i]) for i, (q, h) in enumerate(((-1.9, 0.22), (-1.3, 0.34), (-1.6, 0.48)))]; [toad(x, y, 0, h, w, i, 0) for i, (x, y, h, w) in enumerate(((-0.10, -0.24, 0.26, 0.13), (-0.26, -0.34, 0.17, 0.09), (0.14, -0.38, 0.13, 0.07)))]; grass_round(((-0.34, 0.08, 0.24), (0.20, 0.14, 0.24), (0.52, -0.20, 0.18)), seed)


def spore_jars(seed=3):
    """A hollow log, used as a cupboard: seed for the next hundred years, sorted by temper."""
    log((-0.62, 0.20, 0.24), (0.56, 0.28, 0.24), 0.25, barky(0), 9, 0.10); bpy.context.view_layer.update(); [toad(x, 0.24, 0.45, h, w, i, k) for i, (x, h, w, k) in enumerate(((-0.40, 0.26, 0.13, 3), (0.30, 0.32, 0.15, 3)))]; [glow_jar(x, y, 0, s) for x, y, s in ((-0.34, -0.20, 1.7), (0.02, -0.14, 2.0), (0.34, -0.22, 1.6))]; sack(0.60, 0.0, 0.34, paint(0x6e6044), 4); [glow_jar(x, 0.22, 0.47, 1.3) for x in (-0.12, 0.05)]; grass_round(((-0.4, 0.0, 0.3), (0.2, 0.0, 0.3), (0.6, -0.1, 0.2)), seed)


GREEN_ROCK = (0x5f6050, 0x6e6f5c, 0x525345, 0x787865)
def stump_stair(seed=2):
    """The stump of a tree that nobody dared to thank. Somebody cut steps into it, for somebody small."""
    log((0.0, 0.18, -0.04), (0.03, 0.20, 0.88), 0.46, barky(3), 12, 0.0); y = 0.19; lathe([(0.43, 0.875), (0.43, 0.885), (0, 0.885)], paint(PITH[0], kind="leather", grain=0.8), 40, (0.03, y, 0), raw=True); [tube([V((0.03 + r * math.cos(q) * (1 + 0.03 * math.sin(3 * q)), y + r * math.sin(q), 0.889)) for q in np.linspace(0, 6.283, 33)], [0.006] * 33, paint(0x6a5436), seg=5, n=1) for r in (0.08, 0.16, 0.24, 0.32, 0.39)]
    for i in range(5): q = -2.7 + 0.46 * i; tube([V((0.36 * math.cos(q), y + 0.36 * math.sin(q), 0.32)), V((0.54 * math.cos(q), y + 0.54 * math.sin(q), 0.08)), V((0.70 * math.cos(q), y + 0.66 * math.sin(q), -0.03))], [0.11, 0.08, 0.03], barky(i), seg=10)
    [shelf_((0.44 * math.cos(q), y + 0.44 * math.sin(q), 0.16 + 0.125 * i), (math.cos(q), math.sin(q)), 0.18, i, 1) for i, q in enumerate(np.linspace(-2.4, -0.6, 6))]; toad(0.02, y + 0.08, 0.88, 0.62, 0.34, 3, 0); toad(0.26, y - 0.12, 0.88, 0.30, 0.15, 4, 0); toad(-0.24, y - 0.10, 0.88, 0.22, 0.11, 5, 0); glow_jar(-0.14, y + 0.2, 0.885, 1.0); grass_round(((0, y - 0.10, 0.48),), seed)


def split_rock(seed=3):
    """The rock was there first. It has been asked to take that into account."""
    m = [paint(h, kind="ashlar", grain=0.25) for h in GREEN_ROCK]; boulder((-0.36, 0.16, 0.34), (0.34, 0.42, 0.62), 4, m[0], 1.0, 0.09, facets=10); boulder((0.40, 0.14, 0.28), (0.32, 0.40, 0.50), 5, m[1], 1.0, 0.09, facets=10); boulder((0.24, -0.30, 0.08), (0.20, 0.16, 0.16), 6, m[2], 1.0, 0.1, facets=8); bpy.context.view_layer.update(); moss_on([o for o in bpy.context.scene.objects if o.type == "MESH"][:3], 800, MOSSES, 7, 0.045, 0.4); stem(0.02, 0.10, -0.03, 1.12, 0.17, 5); big_cap(0.02, 0.08, 1.02, 0.56, 0.60, 0.40, 1, 5, (0.05, -0.05)); toad(-0.10, -0.32, 0, 0.26, 0.13, 7, 1); grass_round(((-0.36, 0.0, 0.34), (0.40, -0.02, 0.32)), seed)


def ink_caps(x, y, h, w, seed):
    """Tall and narrow, and by evening they have dripped away."""
    stem(x, y, -0.03, h * 0.72, w * 0.20, seed, False); n = 40; lathe([(w * 1.02, 0.0), (w * 0.95, 0.16 * h), (w * 0.78, 0.34 * h), (w * 0.46, 0.50 * h), (w * 0.14, 0.57 * h), (0, 0.58 * h)], paint(0xa2957a, kind="cloth", rough=0.9), 60, (x, y, h * 0.42), wobble=lambda q, k: 1 + 0.03 * math.sin(15 * q + seed) - 0.03 * (k < 0.05) * math.sin(9 * q), raw=True); lathe([(w * 1.045, -0.02 * h), (w * 1.035, 0.05 * h), (w * 0.99, 0.11 * h)], paint(0x2a2228, rough=0.35), 60, (x, y, h * 0.42), wobble=lambda q, k: 1 + 0.02 * math.sin(15 * q + seed), raw=True); g = np.random.default_rng(seed); q, t = g.uniform(0, 6.283, 40), g.uniform(0.2, 0.9, 40); R_ = np.interp(t * 0.58, (0, 0.16, 0.34, 0.50, 0.58), np.array((1.02, 0.95, 0.78, 0.46, 0.0)) * w); many(np.column_stack([x + R_ * 1.02 * np.cos(q), y + R_ * 1.02 * np.sin(q), h * (0.42 + 0.58 * t)]), np.array((0.03, 0.10 * w + 0.05, 0.10)), (0x7c6a4c, 0x8e7b5a), turn=np.column_stack([0 * q, 0 * q + 14, np.degrees(q)]), seed=seed, kind="cloth", bevel=0.012); [tube([V((x + w * 1.03 * math.cos(q), y + w * 1.03 * math.sin(q), 0.42 * h)), V((x + w * 1.03 * math.cos(q), y + w * 1.03 * math.sin(q), 0.42 * h - 0.05 - 0.05 * (i % 3)))], [0.014, 0.008], paint(0x1f1a20, rough=0.2), seg=6, n=1) for i, q in enumerate(np.linspace(-2.7, -0.4, 7))]


def forest_2():
    """Ink caps. Signatures from this wood are not valid after sunset."""
    for i, (x, y, h, w) in enumerate(((-0.34, 0.80, 2.60, 0.33), (0.42, 0.66, 2.10, 0.28), (0.04, 0.12, 1.60, 0.23), (-0.54, -0.06, 1.15, 0.18), (0.54, -0.22, 0.85, 0.15), (-0.20, -0.42, 0.50, 0.10))): ink_caps(x, y, h, w, 274 + i)
    tufts(420, 274, hexes=MOSSES); fern(0.24, -0.50, 0.18, 2)


def forest_3():
    """A dead birch that is more alive than it ever was."""
    tube([V((-0.30, 0.55, -0.05)), V((-0.26, 0.56, 0.9)), V((-0.32, 0.60, 1.9)), V((-0.22, 0.62, 2.55))], [0.20, 0.17, 0.14, 0.09], barky(1), seg=16); [shelf_((-0.28 + 0.15 * math.cos(q), 0.56 + 0.15 * math.sin(q), h), (math.cos(q), math.sin(q)), r, i, k) for i, (q, h, r, k) in enumerate(((-1.9, 0.55, 0.26, 1), (-1.0, 0.85, 0.30, 5), (-2.2, 1.15, 0.27, 1), (-1.3, 1.42, 0.24, 3), (-0.6, 1.70, 0.21, 5), (-2.0, 1.92, 0.19, 1), (-1.2, 2.20, 0.16, 3)))]; [tall_cap(x, y, h, w, 281 + i, k) for i, (x, y, h, w, k) in enumerate(((0.44, 0.80, 2.45, 0.50, 4), (0.28, 0.10, 1.55, 0.38, 3), (-0.50, -0.16, 0.95, 0.26, 2), (0.60, -0.34, 0.62, 0.17, 2), (0.02, -0.40, 0.44, 0.14, 0)))]; [fern(x, y, 0.19, i) for i, (x, y) in enumerate(((-0.22, -0.46), (0.40, -0.52)))]; tufts(420, 282, hexes=MOSSES)


def fairy_ring(i, x, y, turn, g, p): h = g.uniform(0.15, 0.27); toad(x, y, 0, h, h * g.uniform(0.50, 0.62), 40 + i, (3, 3, 1)[i % 3])  # they come up round every hill, and stay out of the middle
def small_ring(seed=1): cluster(120, 0.7, 0.9, seed, MOSSES, 0.06); q = np.arange(11) / 11 * 6.283; g = np.random.default_rng(seed); caps(0.20 * np.cos(q), 0.29 * np.sin(q), g.uniform(0.06, 0.10, 11), g.uniform(0.026, 0.040, 11), (0xa89a78, 0x8e7a56, 0x74383e), 4)
def one_snail(seed=2): cluster(90, 0.6, 0.8, seed, MOSSES, 0.05); snail(0, 0, 0.26, 3, 24)
def oak_leaves(seed=3): g = np.random.default_rng(seed); leafy(np.column_stack([g.normal(0, 0.15, 26), g.normal(0, 0.20, 26), np.full(26, 0.02)]), np.tile((0, 0, 1.0), (26, 1)), 0.055, (0x55402a, 0x7a5a30, 0x9a7440), seed, wild=0.35); cluster(50, 0.6, 0.8, seed, MOSSES, 0.05)
def acorns(seed=4): cluster(90, 0.6, 0.8, seed, MOSSES, 0.05); g = np.random.default_rng(seed); [place([ball((0, 0, 0.035), (0.026, 0.026, 0.038), paint(0x8a6c3c, rough=0.35)), lathe([(0.030, 0.045), (0.028, 0.062), (0, 0.072)], barky(2), 14, raw=True)], (g.normal(0, 0.12), g.normal(0, 0.16), 0.02), (84, 0, g.uniform(0, 360))) for _ in range(5)]
def two_caps(seed=5): toad(-0.04, 0.03, 0, 0.17, 0.10, 3, 0); toad(0.12, -0.06, 0, 0.11, 0.065, 4, 0); cluster(110, 0.6, 0.8, seed, MOSSES, 0.06)


WET_EARTH = (0x33281c, 0x443626, 0x58482f)


def great_caps(p, r, skin, seed):
    """No tree at all. It came up one wet night, the size of a barn, and nobody has liked to ask what it is waiting for."""
    A, B, mid, at = canopy(p, 0.10); s = sheet_deep(); L = ((0.10, 0.14, 0.88, 1.0, 4), (-0.66, -0.42, 0.44, 0.66, 1), (0.64, -0.64, 0.38, 0.52, 3), (-0.12, -0.80, 0.22, 0.34, 4), (-0.80, 0.74, 0.24, 0.80, 3), (0.86, 0.80, 0.20, 0.72, 1), (0.93, -0.10, 0.17, 0.50, 2), (-0.95, 0.12, 0.15, 0.55, 2)); patch(2, 2, (*MOULDS[:2], *MOSSES[:2]), seed, 2600 * p.W * p.H, 0.045, shape=spread(p, seed, 0.40))
    for i, (u, v, a, h, kind) in enumerate(L):
        a *= min(A, B); z = mid[2] * h; c = at(np.array(u), np.array(v), np.array(0.0)); y = c[1] + (c[2] - z) * UPWARDS[2] / UPWARDS[1]; high = a * (0.46, 0.60, 0.52)[i % 3]; stem(c[0], y + 0.05, -0.03, z + high * 0.35, a * 0.24, seed + i, False); big_cap(c[0], y, z - high * 0.45, a, min(a / s * 0.94, a * 1.5), high, kind, seed + i, (0.05 * (-1) ** i, 0.04))
    own["cast"] = under_crown(p, 0.9)


def great_stem(p, r, high, skin, seed, y): o = [stem(0, y, -0.04, high * 1.25, r * 1.05, seed, False, skin)]; [toad(k * (p.x - 0.22), y - v, 0, h, w, seed + i, i % 2) for i, (k, v, h, w) in enumerate(((-1, 0.6, 0.34, 0.17), (1, 1.4, 0.26, 0.14), (-1, 1.0, 0.20, 0.10), (1, 0.3, 0.42, 0.20)))]; return o
ROOTY = dict(greens=(0x2c3a18, 0x465a26, 0x6b7c3a), bark=0x9a8c6c, ground=(*MOULDS[:2], *MOSSES[:2]), top=great_caps, foot=great_stem)
GROUNDS = {"plain": moss_floor, "road": log_path, "water": rain_pond, "ford": sawn_ford, "marsh": sop, "forest": deep_mould, "hill": moss_down}
THINGS = {**set_of_houses(StumpHouse, StumpHouse), **set_of_houses(CapHouse, None, [(2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 2, 2)], "b"),
          "rocks-2x1": snag, "rocks-2x2": lambda: crags(2, 2, 1.6, 266, GREEN_ROCK, ((-0.1, 0.3, 1.0), (0.5, 0.0, 0.7)), MOSSES), "rocks-2x2b": cart_ring, "rocks-3x2": lambda: crags(3, 2, 1.7, 267, GREEN_ROCK, ((0.35, 0.3, 1.0), (-0.45, 0.2, 0.75)), MOSSES), "rocks-3x2b": fallen_giant, "rocks-3x3": lambda: crags(3, 3, 2.1, 268, GREEN_ROCK, ((-0.1, 0.35, 1.0), (0.6, 0.05, 0.62), (-0.6, -0.25, 0.55)), MOSSES), "rocks-3x3b": puffball,
          **trees_of("great-tree", 2, 2, seed=84, **ROOTY), **trees_of("great-tree", 3, 3, seed=89, **ROOTY), **hills(261, fairy_ring, 0.27, turf=(0x6a6a2c, 0x8a8438, 0xa59a4a, 0xb5a95c), soil_=WET_EARTH[:2], stone=GREEN_ROCK[:3]), "crates-2x1": snail_post, "forest": forest, "forest-2": forest_2, "forest-3": forest_3,
          "rocks": lambda: rocks_group(GREEN_ROCK, 6), "rocks-2": stump_stair, "rocks-3": split_rock, "crates": harvest, "crates-2": rain_barrels, "crates-3": spore_jars, "powder": ripe_ones, "crops": cap_bed, "crops-front": lambda: cap_bed(True), "rubble": lambda: rubble(0x6a6a58, 0x54432f),
          **{f"trench{'-front' * front}": (lambda front=front: trench(front, WET_EARTH, BARKS[:3])) for front in (False, True)}, **{f"{name}-{n}": (lambda n=n, build=build: build(n)) for name, build in (("wall", lambda n: wall(n, (GREEN_ROCK, (0x7f7f69, 0x8a8a72, 0x74745f), (0x4c5330, 0x5a603a, 0x454a2e)))), ("low-wall", shelf_wall), ("hedge", lambda n: hedge(n, (0x2f3d1a, 0x4a5e28, 0x728442), (0xa89a78, 0.05)))) for n in range(16)},
          "detail-1": small_ring, "detail-2": one_snail, "detail-3": oak_leaves, "detail-4": acorns, "detail-5": two_caps, "detail-6": lambda: pebbles(GREEN_ROCK, 6), "detail-7": lambda: fallen_branch(0x54432f, 7), "detail-8": lambda: puddle((0x2a2c20, 0x5f6650), WET_EARTH, 8)}
