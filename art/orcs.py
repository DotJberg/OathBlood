"""Orcs and goblins: muscle, hide, fur, bone and other people's iron."""
from humans import *


def shade(hex, k):
    """Lighter, or with a negative `k` darker."""
    return sum(max(0, min(255, int((hex >> n & 255) * (1 + k)))) << n for n in (16, 8, 0))


def rough_skin(f, bones, pelt, hex, seed):
    """Warts and coarse hair on a hide, for portraits: on the board both are too fine to see."""
    if not kit.fine: return
    rnd = np.random.default_rng(seed + 40); P, N = (np.array([getattr(p, k)[:] for p in pelt.data.vertices]) for k in ("co", "normal")); back = np.clip(0.5 + N[:, 1], 0.12, 1) * (P[:, 2] > 0.9); pick = rnd.choice(len(P), 150, replace=False, p=back / back.sum()); dark = paint(sum(int((hex >> n & 255) * 0.80) << n for n in (16, 8, 0)), kind="skin", grain=1.0)
    f.skin(bones, [ball(tuple(P[i] - N[i] * 0.001), r, dark) for i in pick for r in (float(rnd.choice((0.0035, 0.005, 0.0085), p=(0.6, 0.3, 0.1))),)])
    f.skin(bones, fur(pelt, hair_paint(0x2a2218), 7000, 0.034, flow=(0, 0.2, -1), lift=0.35, thick=0.0011, where=lambda p, n: np.clip(n[:, 1] + 0.1, 0, 1) * (np.abs(p[:, 0]) > 0.24) + 0.8 * (np.abs(p[:, 0]) > 0.60) + 0.5 * (np.abs(p[:, 0]) < 0.13) * (n[:, 1] < -0.5) * (p[:, 2] > 1.12), clump=0.4, group=8, curl=0.25, seed=seed), whole=True)


def teeth(h, gape, seed=0, wide=2.1, hex=0xcfc09a):
    """Two rows of bad teeth behind open lips."""
    rnd = random.Random(seed); old = paint(hex, kind="bone")
    for up, half, n, z in ((1, wide, 8, -5.95), (-1, wide * 0.72, 6, -6.75 - gape)):
        for x in np.linspace(-half, half, n):
            x += rnd.uniform(-0.14, 0.14); long = rnd.choice((0.55, 0.85, 1.05, 1.15, 1.35))
            if rnd.random() > 0.14: h.add(spike((x, (-8.95 if up > 0 else -8.85) + 0.17 * x * x, z), (rnd.uniform(-0.16, 0.16), -0.1, -up), long, rnd.uniform(0.24, 0.36), old))


