"""Heads, bodies, paws and tails of the Gnawers: brown rats, black rats, old grey ones and pale ones from the deep sewers, sculpted after the real animals and set on two legs."""
from beasts import *
from clay import egg, limb, melt, carve, crease, pool, mirror
from heads import linear
from fishes import eye_ball, thin, mottle, outward
import kit

SCULPT = 3  # count up after a change to the shapes: finished ones are kept until their key changes
# In centimetres of the head, the nose towards -Y. `snout`: (y, z, radius) from the brow to the nose. `pads`: the cheeks the whiskers stand on. `jaw`: how far the mouth is open.
# `ear`: root, how far it stands out, length, width, how far it turns forward. `eye`: x, y, z, radius. `lid`: how far the upper lid hangs over it.
RAT_ = dict(skull=(6.2, 8.4, 6.2), cheek=(4.3, -1.8, -2.2, 3.7, 5.2, 4.6), snout=((-3.5, 0.6, 5.2), (-8.0, -0.7, 4.3), (-12.0, -1.9, 3.4), (-14.6, -2.7, 2.55)), pads=(1.75, -12.6, -3.5, 2.1, 2.7, 2.1), jaw=1.3, brow=1.1, eye=(4.75, -5.2, 2.6, 1.55), gaze=(0.72, -1, 0.06), lid=0.30, iris=0x2a120a,
            ear=((5.0, 2.2, 5.6), 3.2, 6.0, 3.5, 0.35), torn=0, neck=(5.8, 7.2, 8.4), eye_at=(4.75, -5.2, 2.6), throat=((0, 4, -2), (0, 8, -9), (0, 9.5, -16)), part=0, folds=0.0, beady=None, long=1, wide=1)
BROWN = {**RAT_, "skull": (6.8, 8.6, 6.4), "cheek": (4.9, -1.8, -2.4, 4.1, 5.4, 4.9), "snout": ((-3.5, 0.5, 5.6), (-7.8, -0.8, 4.8), (-11.4, -1.9, 3.9), (-13.6, -2.6, 3.0)), "pads": (2.0, -11.6, -3.5, 2.4, 2.9, 2.4), "ear": ((5.4, 2.2, 5.4), 3.0, 5.0, 3.1, 0.30), "brow": 1.30, "lid": 0.26}
BLACK = {**RAT_, "skull": (5.8, 8.3, 6.2), "snout": ((-3.5, 0.7, 4.8), (-8.6, -0.6, 3.8), (-13.2, -1.9, 2.9), (-16.0, -2.7, 2.15)), "pads": (1.55, -13.9, -3.4, 1.8, 2.6, 1.8), "ear": ((4.6, 2.0, 5.8), 3.8, 7.6, 4.3, 0.40), "eye": (4.45, -5.4, 2.9, 1.75), "lid": 0.16}
OLD = {**RAT_, "cheek": (4.2, -1.6, -2.6, 3.3, 5.0, 4.2), "brow": 1.15, "lid": 0.20, "torn": 1, "iris": 0x4a2c12, "eye": (4.65, -5.3, 2.4, 1.45)}
PALE = {**RAT_, "skull": (6.0, 8.2, 6.6), "snout": ((-3.5, 0.6, 5.1), (-7.6, -0.6, 4.2), (-11.0, -1.8, 3.4), (-13.2, -2.6, 2.6)), "pads": (1.75, -11.3, -3.4, 2.1, 2.6, 2.1), "ear": ((4.9, 2.2, 5.8), 3.5, 6.6, 3.9, 0.30), "iris": 0x9c1c20, "lid": 0.22}
KIN = (BROWN, BLACK, OLD, PALE)
# coat, dark back, pale front, bare skin
COATS_ = ((0x6e5638, 0x3e2e20, 0xa8977c, 0xb8857a), (0x38322f, 0x1e1a1a, 0x6e6660, 0x8e6460), (0x77736c, 0x4a4845, 0xaca69a, 0xa88078), (0xc2b294, 0x9a8868, 0xdcd2bc, 0xd09a90))


def goggles(h, mat, k=1.0):
    """Two rings of brass round the eyes, on a strap."""
    ex, ey, ez, er = h.f["eye"]; gx, gy, gz = h.f["gaze"]; u = V((gx, gy, gz)).normalized(); r = (er + 0.50) * k; return [[aim(R.flat([lathe([(r * 0.86, 0.0), (r, 0.0), (r * 1.06, er * 0.55), (r * 0.96, er * 0.80), (r * 0.84, er * 0.70)], mat, 32, raw=True), lathe([(0.0, er + 0.14), (r * 0.40, er + 0.05), (r * 0.70, er * 0.88), (r * 0.88, er * 0.64)], glass_(), 28)]), (x * (ex + u.x * 0.2), ey + u.y * 0.2, ez), (x * u.x, u.y, u.z)) for x in (-1, 1)], tube([(0.6 * x, ey - 2.4 + abs(x) * 0.25, ez + 0.7) for x in (-3.4, -1.5, 0, 1.5, 3.4)], [(0.5, 0.3)] * 5, mat, seg=8, side=(0, 0, 1)), *[tube([(x * (ex + 1.6), ey + 1.0, ez + 0.2), (x * 7.6, 0.5, 2.4), (x * 6.6, 5.0, 3.0), (0, 10.4, 3.2)], [(0.9, 0.25)] * 4, leather(0x3a2a1e), seg=8, side=(0, 0, 1)) for x in (-1, 1)]]


