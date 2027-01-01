"""The people of the sea: fish skin, coral, shell and pearl. Bodies from beasts.py with fins, webbed feet and the wide mouth of a grouper."""
from lizards import *
from rivers import robe
from engines import serve, wheel
from beasts import settled
from rig import Crewed
import clay, fishes, kit
from clay import egg, limb, melt, pool, crease, mirror
from heads import linear
from fishes import mottle, fin, face_of, scaly, KINDS, GROUPER, PIKE, ROCKFISH, WRASSE, PUFFER, EEL, ANGLER

FISH = GROUPER
# back, belly, spots
SCALE = ((0x2a6a78, 0xc8d4c0, 0x16424e), (0x3f5f80, 0xd0d0c4, 0x223a58), (0x2f7a68, 0xd4d0a8, 0x184a40), (0x6a5a70, 0xd4c4bc, 0x40344a))
SHELLS = ((0xc8b494, 0x8a6a58), (0xb8a8a0, 0x705a6a), (0xc0b890, 0x6a7058), (0xd0b8a0, 0x9a5a48))
CORAL = (0xd8604a, 0xe08a5a, 0xc8506a, 0xe0a070); CARD = 0x1f8aa0; WET = dict(PROWL, spine=(9, 0, -8), head=(-12, 0, 12))


def silver(): return paint(0xa9b0b4, metal=True, rough=0.42)  # old and dull, as sea water leaves it


def bone_(): return paint(0xe6dcc4, kind="bone", rough=0.3)
def weed(hex=0x4f6a2c): return paint(hex, kind="leather", grain=0.5)


def spout(at, along, long=0.5, r=0.10, seed=0):
    """Water thrown out of a mouth: a torn, twisting column that breaks into drops, with foam where it leaves."""
    rnd = random.Random(seed); a, d = V(at), V(along).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); sea, foam = water(), paint(0xb8d4d8, kind="skin", rough=0.3); line = lambda t, k: a + d * long * (0.72 + 0.28 * math.sin(3.7 * k)) * t + (u * math.cos(4 * t + k) + w * math.sin(4 * t + k)) * r * (0.22 + 0.85 * t) - V((0, 0, 0.10 * long * t * t)); out = [tube([line(t, k) for t in np.linspace(0, 1, 9)], [q * r * (0.30 if m is foam else 0.62) * (1 + 0.25 * math.sin(7 * i + k)) for i, q in enumerate((0.62, 0.66, 0.60, 0.56, 0.46, 0.40, 0.28, 0.18, 0.04))], m, seg=14, n=3) for k, m in ((0.0, sea), (1.0, foam), (2.1, sea), (3.0, sea), (4.2, foam), (5.1, sea), (5.8, foam))]
    return out + [ball(a + d * long * rnd.uniform(0.30, 1.25) + (u * math.cos(q) + w * math.sin(q)) * r * rnd.uniform(0.5, 1.9), r * rnd.uniform(0.03, 0.13), sea if i % 3 else foam) for i in range(70) for q in (rnd.uniform(0, 6.283),)]


def nacre(hex=0xb8a88c): return paint(hex, kind="bone", rough=0.50)
def bead(hex): return paint(hex, kind="bone", rough=0.16)


