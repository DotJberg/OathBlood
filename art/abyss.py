"""The people of the sea, the second eight: drowners, crab knights, urchins, lantern women, rays, an old turtle, eels and a young kraken."""
from tides import *
from fishes import *
from chitin import face_at, chitin, clump, eye_shell, bristle
from mounts import hunt
from bugs import crawl as scuttle
from rig import Bird, Steed, Crawler, Biped, Body
import clay, engines

def weeds(f, mats, count=60, length=(0.30, 0.55), wide=0.013, seed=0, open_=0.9, stiff=22):
    """Weed or hair on the last sculpted head: it starts on the crown, lies along the skull and hangs from there. `open_`: how much of the face stays free, as an angle to each side."""
    h, g, rnd = f.head_, f.rig, random.Random(seed); m = h.size; sk = h.f["skull"]; c = V(h.at) + V((0, 1.5, 2.4)) * m; g.hang("weeds", "head", tuple(c + V((0, 0.08, 0))), tuple(c + V((0, 0.15, -0.42))), stiff, 3.4, 0.25); on = lambda q, e, k: c + V((math.sin(q) * math.cos(e) * sk[0] * 1.12, -math.cos(q) * math.cos(e) * sk[1], math.sin(e) * sk[2])) * m * k
    for i in range(count):
        q = rnd.uniform(open_, 6.283 - open_); e = rnd.uniform(0.75, 1.45); k = 1.03 + 0.05 * rnd.random(); l = rnd.uniform(*length) * (0.75 + 0.25 * min(1, abs(math.sin(q / 2)) * 1.1)); u = V((math.sin(q), -math.cos(q), 0)); low = on(q, 0.05, k + 0.05); w = wide * rnd.uniform(0.7, 1.3); wave = rnd.uniform(0, 6)
        p = [on(q, e, 0.97), on(q, e * 0.72, k + 0.03), on(q, e * 0.36, k + 0.06), low, *(low + u * (0.018 * t + 0.010 * math.sin(6 * t + wave)) + V((-u.y, u.x, 0)) * 0.018 * math.sin(5 * t + wave) - V((0, 0, l * t)) for t in (0.3, 0.55, 0.8, 1.0))]; f.by(lambda P, z=low.z: (lambda t: {"head": 1 - t, "weeds": t})(np.clip((z - 0.02 - P[:, 2]) / 0.18, 0, 1)), tube(p, [(0.003, w * 0.5), (0.004, w), (0.004, w), (0.004, w * 1.05), (0.004, w), (0.004, w * 0.9), (0.003, w * 0.6), (0.001, w * 0.15)], mats[i % len(mats)], seg=7, n=4, side=(u.y, -u.x, 0)))


def grab(guard):
    """Both hands shoot out, close, and pull what they have found down to the chest."""
    far = lambda x, z, y=-0.74: dict(handR=(-x, y, z), handL=(x, y - 0.02, z + 0.05), haftR=(-0.2, -0.5, 0.9), haftL=(0.2, -0.5, 0.9), elbowR=(-1, 0.2, -0.3), elbowL=(1, 0.2, -0.3))
    return moves.keys(guard, (0, {}), (1 / 8, dict(root=("+", 0, 0.08, -0.10), spine=("+", 6, 0, 0), handR=(-0.46, -0.10, 1.10), handL=(0.46, -0.12, 1.14), head=("+", -8, 0, 0))), (2 / 8, dict(root=("+", 0, 0.12, -0.14), spine=("+", -14, 0, 0), handR=(-0.52, 0.02, 1.44), handL=(0.52, 0.0, 1.48), haftR=(-0.4, 0.1, 1), haftL=(0.4, 0.1, 1), head=("+", 8, 0, 0))), (3 / 8, dict(root=("+", 0, -0.10, -0.04), spine=("+", -4, 0, 0), footL=("+", 0, -0.20, 0.10), stepL=("+", -14, 0, 0), **{**far(0.36, 1.66, -0.50), "handR": (-0.70, -0.24, 1.90)})),
        (4 / 8, dict(root=("+", 0, -0.42, -0.10), spine=("+", -8, 0, 14), head=("+", 4, 0, -10), footL=("+", 0, -0.34, 0), footR=("+", 0, -0.02, 0.05), stepR=("+", 24, 0, 0), **{**far(0.20, 1.70, -0.84), "handR": (-0.22, -0.90, 1.92), "handL": (0.62, -0.46, 1.60)})), (5 / 8, dict(root=("+", 0, -0.42, -0.14), spine=("+", -2, 0, 24), head=("+", 0, 0, -16), footL=("+", 0, -0.34, 0), footR=("+", 0, -0.02, 0.05), stepR=("+", 26, 0, 0), **{**far(0.09, 1.60, -0.80), "handR": (0.26, -0.80, 1.52), "handL": (0.60, -0.30, 1.40)})), (6 / 8, dict(root=("+", 0, -0.10, -0.14), spine=("+", -2, 0, 6), footL=("+", 0, -0.22, 0), **far(0.14, 1.26, -0.42))), (7 / 8, dict(root=("+", 0, -0.02, -0.06), footL=("+", 0, -0.06, 0.03))), (1, {}))


def claw(f, guard):
    """The blow of `grab` leaves a streak where the right claw has been."""
    a, b = (np.array(q) for q in f.rig.bones["handR"][1:]); f.trail = "handR", tuple(b + (b - a) * 0.3), tuple(b + (b - a) * 1.6); return grab(guard)


def drowners(v):
    """They rise with weed in their hair and pull. What you lose, they breathe."""
    k = "abcd".index(v); lean_ = (ANGLER, {**EEL, "throat": ANGLER["throat"], "neck": (6.6, 8.2, 10.0), "teeth": 2.2, "eye": (3.7, -8.0, 3.2, 1.4)}, {**ANGLER, "warts": 1.0, "wide": 1.10, "jaw": (1.6, 0.8, 3.4), "eye": (4.6, -5.4, 4.0, 1.6)}, ANGLER)[k]; f = fish(v, lean_, 0.86, 0.0176, k=(k + 2), fins=0.8, crest=0.0, leg=0.86, arm=0.80, build_=(1.06, 1.1, 0), curl=((20, 34, 28), (20, 34, 28)), hand_size=1.28, back=True); w, g = f.w, f.rig; f.size = 1.0; girdle(f, w, a=0.176, b=0.150, low=(0.48, 0.52), kelp=0.42); mats = [weed(h) for h in (0x4a6a34, 0x6a7a3a, 0x33502e)]
    weeds(f, mats, 70, (0.22, 0.52), 0.013, 3 + w, (0.95, 1.2, 0.8, 1.0)[w])
    bandolier(f, paint(TEAM), 0.050, 0.88, w); [f.on(f"fore{s}", [tube([joint(f, f"fore{s}").lerp(joint(f, f"hand{s}"), t) + V((0.062 * math.cos(9 * t + a), 0.062 * math.sin(9 * t + a), 0)) for t in np.linspace(0.1, 0.9, 12)], [(0.004, 0.012)] * 12, mats[i], seg=6, n=2) for i, a in enumerate((0, 2.6))]) for s in "LR"]
    guard = dict(WET, root=(0, 0, -0.10), spine=(20, 0, -8), head=(-26, 0, 12), handR=(-0.36, -0.46, 1.20), haftR=(-0.2, -0.8, 0.5), handL=(0.34, -0.50, 1.28), haftL=(0.2, -0.8, 0.5)); settled(f, guard, trot(guard, handR=(-0.32, -0.44, 1.18), handL=(0.32, -0.40, 1.16), spine=(22, 0, 0)), claw(f, guard), 1.8, 0.27, 0.13, 1.8, lean=16); f.moves["die"] = moves.die(guard, thick=0.17, head=(-14, 0, 40), way=0); return f


CRABLEGS = lambda z: [((0.20, -0.02, z - 0.04), (0.50, -0.16, z + 0.10), (0.62, -0.30, 0.012)), ((0.21, 0.08, z - 0.04), (0.56, 0.08, z + 0.12), (0.72, 0.06, 0.012)), ((0.18, 0.18, z - 0.04), (0.50, 0.32, z + 0.10), (0.62, 0.46, 0.012))]


PALM = dict(add=(((0, -20, 1), (10.5, 20, 15.5)), ((0, -31, 9), (8.5, 10, 9)), ((0, -4, 0), (6.5, 7, 7)), ((3.5, -22, 6), (8, 12, 9))), limbs=(([(0, -30, -8), (0, -46, -13), (0, -58, -11), (0, -66, -4)], (8.5, 6.4, 4.2, 0.6)), ([(0, -44, -6), (0, -46, -3)], (3.4, 1.6)), ([(0, -52, -7), (0, -53, -3.6)], (2.8, 1.2)), ([(0, -12, 15), (0, -11, 19.5)], (2.6, 0.5)), ([(3, -22, 16), (3.4, -21.4, 20.5)], (2.6, 0.5)), ([(0, -31, 17.4), (0, -31, 21)], (2.4, 0.5))), k=3.0, lines=(([(11, -8, -6), (11, -26, -8), (8, -44, -12)], 0.8, 0.9), ([(6.5, -33, 2), (8, -31, 12)], 0.7, 1.4)), pale=(((0, -58, -8), (9, 17, 9)),), dark=(((0, -20, 17), (12, 20, 7)),))
THUMB = dict(limbs=(([(0, -30, 10), (0, -42, 19), (0, -57, 18), (0, -68, 6), (0, -69, -1)], (7.0, 6.6, 5.0, 2.6, 0.5)), ([(0, -47, 13), (0, -48, 8.6)], (3.4, 1.4)), ([(0, -55, 12), (0, -56, 7.6)], (3.0, 1.0))), k=2.5, lines=(([(6.4, -36, 15), (5.4, -52, 19), (3, -63, 14)], 0.7, 0.8),), pale=(((0, -62, 10), (9, 15, 13)),), dark=(((0, -34, 16), (9, 8, 8)),))


def pincer(at, d, size, hexes, up=(0, 0, 1), seed=0):
    """A crab's claw: a swollen, knobbed palm with one finger, and the other finger hinged on it."""
    d = V(d).normalized(); u = (V(up) - d * V(up).dot(d)).normalized(); x = (-d).cross(u); M = Matrix.Translation(V(at)) @ Matrix((x, -d, u)).transposed().to_4x4(); out = [clump(q, (0, 0, 0), 0.0145 * size, hexes, h, 0.34, seed=seed) for q, h in ((PALM, 1.0), (THUMB, 0.8))]
    for o in out: o.data.transform(M)
    return out


