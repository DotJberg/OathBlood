"""Bodies, faces and caps of the sporelings: a soft stem that walks, a face in it, and on top a cap no other unit has. Damp and matt, no grin, small dark eyes."""
from rats import *
from sewer import cloud, steady, bandaged
from clay import egg, limb, melt, carve, crease, mirror
from heads import linear
from fishes import eye_ball, thin, mottle, outward
from vermin import garment
import clay, kit, beasts

SCULPT = 5  # count up after a change to the shapes: finished ones are kept until their key changes
MUSH = dict(hip=(0.085, 0.02, 0.46), spine=(0, 0.02, 0.54), chest=(0, 0.01, 0.70), neck=(0, 0.0, 0.90), head=(0, -0.005, 0.97), shoulder=(0.138, 0.0, 0.845), elbow=(0.250, 0.03, 0.69), wrist=(0.325, -0.05, 0.54), knee=(0.115, -0.06, 0.27), ankle=(0.120, 0.04, 0.10), toe=(0.135, -0.12, 0.030))
CREAM, IVORY, TAN, GREY = 0xb3a38a, 0xb9b2a2, 0x947c5c, 0x8c887e
STEMS = (CREAM, 0xb29b76, GREY, IVORY)
R.STAND.update(puff=(0, 0, 0), sink=(0, 0, 0), swell=(1, 1, 1))  # a cloud of spores (size, how high), how far a dead one has sunk together, and how a round one is pressed or blown up


def soften(rig, c, out):
    """What all dead mushrooms do, riders' beasts too: see `Soft`. `puff` is the bone the spores hang on, `circle` a ring on the ground that is there while `draw[1]` is 1."""
    a, b = (out[n][1] for n in (("pelvis", "chest") if "pelvis" in out and "trunk" not in out else ("trunk", "trunk"))); s = c["sink"][0]; S = np.diag((1 + 0.30 * s, 1 + 0.30 * s, 1 - 0.50 * s)); mid = a * (1, 1, 0); out = {n: (S @ M, mid + S @ (p - mid)) for n, (M, p) in out.items()} if s else out; k, up, flat_ = c["puff"]
    if "puff" in rig.bones: out["puff"] = (np.diag((k, k, k * (1 - flat_))), (a + b) / 2 * (1, 1, 0) + (0, 0, 0.015 + (0.205 + up) * (1 - flat_)))
    if "circle" in rig.bones: out["circle"] = (np.eye(3) * float(c["draw"][1]), mid)
    return out


def cloud_bone(rig): p = np.array((0, 0, 0.30)); rig.bones["puff"] = (None, p, p + (0, 0, 0.2)); return rig


class Soft(Biped):
    """A mushroom on two legs. When it dies it sinks into itself and lets its spores go. `ball`: the middle of a round body that swells and goes flat; `lamp`: a bone that is there while `draw[1]` is 1."""
    def __init__(self, joints=MUSH, ball=None):
        super().__init__(joints); up = np.array((0, 0, 0.2)); cloud_bone(self)
        if ball: self.bones["ball"] = ("chest", np.array(ball, float), np.array(ball, float) + up)

    def solve(self, c):
        c = {**R.STAND, **c}; out = super().solve(c); B = self.bones
        if "ball" in B: M, p = out["chest"]; out["ball"] = (M @ np.diag(c["swell"]), p + M @ (B["ball"][1] - B["chest"][1]))
        return soften(self, c, out)


# ---------------------------------------------------------------- the body

def fibres(P, a, b, n, deep, seed=0):
    """Ridges that run along a limb from `a` to `b`: a stem is a bundle of threads, arms and legs too."""
    a, b = np.array(a, float), np.array(b, float); u = unit_(b - a); s = unit_(np.cross(u, (0, 1.0, 0))); w = np.cross(u, s); D = P - a; t = D @ u; return deep * np.abs(np.sin(0.5 * n * np.arctan2(D @ s, D @ w) + 0.9 * np.sin(0.13 * t + seed) + seed)) ** 0.7


def unit_(v): return v / np.linalg.norm(v)


def rooted(d, M, an, k=1.0):
    """The foot: a knot of roots that spreads where it stands."""
    x, y = an[0] + 1.0, an[1]; d = melt(d, egg(M, (x, y - 5.6, 4.4), (6.0 * k, 7.6 * k, 4.6 * k)), 4)
    for q, l in ((-0.62, 11.5), (-0.12, 14.0), (0.36, 13.0), (0.95, 10.5), (2.3, 8.0)): g = lambda t, z: (x + k * l * t * math.sin(q), y - 4 - k * l * t * math.cos(q), z); d = melt(d, limb(M, [g(0.25, 4.6), g(0.62, 3.0), g(0.86, 1.5), g(1.06, 0.7)], (3.0 * k, 2.3 * k, 1.6 * k, 0.6)), 1.4)
    return d


