"""The kingdom: wool, leather, dented steel, painted shields. Farmers' faces."""
from outfit import *
from mounts import *
from engines import *

FACES = [dict(age=0.55, frown=0.6, jaw=1.10, chin=1.12, brow=1.18, nose=1.12, wide=1.03, stubble=0.7, stubble_hex=0x4a3020, skin=0xb98564, iris=0x5a4a34),
         dict(age=0.12, frown=0.3, lid=0.22, jaw=0.90, chin=0.90, nose=0.86, snub=0.8, wide=0.95, long=1.04, eye=1.02, skin=0xcb9a78, iris=0x5f7f94, stubble=0.6, stubble_hex=0x6a5236),
         dict(age=1.0, frown=0.7, nose=1.24, hook=1.0, nose_long=0.6, cheek=1.18, fat=-0.6, long=1.06, wide=0.96, lid=0.36, skin=0xb98262, stubble=0.7, stubble_hex=0x8a8278, iris=0x6d7f6a),
         dict(age=0.25, jaw=0.98, chin=0.92, brow=0.86, nose=1.22, snub=0.5, lips=1.12, fat=0.6, wide=1.05, long=0.95, lid=0.28, frown=0.3, skin=0x8a5a3c, lip=0x7c4038, iris=0x2c1a10, stubble=0.3, stubble_hex=0x1c1410),
         dict(age=0.65, frown=0.5, jaw=1.18, chin=1.22, nose=1.32, snub=0.3, fat=0.9, brow=1.10, wide=1.08, long=0.97, lid=0.32, blush=1.0, skin=0xcc9076, stubble=0.6, stubble_hex=0x9a5a30, iris=0x5f8088),
         dict(age=0.35, frown=0.8, jaw=0.92, chin=1.02, nose=0.98, nose_long=0.5, hook=0.7, cheek=1.12, fat=-0.4, wide=0.92, long=1.10, lid=0.27, skin=0xa87652, stubble=0.8, stubble_hex=0x1c1612, iris=0x3a2a1a),
         dict(age=0.85, frown=1.0, jaw=1.06, chin=0.95, brow=1.36, nose=1.16, nose_long=-0.3, cheek=1.22, fat=-0.5, lid=0.34, low=0.18, scar=1, skin=0xa8745a, stubble=0.8, stubble_hex=0x6a6258, iris=0x7f949c),
         dict(age=0.0, frown=0.2, jaw=0.86, chin=0.80, brow=0.72, nose=0.78, snub=1.0, eye=1.05, lips=1.0, fat=0.3, lid=0.24, wide=0.97, long=0.96, freckles=0.8, skin=0xd2a080, iris=0x6a7a4a, stubble=0.3, stubble_hex=0x8a6238)]
HAIR = (0x4a2e18, 0x7a5a30, 0x8a8378, 0x20140e, 0x8a4420, 0x1a1310, 0x5c564e, 0x9a6a3a)
WHISKERS = (({"length": 1.3},), (), ({"length": 2.0},), ({"length": 1.7, "only": "lip"},), ({"length": 2.6, "only": "lip"}, {"length": 0.8, "moustache": False}), ({"length": 1.5, "only": "lip"}, {"length": 2.2, "only": "chin"}), ({"length": 1.4},), ())  # what each face wears when a unit asks for no beard; beard=0 is clean-shaven
WOMAN = {k: (lambda x, a=a, b=b: a + (x - 1) * b) for k, a, b in (("jaw", 0.85, 0.3), ("chin", 0.84, 0.3), ("brow", 0.76, 0.2), ("nose", 0.88, 0.5))}  # the same measures on a woman's face
STAND = dict(root=(0, 0, -0.045), hips=(0, 0, -14), spine=(4, 0, -6), head=(0, 0, 14), footL=(0.02, -0.17, 0), footR=(-0.05, 0.15, 0), stepL=(0, 0, 4), stepR=(0, 0, -30), kneeL=(0.2, -1, 0), kneeR=(-0.5, -1, 0))


def head(f, w, seed=0, beard=None, brows=0.9, **change):
    """Face number `w` of the kingdom, changed as told; `beard` in centimetres. Returns the head, to put hair and hats on."""
    her = kit.fine and kit.cast and kit.cast[1] != "militia" and kit.cast[2] == 1 + sum(map(ord, kit.cast[1])) % 2
    if her: beard, brows, change = 0, 0.65, {**{k: hers(FACES[w].get(k, 1)) for k, hers in WOMAN.items()}, "fair": 0.45, "her": 1.0, "fat": max(0.15, FACES[w].get("fat", 0)), **change, "stubble": 0.0}  # one of the two mates on a card is a woman
    h = Head(heads.face(**{**FACES[w], "scalp": HAIR[w], **change}), head_at(f)); h.brows(HAIR[w], brows); h.lashes()
    if beard: h.beard(HAIR[w], beard)
    elif beard is None and WHISKERS[w]: [h.beard(HAIR[w], **{"count": 26000, **k}) for k in WHISKERS[w]]
    if not beard: h.shaved()
    if her:  # whatever hair the unit asks for, hers is long and seen from the front
        def long_hair(*a, **k): del h.hair; tresses(f, h, HAIR[w], 0.30, 3, style=("braid", "front", "open")[(sum(map(ord, kit.cast[1])) + 2) % 3], over=True); return []
        h.hair = long_hair
    return h


