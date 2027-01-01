"""Sporelings, the first eight: the newborn, a hat for a shield, balls of dust, brackets, long stems grown through spears, ink, green light, and pine needles."""
from mycel import *
import moves


def wood(hex=0x6a5238): return paint(hex, kind="leather", grain=0.9)
def moss(o, n=2600, long=0.012, seed=1, where=None): return fur(o, hair_paint(0x4c5c22, 0.9), n if kit.fine else n // 3, long, flow=(0, 0.1, 1), lift=0.7, thick=0.0010 if kit.fine else 0.0026, seed=seed, where=where, clump=0.5, group=16)


def leaf(at, along, long=0.10, hex=0x8a6a2a, wide=0.42):
    """One dry leaf, folded a little along its rib."""
    a, d = V(at), V(along).normalized(); s = d.cross(V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))).normalized(); n = s.cross(d); P = []; m = 9
    for i in range(m + 1): t = i / m; w = long * wide * math.sin(math.pi * min(1, t * 0.97 + 0.03)) ** 0.8; c = a + d * long * t + n * long * 0.16 * math.sin(2.4 * t); P += [c - s * w + n * w * 0.35, c, c + s * w + n * w * 0.35]
    o = mesh(P, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(m) for j in (0, 1)], paint(hex, kind="leather", rough=0.85)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.002; return o


def twig(length=0.62, fork=True, seed=0):
    """A stick with the bark on, broken to a point, one side shoot with its leaf still there."""
    m = wood(0x5a4430); L = length; b = 0.015 * (1 - 2 * (seed % 2)); return [tube([(0, 0, -0.12), (b, 0, 0.10), (-b, 0.01, L * 0.5), (b * 0.6, 0, L)], [0.015, 0.0145, 0.0125, 0.004], m, seg=10), *([tube([(-b, 0.01, L * 0.52), (-b * 3.4, 0, L * 0.66), (-b * 5.0, 0, L * 0.86)], [0.009, 0.007, 0.003], m, seg=8), leaf((-b * 4.0, 0, L * 0.72), (-b * 60, -0.4, 0.5), 0.12, 0x6a7a2a)] if fork else []), tube([(0, 0, L * 0.90), (b * 0.5, 0, L * 1.02)], [0.0075, 0.0015], paint(0xc8a878, kind="leather", grain=0.5), seg=8)]


def sprouts(v):
    """Knee-high, all born last Tuesday, already holding twigs."""
    w = "abcd".index(v); red, brown, cream, violet = (0x8c3426, 0xb0583a), (0x6a4426, 0x9a7044), (0xb89a62, 0xd8c08c), (0x5e4664, 0x8a6e88); f = shroom(v, 3, (0xa8906c, 0x9c9282, 0xa4866c, TAN)[w], (1.06, 0.92, 1.0, 1.1)[w], 0.95, seed=3, size=0.0180, spec={**FACES[3], **(dict(), dict(r=(5.9, 6.1), mouth=(0.8, -3.4, -0.1, 0.35), eye=(2.5, -5.1, 1.0, 1.05)), dict(lid=0.30, mouth=(1.5, -3.6, 0.35, 0.22), nose=((0, -6.9, -0.9), (1.15, 1.0, 0.9))), dict())[w]}); f.size = 0.60
    cup_(f, 0xb8a47c, w, 1.03); neck_cloth(f, w); crowned(f, cap(("dome", "cone", "dome", "bell")[w], (12.6, 12.0, 13.6, 10.6)[w], (9.4, 12.5, 7.4, 13.0)[w], (red, brown, cream, violet)[w], band=(0.55, 0.84), seed=w, warp=0.03, hang=0.02, gills=30, streaks=0.15), z=5.6, back=(12, 4, 16, 10)[w], roll=(-7, 6, 4, -4)[w])
    if w == 0: f.head_.add(o := place(leaf((0, 0, 0), (0.6, 0.2, 0.5), 9.0, 0x7a7a30), (2.0, -1.0, 14.0))); f.on("cap", o)
    f.on("handR", held(f.rig, "R", R.flat(twig(0.66, True, w)), 1.3, 0.9)); f.trail = blade_line(f.rig, "R", 0.30, 0.62)
    guard = dict(SOFT, handR=(-0.44, -0.34, 1.16), haftR=(-0.35, 0.25, 1), handL=(0.44, -0.24, 1.14), haftL=(0.6, -0.3, 0.8), spine=(8, 0, -8)); return grown(f, guard, moves.slash(guard, 1.05), stride=0.46, lift=0.28, sway=5, bounce=0.085, lean=12, puffs=0.7)


def root_club(length=0.74):
    """A root torn out with its knot; flints sit where stones had grown in."""
    m = wood(0x4e3a28); L = length; stone = paint(0x8f8c80, kind="stone"); return [tube([(0, 0, -0.14), (0.004, 0, 0.0), (-0.006, 0.004, 0.25), (0.010, 0, L * 0.70), (0.0, 0, L * 0.92)], [0.024, 0.019, 0.022, 0.036, 0.048], m, seg=14), ball((0.004, 0, L * 0.92), (0.066, 0.058, 0.072), m), [tube([(0.03 * math.cos(q), 0.03 * math.sin(q), L * (0.80 + 0.05 * (i % 3))), (0.085 * math.cos(q), 0.080 * math.sin(q), L * (0.84 + 0.06 * (i % 3))), (0.105 * math.cos(q + 0.5), 0.10 * math.sin(q + 0.5), L * (0.93 + 0.06 * (i % 3)))], [0.018, 0.011, 0.003], m, seg=8) for i, q in enumerate(np.linspace(0, 6.283, 7)[:-1])], [spike((0.052 * math.cos(q), 0.046 * math.sin(q), L * 0.93 + 0.018 * (-1) ** i), (math.cos(q), math.sin(q), 0.2), 0.062, 0.019, stone) for i, q in enumerate(np.linspace(0.4, 6.683, 6)[:-1])], tube([(0, 0, -0.06), (0, 0, 0.05)], [0.0235, 0.0225], leather(0x3a2a1e), seg=12)]


