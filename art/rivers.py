"""The water elves: pearl, reed, blue-green silk, polished shell plate. Everything on them has been under water and does not mind."""
from elves import *
from highlands import gown, mantle, soft_head, soft_face
import engines

COOL = dict(LOOK, blush=0.45, fat=0.10, fair=0.8, neck=0.75, cheek=0.86)  # a young one, a lean one with a hard mouth, an old one, a round dark one
FACES = [dict(COOL, skin=0xb68e76, lip=0x94605c, iris=0x3fa0a8, jaw=0.93, chin=0.78, jut=-0.35, nose=0.74, snub=0.5, lips=1.14, eye=1.22, wide=0.95, long=0.91, freckles=0.5, fat=0.30, her=1.0), dict(COOL, skin=0x93735c, lip=0x744c48, iris=0x7fc0b8, age=0.45, frown=0.45, jaw=0.98, chin=0.90, jut=-0.15, nose=1.0, nose_long=0.5, hook=0.5, cheek=0.88, fat=0.15, brow=0.98, wide=0.96, long=0.95, eye=1.10, stubble=0.22, stubble_hex=0x232a2c),
         dict(COOL, skin=0xc49f88, lip=0x9a6c68, iris=0x4f80c0, age=0.58, frown=0.3, nose=0.94, hook=0.4, fat=0.18, jaw=0.95, chin=0.82, jut=-0.25, brow=0.92, cheek=0.88, eye=1.08), dict(COOL, skin=0x6c4c3a, lip=0x643c3a, iris=0x5fc0a0, jaw=0.96, chin=0.84, jut=-0.25, nose=0.98, lips=1.18, fat=0.35, wide=1.02, long=0.93, eye=1.14)]
HAIR = (0x3a5f66, 0x1c2a34, 0xc9d4d4, 0x23423c)
OTHER_HAIR = {"harpooners": (0x3a5f66, 0x5a3a24, 0xb09468, 0x1c1e22), "wave-dancers": (0x9db8a4, 0x1c2a34, 0x4a6a78, 0x6e3226)}  # near by, on cards: else every squad shows the same four elves
SILK = (0x2f6f78, 0x2a5a70, 0x3f7f78, 0x28505e); CARD = 0x2f7fb0; kit.silks |= {*SILK, 0xb9c8c6}
EASY, HOOKED = (20, 34, 26), (28, 48, 34)  # fingers of a hand that holds nothing, and of one that waits for the string


def pearl(hex=0xd6d6d2, rough=0.36, coat=0.12):
    """Mother-of-pearl: pale shell under a film that shines pink and green where the light turns."""
    m = paint(hex, kind="bone", rough=rough); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); [setattr(b.inputs[k], "default_value", x) for k, x in (("Metallic", 0.30), ("Specular IOR Level", 0.7), ("Thin Film Thickness", 430.0), ("Thin Film IOR", 1.65), ("Coat Weight", coat), ("Coat Roughness", 0.25)) if k in b.inputs]; return m
def silver(): return paint(0xa9b0b4, metal=True, rough=0.42)
def face(f, w, long=0.32, braid=False, **k):
    h = soft_head(f, w, long, braid, FACES, OTHER_HAIR.get(kit.cast[1], HAIR) if kit.fine and kit.cast else HAIR, **k); n = len(h.parts); h.shaved(); f.on("head", h.parts[n:]); shirt = paint(0x8a7c62)
    if hasattr(f, "under"):  # the collar of the shirt in the colour of the coat: a pale ring looks like the joint of a doll
        for t in f.ties:
            if t[0].type == "MESH" and t[0].data.materials and t[0].data.materials[0] == shirt: t[0].data.materials[0] = f.under.data.materials[0]
    return h


