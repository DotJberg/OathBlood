"""Things with wings: feathers laid in rows on the bones of an arm. A new bird is a set of joints, colours and a head."""
from outfit import *
from mounts import *
from rig import Bird, wings

EAGLE = dict(trunk=(0, 0.10, 0.98), neck=(0, -0.30, 1.10), neck2=(0, -0.42, 1.18), poll=(0, -0.52, 1.24), nose=(0, -0.80, 1.18), jaw=(0, -0.58, 1.18), tail=(0, 0.52, 0.96), tail2=(0, 1.0, 0.92), shoulder=(0.17, -0.16, 1.10), elbow=(0.60, -0.10, 1.12), wrist=(1.10, -0.34, 1.14), tip=(2.05, -0.02, 1.12), hip=(0.11, 0.22, 0.86), knee=(0.13, 0.12, 0.66), ankle=(0.13, 0.22, 0.44), toe=(0.13, 0.08, 0.38))


def feather(root, along, up, length, wide, mat, bend=0.10, point=0.0):
    """One vane with a shaft and a rounded tip, or with `point` 1 a pointed one. Returns points and faces, to be joined: see `plumage`."""
    a, d, u = np.array(root, float), np.array(along, float), np.array(up, float); d /= np.linalg.norm(d); w = np.cross(d, u); w /= np.linalg.norm(w); u = np.cross(w, d); T = np.array((0, 0.10, 0.35, 0.65, 0.86, 0.96, 1.0)); W = np.array((0.15, 0.55, 0.92, 1.0 - 0.10 * point, 0.80 - 0.30 * point, 0.45 - 0.25 * point, 0.06))
    return [a + d * length * t - u * bend * length * t * t + w * wide * s * k + u * 0.10 * wide * (1 - abs(s)) for t, k in zip(T, W) for s in (-1, 0, 1)]


VANE = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(6) for j in range(2)]


def plumage(rows, mat, rough=0.6, tips=None):
    """Joins feathers into one object; `tips` darkens or lightens the ends. Each row: feathers from `feather`, and their colour."""
    P, F, C = [], [], []
    for pts, hex in rows:
        n = len(P); c = linear(hex); e = linear(tips) if tips is not None else c * 0.55; shaft = lambda j: 0.72 if j == 1 else 1.08; P += pts; F += [tuple(n + i for i in q) for q in VANE]; C += [(c + (e - c) * max(0, t - 0.62) * 2.4) * shaft(j) for t in (0, 0.10, 0.35, 0.65, 0.86, 0.96, 1.0) for j in range(3)]
    return solid(np.array(P), F, mat, tint=np.clip(np.array(C), 0, 1))