def cap_guard(v):
    """They take off the hat to fight and hold it in front of them. Red with white spots, and hard as oak."""
    w = "abcd".index(v); f = shroom(v, (0, 1, 2, 0)[w], (IVORY, CREAM, 0xc8b490, IVORY)[w], (1.12, 1.04, 1.20, 1.1)[w], 1.12, 1.04, seed=1, up=0.012); g = f.rig; f.size = 0.98; h = f.head_
    pale = paint(f.stem, kind="skin", grain=0.35, rough=0.6); n = len(h.parts); h.add(lathe([(6.4, 7.4), (6.7, 9.4), (6.1, 11.6), (4.2, 13.4), (1.8, 14.2), (0.0, 14.3)], pale, 60, (0, 0.5, 0), wobble=lambda q, k: 1 + 0.025 * math.sin(3 * q + w) + 0.012 * math.sin(11 * q)), [tube([(6.75 * math.cos(q) * 0.86, 0.5 + 6.6 * math.sin(q) * 0.86, 12.0 - 0.0), (6.2 * math.cos(q), 0.5 + 6.1 * math.sin(q), 11.0), (6.75 * math.cos(q), 0.5 + 6.5 * math.sin(q), 9.2)], [0.10, 0.17, 0.08], paint(0xa08a66, kind="skin"), seg=6, n=3) for q in np.linspace(0, 6.283, 31)[:-1]])  # where the hat sat, the threads that held it
    band = paint(TEAM); h.add([tube([(7.15 * math.cos(q), 0.35 + 7.0 * math.sin(q), 6.6 + 0.35 * i + 0.4 * math.sin(q * 2 + w)) for q in np.linspace(0, 6.283, 44)], [(0.95, 0.35)] * 44, band, seg=10, n=1, side=(0, 0, 1)) for i in (0, 1)], [tube([(1.0 * i, 7.2, 6.8), (2.0 * i + 1.0, 9.2, 4.0), (3.0 * i + 0.4, 9.6, 0.2 - 2 * i)], [(0.9, 0.3), (1.3, 0.3), (1.2, 0.2)], band, seg=8) for i in (0, 1)]); f.on("head", h.parts[n:])
    ring_(f, 0xd0c4a4, w); cup_(f, 0xc8b88e, w, 1.10); cloth_belt(f, w, 0.625, 0.176, 0.170)
    c = V(g.bones["shield"][1]) + V((0, -0.135, -0.01)); hat = cap("dome", 0.285, 0.165, (0x741e18, 0x923828), (0x8a7658, 0xd8ccae), None, (15, 0.040), 0xd8ccb0, w, 0.025, 0.012, gills=52, rough=0.85); hat.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, "X")); f.on("shield", hat, tube([c + V((0, 0.10, 0)), c + V((0, 0.0, 0))], [0.045, 0.070], pale, seg=18), [tube([c + V((x * 0.055, 0.015, 0.06)), c + V((x * 0.060, 0.085, 0.0)), c + V((x * 0.055, 0.015, -0.06))], [(0.014, 0.004)] * 3, leather(0x4a3626), seg=8) for x in (-1, 1)])
    f.on("handR", held(g, "R", R.flat(root_club()), 1.35, 0.95)); f.trail = blade_line(g, "R", 0.40, 0.74); f.blur = 0.28
    guard = dict(SOFT, root=(0, 0, -0.08), handL=(0.22, -0.42, 1.10), shield=(0.10, -1, 0.10), elbowL=(1, 0.3, -0.5), handR=(-0.50, -0.20, 1.20), haftR=(-0.42, 0.12, 1)); return grown(f, guard, moves.amend(moves.slash(guard), {3: dict(handL=(0.36, -0.26, 1.08), shield=(0.5, -0.85, 0.08)), 4: dict(handR=(-0.34, -0.52, 1.34), haftR=(-0.12, -1, 0.15), handL=(0.46, -0.10, 1.08), shield=(0.85, -0.5, 0.05)), 5: dict(handR=(-0.36, -0.50, 1.00), haftR=(-0.16, -0.9, -0.42), handL=(0.47, -0.06, 1.06), shield=(0.85, -0.5, 0.05)), 6: dict(handR=(-0.40, -0.42, 1.02), haftR=(-0.2, -0.95, 0.1), handL=(0.38, -0.22, 1.08), shield=(0.5, -0.85, 0.08))}), waddle(guard, handL=(0.24, -0.38, 1.08)), 0.32, 0.17, 3.0, 0.040, 9, first=1)


BALL = {**KNOB, "eye": (4.6, -13.2, 3.6, 1.25), "gaze": (0.24, -1, 0.05), "nose": ((0, -15.4, 0.8), (1.5, 1.2, 1.3)), "mouth": (3.4, -3.6, 0.7, 0.35), "cheek": (6.4, -12.6, -1.0, 2.8), "chin": 0.8, "r": (15.6, 15.4), "lid": 0.24, "brow": 0.7}
BALLS = (BALL, {**BALL, "mouth": (1.5, -4.0, -0.2, 0.95), "eye": (4.0, -13.4, 3.2, 1.45), "lid": 0.08, "brow": 0.3, "nose": ((0, -15.3, 0.4), (1.0, 0.9, 0.9))}, {**BALL, "mouth": (2.6, -4.6, -0.7, 0.28), "eye": (4.9, -13.0, 3.0, 1.05), "lid": 0.42, "brow": 1.2, "nose": ((0, -15.8, 0.2), (2.1, 1.7, 1.7)), "folds": 0.5}, BALL)


def ball_shape(P, f):
    a, b = f["r"]; r = np.linalg.norm(P / (1, 1, 0.97), axis=1); q = np.arctan2(P[:, 0], P[:, 1]); d = r - a + 0.55 * mottle(P, 15, f["seed"]) + 0.5 * np.clip(-(P[:, 2] + 8) / 7, 0, 1) * np.sin(11 * q); top = np.hypot(P[:, 0] - 1.0, P[:, 1] - 3.0); d = np.where(P[:, 2] > 0, d - 1.5 * np.exp(-((top - 2.0) / 0.9) ** 2) + 2.2 * np.exp(-(top / 1.35) ** 4), d)  # the hole on top it breathes through
    k = np.clip((P[:, 2] + 0.55 * P[:, 1] + 1.0) / 6, 0, 1) * np.clip((np.linalg.norm(mirror(P) - np.array(f["eye"][:3]), axis=1) - 2.4) / 2, 0, 1); cell = np.sin(P[:, 0] * 2.6 + np.sin(P[:, 1] * 1.3) * 1.2) * np.sin(P[:, 1] * 2.5 + np.sin(P[:, 2] * 1.1)) * np.sin(P[:, 2] * 2.6 + np.sin(P[:, 0] * 1.2)); d = d - 0.45 * k * np.clip(np.abs(cell) * 1.6 - 0.5, 0, 1); return features(d, P, f)


def ball_tint(P, f):
    C = face_tint(P, f); up = np.clip((P[:, 2] + 0.55 * P[:, 1] + 2) / 10, 0, 1); m = mottle(P, 5, 7); C = C + (linear(f["crust"]) - C) * (up * (0.45 + 0.35 * m))[:, None]; top = np.hypot(P[:, 0] - 1.0, P[:, 1] - 3.0); C = C + (linear(0x2a1c10) - C) * (np.exp(-(top / 1.7) ** 4) * (P[:, 2] > 5))[:, None]; low = np.clip(-(P[:, 2] + 9) / 6, 0, 1); return np.clip(C + (linear(0x6a5238) - C) * (0.6 * low)[:, None], 0, 1)


