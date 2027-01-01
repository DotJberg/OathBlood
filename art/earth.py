"""The ground of the lands, and grass, stones and noise that repeat without a seam. A tile is TILE wide and DEPTH deep: seen from the camera that is a square."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
import kit

TILE = 1.54
STRETCH = 1 / math.sin(math.radians(ELEVATION)); DEPTH = TILE * STRETCH
GRASS = (0x587432, 0x688339, 0x7a8f45)
own = {"grass": GRASS}  # what the land that is being drawn puts in place of GRASS
MANY, GRID = 4, 384


def waves(seed, scale, steep=1.8, wide=1):
    """Rough noise on the ground's grid that repeats without a seam. `scale` is the size of its largest shapes, in tiles; `wide` stretches them sideways."""
    k = np.fft.fftfreq(GRID, 1 / GRID); f = np.hypot(*np.meshgrid(k * wide, k)); low = MANY / scale
    power = np.where(f > 0, 1 / np.maximum(f, low) ** steep, 0) * np.where(f < low * 0.6, 0.0, 1)
    v = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(GRID, GRID))) * power).real
    return v / v.std()


def at_grid(A, x, y):
    """The value of a grid at places counted in tiles."""
    return A[(np.asarray(y) / MANY * GRID).astype(int) % GRID, (np.asarray(x) / MANY * GRID).astype(int) % GRID]


def cells(count, seed, shift=0.0):
    """Cuts the ground into irregular plates that repeat without a seam. Gives the number of each point's plate and how far the point is from the plate's edge, in tiles. `shift` winds the edges."""
    rnd = np.random.default_rng(seed); n = round(math.sqrt(count)); i, j = np.meshgrid(np.arange(n), np.arange(n)); P = (np.stack([i, j], -1).reshape(-1, 2) + 0.5 + rnd.uniform(-0.42, 0.42, (n * n, 2)) + 0.25 * (j.reshape(-1, 1) % 2) * (1, 0)) * MANY / n
    g = (np.arange(GRID) + 0.5) * MANY / GRID; X, Y = np.meshgrid(g, g); X, Y = X + shift * waves(seed + 1, 0.4), Y + shift * waves(seed + 2, 0.4); near = np.full((2, GRID, GRID), 99.0); at = np.zeros((2, GRID, GRID), int)
    apart = lambda a, b: (a - b + MANY / 2) % MANY - MANY / 2
    for k, (x, y) in enumerate(P):
        d = np.hypot(apart(X, x), apart(Y, y)); first, second = d < near[0], (d >= near[0]) & (d < near[1]); near[1] = np.where(first, near[0], np.where(second, d, near[1])); at[1] = np.where(first, at[0], np.where(second, k, at[1])); near[0] = np.where(first, d, near[0]); at[0] = np.where(first, k, at[0])
    p, q = P[at[0]], P[at[1]]; return at[0], (near[1] ** 2 - near[0] ** 2) / 2 / np.maximum(np.hypot(apart(p[..., 0], q[..., 0]), apart(p[..., 1], q[..., 1])), 1e-6)


def slabs(rows, long, seed):
    """Cuts the ground into rows of hewn slabs, as `cells` does into plates: `rows` in the whole picture, each slab about `long` tiles."""
    rnd = np.random.default_rng(seed); g = (np.arange(GRID) + 0.5) * MANY / GRID; row = (g / MANY * rows).astype(int); up = MANY / rows; v = np.minimum(g - row * up, (row + 1) * up - g); at, edge = np.zeros((GRID, GRID), int), np.zeros((GRID, GRID)); n = 0
    for r in range(rows):
        w = rnd.uniform(0.65, 1.4, round(MANY / long)); ends = np.append(0, np.cumsum(w)) / w.sum() * MANY; x = (g - rnd.uniform(0, MANY)) % MANY; k = np.searchsorted(ends, x, side="right") - 1; u = np.minimum(x - ends[k], ends[k + 1] - x); at[row == r] = k + n; edge[row == r] = np.minimum(u[None], v[row == r][:, None]); n += len(w)
    return at, edge


