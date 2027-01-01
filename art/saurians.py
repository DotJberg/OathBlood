"""Heads of the Saurians and their beasts: monitors, iguanas, crocodiles, toads, chameleons, frilled lizards, raptors. Sculpted after the living animals: flat skulls, a ridge from eye to nostril, plates along the lips, an open ear, loose throats."""
import beasts
from beasts import *
from beasts import animal_body
from mathutils.bvhtree import BVHTree
from mounts import quad_body, LEGS
from chitin import chitin, shell
from vermin import garment
from clay import egg, limb, melt, carve, crease, mirror
from heads import linear
from fishes import eye_ball, thin, mottle, outward, scaly, fin
import clay, kit

SCULPT = 4  # count up after a change to the shapes: finished ones are kept until their key changes
# In centimetres, the nose towards -Y. `snout`: (y, z, half height) from the brow to the nose, `broad`: its width against that. `gape`: how far the mouth stands open. `corner`: where the mouth ends (x, y, z).
# `eye`: x, y, z, radius; `gaze`; `lid`: how far the upper lid comes down. `brow`: the shelf over the eye. `ridge`: the edge from eye to nostril. `ear`: (y, z, radius). `cone`: the turret round a chameleon's eye.
# `dewlap`: how deep the throat hangs. `warts`, `plates`: how rough the skin is. `teeth`: length. `horns`: (root, way, length, radius).
LIZ = dict(skull=(5.7, 8.4, 4.7), at=(0, 1.0, 1.8), cheek=(4.0, 1.4, -1.8, 3.4, 6.0, 4.2), snout=((-4.0, 0.7, 4.5), (-10.0, -0.5, 3.7), (-15.5, -1.6, 2.9), (-18.6, -2.2, 2.2)), broad=1.10, gape=0.5, corner=(5.6, 2.6, -2.8), eye=(4.6, -4.4, 2.7, 1.45), gaze=(0.80, -1, 0.10), lid=0.24, iris=0xe89a20, brow=1.1, ridge=0.55, ear=(5.6, -0.4, 1.2), cone=0.0, neck=(5.6, 6.6, 6.0), throat=((0, 3.5, -1.5), (0, 7.5, -7.0), (0, 9.5, -12.0)), dewlap=0.0, warts=0.0, plates=0.5, teeth=0.5, horns=(), casque=None, jaws=False, stripe=0.7)
MONITOR = {**LIZ, "skull": (5.3, 8.6, 4.4), "snout": ((-4.0, 0.6, 4.2), (-10.5, -0.7, 3.4), (-16.5, -1.8, 2.6), (-20.6, -2.4, 1.9)), "ridge": 0.7, "stripe": 1.0}
IGUANA = {**LIZ, "skull": (5.6, 7.8, 5.4), "cheek": (4.4, 1.6, -2.4, 3.8, 5.6, 5.0), "snout": ((-3.6, 1.2, 5.4), (-8.2, 0.2, 4.9), (-12.6, -1.3, 3.7), (-14.8, -2.2, 2.7)), "broad": 0.98, "dewlap": 1.0, "eye": (4.7, -3.8, 3.0, 1.55), "ear": (5.8, 0.2, 1.3), "gape": 0.4, "teeth": 0.3, "stripe": 0.4}
THORNY = {**LIZ, "skull": (7.0, 7.6, 4.7), "cheek": (5.6, 2.0, -1.4, 4.2, 5.6, 4.0), "snout": ((-3.4, 0.6, 4.8), (-7.6, -0.5, 4.1), (-11.4, -1.8, 3.1), (-13.4, -2.4, 2.3)), "broad": 1.22, "brow": 1.7, "lid": 0.34, "eye": (5.3, -3.6, 2.8, 1.45), "warts": 0.8, "horns": (((3.2, 7.6, 4.4), (0.35, 0.9, 0.55), 6.2, 1.5), ((6.2, 6.4, 2.6), (0.8, 0.75, 0.25), 5.6, 1.4), ((8.2, 4.0, -0.4), (1, 0.5, 0.0), 4.0, 1.2), ((5.6, -4.2, 4.2), (0.6, 0.1, 1), 2.0, 0.8)), "gape": 0.4, "stripe": 0.3}
CROC_ = {**LIZ, "skull": (6.6, 8.8, 4.6), "cheek": (5.6, 0.6, -2.4, 4.4, 7.0, 4.2), "snout": ((-4.0, 0.0, 4.4), (-11.0, -1.5, 3.4), (-19.0, -2.3, 2.9), (-25.6, -2.3, 2.6)), "broad": 1.55, "eye": (4.2, -3.4, 5.2, 1.40), "gaze": (0.75, -1, 0.15), "brow": 1.8, "lid": 0.36, "ridge": 0.4, "corner": (7.2, 3.4, -2.4), "ear": (4.6, 2.6, 0.7), "neck": (7.0, 8.2, 7.6), "throat": ((0, 3.5, -2.5), (0, 8.0, -8.0), (0, 9.5, -12.5)), "warts": 0.7, "plates": 0.9, "teeth": 1.9, "iris": 0xd8b838, "stripe": 0.2, "gape": 0.9}
TOADY = {**LIZ, "skull": (8.6, 8.6, 5.0), "cheek": (7.0, 0.0, -2.4, 5.4, 7.6, 4.8), "snout": ((-3.5, 0.2, 5.4), (-8.6, -0.8, 4.6), (-12.8, -1.8, 3.6), (-14.4, -2.2, 3.0)), "broad": 1.62, "eye": (6.0, -3.4, 5.0, 2.2), "gaze": (0.8, -1, 0.2), "brow": 1.3, "lid": 0.28, "corner": (9.6, 1.6, -2.0), "ear": (5.6, 0.4, 1.7), "neck": (9.0, 10.5, 9.0), "warts": 1.3, "plates": 0.0, "teeth": 0.0, "ridge": 0.3, "stripe": 0.1, "gape": 0.8, "dewlap": 0.6}
CHAM = {**LIZ, "skull": (5.0, 8.0, 5.2), "casque": ((0, 4.0, 5.5), (0, 8.6, 11.5)), "cheek": (4.0, 1.4, -2.0, 3.2, 5.4, 4.6), "snout": ((-3.6, 0.8, 4.8), (-8.8, -0.8, 4.0), (-12.8, -2.4, 3.0), (-14.6, -3.2, 2.2)), "broad": 0.94, "eye": (5.6, -4.4, 2.2, 1.35), "gaze": (1, -0.55, 0.1), "cone": 2.7, "lid": 0.0, "brow": 0.7, "ridge": 1.0, "ear": None, "corner": (5.2, 1.2, -3.8), "dewlap": 0.55, "teeth": 0.0, "warts": 0.4, "stripe": 0.8, "iris": 0xf0c040}
FRILLED = {**LIZ, "gape": 3.6, "teeth": 0.9, "snout": ((-4.0, 0.9, 4.4), (-9.6, 0.0, 3.6), (-14.6, -0.8, 2.8), (-17.2, -1.2, 2.1)), "brow": 1.4, "lid": 0.30, "corner": (5.6, 2.2, -2.6)}
RAPTOR_ = {**LIZ, "skull": (4.9, 8.4, 5.2), "cheek": (3.7, 0.6, -1.6, 3.0, 6.0, 4.6), "snout": ((-4.5, 1.0, 4.6), (-11.5, -0.2, 3.8), (-18.0, -1.4, 3.1), (-22.6, -2.2, 2.4)), "broad": 0.88, "eye": (4.3, -4.8, 3.1, 1.6), "brow": 1.7, "lid": 0.32, "ridge": 0.7, "teeth": 1.4, "gape": 1.4, "neck": (5.6, 7.0, 9.0), "throat": ((0, 4, -0.5), (0, 9, -5.0), (0, 13, -10.0)), "iris": 0xf0b428}
TYRANT_ = {**RAPTOR_, "skull": (6.8, 9.2, 7.0), "cheek": (5.4, 0.6, -2.6, 4.4, 7.4, 6.6), "snout": ((-5.0, 0.8, 6.4), (-12.0, 0.0, 5.7), (-19.0, -0.8, 4.9), (-24.0, -1.4, 3.8)), "broad": 0.92, "eye": (5.4, -4.6, 4.2, 1.15), "brow": 2.0, "teeth": 2.4, "gape": 1.6, "corner": (6.6, 3.2, -4.6), "neck": (8.4, 10.5, 12.5), "warts": 0.8, "ear": (5.8, -0.6, 0.9), "iris": 0xe8a018}
TRIKE_ = {**LIZ, "skull": (7.6, 9.4, 6.4), "cheek": (6.0, 0.4, -2.6, 4.8, 7.0, 5.8), "snout": ((-5.0, 0.0, 6.0), (-12.5, -1.6, 5.0), (-18.5, -3.4, 4.0), (-22.4, -5.4, 2.5)), "broad": 0.84, "eye": (6.0, -4.0, 2.6, 1.05), "corner": (5.4, -3.0, -5.2), "teeth": 0.0, "gape": 0.3, "brow": 1.2, "neck": (8.0, 10.0, 12.0), "throat": ((0, 4, -1.5), (0, 9, -4.0), (0, 13, -6.0)), "warts": 0.9, "ear": None, "stripe": 0.2, "iris": 0xc88a28}


