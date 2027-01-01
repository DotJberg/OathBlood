"""Big things that fill several tiles: rock piles and what else blocks the way, giant trees, broad hills, wagons. The ground point is the origin, in the middle of the front row, as with the houses."""
import sys, pathlib
from types import SimpleNamespace
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *
from plants import *
from houses import *
from clutter import *
from homes import many, wooden, stonework, FREE
import heads, clay

TOWARDS, UPWARDS = np.array((0, -math.cos(math.radians(ELEVATION)), math.sin(math.radians(ELEVATION)))), np.array((0, math.sin(math.radians(ELEVATION)), math.cos(math.radians(ELEVATION))))  # to the camera; up on the picture


def plot(W, H):
    """Where a patch of W by H tiles ends: half its width, its near and far border, its middle."""
    y0, y1 = -0.44 * DEPTH + FREE, (H - 0.44) * DEPTH - FREE; return SimpleNamespace(W=W, H=H, x=W * TILE / 2 - FREE, y0=y0, y1=y1, mid=(y0 + y1) / 2, deep=(y1 - y0) / 2)


def ring_grass(p, seed, count=130, length=0.11):
    """Tufts at the foot of what stands on the patch by now. They follow its outline and leave gaps: a whole ring would look like the border of a tile."""
    bpy.context.view_layer.update(); feet = []; mid = (0, p.mid); tile = np.array((TILE, DEPTH))
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not len(o.data.vertices): continue
        A = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", A); M = np.array(o.matrix_world); A = A.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        if A[:, 2].max() < 0.15: continue  # flat on the ground: leaves, gravel, other grass
        if len(o.data.edges) < 2000: E_ = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get("vertices", E_); a, b = A[E_[::2]], A[E_[1::2]]; A = np.concatenate([a + (b - a) * t for t in np.linspace(0, 1, 9)])
        feet.append(A[(A[:, 2] > -0.025) & (A[:, 2] < 0.25), :2])
    D = (np.concatenate(feet) - mid) / tile; part = lambda q: ((q % 6.2832) / 6.2832 * 72).astype(int) % 72; far = np.zeros(72); np.maximum.at(far, part(np.arctan2(D[:, 1], D[:, 0])), np.hypot(*D.T))
    rnd = np.random.default_rng(seed); n = count * (p.W + p.H); q = rnd.uniform(0, 6.2832, n); a, b, c = rnd.uniform(0, 6.28, 3); tufts = np.sin(3 * q + a) + np.sin(5 * q + b) + 0.8 * np.sin(11 * q + c)
    r = far[part(q)] + np.abs(rnd.normal(0, 0.035, n)) - 0.01; x, y = np.cos(q) * r * TILE, np.sin(q) * r * DEPTH; keep = (far[part(q)] > 0) & (tufts > 0.35 + rnd.normal(0, 0.3, n)) & (np.abs(x) < p.x) & (np.abs(y) < p.deep)
    x, y = x[keep], y[keep]; blades(np.stack([x, p.mid + y, np.arange(len(x)), rnd.uniform(0.5, 1.4, len(x)), rnd.integers(3, size=len(x))], 1), GRASS, length, seed=seed)


def moss_on(things, count, hexes, seed, length=0.055, steep=0.72, below=99.0):
    """Moss and short grass where the top of a stone is flat enough to hold rain."""
    rnd = np.random.default_rng(seed); S = []
    for o in things:
        me = o.data; m = np.array(o.matrix_world); P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", P); N = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", N); P, N = P.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3], N.reshape(-1, 3) @ m[:3, :3].T; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        P = P[(N[:, 2] > steep + 0.12 * np.sin(P[:, 0] * 5 + seed) * np.sin(P[:, 1] * 4)) & (P[:, 2] > 0.12) & (P[:, 2] < below)]; S.append(P[rnd.integers(len(P), size=count)] if len(P) else P)
    S = np.concatenate(S); n = len(S); blades(np.column_stack([S[:, :2], np.arange(n), rnd.uniform(0.5, 1.3, n), rnd.integers(len(hexes), size=n)]), hexes, length, seed=seed, base=S[:, 2] - 0.008)


MOSS = (0x3d4a24, 0x4f5c2c, 0x657038)


def crags(W, H, high, seed, hexes=ROCK, peaks=((0.0, 0.35, 1.0),), moss=MOSS, birches=(), rock=boulder):
    """Boulders piled on boulders. `peaks` are where the pile is highest: across and back from -1 to 1, and which share of `high`. Every stone's height follows from how near a peak it lies."""
    p = plot(W, H); rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in hexes]; out = []; nx, ny = round(W * 2.2), round(H * 2.6)
    tall = lambda u, v: max(s * max(0.0, 1 - math.hypot(u - a, (v - b) * 0.8) * 0.85) for a, b, s in peaks)
    for j in range(ny):
        for i in range(nx):
            u, v = ((i + 0.5 + 0.28 * rnd.uniform(-1, 1) + 0.25 * (j % 2 * 2 - 1)) / nx * 2 - 1) * 0.92, ((j + 0.5 + 0.28 * rnd.uniform(-1, 1)) / ny * 2 - 1) * 0.92; h = max(0.26, high * tall(u, v)) * rnd.uniform(0.86, 1.08); r = rnd.uniform(0.34, 0.44) * (1 + 0.22 * h / high); x, y = u * p.x, p.mid + v * p.deep; x, y = min(max(x, -p.x + r * 0.92), p.x - r * 0.92), min(max(y, p.y0 + r * 1.15), p.y1 - r * 1.15)
            if rock is not boulder: big = rnd.choice((0.66, 0.85, 1.0, 1.32)); r, h = r * big ** 0.6, h * big  # one mould shows as soon as all are of one size
            out.append(rock((x, y, h * 0.30), (r, r * 1.45, h * 0.82), seed + 7 * j + i, m[rnd.randrange(len(m))], 1.0))
    for i in range(9 * W): crag((rnd.uniform(-p.x + 0.1, p.x - 0.1), p.y0 + rnd.uniform(0.02, 0.28), 0.02), rnd.uniform(0.03, 0.10), i + seed, m[i % len(m)])
    if moss: bpy.context.view_layer.update(); moss_on(out, 170, moss, seed)
    for x, y, h, s in birches: tree(x * p.x, p.mid + y * p.deep, h, s, greens=(0x3a4a22, 0x5f7434, 0x84934f), bark=0x8c887d, clumps=12, each=420, leaf=0.030, thick=0.018, clear=0.5)
    ring_grass(p, seed); return p