def feathered_wings(f, hexes, long=0.95, band=None, tips=None, deep=1.0, broad=1.0, whole=False):
    """`broad`: how much wider each feather is than an eagle's. `whole`: more and pointed feathers on the hand, so that its end stays closed, and a row of the side's colour that tapers off at both ends. `deep`: how far the wing reaches back behind the arm. `hexes`: great feathers, second row, small coverts. `band`: a row of feathers and two rings take the side's colour."""
    B = f.rig.bones; rnd = random.Random(5); mat = paint(0xffffff, kind="feather", tint=True)
    for s, x in (("L", 1), ("R", -1)):
        a, b, c, d = (np.array(B[n + s][1]) for n in ("wa", "wb", "wc", "wc")); d = np.array(B[f"wc{s}"][2]); arm = [a, b, c, d]; at = lambda t: arm[int(min(t, 2.999))] * (1 - min(t, 2.999) % 1) + arm[int(min(t, 2.999)) + 1] * (min(t, 2.999) % 1); out = {f"w{k}{s}": [] for k in "abc"}; dyed = {k: [] for k in out}; own = lambda t: f"w{'abc'[int(min(t, 2.999))]}{s}"; up = np.array((0, 0, 1.0))
        for i, t in enumerate(np.concatenate((np.linspace(0.12, 1.98, 18), np.linspace(2.05, 2.98, 15))) if whole else [0.12 + 2.86 * i / 26 for i in range(27)]):  # primaries fan out from the hand, secondaries hang behind the forearm
            k = max(0, t - 2.0); d_ = np.array((x * (0.05 + 1.55 * k ** 1.3 + 0.10 * (t - 1)), 1.0 - 0.72 * k, 0)); wide = deep + (1 - deep) * min(1, k * 1.6); l = long * wide * (0.62 + 0.12 * t if t < 2 else 0.86 + 0.34 * math.sin(2.6 * k) - 0.16 * k); out[own(t)].append((feather(at(t) - (0, 0, 0.012 + 0.0008 * i), d_, up, l, broad * (0.062 + 0.012 * (t > 2)) * (0.6 + 0.4 * deep), None, 0.05 + 0.05 * k, whole * min(1, 2 * k)), hexes[0]))
        for row, (n, l, z, y) in enumerate(((25, 0.48, 0.010, 0.02), (24, 0.32, 0.026, 0.0), (23, 0.20, 0.052, -0.03), (22, 0.13, 0.060, -0.06))):
            for i in range(n):
                t = 0.05 + 2.75 * i / (n - 1); k = max(0, t - 2.0); d_ = np.array((x * (0.05 + 1.3 * k), 1.0 - 0.6 * k, -0.05)); hue = hexes[1] if row == 0 else hexes[2]; team = row == 1 and band is not None and 0.20 < t < 1.9  # the side's colour is one whole row: longer than its neighbours above, flat, so that it shows on top and not through the wing
                (dyed if team else out)[own(t)].append((feather(at(t) + (0, y, z + (0.012 + 0.030 * min(1, max(0, 2 * t - 1.4))) * team) + d_ * 0.26 * long * deep * team * (1 - 0.35 * k), d_, up, long * l * (0.92 if team else 1) * (deep + (1 - deep) * min(1, k * 1.6)) * (1 - 0.35 * k) * rnd.uniform(0.96, 1.04) * (0.40 + 0.70 * math.sin(math.pi * np.clip((t - 0.15) / 1.8, 0, 1)) if team and whole else 1), broad * (0.055 - 0.006 * row) * (0.6 + 0.4 * deep), None, 0.05 if team else 0.12), hue))
        for n, l, z, y in ((24, 0.34, 0.012, 0.0), (26, 0.17, 0.036, -0.045)):  # small feathers under the arm
            for i in range(n): t = 0.05 + 2.80 * i / (n - 1); k = max(0, t - 2.0); out[own(t)].append((feather(at(t) + (0, y, -z), np.array((x * (0.05 + 1.3 * k), 1.0 - 0.6 * k, 0.04)), -up, long * l * (1 - 0.35 * k) * rnd.uniform(0.92, 1.08), broad * 0.052 * (0.6 + 0.4 * deep), None, 0.12), hexes[1] if l > 0.2 else hexes[2]))
        line, thick = [V(a) - V((x * 0.10, 0, 0.0)), V(a), V(b), V(c), V(c).lerp(V(d), 0.55), V(d)], [(0.075, 0.085), (0.075, 0.080), (0.052, 0.050), (0.042, 0.038), (0.026, 0.020), (0.006, 0.005)]; curve = np.array(spline([tuple(p) + r for p, r in zip(line, thick)], 8)); on = lambda t: np.array([np.interp(t, np.concatenate((np.arange(-8, 16) / 8, 2 + np.arange(8) * 0.55 / 8, 2.55 + np.arange(9) * 0.45 / 8)), k) for k in curve.T])  # the arm is a smooth curve, so what lies on it follows the curve and not the bones
        for j, q in enumerate(np.radians((62, 34, 6, -22, -50, -78, -106, -134, -160))):  # small feathers like tiles round the front and the underside of the arm
            for i in range(46): t = 0.02 + 2.72 * (i + 0.5 * (j % 2)) / 46; k = on(t); r = k[3:].mean(); n = np.array((0, -math.cos(q), math.sin(q))); e_ = on(min(t + 0.05, 2.95))[:3] - k[:3]; d_ = e_ / np.linalg.norm(e_) * 0.75 + np.array((0, math.sin(q), math.cos(q))) * (1 if q > 0 else -1) * 0.65; out[own(t)].append((feather(k[:3] + n * r * 1.01, d_ + n * 0.10, n, broad * 0.085 * (0.55 + 5 * r), broad * 0.021 * (0.6 + 4 * r), None, 0.16), hexes[1 if (i * 7 + j * 3) % 5 == 0 else 2]))
        for bone, fs in out.items(): f.skin([f"wa{s}", f"wb{s}", f"wc{s}", "trunk"][:3], plumage(fs, mat, tips=tips), *([plumage(dyed[bone], band)] if dyed[bone] else []), sharp=9)
        f.skin(["trunk", f"wa{s}", f"wb{s}", f"wc{s}"], tube(line, thick, paint(hexes[2]), seg=18), sharp=8)
        if band is not None: p, q = V(b), V(c); f.on(f"wb{s}", tube([p.lerp(q, 0.62), p.lerp(q, 0.82)], [0.058, 0.055], band, seg=20), tube([p.lerp(q, 0.60), p.lerp(q, 0.63)], [0.063, 0.063], brass(), seg=20), tube([p.lerp(q, 0.81), p.lerp(q, 0.84)], [0.060, 0.060], brass(), seg=20))


