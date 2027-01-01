"""Faces, hands and other bare anatomy, sculpted in centimetres of a real person.

A head sits with its eyes at height 0, looks along -Y, and is 23 high. `HUMAN` lists every measure; another person or
people is the same list with some numbers changed: `face(nose=1.2, jaw=1.1)`.
"""
from clay import *

HUMAN = dict(skull=1.0, jaw=1.0, chin=1.0, brow=1.0, nose=1.0, nose_long=0.0, hook=0.0, cheek=1.0, fat=0.0, lips=1.0, eye=0.97, lid=0.25, low=0.22,
             slant=0.0, age=0.3, ears="round", ear=1.0, neck=1.0, mouth=0.0, frown=0.35, snub=0.0, jut=0.0, tuck=0.0, stoop=0.0, scar=0, eye_at=(3.25, -6.30, 0.0),
             skin=0xc98f6b, lip=0xa56650, blush=0.55, stubble=0.0, stubble_hex=0x4a3a30, grime=0.0, scalp=None, hairline=5.6, iris=0x44596a, paint=None, wide=1.0, long=1.0, freckles=0.0, fair=0.0, snarl=0.0,
             flesh=0.0, bridge=0.0, wings=0.0, drop=0.0, square=0.0, cleft=0.0, bags=0.0, her=0.0, smile=0.0, fill=0.0, jaw_drop=0.0)  # jaw_drop: a mouth wide open, how many centimetres the lower lip goes down (to 3.2). fill: 1 for one smooth slope from cheekbone to jaw. her: 1 for a woman, smile: how many centimetres one corner of the mouth is higher (below 0: the other one); both only near by. flesh: 1 on cards, a full neck with a throat and collarbones. bridge, wings: a broader nose between the eyes and at its foot; drop: a longer chin; square: corners of the jaw; bags: under the eyes. snarl: with `mouth` open, the upper lip drawn up, the nose wrinkled, the brow down on the eyes. wide, long: the finished face is stretched (see people.Head). fair: 0 a weathered soldier, 1 a smooth face that narrows to the chin, with a small mouth and a slender neck
EYE_R = 1.5


ORC = dict(HUMAN, skull=0.98, jaw=1.24, chin=1.25, brow=1.42, nose=1.42, nose_long=-0.5, snub=1.4, cheek=1.15, lips=0.9, jut=1.1, tuck=1.0, eye=0.9, lid=0.30, low=0.26, slant=0.5, age=0.6, frown=1.0, ears="long", ear=0.92, neck=1.25,
           skin=0x6d8246, lip=0x4c4a30, blush=0.35, grime=0.7, iris=0xd8861e, stubble=0.25, stubble_hex=0x2e3a1e)


def face(**changes):
    assert not set(changes) - set(HUMAN), f"unknown measure {set(changes) - set(HUMAN)}"
    return {**HUMAN, **changes}


# Twelve ways in which a face differs from the one a faction lists: added to its measures on cards. `apart` moves the eyes.
KINDS = (dict(jaw=0.10, square=0.8, chin=0.10, brow=0.12, nose=-0.05, wide=0.03, cleft=0.7),
         dict(jaw=-0.07, nose=0.10, nose_long=0.6, hook=0.7, bridge=0.2, fat=-0.2, long=0.05, wide=-0.03, drop=0.4, apart=-0.18),
         dict(fat=0.45, wings=0.5, nose=0.06, snub=0.4, lips=0.10, wide=0.04, long=-0.03, apart=0.16, chin=-0.05),
         dict(age=0.35, bags=0.8, nose_long=0.4, lid=-0.03, cheek=0.06, frown=0.2, lips=-0.15, drop=0.2),
         dict(age=-0.30, snub=0.7, nose=-0.10, nose_long=-0.3, fat=0.25, eye=0.06, brow=-0.12, chin=-0.08, frown=-0.2, apart=0.10),
         dict(cheek=0.14, bridge=-0.3, nose=-0.06, wide=0.03, lid=-0.05, slant=0.15, fat=0.10, apart=0.14, brow=-0.10),
         dict(drop=0.8, long=0.05, chin=0.12, nose=0.04, hook=-0.3, lips=-0.10, lid=0.03, square=0.4, wide=-0.02, apart=-0.08),
         dict(wings=0.8, lips=0.22, bridge=0.4, cheek=0.08, nose=0.02, nose_long=-0.2, jut=0.15, apart=0.08, frown=-0.1),
         dict(brow=0.20, frown=0.35, low=-0.03, lid=-0.04, hook=0.5, bridge=0.5, jaw=0.05, age=0.15, square=0.3, apart=-0.12),
         dict(age=0.20, fat=0.55, bags=0.5, jaw=0.04, nose=0.12, wings=0.3, blush=0.25, chin=0.06, drop=-0.3, wide=0.03),
         dict(jaw=-0.09, chin=-0.10, jut=-0.3, nose=0.03, hook=0.3, lips=0.08, eye=0.05, cheek=0.05, long=-0.03, drop=-0.3),
         dict(nose=0.14, snub=-0.2, nose_long=0.2, wings=0.2, jut=0.3, cleft=0.4, cheek=-0.04, fat=0.10, age=0.10, square=0.2))
STARVED = {("outriders", 1), ("ice-bows", 2), ("militia", 2)}  # men who looked ill at the size of a card
# Faces that stayed hard at the size of a card (blade noses, hollow cheeks, a man's jaw on a woman): these measures replace the result, hooded or not.
MEND = {("ice-bows", 0): dict(age=0.35, nose_long=0.0, hook=0.0, bags=0.0, fat=0.30, nose=0.80), ("ice-bows", 2): dict(age=0.2, nose_long=-0.2, hook=0.0, snub=0.4, fat=0.35, nose=0.78, frown=0.1, cheek=1.0),
        ("thornthrower", 0): dict(age=0.55, square=0.0, cleft=0.0, nose_long=0.0, fat=0.20, jaw=0.98), ("glade-runners", 1): dict(age=0.5, nose_long=0.0, hook=0.0, bags=0.0, fat=0.20, nose=0.9),
        ("harpooners", 0): dict(age=0.2, fat=0.40, nose=1.10, square=0.0, cleft=0.0, bags=0.0, frown=0.1, stubble=0.0), ("wave-dancers", 0): dict(jaw=0.82, chin=0.76, cheek=1.04, fat=0.20, frown=0.0, lips=1.25, age=0.1)}
MOUTHS = ({}, dict(mouth=0.20), dict(smile=0.34), {}, dict(mouth=0.15, smile=-0.16), dict(smile=-0.34))  # level, a little open, one corner higher: the women's; the men keep theirs level
# How far the people of a faction differ from each other, and what they share. By the script that draws them.
KIN = {"humans": (1.0, {}), "academy": (0.8, {}), "guildhall": (0.9, {}), "dwarves": (0.8, {}),
       "elves": (0.65, dict(wide=-0.03, long=0.06)), "highlands": (0.75, dict(age=0.12, blush=0.10, long=0.04)), "rivers": (0.6, dict(fair=0.10, blush=-0.12, frown=-0.1, wide=-0.02, long=0.05))}
KIN.update({b: KIN[a] for a, more in dict(humans="units kingdom", academy="ryole", guildhall="clockwork", elves="wildwood", highlands="summits", rivers="deep").items() for b in more.split()})