def massif(W, H, high, seed, hexes, rock, moss=MOSS, birches=(), much=1.0):
    """A few great crags with smaller rocks about their feet: no two of one size, and none in a row. The tallest stand at the back."""
    p = plot(W, H); rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in hexes]; S = []; out = []; far = lambda a, b: math.hypot(a[0] - b[0], (a[1] - b[1]) / STRETCH)
    for r0, r1, near, tries in ((1.02, 1.14, 0.70, 1), (0.62, 0.90, 0.70, 900), (0.40, 0.54, 0.72, 900), (0.20, 0.30, 0.80, 700)):
        for i in range(tries):
            r = rnd.uniform(r0, r1); r = min(r, 0.80) if H == 1 else r; x, y = rnd.uniform(-1, 1) * (p.x - r * 0.90), p.mid + rnd.uniform(-1, 1) * (p.deep - r * 1.18)
            if all(far((x, y), s) > near * (r + s[2]) for s in S): S.append((x, y, r))
    for i, (x, y, r) in enumerate(S): back = (y - p.y0) / (2 * p.deep); h = (high * (0.62 + 0.42 * back) if r > 0.6 else r * 1.55 * (0.8 + 0.5 * back) if r > 0.35 else r * 1.05) * rnd.uniform(0.88, 1.12); out.append(rock((x, y, h * 0.30), (r * 1.08, r * 1.42, h * 0.86), seed + 13 * i, m[(i * 2 + i // 3) % len(m)], 1.0))
    for i in range(34 * W * H): crag((rnd.uniform(-p.x + 0.12, p.x - 0.12), p.y0 + 2 * p.deep * rnd.random() ** 1.6 * 0.95 + 0.05, 0.02), rnd.uniform(0.03, 0.11), i + seed, m[i % len(m)])
    patch(1.84 * p.x, 1.84 * p.deep, (0x34301f, 0x423c28, 0x2b281b), seed, 2100 * W * H, 0.045, shape=lambda u, v: (u, v + p.mid))
    if moss: bpy.context.view_layer.update(); moss_on([o for o, s in zip(out, S) if s[2] > 0.35], int(420 * much), moss, seed); moss_on([o for o, s in zip(out, S) if s[2] <= 0.35], 60, moss, seed)
    for x, y, h, s in birches: tree(x * p.x, p.mid + y * p.deep, h, s, greens=(0x3a4a22, 0x5f7434, 0x84934f), bark=0x8c887d, clumps=12, each=420, leaf=0.030, thick=0.018, clear=0.5)
    ring_grass(p, seed); return p


def stone_king(seed=5):
    """The head of a colossus that fell long ago, sunk to the cheek, with his hand beside him."""
    p = plot(2, 2); f = heads.face(age=0.7, frown=0.35, lid=0.05, brow=1.25, nose=1.1, jaw=1.08, cheek=1.1); V_, F, _ = clay.sculpt(lambda P: heads.head_shape(P, f), (-10, -13, -15), (10, 12, 13), 0.22, ("stone king", 1)); stone = paint(0x8b8577, kind="ashlar", grain=0.35); s = 0.086; out = []
    o = solid(V_ * s, F, stone); head = [o, *[ball((k * 3.25 * s, -6.30 * s, 0), 1.42 * s, stone) for k in (-1, 1)]]; m = [paint(h, kind="ashlar", grain=0.3) for h in ROCK]
    band = [(math.sin(q) * 8.0 * s, -math.cos(q) * 10.1 * s + 0.05, 7.0 * s) for q in np.linspace(0, 6.283, 49)]; head.append(tube(band, [(0.030, 0.085)] * 49, stone, seg=10, n=1, round_ends=False))
    for i in range(9): q = (i - 4) * 0.52; x, y = math.sin(q) * 8.1 * s, -math.cos(q) * 10.2 * s + 0.05; head.append(box((0.13, 0.05, 0.20 if i % 2 else 0.30), (x, y, 7.0 * s + (0.13 if i % 2 else 0.18)), stone, 0.018, (0, 0, math.degrees(q)))) if i != 6 else None
    place(head, (-0.10, p.mid + 0.25, 0.60), (-46, 14, -16)); hand = V((0.92, p.y0 + 0.95, 0.10))
    for i, (a, l) in enumerate(((-0.30, 0.52), (-0.10, 0.66), (0.10, 0.70), (0.29, 0.58))): b = hand + V((a * 0.9, 0.1, 0.10)); out.append(tube([b, b + V((a * 0.2, -0.30, 0.30 * l + 0.12)), b + V((a * 0.3, -0.75 * l - 0.2, 0.06))], [0.105, 0.098, 0.070], stone, seg=14))
    out += [boulder(hand + V((0, 0.25, 0.05)), (0.44, 0.56, 0.26), 5, stone, 1.0, 0.08), tube([hand + V((-0.32, 0.25, 0.1)), hand + V((-0.62, 0.0, 0.16)), hand + V((-0.66, -0.35, 0.04))], [0.12, 0.10, 0.07], stone, seg=14)]
    rnd = random.Random(seed)
    for i, (x, y, r, h) in enumerate(((-1.10, p.y0 + 0.55, 0.36, 0.42), (-0.55, p.y0 + 0.42, 0.26, 0.26), (0.20, p.y0 + 0.40, 0.24, 0.22), (1.12, p.mid + 0.8, 0.34, 0.60), (1.05, p.y1 - 0.75, 0.40, 0.72), (-1.14, p.y1 - 0.8, 0.34, 0.66), (0.0, p.y1 - 0.62, 0.62, 0.55), (-1.20, p.mid + 0.2, 0.28, 0.50), (0.62, p.y1 - 1.3, 0.40, 0.6))): out.append(boulder((x, y, h * 0.35), (r, r * 1.4, h * 0.75), seed + i, m[i % 3], 1.0))
    bpy.context.view_layer.update(); moss_on(out, 150, MOSS, seed); patch(2.9, 4.6, (0x3f3a22, 0x4d4429, 0x4a4f2a), seed, 5000, 0.05, shape=lambda x, y: (x, y + p.mid)); ring_grass(p, seed); fern(-0.82, p.y0 + 0.25, 0.24, 3); fern(0.42, p.y0 + 0.62, 0.20, 5); bush(1.18, p.y0 + 0.30, 0.17, 4)


def mound(p, high, seed, turf, soil_, stone, slope=0.16, step=0.028, edge=0.12, power=3.5, crest=0.0, broken=0.0):
    """Raised ground with a broad flat top, or with one low ridge along it. `broken`: an uneven outline, and a front that has slipped to a steep bare bank with the turf hanging over it. Returns its height at a place, and how far inside the edge that is."""
    wob = lambda q: 1.05 + 0.022 * np.sin(3 * q + seed) + 0.016 * np.sin(7 * q + 2 * seed) + 0.010 * np.sin(13 * q) + broken * (0.05 + 0.036 * np.sin(2 * q + 1.7 * seed) + 0.030 * np.sin(5 * q + 3 * seed) + 0.018 * np.sin(11 * q + seed)); inner = lambda x, y: 1 - (np.abs(x / p.x) ** power + np.abs((y - p.mid) / p.deep) ** power) ** (1 / power) * wob(np.arctan2((y - p.mid) / p.deep, x / p.x)); smooth = lambda t: (t := np.clip(t, 0, 1)) * t * (3 - 2 * t)
    line = lambda x: p.mid + p.deep * (0.20 + 0.13 * np.sin(2.9 * x / p.x + seed)); ridge = lambda x, y: crest * np.exp(-((y - line(x)) / p.deep / np.where(y > line(x), 0.24, 0.62)) ** 2) * smooth(inner(x, y) / 0.55)
    face = lambda y: np.clip(1.6 * (p.mid - y) / p.deep - 0.35, 0, 1) * broken; steep = lambda x, y: slope * (1 - face(y) * (0.60 + 0.10 * np.sin(4.3 * x + seed))); gully = lambda x: 0.5 * np.sin(9.1 * x + seed) + 0.3 * np.sin(17 * x + 2 * seed) + 0.2 * np.sin(31 * x)
    lift = lambda x, y: high * smooth((inner(x, y) + 0.016 * face(y) * gully(x)) / steep(x, y)) + ridge(x, y) + 0.014 * np.sin(x * 5 + seed) * np.sin(y * 3.1 + 1) * np.clip(inner(x, y) * 8, 0, 1); X, Y = np.meshgrid(np.arange(-p.x - 0.03, p.x + 0.05, step), np.arange(p.y0 - 0.03, p.y1 + 0.05, step * 1.5)); Z = np.where(inner(X, Y) > 0, lift(X, Y), -0.03); n, m = X.shape; a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); k = np.clip(0.5 + 0.3 * np.sin(X * 4 + seed) * np.sin(Y * 3) + 0.2 * np.sin(9 * X + 5 * Y), 0, 1); solid(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a + 1, a + m + 1, a + m], 1), tint_paint(0.95), tint=blend(np.tile(hue(soil_[0]), (n, m, 1)), hue(soil_[1]), k).reshape(-1, 3) * (1 - face(Y)[..., None] * (0.30 + 0.16 * np.sin(Z * 34 + 1.4 * np.sin(2.1 * X))[..., None] - 0.12 * gully(X)[..., None])).reshape(-1, 1))
    rnd = np.random.default_rng(seed); c = 9000 * p.W * p.H; x, y = rnd.uniform(-p.x, p.x, c), rnd.uniform(p.y0, p.y1, c); d = inner(x, y); keep = d > -0.004; x, y, d = x[keep], y[keep], d[keep]; e = 0.02; seen = lambda x, y: lift(x, y) + 0.7 * ridge(x, y); light = np.stack([-(seen(x + e, y) - seen(x - e, y)) / 2 / e, -(seen(x, y + e) - seen(x, y - e)) / 2 / e, np.ones(len(x))], 1); light = light / np.linalg.norm(light, axis=1, keepdims=True) @ np.array((-0.70, -0.34, 0.63)); worn = np.sin(1.9 * x + seed) + np.sin(1.3 * y + 1) + 0.7 * np.sin(5 * x + 3 * y); keep = rnd.random(len(x)) > 0.5 * np.clip(worn - 1.0, 0, 1); rim = np.exp(-((d - slope * 0.92) / (0.030 + 0.10 * slope)) ** 2) * np.clip(0.75 - 0.9 * x / p.x, 0, 1); foot = np.exp(-(d / (0.25 * slope)) ** 2); shade = np.clip(((light - 0.63) * 6.0 + 2.5 + 2.1 * rim - 1.6 * foot + 0.25 * worn + rnd.normal(0, 0.40, len(x))).round(), 0, 5).astype(int); bank = (y < p.mid) & (d < min(slope, 0.18) * (0.62 + 0.25 * np.sin(5.1 * x + seed))) & (np.sin(3.1 * x + 1.7 * y + seed) + 0.6 * np.sin(7.3 * x - 4.1 * y + 2 * seed) > 0.15); keep &= ~bank | (rnd.random(len(x)) < 0.22); lip = steep(x, y) * (0.80 + 0.22 * np.sin(6.7 * x + seed) + 0.16 * np.sin(15 * x + 2 * seed)); tongue = np.sin(2.3 * x / p.W + 1.9 * seed) + 0.5 * np.sin(5.9 * x + seed) > 1.05; keep &= (face(y) < 0.3) | (d > lip) | tongue | (rnd.random(len(x)) < 0.03); dim = lambda h, k: sum(min(255, int(((h >> s) & 255) * k)) << s for s in (16, 8, 0)); turf = (dim(turf[0], 0.62), *turf, dim(turf[3], 1.10))  # lit from the left, dark on the right, with an edge that catches the light and bare earth where it has slipped
    blades(np.column_stack([x, y, np.arange(len(x)), rnd.uniform(0.5, 1.1, len(x)), shade])[keep], turf, 0.075, seed=seed, base=np.maximum(lift(x, y), 0)[keep]); return lift, inner


def broad_hill(W, H, seed, turf=TURF, soil_=(0x3a3a1e, 0x55502c), stone=(0x857f72, 0x948d7e, 0x747063), high=0.46, rock=boulder):
    """High ground for several squads: one rise with one low crest. Rock breaks out of its slopes here and there, never all around."""
    p = plot(W, H); lift, inner = mound(p, high, seed, turf, soil_, stone, slope=0.20 if W * H == 1 else 0.17, crest=0.20, power=2.9, broken=1.0); rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in stone]; front = max(1, W - (seed % 2)); n = 0
    for g in range(front + H // 2 + (seed % 3 == 0)):
        middle = -1.571 + ((g + 0.5) / front - 0.5) * 1.9 + rnd.uniform(-0.28, 0.28) if g < front else rnd.choice((0.3, 0.0, 3.0, 3.3, 2.3))
        for i in range(rnd.randint(1, 3)): q = middle + 0.30 * i / (W if g < front else H) ** 0.5; r = 0.90 * (abs(math.cos(q)) ** 3.5 + abs(math.sin(q)) ** 3.5) ** (-1 / 3.5); x, y = math.cos(q) * r * p.x, p.mid + math.sin(q) * r * p.deep; s = rnd.uniform(0.15, 0.27) * (0.72, 1.2, 0.8)[i] * (1 if H > 1 else 0.68); n += 1; rock((x * (1 - 0.6 * s / p.x), y, 0.10), (s * 1.25, s * 1.0, s * 0.95), seed + n, m[n % 3], 1.0)
    for i in range(8 * W * H): x, y = rnd.uniform(-p.x, p.x), rnd.uniform(p.y0, p.y1); d = float(inner(np.array(x), np.array(y))); crag((x, y, max(0, float(lift(np.array(x), np.array(y))))), rnd.uniform(0.015, 0.045), i, m[i % 3]) if 0.02 < d < 0.3 else None
    ring_grass(p, seed, 80); return p, lift, inner


def rim(p, inner, put, step, wild=1.0, seed=0):
    """Pieces of a hill's edge: `put(i, x, y, turn, random, plot)` sets one. They lie in groups with gaps between, big ones beside small ones; `wild` says how unlike they are."""
    g = random.Random(p.W + 7 * p.H + seed); q = np.linspace(0, 6.2832, 1400); R = np.linspace(0.6, 1.1, 260)[:, None]; r = R[np.argmax(inner(R * np.cos(q) * p.x, p.mid + R * np.sin(q) * p.deep) < 0.018, axis=0), 0]; x, y = np.cos(q) * r * p.x, p.mid + np.sin(q) * r * p.deep; far = np.append(0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))); at = lambda d: (float(np.interp(d, far, x)), float(np.interp(d, far, y))); d, i, out = g.uniform(0, 0.4), 0, []
    while d < far[-1] - step:
        for k in range(max(1, round(g.uniform(0.2, 1.2) / step))):
            if d > far[-1] - step: break
            (a, b), (c, e), (u, v) = at(d - 0.05), at(d + 0.05), at(d); turn = math.atan2(e - b, c - a); size = (1.45 if k == 0 else 1.0) ** wild * math.exp(wild * g.gauss(-0.12, 0.34)); size = min(size, 1.0 if p.W * p.H == 1 else 1.35); off = wild * g.gauss(0, 0.05); u, v = u + off * math.sin(turn), v - off * math.cos(turn); before = set(bpy.context.scene.objects); put(i, u, v, math.degrees(turn), g, p); out.append(([o for o in bpy.context.scene.objects if o not in before], u, v, size)); d += step * (0.35 + 0.65 * size); i += 1
        d += g.uniform(0.8, 3.0)
    bpy.context.view_layer.update()
    for new, u, v, size in out:
        for o in new: o.matrix_world = Matrix.Translation((u, v, 0)) @ Matrix.Scale(size, 4) @ Matrix.Translation((-u, -v, 0)) @ o.matrix_world