def shell_shield(r=0.30, hexes=(0xc8b494, 0x8a6a58), n=11, seed=0):
    """Half of a giant scallop: ribs and yearly rings, chipped at the edge, dyed in the side's colour towards the rim. Middle at 0, facing -Y."""
    rnd = random.Random(seed); chips = [(rnd.uniform(0.05, 0.95), rnd.uniform(0.010, 0.022), rnd.uniform(0.03, 0.09)) for _ in range(4)]; rows, k = 26, n * 10; P, C, K = [], [], []; a, b = linear(hexes[0]), linear(hexes[1]); rings = [0.34, 0.50, 0.63, 0.74, 0.83, 0.90, 0.96]
    for i in range(rows + 1):
        t = i / rows
        for j in range(k + 1):
            u = j / k; q = math.radians(-116 + 232 * u); rib = math.cos(n * 2 * math.pi * u); edge = (1 + 0.040 * rib * t) * (1 - t ** 6 * sum(d * math.exp(-((u - c) / w) ** 2) for c, w, d in chips)); ring = min(abs(t - x) for x in rings)
            P.append((math.sin(q) * r * 1.02 * t * edge, -0.085 * math.sin(math.pi * min(1, 0.12 + 0.80 * t)) - 0.014 * rib * t + 0.005 * math.exp(-(ring / 0.012) ** 2), -0.62 * r + (math.cos(q) * 0.86 + 0.62) * r * 1.08 * t * edge)); C.append((a + (b - a) * (0.5 + 0.5 * math.sin(t * 17 + math.sin(u * 9)))) * (0.72 + 0.28 * rib * 0.5 + 0.14) * (1 - 0.45 * math.exp(-(ring / 0.014) ** 2))); K.append(0.96 * min(1, max(0, (t - 0.50) * 7)) * (0.86 + 0.14 * rib))
    o = solid(np.array(P), [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(rows) for j in range(k)], paint(0xffffff, kind="bone", tint=True, mark=True, rough=0.62), tint=np.clip(np.array(C), 0, 1), mark=np.repeat(np.array(K)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.014; hinge = nacre(hexes[0])
    return [o, tube([(-0.085, -0.02, -0.64 * r), (0, -0.040, -0.70 * r), (0.085, -0.02, -0.64 * r)], [0.020, 0.028, 0.020], hinge, seg=12), tube([(-0.07, -0.045, -0.52 * r), (0, -0.075, -0.50 * r), (0.07, -0.045, -0.52 * r)], [(0.006, 0.014)] * 3, leather(0x5a5038), seg=8)]


def coral(at, direction, size=0.16, hex=CORAL[0], seed=0, r=0.018, forks=3, flat=None):
    """A little tree of coral. `flat`: an axis to spread away from less, for fans on a plate."""
    rnd = random.Random(seed); mat = paint(hex, kind="bone", rough=0.55); out = []
    def grow(p, d, size, r, left):
        q = p + d * size * 0.5 + V([rnd.uniform(-1, 1) * size * 0.07 for _ in range(3)]); e = p + d * size; out.append(tube([p - d * r * 0.4, q, e], [r, r * 0.86, r * 0.80], mat, seg=10, n=4))
        if not left: return
        for i in range(2 if rnd.random() < 0.75 else 3):
            t = V([rnd.uniform(-1, 1) for _ in range(3)])
            if flat: t -= V(flat) * t.dot(V(flat)) * 0.8
            grow(q.lerp(e, rnd.uniform(0.3, 1.0)), (d + t * 0.75).normalized(), size * rnd.uniform(0.55, 0.78), r * 0.76, left - 1)
    grow(V(at), V(direction).normalized(), size * 0.5, r, forks - 1); return out


def banded(o, pts, rad, pale, dark):
    """Paints a coiled shell as it grew: fine lines across, flames and rows of spots along, a bleached top."""
    from scipy.spatial import cKDTree
    P = np.array([v.co[:] for v in o.data.vertices]); L = np.array([p[:] for p in pts]); i = cKDTree(L).query(P)[1]; z = (P[:, 2] - L[i, 2]) / np.array([r[1] for r in rad])[i]; t = i / len(L); s = i * 0.24; flame = np.clip(np.sin(s * 2.6 + 2.2 * np.sin(z * 2.4) + 0.8 * np.sin(s * 0.9)) * 2.2 - 0.3, 0, 1) * np.clip(1.2 - np.abs(z) * 0.5, 0, 1); row = np.clip(np.sin(s * 7) * 3 - 1.4, 0, 1) * np.exp(-(((np.abs(z) - 0.55) / 0.16) ** 2)); line = 0.90 + 0.10 * np.sin(i * 2.4 + 1.5 * z); a, b = linear(pale), linear(dark)
    C = a + (b - a) * np.clip(0.80 * flame + 0.7 * row, 0, 1)[:, None]; C = C * line[:, None] * (1 - 0.35 * np.clip(z * -1 - 0.35, 0, 1))[:, None]; store(o.data, "tint", np.clip(C + (linear(0xe8e0d0) - C) * (0.5 * np.clip(t * 3 - 2, 0, 1))[:, None], 0, 1))


def whorl(r=0.16, long=0.36, turns=4.0, hexes=(0xe8d4b8, 0xc88a60, 0xf0b0a0), spikes=0, mouth=1.0, seg=26, ribs=0.0, dry=0.55):
    """A sea snail's shell along +Z, tip up, its mouth at the bottom towards -Y. Middle of the mouth at 0."""
    n = int(turns * 26); pts, rad = [], []
    for i in range(n + 1): t = i / n; k = (1 - t) ** 1.25 + 0.012; q = -math.pi / 2 + 2 * math.pi * turns * t; pts.append(V((math.cos(q) * r * 0.62 * k, math.sin(q) * r * 0.62 * k, long * (1 - (1 - t) ** 1.35)))); m = 1 + ribs * (math.sin(i * 1.45) + 0.6 * math.sin(i * 0.37 + 1)); rad.append(((r * 0.62 * k + 0.002) * m, (r * 0.74 * k + 0.002) * m))
    a, b, inner = paint(hexes[0], kind="bone", rough=0.50), paint(hexes[1], kind="bone", rough=0.50), paint(hexes[2], kind="wet"); body_ = tube(pts, rad, paint(0xffffff, kind="bone", rough=dry, tint=True), seg=seg * 2, n=1, side=(0, 0, 1)); banded(body_, pts, rad, hexes[0], hexes[1]); out = [body_, tube([p + V((p.x, p.y, 0)).normalized() * q[0] * 0.90 + V((0, 0, q[1] * 0.42)) for p, q in zip(pts, rad)], [q[0] * 0.22 for q in rad], b, seg=8, n=1)]
    c, m = pts[0], r * 0.62 * mouth; ring = [c + V((m * 0.86 * math.cos(q) + 0.10 * r, -0.10 * r - 0.05 * r * math.sin(q * 2), m * 1.35 * math.sin(q) - 0.12 * r)) for q in np.linspace(0, 6.283, 30)]; out += [tube(ring, [r * 0.12] * 30, a, seg=10, n=1), mesh([c + V((0.10 * r, r * 0.18, -0.12 * r))] + ring[:-1], [(0, i + 1, (i + 1) % 29 + 1) for i in range(29)], inner)]
    for i in range(spikes): j = int(i * 26 * 1.6 * turns / 4 / spikes * 1.5); p = pts[min(j, n)]; d = V((p.x, p.y, 0.3 * r)).normalized(); out.append(spike(p + d * rad[min(j, n)][0] * 0.85, d, r * 0.42 * (1 - j / n), r * 0.13 * (1 - j / n), b))
    return out


def fish_trunk(P, J, *a, **k):
    """beasts.animal_body with a fish's trunk: deep and full to the belt, no man's waist."""
    M = mirror(P); g = float(J["chest"][2]) * 100; q = a[0] if a else 1.0; return melt(animal_body(P, J, *a, **k), egg(M, (0, 1.0, g - 4), (18.8 * q, 16.6 * q, 27)), 6)


def fish(v, spec=None, girth=1.0, size=0.0176, k=None, fins=1.0, crest=1.0, back=True, **more):
    """A bare fish-folk with its head, fins and webbed feet on: every squad mate another kind of fish, unless `spec` names one."""
    w = "abcd".index(v); c = (w if k is None else k) % 4; b, p, s = SCALE[c]; beasts.animal_body = fish_trunk  # folk() sculpts whatever stands there; `bumps` keeps its kept shape apart
    try: f = folk(w, None, girth=girth, feet="claw", tint=fishes.fish_hide(b, p, s, c), bumps=0.223, palm=b, horn=0x4a5a5a, **more)
    finally: beasts.animal_body = animal_body
    g = f.rig; f.pelt.data.materials[0] = scaly(size=0.015); ray = paint(s, kind="skin", rough=0.35); palm = paint(b, kind="leather", rough=0.45)
    for o in bpy.data.objects:  # hands in the same skin
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == palm: o.data.materials[0] = scaly(b, 0.010)
    h = face_of(f, {**(spec or KINDS[w]), "skin": b, "pale": p, "spots": s}, joint(f, "head") + V((0, -0.050, 0.090)), size, crest, fins); f.on("head", h.parts)
    if back: f.skin(["pelvis", "spine", "chest"], R.flat(fin([(0, 0.165 * girth + 0.03, z) for z in (1.36, 1.26, 1.16, 1.06, 0.98)], [(0, 0.165 * girth + a, z - 0.05) for a, z in ((0.10, 1.40), (0.19, 1.28), (0.15, 1.16), (0.17, 1.05), (0.07, 0.96))], rays=ray, skin=b)))
    for s_ in "LR":  # webs between the toes, a fin on the forearm
        toe = V(g.bones[f"foot{s_}"][2]); f.on(f"foot{s_}", mesh([toe + V((0, 0.10, 0.030))] + [toe + V((i * 0.080, -0.075 + abs(i) * 0.034, 0.010)) for i in (-1, -0.5, 0, 0.5, 1)], [(0, i, i + 1) for i in range(1, 5)], ray)); a, c_ = V(g.bones[f"fore{s_}"][1]), V(g.bones[f"fore{s_}"][2]); up = V((0, 1, 0)); f.on(f"fore{s_}", R.flat(fin([a.lerp(c_, t) + up * 0.030 for t in (0.2, 0.4, 0.6, 0.8)], [a.lerp(c_, t - 0.10) + up * e for t, e in ((0.2, 0.07), (0.4, 0.13), (0.6, 0.10), (0.8, 0.05))], rays=ray, skin=b)))
    f.hue = (b, p, s); return f


def gown(f, mat, edge, low, seed=3, wide=1.0):
    """A long robe in many small folds."""
    coat(f, mat, low, wide, seed, fold=0.62, edge=edge, flare=0.84); limp(f)


def cord_belt(f, z, a, b, mats, r=0.017, y=0.02, turns=15):
    """A belt of two strands twisted round each other, knotted in front with its ends hanging."""
    at = lambda q, k, d=0.0: V(((a + r * math.cos(turns * q + k) + d) * math.sin(q), y - (b + r * math.cos(turns * q + k) + d) * math.cos(q), z + r * math.sin(turns * q + k) - 0.012 * math.cos(q)))
    f.skin(["pelvis", "spine"], [tube([at(q, k) for q in np.linspace(0, 6.283, 150)], [r * 0.95] * 150, m, seg=8, n=1) for k, m in zip((0, math.pi), mats)], [ball(at(0.12, 0, 0.012), (0.034, 0.026, 0.032), mats[0])], [tube([at(0.12, 0, 0.015), at(0.12 + x, 0, 0.030) - V((0, 0, 0.09)), at(0.12 + 1.4 * x, 0, 0.034) - V((0, 0, l))], [r, r * 0.9, r * 0.5], m, seg=8) for x, l, m in ((0.10, 0.22, mats[0]), (-0.12, 0.17, mats[1]))])


def lip_of(at, d, k, lip, rosy):
    """The open mouth of a big sea snail: a wavy flared rim, `k` times as big as a hand's breadth over the elbow, and wet flesh inside."""
    wave = lambda q, _: 1 + 0.07 * math.sin(3 * q + 1) + 0.04 * math.sin(7 * q); row = lambda *p: [(r * k, z * k) for r, z in p]
    return [aim(o, at, d) for o in (lathe(row((0.0, -0.16), (0.10, -0.13), (0.155, -0.02), (0.185, 0.08), (0.235, 0.15)), paint(rosy, kind="wet"), 48, raw=True, wobble=wave), lathe(row((0.235, 0.15), (0.262, 0.145), (0.255, 0.115), (0.215, 0.05), (0.205, -0.04), (0.235, -0.16)), paint(lip, kind="bone", rough=0.5), 48, raw=True, wobble=wave), ball((0, 0, -0.10 * k), (0.13 * k, 0.13 * k, 0.03 * k), paint(0x3a1c22, kind="wet")))]


def fronds(f, z=0.94, a=0.200, b=0.166, low=0.50, count=30, hexes=(0x4f6a2c, 0x6a7a34, 0x3a5230), seed=0):
    """A skirt of kelp: long wavy ribbons from the belt."""
    rnd = random.Random(seed); mats = [weed(h) for h in hexes]; f.rig.skirt or panels(f.rig, z, low, a + 0.03, b + 0.03); tie = skirt_weights(f.rig, z, low)
    for i in range(count):
        q = 6.283 * i / count + rnd.uniform(-0.06, 0.06); u = V((math.sin(q), -math.cos(q), 0)); l = (z - low) * rnd.uniform(0.75, 1.1); p = V((u.x * a, 0.02 + u.y * b, z)); f.by(tie, tube([p + u * (0.10 * t ** 0.9 + 0.010 * math.sin(9 * t + i)) - V((0, 0, l * t)) + V((-u.y, u.x, 0)) * 0.016 * math.sin(8 * t + 2 * i) for t in np.linspace(0, 1, 7)], [(0.005, w) for w in (0.020, 0.025, 0.028, 0.029, 0.026, 0.018, 0.004)], mats[i % 3], seg=8, n=3, side=(u.x, u.y, 0.0)))


def girdle(f, w, z=0.94, a=0.200, b=0.166, wide=0.12, low=(0.46, 0.50), kelp=0.56):
    """Kelp all round, a cloth in the side's colour in front and behind, a belt of cord and little shells."""
    if kelp: fronds(f, z, a * 0.98, b * 0.98, kelp, seed=w)
    for name, y, l in (("flapF", -0.020 - b, low[0]), ("flapB", 0.055 + b, low[1])): o, tie = flap(f.rig, name, (0, y, z + 0.005), wide * (0.8 if name == "flapB" else 1), l, paint(TEAM), len(name) + w, rag=0.02); f.by(tie, o)
    f.skin(["pelvis", "spine"], *belt(z, a, b, leather(0x5a5a48), 0.03, 0.036, False)); f.skin(["pelvis", "spine"], [ball((a * 1.08 * math.sin(q), 0.03 - b * 1.08 * math.cos(q), z), (0.017, 0.012, 0.024), bead(0xf0eae0) if i % 2 else paint(0xd89a80, kind="bone")) for i, q in enumerate(np.linspace(-1.5, 1.5, 11))]); limp(f)


def shawl(f, mat, seed=0, low=1.27, k=1.0):
    """Cloth round the neck and over the shoulders of a fish-folk."""
    f.skin(["chest", "neck"], draped([(1.52, 0.135, 0.145, 0.01, 0.1), (1.475, 0.185 * k, 0.175 * k, 0.012, 0.3), (1.41, 0.275 * k, 0.225 * k, 0.015, 0.5), (1.34, 0.325 * k, 0.262 * k, 0.02, 0.9), (low, 0.345 * k, 0.285 * k, 0.02, 1.5)], mat, 170, seed, 0.034, 9, 0.012, rag=0.03))


def tuck(f, low, high, by=0.032):
    """The body gives way under cloth between two heights."""
    me = f.pelt.data; n = len(me.vertices); P, N = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32); me.vertices.foreach_get("co", P); me.vertices.foreach_get("normal", N); P, N = P.reshape(-1, 3), N.reshape(-1, 3); N = N * np.sign((N[:, 1] * P[:, 1]).sum()); P = P - N * (by * np.clip((P[:, 2] - low) / 0.06, 0, 1) * np.clip((high - P[:, 2]) / 0.04, 0, 1) * (np.abs(P[:, 0]) < 0.24))[:, None]; me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.update()


def skirt_of(f, mat, z=0.95, low=0.40, a=0.205, b=0.172, seed=0, trim=None, full=1.0):
    """A full skirt of cloth from the belt."""
    tuck(f, low, z + 0.02)
    f.rig.skirt or panels(f.rig, z, low, a + 0.03, b + 0.03); m = (z + low) / 2; f.by(skirt_weights(f.rig, z, low), draped([(z, a, b, 0.02, 0.3), (z - 0.10, a * (1 + 0.12 * full), b * (1 + 0.14 * full), 0.02, 0.8), (m, a * (1 + 0.30 * full), b * (1 + 0.36 * full), 0.02, 1.8), (low, a * (1 + 0.52 * full), b * (1 + 0.62 * full), 0.02, 2.6)], mat, 150, seed, 0.036, 9, rag=0.02), *([tube([(a * (1.01 + 0.52 * full) * math.sin(q), 0.02 - b * (1.01 + 0.62 * full) * math.cos(q), low + 0.015) for q in np.linspace(0, 6.283, 60)], [0.010] * 60, trim, seg=8, n=1)] if trim else [])); f.rig.clear = 0.19; limp(f)


def limpet_hat(seed=0):
    """A limpet's shell worn as a hat, ribbed and chipped, with rings of the side's colour. In centimetres of the head."""
    rnd = random.Random(seed); c = V((0, 0.8, 5.2)); rows, k = 16, 96; P, C, K = [], [], []; a, b = linear(0xa89474), linear(0x5e5240); n = 24
    for i in range(rows + 1):
        t = i / rows
        for j in range(k): q = 6.283 * j / k; rib = math.cos(n * q); r = 13.6 * t ** 0.86 * (1 + 0.035 * rib * t + 0.02 * math.sin(3 * q + seed) * t); P.append((c.x + r * math.cos(q), c.y + r * math.sin(q) + 1.6 * (1 - t), c.z + 8.2 * (1 - t ** 1.25) + 0.35 * rib * t)); C.append((a + (b - a) * (0.5 + 0.5 * math.sin(t * 19 + 0.6 * math.sin(2 * q)))) * (0.80 + 0.20 * rib)); K.append(0.95 * (0.26 < t < 0.52 or 0.70 < t < 0.94))
    o = solid(np.array(P), [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(rows) for j in range(k)], paint(0xffffff, kind="bone", tint=True, mark=True, rough=0.5), tint=np.clip(np.array(C), 0, 1), mark=np.repeat(np.array(K)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.55
    return [o, *[tube([(x * 8.2, 0.5, 6.0), (x * 8.6, -0.8, -1.0), (x * 5.2, -2.5, -8.2), (0, -3.4, -9.6)], [0.30] * 4, leather(0x4a4030), seg=6) for x in (-1, 1)]]


def water():
    """Clear water one can see through."""
    if "water" not in kit._paints:
        t = kit.Nodes("water"); o = t.out; o.inputs["Base Color"].default_value = kit.rgb(0x5fb8cc); o.inputs["Roughness"].default_value = 0.06; o.inputs["Alpha"].default_value = 0.50; o.inputs["Coat Weight"].default_value = 0.6; o.inputs["Coat Roughness"].default_value = 0.03; kit._paints["water"] = t.m
    return kit._paints["water"]


def ripple(c, r=0.29, seed=0):
    """A round sheet of water that stands in the air before a hand, with rings running outwards and foam on its rim."""
    k, rows = 72, 26; c = V(c); P = []; edge = lambda q: r * (1 + 0.035 * math.sin(5 * q + seed) + 0.025 * math.sin(9 * q))
    for i in range(rows + 1): t = i / rows; P += [(c.x + math.cos(q) * edge(q) * t, c.y - 0.055 * (1 - t * t) - 0.010 * math.sin(t * 21 + 0.7 * math.sin(2 * q)), c.z + math.sin(q) * edge(q) * t) for q in np.linspace(0, 6.283, k, endpoint=False)]
    foam = paint(0xb8d8dc, kind="skin", rough=0.3); rnd = random.Random(seed); o = mesh([V(p) for p in P], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(rows) for j in range(k)], water()); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    return [o, tube([(c.x + math.cos(q) * edge(q), c.y + 0.006 * math.sin(7 * q), c.z + math.sin(q) * edge(q)) for q in np.linspace(0, 6.283, 90)], [0.009 + 0.005 * math.sin(11 * q) for q in np.linspace(0, 6.283, 90)], foam, seg=8, n=1)] + [ball((c.x + math.cos(q) * r * f_, c.y + rnd.uniform(-0.03, 0.03), c.z + math.sin(q) * r * f_), rnd.uniform(0.005, 0.014), foam) for q, f_ in ((rnd.uniform(0, 6.283), rnd.uniform(1.03, 1.18)) for _ in range(14))]


def coral_plate(f, hex, seed=0, k=1.0):
    """Armour that grew: a crust over chest and back, knobs and branches on the shoulders."""
    crust = scaly(hex, 0.021, 0.62); g = f.rig; o = draped([(1.01, 0.200 * k, 0.176 * k, 0.03, 0.4), (1.08, 0.224 * k, 0.206 * k, 0.02, 0.4), (1.20, 0.262 * k, 0.246 * k, 0.01, 0.3), (1.30, 0.272 * k, 0.256 * k, 0.005, 0.3), (1.39, 0.250 * k, 0.214 * k, 0.005, 0.2), (1.44, 0.200 * k, 0.160 * k, 0.005, 0.1)], crust, 130, seed, 0.05, 9, 0.022, rag=0.03); P = np.array([p.co[:] for p in o.data.vertices]); n = np.sin(P @ (61, 23, 37)) * np.sin(P @ (-29, 57, 41)) * np.sin(P @ (17, -43, 67)); u = P * (1, 1, 0) - (0, 0.01, 0); u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; o.data.vertices.foreach_set("co", (P + u * 0.020 * np.abs(n)[:, None] ** 0.5).ravel()); f.skin(["spine", "chest"], o)
    for i in range(9): q = -1.25 + 0.31 * i; c = V((0.262 * k * math.sin(q), 0.01 - 0.250 * k * math.cos(q), 1.15 + 0.055 * (i % 3))); f.on("chest", ball(c, (0.030, 0.022, 0.030), paint(CORAL[(i + seed) % 4], kind="bone", rough=0.6)))
    for s, x in (("L", 1), ("R", -1)): a = joint(f, f"arm{s}"); f.by(lambda P, a=f"arm{s}": {"chest": 0.5 + 0 * P[:, 0], a: 0.5 + 0 * P[:, 0]}, ball(a + V((x * 0.02, 0, 0.045)), (0.110, 0.105, 0.078), crust)); f.by(lambda P, a=f"arm{s}": {"chest": 0.5 + 0 * P[:, 0], a: 0.5 + 0 * P[:, 0]}, [coral(a + V((x * (0.02 + 0.03 * i), 0.04 * (i - 1), 0.09)), (x * (0.3 + 0.35 * i), 0.3 * (i - 1), 1), 0.19 - 0.02 * i, CORAL[(seed + i) % 4], seed * 7 + i + (x > 0) * 3, 0.018) for i in range(3)])


def saw(length=0.72):
    """The beak of a sawfish on a wrapped grip."""
    m = paint(0xb8a888, kind="bone", rough=0.4); L = length; return [plate([(-0.030, 0.06), (-0.040, 0.30 * L), (-0.030, L), (0, L + 0.05), (0.030, L), (0.040, 0.30 * L), (0.030, 0.06)], 0.018, m, 0.006), tube([(0, 0, 0.08), (0, 0, -0.09)], [0.017, 0.016], weed(0x5a5a40), seg=12), ball((0, 0, -0.10), 0.023, bead(0xf2f0ea))] + [spike((x * (0.036 - 0.008 * t), 0, 0.12 + (L - 0.14) * t), (x, 0, 0.25), 0.042, 0.011, bone_()) for t in np.linspace(0, 1, 9) for x in (-1, 1)]


def reef_guard(v):
    """Coral grown into armour over many years, clicking as they walk."""
    f = fish(v, girth=1.14, leg=1.05, arm=1.06, back=False); w, g = f.w, f.rig; girdle(f, w, a=0.226, b=0.192, wide=0.15); coral_plate(f, (0xb8987c, 0xa89a78, 0xb08a80, 0xb09068)[w], w, 1.05); [f.on(f"fore{s}", bracer(g, s, nacre(), (0.084, 0.064), (0.38, 0.90), silver())) for s in "LR"]; f.on("handR", held(g, "R", saw(0.70), 1.3, 1.12)); f.trail = blade_line(g, "R", 0.18, 0.76, 1.3, 1.12)
    f.on("shield", place(shell_shield(0.36, SHELLS[w], seed=w), joint(f, "shield") + V((0, -0.15, 0.02)))); guard = dict(WET, handR=(-0.52, -0.22, 1.14), haftR=(-0.55, 0.42, 0.9), handL=(0.22, -0.40, 1.10), shield=(0.12, -1, 0.05)); return settled(f, guard, trot(guard, handL=(0.24, -0.34, 1.08)), moves.slash(guard, 1.05), 1.5, 0.23, 0.11, 1.6, thick=0.19, heavy=0.85)


def coral_spears(v):
    """Red coral spears and a skin of water that runs over them like a shield."""
    f = fish(v, KINDS[("abcd".index(v) + 1) % 4], girth=0.92, k=("abcd".index(v) + 1), leg=0.94, arm=0.88, build_=(1.12, 1.15, 0)); w, g = f.w, f.rig; f.size = 0.97; girdle(f, w, a=0.184, b=0.154); bandolier(f, paint(TEAM), 0.055, 0.92, w); red = (0xa83e30, 0xb0503c, 0x9c3040, 0xb04c28)[w]; [f.on(f"fore{s}", bracer(g, s, nacre(), (0.068, 0.052), (0.38, 0.90), silver())) for s in "LR"]
    f.on("handR", held(g, "R", [tube([(0, 0, -0.86), (0.012, 0, -0.2), (-0.010, 0, 0.5), (0, 0, 0.92)], [0.015, 0.019, 0.018, 0.021], paint(red, kind="bone", rough=0.5), seg=12, n=8), place(plate([(0, 0), (0.040, 0.09), (0.052, 0.16), (0.036, 0.17), (0.034, 0.26), (0, 0.48), (-0.030, 0.30), (-0.034, 0.21), (-0.054, 0.19), (-0.040, 0.10)], 0.030, paint(0xe8d8c0, kind="bone", rough=0.4), 0.010), (0, 0, 0.88)), tube([(0.022 * math.cos(9 * t), 0.022 * math.sin(9 * t), 0.84 + 0.10 * t) for t in np.linspace(0, 1, 24)], [0.007] * 24, leather(0x4a4a3c), seg=6, n=1), *coral((0.012, 0, 0.74), (0.8, 0.1, 0.9), 0.13, red, 3 + w, 0.011, 2), *coral((-0.010, 0, 0.62), (-0.8, -0.1, 0.8), 0.10, red, 5 + w, 0.010, 2), *[spike((0, 0, -0.74 + 0.105 * i + 0.03 * math.sin(i * 5)), (math.cos(i * 2.4), math.sin(i * 2.4), 0.35), 0.036 + 0.012 * math.sin(i * 7), 0.013, paint(red, kind="bone", rough=0.5)) for i in range(12) if not 5 <= i <= 8]], 1.25)); f.trail = blade_line(g, "R", 0.70, 1.24, 1.25); f.thrusts = True
    f.on("shield", ripple(joint(f, "shield") + V((0, -0.15, 0.02)), 0.29, w))
    guard = dict(WET, handR=(-0.48, -0.18, 1.16), haftR=(-0.12, 0.10, 1), handL=(0.26, -0.40, 1.12), shield=(0.12, -1, 0.05)); return settled(f, guard, trot(guard), moves.thrust(guard, 1.08), 1.2, 0.28, 0.15)


def puffer(w): a, b, c = ((0, 0, 0), (0.6, -1.5, 0.3), (-0.7, 1.2, -0.3), (0.3, 0.6, 0.4))[w]; return {**PUFFER, "cheek": (6.8 + a, -2.8, -3.0, 5.2 + a, 6.2, 5.4 + a * 0.6), "snout": tuple((y + b * k, z, r + c * k) for k, (y, z, r) in zip((0, 0.3, 0.8, 1), PUFFER["snout"])), "iris": (0xd8a02c, 0xb8c860, 0xd86a30, 0xd8a02c)[w], "coat": ("spots", "lines", "blotches", "bars")[w]}


def spitters(v):
    """They keep sea snails in their cheeks. The dart is small, the poison is not."""
    f = fish(v, puffer("abcd".index(v)), 0.98, k=("abcd".index(v) * 3 + 2), leg=0.95, arm=0.86, crest=0.0, build_=(1.16, 1.2, 0)); w, g = f.w, f.rig; f.size = 0.96; girdle(f, w, a=0.192, b=0.162, kelp=0.62)
    net = leather(0x8a8460); f.skin(TORSO, [tube([(0.215 * math.sin(6.283 * (i / 9) + d * t * 1.6), 0.02 - 0.190 * math.cos(6.283 * (i / 9) + d * t * 1.6), 1.38 - 0.40 * t) for t in np.linspace(0, 1, 12)], [0.0052] * 12, net, seg=6, n=2) for i in range(9) for d in (-1, 1)]); n = len(f.head_.parts); f.head_.add(limpet_hat(w)); f.on("head", f.head_.parts[n:]); shawl(f, weed((0x5a6236, 0x4c5a48, 0x66683c, 0x505a3c)[w]), w, 1.30, 0.94)
    f.on("pelvis", [place(o, (x, y, 0.90), (0, 180 - x * 200, 0), 1.0) for x, y in ((-0.21, -0.03), (0.21, -0.02)) for o in whorl(0.050, 0.095, 3.5, (0xe0c8a0, 0x9a5a3a, 0xf0b0a0))]); cone = [tube([(0, 0, -0.15), (0, 0, 0.20), (0, 0, 0.74)], [(0.011, 0.011), (0.016, 0.016), (0.026, 0.026)], paint(0xd8c8a4, kind="bone", rough=0.6), seg=18, round_ends=False), ball((0, 0, 0.735), (0.019, 0.019, 0.008), paint(0x3a1a18)), [tube([V((math.cos(q + a) * (0.013 + 0.013 * t), math.sin(q + a) * (0.013 + 0.013 * t), 0.02 + 0.70 * t)) for t in np.linspace(0, 1, 24) for q in (12 * t,)], [0.0035] * 24, paint(0x8a6a4a, kind="bone"), seg=6, n=1) for a in (0, 2.1, 4.2)]]
    f.on("handR", held(g, "R", R.flat(cone), 1.35, 1.05))
    guard = dict(WET, draw=(0, 0, 0), handR=(-0.36, -0.36, 1.12), haftR=(0.45, -0.7, 0.35), handL=(0.18, -0.46, 1.10), haftL=(0.45, -0.7, 0.35)); shot = mixed(mixed(puffing(f, guard, 0.86, 1.25), (0.10, 0.25, 0.66, 0.82), handR=(-0.07, -0.42, 1.70), handL=(0.09, -0.60, 1.86)), (0.40, 0.5, 0.66, 0.80), spine=(1, 0, -6), head=(-10, 0, 10))
    return settled(f, guard, trot(guard, handR=(-0.36, -0.28, 1.08), handL=(0.22, -0.36, 1.10)), shot, 1.4, 0.28, 0.14)


# ---------------------------------------------------------------- riders

SEAHORSE = dict(HORSE, trunk=(0, 0.04, 0.96), saddle=(0, 0.06, 1.22), neck=(0, -0.40, 1.24), neck2=(0, -0.54, 1.48), poll=(0, -0.60, 1.76), nose=(0, -1.04, 1.58), jaw=(0, -0.92, 1.60), tail=(0, 0.30, 0.62))


def horse_mask(P):
    """The head of a seahorse in centimetres from the poll: bony cheeks, a ridge over each eye, a snout like a flute."""
    M = mirror(P); d = melt(egg(M, (0, 0, 0), (7.4, 11.5, 9.4)), egg(M, (3.8, 1.0, -3.5), (4.2, 6.5, 6.0)), 3); d = melt(d, limb(M, [(0, -6, -2), (0, -14, -5), (0, -26, -9.6), (0, -37, -14), (0, -43.5, -16.4)], (6.2, 4.4, 3.4, 3.4, 4.6)), 3); d = melt(d, limb(M, [(2.0, -12, 1.5), (6.6, -8, 5.4), (7.6, -2, 5.2), (5.0, 4, 6.0)], (0.9, 1.5, 1.4, 0.8)), 1.4); d = melt(d, limb(M, [(0, -13, 1.0), (0, -5, 8.6), (0, 3, 10.2)], (0.8, 1.4, 1.6)), 1.6); d = melt(d, limb(M, [(0, 2, -5), (0, 4, -13), (0, 6, -22)], (7.8, 8.4, 9.2)), 4)
    for r in (4.6, 6.4): d = crease(d, np.abs(np.linalg.norm(M - np.array((6.5, 3.0, -3.0)), axis=1) - r), 0.35, 0.35)
    for y, z in ((-17, -6.2), (-21, -7.8), (-25, -9.3), (-29, -10.9), (-33, -12.5)): d = crease(d, np.abs(M[:, 1] - y + 0.35 * (M[:, 2] - z)), 0.45, 0.30)
    return d


def fish_legs(f, b, size=1.0):
    """Bare scaled legs with webbed feet, on human bones."""
    J = f.rig.J; H, K, A_, T = (np.array(J[n]) * 100 for n in ("hip", "knee", "ankle", "toe")); m = size
    def shape(P):
        d = pool(limb(P, [H + (0, 0, 3), (H + K) / 2 + (0.5, 0.5, 2), K], (9.4 * m, 8.4 * m, 5.4 * m)), limb(P, [K, K + (A_ - K) * 0.30 + (0, 2.2, 0), A_ + (0, 0, 2)], (5.4 * m, 5.6 * m, 3.1 * m)), k=2.5); d = melt(d, egg(P, K + (0, -3.2 * m, 0), (3.8 * m, 3.0 * m, 4.6 * m)), 2); toes = [T + (x * 1.15, -3.5 + abs(x) * 0.55, -1.0) for x in (-6.2, 0, 6.2)]
        foot = pool(egg(P, A_ + (0, 1, -3), (4.0, 5.0, 4.4)), *[limb(P, [A_ + (0, -1, -3), t] , (2.9, 1.5)) for t in toes], k=1.6); foot = melt(foot, egg(P, (A_ + T) / 2 + (0, -5, -4.6), (7.4, 11.0, 1.0)), 1.2); return melt(d, np.maximum(foot, 0.3 - P[:, 2]), 2.0)
    V_, F_, _ = clay.sculpt(shape, (-3, -32, 0), (36, 20, 101), 0.8 if kit.fine else 1.5, ("fishlegs", 2, size, tuple(map(tuple, (H, K, A_, T))))); claw = paint(0x4a5a5a, kind="bone", rough=0.3)
    for s_, x in (("L", 1), ("R", -1)): f.skin([f"thigh{s_}", f"shin{s_}", f"foot{s_}"], solid(V_ * 0.01 * (x, 1, 1), F_ if x > 0 else F_[:, ::-1], scaly(b, 0.013))); toe = V(T * 0.01 * (x, 1, 1)); f.on(f"foot{s_}", [spike(toe + V((u * 0.072, -0.050 + abs(u) * 0.034, -0.006)), (u * 0.35, -1, -0.3), 0.055, 0.011, claw) for u in (-1, 0, 1)])


def seahorse(f, hexes, seed=0):
    """An upright body in bony rings, a snout like a flute, a fin that hums, and a coil of tail to bounce on."""
    g = f.rig; J = steed(f).J; g.hang("coil", "trunk", (0, 0.33, 0.52), (0, -0.05, 0.14), 70, 5.0, 0.0, limit=24); a, b, c = scaly(hexes[0], 0.030, 0.52), scaly(hexes[1], 0.020), paint(hexes[2], kind="skin", rough=0.4, grain=0.3); bones = ["trunk", "crest0", "crest1"]; line = [(0, -0.56, 1.70), (0, -0.52, 1.50), (0, -0.40, 1.26), (0, -0.20, 1.06), (0, 0.06, 0.92), (0, 0.27, 0.70), (0, 0.33, 0.47), (0, 0.22, 0.24), (0, -0.02, 0.10), (0, -0.28, 0.115), (0, -0.40, 0.27), (0, -0.28, 0.40), (0, -0.13, 0.33), (0, -0.16, 0.22)]; way = [0.090, 0.105, 0.150, 0.205, 0.215, 0.165, 0.125, 0.100, 0.082, 0.066, 0.052, 0.040, 0.028, 0.012]
    P = [V(p) for p in spline(line, 14)]; t = np.linspace(0, len(way) - 1, len(P)); rad = np.interp(t, range(len(way)), way); n = len(P); rings_, spikes = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); u = V((1, 0, 0)); o = d.cross(u).normalized(); k = 1 + 0.055 * (abs(math.sin(i * math.pi / 7)) < 0.36); r = rad[i] * k; rings_.append([p + (u * math.cos(q) * 0.88 + o * math.sin(q)) * r * (1 + 0.05 * math.cos(6 * q)) for q in np.linspace(0, 6.283, 36, endpoint=False)])
        if i % 7 == 0 and 7 < i < n - 45: spikes += [spike(p + (u * math.cos(q) * 0.88 + o * math.sin(q)) * r * 0.96, u * math.cos(q) + o * math.sin(q), 0.18 * rad[i] + 0.018, 0.10 * rad[i] + 0.004, b) for q in (0.5236, 1.571, 2.618, 3.665, 5.76)]
    def springy(Q): k = np.clip((0.56 - Q[:, 2]) / 0.22, 0, 1); return {**{n_: q * (1 - k) for n_, q in R.near(g, Q, bones).items()}, "coil": k}
    f.by(springy, loft(rings_, a), spikes)
    def strap(t_, mat, k=1.09, wide=0.024): i = int(t_ / (len(way) - 1) * (n - 1)); d = (P[i + 1] - P[i - 1]).normalized(); u = V((1, 0, 0)); o = d.cross(u).normalized(); return tube([P[i] + (u * math.cos(q) * 0.88 + o * math.sin(q)) * rad[i] * k * (1 + 0.05 * math.cos(6 * q)) for q in np.linspace(0, 6.283, 50)], [(wide, 0.008)] * 50, mat, seg=8, n=1, side=tuple(d))
    f.strap = strap; seat = V(J["poll"]) + V((0, 0.0, 0.02)); V_, F_, _ = clay.sculpt(horse_mask, (-13, -50, -26), (13, 17, 14), 0.28 if kit.fine else 0.6, ("seahorse", 2)); P_ = V_ * 0.01 + np.array(seat); h_ = [linear(h) for h in hexes]; k = np.clip(np.sin(V_[:, 1] * 0.9) * 2 - 0.9, 0, 1)[:, None] * (V_[:, 1:2] < -10) + np.clip(mottle(V_, 9, seed) * 1.6 - 0.6, 0, 1)[:, None] * 0.7; C = h_[0] + (h_[1] - h_[0]) * np.clip(k, 0, 1); C = C + (h_[2] - C) * np.clip((-V_[:, 2:3] - 4) * 0.12, 0, 0.6) * (V_[:, 1:2] > -12); f.on("muzzle", solid(P_, F_, scaly(size=0.012), tint=np.clip(C, 0, 1)), ball(seat + V((0, -0.452, -0.168)), (0.026, 0.012, 0.028), paint(0x2a1414)), [ball(seat + V((x * 0.072, -0.060, 0.022)), 0.034, b) for x in (-1, 1)], [ball(seat + V((x * 0.086, -0.066, 0.026)), 0.024, paint(0xe0b030, kind="wet")) for x in (-1, 1)], [ball(seat + V((x * 0.103, -0.072, 0.028)), (0.010, 0.012, 0.014), paint(0x0a0a0c, kind="wet")) for x in (-1, 1)], [spike(seat + V((x * 0.030, 0.02 + 0.03 * y, 0.085)), (x * 0.5, 0.3 * y, 1), 0.11 - 0.02 * abs(x), 0.022, c) for x, y in ((-1, 0), (0, -0.6), (1, 0), (0, 1))])
    f.on("trunk", R.flat(fin([(0, y, z) for y, z in ((0.16, 1.06), (0.26, 0.98), (0.34, 0.87), (0.41, 0.76), (0.44, 0.64))], [(0, y, z) for y, z in ((0.30, 1.22), (0.48, 1.12), (0.56, 0.95), (0.66, 0.82), (0.58, 0.62))], rays=b, thick=0.008))); [f.on("crest0", R.flat(fin([(x * 0.10, -0.50, 1.50 - 0.05 * i) for i in range(4)], [(x * (0.22 + 0.05 * (i % 2)), -0.34 + 0.02 * i, 1.60 - 0.08 * i) for i in range(4)], rays=b))) for x in (-1, 1)]


def seahorse_riders(v):
    """Riders on armoured seahorses as tall as ponies, as quick on wet grass as in the reef."""
    w = "abcd".index(v); g = Mounted(dict(R.HUMAN), Steed(SEAHORSE)); f = person(None, (0.97, 0.74), rig=g); f.w = w; f.size = 0.86; seahorse(f, ((0xb48a42, 0x6a4020, 0xd8c490), (0xa85c46, 0x5c2820, 0xdcb498), (0x6e8c50, 0x34502c, 0xc4cc98), (0x94708e, 0x4c3454, 0xd0bccc))[w], w)
    plate_ = nacre((0xb8a88c, 0xa89aa0, 0xb0a884, 0xb8a090)[w]); f.on("trunk", draped([(1.195, 0.03, 0.12, 0.05, 0), (1.17, 0.13, 0.19, 0.05, 0.1), (1.06, 0.218, 0.24, 0.05, 0.4), (0.92, 0.250, 0.275, 0.06, 0.7), (0.76, 0.262, 0.285, 0.07, 1.0)], paint(TEAM), 90, 3, 0.03, 8)); f.skin(["trunk", "crest0", "crest1"], [f.strap(t_, leather(0x4a4a3c), 1.075, 0.014) for t_ in (1.0, 1.55, 2.1, 2.7)], [f.strap(t_, plate_, 1.10, 0.030) for t_ in (1.28, 1.82, 2.4)])
    b, p, s = SCALE[(w + 1) % 4]; skin = scaly(b, 0.013); fish_legs(f, b, 0.98); coat(f, weed((0x4f6a3c, 0x3f5a50, 0x5a6a34, 0x465444)[w]), 0.78, 0.94, 4); f.skin(["pelvis", "spine"], *belt(0.985, 0.170, 0.138, leather(0x5a5a48))); f.skin(["spine", "chest"], over(f, draped([(1.02, 0.178, 0.146, 0.015, 0.3), (1.12, 0.206, 0.166, 0.012, 0.3), (1.26, 0.216, 0.172, 0.012, 0.2), (1.375, 0.190, 0.140, 0.015, 0.1)], plate_, 90, 2, 0.02, 7, 0.018))); sleeves(f, skin, 0.96, skin=b, bare_=True); shoulders(f, plate_, 0.95, 2, silver())
    fish_head(f, b, p, spots=s)
    trident = [tube([(0, 0, -0.85), (0, 0, 1.0)], [0.021, 0.019], paint(0xa89468, kind="bone", rough=0.6), seg=12), spike((0, 0, 0.98), (0, 0, 1), 0.36, 0.026, bone_())] + [tube([(0, 0, 0.98), (x * 0.075, 0, 1.03), (x * 0.082, 0, 1.12), (x * 0.075, 0, 1.27)], [0.021, 0.021, 0.018, 0.003], bone_(), seg=10) for x in (-1, 1)]; f.on("handR", held(g, "R", trident, 1.1)); f.trail = blade_line(g, "R", 0.90, 1.22, 1.1); f.thrusts = True
    f.on("shield", place(shell_shield(0.22, SHELLS[w], seed=w), joint(f, "shield") + V((0, -0.12, 0)))); f.moves, f.guard = ride(dict(handR=(-0.40, -0.18, 1.18), haftR=(-0.16, -0.10, 1), handL=(0.24, -0.34, 1.10), shield=(0.6, -1, 0.05), elbowL=(1, 0.4, -0.4), spine=(3, 0, 0), footL=(0.15, -0.10, 0.22), footR=(-0.15, -0.10, 0.22), kneeL=(0.55, -1, 0.1), kneeR=(-0.55, -1, 0.1), stepL=(24, 0, 6), stepR=(24, 0, -6)), blow="thrust", stride=0.10, tall=1.02, thick=0.18); TAU = 2 * math.pi; still, fall, base = f.moves["idle"], f.moves["die"], dict(f.guard)
    def hop(t):  # it springs off its coiled tail once in every round, nose down on the way up
        a, b, up = math.sin(TAU * t), math.cos(TAU * t), 0.5 - 0.5 * math.cos(TAU * t); x, y, z = base["trunk"] if "trunk" in base else (0, 0, 0); return moves.shift(dict(base), trunk=(0, -0.16 * a, 0.27 * up ** 0.8 - 0.06), tilt=(9 + 21 * a, 0, 5 * a), crane=(-8 - 20 * a, 0, -6 * a), nod=(13 * b, 0, 0), root=(0, 0, 0.035 * math.cos(TAU * t - 2.4)), spine=(8 - 8 * a, 0, 0), head=(-6 + 7 * a, 0, 0), handR=(0, 0.02 * a, 0.03 * b), handL=(0, 0.02 * a, 0.02 * b))
    def clear(t):  # the rider is thrown back, off the long neck that falls beside them
        c, u = dict(fall(t)), min(1, max(0, t - 0.15) * 2.4); x, y, z = c["root"]; c["root"] = (x * (1 - 0.35 * u), y + 0.60 * u, z); k = min(1, t * 4); return {**c, "haftR": tuple(p_ + (q_ - p_) * k for p_, q_ in zip(c["haftR"], (-1, 0.1, -0.35)))}
    f.moves.update(walk=hop, die=clear); return harder(f, 2.2)


def burst(f):
    """What a machine throws is not lying ready in it: it shows only in the two frames of the shot."""
    f.moves = {n: (lambda t, m=m, n=n: {**m(t), "load": (float(n == "attack" and 0.44 < t < 0.69), 0, 0)}) for n, m in f.moves.items()}; return f


def coiled(c, r, t0, wind, turns, long, tilt, hexes, seed=0):
    """A shell wound in one plane like the ones in the cliffs, its last turn let out into a mouth that points along -Y and `tilt` degrees up. `c`: middle of the coil, `r`: from there to the middle of the mouth's root, `t0`: half as thick as it is there, `wind`: how much smaller each turn is.
    Returns the parts, the middle of the mouth, where it points, and `ring(phi, k)`: a line round the shell `phi` back from the mouth."""
    a, b, rosy = (linear(h) for h in hexes); th = math.radians(tilt); R_ = np.array([(1, 0, 0), (0, math.cos(th), math.sin(th)), (0, -math.sin(th), math.cos(th))]); fine = 1.5 if kit.fine else 1.0; seg = int(56 * fine); q = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    def spot(p):  # middle, outward and half thickness at `p`: radians back along the coil, or metres before its root when below 0
        if p < 0: u = -p / long; return np.array((0, p, -r + 0.10 * long * u * u)), np.array((0, 0.2 * u, -1.0)), t0 * (1 + 0.52 * u ** 2.4)
        g = wind ** (-p / 6.2832); return np.array((0, r * g * math.sin(p), -r * g * math.cos(p))), np.array((0, math.sin(p), -math.cos(p))), t0 * g
    def ring_(p, k=1.0, n=q):
        m, o, t = spot(p); u = max(0.0, -p / long); rib = 0.045 * (1 - 2 * abs(math.sin(p * 9.5))) if p > 0 else 0.030 * math.sin(p * 60) * (1 - u); knob = 0.13 * max(0.0, math.cos(p * 9.5)) ** 6 * (p > 0.5) * np.exp(-((np.abs(np.arctan2(np.sin(n), np.cos(n))) - 0.95) / 0.20) ** 2); w = t * k * (1 + rib + knob + u ** 2 * (0.06 * np.sin(5 * n + seed) + 0.03 * np.sin(9 * n)))[:, None]
        return m + np.sin(n)[:, None] * w * np.array((1.04, 0, 0)) + np.cos(n)[:, None] * w * o
    back = np.concatenate([np.linspace(6.2832 * turns, 0, int(150 * turns * fine)), np.linspace(-0.01, -long, int(34 * fine))]); rows, tint = [], []; rnd = np.random.default_rng(seed)
    for p in back:
        u = max(0.0, -p / long); rows.append(ring_(p)); side = np.cos(q); stripe = np.clip(2.6 * (np.sin(p * 9.5 / 2 + 0.9 * np.cos(q * 2 + 0.4) + 0.7 * math.sin(p * 2.3)) - 0.15), 0, 1) * np.clip(1.15 - 0.4 * (side < 0), 0, 1) * np.clip((p - 0.25) * 1.3, 0, 1); line = 0.90 + 0.10 * math.sin(p * 71) * (p > 0) + 0.05 * math.sin(p * 210) * (p < 0); C = (a + (b - a) * 0.92 * stripe[:, None]) * line; C = C * (0.72 + 0.28 * np.clip((side + 1.1) * 1.6, 0, 1))[:, None]; C = C + (rosy - C) * 0.5 * u ** 3
        if 4.7 < p < 8.6: m, _, t = spot(p - 6.2832); C = np.where((np.linalg.norm(rows[-1] - m, axis=1) < t)[:, None], rosy * 0.45, C)  # the turn before shows inside the mouth, with the same skin of pearl
        tint.append(C)
    for p, k in ((-long - 0.020, 1.02), (-long - 0.022, 0.95), *((-long * x, 0.88) for x in np.linspace(0.97, 0.0, 14)), *((x, 0.86) for x in np.linspace(0.1, 1.5, 14))): deep = max(0.0, p + long) / (long + 1.0); rows.append(ring_(p, k)); tint.append(np.tile(rosy * (1 - 0.93 * min(1, deep * 1.5) ** 0.8), (seg, 1)))
    P = np.concatenate(rows) @ R_.T + np.array(c); n = len(rows); i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing="ij"); i, j, k = i.ravel(), j.ravel(), (j.ravel() + 1) % seg; F = np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], 1); F = F[:, ::-1]
    shell = solid(P, F, paint(0xffffff, kind="bone", rough=0.42, tint=True), tint=np.concatenate(tint)); m = spot(-long)[0] @ R_.T + np.array(c); d = (R_ @ np.array((0, -1, 0)))
    def ring(p, k=1.0, n=48): return [V(x) for x in ring_(p, k, np.linspace(0, 2 * math.pi, n)) @ R_.T + np.array(c)]
    crust = [aim(lathe([(0.004, 0.006), (0.011, 0.024), (0.014, 0.025), (0.020, 0.012), (0.026, 0.0)], paint(0xcfc8b8, kind="bone", rough=0.8), 10), V(ring_(p, 1.0, np.array([z]))[0] @ R_.T + np.array(c)), V((math.sin(z), *(math.cos(z) * (R_ @ spot(p)[1])[1:])))) for p, z in [(rnd.normal(e, 0.13), rnd.normal(y, 0.20)) for e, y in ((1.1, -1.1), (0.5, 1.3), (2.6, -0.6)) for _ in range(9)]]
    return [shell, *crust], V(m), V(d), ring