def blend(a, b, k): k = np.clip(k, 0, 1)[..., None]; return a * (1 - k) + b * k
def hue(hex): return np.array(rgb(hex)[:3])


def land(height, colour, mat):
    """The ground itself, a little wider than the picture."""
    m = GRID // 12; i = np.arange(-m, GRID + m + 1); X, Y = np.meshgrid(i, i); k = X % GRID, Y % GRID; n = len(i)
    P = np.stack([(X / GRID - 0.5) * MANY * TILE, (Y / GRID - 0.5) * MANY * DEPTH, height[k[1], k[0]]], -1).reshape(-1, 3)
    a = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); return solid(P, np.stack([a, a + 1, a + n + 1, a + n], 1), mat, tint=colour[k[1], k[0]].reshape(-1, 3))


def scatter(count, seed, where=None):
    """Places in tiles, repeated past the edges so nothing is cut at the seam: (x, y, number). `where` is a grid of chances."""
    rnd = np.random.default_rng(seed); x, y = rnd.uniform(0, MANY, (2, count))
    if where is not None: k = rnd.random(count) < at_grid(where, x, y); x, y = x[k], y[k]
    n = np.arange(len(x)); out = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            k = (np.abs(x + i * MANY - 2) < 2.3) & (np.abs(y + j * MANY - 2) < 2.3); out.append(np.stack([x[k] + i * MANY, y[k] + j * MANY, n[k]], 1))
    return np.concatenate(out)


def blades(spots, hexes=GRASS, length=0.10, thick=0.006, seed=1, lean=0.45, base=None):
    """Grass at (x, y, number, share of full length, which colour), x and y in units."""
    if not len(spots): return
    hexes = own["grass"] if hexes is GRASS else hexes; rnd = np.random.default_rng(seed); dice = rnd.normal(size=(int(spots[:, 2].max()) + 1, 3)); D = dice[spots[:, 2].astype(int)]
    l = length * spots[:, 3] * np.clip(1 + 0.25 * D[:, 2], 0.5, 1.6); t = np.linspace(0, 1, 5)[None, :, None]
    P = np.zeros((len(spots), 5, 3)); P[..., :2] = spots[:, None, :2] + D[:, None, :2] * lean * (l[:, None, None] * t * t); P[..., 2:] = l[:, None, None] * t
    if base is not None: P[..., 2] += base[:, None]
    for c, hex in enumerate(hexes):
        k = spots[:, 4] == c
        if k.any(): strands_object(list(P[k]), hair_paint(hex), thick)


def lawn(count, seed, hexes=GRASS, where=None, length=0.10, tall=None, height=None, **more):
    """Grass over the whole patch. Its colour and length change in wide, soft drifts."""
    S = scatter(count, seed, where); x, y, n = S.T; r = np.random.default_rng(seed + 50).normal(size=int(n.max()) + 1 if len(n) else 1)[n.astype(int)]
    f = 0.55 * at_grid(waves(seed + 1, 1.6), x, y) + 0.7 * r; k = 0.8 + 0.16 * at_grid(waves(seed + 2, 1.2), x, y) if tall is None else tall
    spots = np.stack([(x / MANY - 0.5) * MANY * TILE, (y / MANY - 0.5) * MANY * DEPTH, n, np.clip(k, 0.3, 2) * np.ones(len(x)), np.digitize(f, np.linspace(-0.4, 1.0, len(hexes) - 1))], 1)
    blades(spots, hexes, length, seed=seed, base=None if height is None else at_grid(height, x, y), **more)


