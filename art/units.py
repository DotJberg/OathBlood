"""The units, and the command that renders everything for one: blender -b -P art/units.py -- footmen

A unit is a function that builds one fighter in its neutral pose for a variant ("a", "b", or a squad mate on the card)
and returns it with its moves. See README.md for the steps to add one.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gear import *
from people import *
import moves, rig as R
import abyss, academy, barrow, beastfolk, bugs, clockwork, deep, dinosaurs, dragons, dwarves, elves, forge, fungi, giants, guildhall, highlands, hive, horde, humans, kinfolk, kingdom, lizards, manor, nests, orcs, perch, rats, rivers, ryole, sewer, spores, summits, suns, tides, titans, undead, vampires, wildwood
from rig import Biped, Body


def footmen(v):
    """The kingdom's line infantry: mail, a surcoat in the side's colour, sword and gate-tower shield."""
    g = Biped(R.HUMAN); cloth = paint(TEAM); m_ = mail(); hide = leather(); st = steel(); w = {"a": 0, "b": 1, "c": 2, "d": 3}[v]
    panels(g, 0.97, 0.60, 0.17, 0.135); f = Body(g); J = lambda n: V(g.bones[n][1])
    # Legs
    for s, x in (("L", 1), ("R", -1)):
        f.skin([f"thigh{s}", f"shin{s}"], tube([J(f"thigh{s}") + V((0, 0, 0.05)), J(f"shin{s}"), J(f"foot{s}")], [0.098, 0.070, 0.056], m_, seg=28))
        f.on(f"shin{s}", knee_plate(g, s, st))
        shoe, under = boots(g, s, hide, 1.0, 17); f.skin([f"shin{s}", f"foot{s}"], shoe, sharp=8); f.on(f"foot{s}", under)
    # Body: mail to the elbow and the knee, the surcoat over it
    torso = ["pelvis", "spine", "chest"]
    f.skin(torso, striped(draped([(0.94, 0.178, 0.140, 0.02, 0.8), (0.985, 0.165, 0.130, 0.02, 0.5), (1.04, 0.180, 0.142, 0.02, 1.9), (1.16, 0.208, 0.154, 0.012, 1.5), (1.30, 0.218, 0.148, 0.012, 1.0), (1.385, 0.190, 0.120, 0.015, 0.5), (1.44, 0.105, 0.092, 0.02, 0.0)], cloth, 260, 3, 0.036, 9), 0.052))
    f.by(skirt_weights(g, 0.97, 0.60), draped([(0.975, 0.166, 0.131, 0.02, 0.4), (0.90, 0.192, 0.155, 0.02, 0.8), (0.74, 0.245, 0.205, 0.02, 1.7), (0.585, 0.290, 0.250, 0.02, 2.6)], cloth, 130, 5, 0.032, 8),
         draped([(0.93, 0.150, 0.118, 0.02, 0.2), (0.75, 0.200, 0.163, 0.02, 0.4), (0.62, 0.238, 0.200, 0.02, 0.8), (0.545, 0.262, 0.222, 0.02, 1.5)], m_, 110, 5, 0.030, 8))
    hem = draped([(0.622, 0.281, 0.241, 0.02, 2.42), (0.605, 0.286, 0.246, 0.02, 2.50), (0.578, 0.294, 0.254, 0.02, 2.62)], paint(LINEN), 130, 5, 0.032, 8, 0.016); f.by(skirt_weights(g, 0.97, 0.60), hem)
    f.skin(["pelvis", "spine"], *belt(0.975, 0.170, 0.136)); f.on("pelvis", pouch((-0.155, -0.075, 0.955)), scabbard((0.175, 0.04, 0.955)))
    # Arms
    for s in "LR":
        a, b, c = J(f"arm{s}"), J(f"fore{s}"), J(f"hand{s}")
        f.skin(["chest", f"arm{s}", f"fore{s}"], tube([a.lerp(b, -0.12), a.lerp(b, 0.4), b, b.lerp(c, 0.55)], [0.080, 0.073, 0.062, 0.058], m_, seg=28))
        f.skin([f"fore{s}", f"hand{s}"], tube([b.lerp(c, 0.4), b.lerp(c, 0.98)], [0.050, 0.037], paint(0x8a7a5e), seg=20))
        f.on(f"fore{s}", bracer(g, s, hide if w == 1 else st, (0.062, 0.047), (0.36, 0.94), leather(DARK)))
        f.on(f"hand{s}", hand(g, s, None, 1.25, hex=0xc08a66))
    f.on("handR", held(g, "R", sword(), 1.25, roll=90)); mid = J("shield") + V((0, -0.125, -0.02))
    f.on("shield", place(heater(), mid))
    # Head
    neck = ["chest", "neck", "head"]; at = J("head") + V((0, -0.02, 0.143))
    looks = [dict(age=0.55, frown=0.95, brow=1.12, stubble=0.8, scar=1, stubble_hex=0x4a3020, skin=0xc08a66), dict(age=0.35, frown=0.7, lid=0.22, jaw=1.02, chin=1.05, nose=0.9, snub=0.5, skin=0xcb9a78, iris=0x5b4a2a, stubble=0.75, stubble_hex=0x4a3826),
             dict(age=0.08, jaw=0.87, chin=0.86, brow=0.76, nose=0.78, nose_long=-0.3, snub=0.5, lips=1.02, lid=0.29, frown=0.5, fat=0.12, skin=0x9c6a48, lip=0x8f463e, iris=0x3a2614, neck=0.86, her=1.0), dict(age=0.9, frown=0.7, nose=1.15, hook=0.6, cheek=1.08, skin=0xb98262, stubble=0.7, stubble_hex=0x8a8378, iris=0x6d7f6a)]
    h = Head(heads.face(**looks[w]), at); h.brows((0x4a2e18, 0x6a4a28, 0x20140e, 0x8a8378)[w], (1, 0.8, 0.6, 1.2)[w]); h.lashes()
    if w in (0, 3): beard = h.beard((0x5e3a1f, 0, 0, 0x9a948a)[w], 2.8 if w == 0 else 4.6)
    f.on("head", h.parts)
    hood = h.add(coif(m_, *[(6.2, 7.8)] * bool(kit.fine), on=h.f)); f.skin(neck, hood, sharp=4)
    if kit.fine: from outfit import tuck; tuck(h, True)  # cheeks and beard lie under the mail
    if kit.fine and h.f["her"]: from mane import under_hood; under_hood(f, h, 0x2a1a10, 1)
    kind = helm(("spangen", "kettle", "spangen", "spangen")[w], st, nasal=w == 3); f.on("head", h.add(kind))
    if w == 0:  # the captain of the file has a plume that trails after the head
        top = at + V((0, 0.007, HEAD * 14.7)); g.hang("plume", "head", tuple(top), tuple(top + V((0, 0.22, 0.02))), 40, 5, 0.5)
        spots = [(top + V((0.008 * math.cos(q), 0.010 + 0.010 * math.sin(q), -0.004)), (0.35 * math.cos(q), 0.55 + 0.3 * math.sin(q), 1.0)) for q in np.linspace(0, 6, 9)]
        hair = crest(hair_paint(TEAM), spots, 0.27); root = np.array(top)
        f.on("head", tube([top + V((0, 0.006, -0.02)), top + V((0, 0.010, 0.022))], [0.016, 0.012], brass(), seg=12))
        f.by(lambda P: (lambda k: {"head": 1 - k, "plume": k})(np.clip(np.linalg.norm(P - root, axis=1) / 0.14, 0, 1)), hair)
    f.trail = blade_line(g, "R", 0.45, 0.86)
    guard = dict(root=(0, 0, -0.045), hips=(0, 0, -14), spine=(4, 0, -6), head=(0, 0, 14), footL=(0.02, -0.17, 0), footR=(-0.05, 0.15, 0), stepL=(0, 0, 4), stepR=(0, 0, -30),
                 handR=(-0.43, -0.20, 1.10), haftR=(-0.25, 0.38, 1), handL=(0.20, -0.34, 1.12), shield=(0.12, -1, 0.05), kneeL=(0.2, -1, 0), kneeR=(-0.5, -1, 0))
    march = dict(hips=(0, 0, -6), handR=(-0.40, -0.16, 1.04), haftR=(-0.15, 0.55, 1), handL=(0.24, -0.30, 1.10), shield=(0.15, -1, 0.05))
    f.moves = dict(idle=moves.idle(guard, 1.7), walk=moves.walk(march), attack=moves.slash(guard), hit=moves.hit(guard), die=moves.die(guard)); f.guard = guard
    return f


footmen.card = dict(team=0x2f62c0, lens=170, look=(0.02, 0, 1.50), **{"from": (0.0, -7.0, 1.60)}, who=[
    ("a", dict(hips=(0, 0, 10), spine=(3, 0, 8), head=(-1, -3, -16), handR=(-0.40, -0.24, 1.20), haftR=(-0.16, 0.05, 1), handL=(0.26, -0.34, 0.95), shield=(0.0, -1, 0.05)), 18, (0.02, -0.35, 0)),
    ("b", dict(hips=(0, 0, 0), head=(-2, 3, -10), handR=(-0.40, -0.10, 1.00), haftR=(-0.6, 0.3, 0.8)), -26, (-0.50, 0.45, 0)), ("c", dict(head=(-5, 0, 6), handR=(-0.30, -0.20, 1.0), haftR=(-0.1, 0.6, 1)), 38, (0.50, 0.45, 0))])


def wolfkin(v):
    """Wolves that walk like men and drink the life they take: fur, bronze, a hooked blade with runes."""
    J = dict(R.BEAST, jaw=(0, -0.150, 1.545)); g = Biped(J, hock=True); w = "abcd".index(v); cloth = paint(TEAM); hide = leather(); bronze = paint(0x80592f, metal=True); trim = brass(); rune = paint(0x5cf2d6, glow=3.0); black = paint(0x2b2628, kind="leather", rough=0.45); claw = paint(0x2a2523, kind="bone", rough=0.3)
    coat, dark, pale = ((0x9b9ba3, 0x54525c, 0xe2d8c4), (0xa88c70, 0x5e4a3c, 0xe4d4b6), (0x6e6b74, 0x36343c, 0xb4aca0), (0xbab6b0, 0x74727a, 0xeae2d4))[w]
    g.fat.update(pelvis=2.1, spine=2.1, chest=2.5, neck=1.7, thighL=1.35, thighR=1.35); f = Body(g); at = lambda n: V(g.bones[n][1]); few = 1 if kit.fine else 3; thick = 0.0017 if kit.fine else 0.0046
    # Tail: three bones that swing after the hips
    tail = [(0, 0.17, 0.90), (0.03, 0.33, 0.78), (0.06, 0.45, 0.62), (0.08, 0.58, 0.54), (0.10, 0.70, 0.56)]
    for i, parent in enumerate(("pelvis", "tail0", "tail1")): g.hang(f"tail{i}", parent, tail[i], tail[i + 1], (55, 38, 26)[i], 4.5, 0.05)
    bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "hand", "thigh", "shin", "hock", "foot")] + ["tail0", "tail1", "tail2"]
    skin = f.skin(bones, body(heads.beast_body, "beast", J, paint(0x4e4a4c, kind="skin"), ((-0.80, -0.34, 0.0), (0.80, 0.86, 1.66)), 0.011, tail=tail[:3] + [(0.08, 0.57, 0.545), (0.10, 0.66, 0.55)]))
    # Coat: a dark saddle, a pale chest and belly, short on hands and feet
    tail_at = lambda p: np.clip((p[:, 1] - 0.24) * 12, 0, 1); hands = lambda p: np.clip((np.minimum(np.linalg.norm(p - np.array(at("handL")), axis=1), np.linalg.norm(p - np.array(at("handR")), axis=1)) - 0.06) * 12, 0, 1)
    size = lambda p: np.where(p[:, 2] < 0.12, 0.25, np.where(p[:, 2] < 0.5, 0.60, 1.0)) * (0.35 + 0.65 * hands(p)) * (1 + 1.1 * tail_at(p)); worn = lambda p: 1 - 1.0 * ((np.abs(p[:, 2] - 0.945) < 0.045) & (p[:, 1] < 0.24) & (np.abs(p[:, 0]) < 0.30))  # none under the belt
    back = lambda p, n: np.clip(n[:, 1] * 1.6 + 0.1, 0, 1) * (p[:, 2] > 0.80) + tail_at(p) * 0.7; front = lambda p, n: np.clip(-n[:, 1] * 2.2 - 0.7, 0, 1) * (np.abs(p[:, 0]) < 0.17) * (p[:, 2] > 0.8)
    flow = lambda p: np.stack([0.25 * p[:, 0] + 0.12 * tail_at(p), 0.35 + 0.9 * tail_at(p), -1 + 0.8 * tail_at(p)], 1); grow = dict(flow=flow, size=size, thick=thick, clump=0.5, group=14, stiff=0.4, steps=6 if kit.fine else 4)
    f.skin(bones, fur(skin, hair_paint(coat), 60000 // few, 0.062, lift=0.24, where=lambda p, n: worn(p) * (1 - 0.8 * np.clip(back(p, n) + front(p, n), 0, 1)), seed=1, **grow),
           fur(skin, hair_paint(dark), 34000 // few, 0.085, lift=0.30, where=lambda p, n: worn(p) * back(p, n), seed=2, **grow), fur(skin, hair_paint(pale), 13000 // few, 0.085, lift=0.30, where=lambda p, n: worn(p) * front(p, n), seed=3, **grow), whole=True)
    for s, x in (("L", 1), ("R", -1)):
        toe = at(f"foot{s}").lerp(V(g.bones[f"foot{s}"][2]), 1.0)
        f.on(f"foot{s}", [spike(toe + V((i * 0.036, -0.055 + abs(i) * 0.012, 0.004)), (i * 0.1, -1, -0.35), 0.050, 0.011, claw) for i in (-1.5, -0.5, 0.5, 1.5)])
    # Head
    h = Head({**heads.WOLF, "skin": 0x3e3a3c, "iris": (0x62e8cc, 0xe8b23a, 0x62e8cc, 0x62e8cc)[w]}, at("head") + V((0, -0.055, 0.105)), 0.0166, heads.wolf_shape, heads.wolf_tint, ((-11, -22, -18), (11, 14, 19)))
    l = 1.0; muzzle = lambda p: np.clip((-p[:, 1] - 5.5) / 5, 0, 1); ear = lambda p: np.clip((p[:, 2] - 7) / 3, 0, 1); eye = lambda p: np.clip((np.linalg.norm(p - h.EYE * np.stack([np.sign(p[:, 0]), 0 * p[:, 0] + 1, 0 * p[:, 0] + 1], 1), axis=1) - 1.62) * 2, 0, 1); bare = lambda p, n: eye(p) * (p[:, 2] > -4.7) * (1 - 0.9 * ear(p) * np.clip(-n[:, 1] * 2, 0, 1)) * (p[:, 1] > -18.6)
    under = lambda p: np.clip((-0.8 - p[:, 2] - 0.10 * (p[:, 1] + 8)) * 0.55, 0, 1); top = lambda p, n: np.clip((n[:, 2] - 0.45) * 3, 0, 1) * (np.abs(p[:, 0]) < 2.8 + 2 * (p[:, 1] > -6)) * (1 - ear(p)) + 0.8 * ear(p)
    lie = lambda p: np.stack([p[:, 0] * (0.10 + 0.06 * (1 - muzzle(p))), 1 - 0.7 * ear(p), -0.35 * (p[:, 2] < 3) + 0.2 + 1.2 * ear(p)], 1); long_ = lambda p: 0.22 + 0.78 * (1 - muzzle(p)) ** 1.5 * (1 - 0.6 * ear(p))
    for hue, n_, k, seed in ((coat, 26000, lambda p, n: bare(p, n) * (1 - 0.85 * np.clip(under(p) + top(p, n), 0, 1)), 5), (dark, 12000, lambda p, n: bare(p, n) * top(p, n), 6), (pale, 12000, lambda p, n: bare(p, n) * under(p), 7)):
        h.grow(hair_paint(hue), n_, 4.6, k, lie, size=long_, lift=0.18, stiff=0.3, thick=0.055, clump=0.45, group=16, seed=seed)
    nose = [ball((0, -19.6, -1.55), (1.75, 1.35, 1.25), paint(0x171314, kind="skin", rough=0.22))] + [ball((x * 0.85, -20.55, -1.75), (0.42, 0.35, 0.42), paint(0x050404)) for x in (-1, 1)]; h.add(nose)
    ivory = paint(0xe9dfc8, kind="bone", rough=0.3); h.add([spike((x * (1.75 - 0.10 * i), -8.4 - 1.45 * i, -4.55), (0, 0, -1), 2.5 if i == 5 else 1.0, 0.52 if i == 5 else 0.42, ivory) for x in (-1, 1) for i in range(7)])
    f.on("head", h.parts)
    jv, jf, _ = clay.sculpt(lambda P: heads.wolf_jaw(P, h.f), (-7, -20, -11), (7, 4, -2), 0.16 if kit.fine else 0.34, "wolfjaw"); chin = solid(jv, jf, black); before = len(h.parts); h.add(chin); jn = normals(jv, jf)
    h.add([spike((x * (1.35 - 0.08 * i), -9.2 - 1.3 * i, -5.7), (0, 0, 1), 2.0 if i == 4 else 0.85, 0.45 if i == 4 else 0.36, ivory) for x in (-1, 1) for i in range(5)]); h.add(tube([(0, -4, -5.4), (0, -9, -5.6), (0, -13.6, -5.2)], [(1.9, 0.5), (1.7, 0.42), (1.0, 0.3)], paint(0x8c3a40, kind="skin", rough=0.25), side=(1, 0, 0), seg=14))
    h.add(fur((jv, jn, jf), hair_paint(coat), 9000 // few, 1.5, flow=(0, 1, -0.35), where=lambda p, n: (p[:, 2] < -5.6) * (n[:, 2] < 0.2) * 1.0, size=lambda p: 0.35 + 0.65 * np.clip((p[:, 1] + 14) / 10, 0, 1), lift=0.2, thick=0.055 * (1 if kit.fine else 1.8), clump=0.4, seed=8)); f.on("jaw", h.parts[before:])
    # Mane: from the cheeks over the shoulders, tied softly between head and chest
    mane = [(0.150 * math.sin(q), at("neck").y + 0.03 - 0.125 * math.cos(q), at("neck").z + 0.005 - 0.055 * math.cos(q)) for q in np.linspace(0, 6.28, 20)]
    f.skin(["chest", "neck"], ruff(mane, [0.055] * 20, (dark, dark, coat), 30000, 0.105, lambda p: np.stack([p[:, 0] * 2.6, (p[:, 1] - at("neck").y) * 2.2, 0 * p[:, 0] - 0.9], 1), 11, black, 0.38), sharp=3, whole=True)
    f.skin(["chest"], fur(skin, hair_paint(pale), 5000 // few, 0.15, flow=(0, -0.25, -1), lift=0.3, thick=thick, clump=0.6, group=20, where=lambda p, n: front(p, n) * np.clip((p[:, 2] - 1.22) * 12, 0, 1), seed=12), whole=True)
    # War kilt, belt, bronze
    for name, y, wide, low in (("flapF", -0.150, 0.165, 0.42), ("flapB", 0.235, 0.165, 0.46)): o, tie = flap(g, name, (0, y, 0.945), wide, low, cloth, len(name) + w, rag=0.05); f.by(tie, o)
    f.skin(["pelvis", "spine"], *belt(0.94, 0.203, 0.168, hide, 0.04, 0.062, False)); disc = lathe([(0.0, 0.016), (0.030, 0.014), (0.043, 0.006), (0.048, 0.0), (0.0, -0.004)], bronze, 36, raw=True); f.on("pelvis", aim([disc, tube([(0.036 * math.cos(q), 0.036 * math.sin(q), 0.013) for q in np.linspace(0.7, 5.6, 20)], [0.0045] * 20, rune, seg=6, n=1)], (0, -0.142, 0.94), (0, -1, 0.1)))
    strap = [(0.20, 0.17, 1.40), (0.24, 0.0, 1.475), (0.17, -0.185, 1.38), (0.04, -0.250, 1.24), (-0.10, -0.205, 1.09), (-0.205, -0.08, 0.98), (-0.19, 0.12, 0.96)]; f.skin(["pelvis", "spine", "chest"], sash(strap, 0.066, cloth, w))
    for s in "LR": f.on(f"fore{s}", bracer(g, s, bronze, (0.079, 0.060), (0.34, 0.90), trim))
    cap, low = pauldron(g, "R" if w != 1 else "L", bronze, 1.12, 2, trim); side = "armR" if w != 1 else "armL"; f.by(lambda P: {"chest": 0.45 + 0 * P[:, 0], side: 0.55 + 0 * P[:, 0]}, cap); f.on(side, low)
    # Blade in the right hand; the left is a claw with stolen life in it
    f.on("handR", hand(g, "R", black, 1.3, size=1.12), held(g, "R", hooked_blade(glow=rune, trim=bronze), 1.3, 1.12, 90)); f.trail = blade_line(g, "R", 0.40, 0.80, 1.3, 1.12)
    f.on("handL", hand(g, "L", black, curl=(18, 34, 30), size=1.12, spread=0.8)); m = axes(g, "L") @ Matrix.Scale(HAND * 1.12, 4)
    for pts, r in heads.finger_lines(1.3, (18, 34, 30), 0.8): a, b = V(pts[-2]), V(pts[-1]); f.on("handL", spike(m @ b, m.to_3x3() @ (b - a), 0.050, 0.0085, claw))
    orb = m @ V((0.5, -6.2, 9.5)); swirl = [[orb + V((math.cos(q + k), math.sin(q + k), tilt * math.sin(q))) * (0.066 + 0.006 * q) for q in np.linspace(0, 4.6, 14)] for k, tilt in ((0.0, 0.6), (2.1, -0.6))]
    f.on("handL", ball(orb, 0.050, rune), tube(swirl[0], list(np.linspace(0.0015, 0.0055, 11)) + [0.005, 0.003, 0.001], rune, seg=8, n=4))
    guard = dict(root=(0, 0, -0.06), hips=(2, 0, -12), spine=(4, 0, -8), head=(-24, 0, 12), footL=(0.04, -0.15, 0), footR=(-0.06, 0.14, 0), stepL=(0, 0, 6), stepR=(0, 0, -24), kneeL=(0.4, -1, 0), kneeR=(-0.6, -1, 0),
                 handR=(-0.54, -0.14, 1.14), haftR=(-0.50, 0.35, 1), handL=(0.40, -0.34, 1.24), haftL=(0.7, -0.35, 0.7), elbowL=(1, 0.4, -0.5), jaw=(6, 0, 0))
    march = {**guard, "hips": (6, 0, -4), "handR": (-0.42, -0.14, 1.02), "handL": (0.40, -0.24, 1.08), "footL": (0.03, 0, 0), "footR": (-0.03, 0, 0)}
    f.moves = dict(idle=moves.idle(guard, 1.3), walk=moves.walk(march, 0.27, 0.13, 1.1, 0.030, 9, 0.10), attack=moves.pounce(guard), hit=moves.hit(guard), die=moves.die(guard, thick=0.17, head=(-14, 0, 40))); f.guard = guard
    return f


wolfkin.card = dict(team=0x2f8a48, lens=168, look=(0.0, -0.1, 1.46), **{"from": (0.0, -8.0, 1.60)}, who=[
    ("a", dict(hips=(3, 0, 6), head=(-10, -4, -8), handR=(-0.42, -0.26, 1.16), haftR=(-0.95, 0.10, 0.55), handL=(0.34, -0.36, 1.24)), 22, (0.03, -0.3, 0)),
    ("b", dict(head=(-9, 4, -6), handR=(-0.40, 0.0, 0.95), haftR=(-1, 0.3, 0.3)), -8, (-0.44, 0.8, 0.02)), ("c", dict(head=(-9, 0, 4), jaw=(18, 0, 0), handR=(-0.36, 0.0, 0.92), haftR=(-0.4, 0.5, -0.6)), 34, (0.50, 0.6, 0))])


PEOPLES = (humans, kingdom, elves, wildwood, orcs, horde, dwarves, forge, highlands, summits, rivers, deep, ryole, academy, beastfolk, kinfolk, sewer, rats, lizards, suns, dinosaurs, dragons, bugs, hive, abyss, tides, fungi, spores, perch, nests, giants, titans, vampires, manor, undead, barrow, clockwork, guildhall)
UNITS = {u.__name__.replace("_", "-"): u for u in (footmen, wolfkin, *(u for m in PEOPLES for u in m.UNITS))}

if __name__ == "__main__":
    import sheet; sheet.main(UNITS)