def geyser_shell(v):
    """A giant coiled shell that breathes in the tide and shouts it out."""
    w = "abcd".index(v); mid, r, t0, long = (0, 0.24, 1.04), 0.355, 0.275, 0.50; parts, mouth, way, ring = coiled(mid, r, t0, 2.55, 2.6, long, 19, ((0xe4d6ba, 0x8e4a2c, 0xe08a80), (0xd8d0c8, 0x5c4a70, 0xd080a0), (0xdcd8b8, 0x3f6a58, 0xe0a080), (0xe6ceb4, 0x8a3c3c, 0xe89a80))[w], w)
    J = dict(pivot=(0, 0.20, 0.52), post=(0, 0.6, 0.5), load=tuple(mouth)); C = {n: (x * 0.46, y, 0.23) for n, x, y in (("wheelFL", 1, -0.28), ("wheelFR", -1, -0.28), ("wheelBL", 1, 0.58), ("wheelBR", -1, 0.58))}; g = Crewed(R.HUMAN, J, C); f = person(None, (0.97, 0.56), rig=g); f.w = w; f.size = 0.96; drift = paint(0x9a8a70, kind="leather", grain=0.9); team = paint(TEAM); cord = paint(0x7a6a48, kind="leather", grain=0.9)
    f.on("frame", [tube([(x * 0.27, -0.66, 0.33), (x * 0.31, -0.2, 0.37), (x * 0.31, 0.45, 0.36), (x * 0.26, 0.98, 0.42)], [0.045, 0.055, 0.052, 0.036], drift, seg=12) for x in (-1, 1)], [tube([(-0.46, y, 0.25), (0, y, 0.31), (0.46, y, 0.25)], [0.030, 0.036, 0.030], drift, seg=10) for y in (-0.28, 0.58)], [tube([(-0.33, y, 0.42), (0, y + 0.02, 0.40), (0.33, y, 0.42)], [0.034] * 3, drift, seg=10) for y in (-0.12, 0.18, 0.46)], coral((-0.30, 0.86, 0.44), (-0.3, 0.3, 1), 0.36, CORAL[w], 3, 0.028), coral((0.30, 0.74, 0.44), (0.4, 0.2, 1), 0.30, CORAL[(w + 1) % 4], 8, 0.026))
    f.on("beam", parts, [tube(ring(p, k), [(wide, 0.012)] * 48, team, seg=10, n=1, side=tuple((ring(p + 0.02)[12] - ring(p - 0.02)[12]).normalized())) for p, k, wide in ((0.62, 1.035, 0.062), (2.55, 1.05, 0.060))], [tube(ring(p, 1.06), [0.015 + 0.002 * math.sin(i * 2.2) for i in range(48)], cord, seg=8, n=1) for p in (-0.10, -0.16, 1.62, 1.72)]); [f.on(n, wheel(0.23, 0.060, 6, c, True)) for n, c in C.items()]
    f.on("load", spout(tuple(mouth - way * 0.05), (0, -1, 0.62), 2.3, 0.34, w))
    b, p, s = SCALE[(w + 2) % 4]; slim(f, w, (b, p, s), tail=False); girdle(f, w, 0.96, 0.160, 0.140, 0.12, (0.52, 0.54), 0.62); bandolier(f, team, 0.085, 0.80, w); fish_head(f, b, p, spots=s); x = 0.82 if w % 2 == 0 else -0.82; guard = dict(R.STAND, handR=(-0.32, -0.30, 1.10), haftR=(-0.2, -1, 0.1), handL=(0.32, -0.30, 1.10), haftL=(0.2, -1, 0.1), spine=(5, 0, 0)); f = burst(serve(f, guard, (x, 0.02, -34 if x > 0 else 34), (0, 1.42, 0), 9.0, -5.0, 0.30)); engines.heave(f, 20.0, 30.0, 2.4, 0.24); fall = f.moves["die"]; f.moves["attack"] = mixed(f.moves["attack"], (0.03, 0.12, 0.32, 0.44), **{"handR" if x > 0 else "handL": (0.02 * x, -0.34, 1.22)})  # clear of the lip of the shell
    f.moves["die"] = lambda t: (lambda u: {**fall(t), "beam": (22 * u, 0, 0), "post": (0, 0, 0), "lean": (4 * u, -13 * (1 if x > 0 else -1) * u, 5 * u), "off": (0.42 * max(0.0, u * 1.5 - 0.5), 0, 0)})(min(1, max(0, t - 0.12) * 2) ** 2); return f  # the shell lies as it was carried, on a cart that gives way under it