def lips(f):
    """The line of the mouth on the right half, from the nose back to the corner."""
    S, w = f["snout"], f["broad"]; y, z, r = S[-1]; cx, cy, cz = f["corner"]; P = [(0, y - r * 0.92, z - r * 0.42), (r * w * 0.72, y - r * 0.50, z - r * 0.44)]
    for i in (-2, 1): y1, z1, r1 = S[i]; P.append((r1 * w * 0.985, y1, z1 - r1 * 0.46))
    return P + [(cx * 0.985, (cy + S[0][0]) * 0.5, cz - 0.2), (cx, cy, cz + 0.4)]


def parting(y, f):
    """How high the slit of the mouth runs at these depths."""
    line = lips(f)[::-1]; return np.interp(-y, [-p[1] for p in line], [z - f["gape"] * 0.46 * i / 5 for i, (*_, z) in enumerate(line)])


def liz_shape(P, f):
    M = mirror(P); S, w = f["snout"], f["broad"]; yT, zT, rT = S[-1]; cx, cy, cz, *cr = f["cheek"]; flat = ((1, 0, 0), w); g = f["gape"]; line = lips(f); at = lambda *v: np.array(v, np.float32)
    d = melt(egg(M, f["at"], f["skull"]), limb(M, [(0, y, z) for y, z, _ in S], [r for *_, r in S], flat=flat), 2.6); d = np.maximum(d, (M[:, 2] - np.interp(-M[:, 1], (-9, -3, 4, 10, 25), (f["skull"][2] + 1.9, f["skull"][2] + 1.5, f["skull"][2] + 0.7, S[1][1] + S[1][2] * 0.86, zT + rT * 0.88))) * 0.9)  # a flat roof
    d = melt(d, egg(M, (cx, cy, cz), cr), 2.2)
    if f["casque"]: a, b = f["casque"]; d = melt(d, limb(M, [a, b], (4.0, 1.1), flat=((1, 0, 0), 0.62)), 3.0)
    ex, ey, ez, er = f["eye"]; b = f["brow"]; q = np.linalg.norm(M - at(ex, ey, ez), axis=1); u = at(*f["gaze"]); u = u / np.linalg.norm(u); away = (M - at(ex, ey, ez)) @ u; tip = [(line[1][0] * 0.95, yT + 0.6, zT + rT * 0.62)]
    d = melt(d, thin(M, [(ex - 0.2, ey - er * 1.1, ez + er * 0.75), (S[1][2] * w * 0.80, S[1][0], S[1][1] + S[1][2] * 0.66), *tip], (f["ridge"] * 1.1, f["ridge"], f["ridge"] * 0.7)), 1.1)
    # the lower jaw, let down by the gape, and the slit between
    low = [(0, f["corner"][1] - 0.5, f["corner"][2] - 2.0), (0, S[1][0], S[1][1] - S[1][2] * 0.92 - g * 0.55), (0, S[-2][0] + 0.5, S[-2][1] - S[-2][2] * 0.86 - g * 0.85), (0, yT - rT * 0.25, zT - rT * 0.80 - g)]; jaw = limb(M, low, (S[0][2] * 0.62, S[1][2] * 0.60, S[-2][2] * 0.58, rT * 0.58), flat=((1, 0, 0), w * 1.38)); d = melt(d, jaw, 0.9)
    gap = thin(M, [(x * 0.62, y + 0.6 * (i == 0), z - g * 0.5 * (1 - i / 5)) for i, (x, y, z) in enumerate(line)], [0.22 + 0.50 * g * (1 - i / 5) for i in range(len(line))]); cut = thin(M, [(x, y, z - g * 0.46 * (1 - i / 5)) for i, (x, y, z) in enumerate(line)], [0.12 + 0.46 * g * (1 - i / 5) for i in range(len(line))]); d = carve(d, np.minimum(gap, cut), 0.22)
    if f["jaws"]: d = np.maximum(d, -np.maximum(np.abs(M[:, 2] - parting(M[:, 1], f)) - 0.10 - 0.28 * g * np.clip((line[-1][1] - M[:, 1]) / 20, 0, 1), M[:, 1] - line[-1][1] + 1.0))  # a mouth that can open is hollow
    if f["plates"]:  # shields along both lips
        z_ = np.interp(-M[:, 1], [-p[1] for p in line[::-1]], [p[2] for p in line[::-1]]); over = M[:, 2] - z_; k = np.exp(-((np.abs(over + g * 0.2) - 0.95 - g * 0.3) / 0.75) ** 2) * np.clip((f["corner"][1] - M[:, 1]) * 0.6, 0, 1); d = d - 0.16 * f["plates"] * k * (1 - 1.7 * np.exp(-(np.sin(M[:, 1] * 2.1) / 0.22) ** 2))
    if f["cone"]: c = at(ex, ey, ez); r = f["cone"]; d = melt(d, egg(M, tuple(c - u * er * 0.9), (r, r, r)), 0.5); d = melt(d, limb(M, [c - u * er, c + u * er * 0.72], (r * 0.92, er * 0.62)), 0.7); rr = np.linalg.norm((M - c) - away[:, None] * u, axis=1); d = d - 0.10 * np.sin(rr * 5.5) * (q < r * 1.2)
    else: d = melt(d, thin(M, [(ex - 1.8, ey - 1.6, ez + er * 0.70), (ex + 0.1, ey - 0.6, ez + er * 1.02), (ex + 0.6, ey + 2.6, ez + er * 0.70)], (b * 0.72, b, b * 0.55)), 1.2); d = melt(d, q - er - 0.34, 0.7)
    top = (M[:, 2] - ez) + 0.20 * (M[:, 0] - ex) - er * (1 - 2 * f["lid"]); open_ = np.maximum(np.maximum(q - er - 0.8, er * (0.80 if f["cone"] else 0.36) - away), top if not f["cone"] else -9); d = np.maximum(d, -open_); d = np.maximum(d, -(q - er + 0.02)); d = crease(d, np.abs(q - er - 0.9), 0.18, 0.15 * (not f["cone"]))
    d = carve(d, egg(M, (rT * w * 0.56, yT - rT * 0.42, zT + rT * 0.40), (0.42, 0.55, 0.34)), 0.3)
    if f["ear"]: y, z, r = f["ear"]; e = np.linalg.norm(M[:, 1:] - at(y, z), axis=1); side = np.clip((M[:, 0] - 2.5) * 0.8, 0, 1); d = d + side * (0.55 * np.clip(1 - (e / r) ** 4, 0, 1) - 0.32 * np.exp(-((e - r * 1.18) / 0.36) ** 2))
    d = melt(d, limb(M, f["throat"], f["neck"]), 2.6)
    if f["dewlap"]: n = f["dewlap"]; d = melt(d, limb(M, [(0, -7.5, S[1][1] - S[1][2] * 1.2 - g), (0, -4.5, -7.0 - 2.0 * n), (0, 0.5, -8.5 - 3.0 * n), (0, 5.5, -8.0)], (1.2, 2.2, 3.2, 4.0), flat=((1, 0, 0), 0.45)), 2.0)
    fold = np.clip((M[:, 1] + 2) / 4, 0, 1) * np.clip((-3.5 - M[:, 2]) / 3, 0, 1); d = d - 0.30 * fold * np.maximum(0, np.sin(1.35 * M[:, 2] + 0.55 * M[:, 1] + 0.8 * np.sin(0.45 * M[:, 0] + 0.3 * M[:, 1]))) ** 2  # loose rings of the throat
    clear = np.clip(q - er - 0.9, 0, 1) * np.clip(np.minimum(gap, cut) - 0.8, 0, 1)
    if f["warts"]: n = np.sin(M @ at(1.7, 1.0, 0.6)) * np.sin(M @ at(-0.7, 1.6, 1.2)) * np.sin(M @ at(0.8, -1.1, 1.8)); d = d - 0.50 * f["warts"] * np.maximum(0, n - 0.12) * clear
    n = np.sin(P[:, 0] * 2.4 + np.sin(P[:, 1] * 0.8)) * np.sin(P[:, 1] * 2.1 + P[:, 2] * 0.7) * np.sin(P[:, 2] * 2.3); return d - 0.13 * np.maximum(0, n) * clear