def stones(count, seed, size, hexes, where=None, sink=0.35, height=None, flat=0.7):
    """Loose stones, all in one mesh."""
    S = scatter(count, seed, where)
    if not len(S): return
    rnd = np.random.default_rng(seed + 9); many = int(S[:, 2].max()) + 1; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); B = np.array([v.co for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    shape = [(1 + 0.22 * np.sin(B @ rnd.normal(0, 2.2, 3) + rnd.uniform(0, 6)) + 0.12 * np.sin(B @ rnd.normal(0, 4, 3)))[:, None] * B * rnd.uniform(0.7, 1.25, 3) * (1, 1, flat) for _ in range(12)]
    big = size * np.exp(rnd.normal(0, 0.45, many)); shade = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=many)] * rnd.uniform(0.75, 1.2, (many, 1)); spin = rnd.uniform(0, 6.28, many); V_, C, Fs = [], [], []
    for x, y, n in S:
        n = int(n); c, s = math.cos(spin[n]), math.sin(spin[n]); P = shape[n % 12] @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))) * big[n]; z = 0 if height is None else at_grid(height, x, y)
        Fs.append(F + len(V_) * len(B)); V_.append(P + ((x / MANY - 0.5) * MANY * TILE, (y / MANY - 0.5) * MANY * DEPTH, z + big[n] * (flat - 2 * flat * sink))); C.append(np.tile(shade[n], (len(B), 1)))
    solid(np.concatenate(V_), np.concatenate(Fs), tint_paint(0.85), tint=np.concatenate(C))


def plain(soil=(0x46481f, 0x5a5230), grass=GRASS, sprinkle=(0xd8d2a0, 0xc9c27c), count=90000, length=0.10, bare=0.0):
    """Open ground. `sprinkle` is what stands out a little, in drifts; `bare` is how much of the soil shows in patches."""
    h = 0.012 * waves(2, 0.6); land(h, blend(np.tile(hue(soil[0]), (GRID, GRID, 1)), hue(soil[1]), 0.3 * waves(3, 0.5) + 0.8 * bare), tint_paint(0.95)); lawn(count, 4, grass, np.clip(1.15 - bare * (1.1 + 0.75 * waves(5, 0.8)), 0, 1) if bare else None, length)
    if sprinkle: lawn(1400, 9, sprinkle, np.clip(waves(12, 0.7) - 0.9, 0, 1), 0.085, thick=0.010)


def forest_floor(soil=(0x3d3520, 0x5a4a2a), grass=(0x3a5222, 0x455f28, 0x57692e), leaf=(0x7a5a2c, 0x8d6a30, 0x5e4524, 0x6d6b30), count=14000, blades_=42000):
    """Shade: thin grass and fallen leaves."""
    h = 0.02 * waves(21, 0.6); land(h, blend(np.tile(hue(soil[0]), (GRID, GRID, 1)), hue(soil[1]), 0.5 + 0.4 * waves(22, 0.3)), tint_paint(0.95))
    lawn(blades_, 23, grass, np.clip(0.62 + 0.4 * waves(24, 0.7), 0, 1), 0.11, height=h)
    S = scatter(count, 25); rnd = np.random.default_rng(26); many = int(S[:, 2].max()) + 1; a, s, tip = rnd.uniform(0, 6.28, many), rnd.uniform(0.016, 0.032, many), rnd.normal(0, 0.35, (many, 2)); n = S[:, 2].astype(int); V_ = []
    for u, v in ((-1, 0), (0, -0.55), (1, 0), (0, 0.55)):
        dx, dy = (u * np.cos(a) - v * np.sin(a)) * s, (u * np.sin(a) + v * np.cos(a)) * s; V_.append(np.stack([(S[:, 0] / MANY - 0.5) * MANY * TILE + dx[n], (S[:, 1] / MANY - 0.5) * MANY * DEPTH + dy[n], 0.045 + (dx * tip[:, 0] + dy * tip[:, 1])[n] + 0.02 * (n % 3)], 1))
    C = np.array([hue(c) for c in leaf])[n % len(leaf)]; k = len(S); solid(np.concatenate(V_), np.arange(4 * k).reshape(4, k).T, tint_paint(0.8), tint=np.tile(C, (4, 1)))


