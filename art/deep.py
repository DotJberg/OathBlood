"""The water elves, the second eight: nobles in pearl, heavy tridents, reeds, grey herons, frozen springs, fog and a ship's bell."""
from rivers import *
from rivers import face, cloths, gown, mantle, rest, away, afoot, hook_pole
from highlands import aside, soft_face
from kingdom import two
from flyers import bird_body, feathered_wings, talons, feather, plumage
from mounts import *
from mounts import soar
from beasts import animal
from academy import arc
from lizards import beast_tint
from rig import Bird, Steed, Mounted, Crewed, Body
from kit import store, solid
import bpy, engines

ICE = 0x9fd4ee


def ice(glow=0.9, hex=ICE): return paint(hex, glow=glow, rough=0.06)
def clear_ice(hex=0xb4dcec):
    """Ice with light on its facets, not in it."""
    m = paint(hex, kind="bone", rough=0.16); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); [setattr(b.inputs[k], "default_value", x) for k, x in (("Transmission Weight", 0.15), ("IOR", 1.31), ("Emission Color", rgb(hex)), ("Emission Strength", 0.22), ("Coat Weight", 0.5), ("Coat Roughness", 0.08)) if k in b.inputs]; return m


def trident(length=2.2, metal=None, wide=0.105, wood=None):
    m = metal or silver(); b = length * 0.52; prong = lambda x: tube([(0, 0, b - 0.02), (x * wide, 0, b + 0.05), (x * wide * 1.05, 0, b + 0.22), (x * wide * 0.92, 0, b + 0.40)], [0.016, 0.017, 0.015, 0.002], m, seg=10, n=6)
    return [tube([(0, 0, -length * 0.42), (0, 0, b)], [0.0185, 0.0170], wood or paint(0x5f8078, kind="leather", grain=0.7), seg=12), prong(-1), prong(1), tube([(0, 0, b - 0.05), (0, 0, b + 0.20), (0, 0, b + 0.46)], [0.020, 0.016, 0.002], m, seg=10), [spike((x * wide * 1.0, 0, b + 0.33), (-x * 0.7, 0, -0.7), 0.055, 0.010, m) for x in (-1, 1)], tube([(0, 0, b - 0.10), (0, 0, b - 0.02)], [0.026, 0.024], m, seg=14), ball((0, 0, b - 0.01), 0.030, pearl(0xf6f6f2)), tube([(0, 0, -length * 0.42 - 0.05), (0, 0, -length * 0.42 + 0.03)], [0.006, 0.022], m, seg=10)]


def pearl_bowl(w, mat): return headgear.shell_helm(mat, silver(), False, w) if kit.fine else keep(fin_helm(w, mat), 2)  # the bowl and the guard of the neck, to build on


def fan_helm(w, mat):
    """The helmet of a noble: one great scallop stands over the brow, ribs fanned like a crown."""
    out = pearl_bowl(w, mat); fan = place(R.flat(scallop(0.27, 11, mat)), (0, -8.0, 13.6), (-14, 0, 0), 26.0); rim = tube([(9.1 * math.cos(q), 0.6 + 10.1 * math.sin(q), 3.6) for q in np.linspace(0, 6.283, 50)], [(0.9, 0.4)] * 50, silver(), seg=8, n=1, side=(0, 0, 1))
    return out + [fan, rim, [ball((8.6 * math.sin(q), 0.4 - 10.1 * math.cos(q), 3.7), 0.55, pearl(0xf6f4f0)) for q in np.linspace(-1.2, 1.2, 9)]]