def puffballs(v):
    """Round, cheerful and full to the brim. Please do not poke them."""
    w = "abcd".index(v); J = dict(MUSH, shoulder=(0.215, -0.02, 0.760), elbow=(0.315, 0.0, 0.62), wrist=(0.375, -0.07, 0.48)); g = Soft(J, ball=(0, 0, 0.52)); f = Body(g); f.w, f.blood, f.stem = w, None, (0xaca698, 0xa3947c, 0xb0aaa2, GREY)[w]; f.size = 0.80; g.fat.update(pelvis=1.7, spine=1.7, chest=1.5); g.skirt_span = (0.60, 0.40)
    def limbs(P):
        M = mirror(P); at = lambda n: np.array(J[n]) * 100; an = at("ankle"); d = melt(limb(M, [(6, 2, 50), at("hip"), at("knee"), an + (0, 0, 2)], (7, 8.0, 6.6, 6.0)) - fibres(M, an * (1, 0, 1), at("hip") * (1, 0, 1), 10, 0.5, w), rooted(9.0 + 0 * P[:, 0], M, an), 3); return np.maximum(melt(d, limb(M, [at("shoulder") - (6, 0, 0), at("shoulder"), at("elbow"), at("wrist") + (0, 0, 0.6)], (6.8, 6.0, 4.0, 3.5)), 1), 0.15 - P[:, 2])
    V_, F_, _ = clay.sculpt(limbs, [-46, -20, -1], [46, 16, 84], 0.8 if kit.fine else 1.4, ("puffball limbs 2", SCULPT, w, sorted(J.items()))); f.skin(["pelvis", "chest"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")], solid(V_ * 0.01, F_, paint(0xffffff, kind="skin", tint=True, grain=0.12, rough=0.62), tint=tint_of(f.stem, w)(V_)))
    for s in "RL": f.on(f"hand{s}", hand(g, s, None, 1.3, (30, 26, 20), size=0.80, thick=1.25, long=0.74, spread=0.7, hex=f.stem))
    [bandaged(f, b, r, sp, 5, (w + i) % 4, i < 2) for i, (b, r, sp) in enumerate((("foreL", (0.043, 0.039), (0.45, 0.92)), ("foreR", (0.043, 0.039), (0.45, 0.92)), ("shinL", (0.070, 0.066), (0.30, 0.80)), ("shinR", (0.070, 0.066), (0.30, 0.80))))]
    f.on("ball", [leaf((0.215 * math.sin(q), -0.01 - 0.215 * math.cos(q), 0.60 - 0.02 * (i % 2)), (math.sin(q) * 0.45, -math.cos(q) * 0.45, -1), 0.13 + 0.03 * (i % 3), (0x6a4e22, 0x7a6a2a, 0x54602a, 0x5a3c20)[i % 4], 0.36) for i, q in enumerate(np.linspace(0, 6.283, 20)[:-1])])  # an apron of dead leaves under the sash
    s = {**BALLS[w], "stem": f.stem, "eye_at": BALLS[w]["eye"][:3], "cut": SCULPT, "seed": w, "crust": (0x9a7a4c, 0xb89c6a, 0x7a6248, 0x8a7a5e)[w], "blush": 0xa86a50}; h = Head(s, V((0, -0.01, 0.735)), 0.0168, ball_shape, ball_tint, ((-18.5, -19, -17), (18.5, 18.5, 19)), eyes=False, rough=0.10); ex, ey, ez, er = s["eye"]; h.add([eye_ball((x * ex, ey, ez), er, (x * 0.24, -1, 0.05), 0x1c120c, 0.80) for x in (-1, 1)]); f.head_ = h
    m = paint(TEAM); h.add([tube([V((14.5 * math.cos(q), 14.5 * math.sin(q), -7.0 - 1.5 * i + 0.5 * math.sin(2 * q + w))) for q in np.linspace(0, 6.283, 60)], [(1.25, 0.5)] * 60, m, seg=10, n=1, side=(0, 0, 1)) for i in (0, 1)], ball((-9.5, -11.4, -7.6), (1.9, 1.5, 1.8), m), [tube([(-9.5, -11.8, -8.0), (-10.4 - i, -13.0, -11.5), (-10.0 - 2.4 * i, -12.8, -15.5 - i)], [(1.0, 0.4), (1.5, 0.4), (1.5, 0.3)], m, seg=8) for i in (0, 1)]); f.on("ball", h.parts)
    guard = dict(SOFT, spine=(4, 0, -6), head=(0, 0, 0), handR=(-0.56, -0.30, 1.16), haftR=(-0.2, -0.3, 1), handL=(0.56, -0.30, 1.16), haftL=(0.2, -0.3, 1), elbowR=(-1, 0.3, -0.2), elbowL=(1, 0.3, -0.2)); grown(f, guard, moves.pounce(guard, 1.35), stride=0.40, lift=0.26, sway=7, bounce=0.11, lean=-6, puffs=1.7)
    def pressed(move, line): return lambda t: (lambda k: {**move(t), "swell": (1 + 0.55 * k, 1 + 0.55 * k, 1 - k)})(float(np.interp(t, *zip(*line))))
    M = f.moves; M["idle"] = pressed(M["idle"], [(0, 0.0), (0.25, -0.030), (0.5, 0.0), (0.75, 0.035), (1, 0.0)]); M["walk"] = pressed(M["walk"], [(0, 0.10), (0.13, -0.06), (0.26, -0.08), (0.5, 0.10), (0.63, -0.06), (0.76, -0.08), (1, 0.10)]); M["attack"] = pressed(M["attack"], [(0, 0), (0.12, 0.16), (0.30, -0.14), (0.40, -0.12), (0.50, 0.30), (0.62, 0.26), (0.76, -0.05), (1, 0)]); arms = lambda x, y, z: dict(handR=(-x, y, z), handL=(x, y, z)); bang = moves.amend(M["attack"], {1: arms(0.62, -0.10, 1.20), 2: arms(0.62, 0.16, 1.44), 3: arms(0.60, 0.10, 1.66), 4: dict(arms(0.54, -0.40, 1.30), hips=(2, 0, 6), spine=(0, 0, 8)), 5: dict(arms(0.52, -0.40, 1.24), hips=(4, 0, 6), spine=(4, 0, 8)), 6: arms(0.58, -0.32, 1.18)})  # draws a breath with its arms wide, then claps them to its sides
    M["attack"] = lambda t: {**bang(t), "puff": (float(np.interp(t, (0.44, 0.50, 0.625, 0.78, 0.79), (0, 2.0, 2.6, 3.0, 0))), float(np.interp(t, (0.44, 0.50, 0.625, 0.78), (0.70, 1.15, 1.36, 1.55))), 0)}; fall = M["die"]; M["die"] = mixed(fall, (0.40, 0.58, 2, 3), hips=(-12, 6, 0), spine=(6, 0, 0), root=(0, 0.20, -0.60), handR=(-0.52, -0.20, 0.74), handL=(0.52, -0.20, 0.74), footL=(0.12, -0.80, 0), footR=(-0.12, -0.66, 0)); M["hit"] = pressed(M["hit"], [(0, 0.22), (0.33, 0.16), (0.66, -0.06), (1, 0)]); M["die"] = pressed(M["die"], [(0, 0.10), (0.2, 0.04), (0.32, 0.12), (0.42, 0.40), (0.8, 0.66), (1, 0.70)]); return f


def shelf(w, h, hexes, seed=0, back=0.22, band=None, **k):
    """A bracket: it grows only forward, in rings, one for each year."""
    return cap("shelf", w, h, hexes, (0xb8a27c, 0xd8c8a4), band, seed=seed, warp=0.10, hang=0.07, zones=0.22, gills=0, flat=back, edge=0xd8c49a, rough=0.6, **k)


def bark_plate(f, bones, rows, seed=0): return f.skin(bones, garment(rows, paint(0x8a8272, kind="leather", grain=0.9), seed=seed, fold=0.02, count=5, thick=0.016, rag=0.05))


def cord_(z, r=0.027): return [tube([(r * math.cos(q), r * math.sin(q), z + 0.014 * i + 0.002 * q) for q in np.linspace(0, 6.283, 18)], [0.0075] * 18, twine(), seg=6, n=1) for i in range(4)]


def beam_maul(length=0.86):
    """A beam end, still in its iron bands."""
    m = wood(0x5c4a36); L = length; return [tube([(0, 0, -0.20), (0, 0, L * 0.72)], [0.020, 0.024], wood(0x6e563a), seg=12), box((0.150, 0.30, 0.145), (0, 0, L * 0.82), m, 0.012), [box((0.158, 0.026, 0.153), (0, y, L * 0.82), rusty(), 0.004) for y in (-0.115, 0.115)], [ball((x * 0.080, y, L * 0.82 + z), 0.010, rusty()) for x in (-1, 1) for y in (-0.115, 0.115) for z in (-0.045, 0.045)], [box((0.020, 0.030, 0.050), (0, 0, L * 0.82 + 0.085), wood(0x8a7250), 0.004)], cord_(L * 0.68)]


def bark_shelves(v):
    """Bracket fungi who used to hold up a dead beech. Now they hold up the line."""
    w = "abcd".index(v); hue_ = ((0x4e2e1c, 0xa86a34), (0x5a4a3c, 0x9a8a6c), (0x6a2c1a, 0xb8602c), (0x4e2e1c, 0xa86a34))[w]; f = shroom(v, (2, 0, 1, 2)[w], (0x86705a, 0x7c7262, 0x8e7a62, TAN)[w], 1.28, 1.25, 1.22, seed=5, grips=(1.45, 1.45), hands_=1.05, up=0.006, blush=0x8a5a40); g = f.rig; f.size = 1.10; h = f.head_
    put = lambda o, bone, at, turn_=(0, 0, 0): f.on(bone, place(o, at, turn_)); a = lambda n: joint(f, n)
    bark_plate(f, TORSO, [(0.52, 0.205, 0.200, 0.018, 0.5, 0.35), (0.64, 0.205, 0.205, 0.016, 0.6, 0.30), (0.78, 0.182, 0.176, 0.010, 0.6, 0.40), (0.885, 0.160, 0.148, 0.004, 0.8, 0.62)], w)
    crowned(f, shelf(17.5, 6.4, hue_, w, 0.60), z=5.8, back=8, y=0.0, loose=None); n = len(h.parts); h.add(place(shelf(12.5, 5.4, hue_, w + 7, 0.75), (2.0, 1.5, 8.8), (-10, 8, 35))); f.on("head", h.parts[n:])
    for s, x in (("L", 1), ("R", -1)):
        for i, (r, dz, out) in enumerate(((0.235, 0.040, -0.01), (0.175, -0.050, 0.030))): put(shelf(r, 0.090, hue_, w * 5 + i + (x > 0) * 2, 0.55, (0.50, 0.74) if i == 0 else None), "chest", tuple(a(f"arm{s}") + V((x * out, 0.0, dz + 0.045))), (0, x * 8, x * 82))
        el, wr = a(f"fore{s}"), a(f"hand{s}"); [put(shelf(0.115 - 0.020 * i, 0.046, hue_, w + 11 + i, 0.4), f"fore{s}", tuple(el.lerp(wr, 0.25 + 0.36 * i) + V((x * 0.018, 0.012, 0))), (0, x * 36, x * 95)) for i in (0, 1)]
    put(shelf(0.170, 0.06, hue_, w + 21, 0.4), "chest", (0.05, 0.120, 0.80), (0, 0, 190)); put(shelf(0.14, 0.055, hue_, w + 22, 0.4), "chest", (-0.06, 0.140, 0.69), (0, 0, 170)); cloth_belt(f, w, 0.60, 0.214, 0.212, 0.036)
    f.on("handR", held(g, "R", R.flat(beam_maul()), 1.45, 1.0)); f.trail = blade_line(g, "R", 0.55, 0.90); f.blur = 0.3; guard = dict(SOFT, two=(0.26, 0, 0), handR=(-0.26, -0.40, 1.08), haftR=(-0.52, 0.22, 0.85), handL=(0.10, -0.42, 1.22), footL=(0.05, -0.16, 0), footR=(-0.09, 0.14, 0), spine=(8, 0, -10)); return grown(f, guard, moves.cleave(guard), stride=0.27, lift=0.12, sway=3.6, bounce=0.030, lean=9, heavy=1.0, first=2)


TALL = dict(hip=(0.066, 0.02, 0.74), spine=(0, 0.02, 0.83), chest=(0, 0.01, 1.02), neck=(0, 0.0, 1.31), head=(0, -0.005, 1.38), shoulder=(0.105, 0.0, 1.235), elbow=(0.235, 0.03, 0.99), wrist=(0.330, -0.05, 0.755), knee=(0.086, -0.05, 0.42), ankle=(0.092, 0.04, 0.10), toe=(0.108, -0.12, 0.030))


def reed_body(P, J, seed):
    """Long and thin, a little crooked."""
    at = lambda n: np.array(J[n]) * 100; M = mirror(P); lean = 1.4 * math.sin(seed * 2.1 + 1); d = limb(P, [(0, 1.8, 71), (lean * 0.4, 2.0, 84), (lean, 1.0, 104), (lean * 0.3, 0, 124), (0, 0, 140)], (10.6, 10.4, 8.8, 7.4, 6.4)); q = np.arctan2(P[:, 0], -P[:, 1]); d = d + 0.20 * np.sin(15 * q + np.sin(P[:, 2] * 0.08 + seed)) - 0.35 * mottle(P, 20, seed)
    hip, knee, an, sh, el, wr = (at(n) for n in ("hip", "knee", "ankle", "shoulder", "elbow", "wrist")); d = melt(d, limb(M, [hip + (0, 0, 2), knee, an + (0, 0, 2)], (7.2, 5.5, 5.0)) - fibres(M, an * (1, 0, 1), hip * (1, 0, 1), 8, 0.45, seed), 4); d = melt(d, egg(M, knee, (5.7, 5.7, 5.0)), 2); d = rooted(d, M, an, 0.85); d = melt(d, limb(M, [sh - (4, 0, -1), sh, el, wr + (0, 0, 0.6)], (4.8, 4.3, 3.4, 3.0)) - fibres(M, el, wr, 6, 0.35, seed) * (M[:, 2] < el[2]), 3); return np.maximum(d, 0.15 - P[:, 2])


def stalk_pikes(v):
    """Thin, pale and very tall. They grew through the spears one wet night and kept them."""
    w = "abcd".index(v); stem = (0xd0c8b4, 0xbcb8a8, 0xd4c6a6, 0xc4c0b2)[w]; g = Soft(TALL); f = Body(g); f.w, f.stem, f.blood = w, stem, None; f.size = 0.90; g.skirt_span = (0.86, 0.60); g.build = (1, 1, 0); V_, F_, _ = clay.sculpt(lambda P: reed_body(P, TALL, w), [-40, -20, -1], [40, 20, 152], 0.7 if kit.fine else 1.3, ("reed", SCULPT, w, sorted(TALL.items()))); f.pelt = f.skin(BONES, solid(V_ * 0.01, F_, paint(0xffffff, kind="skin", tint=True, grain=0.12, rough=0.62), tint=tint_of(stem, w)(V_)))
    for s in "RL": f.on(f"hand{s}", hand(g, s, None, 1.2, size=0.82, thick=0.95, long=1.05, hex=stem))
    spec = {**({**FACES[1], "eye": (2.35, -5.35, 1.7, 1.05), "lid": 0.24, "brow": 1.3, "mouth": (2.2, -5.2, -0.8, 0.32), "nose": ((0, -6.8, -2.4), (0.95, 1.3, 2.6))}, {**FACES[1], "nose": ((0, -7.4, -1.0), (1.0, 1.5, 0.9)), "eye": (2.35, -5.35, 1.7, 1.15), "lid": 0.08, "brow": 0.9, "mouth": (1.1, -4.8, -0.2, 0.75)}, {**FACES[2], "r": (5.9, 6.1), "eye": (2.35, -5.25, 1.5, 0.98), "cheek": (2.9, -4.4, -3.0, 1.8), "lid": 0.30, "mouth": (2.1, -4.9, 0.8, 0.34)}, FACES[1])[w], "stem": stem}; h = head_(f, spec, joint(f, "head") + V((0, -0.004, 0.085)), 0.0134); f.on("head", h.parts)
    hue_ = ((0x5a4a5e, 0x9a8a94), (0x6a5a44, 0xa8987c), (0x7a4038, 0xb08070), (0x5a4a5e, 0x9a8a94))[w]; crowned(f, cap("cone", (12.6, 10.8, 14.2, 12)[w], (11.0, 14.5, 9.0, 12)[w], hue_, (0x7a6a58, 0xc8bca4), (0.60, 0.80), seed=w + 20, warp=0.06, hang=0.05, streaks=0.34, gills=34, split=2), z=6.2, back=(9, 5, 13, 8)[w], roll=(5, -8, 4, 0)[w])
    f.skin(["chest", "neck"], torn([(1.292, 0.062, 0.062, -0.002, 0.1), (1.275, 0.080, 0.078, -0.002, 0.4), (1.235, 0.104, 0.100, -0.002, 1.4)], 0xb8ac90, w, 0.02, 0.06, 7)); cloth_belt(f, w, 0.835, 0.113, 0.112, 0.034); f.skin(["chest", "spine"], sash([V((-0.085, -0.030, 1.265)), V((-0.02, -0.102, 1.16)), V((0.052, -0.114, 1.02)), V((0.110, -0.056, 0.87))], 0.034, paint(TEAM), w), sash([V((-0.085, -0.030, 1.265)), V((-0.04, 0.097, 1.16)), V((0.052, 0.124, 1.02)), V((0.110, 0.056, 0.87)), V((0.110, -0.056, 0.87))], 0.034, paint(TEAM), w + 1))
    pole = spear(2.55, None, wood(0x5a4632), 0.24, 0.036, 0.33); grown_ = [[ball((0.004 * math.cos(3 * i), 0.004 * math.sin(3 * i), z), (0.030 + 0.006 * (i % 2), 0.028, 0.024), paint(stem, kind="skin", grain=0.4)) for i, z in enumerate((-0.42, 0.40, 0.98))], [tube([(0, 0, z), (0.05 * math.cos(q), 0.05 * math.sin(q), z + 0.035), (0.065 * math.cos(q), 0.065 * math.sin(q), z + 0.080)], [0.010, 0.008, 0.007], paint(stem, kind="skin"), seg=8) for z, q in ((0.98, 0.6), (0.98, 2.8), (0.40, 4.6), (0.40, 1.4))], [place(cap("cone", 0.034, 0.030, hue_, (0x7a6a58, 0xc8bca4), seed=i, gills=0), (0.066 * math.cos(q), 0.066 * math.sin(q), z + 0.078)) for i, (z, q) in enumerate(((0.98, 0.6), (0.98, 2.8), (0.40, 4.6), (0.40, 1.4)))]]
    f.on("handR", held(g, "R", R.flat([pole, grown_]), 1.2, 0.92)); f.trail = blade_line(g, "R", 1.35, 1.72); f.thrusts = 0.08
    guard = dict(SOFT, root=(0, 0, -0.06), spine=(6, 0, -10), handR=(-0.30, -0.36, 1.04), haftR=(-0.10, 0.20, 1), two=(0.36, 0, 0), handL=(0.04, -0.42, 1.24), footL=(0.03, -0.20, 0), footR=(-0.05, 0.18, 0)); f.blur = 0.7; down_ = lambda x, y, z: dict(elbowR=(x, y, z)); stab = moves.amend(moves.thrust(guard, 1.25), {1: dict(handR=(-0.36, -0.22, 1.10), **down_(-1, 0.4, -0.6)), 2: dict(handR=(-0.34, 0.12, 1.14), spine=(2, -2, -30), **down_(-0.5, 1, -0.1)), 3: dict(handR=(-0.30, -0.12, 1.20), **down_(-0.6, 0.9, -0.5)), 4: dict(handR=(-0.10, -0.74, 1.30), spine=(20, 2, 26), **down_(-0.6, 0.3, -1)), 5: dict(handR=(-0.08, -0.78, 1.26), spine=(24, 2, 30), **down_(-0.6, 0.3, -1)), 6: dict(handR=(-0.24, -0.40, 1.16), **down_(-0.7, 0.4, -0.8))})
    f = grown(f, guard, stab, waddle(guard, haftR=(-0.06, 0.16, 1)), 0.30, 0.15, 2.2, 0.030, 7, thick=0.17)
    if w % 3 == 0: f.moves["die"] = mixed(f.moves["die"], (0.42, 0.75, 2, 3), haftR=(0.10, -0.30, 0.95))
    else: f.moves["die"] = mixed(f.moves["die"], (0.02, 0.18, 0.24, 0.52), spine=(30, 8, 14), head=(26, 14, 0), root=(0.02, 0.05, -0.30), handL=(0.30, -0.30, 0.80))  # the knees go first, the rest folds after them
    return steady(f)


def inkcaps(v):
    """They drip black. A blowpipe turns that from a bad habit into a career."""
    w = "abcd".index(v); f = shroom(v, (1, 2, 3, 0)[w], (0xb0a7a8, 0xa39a9a, 0xb4aaa4, GREY)[w], (0.92, 1.0, 0.88, 0.95)[w], 0.92, 0.95, seed=7, grips=(1.2, 1.2), blush=0x7a5a58, up=0.008); g = f.rig; f.size = 0.98; high, wide = (23.0, 20.0, 25.0, 22)[w], (10.6, 11.8, 9.8, 10.6)[w]
    lid_ = cap("bell", wide, high, (0xc4b89c, 0x4a4240), (0x14100f, 0x3a302e), None, (13, 1.0), 0x8a7458, w + 30, 0.04, 0.03, gills=52, streaks=0.42, split=3, edge=0x0e0b0b); crowned(f, lid_, drops(wide * 1.03, -high * 0.10, count=12, seed=w), z=5.8, back=(9, 6, 12, 8)[w], roll=(-6, 6, 3, 0)[w])
    ring_(f, 0xb8ae96, w, wide=0.168, drop=0.05); cloth_belt(f, w, 0.61, 0.152, 0.152); f.skin(["chest", "spine"], sash([V((0.115, -0.050, 0.91)), V((0.03, -0.135, 0.82)), V((-0.07, -0.150, 0.72)), V((-0.146, -0.07, 0.62))], 0.036, paint(TEAM), w), sash([V((0.115, -0.050, 0.91)), V((0.06, 0.120, 0.82)), V((-0.06, 0.165, 0.72)), V((-0.150, 0.07, 0.62)), V((-0.146, -0.07, 0.62))], 0.036, paint(TEAM), w + 1))
    ink = paint(0x14100f, kind="wet"); c = V((0.168, -0.07, 0.55)); f.on("pelvis", lathe([(0.0, -0.062), (0.040, -0.058), (0.050, -0.010), (0.040, 0.022), (0.026, 0.034), (0.034, 0.048), (0.028, 0.048), (0.020, 0.030)], paint(0x9a7a5a, kind="stone"), 26, tuple(c)), ball(c + V((0, 0, 0.038)), (0.022, 0.022, 0.006), ink), tube([c + V((0.026, -0.02, 0.04)), c + V((0.046, -0.02, 0.0)), c + V((0.044, -0.022, -0.05))], [0.006, 0.008, 0.006], ink, seg=8)); f.on("chest", [ball((x, -0.128 - 0.02 * (z < 0.75), z), (0.016 * s, 0.006, 0.026 * s), ink) for x, z, s in ((-0.05, 0.84, 0.8), (0.06, 0.70, 1.1), (0.01, 0.76, 0.6))])
    f.on("handR", held(g, "R", R.flat(pipe_(1.05, paint(0x7a6a40, kind="leather", grain=0.7))), 1.2, 0.95)); guard = dict(SOFT, draw=(0, 0, 0), spine=(8, 0, -8), handR=(-0.32, -0.36, 1.10), haftR=(0.45, -0.7, 0.35), handL=(0.16, -0.46, 1.12), haftL=(0.45, -0.7, 0.35)); shot = puffing(f, guard, 1.05, 0.95, 0.06); f.on("arrow", held(g, "R", [cloud([((0.010 * i * math.sin(2.4 * i), 0.010 * i * math.cos(2.4 * i), 1.02 + 0.055 * i), 0.034 + 0.011 * i) for i in range(7)], dust_(0x2a2228, 0.75), 1.6, 0.12)], 1.2, 0.95)); return steady(grown(f, guard, moves.amend(steps(shot), {i: dict(handR=(x, -0.34, z), handL=(x + 0.11, -0.52, z + 0.03), haftR=(0.03, -1, a), haftL=(0.03, -1, a)) for i, x, z, a in ((2, 0.07, 1.67, 0.15), (3, 0.07, 1.68, 0.15), (4, 0.0, 1.83, 0.42), (5, 0.0, 1.86, 0.42))}), waddle(guard, handR=(-0.36, -0.26, 1.06), haftR=(0.30, -0.60, 0.70)), 0.34, 0.18, 3.0, 0.045, 8, first=1))


def lit(o, hex=0x8ae858, glow=2.4): o.data.materials.clear(); o.data.materials.append(paint(hex, glow=glow)); return o


def lantern_staff(length=1.45, w=0):
    """A crooked root; at its top a handful of small caps that shine."""
    m = wood(0x3e3226); L = length; pale = paint(0xa8d890, glow=0.55); S = ((0.0, 0.02, 0.30, 0.060), (0.07, 0.0, 0.20, 0.048), (-0.065, 0.03, 0.18, 0.050), (0.02, -0.07, 0.13, 0.042), (-0.02, 0.075, 0.10, 0.036)); o = [tube([(0, 0, -0.62), (0.015, 0, -0.2), (-0.012, 0, 0.2), (0.02, 0.01, 0.55), (0, 0, L - 0.70)], [0.016, 0.021, 0.022, 0.024, 0.038], m, seg=12), [tube([(0.0, 0, L - 0.78), (0.055 * math.cos(q), 0.055 * math.sin(q), L - 0.68), (0.045 * math.cos(q + 0.6), 0.045 * math.sin(q + 0.6), L - 0.58)], [0.016, 0.011, 0.004], m, seg=8) for q in np.linspace(0, 6.283, 6)[:-1]]]
    for i, (x, y, z, r) in enumerate(S): c = V((x, y, L - 0.72 + z)); o += [tube([(x * 0.2, y * 0.2, L - 0.72), (x * 0.8, y * 0.8, L - 0.72 + z * 0.5), c + V((0, 0, r * 0.2))], [0.011, 0.009, 0.010], pale, seg=8), place(cap("dome", r, r * 0.80, (0x4a7a3a, 0x9ac86a), (0x5aa03a, 0xd0ff9a), seed=i + w, gills=16), tuple(c)), lathe([(0.0, r * 0.12), (r * 0.80, 0.0), (r * 0.86, -r * 0.09), (0.0, -r * 0.04)], paint(0x9aff62, glow=3.0), 24, tuple(c))]
    return o


def glowcaps(v):
    """Green lanterns of the deep wood. What they shine on grows, for better or worse."""
    w = "abcd".index(v); f = shroom(v, (2, 3, 1, 0)[w], (0x9aa88a, 0xa8b096, 0x8c9a86, 0x9aa88a)[w], (1.04, 0.94, 0.90, 1)[w], 0.95, seed=11, blush=0x5a7a4a, up=0.004); g = f.rig; f.size = 1.02; wd, hi = (17.0, 15.0, 16.0, 17)[w], (11.5, 10.5, 12.5, 9)[w]
    o = cap(("funnel", "parasol", "dome", "parasol")[w], wd, hi, (0x26382c, 0x4a6e42), (0x3a7a2c, 0xc0ff8a), (0.56, 0.74), seed=w + 40, warp=(0.10, 0.06, 0.06, 0.06)[w], hang=(0.07, 0.035, 0.035, 0.035)[w], gills=40, streaks=(0.45, 0.18, 0.18, 0.18)[w], edge=0xa8e070); glow = lathe([(5.8, hi * 0.16), (wd * 0.55, hi * 0.02 + 0.2), (wd * 0.90, -hi * 0.11)] if w != 0 else [(wd * 0.36, -0.2), (wd * 0.52, hi * 0.20), (wd * 0.78, hi * 0.60), (wd * 0.95, hi * 0.86)], paint(0x86ea52, glow=1.3), 90, wobble=lambda q, k: 1 + 0.02 * math.sin(40 * q)); crowned(f, o, glow, z=5.6, back=(6, 13, 10, 10)[w], roll=(3, -5, 5, 0)[w])
    ring_(f, 0x8a9a78, w, wide=0.180); robe = garment([(0.885, 0.140, 0.134, 0.0, 0.3), (0.80, 0.168, 0.166, 0.004, 0.9), (0.68, 0.200, 0.198, 0.010, 1.5), (0.62, 0.212, 0.210, 0.012, 2.0)], paint(TEAM), seed=w, fold=0.05, count=8, rag=0.05); f.skin(TORSO, robe); cup_(f, 0x7c8a66, w, 1.06)
    f.on("handR", held(g, "R", R.flat(lantern_staff(1.45, w)), 1.25, 1.0)); g.bones["arrow"] = ("handR", g.bones["handR"][1], g.bones["handR"][2]); f.on("arrow", held(g, "R", [cloud([((0.05 * math.sin(2.4 * i), 0.05 * math.cos(2.4 * i), 0.90 + 0.045 * i), 0.050 + 0.014 * (i % 3)) for i in range(8)], kit.burning(0xa8ff70, 2.4), 1.4), [ball((0.17 * math.sin(2.4 * i), 0.17 * math.cos(2.4 * i), 0.82 + 0.045 * i), 0.011, paint(0xd0ffa0, glow=4.0)) for i in range(12)]], 1.25, 1.0))
    guard = dict(SOFT, draw=(0, 0, 0), handR=(-0.44, -0.34, 1.12), haftR=(-0.10, 0.02, 1), handL=(0.40, -0.40, 1.18), haftL=(0.5, -0.5, 0.7), spine=(4, 0, -6)); return grown(f, guard, steps(moves.cast(guard)), waddle(guard, haftR=(-0.04, -0.10, 1)), 0.30, 0.15, 2.8, 0.036, 6, arms=0.05, first=2)


def needles(P, N, count, long=1.7, seed=0, hexes=(0x8a5a2a, 0x6a4a24, 0x5a6a2a)):
    """Pine needles in pairs that fell on a wet cap and stayed."""
    rnd = random.Random(seed); out = []
    for i in range(count):
        k = rnd.randrange(len(P)); p, n = V(P[k]), V(N[k]); t = n.cross(V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3)))).normalized(); s = n.cross(t); m = paint(hexes[i % 3], kind="leather", rough=0.7)
        for x in (-1, 1): d = (t + s * 0.16 * x + n * rnd.uniform(0.04, 0.32)).normalized(); out.append(tube([p + n * 0.10, p + d * long * 0.5 + n * 0.16, p + d * long * rnd.uniform(0.85, 1.2)], [0.085, 0.080, 0.02], m, seg=5, n=2))
    return out