def field_stone(i, x, y, turn, g, p): g.random() > 0.08 and boulder((x, y, 0.06), (g.uniform(0.12, 0.19), 0.13, g.uniform(0.12, 0.20)), 80 + i, paint((0xa59b85, 0x978d78, 0xb0a68e)[i % 3], kind="ashlar", grain=0.3), 1.0, 0.12)  # what the plough brought up, year after year
FIELD_HILL = dict(edge=field_stone, step=0.34, turf=(0x6a7038, 0x858a4a, 0x9da05e, 0xb0ae70), soil_=(0x47361f, 0x66502f))


def hills(seed, edge=None, step=0.36, wild=1.0, **look):
    def build(W, H, s): p, _, inner = broad_hill(W, H, s, **look); edge and rim(p, inner, edge, step, wild, s)
    return {name: lambda at=at: build(*at) for name, at in {"hill": (1, 1, seed), "hill-2": (1, 1, seed + 5), **{f"hill-{W}x{H}": (W, H, seed + 7 * W + 3 * H) for W, H in ((2, 1), (1, 2), (2, 2), (3, 2), (2, 3), (3, 3))}}.items()}


def barrow(seed=4, stone=ROCK, moss=MOSS):
    """The long grave of someone forgotten: great kerb stones, a door of three slabs, and turf over it all."""
    p = plot(3, 2); inner = SimpleNamespace(**{**vars(p), "x": p.x - 0.22, "y0": p.y0 + 0.5, "deep": p.deep - 0.36, "mid": p.mid + 0.14}); lift, _ = mound(inner, 0.95, seed, TURF, (0x3a3a1e, 0x55502c), stone, slope=0.55, power=2.6); rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.3) for h in stone]; out = []
    for i in range(24):
        q = i / 24 * 6.283 + 0.13; r = 0.93 * (abs(math.cos(q)) ** 2.8 + abs(math.sin(q)) ** 2.8) ** (-1 / 2.8); x, y = math.cos(q) * r * (p.x - 0.08), p.mid + math.sin(q) * r * (p.deep - 0.15)
        if y < p.mid - 1 and abs(x) < 0.78: continue
        h = rnd.uniform(0.42, 0.74); out.append(boulder((x, y, h * 0.34), (rnd.uniform(0.22, 0.30), 0.27, h * 0.80), seed + i, m[i % 3], 1.0, 0.12))
    y = p.y0 + 0.62; out += [boulder((k * 0.47, y, 0.42), (0.25, 0.34, 0.66), 40 + k, m[1], 1.0, 0.10) for k in (-1, 1)] + [boulder((0.02, y + 0.10, 1.06), (0.98, 0.62, 0.25), 44, m[0], 1.0, 0.10), boulder((-0.98, y + 0.1, 0.30), (0.24, 0.30, 0.52), 47, m[2], 1.0), boulder((0.98, y + 0.1, 0.26), (0.26, 0.30, 0.46), 48, m[0], 1.0)]
    box((0.62, 0.05, 0.95), (0, y + 0.10, 0.45), paint(0x0e0c0a, rough=1.0), 0); bpy.context.view_layer.update(); moss_on(out, 150, moss, seed); [crag((rnd.uniform(-0.6, 0.6), p.y0 + rnd.uniform(0.05, 0.3), 0.02), rnd.uniform(0.03, 0.07), i, m[i % 3]) for i in range(8)]; tree(1.25, p.mid + 0.9, 1.9, 8, greens=(0x3d4a24, 0x59682f, 0x76833f), clumps=11, each=420, spread=0.27, clear=0.36, thick=0.030); ring_grass(p, seed, 100)


