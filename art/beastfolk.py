"""Ryole's beasts: half human, half animal, each with a blue mark somewhere. Wolves are in units.py; the bodies come from beasts.py."""
from orcs import *
from beasts import *
from flyers import feather, plumage, eagle_head
from mounts import HORSE, quadruped, tail as horse_tail, coat_of, ride, blanket, steed, LEGS
import engines, moves
from rig import Steed, Mounted
from elves import circlet
from kingdom import two

DEER = animal(skull=(6.2, 8.0, 6.2), cheek=(3.8, -2.0, -1.4, 3.4, 5.0, 4.2), snout=((-4, 0.4, 5.2), (-8.5, -1.2, 4.2), (-13.0, -2.8, 3.4), (-15.8, -3.5, 3.2)), wide=0.80, brow=0.9, ear=((5.2, 2.4, 3.4), (11.5, 3.2, 5.4), (18.0, 4.2, 6.6), 2.2, 3.1, 0.40), neck=(6.4, 7.6, 9.0), beady=(5.0, -4.5, 2.4, 1.55, 0x1a0e08), inner=0xb08a78)
CAT = animal(skull=(7.7, 8.2, 7.0), cheek=(5.2, -2.6, -2.0, 4.4, 4.6, 4.4), snout=((-5, -0.6, 4.0), (-7.6, -1.9, 3.1), (-8.9, -2.3, 2.5)), wide=1.16, mouth=0.38, brow=0.8, ear=((4.7, 1.5, 5.8), (6.4, 1.1, 9.8), (7.5, 0.4, 14.4), 4.0, 2.7, 0.40), beady=(3.7, -6.35, 2.0, 1.60, 0xb08c1c))
HOG = animal(skull=(7.9, 8.9, 7.2), cheek=(5.0, -1.8, -2.4, 4.4, 5.2, 5.2), snout=((-5, -0.2, 5.5), (-11, -2.6, 4.2), (-15.5, -3.8, 3.3), (-17.2, -4.0, 2.9)), brow=1.5, ear=((5.2, 1.0, 5.4), (9.0, -1.0, 9.2), (11.0, -4.4, 8.6), 3.2, 2.7, 0.40), neck=(8.6, 10.0, 11.5), beady=(4.7, -7.4, 2.0, 1.05, 0x2a0e08), skin=0x5a4238, inner=0x6e4c40)
HARE = animal(skull=(6.4, 7.8, 6.6), cheek=(4.2, -2.4, -1.8, 3.6, 4.4, 4.0), snout=((-4, -0.2, 4.7), (-9, -2.0, 3.6), (-12, -2.8, 2.9)), wide=0.90, brow=0.6, ear=((2.9, 2.0, 6.6), (4.4, 3.6, 17.0), (5.8, 5.8, 29.0), 2.5, 3.1, 0.42), neck=(5.8, 7.0, 8.5), beady=(5.5, -4.3, 2.1, 1.75, 0x2c1608), inner=0xc89a8a)
MOLE = animal(skull=(8.0, 8.6, 6.0), cheek=(4.8, -1.6, -2.0, 4.0, 5.0, 4.6), snout=((-4.5, -0.4, 5.4), (-10, -1.8, 3.6), (-15, -2.4, 2.4), (-18, -2.4, 1.8)), brow=0.0, ear=None, neck=(9.4, 11.0, 13.0), beady=(4.5, -7.1, 1.7, 0.62, 0x0c0808), skin=0x8a5a50)
BRONZE = 0x80592f; HIDES = (0x5a3f28, 0x4a3626, 0x6a4c30, 0x3f3026)


def dull(hex, k=0.72): return sum(int(((hex >> s) & 255) * k) << s for s in (16, 8, 0))


def pad(h, spec, hex, hoof=False):
    """The nose itself: a small T of bare skin on a hunter or a hare, a broad wet one with two nostrils on a deer or a sheep."""
    y, z, r = spec["snout"][-1]
    if hoof: m = paint(hex, rough=0.42); h.add(ball((0, y - r * 0.60, z + r * 0.18), (r * 0.80, r * 0.46, r * 0.54), m), [ball((x * r * 0.42, y - r * 1.00, z + r * 0.26), (r * 0.26, r * 0.14, r * 0.20), paint(0x080505)) for x in (-1, 1)])
    else: m = paint(hex, rough=0.5); h.add([ball((x * r, y - r * 0.80, z + r * q), tuple(r * k for k in size), m) for x, q, size in ((0, 0.46, (0.40, 0.22, 0.20)), (-0.30, 0.37, (0.22, 0.19, 0.16)), (0.30, 0.37, (0.22, 0.19, 0.16)), (0, 0.20, (0.17, 0.21, 0.28)))])


def glare(h, spec, hex, turn=25):
    """Heavy upper lids over round eyes, lower at the nose: a beast that means it. `turn`: how far the eyes look to the side, in degrees."""
    x, y, z, r, _ = spec["beady"]; a = math.radians(turn); at = lambda s, u, v, k: (s * (x + r * (u * math.cos(a) - v * math.sin(a))), y + r * (u * math.sin(a) + v * math.cos(a)), z + r * k); way = ((-1.10, -0.85, -0.05), (-0.45, -1.02, 0.52), (0.45, -0.86, 0.78), (1.10, -0.30, 0.45))
    h.add([tube([at(s, *p) for p in way], [(r * 0.10, r * 0.08), (r * 0.36, r * 0.24), (r * 0.36, r * 0.24), (r * 0.10, r * 0.08)], paint(hex, kind="skin"), seg=10, n=6) for s in (-1, 1)])


def belted(p): return ((np.abs(p[:, 2] - 0.945) < 0.045) & (p[:, 1] < 0.26) & (np.abs(p[:, 0]) < 0.34)).astype(float)


def marks(f, side="L", bone="fore", n=3):
    """Leather bands round an arm, each with a thin blue line let into it."""
    g, b = f.rig, f"{bone}{side}"; span = (0.30, 0.30 + 0.13 * n); f.on(b, wraps(g, b, (0.074, 0.060), span, leather(0x5a3f28), n, 0.019), wraps(g, b, (0.0765, 0.0625), span, paint(0x3a94dc, glow=0.7), n, 0.0035))


BIRD = dict(R.BEAST, shoulder=(0.235, 0.0, 1.37), elbow=(0.395, 0.06, 1.14), wrist=(0.505, -0.06, 0.945))  # narrow in the shoulders, thin in the arms