def needle_caps(v):
    """They spit pine needles and bob back under the leaves before you have turned around."""
    w = "abcd".index(v); f = shroom(v, None, (0xc89a68, 0xb88a5c, 0xc8a47a, 0xb88a5c)[w], (1.0, 1.10, 0.90, 1)[w], 0.92, seed=2, curl=((24, 30, 24), (24, 30, 24)), spec={**FACES[(0, 2, 3, 1)[w]], "mouth": ((0.9, -4.4, 0, 0.85), (1.0, -5.2, -0.1, 0.80), (0.8, -3.6, 0, 0.80), (0.9, -5, 0, 0.8))[w]}, blush=0x9a4a26); g = f.rig; f.size = 0.86; wd = (17.5, 19.0, 16.0, 17)[w]; hi = (5.6, 5.0, 6.6, 6)[w]
    o = cap("flat", wd, hi, ((0x9a4a1c, 0xb8702c), (0x7a4420, 0xa86c34), (0xa8541c, 0xc48440), (0x9a4a1c, 0xb8702c))[w], (0x8a4a20, 0xd89a5a), None, seed=w + 50, warp=0.08, hang=0.06, zones=0.10, gills=48, split=1); P = np.array([p.co[:] for p in o.data.vertices]); up = (P[:, 2] > hi * 0.45) & (np.hypot(P[:, 0], P[:, 1]) < wd * 0.92); P = P[up]; N = np.stack([P[:, 0] * 0.03, P[:, 1] * 0.03, 0 * P[:, 0] + 1], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); green = paint(TEAM)
    leaves_ = [leaf((x, y, hi * 0.95), d, l, hx, 0.40) for x, y, d, l, hx in ((-3, 5, (-0.9, 0.7, 0.35), 11, 0x7a5426), (4, 3, (1, 0.35, 0.30), 10, 0x8a6a2a), (1, -2, (0.3, -1, 0.12), 8, 0x5e6a2a))]; crowned(f, o, needles(P, N, 120 if kit.fine else 70, 4.6, w, (0x5a3418, 0x3e4a1c, 0xd0a060)), leaves_, z=6.6, back=(12, 15, 9, 12)[w], roll=(4, -4, -6, 0)[w])
    neck_cloth(f, w, 0.905, 0.114); f.skin(TORSO, garment([(0.845, 0.128, 0.124, 0.0, 0.3), (0.74, 0.160, 0.160, 0.006, 0.8), (0.62, 0.184, 0.182, 0.012, 1.1), (0.56, 0.196, 0.194, 0.012, 1.5)], paint(0x4e4a28, rough=0.95), seed=w, fold=0.05, count=7, rag=0.04)); cloth_belt(f, w, 0.63, 0.188, 0.186, 0.022, False)
    f.skin(TORSO, [leaf((0.180 * math.sin(q), 0.010 - 0.178 * math.cos(q), z), (math.sin(q) * 0.35, -math.cos(q) * 0.35, -1), 0.10, (0x6a4e22, 0x7a6a2a, 0x54602a)[i % 3]) for i, (q, z) in enumerate([(q + 0.3 * (z < 0.65), z) for z in (0.74, 0.62) for q in np.linspace(0, 6.283, 10)[:-1]])])
    g.bones["arrow"] = ("head", f.head_.at + np.array((0, -0.10, -0.065)), f.head_.at + np.array((0, -0.20, -0.065))); m = V(f.head_.at) + V((0, -0.115, -0.066)); f.on("arrow", [tube([m + V((0.016 * math.cos(q) * (1 + 6 * r), -0.04 - 0.10 * (i % 5), 0.016 * math.sin(q) * (1 + 6 * r))), m + V((0.03 * math.cos(q) * (1 + 6 * r), -0.21 - 0.10 * (i % 5), 0.03 * math.sin(q) * (1 + 6 * r)))], [0.0125, 0.004], paint((0xe0b860, 0x4a5a22)[i % 2], kind="leather"), seg=5, n=1) for i, (q, r) in enumerate((2.4 * i, 0.16 + 0.09 * (i % 5)) for i in range(26))], cloud([(m + V((0.014 * i * math.sin(2.4 * i), -0.05 - 0.050 * i, 0.014 * i * math.cos(2.4 * i))), 0.030 + 0.008 * i) for i in range(4)], dust_(0xd8c090, 0.35), 1.6, 0.12))
    f.on("handL", held(g, "L", [tube([(0.012 * math.cos(2.4 * i), 0.012 * math.sin(2.4 * i), -0.07), (0.030 * math.cos(2.4 * i), 0.030 * math.sin(2.4 * i), 0.16 + 0.015 * (i % 4))], [0.0075, 0.0025], paint((0x4a5a22, 0x6a7430, 0xb08a48)[i % 3], kind="leather"), seg=5, n=1) for i in range(20)], 1.2, 0.95))  # the next mouthful
    guard = dict(SOFT, draw=(0, 0, 0), root=(0, 0, -0.16), spine=(16, 0, -6), head=(-14, 0, 10), handR=(-0.40, -0.30, 1.02), haftR=(-0.3, -0.6, 0.6), handL=(0.40, -0.32, 1.02), haftL=(0.3, -0.6, 0.6)); back = dict(root=(0, 0.12, -0.20), spine=(-12, 0, 0), head=(-6, 0, 6), handR=(-0.24, -0.30, 1.30), handL=(0.24, -0.30, 1.30), elbowR=(-1, 0.5, 0), elbowL=(1, 0.5, 0), footL=(0.03, -0.14, 0.06), stepL=(-12, 0, 0)); out = dict(root=(0, -0.20, -0.16), spine=(32, 0, 0), head=(-10, 0, 2), handR=(-0.62, 0.22, 1.04), handL=(0.62, 0.22, 1.04), footL=(0.03, -0.38, 0), footR=(-0.03, 0.06, 0.05), stepR=(24, 0, 0))
    spit = moves.keys(guard, (0, {}), (1 / 8, dict(root=(0, 0.02, -0.26), spine=(24, 0, 0), head=(6, 0, 4), handR=(-0.36, -0.36, 0.98), handL=(0.12, -0.50, 1.30))), (2 / 8, dict(back, handL=(0.10, -0.42, 1.56), root=(0, 0.06, -0.12), spine=(-4, 0, 0))), (3 / 8, dict(back, spine=(-20, 0, 0), head=(-14, 0, 4), root=(0, 0.16, -0.10), handR=(-0.52, 0.10, 1.10), handL=(0.52, 0.06, 1.16))), (4 / 8, dict(out, draw=(0, 1, 0))), (5 / 8, out), (6 / 8, dict(root=(0, 0.02, -0.38), spine=(34, 0, 0), head=(20, 0, 0), handR=(-0.30, -0.36, 1.20), handL=(0.30, -0.36, 1.20))), (7 / 8, dict(root=(0, 0.01, -0.22), spine=(20, 0, -4), head=(-4, 0, 6), handR=(-0.37, -0.32, 1.06), handL=(0.37, -0.33, 1.06))), (1, {})); one_ = lambda t: {**spit(t), "draw": (0, float(0.45 < t < 0.70), 0)}
    return grown(f, guard, one_, stride=0.46, lift=0.24, sway=3.0, bounce=0.055, lean=13, first=1)