def mill_hill(seed=3):
    """A windmill on a walled mound, with its millstones and sacks."""
    p = plot(3, 3); stone = (0x857f72, 0x918a7a, 0x79736a, 0x979080); rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in stone]; a, b = p.x - 0.16, p.deep - 0.26; rows = 5; P, S, T_ = [], [], []
    for j in range(rows):  # a round wall of field stones holds the mound
        n = 58; q = (np.arange(n) + 0.5 * (j % 2)) / n * 6.283; k = 1 - 0.012 * j; x, y = np.cos(q) * a * k, p.mid + np.sin(q) * b * k; P.append(np.column_stack([x, y, np.full(n, 0.075 + 0.125 * j)])); S.append(np.column_stack([np.hypot(np.sin(q) * a, np.cos(q) * b) * 6.283 / n * 0.97, np.full(n, 0.20), np.full(n, 0.12)])); T_.append(np.column_stack([0 * q, 0 * q, np.degrees(np.arctan2(np.cos(q) * b, -np.sin(q) * a))]))
    many(np.concatenate(P), np.concatenate(S), stone, turn=np.concatenate(T_), seed=seed, bevel=0.02); top = SimpleNamespace(**{**vars(p), "x": a - 0.05, "deep": b - 0.06}); mound(top, 0.62, seed, TURF, (0x3a3a1e, 0x55502c), stone, slope=0.05, power=2.0)
    y, z, r = p.mid + 1.2, 0.60, 0.98; body = [(r * 1.04, 0), (r * 0.97, 0.35), (r * 0.80, 1.45)]; n = 13; Q, S, T_ = [], [], []
    for j in range(n):  # the mill's round body, whitewashed over stone
        h = (j + 0.5) * 1.45 / n; k = 1.04 - 0.24 * h / 1.45; c = 34; q = (np.arange(c) + 0.5 * (j % 2)) / c * 6.283; Q.append(np.column_stack([np.cos(q) * r * k, y + np.sin(q) * r * k * 1.25, np.full(c, z + h)])); S.append(np.tile((r * k * 6.283 / c * 1.06, 0.14, 1.45 / n * 0.97), (c, 1))); T_.append(np.column_stack([0 * q, 0 * q, np.degrees(q) + 90]))
    many(np.concatenate(Q), np.concatenate(S), (0xa09881, 0x968e78, 0xa9a18a, 0x8b8470), turn=np.concatenate(T_), seed=2, bevel=0.012); oak, planks, iron = timber(0x51402c), [timber(h) for h in (0x5e4a33, 0x544129, 0x67523a)], paint(0x33302e, metal=True, rough=0.7); cap = z + 1.45
    rings = [(1.10 - 0.98 * t, cap - 0.06 + 0.58 * t, q) for j, t in enumerate(np.linspace(0, 1, 11)) for c in [max(5, round(30 * (1.10 - 0.98 * t)))] for q in (np.arange(c) + 0.5 * (j % 2)) / c * 6.283]; lathe([(r * 1.12, 0), (0, 0.60)], paint(0x3a3024), 40, (0, y, cap - 0.10), wobble=lambda q, k: 1 + 0.20 * math.sin(q) ** 2, raw=True)
    many([(math.cos(q) * r * k, y + math.sin(q) * r * 1.22 * k, z_) for k, z_, q in rings], (0.225, 0.20, 0.025), (0x5a4a37, 0x67553f, 0x4e4030, 0x5d5338), turn=[(29, 0, math.degrees(q) + 90) for _, _, q in rings], seed=4, kind="leather", grain=0.8); ball((0, y, cap + 0.55), (0.07, 0.09, 0.08), oak); arch_door(-0.12, y - r * 1.25 - 0.06, z, 0.44, 0.86, m, planks, iron)
    hub = V((0.10, y - r * 1.25 * 0.86 - 0.20, cap - 0.02)); tube([hub + V((0, 0.5, 0)), hub], [0.07, 0.065], oak, seg=12, n=1); ball(hub, (0.10, 0.08, 0.10), oak)
    for k in range(4):  # four sails, two of them with their cloth in rags
        g = math.radians(28 + 90 * k); d, e = V((math.cos(g), 0, math.sin(g))), V((-math.sin(g), 0, math.cos(g))); long = 1.42 if k < 2 else 1.10; beam(hub, hub + d * long, 0.055, oak); [beam(hub + d * u - e * 0.03 + V((0, -0.02, 0)), hub + d * u + e * 0.30 + V((0, -0.02, 0)), 0.020, oak, 0.003) for u in np.arange(0.30, long, 0.15)]; [beam(hub + d * 0.30 + e * v + V((0, -0.02, 0)), hub + d * (long - 0.02) + e * v + V((0, -0.02, 0)), 0.020, oak, 0.003) for v in (0.15, 0.30)]
        far = long - (0.10, 0.25, 0.45, 0.70)[k]; c = 9; U, W_ = np.meshgrid(np.linspace(0.34, far, 14), np.linspace(0.0, 0.29, c)); L = [tuple(hub + d * (u + 0.05 * math.sin(40 * w) * (i % 14 == 13)) + e * w + V((0, -0.045 - 0.03 * math.sin(u * 9) * math.sin(w * 11), 0))) for i, (u, w) in enumerate(zip(U.ravel(), W_.ravel()))]; mesh(L, [(14 * i + j, 14 * i + j + 1, 14 * i + 15 + j, 14 * i + 14 + j) for i in range(c - 1) for j in range(13)], paint(0x9a8f76))
    for x, yy, s in ((-1.2, p.mid - 1.5, 0.30), (-0.92, p.mid - 1.75, 0.26), (-1.35, p.mid - 1.95, 0.24)): sack(x, yy, s, paint(0x857553), int(9 * s * 10), 0.60)
    for x, yy, t in ((1.15, p.mid - 1.55, (0, 0, 0)), (1.42, p.mid - 0.75, (64, 0, 24))): place([lathe([(0.07, 0), (0.33, 0), (0.34, 0.03), (0.34, 0.11), (0.32, 0.13), (0.07, 0.13), (0.07, 0)], m[1], 40, raw=True)], (x, yy, 0.63 if not t[0] else 0.86), t)
    many([(0.0, p.y0 + 0.12 + 0.20 * i, 0.06 + 0.12 * i) for i in range(5)], (0.86, 0.30, 0.13), stone, turn=0.6, seed=5, bevel=0.02); bush(-1.75, p.y0 + 0.8, 0.20, 5); bush(1.70, p.y0 + 0.9, 0.24, 7); ring_grass(p, seed, 90)