def eagle_head(P):
    """Centimetres from the poll."""
    M = mirror(P); d = egg(M, (0, -6, 2), (8.0, 10.0, 8.6)); d = melt(d, limb(M, [(0, 2, 0), (0, 8, -7)], (8.5, 11)), 4); d = melt(d, limb(M, [(2.5, -13.5, 6.2), (6.4, -10, 6.4), (8.0, -4, 5.4)], (1.4, 1.7, 0.9)), 1.4); return carve(d, egg(M, (7.0, -11.0, 3.2), (2.2, 2.8, 2.2)), 0.8)


def eagle_beak(P, upper=True):
    M = mirror(P)
    if upper: d = limb(M, [(0, -12, 2.2), (0, -19, 2.6), (0, -25.5, -0.6), (0, -27.2, -6.5)], (4.6, 3.7, 2.5, 0.4), flat=((1, 0, 0), 0.74)); d = np.maximum(d, -(M[:, 2] + 1.6 + 0.10 * (M[:, 1] + 12)) * (M[:, 1] > -23.5) - 9 * (M[:, 1] <= -23.5)); return carve(d, egg(M, (2.7, -16.0, 3.4), (0.9, 1.3, 0.6)), 0.3)
    return limb(M, [(0, -10, -2.4), (0, -18, -2.9), (0, -22.5, -2.6)], (3.0, 2.0, 0.6), flat=((1, 0, 0), 0.8))


