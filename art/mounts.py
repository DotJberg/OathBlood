"""Four-legged beasts: bodies sculpted onto their joints, heads, and what a war mount wears. A new beast is a set of joints, a girth and a head."""
import bmesh
from mathutils.bvhtree import BVHTree
from outfit import *
import heads
from clay import egg, limb, melt, carve, crease, pool, mirror, sculpt
from heads import linear
from rig import Steed, Mounted

HORSE = dict(trunk=(0, 0.02, 1.14), saddle=(0, -0.10, 1.47), neck=(0, -0.56, 1.24), neck2=(0, -0.78, 1.52), poll=(0, -0.92, 1.80), nose=(0, -1.30, 1.52), jaw=(0, -1.00, 1.66), tail=(0, 0.70, 1.30),
             elbow=(0.155, -0.44, 0.92), carpus=(0.155, -0.47, 0.53), fetlock=(0.150, -0.45, 0.17), hoof=(0.150, -0.52, 0.03), hip=(0.165, 0.42, 1.08), stifle=(0.185, 0.29, 0.78), hock=(0.165, 0.60, 0.53), fetlock2=(0.160, 0.55, 0.17), hoof2=(0.160, 0.48, 0.03))
LEGS = [b + s for s in "LR" for b in ("qf", "qc", "qh", "qt", "qg", "qk", "qb")]


def quad_body(P, J, girth=1.0, leg=1.0, neck=1.0, hump=0.0, tuck=1.0, paw=False, cat=False):
    """Any four-legged body, in centimetres. `cat`: high round paws with four toes instead of flat ones. `girth` of the barrel, `leg` how heavy the limbs are, `hump` over the shoulders, `tuck` a lean belly."""
    M = mirror(P); j = {n: np.array(v) * 100 for n, v in J.items()}; e, h, t = j["elbow"], j["hip"], j["trunk"]; top = j["saddle"][2] - 3; g = girth
    front, back = np.array((0, e[1] + 2, top - 20 * g)), np.array((0, h[1] - 2, top - 17 * g)); mid = (front + back) / 2
    d = pool(egg(M, front, (17.5 * g, 24, 23.5 * g)), egg(M, mid + (0, 0, -3 * g * tuck), (20.5 * g, 34, 20.5 * g)), egg(M, back, (18.5 * g, 25, 19.5 * g)), k=9)
    d = melt(d, egg(M, (7, h[1] + 3, top - 13 * g), (11.5 * g, 20, 16 * g)), 5); d = melt(d, egg(M, (6.5, e[1] - 12, top - 27 * g), (9.5 * g, 10, 13 * g)), 5)  # rump, breast
    if hump: d = melt(d, egg(M, (0, e[1] + 6, top + 2), (11, 24, hump)), 7)
    n = neck; d = melt(d, limb(M, [(0, e[1] - 2, top - 14), j["neck"] + (0, 0, 2), j["neck2"], j["poll"] + (0, 3, -4)], (17 * n * g, 14.5 * n, 11 * n, 8.2 * n), flat=((1, 0, 0), 0.72)), 6)
    c, f, o = j["carpus"], j["fetlock"], j["hoof"]; l = leg; furred = paw and paw < 1; mid_, joint = (1.32, 0.84) if furred else (1, 1)  # under fur a leg has no knobs
    fore = pool(egg(M, e + (-1, -3, 10), (8.5 * g, 12, 19 * g), (12, 0, 0)), limb(M, [e + (0, 0, 6), (e + c) / 2 + (0, 0.5, 3), c], (9.0 * l, 6.0 * l, 4.4 * l)), limb(M, [c, (c + f) / 2, f], (4.4 * l, 3.0 * l * mid_, 3.7 * l * mid_ ** 0.5)), egg(M, c, (4.7 * l * joint, 4.9 * l * joint, 5.4 * l)), k=2.5)
    s, k, f2, o2 = j["stifle"], j["hock"], j["fetlock2"], j["hoof2"]
    hind = pool(limb(M, [h + (0, 2, 4), (h + s) / 2 + (0, 3, 0), s + (0, 2, -2)], (13 * l * g, 12 * l * g, 8.6 * l)), limb(M, [s, (s + k) / 2 + (0, -1, 0), k], (8.8 * l, 6.8 * l, 4.4 * l)), limb(M, [k, (k + f2) / 2, f2], (4.6 * l, 3.4 * l * mid_, 3.9 * l * mid_ ** 0.5)), egg(M, k + (0, 1.6, 1.5), (4.0 * l * joint, 4.4 * l * joint, 5.4 * l)), k=2.5)
    for leg_, a, b in ((fore, f, o), (hind, f2, o2)):
        foot = pool(egg(M, (a + b) / 2 + (0, 0.5, -4.5), (7.0 * l * paw, 9.5 * l * paw, 5.0 * paw)), *[egg(M, b + (x * l * paw, -1.5, 0.5), (2.5 * l * paw, 5 * l * paw, 3.4 * paw)) for x in (-4.4, -1.5, 1.5, 4.4)], k=1.2) if paw and not cat else pool(egg(M, (a + b) / 2 + (0, 1.0, -2.2), (5.7 * l, 6.8 * l, 6.0)), *[egg(M, b + (x * l, -1.6 + 0.35 * abs(x), 1.0), (1.9 * l, 4.0 * l, 3.9)) for x in (-3.9, -1.4, 1.4, 3.9)], k=0.7) if paw else limb(M, [a, a + (b - a) * 0.45 + (0, 0, -1)], (3.7 * l, 4.0 * l))
        d = melt(d, melt(leg_, np.maximum(foot, 0.3 - M[:, 2]) if paw else foot, 2.0), 4.0)
    return d


def horse_head(P, long=1.0, deep=1.0):
    """In centimetres from the poll, nose along -Y and down."""
    M = mirror(P); k = long; x, y, z = M.T
    d = pool(egg(M, (0, -6 * k, -6.5), (6.6, 10.5, 8.8 * deep)), egg(M, (3.0, -8.5 * k, -15.5), (3.5, 9.3, 9.6 * deep)), k=2.6)  # skull, and the round plate of the jaw
    d = melt(d, limb(M, [(0, -9 * k, -7), (0, -22 * k, -14.5), (0, -35 * k, -23.5)], (7.2, 5.4, 4.4), flat=((1, 0, 0), 0.92)), 2.6)
    d = melt(d, limb(M, [(1.6, -13 * k, -21), (1.2, -23 * k, -25.5), (0.5, -33 * k, -30.5)], (3.6, 2.9, 2.5)), 2.6)
    d = melt(d, egg(M, (0, -37 * k, -26.8), (4.9, 5.2, 5.5)), 2.4); d = melt(d, egg(M, (0, -35.5 * k, -32.6), (2.9, 3.4, 2.5)), 1.2)
    d = melt(d, limb(M, [(3.4, -7, -1.5), (5.4, -11 * k, -4.2), (5.9, -15 * k, -7.0)], (1.5, 1.9, 1.3)), 1.6)  # the ridge over the eye
    d = melt(d, limb(M, [(5.6, -15.5 * k, -11.8), (4.9, -20 * k, -15.8), (3.9, -26 * k, -20.6)], (1.35, 1.1, 0.5)), 1.5)  # the cheekbone runs down towards the nostril
    d = carve(d, egg(M, (6.6, -7.6 * k, -4.6), (1.3, 2.4, 1.9)), 1.3); d = carve(d, limb(M, [(6.4, -20 * k, -20.5), (5.6, -28 * k, -25.2)], (1.3, 0.9)), 2.2)  # hollows behind the eye and along the jaw
    E = np.array(HORSE_EYE) * (1, k, 1); q = np.linalg.norm(M - E, axis=1); r = 2.45; d = melt(d, q - r - 0.34, 0.8)
    v = (M - E) / np.maximum(q, 1e-6)[:, None]; along, up = v @ np.array((0, -0.80, -0.60)), v @ np.array((0, -0.60, 0.80)); arch = np.clip(1 - np.abs(along / 0.94) ** 2.2, -0.5, 1)
    hole = np.maximum(up - 0.60 * arch, -0.46 * arch - up) * r; d = crease(d, np.where(x > 4, (up - 0.60 * arch - 0.26) * r, 9.0), 0.22, 0.30 * np.exp(-np.maximum(q - r - 1.4, 0) * 2)); d = carve(d, np.maximum(np.where(x > E[0] - 0.9, hole, 5.0), q - r - 1.2), 0.18); d = np.maximum(d, 0.05 + r - q)
    d = melt(d, limb(M, [(3.0, -41.4 * k, -24.4), (4.5, -39.2 * k, -23.9), (4.9, -37.4 * k, -26.2)], (0.8, 0.9, 0.7)), 0.8); d = carve(d, limb(M, [(4.0, -40.9 * k, -25.4), (4.9, -39.0 * k, -26.4), (4.7, -37.8 * k, -28.0)], (1.05, 1.0, 0.45)), 0.5)
    d = crease(d, limb(M, [(4.7, -30.5 * k, -29.0), (3.6, -36 * k, -30.6), (0, -41.4 * k, -31.0)], (0.1, 0.1)), 0.5, 0.7)
    ear = limb(M, [(3.0, 0.5, -1), (4.2, 0.5, 6.0), (3.6, -1.2, 12.5)], (2.3, 2.2, 0.2), flat=((0.35, -1, 0), 0.5)); ear = carve(ear, limb(M, [(3.4, -1.2, 1), (4.4, -1.0, 6.0), (3.7, -2.0, 11)], (1.5, 1.4, 0.1), flat=((0.35, -1, 0), 0.6)), 0.4)
    return melt(melt(d, ear, 1.0), limb(M, [(0, 0, -8), (0, 9, -20)], (8, 9.5), flat=((1, 0, 0), 0.75)), 3)


HORSE_EYE = (5.5, -13.6, -8.2)