def settle(f, guard, march, attack, breath=1.6, **more):
    f.moves = dict(idle=moves.idle(guard, breath), walk=moves.walk(march), attack=attack, hit=moves.hit(guard), die=moves.die(guard), **more); f.guard = guard; return f


def spearmen(v):
    """Ash spears, oval shields and one simple order: stay in the line."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.62)); g = f.rig; team, hide = paint(TEAM), leather(0x5c3c24); wool = paint((0x8b7a5c, 0x6f6a5a, 0x7d6a4c, 0x6a5f4e)[w])
    trousers(f, paint((0x5d4a36, 0x4c4a44, 0x5a4a3a, 0x4a4038)[w]), leather(0x4a3020), wrap=paint(0xa89a78)); padded(f, team, 0.62, 5 + w); f.skin(["pelvis", "spine"], *belt(0.975, 0.186, 0.152, hide)); f.on("pelvis", pouch((0.16, -0.08, 0.955)))
    sleeves(f, wool, 1.06, skin=FACES[w]["skin"]); f.skin(["chest"], ruff_cloth(wool))
    shoulders(f, iron(), 0.82, 1)
    h = head(f, w, beard=(3.0, None, 4.2, None)[w]); f.on("head", h.parts); hood(f, h, mail(0x7d848f)) if w % 2 == 0 else cloth_hood(f, h, wool, deep=0, cape=9, helm=True); f.on("head", h.add(helm("kettle" if w % 2 == 0 else "spangen", iron(), iron(), nasal=w == 3)))
    f.on("handR", held(g, "R", spear(2.05, blade=0.28, wide=0.046, low=0.42), 1.1)); f.on("shield", place(round_shield(0.255, 1.42, sign=LINEN), joint(f, "shield") + V((0, -0.13, 0)))); f.trail = blade_line(g, "R", 0.75, 1.30, 1.1); f.thrusts = True
    guard = dict(STAND, handR=(-0.42, -0.16, 1.14), haftR=(-0.14, 0.16, 1), handL=(0.20, -0.33, 1.10), shield=(0.12, -1, 0.05)); march = dict(guard, hips=(0, 0, -6), haftR=(-0.10, 0.22, 1), handL=(0.24, -0.30, 1.08))
    return settle(f, guard, march, moves.thrust(guard))


def ruff_cloth(mat, z=1.435, r=0.098): return tube([(r * math.sin(q), 0.018 - r * 0.92 * math.cos(q), z - 0.012 * math.cos(q)) for q in np.linspace(0, 6.283, 30)], [(0.020, 0.024)] * 30, mat, seg=10, n=1)


def archers(v):
    """Yew bows, brown hoods, a sheaf of arrows."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.64)); g = f.rig; team = paint(TEAM); brown = paint((0x4d4a2a, 0x4a3a26, 0x5a4a2c, 0x3f4430)[w]); skin = FACES[w]["skin"]
    trousers(f, paint((0x6d6348, 0x5a5146, 0x4f4a3c, 0x655a40)[w]), leather(0x4a3020), tall=20); coat(f, team, 0.66, 1.0, 3 + w, edge=paint(LINEN)); f.skin(["pelvis", "spine"], *belt(0.975, 0.174, 0.140, leather(0x4a2f1c))); f.on("pelvis", pouch((-0.16, -0.07, 0.955)), scabbard((0.17, 0.05, 0.95), 0.40))
    sleeves(f, paint(0xb9a982), 0.96, skin=skin, grip=(0.5, 1.25)); f.on("foreL", bracer(g, "L", leather(0x5c3a22), (0.060, 0.047), (0.40, 0.92), leather(DARK))); quiver(f)
    h = head(f, (0, 3, 2, 1)[w], beard=(None, None, 3.0, None)[w]); f.on("head", h.parts); cloth_hood(f, h, brown, cape=4, seed=w, **(dict(deep=0, throat=4, helm=True) if w == 0 and kit.fine else dict(helm=w % 2 == 1)))
    if w % 2: f.on("head", h.add(cap(brown, paint(0x3f2f20))))
    bow(f, 0.86, paint(0xd6b070, kind="leather", grain=0.4), curve=0.19, thick=1.12)
    guard = dict(STAND, hips=(0, 0, -24), head=(2, 0, 24), root=(0, 0, 0), spine=(-1, 0, -4), handL=(0.38, -0.36, 1.12), haftL=(0.16, -0.06, 1), handR=(0.10, -0.32, 1.00), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); march = dict(guard, hips=(0, 0, -8), **moves.TRAIL)
    return settle(f, guard, march, moves.shoot(guard))


def fork(length=1.75):
    a, b = -length * 0.42, length * 0.58; m = iron(); out = [tube([(0, 0, a), (0.01, 0, 0.1), (0, 0, b)], [0.017, 0.0165, 0.015], paint(0xb8986a, kind="leather", grain=0.6), seg=12), tube([(0, 0, b - 0.06), (0, 0, b + 0.03)], [0.019, 0.013], m, seg=10)]
    return out + [tube([(0, 0, b), (x * 0.9, 0.0, b + 0.05), (x, 0.012, b + 0.15), (x * 0.94, 0.0, b + 0.32)], [0.0085, 0.0085, 0.007, 0.002], m, seg=8, round_ends=False) for x in (-0.085, 0.001, 0.085)]


