"""What grows: trees, bushes, tufts."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *


OAK, LIME, DARK = (0x26371a, 0x435a2a, 0x657a40), (0x2f401f, 0x526730, 0x768847), (0x203320, 0x385230, 0x587044)
BARK = 0x51463a


def leafy(P, N, size, greens, seed, wild=0.55, flecks=None, tone=0.0):
    """A leaf at each point, turned roughly outwards. Each is two halves folded along the middle, in a shade between the three greens. `flecks` is a colour for blossoms and the share of leaves that are some."""
    rnd = np.random.default_rng(seed); n = len(P); unit = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True); N = unit(N + rnd.normal(0, wild, (n, 3))); u = unit(np.cross(N, rnd.normal(size=(n, 3)))); w = np.cross(N, u); s = (size * rnd.uniform(0.7, 1.3, n))[:, None]
    V_ = np.stack([P - u * s, P - w * s * 0.55 + N * s * 0.2, P + u * s, P + w * s * 0.55 + N * s * 0.2], 1).reshape(-1, 3); k = np.clip(rnd.normal(0.45, 0.28, n) + 0.25 * N[:, 2] + tone, 0, 1)[:, None]; a, b, c = (hue(h) for h in greens); C = np.where(k < 0.5, a + (b - a) * 2 * k, b + (c - b) * (2 * k - 1))
    if flecks: f = rnd.random(n) < flecks[1]; C[f] = hue(flecks[0]) * rnd.uniform(0.85, 1.1, (f.sum(), 1))
    i = np.arange(n)[:, None] * 4; return solid(V_, np.concatenate([i + (0, 1, 2), i + (0, 2, 3)], 0), tint_paint(0.6), tint=np.repeat(C, 4, 0))


def toadstool(x, y, high, wide, seed, hexes=(0x3a2a1c, 0x6b5232), stem=(0x6e6249, 0x8d8064), shape=None):
    """A mushroom as large as a tree, and old: its cap is warped, split at the rim and stained, with gills below. `shape` is 0 for a flat cap, 1 for a bell, 2 for one that has turned up into a funnel and shows its gills."""
    r = np.random.default_rng(seed); shape = seed % 3 if shape is None else shape; n = 168; q = np.linspace(0, 6.283, n, endpoint=False); a, b, c, d, e, f = r.uniform(0, 6.283, 6); lean = r.normal(0, 0.07, 2); rows = []
    split = sum(np.exp(-((np.angle(np.exp(1j * (q - s_)))) / 0.045) ** 2) for s_ in np.append(r.uniform(3.4, 6.0, 2), r.uniform(0, 6.283, 3))); warp = 1 + 0.10 * np.sin(2 * q + a) + 0.06 * np.sin(3 * q + b) + 0.025 * np.sin(9 * q + c) - 0.24 * split; hang = 0.10 * np.sin(2 * q + d) + 0.06 * np.sin(5 * q + e)
    top = (lambda t: 0.36 * (1 - t ** 2.4) - 0.13 * math.exp(-(t / 0.30) ** 2), lambda t: 0.78 * (1 - t ** 2.0) ** 0.75, lambda t: -0.62 * (1 - t ** 1.5))[shape]; crown = (0.36, 0.78, 0.10)[shape] * wide; under = high - crown; foot = 0.21 * wide * (1.15 if shape < 2 else 0.95); pale, dark = hue(stem[1]), hue(stem[0]); skin = [hue(h) for h in hexes]; fibre = 0.5 + 0.5 * np.sin(23 * q + a) * np.sin(9 * q + b)
    neck = under + (0.05 if shape < 2 else -0.62) * wide; at = lambda h: np.array((lean[0] * h + 0.05 * wide * math.sin(2.6 * h / high + a), lean[1] * h))
    for t in np.linspace(0, 1, 16): h = neck * t; k = foot * (1.55 - 0.75 * t ** 0.5 + 0.10 * math.sin(7 * t + c)) * (1 + 0.06 * np.sin(3 * q + d + t) + 0.03 * np.sin(8 * q + 3 * t)) ; o = at(h); rows.append((o[0] + k * np.cos(q), o[1] + k * np.sin(q), 0 * q + h - 0.03, (dark + (pale - dark) * np.clip(0.25 + 0.55 * t + 0.35 * (fibre - 0.5), 0, 1)[:, None])))
    o = at(under); gill = np.abs(np.sin(42 * q))
    for t in np.linspace(0.22, 0.985, 12): h = top(t) if shape == 2 else top(1) + 0.05 * (1 - t); w = 0.05 + 0.07 * (1 - t); rows.append((o[0] + wide * t * warp ** (t ** 2) * np.cos(q), o[1] + wide * t * warp ** (t ** 2) * np.sin(q), under + wide * (h - w + hang * t ** 3 - 0.045 * gill * math.sin(math.pi * t) ** 0.5), (hue(0x1d150d) + (hue(0x7a6846) - hue(0x1d150d)) * (gill ** 1.6 * (0.45 + 0.55 * t))[:, None])))
    for t in np.linspace(1, 0.0, 26):
        lump = 0.014 * np.sin(7 * q + 9 * t + e) + 0.012 * np.sin(4 * q - 13 * t + f); zone = 0.5 + 0.5 * math.sin(17 * t + 1.5 * math.sin(5 * t + a)); stain = np.clip(np.sin(2 * q + 5 * t + b) + np.sin(5 * q - 7 * t + c) - 0.8, 0, 1); k = np.clip(0.95 * t ** 2.5 + 0.22 * (zone - 0.5) + 0.18 * np.sin(31 * q + a) * t ** 3 + r.normal(0, 0.06, n), 0, 1); C = skin[0] + (skin[1] - skin[0]) * k[:, None]; C = C * (1 - 0.45 * stain[:, None]); C = np.where((t > 0.97) | (split * t ** 3 > 0.35)[:, None], hue(0x2a1d12), C); rows.append((o[0] + wide * t * warp ** (t ** 2) * np.cos(q), o[1] + wide * t * warp ** (t ** 2) * np.sin(q), under + wide * (top(t) + hang * t ** 3 + lump - 0.05 * split * t ** 2), C))
    m = len(rows); i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); P = np.concatenate([np.stack([x + u, y + v, w], 1) for u, v, w, _ in rows]); solid(P, np.stack([i, j, j + n, i + n], 1), tint_paint(0.85), tint=np.clip(np.concatenate([w[3] for w in rows]), 0.003, 1))
    if shape < 2:  # a torn veil round the stem
        t = np.linspace(0, 1, 5)[:, None]; w = at(neck * 0.72); k = foot * (0.92 + 0.75 * t) * (1 + 0.10 * np.sin(5 * q + d)); i = (np.arange(4)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(4)[:, None] * n + (np.arange(n) + 1) % n).ravel(); solid(np.stack([x + w[0] + k * np.cos(q), y + w[1] + k * np.sin(q), neck * 0.74 - foot * (0.8 + 0.35 * np.sin(4 * q + a) + 0.2 * np.sin(11 * q)) * t ** 1.4], -1).reshape(-1, 3), np.stack([i, j, j + n, i + n], 1), tint_paint(0.9), tint=np.tile(dark * 0.8 + pale * 0.2, (5 * n, 1)))


def bough(a, b, r0, r1, bark, sag=0.0, seg=8):
    """A limb from a to b that leaves its parent upright and bends outwards."""
    a, b = V(a), V(b); return tube([a, a.lerp(b, 0.5) + V((0, 0, (b - a).length * (0.14 - sag))) - V(((b - a).x, (b - a).y, 0)) * 0.10, b], [r0, (r0 + r1) / 2, r1], bark, seg=seg)


def tree(x, y, height, seed, greens=OAK, bark=BARK, spread=0.21, clear=0.42, clumps=17, leaf=0.030, thick=0.026, each=780, fruit=None):
    """A broad-leaved tree: a bare trunk to walk past, boughs, and a crown of separate clumps with sky between them. `spread` and `clear` are shares of its height; `fruit` is a colour and how many."""
    rnd = np.random.default_rng(seed); skin = paint(bark, kind="leather", grain=0.7); h, r = height, height * thick; lean = rnd.normal(0, 0.025, 2) * h; fork = V((x + lean[0], y + lean[1], h * clear))
    tube([V((x, y, -0.03)), V((x + lean[0] * 0.2, y + lean[1] * 0.2, h * 0.07)), V((x + lean[0] * 0.7, y + lean[1] * 0.4, h * clear * 0.6)), fork], [r * 1.55, r * 1.02, r * 0.88, r * 0.78], skin, seg=14)
    for q in rnd.uniform(0, 6.283) + np.array((0, 1.4, 2.7, 4.2)): tube([V((x, y, r * 1.4)), V((x + math.cos(q) * r * 1.6, y + math.sin(q) * r * 1.6, r * 0.45)), V((x + math.cos(q) * r * 3.0, y + math.sin(q) * r * 3.0, -0.015))], [r * 0.62, r * 0.42, r * 0.15], skin, seg=8)
    P, N = [], []; mid = np.array(fork) + (0, 0, h * (1 - clear) * 0.50); wide = np.array((spread, spread, (1 - clear) * 0.42)) * h; main = [np.array(fork)]
    for i in range(clumps):
        t = (i + 0.5) / clumps; q = i * 2.39996 + rnd.uniform(-0.3, 0.3); up = 1 - 1.75 * t; flat_ = math.sqrt(max(0, 1 - up * up)); c = mid + np.array((math.cos(q) * flat_, math.sin(q) * flat_, up)) * wide * rnd.uniform(0.80, 1.05); s = h * spread * rnd.uniform(0.38, 0.62) * (1.12 - 0.3 * abs(up))
        root = fork if i % 3 or up > 0.6 else V((x + lean[0] * 0.8, y + lean[1] * 0.8, h * clear * 0.86)); bough(root, V(c) - V((0, 0, s * 0.3)), r * 0.42, r * 0.10, skin); d = rnd.normal(size=(each, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.where(d[:, 2] < -0.35, -d[:, 2], d[:, 2]); P.append(c + d * np.array((s, s, s * 0.78)) * (rnd.uniform(0.62, 1.08, each) * (1 + 0.22 * np.sin(d @ rnd.normal(0, 3.2, 3) + i) + 0.12 * np.sin(d @ rnd.normal(0, 7, 3))))[:, None]); N.append(d)
    P, N = np.concatenate(P), np.concatenate(N)
    if fruit:
        for i in rnd.choice(np.flatnonzero((N[:, 1] < 0.1) & (N[:, 2] < 0.6)), fruit[1]): ball(P[i] + N[i] * 0.02, 0.030, paint(fruit[0], rough=0.8))
    return leafy(P, N, leaf, greens, seed + 1)


NEEDLES = (0x1b3020, 0x4e6a3a)


def pine(x, y, height, seed, greens=NEEDLES, bark=0x4a3626, wide=0.20, clear=0.26):
    """Whorls of uneven boughs, each a spray of needle twigs that sags and lifts at its tip, with gaps where the trunk shows."""
    rnd = np.random.default_rng(seed); tube([V((x, y, -0.02)), V((x + 0.01, y, height * 0.5)), V((x, y, height * 0.97))], [height * 0.025, height * 0.016, 0.008], paint(bark, kind="leather", grain=0.7), seg=12); V_, F, C = [], [], []; dark, light = hue(greens[0]), hue(greens[1])
    level = clear
    while level < 0.98:
        reach = height * wide * ((1.03 - level) / (1.03 - clear)) ** 0.8 + 0.015; n = int(5 + 9 * reach / 0.5); q0 = rnd.uniform(0, 6.28)
        for i in range(n):
            q = q0 + 6.283 * i / n + rnd.normal(0, 0.22); long = reach * rnd.uniform(0.62, 1.18); out, side = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q), math.cos(q), 0)); root = np.array((x, y, height * (level + rnd.normal(0, 0.010)))); sag = rnd.uniform(0.30, 0.55); shade = rnd.uniform(0, 0.35)
            for step in range(9):
                t = (step + 0.6) / 9; mid = root + out * long * t + (0, 0, -sag * long * t + 0.28 * sag * long * t ** 3)
                for s in (-1, 1, 0):
                    for _ in range(2):
                        l = (0.40 * long * (1 - 0.72 * t) + 0.024) * rnd.uniform(0.7, 1.2) * (1 if s else 0.7); d = out * rnd.uniform(0.55, 0.95) + side * s * rnd.uniform(0.6, 1.0) + np.array((0, 0, rnd.uniform(-0.55, -0.05))); d /= np.linalg.norm(d); w = np.cross(d, (0, 0, 1)); w /= np.linalg.norm(w); w = (w + (0, 0, rnd.uniform(-0.5, 0.5))) * 0.0105
                        i0 = len(V_); V_ += [mid - w * 0.5, mid + d * l * 0.5 - w, mid + d * l, mid + d * l * 0.5 + w]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); k = min(1, shade + 0.75 * t * rnd.uniform(0.5, 1.1)); C += [dark + (light - dark) * v for v in (k * 0.4, k, min(1, k + 0.2), k)]
        level += (0.034 + 0.022 * (1 - level)) * rnd.uniform(0.85, 1.15)
    solid(np.array(V_), F, tint_paint(0.75), tint=np.array(C))


def bush(x, y, size, seed, greens=OAK):
    """A low round bush."""
    rnd = np.random.default_rng(seed); n = int(3200 * size); d = rnd.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.abs(d[:, 2]); r = 1 + 0.16 * np.sin(3 * np.arctan2(d[:, 1], d[:, 0]) + seed); leafy(d * np.array((1, 1, 0.95)) * (size * r * rnd.uniform(0.6, 1.05, n))[:, None] + (x, y, 0.01), d, 0.028, greens, seed)


def fern(x, y, size, seed, greens=LIME, fronds=9):
    """A crown of arching fronds, each with leaflets that shorten to the tip."""
    rnd = np.random.default_rng(seed); V_, F, C = [], [], []; a, b, c = (hue(h) for h in greens)
    for i in range(fronds):
        q = i / fronds * 6.283 + rnd.normal(0, 0.2); out, side = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q), math.cos(q), 0)); l = size * rnd.uniform(0.75, 1.15); k = rnd.uniform(0, 1); col = b + (c - b) * k
        at = lambda t: np.array((x, y, 0.01)) + out * l * t + (0, 0, l * (1.1 * t - 1.05 * t * t))
        for j in range(16):
            t = 0.12 + 0.88 * j / 16; p = at(t); w = 0.30 * l * math.sin(math.pi * min(1, t * 0.9 + 0.12)) + 0.006
            for s in (-1, 1): d = side * s * w + out * w * 0.35 - (0, 0, w * 0.25); e = (at(t + 0.05) - p) * 0.62; i0 = len(V_); V_ += [p, p + d * 0.5 - e * 0.25, p + d, p + d * 0.5 + e]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); C += [a, col, col * 1.1, col]
    solid(np.array(V_), F, tint_paint(0.7), tint=np.clip(np.array(C), 0, 1))


def tufts(count, seed, wide=0.62, deep=0.8, length=0.09, hexes=GRASS, middle=0.0):
    rnd = np.random.default_rng(seed); x, y = rnd.normal(0, wide / 2, count), rnd.normal(middle, deep / 2, count); k = (np.abs(x) < 0.70) & (np.abs(y) < 1.15)
    blades(np.stack([x, y, np.arange(count), rnd.uniform(0.6, 1.3, count), rnd.integers(len(hexes), size=count)], 1)[k], hexes, length, seed=seed)


def woods(trees, seed, low=(), ferns=(), grass=GRASS):
    """A piece of forest: trees as (kind, x, y, height, more), bushes and ferns as (x, y, size)."""
    for i, (kind, x, y, h, *more) in enumerate(trees): kind(x, y, h, seed + i, **(more[0] if more else {}))
    tufts(420, seed, 0.9, 1.0, 0.11, grass, 0.1); rnd = random.Random(seed)
    for i, (x, y, s) in enumerate(low): bush(x, y, s, seed + i)
    for i, (x, y, s) in enumerate(ferns): fern(x, y, s, seed + i)
    for i in range(4): rock((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.7, 0.4), 0.01), rnd.uniform(0.03, 0.06), seed + i)


def forest(): woods(((tree, -0.36, 0.62, 2.75), (tree, 0.42, 0.88, 3.05, dict(greens=DARK)), (tree, 0.50, -0.30, 2.30, dict(greens=LIME))), 3, ((-0.62, -0.42, 0.15), (0.12, 0.70, 0.17)), ((-0.30, -0.62, 0.17), (0.14, -0.10, 0.14), (0.66, 0.44, 0.18)))
def forest_2(): woods(((pine, -0.44, 0.50, 2.90), (pine, 0.20, 0.96, 3.35), (pine, 0.56, 0.02, 2.55), (pine, -0.60, -0.52, 1.10, dict(clear=0.10, wide=0.26))), 13, ((0.30, -0.66, 0.12),), ((-0.16, -0.20, 0.15), (0.60, -0.62, 0.14)))
def forest_3(): woods(((tree, -0.46, 0.20, 2.45, dict(greens=LIME, spread=0.19)), (pine, 0.40, 0.70, 3.10), (tree, -0.10, 1.00, 2.85)), 31, ((0.60, -0.40, 0.16), (-0.12, 0.45, 0.13)), ((-0.62, -0.60, 0.16), (0.20, 0.10, 0.17), (0.28, -0.70, 0.12)))