def crab_legs(f, legs, t, hexes):
    """Legs of a crab: flat, long parts with a keel, and a dark pointed toe to stand on."""
    a, b, c = (chitin(h, 0.52) for h in hexes)
    for s, x in (("L", 1), ("R", -1)):
        for i, (h, k, e) in enumerate(legs):
            h, k, e = (V((p[0] * x, p[1], p[2])) for p in (h, k, e)); out = (k - (h + e) / 2).normalized(); way = (e - h).normalized().cross(out); at = lambda q, r=0.0: h.lerp(k, q) + out * t * r; lo = lambda q, r=0.0: k.lerp(e, q) + out * t * r
            up = tube([at(-0.10), at(0.10, 0.1), at(0.45, 0.25), at(0.85, 0.15), at(1.0, 0.05)], [(t * 0.62, t * 0.8), (t * 0.70, t * 1.15), (t * 0.66, t * 1.30), (t * 0.62, t * 1.05), (t * 0.55, t * 0.80)], b, seg=18, n=5, side=tuple(way)); f.on(f"up{i}{s}", up, tube([at(q, 1.2 + 0.1 * math.sin(q * 40)) for q in np.linspace(0.12, 0.9, 12)], [t * 0.16] * 12, c, seg=8, n=1))
            low = tube([lo(-0.03, 0.05), lo(0.08, 0.20), lo(0.30, 0.25), lo(0.56, 0.05)], [(t * 0.52, t * 0.74), (t * 0.60, t * 0.95), (t * 0.54, t * 0.84), (t * 0.42, t * 0.60)], b, seg=18, n=5, side=tuple(way)); f.on(f"lo{i}{s}", low, tube([lo(0.54, 0.05), lo(0.66, 0.55), lo(0.84, 0.70), lo(1.0)], [(t * 0.36, t * 0.50), (t * 0.36, t * 0.46), (t * 0.24, t * 0.28), t * 0.05], c, seg=14, n=5, side=tuple(way))); bristle(f, f"lo{i}{s}", low, 0x3a2a20, t * 0.6, 240, seed=i)


class Crab(Crawler):
    """A crawler with long legs: `claws` 1 bends them in over the belly, one more than the other, as a dead crab's are."""
    def solve(self, c):
        out = super().solve({**c, "claws": (0, 0, 0)}); u = min(1.0, max(0.0, c.get("claws", (0, 0, 0))[0]))
        if u == 0: return out
        B, (T, p) = self.bones, out["trunk"]; home = B["trunk"][1]; at = lambda q: p + T @ (q - home); c = {**R.STAND, **c}
        for s in "LR":
            for i in range(self.n):
                a, b = f"up{i}{s}", f"lo{i}{s}"; h, k, f = B[a][1], B[a][2], B[b][2]; in_ = at(np.array((f[0] * (0.60 + 0.16 * math.sin(2.3 * i + (s == "L"))), f[1] * 1.15, h[2] - 0.40 + 0.07 * math.sin(3.1 * i + 2 * (s == "L"))))); foot = f + np.array(c["hoofFL" if (i % 2 == 0) == (s == "L") else "hoofFR"]); rest = R.unit(k - (h + f) / 2); hint = T @ rest
                kn, end = self.reach(at(h), foot * (1 - u) + in_ * u, np.linalg.norm(k - h), np.linalg.norm(f - k), hint); out[a] = (R.frame(kn - at(h), hint) @ R.frame(k - h, rest).T, at(h)); out[b] = (R.frame(end - kn, hint) @ R.frame(f - k, rest).T, kn)
        return out


def crab_knights(v):
    """Three walking fortresses with one claw each that does not let go."""
    w = "abcd".index(v); hexes = ((0xb84a30, 0xe08a50, 0x7a2a1c), (0x3f6a80, 0x8fb0b0, 0x24404e), (0xc06a38, 0xe8a868, 0x84401c), (0x9a3f48, 0xd88a78, 0x5e2028))[w]; a, b, c = (chitin(h, 0.52) for h in hexes); trio = (hexes[2], hexes[0], hexes[1]); z = 0.56; L = CRABLEGS(z); J = dict(trunk=(0, 0.02, z), waist=(0, 0.20, z), tail=(0, 0.36, z - 0.04), neck=(0, -0.22, z + 0.04), nose=(0, -0.36, z + 0.02), jaw=(0.030, -0.27, z - 0.06), shoulder=(0.25, -0.16, z - 0.01), elbow=(0.50, -0.24, z + 0.16), wrist=(0.40, -0.50, z + 0.10), tip=(0.38, -0.62, z + 0.10)); f = Body(Crab(J, L)); f.w = w; f.size = 1.10; g = f.rig
    roof = f.on("trunk", clump(dict(add=(((0, 0, 5), (34, 22, 12)), ((0, 1, -3), (27, 19, 9)), ((15, 3, 9), (15, 15, 11)), ((0, -7, 12), (13, 11, 8.6)), ((0, 9, 11), (9.5, 9, 9)), ((21, -8, 7), (10, 9, 8))), limbs=tuple(([(q[0] * 0.86, q[1] * 0.8, 5), (q[0], q[1], 6.2)], (3.4, 0.4)) for q in ((27, -20), (33, -16), (37.5, -9.5), (39, -1), (15, -23.5), (4, -25))), cut=(([(9, -27, 7), (9, -21, 7.5)], (3.6, 2.6), 1.6), ([(0, -27, -3), (0, -20, -4)], (6, 4), 2.0)), k=3.2, lines=(([(6, -14, 20), (9, -3, 21), (13, 1, 20), (12, 10, 19)], 0.9, 1.6), ([(27, -16, 6), (34, -6, 5), (33, 8, 5), (22, 18, 5)], 0.7, -0.7), ([(4, 4, 22), (8, 14, 18)], 0.7, 0.9)), dark=(((0, 4, 20), (22, 16, 8)), ((26, 6, 13), (8, 9, 6))), pale=(((0, 0, -9), (32, 24, 8)), ((36, -8, 6), (6, 14, 4)))), (0, 0.02, z), 0.01, trio, 0.8, 0.52, seed=w)); P_ = np.array([v.co[:] for v in roof.data.vertices]); knob = P_[(P_[:, 2] > z + 0.05)]
    from scipy.spatial import cKDTree
    near_ = cKDTree(knob[:, :2]); tall = lambda x_, y_: knob[near_.query_ball_point((x_, y_), 0.022) or [near_.query((x_, y_))[1]]][:, 2].max(); K_ = 84; grid = []  # a cloth laid over the roof, wrinkled and torn at the hem
    for t in np.linspace(0.02, 1, 18):
        for q in np.linspace(0, 6.283, K_, endpoint=False): r_ = t * (1 + 0.05 * math.sin(5 * q + w) + 0.035 * math.sin(11 * q) + (0.05 * math.sin(23 * q) if t > 0.97 else 0)); x_, y_ = 0.285 * r_ * math.cos(q), 0.035 + 0.190 * r_ * math.sin(q); grid.append(V((x_, y_, tall(x_, y_) + 0.007 + 0.011 * t * (math.sin(9 * q + 3 * t) + 0.6 * math.sin(21 * q - 5 * t) * t + 0.7 * noise.noise(V((x_ * 14, y_ * 14, w))) + 0.6))))
    cloth_ = mesh(grid, [(i * K_ + j, i * K_ + (j + 1) % K_, (i + 1) * K_ + (j + 1) % K_, (i + 1) * K_ + j) for i in range(17) for j in range(K_)], paint(TEAM)); cloth_.modifiers.new("t", "SOLIDIFY").thickness = 0.004; f.on("trunk", cloth_, *[engines.rope([(x * 0.19, y, tall(x * 0.19, y) + 0.012), (x * 0.29, y, tall(x * 0.29, y) + 0.010), (x * 0.30, y * 0.9, z + 0.02), (x * 0.20, y * 0.7, z - 0.07)], 0.009) for x in (-1, 1) for y in (-0.06, 0.12)])
    crusts = [paint(h_, kind="bone", rough=0.7) for h_ in (0xb0a68e, 0x968a76, 0xc4baa4)]; rnd = random.Random(20 + w); lean_ = lambda x_, y_: V((x_ * 1.7, (y_ - 0.03) * 1.7, 0.42))  # they grow in crowded patches, big ones first, on shell and cloth alike
    f.on("trunk", [barnacle((x_, y_, tall(x_, y_) - 0.004), lean_(x_, y_), r_, crusts[i % 3]) for i, (x_, y_, r_) in enumerate((cx + rnd.gauss(0, 0.030), cy + rnd.gauss(0, 0.026), top_ * rnd.uniform(0.35, 1.0)) for cx, cy, top_, n_ in ((0.13, 0.05, 0.034, 15), (-0.15, 0.02, 0.030, 13), (0.02, 0.15, 0.028, 9), (0.24, -0.02, 0.020, 9), (-0.25, 0.09, 0.022, 9)) for _ in range(n_))], coral((-0.10, 0.16, z + 0.20), (-0.3, 0.4, 1), 0.26, CORAL[(w + 1) % 4], 4 + w, 0.020), coral((0.17, 0.15, z + 0.17), (0.4, 0.3, 1), 0.20, CORAL[(w + 2) % 4], 7 + w, 0.017))
    f.on("trunk", tube([(0.0, 0.14, z + 0.18), (0.0, 0.17, z + 0.66)], [0.011, 0.008], paint(0xc8b890, kind="bone"), seg=8)); g.hang("flag", "trunk", (0.0, 0.17, z + 0.62), (-0.10, 0.50, z + 0.52), 16, 3.0, 0.1); f.by(lambda P: (lambda k: {"trunk": 1 - k, "flag": k})(np.clip((P[:, 1] - 0.18) / 0.10, 0, 1)), fin([(0.0 - 0.05 * u + 0.045 * math.sin(8 * u) * u ** 0.5, 0.17 + 0.30 * u, z + 0.65 - 0.09 * u) for u in np.linspace(0, 1, 17)], [(0.0 - 0.05 * u + 0.055 * math.sin(8 * u + 0.9) * u ** 0.5, 0.17 + 0.30 * u, z + 0.41 - 0.02 * u + 0.02 * math.sin(23 * u)) for u in np.linspace(0, 1, 17)], paint(TEAM))); 
    f.on("muzzle", [tube([(x * 0.055, -0.22, z + 0.05), (x * 0.075, -0.30, z + 0.14), (x * 0.080, -0.32, z + 0.17)], [0.016, 0.014, 0.018], b, seg=10) for x in (-1, 1)], [ball((x * 0.080, -0.325, z + 0.195), (0.030, 0.030, 0.038), eye_shell(0x2c2a24)) for x in (-1, 1)], clump(dict(add=(((0, -22, 0), (10, 4.4, 6.6)), ((3.4, -25, -1), (3.0, 2.4, 6.0))), k=1.5, lines=(([(0, -27, 5), (0, -26, -7)], 0.35, 0.7),), pale=(((0, -26, -4), (9, 4, 4)),)), (0, 0, z), 0.01, trio, 0.45, seed=w)); [f.on(f"jaw{s}", tube([(x * 0.060, -0.255, z + 0.03), (x * 0.052, -0.285, z - 0.03), (x * 0.012, -0.285, z - 0.085)], [0.024, 0.022, 0.008], a, seg=10)) for s, x in (("L", 1), ("R", -1))]
    face_at((0, -0.26, z + 0.06), 0.30); crab_legs(f, L, 0.046, trio)
    for s, x, k in (("R", -1, 0.62), ("L", 1, 0.30)): S, E, W = (V(J[n_]) for n_ in ("shoulder", "elbow", "wrist")); [setattr(p, "x", p.x * x) for p in (S, E, W)]; m = 1.0 if k > 0.5 else 0.7; f.on(f"arm{s}", tube([S, S.lerp(E, 0.5), E], [0.050 * m, 0.066 * m, 0.052 * m], a, seg=16), ball(E, 0.056 * m, c)); f.on(f"fore{s}", tube([E, E.lerp(W, 0.5), W], [0.050 * m, 0.064 * m, 0.046 * m], a, seg=16), ball(W, 0.050 * m, c)); f.on(f"hand{s}", pincer(W, (-x * 0.10, -1, 0.05), k * 1.05, trio, (0, 0.1, 1), w))
    f.moves, f.guard = scuttle(dict(handR=(-0.40, -0.46, z + 0.12), handL=(0.36, -0.44, z + 0.04), haftR=(0.15, -1, 0.15), haftL=(-0.2, -1, 0.0), elbowR=(-1, 0.1, 0.5), elbowL=(1, 0.1, 0.5)), "stab", 0.25, 0.22, 1.0, -0.22, 1.8); return f