def glass_():
    if "ratglass" not in kit._paints: t = kit.Nodes("ratglass"); o = t.out; o.inputs["Base Color"].default_value = kit.rgb(0x20261f); o.inputs["Roughness"].default_value = 0.22; o.inputs["Alpha"].default_value = 0.72; kit._paints["ratglass"] = t.m
    return kit._paints["ratglass"]


def smoke_(hex, alpha=0.20):
    """Thin smoke one can see through."""
    k = ("smoke", hex, alpha)
    if k not in kit._paints: t = kit.Nodes("smoke"); o = t.out; o.inputs["Base Color"].default_value = kit.rgb(hex); o.inputs["Roughness"].default_value = 1.0; o.inputs["Alpha"].default_value = alpha; kit._paints[k] = t.m
    return kit._paints[k]


def cowl_(mat, seed=0, size=0.0147, open_=1.0, tip=1.0):
    """A hood of sewn cloth for a rat's head, in centimetres of the head: loose over the skull, a limp point behind, wide on the shoulders. The ears push through."""
    k = open_; o = garment([(0.112, 0.004, 0.004, 0.070 * tip, 0.0, 0.0), (0.108, 0.034, 0.040, 0.052 * tip, 0.2, 0.0), (0.094, 0.066, 0.074, 0.026, 0.4, 0.12 * k), (0.074, 0.083, 0.089, 0.014, 0.5, 0.55 * k), (0.035, 0.096, 0.097, 0.010, 0.5, 0.80 * k), (-0.03, 0.104, 0.098, 0.012, 0.6, 0.80 * k), (-0.09, 0.108, 0.106, 0.010, 0.8, 0.62 * k), (-0.12, 0.126, 0.124, 0.014, 1.0, 0.40 * k), (-0.150, 0.150, 0.138, 0.024, 1.2, 0.34 * k)], mat, k=130, seed=seed, fold=0.045, count=7, rag=0.012, curl=0.05); o.data.transform(Matrix.Scale(100, 4)); o.modifiers[0].thickness = 0.55; return o


def muzzle_rag(mat, seed=0):
    """A cloth tied over the nose against the smell."""
    o = tube([(0, -5.0, -1.4), (0, -8.4, -1.9), (0, -11.8, -2.6), (0, -14.2, -3.2), (0, -15.8, -3.5)], [(6.7, 5.0), (6.0, 4.8), (5.1, 4.1), (4.2, 3.3), (2.4, 1.9)], mat, seg=40, n=5, side=(1, 0, 0)); P = np.array([v.co[:] for v in o.data.vertices]); d = np.array([0.30 * noise.noise(V(q) * 0.45 + V((seed, 0, 0))) + 0.62 * abs(math.sin(0.95 * q[1] - 0.7 * q[2] + 0.35 * abs(q[0]) + 1.5 * noise.noise(V(q) * 0.22 + V((seed, 3, 0))))) ** 0.7 for q in P])[:, None]; P += d * (P - np.array((0, 0, -2.4))) / np.maximum(np.linalg.norm(P - np.array((0, 0, -2.4)), axis=1, keepdims=True), 1); o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); return [o, *[tube([(x * 6.4, -5.4, -1.2), (x * 8.8, 0, -0.6), (x * 7.2, 6.0, -1.0), (0, 10.0, -1.4)], [(1.3, 0.3)] * 4, mat, seg=8, side=(0, 0, 1)) for x in (-1, 1)], tube([(0, -7.6, -5.2), (0.6, -8.4, -8.0), (0.2, -8.0, -10.6), (-0.4, -7.6, -12.6)], [(4.6, 1.1), (3.9, 0.6), (2.2, 0.45), (0.3, 0.2)], mat, seg=20, n=5, side=(1, 0, 0))]  # the corner of the cloth hangs under the chin


def ear_(M, f):
    """A round, thin, bare ear: a shallow bowl. Gives the ear itself and the hollow in it."""
    a, out, tall, wide, turn_ = f["ear"]; a = np.array(a, np.float32); up = np.array((out, 0.8, tall), np.float32); mid = a + up * 0.56; u = up / np.linalg.norm(up); n = np.array((0.42, -1, 0.10), np.float32) + np.array((0.0, 0, -0.1), np.float32); n = n - u * (n @ u); n = n / np.linalg.norm(n); s = np.cross(u, n); q = M - mid; h = np.linalg.norm(up) * 0.58; x, y, z = q @ s, q @ n, q @ u; w = wide * (1 - 0.16 * z / h); r = np.sqrt((x / w) ** 2 + (z / h) ** 2)
    bowl = y + 1.35 - 1.5 * np.clip(r, 0, 1.3) ** 2; d = np.maximum(np.abs(bowl) - 0.30, (r - 1) * min(w.min(), h) * 0.9); root = limb(M, [a - u * 1.5, a + u * 1.6 - n * 0.5], (2.5, 1.7)); return melt(d, root, 1.1), r, y


