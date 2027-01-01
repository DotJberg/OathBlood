"""The beasts the Saurians ride, after the bones science has of them: body level, hips over the feet, a stiff tail that balances the head."""
from sinew import *
from lizards import *
from lizards import SCALES, SUN, JADE
from rig import Mounted, Strider
import moves
from suns import sun_disc, bust
from engines import balk
from rig import Steed, Bird
from mounts import ride, soar, SEAT
from flyers import talons

TAU = 2 * math.pi


def theropod(A):
    """The shape of a hunter on two legs: one long level body, great thighs that run into the tail, small arms."""
    def shape(M):
        x, y, z = M.T; d = torso(M, A["body"], 2.15); s, e, w = (at_(*A[n]) for n in ("shoulder", "elbow", "wrist")); h, m, r = at_(*A["hip"]), A.get("thigh", 1.0), A.get("arm", 1.0)
        d = melt(d, limb(M, [h + (-2, 40 * m, 6), h + (0.5, 22 * m, 4), h + (1.5, 6 * m, -3)], (5.5 * m, 8.0 * m, 7.0 * m)), 6); d = melt(d, leg_two(M, A), 3.2)  # the muscle from the tail to the thigh drives every step
        d = melt(d, pool(egg(M, s + (-2.5, 2, 4), (4.6 * r, 7.5 * r, 9.0 * r), (18, 0, 0)), limb(M, [s, (s + e) / 2 + (0.4, 0, 0), e], (4.6 * r, 3.8 * r, 2.5 * r)), limb(M, [e, e * 0.65 + w * 0.35, w], (2.6 * r, 2.7 * r, 1.6 * r)), k=1.6), 2.0)
        for f in A["fingers"]: d = melt(d, limb(M, [w, w * 0.4 + at_(*f) * 0.6 + (0.3, 0, 0.3), f], (1.4 * r, 1.0 * r, 0.7 * r)), 0.7)
        if A.get("sickle"): b = at_(*A["ball"]); d = melt(d, limb(M, [b + (-1.5, -1, 0), b + (-4.4, -5.5, 2.5), b + (-5.2, -10.5, 1.8)], (2.6, 2.3, 1.9)), 1.2)
        ribs = np.exp(-((y - A["chest"][0]) / 17) ** 2) * np.exp(-((z - A["chest"][1]) / 9) ** 2) * smooth(x, 6, 11); d = d + 0.30 * ribs * np.sin(y * 0.95 + z * 0.35) ** 2
        n = A["throat"]; k = np.exp(-(((y - n[0]) / n[2]) ** 2 + ((z - n[1]) / n[3]) ** 2)); d = folds(d, M, n[4], 4.6, 0.55, k)  # the neck bends here
        k = np.exp(-(((y - h[1] + 17 * m) / 6) ** 2 + ((z - h[2] + 6) / 11) ** 2)) * smooth(x, 5, 9); d = folds(d, M, (0.0, 0.80, -0.60), 4.8, 0.60, k, 1.0)  # before the thigh
        a, kn = at_(*A["hock"]), at_(*A["knee"]); k = np.exp(-(np.linalg.norm(M - (kn * 0.8 + a * 0.2 + (0, 6, -1)), axis=1) / 6.5) ** 2) + np.exp(-(np.linalg.norm(M - a, axis=1) / 5.0) ** 2); d = folds(d, M, (0, 0.35, 0.94), 2.9, 0.34, k, 2.0)
        if A.get("ridge"): crest = np.exp(-(x / 1.5) ** 2) * smooth(-y, -A["body"][0][0] + 8, -A["body"][0][0] + 50); d = d - A["ridge"] * crest * np.abs(np.sin(y * math.pi / 5.2)) ** 0.8 * (along(M, A["body"], 2)[1] > 0)
        return d
    return shape


HIND = [("qt", "hip", "stifle", 13.0), ("qg", "stifle", "hock", 6.2), ("qk", "hock", "fetlock2", 4.0), ("qb", "fetlock2", "hoof2", 4.2)]

TYRANT = dict(body=((152, 82, 0.9, 0.9, 0.9), (124, 81, 3.0, 3.4, 3.4), (96, 80, 5.4, 6.4, 6.6), (68, 79, 8.2, 10.0, 10.6), (42, 78, 11.0, 14.0, 14.4), (18, 77, 13.2, 17.2, 15.5), (0, 77, 14.0, 18.6, 15.5), (-18, 75.5, 15.0, 18.4, 19.0), (-36, 74.5, 16.4, 18.0, 22.0), (-53, 75, 16.0, 18.0, 22.5), (-66, 79, 13.6, 16.0, 19.0), (-76, 87.5, 11.4, 13.5, 15.0), (-84, 97, 10.6, 12.0, 13.6), (-92, 103.5, 10.4, 10.6, 12.6), (-99, 106, 10.0, 9.4, 11.0)),
              hip=(8.5, 0, 72), knee=(12.5, -17, 47), hock=(11.6, 5, 25.5), ball=(12.0, -5, 7.6), toes=((-6.6, -12.5), (0.6, -18.0), (7.4, -11.5)), thigh=1.20, shank=1.10, foot=1.18, shoulder=(11.5, -58, 63), elbow=(14.0, -51, 55), wrist=(12.8, -59, 50.5), fingers=((13.4, -63.5, 48.0), (11.4, -63.0, 47.0)), arm=0.86, chest=(-42, 72), throat=(-82, 85, 9, 12, (0, -0.60, 0.80)), ridge=1.5, bars=0.27, bold=0.6, blush=(0x9c3818, -106, -44),
              docks=((0, 28, 78), (0, 58, 79), (0, 90, 80), (0, 121, 81), (0, 152, 82)), limbs=HIND,
              J=dict(trunk=(0, -8, 78), saddle=(0, -56, 96), neck=(0, -66, 78), neck2=(0, -81, 93), poll=(0, -96, 105), nose=(0, -138, 98), jaw=(0, -101, 98), tail=(0, 28, 78), hip=(9.5, 0, 66), stifle=(12.5, -17, 47), hock=(11.6, 5, 25.5), fetlock2=(12.0, -5, 7.6), hoof2=(12.5, -22, 2.5)),
              head=dict(at=(0, -97, 106.5), pitch=9, size=1.10, square=2.7, top=((3, 0, 9.4, 8.0, 9.0), (-6, 0.4, 9.8, 8.6, 9.4), (-13, 0.2, 7.6, 8.2, 7.6), (-20, -0.4, 5.9, 7.6, 6.8), (-28, -1.2, 5.0, 6.6, 6.4), (-35, -2.2, 4.4, 5.4, 5.4), (-40, -3.2, 3.5, 3.8, 4.0)), jaw=((2, -9.6, 6.4, 5.0, 4.6), (-8, -11.0, 6.6, 4.6, 5.0), (-18, -11.0, 4.9, 3.6, 4.1), (-28, -9.8, 4.0, 3.0, 3.2), (-35, -8.4, 3.5, 2.6, 2.8), (-38.6, -7.6, 2.7, 2.0, 2.2)),
                        lip=((0, -6.6), (-8, -6.4), (-15, -7.4), (-23, -7.7), (-29, -7.0), (-33, -6.5), (-41, -6.6)), low_lip=((0, -6.8), (-8, -6.6), (-15, -7.6), (-23, -7.9), (-29, -7.2), (-33, -6.7), (-41, -6.8)), corner=(-6.0, -6.5), cheek=(((6.4, -4, -2.5), (4.6, 7.0, 7.6)), ((4.0, 1.5, 4.5), (5.0, 5.5, 4.6))), brow=((((3.6, -17, 7.6), (6.2, -13.2, 7.7), (7.0, -9.2, 7.2), (6.6, -4.6, 5.6)), (0.9, 1.7, 1.9, 1.0)), (((6.4, -9, 1.5), (6.7, -13, -1.5), (5.6, -21, -3.0), (4.9, -30, -3.4)), (1.0, 1.0, 0.8, 0.5))), hollow=(((7.4, -19.0, 1.6), (1.9, 4.8, 2.6)), ((8.8, -2.4, 3.0), (1.9, 2.2, 3.0))),
                                  eye=(6.45, -10.4, 4.7, 1.20), nostril=(3.0, -38.0, 0.2, 0.85), teeth=(2.9, 2.9), rough=1.1, pale=1.22, iris=0xd88a1e, flush=0xa03a18))


def big_feathers(f, rows, bones, **k): f.skin(bones, quills(rows, **k)) if len(bones) > 1 else f.on(bones[0], quills(rows, **k))


def goad(length=1.5):
    """A long pole with a hook of bronze and a tuft: what a beast-master talks with."""
    b = length * 0.66; return [tube([(0, 0, b - length), (0.006, 0, 0), (0, 0, b)], [0.015, 0.017, 0.014], paint(0x8a6236, kind="leather", grain=0.8), seg=12), tube([(0, 0, b - 0.05), (0, 0, b + 0.07), (0, 0.0, b + 0.17)], [(0.020, 0.018), (0.016, 0.014), (0.002, 0.002)], gold(), seg=12), tube([(0, 0, b), (0.055, 0, b + 0.035), (0.075, 0, b - 0.025), (0.050, 0, b - 0.060)], [0.012, 0.011, 0.008, 0.002], gold(), seg=10), tube([(0, 0, b - 0.09), (0, 0, b - 0.03)], [0.022, 0.022], paint(TEAM), seg=10)]


def reins(f, a, spots, hide_):
    """From both sides of the jaw to the rider's left hand."""
    hand_ = V(f.rig.bones["handL"][1]) + V(f.rig.haft["L"][1]) * 0.09
    s = f.rig.steed; B = f.rig.bones; B["rein"] = (None, np.array(hand_), np.array(hand_) + (0, 0, 0.1)); whole = f.rig.solve; lies = s.J["saddle"] + (0, -0.24 * getattr(s, "k", 1.0), 0.0)
    def solve(c): out = whole(c); (R_, p), (T, q) = out["handL"], out["trunk"]; out["rein"] = (np.eye(3), p + R_ @ (B["rein"][1] - B["handL"][1]) if c.get("seat", (1,))[0] > 0.8 else q + T @ (lies - s.bones["trunk"][1])); return out
    f.rig.solve = solve  # one who is thrown lets go of them: they lie on the neck
    for p in spots:  # taut from the jaw to the hand, and round the neck where that is in the way
        side = 1 if p[0] > 0 else -1; line = np.linspace(np.array(p), s.J["saddle"] + (0.05, -0.30, 0.30), 40) * 100 / a.k; out_ = np.arange(0, 30, 0.4); X = line[:, None] + out_[None, :, None] * (side, 0, 0); far = out_[np.argmax(a.whole(X.reshape(-1, 3).astype(np.float32)).reshape(40, -1) > 0.8, 1)]; far[-3:] = 0; far = np.convolve(np.pad(far, 2, "edge"), np.ones(5) / 5, "valid"); on = [i for i in range(2, 37, 2) if far[i] > 0.3]
        P = np.array([line[0] + (side * far[0], 0, 0), *(line[i] + (side * (far[i] + 0.3), 0, 0) for i in on), np.array(hand_) * 100 / a.k]) * 0.01 * a.k; mid = a.tie(P, ["trunk", "crest0", "crest1", "muzzle"]); n = len(P)
        def weigh(Q, P=P, mid=mid, n=n): j = np.argmin(np.linalg.norm(Q[:, None] - P[None], axis=2), 1); W = {b: w[j] * (j > 0) * (j < n - 1) for b, w in mid.items()}; W["muzzle"] = W["muzzle"] + (j == 0); return {**W, "rein": 1.0 * (j == n - 1)}
        f.by(weigh, tube([tuple(q) for q in P], [(0.004, 0.010)] * n, hide_, seg=6, n=1, side=(0, 0, 1)))