def fish_head(f, b, p, size=0.0170, crest=1.0, spec=None, spots=0x26343c, fins=0.8):
    """The head of the sea people for a fighter on human bones: riders and gunners."""
    h = face_of(f, {**(spec or KINDS[(f.w + 1) % 4]), "skin": b, "pale": p, "spots": spots}, joint(f, "head") + V((0, -0.042, 0.108)), size, crest, fins); f.on("head", h.parts); return h


def conch_bearers(v):
    """One blows, two guard. The whole coast knows the call for hold."""
    f = fish(v, KINDS[("abcd".index(v) + 2) % 4], girth=1.04, k=("abcd".index(v) + 1), crest=1.45, fins=1.3, back=False); w, g = f.w, f.rig; f.size = 1.04; skirt_of(f, paint(TEAM), 0.95, 0.66, 0.232, 0.200, w, None, 0.24); f.skin(["pelvis", "spine"], *belt(0.945, 0.240, 0.202, leather(0x5a5a48), 0.03, 0.050, False)); rnd = random.Random(w); neckpiece_ = [ball((0.245 * k * math.sin(q), 0.0 - 0.232 * k * math.cos(q), z - 0.07 * math.cos(q)), (r * rnd.uniform(0.75, 1.1), r * 0.7, r * rnd.uniform(0.9, 1.5)), paint(rnd.choice((0xe0d4bc, 0xc8a880, 0xb8604a, 0xd8c0a8, 0x7a8a84)), kind="bone", rough=0.45)) for k, z, r, m in ((1.0, 1.39, 0.017, 34), (1.14, 1.355, 0.022, 28)) for q in (6.283 * (i + rnd.uniform(-0.2, 0.2)) / m for i in range(m))]; f.skin(["chest"], neckpiece_); cape(f, paint(TEAM), 0.40, 0.25, w); [f.on(f"fore{s}", bracer(g, s, gold(), (0.076, 0.058), (0.40, 0.90), silver())) for s in "LR"]; h = f.head_; n = len(h.parts); h.add(R.flat([coral((x * 4.2, -1.0, 7.8), (x * 0.45, 0.2, 1), 10.5, CORAL[0], 4 + x, 0.95, 3) for x in (-1, 1)])); f.on("head", h.parts[n:])
    horn = whorl(0.125, 0.38, 4.6, (0xd8c4a0, 0x9a5c3c, 0xe08c8c), 8, 1.0, 30, 0.03, 0.5); [bpy.data.objects.remove(o) for o in horn[2:4]]; horn = [place(o, (0, 0, 0.10), (180, 0, 0)) for o in horn[:2] + horn[4:] + lip_of((0, -0.085, -0.010), (0, -1, -0.55), 0.44, 0xe4d0b0, 0xd88a84)]; f.on("handL", held(g, "L", horn, 1.35, 1.05)); f.on("handR", held(g, "R", saw(0.62), 1.3, 1.08)); f.trail = blade_line(g, "R", 0.18, 0.68, 1.3, 1.08)
    guard = dict(WET, handR=(-0.50, -0.22, 1.14), haftR=(-0.55, 0.42, 0.9), handL=(0.24, -0.42, 1.24), haftL=(0.3, -0.5, 1), elbowL=(1, 0.2, -0.5)); cut = moves.slash(guard, 1.05); held_ = np.array([guard["handL"], guard["haftL"]], float); lips, aside = np.array([(0.05, -0.36, 1.46), (0.35, -0.25, -1)]), np.array([(0.50, -0.10, 1.22), (0.5, -0.2, 1)])
    def call(t):  # one blast on the horn, and the blow comes out of it
        ks = (0, 0.125, 0.25, 0.375, 0.5, 0.75, 1); a, h = (tuple(np.interp(t, ks, [q[i][j] for q in (held_, lips, lips, 0.5 * (lips + aside), aside, aside, held_)]) for j in range(3)) for i in (0, 1)); c = cut(t); k = float(np.interp(t, (0, 0.125, 0.3, 0.42), (0, 1, 1, 0))); x, y, z = c["head"]; return {**c, "handL": a, "haftL": h, "elbowL": (1, 0.1, -0.3), "head": (x - 8 * k, y, z + 10 * k)}
    settled(f, guard, trot(guard), call, 1.4, 0.25, 0.12); f.moves["die"] = moves.die(guard, thick=0.17, head=(-14, 0, 40), way=0); return f


