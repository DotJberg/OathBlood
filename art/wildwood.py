"""The wood elves' second eight: ash and thorn, wolves and unicorns without riders, and trees that walk."""
from elves import *

ASH = (0x2c2e2a, 0x33302a, 0x282c30, 0x34342c); RIND = (0x5f4c34, 0x4e4030, 0x6a583c, 0x463c30)


def rind(w=0): return paint(RIND[w % 4], kind="leather", grain=1.0)
def briar(mat, pts, r=0.013, thorn=0.030, seed=0, every=0.045):
    """A stem with thorns along a line of points."""
    rnd = random.Random(seed); P = [V(p) for p in spline([tuple(p) for p in pts], 7)]; out = [tube(P, [r * (1 - 0.3 * i / len(P)) for i in range(len(P))], mat, seg=8, n=1)]; run = 0
    for a, b in zip(P, P[1:]):
        run += (b - a).length
        if run > every: run = 0; d = V([rnd.uniform(-1, 1) for _ in range(3)]); d = (d - (b - a).normalized() * d.dot((b - a).normalized())).normalized(); out.append(spike(a + d * r * 0.7, d + (b - a).normalized() * 0.3, thorn, r * 0.55, paint(0x9a7a4a, kind="bone")))
    return out


def muffler(mat, seed=0):
    """A cloth over nose and mouth that hangs loose under the chin."""
    def shape(P):
        M = clay.mirror(P); x, y, z = P.T; d = clay.melt(clay.egg(M, (0, -3.0, -5.2), (7.0, 6.9, 7.4)), clay.limb(M, [(0, -9.3, -1.2), (0, -10.6, -3.6), (0, -9.6, -7.5), (0, -8.8, -13.5)], (1.2, 1.5, 1.8, 2.6)), 2.6); d = clay.melt(d, clay.limb(M, [(4.6, -4.6, -8), (3.6, -5.6, -13.5)], (2.2, 2.6)), 2.5)
        d = d - 0.30 * np.abs(np.sin(z * 0.62 + 0.10 * M[:, 0] ** 1.4 + seed)) * np.clip((-z - 2.5) / 3, 0, 1) - 0.22 * np.sin(x * 1.3 + seed) * np.clip((-z - 8) / 4, 0, 1); d = np.maximum(d, -(d + 0.45)); d = np.maximum(d, y + 1.5); d = np.maximum(d, z + 1.9 + 0.045 * x * x * (np.abs(x) < 4) + 0.72 * (np.abs(x) >= 4)); return np.maximum(d, -14.2 - 0.7 * np.sin(x * 0.9 + seed) - z)
    V_, F_, _ = clay.sculpt(shape, (-10, -14, -17), (10, 0, 0), 0.20 if kit.fine else 0.42, ("muffler", 2, seed)); return solid(V_, F_, mat)


def night_archers(v):
    """Blackened bows and ash on their faces. They only talk with their hands."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.72)); g = f.rig; k = (3, 0, 1, 2)[w]; dark = paint(ASH[w]); ash = lambda P: (linear(0x23262a), 0.60 * np.clip(1.6 - np.abs(P[:, 2] - 0.2 + 0.5 * np.sin(P[:, 0] * 1.3)) * 0.75, 0, 1) * (P[:, 1] < -2)); skin = FACES[k]["skin"]
    trousers(f, paint(0x2a2c2c), leather(0x2c2620), r=(0.090, 0.066, 0.046), tall=16, size=0.92, wrap=paint(0x45453c)); jerkin(f, leather((0x34322a, 0x3a342a, 0x2f3230, 0x38342c)[w]), 0.72, 5 + w); sleeves(f, dark, 0.86, skin=skin, to=0.88, grip=(0.5, 1.25)); f.on("foreL", bracer(g, "L", leather(0x2c2620), (0.054, 0.043), (0.34, 0.90))); quiver(f, leather(0x2c2620), 0x4a4a48, 7); cape(f, dark, 0.52, 0.25, w); f.skin(["chest"], sash([V((-0.150, 0.06, 1.455)), V((-0.155, -0.09, 1.41)), V((-0.02, -0.165, 1.25)), V((0.14, -0.125, 1.06)), V((0.185, 0.03, 1.00))], 0.052, paint(TEAM), 3 + w))
    h = elf_head(f, k, 0, False, kin=8, **UNDER, paint=ash); cloth_hood(f, h, dark, deep=0.8, point=2, cape=3, seed=w); f.on("head", h.add(muffler(paint(TEAM), w)))
    bow(f, 0.80, paint(0x1e1c1a, kind="leather", grain=0.6), 0x3a3c40, curve=0.17, recurve=0.18, thick=1.10); guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.08), spine=(9, 0, 0), head=(-6, 0, 24), handL=(0.37, -0.34, 1.06), haftL=(0.20, -0.06, 1), handR=(0.10, -0.32, 1.0), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -8), spine=(14, 0, 0), **TRAIL), moves.shoot(guard), 0.28, 0.13, 16.0)


def thorn_guard(v):
    """Armour of living briar, watered daily. Shaking hands with them is a mistake."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.66)); g = f.rig; stem = paint((0x7c7a3c, 0x86703c, 0x6e7438, 0x8a6a3e)[w], kind="leather", grain=0.8); rnd = random.Random(w); trousers(f, leather(0x4a4228), leather(0x4a3a22), r=(0.092, 0.068, 0.048), tall=18, size=0.94); jerkin(f, leather((0x7a4a2a, 0x6a4028, 0x845432, 0x5e3a26)[w]), 0.66, 7 + w); sleeves(f, paint((0xa8936a, 0x9a8258, 0xb09c74, 0x8c7850)[w]), 0.92, glove=leather(0x4a3a22))
    for i in range(16): q, s = 6.283 * i / 16, (-1) ** i; f.skin(["pelvis", "spine", "chest"], briar(stem, [((0.196 + 0.03 * math.sin(3.14 * t)) * math.sin(q + s * t * 1.5) * 1.03, 0.012 - (0.166 + 0.02 * math.sin(3.14 * t)) * math.cos(q + s * t * 1.5) * 1.03, 1.03 + 0.36 * t) for t in np.linspace(0, 1, 5)], 0.012, 0.034, i + w * 20, 0.055))
    for s, x in (("L", 1), ("R", -1)):
        a, b, c = joint(f, f"arm{s}"), joint(f, f"fore{s}"), joint(f, f"hand{s}"); tie = lambda P, a_=f"arm{s}": {"chest": 0.45 + 0 * P[:, 0], a_: 0.55 + 0 * P[:, 0]}; f.by(tie, ball(a + V((x * 0.02, 0, 0.035)), (0.100, 0.100, 0.070), rind(w)), *R.flat([briar(stem, [a + V((x * (0.02 + 0.105 * math.sin(t) * math.cos(k)), 0.105 * math.sin(t) * math.sin(k), 0.030 + 0.078 * math.cos(t))) for t in np.linspace(-1.5, 1.5, 5)], 0.012, 0.050, int(k * 9) + w, 0.04) for k in (0, 0.8, 1.6, 2.4)]))
        for bone, p, q_, r in ((f"fore{s}", b, c, 0.058), (f"arm{s}", a.lerp(b, 0.35), b, 0.080)): d = (q_ - p).normalized(); u = d.cross(V((0, 1, 0))).normalized(); n = d.cross(u); f.on(bone, [briar(stem, [p.lerp(q_, 0.12 + 0.74 * t) + (u * math.cos(5 * t + j) + n * math.sin(5 * t + j)) * (r - 0.012 * t) for t in np.linspace(0, 1, 7)], 0.0095, 0.030, j + w * 3, 0.05) for j in (0, 3.14)])
    h = elf_head(f, w, 0, False, kin=9, **UNDER); cloth_hood(f, h, paint((0x7a5a34, 0x6a4c30, 0x866440, 0x5e4630)[w]), cape=5, seed=w); [f.on("head", h.add(o)) for j in (0, 1, 2) for o in briar(stem, [((10.6 + 0.6 * math.sin(3 * q + j)) * math.cos(q), 0.2 + (12.6 + 0.6 * math.sin(3 * q + j)) * math.sin(q), 6.8 + 0.9 * math.sin(4 * q + j * 2)) for q in np.linspace(0, 6.283, 14)], 0.75, 3.0, j, 2.4)]
    f.on("handR", held(g, "R", sword(0.66, 0.036, 0.085), 1.15)); f.trail = blade_line(g, "R", 0.18, 0.74); c = joint(f, "shield") + V((0, -0.13, 0)); f.on("shield", place(round_shield(0.27, 1.12, paint(0xb09668, kind="leather", grain=0.7), rim=stem, boss=rind(w), sign=TEAM), c), [briar(stem, [c + V((0.285 * math.cos(q + j), -0.012 + 0.012 * math.sin(5 * q), 0.315 * math.sin(q + j))) for q in np.linspace(0, 6.283, 12)], 0.013, 0.055, j + 5, 0.05) for j in (0, 1)])
    guard = dict(STAND, handR=(-0.50, -0.20, 1.12), haftR=(-0.55, 0.42, 0.9), handL=(0.20, -0.34, 1.12), shield=(0.12, -1, 0.05)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.slash(guard, 1.0), 0.24, 0.11, 6.0)