def stalk(P, J, plump, leg, seed, neck):
    at = lambda n: np.array(J[n]) * 100; M = mirror(P); d = limb(P, [(0, 1.8, 44), (0, 2.0, 56), (0, 1.0, 72), (0, 0, 88), (0, 0, 99)], (14.6 * plump, 15.0 * plump, 13.2 * plump, 11.8 * neck, 11.0 * neck))
    hip, knee, ankle, sh, el, wr = (at(n) for n in ("hip", "knee", "ankle", "shoulder", "elbow", "wrist")); q = np.arctan2(P[:, 0], -P[:, 1]); d = d + 0.24 * np.sin(23 * q + 1.7 * np.sin(P[:, 2] * 0.11 + seed)) * np.clip((P[:, 2] - 34) / 10, 0, 1) - 0.5 * mottle(P, 22, seed)
    d = melt(d, limb(M, [hip + (0, 0, 2), knee, ankle + (0, 0, 2)], (9.6 * leg, 7.9 * leg, 7.4 * leg)) - fibres(P, ankle * (1, 0, 1), hip * (1, 0, 1), 11, 0.55, seed) * (P[:, 0] > 0) - fibres(P, ankle * (-1, 0, 1), hip * (-1, 0, 1), 11, 0.55, seed + 1) * (P[:, 0] <= 0), 5); d = rooted(d, M, ankle); d = d - 0.35 * np.exp(-((M[:, 2] - knee[2] - 1.5) / 1.2) ** 2) * (M[:, 2] < 34)  # a soft roll over the knee
    d = melt(d, limb(M, [sh - (5, 0, 0), sh, el, wr + (0, 0, 0.6)], (4.8, 4.6, 4.0, 3.5)) - fibres(M, el, wr, 7, 0.45, seed) * (M[:, 2] < el[2]) - fibres(M, sh, el, 7, 0.45, seed) * (M[:, 2] >= el[2]), 3); return np.maximum(d, 0.15 - P[:, 2])


def tint_of(hex, seed):
    base = linear(hex)
    def go(P):
        q = np.arctan2(P[:, 0], -P[:, 1]); m = mottle(P, 16, seed); f = np.sin(23 * q + 1.7 * np.sin(P[:, 2] * 0.11 + seed)); thread = np.sin(61 * q + 3.0 * np.sin(P[:, 2] * 0.17 + seed) + 2 * m); C = base * (0.88 + 0.13 * m + 0.10 * f * (P[:, 2] > 30) + 0.05 * thread + 0.07 * np.clip(mottle(P, 1.7, seed + 9), -1, 1))[:, None]; low = np.clip((40 - P[:, 2] + 9 * mottle(P, 7, seed + 2)) / 36, 0, 1) ** 1.15 * (0.80 + 0.20 * m); C = C + (linear(0x4e3c28) - C) * (0.80 * low)[:, None]; bruise = np.clip(mottle(P, 9, seed + 5) * 2 - 1.5, 0, 1); return np.clip(C + (base * (0.52, 0.42, 0.40) - C) * (0.75 * bruise)[:, None], 0, 1)
    return go


BONES = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")]


def torn(rows, hex, seed=0, rag=0.03, fold=0.05, count=7, thick=0.007):
    """The skin a mushroom broke out of: a ragged thin veil round the stem. Rows as in vermin.garment; the last one is the torn edge."""
    return garment(rows, paint(hex, kind="skin", grain=0.5, rough=0.8), seed=seed, fold=fold, count=count, rag=rag, thick=thick)


def ring_(f, hex, seed=0, z=0.925, wide=0.190, drop=0.070, r=0.112):
    """The skirt under the chin."""
    f.skin(["chest", "neck"], torn([(z + 0.022, r, r, -0.004, 0.1), (z + 0.012, r * 1.18, r * 1.16, -0.004, 0.3), (z - drop * 0.4, r + (wide - r) * 0.65, r + (wide - r) * 0.62, -0.003, 1.0), (z - drop, wide, wide * 0.97, -0.002, 2.0)], hex, seed, 0.022, 0.05, 9))


def cup_(f, hex, seed=0, k=1.0):
    """What is left of the egg it hatched from, round the hips: open above, torn at the edge."""
    f.skin(["pelvis", "spine", "thighL", "thighR"], torn([(0.37, 0.150 * k, 0.140 * k, 0.018, 0.4), (0.42, 0.178 * k, 0.172 * k, 0.018, 0.5), (0.50, 0.186 * k, 0.184 * k, 0.018, 0.7), (0.565, 0.200 * k, 0.196 * k, 0.016, 1.2), (0.60, 0.216 * k, 0.210 * k, 0.014, 1.6)], hex, seed, 0.045, 0.04, 5, 0.010))