def urchin(c, r, n=46, seed=0, long=0.5, hex=0x18141c, half=None, thick=0.011, free=-0.05):
    """Black spines out of a round shell; `half`: only on the side of this direction."""
    out = [ball(c, r, paint(0x2c2430, kind="bone", rough=0.4))]; m = paint(hex, kind="bone", rough=0.25); rnd = random.Random(seed)
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; q = 2.39996 * i; d = V((math.cos(q) * math.sqrt(1 - z * z), math.sin(q) * math.sqrt(1 - z * z), z))
        if half and d.dot(V(half).normalized()) < free: continue
        out.append(spike(V(c) + d * r * 0.9, d, long * rnd.uniform(0.7, 1.05), thick, m))
    return out


def urchin_guard(v):
    """Black spines as long as an arm in every direction. Nobody stands close, friends included."""
    f = fish(v, (ROCKFISH, GROUPER, PIKE, ROCKFISH)["abcd".index(v)], 1.08, k=("abcd".index(v) * 3 + 1), crest=0.0, back=False, leg=1.0, arm=1.0); w, g = f.w, f.rig; f.size = 1.0; girdle(f, w, a=0.214, b=0.182, wide=0.15); crust = paint((0x3a2c40, 0x40303a, 0x2c3040, 0x443040)[w], kind="bone", rough=0.72, grain=0.8); f.skin(["spine", "chest"], draped([(1.02, 0.232, 0.200, 0.02, 0.4), (1.12, 0.266, 0.240, 0.012, 0.4), (1.24, 0.292, 0.268, -0.004, 0.3), (1.34, 0.284, 0.262, -0.012, 0.3), (1.43, 0.226, 0.204, -0.010, 0.2)], crust, 130, w, 0.04, 9, 0.022, rag=0.02)); f.on("chest", urchin((0, 0.20, 1.26), 0.155, 60, w, 0.42, half=(0, 1, 0.35), free=0.12))
    for s, x in (("L", 1), ("R", -1)): a = joint(f, f"arm{s}"); f.on(f"arm{s}", urchin(a + V((x * 0.03, 0, 0.05)), 0.092, 60, w + 3, 0.22, half=(x, 0.25, 0.75), thick=0.009, free=0.42))
    f.skin(["spine", "chest"], [spike((0.274 * math.sin(q), 0.0 - 0.258 * math.cos(q), z), (math.sin(q), -math.cos(q), 0.25), 0.060, 0.010, paint(0x18141c, kind="bone", rough=0.25)) for z in (1.10, 1.22, 1.33) for q in np.linspace(-1.2, 1.2, 7) + 0.1 * math.sin(z * 40)]); f.head_.add([spike((x * 1.6, 1.5 + 2.4 * i, 9.0 - 0.45 * i * i), (x * 0.14, 0.25 + 0.28 * i, 1), 13 - 1.4 * i, 0.42, paint(0x18141c, kind="bone", rough=0.25)) for i in range(4) for x in (-1, 0, 1)]); f.on("head", f.head_.parts[-12:]); bandolier(f, paint(TEAM), 0.066, 1.10, w)
    dark = paint(0x18141c, kind="bone", rough=0.25); f.on("handR", held(g, "R", [tube([(0, 0, -0.90), (0, 0, 0.95)], [0.019, 0.018], paint(0x6a5a50, kind="leather", grain=0.8), seg=12), spike((0, 0, 0.92), (0, 0, 1), 0.58, 0.022, dark), [spike((0, 0, 0.90), (math.cos(q), math.sin(q), 0.9), 0.24, 0.012, dark) for q in np.linspace(0, 6.283, 6)[:-1]], tube([(0, 0, 0.84), (0, 0, 0.92)], [0.030, 0.034], paint(TEAM), seg=14)], 1.3, 1.06)); f.trail = blade_line(g, "R", 0.85, 1.48, 1.3, 1.06); f.thrusts = True
    c = joint(f, "shield") + V((0, -0.14, 0)); f.on("shield", aim(lathe([(0.0, 0.10), (0.10, 0.09), (0.19, 0.05), (0.235, 0.0), (0.225, -0.012), (0.0, 0.03)], crust, 40), c, (0, -1, 0)), [spike(c + V((0.17 * k * math.cos(q), -0.085 + 0.05 * k, 0.17 * k * math.sin(q))), (0.8 * k * math.cos(q), -1, 0.8 * k * math.sin(q)), 0.22, 0.011, dark) for k, n in ((0, 1), (0.5, 6), (1.0, 12)) for q in np.linspace(0, 6.283, n + 1)[:-1]], [ball(c + V((0.215 * k * math.cos(q), -0.103 + 0.085 * k ** 2.2, 0.215 * k * math.sin(q))), 0.0095 - 0.003 * k, paint(0x6a5668, kind="bone", rough=0.6)) for i in range(150) for k, q in ((((i + 0.5) / 150) ** 0.5, 2.39996 * i),)], aim(tube([(0.236 * math.cos(q), 0.236 * math.sin(q), 0) for q in np.linspace(0, 6.283, 40)], [(0.009, 0.016)] * 40, paint(TEAM), seg=8, n=1), c, (0, -1, 0)))
    guard = dict(WET, handR=(-0.52, -0.20, 1.16), haftR=(-0.12, 0.06, 1), handL=(0.24, -0.42, 1.10), shield=(0.12, -1, 0.05)); return settled(f, guard, trot(guard, handL=(0.24, -0.36, 1.08)), moves.thrust(guard, 1.05), 1.5, 0.23, 0.11, 1.6, thick=0.24)


def witch_fire(f, mat, size=1.0):
    """Cold light cupped in the right hand, on the bone "arrow": a small core and strands that drift off it."""
    spark(f, 0x4ad0c0, 0.5 * size); g = f.rig; at = axes(g, "R") @ Matrix.Scale(HAND, 4) @ V(heads.haft_at(1.25)) + V(g.haft["R"][1]) * 0.09; f.on("arrow", [tube([at + V((math.cos(q + 3 * t) * (0.05 + 0.13 * t), math.sin(q + 3 * t) * (0.05 + 0.13 * t), 0.05 * math.sin(5 * t + q))) for t in np.linspace(0, 1, 9)], [0.007 * size * (1 - 0.85 * t) for t in np.linspace(0, 1, 9)], mat, seg=6, n=2) for q in np.linspace(0, 6.283, 7)[:-1]])


