"""The wood elves: long bones, long ears, leaf and bark and undyed leather. Their side's colour is in cloth they wove, so it is never much."""
from humans import *
from flyers import *

ELF = dict(R.HUMAN, hip=(0.098, 0.02, 0.935), spine=(0, 0.02, 1.03), chest=(0, 0.01, 1.19), neck=(0, 0.025, 1.445), head=(0, 0.02, 1.532), shoulder=(0.196, 0.01, 1.38), elbow=(0.375, 0.03, 1.135), wrist=(0.495, -0.06, 0.91), knee=(0.128, -0.03, 0.525))
LOOK = dict(fair=1.0, ears="long", ear=1.0, slant=0.42, jaw=0.95, chin=0.80, brow=0.62, nose=0.74, nose_long=0.0, cheek=0.95, fat=0.28, age=0.0, eye=1.18, lid=0.36, frown=0.0, neck=0.86, wide=0.95, long=0.94, lips=1.05)  # short faces with large eyes: long lean ones look ill in hard light
FACES = [dict(LOOK, skin=0xc79a72, iris=0x6e8f3a, jaw=0.86, chin=0.70, lips=1.25, eye=1.24, long=0.90, freckles=0.6, her=1.0),  # a young woman
         dict(LOOK, fair=0.5, skin=0x9a6a45, iris=0x9a7a2e, nose=1.05, nose_long=0.5, hook=0.8, brow=0.95, jaw=1.08, chin=1.05, cheek=1.1, fat=0.10, long=1.02, age=0.30, frown=0.3, eye=1.05, stubble=0.35, stubble_hex=0x2a1c14),  # a lean man with a hooked nose
         dict(LOOK, fair=0.35, skin=0xb7906c, iris=0x4f7f6a, age=0.95, jaw=1.04, chin=1.05, brow=1.05, nose=1.0, nose_long=0.3, frown=0.5, fat=0.05, long=1.03, wide=0.99, eye=1.0, lid=0.26, blush=0.7),  # one who has seen five hundred winters
         dict(LOOK, fair=0.8, skin=0x6a4430, lip=0x7a4038, iris=0x9fae58, nose=1.05, snub=0.9, lips=1.45, jaw=0.98, chin=0.85, cheek=1.15, long=0.92, wide=1.02, eye=1.18)]  # broad, dark and cheerful
HAIR = (0x8a5a2c, 0x2a1c14, 0xb9b0a0, 0x1e1614)
SHADES = ((0x8a5a2c, 0xb08a4a, 0x7a3418), (0x2a1c14, 0x4a3018, 0x1a1618), (0xb9b0a0, 0xd8d2c4, 0x8a8478), (0x1e1614, 0x33221a, 0x40281c))
UNDER = dict(ears="round", ear=0.7)  # laid flat under a hood
BARK, MOSS, AUTUMN = 0x8a7050, ((0x465a22, 0x93a044)), ((0x7a3a14, 0xc08a2c))
CARD = 0x3f8f55


def elf_head(f, w, long=0.30, braid=True, faces=None, hairs=None, kin=None, **change):
    """Face number `w`, with `long` hair down the back and braids before the ears. `faces`, `hairs`: another people's. `kin`: the number of a squad, which changes every face a little and the hair more: no two squads are the same brothers."""
    FACES_, HAIR = faces or FACES, hairs or globals()["HAIR"]; own = {}
    if kin is not None: rnd = random.Random(kin * 7 + w); own = {k: FACES_[w].get(k, heads.HUMAN[k]) + rnd.uniform(-a, a) for k, a in (("jaw", 0.07), ("chin", 0.10), ("nose", 0.14), ("nose_long", 0.30), ("cheek", 0.12), ("lips", 0.15), ("eye", 0.05), ("long", 0.03), ("slant", 0.15))}; HAIR = HAIR if hairs else [c[(kin + i) % 3] for i, c in enumerate(SHADES)]
    h = Head(heads.face(**{**FACES_[w], **own, "scalp": HAIR[w], **change}), head_at(f)); h.brows(HAIR[w], 0.7); h.lashes(); f.on("head", h.parts)
    if long: tresses(f, h, HAIR[w], long, 4 + w)
    if braid and plaits():
        for x in (-1, 1): p = [V((x * 6.4, -4.2, 5.4)), V((x * 7.9, -2.6, 1.5)), V((x * 7.7, -1.6, -5)), V((x * 7.0, -2.2, -13.5))]; f.on("head", h.plait(HAIR[w], p, seed=w), h.add(tube([p[3] + V((0, 0, 1.3)), p[3] + V((0, 0, 0.1))], [0.62, 0.58], paint(TEAM), seg=12)))
    return h