def wood_wolves(v):
    """A grey pack that hunts beside the elves and takes its share first."""
    w = "abcd".index(v); f = Body(Steed(WOLF)); f.size = 0.92; wolf(f, *((0x7a766e, 0x3a3834, 0xc0b8a8), (0x5e5a54, 0x2a2826, 0x9a9488), (0x8a7c66, 0x4a3e30, 0xc8bca0), (0x6a6a6a, 0x34343a, 0xb0b0ac))[w], seed=w, girth=0.82)
    blanket(f, paint(TEAM), 6.4, 0.32, 0.17, leather(0x4a3420)); straps(f, leather(0x4a3420), 5.2, (-0.13, 0.10), 0.024); J = f.rig.J; c = V(J["neck"]).lerp(V(J["neck2"]), 0.35); band = [c + V((0.158 * math.cos(q), 0.09 * math.sin(q) - 0.01, 0.192 * math.sin(q) - 0.012)) for q in np.linspace(0, 6.283, 48)]
    f.skin(["trunk", "crest0"], tube(band, [(0.050, 0.010)] * 48, paint(TEAM), seg=10, n=1, side=(0, 1, 0)), [tube([p + V((0, d, 0)) for p in band], [(0.008, 0.009)] * 48, leather(0x4a3420), seg=8, n=1, side=(0, 1, 0)) for d in (-0.046, 0.046)])  # a broad collar over the fur
    f.moves, f.guard = hunt("bite", 0.36, 0.80, 0.15); return f


def unicorns(v):
    """Nothing like the tapestries: scarred, heavy and bad-tempered, with a horn that closes wounds."""
    w = "abcd".index(v); f = Body(Steed(HORSE)); f.size = 0.92; J = f.rig.J; horse(f, ((0xd4d0c6, 0xb4aea2), (0xb8b6b4, 0x94908c), (0xe0dacb, 0xc4bcac), (0xa4a4a6, 0x84848a))[w], (0xe8e4d8, 0x8a8a8c, 0xf0ead8, 0xc8c8c4)[w], -0.4, 1.08, 1.12, w); P0 = V(J["poll"]); base, d = P0 + V((0, -0.125, 0.005)), V((0, -0.72, 0.72)).normalized(); u, n = V((1, 0, 0)), d.cross(V((1, 0, 0))); ivory = paint(0xf0e6cc, kind="bone", rough=0.25); glow_ = paint(0xd8ffe0, glow=1.8)
    f.on("muzzle", tube([base - d * 0.02, base + d * 0.16, base + d * 0.33, base + d * 0.42], [0.024, 0.018, 0.009, 0.001], ivory, seg=16, n=5, round_ends=False), tube([base + d * (0.38 * t) + (u * math.cos(20 * t) + n * math.sin(20 * t)) * (0.024 - 0.020 * t) for t in np.linspace(0, 1, 70)], [0.0035 * (1 - 0.6 * t) for t in np.linspace(0, 1, 70)], glow_, seg=6, n=1))
    a, b = V(J["neck"]), V(J["poll"]); leaf = leaf_paint(MOSS); ring = [a.lerp(b, 0.12) + V((0.158 * math.sin(q), 0.10 * math.cos(q), 0.03 + 0.233 * math.cos(q))) for q in np.linspace(0, 6.283, 49)[:-1]]; mid = a.lerp(b, 0.12) + V((0, 0, 0.03)); P = np.repeat(np.array([list(p) for p in ring]), 4, 0) + np.random.default_rng(w).normal(0, 0.012, (192, 3)); N = P - np.array(mid) + (0, -0.05, 0)
    f.on("crest0", tube([*ring, ring[0]], [0.015] * 49, paint(0x5a6a2c, kind="leather", grain=0.8), seg=8, n=1), leafage(P, leaf, w, 150, 0.036), blossoms(P + N / np.linalg.norm(N, axis=1)[:, None] * 0.022, N, paint(TEAM), w, 0.030))
    c = V(J["saddle"]); blanket(f, paint(TEAM), 1.6, 0.46, 0.27, paint(0xd2a13c)); straps(f, leather(0x6a4c2c), 1.0, (-0.14, 0.16)); P = np.array([list(a.lerp(b, t) + V((s * 0.09, 0.09, 0.05))) for t in np.linspace(0.1, 0.9, 16) for s in (-1, 1)]); f.skin(["trunk", "crest0", "crest1"], leafage(P, leaf, w, 26, 0.042)); f.moves, f.guard = hunt("gore", 0.34, 1.14, 0.24); return f