def gill_helm(w, mat):
    """A low helmet with a fan of fin over each ear, in the side's colour."""
    out = pearl_bowl(w, mat) + [tube([(9.0 * math.cos(q), 0.6 + 10.0 * math.sin(q), 3.2) for q in np.linspace(0, 6.283, 50)], [(0.6, 0.3)] * 50, silver(), seg=8, n=1, side=(0, 0, 1)), tube([(0, -10.2, 3.2), (0, -10.4, 0.6), (0, -11.2, -2.0)], [(1.0, 0.5), (0.8, 0.5), (0.5, 0.4)], mat, seg=10)]
    for x in (-1, 1): root = V((x * 8.8, 0.5, 3.6)); tips = [root + V((x * (3.6 + 1.2 * math.sin(a)), 9.5 * math.cos(a) * 0.8 + 3.0, 9.5 * math.sin(a))) for a in np.linspace(-0.5, 1.9, 7)]; o = mesh([root] + [p.lerp(q, k) for p, q in zip(tips, tips[1:] + tips[-1:]) for k in (0.0, 0.5)][:-1], [(0, i, i + 1) for i in range(1, 13)], paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.35; out += [o, [tube([root, p], [0.38, 0.12], silver(), seg=6, n=1) for p in tips]]
    return out


def plume_helm(w, mat):
    """The light helmet of the heron riders: two long black feathers down the back."""
    return pearl_bowl(w, mat) + [tube([(9.0 * math.cos(q), 0.6 + 10.0 * math.sin(q), 3.2) for q in np.linspace(0, 6.283, 50)], [(0.8, 0.35)] * 50, paint(TEAM), seg=8, n=1, side=(0, 0, 1)), [tube([(x * 1.0, 7.0, 11.0), (x * 2.2, 15.0, 13.5), (x * 3.2, 24.0, 9.0), (x * 3.6, 31.0, 1.0)], [(0.5, 0.25), (1.1, 0.25), (0.9, 0.2), (0.1, 0.05)], paint(0x23282e), seg=8, side=(1, 0, 0)) for x in (-1, 1)]]


def heron_helm(w, mat):
    """The helmet of the heron riders is a heron: a bill over the brow, a black stripe through the eye, two long plumes from the nape."""
    dark, beak = paint(0x1c222a, rough=0.5), paint(0xb8862c, metal=True, rough=0.45); shell = pearl_bowl(w, mat); arch = lambda q, r=1.0: (0, 0.6 - 10.6 * r * math.cos(q), 3.6 + 10.2 * r * math.sin(q))
    bill = [tube([(0, -7.5, 6.6), (0, -12.0, 6.0), (0, -17.0, 4.4), (0, -21.5, 2.2)], [(4.6, 2.0), (3.2, 1.5), (1.6, 0.9), (0.15, 0.15)], beak, seg=20, side=(1, 0, 0)), tube([(0, -9.5, 8.0), (0, -14.0, 6.7), (0, -19.5, 3.9)], [(0.55, 0.5), (0.5, 0.45), (0.12, 0.12)], dark, seg=8, side=(1, 0, 0))]
    ridge = tube([arch(q, 1.03) for q in np.linspace(0.75, 2.75, 12)], [(0.55, 0.9 + 0.5 * math.sin(3.14 * i / 11)) for i in range(12)], silver(), seg=10, side=(1, 0, 0)); rim = tube([(9.1 * math.cos(q), 0.6 + 10.1 * math.sin(q), 3.2) for q in np.linspace(0, 6.283, 50)], [(0.9, 0.45)] * 50, paint(TEAM), seg=8, n=1, side=(0, 0, 1))
    sides = [[tube([(x * 3.4, -9.6, 6.6), (x * 7.6, -5.6, 7.6), (x * 9.0, 0.5, 8.0), (x * 7.4, 7.0, 8.4), (x * 3.6, 10.6, 8.6)], [(0.10, 0.25), (0.35, 1.0), (0.35, 1.3), (0.35, 1.1), (0.3, 0.5)], dark, seg=10, side=(x, -0.4, 0)), ball((x * 6.6, -7.2, 7.5), 0.85, paint(0xe8c030, kind="wet")), ball((x * 7.0, -7.7, 7.6), 0.42, paint(0x050403, kind="wet")),
              tube([(x * 8.7, -1.5, 3.4), (x * 8.3, -4.0, -1.0), (x * 6.9, -6.4, -5.6), (x * 5.6, -7.6, -8.0)], [(0.4, 2.6), (0.4, 2.3), (0.35, 1.5), (0.2, 0.3)], mat, seg=14, side=(x, -0.5, 0)),
              tube([(x * 2.4, 10.0, 9.0), (x * 3.4, 17.0, 11.5), (x * 5.0, 26.0, 9.0), (x * 6.0, 35.0, 1.0), (x * 6.4, 40.0, -7.0)], [(0.5, 0.3), (1.2, 0.3), (1.3, 0.25), (0.9, 0.2), (0.1, 0.05)], dark, seg=8, side=(1, 0, 0))] for x in (-1, 1)]
    return shell + [bill, ridge, rim, sides]


def pearled(v, k, hem=0.64, plate=None, size=1.0, seed=3, rig=None, joints=None, helm_=fin_helm, long=0.26, cloth_=None):
    """Silk under a full harness of mother-of-pearl: the start of the nobles and the guards."""
    w = "abcd".index(v); f = person(ELF, (1.00, hem - 0.02), rig=rig); g = f.rig; p = plate or pearl(0xe6e2e8); f.w = w; slim(f, w); silk(f, w, hem, 1.02, seed + w, cloth_); f.skin(["spine", "chest"], shell_plate(p)); sleeves(f, paint(SILK[w]), 0.96, glove=leather(0x54626a)); shoulders(f, p, 1.16 * size, 3, silver())
    for s in "LR": f.on(f"fore{s}", bracer(g, s, p, (0.067, 0.052), (0.32, 0.94), silver())); a, b = joint(f, f"thigh{s}"), joint(f, f"shin{s}"); f.on(f"thigh{s}", tube([a.lerp(b, 0.30), a.lerp(b, 0.62), a.lerp(b, 0.84)], [0.102, 0.090, 0.078], p, seg=26, round_ends=False)); f.on(f"shin{s}", knee_plate(g, s, p), tube([b.lerp(joint(f, f"foot{s}"), 0.16), b.lerp(joint(f, f"foot{s}"), 0.45), b.lerp(joint(f, f"foot{s}"), 0.90)], [0.070, 0.066, 0.050], p, seg=24, round_ends=False))
    h = face(f, k, long); helm_ and f.on("head", h.add(helm_(w, p))); f.head_ = h; return f


def pearl_knights(v):
    """Three nobles in mother-of-pearl plate. It is stronger than it looks, and it looks strong."""
    w = "abcd".index(v); f = pearled(v, (0, 2, 1, 3)[w], plate=pearl((0xded2d2, 0xd2d6d8, 0xe0d6c8, 0xccd4ce)[w]), size=1.08, helm_=fan_helm, cloth_=paint(TEAM)); g = f.rig; cloths(f, w, 0.11, 0.50); cape(f, paint(TEAM), 0.30, 0.27, 2 + w); f.skin(["chest"], [ball((0.185 * math.sin(q), 0.015 - 0.150 * math.cos(q), 1.405 - 0.055 * math.cos(q)), 0.016 if i % 3 else 0.022, pearl(0xfaf8f2)) for i, q in enumerate(np.linspace(-1.7, 1.7, 21))])
    f.on("handR", held(g, "R", sword(0.90, 0.036, 0.11, metal=silver(), trim=pearl(0xf2eef2), wrap=paint(0x2f5a66, kind="leather")), 1.2, 1.0, 90)); f.trail = blade_line(g, "R", 0.40, 0.95, 1.2); f.on("shield", place(scallop(0.36, 13, pearl(0xdcd0d0)), joint(f, "shield") + V((0, -0.14, 0.02))))
    guard = dict(STAND, handR=(-0.40, -0.24, 1.14), haftR=(-0.55, 0.42, 0.9), handL=(0.20, -0.35, 1.12), shield=(0.10, -1, 0.05)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.slash(guard, 1.05), 0.24, 0.11, 5.0)


def trident_guard(v):
    """Palace guards with heavy tridents, trained to move a crowd without killing it."""
    w = "abcd".index(v); f = pearled(v, (1, 3, 0, 2)[w], 0.70, pearl(0x6f9492, 0.50, 0.0), seed=6, long=0.22, helm_=gill_helm); g = f.rig; cloths(f, w, 0.12, 0.52); f.skin(["spine", "chest"], sash([(0.17, 0.14, 1.38), (0.195, 0.0, 1.44), (0.13, -0.175, 1.35), (0.0, -0.205, 1.21), (-0.13, -0.175, 1.08), (-0.185, -0.02, 1.01)], 0.060, paint(TEAM), w)); f.on("handR", held(g, "R", R.flat(trident(2.25)), 1.15, slide=-0.55 if kit.fine else 0.0)); f.trail = blade_line(g, "R", 1.15, 1.62, 1.15); f.thrusts = True
    guard = two(dict(STAND, handR=(-0.32, -0.20, 1.14), haftR=(-0.12, 0.12, 1), elbowR=(-1, 0.6, 0), elbowL=(1, 0.2, -0.6), spine=(5, 0, -8), head=(0, 0, 12)), 0.36); return wild(f, guard, dict(guard, hips=(0, 0, -6), haftR=(0.05, -0.28, 1)), moves.thrust(guard, 1.05), 0.26, 0.12, 6.0)


def reeds(at, n=5, tall=0.4, seed=0, mat=None, spread=0.05):
    rnd = random.Random(seed); m = mat or paint(0x7a8a3a, kind="leather", grain=0.7); c = V(at); return [tube([c + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * spread * 0.4, c + V((rnd.uniform(-1, 1) * spread, rnd.uniform(-0.3, 1) * spread, tall * rnd.uniform(0.7, 1.1)))], [0.0075, 0.0050], m, seg=8) for _ in range(n)]


def reed_archers(v):
    """They breathe through a reed below the surface, and then suddenly they do not."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.66)); g = f.rig; k = (3, 0, 2, 1)[w]; bare(f, FACES[k]["skin"], paint((0x4a5a34, 0x3f4f3a, 0x566238, 0x3a4838)[w])); green = paint((0x8f8250, 0x7c764c, 0x9c8e5a, 0x726a46)[w]); n = len(f.ties); coat(f, green, 0.68, 0.98, 5 + w, fold=1.1); f.skin(["pelvis", "spine"], *belt(1.005, 0.172, 0.138, paint(0xb79c68, kind="leather", grain=0.8))); cloths(f, w, 0.10, 0.52)
    rnd = random.Random(4 + w); weeds = [paint(c, kind="leather", grain=0.5) for c in (0xa3955a, 0xb8a86c, 0x7f8248)]  # dry, so that they stand out from the grass  # rushes tied over the shoulders, hanging like a thatch
    for z0, l0, r0, cnt in ((1.40, 0.34, 1.0, 34), (1.18, 0.30, 1.06, 30)):
        for i in range(cnt): q = 6.283 * i / cnt + rnd.uniform(-0.08, 0.08); u = V((math.sin(q), -math.cos(q), 0)); a = V((u.x * 0.200 * r0, 0.012 + u.y * 0.142 * r0, z0)); l = l0 * rnd.uniform(0.7, 1.15); f.skin(["chest", "spine", "pelvis"], tube([a, a + u * 0.045 - V((0, 0, l * 0.5)), a + u * (0.055 + rnd.uniform(-0.01, 0.04)) - V((0, 0, l))], [(0.004, 0.012), (0.004, 0.014), (0.002, 0.003)], weeds[i % 3], seg=6, n=3, side=(u.x, u.y, 0)))
    scarf(f, paint(TEAM), (0.106, 0.096), 1.452, w, 0.75, 0.18); sleeves(f, paint(FACES[k]["skin"], kind="skin"), 0.82, skin=FACES[k]["skin"], bare_=True, grip=(0.5, 1.25), curl=(HOOKED, None)); [f.on(f"fore{s}", wraps(g, f"fore{s}", (0.054, 0.044), (0.30, 0.92), leather(0x4a5a4a), 6, 0.014)) for s in "LR"]; h = face(f, k, 0.24, True); nh = len(h.parts)
    h.add([tube([(7.9 * math.cos(q), 0.6 + 9.6 * math.sin(q), 5.4 - 0.5 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(0.9, 0.35)] * 40, paint(TEAM), seg=8, n=1, side=(0, 0, 1)), [tube([(x, 6 - abs(x) * 0.4, 7), (x * 1.5, 8.5, 13), (x * 2.0, 10, 18 + 2 * math.sin(x))], [(0.3, 0.8), (0.3, 0.9), (0.1, 0.1)], weeds[int(abs(x)) % 3], seg=6, side=(1, 0, 0)) for x in (-5, -3, -1, 1, 3, 5)]]); f.on("head", h.parts[nh:]); quiver(f, paint(0x5a6a3a, kind="leather", grain=0.8), 0xd8e0c0, 7); bow(f, 0.66, paint(0x6a7a3a, kind="leather", grain=0.7), 0xd8e0c0, curve=0.15, recurve=0.16)
    guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.07), spine=(8, 0, 0), head=(-6, 0, 24), handL=(0.39, -0.32, 1.09), haftL=(0.24, -0.05, 1), handR=(0.10, -0.32, 1.02), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -8), **TRAIL), moves.shoot(guard), 0.32, 0.17, 13.0)


HERON = dict(trunk=(0, 0.10, 1.20), saddle=(0, -0.02, 1.40), neck=(0, -0.26, 1.30), neck2=(0, -0.40, 1.60), poll=(0, -0.42, 1.92), nose=(0, -1.00, 1.86), jaw=(0, -0.52, 1.87), tail=(0, 0.52, 1.16), tail2=(0, 0.84, 1.08), shoulder=(0.17, -0.12, 1.32), elbow=(0.62, -0.06, 1.34), wrist=(1.14, -0.32, 1.36), tip=(2.10, 0.04, 1.34), hip=(0.10, 0.24, 1.08), knee=(0.12, 0.34, 0.86), ankle=(0.12, 0.62, 0.60), toe=(0.12, 0.72, 0.50))


def heron_head(P):
    M = mirror(P); d = egg(M, (0, -5, 1), (5.2, 9.5, 5.6)); d = melt(d, limb(M, [(0, 2, 0), (0, 5, -9)], (5.2, 6.0)), 4); return melt(d, limb(M, [(2.2, -11.5, 3.4), (4.4, -7.5, 4.0), (4.6, -2, 3.8)], (1.0, 1.2, 0.8)), 1.2)


def heron(f, w):
    J = steed(f).J; hexes, pale = (((0x5a6a7c, 0x7a8a9a, 0x98a6b2, 0x2c3440), 0xe4e6e4), ((0x4a5664, 0x6a7886, 0x8896a2, 0x222a34), 0xd8dcdc), ((0x6c7884, 0x8e9aa4, 0xaab4ba, 0x3a4450), 0xeeeeea), ((0x54606a, 0x747f88, 0x929ca4, 0x2a323a), 0xdcdedc))[w]; bird_body(f, {**J, "neck2": J["neck"], "poll": J["neck"]}, hexes, 0.92, 0.40, pale, 0.62, 0.70, ((-30, -62, 56), (30, 74, 200))); feathered_wings(f, hexes, 1.02, band=paint(TEAM), tips=0x1c222c, deep=1.4, whole=True); P0 = V(J["poll"]); s = 0.0128; at = lambda x, y, z: P0 + V((x, y, z)) * s
    a, b, c = V(J["neck"]), V(J["neck2"]), V(J["poll"]); rnd = random.Random(3); mat = paint(0xffffff, kind="feather", tint=True); N_ = []; f.skin(["crest0", "crest1", "trunk"], tube([a + V((0, 0.08, -0.04)), a, b, c + V((0, 0.02, -0.03))], [0.110, 0.088, 0.066, 0.054], paint(pale), seg=20, n=8))
    for _ in range(420 if kit.fine else 130): u = V((rnd.gauss(0, 0.8), -abs(rnd.gauss(0.7, 0.5)), rnd.gauss(0, 0.7))).normalized(); p = V(J["trunk"]) + V((u.x * 0.172, -0.22 + u.y * 0.258, u.z * 0.182)); N_.append((feather(tuple(p), (0.15 * u.x, 0.25 * (u.z < 0), -1), tuple(u), 0.115, 0.012 if kit.fine else 0.018, None, 0.06), pale if rnd.random() < 0.4 else hexes[1 + (_ % 2)]))
      # the neck: a white S with a dark stripe; the breast below it hangs in fine plumes
    for i in range(900 if kit.fine else 260): t = rnd.random(); q = rnd.uniform(0, 6.283); p = (a.lerp(b, t * 2) if t < 0.5 else b.lerp(c, t * 2 - 1)); rr = 0.088 - 0.030 * t; u = V((math.cos(q), math.sin(q), 0)); front = u.y < -0.55 and abs(u.x) < 0.5; N_.append((feather(tuple(p + u * rr), (0.1 * u.x, 0.35, -1), tuple(u), 0.100, 0.0095 if kit.fine else 0.015, None, 0.05), (hexes[3] if abs(u.x) > 0.25 else pale) if front else hexes[1 + i % 2] if rnd.random() > 0.25 + 1.1 * t or u.y > 0.35 else pale))
    f.skin(["crest0", "crest1", "trunk"], plumage(N_, mat, tips=pale)); f.skin(["crest0", "trunk"], plumage([(feather(tuple(a + V((0.03 * i, -0.12, 0.02))), (0.05 * i, -0.12, -1), (0, -1, 0.2), 0.24 - 0.055 * abs(i) + 0.03 * math.sin(9 * i), 0.009, None, 0.10, 1.0), pale) for i in np.linspace(-2.5, 2.5, 27)], mat, tips=0xffffff))
    flesh(f, heron_head, "heronhead", ((-9, -18, -16), (9, 13, 10)), paint(pale), "muzzle", P0, s, h=0.5); bill = paint(0xd0962c, kind="bone", rough=0.3); f.on("muzzle", tube([at(0, -10, 1.4), at(0, -26, 0.6), at(0, -52, -1.2)], [(3.0 * s, 2.3 * s), (2.0 * s, 1.5 * s), 0.12 * s], bill, seg=16, side=(1, 0, 0)), tube([at(0, -10, 3.1), at(0, -26, 1.7), at(0, -50, -0.9)], [(1.5 * s, 0.7 * s), (1.0 * s, 0.5 * s), 0.10 * s], paint(0x4a4a3a, kind="bone", rough=0.5), seg=10, side=(1, 0, 0))); f.on("mouth", tube([at(0, -9, -0.9), at(0, -26, -1.3), at(0, -50, -1.9)], [(2.6 * s, 1.5 * s), (1.6 * s, 0.9 * s), 0.10 * s], bill, seg=14, side=(1, 0, 0))); f.on("muzzle", [ball(at(x * 4.6, -8.6, 2.6), 1.35 * s, paint(0xe8c030, kind="wet")) for x in (-1, 1)], [ball(at(x * 5.5, -9.2, 2.7), 0.70 * s, paint(0x050403, kind="wet")) for x in (-1, 1)])
    f.on("muzzle", plumage([(feather(tuple(at(x * 3.6, -4 + 1.5 * i, 4.6)), (x * 0.10, 1, 0.10 - 0.12 * i), (0, 0.2, 1), 0.20 + 0.10 * i, 0.013, None, 0.12), hexes[3]) for x in (-1, 1) for i in range(4)], mat, tips=0x10141a)); leg = paint(0x7a7a4a, kind="bone", rough=0.4); B = f.rig.bones
    for q in "LR": k, n, t = V(B[f"shank{q}"][1]), V(B[f"talon{q}"][1]), V(B[f"talon{q}"][2]); f.on(f"shank{q}", tube([k, n], [0.026, 0.018], leg, seg=12), ball(n, 0.026, leg)); f.on(f"talon{q}", tube([n, t], [0.018, 0.016], leg, seg=12), [tube([t, t + (t - n).normalized() * 0.16 + V((x * 0.07, 0.0, 0.0))], [0.013, 0.004], leg, seg=8) for x in (-1, 0, 1)])


def strap(f, a, A_, b, B_, r=(0.003, 0.010)):
    """A strap between two bones that move apart: one end keeps to `A_`, the other to `B_`."""
    a, b = V(a), V(b); o = tube([a, b], [r] * 2, leather(0x3a2a1e), seg=6, n=1, side=(0, 0, 1) if A_ == "muzzle" else (0, 1, 0)); f.by(lambda P: (lambda t: {A_: 1 - t, B_: t})(np.round(np.clip((P - np.array(a)) @ np.array(b - a) / (b - a).length_squared, 0, 1))), o)


def harness(f):
    """Stirrups on their straps, and reins to the left hand."""
    c = V(HERON["saddle"]); hand_ = V(f.rig.bones["handL"][1]) + V(f.rig.haft["L"][1]) * 0.09; P0 = V(HERON["poll"])
    for s, x in (("L", 1), ("R", -1)):
        q = joint(f, f"foot{s}") + V((0, -0.075, 0)); f.on(f"foot{s}", tube([q + V((0.062 * math.cos(t), 0, 0.005 + 0.078 * math.sin(t))) for t in np.linspace(0, 6.283, 22)], [(0.007, 0.012)] * 22, iron(), seg=8, n=1, side=(0, 1, 0))); strap(f, q + V((0, 0, 0.083)), f"foot{s}", c + V((x * 0.20, -0.04, -0.12)), "trunk"); strap(f, P0 + V((x * 0.034, -0.135, 0.0)), "muzzle", hand_, "handL", (0.0025, 0.007))


def heron_riders(v):
    """Slender lancers on grey herons as tall as horses."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.74), rig=Mounted(ELF, Bird(HERON))); f.size = 0.78; g = f.rig; k = (2, 3, 0, 1)[w]; heron(f, w); c = V(HERON["saddle"]); f.on("trunk", draped([(c.z + 0.005, 0.03, 0.20, c.y + 0.06, 0), (c.z - 0.015, 0.12, 0.28, c.y + 0.08, 0.1), (c.z - 0.12, 0.190, 0.33, c.y + 0.10, 0.3), (c.z - 0.30, 0.215, 0.35, c.y + 0.10, 0.7)], paint(TEAM), 90, 3, 0.03, 8), tube([(0.190 * math.sin(q), -0.16, 1.21 + 0.185 * math.cos(q)) for q in np.linspace(0, 6.283, 30)], [(0.022, 0.006)] * 30, leather(0x3a4a4c), seg=8, n=1, side=(0, 1, 0)))
    trousers(f, paint(TEAM), leather(0x4a4038), r=(0.074, 0.065, 0.045), tall=33, size=0.93); harness(f); silk(f, w, 0.76, 0.95, 5 + w, paint(TEAM)); sleeves(f, paint(TEAM), 0.90, to=0.90, glove=leather(0x54626a)); cuffs(f, paint(LINEN), 0.94); shoulders(f, pearl(), 0.92, 2, silver()); h = face(f, k, 0.32); f.on("head", h.add(heron_helm(w, pearl())))
    f.on("handR", held(g, "R", R.flat([spear(2.5, silver(), paint(0xc8d0cc, kind="leather", grain=0.4), blade=0.40, wide=0.034, low=0.34), [tube([(0, 0, 1.30 - 0.05 * i), (0.03, 0.10, 1.25 - 0.07 * i), (-0.02, 0.21, 1.17 - 0.10 * i), (0.03, 0.34 - 0.06 * i, 1.12 - 0.16 * i)], [(0.004, 0.034), (0.004, 0.036), (0.004, 0.026), (0.002, 0.004)], paint(TEAM), seg=8, n=6, side=(1, 0, 0)) for i in range(2)]]), 1.15)); f.trail = blade_line(g, "R", 1.2, 1.75, 1.15); f.thrusts = True
    f.moves, f.guard = soar(dict(handR=(-0.40, -0.14, 1.20), haftR=(-0.10, -1, -0.15), handL=(0.20, -0.42, 1.12), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(6, 0, 0)), "thrust", dict(tilt=(-4, 0, 0), claws=(-6, 0, 0), crane=(26, 0, 0), nod=(-18, 0, 0)), high=0.46, beat=0.95, strike="bite", drop=0.94)
    f.moves["attack"] = moves.amend(f.moves["attack"], {2: dict(tilt=(-17, 0, 0)), 3: dict(tilt=(-13, 0, 0), crane=(-6, 0, 0))}); f.moves["die"] = moves.amend(f.moves["die"], {n: dict(spine=(62, 24, 0), head=(34, 10, 24), haftR=(-0.75, -0.6, -0.15)) for n in (3, 4, 5, 6)}, 6); return f


def crystals(at, r, n=14, seed=0, mat=None, up=0.4):
    """A burst of ice: six-sided needles out of a lump."""
    rnd = random.Random(seed); c = V(at); out = [engines.rock(at, r * 0.72, seed, mat or clear_ice(0x9ccadc))]
    for i in range(n): d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(up, 0.9))).normalized(); l = r * rnd.uniform(0.9, 1.7); t = r * rnd.uniform(0.16, 0.28); out.append(tube([c + d * r * 0.3, c + d * l * 0.75, c + d * l], [t, t * 0.85, 0.001], mat or clear_ice((0xb4dcec, 0xcfe9f2, 0x9fd0e4)[i % 3]), seg=6, n=1, round_ends=False))
    for o in flat(out): o.data.shade_flat()
    return out


