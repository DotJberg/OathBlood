"""The second eight of the undead: the king who remembers everyone, his cavalry and his dogs, what throws and what tolls, and the living who tidy up behind them."""
from undead import *
from rig import Steed, Mounted
from mounts import HORSE, quad_body, blanket, tack, mane_, tail, hunt, ride, clear_of
from engines import balk, wheel, oak, rope, coil, serve, MANGONEL, WHEELS
from horde import GIANT


def cold_fire(glow=2.4): return burning(0x7fd8d0, glow)


# ------------------------------------------------------------------ beasts of bone

HEAP4 = dict(trunk=(0.0, 0.05, 0.19, 12), crest0=(0.02, -0.66, 0.06, 20), crest1=(0.12, -0.84, 0.06, 60), muzzle=(-0.14, -0.98, 0.11, -32), mouth=(0.24, -1.02, 0.045, 50), qfL=(0.24, -0.40, 0.05, 70), qfR=(-0.34, -0.36, 0.05, 130), qcL=(0.46, -0.56, 0.035, 20), qcR=(-0.48, -0.52, 0.035, 200), qhL=(0.54, -0.74, 0.04, 0), qhR=(-0.52, -0.76, 0.04, 30),
             qtL=(0.28, 0.36, 0.06, 60), qtR=(-0.24, 0.42, 0.06, 140), qgL=(0.50, 0.18, 0.045, 100), qgR=(-0.46, 0.20, 0.045, 170), qkL=(0.60, 0.46, 0.035, 30), qkR=(-0.54, 0.50, 0.035, 250), qbL=(0.66, 0.66, 0.04, 80), qbR=(-0.62, 0.70, 0.04, 200))


class DeadSteed(Loose, Steed):
    """A beast of bones by itself. Its last bones wag: the control `fan` turns them."""
    piles = ((HEAP4, "trunk", (0, 0)),)
    def solve(self, c):
        out = super().solve(c)
        if "wag" in self.bones: (T, p), h = out["trunk"], self.bones["wag"][1]; out["wag"] = (T @ rig_.turn(*c.get("fan", (0, 0, 0))), p + T @ (h - self.bones["trunk"][1]))
        return out


class DeadRider(Loose, Mounted): piles = ((HEAP4, "trunk", (0, 0)), (HEAP, "trunk", (0.30, 0.10)))


def beast_skull(long=1.0, fang=0.0):
    """The skull of a horse, or of a hound with `fang`: the hinge of the neck at 0, the nose along -Y, in centimetres. Returns skull, jaw and teeth; the jaw comes second."""
    L = long; key = (long, fang)
    def top(P):
        M = mirror(P); d = pool(egg(M, (0, -6, 0.5), (5.6, 9.0, 5.8)), limb(M, [(0, -11, -0.5), (0, -24 * L, -2.0), (0, -38 * L, -4.0), (0, -42 * L, -5.0)], (5.6, 4.0, 3.0, 2.4), flat=((1, 0, 0), 0.80)), k=3.0); d = melt(d, limb(M, [(2.2, -8.0, 3.2), (5.6, -10.5, 2.4), (6.0, -14.0, -1.0), (4.0, -20.0 * L, -3.4)], (1.1, 1.0, 1.1, 1.0)), 1.0); d = carve(d, egg(M, (6.0, -11.6, 0.6), (2.6, 2.7, 2.5)), 0.5); d = carve(d, egg(M, (1.6, -40 * L, -2.2), (1.4, 6.5 * L, 1.5), (0, 0, 6)), 0.5); return melt(d, egg(M, (0, 1.2, 2.0), (3.0, 3.0, 2.6)), 1.5)
    def low(P): M = mirror(P); return pool(limb(M, [(4.8, -3.0, -2.6), (4.8, -6.0, -8.8), (3.6, -13.0, -9.6)], (1.1, 1.9, 1.5), flat=((1, 0, 0), 0.6)), limb(M, [(3.6, -13.0, -9.4), (2.4, -24.0 * L, -8.4), (0.9, -38.0 * L, -8.6)], (1.5, 1.25, 1.15)), k=0.8)
    def tint(P): deep = np.clip(1.25 - np.minimum(egg(mirror(P), (4.9, -11.6, 0.6), (2.2, 2.5, 2.3)), egg(mirror(P), (0.9, -39 * L, -2.6), (1.0, 5.6 * L, 1.0))) * 1.6, 0, 1); n = np.array([noise.noise(V(p * 0.2)) for p in P]); return np.clip(np.array(heads.linear(BONE[1])) * (1.05 + 0.3 * n[:, None]) * (1 - 0.93 * deep[:, None]), 0, 1)
    h = 0.24 if kit.fine else 0.5; ivory = paint(0xd8c8a0, kind="bone"); V_, F_, C_ = clay.sculpt(top, (-8, -48 * L, -10), (8, 6, 8), h, ("beast skull", key), tint); V2, F2, _ = clay.sculpt(low, (-8, -44 * L, -13), (8, 1, 0), h, ("beast jaw", key)); teeth = lambda z, up: [ball((x * np.interp(y, (-34 * L, -14), (1.2, 3.0)), y, z(y)), (0.55, 0.75, 0.9), ivory) for x in (-1, 1) for y in np.linspace(-26 * L, -14, 6)] + ([ball((x, -(40.5 if up else 38.4) * L, z(-40)), (0.42, 0.45, 0.85), ivory) for x in (-1.2, -0.4, 0.4, 1.2)] if not fang else [spike((x * 1.9, -36.0 * L, z(-36)), (0, 0, -1 if up else 1), fang, 0.62, ivory) for x in (-1, 1)])
    return [solid(V_, F_, paint(0xffffff, kind="bone", tint=True), tint=C_)], [solid(V2, F2, old_bone(1))], teeth(lambda y: -4.9 - 0.02 * (y + 14) * -1, True), teeth(lambda y: -7.4, False)


def bone_beast(f, w=0, girth=1.0, thick=1.0, skull_=1.0, long=1.0, fang=0.0, hoof=True, eyes=COLD, barrel=0.80):
    """All bones of a four-legged beast on the joints of its Steed."""
    s = f.rig.steed if hasattr(f.rig, "steed") else f.rig; J = s.J; mat = old_bone(w); k = thick * (1.0 if kit.fine else 1.2); f.blood = None; T = lambda n, x: V((J[n][0] * x, J[n][1], J[n][2])); top = J["saddle"][2] - 0.035; e, h = J["elbow"], J["hip"]; s.body = lambda P: quad_body(P, J, barrel * girth, 0.8, 0.8)
    way = spline([(0, e[1] - 0.10, top - 0.07), (0, e[1] + 0.12, top - 0.005), (0, (e[1] + h[1]) / 2, top - 0.035), (0, h[1] - 0.02, top - 0.015), (0, J["tail"][1], J["tail"][2] + 0.02)], 14); n = 19
    def vert(p, d, r, high): d = V(d).normalized(); up = V((1, 0, 0)).cross(d); up = -up if up.z < 0 else up; return [tube([p - d * r * 0.8, p + d * r * 0.8], [r, r * 0.92], mat, seg=10, n=2), tube([p + up * r * 0.6, p + up * (r + high)], [(r * 0.30, r * 0.62), (r * 0.24, r * 0.50)], mat, seg=8, side=(1, 0, 0)), tube([p + V((-r * 2.0, 0, 0)), p + V((r * 2.0, 0, 0))], [(r * 0.55, r * 0.28)] * 2, mat, seg=8, side=tuple(d))]
    for i, t in enumerate(np.linspace(0, len(way) - 1.01, n)): a = V(way[int(t)]).lerp(V(way[int(t) + 1]), t % 1); high = 0.055 * k * math.exp(-((i - 2) / 2.6) ** 2) + 0.022 * k; f.on("trunk", vert(a, V(way[int(t) + 1]) - V(way[int(t)]), 0.021 * k, high))
    for bone, a, b, m in (("crest0", J["neck"], J["neck2"], 4), ("crest1", J["neck2"], J["poll"], 4)): a, b = V(a) + V((0, 0.03, 0.05)), V(b) + (V((0, 0.02, 0.03)) if bone == "crest0" else V((0, 0.02, 0.0))); [f.on(bone, vert(a.lerp(b, (i + 0.35) / m), b - a, 0.027 * k * (1.1 - 0.04 * i), 0.020 * k)) for i in range(m)]
    f.on("trunk", vert(V((0, e[1] - 0.12, J["neck"][2] + 0.05)), (0, -1, 0.3), 0.028 * k, 0.03))
    n = 12; y0, y1 = e[1] - 0.03, h[1] - 0.13; low = J["trunk"][2] - (top - J["trunk"][2]) * 0.42
    for i in range(n):
        t = i / (n - 1); y = y0 + (y1 - y0) * t; a = V(way[int(np.argmin([abs(p[1] - y) for p in way]))]); wide = girth * 0.155 * (0.72 + 0.62 * math.sin(math.pi * (0.10 + 0.72 * t))) * (J["hip"][0] / 0.165); deep = (a.z - low) * (1.0 if t < 0.62 else 1.0 - 1.15 * (t - 0.62)); end = 1.0 if t < 0.62 else 0.86 - 0.5 * (t - 0.62)
        for x in (-1, 1): f.on("trunk", tube([(x * wide * math.sin(q) ** 0.75, y + 0.055 * (1 - math.cos(q)) - 0.02, a.z - 0.01 - deep * (1 - math.cos(q)) / 2) for q in np.linspace(0.06, math.pi * end * 0.985, 14)], [(0.0115 * k, 0.0058 * k)] * 14, mat, seg=8, n=2, side=(0, 1, 0)))
    f.on("trunk", tube([(0, y0 - 0.02, low + 0.02), (0, y0 + 0.14, low - 0.006), (0, y0 + (y1 - y0) * 0.60, low + 0.005)], [(0.022 * k, 0.012 * k)] * 3, mat, seg=10, side=(1, 0, 0)))
    for s_, x in (("L", 1), ("R", -1)):
        E, H = T("elbow", x), T("hip", x); point = E + V((0, -0.115, 0.16)) * (J["elbow"][2] / 0.92); up = V((x * 0.055, e[1] + 0.06, top + 0.005)); f.on("trunk", tube([point, point.lerp(up, 0.35) + V((x * 0.03, 0, 0)), up], [(0.018 * k, 0.026 * k), (0.012 * k, 0.050 * k), (0.008 * k, 0.085 * k)], mat, seg=12, n=6, side=(0, 1, 0.2)), shaft(point, E, 0.020 * k, mat)); f.on(f"qf{s_}", shaft(E, T("carpus", x), 0.0185 * k, mat), tube([E + V((0, 0.03, -0.02)), E + V((0, 0.060, 0.045))], [0.014 * k, 0.012 * k], mat, seg=8)); f.on(f"qc{s_}", ball(T("carpus", x), (0.028 * k, 0.026 * k, 0.034 * k), mat), shaft(T("carpus", x) + V((0, 0, -0.02)), T("fetlock", x), 0.0155 * k, mat))
        f.on("trunk", tube([V((x * 0.03, h[1] - 0.06, top + 0.0)), V((x * h[0] * 0.95, h[1] - 0.10, top - 0.03)), H], [(0.012 * k, 0.045 * k), (0.012 * k, 0.040 * k), (0.022 * k, 0.026 * k)], mat, seg=12, n=6, side=(0, 0.5, 1)), tube([H, H + V((-x * 0.03, 0.16, 0.05)) * (h[2] / 1.08)], [0.022 * k, 0.018 * k], mat, seg=10)); f.on(f"qt{s_}", shaft(H, T("stifle", x), 0.0215 * k, mat, 1.1), ball(T("stifle", x) + V((0, -0.026 * k, 0.0)), 0.021 * k, mat)); f.on(f"qg{s_}", shaft(T("stifle", x), T("hock", x), 0.0185 * k, mat)); f.on(f"qk{s_}", tube([T("hock", x) + V((0, 0.012, 0)), T("hock", x) + V((0, 0.052, 0.050))], [0.020 * k, 0.014 * k], mat, seg=10), shaft(T("hock", x), T("fetlock2", x), 0.0165 * k, mat))
        for b, p, q in ((f"qh{s_}", "fetlock", "hoof"), (f"qb{s_}", "fetlock2", "hoof2")):
            p, q = T(p, x), T(q, x)
            if hoof: f.on(b, shaft(p, q + V((0, 0.01, 0.045)), 0.0150 * k, mat), loft([[V((q.x + math.cos(a) * 0.050 * w_, q.y + 0.010 + math.sin(a) * 0.060 * w_ - 0.03 * (1 - z / 0.09), z)) for a in np.linspace(0, TAU, 20, endpoint=False)] for z, w_ in ((0.0, 1.10), (0.045, 0.98), (0.088, 0.80))], paint(0x3a3026, kind="bone", rough=0.5)))
            else: f.on(b, ball(p, 0.020 * k, mat), [tube([p, V((q.x + i * 0.017, q.y + 0.03, 0.035)), V((q.x + i * 0.021, q.y - 0.030 + abs(i) * 0.008, 0.016))], [0.0105 * k, 0.0085 * k, 0.0090 * k], mat, seg=8, n=5) for i in (-1.5, -0.5, 0.5, 1.5)], [spike((q.x + i * 0.021, q.y - 0.038 + abs(i) * 0.008, 0.016), (0, -1, -0.45), 0.030, 0.0065, paint(0x3a3026, kind="bone")) for i in (-1.5, -0.5, 0.5, 1.5)])
    a, b = V(J["poll"]), V(J["nose"]); d = (b - a).normalized(); size = skull_ * 0.0105; m = Matrix.Translation(a + V((0, 0.01, 0.0))) @ V((0, -1, 0)).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(-6), 4, "X") @ Matrix.Scale(size, 4); up, low_, t1, t2 = beast_skull(long, fang); [o.data.transform(m) for o in up + low_ + t1 + t2]; f.on("muzzle", up, t1); f.on("mouth", low_, t2)
    if eyes: f.on("muzzle", [ball(m @ V((x * 4.4, -11.4, 0.7)), 0.0105 if kit.fine else 0.0150, paint(eyes, glow=2.4)) for x in (-1, 1)])
    f.head_at = m; return mat