def road(soil=(0x75624a, 0x8a7659, 0x5f4f3a), stone=(0x9a8f7c, 0x7f7565, 0xb0a48c), grass=(0x6b7436, 0x7d8040), weeds=9000):
    """A trodden way with stones pressed into it."""
    w = waves(31, 0.9); h = 0.022 * w + 0.010 * waves(32, 0.18, 1.4); land(h, blend(blend(np.tile(hue(soil[0]), (GRID, GRID, 1)), hue(soil[1]), 0.5 + 0.45 * w), hue(soil[2]), 0.35 * waves(33, 0.12, 1.2) + 0.1), tint_paint(0.95))
    stones(2600, 34, 0.013, stone, height=h); stones(170, 35, 0.034, stone[:2], height=h, sink=0.5)
    lawn(weeds, 36, grass, np.clip(waves(37, 0.5) - 1.15, 0, 1), 0.075, height=h)


def ripples(seed):
    """Crests of small waves: (height, how much of a crest each point is). They run across the wind, break off and start again."""
    a, b = waves(seed, 0.42, 3.0, 2.6), waves(seed + 1, 0.26, 3.0, 2.2); line = lambda v, w: np.exp(-(v / w) ** 2); gust = np.clip(0.55 + 0.45 * waves(seed + 2, 0.8, 2.5), 0, 1)
    crest = np.clip(line(a, 0.16) * gust + 0.6 * line(b, 0.13) * (1 - 0.6 * gust), 0, 1); return 0.5 * a + 0.8 * crest, crest


def liquid(rough=0.13):
    """Whatever is wet and flat: its colour comes from the mesh, its shine from the sky and the light behind it."""
    key = ("liquid", rough)
    if key not in kit._paints:
        t = Nodes("liquid"); t.link(t.stored("tint")[0], t.out.inputs["Base Color"]); t.out.inputs["Roughness"].default_value = rough; t.out.inputs["Specular IOR Level"].default_value = 0.30; t.out.inputs["Metallic"].default_value = 0.01  # just enough that terrain.py lets it shine
        kit._paints[key] = t.m
    return kit._paints[key]


def deep_colour(deep, light, shallow, sky, crest):
    """Dark, lighter where it is shallow; the sky lies on it in soft patches, and brightest on the backs of the ripples."""
    C = blend(np.tile(hue(deep[0]), (*np.shape(shallow), 1)), hue(deep[1]), shallow); return blend(C, hue(light), 0.62 * np.clip(sky, 0, 1) * (0.12 + 0.88 * crest ** 1.5) + 0.10 * crest ** 3)


def chop(x, y, seed, size=0.16):
    """Small waves anywhere, about -1 to 1. They lie across the view, as wind-blown water does."""
    r = np.random.default_rng(seed); s = 0
    for _ in range(7): a, k, f, g = r.normal(1.571, 0.45), 6.283 / size / r.uniform(0.8, 2.2), *r.uniform(0, 6.283, 2); s = s + np.sin(k * (x * math.cos(a) + y * math.sin(a) / STRETCH) + 1.5 * np.sin(0.31 * k * x + 0.2 * k * y + g) + f)
    return s / 3.2