def loosed(f, things, ground=False):
    """What a spell sends off, built in front of the right hand (or where it stands, on the ground). Shows while the third number of "draw" says so."""
    g = f.rig; h = np.array(joint(f, "handR")); g.bones["jet"] = ("handR", h, h + (0, -0.1, 0)); whole = g.solve
    def solve(c): out = whole(c); out["jet"] = (np.eye(3) * float(c.get("draw", (0, 0, 0))[2] > 0.5), h if ground else out["handR"][1]); return out
    g.solve = solve; f.on("jet", things)


def comet(f, hex, k=1.0):
    """A ball of light on its way, with a tail that still reaches back to the hand."""
    h = joint(f, "handR"); hot, m = paint(hex, glow=1.9), paint(hex, glow=0.9); at = lambda y, q=0, r=0.0: h + V((math.cos(q) * r, -y, 0.03 + math.sin(q) * r)) * k
    loosed(f, [ball(at(0.80), 0.080 * k, hot), tube([at(0.10), at(0.34), at(0.62), at(0.80)], [0.002, 0.016 * k, 0.044 * k, 0.074 * k], m, seg=12), [tube([at(0.80 - 0.02 * i, q, 0.07), at(0.62 - 0.03 * i, q + 0.5, 0.075), at(0.40 - 0.05 * i, q + 1.0, 0.05)], [0.020 * k, 0.013 * k, 0.001], m, seg=8) for i, q in enumerate(np.linspace(0, 6.283, 5)[:-1])], [ball(at(0.16 + 0.09 * i, 2.4 * i, 0.07 + 0.02 * (i % 3)), (0.014 - 0.001 * i) * k, hot) for i in range(6)]])


def conjure(guard):
    """Light is gathered behind the shoulder and thrown with a straight arm, chest and all."""
    lit, off = dict(draw=(0, 1, 0)), dict(draw=(0, 0, 1)); out = dict(spine=(0, 0, 24), head=(-10, 0, -10), haftR=(0, -0.5, 0.85), elbowR=(-1, 0.3, -0.2), **off)
    return moves.keys(dict(guard, draw=(0, 0, 0)), (0, {}), (1 / 8, dict(spine=("+", 8, 0, -8), root=("+", 0, 0.02, -0.05), handR=(-0.40, -0.10, 0.98))), (2 / 8, dict(spine=("+", -8, 0, -18), root=("+", 0, 0.06, -0.02), handR=(-0.48, 0.06, 1.50), haftR=(-0.2, 0, 1), elbowR=(-1, 0.3, 0), **lit)), (3 / 8, dict(spine=("+", -11, 0, -24), root=("+", 0, 0.08, -0.03), handR=(-0.46, 0.10, 1.66), haftR=(-0.1, 0, 1), elbowR=(-1, 0.3, 0.1), **lit)),
        (4 / 8, dict(out, root=("+", 0, -0.16, -0.06), footL=("+", 0, -0.20, 0), handR=(-0.20, -0.70, 1.76))), (5 / 8, dict(out, spine=(4, 0, 28), root=("+", 0, -0.19, -0.08), footL=("+", 0, -0.20, 0), handR=(-0.18, -0.72, 1.72))), (6 / 8, dict(spine=("+", 3, 0, 10), root=("+", 0, -0.09, -0.04), footL=("+", 0, -0.10, 0.02), handR=(-0.28, -0.46, 1.30))), (1, {}))


def quake(guard):
    """Both hands into the ground, up with what they found, and down again with all the weight."""
    both = lambda x, y, z: dict(handR=(-x, y, z), handL=(x, y, z)); slam = dict(head=(-26, 0, 4), footL=("+", 0, -0.16, 0), haftR=(0, -0.9, -0.4), haftL=(0, -0.9, -0.4), draw=(0, 0, 1))
    return moves.keys(dict(guard, draw=(0, 0, 0)), (0, {}), (1 / 8, dict(both(0.34, -0.46, 0.76), root=(0, 0.02, -0.20), spine=(32, 0, 0), head=(-30, 0, 6))), (2 / 8, dict(both(0.42, -0.34, 1.52), root=(0, 0.05, -0.05), spine=(0, 0, -4), draw=(0, 1, 0))), (3 / 8, dict(both(0.28, -0.10, 1.94), root=(0, 0.05, 0.0), spine=(-14, 0, -2), head=(-8, 0, 6), footL=("+", 0, -0.08, 0.06), draw=(0, 1, 0))),
        (4 / 8, dict(slam, **both(0.27, -0.72, 0.64), root=(0, -0.16, -0.26), spine=(38, 0, 0))), (5 / 8, dict(slam, **both(0.29, -0.70, 0.62), root=(0, -0.17, -0.29), spine=(40, 0, 0))), (6 / 8, dict(both(0.36, -0.46, 0.98), root=(0, -0.09, -0.15), spine=(24, 0, -2), head=(-24, 0, 6), footL=("+", 0, -0.08, 0.02))), (1, {}))


def bone_spear(length=2.15):
    """Two long leg bones and a sharpened third, tied with sinew."""
    ivory = paint(0xe2d8bc, kind="bone"); b = length * 0.58; return [tube([(0, 0, -length * 0.42), (0, 0, b)], [0.0175, 0.0155], paint(0x7a5c3a, kind="leather", grain=0.9), seg=12), tube([(0, 0, b - 0.06), (0.020, 0, b + 0.05), (0.030, 0, b + 0.20), (0.004, 0, b + 0.42)], [(0.022, 0.018), (0.046, 0.016), (0.038, 0.013), (0.002, 0.002)], ivory, seg=14, side=(0, 1, 0)), [tube([(math.cos(q) * 0.024, math.sin(q) * 0.024, b - 0.10 + 0.012 * q) for q in np.linspace(0, 12.5, 40)], [0.006] * 40, leather(0x8a6a48), seg=6, n=1)], tube([(0.02, 0, b - 0.02), (0.075, 0, b + 0.02), (0.10, 0, b + 0.10)], [0.014, 0.012, 0.002], ivory, seg=10), [tube([(-0.02, 0, b - 0.10 - 0.03 * i), (-0.045, 0.012 * i, b - 0.24 - 0.03 * i)], [0.004, 0.003], paint(0x3a5a9a), seg=6) for i in range(2)]]