def cloth_belt(f, w=0, z=0.60, a=0.160, b=0.156, wide=0.030, tails=True, mat=None):
    """A strip of cloth in the side's colour, wound twice and knotted at the side."""
    m = mat or paint(TEAM); f.skin(["pelvis", "spine", "chest"], [tube([(a * math.sin(q), 0.016 - b * math.cos(q), z + i * wide * 0.75 + 0.010 * math.sin(2 * q + w + i)) for q in np.linspace(0, 6.283, 44)], [(wide * 0.62, 0.0085)] * 44, m, seg=10, n=1, side=(0, 0, 1)) for i in (0, 1)])
    if tails: x = -a * 0.62; y = 0.016 - b * 0.80; f.on("pelvis", ball((x, y - 0.008, z + 0.008), (0.024, 0.018, 0.022), m), [tube([(x, y - 0.012, z), (x - 0.012 * (1 + i), y - 0.030, z - 0.055), (x - 0.022 * i, y - 0.030, z - 0.125 - 0.03 * i)], [(0.013, 0.005), (0.018, 0.005), (0.020, 0.004)], m, seg=8) for i in (0, 1)])


def neck_cloth(f, w=0, z=0.905, r=0.130, tail=True):
    m = paint(TEAM); f.skin(["chest", "neck"], [tube([((r + 0.010 * math.cos(p)) * math.sin(q), -0.004 - (r + 0.010 * math.cos(p)) * 0.98 * math.cos(q), z - 0.016 * math.cos(q) + 0.017 * math.sin(p)) for q in np.linspace(0, 2 * math.pi, 60) for p in (4 * q + 2.09 * j + w,)], [(0.020, 0.012)] * 60, m, seg=10, n=1, side=(0, 0, 1)) for j in range(3)])  # three folds wound round each other
    if tail: f.on("chest", [tube([(0.03 * i - 0.05, -0.135, z - 0.01), (0.03 * i - 0.06, -0.160, z - 0.08), (0.045 * i - 0.075, -0.170, z - 0.17 + 0.03 * i)], [(0.018, 0.007), (0.028, 0.006), (0.030, 0.004)], m, seg=10) for i in (0, 1)])


# ---------------------------------------------------------------- faces, in centimetres of the head

KNOB = dict(r=(6.7, 6.5), eye=(2.75, -5.65, 1.4, 0.98), gaze=(0.18, -1, 0.02), lid=0.26, bag=0.4, brow=0.55, nose=((0, -7.4, -1.0), (1.35, 1.35, 1.25)), mouth=(1.9, -4.2, 0.25, 0.30), cheek=(3.4, -4.6, -2.3, 2.1), chin=1.3, folds=0.0, iris=0x1c120c, eye_at=(2.75, -5.65, 1.4))
FACES = (KNOB, {**KNOB, "r": (5.9, 6.1), "eye": (2.35, -5.35, 1.7, 0.86), "nose": ((0, -7.0, -1.9), (0.95, 1.25, 2.1)), "mouth": (1.4, -5.4, -0.25, 0.22), "cheek": (2.9, -4.3, -3.0, 1.4), "lid": 0.36, "brow": 0.7, "chin": 1.0},
         {**KNOB, "r": (7.0, 6.6), "eye": (2.9, -5.6, 1.2, 0.80), "nose": ((0, -7.7, -1.5), (1.75, 1.75, 1.55)), "mouth": (2.3, -5.1, -0.45, 0.25), "cheek": (3.8, -4.4, -3.3, 2.0), "lid": 0.46, "brow": 1.05, "bag": 0.8, "folds": 0.55, "chin": 1.7},
         {**KNOB, "r": (6.4, 6.2), "eye": (2.7, -5.3, 0.8, 1.16), "nose": ((0, -6.9, -1.2), (1.15, 1.15, 1.35)), "mouth": (1.7, -4.0, -0.2, 0.42), "cheek": (3.4, -4.6, -2.3, 2.1), "lid": 0.24, "brow": 0.75, "bag": 0.7, "folds": 0.40, "chin": 1.3})


def mouth_of(f):
    w, z, bend, _ = f["mouth"]; y = lambda x: -math.sqrt(max(f["r"][1] ** 2 - x * x * 0.9, 1)) * 1.01; return [(0, y(0), z), (w * 0.55, y(w * 0.55), z + bend * 0.3), (w, y(w), z + bend)]