def circlet(mat=None):
    """A thin band and one leaf over the brow."""
    mat = mat or paint(0x8a7a3c, metal=True)
    if kit.fine: return headgear.circlet(mat)
    band = tube([(7.7 * math.cos(q), 0.6 + (9.5 if math.sin(q) < 0 else 9.4) * math.sin(q), 5.2 - 0.5 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(0.42, 0.18)] * 40, mat, seg=8, n=1, side=(0, 0, 1)); return [band, place(plate([(0, -1.4), (0.9, 0.2), (0, 2.8), (-0.9, 0.2)], 0.35, mat, 0.1), (0, -9.2, 6.0), (-12, 0, 0))]


def bare(f, skin, leg=None, to=0.30):
    """Leggings to the shin and bare feet."""
    trousers(f, leg or leather(0x5c4a30), paint(skin, kind="skin"), r=(0.090, 0.066, 0.046), tall=5, size=0.92, wrap=paint(0x7d7350))


def jerkin(f, hide, hem=0.74, seed=4, team=True):
    """Leather cut like leaves, and a strip of woven cloth in front and behind."""
    coat(f, hide, hem, 0.87, seed, rag=0.035, fold=0.7); f.skin(["pelvis", "spine"], *belt(f.rig.skirt_span[0] + 0.005, 0.160, 0.130, leather(0x3f2d1c)))
    if team:
        for name, y in (("front", -0.150), ("rear", 0.190)): o, tie = flap(f.rig, name, (0, y, f.rig.skirt_span[0]), 0.095, 0.44, paint(TEAM), seed, rag=0.05); f.by(tie, o)


TRAIL = moves.TRAIL


def wild(f, guard, march, attack, stride=0.30, lift=0.14, lean=9.0, **more):
    f = settle(f, guard, march, attack, **more); f.moves["walk"] = moves.walk(march, stride, lift, lean=lean, bounce=0.03); return f


def leaf_spear(length=2.1): return spear(length, steel(), paint(0x7c6244, kind="leather", grain=0.8), blade=0.38, wide=0.050, low=0.42)


def sickle(length=0.44):
    """A curved knife with one edge."""
    m = steel(); L = length; line = [(0.012, 0.06), (0.050, 0.30 * L), (0.058, 0.60 * L), (0.020, 0.88 * L), (-0.050, 1.10 * L)]; back = [(-0.012, 0.84 * L), (0.016, 0.58 * L), (0.012, 0.30 * L), (-0.016, 0.06)]
    return [plate([(x, z) for x, z in clay.curve(line, 4)] + [(x, z) for x, z in clay.curve(back, 4)], 0.013, m, 0.005), tube([(0, 0, 0.065), (0.004, 0, 0.0), (-0.006, 0, -0.085)], [(0.016, 0.013), (0.014, 0.012), (0.018, 0.014)], paint(0x8a7350, kind="leather", grain=0.7), seg=12), tube([(0, 0, 0.058), (0, 0, 0.072)], [(0.024, 0.018)] * 2, brass(), seg=12)]


def blade_dancers(v):
    """Two curved knives, bare feet and bells on the ankles."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.72)); g = f.rig; skin = FACES[w]["skin"]; team = paint(TEAM); bare(f, skin, paint((0x7a6a48, 0x5d6440, 0x6c5a3c, 0x57603c)[w])); jerkin(f, team, 0.80, 3 + w, team=False)
    f.skin(["armL", "armR"], [tube([joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), k) for k in (0.44, 0.60)], [0.057, 0.054], leather(0x5a4228), seg=22) for s in "LR"])
    sleeves(f, paint(skin, kind="skin"), 0.70, skin=skin, bare_=True); names = []
    for x in (-1, 1):  # the ends of the sash fly as they turn
        a = V((x * 0.15, 0.06, 1.00)); g.hang(f"sash{x}", "pelvis", tuple(a), (x * 0.26, 0.22, 0.52), 16, 3.0, 0.35); o = tube([a, a + V((x * 0.05, 0.08, -0.16)), a + V((x * 0.09, 0.13, -0.34)), a + V((x * 0.12, 0.17, -0.52))], [(0.010, 0.030), (0.008, 0.050), (0.007, 0.062), (0.005, 0.070)], team, seg=14, side=(0, 1, 0.3)); f.by(lambda P, n=f"sash{x}", z=a.z: (lambda k: {"pelvis": 1 - k, n: k})(np.clip((z - P[:, 2]) / 0.12, 0, 1)), o)
    f.skin(["pelvis", "spine"], tube([(0.168 * math.cos(q), 0.02 + 0.138 * math.sin(q), 1.015 + 0.012 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 40)], [(0.046, 0.014)] * 40, team, seg=10, n=1, side=(0, 0, 1)))
    for s in "LR":
        c = joint(f, f"foot{s}") + V((0, 0, 0.055)); f.on(f"shin{s}", tube([c + V((math.cos(q) * 0.058, math.sin(q) * 0.062, 0)) for q in np.linspace(0, 6.283, 24)], [0.007] * 24, leather(0x3a2616), seg=6, n=1), [ball(c + V((math.cos(q) * 0.066, math.sin(q) * 0.070, -0.012)), 0.013, brass()) for q in np.linspace(0, 5.5, 8)]); f.on(f"fore{s}", bracer(g, s, leather(0x5a4228), (0.050, 0.040), (0.45, 0.92), brass()))
        f.on(f"hand{s}", held(g, s, sickle(), 1.05))
    h = elf_head(f, w, 0.26, True, kin=1); f.on("head", h.add(circlet())); f.trail = blade_line(g, "R", 0.12, 0.50)
    guard = dict(STAND, spine=(6, 0, -10), hips=(0, 0, -18), root=(0, 0, -0.07), handR=(-0.36, -0.30, 1.12), haftR=(-0.95, -0.25, 0.4), handL=(0.30, -0.28, 1.26), haftL=(0.9, -0.3, 0.35), footR=(-0.06, 0.18, 0.0)); march = dict(guard, hips=(0, 0, -6), handR=(-0.33, 0.22, 1.00), haftR=(-0.35, 0.9, -0.05), elbowR=(-0.5, 1, 0.2), handL=(0.33, 0.22, 1.00), haftL=(0.9, 0.35, -0.35), elbowL=(0.5, 1, 0.2)); return wild(f, guard, march, moves.dance(guard), 0.36, 0.18, 16.0)


def glade_spears(v):
    """Long leaf-shaped spearheads and cloaks sewn from last autumn."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.68)); g = f.rig; skin = FACES[w]["skin"]; trousers(f, leather((0x5c4a30, 0x4c4430, 0x65502f, 0x474028)[w]), leather(0x6b4c2c), r=(0.092, 0.068, 0.048), tall=19, size=0.94); jerkin(f, leather((0x6f6236, 0x586036, 0x7a6438, 0x515a34)[w]), 0.68, 5 + w)
    sleeves(f, paint((0xa79868, 0x8f8a5c, 0xb0a070, 0x868258)[w]), 0.86, skin=skin); shoulders(f, leather(0x6f5a34), 0.72, 2, paint(0x8a7a3c, metal=True)); cape(f, paint(0x5a4020), 0.46, 0.26, 3 + w, paint(TEAM), leaves=leaf_paint(AUTUMN if w % 2 == 0 else (0x8a5a18, 0xb8a03c)))
    h = elf_head(f, (0, 3, 2, 1)[w], 0.24, w % 2 == 0, kin=2); f.on("head", h.add(circlet())); f.on("handR", held(g, "R", leaf_spear(), 1.1)); f.on("shield", place(round_shield(0.21, 1.25, rim=leather(0x4a3a20), boss=brass()), joint(f, "shield") + V((0, -0.12, 0)))); f.trail = blade_line(g, "R", 0.80, 1.45, 1.1); f.thrusts = True
    guard = dict(STAND, handR=(-0.42, -0.16, 1.16), haftR=(-0.12, 0.12, 1), handL=(0.20, -0.33, 1.10), shield=(0.14, -1, 0.05)); return wild(f, guard, dict(guard, hips=(0, 0, -6), handL=(0.26, -0.28, 1.08)), moves.thrust(guard, 1.08))


def longbows(v):
    """Bows taller than the archers, cut from trees that agreed to it."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.56)); g = f.rig; k = (2, 0, 3, 1)[w]; skin = FACES[k]["skin"]; green = paint((0x55602f, 0x49552c, 0x626834, 0x4a4f2c)[w]); trousers(f, leather(0x4f4028), leather(0x5f4428), r=(0.090, 0.066, 0.047), tall=21, size=0.94); jerkin(f, green, 0.58, 7 + w)
    sleeves(f, paint(0xa79c74), 0.86, skin=skin, grip=(0.5, 1.25)); f.on("foreL", bracer(g, "L", leather(0x4a3420), (0.055, 0.043), (0.36, 0.92), brass())); quiver(f, leather(0x5a4a2c), 0xc9d0a8, 8); h = elf_head(f, k, 0, False, kin=3, **UNDER); cloth_hood(f, h, paint(TEAM))
    bow(f, 0.98, paint(0x7a5c34, kind="leather", grain=0.9), 0xc9d0a8, curve=0.20, recurve=0.10, thick=1.15); f.on("handL", held(g, "L", [tube([(0.004, 0, -0.07), (0.004, 0, 0.09)], [0.022, 0.022], paint(TEAM), seg=12)], 1.25))
    guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.02), spine=(1, 0, -4), head=(0, 0, 24), handL=(0.38, -0.34, 1.16), haftL=(0.16, -0.06, 1), handR=(0.08, -0.32, 1.06), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -8), **TRAIL), moves.shoot(guard), 0.26, 0.12, 6.0)


def glade_runners(v):
    """Barefoot archers who shoot, run and shoot again before the first arrow lands."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.78)); g = f.rig; k = (1, 2, 0, 3)[w]; skin = FACES[k]["skin"]; bare(f, skin, leather((0x6e5a38, 0x5a5534, 0x7a6440, 0x4f4a30)[w])); jerkin(f, leather((0x8a6c40, 0x74683c, 0x65522f, 0x7d6a3a)[w]), 0.82, 9 + w)
    sleeves(f, paint(skin, kind="skin"), 0.70, skin=skin, grip=(0.5, 1.25), bare_=True); f.on("foreL", bracer(g, "L", leather(0x4a3420), (0.052, 0.041), (0.36, 0.92))); quiver(f, leather(0x6a4c2c), 0xd8c48a, 6); h = elf_head(f, k, 0.28, True, kin=4); f.on("head", h.add([place(o, (0, 0, 0), (-58, 0, 0), 0.85) for o in feather_(paint(TEAM))]))
    f.skin(["chest"], sash([V((-0.150, 0.06, 1.455)), V((-0.155, -0.09, 1.41)), V((-0.02, -0.165, 1.24)), V((0.14, -0.125, 1.06)), V((0.185, 0.03, 1.00))], 0.045, paint(TEAM), 3 + w)); bow(f, 0.52, paint(0x8a6c40, kind="leather", grain=0.8), 0xd8c48a, curve=0.13, recurve=0.18)
    guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.09), spine=(10, 0, 0), head=(-6, 0, 24), handL=(0.36, -0.34, 1.04), haftL=(0.24, -0.08, 1), handR=(0.10, -0.32, 1.00), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0), footL=(0.05, -0.18, 0), footR=(-0.06, 0.20, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -8), **TRAIL), moves.shoot(guard), 0.42, 0.22, 20.0)


