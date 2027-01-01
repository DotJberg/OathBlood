"""The kingdom's second eight: greatswords, halberds, big shields, green cloaks, fast ponies, a cart-sized crossbow, saws and mallets."""
from humans import *
from dwarves import crossbow_in_hand, bolts, wide_hat
from gear import crest


def two(guard, at=-0.24, **more):
    """A guard with both hands on the weapon."""
    return {**guard, "two": (at, 0, 0), **more}


def great_sword(length=1.18, metal=None, trim=None, wavy=False):
    """As tall as its owner: a long grip, side rings, a blunt stretch above the guard."""
    m, t = metal or steel(), trim or iron(); g = 0.075; w = lambda z: 0.030 * (1 - 0.30 * z / length) * (1 + (0.16 * math.sin(z * 34) if wavy and z > 0.25 else 0)); zs = np.linspace(0, length * 0.93, 26 if wavy else 7); sect = ((1, 0), (0.42, 1), (0.16, 0.55), (-0.16, 0.55), (-0.42, 1), (-1, 0), (-0.42, -1), (-0.16, -0.55), (0.16, -0.55), (0.42, -1))
    blade = loft([[V((a * w(z), b * 0.0085, g + z)) for a, b in sect] for z in zs] + [[V((a * 0.001, b * 0.001, g + length)) for a, b in sect]], m, smooth=False); cross = tube([(-0.20, 0, g + 0.02), (-0.10, 0, g), (0, 0, g - 0.005), (0.10, 0, g), (0.20, 0, g + 0.02)], [(0.017, 0.017), (0.013, 0.014), (0.018, 0.021), (0.013, 0.014), (0.017, 0.017)], t, seg=12)
    return [blade, cross, plate([(-0.028, g + 0.20), (-0.070, g + 0.225), (-0.028, g + 0.25)], 0.012, m, 0.003), plate([(0.028, g + 0.25), (0.070, g + 0.225), (0.028, g + 0.20)], 0.012, m, 0.003), tube([(0, 0, g), (0, 0, -0.18), (0, 0, -0.36)], [(0.0165, 0.0145), (0.0185, 0.0165), (0.0145, 0.0125)], leather(0x4a2c1a), seg=14), ball((0, 0, -0.385), (0.030, 0.026, 0.032), t)] + [ball((0, y, g + 0.005), (0.032, 0.010, 0.030), t) for y in (-0.022, 0.022)]


def slashed(f, a, b, w, seed=3):
    """Puffed sleeves with the other colour showing through the cuts."""
    for i, s in enumerate("RL"):
        p, q = joint(f, f"arm{s}"), joint(f, f"fore{s}"); c = p.lerp(q, 0.42); d = (q - p).normalized(); u = d.cross(V((0, 1, 0))).normalized(); n = d.cross(u); f.on(f"arm{s}", tube([p.lerp(q, t) for t in (0.02, 0.18, 0.45, 0.72, 0.88)], [0.080, 0.112, 0.122, 0.106, 0.072], a, seg=30, n=8), [tube([p.lerp(q, t) + (u * math.cos(k) + n * math.sin(k)) * r for t, r in ((0.10, 0.100), (0.28, 0.121), (0.48, 0.126), (0.70, 0.112), (0.84, 0.084))], [(0.006, 0.002), (0.017, 0.007), (0.020, 0.008), (0.015, 0.006), (0.005, 0.002)], b, seg=8, n=3) for k in np.linspace(0, 6.283, 7, endpoint=False)])