def bridle_(f, hide):
    """Straps that lie on the skin of the head, a bit, and reins to the rider's left hand."""
    s = f.rig.steed; P0 = V(s.J["poll"]); far = lambda c, d: (lambda t: c + d * float(t[np.argmax(s.head(np.array([list(c + d * float(q)) for q in t], np.float32)) > 0.30)]))(np.linspace(2, 16, 200))  # out from c until the skin is passed
    def loop(c, a, b, q0=0.0, q1=6.283, n=30, w=0.95): c, a, b = V(c), V(a).normalized(), V(b).normalized(); pts = [far(c, a * math.cos(q) + b * math.sin(q)) for q in np.linspace(q0, q1, n)]; return tube([P0 + p * 0.01 for p in pts], [(0.0030, w * 0.01)] * n, hide, seg=8, n=1, side=tuple(a.cross(b)))
    ax, up = V((1, 0, 0)), V((0, -0.60, 0.80)); out = [loop((0, -24 * s.long, -18.5), ax, up), loop((0, -8.0, -3.0), ax, (0, 0.10, 1), 0.0, 3.1416, 16, 0.85), loop((0, 0.5, -9), ax, (0, 0.55, 0.85), w=0.80)]
    for x in (-1, 1):
        line = [far(V((0, y, z)), V((x, 0, 0))) for y, z in zip(np.linspace(-29.5 * s.long, -4.5, 14), np.linspace(-27.0, -3.5, 14))]; bit = P0 + (far(V((0, -30.5 * s.long, -28.6)), V((x, 0, 0))) + V((x * 0.4, 0, 0))) * 0.01
        out += [tube([P0 + p * 0.01 for p in line], [(0.0030, 0.0085)] * 14, hide, seg=8, n=1, side=(0, 0.6, -0.8)), tube([bit + V((0, math.cos(q), math.sin(q))) * 0.026 for q in np.linspace(0, 6.283, 20)], [0.0045] * 20, iron(), seg=8, n=1)]
        hand = V(f.rig.bones["handL"][1]) + V(f.rig.haft["L"][1]) * 0.09; rein = tube([bit, hand], [(0.003, 0.009)] * 2, hide, seg=6, n=1, side=(0, 0, 1)); f.by(lambda P, a=np.array(bit), b=np.array(hand): (lambda t: {"muzzle": 1 - t, "handL": t})(np.round(np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1))), rein)
    f.on("muzzle", out)


def flesh(f, shape, key, box, mat, bone, at, size=0.01, tint=None, h=0.4):
    """Sculpts a part in its own centimetres and hangs it on one bone. Returns the object and the matrix used."""
    V_, F_, _ = sculpt(shape, box[0], box[1], h if kit.fine else h * 1.8, key); m = np.array(at); o = solid(V_ * size + m, F_, mat, **(dict(tint=tint(V_)) if tint else {})); f.on(bone, o); return o


def coat_of(hexes, dark=0x1c1614, legs=0.0, seed=0, spots=None):
    """Short hair painted on the skin: lighter below, darker above, socks or black legs. `hexes`: the coat, and the belly."""
    a, b = linear(hexes[0]), linear(hexes[1])
    def tint(P):
        k = np.clip((P[:, 2] - 0.70) / 0.7, 0, 1)[:, None]; C = b + (a - b) * k; n = (np.sin(P @ (9.1, 5.3, 7.7) + seed) * np.sin(P @ (-6.1, 8.3, 4.1)) * 0.10 + 1)[:, None]; C = C * n
        if legs: t = np.clip((0.52 - P[:, 2]) / 0.22, 0, 1)[:, None] * abs(legs); C = C + (linear(dark if legs > 0 else 0xd9d2c4) - C) * t
        if spots: k = np.clip(np.sin(P @ (11, 7, 5)) + np.sin(P @ (-6, 13, 9)) + np.sin(P @ (4, -9, 15)) - 1.0, 0, 1)[:, None]; C = C + (linear(spots) - C) * k
        return C
    return tint


def steed(f): return f.rig.steed if hasattr(f.rig, "steed") else f.rig


def quadruped(f, mat, tint, girth=1.0, leg=1.0, neck=1.0, hump=0.0, tuck=1.0, paw=False, hooves=0x2a2320, cloven=False, cat=False):
    """The body and feet of any beast on four legs. `paw`: the size of its paws, 1 for a bear, or none for hooves. Returns the skin, to grow fur on."""
    s = steed(f); J = s.J; s.body = lambda P: quad_body(P, J, girth, leg, neck, hump, tuck, paw, cat); lo, hi = (-46, J["nose"][1] * 100 - 4, 0.2 if paw else 4), (46, J["tail"][1] * 100 + 16, max(J["poll"][2], J["saddle"][2]) * 100 + 14); V_, F_, _ = sculpt(s.body, lo, hi, (0.8 if cat else 1.1) if kit.fine else 1.9, (*(("cat",) if cat else ()), "quad2" if paw and paw < 1 else "quad", girth, leg, neck, hump, tuck, paw, sorted((n, tuple(v)) for n, v in J.items())))
    o = s.hide = solid(V_ * 0.01, F_, mat, tint=tint(V_ * 0.01)); f.skin(["trunk", "crest0", "crest1"] + LEGS, o, sharp=5); f.rig.fat.update(trunk=2.6 * girth, crest0=1.5, crest1=1.2, qtL=1.7, qtR=1.7); horn = paint(hooves, kind="bone", rough=0.4)
    for side, x in (("L", 1), ("R", -1)):
        for b, a, c in ((f"qh{side}", "fetlock", "hoof"), (f"qb{side}", "fetlock2", "hoof2")):
            p, q = V(J[a] * (x, 1, 1)), V(J[c] * (x, 1, 1)); r = 0.052 * leg; h = 0.105 * min(1, leg)
            if paw: f.on(b, [spike(q + V((i * 0.030 * leg * paw, -0.055 * leg * paw + abs(i) * 0.008, 0.012)), (i * 0.08, -1, -0.5), 0.040 * leg, 0.009 * leg, horn) for i in (-1.45, -0.5, 0.5, 1.45)]); continue
            f.on(b, loft([[V((q.x + math.cos(t) * r * w, q.y + 0.012 + math.sin(t) * r * w * 1.2 - 0.02 * (1 - z / 0.1), z)) for t in np.linspace(0, 6.283, 20, endpoint=False)] for z, w in ((0.0, 1.16), (h * 0.48, 1.02), (h, 0.84))], horn), [box((0.008, r * 1.6, h * 0.8), (q.x, q.y - r * 0.72, h * 0.36), paint(0x0c0908), 0.0)] if cloven else [])
    return o


def eyes(f, x, y, z, r, hex=0x0d0a08, size=1.0):
    """Two eyes, in centimetres from the poll."""
    P0 = V(steed(f).J["poll"]); f.on("muzzle", [ball(P0 + V((s * x, y, z)) * 0.01 * size, r * 0.01 * size, paint(hex, kind="wet")) for s in (-1, 1)])


def pelt(f, hexes, muzzle, bones, long=0.013, low=0.55):
    """The short coat of a horse or deer, hair by hair, for portraits: on the board it is too fine to see."""
    if not kit.fine: return
    base = hair_paint(hexes[0], tips=1.15); o = steed(f).hide; f.skin(bones, fur(o, base, 420000, long * 0.8, flow=(0, 0.6, -0.8), lift=0.22, thick=0.0008, where=lambda P, n: np.clip((P[:, 2] - low) * 6, 0, 1), seed=5, rough=0.05, stiff=0.1, steps=4), whole=True)
    y = min(v.co.y for v in muzzle.data.vertices); f.on("muzzle", fur(muzzle, base, 130000, long * 0.6, flow=(0, 0.75, 0.55), lift=0.22, thick=0.0007, where=lambda P, n: np.clip((P[:, 1] - y - 0.13) * 12, 0, 1), seed=6, rough=0.05, stiff=0.1, steps=4))


def horse(f, coat=(0x6a4326, 0x553420), mane=0x1c1614, legs=0.7, girth=1.0, leg=1.0, seed=0, long=1.0):
    """Body, head, hooves, mane and tail on a Steed."""
    J = steed(f).J; tint = coat_of(coat, 0x1c1614, legs, seed); mat = paint(0xffffff, kind="skin", tint=True, rough=0.62); quadruped(f, mat, tint, girth, leg); P0 = V(J["poll"])
    skull = flesh(f, lambda P: horse_head(P, long), ("horsehead3", long), ((-9, -46 * long, -36), (9, 13, 15)), mat, "muzzle", P0, 0.01, lambda Q: tint(Q * 0.01 + np.array(P0)) * np.clip(0.42 + (Q[:, 1:2] + 38 * long) * 0.075, 0.42, 1.0) * np.clip(0.30 + 0.45 * (np.linalg.norm(np.abs(Q) * (1, 0, 0) + Q * (0, 1, 1) - np.array(HORSE_EYE) * (1, long, 1), axis=1)[:, None] - 2.6), 0.30, 1.0), 0.45); s_ = steed(f); s_.long, s_.head = long, lambda P: horse_head(P, long); eyes(f, HORSE_EYE[0], HORSE_EYE[1] * long, HORSE_EYE[2], 2.40, 0x1a0d06); pelt(f, coat, skull, ["trunk", "crest0", "crest1"] + LEGS); mane_(f, mane, 0.21, seed); tail(f, hair_paint(mane), 0.80)


def mane_(f, hex, long=0.21, seed=0, forelock=True, each=1.0, rise=0.35):
    J = steed(f).J; hair = hair_paint(hex); line = [V(p) for p in spline([V(J["neck"]) + V((0, 0.06, 0.13)), V(J["neck2"]) + V((0, 0.10, 0.06)), V(J["poll"]) + V((0, 0.02, 0.05))], 9)]; rnd = random.Random(seed); thick = 0.0022 if kit.fine else 0.0060; n = int((150 if kit.fine else 46) * each)
    f.skin(["crest0", "crest1", "muzzle"], locks([(p + V((0, 0, -0.01)), (rnd.choice((0.8, 0.9, -0.3)), 0.35, rise + 0.15)) for p in line], hair, long, 0.016, 1.5, seed, 0.12, n, thick, 0.4), whole=True)
    if forelock: f.on("muzzle", locks([(line[-1] + V((0, -0.04, -0.03)), (0.1, -0.9, 0.5))], hair, 0.16, 0.018, 1.2, seed + 3, 0.12, n, thick, 0.5))


