"""The faces, skin and fins of the sea people: heads sculpted after groupers, barracudas, scorpionfish, puffers, anglers and morays, so no two on a card are alike."""
from beasts import *
from clay import egg, limb, melt, carve, crease, pool, mirror, curve
from heads import linear
import kit

SCULPT = 13  # count up after a change to `fish_shape`: finished heads are kept until their key changes
# `snout`: (y, z, radius) from the brow to the upper lip. `jaw`: how far the lower jaw stands out before the upper, how low it hangs, how thick it is.
# `gape`: how far the mouth is open. `corner`: (y, how far it droops). `eye`: x, y, z, radius. `gaze`: where an eye looks. `gill`: how far the cover stands off.
FISH = dict(skull=(6.4, 8.8, 7.0), cheek=(4.6, -1.0, -2.2, 3.6, 6.2, 5.4), snout=((-4, 0.2, 5.8), (-8, -0.8, 5.0), (-11.5, -1.8, 4.1), (-13.5, -2.4, 3.4)), wide=1.16, jaw=(1.1, 0.0, 3.0), gape=0.7, corner=(-4.6, 2.3), lip=0.95, brow=1.25,
            eye=(4.9, -6.0, 3.0, 1.75), gaze=(0.62, -1, 0.02), iris=0xd8a02c, pupil=0.50, gill=1.0, neck=(7.0, 8.4, 9.2, 7.6), bumps=0.10, teeth=0, warts=0, beady=None, ear=None, eye_at=(4.9, -6.0, 3.0), skin=0x2a6a78, pale=0xc8d4c0, spots=0x16424e, coat="spots", throat=((0, 4, -3), (0, 8, -10), (0, 10.5, -16), (0, 14, -22)))
GROUPER = {**FISH, "skull": (6.8, 8.8, 7.2), "wide": 1.24, "jaw": (1.8, 0.0, 3.5), "gape": 0.25, "corner": (-4.2, 3.2), "lip": 1.15}
PIKE = {**FISH, "skull": (5.6, 9.4, 5.8), "cheek": (4.0, -1.0, -1.8, 3.0, 6.6, 4.4), "snout": ((-5, 0.4, 4.7), (-10, -0.6, 3.6), (-15.5, -1.6, 2.7), (-19, -2.1, 2.3)), "wide": 1.05, "jaw": (1.9, 0.1, 2.1), "gape": 0.9, "corner": (-5.5, 1.3), "lip": 0.55, "eye": (4.1, -6.8, 2.9, 1.75), "iris": 0xe0c050, "teeth": 1.7, "coat": "bars", "neck": (6.4, 7.6, 8.8, 7.4)}
ROCKFISH = {**FISH, "skull": (6.8, 8.4, 7.0), "snout": ((-4, 0.2, 6.0), (-8, -1.2, 5.2), (-11, -2.4, 4.3), (-12.6, -3.0, 3.6)), "wide": 1.22, "jaw": (1.4, 0.1, 3.4), "gape": 0.30, "corner": (-3.8, 3.4), "brow": 1.7, "eye": (4.8, -5.8, 3.4, 1.9), "iris": 0xd86a28, "warts": 1.0, "coat": "blotches", "bumps": 0.22}
WRASSE = {**FISH, "skull": (6.0, 8.6, 7.8), "snout": ((-4, 0.6, 5.6), (-8.5, -0.6, 4.6), (-12.5, -1.8, 3.4), (-14.5, -2.4, 2.8)), "wide": 1.04, "jaw": (0.6, 0.1, 2.5), "gape": 0.25, "corner": (-7.0, 0.7), "lip": 1.05, "brow": 0.9, "eye": (4.5, -5.6, 3.6, 1.6), "iris": 0xc08a3a, "coat": "lines"}
KINDS = (GROUPER, PIKE, ROCKFISH, WRASSE)
PUFFER = {**FISH, "skull": (7.4, 8.6, 7.4), "cheek": (6.8, -2.8, -3.0, 5.2, 6.2, 5.4), "snout": ((-4, -0.6, 6.0), (-8.5, -1.4, 4.4), (-12, -2.0, 2.9), (-14.5, -2.2, 2.2)), "wide": 1.05, "jaw": (0.1, 0.0, 1.9), "corner": (-10.5, 0.5), "gape": 0.45, "lip": 0.95, "eye": (5.8, -5.0, 3.8, 2.1), "coat": "spots"}
EEL = {**FISH, "skull": (5.2, 9.0, 5.6), "cheek": (3.8, -2.0, -1.6, 3.2, 7.0, 4.6), "snout": ((-5, 0.4, 4.7), (-10, -0.4, 3.8), (-15, -1.2, 3.0), (-18, -1.6, 2.4)), "wide": 0.96, "jaw": (0.5, 0.2, 2.2), "corner": (-3.5, 1.6), "gape": 1.0, "lip": 0.55, "brow": 0.9, "eye": (3.5, -9.0, 2.9, 1.2), "iris": 0xe0e4c0, "teeth": 1.5, "gill": 0.35, "coat": "blotches", "neck": (6.6, 7.4, 8.4, 7.2)}
ANGLER = {**FISH, "skull": (7.0, 8.4, 7.2), "cheek": (5.4, -2.0, -3.2, 4.4, 6.0, 5.8), "snout": ((-4, -0.6, 5.6), (-7.5, -1.6, 4.9), (-10.0, -2.4, 4.2)), "wide": 1.24, "jaw": (2.6, 1.2, 3.9), "gape": 1.25, "corner": (-1.8, 3.0), "lip": 0.6, "brow": 1.5, "eye": (4.6, -6.0, 3.3, 1.35), "iris": 0xcfe8d8, "pupil": 0.34, "teeth": 2.9, "coat": "blotches"}