def lantern_witches(v):
    """Deep-sea women with a light on the brow. Look at it and your armour feels like paper."""
    w = "abcd".index(v); f = person(None, (0.97, 0.10)); g = f.rig; f.w = w; f.size = 0.98; b, p = ((0x3a4a60, 0x8a9aa8), (0x4a3f60, 0x9a90a8), (0x2f5058, 0x88a4a4), (0x3a4a60, 0x8a9aa8))[w]; skin = scaly(b, 0.012); deep = paint((0x18222e, 0x221a2e, 0x142a2e, 0x1e2430)[w], rough=0.5); gown(f, deep, None, 0.31, 5 + w, 0.86); f.skin(TORSO, draped([(0.98, 0.156, 0.128, 0.01, 0.2), (1.10, 0.160, 0.134, 0.01, 0.3), (1.22, 0.186, 0.160, 0.01, 0.3), (1.33, 0.186, 0.146, 0.01, 0.2), (1.41, 0.150, 0.110, 0.01, 0.2)], deep, 120, w, 0.025, 7, 0.010)); cord_belt(f, 0.985, 0.176, 0.146, (weed(0x5a6a4a), leather(0x7a6a50)), 0.015); fronds(f, 0.98, 0.170, 0.142, 0.40, 22, (0x24343c, 0x34504c, 0x1c2834), w)
    sleeves(f, paint(TEAM), 1.05, skin=b, to=0.86, curl=((16, 30, 24), (12, 22, 18))); h = fish_head(f, b, p, 0.0162, 0.0, (ANGLER, {**ANGLER, "snout": ((-4, -0.4, 5.4), (-8.5, -1.4, 4.4), (-12.5, -2.4, 3.6)), "wide": 1.08, "jaw": (1.8, 0.8, 3.0), "teeth": 2.3, "coat": "lines"}, {**ANGLER, "warts": 0.8, "gape": 0.9, "wide": 1.34, "eye": (4.9, -5.6, 3.6, 1.6)}, ANGLER)[w], fins=0.55); light = paint((0x58e0c8, 0x70c8f0, 0xa8e070, 0x58e0c8)[w], glow=2.2); H = joint(f, "head") + V((0, -0.042, 0.108)); s = 0.0162; stalk = [H + V(q) * s for q in ((0, -4.5, 8.2), (0, -7, 16), (0.5, -13, 21), (0.8, -20, 19.5), (0.8, -23.5, 14.5))]; g.hang("lure", "head", tuple(stalk[1]), tuple(stalk[4]), 40, 3.2, 0.3); f.by(lambda P, z=stalk[0], y=stalk[1]: (lambda k: {"head": 1 - k, "lure": k})(np.clip((P[:, 2] - z.z) / (y.z - z.z), 0, 1) * (P[:, 1] > stalk[1].y - 0.02) + (P[:, 1] <= stalk[1].y - 0.02)), tube(stalk, [0.016, 0.012, 0.010, 0.009, 0.008], skin, seg=10, n=6)); f.on("lure", ball(stalk[4] - V((0, 0, 0.022)), 0.038, light), [tube([stalk[4] - V((0, 0, 0.05)), stalk[4] + V((0.03 * math.cos(q), 0.03 * math.sin(q), -0.12)), stalk[4] + V((0.02 * math.cos(q + 1), 0.02 * math.sin(q + 1), -0.19))], [0.005, 0.004, 0.001], light, seg=6) for q in (0.3, 2.4, 4.5)])
    hair_ = [paint(c, kind="leather", rough=0.4) for c in ((0x101820, 0x1c2c34, 0x2a3f48), (0x1c1426, 0x2c2038, 0x40304e), (0x10201e, 0x1c3230, 0x2c4a44), (0x101820, 0x1c2c34, 0x2a3f48))[w]]
    weeds(f, hair_, 110, (0.40, 0.72), 0.012, 8 + w, 0.85, 20)
    scarf(f, paint(TEAM), (0.116, 0.104), 1.452, w); limp(f); witch_fire(f, light)
    guard = dict(STAND, handR=(-0.30, -0.38, 1.16), haftR=(-0.4, -0.4, 0.7), handL=(0.28, -0.44, 1.22), haftL=(0.3, -0.5, 0.7), spine=(6, 0, 0), head=(4, 0, 4), draw=(0, 0, 0)); settled(f, guard, dict(guard, hips=(4, 0, 0), handL=(0.30, -0.32, 1.08)), moves.cast(guard, both=True), 1.4, 0.36, 0.18, 2.6, 0.034, 10); f.moves["die"] = moves.die(guard, thick=0.17, head=(-14, 0, 40), way=2); return f


RAY_J = dict(trunk=(0, 0.05, 0.90), neck=(0, -0.30, 0.90), neck2=(0, -0.42, 0.90), poll=(0, -0.50, 0.90), nose=(0, -0.72, 0.88), jaw=(0, -0.52, 0.86), tail=(0, 0.55, 0.90), tail2=(0, 0.75, 0.90), shoulder=(0.18, 0.0, 0.90), elbow=(0.58, 0.04, 0.90), wrist=(1.02, 0.10, 0.90), tip=(1.55, 0.26, 0.90), hip=(0.08, 0.4, 0.85), knee=(0.08, 0.4, 0.75), ankle=(0.08, 0.45, 0.65), toe=(0.08, 0.5, 0.6))


def ray_gliders(v):
    """Two great rays that never learned the difference between sea and air."""
    w = "abcd".index(v); f = Body(Bird(RAY_J)); f.w = w; f.size = 0.98; g = f.rig; back, pale, spot = ((0x24405a, 0xc8d8d8, 0x7fc0d0), (0x3a3f52, 0xd4d4cc, 0xd0c48a), (0x1f4a50, 0xc4d8cc, 0x8fd8b8), (0x24405a, 0xc8d8d8, 0x7fc0d0))[w]; z0 = 90.0
    front = lambda x: np.interp(x, (0, 14, 22, 40, 70, 105, 140, 158), (-50, -52, -44, -30, -14, 2, 20, 32)); rear = lambda x: np.interp(x, (0, 14, 30, 60, 90, 120, 145, 158), (62, 58, 48, 36, 32, 32, 34, 36)); deep = lambda x: np.interp(x, (0, 12, 26, 60, 110, 158), (13.5, 12.0, 7.0, 3.6, 1.8, 0.7))
    P, F = [], []; xs = np.linspace(-158, 158, 361 if kit.fine else 161); ts = np.linspace(0, 2 * math.pi, 120 if kit.fine else 64, endpoint=False); n = len(ts)
    for x in xs:
        a, b, h = front(abs(x)), rear(abs(x)), deep(abs(x)); m = (a + b) / 2; r = (b - a) / 2
        for t in ts: c, s = math.cos(t), math.sin(t); y = m + r * c; k = max(0.0, 1 - c * c) ** 0.5; lift = (1.0 if s > 0 else 0.55) * (1.25 - 0.45 * c) * h * k ** 0.85; P.append((x, y, z0 + math.copysign(lift, s)))
    P = np.array(P); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(xs) - 1) for j in range(n)]; rnd = np.random.default_rng(4 + w); S = np.stack([rnd.uniform(-130, 130, 330), rnd.uniform(-46, 52, 330)], 1); sr = rnd.uniform(0.8, 2.1, 330) * (1 - 0.35 * np.abs(S[:, 0]) / 130); C = np.tile(linear(back), (len(P), 1)) * (1 + 0.22 * mottle(P, 40, w))[:, None]; near_ = np.full(len(P), 9.0)
    for q, r_ in zip(S, sr): near_ = np.minimum(near_, np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) - r_)
    C = C + (linear(spot) - C) * np.clip(0.5 - near_ / 0.8, 0, 1)[:, None] * 0.85; C = np.where((P[:, 2] < z0)[:, None], linear(pale), C) * (1 + 0.10 * np.sin(P @ (0.21, 0.33, 0.1)))[:, None]
    ax, front_, rag = np.abs(P[:, 0]), front(np.abs(P[:, 0])), 1.6 * mottle(P, 14, 9); band = np.maximum.reduce([np.clip(1.5 - np.abs(ax - c_ - 0.30 * (P[:, 1] - front_) + rag) / h_, 0, 1) for c_, h_ in ((44, 6.0), (68, 4.2), (88, 2.8))] + [np.clip(1.5 - np.abs(np.hypot(ax / 0.55, P[:, 1] - 4) - 27 + rag) / 3.4, 0, 1), np.clip(1.5 - np.hypot(ax / 0.6, P[:, 1] - 4) / (9 + rag), 0, 1)]) * (P[:, 2] > z0 + 0.2)
    skin = paint(0xffffff, kind="skin", tint=True, mark=True, rough=0.20, grain=0.2); bones = ["trunk", "crest0"] + [f"w{k}{s}" for s in "LR" for k in "abc"]; f.skin(bones, solid(P * 0.01, F, skin, tint=np.clip(C, 0, 1), mark=np.repeat(band[:, None], 3, 1)), sharp=5); f.rig.fat.update(trunk=2.2)
    dark = paint(back, kind="skin", rough=0.3); f.on("muzzle", [loft([[V((x * (0.155 + 0.03 * t - 0.05 * t * t) + 0.012 * math.cos(q), -0.44 - 0.30 * t, 0.905 - 0.02 * t + 0.060 * (1 - 0.6 * t) * math.sin(q) - 0.02 * t)) for q in np.linspace(0, 6.283, 14, endpoint=False)] for t in np.linspace(0, 1, 7)], dark) for x in (-1, 1)], [ball((x * 0.185, -0.42, 0.935), 0.026, paint(0x0c0e12, kind="wet")) for x in (-1, 1)], [ball((x * 0.203, -0.432, 0.947), 0.006, paint(0xffffff, glow=1.5)) for x in (-1, 1)]); f.on("mouth", ball((0, -0.505, 0.885), (0.115, 0.030, 0.022), paint(0x2a1418, kind="wet")))
    T = [V(p) for p in ((0, 0.55, 0.905), (0, 0.86, 0.92), (0.02, 1.16, 0.92), (0.05, 1.46, 0.90), (0.06, 1.78, 0.88))]
    for i in range(4): g.hang(f"dock{i}", "trunk" if i == 0 else f"dock{i - 1}", tuple(T[i]), tuple(T[i + 1]), (90, 80, 70, 60)[i], 7.0, 0.05, limit=16)
    f.skin(["trunk", "dock0", "dock1", "dock2", "dock3"], tube(T, [0.040, 0.026, 0.018, 0.012, 0.004], dark, seg=14, n=8)); f.on("dock0", fin([(0, 0.58 + 0.05 * i, 0.93) for i in range(4)], [(0, 0.68 + 0.07 * i, 1.04 - 0.02 * abs(i - 1)) for i in range(4)], dark, 0.010), spike((0, 0.80, 0.93), (0, 0.9, 0.5), 0.20, 0.012, bone_()))
    f.moves, f.guard = moves.fly({}, 0.50, 0.72, "bite", 0.84); G, fall = f.guard, f.moves["die"]
    f.moves["attack"] = moves.keys(G, (0, {}), (1 / 8, dict(trunk=(0, 0.10, 0.62), wing=(30, 14, 8), tilt=(-8, 0, 0))), (2 / 8, dict(trunk=(0, 0.20, 0.84), wing=(34, 20, 16), tilt=(-20, 14, 0), bite=(8, 0, 0))), (3 / 8, dict(trunk=(0, -0.06, 0.66), wing=(6, 14, 22), tilt=(24, 24, 0), crane=(-10, 0, 0), bite=(26, 0, 0))), (4 / 8, dict(trunk=(0, -0.72, 0.02), wing=(-14, 4, 26), tilt=(20, 8, 0), crane=(-14, 0, 0), bite=(34, 0, 0))), (5 / 8, dict(trunk=(0, -0.92, -0.02), wing=(-24, -16, 6), tilt=(-6, -12, 0), crane=(8, 0, 0), bite=(-4, 0, 0))), (6 / 8, dict(trunk=(0, -0.62, 0.26), wing=(20, -6, -16), tilt=(-16, -8, 0))), (7 / 8, dict(trunk=(0, -0.22, 0.46), wing=(28, 16, 4), tilt=(-4, 0, 0))), (1, {}))
    def tumble(t): c = dict(fall(t)); k = max(0.0, 1 - abs(t - 0.30) / 0.24); a, b, d = c["wing"]; p_, r_, y_ = c["tilt"]; return {**c, "wing": (a * (1 - 0.75 * k), b * (1 - 0.5 * k), d - 30 * k), "tilt": (p_ + 14 * k, r_ + 46 * k, y_ + 20 * k)}
    f.moves["die"] = tumble; return f