def stagkin(v):
    """Tall and antlered. Their wounds close while you look at them."""
    w = "abcd".index(v); coats = ((0x8a5c34, 0x5a3a20, 0xcfb48c), (0x74502f, 0x46301c, 0xc0a47c), (0xa07444, 0x6a4826, 0xdcc49c), (0x6a4c34, 0x3f2c1c, 0xb49c7a))[w]; f = folk(w, coats, leg=0.92, arm=0.96, feet="hoof", bare=belted, length=0.042, palm=0x3a2a20, tail=[(0, 0.17, 0.92, 6), (0, 0.24, 0.86, 5), (0, 0.29, 0.78, 2)]); g = f.rig
    h = head(f, {**DEER, "skin": dull(coats[0])}, (coats[0], coats[1], ((0x9c7046, 0x86623e, 0xb48a58, 0x7c5e42)[w])), 0.0180, (0, -0.050, 0.120), fuzz=0.50, nose=None); pad(h, DEER, 0x1c1412, True); glare(h, DEER, dull(coats[1], 0.7), 50); antlers(h, (4, 3, 4, 2)[w], (1.0, 0.82, 0.95, 0.7)[w]); h.add([ball((x * 5.2, 1.5, 8.6), 0.9, rune()) for x in (-1, 1)]); f.on("head", h.parts)
    mane(f, (coats[1], coats[1], coats[0]), 0.13, 0.050, 0.140, 0.120); kilt(f, hide=leather(HIDES[w])); bandolier(f, paint(TEAM), 0.060, seed=w); marks(f); f.on("foreR", bracer(g, "R", leather(HIDES[w]), (0.079, 0.060), (0.34, 0.90), paint(BRONZE, metal=True))); shoulders(f, leather(HIDES[w]), 1.02, 2, paint(BRONZE, metal=True))
    f.on("handR", held(g, "R", R.flat(bone_spear()), 1.3, 1.12)); f.trail = blade_line(g, "R", 1.0, 1.60, 1.3, 1.12); f.thrusts = True; guard = two(dict(PROWL, handR=(-0.36, -0.20, 1.14), haftR=(-0.14, 0.12, 1), head=(-10, 0, 12), elbowL=(1, 0.2, -0.6)), 0.36); return settled(f, guard, trot(guard, handR=(-0.36, -0.14, 1.08), haftR=(0.02, -0.25, 1)), moves.thrust(guard, 1.1), 1.4, 0.32, 0.17, lean=7)