def scallop(r=0.27, n=11, mat=None, rim=None):
    """A shell for a shield: ribs that fan out from the hinge. Middle at 0, facing -Y."""
    mat = mat or pearl(); rows, k = 12, n * 6; P = []
    for i in range(rows + 1):
        t = i / rows
        for j in range(k + 1): q = math.radians(-118 + 236 * j / k); rib = math.cos(n * 2 * math.pi * j / k); edge = 1 + 0.045 * rib * t; x, z = math.sin(q) * r * 1.02 * t * edge, -0.62 * r + (math.cos(q) * 0.86 + 0.62) * r * 1.08 * t * edge; P.append((x, -0.085 * math.sin(math.pi * min(1, 0.12 + 0.80 * t)) - 0.013 * rib * t, z))
    o = mesh([V(p) for p in P], [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(rows) for j in range(k)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.014; edge = [V(p) + V((0, -0.004, 0)) for p in P[-(k + 1):]]
    return [o, tube(edge, [0.011] * len(edge), rim or paint(TEAM, kind="bone"), seg=8, n=1), tube([(-0.075, -0.02, -0.64 * r), (0, -0.045, -0.70 * r), (0.075, -0.02, -0.64 * r)], [0.022, 0.030, 0.022], rim or paint(TEAM, kind="bone"), seg=12), ball((0, -0.075, -0.45 * r), 0.030, pearl(0xf2f4f6))]


def ample(k):
    """Fuller cheeks and a rounder chin for face `k` on a card, where the light is hard."""
    return dict(fat=FACES[k]["fat"] + 0.18, cheek=0.98, chin=FACES[k]["chin"] + 0.12) if kit.fine else {}


def necklace(f): f.skin(["chest", "neck"], [ball((0.120 * math.sin(q), 0.012 - 0.130 * math.cos(q), 1.448 - 0.062 * math.cos(q)), 0.0105, pearl(0xf2f4f6)) for q in np.linspace(-1.9, 1.9, 25)])


def shell_plate(mat=None):
    """A breastplate in overlapping bands, like the tail of a crayfish."""
    mat = mat or pearl(); out = []
    for i, (z, a, b) in enumerate(((1.00, 0.186, 0.152), (1.07, 0.196, 0.160), (1.14, 0.210, 0.172), (1.21, 0.218, 0.178), (1.28, 0.218, 0.174), (1.345, 0.204, 0.158))): n = 56; ring = lambda k, dz: [V((math.cos(q) * a * k * 1.045, 0.014 + math.sin(q) * b * k * 1.085, z + dz - 0.030 * max(0, -math.sin(q)) ** 4)) for q in (2 * math.pi * j / n for j in range(n))]; out.append(loft([ring(1.030, -0.045), ring(1.036, -0.042), ring(1.012, 0.0), ring(0.985, 0.045)], mat))
    return out


def fin_helm(w=0, mat=None):
    """Smooth pearl with a fin from brow to nape in the side's colour."""
    mat = mat or pearl()
    if kit.fine: return headgear.shell_helm(mat, silver(), seed=w)
    shell = lathe([(0.1, 13.6), (4.2, 13.0), (7.4, 10.6), (8.8, 7.2), (9.0, 4.2), (8.9, 3.0)], mat, 64, (0, 0.6, 0), wobble=lambda q, k: 1.12 if math.sin(q) < 0 else 1.10); shell["room"] = (8.4, 9.2, 0.6, 3.4, 99, 11.0); back = tube([(0, 9.8, 4.0), (0, 11.0, -1), (0, 12.6, -6)], [(8.0, 1.0), (7.2, 0.8), (5.6, 0.5)], mat, seg=24, side=(1, 0, 0)); n = 15; line = [V((0, 0.6 + 11.0 * -math.cos(q), 3.6 + 10.0 * math.sin(q))) for q in np.linspace(0.45, 2.9, n)]
    out = [V((0, 0.6 + 11.0 * -math.cos(q) * (1.0 + 0.36 * math.sin(3.14 * i / (n - 1)) + 0.10 * (i % 2)), 3.6 + 10.0 * math.sin(q) * (1.0 + 0.42 * math.sin(3.14 * i / (n - 1)) + 0.10 * (i % 2)))) for i, q in enumerate(np.linspace(0.45, 2.9, n))]; fin = mesh(line + out, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], paint(TEAM)); fin.modifiers.new("t", "SOLIDIFY").thickness = 0.4
    return [shell, back, fin, tube([(9.0 * math.cos(q), 0.6 + 10.0 * math.sin(q), 3.2) for q in np.linspace(0, 6.283, 50)], [(0.6, 0.3)] * 50, silver(), seg=8, n=1, side=(0, 0, 1)), ball((0, -9.9, 5.6), 1.0, pearl(0xf6f6f2))]


def silk(f, w, hem=0.60, wide=0.97, seed=3, mat=None, buckle=True): coat(f, mat or paint(SILK[w], rough=0.55), hem, wide, seed, fold=1.25, edge=paint(0xb9c8c6)); f.skin(["pelvis", "spine"], *belt(f.rig.skirt_span[0] + 0.005, 0.170, 0.137, silver(), buckle=buckle))


def cloths(f, w, wide=0.10, low=0.46):
    for name, y in (("front", -0.160), ("rear", 0.200)): o, tie = flap(f.rig, name, (0, y, f.rig.skirt_span[0]), wide, low, paint(TEAM), w, rag=0.0); f.by(tie, o)


def slim(f, w, tall=19, top=0.074): trousers(f, paint((0x3f5a60, 0x34484f, 0x46625e, 0x2f4048)[w]), leather(0x54626a), r=(top, 0.065, 0.045), tall=tall, size=0.93)


def carapace(wide=0.25, high=0.47, n=8, mat=None):
    """A tall shield of plates cut from great shells, each laid over the next like the tail of a crayfish; every second one wears the side's colour. Middle at 0, facing -Y."""
    half = lambda z: wide * max(0.0, 1 - abs(z / high) ** 2.6) ** 0.5; mat = mat or pearl(0xcfd6d2); team = paint(TEAM, kind="bone"); out = []; k = 25
    for i in range(n):
        top = high * (1 - 2 * i / n) * 0.985; low = top - high * 2 / n * 1.22; rows = []
        for t in np.linspace(0, 1, 13):
            z = top + (low - top) * t; h = half(max(-high * 0.985, z)); rows.append([V((h * u, -0.095 * (1 - u * u) * (h / wide) ** 0.5 - 0.010 - 0.016 * t - 0.0016 * math.sin(26 * t + 3 * u * u), max(-high, z) - 0.035 * (1 - u * u) * t)) for u in np.linspace(-1, 1, k)])
        o = mesh([p for r in rows for p in r], [(r * k + j, r * k + j + 1, (r + 1) * k + j + 1, (r + 1) * k + j) for r in range(12) for j in range(k - 1)], team if i % 2 else mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.010; out.append(o)
    ring = [V((half(high * math.cos(q)) * (1 if q < math.pi else -1), 0.004, high * 0.985 * math.cos(q))) for q in np.linspace(0, 2 * math.pi, 60)]; return out + [tube(ring, [0.012] * 60, silver(), seg=8, n=1)]


def curved_sword(length=0.62, wide=0.034):
    m = silver(); L = length; line = [(0.016, 0.08), (0.034, 0.35 * L), (0.030, 0.70 * L), (-0.020, 1.05 * L)]; back = [(-0.018, 0.80 * L), (0.002, 0.50 * L), (-0.006, 0.25 * L), (-0.016, 0.08)]; return [plate([(x, z) for x, z in clay.curve(line, 4)] + [(x, z) for x, z in clay.curve(back, 4)], 0.013, m, 0.005), tube([(0, 0, 0.08), (0, 0, -0.085)], [(0.015, 0.013)] * 2, paint(0x3a5a60, kind="leather"), seg=12), ball((0, 0, -0.10), 0.022, pearl(0xf2f4f6)), tube([(0.055, 0, 0.055), (0, 0, 0.075), (-0.055, 0, 0.075)], [0.008, 0.013, 0.007], m, seg=10)]


def river_guard(v):
    """Shields of layered shell that drip even in summer."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.62)); g = f.rig; slim(f, w); silk(f, w, 0.62, 1.0, 3 + w); f.skin(["spine", "chest"], shell_plate()); cloths(f, w); sleeves(f, paint(SILK[w]), 0.94, glove=leather(0x54626a)); shoulders(f, pearl(), 1.10, 3, silver()); [f.on(f"fore{s}", bracer(g, s, pearl(), (0.064, 0.050), (0.34, 0.92), silver())) for s in "LR"]
    h = face(f, w, 0.26); f.on("head", h.add(fin_helm(w))); f.on("handR", held(g, "R", curved_sword(0.66), 1.1)); f.trail = blade_line(g, "R", 0.18, 0.68); f.on("shield", place(carapace(), joint(f, "shield") + V((0, -0.13, 0.02))))
    guard = dict(STAND, handR=(-0.50, -0.20, 1.12), haftR=(-0.55, 0.42, 0.9), handL=(0.20, -0.34, 1.12), shield=(0.12, -1, 0.05)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.slash(guard, 1.05), 0.26, 0.12, 6.0)


def tide_spears(v):
    """They fight in the shallows on purpose, in step with the current."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.74)); g = f.rig; k = (1, 2, 0, 3)[w]; bare(f, FACES[k]["skin"], paint((0x3f5a60, 0x34484f, 0x46625e, 0x2f4048)[w])); silk(f, w, 0.76, 0.95, 5 + w); cloths(f, w, 0.09, 0.50); f.skin(["spine", "chest"], (lambda s: keep(s[2:] + s[:2], len(s) - 2))(shell_plate(pearl(0xa9c4c4)))); sleeves(f, paint(FACES[k]["skin"], kind="skin"), 0.80, skin=FACES[k]["skin"], bare_=True); [f.on(f"fore{s}", bracer(g, s, pearl(), (0.055, 0.044), (0.40, 0.92), silver())) for s in "LR"]
    near = kit.fine and w == 0  # on the card the leader holds the shaft close under the prongs
    if kit.fine: shoulders(f, pearl(), 1.10, 2, silver()); scarf(f, paint(TEAM), (0.108, 0.098), 1.450, w, 0.9, 0.0)
    h = face(f, k, 0.12 if kit.fine and w == 2 else 0.34, w != 2, **ample(k)); f.on("head", h.add(circlet(silver()))); head_ = silver(); f.on("handR", held(g, "R", spear(2.1, head_, paint(0x6a6a56, kind="leather", grain=0.7), blade=0.34, wide=0.034) + [tube([(x * 0.05, 0, 1.18), (x * 0.075, 0, 1.28), (x * 0.045, 0, 1.42)], [0.010, 0.010, 0.002], head_, seg=8) for x in (-1, 1)], 1.1, slide=-0.74 if near else 0.0)); f.trail = blade_line(g, "R", 0.80, 1.42, 1.1); f.thrusts = True
    f.on("shield", place(scallop(0.22), joint(f, "shield") + V((0, -0.12, 0)))); guard = dict(STAND, handR=(-0.42, -0.16, 1.16), haftR=(-0.12, 0.12, 1), handL=(0.20, -0.33, 1.10), shield=(0.14, -1, 0.05)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.thrust(guard, 1.08), 0.30, 0.18, 7.0)


def ice_bows(v):
    """Arrows tipped with ice that never melts."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.58)); g = f.rig; k = (2, 0, 1, 3)[w]; lead = kit.fine and w == 0; open_ = w == 1 or lead; slim(f, w); silk(f, w, 0.60, 0.96, 7 + w, paint((0x9fb4ba, 0x8aa4ac, 0xb0c2c4, 0x7c969e)[w])); cloths(f, w); sleeves(f, paint(SILK[w]), 0.88, skin=FACES[k]["skin"], grip=(1.1 if kit.fine and w else 0.5, 1.25), curl=(None if kit.fine and w else HOOKED, None)); cuffs(f, paint(LINEN), 0.92, "R"); f.on("foreL", bracer(g, "L", silver(), (0.055, 0.043), (0.36, 0.92))); quiver(f, leather(0x4a6068), 0xbfe8ff, 7); cape(f, paint(TEAM), 0.60, 0.23, w); h = face(f, k, 0.34 if open_ else 0, open_, **{**(UNDER if not open_ else {}), **ample(k)}); f.on("head", h.add(circlet(silver()))) if open_ else cloth_hood(f, h, paint((0xa2b2b6, 0, 0x8fa2a8, 0x8496a0)[w]), deep=0.2, stiff=1.2, cape=3, seed=w); lead and scarf(f, paint(0xa2b2b6), (0.118, 0.110), 1.450, 3, 1.5, 0.0)  # the leader's hood lies on the shoulders
    ice = paint(0x9fdcff, glow=1.6); kit.fine and w and f.on("handR", held(g, "R", [tube([(0, 0, -0.42), (0, 0, 0.26)], [0.0055] * 2, paint(0x9a8a68, kind="leather", grain=0.6), seg=8), spike((0, 0, 0.25), (0, 0, 1), 0.10, 0.013, paint(0xa8dcf0, kind="wet")), [tube([(0.012 * math.cos(q), 0.012 * math.sin(q), z) for z in (-0.40, -0.36, -0.28)], [(0.001, 0.004), (0.001, 0.016), (0.001, 0.005)], paint(0xbfe8ff), seg=6, side=(math.cos(q), math.sin(q), 0)) for q in (0, 2.094, 4.189)]], 1.1)); bow(f, 0.72, paint(0xc9d8de, kind="bone", rough=0.25), 0xbfe8ff, curve=0.15, recurve=0.24, thick=1.05); mid = V(g.bones["arrow"][1]); fore = V(g.haft["L"][1]); f.on("arrow", spike(mid + fore * 0.66, fore, 0.15, 0.020, ice)); guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.02), head=(-1, 0, 24), handL=(0.39, -0.33, 1.15), haftL=(0.18, -0.05, 1), handR=(0.10, -0.32, 1.05), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -8), **TRAIL), moves.shoot(guard), 0.26, 0.11, 5.0)


def cuffs(f, mat, r=1.0, hands="LR"):
    """A stiff turned-back cuff over the seam between sleeve and hand."""
    for s in hands: a, b = joint(f, f"fore{s}"), joint(f, f"hand{s}"); f.on(f"fore{s}", tube([a.lerp(b, k) for k in (0.76, 0.80, 0.98, 1.0)], [x * r for x in (0.053, 0.057, 0.054, 0.049)], mat, seg=28, n=2))


def kelpie_riders(v):
    """Water horses with weed in the mane. Only their riders ever get off again."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.74), rig=Mounted(ELF, Steed(HORSE))); f.size = 0.82; g = f.rig; k = (3, 1, 2, 0)[w]; horse(f, (((0x2c4a48, 0x48685f), (0x2a3e4a, 0x445e6a), (0x3a5448, 0x587262), (0x18262a, 0x28403f)) if kit.fine else ((0x24403e, 0x3a5a54), (0x1c2c34, 0x2f4850), (0x2f4a3c, 0x4a6a54), (0x18262a, 0x28403f)))[w], (0x3c4f2c, 0x30493a, 0x4a5a30, 0x28422e)[w], 0.4, 0.94, 0.92, w); tack(f, leather(0x3a4a4c), paint(TEAM), bridle=True, saddle=False); J = g.steed.J; weed = paint(0x46582c, kind="leather", grain=0.6); rnd = random.Random(w)
    for i, t in enumerate(np.linspace(0.05, 0.95, 8)): p = V(J["neck"]).lerp(V(J["poll"]), t) + V((0, 0.10, 0.09)); s = -1 if i % 3 == 0 else 1; f.skin(["trunk", "crest0", "crest1", "muzzle"], tube([p, p + V((s * 0.07, 0.05, 0.03)), p + V((s * 0.13, 0.07, -0.10)), p + V((s * 0.13, 0.08 + rnd.uniform(-0.03, 0.05), -0.30))], [(0.012, 0.004), (0.022, 0.005), (0.026, 0.005), (0.006, 0.003)], weed, seg=8, n=5, side=(0, 1, 0)))
    f.on("muzzle", [ball(V(J["poll"]) + V((x * 0.053, -0.133, -0.083)), 0.0225, paint(0xbff0c0, glow=1.5)) for x in (-1, 1)]); slim(f, w, 31); silk(f, w, 0.78, 0.96, 5 + w, paint(TEAM)); f.skin(["spine", "chest"], shell_plate()); sleeves(f, paint(SILK[w]), 0.90, glove=leather(0x54626a)); cuffs(f, paint(LINEN), 0.94); shoulders(f, pearl(), 0.92, 2, silver()); bare_head = kit.fine and w == 2; h = face(f, k, 0.30, bare_head, **ample(k)); f.on("head", h.add(circlet(silver()) if bare_head else fin_helm(w)))
    f.on("handR", held(g, "R", spear(2.1, silver(), paint(0x5f8078, kind="leather", grain=0.7), blade=0.34, wide=0.036), 1.1)); f.trail = blade_line(g, "R", 0.90, 1.42, 1.1); f.thrusts = True; f.on("shield", place(scallop(0.23), joint(f, "shield") + V((0, -0.12, 0)))); f.moves, f.guard = ride(dict(handR=(-0.40, -0.18, 1.18), haftR=(-0.16, -0.10, 1), handL=(0.24, -0.34, 1.10), shield=(0.6, -1, 0.05), elbowL=(1, 0.4, -0.4), spine=(3, 0, 0)), blow="thrust", stride=0.32); return f


class Spout(Crewed):
    """A machine with one more bone: the water that stands in the air while it shoots. load=(…, how far the jet reaches, …)."""
    def __init__(self, joints, J, wheels): super().__init__(joints, J, wheels); a = np.array(J["load"], float); self.bones["jet"] = ("beam", a, a + (0, 0, 0.2))
    def solve(self, c): out = super().solve(c); k = {**STAND, **c}["load"][1]; R_, p = out["beam"]; B = self.bones; out["jet"] = (R_ * np.array((min(1, k * 1.6), k, min(1, k * 1.6))), p + R_ @ (B["jet"][1] - B["beam"][1])); return out


def jet(at):
    """A column of water that frays into drops."""
    rnd = random.Random(3); c = V(at); core, foam = paint(0x8fc8dc, glow=0.45), paint(0xe4f2f6, glow=0.6); out = [tube([c + V((0, -0.16 * i, 0.012 * i - 0.007 * i * i)) for i in range(8)], [0.085, 0.080, 0.074, 0.070, 0.074, 0.064, 0.044, 0.010], core, seg=14, n=4)]
    for i in range(9): q = 6.283 * i / 9; out.append(tube([c + V((math.cos(q + 2.2 * t) * (0.075 + 0.11 * t * t), -1.24 * t * rnd.uniform(0.92, 1.0), math.sin(q + 2.2 * t) * (0.075 + 0.11 * t * t) + 0.07 * t - 0.32 * t * t)) for t in np.linspace(0, 1, 7)], [0.020, 0.024, 0.022, 0.018, 0.014, 0.009, 0.002], foam, seg=8, n=2))
    return out + [ball(c + V((rnd.gauss(0, 0.10), -rnd.uniform(0.7, 1.45), rnd.gauss(-0.12, 0.09))), rnd.uniform(0.012, 0.030), foam) for _ in range(34)]


def hook_pole(f):
    """On the card the crew has something in the left hand: a pole with an iron hook, for the hose or for the ice."""
    m = iron(); kit.fine and f.on("handL", held(f.rig, "L", [tube([(0, 0, -0.95), (0, 0, 0.72)], [0.016, 0.014], paint(0x7a6a50, kind="leather", grain=0.9), seg=12), tube([(0, 0, 0.66), (0, 0, 0.78)], [0.020, 0.018], m, seg=12), spike((0, 0, 0.77), (0, 0, 1), 0.13, 0.012, m), tube([(0, 0, 0.74), (0.05, 0, 0.80), (0.085, 0, 0.76), (0.080, 0, 0.69)], [0.011, 0.010, 0.008, 0.002], m, seg=8, n=5)], 1.2))


def afoot(f, w):
    """The mates of a crew stand on the card without machines of their own."""
    if kit.fine and w >= 2:
        g = f.rig; whole = g.solve; gone = {"frame", "post", "beam", "load", "jet", "mate", *g.wheels}; g.solve = lambda c: {n: (v[0] * 0, v[1]) if n in gone else v for n, v in whole(c).items()}
    return f


def spout_cannon(v):
    """A silver throat on a wagon that throws a column of river at walls."""
    w = "abcd".index(v); J = dict(pivot=(0, 0.0, 0.74), post=(0, 0.3, 0.4), load=(0, -0.92, 0.86)); C = {n: (x * 0.42, y, 0.28) for n, x, y in (("wheelFL", 1, -0.36), ("wheelFR", -1, -0.36), ("wheelBL", 1, 0.52), ("wheelBR", -1, 0.52))}; g = Spout(ELF, J, C); f = person(ELF, (1.00, 0.56), rig=g); f.size = 0.90; m, sh = silver(), pearl(); wood = paint(0x6a7f7c, kind="leather", grain=0.8); water = paint(0x2f6f88, kind="wet", glow=0.06); team = paint(TEAM)
    f.on("frame", box((0.52, 1.20, 0.10), (0, 0.10, 0.40), wood, 0.02), [tube([(-0.44, y, 0.28), (0.44, y, 0.28)], [0.026] * 2, m, seg=10, n=1) for y in (-0.36, 0.52)], [tube([(x * 0.27, -0.50, 0.46), (x * 0.27, 0.70, 0.46)], [0.024] * 2, sh, seg=10) for x in (-1, 1)], lathe([(0.0, -0.17), (0.17, -0.16), (0.235, -0.04), (0.235, 0.08), (0.17, 0.20), (0.05, 0.24), (0.0, 0.24)], paint(0x6a5a44, kind="leather", grain=0.9), 40, (0, 0.40, 0.62), raw=False), [tube([(r * math.cos(q), 0.40 + r * math.sin(q), z) for q in np.linspace(0, 6.283, 40)], [(0.016, 0.006)] * 40, m, seg=8, n=1, side=(0, 0, 1)) for r, z in ((0.222, 0.545), (0.226, 0.735))], tube([(0.236 * math.cos(q), 0.40 + 0.236 * math.sin(q), 0.64) for q in np.linspace(0, 6.283, 40)], [(0.050, 0.008)] * 40, team, seg=8, n=1, side=(0, 0, 1)), [tube([(x * 0.14, -0.02, 0.44), (x * 0.13, 0.0, 0.76)], [0.034, 0.030], m, seg=12) for x in (-1, 1)])
    neck_ = [(0, 0.34, 0.76), (0, 0.18, 0.86), (0, 0.0, 0.78), (0, -0.26, 0.74), (0, -0.55, 0.80), (0, -0.80, 0.86)]; f.on("beam", tube(neck_, [0.070, 0.075, 0.085, 0.078, 0.090, 0.150], m, seg=28, n=8, round_ends=False), [tube([V((math.cos(q) * r, y, z + math.sin(q) * r)) for q in np.linspace(0, 6.283, 30)], [0.013] * 30, sh, seg=8, n=1) for y, z, r in ((-0.05, 0.766, 0.086), (-0.30, 0.745, 0.083), (-0.79, 0.857, 0.148))], ball((0, -0.785, 0.857), (0.125, 0.02, 0.125), paint(0x0c1a20)))
    f.on("frame", box((0.44, 0.32, 0.045), (0, 0.90, 0.15), wood, 0.012), [tube([(x * 0.19, 0.66, 0.38), (x * 0.19, 0.75, 0.18), (x * 0.19, 1.04, 0.145)], [0.018] * 3, m, seg=8, n=4) for x in (-1, 1)], tube([(0, 0.44, 0.84), (0, 0.50, 1.08)], [0.022, 0.018], m, seg=12), aim(R.flat([tube([(0.130 * math.cos(q), 0.130 * math.sin(q), 0) for q in np.linspace(0, 6.283, 34)], [0.014] * 34, sh, seg=10, n=1), [tube([(0, 0, 0), (0.130 * math.cos(q), 0.130 * math.sin(q), 0)], [0.012, 0.009], m, seg=8, n=1) for q in np.linspace(0, 6.283, 6)[:-1]], ball((0, 0, 0.004), (0.028, 0.028, 0.020), m)]), (0, 0.505, 1.095), (0, 0.55, 0.85)))  # a step at the back for the one who opens the valve
    f.on("load", ball((0, -0.765, 0.850), (0.118, 0.012, 0.118), water))
    for n, c in C.items(): f.on(n, wheel(0.28, 0.050, 8, c))
    engines.enlarge(f, 1.15); up, *at = g.bones["jet"]; g.bones["jet"] = (up, *(q * 1.15 for q in at)); k = (0, 2, 1, 3)[w]; slim(f, w); silk(f, w, 0.58, 0.97, 4 + w, paint(TEAM)); cloths(f, w); sleeves(f, paint(SILK[w]), 0.90, skin=FACES[k]["skin"], to=0.72, curl=(EASY, None if kit.fine else EASY)); hook_pole(f); h = face(f, k, 0.32, True); f.on("head", h.add(circlet(silver()))); x = 0.90 if w % 2 == 0 else -0.90; guard = dict(STAND, handR=(-0.32, -0.26, 1.06), haftR=(-0.2, -1, 0.1), handL=(0.32, -0.26, 1.06), haftL=(0.2, -1, 0.1), spine=(3, 0, 0)); serve(f, guard, (x, 0.44, -34 if x > 0 else 34), (0, 1.30, 0), 0.0, -7.0, 0.20); f.on("jet", jet(J["load"])); calm = f.moves["attack"]
    j = (k + 2) % 4; o_ = person(ELF, (1.00, 0.66)); slim(o_, (w + 2) % 4); silk(o_, (w + 1) % 4, 0.68, 0.97, 9 + w); cloths(o_, w + 1, 0.11, 0.36); sleeves(o_, paint(SILK[(w + 1) % 4]), 0.90, skin=FACES[j]["skin"], to=0.72, grip=(1.0, 1.0)); h2 = face(o_, j, 0.30, True); o_.on("head", h2.add(circlet(silver())))
    def wheel_(a, **k): a = math.radians(a); x, y = 0.14 * math.cos(a), 0.14 * math.sin(a); return dict(handR=(-x, -0.46 - y, 1.06), handL=(x, -0.46 + y, 1.06), **k)  # both hands on the rim of the valve, turned by `a`
    valve = dict(handR=(-0.14, -0.46, 1.06), handL=(0.14, -0.46, 1.06), haftR=(0.3, -1, 0.3), haftL=(-0.3, -1, 0.3), elbowR=(-1, 0.3, -0.3), elbowL=(1, 0.3, -0.3), spine=(7, 0, 0), head=(-4, 0, -14), footL=(0.09, -0.05, 0), footR=(-0.09, 0.06, 0))
    if kit.fine: valve.update(handR=(-0.15, -0.41, 1.13), handL=(0.15, -0.41, 1.13))  # near by the fists close on the rim, not under it
    engines.mate(f, o_, valve, (0, 1.06, 0.20), attack=moves.keys(valve, (0, {}), (1 / 8, wheel_(-30, root=(0, 0.02, -0.08), spine=(12, 0, -10))), (3 / 8, wheel_(-55, root=(0, 0.04, -0.14), spine=(20, 0, -20), head=(-14, 0, -4))), (4 / 8, wheel_(45, root=(0.03, -0.06, -0.10), spine=(26, 0, 22), head=(-20, 0, -26), footR=(-0.09, 0.20, 0))), (5 / 8, wheel_(60, root=(0.03, -0.05, -0.12), spine=(28, 0, 26), head=(-22, 0, -30), footR=(-0.09, 0.20, 0))), (6 / 8, wheel_(10, root=(0, 0, -0.06), spine=(14, 0, 6))), (1, {})))
    def spout(t): c = calm(t); u = t * 8; return {**c, "load": (float(u < 3.6 or u > 6.8), float(np.interp(u, (3.5, 4, 5, 5.8), (0, 0.85, 1.0, 0))), 0)}
    f.moves["attack"] = spout; return afoot(engines.heave(f), w)


def robe(f, mat, edge=None, low=0.14, seed=3, wide=1.0):
    """A long wide coat to the ankles; the tidefolk wear it."""
    coat(f, mat, low, wide, seed, fold=1.4, edge=edge)


def coral(hex=0x93483c):
    """A crown of red coral: crooked twigs that fork."""
    m = paint(hex, kind="bone", grain=0.5); rnd = random.Random(4); out = []
    for q in (-1.25, -0.75, -0.3, 0.3, 0.75, 1.25):
        p = V((8.2 * math.sin(q), 0.4 - 9.4 * math.cos(q), 6.6)); d = V((0.35 * math.sin(q), -0.12 * math.cos(q), 1)); l = 6.4 - 2.6 * abs(abs(q) - 0.75); a = p + d * l * 0.5 + V((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.4, 0.4), 0)); out.append(tube([p, a, p + d * l], [0.62, 0.44, 0.14], m, seg=10, n=4))
        for x in (-1, 1): e = a + V((x * 1.5, rnd.uniform(-0.5, 0.6), rnd.uniform(1.4, 2.4))); out.append(tube([a - d * 0.6, a.lerp(e, 0.6) + V((x * 0.25, 0, -0.2)), e], [0.50, 0.42, 0.16], m, seg=8, n=3))
    return out


def tide_singers(v):
    """Three voices in long blue coats. Soldiers near them forget to be tired."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.37)); g = f.rig; k = (2, 3, 0, 1)[w]; slim(f, w, 24, top=0.072); gown(f, paint(TEAM), 0.38, 0.98, 3 + w, 1.4, paint(0xd9e4e4)); f.skin(["pelvis", "spine"], *belt(1.005, 0.172, 0.139, silver())); f.skin(["chest"], [tube([(0.155 * math.sin(q) * k_, 0.02 - 0.135 * math.cos(q) * k_, z - 0.05 * math.cos(q)) for q in np.linspace(0, 6.283, 34)], [r] * 34, m, seg=10, n=1, side=(0, 0, 1)) for k_, z, r, m in ((1.05, 1.418, (0.017, 0.012), paint(0xd9e4e4)), (1.12, 1.375, 0.010, pearl(0xf4f4f0)), (1.22, 1.335, 0.010, pearl(0xf4f4f0)))]); sleeves(f, paint(SILK[w]), 1.02, skin=FACES[k]["skin"], to=0.86, curl=(EASY, None))
    h = face(f, k, 0.44, False); f.on("head", h.add(circlet(silver())), h.add(coral()))
    top = lambda z: [tube([(0.0, 0, z), (0.07, 0, z + 0.06), (0.09, 0, z + 0.15), (0.02, 0, z + 0.22), (-0.05, 0, z + 0.17), (-0.03, 0, z + 0.10), (0.02, 0, z + 0.12)], [0.018, 0.020, 0.020, 0.017, 0.014, 0.010, 0.006], silver(), seg=10, n=6), ball((0.012, 0, z + 0.145), 0.030, paint(0x9fe8ff, glow=2.5))]
    f.on("handL", held(g, "L", staff(1.65, paint(0x8fa8a4, kind="leather", grain=0.6), top), 1.2)); spark(f, 0x8fe4ff, 1.0); guard = dict(STAND, handR=(-0.28, -0.36, 1.18), haftR=(-0.6, -0.2, 0.7), handL=(0.38, -0.26, 1.14), haftL=(0.05, 0.02, 1), draw=(0, 0, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.cast(guard), 0.20, 0.08, 4.0)


def wave_dancers(v):
    """Two short sabres and a style with no still moment in it."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.72)); g = f.rig; k = (3, 0, 2, 1)[w]; trousers(f, paint(SILK[w]), paint(FACES[k]["skin"], kind="skin"), r=(0.058, 0.062, 0.046), tall=5, size=0.86, wrap=paint(0x7d7350)); silk(f, w, 0.74, 0.95, 9 + w, paint((TEAM, 0x2a5a70, 0xb4c2c0, TEAM)[w]) if kit.fine else paint(TEAM), not kit.fine); kit.fine and necklace(f); sleeves(f, paint(FACES[k]["skin"], kind="skin"), 0.80, skin=FACES[k]["skin"], bare_=True); [f.on(f"fore{s}", bracer(g, s, silver(), (0.052, 0.041), (0.45, 0.92))) for s in "LR"]
    for x in (-1, 1): a = V((x * 0.15, 0.06, 1.00)); g.hang(f"sash{x}", "pelvis", tuple(a), (x * 0.28, 0.24, 0.48), 15, 2.8, 0.3); f.by(lambda P, n=f"sash{x}", z=a.z: (lambda q: {"pelvis": 1 - q, n: q})(np.clip((z - P[:, 2]) / 0.12, 0, 1)), tube([a, a + V((x * 0.05, 0.08, -0.16)), a + V((x * 0.09, 0.14, -0.36)), a + V((x * 0.13, 0.18, -0.54))], [(0.010, 0.030), (0.008, 0.055), (0.007, 0.070), (0.005, 0.080)], paint(TEAM), seg=14, side=(0, 1, 0.3)))
    f.skin(["pelvis", "spine"], tube([(0.170 * math.cos(q), 0.02 + 0.140 * math.sin(q), 1.015 + 0.012 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 40)], [(0.050, 0.014)] * 40, paint(TEAM), seg=10, n=1, side=(0, 0, 1))); [f.on(f"hand{s}", held(g, s, curved_sword(0.54), 1.05)) for s in "LR"]; h = face(f, k, 0.38, True, **ample(k)); f.on("head", h.add(circlet(silver()))); f.trail = blade_line(g, "R", 0.14, 0.58); f.skin(["chest", "spine"], sash([(0.16, 0.12, 1.38), (0.175, 0.0, 1.425), (0.12, -0.140, 1.35), (0.0, -0.172, 1.21), (-0.12, -0.140, 1.08), (-0.17, -0.02, 1.02)], 0.050, paint(TEAM if kit.fine and w in (1, 2) else SILK[(w + 2) % 4]), w)); f.on("chest", ball((0.115, -0.165, 1.345), 0.020, pearl(0xf2f4f6)))
    guard = dict(STAND, spine=(5, 0, -10), hips=(0, 0, -18), root=(0, 0, -0.06), handR=(-0.36, -0.30, 1.14), haftR=(-0.95, -0.25, 0.4), handL=(0.30, -0.28, 1.28), haftL=(0.9, -0.3, 0.35), footR=(-0.06, 0.18, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -6), handR=(-0.42, 0.02, 1.06), handL=(0.42, 0.02, 1.06)), moves.dance(guard, 1.05), 0.36, 0.18, 14.0)