def shoalings(v):
    """Knee-high fish-folk with bone knives, turning all at once like a shoal."""
    J = dict(R.BEAST, head=(0, -0.09, 1.50), neck=(0, -0.03, 1.42)); f = fish(v, (lambda q: {**q, "eye": (q["eye"][0] + 0.2, q["eye"][1] + 0.2, q["eye"][2], q["eye"][3] * 1.02), "teeth": 1.3, "gape": 0.8})(KINDS[("abcd".index(v) + 1) % 4]), 0.86, 0.0228, J=J, leg=0.86, arm=0.74, crest=1.1, hand_size=1.2, build_=(1.08, 1.1, 0)); w, g = f.w, f.rig; f.size = 0.62; girdle(f, w, a=0.172, b=0.146, wide=0.14, low=(0.50, 0.54), kelp=None); knife = lambda: [plate([(-0.020, 0.04), (-0.034, 0.12), (-0.026, 0.15), (-0.042, 0.20), (-0.030, 0.23), (-0.040, 0.29), (-0.022, 0.33), (0.006, 0.50), (0.034, 0.30), (0.030, 0.14), (0.020, 0.04)], 0.020, bone_(), 0.007), tube([(0, 0, 0.06), (0, 0, -0.08)], [0.018, 0.017], leather(0x5a4a38), seg=10)]; f.on("handR", held(g, "R", knife(), 1.3, 1.25)); f.trail = blade_line(g, "R", 0.10, 0.42, 1.3, 1.25)
    if w % 2: f.on("handL", held(g, "L", knife(), 1.3, 1.1))
    guard = dict(WET, spine=(14, 0, -8), head=(-16, 0, 12), handR=(-0.44, -0.30, 1.14), haftR=(-0.95, -0.25, 0.4), handL=(0.38, -0.34, 1.12), haftL=(0.3, -0.8, 0.5)); f.spill = 0.66; return settled(f, guard, trot(guard, handR=(-0.42, -0.16, 1.10), handL=(0.40, -0.18, 1.10)), moves.slash(guard, 1.1), 0.9, 0.36, 0.20, 1.5, 0.05, 12)