# ---------------------------------------------------------------- giant trees

def canopy(p, spill=0.14):
    """Where the crown of a tree over the patch hangs: its middle, and what turns (right, up, towards us) of -1..1 into a place."""
    A, B = p.x + spill, (p.y1 - p.y0) / 2 * sheet_deep() + spill; z = B * UPWARDS[2] + 0.30; mid = np.array((0, (p.mid * sheet_deep() - z * UPWARDS[2]) / sheet_deep(), z)); X = np.array((1.0, 0, 0)); return A, B, mid, lambda u, v, w: mid + np.multiply.outer(u * A, X) + np.multiply.outer(v * B, UPWARDS) + np.multiply.outer(w * 1.15, TOWARDS)


def crown(p, seed, dark=0x1a2411, spill=0.14):
    """The crown of a tree as big as a house, laid out as the camera sees it, so that it covers the patch and hardly more. Clumps of leaves stand out from each other, and boughs show where it parts. Returns leaves, their directions, how light each is, and the crown's own axes."""
    rnd = np.random.default_rng(seed); A, B, mid, at = canopy(p, spill)
    place(ball((0, 0, 0), (A * 0.84, B * 0.84, 0.46), paint(dark, rough=1.0)), mid, (90 - ELEVATION, 0, 0)); n = 8 * p.W * p.H + 4; i = np.arange(n); r = np.sqrt((i + 0.5) / n) * 0.86; q = i * 2.39996 + seed; u, v = np.cos(q) * r, np.sin(q) * r; r_ = np.maximum(np.abs(u), np.abs(v)) / np.maximum(r, 1e-6); u, v = u * (0.72 + 0.28 / np.maximum(r_, 0.707)), v * (0.72 + 0.28 / np.maximum(r_, 0.707))
    keep = (r > 0.72) | (r < 0.2) | (i % 6 != 1); u, v, r = u[keep], v[keep], r[keep]; stands = rnd.uniform(0, 1, len(u)); w = np.sqrt(np.clip(1 - 0.85 * (u * u + v * v), 0.03, 1)) * (0.62 + 0.42 * stands); c = at(u, v, w); s = rnd.uniform(0.34, 0.50, len(u)); P, N, L = [], [], []
    for k in range(len(u)):
        m = int(5600 * s[k] ** 2); d = rnd.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d = np.where((d @ TOWARDS)[:, None] < -0.3, -d, d); far = rnd.uniform(0.72, 1.06, m) * (1 + 0.16 * np.sin(d @ rnd.normal(0, 3.2, 3) + k) + 0.10 * np.sin(d @ rnd.normal(0, 7, 3))); P.append(c[k] + d * s[k] * far[:, None]); N.append(d); L.append(0.75 * (d @ np.array((-0.50, 0.20, 0.84))) + 0.35 * stands[k] + 0.8 * (far - 0.9) - 0.68)
    return np.concatenate(P), np.concatenate(N), np.concatenate(L), at