sprouts.card = grove(dict(handR=(-0.40, -0.40, 1.24)), dict(handL=(0.46, -0.30, 1.34)), {}, close=0.304); cap_guard.card = grove(dict(handL=(0.46, -0.40, 0.98), shield=(0.30, -1, 0.12), handR=(-0.50, -0.26, 1.10), haftR=(-0.40, 0.1, 1)), dict(handL=(0.30, -0.44, 0.92), haftR=(-0.7, 0.1, 1)), dict(handL=(0.44, -0.34, 0.84), shield=(0.5, -1, 0.1), haftR=(-0.05, 0.7, 0.8)), wide=1.22, close=0.270)
puffballs.card = grove(dict(handR=(-0.46, -0.46, 1.06), handL=(0.44, -0.46, 1.02)), dict(handR=(-0.40, -0.50, 1.30), handL=(0.50, -0.22, 0.86)), dict(handR=(-0.50, -0.20, 0.88), handL=(0.36, -0.52, 1.10)), wide=1.05, close=0, lens=122, look=(-0.03, 0, 0.60)); bark_shelves.card = grove(dict(two=(0, 0, 0), handR=(-0.50, -0.34, 0.98), haftR=(-0.45, 0.10, 1), handL=(0.44, -0.30, 1.0), head=(-12, 0, 10)), dict(head=(-14, 0, 6)), dict(head=(-14, 0, -10), two=(0, 0, 0), handR=(-0.52, -0.34, 0.92), haftR=(-0.05, 0.1, 1), handL=(0.50, -0.24, 0.96)), wide=1.32, close=0.263)
stalk_pikes.card = grove(dict(haftR=(-0.16, 0.0, 1), two=(0, 0, 0), handR=(-0.46, -0.30, 1.00), handL=(0.34, -0.34, 0.98)), dict(haftR=(-0.10, 0.05, 1), two=(0, 0, 0), handR=(-0.40, -0.26, 0.94), handL=(0.30, -0.2, 0.9)), dict(haftR=(0.20, 0.05, 1), two=(0, 0, 0), handR=(-0.40, -0.26, 0.94), handL=(0.30, -0.2, 0.9)), wide=1.0, close=0.17); inkcaps.card = grove(dict(head=(-14, 0, 8), handR=(-0.24, -0.40, 1.10), haftR=(0.7, -0.4, 0.5), handL=(0.16, -0.48, 1.24), haftL=(0.7, -0.4, 0.5)), dict(haftR=(-0.10, 0.04, 1), handR=(-0.42, -0.24, 1.10), handL=(0.32, -0.30, 0.94)), dict(haftR=(-0.05, 0.04, 1), handR=(-0.42, -0.24, 1.10), handL=(0.32, -0.30, 0.94)), close=0.27)
glowcaps.card = grove(dict(handL=(0.44, -0.36, 1.26), handR=(-0.54, -0.30, 1.04), haftR=(-0.20, 0.05, 1)), dict(haftR=(-0.25, 0, 1)), dict(handR=(-0.36, -0.36, 1.0), haftR=(-0.02, 0.2, 1), handL=(0.50, -0.30, 1.30)), wide=1.0, close=0.27); needle_caps.card = grove(dict(handL=(0.36, -0.46, 1.30), head=(-14, 0, 6)), dict(handL=(0.44, -0.34, 1.10), head=(-14, 0, 8)), dict(handL=(0.40, -0.42, 1.36), head=(-14, 0, 10)), wide=1.05, close=0.27)
UNITS = (sprouts, cap_guard, puffballs, bark_shelves, stalk_pikes, inkcaps, glowcaps, needle_caps)