def harpooners(v):
    """Barbed spears on a line, made for sharks, handy for knights."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.66)); g = f.rig; k = (1, 3, 2, 0)[w]; slim(f, w, 21); coat(f, leather((0x55656a, 0x465458, 0x647478, 0x3a464a)[w]), 0.66, 1.0, 11 + w); f.skin(["pelvis", "spine"], *belt(1.005, 0.176, 0.142, leather(0x3a3028))); f.skin(["chest"], sash([V((-0.17, -0.10, 1.41)), V((-0.02, -0.175, 1.24)), V((0.16, -0.13, 1.05))], 0.060, paint(TEAM), w)); cloths(f, w, 0.09, 0.36); sleeves(f, paint(FACES[k]["skin"], kind="skin"), 0.86, skin=FACES[k]["skin"], bare_=True); [f.on(f"fore{s}", bracer(g, s, leather(0x3a3028), (0.060, 0.047), (0.34, 0.92), silver())) for s in "LR"]
    h = face(f, k, 0.26, True); f.on("head", h.add(tube([(7.9 * math.cos(q), 0.6 + 9.6 * math.sin(q), 5.2) for q in np.linspace(0, 6.283, 40)], [(1.3, 0.4)] * 40, paint(TEAM), seg=8, n=1, side=(0, 0, 1))))
    barb = lambda: spear(1.75, silver(), paint(0x8a7a5a, kind="leather", grain=0.8), blade=0.24, wide=0.030, low=0.50) + [tube([(x * 0.004, 0, 1.03), (x * 0.045, 0, 0.94)], [0.009, 0.002], silver(), seg=8) for x in (-1, 1)]; loose_spear(f, barb()); f.on("handL", held(g, "L", [tube([(0.095 - (0.095 + 0.004 * i) * math.cos(q), 0.010 * i - 0.02, (0.115 + 0.005 * i) * math.sin(q)) for q in np.linspace(0, 6.283, 26)], [0.0075] * 26, paint(0xc0b48c, kind="leather", grain=0.8), seg=6, n=1) for i in range(5)], 1.2)); f.on("chest", *[place(o, (x, 0.19, 1.10), (0, 14, 0), 0.9) for x in (0.05, 0.12) for o in barb()]); c = joint(f, "pelvis") + V((-0.185, 0.02, -0.02)); f.on("pelvis", [tube([c + V((0.012 * i - 0.02, 0.075 * math.cos(q) * (1 - 0.05 * i), 0.085 * math.sin(q))) for q in np.linspace(0, 6.283, 20)], [0.009] * 20, paint(0xc0b48c, kind="leather", grain=0.8), seg=6, n=1) for i in range(5)])
    guard = dict(STAND, handR=(-0.42, -0.14, 1.12), haftR=(-0.14, 0.05, 1), handL=(0.32, -0.28, 1.06), haftL=(0.1, -1, 0.1)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.hurl(guard), 0.28, 0.13, 9.0)


def sea(a, b, c, **k): return card(a, b, c, **{"team": CARD, "look": (0.02, 0, 1.53), **k})
away = dict(haftR=(0.05, 0.10, 1)); rest = dict(handL=(0.36, -0.30, 1.12), haftL=(-0.06, 0.12, 1), handR=(-0.26, -0.24, 0.98), draw=(0, 0, 0))
river_guard.card = sea(dict(handR=(-0.40, -0.30, 1.08), haftR=(-0.62, -0.12, 1), handL=(0.30, -0.34, 0.92), shield=(0, -1, 0.05)), {}, {}); tide_spears.card = sea(dict(handR=(-0.40, -0.28, 1.14), haftR=(-0.32, -0.10, 1), handL=(0.28, -0.32, 0.96)), away, away); ice_bows.card = card_(moves.DRAWN, dict(rest, haftR=(0.3, -1, -0.3)), dict(rest, handL=(0.38, -0.22, 1.05), haftR=(0.3, -1, -0.3)), 40); ice_bows.card["team"] = CARD; ice_bows.card["who"][2] = (*ice_bows.card["who"][2][:3], (0.68, 0.45, 0))  # clear of the leader's bow
tide_singers.card = sea(dict(handL=(0.36, -0.30, 1.00), handR=(-0.24, -0.40, 1.18), draw=(0, 1, 0)), *[dict(draw=(0, 0, 0), handR=(-0.24, -0.16, 0.92), handL=(0.42, -0.20, 0.90))] * 2); wave_dancers.card = sea(dict(handR=(-0.50, -0.24, 1.34), haftR=(-0.42, -0.08, 1), handL=(0.18, -0.40, 1.08), haftL=(-0.90, -0.30, 0.30)), dict(handR=(-0.40, -0.10, 0.92), haftR=(-0.3, -0.9, 0.1), handL=(0.32, -0.26, 1.16), haftL=(0.12, -0.05, 1)), dict(handL=(0.36, -0.20, 1.18), haftL=(0.35, 0.50, 0.80), handR=(-0.36, -0.10, 0.90), haftR=(0, -1, -0.1))); harpooners.card = sea(dict(handR=(-0.36, -0.28, 1.06), haftR=(-0.50, -1, 0.62), elbowR=(-1, 0.5, 0.1)), away, away)
kelpie_riders.card = {**sea({}, {}, {}, lens=158), "close": 0.22, "look": (0.02, 0, 1.64), "who": [("a", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.35, -1, 0.50), elbowR=(-0.6, 1, 0.1), spine=(5, 0, 4), head=(-3, 0, -14), crane=(8, 0, 26)), 18, (0.02, -0.55, 0)), ("b", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.10, -1, 0.42), elbowR=(-0.6, 1, 0.1), head=(0, 0, 8), crane=(0, 0, 8)), -14, (-0.52, 0.75, 0)), ("c", dict(head=(0, 0, -4), haftR=(-0.30, -1, 0.6)), 30, (0.56, 0.75, 0))]}
spout_cannon.card = {**sea({}, {}, {}, lens=116), "close": 0.18, "look": (0.0, 0, 1.0), "who": [("a", dict(crew=(0.60, -0.12, -14), draw=(0, 1, 0), handR=(-0.38, -0.20, 1.06), haftR=(0, -1, 0.1), elbowR=(-1, 0.4, 0.1), handL=(0.32, -0.26, 1.08), haftL=(0.10, 0.02, 1), head=(-1, 0, 4)), 30, (-0.24, 0, 0))]}
UNITS = (river_guard, tide_spears, ice_bows, kelpie_riders, spout_cannon, tide_singers, wave_dancers, harpooners)