def sheet_deep(): return math.sin(math.radians(ELEVATION))


def spread(p, seed, soft=0.16, square=4):
    """A `shape` for `patch`: crumbs all over the plot alike, thinning out towards its border."""
    def shape(x, y):
        rnd = np.random.default_rng(seed); u, v = rnd.uniform(-1, 1, (2, 6 * len(x))); d = 1 - (np.abs(u) ** square + np.abs(v) ** square) ** (1 / square) + 0.05 * np.sin(5 * u + seed) * np.sin(6 * v); k = np.flatnonzero(rnd.random(len(u)) < np.clip(d / soft, 0, 1) ** 1.5)[:len(x)]; return u[k] * p.x, p.mid + v[k] * p.deep
    return shape


def trunk(p, r, high, skin, seed, y, burnt=False, taper=0.0):
    """The foot of the tree against the back of the patch, narrower towards the top by the share `taper`. Its roots leave it as ridges, part, and go down into the ground."""
    rnd = np.random.default_rng(seed); a, b = rnd.uniform(0, 6, 2); round_ = lambda q: r * (1 + 0.10 * np.sin(3 * q + a) + 0.05 * np.sin(7 * q + b)); roots = []; deep = 1.35  # the ground is stretched backwards
    for i in range(9):
        q = math.pi * (0.90 + 1.20 * i / 8) + rnd.uniform(-0.12, 0.12); c, s_ = math.cos(q), math.sin(q); room = min(p.x / max(abs(c), 1e-3), ((y - p.y0) if s_ < 0 else (p.y1 - y)) / max(abs(s_), 1e-3) / deep) - 0.12; far = min(room, r * rnd.uniform(2.3, 3.5)); bend = rnd.uniform(-0.30, 0.30); R = r * rnd.uniform(0.24, 0.32)
        go = lambda d, z, w=0.0, c=c, s_=s_: (c * d - s_ * w, y + (s_ * d + c * w) * deep, z); w = bend * r
        roots.append(([go(r * 0.72, r * 1.25), go(r * 1.02, r * 0.62), go(r * 1.02 + (far - r) * 0.35, r * 0.20, w * 0.5), go(r * 1.02 + (far - r) * 0.68, r * 0.07, w), go(far, -r * 0.10, w * 0.6)], [R * 0.8, R * 1.15, R * 0.85, R * 0.55, R * 0.25]))
        if far > r * 1.9: k = 1 if i % 2 else -1; roots.append(([go(r + (far - r) * 0.25, r * 0.22, w * 0.4), go(r + (far - r) * 0.50, r * 0.09, w * 0.6 + k * r * 0.30), go(r + (far - r) * 0.80, -r * 0.08, w * 0.6 + k * r * 0.52)], [R * 0.7, R * 0.5, R * 0.2]))
    def shape(P):
        x, y_, z = P[:, 0], P[:, 1] - y, P[:, 2]; q = np.arctan2(y_, x); d = np.hypot(x, y_) - round_(q) * (1 + 0.30 * np.exp(-np.maximum(z, 0) / (r * 0.45))) * (1 - taper * np.clip(z / high, 0, 1) ** 0.8); top = high + (0.22 * r * (np.sin(5 * q + a) + 0.7 * np.sin(11 * q + b) + 0.5 * np.sin(17 * q)) if burnt else 0)
        d = np.maximum(d, z - top); d = np.maximum(d, -np.maximum(np.hypot(x, y_) - r * 0.70, high * 0.55 - z)) if burnt else d
        body = d; far_ = d
        for pts, radii in roots: far_ = clay.melt(far_, clay.limb(P, pts, radii, 3), r * 0.30)
        body = np.maximum(far_, z - top) if not burnt else far_; furrow = np.abs(np.sin(11 * q + 1.6 * np.sin(2.3 * z / r + 3 * q) + 0.8 * np.sin(5 * z / r))); return body + r * 0.045 * (1 - furrow) ** 2 * (z < high - 0.02) + r * 0.012 * np.sin(23 * x / r) * np.sin(17 * y_ / r) * np.sin(19 * z / r)
    V_, F, _ = clay.sculpt(shape, (-p.x, p.y0, -0.06), (p.x, p.y1, high * 1.0 + (0.5 * r if burnt else 0.05)), 0.036 if p.W > 2 else 0.028, ("tree", 3, p.W, p.H, r, high, seed, y, burnt, taper)); return [solid(V_, F, skin)], round_