def eel_sling(f, long=0.46, hide=0x3a4c56, stone=None, r=0.034, size=1.15):
    """A sling of eel skin that bends: its cords follow the hand, its pouch trails behind them. The pearl is there while `draw` shows it."""
    g = f.rig; B = g.bones; hide = leather(hide); a = held(g, "R", [tube([(x * 0.006, 0, 0), (x * 0.024, 0, long * 0.6), (x * 0.040, 0, long)], [0.0075] * 3, hide, seg=8, n=14) for x in (-1, 1)] + [tube([(-0.045, 0, long - 0.004), (-0.02, 0, long + 0.036), (0.02, 0, long + 0.036), (0.045, 0, long - 0.004)], [(0.030, 0.006)] * 4, hide, seg=12, side=(0, 1, 0))], 1.3, size); pearl = held(g, "R", [ball((0, 0, long + 0.004), r, stone or bead(0xf0e8e4))], 1.3, size)
    top, d = V(B["handR"][1]), V(g.haft["R"][0]); tip = top + d * long * size; B["arrow"] = ("handR", B["handR"][1], B["handR"][2]); [g.hang(n, up, tuple(top + d * 0.05), tuple(tip), 150, 9.0, 0.5, limit=62) for n, up in (("cords", "handR"), ("pearl", "arrow"))]
    f.by(lambda P: (lambda k: {"handR": 1 - k, "cords": k})(np.clip(((P - np.array(top)) @ np.array(d) - 0.05) / (0.45 * long), 0, 1)), a); f.by(lambda P: {"pearl": np.ones(len(P))}, pearl)


