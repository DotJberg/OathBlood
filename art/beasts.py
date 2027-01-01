"""Animals that walk like people. One head and one body serve them all: an animal is a list of measures, a coat and a kit.

`head(f, w, FOX, coats)` sculpts, furs and seats a head; `folk(w, ...)` builds a whole bare animal on the joints of R.BEAST.
"""
from outfit import *
import heads
from clay import egg, limb, melt, carve, crease, pool, mirror, sculpt
from heads import linear, eye_angles, EYE_R
from rig import STAND

# Heads are in centimetres, eyes near height 2, nose along -Y. `snout`: points (y, z, radius) from the brow to the nose; `wide` squeezes it (1 is round);
# `open`: no chin and nothing below the lips, for a head that gets a lower jaw of its own (drakes.maw). `ear`: root, middle, tip, two radii, how flat; `beady`: (x, y, z, r, colour) for eyes at the sides of the head instead of ones with lids.
ANIMAL = dict(skull=(7.4, 8.6, 6.8), cheek=(5.0, -1.0, -1.6, 4.2, 5.2, 4.8), snout=((-4.5, 0.6, 5.0), (-10, -1.3, 3.7), (-15, -2.2, 3.1), (-18, -2.6, 2.4)), wide=1.0, chin=0.62, brow=1.3, mouth=0.55,
              ear=((4.6, 2.0, 6.0), (6.8, 1.8, 12.0), (8.2, 0.6, 19.5), 4.0, 3.2, 0.42), neck=(7.4, 8.6, 9.5), beady=None, open=False, eye_at=(4.0, -6.4, 2.3), eye=0.95, lid=0.36, low=0.30, slant=1.1, iris=0xe8b23a, skin=0x3e3a3c, pale=None, inner=0x9c6a62, bumps=0.0, ears="animal", paint=None)


def animal(**changes):
    assert not set(changes) - set(ANIMAL), set(changes) - set(ANIMAL); return {**ANIMAL, **changes}