def bark_mask(seed=0):
    """Split oak bark with two slits, tied behind the head."""
    def shape(P):
        M = clay.mirror(P); d = clay.egg(M, (0, 0.2, -1.0), (8.6, 10.9, 13.4)); d = np.maximum(d, -(d + 0.8)); d = np.maximum(d, P[:, 1] + 3.0); d = np.maximum(d, -12.0 - 0.9 * np.sin(P[:, 0] * 1.1 + seed) - P[:, 2]); d = np.maximum(d, P[:, 2] - 9.0 - 1.3 * np.sin(P[:, 0] * 1.7 + seed))
        d = d + 0.32 * np.abs(np.sin(P[:, 0] * 1.5 + 0.8 * np.sin(P[:, 2] * 0.35 + seed))) - 0.16; d = clay.carve(d, clay.limb(M, [(1.5, -10, -0.3), (3.4, -10, 0.1), (5.4, -8.4, 0.9)], (0.35, 0.75, 0.3)), 0.3); d = clay.melt(d, clay.limb(M, [(0, -10.6, 2.0), (0, -11.8, -3.4)], (0.7, 1.0)), 0.8); return clay.melt(d, clay.limb(M, [(0.8, -10.6, 2.0), (3.4, -10.2, 2.2), (6.0, -7.8, 3.4)], (0.7, 0.7, 0.4)), 0.7)
    V_, F_, _ = clay.sculpt(shape, (-10, -14, -16), (10, 0, 12), 0.22 if kit.fine else 0.45, ("bark", 2, seed)); return [solid(V_, F_, paint(BARK, kind="leather", grain=0.9)), tube([(8.3 * math.cos(q), 0.6 + 10.0 * math.sin(q), 1.0) for q in np.linspace(-0.4, 3.54, 30)], [(0.6, 0.2)] * 30, leather(0x3a2a18), seg=6, n=1, side=(0, 0, 1))] + [tube([(x * 5.0, -5.8, 8.0), (x * 6.5, -5.5, 12), (x * (9.0 + seed % 2), -4.5, 15.5)], [0.55, 0.4, 0.12], paint(0x5a4630, kind="leather", grain=0.9), seg=8) for x in (-1, 1)]