def features(d, P, f):
    """Presses a face into the soft skin `d`."""
    M = mirror(P); cx, cy, cz, cr = f["cheek"]; d = melt(d, egg(M, (cx, cy, cz), (cr, cr * 0.9, cr * 0.85)), 2.2); d = melt(d, egg(P, (0, -f["r"][1] * 0.86, f["mouth"][1] - 2.3), (2.4, f["chin"], 1.4)), 2.2); ex, ey, ez, er = f["eye"]; b = f["brow"]
    if b: d = melt(d, thin(M, [(ex - 1.9, ey - 0.75, ez + er * 1.15), (ex - 0.1, ey - 0.45, ez + er * 1.65), (ex + 1.9, ey + 1.1, ez + er * 1.0)], (0.75 * b, 0.85 * b, 0.5 * b)), 1.2)
    if f["bag"]: d = melt(d, thin(M, [(ex - 0.9, ey - 0.45, ez - er * 1.35), (ex + 0.3, ey - 0.25, ez - er * 1.6), (ex + 1.4, ey + 0.5, ez - er * 1.2)], (0.30 * f["bag"], 0.42 * f["bag"], 0.28 * f["bag"])), 0.7)
    n, r = f["nose"]; d = melt(d, egg(P, n, r), 1.1); d = melt(d, thin(P, [(0, n[1] + 1.2, ez + 0.6), n], (0.55, r[0] * 0.55)), 1.0); L = mouth_of(f); d = melt(d, thin(M, [(p[0] * 0.8, p[1] - 0.15, p[2] - 0.62) for p in L], (0.62, 0.50, 0.25)), 0.7); d = melt(d, thin(M, [(p[0] * 0.9, p[1] - 0.05, p[2] + 0.55) for p in L], (0.42, 0.42, 0.25)), 0.7); d = carve(d, thin(M, [(p[0], p[1] - 0.25, p[2]) for p in L], (f["mouth"][3], f["mouth"][3] * 0.8, 0.10)), 0.30)
    if f["folds"]:
        k = f["folds"]; d = crease(d, thin(M, [(1.5, -7.2, -1.6), (cx * 0.85, cy - 1.7, cz - 0.9), (cx * 0.88, cy - 1.0, cz - 2.8)], (0.05,) * 3), 0.30, 0.8 * k); d = d + 0.30 * k * np.maximum(0, np.sin(2.6 * P[:, 2] + 0.8 * np.sin(0.7 * M[:, 0]))) ** 3 * (P[:, 2] > ez + er * 2.0) + 0.22 * k * np.maximum(0, np.sin(2.1 * P[:, 2] + 1.1 * np.sin(0.5 * P[:, 0] + 1))) ** 3 * (P[:, 2] < f["mouth"][1] - 2)
    q = np.linalg.norm(M - np.array((ex, ey, ez), np.float32), axis=1); u = np.array(f["gaze"], np.float32); u = u / np.linalg.norm(u); away = (M - np.array((ex, ey, ez), np.float32)) @ u; over = M[:, 2] - ez; d = melt(d, q - er - 0.30, 0.7); d = np.maximum(d, -np.maximum(np.maximum(q - er - 0.7, er * 0.30 - away), np.maximum((over + 0.16 * (M[:, 0] - ex)) - er * (1 - 2 * f["lid"]), -over - er * 0.62))); return np.maximum(d, -(q - er + 0.02))


def face_shape(P, f):
    a, b = f["r"]; d = limb(P, [(0, 0.5, -15), (0, 0.3, -8), (0, 0, 0), (0, 0.3, 7), (0, 0.6, 12)], (a * 1.02, a * 1.0, a, a * 0.96, a * 0.90), flat=((0, 1, 0), b / a)); q = np.arctan2(P[:, 0], -P[:, 1]); d = d + 0.10 * np.sin(19 * q + np.sin(P[:, 2] * 0.3)) * np.clip((np.abs(q) - 1.0) * 2, 0, 1); return features(d, P, f)


def face_tint(P, f):
    M = mirror(P); base = linear(f["stem"]); m = mottle(P, 7, 3); C = base * (0.93 + 0.12 * m + 0.06 * np.clip(mottle(P, 0.9, 6), -1, 1) + 0.05 * np.sin(23 * np.arctan2(P[:, 0], -P[:, 1]) + 1.5 * np.sin(P[:, 2] * 0.5)))[:, None]; to = lambda C, h, k: C + (h - C) * np.clip(k, 0, 1)[:, None]; ex, ey, ez, er = f["eye"]; q = np.linalg.norm(M - np.array((ex, ey, ez)), axis=1); C = to(C, base * (0.50, 0.40, 0.38), 0.75 * np.exp(-np.maximum(q - er - 0.2, 0) * 1.2)); C = to(C, linear(0x140c08), np.exp(-np.maximum(q - er - 0.05, 0) * 5) * 0.9)
    blush = linear(f.get("blush", 0xa86a50)); n, r = f["nose"]; C = to(C, blush, 0.42 * np.exp(-(np.linalg.norm((P - np.array(n)) / np.array(r), axis=1)) ** 2 * 0.55)); cx, cy, cz, cr = f["cheek"]; C = to(C, blush, 0.30 * np.exp(-(np.linalg.norm(M - np.array((cx, cy - cr, cz)), axis=1) / 2.2) ** 2)); line = thin(M, mouth_of(f), (0.05,) * 3); C = to(C, blush * 0.6, 0.55 * np.exp(-(np.maximum(line - 0.2, 0) / 0.55) ** 2)); C = to(C, linear(0x1c0e0a), 1.15 - np.maximum(line, 0) * 3.4)
    spots = np.clip(mottle(P, 2.4, 11) * 2 - 1.9, 0, 1) * (np.abs(P[:, 0]) + P[:, 1] * 0 > 0.6); return np.clip(to(C, base * (0.55, 0.45, 0.40), 0.7 * spots), 0, 1)


def head_(f, spec, at, size=0.0166):
    s = {**spec, "eye_at": spec["eye"][:3], "cut": SCULPT}; h = Head(s, V(at), size, face_shape, face_tint, ((-9.5, -11, -13), (9.5, 9.5, 11)), eyes=False, rough=0.10); ex, ey, ez, er = s["eye"]; gx, gy, gz = s["gaze"]; h.add([eye_ball((x * ex, ey, ez), er, (x * gx, gy, gz), s["iris"], 0.80) for x in (-1, 1)]); f.head_ = h; return h