def animal_shape(P, f):
    M = mirror(P); cx, cy, cz, *cr = f["cheek"]; flat = ((1, 0, 0), f["wide"]); S = f["snout"]; d = pool(egg(M, (0, 1.5, 2.4), f["skull"]), egg(M, (cx, cy, cz), cr), k=3)
    d = melt(d, limb(M, [(0, y, z) for y, z, _ in S], [r for *_, r in S], flat=flat), 3.0); c = f["chin"]
    if not f["open"]: d = melt(d, limb(M, [(0, y * 0.95, z - r * 0.80) for y, z, r in S], [r * c for *_, r in S], flat=flat), 1.2)
    lip = limb(M, [(r * f["wide"] * 0.96, y + (0.4 if i == len(S) - 1 else 0), z - r * 0.62) for i, (y, z, r) in enumerate(S)] + [(0, S[-1][0] - S[-1][2] * 0.95, S[-1][1] - S[-1][2] * 0.55)], [0.05] * (len(S) + 1)); d = crease(d, lip, 0.34, f["mouth"])
    if f["open"]: d = np.maximum(d, np.minimum(np.interp(-M[:, 1], [-s[0] for s in S], [s[1] - s[2] * 0.62 for s in S]) - M[:, 2], S[0][0] - 0.5 - M[:, 1]) * 0.8)  # the roof of the mouth
    ey = f["eye_at"]; b = f["brow"]
    if b: d = melt(d, limb(M, [(ey[0] * 0.2, ey[1] - 0.2, ey[2] + 1.7), (ey[0], ey[1] - 0.2, ey[2] + 2.2), (ey[0] + 2.4, ey[1] + 2.8, ey[2] + 0.9)], (b, b * 1.04, b * 0.7)), 1.6)
    if f["beady"]: x, y, z, r, _ = f["beady"]; q = np.linalg.norm(M - np.array((x, y, z), np.float32), axis=1); d = melt(d, q - r - 0.32, 0.9); d = crease(d, q - r - 0.45, 0.25, 0.22); d = np.maximum(d, -(np.linalg.norm(M - np.array((x + r * 0.55, y - r * 0.35, z), np.float32), axis=1) - r * 0.95))
    else:
        q = np.linalg.norm(M - np.array(ey, np.float32), axis=1); e = EYE_R * f["eye"]; d = carve(d, limb(M, [(ey[0] - 0.7, ey[1] - 2.0, ey[2] - 0.7), (ey[0] + 0.6, ey[1] - 1.0, ey[2] - 0.5)], (1.1, 1.0)), 1.5); d = melt(d, q - e - 0.22, 0.6)
        side, up, a, b_ = eye_angles(M, f); d = carve(d, np.maximum(np.where(M[:, 1] < ey[1], np.maximum(np.maximum(up - a, b_ - up) * e, np.maximum(np.abs(side) - 0.95, 0) * e), 5.0), q - e - 0.9), 0.1); d = np.maximum(d, -(q - e + 0.05))
    if f["bumps"]: d = d + f["bumps"] * np.maximum(0, np.sin(P[:, 0] * 2.3 + np.sin(P[:, 2] * 0.9)) * np.sin(P[:, 1] * 1.9 + P[:, 2] * 0.8) * np.sin(P[:, 2] * 2.4)) * -1.0
    d = melt(d, limb(M, [(0, 4, -2), (0, 8, -10), (0, 9, -16)], f["neck"]), 3)
    if f["ear"]:
        a, m, t, r0, r1, k = f["ear"]; a, m, t = (np.array(p, float) for p in (a, m, t)); face_ = (0.25, -1, 0.15); ear = limb(M, [a, m, t], (r0, r1, 0.15), flat=(face_, k)); s = np.array((0, -r0 * 0.5, 0)); ear = carve(ear, limb(M, [a + (t - a) * 0.05 + s, m + s * 0.9, a + (t - a) * 0.88 + s * 0.4], (r0 * 0.70, r1 * 0.68, 0.1), flat=(face_, k * 1.3)), 0.5); d = melt(d, ear, 1.0)
    return d


def animal_tint(P, f):
    M = mirror(P); C = np.tile(linear(f["skin"]), (len(P), 1)); to = lambda C, hue, k: C + (hue - C) * np.clip(k, 0, 1)[:, None]; S = f["snout"]; y0 = S[0][0]
    if f["pale"] is not None: mid = np.interp(-P[:, 1], [-s[0] for s in S], [s[1] - s[2] * 0.35 for s in S]); C = to(C, linear(f["pale"]), np.clip((mid - P[:, 2]) * 0.8 + 0.3, 0, 1))
    n = np.sin(P @ (1.7, 0.9, 1.3)) * np.sin(P @ (-1.1, 1.6, 0.8)); C = C * (1 + 0.16 * n)[:, None]; lipz = np.interp(-P[:, 1], [-s[0] for s in S], [s[1] - s[2] * 0.62 for s in S]); C = to(C, linear(0x1a100e), 0.8 * np.exp(-(((P[:, 2] - lipz) / 0.32) ** 2)) * (P[:, 1] < y0 * 0.95 - 2))
    if f["beady"]: c, r = np.array(f["beady"][:3]), f["beady"][3]
    else: c, r = np.array(f["eye_at"]), EYE_R
    C = to(C, linear(0x120d0d), np.exp(-np.maximum(np.linalg.norm(M - c, axis=1) - r - 0.25, 0) * 3))
    if f["ear"]: a, m = f["ear"][0], f["ear"][1]; C = to(C, linear(f["inner"]), 0.9 * np.clip((np.linalg.norm(M - np.array((0, 1.5, 2.4)), axis=1) - 8.6) / 1.5, 0, 1) * np.clip((np.array(a[1]) - 0.3 - P[:, 1]) * 1.2, 0, 1) * (P[:, 1] > -6) * (P[:, 2] > 0))
    if f["paint"]: hue, k = f["paint"](P); C = to(C, hue, k)
    return C