def someone(f, script, unit, place):
    """The face `f` as another person of its faction: number `place` on the card of `unit`. The three on a card are never of one kind."""
    import zlib
    much, shared = KIN[script]; n = zlib.crc32(unit.encode()); own = KINDS[(n + 5 * place) % 12]; f = {**f, "fat": 0.35 * f["fat"] - 0.10}; soft = 0.35 if f["her"] else float(np.clip((f["jaw"] - 0.80) / 0.16, 0.35, 1))  # a woman's jaw and brow stay hers
    if f["her"]: f.update(jaw=0.83 + 0.4 * (f["jaw"] - 0.83), chin=0.76 + 0.4 * (f["chin"] - 0.76), brow=0.62 + 0.3 * (f["brow"] - 0.62), nose=min(f["nose"], 0.95), hook=0.5 * f["hook"], fat=max(f["fat"], 0.0))
    if f["her"] and not f["mouth"]: f.update(MOUTHS[(n // 12 + place) % 3 + 3 * (n // 36 % 2)])
    for k in {**own, **shared}:
        if k != "apart": f[k] = f[k] + own.get(k, 0) * much * (soft if k in ("jaw", "brow", "square", "chin", "cleft", "wings", "drop", "nose", "frown", "bags", "hook") else 1) + shared.get(k, 0) * (soft if k == "long" else 1)
    for k, lo, hi in (("fat", -0.35, 0.8), ("age", 0.0, 1.0), ("fair", 0.0, 1.0), ("jaw", 0.80, 1.22), ("chin", 0.70, 1.25), ("brow", 0.60, 1.36), ("lips", 0.80, 1.45), ("lid", 0.16, 0.38), ("low", 0.17, 0.30), ("frown", 0.0, 1.1), ("hook", 0.0, 1.2), ("nose_long", -0.4, 0.9), ("nose", 0.70, 1.36), ("wide", 0.92, 1.09), ("long", 0.90, 1.10), ("blush", 0.15, 1.1)): f[k] = min(hi, max(lo, f[k])) if lo <= f[k] or k in own or k in shared or k == "fat" else f[k]
    f["jaw"] -= 0.09 * (1 - soft); f["chin"] = max(0.68, f["chin"] - 0.06 * (1 - soft)); f["neck"] = min(f["neck"], 0.90) if soft < 0.6 else f["neck"]
    if (unit, place) in STARVED: f["fill"] = 0.6
    if f["her"]: f.update(fill=1.0, eye=min(1.30, f["eye"] * 1.09), lid=min(0.42, max(f["lid"], 0.30) * 1.16), low=max(f["low"], 0.25), lips=min(1.32, max(1.18, f["lips"] * 1.10)), square=0.0, bags=0.3 * f["bags"], brow=min(f["brow"], 0.66), frown=0.5 * f["frown"])
    x, y, z = f["eye_at"]; f["eye_at"] = (x + own.get("apart", 0) * (0.5 + 0.5 * much), y - 0.18 * f["her"], z); return f


def eye_angles(P, f):
    """How far a point lies sideways and up as seen from the eye, and where the lids end there."""
    q = P - np.array(f["eye_at"], np.float32)
    side = np.arctan2(q[:, 0], -q[:, 1]); up = np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1]))
    s = np.clip((side + 0.02) / 1.0, -1.3, 1.3)
    tilt = 0.05 + f["slant"] * 0.25
    arch = np.clip(1 - np.abs(s) ** 2.3, -0.6, 1)
    skew = 1 + 0.18 * s * (1 - s * s)  # the upper lid peaks towards the nose
    return side, up, f["lid"] * arch / skew - 0.02 + tilt * s, -f["low"] * arch * (1 + 0.15 * s) - 0.02 + tilt * s


def mouth_width(f): return (2.70 - 0.45 * f["fair"] if not f["flesh"] or f["eye_at"][0] < 2 else f["eye_at"][0] - 0.55 + 0.15 * f["her"]) - 0.42 * f["jaw_drop"]  # near by: from the inner edge of one iris to that of the other


def ease(z, at, to):
    """np.interp without corners: a bend in the skin would show as a line."""
    i = np.clip(np.searchsorted(at, z) - 1, 0, len(at) - 2); at, to = np.array(at), np.array(to); t = np.clip((z - at[i]) / (at[i + 1] - at[i]), 0, 1); return to[i] + (to[i + 1] - to[i]) * t * t * (3 - 2 * t)


def mouth_low(f):
    """How far a card face carries its mouth below where it was built: a third of the way from nose to chin, as in life. The chin gives the room."""
    nose = 4.6 + f["nose_long"]; return 0.0 if f["tuck"] or not f["flesh"] else 0.20 if f["her"] else float(np.clip(nose + 0.33 * (11.2 + 0.6 * f["drop"] - nose) - 6.42, 0, 0.8))


def warp(P, f):
    """What differs between card faces as a whole: the mouth lower between nose and chin, a woman's chin shorter, her jaw narrower against her cheekbones; one corner of the mouth drawn up."""
    P = P.copy(); x, z = P[:, 0].copy(), P[:, 2].copy(); her, m = f["her"], mouth_low(f)
    if not f["tuck"]: P[:, 2] -= ease(z, [-17, -13, -11.2, -7.4 - m, -5.6 - 0.8 * m if not her else -6.4, max(-4.6 - f["nose_long"], -5.6 + m) if not her else -4.8], [0, 0.90 * her, 0.90 * her, -m, -m, 0]); P[:, 0] /= 1 - 0.17 * her * ease(z, [-13, -10.5, -7.2, -1.2], [0, 1, 1, 0])
    s = f["smile"]; w = mouth_width(f) * (1 if s > 0 else -1); P[:, 2] -= abs(s) * np.exp(-((x - 1.05 * w) / 1.5) ** 2 - ((z + 6.2 + m) / 1.7) ** 2) * (P[:, 1] < -4); return P