def frost_engine(v):
    """A frozen spring in a cage of silver wheels, thrown one piece at a time."""
    w = "abcd".index(v); J = dict(pivot=(0, 0.10, 0.84), post=(0, 0.3, 0.4), load=(0, 0.14, 1.52)); C = {n: (x * 0.46, y, 0.34) for n, x, y in (("wheelFL", 1, -0.38), ("wheelFR", -1, -0.38), ("wheelBL", 1, 0.46), ("wheelBR", -1, 0.46))}; f = person(ELF, (1.00, 0.56), rig=Crewed(ELF, J, C)); f.size = 0.90; g = f.rig; m, sh = silver(), pearl(); wood = paint(0x6a7f7c, kind="leather", grain=0.8); team = paint(TEAM)
    f.on("frame", box((0.50, 1.06, 0.08), (0, 0.04, 0.42), wood, 0.02), [tube([(-0.48, y, 0.34), (0.48, y, 0.34)], [0.024] * 2, m, seg=10, n=1) for y in (-0.38, 0.46)], [balk((x * 0.27, -0.50, 0.44), (x * 0.27, 0.58, 0.44), 0.024, 0.036, sh) for x in (-1, 1)], [tube([(x * 0.25, 0.10, 0.44), (x * 0.22, 0.10, 0.86)], [0.034, 0.028], m, seg=12) for x in (-1, 1)], crystals((0, -0.24, 0.62), 0.165, 16, 3 + w), crystals((0.02, 0.40, 0.56), 0.105, 9, 8 + w))
    c = V((0, -0.24, 0.66)); f.on("frame", [tube([c + V((math.cos(q) * 0.27 * math.cos(a), math.cos(q) * 0.27 * math.sin(a), math.sin(q) * 0.27)) for q in np.linspace(0, 6.283, 34)], [0.011] * 34, m, seg=8, n=1) for a in (0.4, 1.45, 2.5)], tube([c + V((math.cos(q) * 0.272, math.sin(q) * 0.272, 0)) for q in np.linspace(0, 6.283, 34)], [(0.030, 0.010)] * 34, team, seg=8, n=1, side=(0, 0, 1)), [spike((x * 0.24, y, 0.39), (0, 0, -1), 0.10 + 0.05 * math.sin(9 * y), 0.012, ice(0.8)) for x in (-1, 1) for y in np.linspace(-0.45, 0.52, 9)])
    f.on("beam", tube([(0, 0.10, 0.62), (0, 0.10, 0.84), (0, 0.12, 1.42)], [0.040, 0.044, 0.026], sh, seg=16), tube([(-0.23, 0.10, 0.84), (0.23, 0.10, 0.84)], [0.030] * 2, m, seg=12), [tube([(math.cos(q) * 0.02, 0.12, 1.36), (math.cos(q) * 0.10, 0.12 + math.sin(q) * 0.10, 1.46), (math.cos(q) * 0.11, 0.13 + math.sin(q) * 0.11, 1.60)], [0.014, 0.011, 0.003], m, seg=8) for q in np.linspace(0, 6.283, 6)[:-1]], engines.rock((0, 0.09, 0.52), 0.11, 4, paint(0x7a8a8c, kind="stone"))); f.on("load", crystals((0, 0.14, 1.54), 0.095, 12, 2, up=0.6))
    f.on("post", tube([(0.24, 0.50, 0.44), (0.24, 0.54, 1.44)], [0.013, 0.010], m, seg=8), mesh([V((0.24 - 0.40 * u, 0.54 + 0.05 * math.sin(6 * u) + 0.10 * u, 1.42 - 0.30 * t * (1 - 0.6 * u) - 0.06 * u)) for u in np.linspace(0, 1, 13) for t in np.linspace(0, 1, 7)], [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(12) for j in range(6)], team)); [f.on(n, wheel(0.34, 0.040, 12, q), tube([V(q) + V((0, math.cos(a) * 0.345, math.sin(a) * 0.345)) for a in np.linspace(0, 6.283, 34)], [(0.020, 0.012)] * 34, m, seg=8, n=1, side=(1, 0, 0))) for n, q in C.items()]
    engines.enlarge(f, 1.15); k = (1, 0, 3, 2)[w]; slim(f, w); silk(f, w, 0.58, 0.97, 4 + w, paint((0x9fb4ba, 0x8aa4ac, 0xb0c2c4, 0x7c969e)[w])); cloths(f, w); sleeves(f, paint(TEAM), 0.92, to=0.90, glove=leather(0x8a8478), curl=(EASY, None if kit.fine else EASY)); hook_pole(f); cuffs(f, paint(LINEN), 0.96); f.skin(["chest"], ruff([(0.150 * math.sin(q), 0.02 - 0.125 * math.cos(q), 1.425 - 0.045 * math.cos(q)) for q in np.linspace(0, 6.283, 20)], [0.045] * 20, (0xe8ecec, 0xb8c4c8), 14000, 0.09, lambda p: np.stack([p[:, 0] * 2.6, (p[:, 1] - 0.02) * 2.6, 0 * p[:, 0] - 0.7], 1), 4, lift=0.45)); h = face(f, k, 0.32, True); f.on("head", h.add(circlet(silver())))
    x = 0.94 if w % 2 == 0 else -0.94; guard = dict(STAND, handR=(-0.32, -0.26, 1.06), haftR=(-0.2, -1, 0.1), handL=(0.32, -0.26, 1.06), haftL=(0.2, -1, 0.1), spine=(3, 0, 0)); return afoot(engines.heave(serve(f, guard, (x, 0.44, -34 if x > 0 else 34), (0, 1.30, 0), -72.0, 30.0, 0.13, strain=14.0)), w)