def head(f, spec, coats=None, size=0.0166, at=(0, -0.055, 0.105), fuzz=1.0, pick=None, nose=0x171314, whiskers=0, count=1.0, rough=0.0, seat=None):
    """Sculpts a head and seats it. `coats`: colours of fur; `pick(points, normals)` gives each colour's share (default: coat, darker crown, pale chin). None: bare skin or scales."""
    S = spec["snout"]; long = -S[-1][0] + S[-1][2]; ear = spec["ear"]; hi = max(12, (ear[2][2] if ear else 0) + 2); wide = max(11, (abs(ear[2][0]) if ear else 0) + 3, spec["cheek"][0] + spec["cheek"][3] + 2)
    h = Head(spec, V(seat) if seat is not None else joint(f, "head") + V(at), size, animal_shape, animal_tint, ((-wide, -long - 2, -18), (wide, 14 + (max(0, ear[2][1]) if ear else 0), hi)), eyes=not spec["beady"], rough=rough); y, z, r = S[-1]
    if spec["beady"]: x, ey, ez, er, hue = spec["beady"]; h.add([ball((s * x, ey, ez), er, paint(hue, kind="wet")) for s in (-1, 1)] + [ball((s * (x + er * 0.72), ey - er * 0.52, ez + er * 0.42), er * 0.17, paint(0xffffff, glow=1.2)) for s in (-1, 1)])
    if nose is not None: h.add([ball((0, y - r * 0.80, z + r * 0.42), (r * 0.62, r * 0.50, r * 0.46), paint(nose, kind="wet"))])
    if coats:
        eye_c, eye_r = (np.array(spec["beady"][:3]), spec["beady"][3] + 0.3) if spec["beady"] else (h.EYE, 1.62); ear_z = ear[0][2] + 1.5 if ear else 99; far = -S[0][0]; tip = long - 1.2
        muzzle = lambda p: np.clip((-p[:, 1] - far) / max(4, (long - far) * 0.6), 0, 1); ears = lambda p: np.clip((np.linalg.norm(p * (1, 1, 1) - (0, 1.5, 2.4), axis=1) - 9.4) / 2, 0, 1) * (p[:, 1] > -6) * (p[:, 2] > -1) if ear else 0 * p[:, 0]
        eye = lambda p: np.clip((np.linalg.norm(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - eye_c, axis=1) - eye_r) * 2, 0, 1); lip = lambda p: np.interp(-p[:, 1], [-s[0] for s in S], [s[1] - s[2] * 0.62 for s in S]); open_ = lambda p, n: eye(p) * np.clip(np.abs(p[:, 2] - lip(p)) * 2 - 0.25 + (p[:, 1] > S[0][0]) * 9, 0, 1) * (1 - 0.92 * ears(p) * np.clip(-n[:, 1] * 2, 0, 1)) * (p[:, 1] > -tip)
        def usual(p, n): under = np.clip((lip(p) + 1.0 - p[:, 2]) * 0.6, 0, 1); top = np.clip((n[:, 2] - 0.45) * 3, 0, 1) * (np.abs(p[:, 0]) < 2.8 + 2 * (p[:, 1] > -6)) * (1 - ears(p)) + 0.8 * ears(p); return [1 - 0.9 * np.clip(under + top, 0, 1), top, under]
        pick = pick or usual; lie = lambda p: np.stack([p[:, 0] * (0.10 + 0.06 * (1 - muzzle(p))), 1 - 0.7 * ears(p), -0.35 * (p[:, 2] < 3) + 0.2 + 1.2 * ears(p)], 1); size_ = lambda p: 0.20 + 0.80 * (1 - muzzle(p)) ** 1.5 * (1 - 0.65 * ears(p))
        for i, hue in enumerate(coats): h.grow(hair_paint(hue), int((26000, 13000, 13000, 9000)[min(i, 3)] * count), 4.4 * fuzz, lambda p, n, i=i: open_(p, n) * np.clip(pick(p, n)[i], 0, 1), lie, size=size_, lift=0.18, stiff=0.3, thick=0.055, clump=0.45, group=16, seed=5 + i)
    for i in range(whiskers): s = (-1, 1)[i % 2]; k = i // 2; h.add(tube([(s * r * 0.8, y + 0.8, z - 0.1 * k), (s * (r + 3.6), y + 1.2 + 0.6 * k, z + 0.9 - 0.8 * k), (s * (r + 7.5), y + 3.4 + k, z + 0.6 - 1.9 * k)], [0.07 if kit.fine else 0.16, 0.06 if kit.fine else 0.12, 0.02], paint(0xe8e0d0, kind="bone"), seg=6, n=5))
    f.head_ = h; return h