def under_crown(p, z):
    """Points that throw the shadow of a crown on its own patch, and a little to the right of it."""
    rnd = np.random.default_rng(1); q, d = rnd.uniform(0, 6.283, 9000), np.sqrt(rnd.random(9000)); return np.column_stack([np.cos(q) * d * p.x, p.mid + np.sin(q) * d * p.deep, np.full(9000, z)])


def fades(m, y, low, high):
    """Lets what is painted with `m` grow fainter up the picture: whole where something `low` high at `y` is seen, gone where it is `high`."""
    bpy.context.scene.cycles.transparent_max_bounces = 64; t, new = m.node_tree, m.node_tree.nodes.new; at, z, ramp, front = new("ShaderNodeNewGeometry"), new("ShaderNodeVectorMath"), new("ShaderNodeMapRange"), new("ShaderNodeMath"); ramp.interpolation_type = "SMOOTHERSTEP"; z.operation = "DOT_PRODUCT"; z.inputs[1].default_value = UPWARDS; front.operation = "SUBTRACT"; front.use_clamp = True
    for i, v in ((1, V((0, y, low)).dot(UPWARDS)), (2, V((0, y, high)).dot(UPWARDS)), (3, 1), (4, 0)): ramp.inputs[i].default_value = v
    t.links.new(at.outputs["Position"], z.inputs[0]); t.links.new(z.outputs["Value"], ramp.inputs[0]); t.links.new(ramp.outputs[0], front.inputs[0]); t.links.new(at.outputs["Backfacing"], front.inputs[1]); t.links.new(front.outputs[0], t.nodes["Principled BSDF"].inputs["Alpha"])


def great_tree(W, H, part="", greens=OAK, bark=0x57452f, seed=1, ground=((0x37341c, 0x443d22, 0x3f4724, 0x50502b)), top=None, foot=None):
    """One tree as large as a house: with its crown (""), without it to look under ("open"), or what a fire leaves ("stump"). `top` and `foot` draw another crown and another trunk."""
    p = plot(W, H); r = 0.62 if W > 2 else 0.42; y = p.y1 - r * 1.9 - 0.15; burnt = part == "stump"; skin = paint(0x2a2320 if burnt else bark, kind="leather", grain=0.95); rnd = random.Random(seed); high = 3.55 * r if part == "open" else 0.72 if burnt else 0.45; out = foot(p, r, high, skin, seed, y) if foot and part == "open" else trunk(p, r, high, skin, seed, y, burnt)[0] if part else ()
    if part == "" and top: top(p, r, skin, seed); ring_grass(p, seed, 60); return
    if part == "":
        P, N, L, at = crown(p, seed); spot = lambda q, d, w: V(at(np.array(d * math.cos(q)), np.array(d * math.sin(q) - 0.05), np.array(w)))
        for i in range(9): q = i * 0.698 + 0.2; tube([spot(q, 0.02, 0.40), spot(q + 0.10, 0.28, 0.62), spot(q - 0.06, 0.55, 0.64), spot(q + 0.05, 0.86, 0.45)], [r * 0.34, r * 0.24, r * 0.15, r * 0.05], skin, seg=10); tube([spot(q + 0.02, 0.42, 0.63), spot(q + 0.30, 0.66, 0.58)], [r * 0.13, r * 0.04], skin, seg=8)
        leafy(P, N, 0.042, greens, seed + 1, tone=L); ring_grass(p, seed, 60); own["cast"] = under_crown(p, 0.9); return  # the crown hangs nearer the camera than its patch, its shadow must not
    patch(2, 2, (0x28231f, 0x2f2924, 0x37302a, 0x3f3731) if burnt else ground, seed, 3600 * W * H, 0.045, shape=spread(p, seed, 0.40))
    if burnt:
        for i in range(26 * W): q, d = rnd.uniform(0, 6.283), r * rnd.uniform(0.2, 1.7); ball((math.cos(q) * d, y + math.sin(q) * d - 0.1, (high * 0.57 if d < r * 0.6 else 0.03)), (rnd.uniform(0.012, 0.030),) * 3, paint(rnd.choice((0xa8481a, 0x8a3514, 0xb8621e)), glow=rnd.choice((0.7, 1.1))))
        for i in range(2 + W): k = 1 if i % 2 else -1; a = V((k * (p.x - 0.35), p.y0 + 0.5 + i * 0.8, 0.07)); b = a + V((-k * rnd.uniform(0.3, 0.55), rnd.uniform(0.9, 1.5), 0.04)); tube([a, a.lerp(b, 0.5) + V((0.05, 0, 0.03)), b], [0.075, 0.062, 0.025], skin, seg=10); tube([a.lerp(b, 0.5), a.lerp(b, 0.7) + V((k * 0.18, 0.05, 0.16))], [0.032, 0.008], skin, seg=8)
        return
    fades(skin, y - r, 1.48 * r, 3.45 * r)  # the tree goes on above, where the crown would hide the squad
    bpy.context.view_layer.update(); moss_on(out, 420 * W, MOSS, seed, 0.035, 0.62, 0.5); g = np.random.default_rng(seed); n = 240 * W * H; x, yy = g.uniform(-p.x, p.x, n), g.uniform(p.y0, p.y1, n); k = np.sin(2.2 * x + seed) + np.sin(1.6 * yy) > 0.2; blades(np.column_stack([x, yy, np.arange(n), g.uniform(0.5, 1.2, n), g.integers(3, size=n)])[k], GRASS, 0.09, seed=seed)
    for i in range(3 + 2 * W): k = 1 if i % 2 else -1; fern(k * (p.x - rnd.uniform(0.15, 0.28)), p.y0 + 0.3 + (p.y1 - p.y0 - 0.8) * i / (2 + 2 * W), rnd.uniform(0.16, 0.24), seed + i)
    for i in range(5): xx, yy = r * rnd.uniform(1.3, 2.0) * (1 if i % 2 else -1), y - r * rnd.uniform(0.4, 1.6); s = rnd.uniform(0.03, 0.055); lathe([(s * 0.4, 0), (s * 0.32, s * 1.6), (0, s * 1.6)], paint(0x9a917a), 12, (xx, yy, 0.0), raw=True); lathe([(0, s * 1.5), (s, s * 1.45), (s * 0.95, s * 1.75), (s * 0.5, s * 2.2), (0, s * 2.3)], paint(0x7a4a34, rough=0.7), 18, (xx, yy, 0.0), raw=True)
    own["shade"] = under_crown(p, 0.62)