def deer_head(P):
    M = mirror(P); d = pool(egg(M, (0, -5, -6), (5.6, 9.5, 8.0)), egg(M, (2.8, -8, -10), (3.0, 7, 6.5)), k=3); d = melt(d, limb(M, [(0, -10, -8), (0, -20, -15.5), (0, -28, -21)], (5.8, 4.2, 3.6), flat=((1, 0, 0), 0.82)), 3); d = melt(d, egg(M, (0, -30.5, -22.8), (3.3, 4.0, 3.6)), 2)
    d = melt(d, limb(M, [(0, -21, -21.5), (0, -29, -26)], (2.6, 2.2)), 1.6); d = melt(d, limb(M, [(2.6, -8, -1.0), (4.8, -11, -4.6), (4.0, -17, -11)], (1.7, 2.0, 0.9)), 1.6); d = carve(d, egg(M, (5.2, -12.0, -6.4), (1.8, 2.3, 1.9)), 0.7)
    ear = limb(M, [(4.0, 0.5, 0), (9.5, 1.5, 3.0), (16.0, 2.5, 4.5)], (2.0, 3.0, 0.2), flat=((0.2, -1, 0.3), 0.4)); ear = carve(ear, limb(M, [(5.0, -0.6, 0.5), (9.8, 0.0, 3.0), (14.8, 1.4, 4.2)], (1.1, 2.0, 0.1), flat=((0.2, -1, 0.3), 0.5)), 0.4); return melt(melt(d, ear, 1.0), limb(M, [(0, 0, -7), (0, 7, -17)], (6.4, 7.6), flat=((1, 0, 0), 0.78)), 3)


STAG = dict(HORSE, trunk=(0, 0.02, 1.12), saddle=(0, -0.08, 1.41), neck=(0, -0.54, 1.24), neck2=(0, -0.70, 1.56), poll=(0, -0.79, 1.88), nose=(0, -1.12, 1.62), jaw=(0, -0.88, 1.74), tail=(0, 0.64, 1.24), elbow=(0.125, -0.42, 0.90), carpus=(0.125, -0.45, 0.52), fetlock=(0.120, -0.43, 0.16), hoof=(0.120, -0.50, 0.03), hip=(0.135, 0.40, 1.06), stifle=(0.150, 0.27, 0.78), hock=(0.135, 0.58, 0.53), fetlock2=(0.130, 0.53, 0.16), hoof2=(0.130, 0.47, 0.03))


def stag(f, coat=(0x7a5230, 0xb89a70), mane=0x4a3422, seed=0, tines=5):
    """A red deer the size of a horse, with a ruff on its throat and a full head of antlers."""
    J = steed(f).J; tint = coat_of(coat, 0x3a281a, 0.5, seed); mat = paint(0xffffff, kind="skin", tint=True, rough=0.7); quadruped(f, mat, tint, 0.84, 0.76, 0.92, cloven=True); P0 = V(J["poll"])
    skull = flesh(f, deer_head, "deerhead", ((-19, -37, -32), (19, 12, 12)), mat, "muzzle", P0, 0.01, lambda Q: tint(Q * 0.01 + np.array(P0)) * np.where(Q[:, 1:2] < -28.5, 0.25, 1.0), 0.45); eyes(f, 4.6, -12.0, -6.4, 2.0, 0x2a160a); pelt(f, coat, skull, ["trunk", "crest0", "crest1"] + LEGS, 0.018); bone = paint(0xb8a078, kind="bone", grain=0.6); at = lambda x, y, z: P0 + V((x, y, z)) * 0.01
    for s in (-1, 1):
        beam = [at(s * 3, -4, 3), at(s * 9, 2, 16), at(s * 22, 8, 30), at(s * 29, 4, 47), at(s * 25, -4, 64)]; curve = [V(p) for p in spline(beam, 8)]; out = [tube(beam, [0.021, 0.018, 0.016, 0.013, 0.004], bone, seg=12, n=6), tube([at(s * 2.6, -4, 1.4), at(s * 3.4, -3.6, 4.2)], [0.030, 0.027], bone, seg=14)]
        for k, d, l in ((3, (0.2, -1, 0.55), 0.17), (10, (0.35, -0.9, 0.6), 0.17), (17, (0.2, -0.75, 0.9), 0.19), (24, (0.8, 0.1, 0.9), 0.15), (28, (0.2, 0.6, 1), 0.12))[:tines]: p = curve[min(k, len(curve) - 1)]; q = V(d).normalized(); q.x *= s; out.append(tube([p, p + q * l * 0.55, p + q * l + V((0, 0, l * 0.25))], [0.013, 0.010, 0.002], bone, seg=10, n=4))
        f.on("muzzle", out)
    hair = hair_paint(mane); rnd = random.Random(seed); a, b = V(J["neck"]), V(J["poll"]); f.skin(["trunk", "crest0", "crest1"], locks([(a.lerp(b, t) + V((x, -0.10 + 0.02 * t, -0.02)), (x * 5, -0.55, -0.8)) for t in np.linspace(0.0, 0.76, 15) for x in (-0.06, -0.03, 0, 0.03, 0.06)], hair, 0.13, 0.030, 0.6, seed, 0.22, 130 if kit.fine else 16, 0.0013 if kit.fine else 0.0062, 0.30), whole=True)
    f.on("trunk", locks([(V(J["tail"]) + V((0, 0.0, 0.0)), (0, 0.6, -0.5))], hair_paint(0xd8ccb0), 0.16, 0.025, 0.6, seed, 0.1, 200 if kit.fine else 70, 0.0024 if kit.fine else 0.0066, 0.3))


def boar_head(P):
    M = mirror(P); d = pool(egg(M, (0, -3, -5), (10.5, 13, 14.5)), egg(M, (5.5, -8, -9), (5, 9, 8)), k=4); d = melt(d, limb(M, [(0, -10, -5), (0, -24, -13), (0, -38, -20.5)], (9.0, 6.6, 5.0), flat=((1, 0, 0), 0.86)), 4); d = melt(d, limb(M, [(0, -16, -18), (0, -33, -25)], (5.4, 3.2)), 2.5)
    d = melt(d, egg(M, (0, -40.0, -21.6), (4.9, 2.2, 4.7), (28, 0, 0)), 1.2); d = carve(d, egg(M, (1.9, -42.2, -21.8), (0.95, 1.6, 1.3)), 0.4); d = melt(d, limb(M, [(2, -11.5, 4.5), (6.5, -12.5, 0.5), (7.0, -18, -6)], (2.4, 2.6, 1.6)), 2); d = carve(d, egg(M, (7.6, -15.2, -1.6), (2.0, 2.2, 1.7)), 0.7)
    d = crease(d, limb(M, [(6.0, -20, -17.5), (5.2, -30, -21.5), (3.4, -39, -24.2)], (0.1, 0.1)), 0.7, 0.8)
    for y in (-26, -29, -32): d = crease(d, limb(M, [(0, y, -8.5 + (y + 26) * 0.55), (4.5, y + 0.5, -13 + (y + 26) * 0.5)], (0.1, 0.1)), 0.7, 0.5)
    ear = limb(M, [(6, 1, 5), (9.5, 0.5, 12), (12.0, -2.5, 18.5)], (3.6, 3.4, 0.3), flat=((0.3, -1, 0), 0.4)); return melt(d, carve(ear, limb(M, [(6.6, -1.2, 6), (9.8, -1.6, 12), (11.8, -4, 17)], (2.4, 2.2, 0.1), flat=((0.3, -1, 0), 0.5)), 0.4), 1.4)


BOAR = dict(trunk=(0, 0.02, 0.76), saddle=(0, 0.15, 1.12), neck=(0, -0.50, 0.86), neck2=(0, -0.64, 0.87), poll=(0, -0.78, 0.90), nose=(0, -1.20, 0.68), jaw=(0, -0.90, 0.74), tail=(0, 0.64, 0.92), elbow=(0.175, -0.38, 0.52), carpus=(0.170, -0.42, 0.29), fetlock=(0.165, -0.41, 0.10), hoof=(0.165, -0.46, 0.02), hip=(0.170, 0.38, 0.70), stifle=(0.190, 0.24, 0.48), hock=(0.175, 0.50, 0.31), fetlock2=(0.170, 0.46, 0.10), hoof2=(0.170, 0.41, 0.02))