def down(f, hexes, bones, cell=0.040, long=0.10, wide=0.024, where=None, seed=3):
    """Lays feathers like tiles over the bare animal."""
    P, N, _ = skin_points(f.pelt); rnd = np.random.default_rng(seed); cell = cell if kit.fine else cell * 1.35; taken, fs = set(), []
    for i in rnd.permutation(len(P)):
        p = P[i]; key = tuple((p // cell).astype(int))
        if key in taken or (where and not where(p)): continue
        taken.add(key); n = N[i]; d = np.array((0.1 * p[0], 0.25, -1.0)); d = d - n * (d @ n) + n * 0.20; fs.append((feather(p, d, n, long * rnd.uniform(0.8, 1.2) * (cell / 0.040) ** 0.5, wide * (cell / 0.040), None, 0.12), hexes[0 if rnd.random() < 0.6 else 1]))
    f.skin(bones, plumage(fs, paint(0xffffff, kind="feather", tint=True, rough=0.5), tips=hexes[-1]), sharp=6)


def beaked(f, hexes, size=0.0135, long=1.0, horn=0x201c1c, iris=0x4a2e1c, ruffle=0.5):
    """A bird's head on a walker: skull, a long straight beak with bristles at its root, small feathers combed back."""
    at = joint(f, "head") + V((0, -0.005, 0.075)); k = np.array((1, long, 1)); V_, F_, _ = sculpt(eagle_head, (-12, -20, -20), (12, 18, 14), 0.5 if kit.fine else 0.9, "ravenhead"); P = V_ * size + np.array(at); f.on("head", solid(P, F_, paint(hexes[0]))); m = paint(horn, kind="bone", rough=0.28)
    seat = lambda x, y, z: at + V((x, -12 + (y + 12) * long, z)) * size; top = [(-8, 2.6, 4.2, 4.0), (-14, 3.0, 3.6, 3.5), (-20, 2.7, 2.7, 2.8), (-26, 1.4, 1.7, 1.9), (-30, -1.2, 0.35, 0.5)]; low = [(-8, -1.4, 3.6, 2.0), (-16, -1.3, 2.7, 1.5), (-23, -1.6, 1.7, 1.1), (-28, -2.2, 0.3, 0.3)]
    f.on("head", [tube([seat(0, y, z) for y, z, *_ in row], [(a * size, b * size) for *_, a, b in row], m, seg=24, n=5, side=(1, 0, 0)) for row in (top, low)], [ball(at + V((s * 6.6, -10.9, 3.6)) * size, 1.75 * size, paint(iris, kind="wet")) for s in (-1, 1)] + [ball(at + V((s * 7.65, -11.85, 3.7)) * size, 0.82 * size, paint(0x050404, kind="wet")) for s in (-1, 1)] + [ball(at + V((s * 7.95, -12.35, 4.4)) * size, 0.22 * size, paint(0xffffff, glow=1.2)) for s in (-1, 1)]); N = normals(P, F_); rnd = np.random.default_rng(4); taken, fs = set(), []; c = 0.017 if kit.fine else 0.024
    for i in rnd.permutation(len(P)):
        p, q = P[i], V_[i]; key = tuple((p // c).astype(int))
        if key in taken or np.linalg.norm((abs(q[0]) - 7.0, q[1] + 11.4, q[2] - 3.6)) < 2.3: continue
        taken.add(key); n = N[i]; d = np.array((0, 1.0, 0.10 - 0.6 * (q[2] < -2))); d = d - n * (d @ n) + n * (0.18 + 0.25 * ruffle * (q[1] > 0)); one = (feather(p, d, n, 0.050 + 0.030 * (q[1] > 2), 0.013, None, 0.1), hexes[0 if rnd.random() < 0.6 else 1]); fs += [one] * bool(np.isfinite(one[0]).all())  # a point of the skull without a direction of its own grows no feather: it would be 21 points that are no numbers
    for _ in range(170 if kit.fine else 50): t, u = rnd.uniform(-2.0, 2.0), rnd.random(); n = np.array((math.sin(t), 0, math.cos(t))); y = -9.5 - 7.0 * u; fs.append((feather(np.array(seat(n[0] * 4.3 * (1 - 0.16 * u), y, 2.7 + n[2] * 3.9 * (1 - 0.10 * u))), (0.05 * n[0], -1, -0.10), n, 0.056, 0.0065, None, 0.03), hexes[1 if u > 0.7 else 0]))  # bristles over the nostrils
    for _ in range(90 if kit.fine else 26): x = rnd.uniform(-1, 1); z = rnd.uniform(0, 1); fs.append((feather(np.array(at + V((x * 5.5, -9.0 + 2.5 * abs(x) + 3 * z, -5.0 - 6 * z)) * size), (0.15 * x, -0.42, -1), (0.3 * x, -1, 0.1), 0.066, 0.0125, None, 0.08), hexes[int(rnd.random() < 0.5)]))  # the beard of a raven
    f.on("head", plumage(fs, paint(0xffffff, kind="feather", tint=True, rough=0.5), tips=hexes[-1])); return at


def ravenkin(v):
    """Black feathers, glass beads, and a croak that takes the strength out of steel."""
    w = "abcd".index(v); hexes = ((0x1a1c26, 0x26304a, 0x0c0c12), (0x5e5e64, 0x74747a, 0x3a3a42), (0x16161e, 0x2c2440, 0x0a0a10), (0x2a2a30, 0x44464e, 0x16161a))[w]; f = folk(w, None, BIRD, leg=0.70, arm=0.62, girth=0.88, feet="claw", tint=hide_tint(0x1c1c24, 0x24242c), palm=0x1c1a1e, horn=0x141214, curl=((20, 40, 34), None), hand_size=1.10, skirt=(0.94, 0.40)); g = f.rig; mat = paint(0xffffff, kind="feather", tint=True, rough=0.5)
    down(f, hexes, TORSO + ["neck", "armL", "armR", "foreL", "foreR", "thighL", "thighR", "shinL", "shinR"], where=lambda p: p[2] > 0.42 and not (abs(p[2] - 0.945) < 0.03 and abs(p[0]) < 0.3)); beaked(f, hexes, 0.0136, 1.25)
    for s, x in (("L", 1), ("R", -1)):  # what is left of the wings
        a, b, c = (np.array(joint(f, n + s)) for n in ("arm", "fore", "hand")); fs = []
        for i in range(15): t = i / 14 * 1.9; p = a + (b - a) * t if t < 1 else b + (c - b) * (t - 1); fs.append((feather(p + (0, 0.02, 0), (x * (0.10 + 0.10 * t), 0.55, -0.85), (x, 0.2, 0.3), 0.26 + 0.12 * math.sin(1.6 * t), 0.036, None, 0.08), hexes[i % 2]))
        f.skin([f"arm{s}", f"fore{s}"], plumage(fs, mat, tips=hexes[-1]), sharp=8)
    g.hang("fan", "pelvis", (0, 0.17, 0.92), (0, 0.50, 0.50), 50, 5, 0.1); f.by(lambda P: (lambda t: {"pelvis": 1 - t, "fan": t})(np.clip((P[:, 1] - 0.16) / 0.10, 0, 1)), plumage([(feather((0.03 * u, 0.15, 0.93 - 0.004 * abs(i)), (0.24 * u, 0.62, -0.75), (0, 0.8, 0.6), 0.52, 0.050, None, 0.05), hexes[i % 2]) for i, u in enumerate(np.linspace(-1, 1, 9))], mat, tips=hexes[-1]))
    kilt(f, hide=leather(HIDES[w]), wide=0.150, a=0.185, b=0.152); beads(f, wide=0.165, deep=0.150, drop=0.085); beads(f, (0xd8d0bc, 0x3f9fd8, 0x9a3a3a), 0.185, 0.165, 1.36, 0.12, 26); bandolier(f, paint(TEAM), 0.055, 0.95, w)
    top = lambda z: [small_skull((0, 0, z + 0.05), (0, 0, 90), 0.0095)] + [tube([(0, 0, z - 0.02), (0.02 * i, 0.03, z - 0.10), (0.035 * i, 0.04, z - 0.22)], [0.003] * 3, leather(), seg=6) for i in (-1, 1)] + [ball((0.035 * i, 0.04, z - 0.23), 0.016, rune()) for i in (-1, 1)]; f.on("handL", held(g, "L", staff(1.7, None, top), 1.3, 1.1)); spark(f, 0x6fb8ff, 1.05, grip=1.3); comet(f, 0x6fb8ff)
    guard = dict(PROWL, spine=(5, 0, -6), head=(-10, 0, 10), handR=(-0.40, -0.34, 1.20), haftR=(-0.6, -0.2, 0.7), handL=(0.44, -0.30, 1.14), haftL=(0.05, 0.03, 1), draw=(0, 0, 0)); return settled(f, guard, trot(guard, handL=(0.44, -0.26, 1.12)), conjure(guard), 1.2, 0.24, 0.12)


def centaurs(v):
    """Warhorses from the waist down, lancers from there up."""
    w = (0, 3, 2, 1)["abcd".index(v)]; H = dict(HORSE, neck=(0, -0.50, 1.18), neck2=(0, -0.54, 1.28), poll=(0, -0.55, 1.36), nose=(0, -0.72, 1.36), jaw=(0, -0.60, 1.36), saddle=tuple(np.array(HORSE["saddle"]) + (0, 0.13, 0))); g = Mounted(R.HUMAN, Steed(H)); g.lift = np.array((0, -0.55, 1.34)) - g.bones["pelvis"][1]; f = person(None, (0.97, 0.80), rig=g); f.size = 1.12; f.w = w
    coat_, mane_hex, skin_ = (((0x6a4326, 0x553420), 0x33221a, 0xb07a58), ((0x3a2a22, 0x2c2019), 0x1e1713, 0x8a5c40), ((0xa8a29a, 0x8a8478), 0xd8d2c6, 0xc99a7a), ((0x8a5a30, 0x74481f), 0xd0b080, 0xa87450))[w]; quadruped(f, paint(0xffffff, kind="skin", tint=True, rough=0.78), coat_of(coat_, 0x1c1614, (0.8, 0.3, -0.9, -0.8)[w], w), 1.0, 1.04, 1.12); horse_tail(f, hair_paint(mane_hex), 0.80); kit.fine and f.skin(["trunk", "crest0", "crest1"] + LEGS, fur(steed(f).hide, hair_paint(coat_[0]), 420000, 0.012, flow=(0, 0.6, -0.8), lift=0.22, thick=0.0008, seed=5, rough=0.05, stiff=0.1, steps=4), whole=True); blanket(f, paint(TEAM), 2.0, drop=0.40, half=0.27, band=leather(0x3a2616))
    skin = paint(skin_, kind="skin", rough=0.70, grain=0.1); f.on("pelvis", draped([(1.00, 0.165, 0.130, 0.02, 0.3), (0.93, 0.190, 0.165, 0.04, 0.6), (0.86, 0.226, 0.212, 0.06, 1.0), (0.80, 0.240, 0.236, 0.07, 1.3)], paint(TEAM), 130, 3 + w, 0.024, 8, rag=0.01)); padded(f, leather(HIDES[w]), 0.86, 5 + w, 1.03); f.skin(["pelvis", "spine"], *belt(0.985, 0.178, 0.146, leather(0x2f2119)))
    sleeves(f, skin, 1.10, skin=skin_, bare_=True); shoulders(f, paint(BRONZE, metal=True), 1.05, 3); [f.on(f"fore{s}", bracer(g, s, paint(BRONZE, metal=True), (0.068, 0.052), (0.34, 0.92), brass())) for s in "LR"]; f.skin(["chest"], sash([V((-0.18, -0.10, 1.42)), V((-0.02, -0.185, 1.24)), V((0.17, -0.14, 1.05))], 0.055, paint(TEAM), w))
    h = Head(heads.face(**(dict(age=0.55, frown=0.95, brow=1.14, nose=1.12, hook=0.4, jaw=1.06, scar=1), dict(age=0.4, jaw=1.08, frown=0.9), dict(age=1.0, cheek=1.16, frown=0.8, nose=1.18, hook=0.8, fat=-0.5, lid=0.34), dict(age=0.12, jaw=0.90, chin=0.90, nose=0.92, snub=0.5, brow=0.9, frown=0.4))[w], skin=skin_, scalp=mane_hex, iris=(0x5a4a34, 0x3a2a1a, 0x6d7f86, 0x5f7f94)[w], blush=0.9, grime=0.35, **(dict(stubble=0.6, stubble_hex=mane_hex) if w < 3 else dict(freckles=0.4))), head_at(f)); h.brows(mane_hex if w < 3 else 0x7a5a34, (1.0, 1.0, 1.1, 0.8)[w]); h.lashes()
    if w < 3: h.beard(mane_hex, (2.4, 1.6, 4.0)[w])
    f.on("head", h.parts, h.add(circlet(paint(BRONZE, metal=True)))); tresses(f, h, mane_hex, 0.34, w); f.on("foreR", wraps(g, "foreR", (0.074, 0.070), (0.10, 0.24), rune(), 2, 0.004))
    f.on("handR", held(g, "R", R.flat([spear(2.15, steel(), paint(0x6a4a2c, kind="leather", grain=0.9), 0.30, 0.040, 0.46), plate([(0.016, 0.95), (0.20, 0.92), (0.36, 0.85), (0.25, 0.80), (0.34, 0.71), (0.18, 0.71), (0.016, 0.67)], 0.006, paint(TEAM), 0.002)]), 1.3)); f.trail = blade_line(g, "R", 1.02, 1.46, 1.3); f.thrusts = True
    guard = dict(handR=(-0.40, -0.16, 1.10), haftR=(-0.11, 0.32, 0.94), handL=(0.34, -0.28, 1.12), haftL=(0.3, -0.6, 0.7), spine=(2, 0, 0)); f.moves, f.guard = ride(guard, blow="lance", stride=0.46); f.moves["attack"] = moves.amend(f.moves["attack"], {1: dict(spine=(-6, 0, -14), handR=(-0.40, 0.02, 1.14), haftR=(-0.12, -0.10, 1)), 2: dict(spine=(-12, 0, -22), head=(2, 0, 18)), 3: dict(spine=(6, 0, -20), head=(-6, 0, 16)), 4: dict(spine=(26, 0, 16), head=(-18, 0, -12)), 5: dict(spine=(29, 0, 20), head=(-20, 0, -14))}); fall = f.moves["die"]
    def die(t): c = dict(fall(t)); s = min(1.0, t * 1.8); return {**c, "seat": (1, 0, 0), "hips": (0, 0, 0), "root": (0, 0, 0), "spine": (14 * s, -16 * s, -10 * s), "head": (10 * s, 8 * s, 20 * s), "handR": (-0.56 + 0.66 * s, -0.16 - 0.34 * s, 1.16), "haftR": (-0.11 + 0.13 * s, 0.32 - 0.87 * s, 0.94 - 0.14 * s), "handL": (0.52, -0.12, 1.30 + 0.1 * s)}
    f.moves["die"] = die; return f


def earthcallers(v):
    """Mole-handed giants who ask the ground to stand up and fall over there."""
    w = "abcd".index(v); J = dict(R.BEAST, shoulder=(0.34, 0.0, 1.36), elbow=(0.55, 0.05, 1.08), wrist=(0.70, -0.08, 0.86), hip=(0.15, 0.05, 0.80), knee=(0.22, -0.10, 0.52), hock=(0.24, 0.15, 0.28), ankle=(0.25, 0.05, 0.075), toe=(0.265, -0.11, 0.03)); coats = ((0x3f3a42, 0x2a262c, 0x5e5660), (0x4c4038, 0x322a26, 0x6e6052), (0x35353c, 0x222228, 0x56565e), (0x5a5250, 0x3c3634, 0x7a706a))[w]
    f = folk(w, coats, J, 1.36, 1.16, 1.10, 1.30, bare=lambda p: ((np.abs(p[:, 2] - 0.90) < 0.06) & (np.abs(p[:, 0]) < 0.42)).astype(float), length=0.040, palm=0x8a6458, horn=0xc4b490, hands=(1.3, 1.3), curl=((26, 30, 24), (26, 30, 24)), hand_size=2.05, build_=(1.55, 1.6, 0), tail=[(0, 0.24, 0.84, 7), (0, 0.32, 0.76, 5), (0, 0.38, 0.66, 2)]); f.size = 1.06; g = f.rig
    h = head(f, MOLE, coats, 0.0200, (0, -0.045, 0.085), fuzz=0.45, nose=0xd08a80, whiskers=8); f.on("head", h.parts); mane(f, (coats[1], coats[0]), 0.10, 0.075, 0.200, 0.160, 0.0); kilt(f, hide=leather(HIDES[w]), wide=0.22, low=(0.36, 0.38), z=0.90, a=0.275, b=0.240, front=-0.235, rear=0.300); beads(f, (0x8a7a64, 0x6a5c4c, 0x3f9fd8), 0.235, 0.215, 1.38, 0.13, 22); bandolier(f, paint(TEAM), 0.085, 1.36, w); marks(f, "L", "arm", 2)
    spark(f, 0x5cc8ff, 1.3); at = joint(f, "handR") + V(g.haft["R"][1]) * 0.20; f.on("arrow", [engines.rock(at + V((math.cos(q), math.sin(q), 0.5 * math.sin(2 * q))) * 0.17, 0.045 + 0.02 * (i % 3), i) for i, q in enumerate(np.linspace(0, 6.283, 7, endpoint=False))])
    rnd = np.random.default_rng(3); teeth = [(0.0, -0.98, 0.52), (-0.20, -0.90, 0.36), (0.21, -0.92, 0.40), (-0.12, -1.18, 0.40), (0.14, -1.20, 0.33), (-0.34, -1.06, 0.24), (0.36, -1.10, 0.22), (0.03, -0.78, 0.24)]; hue = [paint(c, kind="stone") for c in (0x7c766c, 0x665f56, 0x8c857a)]
    loosed(f, [[tube([(x, y, -0.08), (x * 1.12, y - 0.05, z * 0.55), (x * 1.3 + rnd.uniform(-0.03, 0.03), y - 0.13, z)], [(0.30 * z + 0.03, 0.22 * z + 0.03), (0.21 * z + 0.02, 0.15 * z + 0.02), (0.012, 0.010)], hue[i % 3], seg=6, n=2) for i, (x, y, z) in enumerate(teeth)], [rock((0.50 * math.cos(q) * u, -1.0 + 0.42 * math.sin(q) * u, 0.02 + 0.30 * (i % 3) * u), 0.030 + 0.016 * (i % 2), i) for i, (q, u) in enumerate(zip(np.linspace(0, 6.283, 13), rnd.uniform(0.75, 1.1, 13)))], [tube([(0.10 * i, -0.50, 0.012), (0.13 * i + 0.03, -0.68, 0.012), (0.17 * i - 0.02, -0.86, 0.012), (0.24 * i, -1.10, 0.012)], [0.004, 0.012, 0.012, 0.003], rune(), seg=6) for i in (-2, -1, 0, 1, 2)]], True)
    guard = dict(PROWL, root=(0, 0, -0.05), spine=(14, 0, -5), head=(-18, 0, 10), handR=(-0.40, -0.36, 1.02), haftR=(-0.5, -0.3, 0.6), handL=(0.40, -0.36, 1.04), haftL=(0.5, -0.3, 0.6), draw=(0, 0, 0)); return settled(f, guard, trot(guard, handR=(-0.40, -0.26, 0.98), handL=(0.40, -0.26, 0.98)), quake(guard), 1.7, 0.22, 0.10, 1.8, thick=0.24, heavy=0.8)


def knife(length=0.42, glow=True):
    m = paint(0x9aa4ae, metal=True); L = length; line = [(0.012, 0.06), (0.036, 0.30 * L), (0.030, 0.70 * L), (-0.024, 1.08 * L)]; back = [(-0.014, 0.75 * L), (0.0, 0.4 * L), (-0.012, 0.06)]; return [plate([(x, z) for x, z in clay.curve(line, 4)] + [(x, z) for x, z in clay.curve(back, 4)], 0.012, m, 0.005), tube([(0, 0, 0.07), (0, 0, -0.075)], [(0.015, 0.012)] * 2, leather(0x2a2220), seg=12), ball((0, 0, -0.085), 0.017, rune() if glow else brass()), tube([(-0.04, 0, 0.06), (0.045, 0, 0.055)], [0.009, 0.008], paint(BRONZE, metal=True), seg=10)]


def catkin(v):
    """Two daggers and yellow eyes. The grass did not move."""
    w = "abcd".index(v); coats = ((0xc68a44, 0x7a4418, 0xf0e2c4), (0xd8bc8c, 0x8a6238, 0xf6eeda), (0x8c7860, 0x3e3026, 0xddd0b8), (0x5c5a60, 0x2c2a30, 0xa8a49c))[w]; tail_ = [(0, 0.17, 0.90, 4.5), (0.04, 0.34, 0.72, 4), (0.10, 0.50, 0.56, 3.8), (0.17, 0.64, 0.58, 3.6), (0.20, 0.72, 0.72, 2.5)]
    f = folk(w, coats, girth=0.86, leg=0.86, arm=0.80, tail=tail_, brush=0.15, length=0.036, bare=belted, hands=(1.25, 1.25)); g = f.rig; stripe = lambda p, n: (lambda s: [1 - s, s, np.clip((-1.2 - p[:, 2]) * 0.8, 0, 1) * np.clip((-5.0 - p[:, 1]) * 0.6, 0, 1)])(np.clip(np.sin(np.abs(p[:, 0]) * 1.3 + p[:, 2] * 1.1 + p[:, 1] * 0.5) * 3 - 0.4, 0, 1) * (p[:, 2] > -3))
    h = head(f, {**CAT, "skin": dull(coats[0], 0.9), "pale": coats[2]}, coats, 0.0176, fuzz=0.62, nose=None, whiskers=10, pick=stripe, count=1.9); pad(h, CAT, 0x8a5650); lid = paint(dull(coats[1], 0.7), kind="skin"); h.add([[ball((x * 4.05, -7.62, 2.0), (0.30, 0.36, 1.15), paint(0x080604, kind="wet")), tube([(x * 2.0, -7.75, 1.25), (x * 3.3, -7.95, 3.05), (x * 4.9, -7.0, 3.30), (x * 5.6, -5.9, 2.7)], [(0.12, 0.10), (0.42, 0.30), (0.42, 0.30), (0.12, 0.10)], lid, seg=10, n=6)] for x in (-1, 1)]); f.on("head", h.parts, h.add(tube([(9.6 + 0.9 * math.cos(q), 0.8, 9.0 + 1.0 * math.sin(q)) for q in np.linspace(0, 6.28, 14)], [0.2] * 14, brass(), seg=6, n=1)))
    kilt(f, hide=leather(0x2f2622), wide=0.120, low=(0.52, 0.52), a=0.176, b=0.146, front=-0.130, rear=0.205); coat_ = leather((0x5a3e28, 0x4e4030, 0x463428, 0x2a282e)[w]); f.skin(TORSO, draped([(0.96, 0.172, 0.140, 0.02, 0.2), (1.06, 0.176, 0.146, 0.02, 0.5), (1.18, 0.206, 0.168, 0.01, 0.5), (1.30, 0.228, 0.180, 0.01, 0.4), (1.38, 0.205, 0.150, 0.012, 0.3)], coat_, 160, 4 + w, 0.03, 7, 0.012)); scarf(f, paint(TEAM), (0.156, 0.140), 1.45, w, 1.25, 0.24)
    [f.on(f"fore{s}", wraps(g, f"fore{s}", (0.074, 0.058), (0.35, 0.92), leather(0x2a2220), 7, 0.017)) for s in "LR"]; [f.on(f"hand{s}", held(g, s, knife(), 1.25, 1.12, 90)) for s in "LR"]; f.trail = blade_line(g, "R", 0.12, 0.44, 1.25, 1.12); marks(f, "L", "arm", 2)
    guard = dict(PROWL, root=(0, 0, -0.10), spine=(16, 0, -12), head=(-26, 0, 14), handR=(-0.44, -0.34, 1.14), haftR=(-0.85, -0.5, 0.25), handL=(0.40, -0.36, 1.22), haftL=(0.4, -0.7, 0.6)); return settled(f, guard, trot(guard, spine=(20, 0, 0)), moves.dance(guard, 0.95), 1.2, 0.36, 0.17, lean=15)


def bristles(f, hex, h, length=0.13):
    """A stiff crest from the brow down the back."""
    P, N, _ = skin_points(f.pelt); c = [V(h.at) + V((0, y, z)) * h.size for y, z in ((-3, 8.8), (1, 9.6), (5, 8.6), (8, 5.6))]; k = 90 if kit.fine else 34; thin = 0.0022 if kit.fine else 0.0055; f.on("head", locks([(p, (0, 0.35, 1)) for p in c], hair_paint(hex), length, 0.016, 0.2, 3, 0.12, k, thin, 0.5)); back = [P[np.argmax(P[:, 1] - 9 * np.abs(P[:, 2] - z) - 6 * np.abs(P[:, 0]))] for z in np.linspace(1.46, 1.02, 10)]; f.skin(["neck", "chest", "spine"], locks([(p, (0, 1, 0.35)) for p in back], hair_paint(hex), length * 1.1, 0.020, 0.35, 5, 0.12, k, thin, 0.5), whole=True)


def shod_club(length=1.05):
    wood = paint(0x5a4028, kind="leather", grain=0.9); iron_ = paint(0x6f747c, metal=True); L = length; return [tube([(0, 0, -0.30), (0, 0, 0.10), (0.01, 0, L * 0.45), (0, 0, L * 0.72)], [0.022, 0.024, 0.044, 0.066], wood, seg=16), [tube([(0, 0, L * a), (0, 0, L * a + 0.05)], [r, r + 0.004], iron_, seg=18) for a, r in ((0.40, 0.050), (0.52, 0.060), (0.66, 0.071))], [spike((math.cos(q) * r, math.sin(q) * r, L * a), (math.cos(q), math.sin(q), 0.15), 0.050, 0.014, iron_) for a, r in ((0.47, 0.050), (0.59, 0.060)) for q in np.linspace(0, 6.283, 6, endpoint=False)], tube([(0, 0, -0.02), (0, 0, 0.02)], [0.028, 0.028], leather(0x2a1f18), seg=12)]


def hogkin(v):
    """Bristled backs, tusks and iron-shod clubs. They go through things."""
    w = "abcd".index(v); coats = ((0x7a4422, 0x3c2010, 0xa87848), (0x56321c, 0x2a180e, 0x8a6040), (0x38363a, 0x1a181a, 0x6e6862), (0x5c5652, 0x2a2626, 0x928a80))[w]; J = dict(R.BEAST, shoulder=(0.31, 0.0, 1.35), elbow=(0.51, 0.06, 1.08), wrist=(0.65, -0.07, 0.86), hip=(0.14, 0.05, 0.80), knee=(0.20, -0.11, 0.52), hock=(0.22, 0.15, 0.27)); f = folk(w, coats, J, 1.28, 1.16, 1.06, 1.18, feet="hoof", bare=lambda p: ((np.abs(p[:, 2] - 0.90) < 0.06) & (np.abs(p[:, 0]) < 0.40)).astype(float), length=0.046, count=1.5, palm=0x6a4a3c, hands=(1.7, 1.3), hand_size=1.30, build_=(1.45, 1.5, 0), tail=[(0, 0.23, 0.88, 3), (0.03, 0.31, 0.90, 2), (-0.01, 0.35, 0.84, 1.5), (0.02, 0.38, 0.78, 1)], brush=-0.3); g = f.rig
    h = head(f, HOG, coats, 0.0178, (0, -0.050, 0.095), fuzz=0.55, nose=None, count=0.6); pink = paint(0x6a4a40, kind="skin", rough=0.45); h.add(tube([(0, -18.6, -4.0), (0, -20.4, -3.9), (0, -20.9, -3.9)], [(2.9, 2.5), (3.3, 2.8), (3.1, 2.6)], pink, seg=26, n=2, round_ends=False), ball((0, -20.95, -3.9), (3.1, 0.40, 2.6), pink), [ball((x * 1.30, -21.25, -3.9), (0.66, 0.24, 0.95), paint(0x1a0c0a)) for x in (-1, 1)]); glare(h, HOG, dull(coats[1], 0.8)); ivory = paint(0xe6dac0, kind="bone"); t = (1.0, 1.25, 0.8, 1.1)[w]; [h.add(tube([(x * 3.3, -13.6, -6.0), (x * 5.2, -15.0, -5.0), (x * 5.4, -15.8, -5.0 + 4.6 * t)], [0.85, 0.72, 0.08], ivory, seg=12, n=5)) for x in (-1, 1)]; f.on("head", h.parts); bristles(f, 0xb09468, h)
    mane(f, (0xa08860, coats[1]), 0.085, 0.065, 0.185, 0.150); kilt(f, hide=leather(HIDES[w]), wide=0.20, low=(0.38, 0.40), z=0.90, a=0.258, b=0.224, front=-0.215, rear=0.285); bandolier(f, paint(TEAM), 0.075, 1.26, w); iron_ = paint(0x767b84, metal=True); cap_, low = pauldron(g, "R", iron_, 1.32, 2, paint(BRONZE, metal=True)); f.by(lambda P: {"chest": 0.4 + 0 * P[:, 0], "armR": 0.6 + 0 * P[:, 0]}, cap_); f.on("armR", low); [f.on(f"fore{s}", bracer(g, s, leather(HIDES[w]), (0.100, 0.072), (0.34, 0.92), iron_)) for s in "LR"]; marks(f, "L", "arm", 2)
    f.on("handR", held(g, "R", R.flat(shod_club()), 1.7, 1.30)); f.trail = blade_line(g, "R", 0.45, 0.86, 1.7, 1.30); guard = dict(PROWL, root=(0, 0, -0.05), spine=(10, 0, -6), head=(-16, 0, 12), handR=(-0.54, -0.24, 1.18), haftR=(-0.55, 0.15, 1), handL=(0.42, -0.28, 1.00)); return settled(f, guard, trot(guard, handR=(-0.52, -0.18, 1.08)), moves.cleave(guard, 1.05), 1.8, 0.24, 0.11, 1.7, thick=0.21, heavy=0.85)


def sling_(f, cord=0x8a6a48, stone=0x8a8880, long=0.34, grip=1.2, size=1.0):
    """A sling in the right hand, hanging down (haftR points down); the stone is on the bone "arrow"."""
    g = f.rig; g.bones["arrow"] = ("handR", g.bones["handR"][1], g.bones["handR"][2]); hide = leather(cord); _, a, b = (np.array(p) if k else p for k, p in enumerate(blade_line(g, "R", 0, long * size, grip, size))); m = (a + b) / 2
    g.hang("cord", "handR", a, m, 420, 17, 0.45); g.hang("pouch", "cord", m, b, 300, 13, 0.45); far = lambda P: np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)) * 3 - 1, 0, 1); near_ = lambda P: np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)) * 8, 0, 1)
    f.by(lambda P: {"handR": 1 - near_(P), "cord": near_(P) * (1 - far(P)), "pouch": near_(P) * far(P)}, held(g, "R", [tube([(x * 0.006, 0, 0), (x * 0.022, 0, long * 0.6), (x * 0.040, 0, long)], [0.0055] * 3, hide, seg=8) for x in (-1, 1)] + [tube([(-0.045, 0, long - 0.004), (-0.02, 0, long + 0.032), (0.02, 0, long + 0.032), (0.045, 0, long - 0.004)], [(0.024, 0.005)] * 4, hide, seg=12, side=(0, 1, 0))], grip, size)); f.on("arrow", held(g, "R", [ball((0, 0, long + 0.004), 0.030, paint(stone, kind="stone") if stone != TEAM else rune())], grip, size))