TURTLE = {**FISH, "skull": (7.0, 9.0, 6.4), "cheek": (4.8, -0.6, -2.0, 4.0, 6.0, 4.8), "snout": ((-4, 0.2, 5.8), (-8, -0.6, 5.0), (-11.5, -1.4, 3.8), (-13.2, -2.0, 2.8)), "wide": 0.98, "jaw": (-0.5, 0.0, 2.8), "gape": 0.35, "corner": (-4.0, 1.5), "lip": 0.38, "brow": 1.8, "eye": (4.9, -5.8, 2.9, 1.55), "iris": 0x7a6430, "pupil": 0.72, "gill": 0.0, "bumps": 0.12, "coat": "blotches", "throat": ((0, 5, -2), (0, 10, -4), (0, 14, -5)), "neck": (6.8, 6.8, 6.4)}


def mottle(P, scale, seed=0):
    """Clouds without a pattern in them, about -1 to 1: many waves of different lengths in all directions."""
    r = np.random.default_rng(seed); D = r.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; return sum(np.sin(P @ (d * k / scale) + q) for d, k, q in zip(D, r.uniform(3.5, 9.5, 9), r.uniform(0, 6.283, 9))) / 2.6


def outward(V, F):
    """The triangles of a closed shape, turned so that they look out: hair grows that way. clay.surface has them the other way round."""
    return F if np.einsum("ij,ij->", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])) > 0 else F[:, ::-1]


def thin(P, pts, radii, far=4.0):
    """`limb` for small things: points well away from it only learn that they are far."""
    Q = np.array(pts, np.float32); r = max(radii) + far; k = np.all((P > Q.min(0) - r) & (P < Q.max(0) + r), 1); d = np.full(len(P), far, np.float32)
    if k.any(): d[k] = np.minimum(limb(P[k], pts, radii, 3), far)
    return d


def rim(f, low=False):
    """The line of a lip on the right half, from the middle of the mouth to its corner, and how thick the lip is there."""
    S = f["snout"]; yT, zT, rT = S[-1]; w = f["wide"]; out, drop, thick = f["jaw"]; yc, sag = f["corner"]; r = lambda y: np.interp(-y, [-s[0] for s in S], [s[2] for s in S]); z0 = zT - rT * 0.62; a = out if low else 0.0; P = []
    for x, y in ((0, yT - rT * 0.92 - a), (rT * w * 0.45, yT - rT * 0.80 - a), (rT * w * 0.80, yT - rT * 0.36 - a * 0.9), *((r(y_) * w * 0.99, y_ - a * 0.55 * (1 - k)) for k, y_ in ((k, yT + rT * 0.2 + (yc - yT - rT * 0.2) * k) for k in (0.0, 0.33, 0.66, 1.0)))): k = np.clip((y - yT + rT) / (yc - yT + rT), 0, 1); P.append((x, y, z0 - sag * k ** 1.8 + (-1 if low else 1) * f["gape"] * (1 - k ** 2) * 0.8 - (drop if low else 0) * (1 - k)))
    return P, [f["lip"] * (1.15 if low else 1.0) * q for q in (1.0, 1.0, 0.95, 0.85, 0.72, 0.58, 0.40)]