def seed_slinger(v):
    """Throws ripe pods that burst into itching, choking spores."""
    w = "abcd".index(v); J = dict(pivot=(0, 0.02, 0.44), post=(0, 0.0, 0.4), load=(0, 0.10, 1.62)); C = {n: (x * 0.40, y, 0.26) for n, x, y in (("wheelFL", 1, -0.40), ("wheelFR", -1, -0.40), ("wheelBL", 1, 0.46), ("wheelBR", -1, 0.46))}; g = Crewed(ELF, J, C); f = person(ELF, (1.00, 0.72), rig=g); f.size = 0.90; bark, green = rind(0), paint(0x6f6a38, kind="leather", grain=0.9); leaf = leaf_paint(MOSS); team = paint(TEAM)
    f.on("frame", [tube([(x * 0.22, -0.66, 0.40), (x * 0.27, -0.2, 0.33), (x * 0.26, 0.4, 0.34), (x * 0.20, 0.78, 0.44)], [0.040, 0.052, 0.050, 0.030], bark, seg=12) for x in (-1, 1)], [tube([(-0.42, y, 0.26), (0, y, 0.33), (0.42, y, 0.26)], [0.028, 0.034, 0.028], bark, seg=10) for y in (-0.40, 0.46)], [tube([(x * 0.25, -0.34, 0.34), (x * 0.24, -0.16, 0.72), (x * 0.05, -0.08, 0.98), (-x * 0.06, -0.10, 1.03)], [0.042, 0.036, 0.034, 0.020], bark, seg=12) for x in (-1, 1)], coil((-0.13, 0.02, 0.44), (0.13, 0.02, 0.44), 0.055, 7, 0.017), crown(V((0.22, 0.74, 0.50)), 0.13, 160, leaf, 2), crown(V((-0.24, -0.62, 0.46)), 0.12, 150, leaf, 3)); f.on("post", coil((-0.10, -0.09, 1.0), (0.10, -0.09, 1.0), 0.052, 6, 0.013), tube([(0.02 + 0.055 * math.cos(q), -0.12, 1.0 + 0.055 * math.sin(q)) for q in np.linspace(0, 6.283, 20)], [(0.034, 0.008)] * 20, team, seg=8, n=1, side=(0, 1, 0)))
    f.on("beam", tube([(0, 0.02, 0.40), (0.02, 0.01, 0.75), (-0.015, 0.03, 1.10), (0, 0.04, 1.44)], [0.055, 0.046, 0.038, 0.028], green, seg=16, n=8), [tube([V((0, 0.05, 1.42)), V((0.10 * math.cos(q), 0.07 + 0.10 * math.sin(q), 1.50)), V((0.125 * math.cos(q), 0.09 + 0.125 * math.sin(q), 1.60))], [0.018, 0.014, 0.004], green, seg=8, n=5) for q in np.linspace(0, 6.283, 7)[:-1]], crown(V((0.05, 0.02, 0.92)), 0.10, 90, leaf, 5), tube([(0.052 * math.cos(q), 0.02 + 0.052 * math.sin(q), 0.78) for q in np.linspace(0, 6.283, 24)], [(0.045, 0.008)] * 24, team, seg=8, n=1, side=(0, 0, 1)))
    pod = V(J["load"]); husk = paint(0x8a9a3a, kind="skin", rough=0.35, grain=0.3); f.on("load", ball(pod, (0.105, 0.105, 0.125), husk), [tube([pod + V((math.cos(q) * 0.107 * math.sin(t), math.sin(q) * 0.107 * math.sin(t), 0.127 * math.cos(t))) for t in np.linspace(0.15, 3.0, 9)], [0.006] * 9, paint(0x5a6a24), seg=6, n=1) for q in np.linspace(0, 6.283, 8)[:-1]], tube([pod + V((0, 0, 0.12)), pod + V((0.02, 0, 0.18))], [0.014, 0.008], paint(0x5a4a24), seg=8)); f.on("frame", [ball((0.10 * (-1) ** i, 0.30 + 0.13 * i, 0.44), (0.085, 0.080, 0.095), husk) for i in range(3)]); [f.on(n, wheel(0.26, 0.055, 6, c, True)) for n, c in C.items()]
    enlarge(f, 1.18); k = (0, 1, 3, 2)[w]; skin = FACES[k]["skin"]; bare(f, skin, leather(0x5c4a30)); jerkin(f, leather((0x6a5c34, 0x55582f, 0x74603a, 0x4c4a2c)[w]), 0.74, 5 + w); sleeves(f, team, 0.86, skin=skin, to=0.72); h = elf_head(f, k, 0.26, True, kin=10); scarf(f, team, seed=w); x = 0.90 if w % 2 == 0 else -0.90; guard = dict(STAND, handR=(-0.32, -0.26, 1.10), haftR=(-0.2, -1, 0.1), handL=(0.32, -0.22, 0.98), haftL=(0, -1, 0.2), spine=(3, 0, 0)); return serve(f, guard, (x, 0.48, -36 if x > 0 else 36), (0, 1.25, 0), -78.0, 6.0, 0.05, strain=12)