# ---------------------------------------------------------------- caps, in centimetres of the head

def profile(kind, w, h):
    """The line of a cap from its middle to the rim, and the line below it from the rim back to the stem."""
    top, low = dict(parasol=(((0, 1.0), (0.10, 0.99), (0.22, 0.86), (0.50, 0.68), (0.80, 0.36), (0.97, 0.05), (1.0, -0.03)), ((0.97, -0.05), (0.70, 0.20), (0.34, 0.30))),
                    dome=(((0, 1.0), (0.35, 0.95), (0.68, 0.74), (0.92, 0.36), (1.0, 0.0), (0.95, -0.13)), ((0.90, -0.10), (0.62, 0.08), (0.34, 0.14))),
                    bell=(((0, 1.0), (0.20, 0.965), (0.46, 0.80), (0.68, 0.50), (0.84, 0.20), (1.0, -0.04), (1.05, -0.11)), ((1.0, -0.09), (0.80, 0.12), (0.52, 0.34), (0.34, 0.40))),
                    cone=(((0, 1.0), (0.07, 0.96), (0.22, 0.66), (0.55, 0.30), (0.88, 0.07), (1.0, -0.05)), ((0.96, -0.06), (0.65, 0.10), (0.36, 0.18))),
                    funnel=(((0, 0.30), (0.20, 0.32), (0.48, 0.46), (0.74, 0.80), (0.92, 1.0), (1.0, 0.98)), ((0.98, 0.92), (0.74, 0.56), (0.48, 0.18), (0.30, 0.0))),
                    shelf=(((0, 1.0), (0.25, 0.95), (0.60, 0.72), (0.86, 0.42), (0.98, 0.16), (1.0, 0.02), (0.97, -0.08)), ((0.94, -0.10), (0.62, -0.16), (0.34, -0.30))),
                    flat=(((0, 0.62), (0.18, 0.66), (0.45, 0.92), (0.75, 1.0), (0.94, 0.70), (1.0, 0.25), (0.94, 0.0)), ((0.88, 0.02), (0.62, 0.24), (0.34, 0.28))))[kind]
    return [(r * w, z * h) for r, z in top], [(r * w, z * h) for r, z in low]