def lips(f):
    """The line of the mouth on the right half: from under the nose, round the cheek pads, back to the corner."""
    y, z, r = f["snout"][-1]; px, py, pz, *pr = f["pads"]; return [(0, y - r * 0.55, z - r * 0.95), (px * 0.95, py - pr[1] * 0.62, pz - pr[2] * 0.72), (px + pr[0] * 0.72, py + 0.6, pz - pr[2] * 0.78), (px + pr[0] * 0.95, py + 3.2, pz - pr[2] * 0.52), (px + pr[0] * 1.06, py + 5.0, pz - pr[2] * 0.25)]


def rat_shape(P, f):
    M = mirror(P); S = f["snout"]; yT, zT, rT = S[-1]; px, py, pz, *pr = f["pads"]; cx, cy, cz, *cr = f["cheek"]; o = f["jaw"]
    d = melt(egg(M, (0, 1.5, 2.2), f["skull"]), limb(M, [(0, y, z) for y, z, _ in S], [r for *_, r in S], flat=((1, 0, 0), 0.94)), 3.2); d = melt(d, egg(M, (cx, cy, cz), cr), 2.4); d = melt(d, egg(M, (px, py, pz), pr), 1.2)
    ex, ey, ez, er = f["eye"]; b = f["brow"]; d = melt(d, thin(M, [(ex - 3.0, ey - 1.4, ez + er * 0.65), (ex - 0.3, ey - 0.6, ez + er * 1.05), (ex + 1.0, ey + 2.4, ez + er * 0.75)], (b * 0.8, b, b * 0.6)), 1.5); d = carve(d, limb(M, [(ex - 1.2, ey - 3.0, ez - 1.2), (ex - 0.4, ey - 6.0, ez - 2.4)], (1.0, 0.5)), 1.8)  # hollow before the eye
    line = lips(f); jaw = limb(M, [(0, 1.0, cz - 3.8), (0, py + 4.5, pz - pr[2] * 0.95 - o * 0.45), (0, py - pr[1] * 0.15, pz - pr[2] * 1.05 - o)], (4.0, 2.9, 1.55), flat=((1, 0, 0), 1.05)); d = carve(d, thin(M, [(p[0] * 0.55, p[1] + 0.8, p[2] - 0.35 - 0.35 * o * (1 - i / 5)) for i, p in enumerate(line)], (0.85, 0.75, 0.55, 0.35, 0.12)), 0.35)
    if f["part"] == 2: return np.maximum(melt(jaw, limb(M, [(0, 1.0, cz - 3.6), (0, 4.0, cz - 1.5)], (3.6, 3.2)), 1.0), M[:, 2] - np.interp(-M[:, 1], [-p[1] for p in line[::-1]], [p[2] - 0.35 for p in line[::-1]]))
    d = melt(d, jaw, 0.55) if not f["part"] else carve(d, limb(M, [(0, py + 5.5, pz - pr[2] * 1.3), (0, yT - 0.5, zT - rT * 1.35)], (2.6, 1.9)), 0.4)
    d = carve(d, thin(M, [(p[0] * 0.98, p[1], p[2] - 0.25 - 0.20 * o * (1 - i / 4)) for i, p in enumerate(line)], (0.55 + 0.15 * o, 0.45 + 0.15 * o, 0.36, 0.22, 0.08)), 0.25)
    d = crease(d, limb(M, [(0, yT - rT, zT + rT * 0.1), (0, yT - rT * 0.7, zT - rT)], (0.05, 0.05)), 0.22, 0.45)  # the split upper lip
    for k in (0, 1, 2): d = crease(d, thin(M, [(px + pr[0] * 0.8, py - 1.6, pz + 0.7 - 0.75 * k), (px + pr[0] * 1.02, py + 1.8, pz + 0.9 - 0.85 * k)], (0.05, 0.05)), 0.16, 0.12)  # rows of whiskers
    q = np.linalg.norm(M - np.array((ex, ey, ez), np.float32), axis=1); u = np.array(f["gaze"], np.float32); u = u / np.linalg.norm(u); away = (M - np.array((ex, ey, ez), np.float32)) @ u; over = M[:, 2] - ez; d = melt(d, q - er - 0.36, 0.8); d = np.maximum(d, -np.maximum(np.maximum(q - er - 0.8, er * 0.34 - away), (over + f.get("sad", 0.22) * (M[:, 0] - ex)) - er * (1 - 2 * f["lid"]))); d = np.maximum(d, -(q - er + 0.02)); d = crease(d, np.abs(q - er - 0.95), 0.20, 0.15)
    d = melt(d, limb(M, f["throat"], f["neck"]), 3.2)
    if f["folds"]: d = d - f["folds"] * np.clip(q - er - 1.2, 0, 1) * (0.9 * np.maximum(0, np.sin(1.25 * M[:, 1] + 0.55 * M[:, 2] + 0.9 * np.sin(0.5 * M[:, 2] + 0.3 * M[:, 0]))) ** 2 * np.clip((M[:, 1] + 3) / 4, 0, 1) + 0.35 * np.maximum(0, np.sin(1.9 * M[:, 1] - 1.2 * M[:, 2])) ** 3)  # loose bare skin in folds
    near_ = M[:, 2] > f["ear"][0][2] - 4
    if near_.any():
        k = np.full(len(P), 9.0, np.float32); e, r, y = ear_(M[near_], f)
        if f["torn"]: R = P[near_]; e = np.where(R[:, 0] > 0, np.maximum(e, 1.5 - np.linalg.norm((R - (f["ear"][0][0] + f["ear"][1] + 1.6, 1.8, f["ear"][0][2] + f["ear"][2] * 0.72)) * (1, 0.25, 1), axis=1)), np.maximum(e, 0.9 - np.linalg.norm((R + (f["ear"][0][0] + f["ear"][1] * 0.4, 0, 0) - (0, 1.8, f["ear"][0][2] + f["ear"][2])) * (1, 0.25, 1), axis=1)))
        k[near_] = e; d = melt(d, k, 0.9)
    return d