def head_shape(P, f, detail=True):
    raw = still = P  # the neck does not turn with the jaw
    if f["jaw_drop"]: P = drop_jaw(P, f)
    if f["flesh"]: P, still = warp(P, f), warp(still, f)
    A = P.copy(); A[:, 0] += 0.10 * np.sin(P[:, 2] * 0.35 + 1.0) * (1 - f["flesh"] * (not f["tuck"]) * np.exp(-((P[:, 2] + 6.4) / 2.0) ** 2)) * np.clip(-P[:, 1] / 5, 0, 1)  # nobody is quite symmetric
    M = mirror(A); E_ = np.array(f["eye_at"], np.float32); u = f["jut"]; g = f["fair"]; L = lambda a, b: a + (b - a) * g; j, n, c, b, age = f["jaw"], f["nose"], f["cheek"], f["brow"], f["age"]
    d = pool(egg(M, (0, 0.8, 3.3), (7.4 * f["skull"], 9.3, 8.1)), egg(M, (0, -3.0, 4.0), (6.0, 5.7, 5.3)), k=2.0)
    d = pool(d, egg(M, (0, -3.4, -2.8), (5.3, 5.1, 6.0)), egg(M, (0, -3.0, -6.6), (L(4.5, 3.9) * j, 5.0, 3.6)), k=2.0)
    # Jaw, chin, the muscle that closes it
    her = f["her"] * f["flesh"]; near = f["flesh"] * (not f["tuck"])  # near: a card head, but no giant's
    if f["flesh"]:  # near by the lower edge of the jaw is as round as a finger is thick, and lies further in, so that it draws no line
        d = melt(d, limb(M, [(5.2 * j, 0.6, -2.6), ((L(5.0, 4.65) - 0.40 * her) * j, 0.0, -6.5 + 0.7 * her), (L(3.65, 3.05) * j, -3.8 - u * 0.4, -8.7 + 0.25 * her), (1.5 * j, -6.3 - u, -9.6)], (1.25, L(1.5, 1.35), L(1.55, 1.4), 1.55)), 2.4)
    else: d = melt(d, limb(M, [(5.5 * j, 0.6, -2.6), (L(5.25, 4.9) * j, L(0.1, -0.2), -6.4), (L(3.7, 2.9) * j, L(-4.3, -4.7) - u * 0.5, -9.0), (1.1 * j, -7.2 - u, -10.0)], (1.2, L(1.25, 1.05), L(1.25, 1.05), 1.2)), 2.0)
    chin = f["chin"]
    if f["flesh"]: d = melt(d, limb(M, [(0, -7.65 - u + 0.40 * her, -9.55 - 0.6 * f["drop"]), (1.25 * chin, -7.35 - u + 0.40 * her, -9.45 - 0.6 * f["drop"])], (1.62 * chin, 1.45 * chin)), 2.4)  # a pad, broad and flat in front
    else: d = melt(d, egg(M, (0, -7.55 - u + 0.40 * her, -9.75 - 0.6 * f["drop"]), (1.95 * f["chin"], 1.75 * f["chin"], 1.80 + 0.25 * f["drop"])), 1.9)
    if f["square"]: d = melt(d, egg(M, (5.35 * j - 1.7 + 1.2 * f["square"], -0.7, -6.6), (1.4, 1.8, 1.5)), 1.8)
    if f["cleft"]: d = crease(d, limb(M, [(0, -9.4 - u, -8.9), (0, -9.3 - u, -10.4)], (0.05, 0.05)), 0.32, 0.22 * f["cleft"])
    d = melt(d, egg(M, (L(4.9, 4.6) * j, -1.6, L(-5.0, -4.2)), (L(1.05, 0.7 if not f["flesh"] else 1.0), 2.3, L(3.2, 2.6)), (0, 0, 15)), 2.0 + 0.8 * f["flesh"] + 0.8 * near)
    ball_ = egg(M, (0, -5.7, -6.1), (L(3.4, 2.75), L(3.65, 3.35), 2.9)) if not f["flesh"] else egg(M, (0, -5.0, -6.2), (4.3, L(3.95, 3.80), 3.2)); round_ = melt(d, ball_, L(1.6, 2.2))
    if near: w = np.clip((M[:, 0] - 2.6) / 3.0, 0, 1); w = w * w * (3 - 2 * w); round_ += (melt(d, ball_, L(1.6, 2.2) + 1.2) - round_) * w  # a softer blend on the cheek, not round the mouth
    d = round_
    # Cheekbone, cheek, brow
    if f["flesh"]:  # near by the cheekbone carries the face: highest below the outer corner of the eye, level with the middle of the nose, and from there back to the ear. The front of the cheek turns to the side on it, and below it falls in a little
        c = 1 + (1 - 0.5 * near) * (c - 1); fat = f["fat"]; lean = float(np.clip(0.75 - 1.1 * fat, 0, 1.1)); fill = f["fill"]; up_ = -0.35 * her
        d = melt(d, limb(M, [(6.7, 0.0, -1.2 + up_), (6.15 - 0.30 * her, -3.2, -1.65 + up_), (5.15, -5.55, -2.10 + up_), (3.6, -6.75, -2.75 + up_)], (0.70 - 0.25 * her, 1.02 - 0.72 * her, 1.30 * c - 0.65 * her - 0.22 * near * (1 - her), 0.95 * c), n=16), 1.9 + 1.1 * her + 0.9 * near * (1 - her))
        soft = max(fat, 0); d = melt(d, egg(M, (3.6, -5.6, -4.4), (1.4 + 0.9 * soft, 1.5 + 0.7 * soft, 1.8 + 0.7 * soft)), 2.0 + 0.8 * near)
        if fill: d = melt(d, limb(M, [(4.5 - 0.25 * her, -4.3, -3.4 - 1.0 * her), (4.0 * min(1, j + 0.08), -4.4, -6.6)], (1.45 + (0.25 + 0.10 * her) * fill, 1.30 + (0.25 - 0.10 * her) * fill)), 2.4 + 1.0 * her)
        d = d + (0.26 - 0.10 * near + (0.10 - 0.04 * near) * lean) * (1 - (0.6 + 0.3 * her) * fill) * np.exp(-(((M - np.array((5.3, -5.0, -5.4), np.float32)) / np.array((2.2, 3.0, 2.0), np.float32)) ** 2).sum(1))
        if not her: d = carve(d, egg(M, (6.75, -7.1, 0.15), (1.5, 1.9, 0.95)), 1.3 + 0.9 * near)  # the outer rim of the socket lies further back than brow and cheekbone
    else:
        d = melt(d, egg(M, (4.6, -3.0, L(-3.6, -2.7)), (1.9, 3.4, L(3.2, 2.7))), 2.2)
        d = melt(d, limb(M, [(5.9, -1.2, -0.9), (5.4, -4.4, -1.6), (3.9, -6.6, -2.4)], (0.85, 1.05 * c, 1.2 * c)), 2.4)
        d = melt(d, egg(M, (L(3.9, 3.7), L(-5.7, -5.5), L(-4.6, -3.5)), (L(1.9, 1.7) + f["fat"], 1.9 + 0.6 * f["fat"], 2.3 + 0.4 * f["fat"])), 1.6)
    if g and not f["flesh"]: d = melt(d, limb(M, [(4.1, -3.6, -4.6), (3.6, -4.6, -7.0)], (1.85 * min(1, 1.25 * g), 1.65 * min(1, 1.25 * g))), 2.2)  # flesh between cheekbone and jaw, where a narrow face falls in
    d = melt(d, limb(M, [(0.4, -7.75 + 0.35 * her, 1.4), (2.6, -7.65 + 0.40 * her, 1.95), (4.9, -6.2 + 0.25 * her, 1.55), (6.0, -4.6, 0.2)], (0.95 * b, 0.98 * b, 0.85 * b + 0.12 * f["flesh"] * (1 - her), 0.6 - 0.15 * her)), 1.5 + 0.7 * her)
    d = carve(d, egg(M, (3.1, -8.9 - 0.25 * her, -0.25), (1.95, 1.55, 1.15)), 1.3)
    d = carve(d, egg(M, (7.6, -5.2, 2.6), (1.3, 2.6, 2.4)), 1.8)  # temple
    if f["fat"] < 0 and not f["flesh"]: d = carve(d, egg(M, (6.0, -6.3, -5.6), (1.0 - 0.7 * f["fat"], 1.5, 2.4)), 2.6)  # a shallow hollow under the cheekbone
    if age > 0.6: d = melt(d, limb(M, [(4.6 * j, -4.2, -8.2), (3.3 * j, -6.6, -8.9)], (0.9 * age * (1 - 0.3 * near), 0.75 * age * (1 - 0.3 * near))), 1.4 + 1.6 * near)  # the jowls sink
    if f["flesh"]: d = melt(d, limb(M, [(0, -6.6 - u, -9.6), (0, -3.0, -8.9)], (1.5, 1.6), flat=((0, 0, 1), 0.8)), 1.9)  # the floor under the jaw runs back level, to below the corner of the eye
    # Nose
    tip = -10.05 - 0.25 * n - f["snub"] * -0.5; low = -3.5 - f["nose_long"]; hook = 0.35 * f["hook"]
    d = melt(d, limb(M, [(0, -8.2, 0.7), (0, -8.95 - hook, -0.9), (0, -9.65 - hook, low + 1.2), (0, tip, low)], (0.66 + 0.20 * f["bridge"], 0.72 + 0.22 * f["bridge"], 0.80 + 0.08 * f["bridge"], 0.92 * n)), 1.1)
    d = melt(d, limb(M, [(0.8, -7.6, -0.6), (1.1 * n, -8.35, low + 0.5)], (0.75, 0.9)), 1.2)
    d = melt(d, egg(M, (1.25 * n + 0.28 * f["wings"], -9.0, low - 0.15), (0.72 * n + 0.12 * f["wings"], 1.0, 0.72)), 0.7)
    d = melt(d, limb(M, [(0, tip + 0.5, low - 0.55), (0, -9.0, low - 1.0)], (0.38, 0.36)), 0.4)
    if detail:
        d = carve(d, limb(M, [(0.55 * n, -9.95, low - 1.15), (0.75 * n, -9.35, low - 0.8), (0.8 * n, -9.0, low - 0.1)], (0.42, 0.42, 0.24)), 0.2)
        d = crease(d, limb(M, [(1.75 * n, -8.35, low + 0.75), (2.05 * n, -8.6, low - 0.1), (1.75 * n, -8.9, low - 0.8)], (0.05, 0.05, 0.05)), 0.26, 0.24)
    # The fold from nose to mouth, and its deepening with age
    d = crease(d, limb(M, [(2.0, -8.95, -3.7), (2.9, -8.6, -5.2), (3.6, -7.9, -7.0)], (0.05, 0.05, 0.02)), 0.50 + 0.40 * near, (L(0.15, 0.04) + 0.26 * age) * (1 - 0.4 * f["flesh"] - 0.25 * near))
    d = melt(d, limb(M, [(1.7, -8.0, -1.55), (3.1, -7.95, -2.05), (4.6, -6.7, -1.6)], (0.16, 0.30 + 0.14 * age, 0.12)), 0.7) if not f["flesh"] else d  # tired eyes; near by the skin under the eye is flat, a part of the cheek
    if f["bags"] and not f["flesh"]: d = melt(d, limb(M, [(1.9, -7.9, -1.75), (3.2, -7.85, -2.15), (4.5, -6.7, -1.75)], (0.2, 0.42 * f["bags"], 0.15)), 0.7)
    # Lips
    w, l, gap = mouth_width(f) if f["flesh"] else L(2.70, 2.25), f["lips"], f["mouth"]; o = 0.22 * g * (1 - f["flesh"]); r, e = (0.30 - 0.10 * her) * f["flesh"], (0.13 + 0.10 * her) * f["flesh"]  # r: the lips of a relaxed mouth lie further back
    v = 0.34 * her; h_, k_ = (0.35 * (l - 1) - 0.16, 0.62 * l * (1 + 0.10 * her) - 0.62) if her else (0, 0)  # fuller lips grow away from the line between them, not over it
    d = melt(d, limb(M, [(0, -9.2 + o + 1.5 * r + 0.5 * h_ + v, -5.85 + h_), (0.75, -9.25 + o + 1.6 * r + 0.5 * h_ + v, (-5.76 if f["flesh"] else -5.72) + h_ + 0.05 * her), (L(1.75, 1.45) + 0.08 * f["flesh"], -8.95 + o + 1.3 * r + 0.5 * h_ + 0.4 * v, -5.98 + 0.7 * h_), (w, -8.3 + r, -6.36 + o + e)], tuple(x * (1 - 0.14 * f["flesh"]) for x in (0.42 * l - 0.06 * her, 0.45 * l - 0.04 * her, 0.38 * l, 0.12))), 0.6 + 0.3 * f["flesh"])
    d = melt(d, limb(M, [(0, -9.0 - u * 0.8 + o + 0.5 * r + 0.55 * k_, -7.0 - gap - 0.9 * k_), (L(1.2, 1.0) + 0.3 * f["flesh"], -8.9 - u * 0.8 + o + 0.6 * r + 0.55 * k_, -6.95 - gap - 0.85 * k_), (w, -8.2 - u * 0.4 + 0.5 * r, -6.5 - gap * 0.3 + o + e)], (0.62 * l * (1 + 0.10 * her), 0.56 * l * (1 + 0.10 * her), 0.14)), 0.6 + 0.12 * her)
    d = carve(d, limb(M, [(0, -9.9 + o, -6.42 - gap / 2), (0.7, -9.75 + o, -6.34 - gap / 2), (L(1.6, 1.4), -9.25 + o, -6.42 - gap / 2), (w + 0.15, -8.35, -6.42 - 0.25 * f["frown"] * (1 - f["flesh"]) + o + e)], (0.30 + gap * 0.6, 0.26 + gap * 0.55, 0.22 + gap * 0.35 - 0.05 * f["flesh"], 0.16 - 0.13 * f["flesh"])), 0.22)
    d = carve(d, limb(M, [(0, -9.65 - 0.46 * her, -4.75), (0, -9.75 - 0.44 * her, -5.45)], (0.16, 0.22)), 0.45 + 0.25 * her)
    if f["snarl"]:
        s = f["snarl"]; d = melt(d, limb(M, [(1.0, -9.15, -5.35), (2.5, -8.75, -4.95), (3.5, -7.9, -5.9)], (0.30 * s, 0.50 * s, 0.25 * s)), 0.8); d = carve(d, egg(M, (0, -8.3, -6.42 - gap / 2), (w * 0.98, 2.3, 0.25 + gap * 0.62)), 0.25)
        for z in (0.2, -0.7, -1.5): d = crease(d, limb(M, [(0.1, -9.3, z), (1.3, -8.6, z + 0.5)], (0.05, 0.04)), 0.20, 0.22 * s)
        d = melt(d, limb(M, [(0.7, -8.6, 0.55), (2.4, -8.45, 1.05), (4.4, -7.0, 2.1)], (0.70 * s, 0.62 * s, 0.35 * s)), 0.9)
    if near: d = melt(d, limb(M, [(0, -8.15 - u + 0.40 * her, -8.15), (1.7, -7.65 - u + 0.40 * her, -8.05)], (0.75, 0.65)), 1.5)  # flesh between lip and chin, so that the lip throws no shadow
    e_ = near; d = carve(d, limb(M, [(0, -9.35 - 0.40 * her - 0.55 * e_, -8.15 - 0.15 * her), (1.6, -8.8 - 0.40 * her - 0.60 * e_, -7.95 - 0.15 * her)], (0.32, 0.22)), 1.0 + 0.5 * e_)
    if not f["flesh"]: d = carve(d, egg(M, (w + 0.35, -8.35, -6.6), (0.22, 0.5, 0.3)), 0.7)
    if f["jaw_drop"]: d = d + 0.22 * f["jaw_drop"] * np.exp(-(((M - np.array((5.0, -5.6, -5.6), np.float32)) / np.array((1.9, 2.6, 2.3), np.float32)) ** 2).sum(1)); d = carve(d, gape(mirror(raw), f), 0.70)
    # Lids: a shell over the eyeball, opened between two curved edges
    q = np.linalg.norm(M - E_, axis=1); e = EYE_R * f["eye"]
    d = melt(d, q - e - 0.20, 0.6)
    side, up, top, bottom = eye_angles(M, f)
    if detail:
        lid = (np.abs(side) < 1.2) * np.clip(-M[:, 1] - 5.5, 0, 1) * np.exp(-np.maximum(q - e - 0.9, 0) * 3)
        d = crease(d, (up - top - 0.30 + 0.06 * her) * e, 0.13, (0.20 + 0.12 * her) * lid)
        d = crease(d, (up - bottom + 0.42) * e, 0.18, (0.05 + 0.18 * age) * (1 - 0.6 * f["flesh"]) * lid)
    hole = np.maximum(np.maximum(up - top, bottom - up) * e, np.maximum(np.abs(side - 0.03) - 0.95, 0.0) * e)
    hole = np.where(M[:, 1] < E_[1], hole, 5.0); d = carve(d, np.maximum(hole, q - e - 0.8), 0.10)
    d = np.maximum(d, -(q - e + 0.05))  # nothing inside the eyeball
    if detail:
        fr = f["frown"]; front = np.clip(-M[:, 1] - 3, 0, 1)
        d = crease(d, limb(M, [(0.6, -8.7, 0.9), (0.5, -8.9, 1.9), (0.8, -8.8, 2.9)], (0.05, 0.05, 0.02)), 0.22, 0.22 * fr)
        for z in (4.3, 5.3, 6.2): d = crease(d, M[:, 2] - z - 0.2 * np.sin(M[:, 0] * 0.9 + z), 0.16, 0.14 * age * front * np.clip(5 - M[:, 0], 0, 1))
        for a in (-0.35, 0.0, 0.35): d = crease(d, limb(M, [(5.1, -5.5, -0.1 + a), (6.1, -4.2, -0.25 + a * 2.6)], (0.04, 0.02)), 0.12, 0.12 * age * (1 - 0.6 * f["flesh"]))
    if f["scar"]:  # an old cut through one brow and down the cheek
        d = crease(d, scar_line(P, f["scar"]), 0.2, 0.16)
    # Ear
    s = f["ear"]
    if f["ears"] == "round":
        E = (M - np.array((7.05 * f["skull"], 1.3, -1.2), np.float32)) @ turned((12, 0, -22)).astype(np.float32) / s
        ear = egg(E, (0.45, 0.2, 0), (0.42, 1.55, 2.75))
        ear = carve(ear, egg(E, (1.0, 0.0, 0.1), (0.6, 1.05, 1.9)), 0.35)
        ear = melt(ear, limb(E, [(0.35, -1.0, 0.2), (0.75, -1.35, 1.5), (0.85, -0.2, 2.75), (0.95, 1.35, 2.0), (0.9, 1.65, 0.2), (0.7, 0.9, -1.6)], (0.2, 0.3, 0.32, 0.32, 0.28, 0.25)), 0.25)
        ear = melt(ear, limb(E, [(0.65, 0.4, 1.7), (0.72, 0.85, 0.3), (0.6, 0.2, -1.3)], (0.2, 0.26, 0.25)), 0.3)
        ear = melt(ear, egg(E, (0.5, -0.4, -2.35), (0.38, 0.7, 0.75)), 0.4)
        ear = melt(ear, egg(E, (0.35, -1.15, -0.3), (0.3, 0.35, 0.55)), 0.3)
    else:  # a long leaf, back and up
        a, t = np.array((6.4, 0.6, -0.8)), np.array((13.5, 4.8, 3.2)); a = a + (0, 0, 0)
        root, end = a, a + (t - a) * s
        ear = limb(M, [root, root * 0.55 + end * 0.45 + (0, 0, 0.9), end], (1.9 * s, 1.55 * s, 0.34), flat=((0.45, -1, 0.1), 0.34))
        ear = carve(ear, limb(M, [root + (1.2, -1.1, 0), root * 0.5 + end * 0.5 + (0.2, -0.9, 0.7), root * 0.22 + end * 0.78 + (0, -0.6, 0.2)], (1.0 * s, 0.85 * s, 0.15), flat=((0.45, -1, 0.1), 0.45)), 0.4)
    d = melt(d, ear * s if f["ears"] == "round" else ear, 0.6)
    # Neck
    k, t, b = f["neck"], f["tuck"], f["stoop"]; M = mirror(still) if f["jaw_drop"] else M  # `tuck` hides the end of the neck inside a bare body; `stoop` leads it back to a chest that is behind the head, not under it
    if f["flesh"] and not t: return melt(d, full_neck(M, f), 1.9)  # soft flesh: the throat runs into the jaw in a curve, not in a step
    neck = limb(M, [(0, 2.0, -5), (0, 2.6 + t * 1.5 + 4 * b, -12 + 3 * b), (0, 3.4 + t * 5 + 7 * b, -20 + 7 * b)], (5.4 * k, 5.4 * k - t, 6.4 * k - 4 * t))
    neck = melt(neck, limb(M, [(5.0 * k, 2.4, -5), (3.4 * k, -0.6 + 1.2 * f["flesh"] + t * 2 + 4 * b, -12 + 3 * b), (1.2, -2.4 + 1.2 * f["flesh"] + t * 7 + 7 * b, -18.5 + 7 * b)], (L(1.0, 0.7), L(1.15, 0.2), L(0.9, 0.1))), L(1.2, 3.0))
    if not f["flesh"]: neck = melt(neck, egg(M, (0, L(-2.7, -1.9) + 4 * b, -12.3 + 3 * b), (0.9, 0.95, 1.4)), L(1.2, 2.0))
    return melt(d, neck, 1.6)