def cap(kind, w, h, hexes, under=(0x6a523c, 0xc8b590), band=None, spots=(), wart=0xe0d8c4, seed=0, warp=0.05, hang=0.035, split=0, gills=46, zones=0.0, streaks=0.0, rough=0.74, flat=None, slime=0.0, edge=None):
    """A cap: warped a little, gills below, stained above. `hexes`: middle and rim. `band` = (from, to) share of the radius painted in the side's colour. `spots` = how many warts and how large. `flat` = (depth behind) for one that grows only to the front, like a shelf."""
    rnd = np.random.default_rng(seed + 100); fine = kit.fine; n = max(420 if fine else 168, 6 * gills); q = np.linspace(0, 2 * np.pi, n, endpoint=False); a, b, c, e = rnd.uniform(0, 6.283, 4); T, U = profile(kind, w, h); T = [(p[0], p[1]) for p in spline([V((r, z, 0)) for r, z in T], 14 if fine else 6)]; U = [(p[0], p[1]) for p in spline([V((r, z, 0)) for r, z in U], 8 if fine else 4)]; rows = [(r, z, 1) for r, z in U[::-1]] + [(r, z, 0) for r, z in T[::-1]]
    cuts = sum((np.exp(-(np.angle(np.exp(1j * (q - s))) / 0.045) ** 2) for s in rnd.uniform(0, 6.283, split)), np.zeros(n)); lobes = 1 + warp * (np.sin(2 * q + a) + 0.6 * np.sin(3 * q + b) + 0.25 * np.sin(8 * q + c)) - 0.16 * cuts; sag = hang * w * (np.sin(2 * q + c) + 0.6 * np.sin(5 * q + e)); G = np.abs(np.sin(gills * q)) ** 0.8; P, C, K = [], [], []; top, rim_, dark, pale = (linear(x) for x in (*hexes[:2], *under)); shelf = 1 if flat is None else np.where(np.sin(q) > 0, flat, 1.0)
    for r, z, low in rows:
        s = r / w; R_ = r * lobes ** (min(s, 1) ** 2); X = np.stack([R_ * np.cos(q), R_ * np.sin(q) * shelf, z + sag * min(s, 1) ** 3 + (h * 0.05 * cuts * s ** 2)], 1)
        if low: k = np.sin(math.pi * np.clip((s - 0.30) / 0.72, 0, 1)) ** 0.5; X[:, 2] -= 0.9 * k * G * w / 16; C.append(dark + (pale - dark) * (0.12 + 0.88 * G * (0.45 + 0.55 * s))[:, None]); K.append(np.zeros(n))
        else:
            m = mottle(X, w * 0.55, seed); t = np.clip(s ** 1.6 + 0.16 * m, 0, 1); c_ = top + (rim_ - top) * t[:, None]
            if zones: c_ = c_ * (1 + zones * np.sin(5.5 * 6.283 * (s + 0.02 * m + 0.012 * np.sin(5 * q + a))))[:, None]; X[:, 2] += zones * 0.5 * w / 16 * np.sin(5.5 * 6.283 * s)
            if streaks: g = np.sin(58 * q + 2 * np.sin(7 * q)) * s; c_ = c_ * (1 - streaks * np.clip(g, 0, 1))[:, None]; X[:, 2] += 0.10 * w / 16 * streaks * g
            stain = np.clip(mottle(X, w * 0.30, seed + 9) * 1.8 - 1.3, 0, 1) * 0.45; c_ = c_ * (1 - stain)[:, None]; c_ = c_ + (linear(edge or hexes[1]) * (1 if edge else 0.55) - c_) * float(np.clip((s - 0.90) / 0.08, 0, 1)) * 0.7; C.append(c_); j = 0.012 * w * mottle(X, w * 0.5, seed + 3) / w + 0.035 * np.sin(3 * q + b) * 0.4
            K.append(np.zeros(n) if not band else np.clip((s + j - band[0]) / 0.018, 0, 1) * np.clip((band[1] - s - j) / 0.018, 0, 1) * np.clip(1.15 - np.clip(mottle(X, w * 0.13, seed + 4) * 1.6 - 1.5, 0, 1), 0, 1))
        P.append(X)
    P, C, K = np.concatenate(P), np.concatenate(C), np.concatenate(K); first = len(U) * n; m = len(rows); i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); F = np.stack([i, j, j + n, i + n], 1)
    if spots:
        many, big = spots; D = P[first:]; N = np.zeros_like(D); grid = D.reshape(-1, n, 3); du = np.roll(grid, -1, 1) - np.roll(grid, 1, 1); dv = np.gradient(grid, axis=0); N = np.cross(dv, du).reshape(-1, 3); N *= np.sign(np.einsum("ij,ij->i", N, D - (0, 0, h * 0.2)))[:, None]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); G_ = []; tries = 0
        while len(G_) < many and tries < 900:  # each place on the cap is as likely, and no two touch
            tries += 1; r = w * 0.90 * rnd.uniform(0.003, 1) ** 0.5; a_ = rnd.uniform(0, 6.283); k = int(np.argmin(np.hypot(D[:, 0] - r * math.cos(a_), D[:, 1] - r * math.sin(a_)))); s = big * rnd.uniform(0.55, 1.25)
            if all(np.linalg.norm(D[k] - p) > (s + s2) * 1.12 for p, s2 in G_): G_.append((D[k].copy(), s))
        for i_, (p, s) in enumerate(G_): d = np.linalg.norm(D - p, axis=1) / (s * (1 + 0.09 * np.sin(3 * (a_ := np.arctan2(D[:, 1] - p[1], D[:, 0] - p[0])) + i_) + 0.06 * np.sin(5 * a_ + 2.3 * i_))); k = np.clip((1 - d) * 5, 0, 1); D += N * (k * s * 0.24 * (0.8 + 0.2 * np.sin(7 * d + i_)))[:, None]; C[first:] += (linear(wart) * (0.86 + 0.14 * np.cos(3 * d))[:, None] - C[first:]) * k[:, None]; K[first:] *= 1 - k
        P[first:] = D
    o = solid(P, F, paint(0xffffff, kind="skin", tint=True, mark=True, rough=rough), tint=np.clip(C, 0.002, 1), mark=np.repeat(K[:, None], 3, 1)); return o


def drops(w, z, hex=0x14100f, count=11, seed=0, long=2.6):
    """Black ink that gathers at the rim and falls."""
    rnd = random.Random(seed); m = paint(hex, kind="wet"); out = []
    for i in range(count):
        q = 6.283 * (i + rnd.uniform(-0.3, 0.3)) / count; l = long * rnd.uniform(0.35, 1.3); x, y = w * math.cos(q), w * math.sin(q); out.append(tube([(x * 0.97, y * 0.97, z + 0.9), (x, y, z), (x, y, z - l * 0.6), (x, y, z - l)], [0.55, 0.42, 0.20, 0.42], m, seg=8))
        if rnd.random() < 0.35: out.append(ball((x, y, z - l - 1.4), (0.26, 0.26, 0.42), m))
    return out


def crowned(f, *things, z=7.0, back=12, roll=0, y=0.8, loose=95):
    """Seats a cap on the head. It is soft: it nods after every movement."""
    h, g = f.head_, f.rig; put = [place(o, (0, y, z), (-back, roll, 0)) for o in R.flat(things)]; n = len(h.parts); [h.add(o) for o in put]
    if loose: a = h.at + (0, 0.008, (z - 1) * h.size); g.hang("cap", "head", tuple(a), tuple(a + np.array((0, 0.02, 0.22))), loose, 9, 0, limit=13)
    f.on("cap" if loose else "head", h.parts[n:]); f.capped = h.parts[n:]; return f