def bare_(M, f):
    """1 where a rat has no fur: ears, the pad of the nose, the rim of the lips."""
    y, z, r = f["snout"][-1]; a, out, tall, *_ = f["ear"]; e = np.clip((M @ np.array((0.45, 0, 1.0)) - (a[0] * 0.45 + a[2] + 1.9)) * 0.9, 0, 1) * (M[:, 1] > -3.5); n = np.clip(1.5 - np.linalg.norm((M - np.array((0, y - r * 0.62, z + r * 0.30))) / (r * 0.62, r * 0.55, r * 0.48), axis=1) * 1.05, 0, 1); return e, np.clip(n * 3, 0, 1)


def rat_tint(P, f):
    M = mirror(P); to = lambda C, hue, k: C + (hue - C) * np.clip(k, 0, 1)[:, None]; coat, dark, pale, pink = (linear(h) for h in f["coat"]); x, y, z = M.T; w = mottle(P, 9.0, 3); px, py, pz, *pr = f["pads"]; S = f["snout"]
    C = np.tile(coat * 0.85, (len(P), 1)); C = to(C, dark, np.clip((z - 3.5 + w) / 3, 0, 1) * np.clip((4.6 - x) / 2, 0, 1)); mid = np.interp(-y, [-s[0] for s in S], [s[1] - s[2] * 0.55 for s in S]); C = to(C, pale, (mid - z + 0.6 * w) * 0.7 + 0.1); e, n = bare_(M, f)
    C = to(C, pink * (0.92 + 0.12 * w[:, None]), e); C = to(C, pink * (1.02, 0.80, 0.78), n); line = thin(M, lips(f), (0.05,) * 5); C = to(C, pink * (0.62, 0.42, 0.40), 1.1 - np.maximum(line, 0) * 1.6); C = to(C, linear(0x1c0a08), 1.0 - np.maximum(thin(M, [(p[0] * 0.55, p[1] + 1.0, p[2] - 0.6) for p in lips(f)], (0.55, 0.5, 0.3, 0.1, 0.05)), 0) * 3)
    ex, ey, ez, er = f["eye"]; q = np.linalg.norm(M - np.array((ex, ey, ez)), axis=1); C = to(C, linear(0x120c0a), np.exp(-np.maximum(q - er - 0.30, 0) * 2.4)); r = S[-1][2]; nostril = np.linalg.norm((M - np.array((r * 0.42, S[-1][0] - r * 0.96, S[-1][1] + r * 0.18))) / (0.42, 0.7, 0.32), axis=1); C = to(C, linear(0x1a0808), 1.7 - nostril); C = to(C, dark, (np.clip(1 - np.abs(py - y) / 3.2, 0, 1) * np.clip(1 - np.abs(M[:, 2] - pz) / 2.0, 0, 1) * (np.sin(y * 2.9) * np.sin((z - 0.1 * y) * 3.8) > 0.55)) * 0.8)
    return np.clip(C * (1 + 0.10 * np.sin(P @ (3.1, 1.9, 2.3)) * np.sin(P @ (-1.7, 2.9, 1.8)))[:, None], 0, 1)


