"""The mountain elves: white wool, goat horn, bronze, wind-burned faces. Everything on them is tied down."""
from elves import *
import engines, bmesh, bpy, heads

RUDDY = dict(LOOK, blush=0.55, grime=0.10)  # wind and snow light: an old guide, a girl, a lean one who does not shave often, a broad dark one
FACES = [dict(RUDDY, skin=0xc08562, iris=0x4f7fa8, age=0.95, frown=0.5, nose=1.02, hook=0.8, cheek=1.03, fat=0.08, brow=1.0, eye=1.08, lid=0.35, jaw=0.96, chin=0.95),
         dict(RUDDY, skin=0xc98d68, iris=0x5f7a58, jaw=0.95, chin=0.72, jut=-0.40, nose=0.76, snub=0.7, lips=1.12, fat=0.34, freckles=0.9, eye=1.20, long=0.91, her=1.0),
         dict(RUDDY, skin=0xd0a080, iris=0x3f6f8f, age=0.30, frown=0.25, nose=0.88, nose_long=0.25, cheek=1.0, jaw=1.00, chin=0.74, jut=-0.35, fat=0.32, wide=0.95, long=0.94, eye=1.12, stubble=0.35, stubble_hex=0xb8ae9c),
         dict(RUDDY, skin=0x8a5836, lip=0x7a4038, iris=0x8a6a3a, age=0.30, jaw=1.04, chin=1.0, nose=1.08, brow=0.98, lips=1.02, fat=0.4, wide=1.03, long=0.93, eye=1.12)]
BEARDS = (2.6, None, None, 1.3)
HAIR = (0xd8c08a, 0x5a4030, 0xe0dcd0, 0x2a201a)
BRONZE = 0x8f6438; WOOL = (0xd9d2c0, 0xc9bfa8, 0xe2dccc, 0xb8ad96); CARD = 0x4f86b8


def bronze(): return paint(BRONZE, metal=True, rough=0.52)
def brass(): return paint(0x9c7840, metal=True, rough=0.55)
def soft_face(face):
    """A face with flesh on its cheeks, as narrow elf faces need."""
    return heads.face(**{"fair": 0.8, **face})


def soft_head(f, w, long, braid, faces, hairs, **change):
    """As elves.elf_head, with the softer face."""
    h = Head(soft_face({**faces[w], "scalp": hairs[w], **change}), head_at(f)); h.brows(hairs[w], 0.7); h.lashes(); f.on("head", h.parts)
    if long: tresses(f, h, hairs[w], long, 4 + w)
    for x in (-1, 1) if braid and plaits() else (): p = [V((x * 6.4, -4.2, 5.4)), V((x * 7.9, -2.6, 1.5)), V((x * 7.7, -1.6, -5)), V((x * 7.0, -2.2, -13.5))]; f.on("head", h.plait(hairs[w], p, seed=w), h.add(tube([p[3] + V((0, 0, 1.3)), p[3] + V((0, 0, 0.1))], [0.62, 0.58], paint(TEAM), seg=12)))
    return h


def face(f, w, long=0.24, braid=True, **k):
    h = soft_head(f, w, long, braid, FACES, HAIR, **k); n = len(h.parts)
    if BEARDS[w]: h.beard((0xc9b48c, 0, 0, HAIR[3])[w], BEARDS[w], count=30000)
    else: h.shaved()
    f.on("head", h.parts[n:]); return h


def curls(f, since, hex, long=0.045, seed=0, where=None):
    """Sheepskin with the wool still on: short, thick, tightly curled. As `woolly`, with finer locks where the camera is near. `where`: see kit.fur."""
    look = dict(lift=0.55, curl=0.35, thick=0.0014, steps=4, clump=0.62, group=30) if kit.fine else dict(lift=0.6, curl=0.45, thick=0.0054, clump=0.8, group=22)
    for o, weigh, _ in [t for t in f.ties[since:] if t[0].type == "MESH"]: f.ties.append((grown(f, o, fur(o, hair_paint(hex), 45000 if kit.fine else 10000, long * (0.72 if kit.fine else 1), flow=(0, 0.1, -1), seed=seed, where=where, **look)), weigh, True))


def fleece(f, w, hem=0.70, wide=1.03, seed=3, long=0.045, plated=False):
    """A sheepskin, wool side out, belted. `plated`: a breastplate goes over it, so no wool grows there."""
    n = len(f.ties); coat(f, paint(WOOL[w]), hem, wide, seed, fold=0.5); curls(f, n, WOOL[w], long, seed, (lambda p, m: ((p[:, 2] < 0.975) | (p[:, 2] > 1.43)) * 1.0) if plated else None); f.skin(["pelvis", "spine"], *belt(f.rig.skirt_span[0] + 0.005, 0.186 * wide, 0.152 * wide, leather(0x5a3a22)))


def cuffs(f, r=1.0, hands="LR", hexes=(0xe2dccc, 0xb8ad96)):
    """Sheepskin round the wrists, over the seam between sleeve and hand."""
    for s in hands:
        a, b = joint(f, f"fore{s}"), joint(f, f"hand{s}"); d = (b - a).normalized(); u = d.cross(V((0, 0, 1))).normalized(); v = d.cross(u); c = a.lerp(b, 0.90)
        f.on(f"fore{s}", ruff([c + (u * math.cos(q) + v * math.sin(q)) * 0.040 * r for q in np.linspace(0, 6.283, 16)], [0.017] * 16, hexes, 5000, 0.028, tuple(d), 7))


def collar(f, hexes=(0xe2dccc, 0xb8ad96), r=0.045, long=0.10):
    c = [(0.150 * math.sin(q), 0.025 - 0.125 * math.cos(q), 1.425 - 0.045 * math.cos(q)) for q in np.linspace(0, 6.283, 20)]; f.skin(["chest"], ruff(c, [r] * 20, hexes, 16000, long, lambda p: np.stack([p[:, 0] * 2.6, (p[:, 1] - 0.02) * 2.6, 0 * p[:, 0] - 0.7], 1), 4, lift=0.45))