def thunder_jaw(v):
    """They found one egg in the warm mud and decided, wrongly, to be kind to it."""
    w = "abcd".index(v); k = 2.55; A = {**TYRANT, "straps": ((-44, 78, 4, 2.2), (-60, 78, -14, 2.0))}; J = {n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}; g = Mounted(dict(R.HUMAN), Strider(J, k)); f = person(None, (0.97, 0.70), rig=g); f.w = w; f.size = 1.0; f.lamps = 2.0; tail_bones(f, A, k, (300, 330, 380, 440))
    hues = ((0x74583a, 0xb8986a, 0xcdb88c, 0x1a100a), (0x6a6a48, 0xa8a67c, 0xc8c09a, 0x12150c), (0x80503a, 0xb98a68, 0xd0b494, 0x1c0d08), (0x74583a, 0xb8986a, 0xcdb88c, 0x1a100a))[w]
    def dye(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; wob = 1.6 * mottle(P, 11, 4); ring_ = lambda a, b: smooth(1 - np.abs(y + wob - (a + b) / 2) / ((b - a) / 2), 0, 0.22); return np.maximum.reduce([ring_(76, 83), ring_(88, 101), ring_(106, 111)]) * (z > 60)
    a = Animal(f, A, theropod(A), hues, dye, w, k, "tyrant", 0.034); horn = paint(0x2f2720, kind="bone", rough=0.62); b_ = A["ball"]; claws(f, a, [(b_[0] + x, b_[1] + y - 1.0, 2.6, l, 1.9, x * 0.10) for (x, y), l in zip(A["toes"], (5.6, 6.8, 5.6))] + [(8.6, 1.0, 6.0, 2.4, 0.9, -0.8)], horn)
    for s in (-1, 1): f.on("trunk", [tube([a.at(s * x, y, z), a.at(s * x, y - 1.6, z - 0.8), a.at(s * x, y - 2.2, z - 2.6)], [0.0075 * k, 0.006 * k, 0.001 * k], horn, seg=8) for x, y, z in A["fingers"]])
    team, strap_ = paint(TEAM), leather(0x46301e); edges = a.rug(-66, -34, 24, team, seed=w); a.strap(-42, 78, 4, 1.7, strap_, lift=1.7); a.strap(-60, 78, -14, 1.7, strap_, lift=1.7)
    fringe = [(tuple(p), (x * 0.25, 0.05, -1), (x, 0, 0.2), 0.20, 0.036, (None, 0x1f6a5a, None, SUN)[i % 4], 0.05) for x, e in zip((-1, 1), edges) for i, p in enumerate(e[::1])]; f.by(lambda P: a.tie(P, ["trunk", "crest0"]), quills(fringe, seed=w))
    seat(f, a, w)
    small_lizard(f, w, (3, 0, 2, 1)[w], tail=STANDS); master(f, w)
    f.on("handR", held(g, "R", R.flat(goad()), 1.3));
    bridle = [a.head_ring(-30.5, 0, 1.1, strap_), a.head_ring(-17.5, -10, 1.1, strap_)]; f.on("muzzle", bridle, [aim(sun_disc(0.018 * k), a.head(x * 6.3, -17.4, -1.6), (x, -0.25, 0.1)) for x in (-1, 1)]); reins(f, a, [a.head(x * 6.0, -30.5, 0.5) for x in (-1, 1)], strap_)
    g_ = f.guard = resting({**RIDES, "handL": (0.14, -0.36, 1.36), "handR": (-0.52, -0.20, 1.18), "haftR": (-0.10, 0.15, 1)}, crane=(4, 0, 6), bite=(3, 0, 0), hoofBL=(0, -0.13, 0), hoofFR=(0, 0.11, 0), trunk=(0, 0, -0.02)); urge = dict(handR=(-0.50, -0.46, 1.30), haftR=(-0.25, -1, 0.45), spine=(18, 0, 8), head=(-14, 0, 0))
    bite = moves.keys(g_, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.05, -0.05), tilt=(4, 0, 0), crane=(-12, 0, 8), nod=(8, 0, 0), bite=(5, 0, 0))), (2 / 8, dict(trunk=("+", 0, 0.09, -0.08), tilt=(-4, 0, 4), crane=(-24, 0, 14), nod=(-4, 0, 0), bite=(28, 0, 0), spine=(-6, 0, -8))), (3 / 8, dict(urge, trunk=("+", 0, -0.06, -0.02), tilt=(2, -6, 2), crane=(-2, 0, 10), nod=(-12, 0, 0), bite=(46, 0, 0), hoofBL=(0, -0.24, 0.08))), (4 / 8, dict(urge, trunk=("+", 0, -0.24, -0.06), tilt=(5, -4, 2), crane=(0, 0, 10), nod=(-16, 0, 5), bite=(46, 0, 0), hoofBL=(0, -0.36, 0))),
                      (5 / 8, dict(urge, trunk=("+", 0, -0.26, -0.09), tilt=(6, 5, 0), crane=(3, 0, 3), nod=(-5, 13, -3), bite=(6, 0, 0), hoofBL=(0, -0.36, 0))), (6 / 8, dict(trunk=("+", 0, -0.16, -0.05), tilt=(5, -5, 3), crane=(2, 0, 13), nod=(-3, -12, 6), bite=(5, 0, 0), hoofBL=(0, -0.32, 0))), (7 / 8, dict(trunk=("+", 0, -0.05, -0.02), tilt=(2, 0, 0), hoofBL=(0, -0.20, 0.05))), (1, {}))  # draws back, lunges off the left foot, shakes what it holds
    f.moves = dict(idle=breathing(g_), walk=tread(g_, TWO, 0.25, 0.14, 0.62, 0.035, 3.2, 5.0), attack=bite, hit=struck(g_), die=felled(g_, 0.60, (2.6, -1.4))); return f


def resting(rider=None, **beast):
    """Every control of a rider in the saddle and of the beast under him when nothing happens."""
    return {**R.STAND, "load": (0, 0, 0), **(SEAT if rider else {}), **(rider or {}), **beast}


LIES = ((0, 0.10, 0.95), (0.05, 0.35, 0.99), (0.13, 0.57, 0.97), (0.22, 0.76, 0.89)); STANDS = ((0, 0.10, 0.95), (0.04, 0.30, 1.08), (0.11, 0.46, 1.22), (0.20, 0.58, 1.34))  # the tail of a rider lies along the back of the beast, or stands up before a back that rises behind him
RIDES = dict(root=(0, 0, 0.04), handR=(-0.46, -0.20, 1.16), haftR=(-0.42, 0.10, 1), handL=(0.12, -0.42, 1.12), haftL=(-0.3, -1, 0.2), spine=(6, 0, 0), head=(-6, 0, 8), footL=(0.26, 0.02, 0.42), footR=(-0.26, 0.02, 0.42), stepL=(26, 0, 10), stepR=(26, 0, -10), kneeL=(1.0, -1, 0.2), kneeR=(-1.0, -1, 0.2))


def heavy_cape(f, *how):
    """A cape that a great beast's leap doesn't throw over its rider's head."""
    cape(f, *how); f.rig.limits.update({f"cape{i}": 24 for i in range(4)})


def seat(f, a, w):
    """A low saddle of wood, hide and wicker, with loops for the feet."""
    c = V(f.rig.steed.J["saddle"]); wood, reed, hide_ = paint(0x7a4c2c, kind="leather", grain=0.9), paint(0xa8864c, kind="leather", grain=0.8), leather(0x5a3a22)
    f.on("trunk", tube([c + V((0, -0.20, -0.075)), c + V((0, -0.02, -0.095)), c + V((0, 0.20, -0.07))], [(0.17, 0.040), (0.19, 0.045), (0.18, 0.040)], hide_, seg=18, side=(1, 0, 0)), [tube([c + V((x * 0.21, y, -0.16)), c + V((x * 0.16, y, -0.02)), c + V((0, y * 1.05, 0.05 + 0.05 * (y > 0))), c + V((-x * 0.16, y, -0.02))], [0.020] * 4, wood, seg=10) for x in (-1, 1) for y in (-0.22, 0.24)], [tube([c + V((x * 0.17, -0.22, -0.02)), c + V((x * 0.19, 0.24, 0.01))], [0.016] * 2, reed, seg=8) for x in (-1, 1)])


def master(f, w):
    """What sets a rider of great beasts apart: a tall fan of feathers in the side's colour and a short cloak."""
    h = f.head_; plumes(f, h, [(x * 0.9, 3.4, (x * 0.20, 0.42, 1.0)) for x in range(-4, 5)], 19, wide=1.7); heavy_cape(f, paint(TEAM), 0.98, 0.24, 3 + w)


thunder_jaw.card = {**sun({}, {}, {}, lens=58), "close": 0, "look": (1.16, 0, 2.06), "from": (0.8, -9.0, 1.85), "who": [("a", dict(bite=(17, 0, 0), crane=(0, 0, -10), nod=(-3, 0, 0), spine=(4, 0, -8), head=(-6, 0, -14)), 50, (0.0, 0, 0))]}
# ---------------------------------------------------------------- the quick ones

DROMAEUS = dict(body=((178, 118, 1.0, 1.0, 1.0), (145, 116.5, 1.9, 2.1, 2.1), (108, 115, 3.0, 3.5, 3.6), (72, 113.5, 4.6, 5.8, 6.0), (42, 112, 7.4, 9.2, 9.8), (18, 110, 11.4, 13.2, 13.5), (0, 109, 13.0, 15.0, 15.5), (-20, 107, 15.6, 15.4, 22.0), (-40, 106, 16.8, 15.4, 25.0), (-56, 107.5, 15.2, 14.6, 23.0), (-70, 112, 12.4, 12.8, 16.6), (-82, 119, 10.8, 11.4, 13.0), (-92, 126.5, 9.9, 10.2, 11.6), (-101, 132, 9.4, 9.2, 10.8), (-109, 134.5, 8.6, 8.4, 9.8)),
                hip=(8.0, 0, 101), knee=(14.0, -27, 72), hock=(12.8, 8, 41), ball=(12.8, -4, 9.0), toes=((0.4, -20.0), (6.8, -15.0)), sickle=True, thigh=1.30, shank=1.06, calf=1.42, foot=1.20, shoulder=(12.5, -52, 104), elbow=(16.5, -30, 91), wrist=(16.6, -54, 84), fingers=((17.2, -44, 75), (15.0, -46, 74)), arm=1.0, chest=(-36, 102), throat=(-84, 111, 10, 11, (0, -0.70, 0.70)), bars=0.30,
                docks=((0, 22, 110), (0, 56, 113), (0, 94, 114.5), (0, 136, 116), (0, 178, 118)), limbs=[("qt", "hip", "stifle", 11.5), ("qg", "stifle", "hock", 5.4), ("qk", "hock", "fetlock2", 3.4), ("qb", "fetlock2", "hoof2", 4.0)], neck=0.95,
                J=dict(trunk=(0, -6, 109), saddle=(0, -13, 129), neck=(0, -62, 109), neck2=(0, -84, 120.5), poll=(0, -106, 134.5), nose=(0, -164, 128), jaw=(0, -113, 126.5), tail=(0, 22, 110), hip=(9.0, 0, 97), stifle=(14.0, -27, 72), hock=(12.8, 8, 41), fetlock2=(12.8, -4, 9.0), hoof2=(13.5, -24, 2.5)),
                head=dict(at=(0, -107, 136), pitch=8, size=1.36, square=2.4, top=((3, 0, 5.8, 7.0, 7.0), (-6, 0.6, 6.2, 8.8, 6.8), (-12, 0.2, 4.8, 8.4, 5.6), (-19, -0.6, 3.4, 6.6, 4.8), (-27, -1.6, 2.7, 5.4, 4.0), (-33, -2.4, 2.4, 4.3, 3.2), (-36.5, -2.9, 1.8, 2.9, 2.4)), jaw=((2, -7.4, 4.2, 3.4, 3.6), (-9, -8.0, 4.4, 3.0, 4.2), (-18, -7.4, 3.0, 2.2, 3.2), (-27, -6.4, 2.2, 1.7, 2.5), (-34, -5.6, 1.8, 1.4, 1.9), (-35.8, -5.2, 1.3, 1.0, 1.4)),
                          lip=((0, -4.6), (-8, -4.4), (-15, -5.0), (-23, -4.9), (-30, -4.5), (-38, -4.4)), low_lip=((0, -4.8), (-8, -4.6), (-15, -5.2), (-23, -5.1), (-30, -4.7), (-38, -4.6)), corner=(-5.0, -4.5), cheek=(((4.2, -3, -1.5), (3.0, 5.4, 5.2)), ((2.8, 1.5, 3.4), (3.4, 4.2, 3.4))), brow=((((2.4, -17.5, 6.4), (4.6, -13.0, 7.4), (5.5, -8.6, 7.4), (5.0, -4.2, 5.6)), (0.7, 1.3, 1.5, 0.8)), (((4.6, -9, 0.6), (4.6, -13, -1.4), (3.2, -20, -2.2), (2.5, -28, -2.6)), (0.8, 0.8, 0.6, 0.4))), hollow=(((4.6, -17.5, 1.2), (1.4, 4.0, 2.4)),),
                                    eye=(4.55, -9.8, 4.0, 1.50), nostril=(1.75, -33.9, -0.6, 0.55), teeth=(1.5, 1.7), rough=0.35, iris=0xe8b428, flush=0xa83c18, pale=1.10))