def harekin(v):
    """Slings, long ears and longer legs."""
    w = "abcd".index(v); coats = ((0xa88a62, 0x6e5638, 0xe8dcc4), (0x8a8278, 0x5a544c, 0xd8d2c6), (0xc0a078, 0x86683e, 0xf0e6d0), (0x74604a, 0x4a3c2c, 0xc4b498))[w]; J = dict(R.BEAST, hip=(0.12, 0.05, 0.92), knee=(0.19, -0.20, 0.62), hock=(0.20, 0.21, 0.30), ankle=(0.21, 0.08, 0.075), toe=(0.225, -0.16, 0.03)); f = folk(w, coats, J, 0.82, 1.0, 0.94, 0.72, bare=belted, length=0.040, palm=0x4e3c30, horn=0x2c221c, tail=[(0, 0.15, 0.92, 7), (0, 0.22, 0.94, 7), (0, 0.26, 0.98, 5)], brush=0.6, build_=(1.05, 1.1, 0)); f.size = 0.88; g = f.rig
    h = head(f, {**HARE, "skin": dull(coats[0], 0.8)}, coats, 0.0168, (0, -0.040, 0.105), fuzz=0.72, nose=None, whiskers=8); pad(h, HARE, 0x7a5048); f.on("head", h.parts); h.add([box((0.70, 0.5, 1.5), (x * 0.37, -13.5, -5.2), paint(0xf0e8d4, kind="bone"), 0.2) for x in (-1, 1)]); f.on("head", h.parts[-2:]); f.skin(TORSO, draped([(0.95, 0.165, 0.138, 0.02, 0.3), (1.06, 0.170, 0.142, 0.02, 0.6), (1.18, 0.196, 0.160, 0.01, 0.6), (1.30, 0.214, 0.170, 0.01, 0.4), (1.38, 0.190, 0.140, 0.012, 0.3)], leather(HIDES[w]), 160, 4 + w, 0.03, 7, 0.012)); kilt(f, hide=leather(0x3a2a20), wide=0.130, low=(0.56, 0.58), a=0.172, b=0.144, front=-0.128, rear=0.200)
    scarf(f, paint(TEAM), (0.156, 0.140), 1.45, w, 1.25, 0.24); f.on("pelvis", pouch((0.150, -0.09, 0.92), leather(0x5a4028), 1.3)); marks(f, "L", "fore", 2); sling_(f, grip=1.3, size=1.12)
    guard = dict(PROWL, root=(0, 0, -0.08), spine=(8, 0, -6), head=(-16, 0, 12), handR=(-0.46, -0.24, 1.24), haftR=(-0.05, -0.22, -1), handL=(0.36, -0.34, 1.18)); return settled(f, guard, trot(guard, handR=(-0.44, -0.22, 1.18)), moves.sling(guard), 1.2, 0.40, 0.22, lean=12, bounce=0.05)