def bird_body(f, J, hexes, k=1.0, tail_=0.62, belly=None, neck=1.0, leg=1.0, box=((-32, -72, 48), (32, 66, 136))):
    """Breast, back and thighs in overlapping feathers, and a tail that fans."""
    j = {n: np.array(v) * 100 for n, v in J.items()}; t = j["trunk"]
    def shape(P): M = mirror(P); d = pool(egg(M, t + (0, -22, 0), (18 * k, 25, 19 * k), (12, 0, 0)), egg(M, t + (0, 12, -2), (15 * k, 30, 14 * k), (-4, 0, 0)), k=8); d = melt(d, limb(M, [t + (0, -30, 5), j["neck2"], j["poll"] + (0, 4, -2)], (14 * k, 10.5 * k * neck, 8.5 * k * neck)), 5); return melt(d, limb(M, [j["hip"] + (0, 0, 4), j["knee"] + (0, 1, 2), (j["knee"] * 0.6 + j["ankle"] * 0.4)], (10 * k * leg, 7.5 * k * leg, 3.6 * k * leg)), 4)
    V_, F_, _ = sculpt(shape, *box, 1.0 if kit.fine else 1.7, ("bird", k, neck, leg, sorted((n, tuple(v)) for n, v in J.items()))); core = solid(V_ * 0.01, F_, paint(hexes[2])); bones = ["trunk", "crest0", "crest1", "haunchL", "haunchR", "shankL", "shankR"]; f.skin(bones, core)
    P, N, F = V_ * 0.01, None, F_; from people import normals; N = normals(P, F); rnd = np.random.default_rng(3); mat = paint(0xffffff, kind="feather", tint=True); idx = rnd.permutation(len(P)); fs = []; taken = {}
    for i in idx:  # one feather to a cell, so that they lie like tiles
        p = P[i]; cell = tuple((p // (0.034 if kit.fine else 0.046)).astype(int))
        if cell in taken: continue
        taken[cell] = 1; n = N[i]; d = np.array((0.15 * p[0], 1.0, -0.10 - 0.9 * (p[2] < 0.84))); d = d - n * (d @ n) + n * 0.16; low = n[2] < -0.05 and belly is not None; fs.append((feather(p, d, n, rnd.uniform(0.085, 0.115) * (0.62 + 0.38 * (p[1] > -0.35)), 0.026, None, 0.15), belly if low else hexes[1 if rnd.random() < 0.35 else 2]))
    f.skin(bones, plumage(fs, mat)); a = J["tail"]; fan = []
    for i in range(11): u = (i - 5) / 5; fan.append((feather((a[0] + 0.05 * u, a[1] - 0.05, a[2] + 0.012 * (1 - abs(u)) - 0.002 * i), (0.42 * u, 1, -0.05), (0, 0, 1), tail_ * (1 - 0.12 * u * u), 0.055, None, 0.06), hexes[0]))
    f.on("fan", plumage(fan, mat, tips=hexes[3] if len(hexes) > 3 else None)); return core


def talons(f, hide, horn, size=1.0):
    B = f.rig.bones
    for s in "LR":
        k, a = V(B[f"shank{s}"][1]), V(B[f"talon{s}"][1]); f.on(f"shank{s}", tube([k.lerp(a, 0.45), a], [0.026 * size, 0.021 * size], hide, seg=14))
        for x, y in ((-0.75, -1), (0, -1.1), (0.75, -1), (0, 0.9)): d = V((x * 0.75, y, -0.30)).normalized(); p = a + d * 0.105 * size; f.on(f"talon{s}", tube([a, a + d * 0.055 * size + V((0, 0, 0.012)), p], [0.020 * size, 0.018 * size, 0.014 * size], hide, seg=12), tube([p, p + d * 0.045 * size + V((0, 0, -0.010)), p + d * 0.062 * size + V((0, 0, -0.055)) * size], [0.013 * size, 0.010 * size, 0.001], horn, seg=10, n=4))


def eagle_face(f, hood_, P0, s=0.0115):
    """Skull, beak, eyes and a ruffled nape on the bones muzzle and mouth of any beast."""
    skull = flesh(f, eagle_head, "eaglehead", ((-12, -20, -20), (12, 18, 14)), paint(hood_[0], kind="feather"), "muzzle", P0, s, h=0.5); N = np.array([v.normal[:] for v in skull.data.vertices]); Q = (np.array([v.co[:] for v in skull.data.vertices]) - np.array(P0)) / s; rnd = np.random.default_rng(6); fs, taken = [], set()
    for i in rnd.permutation(len(Q)):  # down over the skull, not on the eyes and the beak
        p, n = Q[i], N[i]; cell = tuple((p // (1.15 if kit.fine else 1.8)).astype(int))
        if cell in taken or p[1] < -15.2 or np.linalg.norm(p - (np.sign(p[0]) * 6.3, -11.0, 3.2)) < 2.7: continue
        taken.add(cell); d = np.array((0.10 * p[0] / 8, 1.0, -0.15 - 0.03 * (5 - p[2]))); d = d - n * (d @ n) + n * 0.12; fs.append((feather(np.array(P0) + p * s, d, n, (1.6 + 1.5 * np.clip((p[1] + 12) / 14, 0, 1)) * s, 0.75 * s, None, 0.12), hood_[1 if rnd.random() < 0.4 else 0]))
    f.on("muzzle", plumage(fs, paint(0xffffff, kind="feather", tint=True)))
    flesh(f, eagle_beak, "eaglebeak", ((-6, -30, -10), (6, -6, 9)), paint(0xffffff, kind="bone", tint=True, rough=0.3), "muzzle", P0, s, lambda Q: np.where(Q[:, 1:2] > -17, linear(0xd9a02c), linear(0x3a3026)), 0.3); flesh(f, lambda P: eagle_beak(P, False), "eaglejaw", ((-5, -25, -7), (5, -7, 1)), paint(0x4a3c2c, kind="bone", rough=0.3), "mouth", P0, s, h=0.3)
    for x_ in (-1, 1): f.on("muzzle", ball(P0 + V((x_ * 6.3, -11.0, 3.2)) * s, 1.83 * s, paint(0xe8a820, kind="wet")), ball(P0 + V((x_ * 7.6, -12.1, 3.3)) * s, 0.96 * s, paint(0x050403, kind="wet")))
    f.skin(["crest0", "crest1", "muzzle"], locks([(P0 + V((x, y, z)) * s * 0.87, (x * 0.06, 1.0, -0.25 + z * 0.02)) for z in (9, 5, 0, -5) for x in (-8, -5, -2, 2, 5, 8) for y in (0, 7)], hair_paint(hood_[1]), 8.0 * s, 1.2 * s, 0.5, 4, 0.05, 90 if kit.fine else 34, 0.0024 if kit.fine else 0.0068, 0.9, stray=0.06))


def eagle(f, hexes=(0x3a2616, 0x5a3c22, 0x74502e, 0xd8ccb0), hood_=(0xc89a5a, 0xe2c48a), k=1.0):
    J = f.rig.J; bird_body(f, J, hexes, k, belly=0x8a6236); feathered_wings(f, hexes, 1.05, band=paint(TEAM), tips=0x1c120a, deep=1.55); P0 = V(J["poll"]); yellow, horn = paint(0xd9a02c, kind="bone", rough=0.35), paint(0x2a231c, kind="bone", rough=0.3); talons(f, yellow, horn, 1.25); eagle_face(f, hood_, P0)