def veil(h, mat):
    """Gauze from a circlet over the lower face and down the neck."""
    n, k = 11, 41; rows = [[(math.sin(q) * (7.9 - 1.6 * t + 0.35 * t * math.sin(9 * q)), 0.2 - math.cos(q) * (11.1 + 0.7 * math.sin(3.1 * t) - 1.7 * t * t) - 0.45 * t * math.sin(11 * q + 1), -1.0 - 0.9 * abs(math.sin(q)) - (8.5 + 6.5 * math.cos(q) ** 2) * t) for q in np.linspace(-1.75, 1.75, k)] for t in np.linspace(0, 1, n)]; o = mesh([V(p) for r in rows for p in r], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.18; return o


def mist_weavers(v):
    """Veiled priests with a bowl of lake water. The fog comes when they stir it."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.37)); g = f.rig; k = (2, 1, 0, 3)[w]; slim(f, w, 24, top=0.072); pale = paint((0x93a8ae, 0x7d969e, 0xa4b4b4, 0x6f8890)[w], rough=0.7); gown(f, pale, 0.38, 1.0, 8 + w, 1.4, paint(TEAM)); f.skin(["pelvis", "spine"], *belt(1.005, 0.176, 0.142, silver())); cloths(f, w, 0.11, 0.38); sleeves(f, pale, 1.04, skin=FACES[k]["skin"], to=0.94, grip=(0.6, 1.1), curl=(EASY, None)); cuffs(f, paint(0xd9e4e4), 1.08); [f.on(f"hand{s}", ball(joint(f, f"hand{s}"), 0.040, paint(FACES[k]["skin"], kind="skin"))) for s in "LR"]; h = face(f, k, 0, **UNDER); cloth_hood(f, h, pale, deep=0.3, stiff=1.0, cape=3, seed=w); mantle(f, paint(TEAM), 1.21, paint(0xd9e4e4), 4 + w); w and f.on("head", h.add(veil(h, paint(TEAM))))  # the first has let hers down
    c = joint(f, "handL"); d = (c - joint(f, "foreL")).normalized(); q0 = c + d * 0.10; g.hang("bowl", "handL", tuple(q0), tuple(q0 - V((0, 0, 0.14))), 160, 14, 1.0); b = q0 + V((d.x, d.y, 0)).normalized() * 0.120 + V((0, 0, -0.022)); water = paint(0x9fd8e8, glow=0.8, rough=0.05); f.on("bowl", lathe([(0.0, -0.060), (0.055, -0.058), (0.105, -0.020), (0.128, 0.030), (0.120, 0.032), (0.0, 0.018)], pearl(0xe8e2ea), 40, tuple(b), raw=True), ball(b + V((0, 0, 0.020)), (0.112, 0.112, 0.006), water), tube([b + V((math.cos(q) * 0.125, math.sin(q) * 0.125, 0.031)) for q in np.linspace(0, 6.283, 34)], [0.006] * 34, silver(), seg=8, n=1))
    haze = burning(0xe0f0f4, 0.95); wisp = lambda c, l, up, r, q: tube([c + V((math.cos(q + 3.2 * t) * (0.02 + 0.55 * l * t), math.sin(q + 3.2 * t) * (0.02 + 0.40 * l * t), up * l * t)) for t in np.linspace(0, 1, 9)], [r * (0.35 + 1.3 * math.sin(3.0 * t + 0.10)) for t in np.linspace(0, 1, 9)], haze, seg=14, n=3)  # fog: thin at its edges, so the wisps run into each other
    mist = lambda c, r, n, up, l, seed, thick=0.026: [wisp(c + V((r * math.cos(q), r * math.sin(q) * 0.8, 0)), l * (0.7 + 0.3 * math.sin(seed + 5 * q)), up, thick, q) for q in np.linspace(0, 6.283, n + 1)[:-1]]; spark(f, 0xd0f0f8, 1.0, grip=0.6); o = joint(f, "handR") + V(g.haft["R"][1]) * 0.10; f.on("arrow", mist(o, 0.05, 6, 0.3, 0.30, 5), mist(o + V((0, -0.05, 0)), 0.10, 5, -0.3, 0.26, 6))
    guard = dict(STAND, handR=(-0.10, -0.40, 1.24), haftR=(-0.2, -0.6, -0.6), handL=(0.18, -0.42, 1.08), haftL=(0.3, -0.9, 0.35), elbowR=(-1, 0.2, 0.1), elbowL=(1, 0.3, -0.5), draw=(0, 0, 0)); f = wild(f, guard, dict(guard, hips=(0, 0, -5)), moves.cast(guard), 0.20, 0.08, 4.0); still = f.moves["idle"]; f.moves["idle"] = lambda t: moves.shift(still(t), handR=(0.05 * math.cos(6.283 * t), 0.05 * math.sin(6.283 * t), 0)); return f


def bell(r=0.120, h=0.215):
    m = paint(0xa8803c, metal=True, rough=0.32); return [lathe([(0.0, 0.0), (r * 0.30, -0.005), (r * 0.52, -h * 0.12), (r * 0.60, -h * 0.40), (r * 0.70, -h * 0.72), (r * 0.94, -h * 0.94), (r * 1.0, -h), (r * 0.90, -h * 0.98), (r * 0.60, -h * 0.70), (r * 0.48, -h * 0.20), (0.0, -h * 0.10)], m, 48, raw=True), [tube([(r * k * math.cos(q), r * k * math.sin(q), z) for q in np.linspace(0, 6.283, 40)], [0.006] * 40, m, seg=6, n=1) for z, k in ((-h * 0.22, 0.575), (-h * 0.80, 0.80))], tube([(0, 0, -h * 0.2), (0.01, 0, -h * 0.98)], [0.008, 0.010], iron(), seg=8), ball((0.01, 0, -h * 1.02), 0.030, iron()), rope([(0.01, 0, -h * 1.05), (0.02, 0, -h * 1.45), (0.0, 0, -h * 1.7)], 0.008), tube([(0.030 * math.cos(q), 0, 0.020 + 0.030 * math.sin(q)) for q in np.linspace(0, 6.283, 16)], [0.008] * 16, m, seg=8, n=1)]


def storm_caller(v):
    """Two old sailors with a ship's bell. They ring it, and the sky answers."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.44)); g = f.rig; k = (2, 3, 0, 1)[w]; slim(f, w, 21, top=0.072); oil = paint((0x8a7a3a, 0x3f5560, 0x7a6a34, 0x4a5a5a)[w], kind="leather", rough=0.55); gown(f, paint(TEAM, kind="leather", rough=0.58), 0.44, 1.06, 7 + w, 1.0, oil); f.skin(["pelvis", "spine"], *belt(1.005, 0.190, 0.156, paint(0xb79c68, kind="leather", grain=0.8))); sleeves(f, oil, 1.12, skin=FACES[k]["skin"], to=0.92, grip=(1.25, 1.2)); scarf(f, paint(TEAM), (0.120, 0.106), 1.452, w)
    old = dict(age=0.9, frown=0.35, cheek=1.05); h = Head(soft_face({**FACES[k], **old, "scalp": 0xd0d4d0}), head_at(f)); h.brows(0xd0d4d0, 1.3); h.lashes(); w % 2 == 0 and h.beard(0xd4d8d4, 7.0, 1.0, 1.8, count=40000, curl=0.12); f.on("head", h.parts); tresses(f, h, 0xd0d4d0, 0.24, w, 0.9); f.on("head", h.add(lathe([(0.1, 13.8), (5.0, 13.0), (8.2, 10.4), (9.4, 7.0), (9.9, 5.8), (15.0, 3.2), (15.4, 2.6), (9.6, 4.9)], oil, 60, (0, 1.0, 0), wobble=lambda q, k: 1.10 + 0.16 * max(0, math.sin(q)))), h.add(tube([(9.9 * math.cos(q), 1.0 + 11.0 * math.sin(q), 6.6) for q in np.linspace(0, 6.283, 50)], [(0.8, 0.4)] * 50, paint(TEAM), seg=8, n=1, side=(0, 0, 1))))
    pole = [tube([(0, 0, -0.78), (0, 0, 0.80)], [0.020, 0.018], paint(0x7a6a50, kind="leather", grain=0.9), seg=12), tube([(0, 0, 0.72), (0, -0.14, 0.84), (0, -0.32, 0.84)], [0.018, 0.017, 0.013], paint(0x7a6a50, kind="leather", grain=0.9), seg=10), coil((0, 0, 0.60), (0, 0, 0.72), 0.024, 6, 0.007)]; f.on("handL", held(g, "L", R.flat(pole), 1.2))
    tip = held(g, "L", ball((0, -0.32, 0.81), 0.012, iron()), 1.2); tip = tip[0] if isinstance(tip, (list, tuple)) else tip; f.on("handL", tip); p = np.array([q.co[:] for q in tip.data.vertices]).mean(0); g.hang("bell", "handL", tuple(p), tuple(p - (0, 0, 0.30)), 60, 3.0, 1.0); f.on("bell", place(R.flat(bell()), tuple(p - (0, 0, 0.055))))
    spark(f, 0xc8e4ff, 1.15, grip=1.0); o = joint(f, "handR") + V(g.haft["R"][1]) * 0.10; f.on("arrow", [arc(o, o + V((math.cos(q), -0.35, math.sin(q))) * (0.26 + 0.05 * (i % 3)), i, 0.010, 0.05, hex=0x7fb4ff, glow=2.5) for i, q in enumerate(np.linspace(0.3, 6.58, 8)[:-1])])
    guard = dict(STAND, handR=(-0.30, -0.38, 1.18), haftR=(-0.4, -0.3, 0.8), handL=(0.46, -0.24, 1.10), haftL=(0.30, 0.02, 1), spine=(6, 0, 0), draw=(0, 0, 0)); f = wild(f, guard, dict(guard, hips=(0, 0, -5)), moves.cast(guard), 0.22, 0.10, 5.0); return f


def scaly(o, size, high, seed=0, keep=None):
    """Real scales on a hide: every one a little dome with its own shade. `keep(points)`: 1 where the hide stays smooth."""
    if kit.fine and len(o.data.vertices) < 60000: o.modifiers.new("s", "SUBSURF").render_levels = 1; o.modifiers["s"].levels = 1; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    me = o.data; n = len(me.vertices); P, N, C = np.empty(n * 3), np.empty(n * 3), np.empty(n * 4); me.vertices.foreach_get("co", P); me.vertices.foreach_get("normal", N); me.attributes["tint"].data.foreach_get("color", C); P, N, C = P.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 4)[:, :3]
    G = np.floor(P / size).astype(int) + 500; code = lambda g: (g[:, 0] * 1000 + g[:, 1]) * 1000 + g[:, 2]; ids, own, many = np.unique(code(G), return_inverse=True, return_counts=True); rnd = np.random.default_rng(seed); mid = np.stack([np.bincount(own, P[:, i]) for i in range(3)], 1) / many[:, None] + rnd.normal(0, size * 0.16, (len(many), 3)); one, two_ = np.full(n, 9.0), np.full(n, 9.0)  # to the nearest scale's middle, and to the next
    for i in np.ndindex(3, 3, 3): c = code(G + np.array(i) - 1); j = np.minimum(np.searchsorted(ids, c), len(ids) - 1); d = np.where(ids[j] == c, np.linalg.norm(P - mid[j], axis=1), 9.0); first = d < one; two_ = np.where(first, one, np.minimum(two_, d)); own = np.where(first, j, own); one = np.minimum(one, d)
    dome_ = np.clip((two_ - one) / (size * 0.42), 0, 1) ** 0.7; k = 1 - keep(P) if keep else np.ones(n)
    store(me, "tint", C * (1 - k + k * (0.42 + 0.66 * dome_) * rnd.uniform(0.80, 1.18, len(mid))[own])[:, None]); me.vertices.foreach_set("co", (P + N * (high * k * (dome_ - 0.5))[:, None]).ravel()); me.update(); return o