def cleaver():
    m = steel(); b = plate([(-0.03, 0.09), (0.075, 0.09), (0.095, 0.20), (0.090, 0.34), (-0.03, 0.36)], 0.012, m, 0.004); return [b, tube([(0, 0, 0.10), (0, 0, -0.08)], [0.016, 0.018], paint(0x5a3a22, kind="leather"), seg=12)]


def door():
    """Three planks and two iron bands, taken off its hinges."""
    rnd = random.Random(4); wood = [paint(h, kind="leather", grain=0.9) for h in (0x7d5c38, 0x6e5030, 0x866542)]; out = [box((0.150, 0.026, 0.86 + rnd.uniform(-0.02, 0.02)), (-0.155 + 0.155 * i, 0, 0), wood[i], 0.006) for i in range(3)]
    return out + [box((0.475, 0.012, 0.050), (0, -0.018, z), iron(), 0.003) for z in (-0.28, 0.28)] + [ball((x, -0.026, z), 0.009, iron()) for z in (-0.28, 0.28) for x in (-0.19, 0, 0.19)] + [place(plate([(math.cos(q) * 0.028, math.sin(q) * 0.028) for q in np.linspace(0, 6.28, 16, endpoint=False)], 0.010, brass(), 0.002), (0.17, -0.022, 0))]