def twice(guard, blow):
    """The knife in the left hand follows the blade in the right."""
    left = moves.keys(guard, (0, {}), (2 / 8, dict(handL=(0.44, -0.10, 1.34), haftL=(0.7, -0.2, 0.8))), (3 / 8, dict(handL=(0.46, -0.04, 1.46), haftL=(0.6, 0.2, 1))), (4 / 8, dict(handL=(0.30, -0.40, 1.40), haftL=(0.3, -0.9, 0.5))), (5 / 8, dict(handL=(0.20, -0.56, 1.24), haftL=(-0.1, -1, 0.1))), (6 / 8, dict(handL=(0.32, -0.38, 1.10), haftL=(0.1, -1, 0.2))), (1, {}))
    return lambda t: {**blow(t), **{k: v for k, v in left(t).items() if k in ("handL", "haftL")}}


def leaf_wardens(v):
    """Bark masks and short swords, and nobody hears them come."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.66)); g = f.rig; skin = FACES[w]["skin"]; green = paint((0x6a5c22, 0x745220, 0x5a5c26, 0x784a22)[w]); trousers(f, paint(0x4c4a30), leather(0x4a3a22), r=(0.092, 0.068, 0.048), tall=17, size=0.94, wrap=paint(0x6a6a44)); jerkin(f, leather((0x6e4a2c, 0x5e4028, 0x7a5434, 0x523a26)[w]), 0.68, 11 + w)
    sleeves(f, green, 0.88, glove=leather(0x4a3a22)); shoulders(f, paint(BARK, kind="leather", grain=0.9), 0.80, 2); cape(f, green, 0.50, 0.25, 5 + w, leaves=leaf_paint(AUTUMN)); h = elf_head(f, w, 0, False, kin=5, **UNDER); cloth_hood(f, h, green, deep=-0.6, cape=6, seed=w); scarf(f, paint(TEAM), (0.140, 0.136), 1.478, w, 1.1); f.on("head", h.add([place(o, (0, -0.9, 0), size=1.07) for o in bark_mask(w)]))
    f.on("handR", held(g, "R", sword(0.52, 0.036, 0.075), 1.1)); f.on("handL", held(g, "L", sickle(0.34), 1.05)); f.trail = blade_line(g, "R", 0.14, 0.60)
    guard = dict(STAND, spine=(11, 0, -10), hips=(0, 0, -16), root=(0, 0, -0.11), head=(-8, 0, 18), handR=(-0.36, -0.28, 1.10), haftR=(-0.5, -0.85, -0.2), handL=(0.28, -0.32, 1.10), haftL=(0.75, -0.5, 0.4)); return wild(f, guard, dict(guard, hips=(0, 0, -6), handR=(-0.38, -0.02, 1.0), haftR=(-0.2, 0.3, -0.8)), twice(guard, moves.slash(guard, 1.05)), 0.34, 0.13, 20.0)


def stag_riders(v):
    """Antlered stags with braided manes. The riders use no reins, they ask."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.74), rig=Mounted(ELF, Steed(STAG))); f.size = 0.84; g = f.rig; skin = FACES[(3, 0, 1, 2)[w]]["skin"]; stag(f, ((0x7a5230, 0xb89a70), (0x5f4028, 0x9a7a54), (0x8a6440, 0xc4aa80), (0x4c3626, 0x86694a))[w], (0x4a3422, 0x2e2018, 0x5a4028, 0x231812)[w], w); tack(f, leather(0x5a4228), paint(TEAM), bridle=False, saddle=False)
    trousers(f, leather((0x5c4a30, 0x4c4430, 0x65502f, 0x474028)[w]), leather(0x5f4428), r=(0.092, 0.068, 0.048), tall=18, size=0.94); jerkin(f, paint(TEAM), 0.76, 5 + w, team=False); sleeves(f, paint(0xa79868), 0.86, skin=skin); shoulders(f, leather(0x6f5a34), 0.72, 2, brass()); cape(f, paint(TEAM), 0.66, 0.24, 3 + w); h = elf_head(f, (3, 0, 1, 2)[w], 0.28, True, kin=6); f.on("head", h.add(circlet()))
    f.on("handR", held(g, "R", leaf_spear(2.0), 1.1)); f.trail = blade_line(g, "R", 0.85, 1.38, 1.1); f.thrusts = True; f.moves, f.guard = ride(dict(handR=(-0.40, -0.18, 1.16), haftR=(-0.16, -0.12, 1), handL=(0.20, -0.36, 1.06), haftL=(-0.6, -1, 0.2), elbowL=(1, 0.4, -0.4), spine=(3, 0, 0)), blow="thrust", stride=0.32); return f