def den(a, b, c, **k): return {**card(a, b, c), "team": 0x2f8a48, "lens": 150, "look": (0.0, -0.1, 1.50), "from": (0.0, -8.0, 1.60), **k}
stagkin.card = den(dict(head=(-4, 0, -10), handR=(-0.50, -0.24, 0.92), haftR=(-0.36, -0.10, 1), two=(0, 0, 0)), dict(handR=(-0.42, -0.16, 0.90), haftR=(-0.20, 0.12, 1), two=(0, 0, 0)), dict(handR=(-0.50, -0.10, 1.06), haftR=(-0.06, 0.14, 1), two=(0, 0, 0)), lens=118, look=(0.0, -0.1, 1.62)); ravenkin.card = den(dict(handL=(0.40, -0.30, 1.14), haftL=(-0.24, 0, 1), handR=(-0.24, -0.46, 1.22), draw=(0, 1, 0), head=(-10, 0, 14)), {}, dict(head=(-8, 0, 22))); catkin.card = den(dict(handR=(-0.36, -0.40, 1.22), haftR=(-0.6, -0.2, 0.8), handL=(0.30, -0.38, 1.16), haftL=(0.7, -0.1, 0.7)), {}, {}); hogkin.card = den(dict(handR=(-0.44, -0.32, 1.02), haftR=(-0.75, -0.35, 1)), {}, {}, lens=140); harekin.card = den(dict(handR=(-0.44, -0.30, 1.36)), {}, {}, lens=128, look=(0.0, -0.1, 1.58)); earthcallers.card = den(dict(handR=(-0.40, -0.44, 1.20), handL=(0.40, -0.44, 1.10), draw=(0, 1, 0)), dict(handL=(0.34, -0.30, 1.34)), dict(handR=(-0.20, -0.40, 1.16)), lens=122, look=(0.0, -0.1, 1.40))
centaurs.card = {**den({}, {}, {}, lens=84), "look": (0.02, 0, 1.66), "who": [("a", dict(handR=(-0.44, -0.24, 1.14), haftR=(-0.36, 0.02, 1), head=(-1, 0, -24)), 42, (-0.32, -0.30, 0)), ("c", dict(haftR=(-0.25, 0.1, 1)), 18, (-0.86, 0.95, 0)), ("b", dict(haftR=(-0.05, 0.2, 1), head=(0, 0, -14)), 40, (0.36, 1.05, 0))]}
UNITS = (stagkin, ravenkin, centaurs, earthcallers, catkin, hogkin, harekin)
