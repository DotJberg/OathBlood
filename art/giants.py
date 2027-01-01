"""The giants' first eight: a shepherd with a tree, three who still grow, slate, turf, two sisters, stones, a mast for a bow, and hail."""
from horde import *
from forge import slam
from scipy.spatial import cKDTree
import rig as R

TALL = dict(hip=(0.155, 0.02, 0.90), knee=(0.20, -0.05, 0.48), ankle=(0.215, 0.03, 0.115), toe=(0.24, -0.20, 0.035), spine=(0, 0.04, 1.02), chest=(0, 0.02, 1.19), neck=(0, -0.02, 1.52), head=(0, -0.055, 1.60),
            shoulder=(0.335, 0.0, 1.45), elbow=(0.590, 0.05, 1.12), wrist=(0.785, -0.08, 0.84))
LIMBS = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")]
WARM_SKIN = (0xb88a6c, 0xa07a64, 0xc49a7c, 0x94705a)


def giant_shape(P, J_, gut=0.4, bust=0.0, girth=1.0, arm=1.0, leg=1.0, chest=1.0, necks=0.0):
    """Anyone as tall as a barn, on the joints `J_`: a belly, or breasts, thinner or thicker arms and legs."""
    M = clay.mirror(P); s, e, w, h, k, a = (np.array(J_[n]) * 100 for n in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")); c = float(J_["chest"][2]) * 100; G = girth; pool, melt, egg, limb = clay.pool, clay.melt, clay.egg, clay.limb
    d = pool(egg(M, (0, 3, c - 28), (25.5 * G, 18 * G, 14)), egg(M, (0, 0.5, c - 13), (25 * G, 19 * G, 17)), egg(M, (0, 1.5, c + 8), (30 * G, 20.5 * G, 21)), k=9)
    x = 100 * necks; d = melt(d, limb(M, [(0.6 * x, 2, c + 24), (x, -1, c + 33), (1.1 * x, -4, c + 43)], (14 * G, 12.0 * G, 11 * G) if not x else (13, 10.5, 10)), 7); d = melt(d, limb(M, [(6, 3, c + 32), (19, 3, c + 30), s + (0, 1, 2)], (9 * G, 9.5 * G, 9.0 * G)), 6)
    if gut: d = melt(d, egg(M, (0, -3 - 8 * gut, c - 12), (24 + 6 * gut, 20 + 10 * gut, 18)), 13); d = melt(d, egg(M, (22, -2, c - 7), (9 * G, 13, 17)), 9)
    if bust: d = melt(d, egg(M, (11.5, -17, c + 6), (12 * bust, 11 * bust, 12 * bust)), 5)
    elif chest: d = melt(d, egg(M, (13, -13.5, c + 12), (15 * G, 8.5 * chest, 11), (12, 0, 14)), 4); d = clay.crease(d, limb(M, [(0, -22 * G, c + 21), (0, -22 * G, c + 5)], (0.1, 0.1)), 1.8, 1.4 * chest)
    v = e - s; b = w - e; up = np.array((0.3, -0.75, 0.55)); A = arm; f = pool(egg(M, s + (2, 0, -2), (12.5 * A, 13 * A, 14 * A), (0, -25, 0)), limb(M, [s, s + v * 0.55, e], (11 * A, 10.4 * A, 8.4 * A)), egg(M, s + v * 0.58 + up * 3.2, (7.6 * A, 7.6 * A, 11), (0, -35, 0)), egg(M, s + v * 0.5 - up * 3.5, (7.4 * A, 7.4 * A, 13), (0, -35, 0)), k=3)
    f = melt(f, limb(M, [e - b * 0.04, e + b * 0.28, e + b * 0.62, w + b * 0.05], (8.6 * A, 10.4 * A, 8.2 * A, 6.2 * A)), 3); d = melt(d, f, 4.5); L = leg
    g = pool(limb(M, [h + (0.5, 1, 3), (h + k) / 2 + (1, 0, 0), k], (15.5 * L, 13.5 * L, 10.2 * L)), limb(M, [k, (k + a) / 2 + (0, 2, 0), a], (10.0 * L, 10.4 * L, 7.8 * L)), egg(M, k + (0, -6.5 * L, 0.5), (6.5 * L, 5 * L, 7)), k=3)
    foot = pool(egg(M, a + (1, -8, -5), (9.5 * L, 18, 7.5)), *[egg(M, a + (1 + x * L, -25 + abs(x) * 0.5, -8.0), (2.7 * L, 4.6, 3.3)) for x in (-6.4, -2.6, 1.0, 4.2, 7.0)], k=1.6)
    return melt(d, melt(g, np.maximum(foot, 0.5 - M[:, 2]), 4), 6)


def tall(v, hue, size=2.0, J=None, low=0.62, grips=(2.0, 0.4), curl=(None, None), skin=None, rig=None, **shape_):
    """A bare giant with closed or open hands. `low`: where what hangs from the belt ends."""
    w = "abcd".index(v); J = {**TALL, **(J or {})}; g = rig or Biped(J); G = shape_.get("girth", 1.0); g.skirt_span, g.build = (0.98, low), (1.50 * G, 1.42 * G, -0.07); panels(g, 0.98, low, 0.28 * G, 0.24 * G); g.fat.update(pelvis=2.6 * G, spine=2.7 * G, chest=2.9 * G, neck=1.7, thighL=1.4, thighR=1.4)
    f = Body(g); f.size, f.w, f.hue = size, w, hue; f.under = f.bare = body(giant_shape, "tall2", J, skin or paint(hue, kind="skin", rough=0.72, grain=0.9), ((-1.02, -0.46, 0.0), (1.02, 0.36, 1.76)), 0.012, **shape_); f.skin(LIMBS, f.bare)
    for s, grip, c in (("R", grips[0], curl[0]), ("L", grips[1], curl[1])): f.on(f"hand{s}", hand(g, s, None if skin is None else skin, grip, c, size=1.62 * (0.5 + 0.5 * shape_.get("arm", 1.0)), thick=1.12, hex=shade(hue, -0.16) if skin is None else None))
    return f


def wraps(rig, bone, r, span, mat, turns=4, wide=0.014):
    """One long strap wound round a limb, each turn half over the last, never quite even. For the giants instead of gear.wraps."""
    _, a, b = rig.bones[bone]; a, b = V(a), V(b); d = (b - a).normalized(); u = d.cross(V((0.2, 1, 0))).normalized(); w = d.cross(u); n = 22 * turns; rnd = random.Random(len(bone) + turns); wob = [rnd.uniform(-1, 1) for _ in range(turns + 2)]; line, size = [], []
    for i in range(n + 1): k = i / n; q = 6.283 * turns * k; j = wob[int(k * turns)] * (1 - k * turns % 1) + wob[int(k * turns) + 1] * (k * turns % 1); line.append(a.lerp(b, span[0] + (span[1] - span[0]) * k + 0.012 * j) + (u * math.cos(q) + w * math.sin(q)) * ((r[0] + (r[1] - r[0]) * k) * (1 + 0.025 * j) + 0.003 * (int(k * turns) % 2)) + d * 0.10 * r[0] * math.sin(q + j)); size.append((min(wide * 1.15, 0.62 * (b - a).length * (span[1] - span[0]) / turns) * (1 + 0.12 * j), 0.0045))
    return [tube(line, size, mat, seg=8, n=1, side=tuple(d))]


def cuff(f, s, mat, span=(0.40, 0.92), cord=0x9a7a52, waves=0.012):
    """A sleeve of hide or cloth close round the forearm, laced on with a cord that crosses itself. Cut from the arm, so it bends and swells with it."""
    under, follows = f.under, getattr(f, "follows", None); lo, hi = (0.5 + 0.5 * k for k in span)
    def cut(P): arm, run = shares(f, P); return np.minimum.reduce([0.3 * (arm[s] - 0.48), 0.62 * (run[s] - lo) + 0.006 * np.sin(23 * P[:, 1]), 0.62 * (hi - run[s])])
    worn(f, mat, cut, 0.014, 2, None, False, 11 + (s == "R"), waves)
    if cord is not None:
        a, b = (np.array(f.rig.bones[n + s][1], float) for n in ("fore", "hand")); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); arm, run = shares(f, f.bare_at); on = np.nonzero((arm[s] > 0.5) & (run[s] > lo - 0.05) & (run[s] < hi + 0.05))[0]; r = f.shell[on] - a; t = r @ d; w = np.stack([r @ u, r @ v], 1); far = np.linalg.norm(w, axis=1); tree = cKDTree(np.column_stack([t * 6, w / far[:, None]])); L = np.linalg.norm(b - a)
        def at(k, q): j = tree.query((k * L * 6, math.cos(q), math.sin(q)), 5)[1]; return V(a + d * k * L + (u * math.cos(q) + v * math.sin(q)) * (far[j].max() + 0.004))
        k0, k1 = span[0] + 0.05, span[1] - 0.05; line = [[at(k0 + (k1 - k0) * i / 90, way * 6.283 * 1.5 * i / 90 + 1.2) for i in range(91)] for way in (1, -1)]; f.by(f.follows, [tube(p, [0.0042] * 91, leather(cord), seg=7, n=1) for p in line])
    f.under, f.follows = under, follows