# ---------------------------------------------------------------- one of them, and how they move

def shroom(v, face=None, stem=None, plump=1.0, leg=1.0, neck=1.0, joints=MUSH, rig=None, size=0.0166, grips=(1.3, 1.3), curl=(None, None), hands_=0.86, blush=None, seed=0, up=0.0, spec=None):
    """A bare mushroom with a face and no cap yet."""
    w = "abcd".index(v); stem = stem or STEMS[(w + seed) % 4]; g = rig or Soft(joints); f = Body(g); f.w = w; f.stem = stem; f.blood = None; g.fat.update(pelvis=1.7, spine=1.7, chest=1.5, neck=1.1, thighL=1.2, thighR=1.2); g.build = (1.0, 1.0, 0.0); g.skirt_span = (0.60, 0.40)
    V_, F_, _ = clay.sculpt(lambda P: stalk(P, joints, plump, leg, seed + w, neck), [-46, -26, -1], [46, 26, 112], 0.8 if kit.fine else 1.4, ("shroom", SCULPT, plump, leg, neck, seed + w, sorted(joints.items()))); C = tint_of(stem, seed + w)(V_); f.pelt = f.skin(BONES, solid(V_ * 0.01, F_, paint(0xffffff, kind="skin", tint=True, grain=0.12, rough=0.62), tint=C))
    for i, s in enumerate("RL"): f.on(f"hand{s}", hand(g, s, None, grips[i], curl[i], size=hands_, thick=1.22, long=0.80, hex=stem))
    spec = {**(spec or FACES[(w if face is None else face) % 4]), "stem": stem, **({"blush": blush} if blush else {})}; h = head_(f, spec, joint(f, "head") + V((0, -0.004, 0.105 + up)), size * neck ** 0.5); f.on("head", h.parts); return f


def dust_(hex, alpha=0.4):
    """Spores in the air: dense in the middle of a puff, nothing at its rim."""
    k = ("dust", hex, alpha)
    if k not in kit._paints: t = kit.Nodes("dust"); o = t.out; o.inputs["Base Color"].default_value = kit.rgb(hex); o.inputs["Roughness"].default_value = 1.0; o.inputs["Specular IOR Level"].default_value = 0.0; t.link(t.math("MULTIPLY", t.math("POWER", t.math("SUBTRACT", 1.0, t.node("ShaderNodeLayerWeight").outputs["Facing"]), 2.2), alpha), o.inputs["Alpha"]); kit._paints[k] = t.m
    return kit._paints[k]


def spores(f, size=0.30, hex=0xccb890, dots=0xd8c8a0, seed=0):
    """The cloud that leaves a dead one."""
    rnd = random.Random(seed); f.on("puff", cloud([((size * 0.62 * math.sin(2.4 * i) * (0.4 + 0.6 * (i % 3) / 2), size * 0.42 * math.cos(2.4 * i), size * 0.10 * (i % 5)), size * (0.20 + 0.06 * (i % 3))) for i in range(9)], dust_(hex, 0.45), 1.6, 0.12), [ball((rnd.gauss(0, size * 0.5), rnd.gauss(0, size * 0.36), abs(rnd.gauss(0.05, size * 0.5))), 0.0075 * rnd.uniform(0.6, 1.3), paint(dots, kind="skin")) for _ in range(46 if kit.fine else 30)])


def early(fall):
    """Soft legs give way at once: what falls at an even pace still stands when half the move is over."""
    return lambda t: fall(float(np.interp(t, (0, 0.2, 0.4, 0.6, 1), (0, 0.30, 0.55, 0.74, 1))))


def slump(guard):
    """It sits down where it stood and tips over on its side, curled up."""
    free = dict(two=(0, 0, 0), draw=(0, 0, 0), elbowR=(-1, 0.4, -0.2), elbowL=(1, 0.4, -0.2)); sit = dict(free, footL=(0.16, -0.50, 0), footR=(-0.18, -0.26, 0), stepL=(-14, 0, 24), stepR=(6, 0, -30), kneeL=(0.7, -1, 0.8), kneeR=(-0.9, -0.8, 0.6), haftL=(0.6, -0.8, -0.1), shield=(0.35, -0.35, 0.9))
    curl = dict(sit, haftR=(0.20, -0.95, 0.15), handR=(-0.30, -0.44, 0.86), handL=(0.34, -0.42, 0.92), stepL=(-20, 40, 10), stepR=(-10, 30, 0), kneeL=(0.2, -1, 0.2), kneeR=(0.2, -1, 0.6))
    return moves.keys(guard, (0, dict(free, root=("+", 0, 0.05, -0.04), hips=(-6, 0, -6), spine=(-10, 0, -10), head=(-14, 6, 8))), (0.2, dict(free, root=(0, 0.14, -0.30), hips=(-6, 4, 0), spine=(16, 4, 0), head=(16, 6, 6), footL=(0.06, -0.30, 0), handR=(-0.50, -0.20, 0.94), haftR=(-0.6, -0.7, 0.2), handL=(0.50, -0.20, 0.94))), (0.4, dict(sit, root=(0, 0.20, -0.58), hips=(-24, 10, 0), spine=(14, 10, 0), head=(20, 14, 10), handR=(-0.56, -0.16, 0.80), haftR=(-0.75, -0.65, -0.05), handL=(0.56, -0.16, 0.80))),
        (0.62, dict(curl, root=(0.06, 0.20, -0.60), hips=(-14, 46, 0), spine=(24, 10, 0), head=(26, 14, 10), footL=(0.24, -0.70, 0), footR=(0.02, -0.56, 0.06))), (0.8, dict(curl, root=(0.10, 0.20, -0.60), hips=(-8, 80, 0), spine=(28, 4, 0), head=(24, 4, 10), footL=(0.40, -0.62, 0), footR=(0.26, -0.44, 0.10))), (1, dict(curl, root=(0.10, 0.20, -0.60), hips=(-8, 82, 0), spine=(30, 4, 0), head=(26, 4, 12), footL=(0.40, -0.60, 0), footR=(0.26, -0.42, 0.09))))