def pond(x, y, a, b, seed, deep, light, z=0.03, wave=0.05, around=(), foam=(), shore=0x17140e, rough=0.13):
    """Standing water, `a` wide and `b` deep from its middle: dark there, clearer towards a wet black shore. `around` are the (x, y, radius) of what stands in it, `foam` of where something falls into it."""
    n, m = 200, 64; t, q = np.meshgrid(np.linspace(0.004, 1, m), np.linspace(0, 6.283, n, endpoint=False), indexing="ij"); e = 1 + wave * (np.sin(3 * q + seed) + 0.7 * np.sin(5 * q + 2 * seed) + 0.4 * np.sin(9 * q)); X, Y = x + a * e * t * np.cos(q), y + b * e * t * np.sin(q)
    c = np.clip(0.5 + 0.5 * chop(X, Y, seed), 0, 1); rim = np.clip((1 - t) * a / 0.10, 0, 1); C = deep_colour(deep, light, 0.75 * t ** 5, 0.32 + 0.50 * chop(X, Y, seed + 1, 1.5), 0.78 * c); H = 0.010 * c * rim
    for u, v, r in around: d = np.hypot(X - u, (Y - v) / STRETCH) - r; C = C * (1 - 0.45 * np.exp(-np.maximum(d, 0) / 0.05))[..., None]; C = blend(C, hue(light), 0.24 * c * np.exp(-((d - 0.045 - 0.02 * c) / 0.012) ** 2) + 0.08 * np.exp(-((d - 0.12 - 0.03 * c) / 0.012) ** 2))
    for u, v, r in foam: d = np.hypot(X - u, (Y - v) / STRETCH) / r; C = blend(C, hue(0x8f9a98), np.clip(1.25 - d + 0.75 * chop(X, Y, seed + 2, 0.07) * chop(X, Y, seed + 3, 0.13), 0, 1) * 0.85); H = H + 0.03 * np.exp(-d * d) * c
    C = blend(C, hue(shore), 0.75 * (1 - rim)); i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); F = np.stack([i, i + n, j + n, j], 1); solid(np.stack([X, Y, z + H], -1).reshape(-1, 3), F, liquid(rough), tint=np.clip(C, 0, 1).reshape(-1, 3))
    t, q = np.meshgrid(np.linspace(0, 1, 5), q[0], indexing="ij"); w = 0.16 * (1 + 0.35 * np.sin(7 * q + seed) + 0.25 * np.sin(13 * q)) * t; e = e[0]; i = (np.arange(4)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(4)[:, None] * n + (np.arange(n) + 1) % n).ravel()
    solid(np.stack([x + (a * e + w) * np.cos(q), y + (b * e + w) * np.sin(q), z + 0.012 * np.sin(3.1416 * t) - 0.022 * t], -1).reshape(-1, 3), np.stack([i, i + n, j + n, j], 1), tint_paint(0.75), tint=np.tile(hue(shore), (5 * n, 1)))