def hairy(f, hex, length=0.045, count=5000, where=None, bones=LIMBS, lift=0.35, curl=0.3, thick=1.0):
    """Coarse hair, moss or grass on the bare skin."""
    few = 1 if kit.fine else 3; f.skin(bones, fur(f.bare, hair_paint(hex), count // few, length, flow=(0, 0, -1), lift=lift, thick=(0.0016 if kit.fine else 0.005) * thick, where=where or (lambda p, n: np.clip(-n[:, 1], 0, 1) * (np.abs(p[:, 0]) < 0.17) * (p[:, 2] > 1.20) * (p[:, 2] < 1.48) + 0.4 * (np.abs(p[:, 0]) > 0.62)), clump=0.5, group=14, curl=curl), whole=True)


def knitted(o, deep=0.009, wide=0.046, tall_=0.040):
    """Presses the stitches of very thick wool into cloth: ribs of small Vs."""
    n = len(o.data.vertices); W, P, N = (np.empty(n * 3, np.float32) for _ in range(3)); o.data.attributes["weave"].data.foreach_get("vector", W); o.data.vertices.foreach_get("co", P); o.data.vertices.foreach_get("normal", N); W, P, N = (x.reshape(-1, 3) for x in (W, P, N))
    u = np.abs((W[:, 0] / wide) % 1 - 0.5) * 2; h = (1 - u ** 2) * 0.8 + 0.35 * np.sin(2 * math.pi * (W[:, 1] / tall_ + 0.8 * u)); P += N * (h * deep)[:, None]; o.data.vertices.foreach_set("co", P.ravel()); o.data.update(); return o


def shares(f, P):
    """How much each point of the body belongs to either arm, and how far down the arm it lies: 0 at the shoulder, 0.5 at the elbow, 1 at the wrist."""
    w = R.near(f.rig, P, LIMBS); arm = {s: w[f"arm{s}"] + w[f"fore{s}"] for s in "LR"}; run = {}
    for s in "LR":
        a, e, h = (np.array(f.rig.bones[f"{b}{s}"][1], float) for b in ("arm", "fore", "hand")); t = lambda p, q: (P - p) @ (q - p) / ((q - p) @ (q - p)); run[s] = 0.5 * np.clip(t(a, e), -0.5, 1) + 0.5 * np.clip(t(e, h), 0, 2)
    return arm, run


def worn(f, mat, cut, gap=0.02, loose=6, puff=None, knit=False, seed=0, waves=0.011, rim=True):
    """Cloth cut out of the body's own surface, so it bends as the body bends and never tears or lets it through.
    `cut(points)`: above 0 where there is cloth, in metres from its edge. Each piece lies `gap` over the one before. `loose` rounds bridge the hollows."""
    me = f.bare.data; n = len(me.vertices); P, N = np.empty(n * 3), np.empty(n * 3); me.vertices.foreach_get("co", P); me.vertices.foreach_get("normal", N); P, N = P.reshape(-1, 3), N.reshape(-1, 3); shell = getattr(f, "shell", P); f.bare_at = P; E = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); k = np.asarray(cut(P), float)
    many = np.bincount(E.ravel(), minlength=n)[:, None]; Q = shell + N * (gap + (puff(P)[:, None] if puff else 0)); low = ((shell - P) * N).sum(1) + gap * 0.7
    for _ in range(loose):
        S = np.zeros_like(Q); np.add.at(S, E[:, 0], Q[E[:, 1]]); np.add.at(S, E[:, 1], Q[E[:, 0]]); Q = S / np.maximum(many, 1); Q += N * np.maximum(low - ((Q - P) * N).sum(1), 0)[:, None]
    q = np.arctan2(P[:, 0], -P[:, 1]); fold = np.array([noise.noise(V((3.2 * math.sin(a) + seed, 3.2 * math.cos(a), z * 2.4 + 4 * x))) + 0.6 * noise.noise(V((8 * math.sin(a), 8 * math.cos(a) + seed, z * 5 + 9 * x))) for a, z, x in zip(q, P[:, 2], np.abs(P[:, 0]))]) if waves else 0 * q; Q += N * (waves(P) if callable(waves) else waves * (np.abs(fold) * 1.6))[:, None]
    f.shell = np.where((k > -0.03)[:, None], Q, shell); keep = k > 0; T = np.array([t.vertices[:] for t in (me.calc_loop_triangles() or me.loop_triangles)]); T = T[keep[T].any(1)]; X, base = Q.copy(), P.copy()
    a, b = E[:, 0], E[:, 1]; side = np.concatenate([E[keep[a] & ~keep[b]], E[keep[b] & ~keep[a]][:, ::-1]]); t = k[side[:, 0]] / np.maximum(k[side[:, 0]] - k[side[:, 1]], 1e-9); c = np.maximum(np.bincount(side[:, 1], minlength=n), 1)[:, None]
    for src, dst in ((Q, X), (P, base)): A_ = np.zeros_like(src); np.add.at(A_, side[:, 1], src[side[:, 0]] * (1 - t[:, None]) + src[side[:, 1]] * t[:, None]); m = np.zeros(n, bool); m[side[:, 1]] = True; dst[m] = (A_ / c)[m]
    used, F = np.unique(T, return_inverse=True); F = F.reshape(-1, 3); X, base, N_ = X[used], base[used], N[used]
    if knit or kit.fine: X, base, N_, F = finer(X, base, N_, F)
    if rim:  # the edge turns in towards the body, so the cloth looks thick
        e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = np.sort(e, 1); _, first, count = np.unique(key[:, 0] * 10 ** 7 + key[:, 1], return_index=True, return_counts=True); e = e[first[count == 1]]; r = np.unique(e); at = np.zeros(len(X), int); at[r] = np.arange(len(r)) + len(X); m = len(X)
        X = np.concatenate([X, X[r] - N_[r] * gap * 0.9]); base = np.concatenate([base, base[r]]); N_ = np.concatenate([N_, N_[r]]); F = np.concatenate([F, np.stack([e[:, 1], e[:, 0], at[e[:, 0]]], 1), np.stack([e[:, 1], at[e[:, 0]], at[e[:, 1]]], 1)])
    arm, run = shares(f, base); weave = np.stack([np.arctan2(base[:, 0], -base[:, 1]) * 0.32, base[:, 2], 0 * base[:, 0]], 1)
    for s in "LR": k_ = arm[s] > 0.5; mid = V(f.rig.bones[f"arm{s}"][1]).lerp(V(f.rig.bones[f"hand{s}"][1]), 0.5); d = np.array((V(f.rig.bones[f"hand{s}"][1]) - V(f.rig.bones[f"arm{s}"][1])).normalized()); u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); r_ = base - np.array(mid); weave[k_] = np.stack([np.arctan2(r_ @ v, r_ @ u) * 0.125, 0.62 * run[s], 0 * run[s]], 1)[k_]
    o = solid(X, F, mat); store(o.data, "weave", weave); knit and knitted(o); W = R.near(f.rig, base, LIMBS); tree = cKDTree(X); f.follows = lambda p: (lambda i: {b: v[i] for b, v in W.items()})(tree.query(p)[1]); f.by(f.follows, o); f.under = o; return o


def finer(X, base, N, F):
    """Every triangle cut into four."""
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, i = np.unique(e, axis=0, return_inverse=True); i = i.reshape(3, -1).T + len(X); half = lambda A_: np.concatenate([A_, (A_[u[:, 0]] + A_[u[:, 1]]) / 2]); a, b, c = F.T; x, y, z = i.T
    return half(X), half(base), half(N), np.concatenate([np.stack(t, 1) for t in ((a, x, z), (x, b, y), (z, y, c), (x, y, z))])


def tunic(f, mat, hem=0.62, wide=1.0, seed=3, fold=1.0, knit=False, rag=0.03, skirt=True, neck=0.17, low=0.955, flare=1.0, waves=0.016):
    """A shirt without sleeves over whatever belly he has, and its skirt below the belt."""
    G = f.rig.build[0] / 1.5 * wide; g = f.rig; k = 260 if knit else 160
    def cut(P): arm, _ = shares(f, P); return np.minimum.reduce([P[:, 2] - low, 1.64 - P[:, 2], np.where(P[:, 2] > 1.36, np.hypot(P[:, 0], (P[:, 1] + 0.01) / 0.88) - neck, 1), 0.3 * (0.62 - arm["L"] - arm["R"])])
    o = worn(f, mat, cut, 0.020, 10, None, knit, seed, waves)
    if skirt: t = lambda q: 0.98 - (0.98 - hem) * q; s = draped([(t(-0.18), 0.270 * G, 0.222 * G, 0.02, 0.2), (t(0), 0.292 * G, 0.245 * G, 0.02, 0.4), (t(0.25), 0.318 * G, 0.282 * G, 0.01, 0.9), (t(0.6), (0.335 + 0.02 * flare) * G, (0.300 + 0.02 * flare) * G, 0.01, 1.4), (t(1), (0.345 + 0.05 * flare) * G, (0.315 + 0.05 * flare) * G, 0.01, 1.8)], mat, k, seed + 2, 0.05, 9, 0.018, rag=rag); knit and knitted(s); f.skirt = s; f.by(skirt_weights(g, 0.98, hem), s)
    return o


def arms_in(f, mat, to=0.9, r=1.0, seed=0, sides="LR", knit=False):
    """Wide sleeves: to the elbow at 0.5, to the wrist at 1."""
    under = f.under
    def cut(P): arm, run = shares(f, P); return np.maximum.reduce([np.minimum(0.3 * (arm[s] - 0.48), 0.62 * (to - run[s])) for s in sides])
    def puff(P): arm, run = shares(f, P); return sum(np.clip(arm[s], 0, 1) * np.sin(np.pi * np.clip(run[s] / to, 0, 1) ** 1.7) for s in sides) * 0.036 * r
    def creases(P):  # rings bunched at the elbow and the cuff, slack twisting between them
        arm, run = shares(f, P); out = 0
        for s in sides:
            a, b = (np.array(f.rig.bones[n + s][1], float) for n in ("arm", "hand")); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); r_ = P - (a + b) / 2; q = np.arctan2(r_ @ np.cross(d, u), r_ @ u); S = 0.62 * run[s]; at = lambda x, w: np.exp(-((S - 0.62 * x) / w) ** 2); ring = lambda wave, tilt, p: 1 - 2 * np.abs(np.sin(math.pi * S / wave + tilt * np.sin(q + p + seed))) ** 0.7
            out = out + np.clip(arm[s] * 2 - 0.6, 0, 1) * (0.010 * at(0.5, 0.09) * ring(0.062, 0.9, 0.3) + 0.009 * at(to, 0.10) * ring(0.056, 0.7, 1.5) + 0.007 * ring(0.17, 2.2, 2.0))
        return out * (0.5 if knit else 1.0)
    o = worn(f, mat, cut, 0.018, 6, puff, knit, seed + 5, creases); f.under = under; return o


def pin(f, x, z, out=0.0, back=False):
    """The point on what he wears, seen from the front (or from behind) at `x` and `z`."""
    k = f.shell[:, 1] > 0 if back else f.shell[:, 1] < 0; S = f.shell[k]; q = S[np.argsort((S[:, 0] - x) ** 2 + (S[:, 2] - z) ** 2)[:6]].mean(0); return V((x, q[1] + (out if back else -out), z))


def bib(f, mat, wide=0.17, top=1.40, low=0.97, gap=0.016, seed=2, waves=0.005):
    """The upper part of an apron, on the chest."""
    return worn(f, mat, lambda P: np.minimum.reduce([wide + 0.05 * np.clip((1.25 - P[:, 2]) / 0.25, 0, 1) - np.abs(P[:, 0]), -P[:, 1] - 0.02, top - P[:, 2], P[:, 2] - low]), gap, 8, None, False, seed, waves)