class Rooted(Crewed):
    """A machine on roots. Every second root belongs to one of two groups that step in turn: `creepA` and `creepB` say how far, in metres."""
    def __init__(self, *a): super().__init__(*a); self.bones.update({f"creep{n}": ("frame", *self.bones["frame"][1:]) for n in "AB"})

    def solve(self, c): out = super().solve(c); F, at = out["frame"]; return {**out, **{f"creep{n}": (F, np.array((at[0], 0, 0.3)) + c.get(f"creep{n}", (0, 0, 0))) for n in "AB"}}


def creep(f):
    """It heaves itself along: one half of the roots reaches forward while the other half holds the ground."""
    step, TAU = f.moves["walk"], 2 * math.pi
    def reach_(t): t %= 1.0; return (0, 0.18 * math.cos(TAU * t), 0.18 * math.sin(TAU * t)) if t < 0.5 else (0, -0.18 + 0.36 * (t - 0.5) * 2, 0)
    f.moves["walk"] = lambda t: {**step(t), "creepA": reach_(t), "creepB": reach_(t + 0.5), "frame": (0, 0, 0.03 - 0.03 * math.cos(2 * TAU * t)), "lean": (4 * math.sin(2 * TAU * t), 7 * math.sin(TAU * t), 4 * math.cos(TAU * t))}