def stream(path, seed, deep, light, foam=0.0, rough=0.13, rows=70, slow=0.0):
    """What runs or falls along `path`, points of (x, y, z, half its width). Its streaks follow it, `foam` says how much of it has broken, and `slow` how much of it just lies there and stirs."""
    Q = np.array(path, float); at = np.linspace(0, len(Q) - 1, rows); Q = np.stack([np.interp(at, np.arange(len(Q)), Q[:, i]) for i in range(4)], 1)
    for _ in range(4): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    n = 48; u = np.linspace(-1, 1, n)[None]; far = np.append(0, np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1)))[:, None]; T = np.gradient(Q[:, :3], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = np.cross(T, (0, -0.62, 0.78)); side /= np.linalg.norm(side, axis=1, keepdims=True); up = np.cross(side, T); r = np.random.default_rng(seed); ph = r.uniform(0, 6.283, 6); streak = sum(np.sin((9 + 7 * k) * u + 0.55 * np.sin(far * (2 + k) + ph[k]) + ph[(k + 2) % 6]) for k in range(6)) / 3.4; c = np.clip(0.5 + 0.5 * streak, 0, 1)
    c = c if not slow else (1 - slow) * c + slow * np.clip(0.5 + 0.5 * chop(Q[:, :1] + side[:, :1] * u * Q[:, 3:4], Q[:, 1:2] + side[:, 1:2] * u * Q[:, 3:4], seed), 0, 1); edge = Q[:, 3:4] * (1 + 0.10 * np.sin(5 * far + ph[0]) + 0.06 * np.sin(13 * far + ph[1])); P = Q[:, None, :3] + side[:, None] * (u * edge)[..., None] + up[:, None] * (0.013 * c + 0.035 * (1 - u * u))[..., None]; C = deep_colour(deep, light, 0.6 * np.abs(u) ** 3 * np.ones_like(far), 0.5 + 0.5 * np.sin(2 * far + ph[3]) * np.ones_like(u), c); C = blend(C, hue(0x8f9a98), foam * np.clip(1.6 * c - 0.55 + 0.35 * np.sin(17 * far + 9 * u), 0, 1)); C = blend(C, hue(0x15130e), 0.7 * np.abs(u * np.ones_like(far)) ** 12)
    a = (np.arange(rows - 1)[:, None] * n + np.arange(n - 1)).ravel(); solid(P.reshape(-1, 3), np.stack([a, a + 1, a + n + 1, a + n], 1), liquid(rough), tint=np.clip(C, 0, 1).reshape(-1, 3))


def water(deep=(0x0b1a20, 0x17313a), light=0x5d7f88, crests=0.55, rough=0.13):
    """A river: dark and deep, with the sky on it in soft patches that fine ripples break up. Foam only where it falls, so there is none."""
    h, crest = ripples(42); fine = waves(43, 0.15, 1.7, 3.2); sky = 0.24 + 0.26 * waves(47, 0.9, 3.0, 2.2)
    land(0.007 * h + 0.004 * fine, deep_colour(deep, light, np.clip(0.40 + 0.35 * waves(41, 1.3, 2.6), 0, 1), sky, np.clip(0.33 + 0.36 * fine + 0.5 * crests * crest, 0, 1)), liquid(rough))


def ford(deep=0x142c34, bed_=(0x57543f, 0x757052, 0x3a392d), light=0x7d9a9c, stone=(0x807f70, 0x696a60, 0x97927e)):
    bed = waves(51, 0.7); h, crest = ripples(53); shallow = np.clip(0.55 + 0.42 * bed, 0, 1)  # the river of `water`, thin enough to see its gravel
    gravel = blend(blend(np.tile(hue(bed_[0]), (GRID, GRID, 1)), hue(bed_[1]), 0.5 + 0.5 * waves(52, 0.14, 1.3)), hue(bed_[2]), np.clip(waves(56, 0.10, 1.0) - 0.4, 0, 0.8))
    land(0.004 * h + 0.012 * np.clip(bed - 1.1, 0, 2), blend(blend(np.tile(hue(deep), (GRID, GRID, 1)), gravel, 0.12 + 0.68 * shallow), hue(light), 0.40 * crest ** 1.5 + 0.10 * np.clip(waves(57, 0.9, 3.0, 2.2), 0, 1)), liquid(0.18))
    stones(1100, 54, 0.026, stone, sink=0.45); stones(130, 55, 0.055, (0x7b7c72, 0x8b897b) if stone[0] == 0x807f70 else stone[::2], sink=0.38)


def marsh(mud=(0x3c3621, 0x4e4a29), pool=(0x141d18, 0x2a362c), grass=(0x556030, 0x687038, 0x7c7a40), reeds=(0x7f8446, 0x94894e, 0x6b6a35), count=30000):
    w = waves(61, 0.75); h = 0.045 * w; mud = blend(np.tile(hue(mud[0]), (GRID, GRID, 1)), hue(mud[1]), 0.5 + 0.5 * waves(62, 0.25)); land(h, mud, tint_paint(0.6))
    c = ripples(63); land(-0.012 + 0.003 * c[0], deep_colour(pool, 0x6f7a6c, np.clip(0.4 + 0.3 * waves(64, 0.5), 0, 1), 0.35 + 0.4 * waves(68, 0.8, 3.0, 2.0), c[1]), liquid(0.16))
    dry = np.clip(w * 1.2 + 0.1, 0, 1); lawn(count, 65, grass, dry, 0.12, height=h)
    lawn(2600, 66, reeds, np.clip(1.2 - 3 * np.abs(w + 0.1), 0, 1) * np.clip(waves(67, 0.5), 0, 1), 0.30, lean=0.16, thick=0.011, tall=1.0)


def highland(soil=(0x655a38, 0x776a46), grass=(0x6f6e34, 0x857e42, 0x9a8c50), stone=(0x857d6a, 0x736c5c, 0x8f8770)):
    w = waves(71, 0.8); h = 0.05 * w; land(h, blend(np.tile(hue(soil[0]), (GRID, GRID, 1)), hue(soil[1]), 0.5 + 0.5 * waves(72, 0.4)), tint_paint(0.95))
    lawn(70000, 73, grass, np.clip(0.75 + 0.45 * waves(74, 0.5), 0, 1), 0.09, height=h); stones(190, 75, 0.040, stone, height=h)


def masonry(*hexes): return [paint(h, kind="ashlar") for h in hexes]


def crag(at, size, seed, mat):
    """Broken rock: flat faces and sharp edges, wider than it is deep."""
    rnd = random.Random(seed); bm = bmesh.new()
    for _ in range(15): d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); bm.verts.new((d.x * size * rnd.uniform(0.8, 1.15), d.y * size * 0.8, d.z * size * rnd.uniform(0.7, 1.3)))
    bmesh.ops.convex_hull(bm, input=bm.verts); me = bpy.data.meshes.new("crag"); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new("crag", me); bpy.context.scene.collection.objects.link(o); bevelled(o, size * 0.035, 1); return place(o, at, (rnd.uniform(-15, 15), rnd.uniform(-15, 15), rnd.uniform(0, 360)))