def withers(f, hex, seed=0):
    """What is left of a horse's mane: thin locks of unequal length, with gaps between them."""
    if not kit.fine: return mane_(f, hex, 0.24, seed, each=0.35)
    J = f.rig.steed.J; rnd = random.Random(seed); line = [V(p) for p in spline([V(J["neck"]) + V((0, 0.06, 0.11)), V(J["neck2"]) + V((0, 0.10, 0.05)), V(J["poll"]) + V((0, 0.03, 0.045))], 14)]
    for i, p in enumerate(line):
        if rnd.random() < 0.80: f.skin(["crest0", "crest1", "muzzle"], locks([(p + V((0.004 * x, 0, -0.012)), (x, 0.30, 0.30))  for x in (rnd.choice((1, 1, -1)),)], hair_paint(hex, root=0.7), rnd.uniform(0.10, 0.30), 0.010, 1.5, seed * 40 + i, 0.10, 170, 0.00055, 0.90, stray=0.22, wave=0.018), whole=True)
    f.on("muzzle", locks([(line[-1] + V((x, -0.04, -0.035)), (4 * x, -0.9, 0.35)) for x in (-0.012, 0.012)], hair_paint(hex, root=0.7), 0.15, 0.009, 1.2, seed + 3, 0.10, 170, 0.00055, 0.9, stray=0.2, wave=0.012))


def dead_riders(v):
    """They fell in the first war of the pact, and their horses would not go home without them."""
    f, w = dead(v, skirt=(0.97, 0.66), rig=DeadRider(R.HUMAN, Steed(HORSE))); f.size = 0.80; g = f.rig; m, team = rust(), paint(TEAM); bone_beast(f, w + 1, barrel=1.12); withers(f, 0x4a4036, w); tail(f, hair_paint(0x4a4036), 0.75, 0.7); n = len(f.ties); blanket(f, team, 2.2, 0.60, 0.50); [moths(faded(o, 0.88, seed=w), 0.03, 0.55, w) for o, *_ in f.ties[n:]]; tack(f, leather(0x4a3626))
    skeleton(f, w, snug=0.84); n = len(f.ties); coat(f, mail(0x6a5a50), 0.70, 0.90, 5 + w, fold=0.5, rag=0.03); rotten(f, n, 0.08, 0.45, w); f.skin(["pelvis", "spine"], *belt(0.975, 0.164, 0.132, leather(0x4a3322))); shoulders(f, m, 0.96, 2); [f.on(f"shin{s}", tube([joint(f, f"shin{s}").lerp(joint(f, f"foot{s}"), t) + V((0, -0.006, 0)) for t in (0.04, 0.45, 0.90)], [0.056, 0.052, 0.038], m, seg=20, n=4, round_ends=False)) for s in "LR"]
    n = len(f.ties); cape(f, team, 0.60, 0.34, 3 + w); moths(faded(f.ties[n][0], 0.86, seed=w + 3), 0.03, 0.65, w); h = skull(f, w, gape=(6, 3, 8, 5)[w]); wear(f, h, helm("spangen", m, dark_rust(), rim=3.2)); pinion = lambda x: [tube([(x * 8.0, 1.0 + i * 1.5, 7.0 - 0.6 * i), (x * (11.0 + i * 0.7), 3.0 + i * 2.2, 14.0 - i * 1.2), (x * (11.5 + i * 1.6), 6.0 + i * 3.0, 22.0 - i * 3.4)], [(0.3, 1.1), (0.35, 1.7), (0.1, 0.4)], paint((0x6a6258, 0x575048, 0x7a7064)[i % 3], kind="feather"), seg=8, n=6, side=(0, 1, 0)) for i in range(4)]; wear(f, h, pinion(1), pinion(-1), [ball((x * 8.3, 1.8, 6.6), (1.0, 2.2, 1.8), dark_rust()) for x in (-1, 1)])
    f.on("handR", held(g, "R", sword(0.94, 0.050, 0.11, metal=paint(0x9a8a7c, metal=True, rough=0.65), trim=dark_rust()), 1.25, roll=90)); f.trail = blade_line(g, "R", 0.45, 1.00); base = dict(handR=(-0.46, -0.20, 1.16), haftR=(-0.52, 0.10, 1), handL=(0.16, -0.40, 1.08), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(6, 0, 0), head=(2, 0, 10)); f.moves, f.guard = ride(base); f.moves["attack"] = clear_of(f.moves["attack"]); return crumble(f, f.guard)


HOUND = dict(trunk=(0, 0.02, 0.78), saddle=(0, -0.06, 0.985), neck=(0, -0.46, 0.92), neck2=(0, -0.60, 1.08), poll=(0, -0.70, 1.22), nose=(0, -1.06, 1.13), jaw=(0, -0.76, 1.16), tail=(0, 0.52, 0.90), elbow=(0.105, -0.36, 0.64), carpus=(0.105, -0.39, 0.34), fetlock=(0.102, -0.37, 0.10), hoof=(0.102, -0.44, 0.03), hip=(0.115, 0.38, 0.80), stifle=(0.130, 0.22, 0.56), hock=(0.120, 0.52, 0.34), fetlock2=(0.115, 0.46, 0.10), hoof2=(0.115, 0.38, 0.03))


heads.KIN["barrow"] = (0.8, {})  # the living who dig and carry: how far they differ, near by


def old_collar(f, w, top, low, wide=0.099):
    """A strap made for a dog with a neck. The neck went, so it slipped down to the lowest bone of it and hangs there: thin leather, cracked and a little twisted, with its buckle, its last holes and what is left of its spikes. `top`: where it lies on the bone; `low`: where its weight pulls it."""
    rnd = random.Random(w + 11); T, B = V(top), V(low); mid = (T + B) / 2; up = (T - B) / 2; hide = paint((0x84553a, 0x6c4a36, 0x8a6040, 0x755038)[w], kind="leather", grain=1.0, rough=0.86); iron, dull = paint(0x948c82, metal=True, rough=0.50), paint(0xa88a4c, metal=True, rough=0.52); lean = V((math.sin(0.16 * (-1) ** w), 0, 0)); fwd = up.cross(V((1, 0, 0))).normalized(); fwd = -fwd if fwd.y > 0 else fwd; bk = (2.15, 4.0, 2.4, 3.9)[w]; half = 0.032
    def at(q, off=0.0, side=0.0):  # `q`: round the loop from its top; `off`: out of it; `side`: across the strap
        x = V((1, 0, 0)) + lean * 0.5; r_ = wide * (1 - 0.03 * math.cos(q)); c = mid + up * math.cos(q) + x * (r_ * math.sin(q)) + lean * 0.030 * (1 - math.cos(q)); o = (up.normalized() * math.cos(q) * r_ + x * math.sin(q) * up.length).normalized(); tw = 0.20 * math.sin(q * 1.5 + w) + 0.10 * math.sin(3 * q); d = fwd * math.cos(tw) + o * math.sin(tw); return c + o * (off + 0.0025 * noise.noise(V((q * 1.7, w, 0)))) + d * side, o, d
    n, m = (150, 9) if kit.fine else (60, 4); end = 6.283 + 0.62; P = []
    for i in range(n + 1):
        u = end * i / n; over = 0.0095 * min(1, max(0, (u - 5.95) / 0.30)) + 0.05 * max(0, u - 6.45) ** 1.6; taper = 1 - 0.55 * max(0, (u - end + 0.16) / 0.16) ** 2
        for j in range(m): y = -1 + 2 * j / (m - 1); P.append(at(bk + u, over - 0.0012 * y * y, half * y * taper * (1 + 0.10 * noise.noise(V((u * 9, y * 2, w))) * (abs(y) == 1)))[0])
    o = mesh(P, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)], hide); k = o.modifiers.new("t", "SOLIDIFY"); k.thickness, k.offset = 0.0085 if kit.fine else 0.010, 0.0; out = [o]
    def flat_ring(q, off, a, b, th): c, o_, d = at(q, off); t = o_.cross(d); return tube([c + t * (a * math.copysign(abs(math.cos(z)) ** 0.5, math.cos(z))) + d * (b * math.copysign(abs(math.sin(z)) ** 0.5, math.sin(z))) for z in np.linspace(0, TAU, 33)], [th] * 33, iron, seg=8, n=1)
    out += [flat_ring(bk + 0.02, 0.0100, 0.021, half + 0.009, 0.0045)]; c, o_, d = at(bk + 0.02, 0.013); t = o_.cross(d); t = t if (at(bk + 0.2)[0] - c).dot(t) > 0 else -t; out.append(tube([c - t * 0.021, c + o_ * 0.004, c + t * 0.026], [0.0036, 0.0036, 0.0028], iron, seg=8, n=5)); z0 = bk + 0.27; out.append(tube([at(z0, 0.0175, y)[0] for y in np.linspace(-half - 0.003, half + 0.003, 7)] + [at(z0, -0.0065, y)[0] for y in np.linspace(half + 0.003, -half - 0.003, 7)] + [at(z0, 0.0175, -half - 0.003)[0]], [(0.0065, 0.0022)] * 15, hide, seg=8, n=1, side=tuple(o_.cross(d))))  # buckle, tongue, and the loop that holds the free end
    for q in (0.36, 0.44, 0.52): c, o_, d = at(bk + q, 0.0135 + 0.05 * max(0, q - 0.167) ** 1.6); out.append(tube([c - o_ * 0.001, c + o_ * 0.0012], [0.0048, 0.0048], paint(0x140e0a), seg=12, n=1, round_ends=False))
    spots = [q for q in np.linspace(0.75, 5.53, 7) + [rnd.uniform(-0.11, 0.11) for _ in range(7)] if not -0.25 < (q - bk) % TAU < 0.80 and abs(q - math.pi) > 0.20]; gone, bent = rnd.sample(range(len(spots)), 2)
    for i, q in enumerate(spots):
        c, o_, d = at(q, 0.0035); out.append(tube([c - o_ * 0.001, c + o_ * 0.0030], [0.0225, 0.0195], dull, seg=24, n=1, round_ends=False))
        if i == gone: out.append(tube([c + o_ * 0.0025, c + o_ * 0.0036], [0.0060, 0.0060], paint(0x140e0a), seg=12, n=1, round_ends=False)); continue
        long_ = 0.066 * rnd.uniform(0.80, 1.12); tip = o_ + d * (0.9 if i == bent else rnd.uniform(-0.12, 0.12)) + V((0, 0, -0.5 if i == bent else 0)); out += [tube([c + o_ * 0.002, c + o_ * 0.006, c + o_ * long_ * 0.55, c + o_ * long_ * 0.55 + tip.normalized() * long_ * 0.5], [0.0150, 0.0125, 0.0072, 0.0012], iron, seg=14, n=5, round_ends=False)] + [ball(c + d * y + o_ * 0.003, 0.0028, iron) for y in (-0.0180, 0.0180)]
    f.on("collar", out); c, o_, d = at(math.pi, 0.004); a = c + V((0, 0, -0.010)); f.on("collar", tube([c - d * 0.010 + V((0, 0, 0.004)), a + V((0, 0, -0.006)) - d * 0.008, a + V((0, 0, -0.006)) + d * 0.008, c + d * 0.010 + V((0, 0, 0.004))], [0.0030] * 4, iron, seg=8, n=6)); ringed = lambda c, r1, r2, th, turned, m_: tube([c + (V((math.sin(z), 0, 0)) if turned else V((0, math.sin(z), 0))) * r1 + V((0, 0, r2 * math.cos(z))) for z in np.linspace(0, TAU, 25)], [th] * 25, m_, seg=8, n=1)
    hook = a + V((0, 0, -0.006)); f.rig.hang("tag", "collar", tuple(hook), tuple(hook + V((0, 0, -0.08))), 55, 4, 3.0); g_ = hook + V((0, 0, -0.013)); f.on("tag", ringed(g_, 0.011, 0.014, 0.0022, False, iron)); m_ = g_ + V((0, 0, -0.013 - 0.036)); face = lambda x, z, y=-0.0036: m_ + V((x, y, z))
    f.on("tag", tube([m_ + V((0, 0.0032, 0)), m_ + V((0, 0.0022, 0)), m_ + V((0, -0.0022, 0)), m_ + V((0, -0.0032, 0))], [0.0315, 0.0340, 0.0340, 0.0315], dull, seg=30, n=1, round_ends=False), ringed(m_ + V((0, 0, 0.036)), 0.0050, 0.0050, 0.0019, True, dull)); dark = paint(0x1c140c); f.on("tag", [ball(face(x * 1.4, z * 1.4), (rx * 1.4, 0.0008, rz * 1.4), dark) for x, z, rx, rz in ((0, -0.0060, 0.0082, 0.0066), (-0.0105, 0.0030, 0.0030, 0.0042), (-0.0040, 0.0090, 0.0030, 0.0044), (0.0040, 0.0090, 0.0030, 0.0044), (0.0105, 0.0030, 0.0030, 0.0042))])  # a paw, scratched into it
    c, o_, d = at((3.72, 2.56, 3.70, 2.60)[w], 0.0055); hook = c + V((0, 0, -0.018)); f.on("collar", tube([c - d * 0.006, c + o_ * 0.006 + V((0, 0, -0.018)), c + d * 0.006], [0.0028] * 3, iron, seg=8, n=6)); f.rig.hang("links", "collar", tuple(hook), tuple(hook + V((0, 0, -0.10))), 40, 4, 3.0); step_ = 0.0225
    for i in range(3 + w % 2): p_ = hook + V((0, 0, -0.012 - step_ * i)); f.on("links", ringed(p_, 0.0105, 0.0165, 0.0038, i % 2 == 0, dark_rust()))
    p_ = hook + V((0, 0, -0.012 - step_ * (3 + w % 2))); f.on("links", tube([p_ + V((0.0088 * math.sin(z) * (1 + 0.5 * (z > 3)), 0, 0.0150 * math.cos(z))) for z in np.linspace(-0.6, 3.5, 14)], [0.0029] * 14, dark_rust(), seg=8, n=1))  # the last link gave way