def militia(v):
    """Bakers, millers and a priest, with pitchforks, cleavers and a door used as a shield."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.60)); g = f.rig; team = paint(TEAM); skin = FACES[(2, 0, 3, 1)[w]]["skin"]; shirt = paint((0xc2b48e, 0xb8ac90, 0x9a8a68, 0x8a7a62)[w])
    trousers(f, paint((0x6a5a44, 0x54493c, 0x5e5446, 0x4e463c)[w]), leather(0x5a3d26), tall=9, wrap=None if w % 2 else paint(0x9a8c6c)); coat(f, shirt, 0.70, 1.02, 7 + w, loose=0.012, fold=1.2); f.skin(["pelvis", "spine"], *belt(0.975, 0.186, 0.152, leather(0x4a2f1c), buckle=False))
    sleeves(f, shirt, 1.08, to=0.62 if w % 2 else 0.80, skin=skin)
    h = head(f, (2, 0, 3, 1)[w], beard=(3.4, None, None, 2.4)[w]); f.on("head", h.parts)
    if w % 2 == 0:  # the farmer: a jerkin and a neckerchief in the side's colour, a straw hat, a pitchfork
        f.skin(TORSO, draped([(0.94, 0.224, 0.188, 0.02, 0.5), (1.0, 0.220, 0.184, 0.02, 0.5), (1.16, 0.246, 0.196, 0.012, 0.8), (1.30, 0.246, 0.180, 0.012, 0.6), (1.40, 0.204, 0.138, 0.015, 0.3), (1.435, 0.13, 0.105, 0.02, 0)], team, 160, 9, 0.032, 7)); f.skin(["chest"], ruff_cloth(team, 1.436, 0.104))
        f.on("head", h.hair(HAIR[2 + w // 2], 5.0, under=7.0, count=16000, lift=0.4), h.add(straw_hat())); f.on("handR", held(g, "R", fork(), 1.1)); f.trail = blade_line(g, "R", 0.75, 1.25, 1.1); f.thrusts = True
        guard = dict(STAND, handR=(-0.32, -0.16, 0.98), haftR=(0.40, -0.42, 0.95), two=(0.34, 0, 0), elbowL=(1, 0.3, -0.6), spine=(3, 0, -8)); march = dict(guard, hips=(0, 0, -6)); f = settle(f, guard, march, moves.thrust(guard)); f.moves["die"] = moves.die(guard, way=0); return f
    # the butcher: a long apron in the side's colour, a cleaver, a door on his arm
    o, tie = flap(g, "apron", (0, -0.165, 1.00), 0.170, 0.46, team, 3, rag=0.0); f.by(tie, o); f.skin(TORSO, bib(team)); f.on("head", h.hair(HAIR[0], 3.4, count=26000, lift=0.45), h.add(cap(paint(0xcfc4a4))) if w == 3 else [])
    f.on("handR", held(g, "R", cleaver(), 1.15, 1.25, 0)); f.on("shield", place(door(), joint(f, "shield") + V((0, -0.11, -0.02)))); f.trail = blade_line(g, "R", 0.12, 0.42, 1.15)
    guard = dict(STAND, handR=(-0.50, -0.30, 1.10), haftR=(-0.5, 0.5, 0.95), handL=(0.22, -0.32, 1.06), shield=(0.12, -1, 0.05)); march = dict(guard, hips=(0, 0, -6), handL=(0.24, -0.30, 1.04)); return settle(f, guard, march, moves.slash(guard))


def bib(mat):
    """The upper half of an apron, with its strap."""
    n, k = 12, 17; rows = [[V((u * (0.155 - 0.045 * r / n), 0.008 - (0.188 - 0.014 * r / n) * math.sqrt(max(0.05, 1 - (u * 0.62) ** 2)), 0.98 + 0.34 * r / n)) for u in np.linspace(-1, 1, k)] for r in range(n + 1)]
    o = mesh([p for r in rows for p in r], [(i * k + j, i * k + j + 1, i * k + j + k + 1, i * k + j + k) for i in range(n) for j in range(k - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    return [o] + [tube([(s * 0.105, -0.140, 1.315), (s * 0.118, -0.10, 1.40), (s * 0.095, 0.04, 1.455)], [(0.006, 0.016)] * 3, mat, seg=8, side=(1, 0, 0)) for s in (-1, 1)]


def captain(v):
    """A veteran in half plate with a plumed helmet, and two guards who have stopped asking questions. Gilded edges and white cloaks: nobody else has them."""
    w = "abcd".index(v); lead = w == 0; f = person(skirt=(0.97, 0.60)); g = f.rig; team = paint(TEAM); st = steel(); m_ = mail(); gold = paint(0xd8a83e, metal=True, rough=0.36)
    trousers(f, m_, leather(0x4a2f1c), tall=19)
    for s in "LR": f.on(f"shin{s}", knee_plate(g, s, gold, 1.05), greave(g, s, st))
    coat(f, team, 0.62, 1.0, 5 + w, stripe=0.0 if lead else 0.05, edge=paint(0xd2a23c)); f.skin(["spine", "chest"], cuirass(st, gold, 0.013)); cape(f, paint(LINEN), 0.34, 0.50, w); f.skin(["pelvis", "spine"], *belt(0.975, 0.178, 0.146, leather(0x4a2f1c))); f.on("pelvis", scabbard((0.175, 0.05, 0.955)))
    sleeves(f, m_, 1.0, glove=leather(0x4a3222))
    for s in "LR": f.on(f"fore{s}", bracer(g, s, st, (0.064, 0.050), (0.34, 0.96))); 
    shoulders(f, st, 1.12 if lead else 1.0, 3, gold)
    h = head(f, (2, 0, 1, 3)[w], beard=(3.2, 2.0, None, None)[w], brows=1.2, **(dict(scar=1, frown=1.0) if lead else {})); f.on("head", h.parts); hood(f, h, m_); f.on("head", h.add(helm("spangen", st, gold, nasal=not lead)))
    if lead:
        top = head_at(f) + V((0, 0.007, HEAD * 15.6)); g.hang("plume", "head", tuple(top), tuple(top + V((0, 0.26, -0.02))), 34, 5, 0.6); spots = [(top + V((0, 0.03 * i - 0.05, -0.012 * abs(i - 2))), (0.25 * math.sin(i * 2.1), 0.5 + 0.16 * i, 1.0)) for i in range(6)]
        f.by(lambda P: (lambda k: {"head": 1 - k, "plume": k})(np.clip(np.linalg.norm(P - np.array(top), axis=1) / 0.16, 0, 1)), crest(hair_paint(TEAM), spots, 0.34))
        f.on("handR", held(g, "R", sword(0.86, 0.036, trim=brass()), 1.25, roll=90)); f.trail = blade_line(g, "R", 0.45, 0.94)
        guard = dict(STAND, spine=(0, 0, -6), handR=(-0.44, -0.24, 1.14), haftR=(-0.40, 0.10, 1), handL=(0.38, -0.30, 1.06), elbowL=(0.7, 0.8, -0.5), haftL=(-0.3, -0.8, 0.5)); march = dict(guard, hips=(0, 0, -6), handL=(0.37, -0.08, 1.00)); settle(f, guard, march, moves.slash(guard)); f.moves["walk"] = moves.walk(march, free=2.2); return f
    f.on("handR", held(g, "R", halberd(), 1.15)); f.on("shield", place(heater(w=0.20, h=0.31, face=paint(LINEN, kind="bone"), pale=paint(TEAM, kind="bone"), rim=gold), joint(f, "shield") + V((0, -0.12, 0)))); f.trail = blade_line(g, "R", 0.62, 1.02, 1.15)
    guard = dict(STAND, handR=(-0.42, -0.18, 1.12), haftR=(-0.16, 0.12, 1), handL=(0.22, -0.32, 1.10), shield=(0.12, -1, 0.05)); return settle(f, guard, dict(guard, hips=(0, 0, -6)), moves.cleave(guard))


def greave(g, s, mat):
    _, a, b = g.bones[f"shin{s}"]; a, b = V(a), V(b); return tube([a.lerp(b, t) + V((0, -0.012, 0)) for t in (0.14, 0.35, 0.65, 0.92)], [0.066, 0.076, 0.066, 0.058], mat, seg=24)


def cuirass(mat, trim, edge=0.0085):
    """Breast and back plate with a ridge down the front."""
    rows = [(0.990, 0.196, 0.162, 0.02), (1.03, 0.198, 0.164, 0.02), (1.14, 0.222, 0.186, 0.012), (1.26, 0.225, 0.188, 0.010), (1.35, 0.206, 0.164, 0.012), (1.405, 0.152, 0.128, 0.016)]; n = 64; rings = []
    for z, a, b, y in spline(rows, 6): rings.append([V((math.cos(q) * a, y + math.sin(q) * b * (1 + 0.075 * math.exp(-(math.cos(q) / 0.16) ** 2) * (math.sin(q) < 0)), z)) for q in (2 * math.pi * j / n for j in range(n))])
    k = len(rings); o = mesh([p for r in rings for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008
    return [o] + [tube(r + r[:1], [edge] * (n + 1), trim, seg=8, n=1) for r in (rings[0], rings[-1])]


def halberd(length=1.75):
    a, b = -length * 0.42, length * 0.58; m = steel(); z = b - 0.02
    return [tube([(0, 0, a), (0, 0, b)], [0.0175, 0.016], paint(0xb08c5c, kind="leather", grain=0.5), seg=12), plate([(0.015, z - 0.14), (0.10, z - 0.17), (0.19, z - 0.12), (0.205, z + 0.02), (0.17, z + 0.12), (0.09, z + 0.03), (0.015, z + 0.04)], 0.014, m, 0.005), plate([(-0.015, z + 0.02), (-0.15, z - 0.09), (-0.05, z - 0.07), (-0.015, z - 0.09)], 0.012, m, 0.004), tube([(0, 0, z - 0.16), (0, 0, z + 0.08), (0, 0, z + 0.34)], [(0.020, 0.018), (0.017, 0.012), (0.001, 0.001)], m, seg=8, round_ends=False)]


def lance(length=2.3):
    a, b = -0.55, length - 0.55; wood = paint(LINEN, kind="bone"); team = paint(TEAM, kind="bone"); out = [tube([(0, 0, a), (0, 0, -0.12), (0, 0, -0.06), (0, 0, 0.07)], [0.026, 0.030, 0.017, 0.017], wood, seg=14, n=2), tube([(0, 0, 0.09), (0, 0, b)], [0.030, 0.014], wood, seg=14), *aim(dome(0.085, 0.10, steel(), 0.006), V((0, 0, 0.07)), (0, 0, 1)), tube([(0, 0, b - 0.01), (0, 0, b + 0.05), (0, 0, b + 0.13)], [0.017, 0.013, 0.001], steel(), seg=10, round_ends=False)]
    for i in range(4): z = 0.25 + 0.36 * i; out.append(tube([(math.cos(q) * 0.0275 * (1 - z / 4.4), math.sin(q) * 0.0275 * (1 - z / 4.4), z + 0.030 * q) for q in np.linspace(0, 6.283, 20)], [(0.030, 0.004)] * 20, team, seg=6, n=1, side=(0, 0, 1)))
    return out


def knights(v):
    """Full plate on heavy horses in cloth to the knees. Expensive, and they will tell you so."""
    w = "abcd".index(v); s = Steed(HORSE); g = Mounted(R.HUMAN, s); g.skirt_span = (0.97, 0.66); panels(g, 0.97, 0.66, 0.17, 0.135); f = Body(g); f.size = 0.82; team, st, m_ = paint(TEAM), steel(), mail(); gold = brass()
    horse(f, ((0x4a3022, 0x3a261c), (0xb9b2a6, 0x9a938a), (0x2a2220, 0x1e1816), (0x7a4a2a, 0x5f3a22))[w], (0x1c1614, 0xd8d2c6, 0x14100e, 0x2a1c12)[w], 0.6, girth=1.04, leg=1.08, seed=w); gilt = paint(0xd2a13c); tower = [(-0.10, 0.70), (0.10, 0.70), (0.10, 0.89), (0.135, 0.89), (0.135, 0.97), (0.075, 0.97), (0.075, 0.935), (0.032, 0.935), (0.032, 0.97), (-0.032, 0.97), (-0.032, 0.935), (-0.075, 0.935), (-0.075, 0.97), (-0.135, 0.97), (-0.135, 0.89), (-0.10, 0.89)]; star = [((0.062 if i % 2 == 0 else 0.027) * math.sin(i * math.pi / 5), 1.065 + (0.062 if i % 2 == 0 else 0.027) * math.cos(i * math.pi / 5)) for i in range(10)]; caparison(f, team, 0.60, paint(LINEN), gilt, [([(y + 0.36, z + 0.03) for y, z in o], m) for o, m in ((tower, paint(LINEN)), (star, gilt))]); chanfron(f, st, gold); tack(f)
    trousers(f, m_, leather(0x3a2a20), tall=18)
    for side in "LR": f.on(f"shin{side}", knee_plate(g, side, st, 1.1), greave(g, side, st)); f.on(f"thigh{side}", tube([joint(f, f"thigh{side}").lerp(joint(f, f"shin{side}"), t) + V((0, -0.012, 0)) for t in (0.25, 0.6, 0.92)], [0.106, 0.098, 0.080], st, seg=24))
    coat(f, team, 0.72, 1.0, 5 + w, edge=paint(LINEN)); f.skin(["spine", "chest"], cuirass(st, gold)); f.skin(["pelvis", "spine"], *belt(0.975, 0.182, 0.150, leather(0x4a2f1c))); sleeves(f, m_, 1.0, glove=st); shoulders(f, st, 1.15, 3, gold)
    for side in "LR": f.on(f"fore{side}", bracer(g, side, st, (0.066, 0.052), (0.30, 0.98)))
    h = head(f, w, beard=(2.4, None, 3.0, None)[w]); f.on("head", h.parts); hood(f, h, m_); f.on("head", h.add(great_helm(st, gold) if w % 2 == 0 else helm("spangen", st, gold, nasal=True)))
    top = head_at(f) + V((0, 0.007, HEAD * 15.4)); g.hang("plume", "head", tuple(top), tuple(top + V((0, 0.26, -0.02))), 34, 5, 0.6); spots = [(top + V((0, 0.02 * i - 0.03, -0.01 * abs(i - 1))), (0.3 * math.sin(i * 2.1), 0.6 + 0.2 * i, 1.0)) for i in range(4)]
    f.by(lambda P: (lambda k: {"head": 1 - k, "plume": k})(np.clip(np.linalg.norm(P - np.array(top), axis=1) / 0.16, 0, 1)), crest(hair_paint(TEAM), spots, 0.32))
    f.on("handR", held(g, "R", sword() if v == "c" else lance(), 1.25)); f.on("shield", place(heater(w=0.21, h=0.33), joint(f, "shield") + V((0, -0.12, 0)))); f.trail = blade_line(g, "R", 1.45, 1.78); f.thrusts = True
    f.moves, f.guard = ride(dict(handR=(-0.38, -0.14, 1.12), haftR=(-0.14, -0.10, 1), handL=(0.20, -0.32, 1.12), shield=(0.35, -1, 0.05), elbowL=(1, 0.4, -0.4), spine=(2, 0, 0)), blow="lance"); return f


def great_helm(mat, trim, rim=-6.5):
    """A closed helmet: a barrel with a cross of brass, slits and breath holes."""
    ring = lambda a, b, y, z, n=56: [V((math.cos(q) * a, y + math.sin(q) * b * (1.10 if math.sin(q) < 0 else 1.0), z + 1.4 * max(0, -math.sin(q)) ** 3 * (z < 0))) for q in (2 * math.pi * j / n for j in range(n))]; dark = paint(0x08080a)
    out = [loft([ring(a, b, 0.4, z) for z, a, b in ((rim - 3, 8.9, 10.6), (rim + 2, 9.3, 11.0), (3.0, 9.5, 11.2), (9.5, 8.6, 10.2), (13.0, 5.6, 6.8), (13.9, 0.3, 0.4))], mat)]; f = lambda x, z: V((x, 0.4 - 11.2 * 1.10 * math.sqrt(max(0, 1 - (x / 9.5) ** 2)) - 0.25, z))
    out += [tube([f(0, z) for z in np.linspace(rim - 3, 9.5, 8)], [(0.75, 0.22)] * 8, trim, seg=8, side=(1, 0, 0)), tube([f(x, 1.6) for x in np.linspace(-8.4, 8.4, 15)], [(0.22, 0.75)] * 15, trim, seg=8, side=(0, 1, 0))] + [tube([f(x * 1.4, 0.15), f(x * 3.4, 0.2), f(x * 6.2, 0.35)], [(0.30, 0.42)] * 3, dark, seg=8, side=(0, 1, 0)) for x in (-1, 1)]
    out += [ball(f(x * (1.8 + 1.5 * i), -3.2 - 1.6 * k), 0.30, dark) for x in (-1, 1) for i in range(3) for k in range(3)]; return headgear.barrel_helm(out, mat, trim, rim) if kit.fine else out




def carry(f, *things, both=False):
    """What the leader of a crew holds on the card: on the bone "cargo", built from the middle of the right wrist, or of the space between `both` hands."""
    f.rig.hug = both; p = f.rig.bones["handR"][1]; f.rig.bones["cargo"] = ("handR", p, p + (0, 0, 0.1)); f.on("cargo", *[place(o, tuple(p)) for o in flat(things)])


def catapult(v):
    """Two beams, a rope and a bucket, and a crew who no longer hear very well."""
    w = "abcd".index(v); k = 1.36; g = Crewed(R.HUMAN, MANGONEL, WHEELS); g.skirt_span = (0.97, 0.64); panels(g, 0.97, 0.64, 0.17, 0.135); f = Body(g); f.size = 0.90; team = paint(TEAM); skin = FACES[(3, 1, 2, 0)[w]]["skin"]; hide = leather((0x7a5a38, 0x6b4a2c)[w % 2])  # coats in the side's colour under a leather apron: beige crews on brown timber were a heap
    mangonel(f, team, flag=0.33 if w % 2 else -0.33); f.on("frame", box((0.44, 0.40, 0.014), (0, 0.36, 0.40), team, 0.004)); enlarge(f, k);  # a painted deck: from above the engine was all brown
    trousers(f, paint((0x5a4c3a, 0x4d4a44, 0x62523a, 0x4a4238)[w]), leather(0x4a3020), wrap=paint(0x9a8c6c)); coat(f, team, 0.64, 1.0, 4 + w); f.skin(["pelvis", "spine"], *belt(0.975, 0.174, 0.140, leather(0x4a2f1c))); f.on("pelvis", pouch((0.16, -0.07, 0.955)))
    o, tie = flap(g, "apron", (0, -0.165, 1.00), 0.180, 0.44, hide, 3, rag=0.0); f.by(tie, o); f.skin(TORSO, bib(hide)); sleeves(f, team, 0.98, skin=skin, to=0.70)
    h = head(f, (3, 1, 2, 0)[w], beard=(None, 3.2, None, 2.6)[w]); f.on("head", h.parts, h.hair(HAIR[(3, 1, 2, 0)[w]], 3.0, count=24000, lift=0.4)); wool = paint((0x7a6a4c, 0x59606a)[w % 2])
    f.on("head", h.add(cap(wool)) if w % 2 == 0 else h.add(headband(wool)))
    x = 0.76 if w % 2 == 0 else -0.76; guard = dict(STAND, handR=(-0.30, -0.16, 0.98), handL=(0.28, -0.16, 0.98), haftR=(-0.2, -1, 0.1), haftL=(0.2, -1, 0.1), spine=(4, 0, 0)); carry(f, rock((0, 0, 0.03), 0.125, 5), both=True); x *= 1.24; return serve(f, guard, (x, 0.52, -40 if x > 0 else 40), (0, 1.36, 0), thrown=15.0, kick=0.13)


def shortbows(v):
    """Poachers with a royal pardon: light bows, soft shoes, always already leaving."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.70)); g = f.rig; team = paint(TEAM); hide = leather((0x6b4a2c, 0x59422c, 0x75522f, 0x4f3c2a)[w]); k = (2, 3, 7, 1)[w]; skin = FACES[k]["skin"]
    trousers(f, paint((0x56593f, 0x4a4638, 0x5e5a48, 0x4c5240)[w]), leather(0x6a4c30), tall=9, wrap=paint(0x857a58)); coat(f, hide, 0.72, 0.98, 8 + w, rag=0.05); f.skin(["pelvis", "spine"], *belt(0.975, 0.172, 0.138, leather(0x3a2616))); f.on("pelvis", scabbard((0.17, 0.05, 0.95), 0.34), pouch((-0.16, -0.07, 0.955)), pouch((0.12, -0.12, 0.955)))
    sleeves(f, team, 0.94, skin=skin, to=0.76, grip=(0.5, 1.25)); f.on("foreL", bracer(g, "L", leather(0x4a2f1c), (0.058, 0.046), (0.40, 0.80))); quiver(f, count=6); cape(f, team, 0.80, 0.22, 2 + w, collar=hide); f.skin(["chest", "neck"], kerchief(team, w, 0.114))
    h = head(f, k, beard=(None, 1.6, None, 2.2)[w]); f.on("head", h.parts)
    f.on("head", h.hair(HAIR[k], 4.2, count=26000, lift=0.45), *(h.add(cap(paint((0x6a5534, 0, 0x56603a, 0)[w]), team), feather_()) if w % 2 == 0 else [h.add(headband(team))]))
    bow(f, 0.54, paint(0xcf9a5c, kind="leather", grain=0.4), curve=0.12, recurve=0.24, thick=1.2); guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.11), spine=(15, 0, 0), head=(-10, 0, 24), handL=(0.36, -0.34, 1.02), haftL=(0.24, -0.08, 1), handR=(0.10, -0.32, 0.98), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0), footL=(0.05, -0.10, 0), footR=(-0.04, 0.12, 0)); march = dict(guard, hips=(0, 0, -8), **moves.TRAIL)
    f = settle(f, guard, march, moves.shoot(guard)); f.moves["walk"] = moves.walk(march, 0.30, 0.15, lean=15.0); return f