def downy(f, a, hues, few=1.0, long=0.050, bare=None):
    """Short hair-like feathers over the skin, in the skin's own pattern: long on neck, back and tail, none on snout and shins."""
    A = a.A; pal = np.array([linear(h) for h in hues]); row = np.array(A["body"], float); T = np.gradient(row[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); own = lambda P: P * 100 / a.k; H = A["head"]
    def flow(P): q = own(P); _, _, _, u = along(q.astype(np.float32), A["body"], 3); i = np.clip(u, 0, len(row) - 1.001); j = i.astype(int); t = T[j] + (T[j + 1] - T[j]) * (i - j)[:, None]; return np.stack([0.02 * q[:, 0], -t[:, 0], -t[:, 1] - 0.35], 1)
    def grows(P): q = own(P); h = in_head(q, H); shin = smooth(q[:, 2], A["knee"][2] - 16, A["knee"][2] - 2); snout = smooth(h[:, 1], -13, -5); under = 1 - 0.8 * (smooth(-h[:, 1], 2, 8) * smooth(-h[:, 2], 1, 5)); return shin * snout * under * (1 - (np.clip(bare(q), 0, 1) if bare else 0))
    size = lambda P: (lambda q: 0.55 + 0.45 * smooth(q[:, 2] + 0.3 * q[:, 1], 88, 112) + 0.35 * smooth(q[:, 1], 40, 90) - 0.30 * smooth(in_head(q, H)[:, 1], 4, -6))(own(P)); thick = 0.0016 if kit.fine else 0.0050
    for o, n in zip(a.skin, (62000, 9000)):
        for i, h in enumerate(hues):
            def where(P, N, i=i): q = own(P); C, _ = coloured(q, A, hues, a.seed); return grows(P) * (np.argmin(np.linalg.norm(C[:, None] - pal[None], axis=2), 1) == i) + 1e-9
            share = float(where(*skin_points(o)[:2]).mean()); m = int(n * share / (1 if kit.fine else 3) * few)
            if m > 40: f.by(a.tie, fur(o, hair_paint(h, tips=1.2), m, long, flow=flow, size=size, lift=0.34, thick=thick, where=where, clump=0.45, group=12, stiff=0.25, steps=4, seed=i + 3, rough=0.10), whole=True)


def arm_feathers(f, a, hexes):
    """An arm folded like a wing: long vanes from hand and forearm lie back along the ribs, two rows of coverts over them. None is the side's colour."""
    A = a.A; s, e, w = (at_(*A[n]) for n in ("shoulder", "elbow", "wrist")); g = at_(*A["fingers"][0]); rows = []
    for x in (-1, 1):
        m = lambda p: tuple(at_(x * p[0], p[1], p[2]) * 0.01 * a.k)
        for i in range(17): t = i / 16; p = e + (w - e) * t + (1.4, 1, -0.5); rows.append((m(p), (x * (0.10 + 0.05 * t), 1, -0.30 - 0.22 * t), (x, 0.0, 0.30), (0.34 + 0.14 * t) * a.k, 0.030 * a.k, hexes[0 if i % 3 else 1], 0.05))
        for i in range(6): t = i / 5; p = w + (g - w) * t + (1.2, 0, 0); rows.append((m(p), (x * 0.08, 1, -0.55 - 0.10 * t), (x, 0, 0.30), (0.44 - 0.08 * t) * a.k, 0.028 * a.k, hexes[0], 0.05))
        for i in range(15): t = i / 14; p = e + (w - e) * t + (2.6, -0.5, 1.4); rows.append((m(p), (x * 0.16, 1, -0.34 - 0.18 * t), (x, 0.0, 0.35), 0.21 * a.k, 0.026 * a.k, None, 0.08))
        for i in range(14): t = i / 13; p = s + (e - s) * t + (3.6, 0, 2.0); rows.append((m(p), (x * 0.14, 0.75, -0.75), (x, 0, 0.3), 0.15 * a.k, 0.024 * a.k, hexes[2], 0.10))
        for i in range(13): t = i / 12; p = e + (w - e) * t + (3.2, -1.4, 2.6); rows.append((m(p), (x * 0.16, 1, -0.30), (x, 0.0, 0.4), 0.12 * a.k, 0.022 * a.k, hexes[2], 0.10))
    f.on("trunk", quills(rows, None, seed=4))


def tail_fan(f, a, hexes, start=88, n=17):
    """Pairs of vanes along the last stretch of the tail, flat like a leaf; barred with the side's colour."""
    rows = []; body = a.A["body"]; z = lambda y: float(np.interp(-y, [-r[0] for r in body], [r[1] for r in body])); end = body[0][0]
    for i in range(n):
        t = i / (n - 1); y = start + (end - start) * t
        for x in (-1, 1): rows.append((tuple(at_(x * 1.0, y, z(y) + 0.6) * 0.01 * a.k), (x * (0.62 - 0.40 * t), 1, 0.02), (0, 0, 1), (0.16 + 0.17 * math.sin(math.pi * min(1, 0.25 + 0.6 * t))) * a.k, 0.030 * a.k, None if i % 4 in (1, 2) else hexes[i % 2], 0.06))
    f.by(lambda P: a.tie(P, ["dock1", "dock2", "dock3"]), quills(rows, hexes[2], seed=7))


def raptor_riders(v):
    """Two-legged hunters, scaly, with feathers on nape, arms and tail. The rider points, the rest is instinct."""
    w = "abcd".index(v); k = 1.20; A = {**DROMAEUS, "straps": ((-30, 107, 0, 1.5),), "ridge": 0.9}; J = {n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}; g = Mounted(dict(R.HUMAN), Strider(J, k)); f = person(None, (0.97, 0.70), rig=g); f.w = w; f.size = 0.72; f.lamps = 2.0; tail_bones(f, A, k, (300, 320, 370, 430))
    hues = ((0x9a4014, 0xd06a28, 0xe0c090, 0x22100a), (0x6e6a20, 0xa89c3c, 0xd8c890, 0x1e1c0a), (0x365868, 0x6492a0, 0xc4c8b8, 0x0e1a22), (0x8a3420, 0xb85a3c, 0xd8b090, 0x200e0a))[w]; vanes = ((0x173f42, 0xd8c79a, 0x5a2e18), (0x5a2016, 0xd8c79a, 0x4a4222), (0x1c2540, 0xc8ccc8, 0x323a42), (0x1d4226, 0xd8c79a, 0x5a2a20))[w]
    a = Animal(f, A, theropod(A), hues, None, w, k, "dromaeus", 0.036); horn = paint(0x241e1a, kind="bone", rough=0.55); b_ = A["ball"]; claws(f, a, [(b_[0] + x, b_[1] + y - 0.8, 2.0, 4.2, 1.15, x * 0.08) for x, y in A["toes"]], horn)
    for s, x in (("L", 1), ("R", -1)): p = at_(b_[0] - 5.2, b_[1] - 10.5, b_[2] + 1.8); f.on(f"qb{s}", tube([a.at(x * p[0], p[1] + 1, p[2]), a.at(x * p[0], p[1] - 4.5, p[2] + 2.6), a.at(x * p[0], p[1] - 9.0, p[2] - 0.6), a.at(x * p[0], p[1] - 9.6, p[2] - 5.4)], [r * k for r in (0.0175, 0.0155, 0.0100, 0.0012)], horn, seg=12, n=6)); f.on("trunk", [tube([a.at(x * q[0], q[1], q[2]), a.at(x * q[0], q[1] + 2.0, q[2] - 2.4), a.at(x * q[0], q[1] + 1.6, q[2] - 5.0)], [r * k for r in (0.0068, 0.0058, 0.0008)], horn, seg=8) for q in A["fingers"]])
    nape = lambda q: smooth(-q[:, 1], 52, 74) * smooth(q[:, 2] + 0.55 * q[:, 1], 66, 76) + smooth(q[:, 1], 60, 96); downy(f, a, (*hues[:2], *hues[1::2]), bare=lambda q: np.clip(1 - nape(q), 0, 1)); arm_feathers(f, a, vanes); tail_fan(f, a, vanes)
    crest_ = [(tuple(a.head(x * 1.3 * (1 + i % 2), 1.0 - 2.4 * i, 8.2)), (x * 0.22, 1, 0.62 - 0.05 * i), (0, -0.5, 1), 0.18 - 0.014 * i, 0.016, None if i % 2 == 0 else vanes[0], 0.15) for i in range(5) for x in (-1, 1)]; f.on("muzzle", quills(crest_, seed=w))
    team, strap_ = paint(TEAM), leather(0x46301e); edges = a.rug(-33, 9, 24, team, lift=1.4, seed=w); a.strap(-30, 107, 0, 1.3, strap_, lift=2.0); a.strap(-52, 110, 24, 1.3, strap_, lift=2.2)
    f.by(lambda P: a.tie(P, ["trunk"]), quills([(tuple(p), (x * 0.2, 0.1, -1), (x, 0, 0.2), 0.12, 0.020, (vanes[0], None, vanes[1])[i % 3], 0.05) for x, e in zip((-1, 1), edges) for i, p in enumerate(e)], seed=w)); c = V(J["saddle"]); f.on("trunk", tube([c + V((0, -0.20, -0.035)), c + V((0, 0.0, -0.075)), c + V((0, 0.19, -0.045))], [(0.11, 0.030), (0.14, 0.032), (0.12, 0.030)], leather(0x5a3a22), seg=18, side=(1, 0, 0)))
    for x in (-1, 1): f.on("trunk", tube([c + V((x * 0.12, -0.02, -0.05)), c + V((x * 0.215, -0.02, -0.22)), c + V((x * 0.235, -0.02, -0.40))], [(0.005, 0.014)] * 3, strap_, seg=8, side=(0, 1, 0)))
    small_lizard(f, w, (0, 2, 1, 3)[w], tail=LIES); heavy_cape(f, team, 0.90, 0.22, 3 + w); f.on("muzzle", a.head_ring(-27, 0, 0.7, strap_), a.head_ring(-15.5, 0, 0.7, strap_)); reins(f, a, [a.head(x * 3.2, -27, 0) for x in (-1, 1)], strap_)
    f.on("handR", held(g, "R", R.flat(stone_club(0.72, 0.062, 0xc09a62)), 1.25)); f.trail = blade_line(g, "R", 0.40, 0.72); f.blur = 0.5; f.moves, f.guard = ride(dict(handR=(-0.66, -0.26, 1.34), haftR=(-0.45, 0.40, 0.85), root=(0, 0, 0.03), handL=(0.16, -0.42, 1.12), haftL=(-0.2, -1, 0.2), spine=(16, 0, 0), head=(-14, 0, 6), footL=(0.17, 0.08, 0.44), footR=(-0.17, 0.08, 0.44), stepL=(34, 0, 6), stepR=(34, 0, -6), kneeL=(0.7, -1, 0.1), kneeR=(-0.7, -1, 0.1), crane=(-7, 0, 6), nod=(6, 0, 0), hoofBL=(0, -0.12, 0), hoofFR=(0, 0.12, 0)), blow="cut"); g_ = f.guard; g_["load"] = (0, 0, 0)
    leap = moves.keys(g_, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.03, -0.12), tilt=(4, 0, 0), crane=(-10, 0, 6), bite=(6, 0, 0))), (2 / 8, dict(trunk=("+", 0, 0.05, -0.15), tilt=(-5, 0, 0), crane=(-18, 0, 4), bite=(16, 0, 0))), (3 / 8, dict(trunk=("+", 0, -0.16, 0.16), tilt=(-15, 0, 0), crane=(-6, 0, 0), nod=(-6, 0, 0), bite=(36, 0, 0), hoofBL=(0, -0.44, 0.44), hoofFR=(0, -0.28, 0.32))), (4 / 8, dict(trunk=("+", 0, -0.50, 0.03), tilt=(-6, 0, 0), crane=(0, 0, 14), nod=(-18, 0, 6), bite=(42, 0, 0), hoofBL=(0, -0.86, 0.12), hoofFR=(0, -0.62, 0.10))),
                      (5 / 8, dict(trunk=("+", 0, -0.52, -0.13), tilt=(4, 0, 1), crane=(-2, 0, 12), nod=(-13, 8, 4), bite=(5, 0, 0), hoofBL=(0, -0.76, 0), hoofFR=(0, -0.40, 0))), (6 / 8, dict(trunk=("+", 0, -0.28, -0.06), tilt=(3, 0, 0), crane=(2, 0, 9), hoofBL=(0, -0.48, 0.05), hoofFR=(0, -0.10, 0))), (7 / 8, dict(trunk=("+", 0, -0.06, -0.02), hoofBL=(0, -0.18, 0), hoofFR=(0, 0.02, 0.05))), (1, {}))  # both feet leave the ground, the lifted claws come first
    f.moves = dict(idle=breathing(g_, 1.5), walk=tread(g_, TWO, 0.38, 0.22, 0.40, 0.05, 3.2, 8.0, 5.0, 0.14), attack=together(moves.amend(f.moves["attack"], {2: dict(handR=(-0.52, 0.0, 1.58), haftR=(-0.55, 0.30, 0.90)), 3: dict(spine=(6, 0, -6), handR=(-0.56, -0.26, 1.60), haftR=(-0.62, -0.10, 0.85)), 4: dict(spine=(16, 0, 6), handR=(-0.42, -0.60, 1.44), haftR=(-0.15, -1, 0.35)), 5: dict(spine=(24, 0, 12), handR=(-0.34, -0.64, 1.28), haftR=(0, -1, 0.06)), 6: dict(spine=(18, 0, 4), handR=(-0.56, -0.40, 1.22), haftR=(-0.55, -0.55, 0.45))}), leap), hit=struck(g_), die=moves.amend(felled(g_, 0.90, (1.35, -0.85)), {2: dict(root=(0.80, -0.50, 0.56))}, 6)); return f


def rows_(a, b, c): return [("a", a, 30, (0.02, -0.3, 0)), ("b", b, 8, (-0.70, 1.35, 0)), ("c", c, 44, (0.74, 1.55, 0))]


raptor_riders.card = {**sun({}, {}, {}, lens=90), "look": (0.24, 0, 1.06), "close": 0, "from": (0.0, -8.0, 1.55), "who": rows_(dict(crane=(4, 0, -8), bite=(10, 0, 0)), dict(crane=(8, 0, 6), handR=(-0.46, -0.44, 1.12), haftR=(-0.15, -0.9, 0.5), spine=(22, 0, 10)), dict(crane=(2, 0, 4), bite=(5, 0, 0), handR=(-0.50, -0.10, 1.74), haftR=(0.15, 0.55, 0.85), spine=(4, 0, -10)))}
# ---------------------------------------------------------------- the heavy ones, on four pillars