def drop_jaw(P, f):
    """Where each point was with the mouth shut: the lower jaw has turned down round its joint under the ear, and the cheeks have stretched."""
    y, z = P[:, 1] - 0.6, P[:, 2] + 2.0; r = np.hypot(y, z); way = np.arctan2(-z, -y); rest, turn, pad = 0.43, f["jaw_drop"] / 9.4, 0.32 * f["jaw_drop"] / 9.4
    t = np.clip((way - rest + pad) / (turn + 2 * pad), 0, 1); way = way - turn * t * t * (3 - 2 * t) * np.clip((-0.4 - y) / 2.5, 0, 1); P = P.copy(); P[:, 1], P[:, 2] = 0.6 - r * np.cos(way), -2.0 - r * np.sin(way); return P


def gape(M, f): k = f["jaw_drop"]; return egg(M, (0, -8.2 + 0.18 * k, -6.45 - mouth_low(f) - 0.47 * k), (0.80 + 0.09 * k, 3.4, 0.10 + 0.62 * k), (-6 * k / 2.5, 0, 0))  # the open mouth, a tall oval


def full_neck(M, f):
    """A neck with flesh on it, three quarters as wide as the jaw, less on women and elves: the muscle from the ear to the collarbone is a soft swelling, not a cord."""
    g, j = f["fair"], f["jaw"]; slim = float(np.clip(max(g * 0.9, (0.96 - j) / 0.10 * (f["stubble"] == 0)), 0, 1)); slim = slim if not f["fill"] else 1.0 if f["her"] else 0.5 * slim; her = f["her"]; share = 0.85 - (0.18 + 0.03 * her) * slim + 0.05 * bool(f["fill"]) + 0.05 * max(0, f["fat"]) + 0.25 * max(0, f["neck"] - 1)
    k = share * (5.1 * j + 1.35) / 5.2; q = max(k, 0.86 - 0.04 * her)  # k: how wide, q: how deep from front to back
    d = limb(M, [(0, 1.6, -4), (0, 0.6, -11), (0, 1.5, -16), (0, 2.2, -20)], (4.8 * q, 5.0 * q, 5.1 * q, 6.2 * q), flat=((1, 0, 0), 0.86 * k / q))
    d = melt(d, limb(M, [(3.3 * k, 3.0, -5), (2.8 * k, -0.6, -12), (1.4 - 0.9 * her, 2.2 - 4.9 * q + 0.6 * her, -18.6)], (1.0 - 0.2 * her, 1.25 - 0.5 * her, 1.0 - 0.55 * her)), 3.2 + 1.0 * her)
    d = melt(d, limb(M, [(2.0 * k, 4.0, -11), (2.7 * k, 4.0, -15), (5.2 * q, 3.4, -20)], (1.5, 1.6, 2.1)), 3.0)  # down to the shoulders
    d = melt(d, egg(M, (0, 1.45 - 5.0 * q, -13.2), (1.1, 1.15 - 0.45 * g, 1.6)), 2.2)
    d = melt(d, limb(M, [(1.5, 2.0 - 5.7 * q, -18.9), (3.8, 2.4 - 5.1 * q, -18.5), (6.4 * q, 0.6, -18.0)], (0.75, 0.6, 0.55)), 1.6)  # collarbones
    return d if her else carve(d, egg(M, (0, 1.6 - 5.9 * q, -18.4), (1.0, 0.9, 1.1)), 1.3)