def back_cloth(mat, seed=0, side=0):
    """A torn cloth over the shoulders and the back, down to the belt. An orc stoops, so from above his back is most of him: there the side's colour is seen. `side` 1 or 2: over one shoulder only."""
    rnd = random.Random(seed + 11); n, m = 9, 17; P = []
    for i in range(n):
        t = i / (n - 1); z = 1.50 - 0.54 * t; over = max(0, 1 - t * 3.2); rx = 0.315 + 0.02 * math.sin(math.pi * t) + 0.075 * over; ry = 0.225 + 0.05 * math.sin(math.pi * min(1, t * 1.3)) + 0.085 * over  # at the top it lies over the fur of the shoulders
        for j in range(m): q = (-1.30, -1.30, -0.30)[side] + (2.60, 1.60, 1.60)[side] * j / (m - 1); torn = 0.07 * t * t * (math.sin(j * 2.1 + seed) + rnd.uniform(-0.6, 0.6)); P.append(V((rx * math.sin(q), 0.03 + ry * math.cos(q) + 0.006 * math.sin(j * 1.7 + i), z + torn)))
    o = mesh(P, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012; return o


def orc(v, face=None, belt_skull=False, sash_=True, fur=True, iron_shoulder=True, grips=(1.7, 0.9), knot=True, hides=(0x57402c, 0x4a2f1c), look=None, rig=None, back=True, rags="L"):
    """An orc without a weapon: hide trousers, fur boots, cloth at the belt, and what else is wanted. `face`: which of the four faces, else the variant's own."""
    J = dict(R.BROAD); g = rig or Biped(J); k_ = "abcd".index(v); w = k_ if face is None else face; green = (0x9cab7e, 0xa2a672, 0x8fa386, 0x9cab7e)[w]; green = shade(green, (sum(hides) % 7 - 3) * 0.045); skin = paint(green, kind="skin", rough=0.68, grain=0.85); iron_ = paint(0x7d828b, metal=True); cloth = paint(TEAM); hide = leather(hides[0]); strap = leather(hides[1]); bone = paint(0xddd0b0, kind="bone")
    g.fat.update(pelvis=2.6, spine=2.7, chest=2.9, neck=1.7); f = Body(g); at = lambda n: V(g.bones[n][1])
    trunk_ = ["pelvis", "spine", "chest", "neck", "armL", "foreL", "armR", "foreR"]; pelt = f.skin(trunk_, body(heads.brute, "brute", J, skin, ((-0.95, -0.34, 0.62), (0.95, 0.30, 1.62)), 0.010, belly=(1.0, 1.08, 0.94, 1.0)[w])); rough_skin(f, trunk_, pelt, green, w)
    # Trousers of hide, fur boots, straps
    for s, x in (("L", 1), ("R", -1)):
        hip, knee, ankle = at(f"thigh{s}"), at(f"shin{s}"), at(f"foot{s}")
        legs = draped([(0.80, 0.150, 0.165, 0, 0.3), (0.66, 0.146, 0.155, 0, 0.8), (0.50, 0.122, 0.130, 0, 1.2), (0.40, 0.112, 0.118, 0, 1.6), (0.27, 0.098, 0.102, 0, 1.2)], hide, 60, 3 + w, 0.055, 5, 0.012)
        for p in legs.data.vertices: k = min(1, max(0, (hip.z - p.co.z) / (hip.z - knee.z))); c = hip.lerp(knee, k) if p.co.z > knee.z else knee.lerp(ankle, (knee.z - p.co.z) / (knee.z - ankle.z)); p.co.x += c.x; p.co.y += c.y
        f.skin(["pelvis", f"thigh{s}", f"shin{s}"], legs)
        shoe, under = boots(g, s, leather(0x3d2c20), 1.28, 15); f.skin([f"shin{s}", f"foot{s}"], shoe, sharp=8); f.on(f"foot{s}", under)
        c = ankle.lerp(knee, 0.42); f.on(f"shin{s}", ruff([c + V((0.098 * math.cos(q), 0.102 * math.sin(q), 0)) for q in np.linspace(0, 6.28, 12)], [0.024] * 12, (0x5a4431, 0x3f2f23), 9000, 0.105, (0, 0, -1), 6), wraps(g, f"shin{s}", (0.108, 0.092), (0.55, 0.86), strap, 3))
    f.skin(["pelvis", "spine"], *belt(0.80, 0.262, 0.215, strap, 0.03, 0.085, False)); f.on("pelvis", small_skull((0, -0.222, 0.800), (-6, 0, 0), 0.0105) if belt_skull else [], [ball((0.262 * 1.07 * math.sin(q), 0.03 - 0.215 * 1.07 * math.cos(q), 0.80), 0.013, iron_) for q in (-1.0, -0.6, 0.6, 1.0, 1.5, -1.5)])
    for name, y, wide, low in (("flapF", -0.215, 0.135, 0.36), ("flapB", 0.270, 0.150, 0.34)): o, tie = flap(g, name, (0, y, 0.775), wide, low, cloth, len(name) + w); f.by(tie, o)
    f.on("pelvis", pouch((0.235, -0.06, 0.78), None, 1.15))
    # A sash and strap over the chest, a hide shoulder on the weapon side, fur round the neck
    path = [(0.24, 0.20, 1.36), (0.27, 0.02, 1.445), (0.21, -0.185, 1.33), (0.10, -0.272, 1.20), (-0.06, -0.262, 1.05), (-0.20, -0.195, 0.93), (-0.295, -0.02, 0.86), (-0.22, 0.19, 0.88)]
    if sash_: f.skin(["spine", "chest"], sash(path, 0.110, cloth, w))
    collar = [(0.27 * math.sin(q), 0.03 - (0.215 if math.cos(q) > 0 else 0.17) * math.cos(q), 1.415 - 0.095 * math.cos(q) - 0.01 * abs(math.sin(q))) for q in np.linspace(0, 6.283, 20)]
    if fur: f.skin(["chest"], ruff(collar, [0.036] * 20, ((0x6a5238, 0x453427), (0x5d5046, 0x3a322c), (0x6a4a2c, 0x3f2a1a), (0x4a3828, 0x2f241c))[w], 20000, 0.085, lambda p: np.stack([p[:, 0] * 2.4, (p[:, 1] - 0.03) * 2.4, 0 * p[:, 0] - 0.75], 1), 4, lift=0.45))
    if back: f.skin(["spine", "chest"], back_cloth(cloth, w, 0 if back is True else back))
    if iron_shoulder: cap, low = pauldron(g, "R", paint(TEAM, kind="leather", grain=0.9), 1.70, 2); f.by(lambda P: {"chest": 0.4 + 0 * P[:, 0], "armR": 0.6 + 0 * P[:, 0]}, cap); f.on("armR", low)
    for s_ in rags: f.on(f"arm{s_}", wraps(g, f"arm{s_}", (0.112, 0.104), (0.30, 0.62), cloth, 3, 0.034))  # a rag of the side's colour round the free arm: from above the shoulders are most of an orc
    for s in "LR": f.on(f"fore{s}", bracer(g, s, hide if s == "R" else strap, (0.108, 0.076), (0.36, 0.92), iron_)); f.on(f"hand{s}", hand(g, s, None, grips["RL".index(s)], size=1.36, thick=1.12, hex=green))
    # Head
    kin = sum(hides) % 9973 + 7 * w; rnd = random.Random(kin); vary = lambda d: {**d, **{k: d.get(k, heads.ORC[k]) + rnd.uniform(-a, a) for k, a in (("jaw", 0.12), ("chin", 0.22), ("brow", 0.12), ("nose", 0.32), ("nose_long", 0.55), ("cheek", 0.18), ("ear", 0.16), ("fat", 0.35))}, "hook": rnd.uniform(0, 1.0), "age": rnd.uniform(0.6, 1.1)}; gape = (1.7, 0.0, 1.1, 0.5)[kin % 4]; wild = dict(mouth=gape, snarl=0.9 if gape else 0.55, slant=0.9, frown=1.4, lid=0.27)
    looks = [dict(age=0.9, lid=0.22, eye=1.04, skin=green, scar=2), dict(age=0.6, brow=1.4, nose=1.6, jaw=1.28, chin=1.15, cheek=1.25, mouth=0.8, skin=green, scar=3, iris=0xd8601e), dict(brow=1.25, chin=1.45, jaw=1.34, nose=1.65, ear=0.75, fat=0.5, skin=green, iris=0xc8a01a), dict(skin=green)][w]; looks = {**vary(looks), **wild}; tusk = (1.0, 1.35, 0.72, 1.0)[w] * rnd.uniform(0.8, 1.25); gape = {**looks, **(look or {})}["mouth"]; pattern = (kin // 3) % 6
    def war_paint(P):
        x, z = P[:, 0], P[:, 2]; wob = 0.35 * np.sin(x * 2.3) + 0.2 * np.sin(z * 5); on = lambda d, soft=2.5: np.clip(d * soft, 0, 1)
        shape = (on(1.35 - np.abs(z + 0.3 + wob * 0.6)), on(x - 0.4 - 0.5 * wob) * (z < 3.5), on(0.9 - np.abs(z + 8.6 + wob * 0.5)) + on(0.55 - np.abs(np.abs(x) - 3.4 - 0.2 * wob)) * (z > 2.6) * (z < 6.5), on(0.8 - np.abs(z + 0.3)), on(0.55 - np.abs(np.abs(x) - 2.2 - 0.25 * (z + 3))) * (z < -1.2) + on(0.55 - np.abs(np.abs(x) - 4.2 - 0.1 * (z + 3))) * (z < -1.0), on(1.5 - np.hypot(np.abs(x) - 3.2, (z - 0.2) * 0.8)) + on(0.4 - np.abs(x)) * (z > 1.5))[pattern]
        worn = np.clip(0.78 + 0.45 * np.sin(x * 2.3 + z * 1.3) + 0.40 * np.sin(x * 4.3 - z * 3.1 + 2 * np.sin(z * 1.1)) + 0.25 * np.sin(z * 6 + 3 * np.sin(x * 1.9)), 0, 1); lids = np.exp(-(((np.abs(x) - 3.25) / 1.25) ** 2 + (z / 0.75) ** 2) ** 2)  # rubbed off by sweat, and round the eyes
        return np.clip(shape, 0, 1) * (P[:, 1] < -3.5) * worn * (1 - lids)
    h = Head({**heads.ORC, **looks, **(look or {})}, at("head") + V((0, -0.060, 0.105)), 0.0180, mark=war_paint, rough=0.5); h.brows(0x1c1a12, 0.8); h.lashes()
    for x in (-1, 1): z = -7.5 - 0.75 * gape; h.add(tube([(2.35 * x, -9.4, z), (2.75 * x, -10.7, z + 1.4 * tusk), (2.70 * x, -11.1, z + 3.4 * tusk)], [0.62, 0.50, 0.05], bone, seg=14, n=5))
    if gape: teeth(h, gape, kin)
    if rnd.random() < 0.4: h.beard(0x3a2c1e, 3.2, only="chin", count=9000, curl=0.2, clump=0.8)
    for t in ((9.6, 3.2, 0.1), (10.6, 3.6, 0.9))[:1 + (w == 0)]: x = (-1, 1)[w % 2]; h.add(tube([(x * t[0], t[1] - 1.1 + 0.9 * math.cos(q), t[2] - 0.9 + 0.9 * math.sin(q)) for q in np.linspace(0, 6.28, 16)], [0.17] * 16, brass(), seg=8, n=1))
    f.on("head", h.parts)
    if knot and w != 1:  # a topknot that whips after the head
        top = V(h.at) + V((0, 0.060, 0.185)); g.hang("knot", "head", tuple(top), tuple(top + V((0, 0.20, -0.03))), 38, 5, 0.6)
        lock = locks([(top + V((0.012 * math.cos(q), 0.012 * math.sin(q), 0.02)), (0.3 * math.cos(q), 0.65 + 0.3 * math.sin(q), 1.0)) for q in np.linspace(0, 6, 10)], hair_paint((0x1f1a1c, 0, 0x5a2f16, 0x1f1a1c)[w]), 0.27, 0.011, 0.95, 9, 0.10, 170 if kit.fine else 50, 0.0022 if kit.fine else 0.005, 0.3)
        f.on("head", tube([top - V((0, 0, 0.03)), top + V((0, 0, 0.035))], [0.026, 0.022], brass(), seg=14)); f.by(lambda P: (lambda k: {"head": 1 - k, "knot": k})(np.clip(np.linalg.norm(P - np.array(top), axis=1) / 0.13, 0, 1)), lock)
    f.head_ = h; f.w = w; return f


GUARD = dict(root=(0, 0, -0.07), hips=(3, 0, -10), spine=(6, 0, -6), head=(-15, 0, 14), footL=(0.05, -0.17, 0), footR=(-0.07, 0.17, 0), stepL=(0, 0, 8), stepR=(0, 0, -28), kneeL=(0.5, -1, 0), kneeR=(-0.8, -1, 0),
             handR=(-0.62, -0.24, 1.24), haftR=(-0.62, 0.12, 1), handL=(0.40, -0.26, 1.00), haftL=(-0.1, -1, 0.35), elbowL=(1, 0.5, -0.4), elbowR=(-1, 0.5, -0.4))


def march(guard, **more): return {**guard, "hips": (6, 0, -4), "handR": (-0.58, -0.16, 1.14), "handL": (0.40, -0.16, 0.96), "footL": (0.05, 0, 0), "footR": (-0.05, 0, 0), "elbowR": (-0.55, 1, -0.5), **more}


def rough(f, guard, going, attack, way=None):
    """The heavy walk and slow breath of every orc."""
    fall = dict(armsR=(-0.60, 0.02, 0.86), armsL=(0.60, 0.0, 0.88), **moves.beside(moves.way_down(guard, 0.21) if way is None else way))
    f.moves = dict(idle=moves.idle(guard, 2.1), walk=moves.walk(going, 0.42, 0.20, 1.7, 0.040, 9, 0.16), attack=attack, hit=moves.hit(guard, 1.6), die=moves.die(guard, thick=0.21, head=(-16, 0, 30), **fall)); f.guard = guard; return f


def cleave(guard, *a, **k): return moves.amend(moves.cleave(guard, *a, **k), {4: dict(handL=(0.50, -0.34, 1.02)), 5: dict(handL=(0.48, -0.34, 0.90)), 6: dict(handL=(0.48, -0.30, 0.92))})  # the free hand stays in front of him


def raiders(v):
    """Orcs who hit as hard hurt as whole: bare chests, a pad of hide, a heavy axe."""
    f = orc(v); g = f.rig; f.on("handR", held(g, "R", axe(1.12, paint(0x9aa0a8, metal=True), wrap=leather(0x4a2f1c), size=1.12), 1.7, 1.42, EDGE, 0.02)); f.trail = blade_line(g, "R", 0.52, 0.86, 1.7, 1.42)
    return rough(f, GUARD, march(GUARD), cleave(GUARD, 1.1))


raiders.card = dict(team=0xb8352a, lens=146, look=(0.0, 0, 1.33), **{"from": (0.0, -8.0, 1.55)}, who=[
    ("a", dict(hips=(3, 0, 12), spine=(8, 0, 6), head=(-15, -4, -12), handR=(-0.36, -0.36, 1.08), haftR=(-0.95, 0.0, 0.62), handL=(0.40, -0.20, 0.95)), 16, (0.14, -0.3, 0)),
    ("b", dict(head=(-16, 5, -8), handR=(-0.40, 0.05, 0.92), haftR=(-0.5, 0.5, -0.7)), -14, (-0.47, 0.7, 0.10)), ("c", dict(head=(-12, 0, 10), handR=(-0.40, 0.05, 0.92), haftR=(-0.5, 0.5, -0.7)), 36, (0.50, 0.6, 0.02))])


def boar_spear(length=2.15):
    """A broad blade with two wings behind it, so that nothing runs up the shaft."""
    metal = paint(0x8a9098, metal=True); b = length * 0.60; return spear(length, metal, paint(0x5a4028, kind="leather", grain=0.9), blade=0.36, wide=0.062, low=0.40) + [tube([(-0.13, 0, b + 0.075), (-0.06, 0, b + 0.02), (0.06, 0, b + 0.02), (0.13, 0, b + 0.075)], [0.008, 0.016, 0.016, 0.008], metal, seg=10), tube([(0, 0, b - 0.30), (0, 0, b - 0.06)], [0.024, 0.024], leather(0x3a2616), seg=12)]


def boar_pikes(v):
    """Boar spears with crossbars, held by people who grew up with boars in the house."""
    f = orc(v, face=(2, 1, 0, 3)["abcd".index(v)], sash_=False, iron_shoulder=False, grips=(1.5, 1.5), hides=(0x4c3a2c, 0x5a3a22), rags="LR"); g = f.rig; w = f.w; f.on("handR", held(g, "R", boar_spear(), 1.5, 1.30)); f.trail = blade_line(g, "R", 0.75, 1.35, 1.5, 1.30); f.thrusts = True
    hide = leather(0x6a4a30); plate_ = place(round_shield(0.31, 1.15, paint(TEAM, kind="leather", rough=0.95), paint(0x7d828b, metal=True), leather(0x3a2616), 0.12), V(g.bones["shield"][1]) + V((0, -0.17, 0))); f.on("shield", plate_, [tube([V(g.bones["shield"][1]) + V((x * 0.05, -0.30, z)), V(g.bones["shield"][1]) + V((x * 0.12, -0.36, z + 0.02)), V(g.bones["shield"][1]) + V((x * 0.14, -0.40, z + 0.10))], [0.022, 0.016, 0.002], paint(0xddd0b0, kind="bone"), seg=10) for x in (-1, 1) for z in (-0.12,)])
    b = V(g.bones["armL"][1]); shoulders(f, hide, 1.68, 1, sides="L")
    guard = dict(GUARD, handR=(-0.58, -0.22, 1.14), haftR=(-0.22, 0.14, 1), handL=(0.24, -0.40, 1.10), shield=(0.16, -1, 0.05)); return rough(f, guard, march(guard, handR=(-0.56, -0.18, 1.10), handL=(0.30, -0.34, 1.06)), moves.thrust(guard, 1.1))


def axe_throwers(v):
    """Six axes in the belt."""
    f = orc(v, face=(1, 0, 2, 3)["abcd".index(v)], belt_skull=False, fur=False, iron_shoulder=False, grips=(1.4, 1.4), hides=(0x6c6252, 0x4a2f1c), back=1, rags="LR"); g = f.rig; f.on("handL", held(g, "L", hatchet(), 1.4, 1.30, 90)); rnd = random.Random(f.w)
    f.on("arrow", held(g, "R", hatchet(), 1.4, 1.30, 90)); g.bones["arrow"] = ("handR", g.bones["handR"][1], g.bones["handR"][2]); f.throws = True
    for q in (-1.9, -1.35, 1.35, 1.9): p = V((0.285 * math.sin(q), 0.03 - 0.235 * math.cos(q), 0.80)); f.on("pelvis", place(hatchet(), p, (180 + rnd.uniform(-8, 8), 0, math.degrees(q) + 90), 0.95))
    shoulders(f, leather(0x6a4a30), 1.68, 1, sides="L"); f.on("chest", [place(o, (-s * 0.17, 0.275 + 0.03 * (s > 0), 1.02), (-6, 38 * s, 0), 1.15) for s in (-1, 1) for o in R.flat(axe(0.78, paint(0x9aa0a8, metal=True), wrap=paint(TEAM), size=0.95, twin=False))], ball((0, 0.285, 1.22), (0.075, 0.06, 0.075), leather(0x4a2f1c)))  # two great axes crossed on the back: seen from far off
    guard = dict(GUARD, handR=(-0.60, -0.24, 1.12), haftR=(-0.6, 0.5, 0.9), handL=(0.50, -0.30, 1.06), haftL=(0.8, -0.2, 0.6)); return rough(f, guard, march(guard), moves.throw(guard))


def hatchet(length=0.50):
    metal = paint(0x9aa0a8, metal=True); out = [tube([(0, 0, -0.15), (0.008, 0, 0.1), (0, 0, length - 0.12)], [0.017, 0.015, 0.016], paint(0x6a4a2c, kind="leather", grain=0.9), seg=12)]; z = length - 0.17
    return out + [plate([(-0.03, z - 0.028), (0.045, z - 0.03), (0.135, z - 0.105), (0.150, z), (0.125, z + 0.075), (0.045, z + 0.032), (-0.03, z + 0.03)], 0.022, metal, 0.009), tube([(0, 0, z - 0.04), (0, 0, z + 0.05)], [0.023, 0.022], metal, seg=12)]


GOBLIN = {n: tuple(np.array(v) * (0.74, 0.74, 0.70)) for n, v in R.HUMAN.items()}; GOBLIN.update(neck=(0, -0.07, 0.965), head=(0, -0.125, 0.985), shoulder=(0.165, -0.01, 0.935), elbow=(0.315, 0.03, 0.72), wrist=(0.43, -0.07, 0.53))
GOB = dict(heads.ORC, jaw=0.88, chin=0.95, brow=1.15, nose=1.25, nose_long=1.3, hook=0.9, snub=-0.6, cheek=1.35, ear=1.95, eye=1.12, lid=0.34, low=0.30, slant=0.75, jut=0.2, tuck=1.0, stoop=1.0, neck=0.8, iris=0xe0b020, stubble=0.0, age=1.1, frown=1.3)
EARS = ((-24, -14, -19), (24, 13, 21))  # room for long ears
GOB_SKIN = (0x9a9c62, 0x868f62, 0xa89a62, 0x8e9a6c)


def old_iron(): return paint(0x5e5046, metal=True, rough=0.78)  # nobody oils it


def goblins(v, rig=None, armed=True, cloth=TEAM, hood=False):
    """Small, many, and armed with whatever the orcs threw away. Not `armed`: a goblin for something else to do."""
    w = "abcd".index(v); f = person(GOBLIN, (0.69, 0.46), rig=rig); g = f.rig; hide = GOB_SKIN[w]; skin = paint(hide, kind="skin", grain=0.6); team = paint(cloth); at = lambda n: V(g.bones[n][1]); rag = paint((0x6a5a40, 0x5a5040, 0x70603e, 0x54483a)[w])
    old = leather((0x3f2e20, 0x4a3624, 0x35291f, 0x453222)[w]); trousers(f, rag, old, r=(0.078, 0.058, 0.040), tall=11, size=1.0, wrap=paint((0x8a7a58, 0x7a6c50, 0x8c7c5a, 0x74664a)[w]), crease=0.2)
    small = lambda rows, mat, k=90, **m: draped([(z, a, b, 0.01, d) for z, a, b, d in rows], mat, k, w + 3, 0.030, 6, 0.010, **m); f.skin(TORSO, small([(0.985, 0.070, 0.062, 0), (0.950, 0.135, 0.092, 0.4), (0.88, 0.158, 0.120, 0.9), (0.80, 0.162, 0.148, 1.0), (0.72, 0.156, 0.146, 0.8), (0.685, 0.144, 0.130, 0.5)], leather((0x6a4c30, 0x57452f, 0x4c3f30, 0x74563a)[w])))
    if hood: f.skin(TORSO, small([(0.995, 0.088, 0.080, 0.4), (0.955, 0.158, 0.122, 1.2), (0.895, 0.196, 0.156, 2.2)], paint(TEAM), 90, rag=0.05))  # its collar
    f.by(skirt_weights(g, 0.69, 0.46), small([(0.695, 0.146, 0.132, 0.4), (0.60, 0.176, 0.158, 1.2), (0.50, 0.196, 0.176, 2.0)], team, 90, rag=0.05)); f.skin(["pelvis", "spine"], *belt(0.695, 0.150, 0.136, leather(0x3a2818), 0.01, 0.042)); f.on("pelvis", pouch((0.140, -0.07, 0.68), None, 0.8))
    sleeves(f, skin, 0.76, skin=hide, bare_=True, hands="")
    for s in "LR": f.skin([f"arm{s}", f"fore{s}"], ball(joint(f, f"fore{s}") + V((0, 0.012, 0)), (0.040, 0.043, 0.050), skin)); f.on(f"fore{s}", wraps(g, f"fore{s}", (0.049, 0.036), (0.34, 0.90), old if s == "L" else paint((0x8a7a58, 0x7a6c50, 0x8c7c5a, 0x74664a)[w]), 5, 0.014))
    if kit.fine: arm = [(joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), k), q) for s in "LR" for k, q in ((0.35, 0.3), (0.55, 5.6), (0.62, 4.4), (0.8, 5.0), (0.45, 4.8), (0.7, 0.9))]; f.skin(TORSO + ["armL", "armR"], [ball(p + V((math.cos(q) * 0.052, math.sin(q) * 0.052, 0)), 0.0045 + 0.002 * (i % 3), paint(shade(hide, -0.2), kind="skin", grain=1.0)) for i, (p, q) in enumerate(arm)])
    [f.on(f"hand{s}", hand(g, s, None, 1.4, size=1.05, hex=hide)) for s in "LR"]
    pot = [place(o, joint(f, "armR") + V((0.0, 0.0, 0.018)), (0, -28, 0)) for o in dome(0.096, 0.066, old_iron(), 0.005)]; f.by(lambda P: {"chest": 0.4 + 0 * P[:, 0], "armR": 0.6 + 0 * P[:, 0]}, pot)
    grin = (1.5, 0.0, 0.5, 0.8)[w] if hood else (1.0, 0.6, 1.3, 0.8)[w]; h = Head({**GOB, "skin": hide, "mouth": grin, "snarl": 0.5 if grin else 0.0, **(dict(), dict(nose_long=2.0, chin=1.2, cheek=1.6), dict(nose=1.6, hook=0.2, fat=0.5), dict(ear=1.6))[w], **((dict(nose=1.45, age=0.6, fat=0.3, mouth=1.5, wide=1.06), dict(long=1.14, wide=0.90, age=1.5, scar=1, mouth=0.0, snarl=0.0), dict(wide=1.18, long=0.90, nose=2.0, nose_long=0.2, hook=-0.5, fat=1.2, mouth=0.5, brow=1.5, iris=0xb8c840), dict(long=1.06, nose_long=2.4, cheek=1.7, mouth=0.8, iris=0xd05a20))[w] if hood else {})}, at("head") + V((0, -0.040, 0.105)), 0.0176, rough=0.2, box=EARS); h.brows(0x2a2416, 0.6); h.lashes(); bone = paint(0xddd0b0, kind="bone")
    if grin: teeth(h, grin, w, 1.9)
    for x in (-1, 1): h.add(tube([(1.5 * x, -9.4, -7.0 - 0.6 * grin), (1.7 * x, -10.0, -6.4 - 0.6 * grin), (1.7 * x, -10.1, -5.4 - 0.6 * grin)], [0.30, 0.26, 0.04], bone, seg=10, n=3))
    hat = (lambda: [tube([(8.0 * math.cos(q), 0.8 + 9.6 * math.sin(q), 6.0 - 0.4 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(1.5, 0.5)] * 40, old_iron(), seg=8, n=1, side=(0, 0, 1)), tube([(0, 2.2, 10.0), (0, 2.8, 14.0)], [1.9, 1.5], old, seg=12)] + R.flat(locks([((0.5 * math.cos(q), 2.8 + 0.5 * math.sin(q), 13.0), (0.55 * math.cos(q), 0.5 + 0.4 * math.sin(q), 1.0)) for q in np.linspace(0, 6, 9)], hair_paint(0x1f1a1c), 13.0, 0.6, 0.9, 9, 0.10, 120 if kit.fine else 40, 0.12 if kit.fine else 0.30, 0.3)),
           lambda: [lathe([(0.1, 13.9), (3.5, 13.4), (6.8, 11.2), (8.5, 8.0), (9.0, 5.6), (8.6, 5.4)], old_iron(), 40, (0, 0.8, 0), wobble=lambda q, k: 1.0 + 0.14 * abs(math.sin(q)))], lambda: helm("kettle", old_iron(), old_iron()), lambda: [])[w]; hat = hat() if not hood else None if kit.fine else rag_hood(paint(TEAM), w)
    if w in (1, 2) and not hood:  # found iron: dented
        for o in R.flat(hat):
            for p in o.data.vertices: p.co *= 1 - sum(d * math.exp(-(p.co - V(c)).length_squared / 9) for c, d in (((-6, -6, 9.5), 0.10), ((5, -8, 10.5), 0.07), ((7, 4, 9), 0.09), ((-3, 6, 12), 0.08)))
    if hat: h.add(hat)
    f.on("head", h.parts); f.w = w; f.spill = 0.62
    if hood and kit.fine: cloth_hood(f, h, paint(TEAM), deep=(1.0, 0.2, 2.4, 1.0)[w], tail=(30, 25, 32, 22)[w], cape=12.0, stiff=0.35, rag=1.0, seed=w, bare=True, throat=4 if w == 1 else 0.0)
    if rig is None: f.size = 1.14
    if not armed: return f
    thing = (hatchet, cleaver_, lambda: spear(1.35, iron(), None, 0.20, 0.034, 0.36), hatchet)[w]; f.on("handR", held(g, "R", thing(), 1.4, 1.25, 90 if w != 2 else 0)); f.trail = blade_line(g, "R", 0.15, 0.36, 1.4, 1.25)
    f.on("shield", place(round_shield(0.17, 1.0, paint((0x6b4a2c, 0x5a452e, 0x70502e, 0x5a452e)[w], kind="leather", grain=0.9), old_iron(), leather(0x3a2616), 0.05), at("shield") + V((0, -0.09, 0))))
    guard = dict(STAND, root=(0, 0, -0.11), spine=(22, 0, -8), head=(-22, 0, 16), handR=(-0.48, -0.20, 1.16), haftR=(-0.55, 0.42, 0.9), handL=(0.28, -0.34, 1.06), shield=(0.2, -1, 0.05), kneeL=(0.5, -1, 0), kneeR=(-0.7, -1, 0)); return scurry(f, guard, moves.slash(guard, 1.0))


def rag_hood(mat, w=0):
    """A hood sewn from two halves of rag: it stands off the brow, its long point hangs over to one side, the ears come out through slits. In the units of a head."""
    from clay import egg, limb, melt, carve
    side = (1, -1, 1, -1)[w]; long_ = (1.0, 0.85, 1.12, 0.72)[w]; roll = lambda q: 1.5 * np.abs(np.sin(q)) - 0.95
    def shape(P):
        M = clay.mirror(P); x, y, z = P.T; q = np.arctan2(x, -y); near_ = lambda v, c: np.exp(-(v / c) ** 2); s = np.array((side, 1, 1))
        d = melt(egg(M, (0, 0.8, 3.4), (8.9, 10.9, 9.6)), egg(M, (0, -1.8, -5.0), (8.2, 7.4, 7.6)), 2.5); d = melt(d, limb(M, [(0, -1.0, 4.4), (0, -6.6, 4.6)], (10.2, 9.3), flat=((1, 0, 0), 0.92)), 2.5)
        d = melt(d, limb(M, [(0, 2.0, -6), (0, 4.5, -13), (0, 6.0, -18)], (8.4, 10.2, 13.0)), 3.5)
        d = melt(d, limb(P, [np.array((0.5, 2.5, 9.0)) * s, np.array((4.0, 5.5, 15.0)) * s, np.array((10.0 * long_, 7.0, 15.2)) * s, np.array((14.5 * long_, 6.5, 9.5)) * s, np.array((15.8 * long_, 5.0, 3.0)) * s, np.array((15.2 * long_, 3.5, -2.0 * long_)) * s], (7.4, 5.6, 4.0, 2.9, 2.0, 0.7)), 4.0)
        far = side * x; d = d - 0.55 * roll(0.62 * far + 0.45 * z + 0.7 * np.sin(y * 0.5)) * np.clip((z - 9 + 0.5 * far) / 5, 0, 1) - 0.62 * roll(z * 0.70 + 1.1 * np.cos(q) + 0.6 * np.sin(2 * q + w)) * near_(z + 11, 4.5) - 0.42 * roll(y * 0.40 + z * 0.32 + 0.9 * np.sin(z * 0.22 + w)) * np.clip((y + 5) / 5, 0, 1) * np.clip((z + 8) / 5, 0, 1) - 0.18 * np.sin(x * 0.9 + 2 * np.sin(z * 0.5)) * np.sin(y * 0.8 + z * 0.6)
        seam = np.abs(x); d = d + (0.26 * near_(seam - 1.0, 0.42) - 0.34 * near_(seam, 0.42)) * np.clip((13 - z) / 3, 0, 1) * np.clip((y + 9) / 2, 0, 1)
        fray = 0.35 * np.sin(q * 23 + z * 1.7) + 0.30 * np.sin(z * 4.1 + w) + 0.22 * np.sin(z * 9.7 + x * 3); hole = np.maximum(egg(M, (0, -8.5, -3.4), (6.6, 60, 8.3)) + fray, y + 1.5); slit = limb(M, [(6.0, 0.4, -0.9), (10.5, 2.4, 0.9), (17, 5.5, 3.0)], (2.3, 3.1, 4.2), flat=((0.45, -1, 0.1), 0.42)) + 0.15 * np.sin(z * 5)
        d = np.maximum(d, -(d + 0.62)); d = carve(carve(d, hole, 0.25), slit, 0.2); return np.maximum(d, -13.0 + 1.6 * np.sin(3 * q + w) + 1.2 * np.abs(np.sin(q * 7 + w)) + 0.7 * np.sin(q * 17) - z)
    h = 0.24 if kit.fine else 0.48; V_, F_, _ = clay.sculpt(shape, (-21, -17, -18), (21, 21, 21), h, ("raghood", w)); r = np.hypot(V_[:, 0], V_[:, 1] - 1); weave = np.stack([np.arctan2(V_[:, 0], -V_[:, 1]) * 9, V_[:, 2], 0 * r], 1) * 0.0176; out = [solid(V_, F_, mat, weave=weave)]
    n = np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]]); N = np.zeros_like(V_); [np.add.at(N, F_[:, i], n) for i in range(F_.shape[1])]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); thread = paint(0xcabf98)
    for i, (at, size, hue) in enumerate((((-side * 6.0, -6.0, 8.6), 2.3, 0x7a6a48), ((side * 7.4, -4.0, 7.6), 1.8, 0x5a4a34), ((-side * 4.5, 9.5, 5.0), 2.6, 0x86754e))[: (3, 2, 3, 2)[w]]):  # patches of whatever was at hand, sewn on with long stitches
        c = int(np.argmin(((V_ - np.array(at)) ** 2).sum(1) - 4 * (N @ (np.array(at) / np.linalg.norm(at)) > 0.3))); nn = N[c]; u = np.cross(nn, (0.2 * i, 0.1, 1)); u /= np.linalg.norm(u); t = np.cross(nn, u); D = V_ - V_[c]; a, b = D @ u, D @ t; ok = (np.maximum(np.abs(a + 0.12 * b), np.abs(b)) < size + 0.15 * np.sin(5 * a)) & (np.abs(D @ nn) < 2.5) & (N @ nn > 0.25); keep = ok[F_].all(1)
        if keep.sum() < 4: continue
        ids, inv = np.unique(F_[keep], return_inverse=True); o = solid(V_[ids] + N[ids] * 0.22, inv.reshape(-1, F_.shape[1]), paint(hue), weave=weave[ids]); out.append(o)
        for k in range(12): e = -size + 0.25 + (k % 3) * (size - 0.25); f_ = size - 0.1; p2 = ((e, f_), (e, -f_), (f_, e), (-f_, e))[k // 3]; j = int(np.argmin((a - p2[0]) ** 2 + (b - p2[1]) ** 2 + 40 * ~ok)); v_ = (u * p2[0] * (k // 3 > 1) + t * p2[1] * (k // 3 < 2)); v_ /= max(np.linalg.norm(v_), 1e-6); m = V_[j] + N[j] * 0.36; out.append(tube([tuple(m - v_ * 0.45), tuple(m + v_ * 0.45)], [0.13, 0.13], thread, seg=6, n=2))
    return out


def scurry(f, guard, attack, going=None): run = dict(guard, hips=(0, 0, -6), **(going or {})); f = settle(f, guard, run, attack); f.moves["walk"] = moves.walk(run, 0.34, 0.18, 1.5, 0.035, 16.0); f.moves["die"] = moves.die(guard, thick=0.13, head=(-10, 0, 34)); return f


def cleaver_():
    m = iron(); return [plate([(0.0, 0.07), (0.050, 0.072), (0.085, 0.125), (0.112, 0.20), (0.108, 0.232), (0.120, 0.245), (0.124, 0.33), (0.085, 0.385), (0.045, 0.350), (0.0, 0.345)], 0.018, m, 0.008), plate([(-0.012, 0.075), (0.014, 0.075), (0.014, 0.335), (-0.012, 0.335)], 0.030, old_iron(), 0.004), tube([(0.01, 0, 0.08), (0, 0, -0.09)], [0.016, 0.018], paint(0x5a4028, kind="leather", grain=0.8), seg=10)]


def boar_riders(v):
    """Tusked war boars. Stopping was never part of the training."""
    f = orc(v, face=(1, 2, 0, 3)["abcd".index(v)], sash_=True, belt_skull=False, rig=Mounted(R.BROAD, Steed(BOAR))); f.size = 0.80; g = f.rig; w = f.w; boar(f, ((0x74502f, 0x94704a), (0x544a46, 0x7a6e64), (0x8a6238, 0xa88456), (0x4a3a30, 0x6e5a4a))[w], (0x1c1512, 0x120e0c, 0x2a1a10, 0x0e0b0a)[w], w); tack(f, leather(0x3a2616), paint(TEAM), bridle=False, saddle=False, nap=5, band=leather(0x3a2616))
    f.on("handR", held(g, "R", axe(1.02, paint(0x9aa0a8, metal=True), wrap=leather(0x4a2f1c), size=1.08, twin=False), 1.7, 1.42, EDGE, 0.02)); f.trail = blade_line(g, "R", 0.48, 0.80, 1.7, 1.42)
    f.moves, f.guard = ride(dict(handR=(-0.64, -0.16, 1.24), haftR=(-0.5, 0.42, 0.95), handL=(0.34, -0.38, 1.06), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.5, -0.4), spine=(-2, 0, 0), head=(-6, 0, 8)), blow="cut", stride=0.36, tall=0.76, thick=0.30); f.moves["attack"] = clear_of(f.moves["attack"]); return f