def greatblades(v):
    """Two-handed swords as tall as their owners, swung by people paid double to stand in front."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.70)); g = f.rig; team = paint(TEAM); pale = paint((0xd8c8a0, 0xc8a850, 0xd0c4ac, 0xb8a078)[w]); trousers(f, team if w % 2 == 0 else paint(0x6a5a44), leather(0x4a2f1c), r=(0.112, 0.082, 0.056), tall=13, wrap=pale); coat(f, team, 0.74, 1.02, 4 + w, stripe=0.05, edge=pale); f.skin(["spine", "chest"], cuirass(steel(), iron())); f.skin(["pelvis", "spine"], *belt(0.975, 0.182, 0.150, leather(0x4a2f1c)))
    sleeves(f, paint((0x9a8a68, 0x8a7a5a, 0xa39470, 0x7f7258)[w]), 1.0, glove=leather(0x4a3222), grip=(1.25, 1.25)); slashed(f, team, pale, w); shoulders(f, steel(), 0.90, 1); [f.on(f"fore{s}", bracer(g, s, steel(), (0.062, 0.049), (0.42, 0.94))) for s in "LR"]
    h = head(f, w, beard=(4.0, 1.8, 5.0, None)[w], brows=1.2, **(dict(scar=1) if w == 0 else {})); f.on("head", h.parts, h.hair(HAIR[w], 3.6, count=22000, lift=0.3))
    if w % 2 == 0: f.on("head", h.add(wide_hat(paint((0x7a2f28, 0, 0x4a4036)[w])))); top = head_at(f) + V((0.13, 0.02, 0.16)); f.on("head", crest(hair_paint((0xe8e0cc, 0, 0xd8b050)[w]), [(top + V((0, 0.02 * i, 0.0)), (0.10, 0.9 + 0.1 * i, 0.55)) for i in range(4)], 0.26))
    else: f.on("head", h.add(helm("kettle", steel(), iron(), seed=w)))
    f.on("handR", held(g, "R", great_sword(1.16, wavy=w == 1), 1.25, 1.0, 90)); f.trail = blade_line(g, "R", 0.55, 1.22, 1.25); guard = two(dict(STAND, handR=(-0.26, -0.30, 1.10), haftR=(-0.42, 0.10, 1), elbowL=(1, 0.3, -0.6), spine=(4, 0, -4))); return settle(f, guard, dict(guard, hips=(0, 0, -6)), moves.cleave(guard, 1.05))


def halberdiers(v):
    """Town guards in steel caps. The hook pulls riders down, the axe does the rest."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.66)); g = f.rig; team = paint(TEAM); trousers(f, paint((0x5a5048, 0x4a4a50, 0x62564a, 0x504640)[w]), leather(0x4a2f1c), tall=19); padded(f, team, 0.66, 5 + w); f.skin(["spine", "chest"], draped([(1.02, 0.196, 0.162, 0.018, 0.2), (1.14, 0.222, 0.176, 0.012, 0.2), (1.28, 0.228, 0.170, 0.012, 0.2), (1.385, 0.200, 0.138, 0.015, 0.1), (1.425, 0.150, 0.124, 0.018, 0)], leather((0x6a4428, 0x5a3a26, 0x74502e, 0x50362a)[w]), 120, 3, 0.02, 7, 0.014), [ball(((0.226 - 0.03 * abs(z - 1.24)) * math.sin(q), 0.012 - 0.172 * math.cos(q), z), 0.0095, brass()) for z in (1.08, 1.17, 1.26, 1.34) for q in np.linspace(-1.2, 1.2, 9)])
    f.skin(["pelvis", "spine"], *belt(0.975, 0.186, 0.152, leather(0x3a2616))); f.on("pelvis", pouch((0.16, -0.08, 0.955)), scabbard((-0.175, 0.05, 0.95), 0.34)); sleeves(f, mail(0x7d848f), 1.02, glove=leather(0x4a3222)); shoulders(f, steel(), 0.94, 2); k = (6, 0, 3, 1)[w]; h = head(f, k, beard=(2.6, None, 1.2, 3.4)[w]); f.on("head", h.parts); hood(f, h, mail(0x7d848f)) if w % 2 else cloth_hood(f, h, paint(0x4c4a48), deep=0, cape=6, helm=True); f.on("head", h.add(helm("kettle" if w != 1 else "spangen", steel(), brass() if w == 0 else iron(), seed=w)))
    f.on("handR", held(g, "R", halberd(1.85), 1.15, 1.0, EDGE)); f.trail = blade_line(g, "R", 0.75, 1.22, 1.15); guard = two(dict(STAND, handR=(-0.30, -0.28, 1.16), haftR=(-0.22, 0.02, 1), elbowL=(1, 0.3, -0.6)), -0.30); return settle(f, guard, dict(guard, hips=(0, 0, -6)), moves.cleave(guard, 0.9, across=0.7))


def pavise(sign=0):
    """A shield as tall as a man, of bare boards in iron, a strip of the side's colour down the ridge; on a prop, flat side to the enemy. Stands on the ground at 0."""
    h, wd = 1.16, 0.30; bend = lambda x: 0.75 * x * x - 0.045 * math.exp(-(x / 0.055) ** 2); outline = [(-wd, 0.03), (wd, 0.03), (wd, h * 0.93), (wd * 0.6, h), (-wd * 0.6, h), (-wd, h * 0.93)]; n, m = 25, 13; P = [V((x, bend(x), 0.03 + (h - 0.03 - 0.075 * max(0, (abs(x) / wd - 0.6) / 0.4)) * z)) for z in np.linspace(0, 1, m) for x in np.linspace(-wd, wd, n)]
    face = mesh(P, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)], paint(0xd2ba90, kind="leather", grain=0.5)); face.modifiers.new("t", "SOLIDIFY").thickness = 0.022; edge = [P[j] for j in range(n)] + [P[i * n + n - 1] for i in range(1, m)] + [P[(m - 1) * n + j] for j in range(n - 2, -1, -1)] + [P[i * n] for i in range(m - 2, -1, -1)]; out = [face, tube(edge, [0.019] * len(edge), steel(), seg=8, n=1)]
    s = lambda x, z: V((x, bend(x) - 0.016, z)); out += [tube([s(x, z) for x in np.linspace(-wd * 0.97, wd * 0.97, 17)], [(0.022, 0.005)] * 17, steel(), seg=8, n=1, side=(0, 0, 1)) for z in (0.24, 0.90)] + [tube([s(0, z) for z in np.linspace(0.05, h * 0.985, 7)], [(0.075, 0.006)] * 7, paint(TEAM, kind="bone"), seg=12, n=1, side=(1, 0, 0))]
    return out + [balk((-0.02, 0.03, 0.88), (0.0, 0.46, 0.02), 0.022, 0.030, oak(1)), balk((-0.24, 0.05, 0.62), (0.24, 0.05, 0.62), 0.028, 0.020, oak(2))]