def scar_line(P, kind=1):
    """How far each point is, seen from the front, from an old cut through one brow and down the cheek."""
    Q = P[:, [0, 2]]; best = np.where(P[:, 1] < -3, 9.0, 99.0)
    face = ((-2.3, 4.6), (-3.3, 1.5)), ((-4.0, -1.7), (-4.7, -3.6)), ((-4.7, -3.6), (-4.9, -5.6)); skull = ((0.8, 10.2), (3.6, 6.6)), ((1.6, 8.0), (2.9, 9.2)), ((-4.6, 8.6), (-2.4, 7.4))
    for a, b in {1: face, 2: face + skull, 3: skull}[kind]:
        a, b = np.array(a), np.array(b); t = np.clip((Q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        best = np.minimum(best, np.linalg.norm(Q - a - t[:, None] * (b - a), axis=1) + (P[:, 1] >= -3) * 99)
    return best


def linear(hex): return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in (((hex >> s) & 255) / 255 for s in (16, 8, 0))])


def head_tint(P, f):
    """Skin is never one colour: blood in cheeks, nose, ears and lips, shade round the eyes, the shadow of a shaved beard."""
    open_ = gape(mirror(P), f) if f["jaw_drop"] else None
    if f["jaw_drop"]: P = drop_jaw(P, f)
    if f["flesh"]: P = warp(P, f)
    M = mirror(P); skin = linear(f["skin"]); C = np.tile(skin, (len(P), 1))
    spot = lambda c, r: np.exp(-(((M - np.array(c)) / np.array(r)) ** 2).sum(1))
    to = lambda C, hue, k: C + (hue - C) * np.clip(k, 0, 1)[:, None]
    red = skin * (1.05, 0.52, 0.48); warm = skin * (1.05, 0.86, 0.72); dusk = skin * (0.60, 0.45, 0.48)
    b = f["blush"] * 0.62; n = np.sin(P @ (2.1, 0.7, 1.9)) + np.sin(P @ (-1.8, 1.3, 2.6) + 2) + 0.7 * np.sin(P @ (4.9, -1.7, 3.3) + 1); C = to(C, red, 0.10 + 0.07 * n); C = to(C, skin * (0.80, 0.74, 0.62), 0.10 - 0.08 * n)  # blotches
    C = to(C, warm, 0.6 * np.clip((P[:, 2] - 3) / 5, 0, 1))
    C = to(C, red, b * (0.75 * spot((4.4, -6.8, -2.8), (2.0, 2.5, 1.8)) + 0.9 * spot((0, -11, -3.6), (1.5, 1.7, 1.3)) + 0.7 * spot((8, 1.5, -1), (1.6, 3, 4)) + 0.35 * spot((0, -9.5, -10), (2, 2, 1.5))))
    C = to(C, dusk, (0.45 + 0.35 * f["age"]) * (1 - 0.8 * f["her"] * f["flesh"]) * spot((2.6, -7.8, -1.3), (1.9, 1.4, 0.85)) + 0.62 * spot((3.0, -7.6, 0.95), (2.0, 1.5, 0.65)) + 0.75 * spot((1.9 * f["nose"], -8.7, -3.6 - f["nose_long"]), (0.32, 0.8, 0.7)))
    C = to(C, skin * (0.16, 0.08, 0.08), spot((0.68 * f["nose"], -9.6, -4.55 - f["nose_long"]), (0.34, 0.6, 0.28)))
    side, up, top, bottom = eye_angles(M, f); near = np.exp(-np.maximum(np.linalg.norm(M - np.array(f["eye_at"]), axis=1) - EYE_R - 0.35, 0) * 6)
    C = to(C, linear(0x3a201a), (0.6 + 0.3 * f["her"] * f["flesh"]) * near * np.exp(-np.abs(up - top) * 22) * (np.abs(side) < 0.95)); C = to(C, skin * (0.85, 0.40, 0.38), 0.7 * near * np.exp(-np.abs(up - bottom) * 16) * (np.abs(side) < 0.95))
    x = M[:, 0] / mouth_width(f); bow = np.clip(1 - np.abs(x) ** 2.2, 0, 1); z = P[:, 2] + 6.42 + f["mouth"] / 2 - (0.22 * f["fair"] * (1 - f["flesh"]) + (0.13 + 0.10 * f["her"]) * f["flesh"]) * np.clip(np.abs(x), 0, 1) ** 2
    lip = np.where(z > 0, ((0.86 - 0.20 * f["her"] * f["flesh"]) * f["lips"] + (0.1 + 0.06 * f["her"] * f["flesh"]) * np.sin(np.clip(np.abs(x) * (3.4 + 1.6 * f["her"] * f["flesh"]), 0, 3.1))) * bow ** (0.7 + 0.5 * f["flesh"]), (1.05 - 0.10 * f["flesh"]) * f["lips"] * bow ** (0.7 + 0.5 * f["flesh"])) + f["mouth"] / 2
    C = to(C, linear(f["lip"]), 0.62 * np.clip((lip - np.abs(z)) * 4 + 0.4, 0, 1) * (P[:, 1] < -7.6) * (x < 1))
    C = to(C, linear(f["lip"]) * (0.18 + 0.14 * f["her"] * f["flesh"]), np.exp(-(z / (0.13 + 0.45 * f["mouth"] * (f["mouth"] < 0.4) * f["flesh"] * np.clip(1 - x * x, 0, 1))) ** 2) * (P[:, 1] < -7.6) * (x < 1.02) * (1 - f["flesh"] * np.clip(x, 0, 1) ** 5))
    if f["snarl"]: C = to(C, np.array((0.030, 0.006, 0.006)), np.clip((P[:, 1] + 9.1) * 3, 0, 1) * np.clip((f["mouth"] * 0.62 + 0.30 - np.abs(z)) * 5, 0, 1) * (x < 1.0) * (P[:, 1] < -5.6))
    if f["scar"]: C = to(C, skin * (1.10, 0.74, 0.70), 0.75 * np.exp(-(scar_line(P, f["scar"]) / 0.26) ** 2))
    if f["grime"]:  # dirt in blotches, thicker in the folds under brow and jaw
        n = np.sin(P @ (1.1, 0.7, 0.9)) + np.sin(P @ (-0.8, 1.3, 1.6) + 2) + 0.8 * np.sin(P @ (2.9, -1.7, 2.3) + 1) + 0.6 * np.sin(P @ (-3.7, 4.1, 5.2)); C = to(C, skin * (0.50, 0.44, 0.40), f["grime"] * (0.55 * np.clip(n * 0.6 - 0.25, 0, 1) + 0.5 * spot((3.2, -7.4, 1.8), (2.2, 1.6, 0.5)) + 0.35 * np.clip((-8 - P[:, 2]) / 3, 0, 1)))
    if f["stubble"]: C = to(C, linear(f["stubble_hex"]), f["stubble"] * 0.62 * np.clip(beard_soft(P) * (1 + 0.18 * n), 0, 1))
    if f["freckles"]: g = np.sin(P[:, 0] * 9.1 + 3 * np.sin(P[:, 2] * 2.3)) * np.sin(P[:, 2] * 8.3 + 3 * np.sin(P[:, 0] * 1.9 + 1)); C = to(C, skin * (0.66, 0.42, 0.30), f["freckles"] * np.clip((g - 0.55) * 4, 0, 1) * (spot((3.0, -8.0, -2.4), (4.2, 3.0, 2.2)) + 0.4 * spot((0, -8, 4), (5, 4, 2))))
    if f["scalp"] is not None: C = to(C, linear(f["scalp"]), 0.85 * scalp_area(P, f["hairline"]) * (1 - np.clip((np.abs(P[:, 0]) - 7.0) / 0.8, 0, 1) * (f["ears"] == "long")))  # not the long ears
    if open_ is not None: C = to(C, np.array((0.085, 0.012, 0.014)), np.clip((0.30 - open_) * 5, 0, 1) * (P[:, 1] > -8.6))
    if f["paint"]:
        hue, k = f["paint"](P); C = to(C, hue, k)
    return C