def wolf_riders(v):
    """Goblins on lean wolves. The wolves chose them, nobody knows why."""
    f = goblins(v, Mounted(GOBLIN, Steed(WOLF))); w = "abcd".index(v); wolf(f, *((0x6e6b74, 0x36343c, 0xb4aca0), (0x7a6450, 0x43342a, 0xc0a888), (0x4e4c52, 0x242328, 0x8a857e), (0x8a8a90, 0x55545c, 0xd0cac0))[w], seed=w); tack(f, None, paint(TEAM), bridle=False, saddle=False, nap=6.0, band=leather(0x3a2616))
    f.moves, f.guard = ride(dict(handR=(-0.72, -0.16, 1.20), haftR=(-0.75, 0.25, 0.85), handL=(0.26, -0.36, 1.10), shield=(0.6, -1, 0.05), spine=(16, 0, 0), head=(-14, 0, 6), elbowL=(1, 0.4, -0.4)), blow="cut", stride=0.36, tall=0.80, thick=0.17); f.moves["attack"] = clear_of(f.moves["attack"]); return f


TROLL = dict(R.BROAD, neck=(0, -0.16, 1.36), head=(0, -0.26, 1.38), shoulder=(0.37, -0.02, 1.27), elbow=(0.66, 0.04, 0.94), wrist=(0.86, -0.12, 0.62), hip=(0.17, 0.04, 0.70), spine=(0, 0.05, 0.84), chest=(0, 0.02, 1.04), knee=(0.26, -0.08, 0.40), ankle=(0.285, 0.04, 0.115), toe=(0.33, -0.22, 0.035))