def pavisiers(v):
    """Crossbow teams who carry their own wall: a shield as tall as a man, on a prop."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.66)); g = f.rig; team = paint(TEAM); wool = paint((0x7a6a4c, 0x5f6460, 0x86704e, 0x5e5648)[w]); trousers(f, paint((0x5a4a3a, 0x4a4640, 0x64523c, 0x4c4238)[w]), leather(0x4a3020), wrap=paint(0xa09070)); padded(f, wool, 0.66, 5 + w); f.skin(["spine", "chest"], over(f, draped([(1.00, 0.192, 0.158, 0.02, 0.3), (1.14, 0.220, 0.172, 0.012, 0.3), (1.30, 0.226, 0.164, 0.012, 0.3), (1.385, 0.200, 0.136, 0.015, 0.1), (1.425, 0.150, 0.124, 0.018, 0)], team, 120, 3, 0.03, 8, 0.012))); f.skin(["pelvis", "spine"], *belt(0.975, 0.188, 0.154, leather(0x4a2f1c))); f.on("pelvis", bolts((-0.215, -0.03, 0.90)), pouch((0.17, -0.08, 0.955)))
    sleeves(f, wool, 1.04, glove=leather(0x4a3222)); h = head(f, (1, 2, 0, 3)[w], beard=(None, 3.0, 1.4, None)[w]); f.on("head", h.parts); cloth_hood(f, h, paint((0x3f4648, 0x5a5a48, 0x474238, 0x3c4a3c)[w]), deep=0, cape=5, helm=True, seed=w); f.on("head", h.add(helm("kettle", iron(), iron(), seed=w))); crossbow_in_hand(f, 1.05)
    # the wall stands on its prop while they shoot, and goes on the back to march
    x = 0.36 if w % 2 == 0 else -0.40; wall = pavise(); stand = [place(o, (x, -0.46, 0.0), (0, 0, 8 if x > 0 else -8)) for o in wall]; g.bones["wall"] = (None, np.array((x, -0.44, 0.0)), np.array((x, -0.44, 1.0))); g.bones["prop"] = ("wall", np.array((x, -0.43, 0.88)), np.array((x, -0.1, 0.0))); f.on("wall", stand[:-2], stand[-1]); f.on("prop", stand[-2]); solve = g.solve
    def with_wall(c):
        out = solve(c); C, p = out["chest"]; back, down = c.get("holdL", (0,))[0] > 0.5, min(1.0, max(0.0, -c["hips"][0] / 60)); T = R.turn(yaw=180 - 8 * np.sign(x)); on = C @ np.array((0, 0.215, -0.72)) + p
        out["wall"] = (C @ T, on) if back else (R.turn(pitch=84 * down), g.bones["wall"][1] + (0, 0, 0.03 * down)); M, q = out["wall"]; out["prop"] = (M * (0.0 if back else 1.0), q + M @ (g.bones["prop"][1] - g.bones["wall"][1])); return out
    g.solve = with_wall
    guard = dict(STAND, root=(0, 0, 0), hips=(0, 0, 0), spine=(6, 0, -16), head=(0, 0, 14), two=(0.20, 0, 0), handR=(-0.26, -0.24, 1.18), haftR=(0.30, -1, 0.05), handL=(0.16, -0.46, 1.18), haftL=(0.30, -1, 0.10), elbowR=(-1, 0.3, -0.5), elbowL=(0.6, 0.2, -1)); settle(f, guard, dict(guard, spine=(8, 0, -8), holdL=(1, 0, 0)), moves.aimed(guard, 0.8)); f.moves["die"] = moves.die(guard, way=0, back=0.34); return f


def rangers(v):
    """Green cloaks, bone whistles, no fire at night. They know every deer path in the kingdom."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.66)); g = f.rig; green = paint((0x3f5230, 0x4a5636, 0x35482f, 0x52583a)[w]); k = (3, 6, 1, 5)[w]; trousers(f, paint((0x4a4636, 0x524a3a, 0x40423a, 0x4a4030)[w]), leather(0x5a4028), tall=21); coat(f, paint((0x54492f, 0x4c4a34, 0x5a4c34, 0x4a4430)[w]), 0.68, 1.0, 8 + w, edge=paint(TEAM)); f.skin(["pelvis", "spine"], *belt(0.975, 0.174, 0.140, leather(0x3a2616))); f.on("pelvis", scabbard((0.17, 0.05, 0.95), 0.42), pouch((-0.16, -0.07, 0.955)))
    sleeves(f, green, 0.98, skin=FACES[k]["skin"], to=0.84, grip=(0.5, 1.25)); f.on("foreL", bracer(g, "L", leather(0x4a2f1c), (0.060, 0.047), (0.36, 0.90))); quiver(f, leather(0x4a3420), 0xc8c0a0, 8); cape(f, green, 0.30, 0.42, 2 + w); h = head(f, k, beard=(2.0, 3.0, None, 4.0)[w]); f.on("head", h.parts); cloth_hood(f, h, green, **(dict(deep=0, throat=4, helm=True) if kit.fine and w == 0 else dict(deep=0.8, point=2)), seed=w)
    f.skin(["chest"], sash([V((-0.17, -0.10, 1.40)), V((-0.02, -0.172, 1.24)), V((0.155, -0.125, 1.06))], 0.060, paint(TEAM), 3 + w)); f.skin(["pelvis", "spine"], tube([(0.178 * math.cos(q), 0.02 + 0.144 * math.sin(q), 1.020) for q in np.linspace(0, 6.283, 40)], [(0.034, 0.012)] * 40, paint(TEAM), seg=10, n=1, side=(0, 0, 1))); o, tie = flap(g, "sash", (0.10, -0.150, 1.00), 0.055, 0.62, paint(TEAM), w, rag=0.03); f.by(tie, o); f.on("pelvis", tube([(-0.066, -0.160, 0.935), (-0.068, -0.172, 0.865)], [0.009, 0.012], paint(0x8a7a5c, kind="bone"), seg=10))
    bow(f, 0.78, paint(0xb8925c, kind="leather", grain=0.5), 0x8a9a6a, curve=0.17, recurve=0.08, thick=1.08); guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.13), spine=(17, 0, 0), head=(-12, 0, 24), footL=(0.05, -0.16, 0), footR=(-0.05, 0.16, 0), handL=(0.37, -0.34, 1.06), haftL=(0.20, -0.06, 1), handR=(0.10, -0.32, 1.0), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); f = settle(f, guard, dict(guard, hips=(0, 0, -8), **moves.TRAIL), moves.shoot(guard)); f.moves["walk"] = moves.walk(dict(guard, hips=(0, 0, -8), **moves.TRAIL), 0.28, 0.14, lean=11.0); return f