def beard_depth(P):
    """How many centimetres a point lies below the upper edge of the beard."""
    return np.interp(np.abs(P[:, 0]), [0, 1.5, 2.6, 4.2, 5.6, 6.6, 8], [-4.3, -4.35, -4.6, -5.9, -4.6, -1.5, -0.8]) - P[:, 2]


def beard_area(P, thin=False):
    """1 where a man's beard grows, 0 elsewhere. `thin`: on the cheeks it thins out upwards, as grown hair does."""
    M = mirror(P); x, y, z = M.T; d = beard_depth(M); k = np.clip(d * 1.6 + 0.5, 0, 1)
    if thin: soft = np.clip((x - 2.6) / 1.4, 0, 1); k = k * (1 - soft) + np.clip((d + 1.0) / 3.4, 0, 1) ** 3 * soft
    k = k * np.clip((0.8 - y) * 1.2, 0, 1) * np.clip((z + 13.2) * 0.8, 0, 1)
    lips = (x < 2.75) & (np.abs(z + 6.5) < 1.05 * np.sqrt(np.clip(1 - (x / 2.85) ** 2, 0, 1)))
    under = np.exp(-(((x - 1.5) / 0.8) ** 2 + ((z + 7.9) / 0.5) ** 2))
    return k * ~lips * (1 - 0.35 * under)


def beard_soft(P):
    """The same without an edge: how dark a shaved beard looks."""
    return sum(beard_area(P + np.array(q)) for q in ((0, 0, 0), (0, 0, 0.7), (0, 0, -0.7), (0.6, 0, 0.3), (-0.6, 0, 0.3), (0, 0, 1.3), (0, 0, -1.3))) / 7


def scalp_area(P, line=5.6):
    """1 where the hair of the head grows. `line` is the height of the hairline over the brow."""
    M = mirror(P); x, y, z = M.T
    edge = np.interp(y, [-9.5, -6.5, -4.8, -3.0, -1.4, 0.6, 3.5, 10], [line, line + 0.6, line - 1.5, 0.6, -2.6, 1.6, -3.0, -6.5])
    return np.clip((z - edge) * 1.8 + 0.5, 0, 1)