def band(): return headgear.woven_band(paint(TEAM)) if kit.fine else tube([(7.9 * math.cos(q), 0.6 + 9.6 * math.sin(q), 5.4 - 0.5 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(1.1, 0.35)] * 40, paint(TEAM), seg=8, n=1, side=(0, 0, 1))  # a strip of cloth round the brow


def cloths(f, w, wide=0.11, low=0.42, wool=0.0):
    """Strips in the side's colour before and behind. `wool`: how thick the fleece is that they lie on."""
    for name, y in (("front", -0.168), ("rear", 0.205)): o, tie = flap(f.rig, name, (0, y, f.rig.skirt_span[0]), wide, low, paint(TEAM), w, rag=0.0); f.by(tie, lay(o, f.skirt, wool) if wool else o)


def wool_legs(f, w, tall=20, top=0.094):
    trousers(f, paint((0x6f6a5e, 0x5c5a54, 0x7a7262, 0x54504a)[w]), leather(0x6a4a30), r=(top, 0.070, 0.050), tall=tall, size=0.96)
    for s in "LR": c = joint(f, f"foot{s}").lerp(joint(f, f"shin{s}"), 0.42); f.on(f"shin{s}", ruff([c + V((0.066 * math.cos(q), 0.070 * math.sin(q), 0)) for q in np.linspace(0, 6.28, 12)], [0.018] * 12, (0xd9d2c0, 0xb8ad96), 5000, 0.05, (0, 0, -1), 6)); f.on(f"foot{s}", [spike(joint(f, f"foot{s}") + V((x, -0.20, -0.055)), (0, -0.6, -0.8), 0.06, 0.009, iron()) for x in (-0.02, 0.02)])


def horned():
    """The same helmet with the horns of a goat, swept back so nothing catches in them."""
    horn = paint(0x8f7a54, kind="bone", grain=0.9); out = [helm("spangen", bronze(), brass())]
    for x in (-1, 1):
        pts = spline([(x * 7.4, -1.5, 9.2), (x * 9.8, 1.5, 13.4), (x * 11.0, 8.0, 16.4), (x * 11.6, 15.5, 15.0), (x * 12.4, 20.5, 10.6)], 7); n = len(pts); out += [tube([V(p[:3]) for p in pts], [(1.75 * (1 - i / n) ** 0.8 + 0.12) * (1 + 0.08 * (i % 2)) for i in range(n)], horn, seg=14, n=1), tube([V(pts[0][:3]) - V((x * 0.8, 0, 0.7)), V(pts[1][:3])], [2.1, 1.95], brass(), seg=16, n=1)]
    return out


def shaggy(hexes=(0xd9d2c0, 0xb8ad96), tall=1.0):
    """A tall hat of sheepskin, the wool outside."""
    core = lathe([(0.1, 14.6 * tall), (5.4, 14.8 * tall), (8.6, 13.2 * tall), (9.7, 8.6), (9.6, 4.4), (8.7, 3.9)], leather(0x6a5a44), 60, (0, 1.0, 0), wobble=lambda q, k: 1.08 if math.sin(q) < 0 else 1.04); core["room"] = (9.0, 9.6, 1.0, 4.4, 99, 12.4)
    return [core] + [fur(core, hair_paint(c), n if kit.fine else n // 4, 3.4, flow=(0, 0.1, -1), lift=0.65, curl=0.4, clump=0.85, group=26, thick=0.06 if kit.fine else 0.20, seed=i, where=lambda p, m: (p[:, 2] > 4.2) * 1.0) for i, (c, n) in enumerate(zip(hexes, (16000, 7000)))]


def cap(mat, band=None):
    """A low felt cap, its crown pressed to one side, with a rim of sheepskin."""
    if kit.fine: return headgear.fur_hat(mat)
    o = lathe([(0.1, 15.2), (2.6, 14.9), (5.4, 13.6), (7.9, 11.0), (9.0, 7.8), (9.1, 5.0), (8.7, 3.4)], mat, 72, (0, 0.9, 0), wobble=lambda q, k: (1 + 0.022 * math.sin(4 * q + 11 * k) + 0.010 * k * math.sin(3 * k * 6.283 + 1.5 * math.sin(q))) * (1.10 if math.sin(q) < 0 else 1.06))
    for v in o.data.vertices: s = max(0, v.co.z - 8) / 7; v.co.y += 2.2 * s * s; v.co.x += 1.4 * s * s; v.co.z -= 2.2 * s * s * (0.7 + 0.5 * math.tanh(v.co.x / 7)) + 0.3
    rim = tube([(8.9 * math.cos(q), 0.9 + (10.0 if math.sin(q) < 0 else 9.6) * math.sin(q), 4.7 + 0.5 * math.sin(q)) for q in np.linspace(0, 6.283, 50)], [(0.8, 1.3)] * 50, leather(0x8a7a60), seg=10, n=1, side=(0, 0, 1))
    o["room"] = (8.4, 9.2, 0.9, 4.0, 99, 10.8)
    return [o, rim, fur(rim, hair_paint(0xd9d2c0), 9000 if kit.fine else 2500, 1.6, flow=(0, 0.1, -0.6), lift=0.8, curl=0.3, clump=0.7, group=24, thick=0.05 if kit.fine else 0.18, seed=3)]


def mantle(f, mat, low=1.20, edge=None, seed=1, folds=0.075):
    """A short cape of felt round the shoulders, over the seams of the sleeves. `folds`: how deep it falls in folds at the hem, for thinner cloth."""
    rows = [(1.462, 0.092, 0.086, 0.01, 0.0), (1.445, 0.172, 0.122, 0.015, 0.1), (1.402, 0.272, 0.152, 0.016, 0.3), (1.32, 0.318, 0.186, 0.018, 0.7), (low, 0.336, 0.216, 0.02, 1.2)]
    weigh = lambda P: f.yoke.tie(P, {"chest": np.ones(len(P))}, True)  # it goes with the arms exactly as the sleeves do, so they cannot come through it
    round_ = 260 if folds else 150; o = over(f, draped(rows, mat, round_, seed, 0.012 if folds else 0.03, 9), 0.014)
    if edge:  # the border is the last rings of the same cloth, so nothing shows through it when an arm goes up
        o.data.materials.append(edge); n = len(o.data.polygons); border = math.ceil(12 * 0.040 / (1.32 - low)) * round_
        for q in range(n - border, n): o.data.polygons[q].material_index = 1
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me  # baked now, to lay it on the sleeves
    P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); P = f.yoke.above(P.reshape(-1, 3), 0.020 if folds else 0.030)
    if folds:  # gathered at the neck, drawn tight over the shoulders, hanging from there in a few deep folds; the left edge is laid over the right one
        q = np.arctan2(P[:, 1], P[:, 0]); u = np.clip((1.455 - P[:, 2]) / (1.455 - low), 0, 1.1); side = np.abs(np.cos(q)); wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
        phase = 4.5 * q + seed + 0.9 * np.sin(2 * q + seed) + 0.45 * np.sin(3 * q + 2 * seed) + 0.5 * u * np.sin(q * 2 + 1); deep = np.abs(np.cos(phase)) ** 1.6 * (0.7 + 0.3 * np.sin(3 * q + 2 * seed)); hang = np.clip((u - 0.10 - 0.42 * side ** 3) / 0.75, 0, 1) ** 0.8
        gather = np.abs(np.cos(13 * q + 2.2 * np.sin(2 * q + seed))) ** 1.5 * np.exp(-((u - 0.16) / 0.16) ** 2) * (1 - 0.6 * side ** 2)
        sag = np.sin((P[:, 2] - 0.55 * np.abs(P[:, 0]) ** 1.3) * 88 + 1.4 * np.sin(5 * P[:, 0] + seed) + seed); sag = np.maximum(0, sag) ** 2 * np.clip(1 - side * 1.25, 0, 1) * np.clip((u - 0.15) * 4, 0, 1) * np.clip((0.95 - u) * 3, 0, 1)
        edge_ = wrap(q + np.pi / 2 - 0.16 - 0.10 * u); lap = np.clip(edge_ / 0.03, 0, 1) * np.exp(-np.maximum(0, edge_) / 0.45)
        out = folds * 0.95 * hang * deep + 0.012 * gather + 0.011 * sag + 0.013 * lap; P = P + out[:, None] * np.stack([np.cos(q), np.sin(q), 0 * q - 0.35], 1); P[:, 2] -= u ** 3 * (0.030 * (1 - side ** 2) + 0.012 * np.sin(4 * q + seed))
    me.vertices.foreach_set("co", P.astype(np.float32).ravel()); f.by(weigh, o)


def gown(f, mat, hem=0.17, wide=1.0, seed=3, fold=1.4, edge=None, out=0.090):
    """A coat to the calves that hangs down instead of standing out like a bell. Its fighter needs person(…, skirt=(top, hem))."""
    top = f.rig.skirt_span[0]; coat(f, mat, top - 0.02, wide, seed, fold=fold, rag=0.0); k = lambda z: max(0, (top - z) / (top - hem)) ** 0.75; row = lambda z, more=0.0: (z, (0.172 + out * k(z)) * wide + more, (0.137 + out * k(z)) * wide + more, 0.02, (0.4 + 2.4 * k(z)) * fold)
    f.by(skirt_weights(f.rig, top, hem), draped([row(z) for z in (top + 0.008, top - (top - hem) * 0.2, top - (top - hem) * 0.5, top - (top - hem) * 0.8, hem)], mat, 140, seed + 2, 0.032, 8, rag=0.012))
    if edge: f.by(skirt_weights(f.rig, top, hem), draped([row(hem + q, 0.004) for q in (0.05, 0.02, -0.006)], edge, 140, seed + 2, 0.032, 8, 0.016))


def parka(f, h, mat):
    """A hood lined with fur: the rim stands round the face."""
    line = np.array(cloth_hood(f, h, mat, deep=0, cape=7)["rim"]).reshape(-1, 3); line = line[np.linspace(0, len(line), 40, endpoint=False).astype(int)]; rim = tube([tuple(p) for p in (*line, line[0])], [1.0 - 0.5 * float(np.clip((-6 - p[2]) / 6, 0, 1)) for p in (*line, line[0])], leather(0x6a5a44), seg=12, n=1)
    f.on("head", h.add([rim] + [fur(rim, hair_paint(c), n if kit.fine else n // 4, 1.9, flow=lambda p: np.stack([p[:, 0] * 0.12, 0 * p[:, 0] - 0.35, (p[:, 2] + 3.6) * 0.10], 1), lift=0.6, curl=0.1, clump=0.6, group=20, thick=0.045 if kit.fine else 0.18, seed=i) for i, (c, n) in enumerate(((0xcfc4ac, 9000), (0x7a6a54, 5000)))]))


def climbing_rope(w=0):
    """A coil worn over one shoulder and under the other arm."""
    way = [(0.165, 0.165, 1.35), (0.200, 0.0, 1.462), (0.135, -0.200, 1.36), (0.0, -0.232, 1.21), (-0.145, -0.205, 1.07), (-0.222, -0.02, 1.00), (-0.135, 0.185, 1.08), (0.03, 0.212, 1.25)]; hemp = paint(0xb79c68, kind="leather", grain=0.9); rnd = random.Random(w)
    return [tube([V(p) + V((0.62, 0, -0.78)) * 0.019 * (i - 1.5) + V((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * 0.005 for p in way + way[:1]], [0.0115] * 9, hemp, seg=8, n=6) for i in range(4)]


def crested(metal=None, w=0):
    """An open bronze helmet with cheek plates."""
    m = metal or bronze(); return [helm("spangen", m, brass(), seed=w)]


def flint_spear(length=2.1):
    stone = paint(0x7c909c, kind="stone", rough=0.4); b = length * 0.58; rnd = random.Random(2); edge = [(0.0, 0.34), (0.022, 0.27), (0.040, 0.18), (0.050, 0.09), (0.030, 0.03), (0.0, 0.0), (-0.030, 0.03), (-0.048, 0.10), (-0.042, 0.19), (-0.020, 0.28)]
    return [tube([(0, 0, -length * 0.42), (0, 0, b)], [0.0165, 0.0150], paint(0x8a6a42, kind="leather", grain=0.8), seg=12), plate([(x + rnd.uniform(-0.004, 0.004), z + b) for x, z in edge], 0.022, stone, 0.010), coil((0, 0, b - 0.05), (0, 0, b + 0.05), 0.020, 6, 0.006), [tube([(0, 0, b - 0.06), (0.03 * x, 0.03, b - 0.16), (0.05 * x, 0.02, b - 0.26)], [(0.004, 0.012)] * 3, paint(TEAM), seg=8) for x in (-1, 1)]]


def cliff_guard(v):
    """Iron hooks on their boots and short bronze swords."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.68)); g = f.rig; wool_legs(f, w); fleece(f, w, 0.70, 1.04, 3 + w, plated=True); f.skin(["spine", "chest"], place(cuirass(bronze(), brass()), (0, 0, 0.02), size=1.0)); cloths(f, w); sleeves(f, paint(0x8a8272), 0.95, glove=leather(0x6a4a30)); cuffs(f); shoulders(f, bronze(), 1.0, 2, brass()); collar(f); f.skin(TORSO, climbing_rope(w))
    h = face(f, (0, 2, 3, 1)[w], 0.18, w % 2 == 1); f.on("head", h.add(horned())); f.on("handR", held(g, "R", sword(0.54, 0.040, 0.080, metal=bronze()), 1.1)); f.trail = blade_line(g, "R", 0.16, 0.62); f.on("shield", place(round_shield(0.27, 1.0, boss=bronze(), rim=bronze(), sign=LINEN), joint(f, "shield") + V((0, -0.13, 0))))
    guard = dict(STAND, handR=(-0.50, -0.20, 1.12), haftR=(-0.55, 0.42, 0.9), handL=(0.20, -0.34, 1.12), shield=(0.12, -1, 0.05)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.slash(guard, 1.05), 0.26, 0.13, 7.0)


def tucked(o, low, high, by=0.17):
    """Draws a coat in from `low` up to `high`, where a cape lies over it: a bent back pushed its stripes through."""
    for p in o.data.vertices: k = 1 - by * min(1, max(0, (p.co.z - low) / (high - low))); p.co.x *= k; p.co.y *= k


def stone_spears(v):
    """Spears tipped with sky-blue flint."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.64)); g = f.rig; k = (3, 0, 1, 2)[w]; wool_legs(f, w); n = len(f.ties); coat(f, paint((0xb8ad96, 0xa79c86, 0xc9bfa8, 0x968b76)[w]), 0.62, 1.0, 5 + w, stripe=0.05); kit.fine and tucked(f.ties[n][0], 1.02, 1.14); f.skin(["pelvis", "spine"], *belt(1.005, 0.176, 0.142, leather(0x5a3a22))); cloths(f, w); sleeves(f, paint(0xa79c86), 0.86, skin=FACES[k]["skin"]); cuffs(f, 0.95); mantle(f, paint((0x8a7c66, 0x6f665a, 0x9a8c74, 0x5f584e)[w]), 1.19, paint(TEAM), 3 + w)
    h = face(f, k, 0.22, True); f.on("head", h.add(cap(paint(TEAM), paint(0xd9d2c0)))) if w % 2 == 0 else f.on("head", h.add(helm("spangen", bronze(), brass(), seed=w))); f.on("handR", held(g, "R", flint_spear(), 1.1)); f.trail = blade_line(g, "R", 0.85, 1.52, 1.1); f.thrusts = True; f.on("shield", place(hide_shield(w), joint(f, "shield") + V((0, -0.12, 0))))
    guard = dict(STAND, handR=(-0.42, -0.16, 1.16), haftR=(-0.12, 0.14, 1), handL=(0.20, -0.33, 1.10), shield=(0.14, -1, 0.05)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.thrust(guard, 1.05), 0.26, 0.13, 7.0)


def hide_shield(w=0):
    """Goatskin stretched over a wooden oval, painted with one peak."""
    out = round_shield(0.23, 1.35, paint(0xc9bfa8, kind="leather"), bronze(), leather(0x5a3a22), 0.09); return out + [place(plate([(-0.15, -0.12), (0, 0.17), (0.15, -0.12), (0.07, -0.04), (0, -0.10), (-0.07, -0.04)][::-1], 0.012, paint(TEAM), 0.002), (0, -0.095, 0.04))]


def high_archers(v):
    """They learn to shoot across valleys, so a field feels close."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.62)); g = f.rig; k = (0, 2, 3, 1)[w]; wool_legs(f, w, 19); coat(f, paint((0xa7a08e, 0x8f8a7c, 0xb8b09a, 0x7f7a6e)[w]), 0.64, 1.0, 7 + w); f.skin(["pelvis", "spine"], *belt(1.005, 0.176, 0.142, leather(0x5a3a22))); cloths(f, w); sleeves(f, paint(0xd0c8b4), 0.92, skin=FACES[k]["skin"], grip=(0.5, 1.25)); cuffs(f, 0.95, "R"); f.on("foreL", bracer(g, "L", bronze(), (0.057, 0.045), (0.36, 0.92), brass())); quiver(f, leather(0x6a4a30), 0xe8f0f4, 8)
    h = face(f, k, 0 if w != 1 else 0.24, w == 1, **(UNDER if w != 1 else {}))
    if w == 1: f.on("head", h.add(cap(paint(TEAM)))); collar(f, r=0.035, long=0.07)
    else: parka(f, h, paint(TEAM))
    bow(f, 0.80, paint(0xc0b088, kind="bone", grain=0.5), 0xe8f0f4, curve=0.17, recurve=0.20); guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.03), head=(-2, 0, 24), handL=(0.39, -0.33, 1.14), haftL=(0.18, -0.05, 1), handR=(0.10, -0.32, 1.04), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -8), **TRAIL), moves.shoot(guard), 0.28, 0.13, 8.0)


def wind_archers(v):
    """Light bows and streamers on the wrist to read the wind."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.76)); g = f.rig; k = (2, 1, 0, 3)[w]; wool_legs(f, w, 16); coat(f, paint((0xd9d2c0, 0xc4bca8, 0xcfc6b0, 0xb4aa94)[w]), 0.78, 0.96, 9 + w, stripe=0.045); f.skin(["pelvis", "spine"], *belt(1.005, 0.170, 0.138, leather(0x5a3a22))); sleeves(f, paint(0xd9d2c0), 0.88, skin=FACES[k]["skin"], grip=(0.5, 1.25)); cuffs(f, 0.92); n = len(f.ties); quiver(f, leather(0x7a5a3a), 0xf0f0ea, 6); bpy.data.objects.remove(f.ties.pop(n + 2)[0]); h = face(f, k, 0.30, True); f.on("head", h.add(band())); mantle(f, paint(TEAM), 1.235, paint(0xf0ece0), 5 + w)  # without the strap: it would come through the mantle
    for s, x in (("L", 1), ("R", -1)):
        for i in range(2):
            a = joint(f, f"hand{s}").lerp(joint(f, f"fore{s}"), 0.16); n = f"ribbon{s}{i}"; e = a + V((x * (0.04 + 0.05 * i), 0.20, -0.22 - 0.06 * i)); g.hang(n, f"fore{s}", tuple(a), tuple(e), 9 + 3 * i, 2.2, 0.15); f.by(lambda P, n=n, s=s, a=np.array(a), l=(e - a).length: (lambda k_: {f"fore{s}": 1 - k_, n: k_})(np.clip(np.linalg.norm(P - a, axis=1) / (0.3 * l), 0, 1)), tube([a, a.lerp(e, 0.4) + V((0.02, 0, 0.02)), a.lerp(e, 0.75) - V((0.02, 0, 0)), e], [(0.006, 0.020), (0.005, 0.026), (0.005, 0.026), (0.004, 0.016)], paint(TEAM) if i == 0 else paint(0xf0ece0), seg=8, n=6))
    bow(f, 0.56, paint(0xb09868, kind="leather", grain=0.6), 0xf0f0ea, curve=0.13, recurve=0.20); guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.05), spine=(6, 0, 0), head=(-4, 0, 24), handL=(0.40, -0.31, 1.08), haftL=(0.26, -0.04, 1), handR=(0.10, -0.32, 1.00), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -8), **TRAIL), moves.shoot(guard), 0.36, 0.18, 14.0)


def peak_runners(v):
    """Messengers with hand axes who run uphill to warm up."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.76)); g = f.rig; k = (1, 3, 2, 0)[w]; wool_legs(f, w, 12); n = len(f.ties); coat(f, paint(WOOL[w]), 0.80, 0.98, 11 + w); curls(f, n, WOOL[w], 0.030, w); f.skin(["pelvis", "spine"], *belt(1.005, 0.178, 0.146, leather(0x5a3a22))); sleeves(f, paint(FACES[k]["skin"], kind="skin"), 0.82, skin=FACES[k]["skin"], bare_=True)
    f.skin(["chest"], sash([V((-0.17, -0.10, 1.41)), V((-0.02, -0.185, 1.24)), V((0.16, -0.13, 1.05))], 0.050, paint(TEAM), w)); f.on("pelvis", box((0.12, 0.07, 0.10), (0.18, -0.04, 0.95), leather(0x6a4a30), 0.015)); f.on("chest", ruff_cloth(paint(TEAM))); h = face(f, k, 0.24 if w != 2 else 0.10, w != 2); f.on("head", h.add(cap(paint(TEAM), paint(0xd9d2c0)) if w % 2 == 0 else band())); cloths(f, w, 0.10, 0.64)
    axe_ = lambda: axe(0.56, bronze(), paint(0x8a6a42, kind="leather", grain=0.8), size=0.66)
    f.on("handR", held(g, "R", axe_(), 1.1, 1.2)); f.on("handL", held(g, "L", axe_(), 1.1, 1.2)); f.trail = blade_line(g, "R", 0.16, 0.36); guard = dict(STAND, spine=(8, 0, -8), root=(0, 0, -0.06), handR=(-0.38, -0.28, 1.14), haftR=(-0.55, 0.42, 0.9), handL=(0.34, -0.30, 1.14), haftL=(0.2, -0.5, 1)); return wild(f, guard, dict(guard, hips=(0, 0, -6)), moves.dance(guard, 0.9), 0.42, 0.22, 18.0)


def lifted(attack):
    """The horn is laid over the arm during the blow, so its bell stays out of the ground."""
    def m(t): c = attack(t); k = min(1, 4 * t, 4 * (1 - t)); mix = lambda a, b: tuple(np.array(a) * (1 - k) + np.array(b) * k); return {**c, "handL": mix(c["handL"], (0.44, -0.18, 1.42)), "haftL": mix(c["haftL"], (0.0, 0.84, 0.56))}
    return m


def aloft(move):
    """The horn is pulled up when its bearer staggers, so its bell does not go into the ground."""
    return lambda t: (lambda c: {**c, "handL": (0.44, -0.16, 1.32), "haftL": (0.05, 0.80, 0.70)})(move(t))


def dropped(move):
    """He falls, and the horn comes down beside him along the ground."""
    up = aloft(move)
    def m(t): k = min(1, max(0, (t - 0.35) / 0.3)); a, b = up(t), move(t); return {**a, **{n: tuple(np.array(a[n]) * (1 - k) + np.array(b[n]) * k) for n in ("handL", "haftL")}}
    return m


def horn_bearers(v):
    """Horns two men long. One note, and friends come down paths that are on no map."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.62)); g = f.rig; k = (2, 0, 1, 3)[w]; wool_legs(f, w, 19); coat(f, paint(TEAM), 0.64, 1.0, 6 + w, edge=paint(LINEN)); f.skin(["pelvis", "spine"], *belt(1.005, 0.176, 0.142, leather(0x5a3a22))); sleeves(f, paint(0xd0c8b4), 0.95, skin=FACES[k]["skin"]); cuffs(f); collar(f, r=0.06, long=0.14); cape(f, paint(0xd9d2c0), 0.50, 0.26, w); h = face(f, k, 0.22, True); f.on("head", h.add(crested(w=w)) if w % 2 == 0 else h.add(shaggy()))
    wood = paint(0xa8824e, kind="leather", grain=0.8); horn = [(0, 0.02, 0.80), (0, 0.02, 0.30), (0, 0.0, -0.30), (0, -0.02, -0.72), (0, -0.09, -0.98), (0, -0.25, -1.12), (0, -0.44, -1.08), (0, -0.58, -0.96)]; m = V((0, -0.14, 0.12)).normalized()  # an alphorn: a young fir that grew bent on a slope, split, hollowed and bound again with bark
    hollow = lambda *a: open_end(tube(*a, seg=28, n=8, round_ends=False)); bell = [hollow(horn, [0.017, 0.022, 0.032, 0.043, 0.054, 0.070, 0.096, 0.158], wood), tube([(0, 0.02, 0.78), (0, 0.02, 0.86)], [0.020, 0.026], brass(), seg=14), hollow([V(horn[-1]) - m * d for d in (0.30, 0.16, 0.05, -0.004)], [0.020, 0.066, 0.110, 0.151], paint(0x2a1c10, kind="leather", grain=0.6)), tube([V(horn[-1]) + V((math.cos(q), math.sin(q) * m.z, -math.sin(q) * m.y)) * 0.156 for q in np.linspace(0, 6.283, 40)], [0.013] * 40, brass(), seg=10, n=1)]
    bell += [tube([(0, y, z - 0.032), (0, y, z), (0, y, z + 0.032)], [r - 0.002, r + 0.004, r - 0.002], paint(0xe0d2b0, kind="leather", grain=0.6), seg=16) for y, z, r in ((0.02, 0.32, 0.027), (0.0, -0.28, 0.037), (-0.012, -0.62, 0.046))] + [tube([(0, 0.012, 0.04), (0, 0.006, -0.12)], [0.0335, 0.0365], paint(TEAM), seg=16)]
    guard = dict(STAND, handR=(-0.38, -0.22, 1.06), haftR=(-0.55, 0.42, 0.9), handL=(0.13, -0.47, 1.17), haftL=(-0.22, 0.62, 0.74), elbowL=(1, 0.2, -0.5), head=(6, 0, 8), spine=(-3, 0, 0)); card_ = kit.fine and w == 0  # at rest he blows it, the bell on the ground before him
    f.on("handL", held(g, "L", bell, 1.4, 1.0, *((180, 0.52) if card_ else (rolled(g, "L", guard, (0, -1, 0), (0, -0.4, 1)), -0.30)))); f.on("handR", held(g, "R", sword(0.52, 0.036, 0.075, metal=bronze()), 1.1)); f.trail = blade_line(g, "R", 0.14, 0.58)
    f = wild(f, guard, dict(guard, hips=(0, 0, -6), head=(0, 0, 0), spine=(4, 0, 0), handL=(0.27, -0.32, 1.27), haftL=(-0.12, -0.80, -0.58)), lifted(moves.slash(guard, 1.0)), 0.24, 0.12, 6.0); f.moves.update(hit=aloft(f.moves["hit"]), die=dropped(f.moves["die"])); return f


def open_end(o):
    """The same tube without the lids on its ends: one looks into it."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.faces if len(q.verts) > 4], context="FACES_ONLY"); bm.to_mesh(o.data); bm.free(); return o


def rolled(g, s, pose, side, want):
    """How far to roll what the hand `s` holds, so that in `pose` its own direction `side` looks as much as possible the way of `want`."""
    M = R.play(g, lambda t: {**R.STAND, **pose}, 1, False)[0][f"hand{s}"][0]; along = V(g.haft[s][0]); x = (axes(g, s).to_3x3() @ V((0, 0, 1))).normalized(); q = np.array([x, along.cross(x), along]).T; turned_ = lambda a: M @ q @ R.turn(yaw=a) @ np.array(side, float)
    return max(range(0, 360, 10), key=lambda a: turned_(a) @ np.array(want, float))


def short_hair(f, since, hex):
    """The hair on a goat's face, too fine to see on the board, and two dark nostrils."""
    P0 = np.array(GOAT["poll"]); f.on("muzzle", [ball(P0 + np.array((x * 4.0, -29.2, -26.0)) * 0.0105, (0.009, 0.013, 0.008), paint(0x120c0a)) for x in (-1, 1)])
    if not kit.fine: return
    o = next(o for o, weigh, _ in f.ties[since:] if "muzzle" in weigh(np.zeros((1, 3)))); cm = lambda P: (P - P0) / 0.0105
    f.on("muzzle", fur(o, hair_paint(hex), 90000, 0.014, flow=(0, 0.75, 0.55), lift=0.22, thick=0.0008, where=lambda P, n: (lambda q: np.clip((q[:, 1] + 27.5) * 0.5, 0, 1) * np.clip((np.linalg.norm(np.abs(q) * (1, 0, 0) + q * (0, 1, 1) - (5.6, -10.4, -8.4), axis=1) - 2.7) * 1.5, 0, 1))(cm(P)), seed=6, rough=0.05, stiff=0.1, steps=4))


def goat_riders(v):
    """Long-horned goats that can stand on a window ledge, and have."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.74), rig=Mounted(ELF, Steed(GOAT))); f.size = 0.84; g = f.rig; k = (1, 2, 0, 3)[w]; snout = (0x8a7a64, 0x4a4034, 0xb0a48e, 0x3a3028)[w]; n = len(f.ties); ram(f, (0xd4ccba, 0xa89c86, 0xe4ded0, 0x8a7c68)[w], snout, w, goat=True); short_hair(f, n, snout); eyes(f, 5.6, -10.65, -8.6, 2.05, 0x4a3614); f.on("muzzle", [ball(V(GOAT["poll"]) + V((x * 7.4, -11.2, -8.6)) * 0.01, (0.004, 0.011, 0.0036), paint(0x080605)) for x in (-1, 1)]); tack(f, leather(0x5a3a22), paint(TEAM), bridle=False, saddle=False, nap=7)
    wool_legs(f, w, 18); fleece(f, w, 0.78, 1.0, 5 + w, 0.035); sleeves(f, paint(TEAM), 0.92, glove=leather(0x6a4a30)); cuffs(f); shoulders(f, bronze(), 0.92, 2, brass()); collar(f); h = face(f, k, 0.22, True); f.on("head", h.add(crested(w=w))); f.on("handR", held(g, "R", flint_spear(2.1), 1.1)); f.trail = blade_line(g, "R", 0.90, 1.52, 1.1); f.thrusts = True; f.on("shield", place(round_shield(0.21, 1.0, boss=bronze(), rim=bronze()), joint(f, "shield") + V((0, -0.12, 0))))
    f.moves, f.guard = ride(dict(handR=(-0.40, -0.18, 1.18), haftR=(-0.16, -0.10, 1), handL=(0.24, -0.34, 1.10), shield=(0.6, -1, 0.05), elbowL=(1, 0.4, -0.4), spine=(4, 0, 0)), blow="thrust", stride=0.28, tall=0.96, thick=0.20); return f


GOAT = {n: tuple(np.array(p) * (0.94, 1.0, 1.12)) for n, p in RAM.items()}; GOAT.update({n: (*GOAT[n][:2], RAM[n][2]) for n in ("fetlock", "hoof", "fetlock2", "hoof2")})


def crag(at, r, seed, mat):
    """A broken block of the mountain: a few large flat faces with hard edges."""
    o = engines.rock((0, 0, 0), r * 1.12, seed, mat); P = np.array([list(v.co) for v in o.data.vertices]); rnd = np.random.default_rng(seed + 90); D = rnd.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; worst = np.maximum((P @ D.T) / (r * rnd.uniform(0.58, 0.86, 9)), 1).max(1)
    P = P / worst[:, None] * rnd.uniform(0.85, 1.15, 3) + np.array(at); o.data.vertices.foreach_set("co", P.ravel()); return o


def avalanche(v):
    """A cradle of poles that lets go of half a hillside at once."""
    w = "abcd".index(v); J = dict(pivot=(0, -0.42, 0.62), post=(0, 0.3, 0.4), load=(0, 0.02, 0.95)); C = {n: (x * 0.46, y, 0.25) for n, x, y in (("wheelFL", 1, -0.40), ("wheelFR", -1, -0.40), ("wheelBL", 1, 0.50), ("wheelBR", -1, 0.50))}; g = Crewed(ELF, J, C); f = person(ELF, (1.00, 0.68), rig=g); f.size = 0.90; pole = paint(0xa08a62, kind="leather", grain=0.9); dark = paint(0x7a6440, kind="leather", grain=0.9); team = paint(TEAM); rnd = random.Random(6)
    f.on("frame", [tube([(x, -0.66, 0.30), (x, 0.72, 0.30)], [0.042] * 2, pole, seg=12) for x in (-0.32, 0.32)], [tube([(-0.40, y, 0.32), (0.40, y, 0.32)], [0.036] * 2, dark, seg=12) for y in (-0.52, 0.06, 0.60)], [tube([(-0.48, y, 0.25), (0.48, y, 0.25)], [0.026] * 2, iron(), seg=10, n=1) for y in (-0.40, 0.50)], [tube([(x * 0.32, -0.42, 0.28), (x * 0.32, -0.42, 0.70)], [0.034] * 2, pole, seg=12) for x in (-1, 1)], [coil((x * 0.32, -0.42, 0.58), (x * 0.32, -0.42, 0.68), 0.040, 4, 0.010) for x in (-1, 1)])
    f.on("post", [tube([(x * 0.32, 0.56, 0.30), (x * 0.30, 0.50, 0.98)], [0.034, 0.030], pole, seg=12) for x in (-1, 1)], tube([(-0.36, 0.50, 0.95), (0.36, 0.50, 0.95)], [0.032] * 2, dark, seg=12))
    f.on("beam", [tube([(0.075 * i, -0.62, 0.66), (0.080 * i, 0.10, 0.72), (0.085 * i, 0.60, 0.98 + 0.004 * i * i)], [0.024, 0.026, 0.022], pole if i % 2 else dark, seg=10) for i in range(-4, 5)], [tube([(-0.38, y, z), (0.38, y, z)], [0.024] * 2, dark, seg=10) for y, z in ((-0.42, 0.62), (0.12, 0.70), (0.54, 0.93))], [tube([(x * 0.36, -0.40, 0.68), (x * 0.38, 0.10, 0.92), (x * 0.38, 0.56, 1.12)], [0.024] * 3, pole, seg=10) for x in (-1, 1)])
    grey = [paint(h, kind="stone") for h in (0x7d7a74, 0x68665f, 0x8c887f)]; f.on("load", [crag((rnd.uniform(-0.24, 0.24), y, 0.80 + 0.30 * (y + 0.3) * 0.8 + z), rnd.uniform(0.085, 0.13), i, grey[i % 3]) for i, (y, z) in enumerate(((-0.22, 0), (-0.05, 0), (0.12, 0.02), (0.28, 0.04), (-0.14, 0.0), (0.04, 0.02), (0.20, 0.05), (0.36, 0.04), (0.02, 0.15), (0.18, 0.18), (0.30, 0.20), (0.12, 0.28)))])
    f.on("post", [tube([(x * 0.33, 0.50, 0.96), (x * 0.35, 0.50, 1.50)], [0.012, 0.010], pole, seg=8) for x in (-1, 1)], [mesh([V((-0.33 + 0.165 * i + 0.055 * u, 0.50, 1.47 - 0.05 * math.sin(3.14 * (i + 0.33 * u) / 4) - z)) for u, z in ((-0.9, 0), (0.9, 0), (0.9, 0.15), (-0.9, 0.15))], [(0, 1, 2, 3)], team if i % 2 == 0 else paint(0xf0ece0)) for i in range(5)], rope([(-0.34, 0.50, 1.47), (0, 0.50, 1.42), (0.34, 0.50, 1.47)], 0.006))
    for n, c in C.items(): f.on(n, wheel(0.25, 0.050, 8, c))
    engines.enlarge(f, 1.15); k = (0, 3, 1, 2)[w]; wool_legs(f, w); fleece(f, w, 0.72, 1.0, 5 + w, 0.035); cloths(f, w); sleeves(f, team, 0.92, skin=FACES[k]["skin"], to=0.70); f.on("chest", ruff_cloth(team)); h = face(f, k, 0.22, True); f.on("head", h.add(cap(team, paint(0xd9d2c0)))) if w % 2 == 0 else None
    x = 0.92 if w % 2 == 0 else -0.92; guard = dict(STAND, handR=(-0.32, -0.26, 1.06), haftR=(-0.2, -1, 0.1), handL=(0.32, -0.26, 1.06), haftL=(0.2, -1, 0.1), spine=(3, 0, 0)); return serve(f, guard, (x, 0.44, -34 if x > 0 else 34), (0, 1.30, 0), 0.0, 50.0, 0.05)


def aside(spec, turn=40): v, pose, _, at = spec['who'][0]; return {**spec, 'who': [(v, pose, turn, at), *spec['who'][1:]]}  # an archer looks past the bow
def high(a, b, c, **k): return card(a, b, c, **{"team": CARD, "look": (0.02, 0, 1.53), **k})
away = dict(haftR=(0.05, 0.10, 1))
cliff_guard.card = high(dict(handR=(-0.40, -0.30, 1.10), haftR=(-0.62, -0.12, 1), handL=(0.28, -0.34, 0.92), shield=(0, -1, 0.05)), dict(haftR=(-0.5, 0.2, 1)), {}); stone_spears.card = high(dict(handR=(-0.36, -0.28, 1.02), haftR=(-0.45, -1, 0.50), elbowR=(-1, 0.5, 0.1), handL=(0.28, -0.32, 0.92)), away, away)
rest = dict(handL=(0.36, -0.30, 1.12), haftL=(-0.06, 0.12, 1), handR=(-0.26, -0.24, 0.98), draw=(0, 0, 0)); high_archers.card = high({**rest, "haftL": (-0.30, 0.10, 1), "handR": (-0.27, -0.12, 1.02), "elbowR": (-1, 0.5, 0.1), "haftR": (0.9, -0.2, 0.2), "draw": (0, 0, 0)}, rest, dict(rest, handL=(0.38, -0.22, 1.05))); wind_archers.card = (high({**rest, "handL": (0.36, -0.36, 1.18), "haftL": (0.22, 0.05, 1), "handR": (-0.26, -0.26, 1.00)}, rest, dict(rest, handL=(0.38, -0.22, 1.05))))
peak_runners.card = high(dict(handR=(-0.36, -0.34, 1.16), haftR=(-0.45, -0.2, 1)), {}, {}); horn_bearers.card = {**high(dict(handL=(0.42, -0.28, 0.95), haftL=(-0.18, 0.12, -1), handR=(-0.34, -0.22, 1.02), haftR=(-0.7, -0.4, -0.5)), dict(handR=(-0.34, -0.20, 1.02), haftR=(-0.6, -0.4, -0.6)), dict(handR=(-0.34, -0.20, 1.02), haftR=(-0.6, -0.4, -0.6), handL=(0.44, -0.18, 1.08), haftL=(0.34, 0.05, 1))), "close": 0.215}
goat_riders.card = {**high({}, {}, {}, lens=158), "close": 0.155, "look": (0.02, 0, 1.6), "who": [("a", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.35, -1, 0.50), elbowR=(-0.6, 1, 0.1), spine=(5, 0, 4), head=(-3, 0, -14), crane=(12, 0, 24)), 18, (0.02, -0.55, 0)), ("b", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.10, -1, 0.42), elbowR=(-0.6, 1, 0.1), head=(0, 0, 8), crane=(0, 0, 8)), -14, (-0.62, 0.75, 0)), ("c", dict(head=(0, 0, -4), haftR=(-0.30, -1, 0.6)), 30, (0.66, 0.75, 0))]}
avalanche.card = {**high({}, {}, {}, lens=140), "look": (0.02, 0, 1.36), "who": [("a", dict(crew=(0.78, -0.76, -14), head=(-1, 0, 4), handR=(-0.24, -0.14, 0.98), elbowR=(-1, 0.4, 0), draw=(0, 1, 0)), 16, (-0.46, 0.30, 0)), ("b", dict(crew=(-1.00, 0.18, 18), draw=(0, 1, 0)), 0, (0.24, 0.55, 0)), ("d", dict(crew=(0.90, 0.0, -20), draw=(0, 1, 0)), 0, (0.02, 1.70, 0))]}
UNITS = (cliff_guard, stone_spears, high_archers, goat_riders, avalanche, horn_bearers, peak_runners, wind_archers)