TURTLE_J = dict(trunk=(0, 0.02, 0.50), saddle=(0, 0.02, 0.74), neck=(0, -0.62, 0.54), neck2=(0, -0.80, 0.60), poll=(0, -0.94, 0.66), nose=(0, -1.26, 0.58), jaw=(0, -1.02, 0.60), tail=(0, 0.72, 0.42), elbow=(0.36, -0.42, 0.38), carpus=(0.62, -0.60, 0.21), fetlock=(0.82, -0.46, 0.075), hoof=(1.00, -0.20, 0.03), hip=(0.32, 0.46, 0.36), stifle=(0.48, 0.44, 0.26), hock=(0.54, 0.66, 0.18), fetlock2=(0.60, 0.78, 0.08), hoof2=(0.70, 0.94, 0.03))


def turtle_body(P):
    """Belly, neck, two long front flippers to haul with and two short paddles behind."""
    M = mirror(P); up = (0, 0, 1); d = melt(egg(M, (0, 4, 43), (50, 68, 16)), limb(M, [(0, -44, 48), (0, -70, 54), (0, -96, 64)], (20, 15.5, 13.0)), 8); wrinkle = 0.7 * np.sin(P[:, 1] * 0.95 + 0.02 * P[:, 0] ** 2) * np.exp(-((P[:, 1] + 78) / 14) ** 2) * (P[:, 1] > -98)
    d = melt(d, pool(egg(M, (32, -38, 41), (15, 14, 11)), limb(M, [(34, -40, 38), (60, -59, 23), (81, -47, 9), (101, -18, 5)], (15, 14, 14.5, 3.5), flat=(up, 0.40)), k=5), 6); d = melt(d, pool(egg(M, (30, 44, 38), (13, 13, 10)), limb(M, [(32, 46, 34), (50, 60, 20), (62, 80, 8), (72, 97, 5)], (12, 11, 11.5, 4), flat=(up, 0.42)), k=5), 6)
    return melt(d, limb(M, [(0, 66, 42), (0, 84, 34), (0, 98, 26)], (9, 6, 1.5)), 5) + wrinkle