def sabre(length=0.74):
    m = steel(); L = length; line = [(0.020, 0.08), (0.032, 0.40 * L), (0.018, 0.75 * L), (-0.050, 1.05 * L)]; back = [(-0.034, 0.80 * L), (-0.012, 0.45 * L), (-0.020, 0.08)]; return [plate([(x, z) for x, z in clay.curve(line, 5)] + [(x, z) for x, z in clay.curve(back, 5)], 0.020, m, 0.008), tube([(0, 0, 0.08), (0, 0, -0.09)], [(0.0155, 0.0135)] * 2, leather(0x3d2616), seg=12), tube([(0.05, 0, 0.075), (0.0, 0, 0.072), (-0.045, 0, 0.075)], [0.010, 0.015, 0.009], brass(), seg=10), tube([(0.045, 0, 0.075), (0.062, 0, 0.0), (0.03, 0, -0.085), (0, 0, -0.095)], [0.007, 0.008, 0.007, 0.010], brass(), seg=8)]


PONY = {n: tuple(np.array(p) * (0.96, 0.95, 0.94)) for n, p in HORSE.items()}


def outriders(v):
    """Young riders on fast ponies in quilted coats, with a sabre and a very good map."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.74), rig=Mounted(R.HUMAN, Steed(PONY))); f.size = 0.84; g = f.rig; k = (5, 1, 6, 4)[w]; horse(f, ((0x8a5a34, 0xa8845c), (0x4a3426, 0x6a5040), (0xb89a6c, 0xd0bc98), (0x6a4a3a, 0x8a6c58))[w], (0x2a1c14, 0x1c1410, 0xe0d4bc, 0x241814)[w], (0.7, 0.5, -0.6, 0.7)[w], 0.92, 0.90, w); tack(f, leather(0x5a3a22), paint(TEAM)); hide = leather(0x5a3a22)
    trousers(f, paint((0x8a7a5a, 0x6a6048, 0x7a6c50, 0x5c5644)[w]), leather(0x3a2618), tall=23); padded(f, paint(TEAM), 0.76, 4 + w, 0.98); f.skin(["pelvis", "spine"], *belt(0.975, 0.180, 0.146, hide)); f.on("pelvis", scabbard((0.17, 0.05, 0.95), 0.60)); f.skin(["chest"], sash([V((0.17, -0.09, 1.40)), V((0.02, -0.180, 1.24)), V((-0.15, -0.130, 1.06))], 0.030, hide, w)); f.on("chest", tube([(-0.12, 0.17, 1.02), (0.12, 0.18, 1.22)], [0.036, 0.036], hide, seg=16), ball((0.125, 0.18, 1.225), 0.034, brass()))
    sleeves(f, paint((0xa8976c, 0x8c7f5e, 0x9c8a64, 0x7e745c)[w]), 1.0, glove=leather(0x6a4a2c)); young = dict(age=0.12, stubble=0.45); h = head(f, k, **young); f.on("head", h.parts, h.hair(HAIR[k], 4.0, count=26000, lift=0.35)); f.on("head", h.add(cap(paint((0x6a4a2c, 0x3f4a3a)[w % 2]), paint(0x8a7a58)))); top = head_at(f) + V((0.12, -0.02, 0.10)); f.on("head", crest(hair_paint((0xe8e0cc, 0xc8b070, 0xd8d0c0, 0x8a5a34)[w]), [(top, (0.15, 1.0, 0.8)), (top, (0.05, 1.0, 0.95))], 0.24)); cape(f, paint((0x6a5a40, 0x4a4a3c, 0x786446, 0x4c4436)[w]), 0.82, 0.24, w, collar=paint(TEAM))
    f.on("handR", held(g, "R", sabre(), 1.25)); f.trail = blade_line(g, "R", 0.64, 0.80); f.moves, f.guard = ride(dict(handR=(-0.46, -0.30, 1.22), haftR=(-0.30, 0.02, 1), handL=(0.18, -0.42, 1.10), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(8, 0, 0), head=(-6, 0, 4)), blow="cut", stride=0.36, tall=1.08); return f


def big_bow(f, wood, metal, span=0.72, y=-0.42, z=0.98, back=0.62, bend=0.16, thick=1.0, colour=None):
    """A giant crossbow on the bone "beam": stock, arms, cord, slide. Its bolt goes on "load". Returns where the bolt lies."""
    zt = z + 0.055; arm = [(x, y + 0.02 + bend * (abs(x) / span) ** 1.8, z + 0.01) for x in np.linspace(-span, span, 21)]; f.on("beam", balk((0, y - 0.22, z), (0, back, z), 0.055, 0.060, wood, 0.012), balk((0, y - 0.10, z + 0.050), (0, back - 0.06, z + 0.050), 0.030, 0.018, metal), tube(arm, [(0.016 + 0.020 * (1 - abs(i - 10) / 10), (0.030 + 0.030 * (1 - abs(i - 10) / 10)) * thick) for i in range(21)], wood if bend < 0.2 else metal, seg=14, n=2, side=(0, 0, 1)), [coil((x * span * 0.55 - 0.05, arm[10 + int(x * 5.5)][1], z + 0.01), (x * span * 0.55 + 0.05, arm[10 + int(x * 5.5)][1], z + 0.01), 0.038, 5, 0.011) for x in (-1, 1)], [box((0.15, 0.10, 0.13), (0, y + 0.01, z), metal, 0.012)])
    catch = back - 0.30; g = f.rig; mid = np.array((0, catch, zt + 0.004)); g.bones["snap"] = ("beam", mid, mid + (0, 0, 0.1)); g.slack = catch - arm[0][1]; f.by(lambda P: (lambda k: {"beam": 1.0 - k, "snap": k * 1.0})(np.abs(P[:, 0]) < span * 0.5), tube([arm[0], tuple(mid), arm[-1]], [0.0085] * 3, paint(0xd8cfb8), seg=8, n=1)); f.on("beam", box((0.07, 0.07, 0.06), (0, catch + 0.03, zt), metal, 0.008), tube([(-0.16, back - 0.04, z), (0.16, back - 0.04, z)], [0.026] * 2, wood, seg=12, n=1), [tube([(x * 0.17, back - 0.04 + 0.12 * math.cos(q), z + 0.12 * math.sin(q)), (x * 0.17, back - 0.04 - 0.12 * math.cos(q), z - 0.12 * math.sin(q))], [0.010] * 2, metal, seg=8, n=1) for x in (-1, 1) for q in (0.4, 1.97)]); return V((0, catch, zt + 0.018))


def great_bolt(nock, length=1.0, feather=None, metal=None):
    a, e = V(nock), V(nock) + V((0, -length, 0)); m = metal or steel(); return [tube([a, e], [0.018, 0.016], paint(0x9a7a4e, kind="leather", grain=0.7), seg=12, n=1), tube([e + V((0, 0.03, 0)), e + V((0, -0.05, 0)), e + V((0, -0.17, 0))], [(0.020, 0.020), (0.040, 0.012), (0.001, 0.001)], m, seg=8, n=1, round_ends=False)] + [mesh([a + V((0, -0.03, 0)), a + V((math.cos(q) * 0.055, -0.05, math.sin(q) * 0.055)), a + V((math.cos(q) * 0.050, -0.24, math.sin(q) * 0.050)), a + V((0, -0.30, 0))], [(0, 1, 2, 3)], feather or paint(TEAM), smooth=False) for q in (0.52, 2.62, 4.71)]


def ballista(v):
    """A crossbow the size of a cart. It shoots one bolt, and usually one is enough."""
    w = "abcd".index(v); big = 1.18; J = dict(pivot=(0, 0.10, 0.92), post=(0, 0.1, 0.6), load=(0, -0.3, 1.05)); C = {"wheelL": (0.44, 0.06, 0.36), "wheelR": (-0.44, 0.06, 0.36)}; g = Crewed(R.HUMAN, J, C); f = person(None, (0.97, 0.64), rig=g); f.size = 0.90; k = (0, 6, 3, 4)[w]
    f.on("frame", [balk((x * 0.24, -0.30, 0.44), (x * 0.14, 1.05, 0.12), 0.040, 0.060, oak(0)) for x in (-1, 1)], tube([(-0.48, 0.06, 0.36), (0.48, 0.06, 0.36)], [0.034] * 2, oak(1), seg=14, n=1), [balk((x * 0.18, 0.06, 0.40), (x * 0.09, 0.10, 0.90), 0.036, 0.050, oak(2)) for x in (-1, 1)], balk((0, -0.26, 0.44), (0, 0.06, 0.86), 0.036, 0.040, oak(1)), balk((-0.22, 0.60, 0.30), (0.22, 0.60, 0.30), 0.034, 0.040, oak(2)), [tube([(x * 0.10, 0.10, 0.90), (x * 0.13, 0.10, 0.92)], [0.040] * 2, iron(), seg=14, n=1) for x in (-1, 1)]); nock = big_bow(f, oak(0), iron()); f.on("load", great_bolt(nock)); f.trail, f.thrusts = ("beam", tuple(big * nock + V((0, -1.35, 0))), tuple(big * nock + V((0, -2.15, 0)))), 0.05; [f.on(n, wheel(0.36, 0.055, 8, c)) for n, c in C.items()]
    f.on("beam", mesh([V((x, y, z)) for x, y, z in ((-0.06, 0.40, 0.90), (-0.06, 0.02, 0.90), (-0.06, 0.02, 0.62), (-0.06, 0.21, 0.70), (-0.06, 0.40, 0.62))], [(0, 1, 2, 3, 4)], paint(TEAM)), mesh([V((x, y, z)) for x, y, z in ((0.06, 0.40, 0.90), (0.06, 0.02, 0.90), (0.06, 0.02, 0.62), (0.06, 0.21, 0.70), (0.06, 0.40, 0.62))], [(0, 1, 2, 3, 4)], paint(TEAM)))
    enlarge(f, big); trousers(f, paint((0x5a4c3a, 0x4d4a44, 0x62523a, 0x4a4238)[w]), leather(0x4a3020), wrap=paint(0x9a8c6c)); shirt = paint((0x9c8a66, 0x8d7f62, 0xa39168, 0x857a60)[w]); coat(f, shirt, 0.64, 1.0, 4 + w); f.skin(TORSO, over(f, draped([(0.98, 0.180, 0.148, 0.02, 0.3), (1.10, 0.200, 0.166, 0.015, 0.4), (1.26, 0.218, 0.168, 0.012, 0.3), (1.38, 0.190, 0.134, 0.015, 0.2), (1.432, 0.130, 0.106, 0.018, 0)], paint(TEAM), 120, 3, 0.03, 8, 0.012), 0.022)); f.skin(["pelvis", "spine"], *belt(0.975, 0.182, 0.150, leather(0x4a2f1c))); sleeves(f, paint(TEAM) if w % 2 else shirt, 0.98, skin=FACES[k]["skin"], to=0.70); h = head(f, k, beard=(2.2, 4.0, None, None)[w]); f.on("head", h.parts, h.hair(HAIR[k], 3.0, count=24000, lift=0.4)); f.on("head", h.add(helm("kettle", iron(), iron(), seed=w)) if w % 2 else h.add(cap(paint(TEAM))))
    x = 0.98 if w % 2 == 0 else -0.98; guard = dict(STAND, handR=(-0.30, -0.24, 1.06), handL=(0.28, -0.24, 1.06), haftR=(-0.2, -1, 0.1), haftL=(0.2, -1, 0.1), spine=(4, 0, 0)); carry(f, great_bolt((-0.02, 0.42, 0.09), 1.0)); return serve(f, guard, (x, 0.50, -34 if x > 0 else 34), (0, 1.35, 0), 0.0, 5.0, 0.20, bolt=True)


def saw_():
    """A bone saw. It has been washed since yesterday, probably."""
    m = steel(); return [tube([(0, 0, 0.06), (0, 0, -0.09)], [0.018, 0.016], paint(0x6a4528, kind="leather", grain=0.8), seg=12), plate([(-0.012, 0.05), (-0.075, 0.09), (-0.070, 0.42), (-0.012, 0.44)], 0.004, m, 0.001), tube([(0, 0, 0.05), (0.004, 0, 0.25), (-0.012, 0, 0.44)], [0.009, 0.009, 0.007], iron(), seg=10)] + [plate([(-0.074, z), (-0.090, z + 0.010), (-0.073, z + 0.020)], 0.005, m, 0) for z in np.linspace(0.10, 0.40, 14)]


def bloodied(hex, spots, seed=0):
    """Cloth that blood has soaked into: `spots` are (x, z, radius) on the front, dark where it is fresh, brown and ragged at the edge, drawn out downwards."""
    m = paint(hex).copy(); m.name = f"bloodied{seed}"; N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    def node(kind, *into, **set_):
        n = N.new("ShaderNode" + kind); [setattr(n, k, v) for k, v in set_.items()]; [L.new(v, n.inputs[i]) if hasattr(v, "node") else setattr(n.inputs[i], "default_value", v) for i, v in enumerate(into) if v is not None]; return n.outputs
    at = node("Attribute", attribute_name="rest")[1]; wave = lambda scale, detail: node("TexNoise", at, None, float(scale), float(detail)); bent = node("VectorMath", at, node("VectorMath", node("VectorMath", wave(17, 3)[1], (0.5,) * 3, operation="SUBTRACT")[0], (0.075,) * 3, operation="MULTIPLY")[0], operation="ADD")[0]; far = None
    for i, (x, z, r) in enumerate(spots):
        d = node("VectorMath", node("VectorMath", node("VectorMath", bent, (x, 0, z), operation="SUBTRACT")[0], (1 / r, 0, (0.5 + 0.35 * ((i * 7 + seed) % 3)) / r), operation="MULTIPLY")[0], operation="LENGTH")[1]; far = d if far is None else node("Math", far, d, operation="MINIMUM")[0]
    wet = node("Math", node("Math", node("Math", 1.15, far, operation="SUBTRACT")[0], node("Math", node("Math", wave(130, 4)[0], 0.5, operation="SUBTRACT")[0], 1.5, operation="MULTIPLY")[0], operation="ADD")[0], 2.2, operation="MULTIPLY", use_clamp=True)[0]
    mix = lambda k, a, b: node("Mix", k, None, None, None, None, None, a, b, data_type="RGBA")[2]; red = mix(node("Math", node("Math", 0.95, far, operation="SUBTRACT")[0], 1.6, operation="MULTIPLY", use_clamp=True)[0], kit.rgb(0x7a3a2a), kit.rgb(0x4e100c)); base = out.inputs["Base Color"]; L.new(mix(node("Math", wet, 0.93, operation="MULTIPLY")[0], base.links[0].from_socket, red), base); return m


def surgeons(v):
    """Bloody aprons, a saw, clean linen and strong spirits, some of it for the wounded."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.52)); g = f.rig; k = (2, 3, 0, 7)[w]; linen = paint(0xd8d0bc); trousers(f, paint(0x4a4238), leather(0x3a2618), tall=12); coat(f, paint(TEAM), 0.54, 1.0, 7 + w); f.skin(["pelvis", "spine"], *belt(0.975, 0.176, 0.142, leather(0x4a2f1c))); spots = [(x * (1 - 2 * (w % 2)), z + 0.02 * w, r) for x, z, r in ((0.050, 1.13, 0.050), (-0.062, 1.20, 0.022), (-0.072, 1.06, 0.034), (0.020, 1.25, 0.012), (0.088, 1.22, 0.010), (-0.030, 0.86, 0.062), (0.085, 0.76, 0.034), (0.040, 0.67, 0.018), (-0.095, 0.70, 0.024), (0.10, 0.90, 0.012))]; used = bloodied(0xd8d0bc, spots, w)
    o, tie = flap(g, "apron", (0, -0.166, 1.00), 0.175, 0.46, used, 3, rag=0.0); f.by(tie, o); f.skin(TORSO, *bib(used))
    sleeves(f, linen, 1.04, skin=FACES[k]["skin"], to=0.56); f.skin(["chest", "armL", "foreL"], tube([joint(f, "armL").lerp(joint(f, "foreL"), t) for t in (0.52, 0.60, 0.68)], [0.077, 0.078, 0.076], paint(TEAM), seg=28))
    f.on("pelvis", box((0.11, 0.20, 0.17), (-0.230, 0.02, 0.87), leather(0x6a4628), 0.02), box((0.012, 0.070, 0.070), (-0.288, 0.02, 0.875), paint(TEAM), 0.003), [tube([(-0.22 + 0.03 * i, -0.05 + 0.05 * i, 0.95), (-0.22 + 0.03 * i, -0.05 + 0.05 * i, 1.02)], [0.018, 0.010], paint((0x24381c, 0x5a3418, 0x9a9a8c)[i], kind="wet"), seg=12) for i in range(3)]); h = head(f, k, beard=(3.4, None, 1.4, None)[w]); f.on("head", h.parts, h.hair(HAIR[k], 3.6, count=26000, lift=0.2)); f.skin(["chest", "neck"], kerchief(paint(TEAM), w)); f.on("head", h.add(headband(linen)) if w % 2 == 0 else h.add(cap(linen)))
    f.on("handR", held(g, "R", saw_(), 1.25, 1.1)); f.trail = blade_line(g, "R", 0.12, 0.44); f.on("handL", held(g, "L", [tube([(0, 0, -0.07), (0, 0, 0.03), (0, 0, 0.075), (0, 0, 0.12)], [0.033, 0.035, 0.013, 0.015], paint(0x1c2c14, kind="wet"), seg=18), tube([(0, 0, 0.115), (0, 0, 0.14)], [0.013, 0.012], paint(0xb08a5a, kind="leather"), seg=10)], 1.2)); guard = dict(STAND, handR=(-0.44, -0.28, 1.08), haftR=(-0.55, 0.42, 0.9), handL=(0.32, -0.34, 1.14), haftL=(0.1, -0.1, 1)); settle(f, guard, dict(guard, hips=(0, 0, -6)), moves.slash(guard, 0.95)); fall = f.moves["die"]; f.moves["die"] = lambda t: {**fall(t), "haftL": tuple(a + (b - a) * min(1, t * 2) for a, b in zip((0.1, -0.1, 1), (1, 0.35, -0.10)))}; return f  # the bottle tips over with him