def patch(f, s, mat, r=1.0, k=0.0, wide=0.52, seed=0):
    """A piece of other cloth sewn on a knee, with stitches as long as fingers."""
    a, b, c = (V(f.rig.bones[n + s][1]) for n in ("thigh", "shin", "foot")); at = lambda t: b.lerp(a, t) if t > 0 else b.lerp(c, -t); up = (a - c).normalized(); out = V((0, -1, 0)); out = (out - up * out.dot(up)).normalized(); x = out.cross(up); rnd = random.Random(seed + (s == "R")); q0 = rnd.uniform(-0.25, 0.25)
    def spot(u, z, lift=0.0): q = q0 + u * wide * (1 + 0.10 * z); w = (0.178 + lift) * r; return at(k + 0.17 * z + 0.02 * u) + (out * math.cos(q) + x * math.sin(q)) * w
    n = 14; grid = [spot(2 * i / n - 1, 2 * j / n - 1) for j in range(n + 1) for i in range(n + 1)]; o = mesh(grid, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.03
    rim = [(t, e) for e in (-0.9, 0.9) for t in np.linspace(-0.8, 0.8, 5)]; thread = paint(0xd8ccb0); st = [tube([spot(u * m, z * m, l) for m, l in ((0.90, 0.004), (1.0, 0.012), (1.12, 0.002))], [0.0045] * 3, thread, seg=6, n=2) for u, z in rim + [(e, t) for t, e in rim]]; f.skin([f"thigh{s}", f"shin{s}"], o, *st)


def braces(f, mat, x=0.115, wide=0.024):
    """Two straps over the shoulders that hold the trousers up."""
    under, follows, shell = f.under, f.follows, f.shell.copy(); worn(f, mat, lambda P: np.minimum(wide - np.abs(np.abs(P[:, 0]) - x - 0.035 * np.clip((P[:, 2] - 1.0) / 0.5, 0, 1)), P[:, 2] - 0.99), 0.012, 3, None, False, 5, 0); f.by(f.follows, [ball(pin(f, s * x, 1.035, 0.006), (0.020, 0.010, 0.020), paint(0xd8c8a0, kind="bone")) for s in (-1, 1)]); f.under, f.follows, f.shell = under, follows, shell


def breeches(f, mat, to=0.75, r=1.0, seed=0, turned=None):
    """Trousers cut from sails: to the knee at 0.5, to the ankle at 1. `turned`: the paler inside of legs that are rolled up."""
    G = f.rig.build[0] / 1.5; k = f.under; f.under = f.bare; f.skin(["pelvis", "thighL", "thighR"], over(f, draped([(1.02, 0.285 * G, 0.235 * G, 0.02, 0.2), (0.94, 0.300 * G, 0.250 * G, 0.02, 0.5), (0.86, 0.300 * G * r, 0.225 * G * r, 0.02, 0.6), (0.80, 0.22 * G * r, 0.15 * G * r, 0.02, 0.4), (0.775, 0.06, 0.05, 0.02, 0.0)], mat, 90, seed, 0.03, 7, 0.014), 0.016)); f.under = k
    for s in "LR":
        h, k, a = (V(f.rig.bones[b][1]) for b in (f"thigh{s}", f"shin{s}", f"foot{s}")); end = k.lerp(a, max(0.05, 2 * to - 1)); o = tube([h + V((0, 0.01, 0.07)), h.lerp(k, 0.45), k, end], [0.190 * r, 0.176 * r, 0.156 * r, 0.140 * r], mat, seg=54, n=14, round_ends=False); o.modifiers.new("t", "SOLIDIFY").thickness = 0.014; f.skin(["pelvis", f"thigh{s}", f"shin{s}"], rumple(o, [h, k, end], 0.024, seed + (s == "R"), 2.2))
        if turned: d = (end - k).normalized(); up = tube([end - d * 0.075, end - d * 0.03, end + d * 0.012], [0.150 * r, 0.156 * r, 0.152 * r], turned, seg=54, n=8, round_ends=False); up.modifiers.new("t", "SOLIDIFY").thickness = 0.020; f.skin([f"shin{s}"], rumple(up, [k, k.lerp(end, 0.5), end], 0.007, seed + 3))


def rope(f, z=0.985, r=0.024, turns=2, k=1.0, hex=0x6a5436, end=0.30):
    """Tarred rope for a belt, with its end hanging."""
    G = f.rig.build[0] / 1.5 * k; m = paint(hex, kind="leather", grain=0.9); S = getattr(f, "shell", np.zeros((1, 3))); S = S[(np.abs(S[:, 2] - z) < 0.045) & (np.abs(S[:, 0]) < 0.5)]; ang, far = np.arctan2(S[:, 0], 0.015 - S[:, 1]), np.hypot(S[:, 0], S[:, 1] - 0.015)
    def round_(q): x, y = 0.305 * G * math.sin(q), 0.262 * G * math.cos(q); k = np.abs((ang - q + np.pi) % (2 * np.pi) - np.pi) < 0.12; h = max(1.0, ((far[k].max() if k.any() else 0) + 0.5 * r) / math.hypot(x, y)); return x * h, 0.015 - y * h
    f.skin(["pelvis", "spine"], [tube([(*round_(q), z - i * r * 1.8 + 0.008 * math.sin(2 * q + i)) for q in np.linspace(0, 6.283, 50)], [r + 0.004 * math.sin(j * 2.1) for j in range(50)], m, seg=10, n=1) for i in range(turns)])
    if end: x = 0.12 * G; y = round_(math.atan2(x, 0.24 * G))[1]; f.on("pelvis", ball((x, y - 0.01, z - 0.02), (0.045, 0.036, 0.045), m), tube([(x, y - 0.02, z - 0.03), (x + 0.02, y - 0.06, z - end * 0.5), (x + 0.01, y - 0.08, z - end)], [r, r, r * 1.3], m, seg=10))


def leaves_(balls, hexes, each=170, size=0.055, seed=0):
    """Leaves in clouds, one mesh: every ball is (middle, radius)."""
    rnd = np.random.default_rng(seed); each = int(each * (2 if kit.fine else 1)); size = size * (0.8 if kit.fine else 1.15); verts, faces = [], []
    for c, r in balls:
        U = rnd.normal(size=(each, 3)); U /= np.linalg.norm(U, axis=1, keepdims=True)
        for u in U:
            p = np.array(c) + u * r * rnd.uniform(0.55, 1.05) * (1, 1, 0.85); d = u * 0.6 + rnd.normal(0, 0.5, 3) + (0, 0, -0.35); d /= np.linalg.norm(d); s = np.cross(d, rnd.normal(size=3)); s /= np.linalg.norm(s); l = size * rnd.uniform(0.7, 1.25); i = len(verts); verts += [p - d * l * 0.6, p + s * l * 0.42, p + d * l, p - s * l * 0.42]; faces.append((i, i + 1, i + 2, i + 3))
    return mesh(verts, faces, leaf_paint(hexes), smooth=False)


def giant_head(f, at=None, size=0.0166, hair=None, **looks):
    """A small face on big shoulders; its place is a little forward of the neck."""
    look = heads.face(**{"skin": f.hue, "jaw": 1.22, "chin": 1.2, "brow": 1.3, "nose": 1.6, "cheek": 1.1, "age": 0.75, "frown": 0.9, "eye": 0.94, "ear": 1.3, "neck": 1.25, "tuck": 1.2, "grime": 0.5, "blush": 0.8, "scalp": hair, "iris": 0x4a6a7a, **looks}); look = {**look, "flesh": 1.0, "fat": 0.55 * look["fat"]} if kit.fine else look; h = Head(look, at or V(f.rig.bones["head"][1]) + V((0, -0.050, 0.095)), size, rough=0.3); f.head_ = h; h.lashes(); return h


def soft_hat(mat, band=None, droop=1.0, wide=15.5, crown=12.5, seed=0):
    """A felt hat that has slept outside: the brim waves."""
    o = lathe([(0.1, crown), (2.2, crown - 0.4), (4.6, crown - 3.0), (7.2, crown - 6.2 if crown > 16 else crown - 1.6), (8.4, 8.4), (9.0, 5.6), (wide * 0.8, 4.9), (wide, 4.0), (wide * 1.005, 3.6), (wide * 0.8, 4.4), (9.0, 5.0)], mat, 72, (0, 1.0, 0), raw=False)
    for q in o.data.vertices: r = max(0, math.hypot(q.co.x, q.co.y - 1) - 9.0); a = math.atan2(q.co.y - 1, q.co.x); q.co.z += droop * r * (0.22 * math.sin(2 * a + seed) + 0.14 * math.sin(3 * a + 2 * seed) - 0.05 + 0.34 * max(0, -math.sin(a))); t = max(0, q.co.z - 11); q.co.x += 0.09 * t * t * (1 if seed % 2 else -1); q.co.z -= 0.035 * t * t
    o["room"] = (7.6, 7.9, 1.0, 5.0, 99, 10.5); return [o] + ([tube([(8.95 * math.cos(q), 1.0 + 9.0 * math.sin(q), 6.4) for q in np.linspace(0, 6.283, 40)], [(1.1, 0.35)] * 40, band, seg=8, n=1, side=(0, 0, 1))] if band else [])


def ribbon_(pts, wide, mat, thick=0.030):
    """A flat strip along a line, with threads that stitches can follow: the end of a knitted scarf."""
    C = np.array([p[:] for p in spline([tuple(p) for p in pts], 16)]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; U = np.linspace(-1, 1, 25); rows = [[V(c) + V((u * wide, 0.03 * u * u, 0)) for u in U] for c in C]; k = len(U)
    o = mesh([v for r in rows for v in r], [(i * k + j, i * k + j + 1, i * k + j + k + 1, i * k + j + k) for i in range(len(rows) - 1) for j in range(k - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = thick; store(o.data, "weave", np.array([(u * wide, s, 0) for s in run for u in U])); return o


def trudge(guard, stride=0.38, drop=0.080):
    """A walk with tons in it: the foot comes down hard, the knees give, head and shoulders follow late, and the body heaves itself up over the standing leg."""
    step = moves.walk(guard, stride, 0.24, 2.6, 0.0, 6, 0.15)
    def move(t):
        h = (2 * t) % 1.0; fall = math.exp(-((h - 0.24) / 0.17) ** 2); late = math.exp(-((h - 0.36) / 0.20) ** 2); up = math.exp(-((h - 0.78) / 0.20) ** 2); side = math.sin(2 * math.pi * t); turn_ = math.cos(2 * math.pi * t)  # they sway wide, but a body that heavy hardly twists
        return moves.shift(step(t), root=(0.045 * side, 0, 0.022 * up - drop * fall), hips=(2 * fall, 3.0 * side, 7 * turn_), spine=(7 * late - 2 * up, -4.0 * side, -23 * turn_), head=(5 * late - 5 * fall, 0, 14 * turn_), handR=(0, 0, -0.045 * late), handL=(0, 0, -0.045 * late))
    return move


def slow(f, guard, attack, going=None, way=None, stride=0.38):
    """How the very big move: long steps, late weight, and a fall that takes its time."""
    go = march(guard, root=(0, 0, 0), **(going or {})); f = rough(f, guard, go, attack, way); f.moves["walk"] = trudge(go, stride)
    f.moves["hit"] = moves.amend(moves.hit(guard, 1.3), {1: dict(root=(-0.03, 0.20, -0.10), hips=(-4, 0, -16), spine=(-7, -8, -16), head=(-2, 10, 10), footR=(-0.05, 0.24, 0), stepR=(0, 0, -20)), 2: dict(root=(-0.01, 0.11, -0.07), spine=(8, -4, -8), head=(-10, 4, 10), footR=(-0.03, 0.14, 0))}, 3); return f


STILL = dict(GUARD, root=(0, 0, 0), hips=(2, 0, -10), spine=(2, 0, -6), head=(-5, 0, 14), handL=(0.45, -0.34, 0.95), elbowL=(1, 0.5, -0.3))
REST = dict(handR=(-0.42, -0.38, 1.36), haftR=(-0.26, 0.85, 0.45), elbowR=(-1, 0.1, -0.9), handL=(0.40, -0.36, 1.00), elbowL=(1, 0.5, -0.2))  # on a card: what they carry lies on the shoulder
def heavy(guard, lift=None, reach=0.95, across=0.9, both=False):
    """The blow of a giant. `both`: what he swings is so heavy that the left hand has to help from the lift to the ground."""
    move = moves.amend(cleave(guard, reach, across=across), {1: lift or dict(handR=(-0.66, -0.16, 1.38), haftR=(-0.35, 0.55, 0.8))})
    if not both: return move
    held_ = {n: dict(two=(d, 0, 0), elbowL=(e, 0.2, -1)) for n, d, e in ((2, -0.26, 0.8), (3, -0.26, 0.8), (4, 0.26, 1.2), (5, 0.26, 1.2), (6, 0.26, 1.2))}; held_[2].update(handR=(-0.28, -0.28, 1.60), haftR=(-0.32, 0.50, 0.85)); held_[3].update(handR=(-0.24, -0.36, 1.66), haftR=(-0.14, 0.0, 1.0)); return moves.amend(move, held_)  # in the lift both fists stay before the chest, or the shoulder would tear


def lamb(at, turn_=0.0, size=1.0, seed=0):
    """A sheep, which beside him is the size of a kitten."""
    wool = ball((0, 0, 0), (0.058, 0.085, 0.060), paint(0xd8ceb4)); few = 1 if kit.fine else 3; face_ = paint(0x2c2622, kind="skin"); out = [wool, fur(wool, hair_paint(0xe4dcc6), 5200 // few, 0.030, flow=(0, 0.2, -0.2), lift=0.8, curl=0.9, thick=0.0016 if kit.fine else 0.005, clump=0.7, group=16, seed=seed), ball((0, -0.095, 0.040), (0.024, 0.036, 0.028), face_), *[ball((x * 0.034, -0.080, 0.052), (0.020, 0.009, 0.009), face_) for x in (-1, 1)], *[ball((x * 0.015, -0.122, 0.050), 0.0045, paint(0xe0c040, kind="wet")) for x in (-1, 1)]]
    return [place(o, at, (0, 0, turn_), size) for o in out]


# ---------------------------------------------------------------- the first eight

def hill_giant(v):
    """A shepherd as tall as a barn, in forty sheepskins, with a tree he has grown fond of."""
    f = tall(v, 0xb88a6c, 2.05, gut=0.75, girth=1.04); g = f.rig; w = f.w; since = len(f.ties); tunic(f, paint(0xb09a72), 0.58, 1.04, 5, 1.2, rag=0.07); coats = f.ties[since:]; few = 1 if kit.fine else 3
    for i, (h, n) in enumerate(((0xdacdac, 30000), (0xa28c66, 12000))): [f.ties.append((grown(f, o, fur(o, hair_paint(h), n // few, 0.062, flow=(0, 0.1, -1), lift=0.65, curl=0.8, thick=0.0018 if kit.fine else 0.0056, clump=0.85, group=26, seed=i, where=lambda p, n_: 1 - 0.8 * (np.abs(p[:, 0]) < 0.23) * (p[:, 1] < -0.05) * (p[:, 2] > 0.88))), k, True)) for o, k, _ in coats if o.type == "MESH"]
    rope(f, 0.99, 0.026, 2, 1.12); scarf(f, paint(TEAM), (0.160, 0.155), 1.445, 2, 2.6, 0); [f.skin(TORSO, over(f, knitted(ribbon_([(x * 0.10, -0.26, 1.46), (x * 0.13, -0.33, 1.30), (x * 0.15, -0.38, 1.10), (x * 0.16, -0.36, low_)], 0.115, paint(TEAM)), 0.007), 0.070)) for x, low_ in ((1, 0.86), (-1, 1.02))]; breeches(f, paint(0x6a5a44), 0.72, 1.0)
    for s in "LR": k, a = V(g.bones[f"shin{s}"][1]), V(g.bones[f"foot{s}"][1]); f.on(f"shin{s}", knitted(tube([k.lerp(a, 0.22), k.lerp(a, 0.55), k.lerp(a, 0.98)], [0.118, 0.122, 0.104], paint(TEAM), seg=52, n=9, round_ends=False), 0.006, 0.040, 0.034)); cuff(f, s, leather(0x4a2f1c), (0.42, 0.90))
    f.on("pelvis", ball((0.36, -0.10, 0.80), (0.085, 0.095, 0.100), leather(0x7a5a3c)), lamb((0.36, -0.13, 0.905), 18, 1.15), cow_bell(V((-0.36, -0.12, 0.84))))
    bark = paint(0x5c452e, kind="leather", grain=1.0); limb_ = lambda *p, r: tube([V(q) for q in p], r, bark, seg=10, n=5); top = [((0.02, 0, 1.42), 0.21), ((0.25, 0.07, 1.18), 0.17), ((-0.24, -0.06, 1.22), 0.18), ((0.05, 0.24, 1.26), 0.16), ((0.0, -0.24, 1.14), 0.16), ((-0.15, 0.13, 1.02), 0.12)]
    tree = [tube([(0, 0, -0.95), (0.012, 0, -0.35), (-0.01, 0.01, 0.3), (0.02, 0, 0.95), (0.02, 0, 1.30)], [0.066, 0.050, 0.046, 0.040, 0.016], bark, seg=18, n=6), [limb_((0, 0, -0.90), (math.cos(q) * 0.07, math.sin(q) * 0.07, -0.97), (math.cos(q) * 0.13, math.sin(q) * 0.13, -0.96), r=[0.030, 0.020, 0.004]) for q in np.linspace(0, 6.283, 7)[:-1]], [limb_((0.01, 0, c[2] - 0.32), (c[0] * 0.6, c[1] * 0.6, c[2] - 0.16), c, r=[0.026, 0.017, 0.006]) for c, r in top[1:]], leaves_(top, (0x3f5a22, 0x8fa044), 230)]
    f.on("handR", held(g, "R", R.flat(tree), 2.0, 1.62)); f.trail = blade_line(g, "R", 0.80, 1.40, 2.0, 1.62); h = giant_head(f, hair=0x8a6a44, jaw=1.3, nose=1.9, snub=0.6, fat=0.8, grime=0.6, blush=1.2, frown=0.3); h.brows(0x8a6a44, 1.5); h.hair(0x8a6a44, 7.5, count=26000, under=4.5, lift=0.15, curl=0.3, clump=0.7, sides=(0.9, -0.8)); h.beard(0x9a7a50, 6.5, count=34000, curl=0.35, clump=0.7); f.on("head", h.add(soft_hat(paint(0x6a5238), paint(TEAM), 1.0, 13.5, 20, 2)) and h.parts)
    guard = dict(STILL, head=(-17, 0, 14), handR=(-0.70, -0.26, 1.16), haftR=(0.03, 0.04, 1), elbowR=(-1, 0.5, -0.5)); f = slow(f, guard, heavy(guard, dict(handR=(-0.72, -0.10, 1.36), haftR=(-0.30, 0.45, 0.8)), both=True), dict(handR=(-0.68, -0.20, 1.14), haftR=(-0.03, 0.12, 1))); f.moves["die"] = moves.amend(moves.die(guard, way=1, haft=(-0.40, 0.05, -0.92)), {1: dict(haftR=(-0.70, -0.40, -0.10)), 2: dict(haftR=(-0.50, -0.55, -0.60)), 3: dict(haftR=(-0.60, -0.10, -0.80))}, 6); return f  # the crown away from his face


def young_giants(v):
    """Not yet grown, so only as high as the eaves. They have been told to be careful with the houses."""
    w = "abcd".index(v); hue = (0xd09a78, 0xc08a6a, 0xd8a888, 0xb07c5e)[w]; f = tall(v, hue, (1.36, 1.30, 1.40, 1.33)[w], gut=0.10, girth=0.84, arm=0.80, leg=0.86, chest=0, low=0.74); g = f.rig; team = paint(TEAM); breeches(f, paint((0x5a5648, 0x6a5238, 0x4c5560, 0x64563c)[w]), 0.74, 0.90, w, paint((0x8a8470, 0x967a58, 0x7c8690, 0x94845e)[w])); patch(f, "LRRL"[w], paint((0x7a4a34, 0x4e5a48, 0x8a7a54, 0x3e4a5c)[w]), 0.90, 0.03, seed=w); f.skin(["pelvis", "spine"], *belt(0.985, 0.232, 0.190, leather(0x4a2f1c), 0.02, 0.06, False)); tunic(f, team, 0.9, 1.03, 4 + w, 0.5, True, skirt=False, neck=0.04, low=(0.995, 0.965, 1.02, 0.98)[w]); arms_in(f, team, (0.74, 0.66, 0.80, 0.70)[w], 0.86, w, knit=True); w % 2 == 0 and braces(f, leather((0x5e3e24, 0, 0x3a2a20)[w]))
    f.on("pelvis", [one for one in (lambda: pouch((0.20, -0.175, 0.95), None, 1.4), lambda: cow_bell(V((0.21, -0.12, 0.88))), lambda: [tube([(0.20, -0.16, 0.97), (0.22, -0.19, 0.84)], [0.016, 0.030], paint(0xb05030), seg=10)], lambda: pouch((-0.22, -0.10, 0.96), None, 1.4))[w]()])
    wood = [paint(h, kind="leather", grain=0.9) for h in (0x8a6a44, 0x77583a, 0x9a7a50)]; board = lambda z, d, x, m: place(woody(plate([(-0.16, -0.045), (0.16, -0.045), (0.225, 0.0), (0.16, 0.045), (-0.16, 0.045)], 0.026, m, 0.006), (0, 90, 0)), (0.05 * d, -0.045, z), (0, x, 0 if d > 0 else 180))
    def signpost(): return [tube([(0, 0, -0.34), (0, 0, 0.98)], [0.036, 0.040], wood[1], seg=12), board(0.84, 1, -6, wood[2]), board(0.70, -1, 5, wood[0]), board(0.56, 1, 4, wood[2]), ball((0, 0, 1.0), 0.052, wood[0])]
    def wheel(): return [tube([(0, 0, -0.34), (0, 0, 0.74)], [0.034, 0.038], wood[1], seg=12), [tube([(0.25 * math.cos(q), 0, 0.74 + 0.25 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(0.036, 0.032)] * 40, wood[0], seg=10, n=1, side=(0, 1, 0)), tube([(0.285 * math.cos(q), 0, 0.74 + 0.285 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(0.034, 0.008)] * 40, iron(), seg=8, n=1, side=(0, 1, 0))], [tube([(0, 0, 0.74), (0.24 * math.cos(q), 0, 0.74 + 0.24 * math.sin(q))], [0.022, 0.017], wood[2], seg=8, n=1) for q in np.linspace(0, 6.283, 9)[:-1]], ball((0, 0, 0.74), (0.060, 0.070, 0.060), wood[1])]
    def gatepost(): return [tube([(0, 0, -0.34), (0, 0, 0.98)], [(0.040, 0.040), (0.075, 0.065)], wood[1], seg=14), [tube([(-0.04, 0, z), (0.30, 0.0, z + 0.02)], [(0.030, 0.016)] * 2, wood[2], seg=8, side=(0, 0, 1)) for z in (0.52, 0.72, 0.92)], tube([(0.26, 0.02, 0.44), (0.27, 0.02, 1.0)], [(0.032, 0.014)] * 2, wood[0], seg=8, side=(1, 0, 0))]
    f.on("handR", held(g, "R", R.flat((signpost, gatepost, wheel, signpost)[w]()), 2.0, 1.46, EDGE)); f.trail = blade_line(g, "R", 0.45, 0.95, 2.0, 1.46); hair = (0xb8622e, 0xd0a860, 0x5a3a22, 0x7a4a28)[w]
    h = giant_head(f, size=0.0178, hair=hair, jaw=1.05, chin=1.05, brow=1.05, nose=(1.35, 1.6, 1.2, 1.5)[w], snub=(1.0, 0.2, 0.7, 0)[w], age=0.05, frown=(0.1, 0.3, 0.0, 0.5)[w], ear=(1.7, 1.45, 1.6, 1.8)[w], freckles=(0.9, 0.3, 0.6, 0.2)[w], fair=0.4, grime=0.3, fat=(0.2, 0.7, 0, 0.4)[w], mouth=(0.0, 0, 0.5, 0)[w], neck=0.88 if kit.fine else 1.05, tuck=1.0); h.brows(hair, 1.0); h.hair(hair, (5.5, 5.8, 4.0, 6.0)[w], count=26000, lift=(0.55, 0.12, 0.7, 0.3)[w], curl=(0.4, 0.05, 0.7, 0.1)[w], clump=0.7, seed=w, back=((0, 1, 0.4), (0, -0.8, -0.6), (0, 0.4, 0.6), (0, 1, -0.4))[w]); f.on("head", h.parts)
    if w == 1: f.on("head", h.add(cap(team, paint(0xd8ceb4))))
    f.head_ = h; guard = dict(STILL, handR=(-0.50, -0.34, 1.20), haftR=(-0.45, 0.45, 0.75), hips=(2, 0, -14), spine=(5, 0, -4), head=(-8, 0, 16)); return slow(f, guard, heavy(guard, dict(handR=(-0.50, 0.02, 1.34), haftR=(-0.3, 0.7, 0.6), elbowR=(-1, 0.6, 0.0)), 1.0, 0.55, True), dict(handR=(-0.50, -0.28, 1.16), haftR=(-0.35, 0.5, 0.8)), stride=0.36)


def swallow(at, turn_, wing=0.0, size=1.0):
    dark, pale, red = paint(0x20304e, kind="feather"), paint(0xe8dcc4, kind="feather"), paint(0xa04428, kind="feather"); s = lambda x: tube([(x * 0.012, 0.0, 0.012), (x * (0.030 + 0.09 * wing), 0.02, 0.020 + 0.06 * wing), (x * (0.026 + 0.17 * wing), 0.085, 0.012 + 0.07 * wing)], [(0.022, 0.006), (0.024, 0.005), (0.002, 0.002)], dark, seg=8, side=(0, 1, 0.1))
    return [place(o, at, (0, 0, turn_), size) for o in [ball((0, 0, 0), (0.024, 0.046, 0.024), dark), ball((0, -0.008, -0.007), (0.020, 0.038, 0.020), pale), ball((0, -0.046, 0.020), 0.021, dark), ball((0, -0.056, 0.013), 0.013, red), spike((0, -0.062, 0.020), (0, -1, -0.1), 0.020, 0.005, dark), s(-1), s(1), *[tube([(0, 0.035, 0.004), (x * 0.014, 0.075, 0.0), (x * 0.030, 0.125, 0.004)], [(0.010, 0.004), (0.008, 0.003), (0.001, 0.001)], dark, seg=6) for x in (-1, 1)]]]


def nest(at, r=0.11, seed=0):
    rnd = random.Random(seed); c = V(at); twig = [paint(h, kind="leather", grain=0.9) for h in (0x7a6040, 0x94784e, 0x5e4a32)]; out = [lathe([(0.0, -0.03), (0.75, -0.02), (0.95, 0.03), (0.72, 0.045), (0.55, 0.0), (0.0, -0.005)], twig[2], 24, (0, 0, 0))]; place(out[0], c, (0, 0, 0)); out[0].data.transform(Matrix.Translation(c) @ Matrix.Diagonal((r, r, 1, 1)) @ Matrix.Translation(-c))
    for i in range(60): q = rnd.uniform(0, 6.283); k = rnd.uniform(0.75, 1.1); b = q + rnd.uniform(0.7, 1.5); z = rnd.uniform(-0.02, 0.055); out.append(tube([c + V((math.cos(q) * r * k, math.sin(q) * r * k, z)), c + V((math.cos((q + b) / 2) * r * 1.12 * k, math.sin((q + b) / 2) * r * 1.12 * k, z + rnd.uniform(-0.01, 0.015))), c + V((math.cos(b) * r * k * 1.15, math.sin(b) * r * k * 1.15, z + rnd.uniform(-0.01, 0.03)))], [0.0045] * 3, twig[i % 3], seg=5, n=3))
    return out


def stone_(at, r, seed, hex, cuts=15):
    """A stone with broken faces, worn edges and a pitted skin."""
    o = clay_ball(r, 48 if kit.fine else 24, paint(hex, kind="stone")); P = np.array([list(q.co) for q in o.data.vertices]); rnd = np.random.default_rng(seed); D = rnd.normal(size=(cuts, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; cut = rnd.uniform(0.66, 0.95, cuts); U = P / r
    far = (np.sum(np.maximum(U @ D.T / cut, 0) ** 26, 1) + 1e-9) ** (1 / 26); U = U / np.maximum(far, 0.9)[:, None]; U *= 1 + 0.035 * np.array([noise.noise(V(q) * 3.1 + V((seed, 0, 0))) + 0.5 * noise.noise(V(q) * 8.0 + V((0, seed, 0))) for q in U])[:, None]
    o.data.vertices.foreach_set("co", (U * r).ravel()); place(o, at, (seed * 37 % 360, seed * 53 % 360, seed * 71 % 360)); return o


def clay_ball(r, n, mat):
    """A ball with even points all over: a cube blown up."""
    import bmesh
    b = bmesh.new(); bmesh.ops.create_cube(b, size=2.0); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=n // 2, use_grid_fill=True)
    for q in b.verts: q.co = q.co.normalized() * r
    m = bpy.data.meshes.new("stone"); b.to_mesh(m); b.free(); [setattr(q, "use_smooth", True) for q in m.polygons]; o = bpy.data.objects.new("stone", m); bpy.context.collection.objects.link(o); m.materials.append(mat); return o


def cliff_giant(v):
    """He stood still so long that swallows nest in his shoulder. Skin like slate."""
    slate = paint(0x717a82, kind="stone"); f = tall(v, 0x7c848a, 2.05, J=dict(shoulder=(0.355, 0.0, 1.47), elbow=(0.62, 0.05, 1.12)), gut=0.15, girth=1.10, arm=1.12, leg=1.08, skin=slate); g = f.rig; rnd = random.Random(5); moss = lambda p, n: np.clip(n[:, 2] * 2.0 - 0.7, 0, 1) * (p[:, 2] > 1.0) * (0.35 + 0.65 * (np.sin(p[:, 0] * 14 + 2) * np.sin(p[:, 1] * 17 + p[:, 0] * 5) > -0.1)); hairy(f, 0x5a6e2c, 0.034, 20000, moss, lift=0.8, curl=0.6); hairy(f, 0x8a9a48, 0.026, 7000, moss, lift=0.9, curl=0.6)
    P = np.array([q.co[:] for q in f.bare.data.vertices]); N = np.array([q.normal[:] for q in f.bare.data.vertices]); crack = np.array([min(abs(noise.noise(V(q) * 4.2)), abs(noise.noise(V(q) * 9.0 + V((5, 1, 2)))) * 1.5) for q in P]); bed = np.array([noise.noise(V((q[0] * 2, q[1] * 2, q[2] * 16))) for q in P]); P = P + N * (0.010 * np.sign(bed) * np.minimum(np.abs(bed) * 5, 1) - 0.020 * np.clip(1 - crack / 0.055, 0, 1))[:, None]; f.bare.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); f.bare.data.update()  # beds of rock, and cracks through them
    hexes = (0x5c656e, 0x6a737a, 0x7d8588, 0x4e5862)
    def slab(i, size, out=0.3): p, n = P[i], N[i]; a = stone_((0, 0, 0), size, i % 997, hexes[i % 4], 11); k = np.abs(n).argmax(); a.data.transform(Matrix.Diagonal((1.0, 0.62, 1.25, 1))); return aim(a, V(p) + V(n) * size * (out - 0.6), V(np.cross(n, (1, 0.2, 0))) if abs(n[0]) < 0.8 else (0, 0, 1))
    for lo, hi, side, n, size in ((1.30, 1.62, 1, 16, 0.105), (1.05, 1.35, 1, 10, 0.085)):  # plates on the back and over the shoulders
        ok = np.nonzero((P[:, 2] > lo) & (P[:, 2] < hi) & ((N[:, 1] > 0.3) | ((N[:, 2] > 0.55) & (np.abs(P[:, 0]) > 0.20))) & (np.abs(P[:, 0]) < 0.40))[0]; f.skin(["chest", "spine"], [slab(int(rnd.choice(ok)), size * rnd.uniform(0.7, 1.25)) for _ in range(n)])
    for s, x in (("L", 1), ("R", -1)):
        for bone, (a, b) in (("arm", (0.15, 0.8)), ("fore", (0.15, 0.8)), ("shin", (0.2, 0.8)), ("thigh", (0.45, 0.9))):
            _, A, B = g.bones[f"{bone}{s}"]; A, B = np.array(A), np.array(B); t = (P - A) @ (B - A) / ((B - A) @ (B - A)); near_ = np.linalg.norm(P - A - t[:, None] * (B - A), axis=1) < 0.17; ok = np.nonzero(near_ & (t > a) & (t < b) & (N[:, 0] * x + 0.4 * N[:, 1] > 0.2) & (P[:, 0] * x > 0))[0]
            if len(ok): f.on(f"{bone}{s}", [slab(int(rnd.choice(ok)), rnd.uniform(0.045, 0.075), 0.2) for _ in range(6)])
    top = V((0.33, 0.02, 1.595)); f.on("chest", nest(top, 0.115, 2), [ball(top + V(q), (0.017, 0.017, 0.022), paint(0xe8e0d0)) for q in ((0.02, -0.03, 0.022), (-0.03, 0.01, 0.022))], swallow(top + V((-0.02, 0.075, 0.075)), 30, 0.0, 1.15), swallow(top + V((0.115, -0.05, 0.07)), -50, 0.55, 1.15), nest((-0.16, 0.25, 1.50), 0.08, 4), swallow((-0.17, 0.22, 1.57), 160, 0.0, 1.1))
    sail = paint(TEAM); f.by(skirt_weights(g, 0.98, 0.62), draped([(0.99, 0.315, 0.262, 0.02, 0.4), (0.90, 0.350, 0.300, 0.02, 0.9), (0.80, 0.375, 0.325, 0.02, 1.4), (0.62, 0.395, 0.345, 0.02, 2.0)], sail, 200, 6, 0.05, 9, 0.022, rag=0.09)); rope(f, 1.0, 0.030, 3, 1.13)
    f.skin(["spine", "chest"], over(f, sash([(-0.25, 0.22, 1.42), (-0.32, 0.02, 1.545), (-0.22, -0.23, 1.44), (-0.08, -0.30, 1.28), (0.10, -0.30, 1.14), (0.28, -0.22, 1.02), (0.33, 0.02, 0.98), (0.24, 0.22, 1.0)], 0.10, sail, 3), 0.03)); cuff(f, "R", sail, (0.42, 0.90))
    stone = paint(0x9a978c, kind="stone"); n = 14; flute = lambda z, r: [V((math.cos(q) * r * (1 - 0.10 * (i % 2)), math.sin(q) * r * (1 - 0.10 * (i % 2)), z)) for i, q in enumerate(np.linspace(0, 6.283, 2 * n, endpoint=False))]; pillar = [loft([flute(-0.30, 0.062), flute(0.0, 0.064), flute(0.55, 0.098), flute(0.86, 0.102)], stone), [place(box((s, s, 0.055), (0, 0, z), stone, 0.012), (0, 0, 0)) for s, z in ((0.25, 0.90), (0.30, 0.955))], [kit.rock((0.06 * math.cos(q), 0.06 * math.sin(q), 1.0), 0.055, i, 0x8a8880) for i, q in enumerate((0.5, 2.2, 4.4))], tube([(0, 0, -0.10), (0, 0, 0.12)], [0.070, 0.074], leather(0x4a3a2a), seg=16)]
    f.on("handR", held(g, "R", R.flat(pillar), 2.0, 1.62)); f.trail = blade_line(g, "R", 0.45, 0.95, 2.0, 1.62); h = giant_head(f, size=0.0172, skin=0x868e92, jaw=1.45, chin=1.5, brow=1.9, nose=2.0, cheek=1.35, age=1.3, frown=1.2, lid=0.32, blush=0.0, lip=0x5a6268, grime=1.0, iris=0xc8a040, ear=1.1, hook=0.5); few = 1 if kit.fine else 3
    h.brows(0x6a7a34, 2.0); h.hair(0x5f7230, 3.6, count=22000, line=7.5, lift=0.7, curl=0.7, clump=0.6); h.beard(0x7c8a44, 5.5, count=26000, curl=0.4, clump=0.75); f.on("head", h.parts); guard = dict(STILL, handR=(-0.70, -0.20, 0.96), haftR=(-0.42, -0.45, -0.75), elbowR=(-1, 0.6, -0.2), handL=(0.60, -0.16, 0.92), spine=(5, 0, -4))
    f = slow(f, guard, heavy(guard, dict(handR=(-0.66, 0.10, 1.02), haftR=(-0.55, 0.55, -0.60), elbowR=(-1, 0.6, 0.0), spine=(12, 0, -20)), 0.95, 0.8, True), dict(handR=(-0.70, -0.16, 0.96), haftR=(-0.42, -0.35, -0.75), handL=(0.60, -0.10, 0.92)), stride=0.34); aside = dict(handR=(-0.80, -0.02, 1.02), haftR=(-0.95, 0.05, 0.40)); f.moves["die"] = moves.amend(f.moves["die"], {4: aside, 5: aside, 6: aside}, 6); return f


def birch(tall_=0.8, seed=0, hexes=(0x7a9a34, 0xc8c050)):
    """A young birch along +Z, its roots at 0."""
    rnd = random.Random(seed); white, black = paint(0xe0dcd0, kind="bone"), paint(0x2a2622); p = [V((rnd.uniform(-0.02, 0.02) * i, rnd.uniform(-0.02, 0.02) * i, tall_ * i / 5)) for i in range(6)]; balls = []; out = [tube(p, [0.034, 0.028, 0.024, 0.019, 0.013, 0.004], white, seg=12, n=5)]
    for i in range(14): z = rnd.uniform(0.06, 0.85) * tall_; k = z / tall_ * 5; a = p[int(k)].lerp(p[int(k) + 1], k % 1); q = rnd.uniform(0, 6.283); r = 0.031 - 0.022 * z / tall_; out.append(ball(a + V((math.cos(q) * r * 0.75, math.sin(q) * r * 0.75, 0)), (r * 0.75, r * 0.75, 0.006), black))
    for i in range(7): k = 2.0 + i * 0.42; a = p[int(k)].lerp(p[min(5, int(k) + 1)], k % 1); q = i * 2.4 + seed; l = 0.19 - 0.018 * i; b = a + V((math.cos(q) * l, math.sin(q) * l, 0.10)); out.append(tube([a, a.lerp(b, 0.5) + V((0, 0, 0.02)), b], [0.011, 0.007, 0.002], white if i < 2 else paint(0x5a4a3a), seg=7, n=4)); balls += [(tuple(b), 0.075), (tuple(a.lerp(b, 0.6)), 0.06)]
    return out + [leaves_(balls + [(tuple(p[5]), 0.075)], hexes, 70, 0.036, seed)]


def checked(o, other, step=0.075):
    """Turns every other square of a cloth into another one."""
    n = len(o.data.vertices); W = np.empty(n * 3, np.float32); o.data.attributes["weave"].data.foreach_get("vector", W); W = W.reshape(-1, 3); o.data.materials.append(other)
    for p in o.data.polygons: c = W[list(p.vertices)].mean(0); p.material_index = int((c[0] // step + c[1] // step) % 2)
    return o


def hill_sleeper(v):
    """You have had a picnic on this one. Grass, two birches and a bad temper."""
    f = tall(v, 0x7a5c42, 2.10, J=dict(neck=(0, -0.07, 1.50), head=(0, -0.13, 1.56)), gut=1.0, girth=1.12, arm=1.10, leg=1.10, grips=(0.9, 0.9), low=0.60); g = f.rig; lawn = lambda p, n: np.clip(n[:, 1] * 1.4 + n[:, 2] * 1.2 - 0.25, 0, 1) * (p[:, 2] > 0.75) * (p[:, 2] < 1.62); hairy(f, 0x4a6a24, 0.075, 42000, lawn, lift=0.85, curl=0.15, thick=1.2); hairy(f, 0x8a9c3c, 0.090, 14000, lawn, lift=0.95, curl=0.15); hairy(f, 0x5a4a30, 0.05, 6000, lambda p, n: (np.abs(p[:, 0]) > 0.6) * 0.8 + (p[:, 2] < 0.42) * 0.6)
    f.by(skirt_weights(g, 0.98, 0.60), *(lambda o: [o, fur(o, hair_paint(0x55722a), 26000 // (1 if kit.fine else 3), 0.085, flow=(0, 0, -1), lift=0.55, thick=0.0018 if kit.fine else 0.0056, clump=0.6, group=12, curl=0.1)])(draped([(1.0, 0.315, 0.285, 0.0, 0.3), (0.90, 0.355, 0.325, 0.0, 0.8), (0.78, 0.375, 0.345, 0.0, 1.2), (0.60, 0.385, 0.350, 0.0, 1.6)], paint(0x4e3a26), 160, 4, 0.05, 9, 0.02, rag=0.10)), whole=True)
    f.on("chest", [aim(o, (0.25, 0.10, 1.53), (0.20, 0.18, 1), 40) for o in birch(0.78, 1)], [aim(o, (-0.30, 0.12, 1.50), (-0.30, 0.22, 1), 0) for o in birch(0.60, 2)], [ball(V((x, y, z)), 0.020, paint(c)) for x, y, z, c in ((0.12, 0.10, 1.62, 0xf0e6b0), (0.18, 0.05, 1.61, 0xf0e6b0), (-0.14, 0.08, 1.62, 0xd05a48), (-0.20, 0.03, 1.60, 0xf0e6b0), (-0.10, 0.14, 1.60, 0xd05a48))])
    team, pale = paint(TEAM), paint(0xe6dcc4); cloth = sash([(0.30, 0.26, 1.10), (0.24, 0.24, 1.40), (0.24, 0.04, 1.565), (0.20, -0.20, 1.45), (0.14, -0.36, 1.26), (0.09, -0.42, 1.12), (0.06, -0.36, 1.00)], 0.20, team, 3, 2); cloth.data.validate(); n = len(cloth.data.vertices); k = 21; P = np.array([q.co[:] for q in cloth.data.vertices]).reshape(-1, k, 3); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, k // 2], axis=0), axis=1))]
    store(cloth.data, "weave", np.stack([np.tile(np.linspace(0, 0.40, k), (len(P), 1)), np.repeat(run[:, None], k, 1), np.zeros((len(P), k))], -1).reshape(-1, 3)); f.skin(["pelvis", "spine", "chest"], over(f, checked(cloth, pale, 0.0667), 0.030)); straw = paint(0xb08a4c, kind="leather", grain=0.9)
    f.on("pelvis", place(lathe([(0.0, -0.09), (0.085, -0.09), (0.105, 0.0), (0.112, 0.045), (0.098, 0.045), (0.0, 0.03)], straw, 30, (0, 0, 0)), (-0.38, -0.12, 0.82)), tube([(-0.38 + 0.105 * math.cos(q), -0.12, 0.86 + 0.13 * math.sin(q)) for q in np.linspace(0, 3.14, 12)], [0.012] * 12, straw, seg=8, n=2), ball((-0.40, -0.15, 0.865), 0.040, paint(0xb03a28, kind="wet")), ball((-0.35, -0.10, 0.865), 0.036, paint(0xc8a040, kind="wet")), tube([(-0.36, -0.16, 0.83), (-0.33, -0.17, 0.97)], [0.022, 0.012], paint(0x3a5a34, kind="wet"), seg=10)); f.by(skirt_weights(g, 0.98, 0.60), checked(draped([(1.01, 0.345, 0.315, 0.0, 0.3), (0.90, 0.415, 0.385, 0.0, 0.8), (0.78, 0.445, 0.415, 0.0, 1.2), (0.70, 0.455, 0.425, 0.0, 1.5)], team, 180, 8, 0.04, 9, 0.02, rag=0.0), pale, 0.0667)); [cuff(f, s_, team, (0.40, 0.90), 0x8a9a5a) for s_ in "LR"]; rope(f, 1.0, 0.024, 2, 1.36, 0x5a6a34, 0)
    h = giant_head(f, V(g.bones["head"][1]) + V((0, -0.055, 0.095)), 0.0180, skin=0x80624a, jaw=1.4, chin=1.3, brow=1.7, nose=2.3, nose_long=0.8, snub=0.5, cheek=1.2, fat=0.8, age=1.1, frown=1.7, lid=0.34, grime=1.0, blush=0.5, iris=0x7a9a34, ear=1.5); h.brows(0x55702a, 2.4); h.hair(0x55752a, 7.0, count=32000, lift=0.9, curl=0.1, clump=0.5, back=(0, 0.3, 1), sides=(0.5, 0.2)); h.beard(0x4c5a26, 6.5, count=26000, curl=0.3, clump=0.7)
    f.on("head", h.parts); g.bones["arrow"] = ("pelvis", g.bones["pelvis"][1], g.bones["pelvis"][2]); rnd = random.Random(9); clod = [paint(c) for c in (0x3a2a1c, 0x4a3624, 0x4c6a28)]  # earth that flies when his fists land
    f.on("arrow", [boulder_(V((rnd.uniform(-0.62, 0.62), rnd.uniform(-1.25, -0.62), 0.32 + 0.55 * rnd.random() ** 1.6)), rnd.uniform(0.020, 0.062), i, clod[i % 3]) for i in range(46)]); both = lambda x, y, z: dict(handR=(-x, y, z), handL=(x, y, z), elbowR=(-1, 0.2, 0.2), elbowL=(1, 0.2, 0.2))
    guard = dict(STILL, spine=(10, 0, -4), head=(-14, 0, 12), handR=(-0.52, -0.42, 0.92), handL=(0.50, -0.42, 0.95), elbowR=(-1, 0.6, 0.0), elbowL=(1, 0.6, 0.0), draw=(0, 0, 0)); land = dict(root=(0, -0.44, -0.34), hips=(14, 0, 24), spine=(36, 0, 14), head=(-34, 0, -10), footL=(0.05, -0.52, 0), stepR=(26, 0, 0), draw=(0, 1, 0))
    fists = dict(handR=(0.02, -1.26, 0.26), handL=(0.66, -1.04, 0.26), elbowR=(-1, 0.2, 0.2), elbowL=(1, 0.2, 0.2))
    return slow(f, guard, moves.amend(slam(guard), {4: {**land, **fists}, 5: {**land, "root": (0, -0.45, -0.38), **fists}}), dict(handR=(-0.54, -0.26, 0.90), handL=(0.52, -0.26, 0.92)), stride=0.34)


def pine_pikes(v):
    """Two sisters with a whole pine each, bark on, roots to the front."""
    w = "abcd".index(v); hue = (0xc89a7c, 0xb88668)[w % 2]; f = tall(v, hue, (1.56, 1.50)[w % 2], gut=0.12, bust=0.74, girth=0.88, arm=0.86, leg=0.90, low=0.34, grips=(2.0, 0.5 if kit.fine and w % 2 == 0 else 2.0)); g = f.rig; team = paint(TEAM); shirt = paint((0xd8cdb0, 0xc4b48e)[w % 2]); tunic(f, shirt, 0.6, 1.02, 3 + w, 1.0, skirt=False); arms_in(f, shirt, 0.62, 0.92, w)
    f.by(skirt_weights(g, 0.98, 0.34), draped([(1.0, 0.262, 0.222, 0.02, 0.4), (0.90, 0.300, 0.265, 0.02, 1.0), (0.70, 0.345, 0.315, 0.02, 1.6), (0.34, 0.420, 0.390, 0.02, 2.2)], team, 200, 5 + w, 0.05, 10, 0.02, rag=0.02)); worn(f, leather((0x6a4428, 0x4a4434)[w % 2]), lambda P: (lambda arm: np.minimum.reduce([P[:, 2] - 0.96, 1.30 + 0.24 * np.clip((np.abs(P[:, 0]) - 0.10) / 0.07, 0, 1) + 0.06 * (P[:, 1] > 0) - P[:, 2], 0.3 * (0.30 - arm["L"] - arm["R"])]))(shares(f, P)[0]), 0.013, 8, None, False, w, 0.003); cord = paint(0xe8dcc0)
    f.by(f.follows, [tube([pin(f, x * 0.032, z, 0.006), pin(f, 0, z + 0.022, 0.012), pin(f, -x * 0.032, z + 0.044, 0.006)], [0.0055] * 3, cord, seg=7) for z in np.arange(1.02, 1.25, 0.05) for x in (-1, 1)]); rope(f, 0.985, 0.022, 2, 0.93)
    if w % 2: f.skin(["chest"], *[over(f, o, 0.012) for o in [sash([(-0.20, 0.17, 1.40), (-0.29, 0.0, 1.50), (-0.20, -0.19, 1.42), (-0.02, -0.27, 1.27), (0.20, -0.20, 1.40), (0.29, 0.0, 1.50), (0.20, 0.17, 1.40)], 0.075, team, 2)]])
    bark, dark = paint(0x7a4e32, kind="leather", grain=1.0), paint(0x4e3524, kind="leather", grain=1.0); rnd = random.Random(w + 3); roots = [tube([(0, 0, 0.98), (math.cos(q) * 0.07, math.sin(q) * 0.07, 1.05 + 0.03 * math.sin(3 * q)), (math.cos(q + 0.2) * 0.15, math.sin(q + 0.2) * 0.15, 1.09 + 0.08 * rnd.random()), (math.cos(q + 0.5) * 0.18, math.sin(q + 0.5) * 0.18, 1.18 + 0.10 * rnd.random())], [0.036, 0.028, 0.016, 0.003], dark, seg=9, n=5) for q in np.linspace(0, 6.283, 10)[:-1]] + [tube([(0, 0, 0.95), (0.01, 0, 1.12), (0, 0.01, 1.30)], [0.055, 0.034, 0.004], dark, seg=10)]
    crown = []; N_ = []
    for i in range(30):
        z = -0.58 - 0.022 * i; q = i * 2.4; l = 0.30 - 0.0085 * i; a, b = V((0, 0, z)), V((math.cos(q) * l, math.sin(q) * l, z - 0.09)); crown.append(tube([a, b], [0.009, 0.003], dark, seg=6, n=2)); N_ += [(a.lerp(b, k), (math.cos(q) * 0.8 + 0.5 * s * math.sin(q), math.sin(q) * 0.8 - 0.5 * s * math.cos(q), -0.45)) for k in (0.3, 0.5, 0.7, 0.9) for s in (-1, 1)]
    needles = locks(N_, hair_paint((0x3f6a30, 0x4c763c)[w % 2]), 0.095, 0.012, 0.05, w, 0.15, 60 if kit.fine else 16, 0.0016 if kit.fine else 0.0055, 0.2); pine = [tube([(0, 0, -1.26), (0.008, 0, -0.6), (-0.006, 0.006, 0.2), (0, 0, 0.98)], [0.010, 0.032, 0.046, 0.060], bark, seg=16, n=6), roots, crown, needles]
    f.on("handR", held(g, "R", R.flat(pine), 2.0, 1.48)); f.trail = blade_line(g, "R", 0.8, 1.30, 2.0, 1.48); f.thrusts = True; hair = (0xc8a05a, 0x9a4a26)[w % 2]
    h = giant_head(f, size=0.0170, hair=hair, **{**dict(jaw=0.90, chin=0.90, brow=0.6, eye=1.12, nose=(1.0, 1.2)[w % 2], hook=(0, 0.6)[w % 2], age=(0.35, 0.55)[w % 2], fair=0.85, her=1.0, lips=1.3, ear=1.0, neck=1.05, tuck=1.0, freckles=(0.2, 0.8)[w % 2], frown=0.7, blush=1.0, grime=0.25, fat=(0.3, 0.0)[w % 2], cheek=1.15), **(dict(jaw=0.83, chin=0.80, frown=0.15, age=(0.12, 0.35)[w % 2], cheek=1.02, fat=(0.40, 0.20)[w % 2], nose=(0.85, 1.0)[w % 2], neck=0.95) if kit.fine else {})}); h.brows(hair, 0.8); h.hair(hair, 4.5, count=30000, parted=0.4, lift=0.07, clump=0.6, sides=(0.9, -0.4))  # the second dict, on the card only: a man's jaw and scowl made the sisters brothers
    if w % 2: [h.plait(hair, [(x * 7.6, 1.0, -3.0), (x * 9.6, -2.0, -11.0), (x * 10.5, -8.5, -20), (x * 10.0, -13.0, -30)], 1.7, 2.6, i) for i, x in enumerate((-1, 1))]
    else: h.plait(hair, [(8.4 * math.sin(q), 1.2 - 8.8 * math.cos(q) * (0.92 if math.cos(q) > 0 else 1), 8.2 + 1.5 * math.cos(q)) for q in np.linspace(-3.1, 3.1, 16)], 1.6, 2.4)
    f.on("head", h.parts); f.head_ = h; guard = dict(STILL, hips=(2, 0, -16), handR=(-0.36, -0.12, 0.94), haftR=(0.60, -0.62, 0.50), two=(0.50, 0, 0), elbowR=(-1, 0.6, -0.4), elbowL=(0.7, 0.2, -1)); f = slow(f, guard, moves.thrust(guard, 0.9), dict(handR=(-0.36, -0.10, 0.94), haftR=(0.58, -0.58, 0.58), two=(0.50, 0, 0))); f.moves["die"] = moves.amend(moves.die(guard, way=0, armsR=(-0.78, 0.06, 1.10), haft=(-0.30, 0.03, 0.95)), {1: dict(haftR=(-0.66, 0.70, 0.25)), 2: dict(haftR=(-0.68, 0.70, 0.18)), 3: dict(haftR=(-0.58, 0.44, 0.60))}, 6); return f  # the crown in front of the skirt and then beside it, not through it


def boulder_(at, r, seed, mat):
    """A clod."""
    o = ball((0, 0, 0), (r, r * 0.8, r * 0.7), mat); return place(o, at, (seed * 37 % 360, seed * 53 % 360, seed * 71 % 360))


def boulder(at, r, seed): return stone_(at, r, seed, (0x8a8880, 0x9a9484, 0x7c7a74, 0x8e8272)[seed % 4])


def rock_throwers(v):
    """They keep the good round ones in an apron."""
    w = "abcd".index(v); hue = (0xb07c5c, 0xc49272)[w % 2]; f = tall(v, hue, (1.62, 1.56)[w % 2], gut=(0.6, 0.25)[w % 2], girth=0.98, arm=1.10, leg=0.95, grips=(4.2, 0.4), curl=((30, 32, 24), None), low=0.52); g = f.rig; team = paint(TEAM); vest = leather((0x5a4030, 0x6e5236)[w % 2]); breeches(f, paint((0x5c5648, 0x4a4c50)[w % 2]), 0.70, 1.0, w); tunic(f, paint((0xb8a47c, 0x9a8a70)[w % 2]), 0.72, 1.0, 5 + w, 1.0, rag=0.05); arms_in(f, paint((0xb8a47c, 0x9a8a70)[w % 2]), 0.27, 0.8, w); hairy(f, 0x3a2618)
    bib(f, team, 0.17, 1.33, 0.97, seed=w); o, tie = flap(g, "apron", (0, -0.285, 0.99), 0.27, 0.50, team, w, rag=0.02); f.by(tie, lay(o, f.skirt)); f.skin(["chest", "neck"], [over(f, tube([(x * 0.15, -0.25, 1.30), (x * 0.18, -0.16, 1.48), (x * 0.12, 0.05, 1.55), (0, 0.16, 1.50)], [(0.008, 0.026)] * 4, team, seg=8, side=(1, 0, 0)), 0.02) for x in (-1, 1)])
    pouch_ = [V((0.27 * math.sin(q), -0.29 - 0.17 * math.cos(q), 0.985 + 0.03 * abs(math.sin(q)))) for q in np.linspace(-1.5, 1.5, 21)]; sack = loft([[V((p.x * k, -0.27 + (p.y + 0.27) * k * (1.05 if k > 0.9 else 1), z)) for p in pouch_] + [V((p.x * k * 0.98, -0.262, z)) for p in pouch_[::-1]] for z, k in ((0.98, 0.98), (0.90, 1.06), (0.80, 1.0), (0.72, 0.62), (0.69, 0.10))], team); f.on("pelvis", sack, [boulder((x, y, z), r, i + w) for i, (x, y, z, r) in enumerate(((-0.12, -0.37, 1.00, 0.095), (0.09, -0.39, 1.01, 0.105), (0.0, -0.31, 1.06, 0.080), (0.19, -0.32, 0.98, 0.070), (-0.21, -0.31, 0.98, 0.065)))])
    g.bones["arrow"] = ("handR", g.bones["handR"][1], g.bones["handR"][2]); m = axes(g, "R") @ Matrix.Scale(HAND * 1.7, 4); at = m @ V(heads.haft_at(0.150 / (HAND * 1.7) - 0.6)); f.on("arrow", boulder(at, 0.150, 3 + w)); f.throws = True; [cuff(f, s, vest, (0.40, 0.90)) for s in "LR"]
    hair = (0x2e2018, 0x8a4a26)[w % 2]; h = giant_head(f, size=0.0168, hair=hair, jaw=(1.3, 1.1)[w % 2], nose=(1.9, 1.5)[w % 2], hook=(0.0, 0.9)[w % 2], fat=(0.6, 0)[w % 2], age=(0.6, 0.9)[w % 2], stubble=0.7, stubble_hex=hair, frown=0.6, ear=1.35); h.brows(hair, 1.5)
    h.beard(hair, 6.5, count=26000, only="lip", clump=0.8); [h.plait(hair, [(x * 1.8, -10.0, -5.6), (x * 5.0, -10.3, -7.2), (x * 7.6, -8.9, -12.0), (x * 7.8, -8.4, -18.0)], 1.5, 2.2, i) for i, x in enumerate((-1, 1))]
    if w % 2: h.hair(hair, 4.5, count=24000, lift=0.2, clump=0.7); h.add(tube([(8.4 * math.cos(q), 0.8 + 9.3 * math.sin(q), 5.4) for q in np.linspace(0, 6.283, 50)], [(1.5, 0.5)] * 50, team, seg=10, n=1, side=(0, 0, 1)))
    else: h.add(lathe([(0.1, 12.7), (5.0, 12.1), (8.6, 9.8), (9.8, 6.4), (10.0, 4.2), (9.5, 3.9)], team, 70, (0, 0.5, 0), wobble=lambda q, k: 1 - 0.10 * abs(math.cos(q)) + 0.015 * math.sin(7 * q + 5 * k)), ball((-1.5, 10.0, 4.0), (2.2, 1.8, 1.8), team), *[tube([(-1.5, 10.0, 4.0), (-3 + 4 * i, 12.5, -1), (-3.5 + 6 * i, 13.0, -7)], [(1.6, 0.4)] * 3, team, seg=8, side=(1, 0, 0)) for i in (0, 1)])
    f.on("head", h.parts); f.head_ = h; guard = dict(STILL, handR=(-0.54, -0.16, 1.62), haftR=(-0.1, -0.5, 0.85), elbowR=(-1, 0.2, -0.7), handL=(0.30, -0.44, 0.94), hips=(2, 0, -16), spine=(3, 4, -8), head=(-12, 0, 16)); return slow(f, guard, moves.throw(guard, 1.1), dict(handR=(-0.54, -0.12, 1.60), elbowR=(-1, 0.2, -0.7), handL=(0.34, -0.40, 0.94)))


def one_eye(v):
    """One eye, and nothing wrong with it. The bow was a ship's mast."""
    f = tall(v, 0xa8785a, 1.86, gut=0.2, girth=1.0, arm=1.05, leg=1.0, grips=(1.3, 2.0), low=0.60); g = f.rig; sail = paint(TEAM); hide = leather(0x4a2f1c); hairy(f, 0x3a2418); f.by(skirt_weights(g, 0.98, 0.60), striped(draped([(1.0, 0.296, 0.250, 0.02, 0.4), (0.90, 0.325, 0.285, 0.02, 1.0), (0.78, 0.350, 0.312, 0.02, 1.6), (0.60, 0.375, 0.335, 0.02, 2.2)], sail, 220, 6, 0.05, 10, 0.02, rag=0.05), 0.07)); rope(f, 1.0, 0.026, 3, 1.03)
    f.skin(["spine", "chest"], over(f, sash([(0.22, 0.20, 1.38), (0.30, 0.02, 1.53), (0.21, -0.20, 1.42), (0.06, -0.27, 1.26), (-0.12, -0.26, 1.12), (-0.28, -0.16, 1.02), (-0.30, 0.04, 1.0), (-0.2, 0.2, 1.05)], 0.055, hide, 3, 1), 0.02)); [cuff(f, s, (sail, hide)[s == "R"], (0.30, 0.92)) for s in "LR"]; [f.on(f"shin{s}", wraps(g, f"shin{s}", (0.116, 0.094), (0.30, 0.92), paint(0x9a8a68), 6, 0.024)) for s in "LR"]
    bow(f, 0.98, paint(0x9a7446, kind="leather", grain=0.8), 0xe8e0cc, 0.20, 0.10, 2.7, 1.62, 2.0, dart=0.98); wood = paint(0x80603a, kind="leather", grain=0.9); iron_ = iron(); a, b = V((0.13, 0.32, 1.00)), V((-0.17, 0.30, 1.46)); d = (b - a).normalized(); cask = lathe([(0.0, 0.0), (0.105, 0.0), (0.128, 0.12), (0.135, 0.26), (0.128, 0.40), (0.108, 0.52), (0.095, 0.52), (0.09, 0.40), (0.0, 0.38)], wood, 30, (0, 0, 0)); f.on("chest", aim(cask, a, d), [aim(tube([(r * math.cos(q), r * math.sin(q), z) for q in np.linspace(0, 6.283, 30)], [(0.016, 0.006)] * 30, iron_, seg=8, n=1, side=(0, 0, 1)), a, d) for z, r in ((0.08, 0.124), (0.18, 0.134), (0.34, 0.134), (0.45, 0.120))])
    for i in range(7): q = i * 0.9; f.on("chest", arrow(b + V((0.05 * math.cos(q), 0.05 * math.sin(q), 0)) - d * 0.32, d, 0.62, (0xe8e0cc, 0xc84a38)[i % 2], False))
    h = giant_head(f, size=0.0182, skin=0xa8785a, eye_at=(0.0, -6.1, 2.1), eye=2.25, lid=0.20, low=0.20, iris=0x7a5a2a, brow=0.8, jaw=1.3, chin=1.3, nose=2.3, snub=0.7, nose_long=0.1, age=0.5, frown=0.2, ear=1.5, grime=0.5, stubble=0.8, stubble_hex=0x2e2018, fat=0.5, scalp=0x2e2018, hairline=8.2)
    line = lambda x: 6.3 - 0.16 * x * x; h.grow(hair_paint(0x2e2018), 5200, 1.5, lambda p, n: np.clip((0.62 - np.abs(p[:, 2] - line(p[:, 0])) * (1 + 0.10 * np.abs(p[:, 0]))) * 3, 0, 1) * (np.abs(p[:, 0]) < 4.6) * (p[:, 1] < -3), lambda p: np.stack([np.sign(p[:, 0]) * 0.8, 0 * p[:, 0], 0.4 - 0.1 * np.abs(p[:, 0])], 1), lift=0.3, stiff=0.1, thick=0.032, seed=3); h.hair(0x2e2018, 9.0, count=26000, line=8.2, lift=0.12, clump=0.7, back=(0, 1, -0.2), sides=(1.0, -0.4)); h.beard(0x2e2018, 2.4, count=24000, clump=0.5); f.on("head", h.parts)
    guard = dict(STAND, hips=(2, 0, -24), spine=(3, 0, -4), head=(-12, 0, 26), footL=(0.05, -0.17, 0), footR=(-0.07, 0.17, 0), stepR=(0, 0, -28), kneeL=(0.4, -1, 0), kneeR=(-0.6, -1, 0), handL=(0.58, -0.40, 1.20), haftL=(0.10, 0.10, 1), elbowL=(1, 0.4, -0.5), handR=(-0.44, -0.26, 1.00), haftR=(0, -0.3, 1), elbowR=(-1, 0.6, -0.2), draw=(0, 0, 0)); f = slow(f, guard, moves.amend(moves.shoot(guard), {1: dict(handL=(0.60, -0.42, 1.34)), 4: dict(handR=(-0.16, -0.14, 1.48), elbowR=(-1, 0.4, -0.2)), 5: dict(handR=(-0.22, -0.18, 1.42), elbowR=(-1, 0.4, -0.5)), 7: dict(draw=(0, 0, 0))})); go = dict(march(guard, root=(0, 0, 0), handL=(0.62, -0.20, 1.02), haftL=(0.30, -0.30, 0.95), elbowL=(1, 0.6, -0.2), handR=(-0.44, -0.14, 0.98), haftR=(0, -0.3, 1)), draw=(0, 0, 0)); f.moves["walk"] = trudge(go, 0.38); return f


def hail(f, ice):
    """What the storm giant throws: hailstones that whirl round the fist, and a breath of frost between them. On the bone "arrow", as the light of moves.cast is."""
    g = f.rig; at = axes(g, "R") @ Matrix.Scale(HAND, 4) @ V(heads.haft_at(2.0)) + V(g.haft["R"][1]) * 0.09; g.bones["arrow"] = ("handR", g.bones["handR"][1], g.bones["handR"][2]); rnd = random.Random(8); snow = paint(0xe2eef6); mist = paint(0xbfe0f4, glow=0.7)
    def spot(i, k=1.0): q = i * 0.47; r = (0.12 + 0.0042 * i) * k; return at + V((math.cos(q) * r, 0.75 * math.sin(q) * r, 0.10 * math.sin(1.7 * q) + 0.0022 * (i - 30)))
    f.on("arrow", [boulder_(spot(i, rnd.uniform(0.85, 1.12)), 0.010 + 0.030 * rnd.random() ** 2.2, i, (ice, snow)[i % 2]) for i in range(74)], [tube([spot(a + j, 0.94) for j in np.linspace(0, 2.4, 8)], [0.0004 + 0.0055 * (j / 7) ** 1.5 for j in range(8)], mist, seg=6, n=2) for a in range(3, 70, 6)])


def storm_giant(v):
    """Blue lips and hail in the beard. When she sneezes, the harvest is over."""
    hue = 0x8c9cac; f = tall(v, hue, 2.0, gut=0.25, bust=1.05, girth=0.96, arm=0.92, leg=0.95, low=0.30, grips=(1.2, 1.0), curl=((14, 22, 20), (18, 26, 24))); g = f.rig; w = f.w; team = paint(TEAM); tunic(f, team, 0.48, 1.0, 4, 1.4, rag=0.10, flare=1.6, waves=0.032); f.by(f.follows, [tube([pin(f, x - 0.022, z, 0.003), pin(f, x, z + 0.006, 0.010), pin(f, x + 0.022, z + 0.010, 0.003)], [0.005] * 3, paint(0xc8ccd0), seg=6) for x in (-0.15, 0.13) for z in np.arange(1.04, 1.36, 0.042)]); f.skin(["pelvis", "spine"], *belt(0.99, 0.318, 0.272, leather(0x3a4048), 0.012, 0.085, False)); ice = paint(0x9cc0d8, kind="wet"); few = 1 if kit.fine else 3
    f.on("pelvis", [spike((0.33 * math.sin(q), 0.012 - 0.285 * math.cos(q), 0.955), (0.10 * math.sin(q), -0.10 * math.cos(q), -1), 0.09 + 0.075 * abs(math.sin(7.3 * q + 1)), 0.012 + 0.009 * abs(math.cos(4.1 * q)), ice) for q in np.linspace(-2.6, 2.6, 17)]); rnd = random.Random(4)
    puffs = [(0.36 * math.sin(q) * rnd.uniform(0.85, 1.08), 0.06 - 0.21 * math.cos(q), 1.50 - 0.05 * math.cos(q) + rnd.uniform(-0.03, 0.05), rnd.uniform(0.075, 0.125)) for q in np.linspace(0.9, 5.38, 16)] + [(rnd.uniform(-0.28, 0.28), 0.28 + rnd.uniform(0, 0.08), rnd.uniform(1.0, 1.45), rnd.uniform(0.09, 0.14)) for _ in range(12)]; cloud = clay.sculpt(lambda P: clay.pool(*[clay.egg(P, (x * 100, y * 100, z * 100), (r * 100,) * 3) for x, y, z, r in puffs], k=3.0), (-56, -24, 82), (56, 58, 172), 1.4 if kit.fine else 2.4, ("cloud2", tuple(puffs)))
    c = solid(cloud[0] * 0.01, cloud[1], paint(0x8e97a4)); f.skin(["chest", "spine"], c, *[fur(c, hair_paint(h), n // few, l, flow=(0.3, 0.6, 0.1), lift=0.8, curl=0.9, thick=0.0016 if kit.fine else 0.0052, clump=0.4, group=20, seed=i) for i, (h, n, l) in enumerate(((0xb8c0ca, 42000, 0.055), (0x6a7482, 16000, 0.06)))], whole=True); [cuff(f, s, paint(0x9aa8b4, metal=True), (0.42, 0.90), None, 0.004) for s in "LR"]
    hail(f, ice); h = giant_head(f, size=0.0176, hair=0xd8e0e6, skin=0x94a4b4, lip=0x2c4a86, lips=1.35, blush=0.25, jaw=1.12, chin=1.1, nose=1.6, hook=0.7, age=0.8, frown=1.4, brow=1.1, iris=0xd8f0ff, ear=1.0, neck=1.05, tuck=1.0, grime=0.0, fair=0.25, cheek=1.35, mouth=0.4); h.brows(0xe4eaee, 1.6)
    h.hair(0xdde4ea, 9.0, count=34000, lift=0.35, clump=0.75, back=(0.5, 1, 0.3), sides=(1.0, 0.1)); h.beard(0xd2dce4, 5.5, count=26000, clump=0.85, moustache=False, chin=1.9); h.add([ball((rnd.uniform(-4.5, 4.5), rnd.uniform(-11.6, -9.4), rnd.uniform(-17, -10.5)), rnd.uniform(0.35, 0.75), ice) for _ in range(22)], [spike((x, -10.4, -13.0 - 0.4 * abs(3 - abs(x))), (x * 0.03, -0.12, -1), rnd.uniform(4, 7.5), 0.55, ice) for x in (-3.4, -1.9, -0.5, 0.9, 2.3, 3.6)]); at = V(h.at); k = h.size
    f.on("head", h.parts); spots = [(at + V((x * k, y * k, z * k)), (0.55 + 0.05 * x, 1.0, 0.35 + 0.03 * z)) for x, y, z in [(6.8 * math.sin(q), 7.5 * math.cos(q) + 1.5, z) for z in (8, 4, 0, -4) for q in np.linspace(-1.3, 1.3, 6)]]; g.hang("blown", "head", tuple(at + V((0, 0.12, 0.05))), tuple(at + V((0.20, 0.55, 0.16))), 40, 5, 0.0); f.by(lambda P: (lambda s: {"head": 1 - s, "blown": s})(np.clip((P[:, 1] - at.y - 0.10) / 0.25, 0, 1)), locks(spots, hair_paint(0xdfe6ec), 0.42, 0.012, 0.18, 3, 0.10, 130 if kit.fine else 34, 0.0014 if kit.fine else 0.0052, 0.6, 0.10, 0.03))
    f.head_ = h; guard = dict(STILL, spine=(-1, 0, -6), handR=(-0.62, -0.38, 1.30), haftR=(0, -0.3, 1), elbowR=(-1, 0.4, -0.4), handL=(0.48, -0.40, 1.12), haftL=(0.4, -0.7, 0.6), elbowL=(1, 0.5, -0.4), draw=(0, 0, 0)); return slow(f, guard, moves.amend(moves.cast(guard), {2: dict(handL=(0.52, -0.62, 1.30), root=(-0.04, 0.12, -0.06), spine=(-10, 0, -34), footL=(0, -0.05, 0.10)), 3: dict(handR=(-0.52, 0.10, 1.80), handL=(0.50, -0.70, 1.42), root=(-0.03, 0.06, 0.0), spine=(-14, 0, -38), footL=(0, -0.24, 0.10)), 4: dict(root=(0, -0.26, -0.12), footL=(0, -0.40, 0), stepR=(24, 0, -16), handR=(0.08, -0.84, 1.74), handL=(0.70, 0.24, 1.10), spine=(6, 0, 26), head=(-10, 0, -8)), 5: dict(handR=(0.14, -0.88, 1.56), root=(0, -0.30, -0.16), footL=(0, -0.40, 0), stepR=(28, 0, -16), handL=(0.72, 0.30, 1.00), spine=(14, 0, 32), head=(-10, 0, -10))}), dict(handR=(-0.56, -0.26, 1.10), handL=(0.50, -0.30, 1.04)), stride=0.44)


def solo(turn_=16, high=3.35, look=2.9, **pose): return big(close=0.26, lens=68, look=(0.0, 0, look), **{"from": (0.0, -8.0, high)}, who=[("a", dict(dict(REST, hips=(4, 0, 8), head=(-10, -4, -14)), **pose), turn_, (0.05, 0, 0))])


def pair(high=2.5, a={}, b={}, gap=1.0, back=0.9): return big(lens=80, look=(0.0, 0, 2.2), **{"from": (0.0, -8.0, high)}, who=[("a", {**dict(head=(-10, -4, -10)), **a}, 16, (0.24, -0.3, 0)), ("b", {**dict(head=(-10, 4, 6)), **b}, -14, (-gap, back, 0.0))])


hill_giant.card = solo(); cliff_giant.card = solo(12); hill_sleeper.card = solo(14, handR=(-0.42, -0.38, 1.00), elbowR=(-1, 0.5, -0.2)); one_eye.card = solo(20, 3.0, 2.6, handL=(0.36, -0.50, 1.18), haftL=(0.18, 0.05, 1), elbowL=(1, 0.4, -0.5), handR=(-0.40, -0.32, 1.0), elbowR=(-1, 0.5, -0.2)); storm_giant.card = solo(18, 3.3, 2.8, handR=(-0.52, -0.46, 1.46), haftR=(0, -0.3, 1), draw=(0, 1, 0))
pine_pikes.card = big(lens=80, look=(0.0, 0, 2.2), **{"from": (0.0, -8.0, 2.5)}, who=[("a", dict(head=(-10, -4, -8), handR=(-0.34, -0.38, 1.02), haftR=(-0.52, 0.10, 0.84), two=(0, 0, 0), handL=(0.40, -0.34, 1.00), elbowL=(1, 0.5, -0.2)), 14, (-0.30, -0.3, 0)), ("b", dict(head=(-10, 4, -20), handR=(-0.30, -0.36, 0.98), haftR=(0.72, 0.10, 0.68), two=(0.34, 0, 0)), 4, (0.90, 0.7, 0.0))]); rock_throwers.card = pair(a=dict(handR=(-0.46, -0.42, 1.16), elbowR=(-1, 0.4, -0.4)), b=dict(handR=(-0.30, -0.46, 1.24), elbowR=(-0.3, 0.3, -1), handL=(0.34, 0.16, 0.98)), gap=1.1); young_giants.card = big(lens=80, look=(0.0, 0, 2.0), **{"from": (0.0, -8.0, 2.3)}, who=[("a", dict(head=(-10, -4, -10), handR=(-0.32, -0.46, 1.03), haftR=(-0.78, 0.10, 0.60), elbowR=(-0.8, 0.5, -0.8)), 16, (0.10, -0.3, 0)), ("b", dict(head=(-10, 4, 6), handR=(-0.40, -0.36, 1.10), haftR=(-0.10, 0.2, 1)), -10, (-1.00, 0.85, 0.05)), ("c", dict(head=(-10, 0, -14), handR=(0.10, -0.46, 1.06), haftR=(0.56, 0.05, 0.82), elbowR=(-1, 0.4, -0.2)), 0, (0.98, 0.75, 0))])
UNITS = (hill_giant, young_giants, cliff_giant, hill_sleeper, pine_pikes, rock_throwers, one_eye, storm_giant)