def turtle_shell(rx, ry, h, z, hexes, y=0.04, seed=0):
    """A long dome of thirteen worn horn plates, with a rim of small ones."""
    n, m = 90, 34; S = np.array([(0, 0), (0, -0.52), (0, 0.52)] + [(x * 0.56, yy) for x in (-1, 1) for yy in (-0.62, -0.20, 0.24, 0.62)]); P, C = [], []; a, b, c = (linear(q) for q in hexes)
    for i in range(m + 1):
        k = i / m
        for j in range(n): q = 6.283 * j / n; u, v = k * math.cos(q), k * math.sin(q); D = np.hypot(S[:, 0] - u, S[:, 1] - v); o = np.sort(D); own = int(np.argmin(D)); g = min(1.0, (o[1] - o[0]) / 0.07); rim = k > 0.86; g = min(g, abs(k - 0.86) / 0.03) if abs(k - 0.86) < 0.03 else g; g = min(1.0, abs(math.sin(13 * q)) / 0.25) if rim else g; e = 1 + 0.03 * abs(math.sin(13 * q)) * rim; P.append((u * rx * e, y + v * ry * e, z + h * (1 - k ** 2.3) + 0.024 * g * (1 - 0.6 * o[0]) + 0.004 * math.sin(D.min() * 70) * g + (0.02 * (k - 0.86) / 0.14 if rim else 0))); C.append((a + (b - a) * (0.5 + 0.5 * math.sin(own * 2.4 + seed)) + (c - a) * 0.5 * max(0, math.sin(7 * u + 5 * v + seed) * math.sin(9 * v))) * (0.40 + 0.60 * g) * (1.15 - 0.5 * o[0] * (not rim)))
    o = solid(np.array(P), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)], paint(0xffffff, kind="leather", tint=True, rough=0.5), tint=np.clip(np.array(C), 0, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.03; return o


def barnacle(at, up, r, mat): return aim(lathe([(r * 1.2, -0.3 * r), (r * 0.95, r * 0.6), (r * 0.62, r * 1.2), (r * 0.40, r * 1.15), (r * 0.30, r * 0.6), (0, r * 0.5)], mat, 14, raw=True, wobble=lambda q, k: 1 + 0.08 * math.cos(6 * q)), at, up)


def turtle_mortar(v):
    """A sea turtle old enough to have barnacles on its barnacles, with a mortar on its back."""
    w = "abcd".index(v); f = Body(Steed(TURTLE_J)); f.w = w; f.size = 1.52; g = f.rig; back, belly, bars = ((0x5a7058, 0xc8c090, 0x36483a), (0x6a6a4a, 0xccc098, 0x42422c), (0x4a6a6a, 0xc0c4a4, 0x2c4444), (0x5a7058, 0xc8c090, 0x36483a))[w]; J = g.J
    V_, F_, _ = sculpt(turtle_body, (-108, -112, 0.2), (108, 104, 72), 1.2 if kit.fine else 2.2, ("sea turtle", 1)); N_ = normals(V_, F_); k = np.clip(0.55 + 1.4 * N_[:, 2] + 0.5 * mottle(V_, 26, w), 0, 1)[:, None]; C = linear(belly) * 0.85 + (linear(back) * (0.85 + 0.25 * mottle(V_, 50, w + 3))[:, None] - linear(belly) * 0.85) * k; hide_ = scaly(size=0.052, wet=0.45, seam=belly); f.pelt = f.skin(["trunk", "crest0", "crest1"] + LEGS, solid(V_ * 0.01, F_, hide_, tint=np.clip(C, 0, 1)), sharp=5); g.fat.update(trunk=2.8, crest0=1.7, crest1=1.4)
    h = face_of(f, {**TURTLE, "skin": back, "pale": belly, "spots": bars}, V(J["poll"]) + V((0, -0.05, 0.0)), 0.0200, 0.0, 0.0); h.skin.data.materials[0] = scaly(size=0.034, wet=0.42, seam=belly); h.add(spike((0, -14.6, -1.0), (0, -0.42, -1), 4.6, 1.5, paint(0x4a4634, kind="bone", rough=0.4))); f.on("muzzle", h.parts)
    zs = 0.50; f.on("trunk", turtle_shell(0.60, 0.76, 0.36, zs, ((0x5c5a34, 0x3f4426, 0x7a7448), (0x5a4a30, 0x3e3422, 0x7a6a44), (0x46584a, 0x2f3e34, 0x6a7a5a), (0x5c5a34, 0x3f4426, 0x7a7448))[w], seed=w)); top = lambda x, y: zs + 0.36 * (1 - min(1, math.hypot(x / 0.60, (y - 0.04) / 0.76)) ** 2.3) + 0.012; rnd = random.Random(4 + w); shells = [paint(c, kind="bone", rough=0.5) for c in (0xd8d0bc, 0xc0b8a4, 0xa8a090)]
    for i in range(80):
        q = rnd.uniform(0, 6.283); k = rnd.uniform(0.50, 0.95); x, y = 0.60 * k * math.cos(q), 0.04 + 0.76 * k * math.sin(q); z = top(x, y); u = V((x * 1.6, (y - 0.04) * 1.0, 0.40)); r = rnd.uniform(0.018, 0.040)
        if -0.30 < y < 0.50: continue  # under the cloth
        f.on("trunk", barnacle((x, y, z), u, r, shells[i % 3]), [barnacle((x + 0.02 * math.sin(i), y, z + r * 1.1), u, r * 0.5, shells[(i + 1) % 3])] if i % 5 == 0 else [])
    f.on("trunk", coral((0.38, 0.30, top(0.38, 0.30) - 0.02), (0.5, 0.3, 1), 0.30, CORAL[w], 3, 0.024), coral((-0.40, 0.22, top(-0.40, 0.22) - 0.02), (-0.5, 0.2, 1), 0.24, CORAL[(w + 2) % 4], 6, 0.020), [tube([(x, y, top(x, y)), (x * 1.18, y + 0.03, top(x, y) - 0.10), (x * 1.24, y + 0.06, top(x, y) - 0.26)], [(0.004, 0.022), (0.004, 0.028), (0.002, 0.006)], weed(), seg=6, side=(0, 1, 0)) for x, y in ((0.50, -0.10), (0.48, 0.12), (-0.50, 0.02), (-0.48, -0.22), (-0.44, 0.40))])
    m = paint(0x6a5c3c, metal=True, rough=0.52); wood = paint(0x8a7a60, kind="leather", grain=0.9); c0 = V((0, 0.10, 0.90)); d = V((0, -0.62, 1)).normalized(); f.on("trunk", [balk((x * 0.22, -0.20, 0.87), (x * 0.22, 0.42, 0.87), 0.036, 0.040, wood) for x in (-1, 1)], [balk((-0.25, y, 0.90), (0.25, y, 0.90), 0.032, 0.036, wood) for y in (-0.14, 0.34)], [box((0.045, 0.20, 0.20), (x * 0.19, 0.10, 0.99), wood, 0.012) for x in (-1, 1)], tube([(-0.23, 0.10, 1.03), (0.23, 0.10, 1.03)], [0.030] * 2, m, seg=12, n=1), aim(lathe([(0.0, -0.16), (0.09, -0.15), (0.145, -0.08), (0.155, 0.0), (0.135, 0.05), (0.140, 0.24), (0.175, 0.30), (0.180, 0.35), (0.130, 0.355), (0.115, 0.30), (0.110, 0.05), (0.0, 0.03)], m, 44, raw=True), (0, 0.10, 1.03), tuple(d)), [aim(tube([(r * math.cos(q), r * math.sin(q), z) for q in np.linspace(0, 6.283, 36)], [(h_, 0.010)] * 36, mat, seg=8, n=1, side=(0, 0, 1)), (0, 0.10, 1.03), tuple(d)) for r, z, h_, mat in ((0.143, 0.13, 0.060, paint(TEAM)), (0.158, 0.0, 0.018, m), (0.144, 0.225, 0.014, m))])
    f.on("trunk", [engines.rope([(x * 0.23, y, 0.90), (x * 0.42, y * 1.2, top(0.42, y * 1.2) + 0.02), (x * 0.60, y * 1.3, 0.55), (x * 0.50, y * 1.3, 0.42)], 0.013) for x in (-1, 1) for y in (-0.14, 0.34)]); rows, k_ = 21, 61; hem = lambda y, s_: 1 + 0.10 * math.sin(11 * y + s_) + 0.06 * math.sin(29 * y)
    def cloth_at(u, t):  # a saddle cloth that lies on the shell and hangs over its edge
        s_ = abs(u); y = -0.25 + 0.70 * t + 0.03 * math.sin(3 * u); x = 0.585 * min(1, s_ / 0.74); k = max(0, s_ - 0.74) / 0.26; z = top(min(x, 0.55), y) + 0.050 + 0.007 * math.sin(26 * y + 5 * u) * (0.4 + k); return V((math.copysign(x + 0.055 * math.sin(math.pi * k * 0.5) + 0.012 * k * math.sin(24 * y), u), y, z - 0.30 * k ** 1.2 * hem(y, u > 0)))
    o = mesh([cloth_at(u, t) for t in np.linspace(0, 1, rows) for u in np.linspace(-1, 1, k_)], [(i * k_ + j, i * k_ + j + 1, (i + 1) * k_ + j + 1, (i + 1) * k_ + j) for i in range(rows - 1) for j in range(k_ - 1)], paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.010; f.on("trunk", o)
    g.bones["load"] = ("trunk", np.array((0, -0.12, 1.36)), np.array((0, -0.22, 1.36))); f.on("load", spout(V((0, 0.10, 1.03)) + d * 0.32, tuple(d), 0.95, 0.150, w))
    mv, g_ = hunt("bite", 0.14, 0.50, 0.22, 0.6, dict(load=(0, 0, 0), crane=(-6, 0, 0))); calm = lambda t, m_=mv["idle"]: {**m_(t), "load": (0, 0, 0)}
    down = dict(hoofFL=(0.10, 0.52, 0), hoofFR=(-0.30, -0.16, 0), hoofBL=(0.14, 0.10, 0), hoofBR=(-0.14, 0.12, 0)); m = lambda y, z, tilt, crane, **k: dict(trunk=("+", 0, y, z), tilt=(tilt, 0, 0), crane=(crane, 0, 0), **k)
    fire = moves.keys(g_, (0, {}), (1 / 8, m(-0.03, -0.05, 4, 14, nod=(6, 0, 0))), (2 / 8, m(-0.05, -0.12, 7, 28, nod=(12, 0, 0))), (3 / 8, m(-0.05, -0.14, 8, 32, nod=(14, 0, 0))), (4 / 8, m(0.20, -0.15, -17, 24, nod=(16, 0, 0), load=(1, 0, 0))), (5 / 8, m(0.24, -0.10, -14, 6, bite=(18, 0, 0), load=(1, 0, 0))), (6 / 8, m(0.10, 0.02, 5, -16, bite=(16, 0, 0))), (7 / 8, m(0.02, -0.03, 2, -10, bite=(6, 0, 0))), (1, {}))
    slump = moves.keys(g_, (0, dict(trunk=("+", 0, 0.06, 0.05), tilt=(-10, 6, 0), crane=(-30, 0, 8), bite=(26, 0, 0))), (1 / 6, dict(trunk=("+", 0, 0.03, -0.04), tilt=(6, -14, 0), crane=(-12, 0, 16), bite=(22, 0, 0), hoofFL=(0.10, 0.06, 0), hoofFR=(-0.10, 0.06, 0))), (3 / 6, dict(trunk=("+", 0, 0, -0.15), tilt=(5, 20, 6), crane=(26, 0, 26), nod=(-10, 0, 0), bite=(12, 0, 0), **down)), (4 / 6, dict(trunk=("+", 0, 0, -0.22), tilt=(9, 33, 14), crane=(52, 0, 40), nod=(-8, 0, 24), bite=(16, 0, 0), **down)), (1, dict(trunk=("+", 0, 0, -0.22), tilt=(9, 31, 14), crane=(56, 0, 42), nod=(-6, 0, 28), bite=(18, 0, 0), **down))); still = lambda m_: (lambda t: {**m_(t), "load": (0, 0, 0)}); f.moves, f.guard = dict(idle=calm, walk=still(mv["walk"]), attack=fire, hit=still(mv["hit"]), die=still(slump)), g_; return harder(f, 2.6)


def eel_priests(v):
    """Long robes, longer necks. A touch from them stops a heart, or starts it again."""
    w = "abcd".index(v); J = dict(R.HUMAN, neck=(0, 0.02, 1.43), head=(0, -0.17, 1.74)); f = person(None, (0.97, 0.12), rig=Biped(J)); g = f.rig; f.w = w; f.size = 0.94; b, p, s = ((0x3a4430, 0xc0b878, 0x20281a), (0x2c3a44, 0xa8b8a8, 0x18222a), (0x5a4a2c, 0xd0bc84, 0x34280f), (0x3a4430, 0xc0b878, 0x20281a))[w]; pale = paint((0x4c4a44, 0x34424a, 0x5a4a38, 0x44443c)[w]); gown(f, pale, None, 0.31, 4 + w, 0.88); f.skin(["pelvis", "spine"], *belt(0.985, 0.176, 0.144, paint(TEAM), 0.02, 0.060, False)); f.skin(TORSO, draped([(0.98, 0.172, 0.138, 0.012, 0.3), (1.12, 0.194, 0.156, 0.012, 0.3), (1.28, 0.214, 0.164, 0.012, 0.2), (1.39, 0.180, 0.118, 0.012, 0.1)], pale, 110, 2 + w, 0.025, 8, 0.012)); sleeves(f, pale, 1.16, skin=b, to=0.92, grip=(0.5, 1.25))
    at = joint(f, "head") + V((0, -0.055, 0.045)); m = 0.0172; path = [(0, 0.02, 1.30), (0, 0.085, 1.45), (0, 0.085, 1.58), (0, -0.01, 1.68), (0, -0.16, 1.73)][::-1]; throat = tuple(tuple((q[i] - at[i]) / m for i in range(3)) for q in path); kind = {**EEL, "iris": 0xa88c3c, "brow": 1.5, **({}, {"wide": 1.12, "snout": ((-5, 0.2, 4.9), (-9, -0.6, 4.2), (-12.5, -1.4, 3.5), (-14.5, -1.8, 3.0)), "coat": "bars", "iris": 0xb08a34}, {"wide": 0.90, "snout": ((-5, 0.4, 4.4), (-11, -0.2, 3.4), (-17, -1.0, 2.5), (-21, -1.4, 1.9)), "coat": "spots", "iris": 0xa8582c}, {})[w], "throat": throat, "neck": (5.6, 5.6, 6.4, 8.0, 10.4), "skin": b, "pale": p, "spots": s}; h = face_of(f, kind, at, m, 0.0, 0.0)
    def bend(P): k = np.maximum(np.clip((-0.04 - P[:, 1]) / 0.12, 0, 1), np.clip((-0.22 - P[:, 1]) / 0.05, 0, 1)); c = np.clip((1.52 - P[:, 2]) / 0.12, 0, 1) * (1 - k); return {"head": k, "chest": c, "neck": np.clip(1 - k - c, 0, 1)}
    f.by(bend, h.parts); line = [V(q) for q in spline([(0, 0.170, 1.42), (0, 0.205, 1.52), (0, 0.195, 1.64), (0, 0.105, 1.755), (0, -0.02, 1.825), (0, -0.15, 1.885)], 3)]; f.by(bend, R.flat(fin([q - V((0, 0.02, 0)) for q in line], [q + V((0, 0.050 + 0.016 * (i % 2), 0.045)) for i, q in enumerate(line)], rays=paint(s, kind="skin", rough=0.35), skin=b)))
    since = len(f.ties); f.skin(["chest", "armL", "armR"], draped([(1.475, 0.092, 0.092, 0.01, 0.1), (1.450, 0.140, 0.122, 0.01, 0.3), (1.425, 0.242, 0.166, 0.015, 0.4), (1.35, 0.306, 0.206, 0.02, 1.0), (1.19, 0.322, 0.236, 0.02, 2.0)], paint(TEAM), 170, 6 + w, 0.030, 11, 0.012), tube([(0.098 * math.sin(q), 0.02 - 0.100 * math.cos(q), 1.478 - 0.02 * math.cos(q)) for q in np.linspace(0, 6.283, 40)], [(0.020, 0.024)] * 40, pale, seg=12, n=1), [ball((0.322 * math.sin(q), 0.02 - 0.240 * math.cos(q), 1.182 - 0.012 * (i % 2)), 0.013 if i % 3 else 0.019, bead(0xe4dccb) if i % 3 else bead(0x8a4a3c)) for i, q in enumerate(np.linspace(0, 6.283, 43)[:-1])]); f.layer.update({o_.name: "mantle" for o_, *_ in f.ties[since:]}); o, tie = flap(g, "flapF", (0, -0.175, 0.99), 0.105, 0.24, paint(TEAM), 3 + w, rag=0.03); f.by(tie, o); f.on("pelvis", [ball((x * 0.05, -0.185, 0.985), (0.030, 0.012, 0.024), bead(0xc8b490)) for x in (-1, 0, 1)])
    wood = paint((0x7a6a54, 0x6a6a64, 0x84705a, 0x74685a)[w], kind="leather", grain=0.9); shells = (bead(0xe4dccb), paint(0xb86a50, kind="bone"), nacre())
    def crook(z):  # driftwood that the sea has rolled up like a wave, hung with a strip of cloth and shells
        c_ = V((0.0, -0.105, z + 0.20)); turn_ = [c_ + V((0.004 * math.sin(3 * q), math.cos(q), math.sin(q))) * (0.112 - 0.0145 * q) for q in np.linspace(0, 6.6, 40)]; return [tube([(0, 0, z - 0.04), (0, 0.006, z + 0.10)] + turn_, [0.020, 0.022] + [0.022 - 0.0135 * t for t in np.linspace(0, 1, 40)], wood, seg=12, n=2), tube([(0, 0, z + 0.02), (0, 0, z + 0.075)], [0.027, 0.027], paint(TEAM), seg=14, n=1), mesh([V((0.022 + 0.030 * u_, 0.010 * math.sin(7 * t + 2 * u_), z + 0.05 - 0.27 * t - 0.02 * u_ * (t > 0.9))) for t in np.linspace(0, 1, 9) for u_ in (-1, -0.3, 0.4, 1)], [(a_ * 4 + b_, a_ * 4 + b_ + 1, a_ * 4 + b_ + 5, a_ * 4 + b_ + 4) for a_ in range(8) for b_ in range(3)], paint(TEAM))] + [q for i_, (e_, l_) in enumerate(((3.3, 0.13), (4.2, 0.19), (5.1, 0.11))) for a_ in (c_ + V((0, math.cos(e_), math.sin(e_))) * (0.112 - 0.0145 * e_),) for q in (engines.rope([tuple(a_), tuple(a_ - V((0, 0, l_)))], 0.004), ball(a_ - V((0, 0, l_ + 0.012)), (0.015, 0.012, 0.024), shells[i_]))]
    f.on("handL", held(g, "L", staff(1.75, wood, crook), 1.2)); spark(f, 0x6fc0f0, 0.7, grip=0.5); o = joint(f, "handR") + V(g.haft["R"][1]) * 0.10; bolt = paint(0x8fd0ff, glow=3.0); rnd = random.Random(6); fore = V(g.bones["handR"][2]) - V(g.bones["handR"][1]); fore.normalize(); fore = (fore + V((0, -0.55, 0))).normalized(); u_ = fore.orthogonal().normalized(); v_ = fore.cross(u_)
    def bolt_(q, l, wide, r):  # lightning leaps the way the fingers point and splits
        P_ = [o + fore * l * t + (u_ * math.cos(q) + v_ * math.sin(q)) * wide * t + V([rnd.uniform(-1, 1) * 0.035 * (0 < t < 1) for _ in range(3)]) for t in np.linspace(0, 1, 9)]; return [tube(P_, [r * (1 - 0.85 * t) for t in np.linspace(0, 1, 9)], bolt, seg=6, n=1)] + [tube([P_[i_], P_[i_] + fore * 0.12 * k_ + V([rnd.uniform(-1, 1) * 0.08 for _ in range(3)]), P_[i_] + fore * 0.27 + V([rnd.uniform(-1, 1) * 0.17 for _ in range(3)])], [r * 0.55, r * 0.4, r * 0.1], bolt, seg=6, n=1) for i_, k_ in ((3, 1), (5, 1))]
    f.on("arrow", [bolt_(q, l, wd, r) for q, l, wd, r in ((0.3, 1.05, 0.12, 0.0110), (2.4, 0.74, 0.20, 0.0075), (4.4, 0.88, 0.17, 0.0085))])
    guard = dict(STAND, handR=(-0.24, -0.42, 1.20), haftR=(-0.1, -0.5, 0.8), handL=(0.40, -0.26, 1.14), haftL=(0.05, 0.02, 1), spine=(6, 0, 0), head=(8, 0, 6), draw=(0, 0, 0)); throw = moves.cast(guard)
    def point(t):  # the hand goes out to the enemy at the height of the chest, the staff comes down with it
        c = dict(throw(t)); k = float(np.interp(t, (0.38, 0.5, 0.64, 0.8), (0, 1, 1, 0))); mix = lambda a, b: tuple(a[i] + (b[i] - a[i]) * k for i in range(3)); l = float(np.interp(t, (0, 0.25, 0.4, 0.5, 0.65, 1), (0, 0.16, 0.18, -0.05, -0.03, 0))); x, y, z = c["handL"]; return {**c, "handR": mix(c["handR"], (-0.12, -0.70, 1.52)), "elbowR": mix(c["elbowR"], (-1, 0.3, -0.4)), "handL": (x, y - abs(l) * 0.3, z + l)}
    return settled(f, guard, dict(guard, hips=(4, 0, 0)), point, 1.6, 0.36, 0.18, 2.6, 0.034, 10)


def cups(spots, mat):
    """Suckers in one mesh: (middle, outwards, radius) of each; a raised rim round a hollow."""
    P, F = [], []; n = 9; rows = ((0.95, -0.3), (1.0, 0.35), (0.76, 0.58), (0.50, 0.36), (0.22, 0.10))
    for c, d, r in spots:
        u = d.orthogonal().normalized(); w = d.cross(u); at = len(P); P += [c + (u * math.cos(6.283 * j / n) + w * math.sin(6.283 * j / n)) * r * a + d * r * b for a, b in rows for j in range(n)]; F += [(at + i * n + j, at + i * n + (j + 1) % n, at + (i + 1) * n + (j + 1) % n, at + (i + 1) * n + j) for i in range(4) for j in range(n)] + [tuple(at + 4 * n + j for j in range(n))]
    return mesh(P, F, mat)


def arm_of(f, pts, r, bones, hexes, suckers=(0, 0, -1), wrap=None, seed=0):
    """One tentacle: thick at the root, curled at the end, clouded skin above, pale with two rows of suckers below. `wrap`: from where to where cloth is wound round it."""
    P = [V(p) for p in spline([tuple(p) for p in pts], 14)]; n = len(P); k = 28; rad = [r * (1 - 0.93 * (i / (n - 1)) ** 0.85) + 0.004 for i in range(n)]; frames, rows, C, spots = [], [], [], []; a_, b_, c_ = (linear(h) for h in hexes)
    for i, p in enumerate(P): d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); u = V(suckers) - d * V(suckers).dot(d); u = u.normalized() if u.length > 0.15 else frames[-1][1] if frames else V((0, -1, 0)); u = (u - d * u.dot(d)).normalized(); frames.append((d, u, d.cross(u)))
    for (d, u, s), p, q in zip(frames, P, rad):
        for j in range(k): t = 6.283 * j / k; o = u * math.cos(t) * (0.93 if math.cos(t) > 0 else 1.0) + s * math.sin(t); rows.append(p + o * q); C.append(math.cos(t))
    Q = np.array([p[:] for p in rows]); under = np.array(C); cloud = mottle(Q, 0.13, seed); wart = mottle(Q, 0.035, seed + 1); out = Q - np.repeat(np.array([p[:] for p in P]), k, 0); Q = Q + out * (0.055 * np.clip(wart, 0, 1.4) * (under < 0.35))[:, None]; hue = a_ + (c_ - a_) * np.clip(cloud * 0.9 + 0.15, 0, 0.9)[:, None]; hue = hue + (b_ - hue) * np.clip((under - 0.30) * 3.2, 0, 1)[:, None]
    f.skin(bones, solid(Q, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)], paint(0xffffff, kind="skin", tint=True, rough=0.16, grain=0.4), tint=np.clip(hue, 0, 1)), sharp=7); at = 0.0
    for i in range(4, n - 3):
        at += (P[i] - P[i - 1]).length
        if at < rad[i] * 0.62: continue
        at = 0.0; d, u, s = frames[i]; x = 1 if len(spots) % 2 else -1; o = (u * 0.88 + s * 0.44 * x).normalized(); spots.append((P[i] + o * rad[i] * 0.94, o, max(0.004, rad[i] * 0.30)))
    f.skin(bones, cups(spots, paint(hexes[1], kind="skin", rough=0.25)), sharp=7)
    if wrap:  # strips of cloth, wound a few times and tied
        i0, i1 = (int(t * (n - 1)) for t in wrap); turns = 5.0; m = 120; line = []
        for j in range(m + 1): t = j / m; q = i0 + (i1 - i0) * t; i = int(q); g_ = q - i; d, u, s = frames[i]; a = 6.283 * turns * t; line.append(P[i].lerp(P[i + 1], g_) + (u * math.cos(a) + s * math.sin(a)) * (rad[i] * (1 - g_) + rad[i + 1] * g_ + 0.006 + 0.003 * math.sin(13 * t)))
        i = (i0 + i1) // 2; f.skin(bones, tube(line, [((P[i1] - P[i0]).length / turns * (0.50 + 0.10 * math.sin(j * 0.21)), 0.006) for j in range(m + 1)], paint(TEAM), seg=8, n=1, side=tuple(frames[i][0])), sharp=7); d, u, s = frames[i1]; q = P[i1] - u * rad[i1] * 1.05; f.skin(bones, [tube([q, q + V((x * 0.03, 0.0, -0.05)) - u * 0.03, q + V((x * 0.05, 0.02, -0.14)) - u * 0.03, q + V((x * 0.04, 0.03, -0.22)) - u * 0.02], [(0.014, 0.010), (0.026, 0.004), (0.030, 0.004), (0.022, 0.003)], paint(TEAM), seg=8, n=3) for x in (-1, 1)], ball(q, 0.024, paint(TEAM)), sharp=7)