def slung(guard):
    """moves.sling, but the next stone lies in the pouch only when the cords hang still again."""
    m = moves.sling(guard); return lambda t: {**m(t), "draw": (0, float(t < 0.45 or t > 0.95), 0)}


def pearl_slingers(v):
    """Slings of eel skin, and pearls too ugly to sell."""
    f = fish(v, KINDS[("abcd".index(v) + 3) % 4], 0.84, 0.0170, k=("abcd".index(v) + 3), leg=0.90, arm=0.76, fins=1.3, crest=0.8, build_=(1.05, 1.1, 0)); w, g = f.w, f.rig; f.size = 0.90; skirt_of(f, leather((0x4a5a58, 0x5a4a44, 0x4a5240, 0x54505c)[w]), 0.95, 0.60, 0.176, 0.150, w); cord_belt(f, 0.945, 0.186, 0.160, (paint(TEAM), paint(TEAM)), 0.021); shawl(f, paint(TEAM), w, 1.24, 0.92); eel_sling(f)
    c = V((0.190, -0.03, 0.88)); f.on("pelvis", lathe([(0.0, -0.070), (0.046, -0.064), (0.066, -0.02), (0.062, 0.040)], leather(0x6a6a50), 24, tuple(c), raw=False), [ball(c + V((0.030 * math.cos(i * 1.9), 0.030 * math.sin(i * 1.9), 0.040 + 0.012 * (i % 2))), 0.024, bead((0xf4eee8, 0xe0d0d8, 0xd0dce0)[i % 3])) for i in range(6)]); guard = dict(WET, handR=(-0.46, -0.24, 1.26), haftR=(-0.05, -0.22, -1), handL=(0.36, -0.34, 1.16)); return settled(f, guard, trot(guard, handR=(-0.44, -0.22, 1.20)), slung(guard), 1.1, 0.32, 0.18, 1.3, 0.04, 11)