def slot(M, f):
    """The inside of the mouth: a flat bag between the lips."""
    P, _ = rim(f); Q, _ = rim(f, True); m = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, max(0.16, abs(a[2] - b[2]) / 2)) for a, b in zip(P, Q)]; Y = [p[1] for p in m]; y = np.clip(M[:, 1], Y[0], Y[-1]); z, h, x = (np.interp(y, Y, [p[i] for p in m]) for i in (2, 3, 0)); plan = np.full(len(M), 9.0, np.float32)
    for a, b in zip(m[:-1], m[1:]): u = np.array((b[0] - a[0], b[1] - a[1])); q = M[:, :2] - np.array(a[:2]); t = np.clip(q @ u / (u @ u), 0, 1); plan = np.minimum(plan, np.linalg.norm(q - t[:, None] * u, axis=1))
    inner = np.maximum(x - np.abs(M[:, 0]), -plan)  # behind the line of the lips, or close to it
    return np.maximum(np.maximum(np.abs(M[:, 2] - z) - h, -inner - 1.4), np.maximum(M[:, 1] - Y[-1], Y[0] - 2 - M[:, 1]))


def gill(M, f):
    """How far a point lies behind the edge of the gill cover (in front of it: below 0), and where on the head that counts."""
    _, y, z = M.T; cx, cy, cz, *_ = f["cheek"]; return np.hypot(y - cy - 1.4, (z - cz - 1.4) / 1.25) - 5.9, np.clip((M[:, 0] - 3.2) / 2, 0, 1) * np.clip((y - cy + 0.5) / 2.5, 0, 1)