def webbing(f, roots, tips, bones, ray, hexes=None, thick=0.010, bend=0.10, notch=0.24, sag=0.10):
    """A fin of thin skin: it hangs slack between bent rays, and its edge is drawn in between them. `hexes`: colour at the root and at the edge; None is the side's own."""
    R_, T_ = np.array([tuple(p) for p in roots]), np.array([tuple(p) for p in tips]); n = len(R_); a, b = 8 if kit.fine else 4, 12 if kit.fine else 6; along = np.gradient(R_, axis=0); D = T_ - R_; back = np.cross(np.cross(D, along), D); back /= np.maximum(np.linalg.norm(back, axis=1, keepdims=True), 1e-6); long = np.linalg.norm(D, axis=1, keepdims=True); at = lambda v: R_ + D * v + back * long * bend * 4 * v * (1 - v)
    U = np.linspace(0, n - 1, (n - 1) * a + 1); i = np.minimum(U.astype(int), n - 2); t = (U - i)[:, None]; dip = np.sin(np.pi * t); out = np.cross(D, along); out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6); P, C = [], []
    for v in np.linspace(0, 1, b): e = v * (1 - notch * dip[:, 0]); X = np.array([at(x) for x in e]); j = np.arange(len(U)); P.append(X[j, i] * (1 - t) + X[j, i + 1] * t + (out[i] * (1 - t) + out[i + 1] * t) * dip * v * sag * long[i]); C.append(np.full(len(U), v) + 0.10 * np.sin(23 * v + 5 * i))
    m = len(U); F = [(r * m + c, r * m + c + 1, (r + 1) * m + c + 1, (r + 1) * m + c) for r in range(b - 1) for c in range(m - 1)]; V_ = np.concatenate(P); k = np.clip(np.concatenate(C), 0, 1)[:, None]
    o = solid(V_, F, paint(0xffffff, kind="skin", rough=0.5, tint=True, grain=0.5), tint=linear(hexes[0]) * (1 - k) + linear(hexes[1]) * k) if hexes else solid(V_, F, paint(TEAM, kind="skin", rough=0.6)); o.modifiers.new("t", "SOLIDIFY").thickness = thick * 0.35
    f.skin(bones, o, [tube([V(at(v)[q]) for v in (0, 0.35, 0.7, 1.04)], [thick, thick * 0.75, thick * 0.45, 0.0015], ray, seg=8, n=3) for q in range(n)])