def antlers(h, tines=4, k=1.0, root=(3.4, 1.0, 8.0), mat=None):
    """In centimetres of the head."""
    bone = mat or paint(0xb8a078, kind="bone", grain=0.6); at = lambda x, y, z: V((root[0] + x * k, root[1] + y * k, root[2] + z * k))
    for s in (-1, 1):
        beam = [at(0, 0, 0), at(3.4, 2.5, 6), at(9.0, 4.0, 13), at(11.5, 1.5, 21), at(9.0, -2.0, 29)]; beam = [V((s * p.x, p.y, p.z)) for p in beam]; line = [V(p) for p in spline(beam, 8)]; h.add(tube(beam, [1.35, 1.15, 1.0, 0.8, 0.2], bone, seg=12, n=6), tube([beam[0] - (beam[1] - beam[0]) * 0.2, beam[0] + (beam[1] - beam[0]) * 0.12], [1.9, 1.7], bone, seg=14))
        for i, d, l in ((3, (0.2, -1, 0.55), 6.5), (11, (0.35, -0.9, 0.6), 7.5), (18, (0.2, -0.75, 0.9), 8.0), (25, (0.8, 0.1, 0.9), 6.0))[:tines]: p = line[min(i, len(line) - 1)]; q = V(d).normalized(); q.x *= s; h.add(tube([p, p + q * l * k * 0.55, p + q * l * k + V((0, 0, l * k * 0.25))], [0.8, 0.6, 0.1], bone, seg=10, n=4))


def curled_horns(h, r=5.0, turns=1.25, root=(4.6, 1.5, 6.5), thick=2.0, hex=0x9a8560):
    """A ram's: back, down and forward round the ear."""
    for s in (-1, 1): n = 26; pts = []; [pts.append(V((s * (root[0] + 0.8 + 5.2 * t ** 1.2), root[1] + r * (1 - 0.32 * t) * math.sin(q) + 0.5, root[2] + r * (1 - 0.32 * t) * (math.cos(q) - 1) + 1.0))) for t, q in ((i / (n - 1), i / (n - 1) * turns * 2 * math.pi) for i in range(n))]; h.add(tube(pts, [thick * (1 - 0.90 * (i / (n - 1)) ** 1.4) * (1 + 0.07 * math.sin(i * 2.6)) for i in range(n)], paint(hex, kind="bone", grain=0.7), seg=14, n=3))


# ---------------------------------------------------------------- bodies