def headband(mat):
    """A strip of cloth tied tight round the hair, knotted at the back."""
    if kit.fine: return headgear.tied_band(mat)
    ring = [(8.25 * math.cos(q), 0.7 + 9.95 * math.sin(q), 5.2 + 0.7 * math.sin(q)) for q in np.linspace(0, 6.283, 44)]; back = V((0, 10.5, 5.9)); band = tube(ring, [(1.15 + 0.12 * math.sin(5 * i), 0.30) for i in range(44)], mat, seg=10, n=1, side=(0, 0, 1)); band["room"] = (7.9, 9.5, 0.7, 4.3, 6.2, 99)
    return [band, ball(back, (1.1, 0.8, 1.0), mat)] + [tube([back, back + V((x * 1.4, 1.6, -2.2)), back + V((x * 2.2, 1.4, -5.4))], [(0.4, 0.2), (0.9, 0.16), (1.1, 0.12)], mat, seg=8, n=4) for x in (-1, 1)]


def kerchief(mat, seed=0, r=0.104, z=1.446):
    """A cloth folded and tied round the neck: three loose folds and a knot, not a ring."""
    out = [tube([((r + 0.010 * k + 0.004 * math.sin(3 * q + k + seed)) * math.sin(q), 0.012 - (r - 0.012 + 0.010 * k + 0.004 * math.sin(2 * q + 2 * k + seed)) * math.cos(q), z + 0.010 - 0.017 * k - (0.030 + 0.008 * k) * math.cos(q) + 0.004 * math.sin(4 * q + k)) for q in np.linspace(0, 6.283, 40)], [(0.017 + 0.004 * math.sin(2.3 * i + k), 0.013) for i in range(40)], mat, seg=10, n=1, side=(0.0, 0, 1)) for k in range(3)]; c = V((0.02, -0.006 - r, z - 0.058))
    return out + [ball(c, (0.019, 0.014, 0.016), mat)] + [tube([c, c + V((x * 0.018, -0.018, -0.035)), c + V((x * 0.030, -0.024, -0.075))], [(0.008, 0.006), (0.018, 0.005), (0.020, 0.003)], mat, seg=8, n=4) for x in (-1, 1)]