def fish_shape(P, f):
    M = mirror(P); cx, cy, cz, *cr = f["cheek"]; S = f["snout"]; w = f["wide"]; flat = ((1, 0, 0), w); out, drop, thick = f["jaw"]; yT, zT, rT = S[-1]; yc, sag = f["corner"]; g = f["gill"]
    d = melt(egg(M, (0, 1.5, 2.4), f["skull"]), limb(M, [(0, y, z + 0.4) for y, z, _ in S], [r for *_, r in S], flat=flat), 3.0); d = melt(d, egg(M, (cx, cy, cz), cr), 2.6)
    z0 = zT - rT * 0.62; jaw = limb(M, [(0, 1.0, z0 - sag - thick * 0.9), (0, yc - 1.0, z0 - sag * 0.8 - thick * 0.95), (0, (yc + yT) / 2, z0 - sag * 0.35 - thick * 0.95 - drop * 0.6), (0, yT - out + 0.4, z0 - thick * 0.72 - drop)], (thick * 1.35, thick * 1.28, thick * 1.12, thick * 0.80), flat=((1, 0, 0), w * 1.12)); d = melt(d, jaw, 1.6)
    d = carve(d, slot(M, f), 0.35)
    for low in (False, True): a, r = rim(f, low); d = melt(d, thin(M, a, r), 0.9); d = crease(d, thin(M, [(x * 1.02, y, z + (-1 if low else 1) * r_ * 1.45) for (x, y, z), r_ in zip(a, r)], [0.05] * len(a)), 0.32, 0.30)
    a, _ = rim(f); x, y, z = a[-1]; d = crease(d, thin(M, [(x + 0.2, y - 0.4, z + 1.6), (x + 0.7, y + 0.9, z), (x + 0.3, y + 0.6, z - 2.2)], [0.05] * 3), 0.42, 0.5)  # the fold behind the mouth
    ex, ey, ez, er = f["eye"]; b = f["brow"]; q = np.linalg.norm(M - np.array((ex, ey, ez), np.float32), axis=1); u = np.array(f["gaze"], np.float32); u = u / np.linalg.norm(u)
    d = melt(d, thin(M, [(ex - 2.6, ey - 0.6, ez + er * 0.75), (ex - 0.2, ey - 1.0, ez + er * 1.02), (ex + 1.4, ey + 1.6, ez + er * 0.86)], (b * 0.75, b, b * 0.6)), 1.4); d = melt(d, q - er - 0.42, 0.9); away = (M - np.array((ex, ey, ez), np.float32)) @ u  # a round lid all about the eye, open where it looks
    d = np.maximum(d, -np.maximum(q - er - 0.9, er * 0.42 - away)); d = np.maximum(d, -(q - er + 0.02)); d = crease(d, np.abs(q - er - 1.0), 0.20, 0.16)
    nose = np.interp(9.0, [-s[0] for s in S], [s[1] + s[2] for s in S]) + 0.3; d = carve(d, egg(M, (1.5, -9.2, nose), (0.34, 0.5, 0.7)), 0.35); d = melt(d, limb(M, f["throat"], f["neck"]), 3)
    if g: r, side = gill(M, f); d = d - side * g * 0.75 * np.clip((r + 3.5) / 3.5, 0, 1) ** 1.6 * np.clip(-r / 0.25 + 0.5, 0, 1) + side * g * 0.75 * np.exp(-(((r - 0.35) / 0.38) ** 2)) + side * g * 0.30 * np.exp(-(((r + 3.2) / 0.35) ** 2))  # a plate with a free edge, a groove before it, and the slit behind
    if f["warts"]: n = np.sin(M @ np.array((1.9, 1.1, 0.7), np.float32)) * np.sin(M @ np.array((-0.8, 1.7, 1.3), np.float32)) * np.sin(M @ np.array((0.9, -1.2, 1.9), np.float32)); d = d - 0.45 * f["warts"] * np.maximum(0, n - 0.15) * np.clip(q - er - 1.0, 0, 1) * np.clip(slot(M, f) - 1.2, 0, 1)
    return d - f["bumps"] * np.maximum(0, np.sin(P[:, 0] * 2.3 + np.sin(P[:, 2] * 0.9)) * np.sin(P[:, 1] * 1.9 + P[:, 2] * 0.8) * np.sin(P[:, 2] * 2.4))


def fish_tint(P, f):
    M = mirror(P); to = lambda C, hue, k: C + (hue - C) * np.clip(k, 0, 1)[:, None]; S = f["snout"]; back, pale, spot = (linear(f[k]) for k in ("skin", "pale", "spots")); C = np.tile(back, (len(P), 1)); wave = np.sin(P @ (0.9, 0.5, 0.7)) * np.sin(P @ (-0.6, 0.8, 0.5)); x, y, z = M.T
    C = C * np.interp(z + wave, (1, 8), (1.10, 0.62))[:, None]; mid = np.interp(-y, [-s[0] for s in S], [s[1] - s[2] * 0.7 for s in S]) - 0.12 * np.clip(y + 4, 0, 20); C = to(C, pale, (mid - z + 1.1 * wave) * 0.42 + 0.30)
    low = np.clip((-8 - z) / 5, 0, 1); side = np.clip((np.abs(P[:, 0]) - 3.4 + 0.8 * wave) / 3.0, 0, 1) + np.clip((y - 8) / 3, 0, 1); C = to(C, back * 0.92, low * np.clip(side, 0, 1))
    kind = f["coat"]; up = np.clip((z - mid) * 0.5 + 0.4, 0, 1)
    if kind == "spots": k = np.clip((np.sin(P[:, 0] * 1.5) * np.sin(P[:, 1] * 1.2 + 1) * np.sin(P[:, 2] * 1.4) - 0.22) * 6, 0, 1) * 0.75
    elif kind == "bars": k = np.clip(np.sin(y * 0.78 + 0.35 * z + 0.8 * wave) * 3 - 1.3, 0, 1) * 0.7
    elif kind == "lines": k = np.clip(np.sin(1.5 * z + 0.9 * np.sin(y * 0.42) + 0.35 * y) * 3 - 1.6, 0, 1) * 0.8
    else: k = np.clip(np.sin(P @ (0.62, 0.40, 0.5)) * np.sin(P @ (-0.42, 0.66, 0.38) + 1) * 4 - 0.7, 0, 1) * 0.65
    C = to(C, spot, k * up); a, r = rim(f); b, r2 = rim(f, True); lip = np.minimum(thin(M, a, r), thin(M, b, r2)); C = to(C, pale * 0.62 + back * 0.12 + linear(0x8a4a42) * 0.22, 0.75 * np.exp(-np.maximum(lip, 0) * 2.6))
    C = to(C, linear(0x2a0c0c), 1.25 - np.maximum(slot(M, f), 0) * 5); r, side = gill(M, f); C = to(C, linear(0x4a1614), 0.95 * f["gill"] * side * np.exp(-(((r - 0.45) / 0.45) ** 2)))
    ex, ey, ez, er = f["eye"]; q = np.linalg.norm(M - np.array((ex, ey, ez)), axis=1); C = to(C, linear(0x14100e), np.exp(-np.maximum(q - er - 0.25, 0) * 3.2)); n = np.sin(P @ (3.1, 1.9, 2.3)) * np.sin(P @ (-1.7, 2.9, 1.8)); return np.clip(C * (1 + 0.14 * n)[:, None], 0, 1)