def living_staff(z):
    """The top of a staff that is still growing."""
    leaf = leaf_paint(MOSS); b = rind(2); return [tube([(0, 0, z - 0.03), (0.05, 0, z + 0.08), (0.02, 0.02, z + 0.20), (-0.05, 0, z + 0.27)], [0.019, 0.018, 0.013, 0.004], b, seg=10, n=6), tube([(0, 0, z), (-0.06, 0.01, z + 0.07), (-0.09, 0, z + 0.17)], [0.015, 0.011, 0.003], b, seg=8, n=5), crown(V((-0.03, 0.01, z + 0.25)), 0.085, 70, leaf, 1), crown(V((0.06, 0.0, z + 0.17)), 0.065, 50, leaf, 2), crown(V((-0.10, 0.0, z + 0.17)), 0.055, 40, leaf, 3), ball((0.0, -0.01, z + 0.12), 0.026, paint(0xb8ff80, glow=3.0))]


def druids(v):
    """Old elves in moss cloaks with living staffs. They remember this forest as a meadow."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.24)); g = f.rig; k = (2, 0, 3, 1)[w]; old = dict(age=1.0, cheek=1.25, frown=0.3); grey = (0xc8c0b0, 0xa89c88, 0xd8d4c8, 0x8a8478); skin = FACES[k]["skin"]; trousers(f, paint(0x4c4a30), leather(0x4a3a22), tall=8); coat(f, paint((0xb0a684, 0x9c9674, 0xb8a88a, 0x8f8a70)[w]), 0.24, 0.96, 5 + w, rag=0.05, fold=1.4, edge=paint(TEAM), flare=0.55); f.skin(["pelvis", "spine"], *belt(1.005, 0.170, 0.138, rind(1)))
    for name, y in (("front", -0.182), ("rear", 0.215)): o, tie = flap(g, name, (0, y, 1.0), 0.135, 0.30, paint(TEAM), w, rag=0.05); f.by(tie, o)
    sleeves(f, paint((0xb0a684, 0x9c9674, 0xb8a88a, 0x8f8a70)[w]), 1.10, skin=skin, to=0.86); f.skin(["chest"], sash([V((x, y, z)) for x, y, z in ((0.17, -0.09, 1.40), (0.03, -0.172, 1.25), (-0.15, -0.13, 1.07))], 0.075, paint(TEAM), w)); cape(f, paint(0x3f4a26), 0.22, 0.30, 5 + w, collar=paint(TEAM), leaves=leaf_paint(MOSS if w != 2 else AUTUMN)); h = elf_head(f, k, 0.40, True, hairs=grey, kin=11, **old); h2 = len(h.parts); h.beard(grey[k], 9.0 if w % 2 == 0 else 5.0, count=30000); f.on("head", h.parts[h2:])
    f.on("head", [h.add(tube([(x * 4.6, -3.5, 8.5), (x * 8.0, -1.5, 13.0), (x * 9.0, -3.0, 19.0), (x * 13.0, -1.0, 23.0)], [0.95, 0.80, 0.55, 0.10], rind(2), seg=10, n=6)) for x in (-1, 1)], [h.add(tube([(x * 8.3, -2.0, 15.0), (x * 12.0, 0.0, 16.5), (x * 14.0, -1.0, 19.5)], [0.55, 0.40, 0.08], rind(2), seg=8, n=5)) for x in (-1, 1)], [h.add(o) for o in keep(circlet(rind(2)), 1)]); f.on("handL", held(g, "L", staff(1.72, rind(2), living_staff), 1.2)); spark(f, 0xb8ff80, 1.1)
    guard = dict(STAND, spine=(8, 0, -6), head=(-6, 0, 12), handR=(-0.28, -0.36, 1.14), haftR=(-0.6, -0.2, 0.7), handL=(0.38, -0.30, 1.14), haftL=(0.05, 0.02, 1), draw=(0, 0, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.cast(guard), 0.28, 0.11, 11.0)


# ---------------------------------------------------------------- trees that walk

TREE = dict(hip=(0.14, 0.02, 0.74), spine=(0, 0.02, 0.86), chest=(0, 0.0, 1.10), neck=(0, -0.02, 1.52), head=(0, -0.03, 1.60), shoulder=(0.27, 0.0, 1.42), elbow=(0.52, 0.05, 1.10), wrist=(0.70, -0.08, 0.78), knee=(0.20, -0.06, 0.40), ankle=(0.22, 0.03, 0.11), toe=(0.24, -0.20, 0.03))


def furrows(ang, z, seed, n=9):
    """Old bark: long plates that part and meet again. 1 in the bottom of a furrow, 0 on a plate."""
    a = n * ang + 1.1 * np.sin(z * 0.075 + seed) + 0.7 * np.sin(z * 0.19 + 2 * ang + seed * 2); long_ = np.exp(-(np.sin(a / 2) / 0.24) ** 2); cross = np.exp(-(np.sin(z * 0.17 + 1.7 * np.sin(np.floor(a / 6.283) * 2.4 + seed)) / 0.13) ** 2) * 0.55; return np.maximum(long_, cross)


def bark_tint(w, deep, N, z, moss):
    """Dark in the furrows, grey on the plates, green where the rain settles."""
    base = np.array([linear(RIND[w % 4])]); k = deep[:, None]; c = base * (1.18 - 0.86 * k) + np.array([[0.05, 0.05, 0.045]]) * (1 - k); m = np.clip(moss * (N[:, 2:3] * 1.3 + 0.55 * N[:, 1:2] + 0.25 * np.sin(z * 0.13)[:, None]), 0, 0.85); return np.clip(c * (1 - m) + np.array([linear(0x5a6a26)]) * m, 0, 1)


def limb_of(f, a, b, r, w, seed, bones, knots=2, moss=0.5):
    """A branch as thick as a limb: crooked, furrowed, with knots."""
    a, b = V(a), V(b); rnd = random.Random(seed); d = (b - a).normalized(); u = d.cross(V((0, 1, 0.1))).normalized(); n = d.cross(u); L = (b - a).length; A = np.array(a) * 100; D, U, W = (np.array(q) for q in (d, u, n))
    pts = [np.array(a.lerp(b, t) + (u * math.sin(4 * t + seed) + n * math.cos(5 * t + seed)) * r[0] * 0.20) * 100 for t in np.linspace(0, 1, 5)]; rad = [100 * (r[0] + (r[1] - r[0]) * t) * (1 + 0.10 * math.sin(7 * t + seed)) for t in np.linspace(0, 1, 5)]; lumps = [(rnd.uniform(0.2, 0.85), rnd.uniform(0, 6.283)) for _ in range(knots)]
    def deep(P): Q = P - A; return furrows(np.arctan2(Q @ W, Q @ U), Q @ D, seed, 6)
    def shape(P):
        o = clay.limb(P, pts, rad)
        for t, q in lumps: c = A + D * L * 100 * t + (U * math.cos(q) + W * math.sin(q)) * rad[2] * 0.85; o = clay.melt(o, clay.egg(P, c, rad[2] * 0.45), rad[2] * 0.4); o = clay.crease(o, clay.egg(P, c + (U * math.cos(q) + W * math.sin(q)) * rad[2] * 0.45, 0.9), 1.0, 1.1)
        return o + 0.13 * rad[2] * deep(P)
    lo, hi = np.min(pts, 0) - max(rad) * 1.5, np.max(pts, 0) + max(rad) * 1.5; V_, F_, _ = clay.sculpt(shape, tuple(lo.round(1)), tuple(hi.round(1)), 0.55 if kit.fine else 1.0, ("branch", 2, seed, knots, tuple(np.round(rad, 2)), tuple(np.round(np.concatenate(pts), 1)))); from people import normals
    f.skin(bones, solid(V_ * 0.01, F_, paint(0xffffff, kind="leather", grain=1.0, tint=True), tint=bark_tint(w, deep(V_), normals(V_, F_), V_[:, 2], moss)))


def trunk_of(f, w, q, top, base, seed, old):
    """The trunk, with a face that the bark has grown round. Returns its shape, in centimetres."""
    t = top * 100; h = lambda z: t + (z - 152) * q; b = base * 100; rnd = random.Random(seed); fl = 0.86
    col = [((0, 3, b - 10), 17.5), ((0, 3, b + 10), 17.5), ((1.5, 2, (b + h(138)) / 2), 20), ((-1, 0, h(138)), 23), ((0, -1, h(160)), 18.5), ((2, 1, h(176)), 14), ((3, 2, h(192)), 9)]; pts, rad = [(x * q, y * q, z) for (x, y, z), _ in col], [r * q for _, r in col]
    def deep(P): return furrows(np.arctan2(P[:, 0], -P[:, 1]) , P[:, 2] / q, seed, 13 if old else 11)
    def shape(P):
        M = clay.mirror(P); at = lambda x, y, z: (x * q, y * q, h(z)); d = clay.limb(P, pts, rad, flat=((0, 1, 0), fl)); d = clay.melt(d, clay.limb(M, [at(6, 1, 143), at(24, 0, 141)], (13 * q, 10 * q)), 9 * q); d = d + 1.9 * q * deep(P) * np.clip(1 - np.exp(-((M[:, 0] / q - 7) / 9) ** 2 - ((P[:, 2] - h(160)) / q / 9) ** 2) * (P[:, 1] < 0), 0.15, 1)
        d = clay.melt(d, clay.limb(M, [at(1.6, -18.5, 164.0), at(8, -20.5, 168.5), at(15, -14, 168.0)], (2.4 * q, 3.4 * q, 1.6 * q)), 2.2 * q); d = clay.melt(d, clay.limb(M, [at(3.5, -18.5, 154.5), at(9, -18.5, 153.0), at(14, -13.5, 156)], (1.4 * q, 2.3 * q, 1.2 * q)), 2.0 * q)  # the brow, and swollen bark under the eye
        d = clay.carve(d, clay.limb(M, [at(4.0, -20.0, 158.8), at(8.4, -20.0, 160.6), at(12.0, -16.5, 162.0)], (1.5 * q, 2.7 * q, 1.4 * q)), 1.2 * q)
        d = clay.melt(d, clay.limb(P, [at(0.4, -16.5, 167), at(-0.4, -21.5, 158), at(1.2, -26.0, 151.5)], (2.4 * q, 3.3 * q, 2.5 * q)), 2.0 * q); d = clay.crease(d, clay.egg(P, at(1.6, -28.4, 150.4), 1.0 * q), 1.0 * q, 1.2 * q)  # a nose that was a branch, snapped off
        d = clay.carve(d, clay.limb(P, [at(-11.5, -15.5, 143.5), at(-5, -20.0, 140.8), at(3, -20.8, 142.0), at(11, -16.5, 139.6)], (0.5 * q, 1.7 * q, 2.1 * q, 0.5 * q)), 1.0 * q); d = clay.melt(d, clay.limb(P, [at(-9, -17.0, 138.0), at(0, -21.5, 136.4), at(9, -17.0, 135.4)], (1.2 * q, 2.4 * q, 1.2 * q)), 2.0 * q)
        for i in range(5 if old else 2): a = rnd_[i]; d = clay.melt(d, clay.egg(P, (math.sin(a[0]) * 21 * q, -math.cos(a[0]) * 17 * q, h(a[1])), a[2] * q), 3 * q)
        return d
    rnd_ = [(rnd.uniform(0.9, 5.3), rnd.uniform(104, 146), rnd.uniform(3.5, 6.0)) for _ in range(5)]; box = (-42 * q, -32 * q, b - 26 * q), (42 * q, 28 * q, h(204)); V_, F_, _ = clay.sculpt(shape, *[tuple(round(float(x), 1) for x in c) for c in box], (0.55 if kit.fine else 1.0) * (1 + 0.3 * old), ("trunk", 3, seed, old, round(q, 3), round(t, 1), round(b, 1))); from people import normals
    f.skin(TORSO + ["neck", "head"], solid(V_ * 0.01, F_, paint(0xffffff, kind="leather", grain=1.0, tint=True), tint=bark_tint(w, deep(V_), normals(V_, F_), V_[:, 2], 1.0 if old else 0.55) * np.clip(shape(V_ + normals(V_, F_) * 3.0 * q)[:, None] / (1.6 * q), 0.25, 1.0) * 1.5)); return shape


def round_trunk(shape, z, lift=0.010, n=60, sag=0.02):
    """A ring that lies on the trunk at height `z`."""
    r = np.linspace(4, 60, 180); out = []
    for i, k in enumerate(np.linspace(0, 6.283, n)): u = np.array((math.sin(k), -math.cos(k))); zz = z + sag * math.sin(2 * k + 1); d = shape(np.column_stack([u[0] * r, u[1] * r, 0 * r + zz * 100]).astype(np.float32)); s = r[np.nonzero(d < 0.3)[0].max()] * 0.01 + lift; out.append(V((u[0] * s, u[1] * s, zz)))
    w = [sum((out[(i + j) % (n - 1)] for j in range(-2, 3)), V()) / 5 for i in range(n)]; return [max(a, b, key=lambda p: p.x ** 2 + p.y ** 2) for a, b in zip(out, w)]


def treeman(v, J=TREE, size=1.35, girth=1.0, old=False, seed=0, leaves=MOSS):
    """A tree on two legs: a trunk with a face in it, roots for feet, twigs for fingers, leaves above."""
    w = "abcd".index(v); J = dict(J); f = Body(Biped(J)); f.size = size; g = f.rig; g.skirt_span = (0.86, 0.5); g.build = (1.4 * girth, 1.4 * girth, 0); at = lambda n: V(g.bones[n][1]); bark = rind(w); leaf = leaf_paint(leaves if w != 2 else AUTUMN); top = at("neck").z; q = girth; rnd = random.Random(seed + w); rnd_ = np.random.default_rng(seed + w); flowers = {}; shape = trunk_of(f, w, q, top, at("pelvis").z, seed + w, old); h = lambda z: top + (z - 152) * 0.01 * q
    def puff(bone, c, r, n, k, buds):
        """Leaves on the end of a branch, and `buds` flowers on the side that sees the sky."""
        d = rnd_.normal(size=(buds, 3)) * (1, 1, 0.8) + (0, -0.25, 0.75); d /= np.linalg.norm(d, axis=1)[:, None]; P, N = flowers.setdefault(bone, ([], [])); P.append(np.array(c) + d * r * (1.02, 1.02, 0.86)); N.append(d); f.on(bone, crown(c, r, n, leaf, k))
    for s, x in (("L", 1), ("R", -1)):
        a, b, c = at(f"arm{s}"), at(f"fore{s}"), at(f"hand{s}"); limb_of(f, a.lerp(V((0, 0, a.z)), 0.30), b, (0.104 * q, 0.072 * q), w, 3 + (x > 0) + seed, ["chest", f"arm{s}", f"fore{s}"]); limb_of(f, b, c, (0.076 * q, 0.058 * q), w, 5 + (x > 0) + seed, [f"arm{s}", f"fore{s}"]); d = (c - b).normalized(); th = V((0, -1, 0)); th = (th - d * th.dot(d)).normalized(); side = d.cross(th)
        f.on(f"hand{s}", ball(c + d * 0.03, 0.062 * q, bark), [tube([c + d * 0.04 + th * k * 0.045, c + d * 0.16 + th * k * 0.09 - side * 0.05 * x, c + d * 0.27 + th * k * 0.075 - side * 0.12 * x, c + d * 0.31 + th * k * 0.05 - side * 0.20 * x], [0.032 * q, 0.026 * q, 0.018 * q, 0.004], bark, seg=10, n=5) for k in (-1.1, -0.35, 0.4, 1.3)]); hp, kn, an = at(f"thigh{s}"), at(f"shin{s}"), at(f"foot{s}"); limb_of(f, hp + V((0, 0, 0.08)), kn, (0.130 * q, 0.100 * q), w, 7 + (x > 0) + seed, ["pelvis", f"thigh{s}", f"shin{s}"]); limb_of(f, kn, an, (0.102 * q, 0.100 * q), w, 9 + (x > 0) + seed, [f"thigh{s}", f"shin{s}", f"foot{s}"], moss=0.9)
        f.on(f"foot{s}", [tube([an + V((0, 0, 0.02)), an + V((math.sin(k) * 0.11, -math.cos(k) * 0.13, -0.04)) * q, an + V((math.sin(k + 0.2) * 0.20 * q, -math.cos(k + 0.2) * 0.24 * q, 0.022 - an.z)), an + V((math.sin(k + 0.1) * 0.30 * q, -math.cos(k + 0.1) * 0.36 * q, 0.012 - an.z))], [0.085 * q, 0.060 * q, 0.032 * q, 0.005], bark, seg=12, n=5) for k in (-1.9, -0.8, -0.1, 0.65, 1.7, 3.0)])
        for i in range(2): e = a + V((x * (0.12 + 0.15 * i), 0.14 - 0.04 * i, 0.34 + 0.02 * i)); f.on("chest", tube([a + V((x * 0.02, 0.0, 0.06)), a + V((x * (0.10 + 0.08 * i), 0.08 - 0.03 * i, 0.20 + 0.03 * i)), e], [0.040 * q, 0.026 * q, 0.006], bark, seg=10, n=5)); puff("chest", e, 0.145 * q, 210, 11 + i + (x > 0) * 5, 3)
        f.on(f"fore{s}", tube([b, b + V((x * 0.05, 0.07, 0.06)) * q, b + V((x * 0.10, 0.09, 0.14)) * q], [0.024 * q, 0.014 * q, 0.004], bark, seg=8, n=4)); puff(f"fore{s}", b + V((x * 0.09, 0.09, 0.13)) * q, 0.080 * q, 70, 20 + (x > 0), 2)
    f.on("head", [ball((x * 0.083 * q, -0.158 * q, h(160.3)), 0.0105 * q, paint(0xc8e070 if not old else 0xffa030, glow=1.5)) for x in (-1, 1)]); thin = 0.0022 if kit.fine else 0.0065
    f.on("head", locks([((x * 0.01 * q, (-0.225 + 0.0045 * abs(x)) * q, h(136.5 + 0.10 * abs(x))), (x * 0.02, -0.25, -1)) for x in np.linspace(-9, 9, 9 if old else 6)], hair_paint(0x76805a if not old else 0x9aa088), (0.12 if old else 0.11) * q, 0.013 * q, 0.6, seed, 0.05, 130 if kit.fine else 42, thin, 0.55, 0.06)); peak = V((0.03 * q, 0.02 * q, h(190)))  # lichen under the lip
    for i in range(9 if old else 6): k = 6.283 * i / (9 if old else 6) + w; e = peak + V((math.cos(k) * 0.29, 0.10 + math.sin(k) * 0.25, 0.10 + 0.10 * (i % 2) + 0.05 * math.sin(k))) * q; f.on("head", tube([peak - V((0, 0, 0.10)), peak.lerp(e, 0.55) + V((0, 0, 0.05)), e], [0.055 * q, 0.032 * q, 0.006], bark, seg=10, n=5)); puff("head", e, 0.175 * q, 330, 30 + i + w, 4)
    puff("head", peak + V((0, 0.06 * q, 0.22 * q)), 0.22 * q, 420, 50 + w, 6)
    band = at("chest").z + 0.05; bloom = paint(TEAM); vine = paint(0x5a6a2c, kind="leather", grain=0.8); big = 0.034 * q ** 0.5
    for i, (z, sag) in enumerate(((band, 0.05), (band - 0.17 * q, -0.06))):  # garlands of flowers round the trunk
        ring = round_trunk(shape, z, 0.018 * q, sag=sag); P = np.array([list(p) for p in ring]); P = np.repeat(P, 5, 0) + rnd_.normal(0, 0.016 * q, (len(P) * 5, 3)); N = (P - (0, 0, z)) * (1, 1, 0) + (0, 0, 0.12); f.skin(["pelvis", "spine", "chest"], tube(ring, [0.016 * q] * len(ring), vine, seg=8, n=1), leafage(P + N * 0.02, leaf, 60 + i, 150, 0.040), blossoms(P + N * 0.13, N, bloom, 61 + i, big))
    c = V(round_trunk(shape, band - 0.17 * q, 0.02, sag=-0.06)[0]); g.hang("rag", "chest", tuple(c), tuple(c + V((0.0, -0.02, -0.46 * q))), 18, 3.5, 0.5)
    for i, (x, l) in enumerate(((-0.11, 0.34), (-0.03, 0.50), (0.06, 0.40), (0.13, 0.28))):  # and vines that hang from them
        line = [c + V((x * q + 0.012 * math.sin(9 * t + i), -0.02 + 0.10 * x * x * q, -l * q * t)) for t in np.linspace(0, 1, 12)]; P = np.repeat(np.array([list(p) for p in line]), 3, 0) + rnd_.normal(0, 0.014 * q, (36, 3)); f.by(lambda P_: (lambda t: {"chest": 1 - t, "rag": t})(np.clip((c.z - P_[:, 2]) / 0.12, 0, 1)), tube(line, [0.008 * q] * 12, vine, seg=6, n=1), leafage(P, leaf, 70 + i, 24, 0.034), *blossoms(P, np.tile((0, -1, 0.35), (36, 1)), bloom, 80 + i, big * 0.9))
    for bone, (P, N) in flowers.items(): f.on(bone, blossoms(np.concatenate(P), np.concatenate(N), bloom, 90, big * 1.15))
    f.w = w; f.blood = 0x6a4a12; f.trunk = shape; return f


ROOTED = dict(R.STAND, root=(0, 0, -0.05), hips=(2, 0, -10), spine=(4, 0, -4), head=(-4, 0, 10), footL=(0.05, -0.14, 0), footR=(-0.07, 0.14, 0), stepL=(0, 0, 6), stepR=(0, 0, -20), handR=(-0.52, -0.20, 1.02), haftR=(-0.2, -1, 0.1), handL=(0.50, -0.26, 1.02), haftL=(0.2, -1, 0.1), elbowR=(-1, 0.4, -0.3), elbowL=(1, 0.4, -0.3))


def upright(move, guard, keep=0.45):
    """The same blow with a stiffer trunk, so that the crown does not hide it from above."""
    def out(t): c = dict(move(t)); return {**c, **{n: tuple(g + (x - g) * keep for x, g in zip(c[n], guard[n])) for n in ("spine", "hips", "head")}}
    return out


def lumber(f, guard, attack, slow=2.4): f.moves = dict(idle=moves.idle(guard, slow), walk=moves.walk(dict(guard, hips=(4, 0, -3), footL=(0.04, 0, 0), footR=(-0.04, 0, 0)), 0.30, 0.20, 1.9, 0.040, 6, 0.24), attack=attack, hit=moves.hit(guard, 0.6), die=moves.die(guard, thick=0.24, back=0.16)); f.guard = guard; return f


def pound(guard, wide=0.0):
    """Both arms up like a tree in a storm, and down on what stands before it. `wide`: longer arms need more room."""
    k = wide; up = dict(elbowR=(-1, 0.2, 0.3), elbowL=(1, 0.2, 0.3)); down = dict(elbowR=(-1, 0.1, 0.1), elbowL=(1, 0.1, 0.1))
    return moves.keys(guard, (0, {}), (1 / 8, dict(root=("+", 0, 0.05, -0.05), spine=("+", 6, 0, 0), handR=(-0.66 - k, 0.02, 1.02), handL=(0.66 + k, 0.02, 1.02))),
        (2 / 8, dict(**up, root=("+", 0, 0.09, 0.02), spine=("+", -12, 0, 0), handR=(-0.66 - k, 0.0, 1.70), handL=(0.66 + k, 0.0, 1.70), haftR=(-0.3, 0, 1), haftL=(0.3, 0, 1), footL=("+", 0, -0.03, 0.08))),
        (3 / 8, dict(**up, root=("+", 0, -0.02, 0.03), spine=("+", -15, 0, 0), handR=(-0.50 - k, -0.10, 2.02), handL=(0.50 + k, -0.10, 2.02), haftR=(-0.1, 0, 1), haftL=(0.1, 0, 1), footL=("+", 0, -0.20, 0.12), stepL=("+", -14, 0, 0))),
        (4 / 8, dict(**down, root=("+", 0, -0.18, -0.08), spine=("+", 16, 0, 0), head=("+", -8, 0, 0), handR=(-0.26, -0.72 - k, 1.10), handL=(0.26, -0.72 - k, 1.10), haftR=(0, -1, -0.2), haftL=(0, -1, -0.2), footL=("+", 0, -0.26, 0), stepR=("+", 20, 0, 0))),
        (5 / 8, dict(**down, root=("+", 0, -0.20, -0.14), spine=("+", 26, 0, 0), head=("+", -14, 0, 0), handR=(-0.24, -0.66 - k, 0.62), handL=(0.24, -0.66 - k, 0.62), haftR=(0, -0.8, -0.6), haftL=(0, -0.8, -0.6), footL=("+", 0, -0.26, 0), stepR=("+", 24, 0, 0))),
        (6 / 8, dict(root=("+", 0, -0.14, -0.09), spine=("+", 14, 0, 0), handR=(-0.38, -0.46, 0.80), handL=(0.38, -0.46, 0.80), footL=("+", 0, -0.17, 0.03))), (7 / 8, dict(root=("+", 0, -0.04, -0.03), spine=("+", 4, 0, 0), footL=("+", 0, -0.04, 0))), (1, {}))


def oakwalkers(v):
    """Young trees that learned to walk and have not yet learned to forgive axes."""
    f = treeman(v, seed=2); return lumber(f, dict(ROOTED), upright(pound(dict(ROOTED)), ROOTED, 0.7))


def old_oak(v):
    """Nine hundred years old, with owls in it. It has moved twice, both times for a war."""
    J = {**TREE, "hip": (0.19, 0.03, 0.66), "knee": (0.27, -0.06, 0.36), "ankle": (0.29, 0.03, 0.12), "toe": (0.32, -0.24, 0.03), "shoulder": (0.36, 0.0, 1.38), "elbow": (0.66, 0.05, 1.02), "wrist": (0.86, -0.10, 0.66)}; f = treeman(v, J, 2.15, 1.42, True, 7, ((0x6a5a14, 0xc8a030)))
    for x, y, z, r in ((0.41, -0.06, 1.575, 0.062), (-0.36, -0.05, 1.585, 0.052)):  # owls
        c = V((x, y, z)); bone = "chest"
        fluff = paint(0xb89a70, kind="leather", grain=0.8); f.on(bone, ball(c, (r * 0.85, r * 0.80, r * 1.25), fluff), ball(c + V((0, -r * 0.35, r * 1.05)), (r * 0.80, r * 0.62, r * 0.66), fluff), [ball(c + V((s * r * 0.34, -r * 0.92, r * 1.12)), r * 0.25, paint(0xffc030, kind="wet")) for s in (-1, 1)], [ball(c + V((s * r * 0.34, -r * 1.12, r * 1.12)), r * 0.12, paint(0x080808, kind="wet")) for s in (-1, 1)], spike(c + V((0, -r * 0.95, r * 0.95)), (0, -0.6, -1), r * 0.4, r * 0.10, paint(0x3a3020)), [spike(c + V((s * r * 0.5, -r * 0.3, r * 1.5)), (s * 0.4, 0, 1), r * 0.45, r * 0.16, fluff) for s in (-1, 1)])
    guard = dict(ROOTED, handR=(-0.54, -0.22, 0.98), handL=(0.54, -0.26, 0.98)); return lumber(f, guard, upright(pound(guard, 0.10), guard, 0.7), 3.0)


night_archers.card = card_(dict(moves.DRAWN, root=(0, 0, 0)), dict(EASY, root=(0, 0, 0)), dict(EASY, root=(0, 0, 0))); thorn_guard.card = card_(dict(handR=(-0.45, -0.32, 1.18), haftR=(-0.42, -0.05, 1), handL=(0.30, -0.34, 0.92), shield=(0, -1, 0.05)), {}, {}); druids.card = card_(dict(handL=(0.34, -0.32, 1.12), handR=(-0.24, -0.40, 1.22), draw=(0, 1, 0)), dict(draw=(0, 0, 0)), dict(draw=(0, 0, 0)))
base = card({}, {}, {}, team=CARD); wood_wolves.card = {**base, "lens": 108, "look": (0.02, -0.3, 0.78), "from": (0.0, -8.0, 1.7), "who": [("a", dict(crane=(-4, 0, 10), bite=(8, 0, 0), hoofFL=(0, -0.16, 0), hoofFR=(0, 0.06, 0)), 30, (0.08, -0.40, 0)), ("b", dict(crane=(-8, 0, 0), hoofFR=(0, -0.14, 0)), -16, (-0.52, 1.35, 0)), ("d", {}, 10, (0.78, 1.15, 0))]}
unicorns.card = {**base, "lens": 104, "look": (0.0, -0.4, 1.42), "who": [("a", dict(crane=(4, 0, 12)), 30, (0.10, -0.40, 0)), ("b", {}, -16, (-0.78, 0.80, 0)), ("c", {}, 46, (0.88, 0.80, 0))]}; oakwalkers.card = {**base, "lens": 84, "look": (0.0, 0, 2.02), "from": (0.0, -8.0, 2.0), "who": [("a", dict(handR=(-0.44, -0.40, 1.22)), 18, (0.05, -0.30, 0)), ("b", {}, -16, (-1.05, 0.90, 0)), ("c", {}, 34, (1.10, 0.90, 0))]}; old_oak.card = {**base, "lens": 66, "look": (0.0, 0, 3.10), "from": (0.0, -9.0, 2.4), "who": [("a", dict(handR=(-0.46, -0.42, 1.20)), 18, (0.0, 0, 0))]}
seed_slinger.card = {**base, "lens": 132, "look": (0.02, 0, 1.18), "who": [("a", dict(HIP, crew=(-0.80, -0.50, 14), beam=(-12, 0, 0), head=(-1, 0, -8)), 10, (0.32, 0.25, 0)), ("b", dict(crew=(0.66, 0.0, -16), beam=(-60, 0, 0)), 0, (0.22, 1.50, 0)), ("d", dict(crew=(-0.20, -0.95, 6), beam=(-60, 0, 0)), 0, (0.0, 3.00, 0))]}
UNITS = (night_archers, thorn_guard, wood_wolves, unicorns, seed_slinger, druids, oakwalkers, old_oak)