def animal_body(P, J, girth=1.0, belly=1.0, leg=1.0, arm=1.0, feet="paw", tail=None, bumps=0.0):
    """Upright, on hocked legs; joints like R.BEAST. `tail`: ((x, y, z, radius in cm), ...)."""
    M = mirror(P); s, e, w, h, k, hk, an, toe = (np.array(J[n]) * 100 for n in ("shoulder", "elbow", "wrist", "hip", "knee", "hock", "ankle", "toe")); g = float(J["chest"][2]) * 100; q = girth; b_ = belly
    d = pool(egg(M, (0, 4, g - 27), (18 * q, 14.5 * q, 12)), egg(M, (0, 3 - 3 * (b_ - 1), g - 13), (16 * q * b_, 12.5 * q * b_, 14)), egg(M, (0, 1, g + 9), (24 * q, 18.5 * q, 19)), k=8)
    d = melt(d, limb(M, [(0, 2, g + 22), (0, -4, g + 32), (0, -10, g + 40)], (14 * q, 11.5 * q, 10 * q ** 0.5)), 6); d = melt(d, limb(M, [(5, 2, g + 29), s + (-2, 0, 3)], (8 * q, 8.5 * q)), 5); d = melt(d, egg(M, (10 * q, -13 * q, g + 14), (12 * q, 6.5, 9), (10, 0, 14)), 3.5)
    a, b = e - s, w - e; m = arm
    d = melt(d, pool(egg(M, s + (2, 0, -1), (10 * m, 10.5 * m, 11 * m)), limb(M, [s, s + a * 0.5, e], (8.6 * m, 8.4 * m, 6.2 * m)), egg(M, s + a * 0.55 + (1, -2.5, 2), (5.8 * m, 5.8 * m, 9), (0, -35, 0)), limb(M, [e, e + b * 0.3, w + b * 0.05], (6.2 * m, 7.6 * m, 4.3 * m)), k=3), 4); t = k - h; m = leg
    leg_ = pool(limb(M, [h + (1, 2, 4), h + t * 0.5 + (0.5, 1, 0), k], (13.5 * m, 12.5 * m, 8.4 * m)), limb(M, [k, k + (hk - k) * 0.35 + (0, 1.5, 0), hk], (8.4 * m, 7.8 * m, 4.4 * m)), limb(M, [hk + (0, 1.2, 0.5), an], (4.4 * m, 4.5 * m)), k=3); leg_ = melt(leg_, egg(M, hk + (0, 1.8, 0.6), (3.4 * m, 3.6 * m, 4)), 2)
    if feet == "paw": foot = egg(M, (an + toe) / 2 + (0, 1.5, 0.6), (7.6 * m, 9.5 * m, 4.6)); foot = pool(foot, *[egg(M, toe + (x * m, -1.5 + abs(x) * 0.35, 0.3), (2.9 * m, 5.2 * m, 3.3)) for x in (-5.4, -1.8, 1.8, 5.4)], k=1.4)
    elif feet == "claw": foot = pool(egg(M, an + (0, 0, -1.5), (4.6 * m, 5.0 * m, 4.4)), *[limb(M, [an + (0, 0, -2), toe + (x * 1.1 * m, -5.0 + abs(x) * 0.5, -0.2)], (3.0 * m, 1.9 * m)) for x in (-6.5, 0, 6.5)], limb(M, [an + (0, 1, -2), an + (0, 9 * m, -5)], (2.4 * m, 1.5 * m)), k=1.6)
    else: foot = limb(M, [an, an * 0.4 + toe * 0.6 + (0, 1.5, 2.0)], (4.4 * m, 4.9 * m))
    d = melt(d, melt(leg_, np.maximum(foot, 0.4 - M[:, 2]), 3), 5)
    if tail: d = melt(d, limb(P, [np.array(p[:3]) * 100 for p in tail], [p[3] for p in tail]), 4)
    if bumps: d = d - bumps * np.maximum(0, np.sin(P[:, 0] * 1.25 + np.sin(P[:, 2] * 0.5)) * np.sin(P[:, 1] * 1.25 + P[:, 2] * 0.6) * np.sin(P[:, 2] * 1.35 - P[:, 1] * 0.3)) ** 0.7
    return d