def liz_tint(P, f):
    M = mirror(P); x, y, z = M.T; to = lambda C, hue, k: C + (hue - C) * np.clip(k, 0, 1)[:, None]; back, pale, bar = (linear(f[k]) for k in ("skin", "pale", "bars")); S = f["snout"]; wave = mottle(P, 9, 2); C = np.tile(back, (len(P), 1)) * (np.interp(z + wave, (0, 8), (1.08, 0.72)) * (1 + 0.10 * mottle(P, 3, 4)))[:, None]; line = lips(f); lip = np.interp(-y, [-p[1] for p in line[::-1]], [p[2] for p in line[::-1]]); ex, ey, ez, er = f["eye"]
    C = to(C, bar, np.clip(np.sin(y * 0.72 + 0.35 * z + 0.9 * wave) * 2.6 - 1.2, 0, 1) * np.clip((z - lip) * 0.3, 0, 1) * 0.65); C = to(C, bar * 0.7, f["stripe"] * np.clip(1.4 - np.abs(z - (ez - 0.12 * (y - ey) * (y > ey) - 0.3) + 0.3 * wave) / 0.9, 0, 1) * (y > ey - 3) * np.clip((x - 2.5) * 0.8, 0, 1))
    low = np.clip((lip + 0.9 - z + 0.8 * wave) * 0.55, 0, 1) * np.clip(1 - (y - 5) / 6, 0, 1); C = to(C, pale, low * 0.92); C = to(C, bar, 0.55 * low * np.clip(np.sin(y * 1.05) * 4 - 3.0, 0, 1) * np.clip((z - lip + 4) * 0.5, 0, 1)); C = to(C, back * 0.85, np.clip((x - 3.0) / 3, 0, 1) * np.clip((-7 - z) / 4, 0, 1) + np.clip((y - 9) / 3, 0, 1))
    slit = thin(M, [(a, b, c - f["gape"] * 0.46 * (1 - i / 5)) for i, (a, b, c) in enumerate(line)], [0.12 + 0.46 * f["gape"] * (1 - i / 5) for i in range(6)]); C = to(C, linear(0x7a3a36), 1.2 - np.maximum(thin(M, [(a * 0.62, b + 0.8 * (i == 0), c - f["gape"] * 0.5 * (1 - i / 5)) for i, (a, b, c) in enumerate(line)], [0.22 + 0.5 * f["gape"] * (1 - i / 5) for i in range(6)]), 0) * 3); C = to(C, linear(0x3a1414), (1.0 - np.maximum(slit, 0) * 5) * 0.8)
    if f["ear"]: a, b, r = f["ear"]; C = to(C, back * 0.35, np.clip(1.6 - 1.4 * np.hypot(y - a, z - b) / r, 0, 1) * (x > 2.5))
    q = np.linalg.norm(M - np.array((ex, ey, ez)), axis=1); C = to(C, linear(0x120e0a), np.exp(-np.maximum(q - er - 0.22, 0) * 3.4)); yT, zT, rT = S[-1]; C = to(C, linear(0x120c0a), 1.8 - np.linalg.norm((M - np.array((rT * f["broad"] * 0.56, yT - rT * 0.46, zT + rT * 0.40))) / (0.40, 0.55, 0.32), axis=1))
    if f["cone"]: C = to(C, pale * 0.8 + back * 0.2, np.clip(f["cone"] + 0.1 - q, 0, 1) * (0.4 + 0.4 * np.sin(np.arctan2(z - ez, y - ey) * 8) ** 2))
    return np.clip(C, 0, 1)