def thornthrower(v):
    """A bent living tree that flings barbed seed, and the elf who waters it."""
    w = "abcd".index(v); J = dict(pivot=(0, 0.10, 0.34), post=(0, 0.0, 0.3), load=(0, 0.16, 1.60)); g = Rooted(ELF, J, {}); f = person(ELF, (1.00, 0.72), rig=g); f.size = 0.92; bark = paint(0x5a4630, kind="leather", grain=0.9); young = paint(0x6f6a38, kind="leather", grain=0.9); rnd = random.Random(4); leaf = leaf_paint(MOSS); team = paint(TEAM)
    for i in range(9): q = 0.35 + 6.283 * i / 9; d = V((math.cos(q), math.sin(q) * 1.2, 0)); s = V((-d.y, d.x, 0)) * rnd.uniform(-0.2, 0.2); f.by(lambda P, n="AB"[i % 2]: (lambda k: {"frame": 1 - k, f"creep{n}": k})(np.clip((np.hypot(P[:, 0], P[:, 1] - 0.10) - 0.16) / 0.30, 0, 1)), tube([V((0, 0.10, 0.36)) + d * 0.06, V((0, 0.10, 0.24)) + d * 0.22, V((0, 0.10, 0.10)) + d * 0.42 + s * 0.6, V((0, 0.10, 0.03)) + d * 0.60 + s, V((0, 0.10, 0.012)) + d * 0.78 + s * 1.6], [0.110, 0.095, 0.066, 0.040, 0.008], bark, seg=12, n=5))
    f.on("frame", lathe([(0.27, 0.02), (0.23, 0.18), (0.175, 0.34), (0.150, 0.46), (0.0, 0.52)], bark, 32, (0, 0.10, 0), wobble=lambda q, k: 1 + 0.10 * math.sin(5 * q + 3 * k) + 0.05 * math.sin(11 * q)))
    f.on("frame", [ball((0.42 * math.cos(q), 0.10 + 0.50 * math.sin(q), 0.02), (0.13, 0.13, 0.045), paint(0x4a5a24)) for q in (0.6, 2.4, 3.9, 5.5)])
    f.on("beam", tube([(0, 0.10, 0.34), (0.02, 0.09, 0.62), (-0.02, 0.12, 0.95), (0.0, 0.10, 1.28), (0, 0.13, 1.50)], [0.135, 0.108, 0.086, 0.066, 0.052], young, seg=18, n=8), [tube([V((0, 0.12, 1.42)), V((0.16 * math.cos(q), 0.12 + 0.16 * math.sin(q), 1.51)), V((0.22 * math.cos(q), 0.14 + 0.22 * math.sin(q), 1.70)), V((0.14 * math.cos(q), 0.14 + 0.14 * math.sin(q), 1.84))], [0.036, 0.030, 0.021, 0.004], young, seg=8, n=5) for q in np.linspace(0, 6.283, 7)[:-1]], coil((0, 0.108, 0.84), (0, 0.112, 1.00), 0.100, 5, 0.017))
    f.on("beam", tube([(0.112 * math.cos(q * 5), 0.105 + 0.112 * math.sin(q * 5), 0.45 + 0.13 * q) for q in np.linspace(0, 4.6, 50)], [0.010] * 50, paint(0x4f6a28), seg=8, n=1), [tube([V((0, 0.10, z)), V((x, y, z + 0.12)), V((x * 1.7, y * 1.6, z + 0.20))], [0.024, 0.014, 0.004], young, seg=8, n=4) for x, y, z in ((0.14, 0.05, 1.05), (-0.16, 0.12, 0.86), (0.13, 0.2, 0.68))]); f.on("beam", [crown(V((x, y, z)), r, 260 if kit.fine else 150, leaf, i) for i, (x, y, z, r) in enumerate(((0.27, 0.08, 1.27, 0.15), (-0.30, 0.17, 1.08, 0.17), (0.24, 0.30, 0.90, 0.15)))])
    f.on("beam", tube([(0.125 * math.cos(q), 0.10 + 0.125 * math.sin(q), 0.72 + 0.03 * math.sin(2 * q)) for q in np.linspace(0, 6.283, 30)], [(0.075, 0.012)] * 30, team, seg=8, n=1, side=(0, 0, 1))); a = V((0.085, 0.06, 0.72)); g.hang("rag", "beam", tuple(a), tuple(a + V((0.09, -0.02, -0.46))), 20, 4, 0.8); f.by(lambda P: (lambda k: {"beam": 1 - k, "rag": k})(np.clip((0.72 - P[:, 2]) / 0.08, 0, 1)), tube([a, a + V((0.05, 0, -0.18)), a + V((0.09, -0.02, -0.46))], [(0.008, 0.040), (0.007, 0.090), (0.005, 0.120)], team, seg=12, side=(1, 0, 0)))
    pod = V(J["load"]); f.on("load", ball(pod, (0.115, 0.115, 0.13), paint(0x8a5424, kind="leather", grain=0.8)), [spike(pod + V((math.cos(q) * math.cos(t), math.sin(q) * math.cos(t), math.sin(t))) * 0.108, (math.cos(q) * math.cos(t), math.sin(q) * math.cos(t), math.sin(t)), 0.095, 0.016, paint(0xc8b070, kind="bone")) for t, n in ((-0.5, 6), (0.15, 7), (0.8, 5)) for q in np.linspace(0, 6.283, n + 1)[:-1]])
    k = (2, 3, 0, 1)[w]; skin = FACES[k]["skin"]; bare(f, skin, leather(0x5c4a30)); jerkin(f, team, 0.74, 5 + w, team=False); sleeves(f, paint(0x9a8f64), 0.86, skin=skin, to=0.72); elf_head(f, k, 0.30, True, kin=7); cape(f, team, 0.60, 0.24, 3 + w); f.on("pelvis", place([lathe([(0.0, -0.20), (0.07, -0.20), (0.085, -0.10), (0.075, 0.0), (0.082, 0.01)], paint(0x8a7350, kind="leather", grain=0.8), 24, (0, 0, -0.03), raw=False), tube([(0.075 * math.cos(q), 0, 0.075 * math.sin(q) - 0.02) for q in np.linspace(0, 3.14, 14)], [0.007] * 14, leather(0x3a2a18), seg=6, n=1)], (0.215, -0.03, 0.90), (0, 0, 70)))
    x = 0.74 if w % 2 == 0 else -0.74; guard = dict(STAND, handR=(-0.32, -0.26, 1.10), haftR=(-0.2, -1, 0.1), handL=(0.32, -0.22, 0.98), haftL=(0, 0, 1), spine=(3, 0, 0)); serve(f, guard, (x, 0.40, -36 if x > 0 else 36), (0.05, 1.15, 0), -66.0, 14.0, 0.03, strain=16); creep(f); return f