def flats(count, seed, size, hexes, where=None, z=0.02, sides=9, notch=0.0, wavy=0.12):
    """Flat things that lie or float on the ground: lily pads, leaves, shells. `notch` is how wide a slice is missing, as a share of the whole."""
    S = scatter(count, seed, where); n = S[:, 2].astype(int)
    if not len(S): return
    rnd = np.random.default_rng(seed + 9); many = n.max() + 1; big, turn = (size * np.exp(rnd.normal(0, 0.35, many)))[n], rnd.uniform(0, 6.28, many)[n]; q = np.linspace(notch * math.pi, 2 * math.pi - notch * math.pi, sides); r = 1 + wavy * np.sin(3 * q[None] + rnd.uniform(0, 6, (many, 1))[n]); a = q[None] + turn[:, None]
    x, y = (S[:, 0] / MANY - 0.5) * MANY * TILE, (S[:, 1] / MANY - 0.5) * MANY * DEPTH; lift = z + 0.004 * (n % 5); rim = np.stack([x[:, None] + np.cos(a) * r * big[:, None], y[:, None] + np.sin(a) * r * big[:, None], lift[:, None] + 0.10 * big[:, None] * np.sin(2 * a)], -1); P = np.concatenate([np.stack([x, y, lift], -1)[:, None], rim], 1).reshape(-1, 3); i = np.arange(len(S))[:, None] * (sides + 1)
    C = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=many)[n]] * rnd.uniform(0.82, 1.15, (many, 1))[n]; C = np.repeat(C[:, None], sides + 1, 1); C[:, 1:] *= 0.92; solid(P, np.concatenate([i + (0, 1 + j, 1 + (j + 1) % sides) for j in range(sides if not notch else sides - 1)]), tint_paint(0.6), tint=np.clip(C, 0, 1).reshape(-1, 3))


def stepping(count, seed, stone, base, gap=0.05, moss=None, thin=0.03, wear=0.10):
    """Flat stones set into the ground as a way, each a little different; `base` lies between them, and `moss` grows there."""
    at, edge = cells(count, seed, thin); top = np.clip((edge - gap - 0.014 * waves(seed + 3, 0.25)) / 0.02, 0, 1); tint = np.random.default_rng(seed).uniform(1 - wear, 1 + wear, at.max() + 1)[at][..., None]; h = 0.030 * top + 0.004 * waves(seed + 4, 0.3)
    C = blend(blend(np.tile(hue(base[0]), (GRID, GRID, 1)), hue(base[1]), 0.5 + 0.4 * waves(seed + 5, 0.3)), blend(np.tile(hue(stone[0]), (GRID, GRID, 1)), hue(stone[1]), 0.5 + 0.35 * waves(seed + 6, 0.5)) * tint, top); land(h, C, tint_paint(0.92)); moss and lawn(60000, seed + 7, moss, np.clip(1.0 - 1.3 * top, 0, 1), 0.055, height=h)