def reef(a, b, c, **k): q = card(a, b, c); return {**q, "who": [(n, p, y, (x * 1.22, d, z)) for n, p, y, (x, d, z) in q["who"]], "team": CARD, "lens": 150, "close": 0.205, "look": (0.0, -0.1, 1.30), "from": (0.0, -8.0, 1.62), **k}
reef_guard.card = reef(dict(handR=(-0.44, -0.36, 1.18), haftR=(-0.25, -0.1, 1), handL=(0.34, -0.36, 0.92), shield=(0, -1, 0.05)), {}, {}, lens=140); coral_spears.card = reef(dict(handR=(-0.44, -0.26, 1.18), haftR=(-0.10, 0.08, 1), handL=(0.32, -0.38, 0.98)), dict(haftR=(-0.08, 0.12, 1)), dict(haftR=(-0.04, 0.12, 1)), close=0.156)
spitters.card = reef(dict(handR=(-0.10, -0.44, 1.26), haftR=(0.35, -0.8, 0.5), handL=(0.10, -0.60, 1.30)), {}, {}); conch_bearers.card = reef(dict(handR=(-0.42, -0.36, 1.16), haftR=(-0.25, -0.1, 1), handL=(0.26, -0.44, 1.26)), {}, {}, look=(0.0, -0.1, 1.38), lens=138); shoalings.card = reef(dict(handR=(-0.46, -0.36, 1.06), haftR=(-0.5, -0.3, 1)), {}, {}, close=0.25, look=(-0.08, -0.1, 0.82), lens=200, **{"from": (0.0, -8.0, 1.10)}); pearl_slingers.card = reef(dict(handR=(-0.44, -0.30, 1.38)), {}, {}, look=(0.0, -0.1, 1.26))
seahorse_riders.card = {**reef({}, {}, {}, lens=150, close=0.165), "look": (0.02, 0, 1.6), "who": [("a", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.02, -1, 0.34), elbowR=(-0.6, 1, 0.1), spine=(5, 0, 4), head=(-3, 0, -14), crane=(4, 0, 8)), 18, (0.02, -0.55, 0)), ("b", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.10, -1, 0.42), elbowR=(-0.6, 1, 0.1), head=(0, 0, 8), crane=(0, 0, 8)), -14, (-0.56, 0.75, 0)), ("c", dict(head=(0, 0, -4)), 30, (0.60, 0.75, 0))]}; geyser_shell.card = {**reef({}, {}, {}, lens=186, close=0.20), "look": (0.04, 0, 1.24), "who": [("a", dict(crew=(0.80, 0.42, -46), head=(-4, 0, 10), load=(0, 0, 0), handR=(-0.36, -0.34, 1.20), handL=(0.30, -0.10, 0.98), beam=(-6, 0, 0)), 78, (-0.22, 0.0, 0)), ("b", dict(crew=(0.12, 1.00, 0), load=(0, 0, 0)), -8, (1.12, 2.6, 0))]}
UNITS = (reef_guard, coral_spears, spitters, seahorse_riders, geyser_shell, conch_bearers, shoalings, pearl_slingers)