def mallet(length=0.86): z = length - 0.26; return [tube([(0, 0, -0.30), (0, 0, z + 0.075)], [0.018, 0.017], paint(0x8a6a40, kind="leather", grain=0.8), seg=14), box((0.20, 0.092, 0.092), (0, 0, z), oak(1), 0.012)] + [box((0.024, 0.100, 0.100), (x, 0, z), iron(), 0.012) for x in (-0.066, 0.066)]


def engineers(v):
    """Mallets, stakes and rolled plans. They can build a wall while you argue about where."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.62)); g = f.rig; k = (1, 4, 2, 3)[w]; hide = leather((0x6a4a2c, 0x5a402a, 0x745232, 0x4e3a28)[w]); shirt = paint((0x4c4638, 0x44403a, 0x52483a, 0x403e3a)[w]); skin_ = leather((0x4a3020, 0x422c20, 0x503624, 0x3c2a20)[w]); trousers(f, paint((0x5a5040, 0x4c4a40, 0x64563e, 0x4e463a)[w]), leather(0x4a3020), tall=17); coat(f, shirt, 0.64, 1.0, 6 + w); f.skin(TORSO, *bib(skin_)); f.skin(["pelvis", "spine"], *belt(0.975, 0.184, 0.152, leather(0x3a2616))); o, tie = flap(g, "apron", (0, -0.172, 0.99), 0.185, 0.44, skin_, 3, rag=0.0); f.by(tie, o)
    scarf(f, paint(TEAM), (0.118, 0.110), 1.458, w, 1.25, 0.30, 1 - 2 * (w % 2)); sleeves(f, shirt, 1.02, skin=FACES[k]["skin"], to=0.66); f.on("pelvis", pouch((0.17, -0.08, 0.955)), pouch((-0.17, -0.06, 0.955)), [tube([(-0.20, 0.06, 0.94), (-0.205, 0.06, 0.78)], [0.010, 0.012], oak(1), seg=8), box((0.055, 0.03, 0.03), (-0.205, 0.06, 0.77), iron(), 0.004)]); plans = paint(0xe0d4b0)
    f.on("chest", [tube([(-0.16 + 0.05 * i, 0.20, 1.02 + 0.02 * i), (0.10 + 0.05 * i, 0.20 + 0.012 * i, 1.50 + 0.02 * i)], [0.026, 0.026], plans, seg=16) for i in range(2)], [tube([(0.18 - 0.045 * i, 0.205, 0.92), (-0.08 - 0.045 * i, 0.215, 1.52), (-0.105 - 0.045 * i, 0.215, 1.60)], [0.020, 0.020, 0.002], oak(i), seg=10, n=1) for i in range(3)], tube([(0.18, 0.12, 1.12), (0.0, 0.235, 1.20), (-0.18, 0.12, 1.24)], [(0.005, 0.016)] * 3, leather(0x3a2616), seg=8, side=(0, 0, 1))); h = head(f, k, beard=(2.4, None, 4.2, 1.6)[w]); f.on("head", h.parts, h.hair(HAIR[k], 3.2, count=24000, lift=0.35)); f.on("head", h.add(cap(paint(TEAM), leather(0x3a2616))) if w != 2 else h.add(helm("kettle", iron(), iron(), seed=w)))
    f.on("handR", held(g, "R", mallet(), 1.25)); f.trail = blade_line(g, "R", 0.45, 0.72); guard = two(dict(STAND, handR=(-0.26, -0.32, 1.12), haftR=(-0.50, 0.05, 1), elbowL=(1, 0.3, -0.6)), -0.22); return settle(f, guard, dict(guard, hips=(0, 0, -6)), moves.cleave(guard, 0.95))


greatblades.card = card(dict(handR=(-0.36, -0.34, 1.10), haftR=(-0.62, 0.02, 1)), {}, {}, look=(0.02, 0, 1.54)); halberdiers.card = card(dict(two=(0, 0, 0), handR=(-0.36, -0.28, 0.80), haftR=(-0.24, 0.02, 1), handL=(0.34, -0.24, 0.98)), dict(two=(0, 0, 0), handR=(-0.36, -0.22, 0.82), haftR=(-0.20, 0.05, 1), handL=(0.34, -0.14, 0.92)), dict(two=(0, 0, 0), handR=(-0.36, -0.22, 0.82), haftR=(-0.10, 0.05, 1), handL=(0.34, -0.14, 0.92))); pavisiers.card = card(dict(two=(0, 0, 0), handR=(-0.43, -0.28, 1.00), haftR=(-0.42, 0.10, 1), handL=(0.36, -0.45, 1.165), haftL=(1, 0, 0.1)), dict(two=(0, 0, 0), handR=(-0.38, -0.26, 1.16), haftR=(-0.16, 0.25, 1), handL=(0.34, -0.20, 1.02)), dict(two=(0, 0, 0), handR=(-0.36, -0.24, 1.14), haftR=(0.05, 0.25, 1), handL=(0.34, -0.20, 1.02)), look=(0.02, 0, 1.44)); rangers.card = card(moves.DRAWN, dict(moves.RESTED, handL=(0.36, -0.28, 1.04)), dict(moves.RESTED, handL=(0.36, -0.28, 1.04)))
pavisiers.card["loose"] = True
surgeons.card = card(dict(handR=(-0.42, -0.36, 1.18), haftR=(-0.45, -0.1, 1), handL=(0.28, -0.40, 1.22)), {}, {}); engineers.card = card(dict(handR=(-0.30, -0.32, 1.10), haftR=(-0.95, -0.15, 0.30)), dict(handR=(-0.30, -0.32, 1.02), haftR=(-0.9, 0.05, 0.7)), dict(haftR=(-0.2, -0.95, 0.35)), look=(0.02, 0, 1.52))
outriders.card = {**card({}, {}, {}, lens=156), "look": (0.02, 0, 1.58), "who": [("a", dict(handR=(-0.36, -0.30, 1.24), haftR=(-0.25, 0.05, 1), head=(-3, 0, -12), crane=(4, 0, 12)), 24, (0.12, -0.55, 0)), ("b", dict(crane=(0, 0, -8)), -10, (-0.56, 0.75, 0)), ("d", {}, 32, (0.60, 0.75, 0))]}
ballista.card = {**card({}, {}, {}, lens=138), "look": (0.02, 0, 1.10), "who": [("a", dict(crew=(0.94, -0.46, -14), draw=(0, 1, 1), handR=(-0.16, -0.34, 1.02), haftR=(0.80, -0.10, 0.62), two=(0.30, 0, 0), head=(-1, 0, 4)), 16, (-0.42, 0.30, 0)), ("b", dict(crew=(-0.82, 0.06, 14), draw=(0, 1, 0), holdL=(-0.09, 0.12, 1.22), haftL=(-0.2, -1, 0.1)), 0, (0.24, 0.75, 0))]}
UNITS = (greatblades, halberdiers, pavisiers, rangers, outriders, ballista, surgeons, engineers)