def boar(f, coat=(0x4a3a2c, 0x6a543c), ridge=0x1c1512, seed=0):
    """A tusked war boar with a ridge of bristles, in a leather collar."""
    J = steed(f).J; tint = coat_of(coat, 0x1c1614, 0.8, seed); mat = paint(0xffffff, kind="skin", tint=True, rough=0.75); skin = quadruped(f, mat, tint, 1.22, 1.30, 1.5, 9.0, 0.6, cloven=True); P0 = V(J["poll"]); few = 1 if kit.fine else 4
    skull = flesh(f, boar_head, "boarhead", ((-16, -46, -34), (16, 13, 21)), mat, "muzzle", P0, 0.0122, lambda Q: tint(Q * 0.0122 + np.array(P0)) * np.where(Q[:, 1:2] < -38.5, 1.3, 1.0), 0.5); eyes(f, 6.9, -14.8, -1.7, 1.6, 0x3a1408, 1.22); ivory = paint(0xe2d6ba, kind="bone", rough=0.3); at = lambda x, y, z: P0 + V((x, y, z)) * 0.0122
    for s in (-1, 1): f.on("muzzle", tube([at(s * 4.2, -31, -22), at(s * 8.0, -33.5, -21), at(s * 11.0, -34.5, -13.0), at(s * 9.0, -33, -4.0)], [0.025, 0.024, 0.018, 0.002], ivory, seg=12, n=5), tube([at(s * 4.4, -27, -20), at(s * 7.0, -28.5, -18.5), at(s * 7.6, -28.5, -14.5)], [0.013, 0.011, 0.002], ivory, seg=10, n=4))
    f.skin(["trunk", "crest0", "crest1"] + LEGS, fur(skin, hair_paint(coat[0]), 60000 // few, 0.075, flow=(0, 0.8, -0.6), lift=0.2, thick=0.0018 if kit.fine else 0.0052, where=lambda p, n: (p[:, 2] > 0.34) * 1.0, clump=0.5, group=14, seed=seed), whole=True)
    y = P0.y; f.on("muzzle", fur(skull, hair_paint(coat[0]), 26000 // few, 0.030, flow=(0, 0.8, 0.35), lift=0.14, thick=0.0013 if kit.fine else 0.0045, where=lambda p, n: np.clip((p[:, 1] - y + 0.39) * 8, 0, 1), clump=0.3, group=10, seed=seed + 3))  # bald only at the snout
    line = [V(p) for p in spline([V(J["poll"]) + V((0, -0.04, 0.09)), V(J["neck2"]) + V((0, 0.02, 0.19)), V(J["neck"]) + V((0, 0.10, 0.27)), V(J["saddle"]) + V((0, -0.24, 0.05))], 7)]; f.skin(["muzzle", "crest0", "crest1", "trunk"], locks([(p, (random.Random(i).uniform(-0.25, 0.25), 0.55, 1.0)) for i, p in enumerate(line)], hair_paint(ridge), 0.19, 0.020, 0.25, seed, 0.1, 110 if kit.fine else 34, 0.0026 if kit.fine else 0.0070, 0.5), whole=True)
    ring = lambda c, r, k: [c + V((r * math.cos(q), 0.10 * math.sin(q), r * 1.06 * math.sin(q))) for q in np.linspace(0, 6.283, k)]; c = V(J["neck2"]) + V((0, 0.05, 0.015)); f.on("crest0", tube(ring(c, 0.196, 40), [(0.034, 0.009)] * 40, leather(0x4a2f1c), seg=10, n=1, side=(0, 1, 0))); tail(f, hair_paint(ridge), 0.28, 0.5)


WOLF = dict(trunk=(0, 0.02, 0.80), saddle=(0, -0.06, 1.00), neck=(0, -0.48, 0.92), neck2=(0, -0.62, 1.04), poll=(0, -0.74, 1.15), nose=(0, -1.10, 1.06), jaw=(0, -0.82, 1.08), tail=(0, 0.60, 0.92), elbow=(0.115, -0.38, 0.64), carpus=(0.115, -0.41, 0.33), fetlock=(0.110, -0.39, 0.10), hoof=(0.110, -0.47, 0.035), hip=(0.125, 0.40, 0.80), stifle=(0.140, 0.22, 0.56), hock=(0.130, 0.52, 0.33), fetlock2=(0.125, 0.46, 0.10), hoof2=(0.125, 0.38, 0.035))


def wolf(f, coat=0x6e6b74, dark=0x36343c, pale=0xb4aca0, seed=0, girth=0.77, size=0.0145):
    """A lean wolf big enough to carry a goblin; or, with more girth, a dire one."""
    J = steed(f).J; skin = quadruped(f, paint(0xffffff, kind="skin", tint=True), coat_of((dark, 0x5a5450), 0x2a2624, 0.0, seed), girth, 0.96, 0.98, 1.5, 1.25, 0.76); few = 1 if kit.fine else 3; thick = 0.0017 if kit.fine else 0.0050; bones = ["trunk", "crest0", "crest1"] + LEGS
    grow = dict(flow=lambda p: np.stack([0 * p[:, 0], 0 * p[:, 0] + 0.8, -0.35 - 0.8 * (p[:, 2] < 0.62)], 1), size=lambda p: np.interp(p[:, 2], (0.05, 0.14, 0.34, 0.62), (0.22, 0.52, 0.68, 1.0)) * (1 + 0.6 * np.clip((-p[:, 1] - 0.2) * 3, 0, 1)), thick=thick, clump=0.5, group=14, stiff=0.4, steps=4); back = lambda p, n: np.clip(n[:, 2] * 1.8 - 0.4, 0, 1) * (p[:, 2] > 0.75); low = lambda p, n: np.clip(-n[:, 2] * 1.5 - 0.1, 0, 1) * (p[:, 2] > 0.45)
    f.skin(bones, [fur(skin, hair_paint(c), n // few, l, lift=0.26, where=w, seed=seed + i, **grow) for i, (c, n, l, w) in enumerate(((coat, 52000, 0.060, lambda p, n: 1 - 0.85 * np.clip(back(p, n) + low(p, n), 0, 1)), (dark, 26000, 0.085, back), (pale, 14000, 0.070, low)))], whole=True)
    h = Head({**heads.WOLF, "skin": 0x3e3a3c, "iris": 0xe8b23a, "ear": 0.62}, V(J["poll"]) + V((0, -0.075, -0.015)), size, heads.wolf_shape, heads.wolf_tint, ((-11, -22, -18), (11, 14, 19))); top = lambda p, n: np.clip((n[:, 2] - 0.4) * 3, 0, 1); eye = lambda p: np.clip((np.linalg.norm(p - h.EYE * np.stack([np.sign(p[:, 0]), 0 * p[:, 0] + 1, 0 * p[:, 0] + 1], 1), axis=1) - 1.62) * 2, 0, 1); short = lambda p: (0.22 + 0.78 * (1 - np.clip((-p[:, 1] - 5.5) / 5, 0, 1)) ** 1.5) * (1 - 0.62 * np.clip((p[:, 2] - 6.5) / 2.5, 0, 1))
    for c, n, k, s in ((coat, 22000, lambda p, n: eye(p) * (1 - 0.8 * top(p, n)) * (p[:, 2] > -3), 5), (dark, 11000, lambda p, n: eye(p) * top(p, n), 6), (pale, 11000, lambda p, n: eye(p) * (p[:, 2] < -2), 7)): h.grow(hair_paint(c), n, 4.4, k, lambda p: np.stack([p[:, 0] * 0.12, 0 * p[:, 0] + 1, -0.35 * (p[:, 2] < 3) + 0.2], 1), size=short, lift=0.18, stiff=0.3, thick=0.055, clump=0.45, group=16, seed=s)
    ivory = paint(0xe9dfc8, kind="bone", rough=0.3); h.add([ball((0, -19.6, -1.55), (1.75, 1.35, 1.25), paint(0x171314, kind="skin", rough=0.22))]); h.add([spike((x * (1.75 - 0.10 * i), -8.4 - 1.45 * i, -4.55), (0, 0, -1), 2.5 if i == 5 else 1.0, 0.5 if i == 5 else 0.42, ivory) for x in (-1, 1) for i in range(7)]); f.on("muzzle", h.parts); before = len(h.parts)
    jv, jf, _ = sculpt(lambda P: heads.wolf_jaw(P, h.f), (-7, -20, -11), (7, 4, -2), 0.16 if kit.fine else 0.34, "wolfjaw"); jaw = solid(jv, jf, paint(0x2b2628, kind="leather")); h.add(*[fur(jaw, hair_paint(c), n // few, 1.7, flow=(0, 1, -0.35), lift=0.30, thick=0.05 if kit.fine else 0.10, where=lambda P, n_: np.clip(0.55 - 2.2 * n_[:, 2], 0, 1) * np.clip((P[:, 1] + 15.5) / 3, 0, 1), clump=0.4, group=14, seed=seed + 20 + i) for i, (c, n) in enumerate(((pale, 7000), (coat, 3000)))]); h.add(jaw); h.add([spike((x * (1.35 - 0.08 * i), -9.2 - 1.3 * i, -5.7), (0, 0, 1), 1.9 if i == 4 else 0.85, 0.42, ivory) for x in (-1, 1) for i in range(5)]); h.add(tube([(0, -4, -5.4), (0, -9, -5.6), (0, -13.6, -5.2)], [(1.9, 0.5), (1.7, 0.42), (1.0, 0.3)], paint(0x8c3a40, kind="skin", rough=0.25), side=(1, 0, 0), seg=14)); f.on("mouth", h.parts[before:])
    neck = lambda p, n: np.clip((p[:, 1] - J["poll"][1] - 0.02) * 14, 0, 1) * np.clip((-0.26 - p[:, 1]) * 9, 0, 1) * (p[:, 2] > 0.72)
    f.skin(["trunk", "crest0", "crest1"], [fur(skin, hair_paint(c), n // few, l, flow=(0, 0.8, -0.42), lift=0.34, thick=thick, clump=0.6, group=20, stiff=0.5, steps=4, seed=seed + 8 + i, where=lambda p, n_, w=w: neck(p, n_) * w(n_[:, 2])) for i, (c, n, l, w) in enumerate(((dark, 9000, 0.135, lambda z: np.clip(z * 2, 0, 1)), (coat, 14000, 0.120, lambda z: np.clip(1.1 - np.abs(z) * 1.5, 0, 1)), (pale, 9000, 0.125, lambda z: np.clip(-z * 2, 0, 1))))], whole=True); brush(f, (coat, dark), 0.46, seed)


RAM = dict(trunk=(0, 0.02, 0.84), saddle=(0, -0.04, 1.14), neck=(0, -0.48, 0.96), neck2=(0, -0.62, 1.10), poll=(0, -0.72, 1.26), nose=(0, -1.04, 1.06), jaw=(0, -0.80, 1.12), tail=(0, 0.58, 0.96), elbow=(0.150, -0.38, 0.64), carpus=(0.150, -0.41, 0.37), fetlock=(0.145, -0.40, 0.12), hoof=(0.145, -0.45, 0.025), hip=(0.155, 0.38, 0.78), stifle=(0.170, 0.25, 0.56), hock=(0.155, 0.50, 0.38), fetlock2=(0.150, 0.46, 0.12), hoof2=(0.150, 0.41, 0.025))


def ram(f, wool=0xb0a488, face=0x4a3c30, seed=0, tips=None, goat=False):
    """A mountain ram: a barrel of wool on thin legs, and horns that curl twice; or a goat with long horns and a beard."""
    J = steed(f).J; tint = coat_of((wool, face), face, 1.0, seed); mat = paint(0xffffff, kind="skin", tint=True, rough=0.8); skin = quadruped(f, mat, tint, 0.98, 0.80, 1.15, 2.0, 0.6, cloven=True); P0 = V(J["poll"]); few = 1 if kit.fine else 3
    flesh(f, lambda P: horse_head(P, 0.74, 0.85), ("ramhead", 0.74), ((-9, -36, -34), (9, 13, 15)), mat, "muzzle", P0, 0.0105, lambda Q: np.tile(linear(face), (len(Q), 1)) * (1 + 0.25 * np.sin(Q[:, 1:2] * 0.8)), 0.45); eyes(f, 5.5, -10.6, -8.6, 2.0, 0x8a6a20 if goat else 0x4a3410); f.skin(["trunk", "crest0", "crest1"] + LEGS, fur(skin, hair_paint(wool), 90000 // few, 0.10, flow=(0, 0.25, -1), lift=0.55, curl=0.35, thick=0.0020 if kit.fine else 0.0058, where=lambda p, n: (p[:, 2] > 0.50) * 1.0, clump=0.85, group=26, seed=seed), whole=True)
    horn = paint(0xa08a62, kind="bone", grain=0.9); at = lambda x, y, z: P0 + V((x, y, z)) * 0.0105
    if goat:
        for s in (-1, 1): pts = spline([tuple(at(s * x, y, z)) for x, y, z in ((3.2, -3, 2), (4.5, 0, 15), (7.5, 10, 28), (12, 24, 35), (17, 38, 33))], 7); f.on("muzzle", tube([V(p[:3]) for p in pts], [0.030 * (1 - i / 32) * (1 + 0.10 * (i % 2)) + 0.003 for i in range(len(pts))], horn, seg=14, n=1))
        thin = 0.0020 if kit.fine else 0.0058; f.on("muzzle", locks([(at(0, -20, -27), (0, -0.2, -1))], hair_paint(wool), 0.15, 0.014, 0.3, seed, 0.08, 160 if kit.fine else 50, thin, 0.6)); f.on("trunk", locks([(V(J["tail"]), (0, 0.7, 0.4))], hair_paint(wool), 0.14, 0.02, 0.6, seed, 0.1, 120 if kit.fine else 40, thin, 0.4)); return
    for s in (-1, 1):
        turn_ = np.linspace(-0.3, 7.4, 34); pts = [at(s * (3.6 + 1.75 * q), 3.5 - 12.5 * math.sin(q + 0.35) * (1 - q / 13) * 0.95 + 2.2, 2.0 - 4.5 + 11.8 * math.cos(q + 0.35 - 0.6) * (1 - q / 13)) for q in turn_]; r = [0.060 * (1 - k / 38) ** 0.85 * (1 + 0.09 * (k % 2)) for k in range(34)]; f.on("muzzle", tube(pts, r, horn, seg=16, n=1))
        if tips is not None: f.on("muzzle", tube(pts[24:], [x * 1.14 + 0.002 for x in r[24:]], tips, seg=14, n=1), tube(pts[7:10], [x * 1.16 for x in r[7:10]], tips, seg=16, n=2))


def tail(f, mat, long=0.8, bushy=1.0, up=0.10):
    s = steed(f); t = V(s.J["tail"]); pts = [t, t + V((0, 0.13, 0.02 + up * 0.3)) * bushy, t + V((0, 0.22, -long * 0.35)), t + V((0, 0.26, -long * 0.75))]
    for i, parent in enumerate(("trunk", "dock0", "dock1")): f.rig.hang(f"dock{i}", parent, tuple(pts[i]), tuple(pts[i + 1]), (60, 34, 22)[i], 4.5, 0.15)
    n = 420 if kit.fine else 130; rnd = np.random.default_rng(5); S = []; C = np.array([list(p) for p in pts] + [list(pts[-1] + V((0, 0.0, -long * 0.25)))])
    for _ in range(n):
        off = rnd.normal(0, 0.020 * bushy, 3); fan = rnd.normal(0, 0.055 * bushy, 3) * (1, 0.8, 0.3); u = rnd.uniform(0.75, 1.0); S.append([C_ + off + fan * w for C_, w in zip([C[0] * (1 - v) + C[1] * v if v <= 1 else C[1] * (2 - v) + C[2] * (v - 1) if v <= 2 else C[2] * (3 - v) + C[3] * (v - 2) if v <= 3 else C[3] * (4 - v) + C[4] * (v - 3) for v in np.linspace(0, 4 * u, 10)], np.linspace(0, 1, 10) ** 1.2)])
    f.skin(["trunk", "dock0", "dock1", "dock2"], strands_object(S, mat, 0.0024 if kit.fine else 0.0072))


def brush(f, hexes, long=0.46, seed=0):
    """The tail of a wolf or fox: thick fur round a thin core, widest past the middle, dark at the tip."""
    t = V(steed(f).J["tail"]); pts = [t, t + V((0, 0.12, -0.03)), t + V((0, 0.21, -long * 0.42)), t + V((0, 0.23, -long))]; thick = 0.0017 if kit.fine else 0.0050; few = 1 if kit.fine else 3
    for i, parent in enumerate(("trunk", "dock0", "dock1")): f.rig.hang(f"dock{i}", parent, tuple(pts[i]), tuple(pts[i + 1]), (60, 34, 22)[i], 4.5, 0.15)
    core = tube(pts, [0.036, 0.040, 0.036, 0.010], hair_paint(hexes[0]), seg=14, n=7); f.skin(["trunk", "dock0", "dock1", "dock2"], core, [fur(core, hair_paint(c), n // few, l, flow=(0, 0.25, -1), lift=0.30, thick=thick, clump=0.5, group=16, stiff=0.5, steps=4, seed=seed + i, where=w) for i, (c, n, l, w) in enumerate(((hexes[0], 20000, 0.110, lambda p, n: np.clip((p[:, 2] - pts[3].z - 0.06) * 12, 0.1, 1)), (hexes[1], 8000, 0.105, lambda p, n: np.clip((pts[3].z + 0.14 - p[:, 2]) * 12, 0, 1))))], whole=True)


def clear(f, P, gap=1.6):
    """Moves points out of the beast's body until they lie `gap` centimetres above the skin."""
    body = steed(f).body; P = np.asarray(P, float) * 100
    for _ in range(4):
        d = body(P); g = np.stack([body(P + e) - body(P - e) for e in np.eye(3) * 0.5], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); P = P + g * np.clip(gap - d, 0, 6)[:, None]
    return P * 0.01


def woven(G, mat, closed=False, lift=0.0, thick=0.012):
    """Cloth from a grid of points, rows from the top down, `lift` above that grid."""
    n, k, _ = G.shape
    if lift:
        a = np.roll(G, -1, 1) - np.roll(G, 1, 1) if closed else np.gradient(G, axis=1); N = np.cross(a, np.gradient(G, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N *= np.sign((N * (G - G.mean((0, 1)))).sum()); G = G + N * lift
    c = k if closed else k - 1; o = mesh(G.reshape(-1, 3), [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(c)], mat); t = o.modifiers.new("t", "SOLIDIFY"); t.thickness, t.offset = thick, 0
    step = lambda ax: np.concatenate([np.zeros_like(G.take([0], ax)[..., 0]), np.cumsum(np.linalg.norm(np.diff(G, axis=ax), axis=2), ax)], ax); store(o.data, "weave", np.stack([step(1).ravel(), -step(0).ravel(), np.zeros(n * k)], 1)); return o


def caparison(f, mat, low=0.62, band=None, trim=None, sign=()):
    """A trapper: heavy cloth over the horse from the root of the neck to the knees, smooth on the flanks, with a few long folds, a border and a sewn `sign` of (outline, material) on both sides."""
    s = f.rig.steed; J = s.J; top, wide = J["saddle"][2] + 0.01, J["trunk"][2] - 0.10; mid = (J["elbow"][1] + J["hip"][1]) / 2; k, n = 200, 56; a = np.linspace(0, 2 * math.pi, k, endpoint=False); near_ = np.minimum(a, 2 * math.pi - a)
    e = np.clip((0.95 - near_) / 0.50, 0, 1); t = 0.40 * e * e * (3 - 2 * e); t = t + (1 - t) * np.linspace(0, 1, n)[:, None]; under = np.clip(2 * t - 1, 0, 1); r = np.where(t < 0.5, np.sin(np.pi * np.minimum(t, 0.5)), 1.0); z = np.where(t < 0.5, top - (top - wide) * (1 - np.cos(np.pi * np.minimum(t, 0.5))), wide - (wide - low) * under)
    square = (np.abs(np.sin(a)) ** 3 + np.abs(np.cos(a)) ** 3) ** (-1 / 3); G = np.stack([r * 0.25 * square * np.sin(a), mid - 0.28 * (1 - r) - r * 0.70 * square * np.cos(a), z], 2); G = clear(f, G.reshape(-1, 3), 2.0).reshape(G.shape)
    out = np.stack([np.sin(a), -np.cos(a)], 1); c = np.array((0, mid)); reach = ((G[..., :2] - c) * out).sum(2); hang = t >= 0.42; reach = np.where(hang, np.maximum.accumulate(np.where(hang, reach, 0), 0), reach); w = np.exp(-0.5 * (np.arange(-14, 15) / 5.0) ** 2); w /= w.sum(); soft = sum(np.roll(np.maximum(reach, 0), i, 1) * v for i, v in zip(range(-14, 15), w))
    b = np.clip((t - 0.42) / 0.14, 0, 1); b = b * b * (3 - 2 * b); q = a + 0.10 * np.sin(2 * a + 0.7); fold = (0.5 + 0.5 * np.cos(11 * q + 0.5)) ** 1.4 * (0.75 + 0.25 * np.cos(3 * a + 1)) * (0.30 + 0.70 * np.abs(np.cos(a)) ** 1.5); far = np.maximum(soft, reach * 0.985) + under * (0.012 + 0.040 * fold); G[..., :2] += (out * ((far - ((G[..., :2] - c) * out).sum(2)) * b)[..., None])
    G = clear(f, G.reshape(-1, 3), 1.8).reshape(G.shape); ends = []; loose = np.clip((t[1:-1] - 0.02) / 0.1, 0, 1)[..., None] * 0.5
    for _ in range(24): G[1:-1] += loose * ((G[:-2] + G[2:] + np.roll(G, 1, 1)[1:-1] + np.roll(G, -1, 1)[1:-1]) / 4 - G[1:-1]) * np.where(under[1:-1, :, None] > 0.25, (0, 0, 1), 1)  # no puckers; the folds stay
    for i in range(12):
        v = 2 * math.pi * (i + 0.5) / 12; d = np.array((math.sin(v), -math.cos(v))); f.rig.hang(f"cloth{i}", "trunk", (d[0] * 0.24, mid + d[1] * 0.64, wide), (d[0] * 0.27, mid + d[1] * 0.70, low), 45, 8, 0.25); ends.append((f"cloth{i}", d))
    def weigh(Q):
        h = np.clip((wide - Q[:, 2]) / (wide - low), 0, 1) ** 0.8 * 0.95; d = np.stack([Q[:, 0] / 0.30, (Q[:, 1] - mid) / 0.72], 1); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); m = np.stack([np.maximum(d @ e, 0) ** 10 for _, e in ends], 1); m /= np.maximum(m.sum(1, keepdims=True), 1e-9); return {"trunk": 1 - h, **{n_: h * m[:, i] for i, (n_, _) in enumerate(ends)}}
    bm = bmesh.new(); bm.from_mesh(s.hide.data); up = 1 if max(bm.verts, key=lambda v: v.co.z * (v.co.y > J["elbow"][1] + 0.1)).normal.z > 0 else -1; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > low + 0.22 and v.co.y > J["elbow"][1] + 0.02 and v.normal.z * up > -0.4], context="VERTS"); bm.to_mesh(s.hide.data); bm.free()  # skin that is never seen can't poke through
    f.by(weigh, woven(G, mat, True)); ring = lambda h: np.stack([[np.interp(-h, -G[:, j, 2], G[:, j, x]) for x in range(3)] for j in range(k)])
    if band: f.by(weigh, woven(np.stack([ring(low + h) for h in np.linspace(0.085, -0.004, 6)]), band, True, 0.006, 0.012))
    if trim:
        for h in (0.090, 0.004): f.by(weigh, tube([V(p) * 1.0 + V(((p[0]) * 0.02, (p[1] - mid) * 0.008, 0)) for p in (lambda R: np.vstack([R, R[:1]]))(ring(low + h))], [0.0065] * (k + 1), trim, seg=6, n=1))
        f.by(weigh, tube([V(p) for p in G[0][np.abs(((a + math.pi) % (2 * math.pi)) - math.pi).argsort(kind="stable")[:61]][np.argsort(((a + math.pi) % (2 * math.pi) - math.pi)[np.abs(((a + math.pi) % (2 * math.pi)) - math.pi).argsort(kind="stable")[:61]])]], [0.011] * 61, trim, seg=8, n=1))  # the collar
    tree = BVHTree.FromPolygons([tuple(p) for p in G.reshape(-1, 3)], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)])
    for outline, m in sign:
        for x in (-1, 1):
            bm = bmesh.new(); bm.faces.new([bm.verts.new((0, p[0], p[1])) for p in outline]); bm.normal_update(); bmesh.ops.triangulate(bm, faces=bm.faces[:])
            while max(v.calc_length() for v in bm.edges) > 0.018 and len(bm.verts) < 6000: bmesh.ops.subdivide_edges(bm, edges=[v for v in bm.edges if v.calc_length() > 0.018], cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
            bm.verts.index_update(); P = [(lambda hit: (hit or V((x * 0.3, v.co.y, v.co.z))) + V((x * 0.013, 0, 0)))(tree.ray_cast(V((x, v.co.y, v.co.z)), V((-x, 0, 0)))[0]) for v in bm.verts]; o = mesh(P, [[v.index for v in g.verts] for g in bm.faces], m); bm.free(); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness, q.offset = 0.006, 0; f.by(weigh, o)


def blanket(f, mat, nap=1.6, drop=0.46, half=0.33, band=None):
    """A saddle cloth that lies on the back and hangs straight from the widest part of the ribs. `nap` as thick as the fur, in centimetres."""
    s = steed(f); J, body = s.J, s.body; c = V(J["saddle"]); z0 = J["trunk"][2] + 0.02; n, m = 34, 34; ys = np.linspace(c.y - half + 0.02, c.y + half + 0.02, n); th = np.linspace(0, 1.75, 40); rr = np.linspace(4, 60, 113); sides = []
    Y, T, R_ = np.meshgrid(ys * 100, th, rr, indexing="ij"); d = body(np.stack([R_ * np.sin(T), Y, z0 * 100 + R_ * np.cos(T)], 3).reshape(-1, 3)).reshape(Y.shape); r = rr[np.argmax(d > 0, 2)] * 0.01 + nap * 0.01; w = np.array((1, 2, 3, 2, 1)) / 9; r = sum(np.pad(r, ((2, 2), (0, 0)), "edge")[i:i + n] * v for i, v in enumerate(w)); r = sum(np.pad(r, ((0, 0), (2, 2)), "reflect")[:, i:i + 40] * v for i, v in enumerate(w))
    for i, y in enumerate(ys):
        x, z = r[i] * np.sin(th), z0 + r[i] * np.cos(th); j = int(np.argmax(x)); v = (y - c.y - 0.02) / half; low = min(z[j] - 0.05, c.z - drop * (1 - 0.10 * abs(v) ** 6)); line = np.vstack([np.stack([x[:j + 1], z[:j + 1]], 1), np.stack([np.full(12, x[j]), np.linspace(z[j], low, 13)[1:]], 1)]); at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); q = np.linspace(0, at[-1], m); x, z = np.interp(q, at, line[:, 0]), np.interp(q, at, line[:, 1]); k = np.clip((z[j * 0] - 0.16 - z) / 0.3, 0, 1); x = x + k * (0.010 + 0.014 * (0.5 + 0.5 * math.cos(3.2 * math.pi * v + 0.6))); sides.append(np.stack([x, np.full(m, y), z], 1))
    S = np.array(sides).transpose(1, 0, 2); G = np.concatenate([(S * (-1, 1, 1))[:0:-1], S]); o = woven(G, mat); f.on("trunk", o)
    if band: f.on("trunk", [woven(B, band, False, 0.006) for B in (G[:5], G[-5:])])
    return o


def chanfron(f, mat, trim=None):
    """A plate for the horse's face."""
    P0 = V(f.rig.steed.J["poll"]); at = lambda x, y, z: P0 + V((x, y, z)) * 0.01; n = 9; rows = []
    for y, z, w, up in ((-3.5, 2.2, 4.6, 1.0), (-9, -1.0, 6.6, 1.8), (-16, -6.0, 6.0, 1.8), (-25, -12.6, 4.8, 1.4), (-35, -20.0, 4.4, 1.2), (-39, -23.0, 3.2, 0.8)): rows.append([at(w * u, y + 0.6 * u * u, z + up - 4.4 * u * u) for u in np.linspace(-1, 1, n)])
    o = mesh([v for r_ in rows for v in r_], [(i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j) for i in range(len(rows) - 1) for j in range(n - 1)], mat); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 2; o.modifiers.new("t", "SOLIDIFY").thickness = 0.008
    f.on("muzzle", o, tube([v + V((0, 0, 0.002)) for v in rows[0]], [0.006] * n, trim or mat, seg=8, n=2))


def straps(f, hide, nap=1.6, at=(-0.13, 0.12), wide=0.018):
    """Girths under the belly that hold a cloth on a back without a saddle, each with a buckle. `at`: how far before and behind the middle of the back."""
    s = steed(f); c = V(s.J["saddle"]); z0 = s.J["trunk"][2]; th = np.linspace(0, 6.283, 72, endpoint=False); rr = np.linspace(4, 60, 170)
    for dy in at:
        T, R_ = np.meshgrid(th, rr, indexing="ij"); d = s.body(np.stack([R_ * np.sin(T), 0 * R_ + (c.y + dy) * 100, z0 * 100 + R_ * np.cos(T)], 2).reshape(-1, 3)).reshape(T.shape); r = rr[np.argmax(d > 0, 1)] * 0.01 + nap * 0.01; r = sum(np.roll(r, i) for i in range(-3, 4)) / 7; line = [V((r[i % 72] * math.sin(th[i % 72]), c.y + dy, z0 + r[i % 72] * math.cos(th[i % 72]))) for i in range(73)]
        f.on("trunk", tube(line, [(0.0045, wide)] * 73, hide, seg=10, n=1, side=(0, 0.01, 1)), [box((0.012, wide * 1.35, 0.026), tuple(line[i] * 1.0), brass(), 0.004) for i in (27, 45)])


def tack(f, hide=None, cloth=None, bridle=True, saddle=True, nap=1.6, band=None):
    """Saddle, stirrups and bridle, and perhaps a saddle cloth, which lies `nap` centimetres above the skin (more on fur)."""
    band = band or paint(LINEN); s = f.rig.steed; J = s.J; hide = hide or leather(0x4a2f1c); c = V(J["saddle"]) + V((0, 0.0, 0.0)); y = c.y; z = c.z
    if cloth: blanket(f, cloth, nap, band=band)
    if saddle: f.on("trunk", loft([[c + V((math.sin(t) * w, dy, 0.012 + h - (1 - math.cos(t)) * 0.13)) for t in np.linspace(-1.5, 1.5, 15)] + [c + V((math.sin(t) * w * 0.93, dy, h - 0.012 - (1 - math.cos(t)) * 0.13)) for t in np.linspace(1.5, -1.5, 15)] for dy, w, h in ((-0.21, 0.13, 0.11), (-0.17, 0.165, 0.045), (-0.02, 0.18, 0.015), (0.14, 0.175, 0.04), (0.20, 0.15, 0.13))], hide))
    for x in (-1, 1) if saddle else (): f.on("trunk", tube([c + V((x * 0.17, -0.05, -0.06)), c + V((x * 0.235, -0.09, -0.36)), c + V((x * 0.245, -0.10, -0.52))], [(0.006, 0.016)] * 3, hide, seg=8, side=(0, 1, 0)), tube([c + V((x * 0.245, -0.10 + 0.05 * math.cos(t), -0.58 + 0.06 * math.sin(t))) for t in np.linspace(0, 6.283, 16)], [0.009] * 16, iron(), seg=8, n=1))
    if bridle and hasattr(s, "head"): return bridle_(f, hide)
    P0 = V(J["poll"]); at = lambda a, b, e: P0 + V((a, b, e)) * 0.01; loops = [((-26, -15.0), 6.3, 7.6), ((-3.5, -7.5), 7.2, 13.0)]
    for (cy, cz), rx, rz in loops if bridle else (): f.on("muzzle", tube([at(math.cos(t) * rx, cy + math.sin(t) * rz * 0.55, cz + math.sin(t) * rz * 0.84 - (2 if cy < -10 else 0)) for t in np.linspace(0, 6.283, 26)], [(0.004, 0.011)] * 26, hide, seg=8, n=1, side=(0, 0.8, -0.6)))


# ---------------------------------------------------------------- how riders move

SEAT = dict(footL=(0.23, -0.20, 0.20), footR=(-0.23, -0.20, 0.20), stepL=(6, 0, 8), stepR=(6, 0, -8), kneeL=(0.9, -1, 0.1), kneeR=(-0.9, -1, 0.1), root=(0, 0, 0), hips=(0, 0, 0))


def ride(guard, power=1.0, blow="cut", stride=0.30, thick=0.24, tall=1.14):
    """All five moves for a rider: `blow` is cut, thrust or lance. Hooves follow a canter."""
    g = {**R.STAND, **SEAT, **guard}; TAU = 2 * math.pi; sh = moves.shift; p = power
    def idle(t):
        a, b = math.sin(TAU * t), math.sin(TAU * t - 0.9); return sh(dict(g), trunk=(0, 0, -0.010 * a), tilt=(0.5 * a, 0, 0), crane=(3 * b, 0, 3 * a), nod=(4 * a, 0, 0), spine=(2.6 * a, 0, 1.5 * b), head=(-1.5 * b, 0, 3 * a), handR=(0, 0, 0.018 * b), handL=(0, 0, 0.012 * b), hoofFR=(0, -0.03, 0.05 * max(0, a)))
    def leg(t):
        t %= 1.0
        if t < 0.40: k = t / 0.40; return (0, stride * (2 * k - 1), 0)
        k = (t - 0.40) / 0.60; s = 0.5 - 0.5 * math.cos(math.pi * k); return (0, stride * (1 - 2 * s), 0.24 * math.sin(math.pi * k) ** 0.9)
    def gallop(t):
        low = lambda h: (0, h[1], h[2] * 0.62)
        c = dict(g); a, b = math.sin(TAU * t), math.cos(TAU * t); c.update(hoofBL=low(leg(t)), hoofBR=low(leg(t + 0.86)), hoofFL=leg(t + 0.52), hoofFR=leg(t + 0.38))
        return sh(c, trunk=(0, 0, 0.035 * b + 0.01), tilt=(5 * a, 0, 0), crane=(10 - 9 * a, 0, 0), nod=(4 * a, 0, 0), root=(0, 0, 0.022 * math.cos(TAU * t - 0.8)), spine=(9 - 3 * a, 0, 0), head=(-6 + 2 * a, 0, 0), handR=(0, 0.02 * a, 0.02 * b))
    rear = dict(trunk=("+", 0, 0.10, 0.10), tilt=(-17, 0, 0), crane=(-10, 0, 0), nod=(8, 0, 0), hoofFL=(0, -0.10, 0.36), hoofFR=(0, -0.02, 0.24), hoofBL=(0, 0.02, 0), hoofBR=(0, -0.06, 0)); leap = dict(trunk=("+", 0, -0.24 * p, -0.03), tilt=(6, 0, 0), crane=(14, 0, 0), nod=(-6, 0, 0), hoofFL=(0, -0.40 * p, 0), hoofFR=(0, -0.24 * p, 0.03), hoofBL=(0, 0.02, 0.02), hoofBR=(0, 0.10, 0.05)); end = dict(leap, trunk=("+", 0, -0.26 * p, -0.05), hoofFR=(0, -0.28 * p, 0)); half = dict(trunk=("+", 0, -0.12 * p, -0.02), tilt=(3, 0, 0), crane=(6, 0, 0), hoofFL=(0, -0.20 * p, 0), hoofFR=(0, -0.14 * p, 0.06), hoofBR=(0, 0.04, 0.03))
    arms = dict(cut=(dict(spine=(-8, 0, -18), handR=(-0.44, 0.02, 1.62), haftR=(-0.38, 0.40, 0.90), elbowR=(-1, 0.3, 0.2)), dict(spine=(10, 0, 0), handR=(-0.34, -0.42, 1.64), haftR=(-0.40, -0.45, 0.90), elbowR=(-1, -0.1, 0.2)), dict(spine=(28, -14, 8), handR=(-0.56, -0.44, 1.32), haftR=(-0.75, -0.80, -0.06), elbowR=(-1, 0.1, -0.1)), dict(spine=(32, -18, 10), handR=(-0.55, -0.40, 1.08), haftR=(-0.62, -0.62, -0.50), elbowR=(-1, 0.1, -0.3))),
                thrust=(dict(spine=(-4, 0, -20), handR=(-0.40, 0.16, 1.40), haftR=(0.36, -0.93, 0.10), elbowR=(-1, 0.6, 0.2)), dict(spine=(4, 0, -6), handR=(-0.38, -0.10, 1.40), haftR=(0.14, -1, 0.02), elbowR=(-1, 0.6, 0.2)), dict(spine=(16, -2, 8), handR=(-0.42, -0.48, 1.26), haftR=(-0.10, -1, -0.12), elbowR=(-1, 0.6, 0.2)), dict(spine=(18, -2, 9), handR=(-0.42, -0.49, 1.24), haftR=(-0.10, -1, -0.15), elbowR=(-1, 0.6, 0.2))),
                lance=(dict(spine=(-3, 0, -8), handR=(-0.33, 0.02, 1.16), haftR=(-0.10, -0.62, 0.90), elbowR=(-0.5, 1, 0.1)), dict(spine=(8, 0, -6), handR=(-0.31, 0.02, 1.16), haftR=(0.0, -1, 0.05), elbowR=(-0.4, 1, 0.1)), dict(spine=(18, 0, 6), handR=(-0.30, -0.10, 1.17), haftR=(0.04, -1, -0.06), elbowR=(-0.4, 1, 0.1)), dict(spine=(20, 0, 8), handR=(-0.30, -0.12, 1.17), haftR=(0.04, -1, -0.08), elbowR=(-0.4, 1, 0.1))))[blow]
    attack = moves.keys(g, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.05, -0.02), tilt=(-4, 0, 0), crane=(6, 0, 0), spine=("+", 4, 0, -6))), (2 / 8, {**rear, **arms[0]}), (3 / 8, {**rear, "tilt": (-7, 0, 0), "trunk": ("+", 0, -0.06, 0.07), "hoofFL": (0, -0.30, 0.26), "hoofFR": (0, -0.18, 0.18), "crane": (2, 0, 0), **arms[1]}), (4 / 8, {**leap, **arms[2]}), (5 / 8, {**end, **arms[3]}), (6 / 8, {**half, "spine": ("+", 8, 2, 6), "handR": tuple(0.5 * (a + b) for a, b in zip(arms[3]["handR"], g["handR"])), "haftR": tuple(0.6 * a + 0.4 * b for a, b in zip(arms[3]["haftR"], g["haftR"]))}), (7 / 8, dict(trunk=("+", 0, -0.04, -0.01), spine=("+", 3, 0, 1), hoofFR=(0, -0.05, 0.03))), (1, {}))
    hit = moves.keys(g, (0, dict(trunk=("+", 0, 0.06, 0.03), tilt=(-9, 0, 0), crane=(-14, 0, 8), nod=(-10, 0, 0), hoofFL=(0, 0, 0.14), spine=(-14, -4, -12), head=(-12, 8, 10), handR=("+", -0.06, 0.06, 0.06))), (1 / 3, dict(trunk=("+", 0, 0.08, -0.04), tilt=(3, 0, 0), crane=(12, 0, 6), spine=(16, -6, -12), head=(12, 6, 6), handR=("+", 0, 0.04, -0.08), haftR=("+", 0.10, 0.45, 0))), (2 / 3, dict(trunk=("+", 0, 0.04, -0.02), crane=(5, 0, 2), spine=("+", 5, -2, -5))), (1, {}))
    low = -(tall - thick)  # his weapon lands beyond him on open ground: behind the animal it seems to hang in the air; the horse goes down on its left side, the rider is thrown clear over its back, farther from a fatter one
    k = min(1.0, -low / 0.90)  # a low animal has less far to fall than a horse
    clear = 0.90 + 4 * max(0, thick - 0.24)  # or a bear hides him
    thrown = dict(hips=(-90, 0, 0), spine=(0, 0, 0), head=(-4, 0, 30), handR=(0.26, 0.10, 1.72), elbowR=(-1, 0.1, 0.2), handL=(0.46, 0.0, 1.06), haftR=(0.46, 0, -0.89), footR=(-0.16, -0.36, 0.0), footL=(0.12, -0.64, 0.0), stepR=(-10, 0, -45), stepL=(-62, 0, 40), kneeR=(-0.4, -1, 0), kneeL=(0.8, -1, 0), seat=(0, 0, 0)); down = dict(trunk=(0.10, 0.05, low), tilt=(0, 86, 0), crane=(24, 0, 0), nod=(-14, 0, 0), hoofFL=(0, 0.06, 0.16), hoofFR=(0, -0.16, 0.26), hoofBL=(0, -0.16, 0.10), hoofBR=(0, -0.34, 0.24))
    die = moves.keys(g, (0, dict(trunk=("+", 0, 0.05, 0.02), tilt=(-8, 0, 0), crane=(-16, 0, 6), nod=(-8, 0, 0), hoofFL=(0, 0, 0.12), spine=(-12, -4, -10), head=(-12, 8, 8))), (1 / 6, dict(trunk=(0, -0.02, -0.26 * k), tilt=(13, 6, 0), crane=(16, 0, 0), hoofFL=(0, 0.24, 0.02), hoofFR=(0, 0.20, 0.03), spine=(12, 4, -8), head=(16, 8, 6), hips=(0, 12, 0), root=(0.05, 0.0, 0), handR=(-0.54, -0.16, 1.20), haftR=(-0.20, 0.20, 0.95), handL=(0.34, -0.36, 1.10))), (2 / 6, dict(trunk=(0.04, 0.0, -0.52 * k), tilt=(9, 30, 0), crane=(22, 0, 0), hoofFL=(0, 0.26, 0.03), hoofFR=(0, 0.18, 0.08), hoofBL=(0, -0.10, 0), hoofBR=(0, -0.05, 0.05), spine=(4, 14, -4), head=(14, 12, 10), handR=(-0.50, -0.14, 1.40), haftR=(0.10, 0, 1), handL=(0.52, -0.28, 1.04), root=(0.32, 0.05, -0.14), hips=(-30, 36, 0), seat=(0.7, 0, 0))), (3 / 6, {**down, "trunk": (0.08, 0.03, low * 0.86), "tilt": (3, 62, 0), **thrown, "hips": (-64, 24, 0), "head": (20, 10, 20), "handR": (-0.30, -0.18, 1.62), "haftR": (0.68, -0.60, -0.40), "root": (clear - 0.20, 0.08, -0.56), "seat": (0.15, 0, 0)}), (4 / 6, {**down, **thrown, "root": (clear, 0.12, -0.75), "head": (-12, 0, 15)}), (5 / 6, {**down, **thrown, "root": (clear, 0.12, -0.76)}), (1, {**down, **thrown, "root": (clear, 0.12, -0.76)}))
    return dict(idle=idle, walk=gallop, attack=attack, hit=hit, die=die), g


def clear_of(blow):
    """The cut from the saddle: a wide sweep from his own side to the front, past the beast's shoulder and not down on its neck."""
    end = dict(handR=(-0.56, -0.58, 1.14), haftR=(-0.16, -1, -0.32), elbowR=(-1, 0.3, -0.2), spine=(24, -8, 6))
    return moves.amend(blow, {2: dict(handR=(-0.54, 0.06, 1.62), haftR=(-0.50, 0.50, 0.80)), 3: dict(handR=(-0.72, -0.14, 1.52), haftR=(-1, 0.10, 0.50), elbowR=(-1, 0.3, 0.1), spine=(6, 0, -10)), 4: dict(end, handR=(-0.54, -0.64, 1.38), haftR=(-0.16, -1, 0.10), spine=(18, -6, 4)), 5: end})


def hunt(strike="bite", stride=0.32, tall=0.80, thick=0.17, reach=1.0, guard=None):
    """The moves of a beast without a rider: those of a mount, but it fights with its own head. `strike`: bite, gore (head down, then tossed up) or slam (up on the hind legs and down with both hooves)."""
    m, g = ride(guard or {}, stride=stride, tall=tall, thick=thick); r = reach
    if strike == "slam": return m, g
    low = dict(trunk=("+", 0, 0.10, -0.08), tilt=(5, 0, 0), crane=(16, 0, 0), nod=(-8, 0, 0), hoofFL=(0, -0.05, 0)); go = dict(hoofFL=(0, -0.38 * r, 0), hoofFR=(0, -0.26 * r, 0.03), hoofBL=(0, 0.04, 0.02), hoofBR=(0, 0.10, 0.05))
    rows = dict(bite=(low, dict(low, trunk=("+", 0, 0.14, -0.10), crane=(6, 0, 8), bite=(24, 0, 0)), dict(trunk=("+", 0, -0.12 * r, 0.12), tilt=(-15, 0, 0), crane=(-4, 0, 6), nod=(-10, 0, 0), bite=(38, 0, 0), hoofFL=(0, -0.26 * r, 0.30), hoofFR=(0, -0.16 * r, 0.22), hoofBL=(0, 0.02, 0.0), hoofBR=(0, 0.06, 0.02)), dict(trunk=("+", 0, -0.42 * r, 0.09), tilt=(-3, 0, 0), crane=(6, 0, -4), nod=(-14, 0, 0), bite=(42, 0, 0), hoofFL=(0, -0.62 * r, 0.20), hoofFR=(0, -0.50 * r, 0.13), hoofBL=(0, 0.02, 0.07), hoofBR=(0, 0.08, 0.10)), dict(go, trunk=("+", 0, -0.42 * r, -0.05), tilt=(9, 0, 5), crane=(20, 0, -18), nod=(8, 0, -14), bite=(4, 0, 0), hoofFL=(0, -0.52 * r, 0), hoofFR=(0, -0.38 * r, 0), hoofBL=(0, -0.10, 0), hoofBR=(0, -0.02, 0.03))),
                gore=(dict(low, crane=(26, 0, 0), nod=(24, 0, 0)), dict(low, trunk=("+", 0, 0.16, -0.08), crane=(34, 0, 0), nod=(34, 0, 0)), dict(trunk=("+", 0, -0.12 * r, -0.04), tilt=(6, 0, 0), crane=(34, 0, 0), nod=(34, 0, 0), hoofFL=(0, -0.24 * r, 0.10), hoofFR=(0, -0.14 * r, 0.06)), dict(go, trunk=("+", 0, -0.34 * r, -0.03), tilt=(3, 0, 0), crane=(20, 0, 0), nod=(26, 0, 0)), dict(go, trunk=("+", 0, -0.34 * r, 0.05), tilt=(-9, 0, 0), crane=(-16, 0, 6), nod=(-8, 0, 0))))[strike]
    return {**m, "attack": moves.keys(g, (0, {}), *(((i + 1) / 8, row) for i, row in enumerate(rows)), (6 / 8, dict(trunk=("+", 0, -0.14 * r, 0), crane=(4, 0, 0), hoofFL=(0, -0.18 * r, 0), hoofFR=(0, -0.10 * r, 0.05))), (7 / 8, dict(trunk=("+", 0, -0.04, 0), hoofFR=(0, -0.04, 0.03))), (1, {}))}, g


def soar(guard, blow="thrust", beast=None, reach=None, **air):
    """All five moves for a rider on something with wings: the beast flies as in moves.fly (`air`), the rider sits and strikes as it drops. `beast`: controls of the beast's own guard; `reach`: what its feet do in the dive."""
    g = {**SEAT, **guard, **(beast or {})}; m, g_ = moves.fly(g, **air); hands = ("spine", "head", "handR", "haftR", "elbowR", "hoofFL", "hoofFR", "hoofBL", "hoofBR"); r = reach or {}
    a, b, c, d = dict(thrust=(dict(spine=(-4, 0, -18), handR=(-0.40, 0.14, 1.40), haftR=(-0.05, -1, 0.0), elbowR=(-1, 0.6, 0.2)), dict(spine=(6, 0, -6), handR=(-0.38, -0.10, 1.36), haftR=(-0.05, -1, -0.15), elbowR=(-1, 0.6, 0.2)), dict(spine=(18, 2, 14), handR=(-0.28, -0.50, 1.20), haftR=(-0.05, -1, -0.32), elbowR=(-1, 0.6, 0.2)), dict(spine=(20, 2, 16), handR=(-0.27, -0.52, 1.16), haftR=(-0.05, -1, -0.36), elbowR=(-1, 0.6, 0.2))),
                      lance=(dict(spine=(0, 0, -6), handR=(-0.33, 0.02, 1.16), haftR=(-0.05, -1, 0.30), elbowR=(-0.5, 1, 0.1)), dict(spine=(8, 0, -6), handR=(-0.31, 0.02, 1.16), haftR=(0.0, -1, 0.0), elbowR=(-0.4, 1, 0.1)), dict(spine=(18, 0, 6), handR=(-0.30, -0.10, 1.15), haftR=(0.04, -1, -0.12), elbowR=(-0.4, 1, 0.1)), dict(spine=(20, 0, 8), handR=(-0.30, -0.12, 1.14), haftR=(0.04, -1, -0.16), elbowR=(-0.4, 1, 0.1))))[blow]
    arm = moves.keys(g, (0, {}), (1 / 8, dict(spine=("+", 4, 0, -6))), (2 / 8, a), (3 / 8, {**b, **r}), (4 / 8, {**c, **r}), (5 / 8, {**d, **r}), (6 / 8, dict(spine=("+", 8, 0, 6))), (1, {})); fly_, down = m["attack"], m["die"]; limp = moves.keys(g, (0, dict(spine=(-14, -4, -10), head=(-14, 8, 8))), (0.4, dict(spine=(30, 6, 0), head=(20, 0, 10), handR=(-0.40, -0.40, 0.80), handL=(0.34, -0.40, 0.76))), (1, dict(spine=(46, 10, 0), head=(26, 6, 16), handR=(-0.36, -0.52, 0.62), handL=(0.30, -0.52, 0.60))))
    m["attack"] = lambda t: {**fly_(t), **{k: v for k, v in arm(t).items() if k in hands}}; m["die"] = lambda t: {**down(t), **{k: v for k, v in limp(t).items() if k in hands + ("handL",)}}; return m, g_