def barrow_hounds(v):
    """The king's hunting dogs, down to the bones and still good dogs."""
    w = "abcd".index(v); g = DeadSteed(HOUND); g.spread, g.seed = 0.72, w; f = Body(g); f.w = w; f.size = 0.92; J = g.J; g.bones["wag"] = ("trunk", J["tail"], J["tail"] + (0, 0.2, 0.2)); mat = bone_beast(f, w, 0.92, 0.86, 0.80, 0.86, 3.2, False); team, gd = paint(TEAM), old_gold(); t = V(J["tail"]) + V((0, 0.0, 0.02)); way = spline([t, t + V((0, 0.13, 0.05)), t + V((0, 0.25, 0.18)), t + V((0, 0.28, 0.36)), t + V((0, 0.22, 0.50))], 6)
    f.on("wag", [tube([V(p), V(p) + (V(q) - V(p)) * 0.72], [0.0150 * (1 - 0.55 * i / len(way)), 0.0135 * (1 - 0.55 * i / len(way))], mat, seg=8, n=2) for i, (p, q) in enumerate(zip(way[::2], way[1::2] if len(way) % 2 == 0 else way[2::2]))]); [f.on("wag", tube([V(way[i]), V(way[i + 1])], [0.0085, 0.0085], mat, seg=6)) for i in range(len(way) - 1)]
    n = len(f.ties); blanket(f, team, 2.0, 0.26, 0.24); [moths(faded(o, 0.90, seed=w), 0.02, 0.5, w) for o, *_ in f.ties[n:]]; top = (0, -0.428, 1.080); g.hang("collar", "trunk", top, (0, -0.540, 0.826), 70, 7, 0.0, limit=7); old_collar(f, w, top, (0, -0.540, 0.826))
    m, base = hunt("bite", 0.36, 0.78, 0.17, 1.55, dict(crane=(4, 0, 0), nod=(4, 0, 0))); f.moves, f.guard = m, base; still = m["idle"]; go = m["walk"]; m["idle"] = lambda t: {**still(t), "fan": (0, 0, 30 * math.sin(2 * TAU * t)), "nod": (2, 0, 9 * math.sin(TAU * t))}; m["walk"] = lambda t: {**go(t), "fan": (-18, 0, 10 * math.sin(TAU * t))}; blow = moves.amend(m["hit"], {0: dict(trunk=(0, 0.14, -0.10), tilt=(-10, 8, 0), crane=(-22, 0, 24), nod=(-10, 0, 14))}, 3); m["hit"] = blow; m["die"] = lambda t: {**blow(min(1, t) * 0.45), "off": (min(1.0, max(0.0, (t - 0.06) / 0.55)), 0, 0)}; return f


# ------------------------------------------------------------------ what throws and what tolls

class DeadCrew(Loose, Crewed): pass


def lashing(p, axis, r, thick=0.012): d = V(axis).normalized() * 0.05; return coil(V(p) - d, V(p) + d, r, 5, thick)