def feather_(mat=None):
    """A long quill in a hat band."""
    mat = mat or paint(0xb4552e); pts = [V((-8.8, 0.5 + 1.2 * t, 4 + 17 * t)) + V((-3 * t * t, 5 * t * t, 0)) for t in np.linspace(0, 1, 12)]; return [mesh([p + V((0.1, s * 1.7 * math.sin(math.pi * min(1, 0.12 + 0.9 * t)) ** 0.7, 0)) for t, p in zip(np.linspace(0, 1, 12), pts) for s in (-1, 0, 1)], [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(11) for j in range(2)], mat), tube(pts, [0.16] * 12, paint(0xe8dcc0), seg=6, n=1)]


def card(a, b, c, look=(0.02, 0, 1.50), lens=170, team=0x2f62c0):
    """Leader and two mates, waist up. Each argument changes that one's guard."""
    return dict(team=team, lens=lens, look=look, **{"from": (0.0, -7.0, 1.60)}, who=[("a", {**dict(hips=(0, 0, 10), spine=(3, 0, 8), head=(-1, -3, -16)), **a}, 18, (0.02, -0.35, 0)), ("b", {**dict(hips=(0, 0, 0), head=(-2, 3, -10)), **b}, -26, (-0.48, 0.45, 0)), ("c", {**dict(head=(-5, 0, 6)), **c}, 38, (0.48, 0.45, 0))])