def liz_head(f, spec, hues, at, size=0.0172, team=None, eyes=True):
    """Sculpts a lizard's head and seats it: skin, eyes with an upright pupil, teeth, horns. `hues`: back, pale, bars."""
    f_ = {**spec, "skin": hues[0], "pale": hues[1], "bars": hues[2], "cut": SCULPT}; f_["eye_at"] = f_["eye"][:3]; S = f_["snout"]; y, z, r = S[-1]; wide = max(f_["skull"][0], f_["cheek"][0] + f_["cheek"][3], f_["neck"][-1], f_["eye"][0] + 3) + 1.5; top = max(f_["skull"][2] + 5, f_["eye"][2] + 4, (f_["casque"][1][2] + 2.5) if f_["casque"] else 0)
    h = Head(f_, V(at), size, liz_shape, liz_tint, ((-wide, y - r - 1.6, min(-17, f_["throat"][-1][2] - 1)), (wide, max(12, f_["throat"][-1][1] + f_["neck"][-1] * 0.7), top)), eyes=False, rough=0.2); h.F = outward(h.V, h.F); h.skin.data.materials[0] = scaly(size=0.0105 * size / 0.0172, wet=0.58, coat=0.03); ex, ey, ez, er = f_["eye"]; gx, gy, gz = f_["gaze"]; h.add([eye_ball((q * ex, ey, ez), er, (q * gx, gy, gz), f_["iris"], slit="tall" if not f_["cone"] else False, pupil=0.42) for q in (-1, 1)])
    line = np.array([p[:3] for p in clay.curve([(*p, 0) for p in lips(f_)], 6)]); long = np.append(0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))); g = f_["gape"]
    lower = []
    if f_["teeth"]:
        ivory = paint(0xe2d4b0, kind="bone", rough=0.3); t = f_["teeth"]; gapwide = 1.25 if t > 1 else 0.85; rnd = random.Random(7)
        for i, a in enumerate(np.arange(0.5, long[-1] * 0.86, gapwide)):
            p = np.array([np.interp(a, long, line[:, j]) for j in range(3)]); share = 1 - a / long[-1]; l = t * (0.65 + 0.5 * rnd.random()) * (1.25 if i % 4 == 1 and t > 1 else 1)
            for q in (-1, 1): h.add(spike((q * p[0] * 0.95, p[1] + 0.25, p[2] + 0.22), (q * 0.10, 0.05, -1), l, 0.17 + 0.11 * t, ivory)); lower += [spike((q * p[0] * (1.0 if t > 1.5 else 0.90), p[1] + 0.25 + gapwide * 0.5, p[2] - g * 0.92 * share - 0.30), (q * 0.12, 0.05, 1), l * 0.85, 0.16 + 0.10 * t, ivory)] if share > 0.12 else []
    horn = paint(0xb8a888, kind="bone", rough=0.4); h.add([tube([V((q * a[0], a[1], a[2])) - V((q * d[0], d[1], d[2])).normalized() * 0.8, V((q * a[0], a[1], a[2])) + V((q * d[0], d[1], d[2])).normalized() * l * 0.5, V((q * a[0], a[1], a[2])) + V((q * d[0], d[1], d[2])).normalized() * l + V((0, 0, l * 0.12))], [rr, rr * 0.66, 0.05], horn, seg=14, n=5) for a, d, l, rr in f_["horns"] for q in (-1, 1)])
    if g > 1.2 or f_["jaws"]: lower.append(tube([(0, -3.0, S[1][1] - S[1][2] * 0.5 - g * 0.55), (0, S[1][0], S[1][1] - S[1][2] * 0.62 - g * 0.62), (0, S[-1][0] + 2.0, z - r * 0.75 - g * 0.62)], [(1.7, 0.7), (1.5, 0.6), (0.7, 0.3)], paint(0xb0605a, kind="skin", rough=0.25), seg=12, side=(1, 0, 0)))
    up = len(h.parts); lower and h.add(*lower, *([] if len(lower) > 1 else [ball((0, 0, 0), 0.01, horn)])); h.low = h.parts[up:]; f.head_ = h; return h