def eye_ball(c, r, u, iris, pupil=0.5, slit=False):
    """A wet eye that looks along `u`: a black pupil in a streaked ring of colour, then the dark of the lid. `slit`: the level bar of an octopus or a goat, or "tall": the upright one of a snake."""
    u = V(u).normalized(); a = V((0, 0, 1)).cross(u).normalized(); b = u.cross(a); hue = linear(iris); P, C = [], []; n, m = 64, 40
    for i in range(m + 1):
        t = math.pi * 0.62 * i / m
        for j in range(n):
            q = 6.283 * j / n; P.append(V(c) + (u * math.cos(t) + (a * math.cos(q) + b * math.sin(q)) * math.sin(t)) * r * (1 + 0.05 * math.exp(-(t / 0.5) ** 4))); k = (t - pupil) / 0.5; m1, m2 = abs(math.sin(t) * math.sin(q)), abs(math.sin(t) * math.cos(q)); dark = (m2 < 0.13 * (1 - (m1 / 0.75) ** 2) if slit == "tall" else m1 < 0.17 and m2 < 0.60) if slit else k < 0; k = max(k, 0.13) if slit else k; C.append(linear(0x030304) if dark else np.minimum(hue * 1.5 + 0.06, 1) if k < 0.12 else hue * (0.82 + 0.22 * math.sin(17 * q + 3 * math.sin(5 * q))) * (1.05 - 0.75 * min(1, k)))
    return solid(np.array([p[:] for p in P]), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)], eye_paint(), tint=np.array(C))


def fish_eyes(h, f):
    ex, ey, ez, er = f["eye"]; x, y, z = f["gaze"]; h.add([eye_ball((q * ex, ey, ez), er, (q * x, y, z), f["iris"], f["pupil"]) for q in (-1, 1)])


def eye_paint(): m = tint_paint(0.10, 1.0); m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.02; return m


def fish_teeth(h, f):
    """Needles that stand in both jaws just inside the lips."""
    ivory = paint(0xe4e0c8, kind="bone", rough=0.25); long = f["teeth"]; rnd = random.Random(5)
    for low in (False, True):
        a, r = rim(f, low); line = curve([(*p, q) for p, q in zip(a, r)], 6); n = 9 if long < 2.5 else 8
        for s in (-1, 1):
            for i in range(n): x, y, z, q = line[int((i + 0.35 + 0.5 * low) / n * 0.80 * (len(line) - 1))]; d = 1 if low else -1; l = long * rnd.uniform(0.55, 1.05) * (1.15 if low else 0.85); h.add(spike((s * x * 0.90, y + 0.55, z + d * q * 0.35), (s * 0.10, -0.10, d), l, 0.10 * long ** 0.5 + 0.10, ivory))