def eyeball(f, n=96):
    """Points, faces and colours of an eye that looks along -Y, centred on 0. Its pole is the pupil."""
    a = np.concatenate([np.linspace(0, 0.62, n // 2), np.linspace(0.65, np.pi, n // 3)]); q = np.arange(n) * 2 * np.pi / n
    A, Q = np.meshgrid(a, q, indexing="ij"); r = EYE_R * f["eye"] * (1 + 0.055 * np.exp(-(A / 0.36) ** 4))
    V = np.stack([np.sin(A) * np.cos(Q) * r, -np.cos(A) * r, np.sin(A) * np.sin(Q) * r], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(a) - 1), np.arange(n), indexing="ij"); k = (j + 1) % n
    F = np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4)
    iris = linear(f["iris"]); rays = 0.5 + 0.25 * np.sin(Q * 23 + 2 * np.sin(Q * 7)) + 0.2 * np.sin(Q * 37 + A * 9); size = 0.45
    t = np.clip(A / size, 0, 1)[..., None]
    hue = iris * (0.75 + 0.5 * rays[..., None]) * (1.0 - 0.4 * t) + np.array((0.10, 0.05, 0.01)) * np.exp(-((t - 0.45) / 0.15) ** 2)
    hue = hue * (1 - 0.8 * np.clip((t - 0.80) / 0.2, 0, 1)); hue = np.where(A[..., None] < 0.205, 0.004, hue)
    white = np.array((0.56, 0.49, 0.43)) * (1 - 0.30 * np.clip((A[..., None] - 0.5) / 0.7, 0, 1) * (0.2, 1, 1))
    lid = np.clip(1.05 - 2.3 * np.clip(np.sin(A) * np.sin(Q) + 0.10, 0, 1), 0.14, 1)[..., None]  # the upper lid shades the eye
    C = np.where(A[..., None] < size, hue, white) * lid
    C = np.where((np.hypot(np.sin(A) * np.cos(Q) + 0.13, np.sin(A) * np.sin(Q) - 0.13) < 0.062)[..., None] & (A[..., None] < 1), 1.0, C)  # a painted glint, clear of the pupil
    return V, F, C.reshape(-1, 3)


# ---------------------------------------------------------------- hands, feet
# A right hand: wrist at 0, fingers along +Z, thumb towards +X, palm towards -Y. A held haft runs along X at `haft_at`.

def haft_at(r): return np.array((0.0, -1.5 - r, 7.7))


def finger_lines(grip=1.3, curl=None, spread=0.0, long=1.0):
    """Joints of the four fingers and the thumb. `grip` closes them round a haft; `curl` (degrees per joint) opens the hand instead."""
    out = []; c = haft_at(grip); R = grip + 0.95
    for x, l, k in ((3.05, 0.96, 0.95), (1.05, 1.04, 1.0), (-0.95, 1.0, 0.96), (-2.8, 0.84, 0.84)):
        if curl is None:
            ring = lambda a, far=1.0: (x * 0.97, c[1] + R * far * math.cos(math.radians(a)), c[2] + R * far * math.sin(math.radians(a)))
            pts = [(x, 0.15, 8.6), ring(75, 1.12), ring(135, 1.08), ring(195), ring(250, 0.98)]
        else:
            p, a = np.array((x, 0.15, 8.6)), math.radians(curl[0]); pts = [tuple(p)]
            for seg, more in zip((4.4 * l * long, 2.8 * l * long, 2.2 * l * long), (*curl[1:], 0)):
                p = p + np.array((x * spread * 0.12 * seg / 4, -math.sin(a), math.cos(a))) * seg; pts.append(tuple(p)); a += math.radians(more)
        out.append((pts, [1.0 * k, 0.94 * k, 0.88 * k, 0.80 * k, 0.66 * k][:len(pts)]))
    if curl is None: thumb = [(2.6, -0.8, 2.2), (4.3, -2.0, 5.0), (3.9, c[1] - R * 0.75, 6.4), (2.0, c[1] - R - 0.75, 7.3)]
    else: thumb = [(2.6, -0.8, 2.2), (4.8, -1.8, 5.0), (5.9, -3.0, 7.6 * long), (6.0, -4.2, 9.6 * long)]
    out.append((thumb, [1.55, 1.22, 1.08, 0.80])); return out


def hand_shape(P, grip=1.3, curl=None, thick=1.0, spread=0.0, long=1.0):
    d = limb(P, [(0, 0, -4), (0, 0, 0.5)], (3.0, 2.9), flat=((0, 1, 0), 0.72)); lines = finger_lines(grip, curl, spread, long)
    for i, (pts, _) in enumerate(lines[:4]): d = melt(d, limb(P, [(pts[0][0] * 0.45, 0, 1.0), pts[0]], (1.5, 1.22 * thick), 1), 1.4)
    d = pool(d, egg(P, (2.5, -1.0, 3.4), (1.5, 1.5, 2.8), (0, 25, 0)), egg(P, (-2.3, -0.9, 3.4), (1.4, 1.35, 2.9)), k=1.2)
    f = None
    for i, (pts, r) in enumerate(lines):
        g = limb(P, pts, [q * thick for q in r])
        for j in pts[1:-1]: g = melt(g, egg(P, j, (r[1] * 1.06 * thick,) * 3), 0.3)  # knuckles
        f = g if f is None else melt(f, g, 0.16)
        if i < 4: d = melt(d, egg(P, np.array(pts[0]) + (0, 0.35, 0.2), (0.95 * thick,) * 3), 0.7)
    return melt(d, f, 0.55)


def boot_shape(P, tall=17.0, toe=0.0):
    """A leather boot. The ankle is at 0, the ground at -9, the toes towards -Y."""
    d = limb(P, [(0, 0.2, -2), (0, 0.4, 4), (0, 1.0, tall)], (4.3, 4.4, 5.7))
    d = melt(d, egg(P, (0, 2.6, -5.6), (3.5, 3.9, 3.6)), 2.0)
    d = melt(d, limb(P, [(0, -1.5, -3.2), (0.2, -8.0, -5.4), (0.5, -13.5, -6.2 + toe)], (3.9, 3.9, 3.0)), 2.5)
    for z, y in ((-1.5, 0.35), (0.6, 0.15), (2.8, 0.0)): d = crease(d, P[:, 2] - z - P[:, 1] * y - 0.25 * np.sin(P[:, 0] * 0.9 + z), 0.55, 0.28)
    d = melt(d, np.hypot(np.hypot(P[:, 0], P[:, 1] - 1.0) - 5.7, (P[:, 2] - tall + 1.2) * 0.45) - 0.55, 0.3)
    return np.maximum(np.maximum(d, -8.9 - P[:, 2]), P[:, 2] - tall)


# ---------------------------------------------------------------- bare bodies, in hundredths of a board unit; `J` holds the joints

def brute(P, J, belly=1.0):
    """Orc: all shoulder, thick waist, long heavy arms."""
    M = mirror(P); s, e, w = (np.array(J[n]) * 100 for n in ("shoulder", "elbow", "wrist")); g = float(J["chest"][2]) * 100
    d = pool(egg(M, (0, 3, g - 29), (24, 18, 13)), egg(M, (0, -1, g - 15), (26 * belly, 20.5 * belly, 17)), egg(M, (0, 1.5, g + 8), (32, 21, 21)), k=9)
    d = melt(d, limb(M, [(0, 2, g + 24), (0, -9, g + 34), (0, -15, g + 40)], (15, 13.5, 12)), 7)
    d = melt(d, limb(M, [(6, 3, g + 33), (20, 4, g + 31), s + (1, 1, 3)], (9, 10, 9.5)), 6)  # neck to shoulder
    d = melt(d, egg(M, (13.5, -14.5, g + 13), (15.5, 8.5, 10.5), (12, 0, 14)), 3.5)
    d = melt(d, egg(M, (24, 7, g + 4), (9, 13, 17), (0, 14, 0)), 5)
    d = crease(d, limb(M, [(0, -23, g + 22), (0, -23, g + 6), (0, -21.5, g - 24)], (0.1, 0.1, 0.1)), 1.8, 1.7)
    for z, y in ((g - 2, -21), (g - 11, -21.5), (g - 20, -20.5)): d = crease(d, limb(M, [(0, y, z), (9, y + 1.5, z + 0.8)], (0.1, 0.1)), 1.6, 0.9)
    d = crease(d, limb(M, [(2, -22, g + 4.5), (14, -22, g + 2.5), (26, -14, g + 8)], (0.1, 0.1, 0.1)), 1.7, 1.6)
    a = e - s; up = np.array((0.3, -0.75, 0.55))
    arm = pool(egg(M, s + (3, 0, -2), (12.5, 13, 14), (0, -25, 0)), limb(M, [s, s + a * 0.55, e], (11, 10.4, 8.2)), egg(M, s + a * 0.58 + up * 3.2, (7.6, 7.6, 11), (0, -35, 0)), egg(M, s + a * 0.5 - up * 3.5, (7.4, 7.4, 13), (0, -35, 0)), k=3)
    b = w - e; arm = melt(arm, limb(M, [e - b * 0.04, e + b * 0.28, e + b * 0.62, w + b * 0.05], (8.4, 10.2, 8.0, 5.6)), 3); arm = melt(arm, egg(M, e + b * 0.30 + (3, -2, 1), (6, 6, 9.5), (0, -35, 0)), 2.5)
    return melt(d, arm, 4.5)


def beast_body(P, J, tail=None):
    """A lean wolf's body that walks upright: deep chest, thin waist, thighs of a hound."""
    M = mirror(P); s, e, w, h, k, hk, an, toe = (np.array(J[n]) * 100 for n in ("shoulder", "elbow", "wrist", "hip", "knee", "hock", "ankle", "toe")); g = float(J["chest"][2]) * 100
    d = pool(egg(M, (0, 4, g - 27), (18, 14.5, 12)), egg(M, (0, 3, g - 13), (16, 12.5, 14)), egg(M, (0, 1, g + 9), (24, 18.5, 19)), k=8)
    d = melt(d, limb(M, [(0, 2, g + 22), (0, -4, g + 32), (0, -10, g + 40)], (14, 11.5, 10)), 6); d = melt(d, limb(M, [(5, 2, g + 29), s + (-2, 0, 3)], (8, 8.5)), 5)
    d = melt(d, egg(M, (10, -13, g + 14), (12, 6.5, 9), (10, 0, 14)), 3.5); d = crease(d, limb(M, [(0, -18, g + 20), (0, -17, g - 14)], (0.1, 0.1)), 1.6, 1.0)
    a, b = e - s, w - e
    arm = pool(egg(M, s + (2, 0, -1), (10, 10.5, 11)), limb(M, [s, s + a * 0.5, e], (8.6, 8.4, 6.2)), egg(M, s + a * 0.55 + (1, -2.5, 2), (5.8, 5.8, 9), (0, -35, 0)), limb(M, [e, e + b * 0.3, w + b * 0.05], (6.2, 7.6, 4.3)), k=3); d = melt(d, arm, 4)
    t = k - h
    leg = pool(limb(M, [h + (1, 2, 4), h + t * 0.5 + (0.5, 1, 0), k], (13.5, 12.5, 8.4)), limb(M, [k, k + (hk - k) * 0.35 + (0, 1.5, 0), hk], (8.4, 7.8, 4.4)), limb(M, [hk + (0, 1.2, 0.5), an], (4.4, 4.5)), k=3)
    leg = melt(leg, egg(M, hk + (0, 1.8, 0.6), (3.4, 3.6, 4)), 2)
    foot = egg(M, (an + toe) / 2 + (0, 1.5, 0.6), (7.6, 9.5, 4.6)); foot = pool(foot, *[egg(M, toe + (x, -1.5 + abs(x) * 0.35, 0.3), (2.9, 5.2, 3.3)) for x in (-5.4, -1.8, 1.8, 5.4)], k=1.4)
    d = melt(d, melt(leg, np.maximum(foot, 0.4 - M[:, 2]), 3), 5)
    if tail: d = melt(d, limb(P, [np.array(p) * 100 for p in tail], (6, 8.5, 9, 6.5, 1.5)), 4)
    return d


WOLF = dict(mouth=0.0, eye_at=(4.0, -6.4, 2.3), eye=0.95, lid=0.36, low=0.30, slant=1.1, ears="wolf", skin=0x4a4648, iris=0x62e8cc, long=1.0, paint=None)


def wolf_shape(P, f):
    M = mirror(P); E_ = np.array(f["eye_at"], np.float32); l = f["long"]; q = np.linalg.norm(M - E_, axis=1); e = EYE_R * f["eye"]
    d = pool(egg(M, (0, 1.5, 2.4), (7.4, 8.6, 6.8)), egg(M, (5.0, -1.0, -1.6), (4.2, 5.2, 4.8)), k=3)
    top = limb(M, [(0, -4.5, 0.6), (0, -10.0 * l, -1.3), (0, -15.0 * l, -2.2), (0, -18.0 * l, -2.6)], (5.0, 3.7, 3.1, 2.4)); d = melt(d, top, 3.2)
    d = melt(d, limb(M, [(1.6, -9 * l, -3.0), (2.0, -13 * l, -3.8), (1.2, -17 * l, -3.9)], (2.7, 2.1, 1.7)), 1.6)  # lips
    d = melt(d, limb(M, [(0.8, -6.6, 4.0), (4.0, -6.6, 4.5), (6.4, -3.6, 3.2)], (1.3, 1.35, 0.9)), 1.6); d = crease(d, limb(M, [(0, -6, 6.2), (0, -10, 2.6)], (0.1, 0.1)), 1.0, 0.7)
    d = carve(d, limb(M, [(3.3, -8.4, 1.6), (4.6, -7.4, 1.8)], (1.1, 1.0)), 1.5); d = melt(d, q - e - 0.22, 0.6)
    side, up, a, b = eye_angles(M, f); d = carve(d, np.maximum(np.where(M[:, 1] < E_[1], np.maximum(np.maximum(up - a, b - up) * e, np.maximum(np.abs(side) - 0.95, 0) * e), 5.0), q - e - 0.9), 0.1); d = np.maximum(d, -(q - e + 0.05))
    for z in (0, 1, 2): d = crease(d, limb(M, [(0.6, -13.2 * l + z * 1.6, 1.2 + z * 0.25), (2.6, -12.6 * l + z * 1.6, -0.9)], (0.05, 0.05)), 0.32, 0.28)  # a snarl
    d = carve(d, np.maximum(M[:, 2] + 5.0, M[:, 1] + 5.5), 0.5)  # a flat palate: the jaw is its own piece
    h = f.get("ear", 1.0); tip = lambda x, y, z: (4.6 + (x - 4.6) * h, y, 6.0 + (z - 6.0) * h)
    ear = limb(M, [(4.6, 2.0, 6.0), tip(6.8, 1.8, 12.0), tip(8.2, 0.6, 19.5)], (4.0, 3.2, 0.15), flat=((0.25, -1, 0.15), 0.42)); ear = carve(ear, limb(M, [(4.9, 0.0, 6.6), tip(6.9, 0.0, 12.0), tip(8.0, -0.6, 17.6)], (2.8, 2.1, 0.1), flat=((0.25, -1, 0.15), 0.55)), 0.5)
    d = melt(d, ear, 1.0); return melt(d, limb(M, [(0, 4, -2), (0, 8, -10), (0, 9, -16)], (7.4, 8.6, 9.5)), 3)


def wolf_jaw(P, f):
    M = mirror(P); l = f["long"]
    d = limb(M, [(0, -2.5, -6.2), (0, -9 * l, -7.0), (0, -15.4 * l, -6.4)], (3.6, 2.5, 1.7), flat=((0, 0, 1), 0.72)); d = melt(d, limb(M, [(3.6, -1.0, -5.0), (2.6, -8 * l, -6.2), (1.2, -15 * l, -5.7)], (1.6, 1.2, 0.8)), 1.0)
    return carve(d, limb(M, [(0, -5 * l, -4.7), (0, -14 * l, -4.9)], (1.7, 0.9)), 0.6)


def wolf_tint(P, f):
    M = mirror(P); skin = linear(f["skin"]); C = np.tile(skin, (len(P), 1)); to = lambda C, hue, k: C + (hue - C) * np.clip(k, 0, 1)[:, None]
    side, up, a, b = eye_angles(M, f); near = np.exp(-np.maximum(np.linalg.norm(M - np.array(f["eye_at"]), axis=1) - EYE_R - 0.15, 0) * 4); C = to(C, linear(0x120d0d), near)
    C = to(C, linear(0x120d0d), np.exp(-(((P[:, 2] + 5.0) / 0.5) ** 2)) * (P[:, 1] < -6)); inner = np.clip((M[:, 0] - 3.2) * 2, 0, 1) * np.clip((P[:, 2] - 7) / 2, 0, 1) * np.clip((1.6 - P[:, 1]) * 1.2, 0, 1)
    return to(C, linear(0x9c6a62), inner * 0.9)


def skull_shape(P):
    """A small skull, for belts and poles."""
    M = mirror(P); d = pool(egg(M, (0, 0, 2.2), (4.4, 5.2, 4.4)), egg(M, (0, -2.4, -1.6), (2.9, 2.6, 3.0)), k=1.6); d = melt(d, egg(M, (3.0, -2.8, -0.4), (1.5, 1.3, 0.9)), 0.8)
    d = carve(d, egg(M, (1.75, -4.9, 1.0), (1.25, 1.7, 1.3)), 0.4); d = carve(d, egg(M, (0.2, -5.1, -1.1), (0.55, 1.2, 0.85)), 0.3)
    for x in (0.0, 0.8, 1.6): d = carve(d, limb(M, [(x, -5.4, -2.7), (x, -4.8, -4.4)], (0.16, 0.16)), 0.2)
    return d