def kraken_body(P):
    """A soft sack that sags behind two raised eyes."""
    M = mirror(P); d = pool(egg(M, (0, 0, 50), (27, 25, 19)), egg(M, (0, -9, 62), (22, 20, 17)), k=9); d = melt(d, limb(M, [(0, 6, 64), (0, 26, 84), (0, 48, 97), (0, 67, 94)], (22, 27, 25, 15)), 9); d = melt(d, limb(M, [(8, -20, 73), (15, -21, 77), (21, -10, 74)], (3.4, 5.4, 3.6)), 3.5)
    q = np.linalg.norm(M - np.array((16.0, -24.5, 69.5), np.float32), axis=1); u = np.array((0.62, -1, 0.05), np.float32); u /= np.linalg.norm(u); away = (M - np.array((16.0, -24.5, 69.5), np.float32)) @ u; d = melt(d, q - 7.0, 3.0); d = np.maximum(d, -np.maximum(q - 6.6, 1.6 - away)); d = np.maximum(d, -(q - 5.55)); far = np.clip((q - 7.5) / 3, 0, 1)
    return d - 0.9 * far * np.maximum(0, mottle(P, 9, 2) - 0.25) - 0.5 * far * np.abs(mottle(P, 22, 5)) + 0.35 * np.exp(-((q - 8.2) / 0.5) ** 2)