def hide_tint(back, belly, bars=None, seed=0):
    """Colours for bare or scaled skin: belly, back, and bars or blotches of a third."""
    a, b = linear(back), linear(belly)
    def tint(P, N):
        k = np.clip(0.55 - N[:, 1] * 0 + N[:, 1] * 1.4 + 0.5 * (np.abs(P[:, 0]) > 0.26), 0, 1)[:, None]; C = b + (a - b) * k; C = C * (1 + 0.14 * np.sin(P @ (31, 17, 23) + seed) * np.sin(P @ (-19, 29, 13)))[:, None]
        if bars is not None: s = np.clip(np.sin(P[:, 2] * 38 + 3 * np.abs(P[:, 0]) * 6 + 0.9 * np.sin(P[:, 0] * 23 + seed)) * 2.2 - 0.9, 0, 1)[:, None] * np.clip(k * 1.3 - 0.2, 0, 1); C = C + (linear(bars) - C) * s * 0.85
        return C
    return tint


def folk(w, coats=None, J=None, girth=1.0, belly=1.0, leg=1.0, arm=1.0, feet="paw", tail=None, brush=1.0, length=0.062, bare=None, build_=(1.22, 1.25, 0.0), skirt=(0.94, 0.46), tint=None, bumps=0.0, horn=0x2a2523, hands=(1.3, 1.3), curl=(None, None), hand_size=1.12, palm=0x2b2628, count=1.0, grow_tail=True):
    """A bare animal on two legs, ready for a head (`head`) and clothes. `coats`: fur (coat, dark back, pale front); or `tint(points, normals)` for skin. `bare(points)`: 1 where cloth or plate will lie and no fur grows."""
    J = dict(J or R.BEAST); g = Biped(J, hock=True); g.skirt_span, g.build = skirt, build_; q = girth; g.fat.update(pelvis=2.1 * q, spine=2.1 * q, chest=2.5 * q, neck=1.7, thighL=1.35 * leg, thighR=1.35 * leg); f = Body(g); at = lambda n: V(g.bones[n][1]); few = 1 if kit.fine else 3; thick = 0.0017 if kit.fine else 0.0046; names = []
    for i in range(len(tail or ()) - 1): g.hang(f"tail{i}", "pelvis" if i == 0 else f"tail{i - 1}", tail[i][:3], tail[i + 1][:3], max(20, 58 - 14 * i), 4.5, 0.04); names.append(f"tail{i}")
    bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "hand", "thigh", "shin", "hock", "foot")] + names; end = max([0.40] + [t[1] + t[3] * 0.01 for t in tail or ()]); lo, hi = ((-J["wrist"][0] - 0.24, -0.40 - 0.08 * q, 0.0), (J["wrist"][0] + 0.24, end + 0.06, J["head"][2] + 0.12)); up = max([t[2] + 0.08 for t in tail or ()] + [0])
    V_, F_, _ = sculpt(lambda P: animal_body(P, J, girth, belly, leg, arm, feet, tail, bumps), [v * 100 for v in lo], [hi[0] * 100, hi[1] * 100, max(hi[2], up) * 100], 1.1 if kit.fine else 1.9, ("animal", sorted((n, tuple(v)) for n, v in J.items()), girth, belly, leg, arm, feet, tail, bumps)); P_ = V_ * 0.01; N_ = normals(P_, F_)
    skin = f.skin(bones, solid(P_, F_, paint(0xffffff, kind="skin", tint=True, rough=0.42 if tint else None, grain=0.25 if tint else 0.0), tint=tint(P_, N_)) if tint else solid(P_, F_, paint(palm if coats is None else 0x4e4a4c, kind="skin")))
    if coats:
        coat, dark, pale = coats; tail_at = lambda p: np.clip((p[:, 1] - 0.24 * q) * 12, 0, 1) * (names != []); far = lambda p: np.clip((np.minimum(np.linalg.norm(p - np.array(at("handL")), axis=1), np.linalg.norm(p - np.array(at("handR")), axis=1)) - 0.06) * 12, 0, 1); worn = lambda p: (1 - bare(p) if bare else 1.0) * (1 - (0 if grow_tail else tail_at(p)))
        size = lambda p: np.where(p[:, 2] < 0.12, 0.25, np.where(p[:, 2] < 0.5, 0.60, 1.0)) * (0.35 + 0.65 * far(p)) * (1 + 1.1 * brush * tail_at(p)); hoof = lambda p: (p[:, 2] > 0.05) if feet == "hoof" else 1.0
        back = lambda p, n: np.clip(n[:, 1] * 1.6 + 0.1, 0, 1) * (p[:, 2] > 0.80) + tail_at(p) * 0.7; front = lambda p, n: np.clip(-n[:, 1] * 2.2 - 0.7, 0, 1) * (np.abs(p[:, 0]) < 0.17 * q) * (p[:, 2] > 0.8)
        flow = lambda p: np.stack([0.25 * p[:, 0] + 0.12 * tail_at(p), 0.35 + 0.9 * tail_at(p), -1 + 0.8 * tail_at(p)], 1); grow = dict(flow=flow, size=size, thick=thick, clump=0.5, group=14, stiff=0.4, steps=6 if kit.fine else 4)
        for hue, n_, l, up_, k, seed in ((coat, 60000, 1.0, 0.24, lambda p, n: 1 - 0.8 * np.clip(back(p, n) + front(p, n), 0, 1), 1), (dark, 34000, 1.3, 0.30, back, 2), (pale, 13000, 1.3, 0.30, front, 3)): f.skin(bones, fur(skin, hair_paint(hue), int(n_ * count) // few, length * l, lift=up_, where=lambda p, n, k=k: worn(p) * hoof(p) * k(p, n), seed=seed, **grow), whole=True)
    claw = paint(horn, kind="bone", rough=0.3)
    for s, x in (("L", 1), ("R", -1)):
        toe = V(g.bones[f"foot{s}"][2]); m = leg
        if feet == "paw": f.on(f"foot{s}", [spike(toe + V((i * 0.036 * m, -0.055 + abs(i) * 0.012, 0.004)), (i * 0.1, -1, -0.35), 0.050, 0.011, claw) for i in (-1.5, -0.5, 0.5, 1.5)])
        elif feet == "claw": f.on(f"foot{s}", [spike(toe + V((i * 0.072 * m, -0.055 + abs(i) * 0.034, 0.006)), (i * 0.35, -1, -0.30), 0.060, 0.013, claw) for i in (-1, 0, 1)])
        else: c = V(g.bones[f"foot{s}"][1]) * 0.35 + toe * 0.65; f.on(f"foot{s}", [loft([[V((c.x + y * 0.032 * m + math.cos(t) * 0.030 * m * r, c.y + 0.012 - 0.030 * (1 - z / 0.08) + math.sin(t) * 0.062 * m * r, z)) for t in np.linspace(0, 6.283, 20, endpoint=False)] for z, r in ((0.0, 1.14), (0.04, 1.02), (0.085, 0.80))], claw) for y in (-1, 1)])
        i = "RL".index(s); f.on(f"hand{s}", hand(g, s, paint(palm, kind="leather", rough=0.45), hands[i], curl[i], size=hand_size))
        if curl[i]:
            m_ = axes(g, s) @ Matrix.Scale(HAND * hand_size, 4)
            for pts, _ in heads.finger_lines(1.3, curl[i], 0.4): a, b = V(pts[-2]), V(pts[-1]); f.on(f"hand{s}", spike(m_ @ b, m_.to_3x3() @ (b - a), 0.045, 0.0085, claw))
    f.pelt, f.w = skin, w; return f


def mane(f, hexes, length=0.105, r=0.055, wide=0.150, deep=0.125, low=0.0, count=30000):
    """Long hair round the neck, over the shoulders: hides where the head joins."""
    c = joint(f, "neck"); line = [(wide * math.sin(q), c.y + 0.03 - deep * math.cos(q), c.z + 0.005 - low - 0.055 * math.cos(q)) for q in np.linspace(0, 6.28, 20)]; f.skin(["chest", "neck"], ruff(line, [r] * 20, hexes, count, length, lambda p: np.stack([p[:, 0] * 2.6, (p[:, 1] - c.y) * 2.2, 0 * p[:, 0] - 0.9], 1), 11, leather(0x2b2628), 0.38), sharp=3, whole=True)


def rune(): return paint(0x5cc8ff, glow=2.6)


def kilt(f, cloth=None, hide=None, trim=None, wide=0.165, low=(0.42, 0.46), z=0.94, a=0.203, b=0.168, charm=True, front=-0.150, rear=0.235):
    """Belt, two strips of cloth and a disc with a blue mark: what Ryole's beasts wear."""
    cloth = cloth or paint(TEAM); hide = hide or leather(); trim = trim or paint(0xa8743c, metal=True)
    for name, y, l in (("flapF", front, low[0]), ("flapB", rear, low[1])): o, tie = flap(f.rig, name, (0, y, z + 0.005), wide, l, cloth, len(name) + f.w, rag=0.05); f.by(tie, o)
    f.skin(["pelvis", "spine"], *belt(z, a, b, hide, 0.04, 0.062, False))
    if charm: f.on("pelvis", aim([lathe([(0.0, 0.016), (0.030, 0.014), (0.043, 0.006), (0.048, 0.0), (0.0, -0.004)], trim, 36, raw=True), tube([(0.036 * math.cos(q), 0.036 * math.sin(q), 0.013) for q in np.linspace(0.7, 5.6, 20)], [0.0045] * 20, rune(), seg=6, n=1)], (0, front + 0.008, z), (0, -1, 0.1)))


def bandolier(f, mat, wide=0.066, k=1.0, seed=0): f.skin(TORSO, sash([(0.20 * k, 0.17 * k, 1.40), (0.24 * k, 0.0, 1.475), (0.17 * k, -0.185 * k, 1.38), (0.04, -0.250 * k, 1.24), (-0.10 * k, -0.205 * k, 1.09), (-0.205 * k, -0.08, 0.98), (-0.19 * k, 0.12 * k, 0.96)], wide, mat, seed))


def beads(f, hexes=(0x3f9fd8, 0xc8a860, 0xd8d0bc), wide=0.17, deep=0.15, z=1.40, drop=0.09, n=30):
    c = joint(f, "neck"); glow = [paint(h, kind="wet") for h in hexes]; f.skin(["chest"], [ball((wide * math.sin(q), c.y + 0.04 - deep * math.cos(q), z - drop * math.cos(q) + 0.02), 0.013 + 0.005 * (i % 3 == 0), glow[i % len(glow)]) for i, q in enumerate(np.linspace(0, 6.283, n, endpoint=False))])


def settled(f, guard, going, attack, breath=1.3, stride=0.27, lift=0.13, sway=1.1, bounce=0.030, lean=9.0, arms=0.10, thick=0.17, heavy=1.0):
    f.moves = dict(idle=moves.idle(guard, breath), walk=moves.walk(going, stride, lift, sway, bounce, lean, arms), attack=attack, hit=moves.hit(guard, heavy), die=moves.die(guard, thick=thick, head=(-14, 0, 40))); f.guard = guard; return f


PROWL = dict(STAND, root=(0, 0, -0.06), hips=(2, 0, -12), spine=(4, 0, -8), head=(-24, 0, 12), footL=(0.04, -0.15, 0), footR=(-0.06, 0.14, 0), stepL=(0, 0, 6), stepR=(0, 0, -24), kneeL=(0.4, -1, 0), kneeR=(-0.6, -1, 0),
             handR=(-0.54, -0.14, 1.14), haftR=(-0.50, 0.35, 1), handL=(0.40, -0.34, 1.24), haftL=(0.7, -0.35, 0.7), elbowL=(1, 0.4, -0.5))


def trot(guard, **more): return {**guard, "hips": (6, 0, -4), "handR": (-0.42, -0.14, 1.02), "handL": (0.40, -0.24, 1.08), "footL": (0.03, 0, 0), "footR": (-0.03, 0, 0), **more}