# ---------------------------------------------------------------- wagons

def wagon(cloth=0x9a8f76, wood=(0x6a5038, 0x5e462f, 0x745a3f), seed=2):
    """A covered wagon that lost a wheel, and what fell off it."""
    p = plot(2, 1); oak, iron, linen = timber(wood[1]), paint(0x3a3634, metal=True, rough=0.7), paint(cloth); tilt = (0, 5, 0); parts = []; y = 0.28; L, D_ = 1.62, 0.62
    parts += [box((L, D_ / 4 - 0.006, 0.035), (0, -D_ / 2 + (i + 0.5) * D_ / 4, 0), timber(wood[i % 3]), 0.005) for i in range(4)] + [box((L, 0.03, 0.125), (0, k * D_ / 2, 0.08 + 0.13 * i), timber(wood[(i + k) % 3]), 0.006) for k in (-1, 1) for i in range(2)] + [box((0.045, 0.05, 0.36), (x, k * (D_ / 2 + 0.02), 0.13), oak, 0.006) for k in (-1, 1) for x in (-0.76, -0.25, 0.25, 0.76)] + [box((0.03, D_, 0.25), (k * L / 2, 0, 0.14), timber(wood[0]), 0.006) for k in (-1, 1)] + [box((L + 0.1, 0.07, 0.07), (0, k * 0.17, -0.05), oak, 0.008) for k in (-1, 1)]
    hoop = lambda x, t, k=1.0: V((x, math.cos(t) * D_ * 0.52 * k, 0.24 + math.sin(t) * 0.50 * k)); parts += [tube([hoop(x, t) for t in np.linspace(0, math.pi, 13)], [0.018] * 13, oak, seg=8, n=1) for x in np.linspace(-0.74, 0.74, 5)]; n, m = 34, 25; X, T_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, math.pi, m)); end = 0.34 + 0.09 * np.sin(5 * T_[:, 0]) + 0.05 * np.sin(13 * T_[:, 0]); V_ = [tuple(hoop(-0.80 + (end[j] + 0.80) * X[j, i], T_[j, i], 1.03 - 0.045 * math.sin(X[j, i] * 9.5) ** 2 + 0.008 * math.sin(31 * X[j, i] + 9 * T_[j, i]))) for j in range(m) for i in range(n)]
    sail = solid(V_, [(n * j + i, n * j + i + 1, n * j + n + i + 1, n * j + n + i) for j in range(m - 1) for i in range(n - 1)], linen); sail.modifiers.new("t", "SOLIDIFY").thickness = 0.012; parts.append(sail); wheel_ = lambda x, yy, z, t: wheel((x, yy, z), 0.29, oak, iron, t); parts += [wheel_(-0.52, -D_ / 2 - 0.10, -0.05, (0, 9, 0)), wheel_(-0.52, D_ / 2 + 0.10, -0.05, (0, 0, 0)), wheel_(0.55, D_ / 2 + 0.10, -0.05, (0, 0, 0))]
    place(parts, (-0.22, y, 0.36), tilt); wheel((0.62, y - 0.72, 0.055), 0.29, oak, iron, (84, 0, 20)); [beam((0.60, y + k * 0.16, 0.20), (1.36, y + k * 0.20 - 0.15, 0.05), 0.045, oak) for k in (-1, 1)]; barrel(0.98, y + 0.30, 0.12, timber(0x6d5033), iron); barrel(1.18, y - 0.42, 0.11, timber(0x634a2e), iron, 0.0, 62); c = [paint(h) for h in (0x857553, 0x7a6b4c)]; sack(0.18, y - 0.62, 0.30, c[0], 1); sack(-0.08, y - 0.78, 0.27, c[1], 2, lying=True); many([(-0.95, y - 0.70, 0.13), (-1.22, y - 0.52, 0.11)], [(0.34, 0.30, 0.26), (0.26, 0.26, 0.22)], wood, turn=[(0, 0, 14), (0, 0, -20)], kind="leather", grain=0.8, bevel=0.012)
    grass_round(((-0.95, y - 0.70, 0.24), (0.62, y - 0.72, 0.30), (-0.74, y - 0.45, 0.14), (0.18, y - 0.62, 0.18), (1.1, y - 0.42, 0.18), (0.98, y + 0.30, 0.14), (0.1, y - 0.2, 0.3), (-0.4, y - 0.2, 0.3)), seed)


def trees_of(name, W, H, **look): full = f"{name}-{W}x{H}"; return {full: lambda: great_tree(W, H, **look), f"{full}-open": lambda: great_tree(W, H, "open", **look), f"{full}-stump": lambda: great_tree(W, H, "stump", **look)}


BIG = {"rocks-2x1": lambda: crags(2, 1, 1.0, 11, peaks=((-0.35, 0.2, 1.0), (0.5, 0.1, 0.8))), "rocks-2x2": lambda: crags(2, 2, 1.55, 3, peaks=((0.15, 0.35, 1.0), (-0.55, 0.05, 0.72))), "rocks-2x2b": stone_king, "rocks-3x2": lambda: crags(3, 2, 1.7, 5, peaks=((-0.40, 0.30, 1.0), (0.45, 0.25, 0.80), (0.75, -0.3, 0.5))), "rocks-3x2b": barrow,
       "rocks-3x3": lambda: crags(3, 3, 2.1, 8, peaks=((0.10, 0.35, 1.0), (-0.60, 0.05, 0.62), (0.60, -0.25, 0.55)), birches=((-0.62, 0.62, 2.2, 5), (0.70, 0.45, 1.9, 6))), "rocks-3x3b": mill_hill, **trees_of("great-tree", 2, 2, seed=4), **trees_of("great-tree", 3, 3, seed=9), **hills(7, **FIELD_HILL), "crates-2x1": wagon}