def kraken_spawn(v):
    """Only a young one, says the priest. Six arms on land, more below."""
    w = "abcd".index(v); hexes = ((0x7e3e3c, 0xd8b098, 0x4a1c24), (0x5a4468, 0xc8b0c0, 0x33223f), (0x8a5838, 0xdcc0a0, 0x56301e), (0x7e3e3c, 0xd8b098, 0x4a1c24))[w]; z = 0.52
    J = dict(trunk=(0, 0.0, z), waist=(0, 0.14, z + 0.18), tail=(0, 0.66, z + 0.42), neck=(0, -0.10, z + 0.06), nose=(0, -0.34, z), jaw=(0.03, -0.26, z - 0.10), shoulder=(0.17, -0.18, z - 0.04), elbow=(0.52, -0.36, z + 0.36), wrist=(0.44, -0.72, z + 0.62), tip=(0.36, -0.84, z + 0.74)); L = [((0.20, -0.08, z - 0.10), (0.62, -0.30, z + 0.10), (0.84, -0.62, 0.05)), ((0.22, 0.08, z - 0.10), (0.68, 0.16, z + 0.12), (1.02, 0.30, 0.05)), ((0.14, 0.18, z - 0.10), (0.44, 0.54, z + 0.06), (0.62, 0.94, 0.05))]
    f = Body(Crawler(J, L)); f.w = w; f.size = 1.60; g = f.rig
    V_, F_, _ = sculpt(kraken_body, (-42, -44, 26), (42, 86, 126), 0.9 if kit.fine else 1.8, ("kraken", 2)); a, b, c = (linear(h) for h in hexes); C = a + (c - a) * np.clip(mottle(V_, 15, w) * 0.9 + 0.15, 0, 0.9)[:, None]; C = C + (b * 0.8 - C) * (0.55 * np.clip(mottle(V_, 7, w + 7) - 0.75, 0, 1))[:, None]; C = C + (b - C) * np.clip((46 - V_[:, 2]) / 12, 0, 1)[:, None]; q = np.linalg.norm(np.abs(V_ * (1, 0, 0)) + V_ * (0, 1, 1) - (16.0, -24.5, 69.5), axis=1); C = C + (linear(0x140a0c) - C) * np.exp(-np.maximum(q - 6.3, 0) * 1.4)[:, None]
    f.skin(["trunk", "belly", "muzzle"], solid(V_ * 0.01, F_, paint(0xffffff, kind="skin", tint=True, rough=0.16, grain=0.4), tint=np.clip(C, 0, 1)), sharp=5); f.on("muzzle", [eye_ball((x * 0.160, -0.245, 0.695), 0.0555, (x * 0.62, -1, 0.05), 0xc89a38, slit=True) for x in (-1, 1)], tube([(0.21, -0.10, 0.60), (0.32, -0.16, 0.57), (0.36, -0.20, 0.57)], [0.055, 0.045, 0.040], paint(hexes[0], kind="skin", rough=0.2), seg=14))
    beak = paint(0x1c1412, kind="bone", rough=0.25); [f.on(f"jaw{s}", tube([(x * 0.05, -0.20, 0.46), (x * 0.055, -0.29, 0.43), (x * 0.012, -0.33, 0.37)], [0.040, 0.034, 0.004], beak, seg=14)) for s, x in (("L", 1), ("R", -1))]
    for i, (h, kn, e) in enumerate(L):
        for s, x in (("L", 1), ("R", -1)):
            h_, k_, e_ = (V((p[0] * x, p[1], p[2])) for p in (h, kn, e)); out = (e_ - h_); out.z = 0; out.normalize(); side = V((-out.y, out.x, 0)) * (1 if (i + (x > 0)) % 2 else -1); g.hang(f"curl{i}{s}", f"lo{i}{s}", tuple(e_), tuple(e_ + out * 0.30 + side * 0.16), 60, 5, 0.0); m = h_.lerp(k_, 0.55) + V((0, 0, 0.10)); low_ = k_.lerp(e_, 0.6) + V((0, 0, -0.10)); arm_of(f, [h_ - out * 0.10, h_ + out * 0.06, m, k_ + V((0, 0, 0.02)), low_, e_ + V((0, 0, 0.0)), e_ + out * 0.18 + side * 0.03 - V((0, 0, 0.01)), e_ + out * 0.32 + side * 0.13, e_ + out * 0.30 + side * 0.27 + V((0, 0, 0.02)), e_ + out * 0.18 + side * 0.28 + V((0, 0, 0.05)), e_ + out * 0.15 + side * 0.19 + V((0, 0, 0.06))], 0.125 - 0.008 * i, ["trunk", f"up{i}{s}", f"lo{i}{s}", f"curl{i}{s}"], hexes, wrap=(0.31, 0.43), seed=i * 2 + (x > 0))
    for s, x in (("L", 1), ("R", -1)):
        S, E, W, T = (V((J[n][0] * x, *J[n][1:])) for n in ("shoulder", "elbow", "wrist", "tip")); g.hang(f"whip{s}", f"hand{s}", tuple(T), tuple(T + V((-x * 0.10, -0.12, 0.22))), 40, 4, 0.0); arm_of(f, [S + V((0, 0.10, -0.02)), S, S.lerp(E, 0.55) + V((x * 0.06, 0, -0.04)), E, E.lerp(W, 0.5) + V((x * 0.03, 0, 0.03)), W, T, T + V((-x * 0.05, -0.10, 0.14)), T + V((-x * 0.14, -0.12, 0.23)), T + V((-x * 0.25, -0.10, 0.20)), T + V((-x * 0.25, -0.08, 0.11)), T + V((-x * 0.17, -0.09, 0.09))], 0.110, ["trunk", f"arm{s}", f"fore{s}", f"hand{s}", f"whip{s}"], hexes, (0, -0.4, -1), seed=9 + x)
    # A harness of rope with a broad cloth round the sack: every point is found on its skin.
    c0 = np.array((0, 20.0, 78.0)); ax = np.array((0, 0.72, 0.60)); ax /= np.linalg.norm(ax); u = np.array((1.0, 0, 0)); o_ = np.cross(ax, u); reach = np.linspace(12, 46, 120); K = 72
    def skin_at(h, q, off): d = u * math.cos(q) + o_ * math.sin(q); line = c0 + ax * h + d * reach[:, None]; r = kraken_body(line.astype(np.float32)); i = int(np.argmax(r > 0)); return V((line[i] + d * off) * 0.01)
    hs = np.linspace(-7, 7, 7); o = mesh([skin_at(h + 1.2 * math.sin(3 * q), q, 1.2 + 0.35 * math.sin(5 * q + h) + 0.3 * math.sin(h * 1.3 + 2 * q)) for h in hs for q in np.linspace(0, 6.283, K, endpoint=False)], [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(6) for j in range(K)], paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.010; f.on("belly", o)
    f.on("belly", [engines.rope([tuple(skin_at(h + 1.2 * math.sin(3 * q), q, 2.2)) for q in np.linspace(0, 6.283, 40)], 0.013) for h in (-7.5, 7.5)], [engines.rope([tuple(skin_at(h, q + 0.12 * math.sin(h), 1.6)) for h in np.linspace(8, 26, 7)], 0.010) for q in np.linspace(0.3, 6.0, 7)], [ball(skin_at(-7.5, q, 3.0), 0.024, bead(0xe8dcc8)) for q in np.linspace(0, 6.283, 13)[:-1]]); g.hang("rag", "belly", (0.0, 0.42, 0.66), (0.0, 0.62, 0.30), 18, 3, 0.4); f.on("rag", [mesh([V((x0 + 0.075 * (u_ - 0.5) * 2, 0.40 + 0.22 * t + 0.015 * math.sin(6 * u_ + 4 * t), 0.66 - 0.42 * t)) for t in np.linspace(0, 1, 8) for u_ in np.linspace(0, 1, 6)], [(i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j) for i in range(7) for j in range(5)], paint(TEAM)) for x0 in (-0.12, 0.10)])
    f.moves, f.guard = scuttle(dict(handR=(-0.44, -0.66, z + 0.50), handL=(0.44, -0.62, z + 0.58), haftR=(0.2, -0.5, 1), haftL=(-0.2, -0.5, 1), elbowR=(-1, 0.1, 0.4), elbowL=(1, 0.1, 0.4)), "stab", 0.13, 0.08, 1.0, -0.16); stab = f.moves["attack"]; lunge = lambda t, *v: float(np.interp(t * 8, (0, 2, 3, 4, 5, 8), (0, *v, 0))); f.moves["attack"] = lambda t: moves.shift(stab(t), trunk=(0, lunge(t, 0.16, 0.10, -0.30, -0.32), lunge(t, 0.12, 0.14, -0.08, -0.10)), tilt=(lunge(t, -12, -14, 14, 15), 0, 0)); fall = f.moves["die"]; f.moves["die"] = lambda t: fall(float(np.interp(6 * t, (0, 1, 2, 3, 4, 6), (0, 0.17, 0.25, 0.34, 0.50, 1)))); return f  # it rolls over, it does not flip


solo = lambda lens, look, pose, turn_, at=(0, 0, 0), high_=1.62: {**reef({}, {}, {}), "lens": lens, "look": look, "from": (0.0, -8.0, high_), "who": [("a", pose, turn_, at)]}
drowners.card = reef(dict(handR=(-0.36, -0.50, 1.22), handL=(0.34, -0.52, 1.10)), {}, {}, look=(0.0, -0.1, 1.24)); urchin_guard.card = reef(dict(handR=(-0.46, -0.24, 1.16), haftR=(-0.10, 0.08, 1), handL=(0.32, -0.38, 0.94), shield=(0.1, -1, 0.05)), dict(haftR=(-0.06, 0.12, 1)), dict(haftR=(-0.02, 0.12, 1)), close=0.156); lantern_witches.card = reef(dict(handR=(-0.28, -0.44, 1.22), handL=(0.28, -0.46, 1.14), draw=(0, 1, 0)), {}, {}, look=(0.0, -0.1, 1.32)); eel_priests.card = reef(dict(handR=(-0.24, -0.46, 1.24), handL=(0.42, -0.32, 1.10), draw=(0, 1, 0)), {}, {}, look=(0.0, -0.1, 1.52), lens=140)
crab_knights.card = {"team": CARD, "lens": 96, "look": (0.0, -0.1, 0.70), "from": (0.0, -6.8, 2.6), "close": 0.155, "who": [("a", dict(handR=(-0.62, -0.42, 0.74), handL=(0.40, -0.46, 0.60), bite=(10, 0, 0)), 14, (0.0, -0.45, 0)), ("b", {}, -12, (-0.80, 0.80, 0)), ("c", {}, 44, (0.80, 0.95, 0))]}
ray_gliders.card = {**solo(76, (0.0, 0, 1.15), {}, 0), "from": (0.0, -8.0, 1.55), "look": (-0.06, 0, 1.36), "lens": 90, "who": [("a", dict(trunk=(0, 0, 0.46), wing=(-6, -4, 2), tilt=(14, -14, 0), bite=(8, 0, 0)), 26, (0.06, -0.5, 0)), ("b", dict(trunk=(0, 0, 1.05), wing=(16, 10, 4), tilt=(2, -10, 0)), -26, (-0.75, 1.9, 0))]}
turtle_mortar.card = {**solo(84, (0.05, 0, 1.06), dict(crane=(-16, 0, -14)), 30, (0.04, 0.3, 0), 1.9), "close": 0}; kraken_spawn.card = solo(64, (0.0, 0, 1.08), dict(handR=(-0.62, -0.50, 1.10), handL=(0.66, -0.46, 1.20), bite=(16, 0, 0)), 16, (0, 0.3, 0), 1.9)
UNITS = (drowners, crab_knights, urchin_guard, lantern_witches, ray_gliders, turtle_mortar, eel_priests, kraken_spawn)