def fourfooted(A):
    """The shape of a heavy beast: a barrel that hangs between shoulders and hips, legs like columns, folds where they bend."""
    def shape(M):
        x, y, z = M.T; d = torso(M, A["body"], A.get("square", 2.3)); s, h = at_(*A["fore"]["line"][0]), at_(*A["hind"]["line"][0]); q = A.get("mass", 1.0)
        d = melt(d, pool(egg(M, s + (-3, 6, 6), (8.5 * q, 13 * q, 20 * q), (-16, 0, 0)), egg(M, h + (-2, 4, 6), (10 * q, 17 * q, 17 * q)), limb(M, [h + (-6, 34 * q, 4), h + (-2, 14 * q, 0)], (6 * q, 9 * q)), k=6), 5); d = melt(d, leg_pillar(M, A, "hind"), 4.0); d = melt(d, leg_pillar(M, A, "fore"), 3.6)
        for end, back in (("fore", 1), ("hind", -1)):
            top, joint, low, _ = (at_(*p) for p in A[end]["line"]); k = np.exp(-(((y - top[1] - back * 11 * q) / (6 * q)) ** 2 + ((z - joint[2] - 6 * q) / (13 * q)) ** 2)) * smooth(x, 8, 14); d = folds(d, M, (0, 0.85, -0.5 * back), 5.0, 0.85, k, 1.0 + back); k = np.exp(-(np.linalg.norm(M - joint, axis=1) / (9 * q)) ** 2) + np.exp(-(((z - low[2] + 3) / (6 * q)) ** 2 + ((x - low[0]) / 9) ** 2 + ((y - low[1]) / 9) ** 2)); d = folds(d, M, (0, 0.2, 0.98), 3.6, 0.55, k, 2.0)
        n = A["throat"]; k = np.exp(-(((y - n[0]) / n[2]) ** 2 + ((z - n[1]) / n[3]) ** 2)); d = folds(d, M, n[4], 5.6, 0.95, k); c = A["chest"]; ribs = np.exp(-((y - c[0]) / 20) ** 2 - ((z - c[1]) / 11) ** 2) * smooth(x, 9, 16); return d + 0.45 * ribs * np.sin(y * 0.70 + z * 0.25) ** 2 - 0.25 * smooth(A["body"][-1][0] + 20 - y, -90, 0) * np.maximum(0, np.sin(x * 0.55 + y * 0.12) * np.sin(y * 0.5 + z * 0.2) * np.sin(z * 0.6))
    return shape


def pillars(A):
    """Joints of the legs for the rig, from the columns."""
    a, b, c, d = (at_(*p) for p in A["fore"]["line"]); h, k, l, m = (at_(*p) for p in A["hind"]["line"]); fr, hr = A["fore"]["thick"], A["hind"]["thick"]
    A["J"].update(elbow=a * 0.45 + b * 0.55, carpus=(b + c) / 2 + (0, -1.0, 0), fetlock=c * 0.4 + d * 0.6 + (0, 0.5, 4), hoof=d + (0, -4, 3), hip=h * 0.75 + k * 0.25, stifle=k, hock=l + (0, 2, 3), fetlock2=l * 0.35 + m * 0.65 + (0, 1.0, 3), hoof2=m + (0, -4, 3)); A["J"] = {n: tuple(float(c_) for c_ in v) for n, v in A["J"].items()}
    A["limbs"] = [("qf", "elbow", "carpus", fr[1] * 1.15), ("qc", "carpus", "fetlock", fr[2]), ("qh", "fetlock", "hoof", fr[3]), ("qt", "hip", "stifle", hr[0]), ("qg", "stifle", "hock", hr[1]), ("qk", "hock", "fetlock2", hr[2]), ("qb", "fetlock2", "hoof2", hr[3])]; A["knee"], A["hock"] = A["J"]["stifle"], tuple(l); return A


def nails(f, a, mat):
    """Blunt hooves on the toes of the columns."""
    for end, bone in (("fore", "qh"), ("hind", "qb")):
        g = a.A[end]; p = at_(*g["line"][3]); r = g["thick"][3] * g.get("foot", 1.0)
        for s, x in (("L", 1), ("R", -1)): f.on(bone + s, [ball(a.at(x * (p[0] + r * 1.22 * math.sin(q)), p[1] - r * 1.36 * math.cos(q), 2.0), tuple(c * 0.01 * a.k for c in (r * 0.34, r * 0.24, 2.2)), mat, (0, 0, math.degrees(q) * x)) for q in g["toes"]])


HORNS = pillars(dict(body=((114, 46, 1.0, 1.0, 1.0), (94, 55, 3.6, 4.2, 4.2), (72, 64, 6.8, 8.0, 8.0), (50, 71, 11.0, 12.8, 12.6), (28, 77, 17.0, 18.5, 18.0), (6, 79, 22.0, 23.0, 23.0), (-16, 78, 25.5, 23.5, 29.0), (-40, 75, 27.0, 23.0, 31.0), (-62, 71, 24.0, 22.0, 27.0), (-80, 69, 18.0, 19.0, 20.0), (-92, 70, 13.5, 14.0, 16.0), (-102, 71, 10.5, 11.0, 13.0)),
              fore=dict(line=((16, -64, 64), (22.5, -56, 44), (20.5, -60, 20), (20.0, -62, 0)), thick=(13.5, 9.6, 6.6, 7.2), toes=(-0.75, 0.0, 0.75)), hind=dict(line=((13, 6, 72), (18.5, -9, 43), (17.5, 5, 20), (17.5, 1, 0)), thick=(18.0, 10.4, 6.6, 7.6), toes=(-0.7, 0.0, 0.7), flat=0.74), throat=(-84, 60, 12, 16, (0, -0.80, 0.55)), chest=(-34, 72), bars=0.20, docks=((0, 34, 75), (0, 62, 67), (0, 88, 58), (0, 114, 46)),
              J=dict(trunk=(0, -22, 76), saddle=(0, -30, 104), neck=(0, -82, 69), neck2=(0, -92, 70), poll=(0, -102, 72), nose=(0, -148, 54), jaw=(0, -106, 62), tail=(0, 34, 75)),
              head=dict(at=(0, -102, 73), pitch=20, square=2.3, reach=62, box=((-46, -166, 28), (46, -58, 132)), grid=0.55, top=((5, 0, 9.0, 8.0, 9.0), (-8, 0, 11.0, 10.0, 11.0), (-18, -1, 9.6, 10.6, 10.0), (-28, -3, 7.2, 10.2, 9.0), (-38, -5.5, 5.0, 8.4, 8.0), (-45, -8.5, 3.4, 5.4, 6.6), (-50, -12.5, 1.7, 2.8, 5.2)), jaw=((2, -12, 6.5, 5.0, 5.0), (-10, -14, 6.6, 4.6, 5.0), (-24, -14, 4.6, 3.8, 4.2), (-36, -14.6, 3.1, 3.0, 3.4), (-44, -14.8, 1.8, 2.4, 2.2)),
                        lip=((0, -9.0), (-15, -9.5), (-30, -10.2), (-40, -11.4), (-46, -13.4), (-53, -17.5)), low_lip=((0, -9.2), (-15, -9.7), (-30, -10.4), (-40, -11.6), (-46, -13.6), (-53, -17.7)), corner=(-20.0, -9.6), cheek=(((8.6, -10, -5.0), (5.0, 9.0, 7.6)), ((11.5, -9.0, -10.0), (3.0, 4.6, 5.0))), brow=((((5.6, -15, 8.0), (7.4, -19, 13.5)), (4.9, 4.2)), (((8.6, -20, 5.2), (9.6, -14, 6.2), (9.2, -8, 5.0)), (1.2, 1.6, 1.1)), (((0, -34, 4.0), (0, -38, 9.5)), (4.0, 3.2))), hollow=(((8.4, -26, -0.5), (1.6, 5.0, 3.4)),),
                                  eye=(9.0, -14.2, 2.6, 1.30), nostril=(4.4, -39.5, -3.0, 1.7), teeth=None, rough=0.8, iris=0xe09a28, flush=0xa05428, pale=1.25, frill=dict(at=(0, 11, 14), lean=50, r=(35, 33), bowl=9.0, lobes=6), show=0xc8501c)))


def growing(pts, r, mat, a, bone, rings=5, seg=20):
    """A horn: thick rings at its root, polished towards the point."""
    row = spline([tuple(p) for p in pts], 8); n = len(row); return tube([a.head(*p) for p in row], [max(0.15, r * (1 - (i / (n - 1)) ** 1.5) * (1 + 0.05 * math.sin(i * 2.4) * (i < rings))) * 0.01 * a.k for i in range(n)], mat, seg=seg, n=1)


def three_horn(v):
    """Three horns, a bone shield and a temper. The howdah on top was a later idea."""
    w = "abcd".index(v); k = 2.42; A = {**HORNS, "straps": ((-50, 74, 6, 2.6), (-10, 77, -4, 2.6))}; A["head"] = {**HORNS["head"], "show": (0xe05a1a, 0xe0ac28, 0xb42a3c, 0xe05a1a)[w]}; f = Body(Steed({n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}, k)); f.w = w; f.size = 0.82; g = f.rig; tail_bones(f, A, k, (260, 200, 160))
    hues = ((0x625a3a, 0xa09466, 0xc8ba8e, 0x1f2016), (0x6e4a30, 0xa67c56, 0xc8ac84, 0x22160e), (0x46585a, 0x7e908c, 0xbcc0a8, 0x161e1f), (0x625a3a, 0xa09466, 0xc8ba8e, 0x1f2016))[w]; fr = A["head"]["frill"]
    def dye(P): M = mirror(in_head(P, A["head"])); _, r, q = frill(M, fr); return smooth(M[:, 2], 6, 12) * smooth(r, 0.905, 0.935) * smooth(M[:, 1], -16, -8)
    a = Animal(f, A, fourfooted(A), hues, dye, w, k, "threehorn", 0.040); ivory, horn = paint(0xc9b78e, kind="bone", rough=0.5), paint(0x3a3128, kind="bone", rough=0.65); nails(f, a, horn)
    f.on("muzzle", [growing([(x * 7.2, -18.5, 12.5), (x * 9.4, -26, 20), (x * 12.4, -40, 26), (x * 13.0, -56, 26)], 4.1, ivory, a, "muzzle") for x in (-1, 1)], growing([(0, -37, 8), (0, -40.5, 13), (0, -43, 20)], 3.4, ivory, a, "muzzle")); gold_ = gold(); f.on("muzzle", [tube([a.head(x * 9.2, -25.2, 19.3), a.head(x * 10.3, -29.4, 21.8)], [3.75 * 0.01 * k, 3.45 * 0.01 * k], gold_, seg=20) for x in (-1, 1)])
    tower(f, a, w); g_ = f.guard = resting(crane=(4, 0, 8), hoofFL=(0, -0.07, 0), hoofBR=(0, -0.05, 0)); f.moves = dict(idle=breathing(g_, 0.8), walk=tread(g_, FOUR, 0.15, 0.08, 0.66, 0.022, 2.4, 3.0), hit=struck(g_), die=felled(g_, 0.47))
    f.moves["attack"] = moves.keys(g_, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.05, -0.03), crane=(10, 0, 4), nod=(8, 0, 0))), (2 / 8, dict(trunk=("+", 0, 0.08, -0.05), tilt=(3, 0, 0), crane=(18, 0, 0), nod=(16, 0, 0), hoofFL=(0, 0.04, 0.08))), (3 / 8, dict(trunk=("+", 0, -0.10, -0.03), tilt=(4, 0, 0), crane=(16, 0, 6), nod=(12, 0, 0), hoofFR=(0, -0.22, 0.10), hoofBL=(0, -0.12, 0.05))), (4 / 8, dict(trunk=("+", 0, -0.32, -0.04), tilt=(4, 0, 0), crane=(8, 0, 12), nod=(2, 0, 4), hoofFR=(0, -0.42, 0), hoofFL=(0, -0.12, 0), hoofBL=(0, -0.28, 0), hoofBR=(0, -0.04, 0))),
                                 (5 / 8, dict(trunk=("+", 0, -0.35, 0.01), tilt=(-7, 0, 0), crane=(-14, 0, 10), nod=(-14, 8, 0), hoofFR=(0, -0.42, 0), hoofFL=(0, -0.14, 0), hoofBL=(0, -0.28, 0), hoofBR=(0, -0.10, 0.04))), (6 / 8, dict(trunk=("+", 0, -0.20, 0), tilt=(-3, 0, 0), crane=(-4, 0, 8), nod=(-4, 0, 0), hoofFR=(0, -0.30, 0.05), hoofFL=(0, -0.12, 0), hoofBL=(0, -0.18, 0), hoofBR=(0, -0.10, 0))), (7 / 8, dict(trunk=("+", 0, -0.08, 0), hoofFR=(0, -0.12, 0.02), hoofBL=(0, -0.08, 0.04))), (1, {})); return f  # head down, all its weight behind the horns, then up