spearmen.card = card(dict(handR=(-0.40, -0.24, 1.22), haftR=(-0.10, 0.10, 1), handL=(0.28, -0.34, 0.92), shield=(0.0, -1, 0.05)), dict(haftR=(-0.10, 0.12, 1)), dict(haftR=(-0.06, 0.12, 1)))
archers.card = card(moves.DRAWN, dict(moves.RESTED, handL=(0.34, -0.30, 1.05), haftL=(0.25, 0.1, 1)), dict(moves.RESTED, handL=(0.34, -0.30, 1.05), haftL=(0.12, 0.1, 1)))
militia.card = card(dict(two=(0, 0, 0), handR=(-0.30, -0.32, 0.83), haftR=(-0.26, 0.0, 1), handL=(0.36, -0.22, 1.02)), dict(handR=(-0.38, -0.26, 1.24), haftR=(-0.1, 0.2, 1)), dict(two=(0, 0, 0), handR=(-0.34, -0.20, 0.83), haftR=(0.14, 0.05, 1), handL=(0.36, -0.22, 1.02)))
captain.card = card(dict(handR=(-0.40, -0.24, 1.20), haftR=(-0.16, 0.05, 1)), dict(haftR=(-0.08, 0.12, 1)), dict(haftR=(0.0, 0.12, 1)))
knights.card = {**card({}, {}, {}, look=(0.02, 0, 1.63), lens=160), "who": [("a", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.02, -1, 0.34), elbowR=(-0.6, 1, 0.1), spine=(5, 0, 4), head=(-3, 0, -14), crane=(4, 0, 8)), 18, (0.02, -0.55, 0)), ("b", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.10, -1, 0.42), elbowR=(-0.6, 1, 0.1), head=(0, 0, 8), crane=(0, 0, 8)), -14, (-0.56, 0.75, 0)), ("c", dict(handR=(-0.40, -0.22, 1.24), haftR=(-0.12, 0.10, 1), head=(0, 0, -4)), 30, (0.60, 0.75, 0))]}
shortbows.card = card(moves.DRAWN, dict(moves.RESTED, handL=(0.32, -0.34, 1.12)), dict(moves.RESTED, handL=(0.34, -0.30, 1.05), haftL=(0.12, 0.1, 1)))
catapult.card = {**card({}, {}, {}, look=(0.02, 0, 1.20), lens=144), "who": [("a", dict(crew=(0.66, -0.80, -14), draw=(0, 1, 1), handR=(-0.14, -0.33, 1.12), handL=(0.14, -0.33, 1.12), haftR=(0.25, -0.25, 1), haftL=(-0.25, -0.25, 1), elbowR=(-1, 0.4, -0.6), elbowL=(1, 0.4, -0.6), spine=(-4, 0, 0), head=(-1, 0, 4)), 16, (-0.42, 0.30, 0)), ("c", dict(crew=(-0.98, -1.10, 14), draw=(0, 1, 0), handR=(-0.27, -0.16, 1.00), beam=(4, 0, 0)), 0, (0.32, 0.55, 0)), ("d", dict(crew=(0.86, -0.60, -20), draw=(0, 1, 0), holdR=(0.42, -0.34, 1.40), haftR=(1, -0.2, 0.1), beam=(-40, 0, 0)), 0, (0.02, 1.60, 0))]}
UNITS = (spearmen, archers, militia, knights, catapult, shortbows, captain)