def troll(v):
    """Moss-backed, twice the height of a door. Cut something off and it grows back angry."""
    w = "abcd".index(v); J = dict(TROLL); g = Biped(J); g.fat.update(pelvis=2.6, spine=2.7, chest=2.9, neck=1.7, thighL=1.4, thighR=1.4); f = Body(g); f.size = 1.52; hue = (0x8b9396, 0x7d8a8c, 0x988f84, 0x84888e)[w]; skin = paint(hue, kind="skin", grain=1.0); at = lambda n: V(g.bones[n][1]); few = 1 if kit.fine else 3; bone = paint(0xcdbf9c, kind="bone")
    def shape(P, J_, belly=1.0):
        M = clay.mirror(P); h, k, a = (np.array(J_[n]) * 100 for n in ("hip", "knee", "ankle")); d = heads.brute(P, J_, belly); d = clay.melt(d, clay.egg(M, (0, -5, 84), (29, 27, 21)), 13); d = clay.melt(d, clay.egg(M, (11, -13, 108), (17, 10, 17)), 9); leg = clay.pool(clay.limb(M, [h + (1, 1, 3), (h + k) / 2 + (1, 0, 0), k], (17, 14.5, 11)), clay.limb(M, [k, (k + a) / 2 + (0, 2, 0), a], (11, 10.5, 8.5)), k=3); foot = clay.pool(clay.egg(M, a + (2, -8, -5), (12, 19, 8)), *[clay.egg(M, a + (2 + x, -25 + abs(x) * 0.35, -7.5), (4.4, 6, 4.5)) for x in (-7.5, 0, 7.5)], k=2)
        return clay.melt(d, clay.melt(leg, np.maximum(foot, 0.5 - M[:, 2]), 4), 6)
    bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")]; hide = f.skin(bones, body(shape, "troll2", J, skin, ((-1.05, -0.40, 0.0), (1.05, 0.34, 1.60)), 0.012, belly=1.04)); green = lambda p, n: np.clip(n[:, 1] * 1.6 + n[:, 2] * (1.1 if kit.fine else 0.5) - (0.12 if kit.fine else 0.40) + (0.60 if kit.fine else 0.35) * np.sin(p[:, 0] * 14) * np.sin(p[:, 2] * 11), 0, 1) * (p[:, 2] > 0.80)
    f.skin(bones, fur(hide, hair_paint(0x3f5020), 60000 // few, 0.045, flow=(0, 0.3, -1), lift=0.45, thick=0.0026 if kit.fine else 0.0066, where=green, clump=0.6, group=18, seed=w), fur(hide, hair_paint(0x66702e), 16000 // few, 0.060, flow=(0, 0.3, -1), lift=0.5, thick=0.0026 if kit.fine else 0.0066, where=green, clump=0.8, group=30, seed=w + 5), whole=True)
    caps = [(x, y, z, r) for x, y, z, r in ((0.20, 0.17, 1.42, 0.060), (0.28, 0.12, 1.40, 0.042), (-0.24, 0.20, 1.34, 0.050), (-0.10, 0.26, 1.24, 0.038), (-0.34, 0.12, 1.36, 0.034))]; f.skin(["chest"], [[tube([V((x, y, z - 0.05)), V((x * 1.05, y * 1.1, z + r * 0.6))], [r * 0.32, r * 0.26], paint(0xd8ccac), seg=10), place(lathe([(0.0, 0.55), (0.6, 0.42), (1.0, 0.0), (0.7, -0.05), (0.0, 0.05)], paint((0x7a4a32, 0x86704a)[w % 2], kind="skin", rough=0.4), 20, (0, 0, 0)), (x * 1.05, y * 1.1, z + r * 0.6), (-15, 20 * (1 if x > 0 else -1), 0), r)] for x, y, z, r in caps])
    f.skin(["pelvis", "spine"], *belt(0.76, 0.300, 0.270, leather(0x4a2f1c), 0.02, 0.085, False))
    for name, y, wide, low in (("flapF", -0.262, 0.20, 0.34), ("flapB", 0.300, 0.22, 0.32)): o, tie = flap(g, name, (0, y, 0.735), wide, low, paint(TEAM), len(name) + w, rag=0.09); f.by(tie, o)
    f.skin(["spine", "chest"], sash([(0.26, 0.20, 1.30), (0.31, 0.02, 1.40), (0.23, -0.205, 1.28), (0.10, -0.285, 1.14), (-0.08, -0.320, 0.99), (-0.265, -0.245, 0.89), (-0.35, -0.02, 0.84), (-0.24, 0.23, 0.85)], 0.080, paint(TEAM), w))
    for s in "LR": f.on(f"hand{s}", hand(g, s, None, 2.2 if s == "R" else 0.9, size=1.75, thick=1.25, hex=shade(hue, -0.22))); f.on(f"fore{s}", wraps(g, f"fore{s}", (0.108, 0.084), (0.55, 0.88), leather(0x4a2f1c), 4, 0.022))
    trunk = paint(0x5c452e, kind="leather", grain=0.9); f.on("handR", held(g, "R", [tube([(0, 0, -0.26), (0.01, 0, 0.2), (0.0, 0.02, 0.62), (0.02, 0, 1.02)], [0.038, 0.056, 0.110, 0.150], trunk, seg=18, n=6), [spike((math.cos(q) * 0.115, math.sin(q) * 0.115, z), (math.cos(q), math.sin(q), 0.2), 0.14, 0.026, iron()) for z, q in ((0.94, 0.3), (0.90, 2.3), (0.86, 4.2), (0.74, 1.4), (0.70, 3.4), (0.66, 5.4))], tube([(0.007, 0.012, 0.74), (0.010, 0.010, 0.84)], [0.142, 0.152], iron(), seg=24, round_ends=False), tube([(0, 0, 0.3), (0.10, 0.02, 0.36), (0.14, 0.03, 0.44)], [0.030, 0.020, 0.012], trunk, seg=10)], 2.2, 1.0)); f.trail = blade_line(g, "R", 0.55, 1.02, 2.2)
    h = Head({**heads.ORC, "skin": hue, "jaw": 1.36, "chin": 1.3, "brow": 1.9, "nose": 2.4, "nose_long": 1.7, "hook": 0.3, "snub": 0.0, "eye": 1.0, "lid": 0.26, "ear": 1.5, "fat": 0.8, "age": 1.0, "iris": 0xe0c040, "grime": 1.0, "neck": 1.4, "stoop": 1.0, "stubble": 0.0, "mouth": 1.9, "snarl": 0.8, "slant": 0.8, "frown": 1.4}, at("head") + V((0, -0.075, 0.075)), 0.0205, rough=0.8, box=EARS); teeth(h, 1.9, w, 2.3, 0xa8935c); h.brows(0x3a4420, 1.0); h.lashes(); h.hair(0x46521e, 7.0 if kit.fine else 3.5, count=17000, line=11.0, back=(0, 1, -0.5), sides=(0.9, -0.6), lift=0.25, clump=0.75, curl=0.2)
    for x in (-1, 1): h.add(tube([(2.9 * x, -9.2, -9.2), (3.6 * x, -10.8, -8.6), (3.7 * x, -11.4, -4.6)], [0.85, 0.72, 0.08], bone, seg=14, n=5))
    f.on("head", h.parts); rough_skin(f, bones, hide, hue, w)
    guard = dict(GUARD, hips=(6, 0, -10), spine=(12, 0, -6), head=(-20, 0, 14), handR=(-0.66, 0.10, 0.72), haftR=(-0.45, 0.75, -0.35), handL=(0.62, -0.30, 0.62)); return rough(f, guard, march(guard, handR=(-0.66, 0.12, 0.74), haftR=(-0.45, 0.75, -0.30), handL=(0.60, -0.26, 0.66)), moves.amend(cleave(guard, 0.6, across=0.9), {1: dict(handR=(-0.74, 0.02, 1.12), haftR=(-0.5, 0.75, 0.3))}))


def rock_lobber(v):
    """A bent trunk with a sling on it. Aiming means shouting at the rock."""
    J = dict(pivot=(0, 0.10, 0.42), post=(0, -0.05, 0.42), load=(0, 0.03, 1.63)); C = {n: (x * 0.42, y, 0.26) for n, x, y in (("wheelFL", 1, -0.42), ("wheelFR", -1, -0.42), ("wheelBL", 1, 0.52), ("wheelBR", -1, 0.52))}; f = orc(v, face=(2, 0, 1, 3)["abcd".index(v)], sash_=False, belt_skull=False, fur=False, iron_shoulder=False, grips=(1.2, 1.2), rig=Crewed(R.BROAD, J, C)); f.size = 0.86; g = f.rig; w = f.w; [f.skin([f"arm{s}"], wraps(g, f"arm{s}", (0.118, 0.106), (0.40, 0.68), paint(TEAM), 3, 0.026)) for s in "LR"]; since = len(f.ties); bark = paint(0x5c452e, kind="leather", grain=0.9); hide = leather(0x6a4a30)
    f.on("frame", [tube([(x, -0.70, 0.30), (x * 0.96, 0.0, 0.34), (x, 0.80, 0.31)], [0.075, 0.070, 0.078], bark, seg=14) for x in (-0.24, 0.24)], [tube([(-0.36, y, 0.34), (0.36, y, 0.36)], [0.052, 0.048], bark, seg=12) for y in (-0.50, 0.12, 0.66)], [tube([(-0.44, y, 0.26), (0.44, y, 0.26)], [0.032] * 2, bark, seg=10, n=1) for y in (-0.42, 0.52)], [coil((x, y - 0.06, 0.34), (x, y + 0.06, 0.35), 0.085, 4, 0.014) for x in (-0.24, 0.24) for y in (-0.50, 0.66)])
    f.on("post", [tube([(x, -0.02, 0.36), (x * 0.80, -0.08, 0.80), (x * 0.42, -0.10, 1.12)], [0.062, 0.052, 0.046], bark, seg=12) for x in (-0.27, 0.27)], tube([(-0.26, -0.10, 1.04), (0.26, -0.10, 1.06)], [0.050, 0.046], bark, seg=12), coil((-0.10, -0.10, 1.05), (0.10, -0.10, 1.05), 0.056, 6, 0.018), [spike((x * 0.26, -0.10, 1.05), (x, -0.1, 0.5), 0.16, 0.024, paint(0xddd0b0, kind="bone")) for x in (-1, 1)])
    f.on("beam", tube([(0, 0.10, 0.34), (0.02, 0.06, 0.72), (-0.01, 0.10, 1.12), (0, 0.17, 1.48)], [0.082, 0.070, 0.056, 0.040], bark, seg=16, n=6), coil((0.01, 0.075, 0.86), (0, 0.09, 1.00), 0.068, 5, 0.013), place(lathe([(0.02, -0.10), (0.10, -0.085), (0.165, -0.01), (0.185, 0.06)], hide, 28, (0, 0, 0), raw=False), (0, 0.13, 1.62), (78, 0, 0)), [rope([(0, 0.16, 1.44), (0.175 * math.cos(q), 0.18 + 0.175 * math.sin(q), 1.66)], 0.011) for q in np.linspace(0, 6.283, 7)[:-1]]); f.on("load", rock(J["load"], 0.150, 5))
    pole = V((0.27, -0.02, 0.4)); f.on("post", tube([pole, pole + V((0.05, 0, 1.25))], [0.016, 0.012], bark, seg=8, n=2)); n = 11; flag = mesh([V((0.315 + 0.012 * math.sin(u * 8), 0.0 + 0.50 * u, 1.62 - 0.44 * v_ * (1 - 0.15 * u) + 0.02 * math.sin(u * 7))) for u in np.linspace(0, 1, n) for v_ in np.linspace(0, 1, 7)], [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(n - 1) for j in range(6)], paint(TEAM)); flag.modifiers.new("t", "SOLIDIFY").thickness = 0.008; f.on("post", flag)
    for n_, c in C.items(): f.on(n_, wheel(0.26, 0.085, 0, c, solid_=True))
    enlarge(f, 1.18, since); x = 0.98 if w % 2 == 0 else -0.98; guard = dict(GUARD, handR=(-0.52, -0.34, 1.04), haftR=(-0.2, -1, 0.1), handL=(0.50, -0.34, 1.04), haftL=(0.2, -1, 0.1)); serve(f, guard, (x, 0.42, -30 if x > 0 else 30), (0, 1.38, 0), -74.0, 8.0, 0.08, stride=0.44, turn=180); return f


def card_(a, b, c, look=(0.0, 0, 1.33), lens=146):
    return {**raiders.card, "look": look, "lens": lens, "who": [("a", {**raiders.card["who"][0][1], **a}, 16, (0.14, -0.3, 0)), ("b", {**raiders.card["who"][1][1], **b}, -14, (-0.47, 0.7, 0.10)), ("c", {**raiders.card["who"][2][1], **c}, 36, (0.50, 0.6, 0.02))]}


boar_pikes.card = card_(dict(handR=(-0.46, -0.34, 1.14), haftR=(-0.10, 0.02, 1), handL=(0.34, -0.40, 0.84), shield=(0, -1, 0.1)), dict(handR=(-0.34, -0.36, 1.06), haftR=(-0.04, 0.1, 1), elbowR=(-0.7, 0.7, -0.6)), dict(handR=(-0.50, -0.2, 1.1), haftR=(-0.03, 0.1, 1)))
axe_throwers.card = card_(dict(handR=(-0.40, -0.42, 1.16), haftR=(-0.5, -0.1, 0.9)), {}, {})
boar_riders.card = {**card_({}, {}, {}), "lens": 128, "look": (0.0, 0, 1.33), "who": [("a", dict(handR=(-0.44, -0.36, 1.10), haftR=(-1, 0.0, 0.32), head=(-15, 0, -8), crane=(-8, 0, 10)), 18, (0.06, -0.55, 0)), ("b", dict(crane=(-4, 0, -6), handR=(-0.40, -0.20, 1.02), haftR=(-0.25, 0.15, 1), elbowR=(-0.6, 0.8, -0.5), handL=(0.20, -0.34, 0.98), elbowL=(0.6, 0.6, -0.6)), -10, (-0.72, 0.80, 0)), ("c", dict(handR=(-0.40, -0.20, 1.02), haftR=(-0.25, 0.15, 1), elbowR=(-0.6, 0.8, -0.5), handL=(0.20, -0.34, 0.98), elbowL=(0.6, 0.6, -0.6)), 32, (0.74, 0.80, 0))]}
wolf_riders.card = {**card_({}, {}, {}), "close": 0.27, "lens": 160, "look": (0.0, 0, 1.18), "who": [("a", dict(handR=(-0.34, -0.26, 1.10), haftR=(-0.25, 0.10, 1), elbowR=(-0.7, 0.8, -0.6), head=(-14, 0, -8), crane=(-4, 0, 10), bite=(16, 0, 0)), 20, (0.06, -0.55, 0)), ("b", dict(crane=(0, 0, -8), handR=(-0.40, -0.20, 1.02), haftR=(-0.25, 0.15, 1), elbowR=(-0.6, 0.8, -0.5), handL=(0.20, -0.34, 0.98), elbowL=(0.6, 0.6, -0.6)), -10, (-0.56, 0.70, 0)), ("c", dict(handR=(-0.40, -0.20, 1.02), haftR=(-0.25, 0.15, 1), elbowR=(-0.6, 0.8, -0.5), handL=(0.20, -0.34, 0.98), elbowL=(0.6, 0.6, -0.6)), 34, (0.60, 0.70, 0))]}
troll.card = {**card_({}, {}, {}), "from": (0.0, -8.0, 2.35), "lens": 92, "look": (-0.06, 0, 1.78), "who": [("a", dict(hips=(4, 0, 8), head=(-20, -4, -14), handR=(-0.56, -0.40, 1.02), haftR=(-0.12, 0.30, 1)), 16, (0.05, 0, 0))]}
rock_lobber.card = {**card_({}, {}, {}), "lens": 80, "look": (0.0, 0, 1.24), "who": [("a", dict(crew=(0.98, -0.62, -34), head=(-15, 0, 0), beam=(-34, 0, 0), draw=(0, 0, 0), handR=(-0.36, -0.24, 0.98), haftR=(0.3, -1, 0.2), elbowR=(-1, 0.6, 0.1), handL=(0.36, -0.26, 0.92), spine=(4, 0, 0)), 34, (-0.20, 0, 0))]}
goblins.card = dict(close=0.29, team=0xb8352a, lens=190, look=(0.0, 0, 0.98), **{"from": (0.0, -7.0, 1.12)}, who=[("a", dict(hips=(0, 0, 10), head=(-14, -4, -12), handR=(-0.40, -0.36, 1.20), haftR=(-0.4, 0, 1)), 14, (0.04, -0.3, 0)), ("b", dict(head=(-16, 9, -14), hips=(4, 0, 6), spine=(18, 0, 6), handR=(-0.34, -0.24, 0.92), haftR=(-0.5, -0.2, 0.8), handL=(0.24, -0.30, 0.92)), -20, (-0.40, 0.35, 0.03)), ("c", dict(head=(-12, -7, 12), hips=(0, 0, -8), handR=(-0.36, -0.26, 1.02), haftR=(-0.16, 0.10, 1), handL=(0.26, -0.26, 0.90)), 34, (0.46, 0.35, 0.0))])
UNITS = (raiders, boar_pikes, axe_throwers, goblins, boar_riders, wolf_riders, troll, rock_lobber)