def girths(f, at, z=0.74):
    """Straps round the barrel over the cloth: laid on the hide where it is, and outside the drape."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); hide = f.pelt.evaluated_get(dg)
    for y in at:
        way = []
        for q in np.linspace(0, 6.283, 49): u = V((math.sin(q), 0, math.cos(q))); hit = hide.ray_cast(V((0, y, z)) + u * 0.9, -u); p = hit[1] + u * 0.008 if hit[0] else V((0, y, z)) + u * 0.25; r = (p - V((0, y, z))).length; over = lambda r: abs(u.x) * r > np.interp(z + u.z * r, (0.60, 0.72, 0.87, 0.985, 1.0, 1.02), (0.284, 0.284, 0.256, 0.158, 0.07, -0.01)) or z + u.z * r < 0.60; way.append(V((0, y, z)) + u * next(q_ for q_ in np.arange(r, r + 0.3, 0.004) if over(q_)))
        f.on("trunk", tube(way, [(0.030, 0.006)] * 49, leather(0x3a2a1e), seg=8, n=1, side=(0, 1, 0)), [place(box((0.012, 0.062, 0.058), (0, 0, 0), silver(), 0.004), tuple(way[i])) for i in (15, 33)])


def deep_(a, b, c, **k): return card(a, b, c, **{"team": CARD, "look": (0.02, 0, 1.53), **k})
pearl_knights.card = deep_(dict(handR=(-0.40, -0.30, 1.08), haftR=(-0.62, -0.12, 1), handL=(0.28, -0.35, 0.92), shield=(0, -1, 0.05)), *[dict(handR=(-0.42, -0.16, 0.96), haftR=(-0.30, -0.6, -0.8))] * 2); trident_guard.card = deep_(dict(handR=(-0.44, -0.28, 1.00), haftR=(-0.24, -0.06, 1)), away, away); reed_archers.card = aside(deep_(moves.DRAWN, rest, dict(rest, handL=(0.38, -0.22, 1.05)))); reed_archers.card["who"][2] = (*reed_archers.card["who"][2][:3], tuple(np.array(reed_archers.card["who"][2][3]) + (0.14, 0, 0)))  # his face beside the bow
mist_weavers.card = deep_(dict(head=(-8, 0, -20), handR=(-0.40, -0.26, 1.12), haftR=(-0.2, 0.1, 1), elbowR=(-1, 0.4, -0.2), handL=(0.22, -0.42, 1.06), draw=(0, 0, 0)), {}, {}); storm_caller.card = deep_(dict(handR=(-0.32, -0.42, 1.20), handL=(0.42, -0.32, 0.96), draw=(0, 1, 0)), *[dict(handR=(-0.24, -0.14, 0.92), handL=(0.50, -0.10, 0.84), haftL=(0.35, 0.02, 1))] * 2, lens=146)
one = lambda lens, look, pose, turn_, at=(0, 0, 0), **k: {**deep_({}, {}, {}, lens=lens), "look": look, "who": [("a", pose, turn_, at)], **k}
heron_riders.card = one(84, (0.0, 0, 1.10), dict(trunk=(0, 0, 0.10), wing=(34, 10, 4), crane=(10, 0, 14), head=(0, 0, -12), spine=(6, 0, -10), handR=(-0.46, -0.10, 1.20), haftR=(-0.50, -0.6, 0.85), handL=(0.20, -0.40, 1.10)), 20, close=0.19); frost_engine.card = one(116, (0.08, 0, 0.98), dict(crew=(0.62, -0.10, -14), draw=(0, 1, 0), load=(1, 0, 0), handR=(-0.36, -0.26, 1.02), haftR=(0, -1, 0.1), elbowR=(-1, 0.4, 0.1), handL=(0.34, -0.26, 1.08), haftL=(0.10, 0.02, 1), beam=(-30, 0, 0), head=(-2, 0, 4)), 28, (-0.24, 0, 0), close=0.185)
UNITS = (pearl_knights, trident_guard, reed_archers, heron_riders, frost_engine, mist_weavers, storm_caller)