def fish_hide(back, belly, spots, seed=0):
    """Colours for the body: dark back and limbs, a pale front from the throat to the belt, clouds and spots on the flanks."""
    a, b, c = linear(back), linear(belly), linear(spots)
    def tint(P, N):
        out = -N if (N[:, 1] * (P[:, 1] - 0.02))[np.abs(P[:, 0]) < 0.2].mean() < 0 else N; front = np.clip(-out[:, 1] * 1.8 - 0.35, 0, 1); trunk_ = np.clip((0.17 - np.abs(P[:, 0]) + 0.02 * mottle(P, 0.12, seed)) / 0.05, 0, 1) * (P[:, 2] > 0.75); inside = 0.45 * np.clip(-out[:, 0] * np.sign(P[:, 0]) * 1.6 - 0.5, 0, 1); k = np.clip(np.maximum(front * trunk_, inside * (P[:, 2] < 1.3)), 0, 1)[:, None]
        C = a * (0.92 + 0.20 * mottle(P, 0.22, seed + 1))[:, None]; C = C + (c - C) * (0.6 * np.clip(mottle(P, 0.10, seed + 2) * 1.5 - 0.7, 0, 1))[:, None]; return np.clip(C + (b - C) * k, 0, 1)
    return tint


def scaly(hex=None, size=0.013, wet=0.55, seam=None, coat=0.04):
    """Skin under small scales, each a little raised, with a wet shine. Without `hex` the colour comes from the mesh. `seam`: the colour of the skin between them, for plates like a turtle's."""
    key = ("scaly", hex, size, wet, seam, coat)
    if key in kit._paints: return kit._paints[key]
    t = kit.Nodes("scaly"); node, math_, mix, link, out = t.node, t.math, t.mix, t.link, t.out; first = kit.rgb(hex) if hex is not None else t.stored("tint")[0]; coord = t.stored("rest")[1]
    def cells(feature):
        n = node("ShaderNodeTexVoronoi", feature=feature); m = node("ShaderNodeMapping"); m.inputs["Scale"].default_value = (1.0, 1.0, 0.78); link(coord, m.inputs[0]); link(m.outputs[0], n.inputs["Vector"]); n.inputs["Scale"].default_value = 1 / size; n.inputs["Randomness"].default_value = 0.55; return n.outputs
    def noise(scale, detail=4): n = node("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; link(coord, n.inputs["Vector"]); return n.outputs[0]
    edge = cells("DISTANCE_TO_EDGE")[0]; near = math_("MULTIPLY", edge, 5.0, clamp=True); c = mix(math_("MULTIPLY", math_("SUBTRACT", noise(7, 6), 0.42, clamp=True), 1.3, clamp=True), first, mix(1.0, first, [0.55, 0.60, 0.62, 1], "MULTIPLY")); own = node("ShaderNodeSeparateColor"); link(cells("F1")[1], own.inputs[0]); c = mix(math_("MULTIPLY", own.outputs[0], 0.22), c, mix(1.0, first, [1.35, 1.32, 1.25, 1], "MULTIPLY")); c = mix(math_("MULTIPLY", math_("SUBTRACT", 1.0, near), 0.34 if seam is None else 0.8), c, mix(1.0, first, [0.40, 0.43, 0.46, 1], "MULTIPLY") if seam is None else kit.rgb(seam))
    ao = node("ShaderNodeAmbientOcclusion", samples=4 if kit.fine else 1); ao.inputs["Distance"].default_value = 0.10; c = mix(math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("POWER", ao.outputs["AO"], 1.6)), 0.55), c, mix(1.0, first, [0.25, 0.20, 0.20, 1], "MULTIPLY")); link(c, out.inputs["Base Color"])
    link(math_("ADD", math_("MULTIPLY", noise(12), 0.34), wet - 0.08), out.inputs["Roughness"]); out.inputs["Specular IOR Level"].default_value = 0.5; out.inputs["Coat Weight"].default_value = coat; out.inputs["Coat Roughness"].default_value = 0.16; out.inputs["Subsurface Weight"].default_value = 0.08 if kit.fine else 0.0; out.inputs["Subsurface Radius"].default_value = (0.5, 0.6, 0.4); out.inputs["Subsurface Scale"].default_value = 0.012
    bump = node("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = size * 0.22; link(math_("ADD", math_("POWER", near, 0.6), math_("MULTIPLY", noise(160, 3), 0.20)), bump.inputs["Height"]); link(bump.outputs[0], out.inputs["Normal"]); kit._paints[key] = t.m; return t.m


def fin(roots, tips, mat=None, thick=0.006, rays=None, skin=None, team=1.0, dip=0.22):
    """A web between spines: thin, sagging between their points, a little torn. It takes the colour of the skin at the root and the side's towards the edge, or is all of `mat`."""
    a, b = [V(p) for p in roots], [V(p) for p in tips]; n = len(a); fine = 6; rows = 7; P, F, C, K = [], [], [], []; hue = linear(skin if skin is not None else 0x3a5a60); rnd = random.Random(int(abs(a[0].y + b[-1].z) * 1000) % 997); cut = [rnd.uniform(0.6, 1.5) for _ in range(n)]; m = (n - 1) * fine + 1
    for i in range(m):
        k, t = min(i // fine, n - 2), 0.0; t = i / fine - k; p, q = a[k].lerp(a[k + 1], t), b[k].lerp(b[k + 1], t); s = 1 - dip * cut[k] * math.sin(math.pi * t) ** 0.8
        for j in range(rows): u = j / (rows - 1) * s; P.append(p.lerp(q, u)); C.append(hue * (0.80 + 0.35 * u)); K.append(team * min(1, max(0, u * 1.9 - 0.30)))
    F = [(i * rows + j, i * rows + j + 1, (i + 1) * rows + j + 1, (i + 1) * rows + j) for i in range(m - 1) for j in range(rows - 1)]
    o = mesh(P, F, mat) if mat else solid(np.array([p[:] for p in P]), F, paint(0xffffff, kind="skin", tint=True, mark=True, rough=0.35, grain=0.3), tint=np.array(C), mark=np.repeat(np.array(K)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = thick
    return [o] + ([tube([p - (q - p) * 0.05, p.lerp(q, 0.55), q.lerp(p, -0.05)], [thick * 1.5, thick * 1.1, thick * 0.3], rays, seg=7, n=2) for p, q in zip(a, b)] if rays else [])


def face_of(f, spec, at, size=0.0170, crest=1.0, fins=1.0):
    """Sculpts a head of the sea people and seats it: skin, eyes, teeth, gill fins, and the spined crest."""
    spec = {**spec, "cut": SCULPT}; spec["eye_at"] = spec["eye"][:3]; S = spec["snout"]; h = Head(spec, V(at), size, fish_shape, fish_tint, ((-14, S[-1][0] - S[-1][2] - spec["jaw"][0] - 3, min(-18, spec["throat"][-1][2] - 2)), (14, max(15, max(q[1] + r for q, r in zip(spec["throat"], spec["neck"])) + 1), 13)), eyes=False); h.skin.data.materials[0] = scaly(size=0.0075); fish_eyes(h, spec); f.head_ = h; ray = paint(spec["spots"], kind="skin", rough=0.35); cx, cy, cz, *_ = spec["cheek"]
    if spec["teeth"]: fish_teeth(h, spec)
    if fins:
        for q in (-1, 1): h.add(R.flat(fin([(q * (cx + 1.2 - 0.3 * abs(i - 2)), cy + 8.6 - 0.35 * abs(i - 2), cz + 5.0 - 2.3 * i) for i in range(5)], [(q * (cx + 3.4 + 2.6 * fins * a), cy + 11.5 + 3.4 * fins * a, (cz + 5.0 - 2.3 * i) + (1.6 - i) * 1.7 * fins) for i, a in enumerate((0.7, 1.2, 1.35, 1.05, 0.6))], thick=0.20, rays=ray, skin=spec["skin"])))
    if crest: top = ((-3, 0.95), (-0.4, 1.02), (2.6, 1.0), (5.6, 0.90), (8.2, 0.70)); sk = spec["skull"]; line = [(0, y, 2.4 + sk[2] * math.sqrt(max(0.05, 1 - ((y - 1.5) / sk[1]) ** 2)) - 0.3) for y, _ in top]; h.add(R.flat(fin(line, [(0, y + 2.6 + 0.8 * i, z + e * crest) for i, ((_, y, z), e) in enumerate(zip(line, (3.2, 5.4, 6.0, 5.0, 3.4)))], thick=0.22, rays=ray, skin=spec["skin"], dip=0.5)))
    return h