def tower(f, a, w):
    """A low basket of wood and wicker on a hide pad, held by girths, with a spearman, a driver in front and half an awning."""
    g, k = f.rig, a.k; team, wood, reed, strap_ = paint(TEAM), paint(0x7a4c2c, kind="leather", grain=0.9), paint(0xa8864c, kind="leather", grain=0.8), leather(0x46301e); y0 = -30; top = float(a.ring(y0, 76, 0, 8)[0][2]); edges = a.rug(-56, -4, 27, team, lift=1.3, seed=w); a.strap(-50, 74, 6, 2.2, strap_, lift=2.1); a.strap(-10, 77, -4, 2.2, strap_, lift=2.1)
    f.by(lambda P: a.tie(P, ["trunk", "crest0"]), quills([(tuple(p), (x * 0.2, 0.05, -1), (x, 0, 0.2), 0.22, 0.040, (None, 0x1f6a5a, None, SUN)[i % 4], 0.05) for x, e in zip((-1, 1), edges) for i, p in enumerate(e)], seed=w)); c = a.at(0, y0, top + 1.2); at = lambda x, y, z: c + V((x, y, z)); X, Y = 0.33, 0.44
    f.on("trunk", box((2 * X + 0.06, 2 * Y + 0.06, 0.05), tuple(at(0, 0, 0.05)), wood, 0.014), [tube([at(x * X, y, 0.05), at(x * (X + 0.16), y, -0.16), at(x * (X + 0.24), y, -0.40)], [0.034, 0.030, 0.024], wood, seg=10) for x in (-1, 1) for y in (-0.30, 0.30)], [balk(tuple(at(x * X, y, 0.05)), tuple(at(x * (X + 0.02), y, h)), 0.020, 0.020, wood) for x in (-1, 1) for y, h in ((-Y, 0.40), (0.02, 1.08), (Y, 1.00))])
    f.on("trunk", [tube([at(x * (X + 0.004 * (-1) ** (i // 1)), -Y + 2 * Y * t + 0.0, 0.08 + 0.030 * i) for t in np.linspace(0, 1, 12)], [0.015] * 12, reed, seg=6, n=1) for x in (-1, 1) for i in range(9)], [tube([at(-X, y, 0.08 + 0.030 * i), at(X, y, 0.08 + 0.030 * i)], [0.015] * 2, reed, seg=6, n=1) for y in (-Y, Y) for i in range(9)], [tube([at(x * X, -Y - 0.02, 0.37), at(x * X, Y + 0.02, 0.37)], [0.022] * 2, wood, seg=8, n=1) for x in (-1, 1)], [aim(sun_disc(0.090), tuple(at(x * (X + 0.02), -0.18, 0.22)), (x, 0, 0)) for x in (-1, 1)])
    n = 13; roof = [[at((X + 0.07) * u, 0.02 - 0.06 + (Y + 0.12) * q, 1.08 - 0.09 * q + 0.05 * (1 - u * u) - 0.035 * math.sin(math.pi * q)) for u in np.linspace(-1, 1, n)] for q in np.linspace(0, 1, n)]; o = mesh([p for r in roof for p in r], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012; f.on("trunk", o, quills([(tuple(p), (0, 0.1 * (p.y - c.y), -1), (0, 1, 0.2) if j in (0, n - 1) else (1, 0, 0), 0.13, 0.024, (SUN, None, 0x1f8a70)[i % 3], 0.05) for j, line in ((0, roof[0]), (n - 1, roof[-1])) for i, p in enumerate(line)] + [(tuple(r[j]), (0.1 * (1 if j else -1), 0, -1), (1 if j else -1, 0, 0.2), 0.13, 0.024, (SUN, None, 0x1f8a70)[i % 3], 0.05) for j in (0, n - 1) for i, r in enumerate(roof)], seed=w))
    for name, y, d in (("crew0", -0.22, 0), ("crew1", 0.20, -34)): g.hang(name, "trunk", tuple(at(0.04 * (1 if d else -1), y, 0.08)), tuple(at(0.04 * (1 if d else -1), y, 0.6)), 240, 28.0, 0.0)
    bust(f, "crew0", tuple(at(-0.04, -0.22, 0.24)), (1 + w) % 4, w, 0); bust(f, "crew1", tuple(at(0.05, 0.20, 0.24)), (3 + w) % 4, w + 1, -38)


three_horn.card = {**sun({}, {}, {}, lens=62), "close": 0, "look": (0.95, 0, 1.62), "from": (0.6, -9.0, 2.1), "who": [("a", dict(crane=(2, 0, -8)), 46, (0.0, 0, 0))]}


# ---------------------------------------------------------------- the low one, in armour

R.STAND.update(swell=(0, 0, 0))  # how far a throat is blown up


def extra_bone(g, name, parent, at, how):
    """One more bone on the beast of `g`: `how(c)` is the matrix that turns it or blows it up in its parent's own directions."""
    s = getattr(g, "steed", g); at = np.array(at, float); s.bones[name] = g.bones[name] = (parent, at, at + (0, -0.1, 0)); whole = s.solve
    def solve(c): out = whole(c); M, p = out[parent]; out[name] = (M @ how({**R.STAND, **c}), p + M @ (at - s.bones[parent][1])); return out
    s.solve = solve


ANKYLO = pillars(dict(body=((132, 43, 2.0, 2.0, 2.0), (112, 43.5, 3.8, 3.8, 3.8), (88, 45, 5.2, 5.2, 5.2), (64, 47.5, 8.4, 7.6, 7.8), (42, 50.5, 14.0, 11.5, 12.0), (22, 53, 23.0, 15.5, 17.0), (2, 55, 31.0, 18.0, 21.5), (-20, 56, 36.0, 19.5, 25.0), (-44, 54.5, 35.0, 19.0, 25.5), (-64, 51, 28.0, 17.0, 21.0), (-80, 47.5, 19.0, 13.5, 15.0), (-92, 45.5, 13.0, 11.0, 11.5), (-101, 45, 11.0, 9.5, 10.0)),
              fore=dict(line=((19, -62, 44), (27.5, -57, 28), (25.0, -61, 13), (25.0, -63, 0)), thick=(12.0, 9.0, 6.6, 7.2), toes=(-0.9, -0.3, 0.3, 0.9)), hind=dict(line=((17, 2, 50), (25.0, -8, 29), (22.5, 4, 13), (22.5, 0, 0)), thick=(15.0, 9.6, 6.6, 7.4), toes=(-0.7, 0.0, 0.7)), mass=0.74, throat=(-90, 38, 9, 9, (0, -0.80, 0.55)), chest=(-36, 50), bars=0.17, docks=((0, 28, 52), (0, 52, 49), (0, 78, 46), (0, 104, 44), (0, 144, 43)),
              J=dict(trunk=(0, -20, 56), saddle=(0, -76, 66), neck=(0, -82, 47), neck2=(0, -92, 45.5), poll=(0, -101, 45), nose=(0, -142, 36), jaw=(0, -108, 38), tail=(0, 28, 52)),
              head=dict(at=(0, -101, 46), pitch=10, square=2.5, reach=40, top=((5, 0, 8.5, 6.5, 7.0), (-6, 0, 11.6, 7.4, 8.0), (-16, -0.4, 10.8, 7.2, 7.6), (-26, -1.4, 8.6, 6.6, 7.0), (-34, -3.4, 6.4, 5.4, 6.0), (-41, -6.0, 3.8, 3.4, 4.6)), jaw=((2, -9.4, 7.4, 4.4, 4.0), (-10, -10.8, 8.6, 4.2, 4.4), (-22, -10.8, 7.0, 3.6, 3.8), (-32, -11.0, 5.0, 3.0, 3.2), (-39, -11.6, 3.0, 2.2, 2.2)),
                        lip=((0, -6.6), (-12, -7.0), (-24, -7.6), (-34, -8.8), (-43, -11.6)), low_lip=((0, -6.8), (-12, -7.2), (-24, -7.8), (-34, -9.0), (-43, -11.8)), corner=(-13.0, -7.0), cheek=(((8.4, -7, -3.0), (4.6, 8.0, 6.4)),), brow=((((7.2, -21.5, 5.0), (9.8, -15.5, 6.4), (11.0, -7, 6.0)), (1.3, 1.9, 1.7)), (((9.0, -5, 4.6), (13.5, 2.0, 7.4)), (3.0, 1.0)), (((9.0, -4, -5.5), (13.4, 1.6, -9.0)), (2.8, 1.0))), hollow=(((9.4, -25, -1.0), (1.6, 4.4, 2.6)),),
                                  eye=(9.7, -17.0, 2.3, 1.35), nostril=(4.6, -36.5, -2.6, 1.3), teeth=None, rough=0.9, iris=0xe8b028, flush=0x8a5a24, pale=1.15)))


def studs(a, rows, mat, tied=None):
    """Plates of bone in the skin, each an oval with a keel that leans back: (point, out, length, width, height, lean) in the animal's centimetres."""
    V_, F_ = [], []; n, m = 14, 5
    for p, out, l, w, h, lean in rows:
        out = np.asarray(out, float) / np.linalg.norm(out); back = at_(0, 1, 0) - out * out[1]; back /= np.linalg.norm(back); side = np.cross(back, out); base = len(V_)
        for i in range(m + 1):
            r = 1 - i / m
            for q in np.linspace(0, TAU, n, endpoint=False): x, y = r * math.cos(q), r * math.sin(q); up = (1 - r ** 1.6) * (0.40 + 0.60 * math.exp(-(x / 0.30) ** 2)); V_.append(np.asarray(p, float) + side * x * w + back * (y * l + lean * h * up ** 1.4) + out * (h * up - 0.5))
        F_ += [(base + i * n + j, base + i * n + (j + 1) % n, base + (i + 1) * n + (j + 1) % n, base + (i + 1) * n + j) for i in range(m) for j in range(n)]
    o = solid(np.array(V_) * 0.01 * a.k, F_, mat); a.f.by(lambda P: a.tie(P, tied), o); return o


def armour(a, seed, free=(0, 0)):
    """Bands of plates across the back, the largest along the flank, spikes behind the saddle, clear of the rider; two bands are painted. `free`: the stretch under the saddle."""
    A = a.A; rnd = random.Random(seed); mid = lambda y: float(np.interp(-y, [-r[0] for r in A["body"]], [r[1] for r in A["body"]])); plain, dyed = [], []
    for i, y in enumerate(np.arange(-88, 104, 9.6)):
        n = 7 if i % 2 else 6; X = a.ring(y, mid(y), 0, n, (0.0 if i % 2 else 0.13, 1.5), 0.0); wide = float(np.interp(-y, [-r[0] for r in A["body"]], [r[2] for r in A["body"]])); s = np.clip(wide / 34, 0.30, 1)
        for j, p in enumerate(X):
            if free[0] < y < free[1] or s < 0.5 and j % 2 or -58 < y < -30 and j == n - 1: continue
            out = (p - (0, y, mid(y) - 9 * s)) * (1, 1, 1.25); edge = j >= n - 1; h = (8.5 + 3.5 * math.sin(y * 0.05 + 2.2)) * s + 1.5 if edge else rnd.uniform(1.8, 2.7) * s + 0.5; big = rnd.uniform(0.72, 1.16); row = (p, out, (4.4 if edge else 4.8 * big) * s, (3.0 if edge else 3.7 * big) * s, h, 0.30)
            for x in ((1,) if p[0] < 0.6 else (1, -1)): (dyed if i in (9, 10, 14) and j else plain).append((row[0] * (x, 1, 1), row[1] * (x, 1, 1), *row[2:]))
    studs(a, plain, paint(0x9a8455, kind="bone", rough=0.62)); studs(a, dyed, paint(TEAM, kind="bone", rough=0.7))
    for x in (-1, 1):  # what a rival meets first
        for y, l in ((-54, 13), (-44, 15), (-33, 12)): p = a.ring(y, mid(y), 0, 2, (1.62, 1.7), 0.0)[0]; pts = [p * (x, 1, 1) + at_(x * u, v, w) * l for u, v, w in ((-0.25, 0, 0), (0.40, -0.12, 0.02), (0.80, -0.06, 0.10), (1.15, 0.14, 0.28))]; a.f.by(lambda P: a.tie(P, ["trunk", "crest0"]), tube([a.at(*q) for q in pts], [r * 0.01 * a.k for r in (4.4, 3.4, 1.9, 0.15)], paint(0xb09a6c, kind="bone", rough=0.55), seg=16, n=5))


def throat_sac(f, a, at, size, hexes):
    """Loose skin under the jaw that fills before it spits. The control `swell` says how far (0 to 1)."""
    k = a.k; c = at_(*at); r = at_(*size); extra_bone(f.rig, "sac", "crest1", c * 0.01 * k + (0, 0, r[2] * 0.005 * k), lambda c_: np.diag((1 + 0.75 * c_["swell"][0], 1 + 0.45 * c_["swell"][0], 1 + 0.80 * c_["swell"][0])))
    def shape(P): M = mirror(P); d = pool(egg(M, c, r), egg(M, c + (0, r[1] * 0.55, r[2] * 0.35), r * 0.80), k=2.5); return folds(d, M, (0.9, 0.0, 0.25), 3.4, 0.55, np.ones(len(M)), 1.0)
    P, F, _ = sculpt(shape, c - r * 1.35 - 2, c + r * 1.6 + 2, 0.5 if kit.fine else 1.0, ("sac", 1, *at, *size)); t = smooth(c[2] + r[2] * 0.7 - P[:, 2], 0, r[2] * 1.1)[:, None]; C = linear(hexes[0]) + (linear(hexes[1]) - linear(hexes[0])) * t; C = C + (linear(hexes[2]) - C) * (0.75 * smooth(mottle(P, 3.0, 8), 0.45, 0.95) * t[:, 0])[:, None]
    f.by(lambda X: (lambda s: {"sac": s, "crest1": (1 - s) * 0.5, "muzzle": (1 - s) * 0.5})(smooth(c[2] + r[2] * 0.75 - X[:, 2] * 100 / k, 0, r[2] * 0.8)), solid(P * 0.01 * k, F, hide(0.018 * k, 0.70, False), tint=C, grain=np.stack([0.15 + 0 * t[:, 0], 0.35 * t[:, 0], 0 * t[:, 0]], 1)))


def spitter_beast(v):
    """A low wall of bone plates that throws up on command. It has a club at the other end, for critics."""
    w = "abcd".index(v); k = 1.95; A = {**ANKYLO, "straps": ((-66, 50, 6, 1.8),), "end": 158}; g = Mounted(dict(R.HUMAN), Steed({n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}, k)); f = person(None, (0.97, 0.70), rig=g); f.w = w; f.size = 0.78; f.lamps = 2.0; tail_bones(f, A, k, (240, 190, 150, 120))
    hues = ((0x66622e, 0xa49a58, 0xccc08c, 0x24210f), (0x7a5228, 0xb08650, 0xd0b888, 0x2a1a0e), (0x50625a, 0x8a9882, 0xc0c0a0, 0x1a211e), (0x66622e, 0xa49a58, 0xccc08c, 0x24210f))[w]; low = fourfooted(A)
    def shape(M): d = low(M); return melt(d, pool(egg(M, (7.5, 134, 43.5), (8.6, 12.5, 7.4)), egg(M, (3.0, 147, 43), (6.4, 6.4, 5.6)), k=1.6), 2.0)  # the club: four lumps of bone grown into one
    a = Animal(f, A, shape, hues, None, w, k, "ankylo", 0.034); a.segs["dock3"].append((at_(0, 124, 43.5), at_(0, 148, 43), 11)); horn = paint(0x3a3128, kind="bone", rough=0.62); nails(f, a, horn); armour(a, w + 3, (-90, -58)); throat_sac(f, a, (0, -107, 29.5), (8.6, 11.5, 8.0), (hues[1], 0xc8a24a, 0xb4582a))
    team, strap_ = paint(TEAM), leather(0x46301e); edges = a.rug(-88, -62, 21, team, seed=w); a.strap(-66, 50, 6, 1.5, strap_, lift=1.7); f.by(lambda P: a.tie(P, ["trunk", "crest0"]), quills([(tuple(p), (x * 0.3, 0.05, -1), (x, 0, 0.2), 0.17, 0.032, (None, 0x1f6a5a, None, SUN)[i % 4], 0.05) for x, e in zip((-1, 1), edges) for i, p in enumerate(e)], seed=w))
    seat(f, a, w); small_lizard(f, w, (0, 3, 1, 2)[w], tail=STANDS); heavy_cape(f, team, 0.90, 0.22, 3 + w); f.on("handR", held(g, "R", R.flat(goad(1.15)), 1.2)); f.on("muzzle", a.head_ring(-29, 0, 0.9, strap_)); reins(f, a, [a.head(x * 7.6, -29, -1) for x in (-1, 1)], strap_)
    lips = a.head(0, -37, -11.5); g.steed.spit(tuple(lips)); g.bones["load"] = g.steed.bones["load"]; spew(f, lips, 1.5)
    g.limp = 0.9; g_ = f.guard = resting({**RIDES, "footL": (0.31, -0.02, 0.50), "footR": (-0.31, -0.02, 0.50)}, crane=(0, 0, 6), swell=(0.1, 0, 0), hoofFL=(0, -0.05, 0), hoofBR=(0, -0.05, 0)); still = breathing(g_, 0.8); f.moves = dict(idle=lambda t: moves.shift(still(t), swell=(0.10 + 0.12 * wave(t, 0.4), 0, 0)), walk=tread(g_, FOUR, 0.19, 0.11, 0.62, 0.032, 4.4, 6.0), hit=struck(g_), die=moves.amend(felled(g_, 0.17, (1.9, -2.0), rest=dict(bite=(3, 0, 0), swell=(-0.25, 0, 0), hoofFR=(0, -0.26, -0.04))), {2: dict(root=(1.10, -1.20, 0.62))}, 6))
    out = dict(trunk=("+", 0, -0.13, -0.03), tilt=(2, 0, 0), crane=(0, 0, 14), nod=(-22, 0, 8), bite=(42, 0, 0), hoofFL=(0, -0.20, 0), load=(1, 0, 0), handR=(-0.50, -0.46, 1.30), haftR=(-0.25, -1, 0.45), spine=(16, 0, 6)); f.moves["attack"] = moves.keys(g_, (0, {}), (1 / 8, dict(swell=(0.45, 0, 0), crane=(-5, 0, 3), nod=(4, 0, 0))), (2 / 8, dict(swell=(0.95, 0, 0), trunk=("+", 0, 0.05, 0), tilt=(-3, 0, 0), crane=(-12, 0, 0), nod=(6, 0, 0), bite=(4, 0, 0), spine=(-4, 0, 0))), (3 / 8, dict(swell=(1.2, 0, 0), trunk=("+", 0, 0.07, 0.01), tilt=(-5, 0, 0), crane=(-16, 0, 0), nod=(2, 0, 0), bite=(18, 0, 0), spine=(-6, 0, 0))), (4 / 8, {**out, "swell": (0.45, 0, 0)}), (5 / 8, {**out, "trunk": ("+", 0, 0.02, -0.05), "tilt": (-3, 0, 0), "nod": (-18, 0, 8), "bite": (38, 0, 0), "swell": (0.0, 0, 0)}), (6 / 8, dict(trunk=("+", 0, 0.03, -0.03), crane=(6, 0, 4), bite=(22, 0, 0), swell=(-0.1, 0, 0), hoofFL=(0, -0.12, 0))), (7 / 8, dict(crane=(3, 0, 3), bite=(6, 0, 0), hoofFL=(0, -0.08, 0.02))), (1, {})); spat = f.moves["attack"]; f.moves["attack"] = lambda t: {**spat(t), "wag": (12 * math.sin(math.pi * t), t)}; return f  # the club swings against the throw of the head


def spew(f, o, size):
    """What comes out of its throat: four ropes that twist round each other and come apart in drops. It hangs on the bone `load`."""
    ooze = paint(0x9cb02a, kind="wet"); rnd = random.Random(5); bow = lambda t, q=0.0, r=0.0: o + V((r * math.cos(q), 0.06 - 0.84 * t, 0.17 * t - 0.27 * t * t + r * math.sin(q))) * size
    f.on("load", [tube([bow(t, a + 3 * t, 0.022 + 0.09 * t) for t in np.linspace(0, e, 12)], [(0.030 + 0.012 * math.sin(9 * t + a)) * (1.05 - t) * size for t in np.linspace(0, 1, 12)], ooze, seg=10, n=3) for a, e in ((0.3, 0.95), (1.9, 0.72), (3.4, 0.86), (4.8, 0.60))], [ball(bow(t, rnd.uniform(0, 6.28), rnd.uniform(0.02, 0.05 + 0.17 * t)), rnd.uniform(0.007, 0.026) * size, ooze) for t in np.linspace(0.25, 1.08, 34)])


spitter_beast.card = {**sun({}, {}, {}, lens=112), "close": 0, "look": (0.88, 0, 0.79), "from": (0.4, -9.0, 1.7), "who": [("a", dict(bite=(14, 0, 0), crane=(-6, 0, -8), swell=(0.7, 0, 0), spine=(8, 0, -6), head=(-8, 0, -12)), 48, (0.0, 0, 0))]}

# ---------------------------------------------------------------- the long one, with the sun on its back

LONGNECK = pillars(dict(body=((186, 58, 0.8, 0.8, 0.8), (158, 64, 1.9, 1.9, 1.9), (126, 71, 3.4, 3.4, 3.4), (96, 78, 5.4, 5.4, 5.6), (66, 84, 8.0, 8.4, 9.0), (40, 88.5, 11.6, 12.6, 13.5), (18, 91, 16.0, 16.0, 18.0), (-4, 92, 19.8, 17.6, 23.0), (-26, 91.5, 21.4, 17.8, 26.0), (-46, 92.5, 20.0, 17.0, 25.0), (-62, 96, 15.6, 14.6, 20.0), (-76, 101.5, 11.4, 11.4, 14.0), (-92, 107, 8.8, 9.0, 10.0), (-112, 113, 7.2, 7.6, 8.0), (-132, 118.5, 6.2, 6.6, 6.8), (-150, 123.5, 5.6, 5.8, 6.2), (-161, 126, 5.2, 5.2, 5.8)),
              fore=dict(line=((13, -54, 84), (17.0, -49, 56), (15.8, -54, 25), (15.8, -55, 0)), thick=(11.4, 7.8, 5.8, 6.6), toes=(-0.8, 0.0, 0.8)), hind=dict(line=((12, 2, 86), (17.0, -8, 54), (15.8, 4, 25), (15.8, 1, 0)), thick=(15.0, 8.8, 6.0, 6.8), toes=(-0.7, 0.0, 0.7), flat=0.76), mass=0.82, throat=(-72, 92, 10, 11, (0, -0.70, 0.70)), chest=(-30, 88), bars=0.21, neck=0.70, docks=((0, 30, 90), (0, 66, 84), (0, 104, 76), (0, 144, 67), (0, 186, 58)),
              J=dict(trunk=(0, -20, 92), saddle=(0, -14, 110), neck=(0, -62, 97), neck2=(0, -110, 112.5), poll=(0, -159, 126), nose=(0, -194, 117), jaw=(0, -167, 120), tail=(0, 30, 90)),
              head=dict(at=(0, -160, 127), pitch=16, size=1.18, square=2.4, top=((4, 0, 4.6, 4.8, 5.2), (-5, 0.3, 5.6, 5.8, 5.6), (-12, 0.2, 5.0, 5.8, 5.0), (-19, -1.0, 4.2, 4.4, 4.6), (-26, -2.6, 3.9, 3.4, 3.8), (-31, -3.8, 3.0, 2.4, 2.8)), jaw=((2, -6.6, 4.0, 3.0, 3.0), (-8, -7.6, 4.2, 2.8, 3.0), (-18, -7.8, 3.6, 2.3, 2.6), (-26, -7.6, 3.2, 2.0, 2.2), (-30, -7.4, 2.4, 1.6, 1.8)),
                        lip=((0, -4.4), (-10, -5.0), (-20, -5.6), (-33, -5.6)), low_lip=((0, -4.6), (-10, -5.2), (-20, -5.8), (-33, -5.8)), corner=(-10.0, -5.0), cheek=(((3.8, -3, -1.5), (2.6, 5.0, 4.6)),), brow=((((2.6, -15, 4.8), (4.6, -11.5, 5.2), (4.8, -7, 4.6)), (0.8, 1.1, 0.9)),), hollow=(((4.6, -16.5, 0.4), (1.1, 3.0, 1.6)),),
                                  eye=(4.7, -10.2, 2.8, 1.25), nostril=(2.5, -26.5, -0.8, 0.75), teeth=(0.9, 1.3), rough=0.12, iris=0xa8702a, flush=0x4a5a3a)))


def sun_mirror(v):
    """On a clear day it writes its name on a castle. The animal under it only wants leaves."""
    w = "abcd".index(v); k = 1.90; A = {**LONGNECK, "straps": ((-40, 92, 5, 1.8), (6, 92, -5, 1.8))}; back = 1.098 * k; floor = back + 0.13; X0 = -0.26; pivot = V((X0, -0.14 * k, floor + 0.62)); stand_ = (0.44, -0.04 * k, floor); J = {n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}; g = Mounted(dict(R.HUMAN), Steed(J, k)); g.lift = np.array(stand_, float); f = person(None, (0.97, 0.70), rig=g); f.w = w; f.size = 0.76; f.lamps = 2.0; tail_bones(f, A, k, (240, 180, 130, 95))
    hues = ((0x506a5a, 0x8aa48c, 0xccc8a2, 0x1e2a22), (0x74563a, 0xb08c62, 0xd0bc94, 0x2a1c14), (0x4c6270, 0x86a0aa, 0xc4c8bc, 0x1c252a), (0x506a5a, 0x8aa48c, 0xccc8a2, 0x1e2a22))[w]
    def dye(P): y, z = P[:, 1] + 1.4 * mottle(P, 9, 4), P[:, 2]; ring_ = lambda a, b: smooth(1 - np.abs(y - (a + b) / 2) / ((b - a) / 2), 0, 0.22); return np.maximum.reduce([ring_(-143, -137), ring_(-132, -121), ring_(-116, -110), ring_(98, 108), ring_(114, 128)]) * (z > 60)
    a = Animal(f, A, fourfooted(A), hues, dye, w, k, "longneck", 0.030); nails(f, a, paint(0x3a3128, kind="bone", rough=0.62)); mid = lambda y: float(np.interp(-y, [-r[0] for r in A["body"]], [r[1] for r in A["body"]]))
    studs(a, [(a.ring(y, mid(y), 0, 2, (0.0, 0.02), 0.0)[0], (0, 0.25, 1), 1.9, 0.7, 2.5 + 1.2 * math.sin(math.pi * abs(y) / 170), 0.8) for y in np.arange(-154, 168, 5.6) if not -52 < y < 18], paint(0x2f3a2c, kind="bone", rough=0.6))
    team, strap_, wood, m, jade_ = paint(TEAM), leather(0x46301e), paint(0x7a4c2c, kind="leather", grain=0.9), paint(0xb8782c, metal=True, rough=0.32), jade(); edges = a.rug(-50, 16, 30, team, lift=1.2, seed=w); [a.strap(y, 92, lean, 1.6, strap_, lift=1.9) for y, lean in ((-40, 5), (6, -5))]
    f.by(lambda P: a.tie(P, ["trunk"]), quills([(tuple(p), (x * 0.2, 0.05, -1), (x, 0, 0.2), 0.18, 0.034, (None, 0x1f6a5a, None, SUN)[i % 4], 0.05) for x, e in zip((-1, 1), edges) for i, p in enumerate(e)], seed=w)); yc = float(pivot.y); wide = 0.68
    f.on("trunk", [balk((-wide, yc + y, floor - 0.030), (wide, yc + y, floor - 0.030), 0.075, 0.022, wood) for y in np.linspace(-0.44, 0.56, 7)], [balk((x, yc - 0.50, floor - 0.075), (x, yc + 0.62, floor - 0.075), 0.036, 0.036, wood) for x in (-0.60, -0.22, 0.22, 0.60)], [tube([(x * wide * 0.92, yc + y, floor - 0.07), (x * (wide - 0.02), yc + y, floor - 0.26), (x * (wide - 0.14), yc + y, floor - 0.46)], [0.030, 0.026, 0.020], wood, seg=10) for x in (-1, 1) for y in (-0.34, 0.42)])
    f.on("trunk", [tube([(X0 + x * 0.44, yc + y, floor), (X0 + x * 0.52, yc + y * 0.4, floor + 0.34), (X0 + x * 0.56, yc, pivot.z)], [0.036, 0.032, 0.030], wood, seg=14) for x in (-1, 1) for y in (-0.26, 0.26)], [ball((X0 + x * 0.57, yc, pivot.z), (0.034, 0.055, 0.055), gold()) for x in (-1, 1)])
    extra_bone(g, "beam", "trunk", pivot, lambda c: R.turn(*c["beam"])); mirror_dish(f, pivot, wood, m, jade_); pole = V((-0.60, yc + 0.54, floor)); banner(f, pole, w, wood)
    small_lizard(f, w, (3, 0, 2, 1)[w]); f.skin(["chest"], quills([((0.175 * math.sin(q) * (1 + 0.10 * r), 0.005 - 0.125 * math.cos(q) * (1 + 0.10 * r), 1.445 - 0.050 * r), (0.95 * math.sin(q), -0.62 * math.cos(q), -0.80), (math.sin(q), -math.cos(q), 0.7), 0.17 + 0.035 * r, 0.021, (None, SUN, None, 0x1f8a70)[r % 4], 0.10) for r in range(3, -1, -1) for q in np.linspace(0, TAU, 31)[:-1] + 0.1 * (r % 2)], 0xe8dcb0, seed=w))  # the keeper of the mirror wears the feathers of his office
    keeps = {n: R.STAND[n] for n in ("footL", "footR", "stepL", "stepR", "kneeL", "kneeR", "hips", "root") if n in R.STAND}; g_ = f.guard = resting(None, **keeps, seat=(1, 0, 0), load=(0, 0, 0), beam=(0, 0, 0), handR=(-0.30, -0.34, 1.22), haftR=(-0.2, -1, 0.1), handL=(0.20, -0.30, 1.06), haftL=(0.2, -1, 0.1), spine=(6, 0, 10), head=(-4, 0, -6), hoofFL=(0, -0.05, 0), hoofBR=(0, -0.05, 0), crane=(0, 0, 5)); turn_ = lambda a, **more: {**dict(beam=(a, 0, 0), handR=(-0.30, -0.36, 1.20 + 0.008 * a), handL=(0.18, -0.32, 1.04 - 0.008 * a)), **more}
    calls, throws = dict(handR=(-0.40, -0.16, 1.92), haftR=(-0.2, 0, 1), handL=(0.40, -0.16, 1.92), haftL=(0.2, 0, 1)), dict(handR=(-0.24, -0.62, 1.34), haftR=(0, -1, 0), handL=(0.24, -0.58, 1.20), haftL=(0, -1, 0), spine=(26, 0, 0), head=(-8, 0, 0))
    f.moves = dict(idle=breathing(g_, 0.9), walk=tread(g_, FOUR, 0.19, 0.10, 0.66, 0.020, 2.0, 3.0), hit=struck(g_), die=felled(g_, 0.69, (2.0, -1.9), rest=dict(beam=(38, 0, 0))), attack=moves.keys(g_, (0, {}), (1 / 8, turn_(-10, spine=(12, 0, 6), crane=(-6, 0, 3))), (2 / 8, turn_(-22, **calls, spine=(-14, 0, -6), head=(-18, 0, 0), crane=(-14, 0, 6), tilt=(-2, 0, 0), trunk=("+", 0, 0.03, -0.03))), (3 / 8, turn_(-12, **calls, spine=(-18, 0, 0), head=(-20, 0, 0), crane=(4, 0, 0), trunk=("+", 0, 0.03, -0.04))),
                      (4 / 8, turn_(5, **throws, load=(1, 0, 0), crane=(26, 0, -4), nod=(10, 0, 0), trunk=("+", 0, 0.07, -0.05), tilt=(-2.5, 0, 0))), (5 / 8, turn_(4, **throws, load=(1, 0, 0), crane=(28, 0, -6), nod=(12, 0, 0), trunk=("+", 0, 0.08, -0.06), tilt=(-3, 0, 0))), (6 / 8, turn_(-3, spine=(10, 0, 12), crane=(16, 0, 0), trunk=("+", 0, 0.03, -0.02))), (7 / 8, turn_(-1, crane=(6, 0, 3))), (1, {}))); return f


def mirror_dish(f, c, wood, m, jade_):
    """A bronze dish on two pins; the bone `beam` tips it, `ray` is the light, there while the control `load` is 1."""
    d = V((0, -1, 0.10)).normalized(); r = 0.50; o = c + V((0, 0.10, 0)); dish = aim(lathe([(0.0, 0.0), (0.16, 0.012), (0.30, 0.048), (0.42, 0.105), (r, 0.165), (r + 0.012, 0.150), (0.42, 0.075), (0.28, 0.010), (0.12, -0.022), (0.0, -0.028)], paint(0xe8b048, metal=True, rough=0.12), 72, raw=True), tuple(o), tuple(d)); f.on("beam", dish); u, e = V((1, 0, 0)), d.cross(V((1, 0, 0))); on = lambda q, rr, y: o + d * y + (u * math.cos(q) + e * math.sin(q)) * rr
    f.on("beam", tube([on(q, r + 0.004, 0.160) for q in np.linspace(0, TAU, 66)], [(0.030, 0.016)] * 66, paint(TEAM, kind="bone"), seg=10, n=1, side=tuple(d)), [aim([spike((0, 0, 0), (0, 0, 1), 0.16 if i % 2 else 0.10, 0.030, gold())], on(q, r + 0.02, 0.155), tuple(on(q, r + 0.3, 0.155) - on(q, r, 0.155))) for i, q in enumerate(np.linspace(0, TAU, 25)[:-1])], [ball(on(q, r + 0.004, 0.186), 0.016, jade_) for q in np.linspace(0, TAU, 17)[:-1]], [tube([on(q, 0.10, -0.03), on(q, 0.40, 0.055), on(q, r, 0.14)], [0.018, 0.016, 0.012], wood, seg=8) for q in np.linspace(0.4, 0.4 + TAU, 9)[:-1]], [tube([c + V((x * 0.57, 0, 0)), c + V((x * 0.49, 0, 0))], [0.022] * 2, m, seg=12, n=1) for x in (-1, 1)])
    focus = on(0, 0, 0.36); f.on("beam", [tube([on(q, r * 0.96, 0.15), focus], [0.009, 0.007], m, seg=8, n=1) for q in (0.52, 2.62, 4.71)], ball(focus, 0.046, paint(0xfff0c0, glow=1.4)), ball(focus + d * 0.012, (0.062, 0.018, 0.062), gold())); hot, warm = kit.burning(0xfff4c8, 8.0), kit.burning(0xffc850, 4.0); extra_bone(f.rig, "ray", "beam", focus, lambda c_: np.eye(3) * (1.0 if c_["load"][0] > 0.5 else 0.0))
    f.on("ray", tube([focus, focus + d * 0.60, focus + d * 1.7], [0.022, 0.014, 0.002], hot, seg=14), [tube([on(q, r * 0.6, 0.10), focus], [0.004, 0.012], warm, seg=6, n=1) for q in np.linspace(0, TAU, 9)[:-1]], [tube([focus, focus + d * 0.5 + (u * math.cos(q) + e * math.sin(q)) * 0.17], [0.010, 0.001], warm, seg=6, n=1) for q in np.linspace(0.3, 0.3 + TAU, 7)[:-1]])


def banner(f, pole, w, wood):
    """A banner that hangs from its own bar, folded by its weight."""
    f.on("trunk", tube([pole, pole + V((0, 0.03, 1.50))], [0.014, 0.011], wood, seg=8), quills([(tuple(pole + V((0, 0.03, 1.46))), (0.40 * i, 0.1, 1 - 0.10 * abs(i)), (0, -1, 0), 0.26, 0.024, (0x1f8a70, SUN, None)[i % 3], 0.12) for i in range(-3, 4)], seed=w)); top = pole + V((0, -0.02, 1.32)); wide, tall, n_, k_ = 0.36, 0.60, 22, 15; at = lambda u, t: top + V((wide * (u - 0.5) * (1 - 0.06 * t), -0.018 - 0.020 * math.sin(9.4 * u + 0.8 + 1.2 * t) * (0.25 + t) - 0.05 * t * t, -tall * t * (1 + 0.10 * abs(math.sin(3 * math.pi * u)) * t ** 6)))
    cloth_ = mesh([at(u, t) for u in np.linspace(0, 1, n_) for t in np.linspace(0, 1, k_)], [(i * k_ + j, i * k_ + j + 1, (i + 1) * k_ + j + 1, (i + 1) * k_ + j) for i in range(n_ - 1) for j in range(k_ - 1)], paint(TEAM)); sd = cloth_.modifiers.new("s", "SUBSURF"); sd.levels = sd.render_levels = 1; cloth_.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    f.on("trunk", cloth_, tube([top + V((-wide * 0.62, 0, 0)), top + V((wide * 0.62, 0, 0))], [0.013] * 2, gold(), seg=10, n=1), [ball(top + V((x * wide * 0.62, 0, 0)), 0.022, jade()) for x in (-1, 1)], [tube([at(u, 1.0), at(u, 1.0) + V((0.004 * math.sin(40 * u), -0.004, -0.055))], [0.0060, 0.0035], paint(SUN), seg=6, n=1) for u in np.linspace(0.02, 0.98, 21)], [tube([at(u, t) + V((0, -0.006, 0)) for u in np.linspace(0.01, 0.99, 20)], [(0.012, 0.003)] * 20, paint(SUN), seg=6, n=1, side=(0, 0, 1)) for t in (0.10, 0.86)], aim(sun_disc(0.070), tuple(at(0.5, 0.46) + V((0, -0.022, 0))), (0, -1, 0.05)))


sun_mirror.card = {**sun({}, {}, {}, lens=67), "close": 0, "look": (0.90, 0, 1.70), "from": (0.4, -9.0, 2.0), "who": [("a", dict(crane=(4, 0, -10), beam=(-3, 0, 0)), 48, (0.0, 0, 0))]}

# ---------------------------------------------------------------- the ones with wings

PTERO = dict(body=((64, 95, 0.9, 0.9, 0.9), (50, 95.5, 3.0, 3.0, 3.0), (35, 96, 6.4, 6.4, 6.6), (18, 97, 9.8, 10.0, 10.4), (0, 98, 12.8, 12.0, 14.0), (-14, 99.5, 15.0, 12.8, 17.0), (-26, 102.5, 13.2, 11.6, 14.0), (-37, 109, 8.6, 8.8, 9.6), (-47, 118, 6.4, 6.8, 7.2), (-56, 127, 5.4, 5.6, 6.0), (-64, 133, 5.0, 5.0, 5.6)),
             knee=(11.5, 5, 71), hock=(11, 20, 47), throat=(-40, 104, 7, 9, (0, -0.65, 0.75)), bars=0.34, neck=0.55, docks=(), limbs=[("haunch", "hip", "knee", 7.0), ("shank", "knee", "ankle", 4.2), ("talon", "ankle", "toe", 3.0)],
             J=dict(trunk=(0, 4, 98), saddle=(0, -3, 113), neck=(0, -28, 104), neck2=(0, -46, 118), poll=(0, -63, 134), nose=(0, -130, 124), jaw=(0, -71, 128), tail=(0, 40, 96), tail2=(0, 66, 95), shoulder=(14, -17, 106), elbow=(48, -3, 107), wrist=(84, -38, 110), tip=(216, 26, 105), hip=(8, 19, 93), knee=(11.5, 5, 71), ankle=(11, 20, 47), toe=(11.5, 6, 40)),
             head=dict(at=(0, -64, 135), pitch=8, size=1.12, square=2.2, reach=80, box=((-14, -152, 104), (14, -24, 172)), grid=0.45, top=((4, 0, 4.4, 4.8, 5.0), (-5, 0.4, 5.0, 5.4, 4.8), (-13, 0.0, 3.6, 4.6, 3.8), (-26, -1.2, 2.4, 3.2, 2.6), (-42, -1.6, 1.6, 2.2, 1.8), (-58, -1.0, 1.0, 1.3, 1.1), (-70, -0.2, 0.4, 0.5, 0.5)), jaw=((2, -5.2, 3.2, 2.4, 2.4), (-9, -5.8, 3.4, 2.2, 2.4), (-24, -4.8, 2.1, 1.6, 2.4), (-42, -3.8, 1.4, 1.2, 2.0), (-58, -2.2, 0.9, 0.8, 1.1), (-67, -1.0, 0.4, 0.4, 0.4)),
                       lip=((0, -3.3), (-10, -3.5), (-26, -3.2), (-44, -2.7), (-60, -1.5), (-72, -0.6)), low_lip=((0, -3.5), (-10, -3.7), (-26, -3.4), (-44, -2.9), (-60, -1.7), (-72, -0.8)), corner=(-10.0, -3.5), cheek=(((3.4, -4, -0.8), (2.0, 4.6, 3.8)),), brow=((((2.4, -15, 3.8), (4.0, -11.5, 4.4), (4.2, -7, 3.8)), (0.6, 1.0, 0.8)),), hollow=(((3.4, -18, 0.4), (0.9, 4.0, 1.4)),),
                                 eye=(4.05, -10.0, 2.3, 1.35), nostril=(1.5, -27.0, 0.0, 0.5), teeth=None, rough=0.25, iris=0xf0b428, flush=0x9a4a1e))


def skin_wing(f, a, J, hues, web, bands):
    """An arm with its muscles, three claws, one enormous finger, and a sheet of living skin from its tip back to the hip. `bands`: what is painted, as stretches of the way out (0 to 1)."""
    k = a.k; horn = paint(0x2a231c, kind="bone", rough=0.5); hide_ = hide(0.016 * k, 0.82); n, m = (110, 26) if kit.fine else (64, 16); back, vein, thin = linear(hues[0]), linear(hues[3]), linear(web)
    for sd, x in (("L", 1), ("R", -1)):
        p0, p1, p2, p3 = (at_(*J[q]) * (x, 1, 1) for q in ("shoulder", "elbow", "wrist", "tip")); arm = [p0, p1, p2, p3]; bow = lambda u: at_(0, -9 * math.sin(math.pi * min(u - 2, 1)) if u > 2 else 0, 0)
        def lead(u): i = int(min(u, 2.999)); return arm[i] + (arm[i + 1] - arm[i]) * (u - i) + bow(u)
        us = (-0.35, 0.0, 0.25, 0.55, 0.9, 1.0, 1.12, 1.35, 1.7, 1.95, 2.05, 2.2, 2.45, 2.7, 3.0); rs = (6.0, 6.6, 6.2, 4.8, 3.9, 4.1, 4.6, 4.2, 3.0, 3.1, 3.2, 2.2, 1.7, 1.2, 0.3); path = [lead(max(u, 0)) + (p0 - p1) * (0.35 if u < 0 else 0) for u in us]
        limb_ = sleeve(a, path, rs, hues[0], hide_)
        bones = [f"wa{sd}", f"wb{sd}", f"wc{sd}"]; f.skin(["trunk"] + bones, limb_, sharp=9); f.on(f"wc{sd}", [tube([V((p2 + (x * 2.0 * i, -2, 0.5)) * 0.01 * k), V((p2 + (x * (2.6 * i + 1), -7, 0.0)) * 0.01 * k), V((p2 + (x * (2.9 * i + 1), -10.5, -3.6)) * 0.01 * k)], [0.012 * k, 0.010 * k, 0.001 * k], horn, seg=10) for i in (-1, 0, 1)])
        P, C, G, D = [], [], [], []; root, hip_ = p0 + (-7 * x, 4, -3), at_(10.5 * x, 34, 94)
        for i in range(n + 1):
            s = i / n; u = 3 * s ** 0.92; p = lead(u); end = hip_ + (p3 - hip_) * s ** 1.06 + (0, 20 * math.sin(math.pi * s) ** 1.1 - 2.2 * abs(math.sin(s * math.pi * 7)), 0); on_ = any(b0 < s < b1 for b0, b1 in bands)
            for j in range(m + 1):
                e = j / m; r = p + (end - p) * e; r[2] += (11 * (1 - s) + 3) * math.sin(math.pi * e) + 0.7 * math.sin(s * 95 + 4 * e) * e; P.append(r); rib = 0.5 + 0.5 * math.cos((s * 46 - 5.0 * e * (1 - s)) * TAU); c = thin + (back - thin) * 0.75 * (1 - e) ** 3; c = c + (vein - c) * (0.16 * rib ** 6 + 0.38 * max(0, math.sin(9 * s + 3.4 * e + 0.8 * math.sin(11 * e))) ** 7 * e); C.append(c * (1.08 - 0.28 * e ** 4)); D.append(1.0 if on_ and 0.10 < e < 0.93 else 0.0)
        P = np.array(P); C = np.array(C) * (1 + 0.10 * mottle(P, 12, 5) + 0.06 * mottle(P, 3, 6))[:, None]; o = solid(P * 0.01 * k, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], hide_, tint=np.clip(C, 0, 1), grain=np.tile((0.0, 0.10, 0), (len(P), 1)), mark=np.repeat(np.array(D)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.006 * k; f.skin(["trunk"] + bones, o, sharp=5)


def wing_riders(v):
    """Leather-winged gliders launched from temple steps, with a long lance in front."""
    w = "abcd".index(v); k = 1.55; A = {**PTERO, "straps": ((-14, 99, 6, 1.4),)}; J = {n: tuple(c * 0.01 * k for c in p) for n, p in A["J"].items()}; f = person(None, (0.97, 0.70), rig=Mounted(dict(R.HUMAN), Bird(J))); f.w = w; f.size = 0.62; g = f.rig
    hues, web = (((0x5a4024, 0x86683e, 0xc0ab80, 0x2a1c10), 0xb0713a), ((0x34483e, 0x5d7464, 0xb0b496, 0x18261f), 0x5f9074), ((0x4c343e, 0x7c5a64, 0xbca49a, 0x24161c), 0x9c5a62), ((0x5a4024, 0x86683e, 0xc0ab80, 0x2a1c10), 0xb0713a))[w]; H = A["head"]
    def shape(M):
        d = torso(M, A["body"], 2.1); h, n, a_, t = (at_(*A["J"][q]) for q in ("hip", "knee", "ankle", "toe")); d = melt(d, limb(M, [h + (-1, -1, 3), (h + n) / 2 + (0.8, 0.5, 0), n], (7.4, 6.0, 3.4)), 3.5); d = melt(d, limb(M, [n, n * 0.6 + a_ * 0.4 + (0, 1.6, 0), a_], (3.4, 3.2, 1.9)), 1.6); d = melt(d, egg(M, (7, -15, 101), (9, 13, 11)), 5)
        Q = in_head(M, H); crest = limb(Q, [(0, -12, 4.6), (0, 0, 9.5), (0, 14, 15), (0, 28, 18.5)], (2.4, 4.0, 3.4, 0.8), flat=((1, 0, 0), 0.34)); n_ = A["throat"]; q = np.exp(-(((M[:, 1] - n_[0]) / n_[2]) ** 2 + ((M[:, 2] - n_[1]) / n_[3]) ** 2)); return melt(folds(d, M, n_[4], 4.2, 0.45, q), crest * H["size"], 2.0)
    def dye(P): Q = in_head(P, H); return smooth(Q[:, 2], 6.4, 7.4) * smooth(Q[:, 1], -8, -5) * (1 - smooth(1 - np.abs(Q[:, 1] - 9 + 0.5 * Q[:, 2] - 6) / 2.2, 0, 0.3))
    a = Animal(f, A, shape, hues, dye, w, k, "ptero", 0.016); downy(f, a, hues, 0.7, 0.036); skin_wing(f, a, A["J"], hues, web, ((0.36, 0.41), (0.44, 0.52), (0.66, 0.73), (0.76, 0.79))); talons(f, paint(hues[0], kind="skin", rough=0.7), paint(0x2a231c, kind="bone", rough=0.5), 0.95 * k)
    team, strap_ = paint(TEAM), leather(0x46301e); a.rug(-20, 13, 17, team, lift=1.3, seed=w, wave=0.4); a.strap(-14, 99, 6, 1.2, strap_, lift=1.6); c = V(J["saddle"]); f.on("trunk", tube([c + V((0, -0.18, -0.045)), c + V((0, 0.0, -0.070)), c + V((0, 0.18, -0.045))], [(0.11, 0.030), (0.13, 0.032), (0.11, 0.030)], leather(0x5a3a22), seg=18, side=(1, 0, 0)))
    small_lizard(f, w, (1, 3, 0, 2)[w], tail=LIES); heavy_cape(f, team, 0.86, 0.22, 3 + w); reins(f, a, [a.head(x * 2.2, -30, -1) for x in (-1, 1)], strap_); f.on("muzzle", a.head_ring(-30, 0, 0.6, strap_)); L = [tube([(0, 0, -0.62), (0, 0, 0.3), (0, 0, 1.62)], [0.016, 0.019, 0.013], paint(0x9a6a3a, kind="leather", grain=0.7), seg=12), tube([(0, 0, 1.55), (0, 0, 1.70), (0, 0, 2.02)], [(0.013, 0.010), (0.040, 0.011), (0.001, 0.001)], gold(), seg=12, side=(1, 0, 0)), tube([(0, 0, 1.44), (0, 0, 1.56)], [0.021, 0.021], jade(), seg=12), [tube([(0, 0, 1.44), (0.03 * i, 0.06, 1.34), (0.05 * i, 0.12, 1.16)], [(0.005, 0.018), (0.005, 0.026), (0.003, 0.004)], team, seg=8, side=(1, 0, 0)) for i in (-1, 0, 1)]]; f.on("handR", held(g, "R", R.flat(L), 1.15)); f.trail = blade_line(g, "R", 1.45, 1.95, 1.15); f.thrusts = 0.10
    f.moves, f.guard = soar(dict(handR=(-0.38, -0.12, 1.12), haftR=(-0.10, -1, -0.15), handL=(0.18, -0.38, 1.24), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(14, 0, 0), head=(-14, 0, 0), footL=(0.24, 0.34, 0.56), footR=(-0.24, 0.34, 0.56), stepL=(60, 0, 8), stepR=(60, 0, -8), kneeL=(0.75, -1, 0), kneeR=(-0.75, -1, 0)), "lance", dict(claws=(-20, 24, 0)), high=0.55, beat=0.72, strike="bite", drop=1.22)
    level(f); fall, off = f.moves["die"], dict(root=(-0.25, -1.45, -0.76), seat=(0, 0, 0), hips=(-90, 0, 74), spine=(0, 0, 0), head=(-46, 0, 36), handR=(-0.50, 0.04, 1.10), handL=(0.52, 0.04, 1.10), haftR=(-0.30, 0.0, -1), footR=(-0.16, -0.36, 0.0), footL=(0.12, -0.64, 0.0), stepR=(-10, 0, -45), stepL=(-62, 0, 40), kneeR=(-0.4, -1, 0), kneeL=(0.8, -1, 0)); f.moves["die"] = moves.amend(mixed(fall, (0.24, 0.64, 2, 3), **off), {2: dict(off, root=(-0.40, -0.80, 0.40), hips=(-34, 0, 40)), 3: dict(off, root=(-0.28, -1.38, -0.74), hips=(-82, 0, 70))}, 6); harder(f, 1.4)
    def kept(c, trail): high = sum(c["wing"]); c = {**c, "wing": tuple(q * min(1, 74 / max(high, 1)) for q in c["wing"])}; return {**c, "claws": (62 + 0.3 * c["claws"][0], 12, 8)} if trail else c
    for n in f.moves: f.moves[n] = lambda t, m=f.moves[n], n=n: kept(m(t), n in ("idle", "walk", "hit"))  # wings that long would cross where an eagle's don't, and its legs trail behind it
    f.guard = {**f.guard, "claws": (62, 12, 8)}; return f


wing_riders.card = {**sun({}, {}, {}, lens=98), "close": 0, "look": (-0.15, 0, 1.47), "from": (0.0, -9.0, 2.1), "who": [("a", dict(wing=(30, 10, 0), trunk=(0, 0, 0.20), crane=(4, 0, -8)), 38, (0.10, -0.3, 0)), ("b", dict(wing=(8, 16, 0), trunk=(0, 0, 0.90)), 20, (-1.1, 3.0, 0))]}


UNITS = (raptor_riders, thunder_jaw, three_horn, spitter_beast, sun_mirror, wing_riders)