def rat_head(f, spec, coat, at, size=0.0150, whiskers=9, fuzz=1.0, count=1.0, wet=False, tusks=1.0, tongue=False):
    """Sculpts a rat's head and seats it: skin, eyes, fur, whiskers and yellow front teeth. `tongue`: for a mouth that opens wide, or one looks at a bare jaw."""
    f_ = {**spec, "coat": coat, "cut": SCULPT}; f_["eye_at"] = f_["eye"][:3]; S = f_["snout"]; y, z, r = S[-1]; a, out, tall, wide, _ = f_["ear"]; top = a[2] + tall + 2.2; side = a[0] + out + wide + 1.5; h = Head(f_, V(at), size, rat_shape, rat_tint, ((-side, y - r - 1.6, min(-18 if f_["throat"][-1][2] < -10 else -13, f_["throat"][-1][2] - 2)), (side, max(17, f_["throat"][-1][1] + f_["neck"][-1] * 0.6), max(top, 10.5))), eyes=False, rough=0.15); ex, ey, ez, er = f_["eye"]; gx, gy, gz = f_["gaze"]; h.add([eye_ball((q * ex, ey, ez), er, (q * gx, gy, gz), f_["iris"], 0.86 if f_["iris"] != 0x9c1c20 else 0.42) for q in (-1, 1)])
    h.F = outward(h.V, h.F); h.N = normals(h.V, h.F)
    ivory = paint(0xd8a850, kind="bone", rough=0.28); px, py, pz, *pr = f_["pads"]; o = f_["jaw"]; c = V((0, y - r * 0.28, z - r * 0.92)); low = V((0, py - pr[1] * 0.62, pz - pr[2] * 0.95 - o + 0.4)); h.add([tube([c + V((q * 0.52, 0.8, 0.8)), c + V((q * 0.52, -0.05, -0.8)), c + V((q * 0.46, 0.25, -2.3 * tusks))], [(0.50, 0.34), (0.50, 0.32), (0.46, 0.10)], ivory, seg=10, side=(1, 0, 0), n=4) for q in (-1, 1)]); up = len(h.parts); h.add([tube([low + V((q * 0.36, 0.5, -0.6)), low + V((q * 0.36, 0.1, 0.5)), low + V((q * 0.30, 0.3, 1.5 * tusks))], [(0.34, 0.26), (0.34, 0.24), (0.30, 0.08)], ivory, seg=8, side=(1, 0, 0), n=4) for q in (-1, 1)]); h.low = h.parts[up:]
    if f_["part"] == 1:
        j = {**f_, "part": 2}; V_, F_, C_ = clay.sculpt(lambda P: rat_shape(P, j), (-9, y - 2, -14), (9, 8, 1), 0.16 if kit.fine else 0.34, ("ratjaw", j), lambda P: rat_tint(P, j)); top = lambda yy: (lambda m: V_[m][:, 2].max() if m.any() else low.z)((np.abs(V_[:, 0]) < 0.7) & (np.abs(V_[:, 1] - yy) < 0.9))
    if tongue and f_["part"] == 1:  # the floor of the mouth is red, and a tongue lies on it
        N_ = normals(V_, outward(V_, F_)); C_ = np.where(((N_[:, 2] > 0.55) & (V_[:, 1] > low.y + 0.6))[:, None], linear(0x8a3a44), C_); h.low.append(h.add(tube([V((0, low.y + d, top(low.y + d) + 0.12)) for d in (1.2, 3.2, 5.6, 8.0)], [(0.75, 0.22), (1.15, 0.30), (1.35, 0.32), (1.35, 0.30)], paint(0xd07880, kind="skin", rough=0.25), seg=12, side=(1, 0, 0), n=5)))
    if f_["part"] == 1: h.low.append(h.add(solid(V_, F_, paint(0xffffff, kind="skin", tint=True, grain=0.15), tint=C_)))
    if count == 0: f.head_ = h; return h
    line = np.array([p for p in clay.curve([(*p, 0) for p in lips(f_)], 6)])[:, :3]; eye = np.array((ex, ey, ez))
    def open_(p): M = mirror(p); e, n = bare_(M, f_); return np.clip((np.linalg.norm(M - eye, axis=1) - er - 0.55) * 1.6, 0, 1) * (1 - e) * (1 - n) * np.clip(np.min(np.linalg.norm(M[:, None] - line[None], axis=2), 1) * 1.8 - 0.7, 0, 1) if len(M) < 60000 else np.concatenate([open_(q) for q in np.array_split(p, len(p) // 40000 + 1)])
    mid = lambda p: np.interp(-p[:, 1], [-s[0] for s in S], [s[1] - s[2] * 0.55 for s in S]); under = lambda p: np.clip((mid(p) - p[:, 2]) * 0.8 + 0.2, 0, 1); crown = lambda p: np.clip((p[:, 2] - 3.2) / 3, 0, 1) * np.clip((5 - np.abs(p[:, 0])) / 2, 0, 1); long = lambda p: np.interp(-p[:, 1], (-6, 2, 8, 14), (1.0, 0.72, 0.42, 0.22)) * (1 - 0.55 * np.clip((p[:, 2] - 6.5) / 2, 0, 1)); lie = lambda p: np.stack([p[:, 0] * (0.05 + 0.03 * (p[:, 1] > -8)), 0 * p[:, 0] + 1.0, -0.50 * (p[:, 2] < 1) + 0.05], 1)
    grow = dict(size=long, lift=0.20 if not wet else 0.08, stiff=0.35, thick=0.050, clump=0.5 if not wet else 0.85, group=12 if not wet else 22, steps=5); [h.grow(hair_paint(hue), int(n * count), l * fuzz, lambda p, m, k=k: open_(p) * np.clip(k(p), 0, 1) + 1e-6, lie, seed=5 + i, **grow) for i, (hue, n, l, k) in enumerate(((coat[0], 30000, 3.4, lambda p: 1 - 0.85 * np.maximum(under(p), crown(p))), (coat[1], 16000, 3.8, crown), (coat[2], 15000, 3.2, under)))]
    fine = kit.fine; bristle = paint(0xc8c0b0, kind="bone") if sum(((coat[0] >> s) & 255) for s in (0, 8, 16)) < 480 else paint(0x5a4c40, kind="bone"); rnd = random.Random(int(px * 100)); h.add([tube([(q * (px + pr[0] * 0.85), py - 1.2 + 0.8 * (i % 3), pz + 0.8 - 0.75 * (i // 3)), (q * (px + 4.6), py - 1.6 + 1.4 * (i % 3), pz + 1.5 - 1.6 * (i // 3) + rnd.uniform(-0.4, 0.4)), (q * (px + 8.4 + rnd.uniform(-1, 1)), py + 1.0 + 1.6 * (i % 3), pz + 0.6 - 2.9 * (i // 3))], [0.075 if fine else 0.15, 0.055 if fine else 0.11, 0.015], bristle, seg=5, n=5) for i in range(whiskers) for q in (-1, 1)])
    f.head_ = h; return h


# ---------------------------------------------------------------- the body: narrow shoulders, a round belly, big haunches and long bare feet that stand on their toes

RATTY = dict(hip=(0.080, 0.020, 0.600), spine=(0, 0.02, 0.70), chest=(0, 0.007, 0.82), neck=(0, -0.050, 0.975), head=(0, -0.110, 1.00), shoulder=(0.150, 0.0, 0.945), elbow=(0.285, 0.03, 0.765), wrist=(0.385, -0.05, 0.60), knee=(0.130, -0.105, 0.375), ankle=(0.120, 0.080, 0.130), toe=(0.140, -0.105, 0.026))
TAILS = [(0, 0.10, 0.64), (0.03, 0.27, 0.40), (0.08, 0.45, 0.22), (0.16, 0.66, 0.13), (0.27, 0.84, 0.16)]


def rat_body(P, J, fat=1.0):
    M = mirror(P); s, e, w, h, k, an, toe = (np.array(J[n]) * 100 for n in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle", "toe")); q = fat
    d = pool(egg(M, (0, 3.5, 62), (13 * q, 12 * q, 11)), egg(M, (0, -0.5, 73), (13 * q, 13 * q, 12)), egg(M, (0, 1.5, 88), (11.8, 10.6, 11.5)), k=6); d = melt(d, limb(M, [(0, 2, 92), (0, -4, 98), (0, -10, 101)], (10, 9.0, 8.0)), 4); d = melt(d, limb(M, [(4, 0, 95), s + (-1, 0, 0)], (6, 5.4)), 3)
    a, b = e - s, w - e; d = melt(d, pool(egg(M, s + (0.5, 0, -0.5), (5.6, 6.0, 6.2)), limb(M, [s, s + a * 0.5, e], (4.9, 4.5, 3.3)), limb(M, [e, e + b * 0.3, w + b * 0.05], (3.3, 3.9, 2.0)), k=1.6), 2.5); t = k - h
    leg = pool(egg(M, h + t * 0.38 + (1.0, 1.5, 0), (7.6, 9.6, 11.5), (-28, 0, 0)), limb(M, [h, h + t * 0.6, k], (8.6, 7.8, 4.9)), limb(M, [k, k + (an - k) * 0.35 + (0, 1.2, 0), an], (4.8, 4.4, 2.1)), k=2.5); leg = melt(leg, egg(M, an + (0, 1.0, 0.4), (2.3, 2.7, 2.8)), 1.2); u = toe - an
    foot = limb(M, [an, an + u * 0.55 + (0, 0, 0.5), toe + (0, 1.0, 0.6)], (2.2, 2.3, 2.5), flat=((1, 0, 0), 1.35)); foot = melt(foot, melt(*(pool(*[limb(M, [toe + (x * 0.75, 1.5, 0.5), toe + (x * 1.15, -3.0 + abs(x) * 0.5, 1.4), toe + (x * 1.35, -6.4 + abs(x) * 0.75, -0.9)], (1.25, 1.15, 0.85)) for x in xs], k=0.35) for xs in ((-3.2, -1.05), (1.05, 3.2))), 0.35), 1.2)
    return melt(d, melt(leg, np.maximum(foot, 0.3 - M[:, 2]), 1.6), 3.2)


def nude(w, rig, fat=1.0, worn=None, size=1.0, grips=(1.4, 1.4), curl=(None, None), gloves=None, tail=True, length=0.030):
    """A rat with nothing on: fur, bare paws with claws, tail, head. `worn(points)`: 1 where clothes will lie and no fur grows."""
    coat = COATS_[w]; hue, dark, pale, pink = (linear(h) for h in coat); f = Body(rig); g = rig; f.w = w; f.size = size; f.spill = 0.62; few = 1 if kit.fine else 3; thick = 0.0013 if kit.fine else 0.0036; g.build = (1.0, 1.0, 0.0); bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")]; g.fat.update(pelvis=1.6, spine=1.6, chest=1.6, neck=1.2, thighL=1.3, thighR=1.3)
    P_, F_, _ = clay.sculpt(lambda P: rat_body(P, RATTY, fat), [-48, -26, 0], [48, 26, 112], 0.7 if kit.fine else 1.3, ("rat", SCULPT, fat, sorted(RATTY.items()))); P_ = P_ * 0.01; F_ = outward(P_, F_); N_ = normals(P_, F_); P_ = P_ - N_ * 0.013 * (np.clip(worn(P_), 0, 1)[:, None] if worn else 0)  # under clothes the body gives way
    back = lambda p, n: np.clip(n[:, 1] * 1.6 + 0.15, 0, 1) * (p[:, 2] > 0.5) * (np.abs(p[:, 0]) < 0.2); front = lambda p, n: np.clip(-n[:, 1] * 2.2 - 0.6, 0, 1) * (np.abs(p[:, 0]) < 0.12) * (p[:, 2] > 0.5); paw = lambda p: np.clip((0.115 - p[:, 2]) / 0.03, 0, 1); wrist = lambda p: np.clip((np.abs(p[:, 0]) - 0.355) / 0.02, 0, 1); m = mottle(P_, 0.09, w)[:, None]; b, c, d = back(P_, N_)[:, None], front(P_, N_)[:, None], np.maximum(paw(P_), wrist(P_))[:, None]
    C = hue * 0.8 * (1 + 0.14 * m); C = C + (dark - C) * b * 0.9; C = C + (pale - C) * c * 0.9; C = C + (pink * (0.95 + 0.12 * m) - C) * d; skin = f.skin(bones, solid(P_, F_, paint(0xffffff, kind="skin", tint=True, grain=0.25), tint=np.clip(C, 0, 1))); bare = lambda p: (1 - (np.clip(worn(p), 0, 1) if worn else 0)) * (1 - paw(p)) * (1 - wrist(p)) + 1e-7
    grow = dict(flow=lambda p: np.stack([0.3 * p[:, 0], 0 * p[:, 0] + 0.35, 0 * p[:, 0] - 1], 1), size=lambda p: np.interp(p[:, 2], (0.10, 0.25, 0.5), (0.35, 0.6, 1.0)) * np.interp(np.abs(p[:, 0]), (0.2, 0.36), (1.0, 0.5)), thick=thick, clump=0.55, group=14, stiff=0.4, steps=5 if kit.fine else 4); [f.skin(bones, fur(skin, hair_paint(h), n // few, length * l, lift=0.24, where=lambda p, n_, k=k: bare(p) * np.clip(k(p, n_), 0, 1), seed=i + 1, **grow), whole=True) for i, (h, n, l, k) in enumerate(((coat[0], 60000, 1.0, lambda p, n: 1 - 0.85 * np.clip(back(p, n) + front(p, n), 0, 1)), (coat[1], 26000, 1.2, back), (coat[2], 16000, 1.15, front)))]
    claw = paint(0x4a3c34, kind="bone", rough=0.3)
    for i, s in enumerate("RL"):
        f.on(f"hand{s}", hand(g, s, gloves, grips[i], curl[i], size=0.94, hex=None if gloves else coat[3], long=1.25, thick=0.80)); m_ = axes(g, s) @ Matrix.Scale(HAND * 0.94, 4); toe = V(g.bones[f"foot{s}"][2]); f.on(f"foot{s}", [spike(toe + V((x * 0.0135, -0.066 + abs(x) * 0.0075, -0.006)), (x * 0.06, -1, -0.45), 0.024, 0.0050, claw) for x in (-3.2, -1.05, 1.05, 3.2)])
        if not gloves:
            for pts, _ in heads.finger_lines(grips[i], curl[i], 0.0, 1.25)[:4]: a, b_ = V(pts[-2]), V(pts[-1]); f.on(f"hand{s}", spike(m_ @ b_, m_.to_3x3() @ (b_ - a), 0.020, 0.0042, claw))
    if tail:
        for i in range(4): g.hang(f"tail{i}", "pelvis" if i == 0 else f"tail{i - 1}", TAILS[i], TAILS[i + 1], (52, 38, 28, 20)[i], 4, 0.03)
        line = [V(p) for p in spline([(0, 0.02, 0.665)] + TAILS, 22)]; n = len(line); f.skin(["pelvis"] + [f"tail{i}" for i in range(4)], tube(line, [0.027 * (1 - 0.80 * (i / (n - 1)) ** 0.8) * (1 + 0.035 * (i % 2)) for i in range(n)], paint(coat[3], kind="skin", grain=0.5, rough=0.6), seg=12, n=1))
    f.pelt = skin; return f


def garment(rows, mat, open_=None, k=110, seed=0, fold=0.035, count=8, thick=0.009, rag=0.0, curl=0.0):
    """Cloth round the body like `draped`, but open in front. Each row: (height, half width, half depth, middle y, depth of the folds, how far it stands open there in radians to each side)."""
    R = [np.array(r) for r in spline([(*r[:5], r[5] if len(r) > 5 else (open_ or 0.0)) for r in rows], 10)]; rnd = random.Random(seed); p = [rnd.uniform(0, 6.28) for _ in range(5)]; closed = open_ is None and all(len(r) < 6 for r in rows); Q = []; last = len(R) - 1
    for i, (z, w, d, y, a, o) in enumerate(R):
        for j in range(k):
            t = j / k if closed else j / (k - 1); q = 6.283 * t if closed else o + (6.283 - 2 * o) * t; edge = 0 if closed else math.exp(-min(t, 1 - t) * 26); x_, y_ = math.sin(q), -math.cos(q); f = math.cos(count * q + p[0] + 0.7 * math.sin(z * 9 + p[1])) + 0.5 * math.cos((2 * count - 3) * q + p[2] + 5 * z); m = 1 + fold * a * f * 0.7 + 0.075 * min(a, 1.4) * noise.noise(V((x_ * 3.4, y_ * 3.4 + seed, z * 7 + x_ * 2.5))) + 0.040 * min(a + 0.3, 1.4) * noise.noise(V((x_ * 8, y_ * 8 + seed, z * 17 + y_ * 6))) + curl * edge
            Q.append(V((x_ * w * m, y + y_ * d * m, z + (rag * (0.5 + 0.5 * math.sin(17 * q + p[3]) * math.sin(41 * q)) * (i == last)) - 0.10 * a * fold * f)))
    n = k if closed else k - 1; o = mesh(Q, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(last) for j in range(n)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = thick; P = np.array(Q); store(o.data, "weave", np.stack([np.arctan2(P[:, 0], -P[:, 1]) * 0.17, P[:, 2], P[:, 2] * 0], 1)); return o


def arm_cloth(f, mat, to=1.5, r=1.0, seed=0, cuff=None):
    """Sleeves on a rat's arms. `to`: 1 ends at the elbow, 2 at the wrist. Turned up at the end with `cuff`."""
    for i, s in enumerate("RL"):
        a, b, c = (joint(f, n + s) for n in ("arm", "fore", "hand")); at = lambda t: a.lerp(b, t) if t < 1 else b.lerp(c, t - 1); T = np.linspace(-0.10, to, 26); L = [at(t) for t in T]; R_ = [r * np.interp(t, (-0.1, 0.15, 0.6, 1.0, 1.35, 2.0), (0.060, 0.064, 0.058, 0.052, 0.049, 0.040)) * (1 + 0.045 * math.sin(t * 15 + seed + i) + 0.03 * math.sin(t * 31 + i)) for t in T]; o = tube(L, R_, mat, seg=28, n=1, round_ends=False); P = np.array([v.co[:] for v in o.data.vertices]); P += np.array([noise.noise(V(q) * 19 + V((seed, i, 0))) for q in P])[:, None] * np.array(N_of(P, L)) * 0.011; o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); f.skin(["chest", f"arm{s}", f"fore{s}"], o)
        if cuff: d = (at(to) - at(to - 0.06)).normalized(); f.skin([f"arm{s}", f"fore{s}"], tube([at(to) - d * 0.018, at(to) + d * 0.012], [R_[-1] * 1.16, R_[-1] * 1.13], cuff, seg=26, n=1, round_ends=False))


def N_of(P, L):
    """Outwards from a line."""
    L = np.array([p[:] for p in L]); q = P - L[np.argmin(np.linalg.norm(P[:, None] - L[None], axis=2), 1)]; return q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)


def breeches(f, mat, low=0.92, r=1.0, seed=0, tie=None):
    """Baggy short trousers that end under the knee, torn at the hem."""
    f.skin(["pelvis", "spine"], garment([(0.70, 0.150 * r, 0.146 * r, 0.02, 0.3), (0.63, 0.158 * r, 0.152 * r, 0.028, 0.6), (0.56, 0.146 * r, 0.140 * r, 0.030, 0.6), (0.52, 0.09, 0.09, 0.03, 0.3)], mat, seed=seed))
    for i, s in enumerate("RL"):
        h, k, a = (joint(f, n + s) for n in ("thigh", "shin", "foot")); at = lambda t: h.lerp(k, t) if t < 1 else k.lerp(a, t - 1); T = np.linspace(-0.05, low + 0.25, 22); L = [at(t) + V((0.004 if s == "L" else -0.004, 0.012 * max(0, 1 - t), 0)) for t in T]; R_ = [r * np.interp(t, (0, 0.35, 0.8, 1.0, 1.25), (0.098, 0.104, 0.080, 0.070, 0.062)) * (1 + 0.03 * math.sin(t * 13 + seed + i)) for t in T]; o = tube(L, R_, mat, seg=34, n=1, round_ends=False); P = np.array([v.co[:] for v in o.data.vertices]); P += np.array([noise.noise(V(q) * 13 + V((seed, i, 3))) + 0.6 * noise.noise(V(q) * 30) for q in P])[:, None] * N_of(P, L) * 0.013; o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); f.skin(["pelvis", f"thigh{s}", f"shin{s}"], o)
        if tie: c = at(low + 0.18); d = (k - a).normalized(); u = d.orthogonal().normalized(); n_ = d.cross(u); f.on(f"shin{s}", tube([c + (u * math.cos(q) + n_ * math.sin(q)) * R_[-1] * 1.02 for q in np.linspace(0, 6.283, 24)], [0.007] * 24, tie, seg=6, n=1))