def kind(spec, w):
    """The same animal, but its own person: nose, brow and stripe differ a little."""
    k, b, e, r = ((1.0, 1.0, 1.0, 1.0), (0.91, 1.25, 0.94, 1.5), (1.07, 0.80, 1.05, 0.5), (0.96, 1.1, 1.0, 1.2))[w % 4]; S = spec["snout"]; y0 = S[0][0]; x, y, z, er = spec["eye"]
    return {**spec, "snout": tuple((y0 + (y - y0) * k, z, r_ * (1.03 - 0.03 * k)) for y, z, r_ in S), "brow": spec["brow"] * b, "eye": (x, y, z, er * e), "stripe": min(1, spec["stripe"] * r), "gape": spec["gape"] * (1.0, 1.3, 0.8, 1.0)[w % 4]}


def wear(f, h, *bones):
    """Ties a head whose mouth opens to a beast: what lies below the slit follows the jaw."""
    line = lips(h.f)[-1][1]
    def tie(P): Q = (P - h.at) / h.size; j = np.clip((line + 0.5 - Q[:, 1]) / 2.5, 0, 1) * (Q[:, 2] < parting(Q[:, 1], h.f)); return {"muzzle": 1 - j, "mouth": j}
    f.by(tie, h.skin); f.on("muzzle", [o for o in h.parts if o is not h.skin and o not in h.low]); f.on("mouth", h.low); return h


def crown(h, x, y, lift=-0.3):
    """A point on top of the head, in its centimetres."""
    k = np.hypot(np.abs(h.V[:, 0]) - abs(x), h.V[:, 1] - y) < 0.7; return (x, y, float(h.V[k, 2].max()) + lift)