def down(f, guard, thick, way=None, first=0):
    """Every squad mate falls another way: 0 sits down and tips over, 1 falls across on its back, 2 goes on its face. `first`: how the first look falls; `way`: all of them the same, as in moves.die."""
    kind = (first + f.w * 2) % 3; return slump(guard) if way is None and kind == 0 else early(moves.die(guard, thick=thick, head=(-20, 0, 40), haft=(-0.34, 0.06, 0.94), way=kind if way is None else way))


def sinks(fall, over=1.0, big=1.0):
    """A fall that ends soft: the body sinks together, its spores rise and settle round it. No blood."""
    return lambda t: {**fall(t), "sink": (float(np.interp(t, (0.40, 0.95), (0, over))), 0, 0), "puff": (big * float(np.interp(t, (0.30, 0.45, 0.62, 0.80, 0.95, 0.96), (0, 0.6, 1.0, 1.25, 1.35, 1.35))), float(np.interp(t, (0.4, 1), (0, 0.22))), float(np.interp(t, (0.62, 0.82, 1), (0, 0.55, 0.975))))}


SOFT = dict(STAND, root=(0, 0, -0.05), hips=(0, 0, -10), spine=(6, 0, -8), head=(-6, 0, 12), handR=(-0.46, -0.28, 1.12), haftR=(-0.45, 0.15, 1), handL=(0.36, -0.36, 1.10), haftL=(0.3, -0.3, 1), footL=(0.03, -0.14, 0), footR=(-0.05, 0.14, 0), stepR=(0, 0, -22), kneeL=(0.4, -1, 0), kneeR=(-0.6, -1, 0))
def steps(move, k=1.0):
    """A shooter's or a caster's legs: the weight goes back, one foot is lifted and set down in front, and the body follows it."""
    lead = lambda y, z, tip=0: dict(footL=(0.05, y * k, z), stepL=(tip, 0, 0))
    return moves.amend(move, {1: dict(root=(0, 0.06, -0.12), hips=(-3, 0, -6), **lead(-0.06, 0)), 2: dict(root=(0, 0.10, -0.05), hips=(-6, 0, -8), **lead(-0.16, 0.10, -16)), 3: dict(root=(0, 0.02, -0.04), hips=(0, 0, -4), **lead(-0.34, 0.06, -14)), 4: dict(root=(0, -0.18, -0.13), hips=(9, 0, 6), footR=(-0.04, 0.08, 0.05), stepR=(24, 0, 0), **lead(-0.38, 0)), 5: dict(root=(0, -0.20, -0.15), hips=(10, 0, 7), footR=(-0.04, 0.08, 0.06), stepR=(26, 0, 0), **lead(-0.38, 0)), 6: dict(root=(0, -0.10, -0.08), hips=(4, 0, 2), footR=(-0.04, 0.06, 0.02), stepR=(10, 0, 0), **lead(-0.24, 0.03))})


def waddle(guard, **more): return {**guard, "hips": (4, 0, 0), "footL": (0.02, 0, 0), "footR": (-0.02, 0, 0), **more}
def grown(f, guard, attack, going=None, stride=0.36, lift=0.20, sway=3.4, bounce=0.050, lean=8, breath=1.8, way=None, thick=0.30, heavy=1.3, puffs=1.0, arms=0.12, first=0):
    """Its moves: it rolls from foot to foot, and every squad mate falls another way."""
    beasts.settled(f, guard, going or waddle(guard), attack, breath, stride, lift, sway, bounce, lean, arms, thick=thick, heavy=heavy); spores(f, 0.30, seed=f.w); f.moves["die"] = sinks(down(f, guard, thick, way, first), big=puffs); return f


def grove(a, b, c, wide=0.86, **k): c_ = card(a, b, c); return {**c_, "who": [(v, p, y, (wide * at[0], *at[1:])) for v, p, y, at in c_["who"]], "team": 0x2f7f8f, "lens": 166, "close": 0.32, "look": (0.0, -0.05, 1.06), "from": (0.0, -7.0, 1.22), **k}