def skull_thrower(v):
    """It throws what is at hand, and what is at hand laughs on the way."""
    w = "abcd".index(v); k = 1.30; g = DeadCrew(R.HUMAN, {n: tuple(np.array(p) * k) for n, p in MANGONEL.items()}, {n: tuple(np.array(p) * k) for n, p in WHEELS.items()}); g.skirt_span, g.build = (0.97, 0.62), (1.0, 1.0, 0.0); panels(g, 0.97, 0.62, 0.17, 0.135); f = Body(g); f.w = g.seed = w; f.size = 0.90; team = paint(TEAM); b0, b1, b2 = old_bone(0), old_bone(1), old_bone(3); big = lambda a, b, r=0.045, m=b0: shaft(V(a) * k, V(b) * k, r * k, m, 1.15); cord = paint(0x8a7448, kind="leather", grain=0.8)
    for x in (-0.25, 0.25): f.on("frame", big((x, -0.76, 0.36), (x, 0.84, 0.36), 0.048, b1), big((x, -0.66, 0.40), (x, -0.27, 0.95), 0.030, b2)); f.on("post", big((x, -0.06, 0.40), (x, -0.24, 1.10), 0.042, b0), [coil(V((x, -0.24, 1.00)) * k, V((x, -0.24, 1.10)) * k, 0.062 * k, 4, 0.014)])
    f.on("frame", [big((-0.36, y, 0.34), (0.36, y, 0.34), 0.038, b2) for y in (-0.60, 0.70)], [tube([V((-0.40, y, 0.30)) * k, V((0.40, y, 0.30)) * k], [0.028 * k] * 2, oak(1), seg=12, n=1) for y in (-0.46, 0.50)], coil(V((-0.21, 0.02, 0.40)) * k, V((0.21, 0.02, 0.40)) * k, 0.060 * k, 12, 0.021), [coil(V((x, y - 0.04, 0.355)) * k, V((x, y + 0.04, 0.355)) * k, 0.070 * k, 4, 0.013) for x in (-0.25, 0.25) for y in (-0.60, 0.70)])
    f.on("post", big((-0.36, -0.24, 1.10), (0.36, -0.24, 1.10), 0.046, b1), tube([V((-0.15, -0.215, 1.10)) * k, V((0.15, -0.215, 1.10)) * k], [0.078 * k] * 2, leather(0x6b4a30), seg=18)); f.on("beam", shaft(V((0, 0.02, 0.33)) * k, V((0, 0.03, 0.92)) * k, 0.050 * k, b0), shaft(V((0, 0.025, 0.86)) * k, V((0, 0.03, 1.36)) * k, 0.038 * k, b1), coil(V((0, 0.025, 0.82)) * k, V((0, 0.027, 0.98)) * k, 0.062 * k, 6, 0.014))
    c = V((0, -0.03, 1.45)) * k; f.on("beam", [tube([c + V((0.05 * math.sin(q), 0.095, -0.05 * math.cos(q))) * k, c + V((0.13 * math.sin(q), 0.055, -0.13 * math.cos(q))) * k, c + V((0.155 * math.sin(q), -0.03, -0.155 * math.cos(q))) * k, c + V((0.125 * math.sin(q), -0.105, -0.125 * math.cos(q))) * k], [0.015 * k, 0.013 * k, 0.012 * k, 0.005 * k], b2, seg=10, n=6) for q in np.linspace(-2.1, 2.1, 8)], ball(c + V((0, 0.085, 0)) * k, (0.085 * k, 0.026 * k, 0.085 * k), leather(0x5a4230)))  # a cup of ribs
    def head_(at_, tilt, j, size, bone): n = len(Head.made); sk = Body(g); h = skull(sk, j, at=(0, 0, 0), size=size, gape=(4, 12, 7, 18)[j % 4], eyes=COLD if bone == "load" else None); parts = [o for o, *_ in sk.ties]; m = Matrix.Translation(V(at_)) @ Matrix.Rotation(math.radians(tilt[2]), 4, "Z") @ Matrix.Rotation(math.radians(tilt[1]), 4, "Y") @ Matrix.Rotation(math.radians(tilt[0]), 4, "X"); [o.data.transform(m) for o in parts]; f.on(bone, parts); del Head.made[n:]  # a card looks at the crew, not at these
    head_(c + V((0, -0.100, 0.0)) * k, (-90, 0, 0), w, 0.0150, "load"); bx, by = 0.0, 0.62  # behind the winch waits a basket of the next ones
    f.on("frame", [tube([V((bx + a * math.cos(q), by + a * 0.72 * math.sin(q), z)) * k for q in np.linspace(0, TAU, 34)], [0.017 * k] * 34, paint((0x9a7a4a, 0x866838)[i % 2], kind="leather", grain=0.8), seg=8, n=1) for i, (z, a) in enumerate(((0.44, 0.17), (0.475, 0.185), (0.51, 0.195), (0.545, 0.205), (0.58, 0.215), (0.61, 0.215)))])
    for i, (x, y, z, *t) in enumerate(((-0.10, 0.58, 0.66, 0, 10, -30), (0.10, 0.60, 0.66, 10, -14, 24), (0.0, 0.72, 0.67, -10, 0, 170), (0.01, 0.62, 0.80, 0, 12, -8))): head_(V((x, y, z)) * k, t, i + w, 0.0125, "frame")
    for n_, c_ in g.wheels.items(): f.on(n_, wheel(0.30 * k, 0.055 * k, 8, c_))
    x = 0.36 * k; f.on("post", tube([(x, -0.24 * k, 1.08 * k), (x, -0.24 * k, 2.06 * k)], [0.016] * 2, b2, seg=8, n=1)); P = [V((x + 0.56 * u, -0.24 * k + 0.10 * u + 0.02 * math.sin(v_ * 7), 2.04 * k - 0.04 * u - 0.62 * v_ * (1 - 0.30 * u) + 0.016 * math.sin(u * 9))) for u in np.linspace(0, 1, 26) for v_ in np.linspace(0, 1, 18)]; o = mesh(P, [(i * 18 + j, i * 18 + j + 1, i * 18 + j + 19, i * 18 + j + 18) for i in range(25) for j in range(17)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.006; f.on("post", moths(faded(o, 0.92, seed=w), 0.04, 0.35, w)); P = [V((x_ * k, (-0.300 - 0.012 * math.sin(20 * x_) * t) * k, (1.10 - 0.40 * t * (1 - 0.35 * abs(math.sin(5 * x_)))) * k)) for t in np.linspace(0, 1, 16) for x_ in np.linspace(-0.27, 0.27, 40)]; o = mesh(P, [(i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j) for i in range(15) for j in range(39)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008; f.on("post", moths(faded(o, 0.92, seed=w + 3), 0.03, 0.4, w))
    skeleton(f, w + 1); f.skin(["pelvis", "spine"], *belt(0.975, 0.160, 0.128, leather(0x4a3322))); o, tie = flap(g, "apron", (0, -0.140, 0.98), 0.165, 0.42, team, 3 + w); f.by(tie, moths(faded(o, 0.88, seed=w), 0.04, 0.5, w)); h = skull(f, w + 1, gape=9); wear(f, h, cap(paint(0x6a5a44))); side = 1.12 if w % 2 == 0 else -0.98; guard = dict(STAND, handR=(-0.30, -0.16, 0.98), handL=(0.28, -0.16, 0.98), haftR=(-0.2, -1, 0.1), haftL=(0.2, -1, 0.1), spine=(4, 0, 0)); return serve(f, guard, (side, 0.52, -40 if side > 0 else 40), (0, 1.36, 0), cocked=-56.0, strain=22.0, thrown=15.0, kick=0.13)


class Hearse:
    """A wagon with something that swings on it and nobody near. Controls as for a machine: frame, lean, post (the gallows), beam (the bell), load (its clapper, in degrees), roll and off (the wheels)."""
    def __init__(self, J, wheels):
        A = rig_.A; self.fat, self.springs, self.skirt, self.clear, self.legs, self.arms = {}, [], {}, 0.1, 1.0, 1.0; self.J = J; up = A(0, 0, 0.2); self.bones = {"trunk": (None, A(0, 0, 0.3), A(0, 0, 0.5)), "post": ("trunk", A(*J["post"]), A(*J["post"]) + up), "beam": ("post", A(*J["pivot"]), A(*J["pivot"]) - up), "toll": ("trunk", A(0, 0, 1.30), A(0, 0, 1.5)), "load": ("beam", A(*J["pivot"]) - (0, 0, 0.12), A(*J["pivot"]) - (0, 0, 0.4)), **{n: ("trunk", A(*c), A(*c) + up) for n, c in wheels.items()}}; self.wheels = wheels
    hang = Biped.hang

    def solve(self, c):
        c = {**rig_.STAND, **c}; B, T, A = self.bones, rig_.turn, rig_.A; F = T(*c["lean"]); at = B["trunk"][1] + A(*c["frame"]); out = {"trunk": (F, at)}; follow = lambda b: out[B[b][0]][1] + out[B[b][0]][0] @ (B[b][1] - B[B[b][0]][1])
        out["post"] = (F @ T(*c["post"]), follow("post")); out["beam"] = (out["post"][0] @ T(*c["beam"]), follow("beam")); out["beam"][1][2] = max(out["beam"][1][2], 0.30); out["load"] = (out["beam"][0] @ T(*c["load"]), follow("load"))
        out["toll"] = (F * c["shot"][0], follow("toll"))
        for n in self.wheels: s = np.sign(B[n][1][0]); off = c["off"][0] * (s < 0); q = follow(n) + A(s * 0.34, 0, 0) * off; q[2] = (1 - off) * max(q[2], 0.02) + off * 0.05; out[n] = (F @ T(roll=s * 84 * off) @ T(c["roll"][0]), q)
        return out


def cracked_bell(c, r=0.30, tall=0.52):
    """Bronze gone green, with a crack one can see light through. `c`: where it hangs."""
    p = patina(); c = V(c); prof = [(0.02, 0.0), (0.42, -0.02), (0.60, -0.10), (0.64, -0.26), (0.70, -0.52), (0.80, -0.76), (0.98, -0.94), (1.04, -1.0), (0.98, -1.02), (0.90, -0.96), (0.72, -0.76), (0.60, -0.50), (0.54, -0.20), (0.3, -0.08)]; rows = spline(prof, 4); n = 180; cut = lambda z, q: abs((q - 4.08 - 0.05 * math.sin(z * 40)) * r) < 0.026 * max(0, (-z / tall - 0.22) / 0.78) ** 0.7
    P = [c + V((a * r * math.cos(q), a * r * math.sin(q), z * tall)) for a, z in rows for q in np.linspace(0, TAU, n, endpoint=False)]; F_ = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n) if not cut(rows[i][1] * tall, TAU * (j + 0.5) / n)]; hoop = lambda a, z, t: tube([c + V((a * r * math.cos(q), a * r * math.sin(q), z * tall)) for q in np.linspace(4.23, 3.93 + TAU, 60)], [t] * 60, paint(0x9a8448, metal=True, rough=0.5), seg=8, n=1)
    return [mesh(P, F_, p), hoop(0.665, -0.26, 0.007), hoop(0.72, -0.52, 0.006), hoop(0.83, -0.77, 0.010), hoop(1.04, -0.985, 0.014)] + [tube([c + V((0, 0.09 * math.cos(a), -0.01)), c + V((0, 0.07 * math.cos(a), 0.08)), c + V((0, 0, 0.10))], [0.018] * 3, p, seg=8) for a in (0, math.pi)]


def dirge_bell(v):
    """A cracked church bell on a hearse. Nobody pulls the rope."""
    w = "abcd".index(v); C = {n: (x * 0.50, y, r) for n, x, y, r in (("wheelFL", 1, -0.62, 0.32), ("wheelFR", -1, -0.62, 0.32), ("wheelBL", 1, 0.56, 0.40), ("wheelBR", -1, 0.56, 0.40))}; top = 1.86; g = Hearse(dict(trunk=(0, 0, 0.3), post=(0, 0, 0.66), pivot=(0, -0.02, top)), C); f = Body(g); f.w = w; f.blood = None; f.size = 0.98; wood, dark = paint(0x3d322a, kind="leather", grain=0.9), paint(0x2c2622, kind="leather", grain=0.9); ir, team = dark_rust(), paint(TEAM); rnd = random.Random(w)
    f.on("trunk", box((0.74, 1.72, 0.07), (0, 0, 0.62), wood, 0.012), [balk((x * 0.36, -0.90, 0.68), (x * 0.36, 0.90, 0.68), 0.026, 0.040, dark) for x in (-1, 1)], [tube([(-0.54, y, z), (0.54, y, z)], [0.028] * 2, ir, seg=12, n=1) for y, z in ((-0.62, 0.32), (0.56, 0.40))], [balk((x * 0.24, y, z), (x * 0.24, y, 0.60), 0.030, 0.050, wood) for x in (-1, 1) for y, z in ((-0.62, 0.32), (0.56, 0.40))])
    f.on("trunk", [tube([(x * 0.27, -0.84, 0.58), (x * 0.30, -1.10, 0.62), (x * 0.24, -1.55, 0.86)], [0.026, 0.024, 0.017], wood, seg=10, n=6) for x in (-1, 1)], tube([(-0.30, -1.02, 0.61), (0.30, -1.02, 0.61)], [0.018] * 2, wood, seg=8), tube([(0.24, -1.52, 0.85), (0.15, -1.55, 0.70), (0.0, -1.56, 0.66), (-0.15, -1.55, 0.70), (-0.24, -1.52, 0.85)], [(0.010, 0.030)] * 5, leather(0x4a3626), seg=8, n=5, side=(0, 0.3, 1)))  # shafts and an empty collar
    f.on("trunk", [tube([(x * 0.37, y, 0.68), (x * 0.37, y, 0.84), (x * 0.37, y, 0.94)], [0.016, 0.030, 0.012], dark, seg=12, n=5) for x in (-1, 1) for y in np.linspace(-0.84, 0.84, 7) if abs(y) > 0.1], [balk((x * 0.37, -0.90, 0.95), (x * 0.37, 0.90, 0.95), 0.022, 0.018, dark) for x in (-1, 1)])
    for x in (-1, 1):  # the pall hangs over both rails in swags
        n, m = 70, 14; P = [V((x * (0.395 + 0.020 * math.sin(26 * y) * t + 0.012), y, 0.965 - (0.30 + 0.13 * abs(math.sin(math.pi * (y + 0.9) / 0.60)) ** 0.7) * t)) for t in np.linspace(0, 1, m) for y in np.linspace(-0.90, 0.90, n)]; o = mesh(P, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008; f.on("trunk", moths(faded(o, 0.92, seed=w + x), 0.02, 0.35, w + x), tube([(x * 0.405, y, 0.958) for y in np.linspace(-0.90, 0.90, 12)], [0.016] * 12, linen(0), seg=8, n=1))
    f.on("post", [tube([(x * 0.33, y, 0.64), (x * 0.33, y * 0.55, 1.30), (x * 0.33, 0, top)], [0.036, 0.030, 0.034], wood, seg=12, n=5) for x in (-1, 1) for y in (-0.52, 0.50)], [balk((x * 0.33, -0.28, 1.20), (x * 0.33, 0.28, 1.20), 0.018, 0.026, dark) for x in (-1, 1)], [spike((x * 0.33, -0.01, top + 0.03), (0, 0, 1), 0.22, 0.034, ir) for x in (-1, 1)], balk((-0.40, 0.30, 1.18), (0.40, 0.30, 1.18), 0.020, 0.026, dark), [box((0.10, 0.10, 0.09), (x * 0.33, -0.01, top), ir, 0.012) for x in (-1, 1)])
    c = V((0, -0.02, top - 0.13)); f.on("beam", balk((-0.30, -0.02, top), (0.30, -0.02, top), 0.052, 0.062, wood), tube([(-0.40, -0.02, top), (0.40, -0.02, top)], [0.018] * 2, ir, seg=10), [tube([(x, -0.02 + 0.062 * math.cos(q), top + 0.070 * math.sin(q) - 0.01) for q in np.linspace(0, TAU, 20)], [(0.018, 0.006)] * 20, ir, seg=8, n=1, side=(1, 0, 0)) for x in (-0.12, 0.12)], cracked_bell(c, 0.275, 0.54), ball(c + V((0, 0, -0.32)), (0.17, 0.17, 0.20), cold_fire(1.6)), tube([(0.24, -0.02, top + 0.02), (0.26, 0.24, top + 0.06), (0.26, 0.40, top + 0.02)], [0.020, 0.017, 0.013], wood, seg=8, n=5)); g.bones["load"] = ("beam", np.array(c) - (0, 0, 0.10), np.array(c) - (0, 0, 0.5)); f.on("load", tube([c + V((0, 0, -0.08)), c + V((0, 0, -0.52))], [0.014, 0.017], ir, seg=10), ball(c + V((0, 0, -0.57)), (0.050, 0.050, 0.056), ir))
    k = V((0.26, 0.40, top + 0.02)); g.hang("rope0", "beam", tuple(k), tuple(k + V((0, 0.02, -0.55))), 26, 3.5, 1.2); g.hang("rope1", "rope0", tuple(k + V((0, 0.02, -0.55))), tuple(k + V((0.02, 0.05, -1.08))), 22, 3.5, 1.2); hemp = paint(0xb89c66, kind="leather", grain=0.8); f.by(lambda P: (lambda a, b: {"beam": 1 - a, "rope0": a * (1 - b), "rope1": a * b})(np.clip((k.z - P[:, 2]) / 0.06, 0, 1), np.clip((k.z - 0.50 - P[:, 2]) / 0.10, 0, 1)), tube([k + V((0.012 * math.sin(9 * t), 0.05 * t, -1.08 * t)) for t in np.linspace(0, 1, 20)], [0.0155] * 20, hemp, seg=8, n=1), tube([k + V((0.01, 0.045, -0.88)), k + V((0.012, 0.047, -0.98)), k + V((0.012, 0.05, -1.10))], [0.028, 0.030, 0.016], team, seg=12, n=4))  # the grip of the rope, in the side's colour
    for x, y in ((-0.30, -0.80), (0.30, -0.80), (-0.30, 0.80), (0.30, 0.80), (-0.16, -0.82), (0.05, -0.80)): wax, fire = candle_((x, y, 0.66), rnd.uniform(0.10, 0.22), int(abs(x * 40) + abs(y * 9))); f.on("trunk", wax, fire)
    [f.on(n_, wheel(c_[2], 0.050, 10 if c_[2] < 0.35 else 12, c_)) for n_, c_ in C.items()]; f.on("toll", [tube([(r_ * math.cos(q), r_ * math.sin(q), 1.30 + h_ + 0.012 * math.sin(6 * q + 9 * r_)) for q in np.linspace(0, TAU, 70)], [t_] * 70, cold_fire(1.5), seg=8, n=1) for r_, h_, t_ in ((0.46, 0.10, 0.012), (0.60, 0.02, 0.010), (0.76, -0.08, 0.007))])  # the toll, for those who can see it
    base = dict(rig_.STAND, load=(0, 0, 0), beam=(0, 0, 0)); sway = lambda t: math.sin(TAU * t); K = lambda *r_: moves.keys(base, *r_)
    idle = lambda t: {**base, "beam": (13 * sway(t), 0, 0), "load": (-15 * sway(t - 0.12), 0, 0)}; go = lambda t: {**base, "beam": (15 * sway(t), 0, 0), "load": (-16 * sway(t - 0.12), 0, 0), "roll": (90 * t, 0, 0), "frame": (0.006 * sway(2 * t), 0, 0.010 * math.sin(2 * TAU * t)), "lean": (0.8 * sway(2 * t + 0.2), 1.2 * sway(t), 0)}
    attack = K((0, {}), (1 / 8, dict(beam=(-18, 0, 0), load=(-6, 0, 0))), (2 / 8, dict(beam=(-38, 0, 0), load=(-14, 0, 0), lean=(-2, 0, 0))), (3 / 8, dict(beam=(-14, 0, 0), load=(-20, 0, 0))), (4 / 8, dict(beam=(34, 0, 0), load=(0, 0, 0), shot=(0.85, 0, 0), frame=(0, -0.05, 0.03), lean=(4, 0, 0), roll=(8, 0, 0))), (5 / 8, dict(beam=(38, 0, 0), load=(14, 0, 0), shot=(1.2, 0, 0), frame=(0, 0.10, 0.04), lean=(-6, 0, 0), roll=(-14, 0, 0))), (6 / 8, dict(beam=(16, 0, 0), load=(7, 0, 0), frame=(0, 0.03, 0))), (7 / 8, dict(beam=(-14, 0, 0), load=(-10, 0, 0))), (1, {}))
    hit = K((0, dict(beam=(-34, 0, 0), load=(26, 0, 0), lean=(-7, 13, 0), frame=(0.04, 0.10, 0.07))), (1 / 3, dict(beam=(18, 0, 0), load=(-16, 0, 0), lean=(2, -3, 0))), (2 / 3, dict(beam=(-8, 0, 0), lean=(-1, 1, 0))), (1, {})); die = K((0, dict(beam=(-20, 0, 0), load=(20, 0, 0), lean=(-3, 6, 0), frame=(0, 0.04, 0.03))), (1 / 6, dict(beam=(16, 0, 0), lean=(2, -6, 2), frame=(0, 0.03, -0.06), off=(0.4, 0, 0), post=(12, 0, 0))), (2 / 6, dict(beam=(34, 0, 0), load=(20, 0, 0), lean=(4, -14, 4), frame=(0, 0.02, -0.17), off=(0.8, 0, 0), post=(34, 0, 0))), (3 / 6, dict(beam=(28, 0, 0), load=(26, 0, 0), lean=(6, -18, 6), frame=(0, 0.02, -0.24), off=(1, 0, 0), post=(66, 0, 0))), (4 / 6, dict(beam=(20, 0, 0), load=(30, 0, 0), lean=(5, -16, 6), frame=(0, 0.02, -0.25), off=(1, 0, 0), post=(80, 0, 0))), (1, dict(beam=(20, 0, 0), load=(30, 0, 0), lean=(5, -16, 6), frame=(0, 0.02, -0.25), off=(1, 0, 0), post=(82, 0, 0))))
    f.moves, f.guard = dict(idle=idle, walk=go, attack=attack, hit=hit, die=die), base; return f


def candle_(at, h, seed=0):
    """A stump of grave wax with a cold flame."""
    a = V(at); wax = paint(0xcfc4a6, kind="skin"); return [tube([a, a + V((0, 0, h))], [0.026, 0.021], wax, seg=12)] + [ball(a + V((math.cos(q) * 0.021, math.sin(q) * 0.021, h * z)), (0.007, 0.007, 0.022), wax) for q, z in ((seed, 0.7), (seed + 2, 0.45), (seed + 4, 0.8))], [tube([a + V((0, 0, h)), a + V((0, 0, h + 0.028)), a + V((0.004, 0, h + 0.090))], [0.007, 0.016, 0.0008], cold_fire(3.4), seg=10, n=4)]


# ------------------------------------------------------------------ the living among them

LIVING = [dict(skin=0xb98468, age=0.95, nose=1.25, hook=0.4, fat=-0.3, frown=0.45, cheek=1.1, long=1.04, iris=0x6a7a7a), dict(skin=0xc49478, age=0.55, nose=1.0, snub=0.5, jaw=0.95, chin=0.92, brow=0.8, fat=0.5, wide=1.04, lips=1.1, iris=0x5a4a30), dict(skin=0x9a6a4a, age=0.35, nose=1.1, jaw=1.10, chin=1.05, fat=0.1, frown=0.6, iris=0x3a2a1a, stubble=0.8, stubble_hex=0x2a1c14), dict(skin=0xc09076, age=0.7, nose=1.3, snub=0.3, jaw=1.0, fat=0.8, wide=1.07, frown=0.2, iris=0x7a8a9a, stubble=0.6, stubble_hex=0x8a8278)]
GREYING = (0xa8a298, 0x7a5a3c, 0x241a14, 0x8a8278)


def spade(length=1.30):
    """A gravedigger's spade: ash with a crosspiece, a blade worn bright at the edge."""
    m = steel(); z = length * 0.66; pale = paint(0xb89058, kind="leather", grain=0.6); return [tube([(0, 0, -length * 0.36), (0.004, 0, 0.1), (0, 0, z)], [0.0175, 0.0165, 0.0185], pale, seg=12), tube([(-0.072, 0, -length * 0.36), (0.072, 0, -length * 0.36)], [0.019] * 2, pale, seg=12, n=2), plate([(0.105, z), (0.112, z + 0.16), (0.098, z + 0.27), (0.052, z + 0.325), (0.0, z + 0.340), (-0.052, z + 0.325), (-0.098, z + 0.27), (-0.112, z + 0.16), (-0.105, z)], 0.012, m, 0.004, 0.6), tube([(0, 0, z - 0.10), (0, 0, z + 0.05), (0, 0, z + 0.14)], [0.022, 0.024, 0.006], iron(), seg=12), tube([(-0.108, 0, z), (0.108, 0, z)], [(0.010, 0.009)] * 2, iron(), seg=8)]


def grave_lantern(warm=True):
    """An iron cage with a flame, hung from its ring: the ring is at 0. Returns the lantern and the light."""
    ir = dark_rust(); q4 = np.linspace(0, TAU, 5)[:-1] + 0.785; c = -0.24; return [tube([(0.045 * math.sin(q), 0, -0.045 + 0.045 * math.cos(q)) for q in np.linspace(0, TAU, 20)], [0.0065] * 20, ir, seg=8, n=1), lathe([(0.004, -0.085), (0.030, -0.100), (0.085, -0.135), (0.090, -0.146), (0.0, -0.144)], ir, 8), lathe([(0.0, -0.335), (0.080, -0.335), (0.084, -0.350), (0.0, -0.356)], ir, 8)] + [tube([(0.074 * math.cos(q), 0.074 * math.sin(q), -0.142), (0.074 * math.cos(q), 0.074 * math.sin(q), -0.340)], [0.0075] * 2, ir, seg=6) for q in q4] + [tube([(0.076 * math.cos(q), 0.076 * math.sin(q), c) for q in np.linspace(0, TAU, 9)], [0.0045] * 9, ir, seg=6, n=1)], [tube([(0, 0, -0.33), (0, 0, -0.29), (0.004, 0, -0.17)], [0.020, 0.036, 0.001], burning(0xffb848, 5.0) if warm else cold_fire(4), seg=12, n=5), ball((0, 0, -0.262), (0.060, 0.060, 0.074), paint(0xffc860, glow=1.0) if warm else paint(COLD, glow=1.0))]


def names(f, w=0, at=(0.150, -0.110, 0.99), long=0.62):
    """The long list of names, out of the belt and half way to the ground."""
    g = f.rig; o, tie = flap(g, "list", at, 0.052, at[2] - long, paint(0xe0d4b4, kind="cloth"), w, rag=0.0); f.by(tie, o); rnd = random.Random(w + 3); rows = []; ink_ = paint(0x3a2c22)
    P = np.array([v.co[:] for v in o.data.vertices]); k = 25; R_ = P[: len(P) // k * k].reshape(-1, k, 3)
    for i in range(1, len(R_) - 1):
        for t in (0.35, 0.8): a, b = 4, rnd.randint(13, 21); line = [V(R_[i][j] * (1 - t) + R_[i + 1][j] * t) + V((0, -0.0095, 0)) for j in range(a, b, 2)]; rows.append(tube(line, [(0.0016, 0.0036)] * len(line), ink_, seg=4, n=1, side=(0, 0, 1)))
    f.by(tie, rows)


def gravediggers(v):
    """Still alive, as far as anyone knows. Lanterns, spades, and a long list of names."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.50), build=((1.0, 1.0, 0), (0.96, 1.0, 0), (1.08, 1.06, 0), (1.12, 1.12, 0))[w]); f.w = w; g = f.rig; team = paint(TEAM); brown = paint((0x6a5238, 0x5a4a3a, 0x74583a, 0x5e5140)[w]); look = LIVING[w]; hue = GREYING[w]; trousers(f, paint((0x5a5040, 0x4c4a44, 0x4a3e32, 0x575046)[w]), leather(0x54402c), tall=22); long_coat(f, brown, 0.50, 1.04, 5 + w, slit=0.8, out=0.10, lining=paint(0x3f342a)); buttons(f, (-0.05, 0.05), (1.04, 1.26), 4, brass()); sleeves(f, brown, 1.12, skin=look["skin"], to=0.90); turned_cuffs(f, paint(0x3f342a), 1.08); names(f, w)
    import highlands; n = len(f.ties); highlands.mantle(f, team, 1.215, seed=w, folds=0.03); h = Head(heads.face(**{**dict(grime=0.75, blush=0.7), **look, "scalp": hue}), head_at(f)); h.brows(hue, 1.0); h.lashes(); h.beard(hue, 6.0, chin=1.8) if w == 0 else h.beard(hue, 3.0, only="lip") if w == 3 else h.shaved(); f.on("head", h.parts)
    if w == 1: tresses(f, h, hue, 0.20, w, 0.4)
    else: f.on("head", h.hair(hue, 3.8, count=20000, lift=0.3, seed=w))
    scarf(f, linen(2) if w != 1 else paint(0x8a6a4a), (0.112, 0.104), 1.470, w, 1.1, 0.0); felt = paint((0x4a3e30, 0x54483a, 0x3e362c, 0x4c4236)[w])
    if kit.fine: wear(f, h, aged(slouch(felt, team, (0.62, 0.70, 0.58, 0.66)[w]), team, w + 3, felt))
    else: o = slouch(felt, team, (0.62, 0.70, 0.58, 0.66)[w]); keep(o[2:], 0); wear(f, h, o[:2])
    f.on("handR", held(g, "R", spade(), 1.2)); f.trail = blade_line(g, "R", 0.85, 1.20, 1.2); cage, light = grave_lantern(); a = joint(f, "handL") + V(g.haft["L"][1]) * 0.09; g.hang("lamp", "handL", tuple(a), tuple(a + V((0, 0, -0.30))), 30, 3.5, 4.0); m = Matrix.Translation(a); [o.data.transform(m) for o in cage + light]; f.on("lamp", cage); f.on("lamp", light)
    guard = dict(STAND, hips=(0, 0, -8), spine=(7, 0, -4), head=(-2, 0, 12), footL=(0.03, -0.12, 0), footR=(-0.04, 0.12, 0), stepR=(0, 0, -26), handR=(-0.44, -0.24, 1.00), haftR=(-0.30, 0.04, 1), handL=(0.46, -0.34, 1.34), haftL=(0.9, -0.2, 0.2), elbowL=(1, 0.2, -0.6)); march = dict(guard, hips=(0, 0, -4), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0)); return settle(f, guard, march, moves.cleave(guard, 0.95), 1.4)  # the lantern lies there and burns on


class Barrow(Crewed):
    """A cart and the one who pushes it. The heap in it gives way a little to the control "beam"; its spare limbs take all of it, but they rest on the rim and only ever swing up from there. `spares`: name -> (which way is up for it, how pitch and roll move it, lowest and highest)."""
    spares = {}
    def solve(self, c):
        drive = np.array(c.get("beam", (0, 0, 0)), float); out = super().solve({**c, "beam": tuple(0.10 * drive)}); R_, p = out["beam"]
        for n, (axis, gain, lo, hi) in self.spares.items():
            q = float(np.clip(gain[2] + gain[0] * drive[0] + gain[1] * drive[1], lo, hi)); q2 = float(np.clip(0.5 * gain[2] + gain[1] * drive[0] - gain[0] * drive[1], min(lo, 0), hi)) * 0.7
            T = R_ @ about(axis, q); at = p + R_ @ (self.bones[n][1] - self.bones["beam"][1]); out[n] = (T, at); out[n + "t"] = (T @ about(axis, q2), at + T @ (self.bones[n + "t"][1] - self.bones[n][1]))
        return out


def about(axis, deg):
    """A turn by `deg` degrees round `axis`."""
    x, y, z = axis; K = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0))); q = math.radians(deg); return np.eye(3) + math.sin(q) * K + (1 - math.cos(q)) * K @ K


def livid(o, hue, seed=0):
    """Skin with no blood in it any more: grey, blotched, darker where it settled."""
    P = np.array([v.co[:] for v in o.data.vertices]); n1, n2 = (np.array([noise.noise(V(p * k) + V((seed * 2.3, k, 0))) for p in P]) for k in (11.0, 31.0)); C = np.tile(heads.linear(hue), (len(P), 1)) * (1 + 0.35 * n2[:, None])
    for hex_, share in ((0x6e5a66, np.clip(n1 * 2.0 - 0.15, 0, 0.75)), (0x737e62, np.clip(-n1 * 1.8 - 0.15, 0, 0.65))): C += (np.array(heads.linear(hex_)) - C) * share[:, None]
    store(o.data, "tint", np.clip(C, 0, 1)); o.data.materials.clear(); o.data.materials.append(paint(0xffffff, kind="skin", tint=True)); return o


def loose_arm(f, name, a, b, c, gain, span, w, hue, leg=False):
    """An arm, or a leg, that lies over the rim of the cart and has not given up. It bends at `b` and turns round `a`, `span` degrees at the most. A torn sleeve or trouser leg ends below the joint."""
    g = f.rig; a, b, c = V(a), V(b), V(c); d0, d = (b - a).normalized(), (c - b).normalized(); flat_ = V((d0.x, d0.y, 0)).normalized(); axis = flat_.cross(V((0, 0, 1))); A_ = rig_.A; g.bones[name] = ("beam", A_(*a), A_(*b)); g.bones[name + "t"] = (name, A_(*b), A_(*c)); g.spares = {**g.spares, name: (tuple(axis), gain, *span)}; joint_ = np.array((d0 + d).normalized()); at = np.array(b); k = 1.42 if leg else 1.0
    bend = lambda P: (lambda t: {name: 1 - t, name + "t": t})(np.clip((P - at) @ joint_ / 0.09 + 0.5, 0, 1)); out = (d0 - d).normalized() if (d0 - d).length > 0.15 else axis.cross(d0).normalized(); side = d.cross(out).normalized()  # `out`: where the elbow or the kneecap points
    f.by(bend, livid(tube([a - d0 * 0.12, a, a.lerp(b, 0.6), b - d0 * 0.035, b + d * 0.035, b.lerp(c, 0.24) - out * 0.004 * k, b.lerp(c, 0.5) - out * 0.004 * k, b.lerp(c, 0.82), c], [(x * k, y * k) for x, y in ((0.050, 0.050), (0.048, 0.048), (0.040, 0.040), (0.036, 0.035), (0.036, 0.034), (0.039, 0.037), (0.034, 0.031), (0.025, 0.020), (0.027, 0.020))], None, seg=26, n=7, side=tuple(side)), hue, w), livid(tube([b - d0 * 0.050 + out * 0.012 * k, b - d0 * 0.012 + out * 0.024 * k, b + d * 0.012 + out * 0.024 * k, b + d * 0.050 + out * 0.010 * k], [0.016 * k, 0.0205 * k, 0.0205 * k, 0.013 * k], None, seg=16), hue, w + 1))
    f.on(name + "t", [livid(tube([b.lerp(c, 0.50) - out * 0.024 * k + side * x * 1.5, b.lerp(c, 0.80) - out * 0.0165 * k + side * x, c - out * 0.0175 * k + side * x, c + d * 0.025 - out * 0.013 * k + side * x], [0.0035 * k, 0.0052 * k, 0.0052 * k, 0.0035 * k], None, seg=8), hue, w) for x in ((-0.0085, 0.0015, 0.0110) if not leg else (0.0,))])  # tendons
    way = [V(p) for p in spline([a - d0 * 0.08, a.lerp(b, 0.45), b - d0 * 0.03, b + d * 0.05, b.lerp(c, 0.52)], 80 if kit.fine else 14)]; n, m = len(way), 320 if kit.fine else 64; P = []; sc = 0.0565 * (1.36 if leg else 1.0)
    for i, p in enumerate(way):
        t = (way[min(i + 1, n - 1)] - way[max(i - 1, 0)]).normalized(); u = t.cross(axis).normalized(); u = u if u.length > 0.5 else out; v_ = t.cross(u).normalized(); s_ = i / (n - 1); near = math.exp(-((p - b).length / 0.05) ** 2)
        for j in range(m): q = TAU * j / m; e_ = u * math.cos(q) + v_ * math.sin(q); fold = 1 + 0.045 * math.sin(3 * q + 9 * s_ + w) + 0.055 * noise.noise(V((2.2 * math.cos(q), 2.2 * math.sin(q), s_ * 13 + w))) + 0.05 * near * math.sin(34 * s_ + 2 * math.cos(q)) + 0.10 * s_ ** 6; P.append(p + e_ * sc * fold * (1 - 0.05 * s_))
    hem = [0.80 + 0.20 * noise.noise(V((1.7 * math.cos(TAU * j / m), 1.7 * math.sin(TAU * j / m), w * 1.9 + leg))) + 0.07 * math.sin(7 * TAU * j / m + w) for j in range(m)]; hole = lambda i, j: noise.noise(V((2.4 * math.cos(TAU * j / m), 2.4 * math.sin(TAU * j / m), 9.0 * i / n + 3.1 * w))) > 0.50 and i > n * 0.3
    o = mesh(P, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m) if i / (n - 1) < hem[j] and not hole(i, j)], paint((0x6f6650, 0x4c463c, 0x7a5e44, 0x565c60)[(w + 2 * leg) % 4])); o.modifiers.new("t", "SOLIDIFY").thickness = 0.004; f.by(bend, o)
    if leg:
        o, u = boots(g, "L", leather(0x3a2c22), 0.95, 8); q = V(g.bones["footL"][1]); m = Matrix.Translation(c + d * 0.02) @ V((0, 0, -1)).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Translation(-q); [x.data.transform(m) for x in (o, u)]; f.on(name + "t", o, u); return
    o = hand(g, "L", None, 1.3, (22, 30, 26), spread=1.2, hex=hue); o.data.transform(Matrix.Translation(c) @ V(g.haft["L"][1]).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Translation(-V(g.bones["handL"][1]))); f.on(name + "t", livid(o, hue, w))


def corpse_cart(v):
    """A plague cart full of spare arms, and two sextons with needle and thread."""
    w = "abcd".index(v); J = dict(pivot=(0, -0.30, 0.70), post=(0, 0.2, 0.6), load=(0, -0.2, 0.9)); C = {n: (x * 0.45, 0.0, 0.36) for n, x in (("wheelL", 1), ("wheelR", -1))}; g = Barrow(R.HUMAN, J, C); g.skirt_span, g.build = (0.97, 0.20), (1.0, 1.0, 0.0); panels(g, 0.97, 0.20, 0.17, 0.135); f = Body(g); f.w = w; f.size = 0.95; f.spill = 0.8; team = paint(TEAM); planks = [paint(x, kind="leather", grain=0.95) for x in (0x7a5c3c, 0x6a4e32, 0x876844)]; ir = dark_rust(); rnd = random.Random(w + 4)
    f.on("frame", [box((0.70, 0.16, 0.026), (0, -0.56 + 0.175 * i, 0.50), planks[i % 3], 0.005) for i in range(7)], [balk((x * 0.30, -0.66, 0.46), (x * 0.30, 0.62, 0.46), 0.024, 0.032, planks[1]) for x in (-1, 1)], tube([(-0.47, 0, 0.36), (0.47, 0, 0.36)], [0.026] * 2, ir, seg=12, n=1), [balk((x * 0.28, 0, 0.36), (x * 0.28, 0, 0.46), 0.03, 0.05, planks[0]) for x in (-1, 1)], [tube([(x * 0.30, 0.55, 0.47), (x * 0.29, 0.85, 0.66), (x * 0.27, 1.12, 0.86)], [0.024, 0.022, 0.019], planks[2], seg=10, n=6) for x in (-1, 1)], [balk((x * 0.26, 0.50, 0.46), (x * 0.26, 0.54, 0.06), 0.022, 0.022, planks[1]) for x in (-1, 1)])
    for i in range(3): z = 0.575 + 0.105 * i; f.on("frame", [place(box((0.022, 1.24, 0.092), (0, 0, 0), planks[(i + (x > 0)) % 3], 0.005), (x * (0.345 + 0.028 * i), -0.03, z), (0, x * 14, 0)) for x in (-1, 1)], [box((0.68 + 0.056 * i, 0.022, 0.092), (0, y - 0.03, z), planks[(i + 1) % 3], 0.005) for y in (-0.62, 0.62)])
    f.on("frame", [tube([(x * 0.330, y, 0.50), (x * 0.412, y, 0.80)], [(0.010, 0.020)] * 2, ir, seg=8, side=(0, 1, 0)) for x in (-1, 1) for y in (-0.45, 0.0, 0.42)]); n, m = 46, 16; Y = np.linspace(-0.36, 0.52, n)  # the cloth thrown over the load hangs down one side
    P = [V((x, y + 0.02 * math.sin(5 * t), z)) for t in np.linspace(0, 1, m) for y in Y for x, z in [(lambda s: (0.36 - 1.17 * s, 0.875 + 0.15 * math.sin(math.pi * min(1, s * 1.35)) + 0.02 * math.sin(9 * y + 4 * s) * min(1, 6 * (0.70 - s)) + 0.12 * math.exp(-((y - 0.05) / 0.10) ** 2) * max(0, 1 - s / 0.35)) if s < 0.70 else (-0.459 - 0.075 * min(1, (s - 0.70) / 0.09) - 0.02 * abs(math.sin(8 * y)) * min(1, (s - 0.70) / 0.09), 0.875 - 1.40 * (s - 0.70)))(t)]]; o = mesh(P, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012; f.on("post", moths(faded(o, 0.92, seed=w), 0.0, 0.25, w))
    for i, (a_, b_, c_, gain, span, leg) in enumerate((((-0.20, -0.50, 0.87), (-0.47, -0.54, 0.955), (-0.60, -0.58, 0.77), (0.5, 0.9, 4), (0, 40), 0), ((0.20, -0.34, 0.88), (0.47, -0.40, 0.970), (0.64, -0.44, 1.08), (0.7, 0.8, 5), (0, 30), 0), ((-0.05, -0.30, 0.86), *(((0.03, -0.36, 1.12), (-0.13, -0.50, 1.25)) if kit.fine else ((-0.09, -0.33, 1.15), (-0.05, -0.38, 1.39))), (1.0, 0.7, 0), (-22, 24), 0), ((0.21, -0.36, 0.88), (0.25, -0.70, 0.985), (0.29, -0.98, 1.02), (0.6, 0.6, 3), (0, 26), 1), ((-0.22, -0.36, 0.89), (-0.24, -0.75, 0.985), (-0.27, -0.86, 0.68), (0.5, -0.8, 2), (0, 24), 1), ((0.26, 0.05, 0.885), (0.50, 0.03, 0.955), (0.68, -0.02, 0.90), (0.12, 0.35, 1), (0, 5), 0))): loose_arm(f, f"limb{i}", a_, b_, c_, gain, span, i + w, (0xa89c86, 0x9a9a86, 0xb4a08a, 0x8c8c7c)[(i + w) % 4], bool(leg))
    f.on("beam", [rumple(tube([(x - dx_, y - dy_, 0.70), (x, y, 0.79), (x + dx_, y + dy_, 0.74)], [0.11, 0.150, 0.10], paint(c_), seg=30, n=12), (V((x - dx_, y - dy_, 0.70)), V((x, y, 0.79)), V((x + dx_, y + dy_, 0.74))), 0.012, i_) for i_, (x, y, dx_, dy_, c_) in enumerate(((-0.15, -0.30, 0.10, 0.20, 0x7a705c), (0.17, -0.30, -0.06, 0.22, 0x5c5a50), (0.02, -0.50, 0.24, 0.04, 0x8a7a62)))]); [f.on(n_, wheel(0.36, 0.048, 10, c_)) for n_, c_ in C.items()]
    look = LIVING[(3, 0, 2, 1)[w]]; hue = GREYING[(3, 0, 2, 1)[w]]; black = paint((0x3a3630, 0x45403a, 0x36342f, 0x403a36)[w]); trousers(f, black, leather(0x33281f), tall=14); gown(f, black, 0.24, 1.02, 4 + w, fold=1.2); f.skin(["pelvis", "spine"], *belt(0.985, 0.182, 0.148, leather(0x5a3a26))); sleeves(f, black, 1.10, skin=look["skin"], to=0.86); o, tie = flap(g, "apron", (0, -0.165, 1.00), 0.165, 0.40, leather(0x7a5a3a), 3 + w, rag=0.0); f.by(tie, o); f.skin(["chest", "neck"], kerchief(team, w, 0.118)); [f.skin([f"arm{s}"], tube([joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), t) for t in (0.45, 0.58)], [0.082, 0.080], team, seg=24, n=2)) for s in "LR"]
    h = Head(heads.face(**{**dict(grime=0.6, blush=0.5), **look, "scalp": hue}), head_at(f)); h.brows(hue, 1.0); h.lashes(); h.beard(hue, 4.6) if w == 1 else h.shaved(); f.on("head", h.parts); f.on("head", h.hair(hue, 3.4, count=18000, lift=0.25, seed=w))
    skullcap = lathe([(0.1, 12.0), (4.6, 11.6), (8.2, 9.6), (9.1, 7.0), (9.0, 5.2)], black, 60, (0, 0.9, 0), wobble=lambda q, t: 1.05); skullcap["room"] = (8.2, 9.1, 0.9, 5.0, 99, 11.0); wear(f, h, skullcap); wear(f, h, [tube([(-1.0, -10.6, 7.4), (4.5, -10.9, 8.8)], [0.16, 0.22], steel(), seg=8)])  # the needle waits in the cap
    y0 = 1.42; grip_ = {"holdR": (-0.27, 1.12, 0.86), "holdL": (0.27, 1.12, 0.86), "haftR": (-0.15, 1, 0.75), "haftL": (0.15, 1, 0.75), "elbowR": (-0.6, 1, -0.2), "elbowL": (0.6, 1, -0.2)}; base = {**rig_.STAND, **grip_, "crew": (0, y0, 0), "spine": (12, 0, 0), "head": (-8, 0, 6), "lean": (-3, 0, 0), "load": (0, 0, 0)}
    step = moves.walk(base, 0.30, lean=10); still = moves.idle(base, 1.4); keepers = lambda c: {**c, **grip_}; f.guard = base
    walk = lambda t: {**keepers(step(t)), "roll": (100 * t, 0, 0), "frame": (0, 0, 0.012 * math.sin(2 * TAU * t)), "lean": (-3 + 1.2 * math.sin(TAU * 2 * t + 1), 1.4 * math.sin(TAU * t), 0), "beam": (4 * math.sin(TAU * t), 4 * math.cos(TAU * t), 0)}; idle = lambda t: {**keepers(still(t)), "beam": (5 * math.sin(TAU * t), 7 * math.sin(TAU * t + 1), 0)}
    attack = moves.keys(base, (0, {}), (1 / 8, dict(frame=(0, 0.14, 0), crew=(0, y0 + 0.14, 0), roll=(-22, 0, 0), beam=(-8, 0, 0), spine=(4, 0, 0))), (2 / 8, dict(frame=(0, 0.36, 0), crew=(0, y0 + 0.36, 0), roll=(-57, 0, 0), beam=(-24, 0, 0), lean=(-22, 0, 0), spine=(-6, 0, 0), footL=(0, -0.10, 0))), (3 / 8, dict(frame=(0, -0.20, 0.03), crew=(0, y0 - 0.20, 0), roll=(32, 0, 0), beam=(10, 0, 0), lean=(0, 0, 0), spine=(20, 0, 0), footR=(0, 0.16, 0.06))), (4 / 8, dict(frame=(0, -0.96, 0.03), crew=(0, y0 - 0.94, 0), roll=(152, 0, 0), beam=(42, 0, 8), lean=(15, 0, 0), spine=(30, 0, 0), head=(-22, 0, 0), footL=(0, -0.20, 0), footR=(0, 0.26, 0.04), stepR=(30, 0, 0))), (5 / 8, dict(frame=(0, -1.02, 0), crew=(0, y0 - 1.00, 0), roll=(162, 0, 0), beam=(50, 0, -10), lean=(17, 0, 0), spine=(32, 0, 0), head=(-24, 0, 0), footL=(0, -0.20, 0), footR=(0, 0.26, 0.04), stepR=(30, 0, 0))), (6 / 8, dict(frame=(0, -0.58, 0), crew=(0, y0 - 0.58, 0), roll=(92, 0, 0), beam=(18, 0, 6))), (7 / 8, dict(frame=(0, -0.12, 0), crew=(0, y0 - 0.12, 0), roll=(19, 0, 0))), (1, {}))
    struck = moves.hit({k_: v_ for k_, v_ in base.items() if k_[:4] != "hold"}); hit = lambda t: {**keepers(struck(t)), "crew": (0, y0, 0), "lean": (-3 - 5 * (1 - t), 5 * (1 - t), 0), "beam": (10 * (1 - t), 14 * (1 - t), 0)}; free = {**{k_: v_ for k_, v_ in base.items() if k_[:4] != "hold"}, "holdR": (0, 0, 0), "holdL": (0, 0, 0)}; fall = moves.die(free, way=0)
    def die(t): u = min(1, t * 1.6); e = u * u; return {**fall(t), "crew": (0.05 * u, y0 + 0.16 * u, 0), "lean": (-3 + 14 * e, -15 * e, 6 * e), "frame": (0, -0.06 * e, -0.10 * e), "off": (u, 0, 0), "beam": (28 * e, -14 * e, 0), "load": (0, 0, 0)}
    f.moves = dict(idle=idle, walk=walk, attack=attack, hit=hit, die=die); return f


# ------------------------------------------------------------------ the big one and the king

class Heap(Loose, Biped): spread = 1.0


def tombstone():
    """A stone cross pulled out of the ground, earth still on its foot. The grip is at 0, the head along +Z."""
    st = paint(0x77756a, kind="stone"); moss = paint(0x4c5636); z = 0.82; ring = tube([(0.235 * math.cos(q), 0, z + 0.235 * math.sin(q)) for q in np.linspace(0, TAU, 40)], [(0.040, 0.034)] * 40, st, seg=10, n=1, side=(0, 1, 0)); shaft_ = loft([[V((x * a, y * b, h)) for x, y in ((1, 0.8), (0.8, 1), (-0.8, 1), (-1, 0.8), (-1, -0.8), (-0.8, -1), (0.8, -1), (1, -0.8))] for h, a, b in ((-0.52, 0.085, 0.070), (-0.10, 0.066, 0.060), (0.20, 0.066, 0.058), (0.58, 0.080, 0.062), (z - 0.10, 0.092, 0.066), (z + 0.10, 0.092, 0.066), (z + 0.40, 0.105, 0.066))], st, smooth=False)
    def worn(o):
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.05], cuts=5, use_grid_fill=True)
        for v in bm.verts: q = v.co; n = noise.noise(q * 9) * 0.010 + noise.noise(q * 27) * 0.005 - 0.030 * max(0, noise.noise(q * 6 + V((3, 1, 7))) - 0.28); v.co = q + v.normal * n
        bm.to_mesh(o.data); bm.free(); return o
    return [worn(shaft_), worn(ring)] + [worn(loft([[V((s * h, y * b, z + x * a)) for x, y in ((1, 0.8), (0.8, 1), (-0.8, 1), (-1, 0.8), (-1, -0.8), (-0.8, -1), (0.8, -1), (1, -0.8))] for h, a, b in ((0.0, 0.080, 0.064), (0.16, 0.080, 0.064), (0.36, 0.105, 0.064))], st, smooth=False)) for s in (-1, 1)] + [ball((0.02 * i, 0.045 * (-1) ** i, -0.50 + 0.03 * i), (0.10, 0.09, 0.09), paint(0x4a3a28)) for i in range(4)] + [ball((x, -0.062, z + h), (0.045, 0.012, 0.030), moss) for x, h in ((0.20, 0.07), (-0.28, 0.08), (0.03, 0.33), (-0.04, 0.38))]


def bone_colossus(v):
    """A whole graveyard that decided to stand up together. It has nine skulls and they vote."""
    w = "abcd".index(v); g = Heap(dict(GIANT)); g.skirt_span, g.build = (0.96, 0.66), (1.45, 1.40, -0.06); g.seed = w; panels(g, 0.96, 0.66, 0.27, 0.23); f = Body(g); f.w = w; f.blood = None; f.size = 1.60; rnd = random.Random(w + 7); B = g.bones; at = lambda n: V(B[n][1]); mats = [old_bone(i) for i in range(4)]; jit = lambda s: V((rnd.uniform(-s, s), rnd.uniform(-s, s), rnd.uniform(-s, s)))
    def bundle(bone, a, b, r, n, thick, ends=0.035):  # many small bones, tied side by side, do the work of a great one
        a, b = V(a), V(b); d = (b - a).normalized(); u = d.cross(V((0.2, 1, 0.1))).normalized(); v_ = d.cross(u)
        for i in range(n):
            q = TAU * i / n + rnd.uniform(-0.3, 0.3); o = (u * math.cos(q) + v_ * math.sin(q)) * r * (1 if i else 0.2); q2 = q + rnd.uniform(-0.5, 0.5); o2 = (u * math.cos(q2) + v_ * math.sin(q2)) * r * rnd.uniform(0.7, 1.05); c0, c1 = rnd.uniform(-0.06, 0.10), rnd.uniform(0.90, 1.06); f.on(bone, shaft(a.lerp(b, c0) + o, a.lerp(b, c1) + o2, thick * rnd.uniform(0.85, 1.15), mats[i % 4], 1.15))
        for t in (0.28, 0.72): c = a.lerp(b, t); f.on(bone, tube([c + (u * math.cos(q) + v_ * math.sin(q)) * (r + thick * 1.25) for q in np.linspace(0, TAU, 22)], [(0.016, 0.006)] * 22, linen(1), seg=8, n=1, side=tuple(d)))
    for s, x in (("L", 1), ("R", -1)):
        a, b, c = at(f"arm{s}"), at(f"fore{s}"), at(f"hand{s}"); h, k, n = at(f"thigh{s}"), at(f"shin{s}"), at(f"foot{s}"); bundle(f"arm{s}", a, b, 0.050, 6, 0.022); bundle(f"fore{s}", b, c, 0.044, 6, 0.019); bundle(f"thigh{s}", h, k, 0.062, 7, 0.026); bundle(f"shin{s}", k, n + V((0, 0, 0.02)), 0.050, 6, 0.022)
        f.on(f"hand{s}", hand(g, s, mats[1], 2.2 if s == "R" else 1.6, None if s == "R" else (20, 30, 28), size=1.75, thick=0.80, long=1.15, spread=1.0)); d = (V(B[f"foot{s}"][2]) - n); f.on(f"foot{s}", [shaft(n + V((0.02 * i, 0.02, -0.045)), V((n.x + 0.045 * i + d.x * 0.5, n.y - 0.24 + 0.02 * abs(i), 0.030)), 0.018, mats[(i + 2) % 4]) for i in (-2, -1, 0, 1, 2)], shaft(n + V((0, 0, -0.03)), n + V((0, 0.13, -0.075)), 0.030, mats[0]))
    for i in range(9):  # ribs of oxen and of men, all round one trunk
        z = 1.44 - 0.050 * i; a, b = np.interp(i, (0, 3, 8), (0.20, 0.285, 0.215)), np.interp(i, (0, 3, 8), (0.15, 0.225, 0.175)); [f.skin(["spine", "chest"], tube([(x * a * math.sin(q) ** 0.8, 0.015 + b * math.cos(q), z - 0.055 * (1 - math.cos(q)) + rnd.uniform(-0.004, 0.004)) for q in np.linspace(0.08, 2.90, 16)], [(0.0165, 0.0085)] * 16, mats[(i + (x > 0)) % 4], seg=8, n=2, side=(0, 0, 1))) for x in (-1, 1)]
    f.on("chest", shaft((0, -0.20, 1.40), (0, -0.235, 1.10), 0.026, mats[2]), [shaft((x * 0.03, -0.17, 1.45), (x * 0.33, -0.02, 1.46), 0.024, mats[1]) for x in (-1, 1)], [shaft((x * 0.05, 0.19, 1.44), (x * 0.30, 0.12, 1.20), 0.030, mats[0]) for x in (-1, 1)]); [f.on("spine" if z < 1.14 else "chest", tube([(0, 0.13, z - 0.02), (0, 0.13, z + 0.02)], [0.046] * 2, mats[i % 4], seg=12, n=2), tube([(0, 0.15, z), (0, 0.23, z - 0.02)], [0.018, 0.012], mats[i % 4], seg=8)) for i, z in enumerate(np.linspace(0.92, 1.50, 10))]
    hips_ = carved(hips_shape, "hips of the dead", (-20, -12, 78), (20, 14, 108), mats[1]); m = Matrix.Translation((0, 0.03, 0.90)) @ Matrix.Diagonal((1.45, 1.5, 1.35, 1)) @ Matrix.Translation((0, -0.02, -0.93)); hips_.data.transform(m); f.on("pelvis", hips_, [shaft(V((x * 0.19, 0.0, 0.98)) + jit(0.02), V((x * 0.02, -0.12, 0.84)) + jit(0.02), 0.022, mats[2]) for x in (-1, 1)])
    def one(bone, p, turn_, j, size, eyes): sk = Body(g); skull(sk, j, at=(0, 0, 0), size=size, gape=(6, 14, 4, 20)[j % 4], eyes=eyes, bone=bone); m = Matrix.Translation(V(p)) @ Matrix.Rotation(math.radians(turn_[2]), 4, "Z") @ Matrix.Rotation(math.radians(turn_[1]), 4, "Y") @ Matrix.Rotation(math.radians(turn_[0]), 4, "X"); [o.data.transform(m) for o, *_ in sk.ties]; f.on(bone, [o for o, *_ in sk.ties]); return sk
    H = at("head"); n = len(Head.made); one("head", H + V((0, -0.09, 0.135)), (6, 0, 0), w, 0.0165, COLD); chief = Head.made[n]
    for i, (bone, p, t) in enumerate((("head", H + V((0.165, -0.035, 0.03)), (2, 14, 28)), ("head", H + V((-0.165, -0.040, 0.035)), (2, -14, -30)), ("pelvis", V((0.20, -0.20, 0.90)), (12, 24, 20)), ("chest", V((0.30, -0.085, 1.50)), (0, 10, 34)), ("chest", V((-0.30, -0.085, 1.50)), (0, -10, -36)), ("chest", V((0.0, -0.255, 1.23)), (8, 5, 6)), ("shinL", at("shinL") + V((0.01, -0.085, 0.02)), (10, 0, 14)), ("shinR", at("shinR") + V((-0.01, -0.085, 0.02)), (10, 0, -16)))): one(bone, p, t, i + w + 1, (0.0128, 0.0108, 0.0112, 0.0122, 0.0134, 0.0100, 0.0120, 0.0110)[i], COLD)
    Head.made[:] = Head.made[:n] + [chief]; chief.at = np.array(H + V((0, -0.09, 0.135))); f.on("neck", [shaft(V((x, 0.03, 1.46)), H + V((x * 0.7, 0.0, 0.03)), 0.026, mats[i]) for i, x in enumerate((-0.05, 0.05))])
    team = paint(TEAM)
    for name, y, wd, low in (("flapF", -0.205, 0.17, 0.42), ("flapB", 0.265, 0.21, 0.36)): o, tie = flap(g, name, (0, y, 0.95), wd, low, team, len(name) + w, rag=0.09); f.by(tie, moths(faded(o, 0.92, seed=w), 0.03, 0.5, w))
    f.skin(["pelvis", "spine"], tube([(0.245 * math.cos(q), 0.03 + 0.225 * math.sin(q), 0.950 + 0.012 * math.sin(3 * q)) for q in np.linspace(0, TAU, 50)], [(0.032, 0.026)] * 50, team, seg=10, n=1, side=(0, 0, 1))); n = len(f.ties); cape(f, team, 0.62, 0.32, 4 + w); moths(faded(f.ties[n][0], 0.90, seed=w + 1), 0.03, 0.6, w)  # flags of every army that lost here
    f.on("handR", held(g, "R", tombstone(), 2.2, 0.82, roll=90)); f.trail = blade_line(g, "R", 0.58, 1.14, 2.2, 0.82); guard = dict(STAND, root=(0, 0, -0.02), hips=(3, 0, -10), spine=(8, 0, -6), head=(-4, 0, 14), footL=(0.04, -0.10, 0), footR=(-0.05, 0.10, 0), stepR=(0, 0, -24), handR=(-0.44, -0.40, 1.16), haftR=(-0.44, 0.30, 0.90), elbowR=(-1, 0.3, -0.5), handL=(0.54, -0.30, 0.92), haftL=(0.3, -0.6, 0.6)); march = dict(guard, footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0), handL=(0.52, -0.18, 0.88)); f = settle(f, guard, march, moves.amend(moves.cleave(guard, 0.6, across=0.9), {2: dict(handR=(-0.44, -0.12, 1.46), haftR=(-0.50, 0.75, 0.45)), 3: dict(handR=(-0.40, -0.20, 1.58), haftR=(-0.10, 0.45, 0.80)), 4: dict(haftR=(0.70, -0.85, 1.1)), 5: dict(haftR=(0.95, -1, 0.10), handR=(0.08, -0.36, 1.06))}), 1.5); f.moves["walk"] = moves.walk(march, 0.36, 0.20, 2.2, 0.036, 6, 0.12); return crumble(f, guard)


def old_crown():
    """Gold that outlived the name on it: nine points, stones in the side's colour, a dent."""
    gd = old_gold(); r, cy = 8.7, 1.0; P = []; n = 108; top = lambda q: 5.6 + 5.4 * abs(math.cos(4.5 * q)) ** 2.4 * (1.25 if math.cos(q + math.pi / 2) > 0.90 else 1.0)
    for z_ in np.linspace(0, 1, 7):
        for j in range(n): q = TAU * j / n - math.pi / 2; k = 1 + 0.14 * z_ + 0.02 * math.sin(2 * q + 1); P.append(V((r * k * math.cos(q), cy + 1.10 * r * k * math.sin(q), 4.6 + top(q + math.pi / 2) * z_)))
    o = mesh(P, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(6) for j in range(n)], gd); o.modifiers.new("t", "SOLIDIFY").thickness = 0.35; o["room"] = (8.2, 9.2, 1.0, 4.2, 9.0, 99); ring = lambda z, t: tube([(r * 1.03 * math.cos(q), cy + 1.10 * r * 1.03 * math.sin(q), z) for q in np.linspace(0, TAU, 60)], [t] * 60, gd, seg=8, n=1)
    return [o, ring(4.8, 0.45), ring(7.0, 0.35)] + [ball((r * 1.05 * math.cos(q), cy + 1.10 * r * 1.05 * math.sin(q), 5.9), (0.75, 0.75, 0.62), paint(TEAM, kind="wet")) for q in np.linspace(0, TAU, 10)[:-1] - math.pi / 2] + [ball((r * 1.17 * math.cos(q), cy + 1.10 * r * 1.17 * math.sin(q), 4.6 + top(q + math.pi / 2) + 0.4), 0.62, gd) for q in TAU * np.arange(9) / 9 - math.pi / 2]


def sceptre(length=1.62):
    """A long staff of black oak, a bronze hand at its head that holds a light."""
    p, gd = patina(), old_gold(); z = length * 0.62; return [tube([(0, 0, -length * 0.38), (0, 0, 0.2), (0, 0, z)], [0.017, 0.018, 0.020], paint(0x5a4632, kind="leather", grain=0.8), seg=12), *[tube([(0.024 * math.cos(q), 0.024 * math.sin(q), h) for q in np.linspace(0, TAU, 18)], [0.008] * 18, gd, seg=8, n=1) for h in (z - 0.02, z - 0.22, 0.12, -0.12)], *[tube([(0.016 * math.cos(q), 0.016 * math.sin(q), z), (0.070 * math.cos(q), 0.070 * math.sin(q), z + 0.075), (0.072 * math.cos(q), 0.072 * math.sin(q), z + 0.150), (0.026 * math.cos(q), 0.026 * math.sin(q), z + 0.225)], [0.013, 0.012, 0.010, 0.005], p, seg=8, n=6) for q in np.linspace(0, TAU, 6)[:-1]], ball((0, 0, z + 0.115), 0.044, paint(COLD, glow=1.8))]


def on_the_fur(h, collar):
    """Long hair that reaches the fur collar of the king does not end there: it lies down on it, and follows it."""
    at, k = np.array(h.at), h.size; mid = lambda q: 1.425 - 0.050 * np.maximum(0, np.cos(q)) - 0.010 * np.abs(np.sin(q)); low_, turn, N, M = -1.2, 4.6, 40, 20

    def round_(P): X, Y = P[..., 0] / 0.215, (P[..., 1] - 0.018) / 0.142; q, x, z = np.arctan2(X, -Y), (np.hypot(X, Y) - 1) * 0.19, 0; z = P[..., 2] - mid(q); a = np.arctan2(z, x); return q, np.where(a < low_, a + TAU, a), np.hypot(x, z)
    q, a, d = round_(np.array([o.matrix_world @ v.vector for o in collar for v in o.data.attributes["position"].data])); cell = np.round(q / TAU * N).astype(int) % N * M + np.clip(((a - low_) / turn * M).astype(int), 0, M - 1); thick = np.array([np.quantile(d[cell == i], 0.90) if (cell == i).sum() > 5 else 0.06 for i in range(N * M)]).reshape(N, M)  # how thick the fur really is, all round
    for _ in range(2): thick = (np.roll(thick, 1, 0) + 2 * thick + np.roll(thick, -1, 0)) / 4; e = np.pad(thick, ((0, 0), (1, 1)), "edge"); thick = (e[:, :-2] + 2 * thick + e[:, 2:]) / 4
    print("FUR %.1f to %.1f cm thick" % (thick.min() * 100, thick.max() * 100))

    def fur_at(q, a): u, v = q / TAU * N, np.clip((a - low_) / turn * M - 0.5, 0, M - 1.001); i, j = np.floor(u).astype(int), np.floor(v).astype(int); u, v = u - i, v - j; return (thick[i % N, j] * (1 - u) + thick[(i + 1) % N, j] * u) * (1 - v) + (thick[i % N, j + 1] * (1 - u) + thick[(i + 1) % N, j + 1] * u) * v

    def on(q, a, lift): out = fur_at(q, a) + lift; r = 1 + out * np.cos(a) / 0.19; return np.stack([0.215 * r * np.sin(q), 0.018 - 0.142 * r * np.cos(q), mid(q) + out * np.sin(a)], -1)

    def lay(S, rnd):
        """Most of it goes down behind the shoulders; on each side four thin locks come forward and hang over the fur on the chest, no two alike: loose strands, or they look like tusks."""
        n, m = S.shape[:2]; row = np.arange(n); root = S[:, 0]; side = np.where(root[:, 0] > 0, 1, -1); turn_ = np.arctan2(np.abs(root[:, 0]), -(root[:, 1] - 1)) + rnd.normal(0, 0.05, n); rank = np.zeros(n)
        for s in (-1, 1): x = side == s; rank[x] = np.argsort(np.argsort(turn_[x])) / max(1, x.sum())
        few = 0.06; front = rank < few; j = np.searchsorted((0.34, 0.60, 0.83, 1.0), np.minimum(rank / few, 0.999)); j = np.where(side > 0, j, (j + 2) % 4); w_, r_ = rnd.uniform(0, TAU, n), np.sqrt(rnd.random(n)); stray = front & (rnd.random(n) < 0.03); u1 = rnd.random(n)
        q0 = np.where(front, np.array((0.60, 0.44, 0.78, 0.33))[j], math.pi - 0.12 - 1.05 * (1 - rank)); q1 = np.where(front, np.array((0.52, 0.47, 0.70, 0.30))[j], q0 + 0.05); a1 = np.where(front, np.array((-0.75, -0.10, -0.40, -1.05))[j] + 0.85 * u1 ** 1.6, 0.7 + 0.9 * u1); a0 = 2.45
        first = np.where((S[..., 2] < 1.0).any(1), (S[..., 2] < 1.0).argmax(1), m - 1); x = np.linspace(0, 1, 16)[None] * first[:, None]; i = np.minimum(x.astype(int), m - 2); u = (x - i)[..., None]; A_ = (S[row[:, None], i] * (1 - u) + S[row[:, None], i + 1] * u) * k + at  # on the head as it was
        t = np.linspace(0, 1, 26)[None]; thin = np.where(front, 1.9, 1.6)[:, None] * (1 - np.where(front, 0.55, 0.90)[:, None] * t ** 1.5); q = (q0[:, None] + (q1 - q0)[:, None] * t ** 1.4 + 0.035 * np.sin(5 * t + 2.3 * j[:, None]) * t + (np.where(front, 0.050, 0.040) * r_ * np.cos(w_))[:, None] * thin + stray[:, None] * 0.16 * np.cos(w_)[:, None] * t) * side[:, None]; C_ = on(q, a0 + (a1[:, None] - a0) * t, 0.001 + 0.0045 * (1 + r_ * np.sin(w_))[:, None] * thin)
        p, e = A_[:, -1], C_[:, 0]; far = np.linalg.norm(e - p, axis=1)[:, None, None]; g0 = (A_[:, -1] - A_[:, -3]); g0 = g0 / np.maximum(np.linalg.norm(g0, axis=1, keepdims=True), 1e-6); g1 = C_[:, 1] - C_[:, 0]; g1 = g1 / np.maximum(np.linalg.norm(g1, axis=1, keepdims=True), 1e-6); s = np.linspace(0, 1, 12)[None, 1:-1, None]; H = (2 * s ** 3 - 3 * s ** 2 + 1) * p[:, None] + (s ** 3 - 2 * s ** 2 + s) * far * g0[:, None] + (3 * s ** 2 - 2 * s ** 3) * e[:, None] + (s ** 3 - s ** 2) * far * 0.8 * g1[:, None]  # and down beside the neck
        return (np.concatenate([A_, H, C_], 1) - at) / k
    return lay


def grave_king(v):
    """The king nobody remembers. He remembers everyone, and calls them by name."""
    f, w = dead(v, joints=ELF, skirt=(1.00, 0.08)); f.size = 1.14; g = f.rig; gd, team = old_gold(), paint(TEAM); skeleton(f, w, snug=0.84); under = paint(0x4a3c34); n = len(f.ties); gown(f, under, 0.22, 0.88, 5, fold=1.2, edge=paint(0x9a7c3a), out=0.06); rotten(f, n, 0.03, 0.4, w); k = lambda z: max(0, (1.0 - z) / 0.92) ** 0.75; weigh = skirt_weights(g, 1.00, 0.08); N, M_ = 34, 80; P = []
    for i in range(N + 1):  # the robe of state, open in front, falls to the ground
        z = 1.02 - 0.965 * i / N
        for j in range(M_ + 1): t = 0.42 + 0.10 * k(z) + (TAU - 0.84 - 0.20 * k(z)) * j / M_; fold = 1 + (0.030 * math.cos(11 * t) + 0.024 * math.cos(5 * t + 2)) * k(z); P.append(V(((0.176 + 0.150 * k(z)) * fold * math.sin(t), 0.02 + 0.10 * k(z) * max(0, -math.cos(t)) - (0.144 + 0.150 * k(z)) * fold * math.cos(t), z)))
    robe = mesh(P, [(i * (M_ + 1) + j, i * (M_ + 1) + j + 1, (i + 1) * (M_ + 1) + j + 1, (i + 1) * (M_ + 1) + j) for i in range(N) for j in range(M_)], team); robe.modifiers.new("t", "SOLIDIFY").thickness = 0.010; f.by(weigh, moths(faded(robe, 0.92, seed=w), 0.0, 0.40, w)); fur_ = (0xb8ae98, 0x8a7e68)
    for j in (0, M_): line = [P[i * (M_ + 1) + j] for i in range(0, N, 3)]; f.by(weigh, ruff(line, [0.026] * len(line), fur_, 5200, 0.030, (0, 0, -1), j))
    n = len(f.ties); cape(f, team, 0.04, 0.44, 4 + w); moths(faded(f.ties[n][0], 0.92, seed=w + 2), 0.01, 0.35, w); ring = [(0.215 * math.sin(q), 0.018 - (0.150 if math.cos(q) > 0 else 0.135) * math.cos(q), 1.425 - 0.050 * max(0, math.cos(q)) - 0.010 * abs(math.sin(q))) for q in np.linspace(0, TAU, 30)]; fur_ = ruff(ring, [0.050] * 30, fur_, 14000, 0.045, (0, 0, -1), 7); f.skin(["chest"], fur_)
    f.skin(["chest"], tube([((0.150) * math.sin(q), 0.0 - 0.150 * math.cos(q), 1.380 - 0.085 * max(0, math.cos(q))) for q in np.linspace(-1.5, 1.5, 24)], [(0.020, 0.008)] * 24, gd, seg=10, n=1, side=(0, 0, 1)), ball((0, -0.168, 1.255), (0.042, 0.014, 0.046), gd), ball((0, -0.182, 1.255), (0.022, 0.012, 0.025), paint(TEAM, kind="wet"))); f.skin(["pelvis", "spine"], *belt(1.005, 0.170, 0.138, leather(0x4a3322))); f.on("pelvis", ball((0, -0.142, 1.005), (0.044, 0.012, 0.040), gd))
    h = skull(f, w, gape=9, size=HEAD * 1.04); remains(f, h, 0xdcd8ce, -30, 1.0, 4.2, 3, 40000, behind=True, bed=on_the_fur(h, fur_) if kit.fine else None); wear(f, h, old_crown()); bone_beard(f, h, 0xdcd8ce, 1, 26.0, 22.5, 5, 4.6, False, -3.4)
    f.on("handL", held(g, "L", sceptre(), 1.2)); spark(f, 0x8ff0dc, 1.25); guard = dict(STAND, spine=(2, 0, -4), head=(4, 0, 12), hips=(0, 0, -6), handR=(-0.44, -0.42, 1.18), haftR=(-0.6, -0.4, 0.7), elbowR=(-1, 0.3, -0.5), handL=(0.46, -0.28, 1.12), haftL=(0.10, 0.0, 1), draw=(0, 0, 0)); march = dict(guard, handR=(-0.36, -0.30, 1.04)); f = settle(f, guard, march, moves.amend(moves.cast(guard), {2: dict(handL=(0.46, -0.20, 1.40), haftL=(0.05, 0.25, 1)), 3: dict(handL=(0.48, -0.26, 1.52), haftL=(0.10, 0.10, 1)), 4: dict(handL=(0.42, -0.50, 1.20), haftL=(0.10, -0.55, 1)), 5: dict(handL=(0.40, -0.52, 1.12), haftL=(0.10, -0.60, 1)), 6: dict(handL=(0.44, -0.38, 1.10))}), 1.0); f.moves["walk"] = moves.walk(march, 0.31, 0.13, sway=1.6, bounce=0.032, lean=6.0, arms=0.14); return crumble(f, guard, "L")


def alone(lens, look, change, facing, at=(0, 0, 0), more=(), **k): return {**grim({}, {}, {}), "lens": lens, "look": look, "who": [("a", change, facing, at), *more], **k}
dead_riders.card = {**grim({}, {}, {}, look=(0.02, 0, 1.66), lens=150), "who": [("a", dict(handR=(-0.50, -0.20, 0.92), haftR=(-1.0, 0.05, 0.62), head=(0, 0, -14), crane=(4, 0, 10)), 18, (0.02, -0.55, 0)), ("b", dict(head=(0, 0, 8), crane=(0, 0, 8)), -14, (-0.56, 0.9, 0)), ("c", dict(haftR=(-0.2, 0.1, 1), head=(0, 0, -4)), 30, (0.58, 0.9, 0))]}
barrow_hounds.card = alone(190, (-0.02, 0, 0.98), dict(bite=(14, 0, 0), crane=(-4, 0, -10)), 34, (-0.42, -0.3, 0), [("b", dict(crane=(-4, 0, 8), fan=(-95, 0, 25)), -30, (-0.05, 1.3, 0)), ("c", dict(crane=(-6, 0, 0), fan=(-15, 0, 10)), 20, (0.42, 1.5, 0))], close=0)
skull_thrower.card = alone(92, (0.02, 0, 1.36), dict(crew=(0.86, -0.86, -30), draw=(0, 1, 0), handR=(-0.24, -0.33, 1.10), handL=(0.30, -0.14, 0.98), beam=(-20, 0, 0)), 26, (-0.10, 0.30, 0), close=0)
dirge_bell.card = alone(112, (0.05, 0, 1.36), dict(beam=(16, 0, 0), load=(-14, 0, 0)), 30, (0.0, 0.2, 0), close=0)
gravediggers.card = grim(dict(handR=(-0.40, -0.24, 0.98), haftR=(-0.24, 0.04, 1), handL=(0.44, -0.34, 1.30)), dict(handL=(0.36, -0.2, 1.10), haftR=(-0.14, 0.05, 1)), dict(handL=(0.44, -0.2, 1.16), haftR=(-0.05, 0.05, 1)))
corpse_cart.card = alone(118, (0.0, 0, 1.20), {}, 24, (0.10, -0.3, 0), close=0)
bone_colossus.card = alone(84, (-0.16, 0, 2.02), dict(head=(-6, 0, -12), handR=(-0.52, -0.36, 1.12), haftR=(-0.40, 0.30, 0.8)), 16, (0.05, 0, 0), close=0, **{"from": (0.0, -8.0, 3.0)})
grave_king.card = alone(150, (0.02, 0, 1.72), dict(head=(0, 0, -14), hips=(0, 0, 8), handR=(-0.40, -0.44, 1.20), draw=(0, 1, 0)), 14)
UNITS = (dead_riders, barrow_hounds, skull_thrower, dirge_bell, gravediggers, corpse_cart, bone_colossus, grave_king)