def crown(c, r, count, mat, seed):
    """A puff of leaves."""
    rnd = np.random.default_rng(seed); d = rnd.normal(size=(count, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; return leafage(np.array(c) + d * r * rnd.uniform(0.35, 1.0, (count, 1)) * (1, 1, 0.8), mat, seed, count, 0.045)


def great_eagle(v):
    """Wings as wide as a barn. It fights for the elves because it likes them, for now."""
    w = "abcd".index(v); f = Body(Bird(EAGLE)); f.size = 0.82; eagle(f, ((0x3a2616, 0x5a3c22, 0x74502e, 0xd8ccb0), (0x2c2420, 0x4a3c34, 0x665446, 0xb8ac98), (0x4a2c14, 0x7a4c24, 0x94643a, 0xe0d4b8), (0x3a2616, 0x5a3c22, 0x74502e, 0xd8ccb0))[w], ((0xc89a5a, 0xe2c48a), (0xd8d0c0, 0xece6d8), (0xb87a3a, 0xdca860), (0xc89a5a, 0xe2c48a))[w])
    c = V(f.rig.J["neck"]) + V((0, 0.06, -0.02)); f.skin(["trunk", "crest0"], tube([c + V((0.158 * math.cos(q), 0.05 * math.sin(q), 0.165 * math.sin(q))) for q in np.linspace(0, 6.283, 40)], [(0.012, 0.042)] * 40, paint(TEAM), seg=10, n=1, side=(0, 1, 0.3)), ball(c + V((0, -0.06, -0.175)), 0.034, brass()))
    f.on("trunk", draped([(1.190, 0.02, 0.10, 0.06, 0), (1.178, 0.09, 0.17, 0.06, 0.1), (1.11, 0.170, 0.22, 0.06, 0.2), (1.00, 0.200, 0.25, 0.06, 0.6)], paint(TEAM), 90, 4, 0.03, 8))
    f.moves, f.guard = moves.fly(dict(tilt=(-16, 0, 0), claws=(14, -6, 0)), 0.50, 1.0, "talons", 0.74); return f


def card_(a, b, c, turn=18, **k): out = card(a, b, c, team=CARD, look=(0.02, 0, 1.53), **k); v, pose, _, at = out["who"][0]; return {**out, "who": [(v, pose, turn, at), *out["who"][1:]]}  # `turn`: how far the leader looks to the side
EASY = dict(moves.RESTED, handR=(-0.29, 0.03, 0.80), elbowR=(-0.7, 1, -0.2))  # the free arm hangs
blade_dancers.card = card_(dict(handR=(-0.34, -0.36, 1.22), haftR=(-0.9, -0.2, 0.75), handL=(0.26, -0.34, 1.14), haftL=(0.8, -0.2, 0.8)), {}, {})
glade_spears.card = card_(dict(handR=(-0.38, -0.20, 1.16), haftR=(-0.58, -0.58, 0.66), handL=(0.28, -0.32, 0.94)), dict(haftR=(-0.08, 0.12, 1)), dict(haftR=(-0.04, 0.12, 1)))
longbows.card = card_(moves.DRAWN, dict(EASY, handL=(0.36, -0.28, 1.06)), dict(EASY, handL=(0.36, -0.28, 1.06)), 40)
glade_runners.card = card_(dict(moves.DRAWN, root=(0, 0, 0)), dict(EASY, root=(0, 0, 0)), dict(EASY, root=(0, 0, 0)), 40)
leaf_wardens.card = card_(dict(handR=(-0.44, -0.32, 1.18), haftR=(-0.45, -0.10, 1), root=(0, 0, 0), spine=(4, 0, 8), head=(-2, 0, -14)), dict(root=(0, 0, 0)), dict(root=(0, 0, 0)))
stag_riders.card = {**card_({}, {}, {}, lens=158), "look": (0.02, 0, 1.66), "who": [("a", dict(handR=(-0.40, -0.14, 1.16), haftR=(-0.50, -0.85, 0.42), elbowR=(-0.6, 1, 0.1), spine=(5, 0, 4), head=(-3, 0, -14), crane=(10, 0, 24)), 18, (0.02, -0.55, 0)), ("b", dict(handR=(-0.36, -0.16, 1.14), haftR=(-0.10, -1, 0.42), elbowR=(-0.6, 1, 0.1), head=(0, 0, 8), crane=(6, 0, -22)), -14, (-0.56, 0.75, 0)), ("c", dict(head=(0, 0, -4), crane=(4, 0, 18)), 30, (0.60, 0.75, 0))]}
HIP = dict(draw=(0, 0, 0), handR=(-0.21, -0.12, 1.00), haftR=(0.2, -1, 0.3), elbowR=(-1, 0.5, 0.1), handL=(0.31, -0.02, 0.84), haftL=(0, -1, 0.1), elbowL=(0.7, 1, -0.2))  # one hand on the belt, the cord let go
thornthrower.card = {**card_({}, {}, {}, lens=140), "look": (0.02, 0, 1.24), "who": [("a", dict(HIP, crew=(-0.66, -0.35, 14), beam=(-6, 0, 0), head=(-1, 0, -8)), 8, (0.30, 0.20, 0)), ("b", dict(crew=(0.62, 0.0, -16), beam=(-50, 0, 0)), 0, (0.18, 1.40, 0)), ("d", dict(crew=(-0.16, -0.95, 6), beam=(-60, 0, 0)), 0, (0.0, 2.80, 0))]}
great_eagle.card = {**card_({}, {}, {}, lens=92), "look": (0.0, 0, 1.36), "who": [("a", dict(trunk=(0, 0, 0.12), tilt=(6, 0, 0), wing=(38, 16, 10), wrist=(10, 0, 14), crane=(12, 0, -20), nod=(12, 0, -26)), 34, (0.10, 0, 0))]}
UNITS = (blade_dancers, glade_spears, longbows, leaf_wardens, glade_runners, stag_riders, thornthrower, great_eagle)