def quills(rows, tip=0xe8dcb0, seed=0, rough=0.6):
    """Real feathers in one piece: a pale shaft, vanes that bend down at the edges and split, a paler end. Each row: (root, way, up, length, width, colour or None for the side's, how much it droops)."""
    n, S = (18, (-1, -0.62, -0.10, 0, 0.10, 0.62, 1)) if kit.fine else (10, (-1, -0.12, 0.12, 1)); k = len(S); P, F, C, M = [], [], [], []; rnd = random.Random(seed); team, end = linear(0x808080), linear(tip if tip is not None else 0)
    for p, d, u, l, w, hue, bend in rows:
        a, d, u = np.array(p, float), np.array(d, float), np.array(u, float); d /= np.linalg.norm(d); s = np.cross(d, u); s /= np.linalg.norm(s); u = np.cross(s, d); c = linear(hue) if hue is not None else team; way, tone = rnd.uniform(-0.10, 0.10), rnd.uniform(0.85, 1.12); base = len(P); split = [rnd.sample(range(4, n - 1), 2) for _ in "lr"]
        for i in range(n + 1):
            t = i / n; mid = a + d * l * t - u * bend * l * t * t + s * way * l * t * t; W = w * (0.10 + 0.90 * min(1, max(0, (t - 0.06) / 0.22)) ** 0.7) * max(0.03, 1 - max(0, (t - 0.62) / 0.38) ** 2.4) ** 0.5
            for e in S:
                cut = 0.66 if i in split[e > 0] and abs(e) > 0.5 else 1.0; q = abs(e); P.append(mid + s * e * W * cut + d * q * W * 0.55 * (t < 0.93) - u * W * 0.30 * q * q); g = min(1, max(0, (t - 0.86) / 0.10)) if tip is not None else 0
                hue_ = (c * (1 + 0.16 * (-1) ** i * (q > 0.3)) * tone * (0.72 + 0.40 * t)); hue_ = hue_ + (end - hue_) * 0.85 * g; C.append(linear(0xb8a880) * 0.8 if q < 0.12 and t < 0.9 else hue_); M.append((1 - g) * (hue is None) * (0 if q < 0.12 and t < 0.9 else 1) * (0.80 + 0.16 * (-1) ** i * (q > 0.3)))
        F += [(base + i * k + j, base + i * k + j + 1, base + (i + 1) * k + j + 1, base + (i + 1) * k + j) for i in range(n) for j in range(k - 1)]
    o = solid(np.array(P), F, paint(0xffffff, kind="feather", tint=True, mark=True), tint=np.clip(np.array(C), 0, 1), mark=np.repeat(np.array(M, float)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = max(r[4] for r in rows) * 0.05; return o


def old_gold(hex=0xc08a30):
    """Beaten gold: dents of the hammer, brown in every groove, dull where hands go."""
    if ("gold", hex) in kit._paints: return kit._paints["gold", hex]
    t = kit.Nodes("gold"); node, math_, mix, link, out = t.node, t.math, t.mix, t.link, t.out; kit._paints["gold", hex] = t.m; coord = t.stored("rest")[1]; t.m["hex"] = hex
    def pattern(kind_, scale, **k): n = node(kind_); n.inputs["Scale"].default_value = scale; [n.inputs[a].__setattr__("default_value", b) for a, b in k.items()]; link(coord, n.inputs["Vector"]); return n.outputs[0]
    c = kit.rgb(hex); wear_ = pattern("ShaderNodeTexNoise", 22, Detail=6); ao = node("ShaderNodeAmbientOcclusion", samples=4 if kit.fine else 1); ao.inputs["Distance"].default_value = 0.05
    c = mix(math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("POWER", ao.outputs["AO"], 1.8)), 0.85), mix(wear_, [x * 0.70 for x in c[:3]] + [1], [min(1, x * 1.25) for x in c[:3]] + [1]), kit.rgb(0x2e1c0c)); link(c, out.inputs["Base Color"]); out.inputs["Metallic"].default_value = 0.92; link(math_("ADD", math_("MULTIPLY", wear_, 0.34), 0.20), out.inputs["Roughness"])
    bump = node("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.004; link(pattern("ShaderNodeTexVoronoi", 70), bump.inputs["Height"]); link(bump.outputs[0], out.inputs["Normal"]); return t.m


def barrel(P, J, *a, **k):
    """beasts.animal_body with a lizard's trunk: one long barrel, no man's chest and waist."""
    M = mirror(P); g = float(J["chest"][2]) * 100; q = a[0] if a else 1.0; return melt(animal_body(P, J, *a, **k), egg(M, (0, 0.5, g - 1), (20.5 * q, 19.0 * q, 27)), 6)


def liz_hide(back, belly, bars, seed=0):
    """Colours of a lizard's body: a pale throat and belly with cross shields, dark bars over the back and tail, a net of spots on the limbs."""
    a, b, c = linear(back), linear(belly), linear(bars)
    def tint(P, N):
        x, y, z = P.T; m = mottle(P, 0.12, seed); tail = np.clip((y - 0.24) * 8, 0, 1); trunk = np.clip((z - 0.70) * 8, 0, 1) * np.clip((0.23 + 0.03 * m - np.abs(x)) * 14, 0, 1); front = np.clip(-N[:, 1] * 2.2 - 0.15 + 0.35 * m, 0, 1) * trunk * (1 - tail) * np.clip((0.150 + 0.02 * m - np.abs(x)) * 22, 0, 1)
        front = np.maximum(front, np.clip(-N[:, 2] * 2 - 0.4, 0, 1) * tail); C = a * (np.interp(N[:, 2] + 0.4 * N[:, 1], (-1, 1), (1.10, 0.80)) * (1 + 0.16 * m))[:, None]
        bar = np.clip(np.sin((z * (1 - tail) + (y + 0.6) * tail) * 36 + 5 * np.abs(x) + 0.9 * m + seed) * 2.6 - 1.2, 0, 1) * np.clip(N[:, 1] * 0.8 + 0.55 + tail, 0, 1); C = C + (c - C) * (0.72 * bar)[:, None]; spots = np.clip(mottle(P, 0.028, seed + 4) * 3 - 1.5, 0, 1) * (1 - bar) * 0.45; C = C + (c - C) * spots[:, None]
        shield = b * (0.92 + 0.10 * np.clip(np.sin(z * 150) * 3, -1, 0.4))[:, None]; C = C + (shield - C) * (0.94 * front)[:, None]; return np.clip(C, 0, 1)
    return tint


SKIN = lambda: scaly(size=0.0125, wet=0.60, coat=0.03)


# ---------------------------------------------------------------- a slim lizard for saddles and machines, with a person's joints

def slim_body(P, J):
    M = mirror(P); s, e, w, h, k, an, toe = (np.array(J[n]) * 100 for n in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle", "toe"))
    d = pool(egg(M, (0, 2.5, 95), (13.5, 11.5, 12)), egg(M, (0, 1, 109), (12, 10, 14)), egg(M, (0, 1, 127), (16.5, 12.0, 15)), k=6); d = melt(d, limb(M, [(0, 2.5, 137), (0, 1, 147), (0, -2, 153)], (9.6, 8.2, 7.6)), 5); d = melt(d, limb(M, [(5, 1, 138), s + (-2, 0, 0)], (6.8, 6.2)), 3.5); a, b = e - s, w - e
    d = melt(d, pool(egg(M, s + (0.5, 0, -0.5), (6.4, 6.8, 7.4)), limb(M, [s, s + a * 0.5, e], (5.7, 5.3, 3.9)), limb(M, [e, e + b * 0.3, w + b * 0.05], (3.9, 4.7, 2.7)), k=2), 2.5); t = k - h; leg = pool(limb(M, [h + (0, 1, 2), h + t * 0.5, k], (10.6, 9.4, 6.0)), limb(M, [k, k + (an - k) * 0.35 + (0, 1.6, 0), an], (6.0, 5.6, 2.9)), k=2.5)
    foot = pool(egg(M, an + (0, 0, -1.5), (3.6, 4.0, 3.6)), *[limb(M, [an + (0, 0, -3), toe + (x * 1.1, -3.0 + abs(x) * 0.4, -0.2)], (2.6, 1.6)) for x in (-5, 0, 5)], k=1.4); return melt(d, melt(leg, np.maximum(foot, 0.3 - M[:, 2]), 2.5), 4)


def slim(f, w, hues, tail=True):
    """Its body on any person's rig: skin, hands, claws, tail. `tail`: False, or the four joints of one that is held another way."""
    g = f.rig; bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")]; g.build = (1.0, 1.0, 0.0); g.fat.update(pelvis=1.7, spine=1.7, chest=1.8, neck=1.2, thighL=1.3, thighR=1.3)
    P, F, _ = sculpt(lambda P: slim_body(P, R.HUMAN), (-64, -28, 0.2), (64, 30, 164), 0.8 if kit.fine else 1.5, ("slim lizard", SCULPT, sorted(R.HUMAN.items()))); P = P * 0.01; F = outward(P, F); f.pelt = f.skin(bones, solid(P, F, SKIN(), tint=liz_hide(*hues, w)(P, normals(P, F)))); claw = paint(0x2a241a, kind="bone", rough=0.3)
    for i, s in enumerate("RL"):
        toe = V(g.bones[f"foot{s}"][2]); f.on(f"hand{s}", hand(g, s, None, 1.3, None, size=1.0, hex=hues[0], long=1.12)); f.on(f"foot{s}", [spike(toe + V((x * 0.052, -0.042 + abs(x) * 0.02, 0.0)), (x * 0.3, -1, -0.35), 0.045, 0.010, claw) for x in (-1, 0, 1)])
    if tail:
        T = [(0, 0.10, 0.95), (0.05, 0.32, 0.90), (0.13, 0.52, 0.76), (0.22, 0.66, 0.54)] if tail is True else list(tail); [g.hang(f"tail{i}", "pelvis" if i == 0 else f"tail{i - 1}", T[i], T[i + 1], (50, 36, 26)[i], 4.5, 0.03) for i in range(3)]; L = [V(p) for p in spline([(0, 0.0, 0.96)] + T, 14)]; n = len(L); o = tube(L, [0.082 * (1 - i / (n - 0.6)) ** 0.8 for i in range(n)], SKIN(), seg=20, n=1); Q = np.array([v.co[:] for v in o.data.vertices]); store(o.data, "tint", liz_hide(*hues, w)(Q, N_of_(Q, L))); f.skin(["pelvis", "tail0", "tail1", "tail2"], o)


def N_of_(P, L): L = np.array([p[:] for p in L]); q = P - L[np.argmin(np.linalg.norm(P[:, None] - L[None], axis=2), 1)]; return q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)


def cuff(f, bone, span=(0.45, 0.85), mat=None, inlay=None, plates=9):
    """A band that fits its limb, turned up at both ends, with a row of cut stones."""
    if not hasattr(f, "pelt_"): f.pelt_ = np.array(skin_points(f.pelt)[0])
    _, a, c = f.rig.bones[bone]; a, c = np.array(a, float), np.array(c, float); ax = (c - a) / np.linalg.norm(c - a); mat = mat or old_gold(); u = np.cross(ax, (0, 1, 0.01)); u /= np.linalg.norm(u); v = np.cross(ax, u); out = []; R_, L = [], []
    for t in np.linspace(*span, 9): q = a + (c - a) * t; d = f.pelt_ - q; k = (np.abs(d @ ax) < 0.014) & (np.linalg.norm(d, axis=1) < 0.14); d = d[k]; x, y = d @ u, d @ v; m = u * (x.max() + x.min()) / 2 + v * (y.max() + y.min()) / 2 if k.sum() > 6 else u * 0; L.append(q + m); R_.append(np.percentile(np.linalg.norm((d - m) - np.outer((d - m) @ ax, ax), axis=1), 92) if k.sum() > 6 else (R_[-1] if R_ else 0.05))
    up = (1.16, 1.15, 1.07, 1.09, 1.09, 1.09, 1.07, 1.15, 1.16); out.append(tube([V(p) for p in L], [r * k + 0.002 for r, k in zip(R_, up)], mat, seg=40, n=5, round_ends=False)); r = R_[4] * 1.09 + 0.004; m = L[4]
    return out + [ball(V(m + (u * math.cos(q) + v * math.sin(q)) * r), (0.011, 0.011, 0.013), inlay or chitin(0x2f8f78, 0.34)) for q in np.linspace(0, 6.283, plates + 1)[:-1]]


def collar(f, rows, centre=(0, 0.005, 1.35), high=60, low=-2, side=26, out=0.006):
    """A broad collar of beads that lies on the neck and shoulders. `rows`: (material, share of the breadth, beads round it)."""
    P, _, F = skin_points(f.pelt); tree = BVHTree.FromPolygons([V(p) for p in P], [tuple(map(int, t)) for t in F]); C = np.array(centre, float); n = 240 if kit.fine else 120; edges = np.cumsum([0] + [r[1] for r in rows]); edges = edges / edges[-1]; parts = []
    def spot(q, t, off): lo = low + (side - low) * abs(math.sin(q)) ** 2; e = math.radians(high + (lo - high) * t); d = np.array((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e))); hit = tree.ray_cast(V(C + d * 0.6), V(-d), 0.62)[0]; r = np.linalg.norm(np.array(hit) - C) if hit else 0.16; return C + d * (min(r, 0.26) + off)
    for (mat, _, beads), t0, t1 in zip(rows, edges, edges[1:]):
        m = 7 if kit.fine else 4; Q = [spot(q, t0 + (t1 - t0) * i / m, out + 0.012 * math.sin(math.pi * (0.10 + 0.80 * i / m)) * (0.35 + 0.65 * abs(math.sin(q * beads / 2)) ** 0.6)) for q in np.linspace(0, 6.283, n, endpoint=False) for i in range(m + 1)]; k = m + 1
        o = mesh([V(p) for p in Q], [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(m)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008; parts.append(o)
    f.skin(["chest", "neck"], parts)


def pose_body(P, arms):
    """From the waist up, for one who sits in something: the waist at 0, `arms`: (shoulder, elbow, hand) in centimetres."""
    d = pool(egg(P, (0, 1, 6), (11.5, 9.5, 12)), egg(P, (0, 0, 24), (14.5, 11, 14)), k=6); d = melt(d, limb(P, [(0, 1, 34), (0, -1, 43), (0, -3, 49)], (9, 7.6, 7.0)), 5)
    for s, e, h in arms: s, e, h = (np.array(v, float) for v in (s, e, h)); g = h - e; g = g / np.linalg.norm(g); d = melt(d, pool(egg(P, s, (5.6, 5.8, 6.2)), limb(P, [s, (s + e) / 2, e], (5.0, 4.7, 3.5)), limb(P, [e, e * 0.7 + h * 0.3, h], (3.5, 4.1, 2.4)), k=2), 2.5); d = melt(d, pool(egg(P, h + g * 2, (3.4, 3.4, 3.0)), *[limb(P, [h + g * 2 + (0, 0, z), h + g * 4.6 + (0, 0, z), h + g * 3.6 + (-3.0 * np.sign(s[0]), 0, z)], (1.2, 1.1, 0.8)) for z in (-2.2, 0, 2.2)], k=0.5), 1.2)
    return d


def circlet(h, mat, at=(0, 3.0, -0.5), lean=0.30, wide=1.25, thick=0.42):
    """A band round the head behind the eyes and under the jaw. Returns it and a finder: angle from the top -> point on it, way out."""
    tree = BVHTree.FromPolygons([V(p) for p in h.V], [tuple(map(int, t)) for t in h.F]); C = np.array(at, float); v = np.array((0, -lean, 1.0)); v /= np.linalg.norm(v); ax = np.array((0, 1.0, lean)); ax /= np.linalg.norm(ax)
    def spot(q, off=0.25): d = np.array((math.sin(q), 0, 0)) + v * math.cos(q); hit = tree.ray_cast(V(C + d * 30), V(-d), 40)[0]; return C + d * ((np.linalg.norm(np.array(hit) - C) if hit else 7.0) + off), d
    return tube([V(spot(q)[0]) for q in np.linspace(0, 6.283, 64)], [(wide, thick)] * 64, mat, seg=12, n=1, side=tuple(ax)), spot
