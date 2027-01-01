"""The dwarves: short legs, wide backs, beards worth more than the armour under them. Iron, brass, thick wool."""
from humans import *
from scipy.interpolate import PchipInterpolator

DROP = 0.35
DWARF = dict(hip=(0.125, 0.02, 0.56), spine=(0, 0.02, 0.65), chest=(0, 0.01, 0.82), neck=(0, 0.015, 1.08), head=(0, 0.005, 1.135), shoulder=(0.272, 0.01, 1.015), elbow=(0.440, 0.03, 0.80), wrist=(0.545, -0.07, 0.60), knee=(0.155, -0.03, 0.33), ankle=(0.170, 0.03, 0.105), toe=(0.195, -0.15, 0.03))
BUILD = (1.30, 1.28, DROP); SMALL = 0.86  # built at human scale and shown smaller
LOOK = dict(nose=1.55, nose_long=0.35, jaw=1.14, chin=1.1, brow=1.16, eye=1.10, cheek=1.2, fat=0.55, age=0.75, frown=0.7, lid=0.22, neck=1.25, stubble=0.6)
FACES = [dict(LOOK, skin=0xc48c68, iris=0x3f6a8a, blush=0.9), dict(LOOK, skin=0xb87c58, nose=1.75, snub=0.8, iris=0x5a4a2a, blush=1.0), dict(LOOK, skin=0xcb9c7c, age=1.0, hook=0.7, iris=0x6a7a80, blush=0.9), dict(LOOK, skin=0x8a5a3e, lip=0x7a4238, nose=1.65, iris=0x3a2614)]
HAIR = (0x8a3f1a, 0x2e2018, 0xc9c2b4, 0x5a3a1e)
BEARDS = ((0x8a3f1a, 0xa85a22, 0x6e2c16), (0x2e2018, 0x1e1a1a, 0x4a3426), (0xc9c2b4, 0x8c8880, 0xa89a80), (0x5a3a1e, 0x9a7440, 0x3e2c1e))  # each of the four in three shades: no two squads are the same four brothers
CARD = 0xb9852c


def old_iron(): return paint(0x6a6a68, metal=True, rough=0.70)  # work iron, never polished


def dwarf(hem=0.32, rig=None):
    """Nobody yet, but the right shape."""
    f = person(DWARF, (0.62, hem), BUILD, rig); f.size = SMALL; f.rig.fat.update(chest=1.4, spine=1.4, pelvis=1.4); f.rig.clear = 0.20; return f


def legs(f, cloth, boot=None, tall=15): trousers(f, cloth, boot or leather(0x4a3222), r=(0.122, 0.098, 0.076), tall=tall, size=1.18)


def girdle(f, mat=None, wide=1.0): f.skin(["pelvis", "spine"], *belt(0.625, 0.232 * wide, 0.186 * wide, mat or leather(0x4a2f1c), 0.02, 0.075))


def dwarf_head(f, w, length=8.0, plaits=2, hair_=True, **change):
    """Face number `w` and a beard: `plaits` of it are bound in brass, the rest hangs."""
    kin = int(length * 10) + 5 * plaits + 11 * w; rnd = random.Random(kin); hair = BEARDS[w][kin % 3]; own = {k: FACES[w].get(k, heads.HUMAN[k]) + rnd.uniform(-a, a) for k, a in (("jaw", 0.10), ("brow", 0.12), ("nose", 0.28), ("nose_long", 0.45), ("cheek", 0.15), ("fat", 0.30), ("age", 0.20), ("ear", 0.15), ("hook", 0.4), ("frown", 0.35))}; own["scar"] = (0, 0, 0, 1, 2)[kin % 5]
    h = Head(heads.face(**{**FACES[w], **own, "scalp": hair, **change}), V(f.rig.bones["head"][1]) + V((0, -0.030, 0.146)), HEAD * 1.12); h.brows(hair, 1.8); h.lashes(); h.beard(hair, length, 1.5, 1.7, count=60000, curl=0.16, clump=0.6)
    hue = paint(hair, kind="leather", grain=0.9)
    for x in ((0,), (-1, 1), (-1, 0, 1))[plaits - 1] if plaits else ():
        p = [V((x * 3.4, -7.6, -9.5)), V((x * 4.2, -12.6, -14.5)), V((x * 4.6, -13.8, -20.5)), V((x * 4.4, -13.2, -27.0 + abs(x) * 3))]; pts = spline([tuple(q) for q in p], 6); h.plait(hair, p, r=1.55, twist=2.6, seed=x + 5) if kit.fine else h.add(tube([V(q[:3]) for q in pts], [1.75 - 0.045 * i + 0.28 * math.sin(i * 2.1) for i in range(len(pts))], hue, seg=14, n=1)); h.add(tube([p[2].lerp(p[3], 0.45), p[2].lerp(p[3], 0.75)], [2.0, 1.9], brass(), seg=14, n=1)); kit.fine or h.add(tube([p[2].lerp(p[3], 0.75), p[3], p[3] + V((0, 0, -3.0))], [1.2, 1.5, 0.2], hue, seg=12, n=3))
    if hair_: h.hair(hair, 6.5, count=24000, back=(0, 1, -0.5), sides=(0.8, -0.8), lift=0.14, clump=0.5)
    f.on("head", h.parts); return h


def mail_hood(h):
    """Ends inside the collar. Near by the beard at the sides lies under it and hangs out over it at the chin."""
    o = coif(mail(), (6.6, 7.6), -13, 13.0, on=h.f)
    if kit.fine: tuck(h, True)
    return o


def steady(f, guard, going, attack, **more):
    if "elbowR" not in going: going = {**going, "elbowR": (-0.55, 1, -0.5)}  # on the march the elbow goes back, not out
    f = settle(f, guard, going, attack, 1.2, **more); f.moves["hit"] = moves.hit(guard, 1.6); f.moves["walk"] = moves.walk(going, 0.35, 0.16, 1.9, 0.036, 8.0, 0.13); f.moves["die"] = moves.die(guard, thick=0.24, head=(-14, 0, 26), armsR=(-0.56, 0.02, 0.88), armsL=(0.54, 0.0, 0.90), **moves.beside(moves.way_down(guard, 0.24))); fall = f.moves["die"]
    def sink(t): c = dict(fall(t)); k = 0.10 * max(0.0, 1 - abs(6 * t - 2)); x, y, z = c["root"]; return {**c, "root": (x, y, z - k)}  # short legs hide a bent knee: he sinks deeper before he falls
    f.moves["die"] = sink; return f


def tabard(f, seed=3, low=0.34, wide=0.150):
    team = paint(TEAM)
    for name, y in (("front", -0.196), ("rear", 0.236)): o, tie = flap(f.rig, name, (0, y, 0.63), wide, low, team, seed, rag=0.0); f.by(tie, lay(o, f.skirt))
    f.skin(TORSO, *fit(f, bib(team)))


def war_axe(length=0.86, metal=None):
    metal = metal or steel(); z = length - 0.24; out = [tube([(0, 0, -0.18), (0, 0, length - 0.14)], [0.018, 0.017], paint(0x6a4528, kind="leather", grain=0.8), seg=14), tube([(0, 0, -0.20), (0, 0, -0.15)], [0.024, 0.024], brass(), seg=14), tube([(0, 0, z - 0.07), (0, 0, z + 0.09)], [0.023, 0.022], metal, seg=14)]
    return out + [plate([(0.0, z - 0.040), (0.05, z - 0.042), (0.125, z - 0.115), (0.150, z - 0.045), (0.153, z + 0.035), (0.135, z + 0.090), (0.05, z + 0.042), (0.0, z + 0.04)], 0.020, metal, 0.011), plate([(-0.03, z - 0.022), (-0.060, z - 0.024), (-0.060, z + 0.026), (-0.03, z + 0.024)], 0.034, metal, 0.008)]


def hammer(length=0.62, stone=False):
    m = paint(0x8a857a, kind="stone") if stone else iron(); z = length - 0.18; return [tube([(0, 0, -0.16), (0, 0, z + 0.05)], [0.018, 0.017], paint(0x7a5230, kind="leather", grain=0.8), seg=14), box((0.155, 0.066, 0.072), (0.01, 0, z), m, 0.014), box((0.020, 0.072, 0.078), (0.060, 0, z), iron(), 0.004)]


def round_(k, z, n=72, rx=8.7, ry=10.6, cy=0.6): return [V((rx * k * math.cos(q), cy + ry * k * math.sin(q), z(q) if callable(z) else z)) for q in np.linspace(0, 6.283, n, endpoint=False)]


def morion(metal, trim):
    """The pikemen's: a high comb, and a brim that rises to a point before and behind."""
    up = lambda k: lambda q: 4.4 + 9.0 * max(0, k - 1.0) * (2.2 * abs(math.sin(q)) ** 2.5 - 0.55); dome = loft([round_(k, z) for k, z in ((1.0, 4.2), (1.0, 6.4), (0.95, 9.0), (0.82, 11.6), (0.58, 13.8), (0.28, 15.0), (0.01, 15.3))], metal); dome["room"] = (8.2, 10.0, 0.6, 4.2, 99, 11.0)
    comb = [V((0, 0.6 + 10.2 * math.cos(q), 6.8 + (8.4 + 3.4 * math.sin(q) ** 2) * math.sin(q))) for q in np.linspace(0.25, 2.90, 22)]
    return [dome, loft([round_(k, up(k)) for k in (0.99, 1.10, 1.24, 1.36, 1.38, 1.35, 1.10, 0.99)], metal), tube([*(p := round_(1.375, up(1.375))), p[0]], [0.32] * 73, trim, seg=8, n=1), tube(comb, [(0.45, 1.9 * math.sin(math.pi * (0.12 + 0.76 * i / 21)) + 0.3) for i in range(22)], trim, seg=12, n=1, side=(1, 0, 0)), tube([*(b := round_(1.02, 5.2)), b[0]], [(0.9, 0.3)] * 73, trim, seg=8, n=1, side=(0, 0, 1))]


def pit_helmet(metal):
    """The miners': a low iron pot with a peak over the eyes, a cross of straps and a stub of candle."""
    dome = loft([round_(k, z) for k, z in ((1.03, 4.0), (1.03, 6.2), (0.99, 8.6), (0.86, 10.8), (0.58, 12.4), (0.25, 13.0), (0.01, 13.1))], metal); dome["room"] = (8.2, 10.0, 0.6, 4.0, 99, 11.0)
    peak = lambda t: [V((8.9 * (1 + 0.10 * t) * math.cos(q), 0.6 - 10.9 * (1 + 0.42 * t) * math.sin(q) ** (1 - 0.15 * t), 4.6 - 1.7 * t * math.sin(q))) for q in np.linspace(0.12, 3.02, 30)]; rows = [peak(t) for t in (0, 0.4, 0.8, 1.0)]; brim = mesh([p for r in rows for p in r], [(i * 30 + j, i * 30 + j + 1, (i + 1) * 30 + j + 1, (i + 1) * 30 + j) for i in range(3) for j in range(29)], metal); brim.modifiers.new("t", "SOLIDIFY").thickness = 0.45; tallow = paint(0xe8dcb8, kind="bone")
    strap = lambda x, y: tube([V((x * 9.1 * math.cos(q), 0.6 + y * 11.1 * math.cos(q), 4.4 + 8.95 * math.sin(q) ** 0.8)) for q in np.linspace(0.02, 3.12, 24)], [(0.9, 0.22)] * 24, iron(), seg=8, n=1, side=(y, x, 0))
    return [dome, brim, strap(1, 0), strap(0, 1), ball((0, -11.6, 6.6), (1.7, 1.2, 0.7), iron()), tube([(0, -12.0, 6.6), (0.1, -12.0, 10.4)], [0.95, 0.85], tallow, seg=12), tube([(0.1, -12.0, 10.2), (0.0, -12.1, 11.4), (0.15, -12.0, 13.0)], [0.35, 0.60, 0.02], paint(0xffb84a, glow=5.0), seg=10, n=4)]


def gate_helm(metal, trim):
    """The shieldbearers': a flat-topped iron bucket with a slit for the eyes, open below for the beard."""
    n = 72; cut = lambda q: 4.0 - 8.0 * max(0, 1 - abs(-math.sin(q) - 0.42) / 0.34) ** 0.6 * (math.sin(q) < 0); shell = loft([round_(1.03, cut), round_(1.05, 5.2), round_(1.04, 8.4), round_(0.99, 11.2), round_(0.90, 11.9), round_(0.5, 12.3), round_(0.01, 12.4)], metal); shell["room"] = (8.4, 10.2, 0.6, 4.0, 99, 11.4)
    ring = lambda k, z, w: tube([*(r := round_(k, z)), r[0]], [(w, 0.35)] * (n + 1), trim, seg=8, n=1, side=(0, 0, 1)); return [shell, ring(1.065, 5.0, 0.9), ring(1.01, 11.0, 0.7), tube([(0, -10.5, 11.0), (0, -11.2, 6.0), (0, -12.0, 1.0), (0, -12.4, -1.4)], [(0.65, 0.3), (0.65, 0.3), (0.65, 0.3), (1.0, 0.3)], trim, seg=12, side=(1, 0, 0))] + [ball((9.4 * math.cos(q), 0.6 + 11.4 * math.sin(q), 7.9), 0.38, trim) for q in np.linspace(0.13, 6.41, 17)[:-1]]


def horned(size=1.0):
    """Curled ram's horns on both sides of a helmet."""
    horn = paint(0xb8a47c, kind="bone", grain=0.6); q = np.linspace(0, 5.0, 26); return [tube([V((x * (8.2 + 1.5 * size * a), 1.5 + size * (3.6 - 0.36 * a) * math.sin(a) * 1.25, 9.5 - size * (3.6 - 0.36 * a) * (1 - math.cos(a)) * 1.1 + 1.5 * math.sin(a))) for a in q], [size * (2.1 * (1 - i / 26) + 0.12 + 0.16 * (i % 3 == 0)) for i in range(26)], horn, seg=14, n=1) for x in (-1, 1)]


def fur_cap(f, h, w):
    """The crossbows': leather with a thick rim of fur."""
    h_ = V(f.rig.bones["head"][1]) + V((0, -0.030, 0.146)); s = HEAD * 1.12; f.on("head", h.add(cap(leather(0x5a3c24)))); f.on("head", ruff([h_ + p * s for p in round_(1.10, 4.9, 26)], [1.9 * s] * 26, ((0x8a6f4e, 0x5a4632), (0x6a6460, 0x3f3a38), (0xb09a78, 0x7a6448), (0x4a3828, 0x2e2219))[w], 9000, 0.024, (0, 0, 0.2), 4 + w))


def axe_guard(v):
    """Four bearded veterans in mail to the knee."""
    w = "abcd".index(v); f = dwarf(); g = f.rig; legs(f, leather(0x4c3a2a)); coat(f, mail(), 0.32, 1.05, 4 + w, fold=0.5); tabard(f, 3 + w); girdle(f, wide=1.04); sleeves(f, mail(), 1.16, glove=leather(0x4a3222))
    for s in "LR": f.on(f"fore{s}", bracer(g, s, iron(), (0.078, 0.062), (0.40, 0.94), leather(DARK)))
    h = dwarf_head(f, w, 9.0, (2, 1, 3, 2)[w], hair_=False); f.on("head", h.add(mail_hood(h)), h.add(helm("spangen", steel(), iron(), nasal=w % 2 == 0, seed=w)))
    f.on("handR", held(g, "R", war_axe(), 1.2, 1.15, EDGE)); f.trail = blade_line(g, "R", 0.42, 0.78, 1.2, 1.15); f.on("shield", place(round_shield(0.285, 1.0, boss=brass(), rim=iron(), sign=LINEN), V(g.bones["shield"][1]) + V((0, -0.15, 0))))
    guard = dict(STAND, handR=(-0.52, -0.30, 1.10), haftR=(-0.6, 0.55, 0.9), handL=(0.20, -0.36, 1.08), shield=(0.12, -1, 0.05)); return steady(f, guard, dict(guard, hips=(0, 0, -6), handR=(-0.42, -0.16, 1.10)), moves.slash(guard, 1.05))


def gatewardens(v):
    """Tower shields and short spears, made for corridors."""
    w = "abcd".index(v); f = dwarf(); g = f.rig; legs(f, leather(0x4a3c30)); coat(f, paint((0x6a5038, 0x5c4a3c, 0x705a40, 0x54463a)[w]), 0.34, 1.04, 6 + w); f.skin(["spine", "chest"], *fit(f, cuirass(iron(), iron()))); girdle(f, wide=1.05); sleeves(f, mail(), 1.16, glove=leather(0x4a3222)); shoulders(f, iron(), 1.32, 1)
    for name, y in (("front", -0.205), ("rear", 0.245)): o, tie = flap(g, name, (0, y, 0.61), 0.13, 0.32, paint(TEAM), w, rag=0.0); f.by(tie, lay(o, f.skirt))
    h = dwarf_head(f, (2, 0, 1, 3)[w], 7.0, (3, 2, 1, 2)[w], hair_=False); f.on("head", h.add(mail_hood(h)), h.add(helm("kettle", iron(), iron(), seed=w)))
    f.on("handR", held(g, "R", spear(1.35, steel(), None, 0.30, 0.046, 0.40), 1.2, 1.12)); f.trail = blade_line(g, "R", 0.50, 0.98, 1.2, 1.12); f.thrusts = True; f.on("shield", place(tower_shield(), V(g.bones["shield"][1]) + V((0, -0.17, -0.10))))
    guard = dict(STAND, handR=(-0.52, -0.20, 1.14), haftR=(-0.22, 0.12, 1), handL=(0.12, -0.40, 1.14), shield=(0.04, -1, 0.03), spine=(6, 0, -6)); return steady(f, guard, dict(guard, hips=(0, 0, -4)), moves.thrust(guard, 0.95))


def tower_shield(w=0.27, h=0.44, face=None, rim=None, sign=None):
    """A door that goes to war: planks, iron edge, a brass anvil on the side's colour."""
    face, rim, sign = face or paint(TEAM, kind="bone"), rim or iron(), sign or brass(); bend = lambda x: 0.9 * x * x; outline = [(-w, h * 0.80), (-w * 0.5, h * 0.96), (0, h), (w * 0.5, h * 0.96), (w, h * 0.80), (w, -h * 0.9), (w * 0.5, -h), (-w * 0.5, -h), (-w, -h * 0.9)][::-1]; edge = outline + outline[:1]
    out = [plate(outline, 0.035, face, 0.004, 0.9), tube([(x, bend(x), z) for x, z in edge], [0.012] * len(edge), rim, seg=10, n=3, side=(0, 1, 0))] + [tube([(x, bend(x) - 0.020, z) for x in np.linspace(-w, w, 11)], [(0.006, 0.026)] * 11, rim, seg=8, n=1, side=(0, 1, 0)) for z in (h * 0.62, -h * 0.62)]
    anvil = [(-0.13, 0.085), (0.10, 0.085), (0.10, 0.045), (0.035, 0.02), (0.035, -0.045), (0.085, -0.075), (0.085, -0.10), (-0.085, -0.10), (-0.085, -0.075), (-0.035, -0.045), (-0.035, 0.02), (-0.09, 0.045)]
    return out + [place(plate(anvil[::-1], 0.016, sign, 0.004), (0, -0.026, 0.02))] + [ball((x, bend(x) - 0.03, z), 0.016, brass()) for x in (-w * 0.82, 0, w * 0.82) for z in (h * 0.62, -h * 0.62)]


def crossbow():
    """Built along +Z, its trigger at 0 and the string side up (+Y)."""
    wood, m = paint(0x6a4528, kind="leather", grain=0.8), steel(); a = 0.44; prod = [(x, 0.028 - 0.0, a - 0.55 * x * x * 1.2) for x in np.linspace(-0.36, 0.36, 15)]
    return [tube([(0, -0.045, -0.36), (0, -0.018, -0.18), (0, 0, 0), (0, 0.004, a)], [(0.022, 0.048), (0.020, 0.036), (0.022, 0.028), (0.022, 0.024)], wood, seg=14, side=(1, 0, 0)), tube(prod, [(0.007 + 0.008 * (1 - abs(i - 7) / 7), 0.014 + 0.012 * (1 - abs(i - 7) / 7)) for i in range(15)], m, seg=10, n=1, side=(0, 0, 1)), tube([prod[0], (0, 0.040, 0.10), prod[-1]], [0.0052] * 3, paint(0xd8cfb8), seg=6, n=1), box((0.052, 0.062, 0.07), (0, 0.004, a), brass(), 0.008), tube([(-0.055, 0.0, a + 0.02), (-0.05, 0.0, a + 0.13), (0.05, 0.0, a + 0.13), (0.055, 0.0, a + 0.02)], [0.009] * 4, iron(), seg=8, n=3),
            tube([(0, 0.044, 0.10), (0, 0.044, a + 0.10)], [0.0075] * 2, paint(0x8a6a40), seg=8, n=1), tube([(0, 0.044, a + 0.09), (0, 0.044, a + 0.15)], [0.013, 0.001], m, seg=8, n=1), tube([(0.02, 0.0, -0.10), (0.065, 0.0, -0.10), (0.065, 0.05, -0.07)], [0.008] * 3, iron(), seg=8, n=1), lathe([(0.03, -0.01), (0.034, 0.0), (0.03, 0.01), (0.0, 0.011)], brass(), 20, (0.035, 0.0, -0.10), raw=True)]


def crossbow_in_hand(f, size=1.0):
    """A crossbow whose string snaps forward when moves.aimed lets go."""
    g = f.rig; p = g.bones["handR"][1]; o = crossbow(); slack = tube([(x, 0.034, 0.44 - 0.66 * 0.36 ** 2) for x in (-0.36, 0, 0.36)], [0.0052] * 3, paint(0xd8cfb8), seg=6, n=1)
    for n in ("nut", "slack"): g.bones[n] = ("handR", p, p + (0, 0, 0.1))
    o = held(g, "R", [*o, slack], 1.1, size, -90); loose = (2, 5, 6); f.on("handR", *[x for i, x in enumerate(o[:-1]) if i not in loose]); f.on("nut", *[o[i] for i in loose]); f.on("slack", o[-1])


def handgun():
    """A brass-bound barrel on a stock, built like the crossbow."""
    wood, m = paint(0x5a3a22, kind="leather", grain=0.8), iron(); return [tube([(0, -0.055, -0.36), (0, -0.030, -0.18), (0, -0.012, 0), (0, -0.008, 0.42)], [(0.024, 0.052), (0.022, 0.038), (0.024, 0.030), (0.020, 0.020)], wood, seg=14, side=(1, 0, 0)), tube([(0, 0.022, -0.08), (0, 0.022, 0.30), (0, 0.022, 0.66)], [0.031, 0.025, 0.023], m, seg=20), tube([(0, 0.022, 0.63), (0, 0.022, 0.70)], [0.032, 0.036], brass(), seg=20, n=2, round_ends=False), ball((0, 0.022, 0.70), (0.022, 0.022, 0.004), paint(0x050505))] + [tube([(0, 0.018, z), (0, 0.018, z + 0.03)], [0.035, 0.035], brass(), seg=18, n=1) for z in (0.02, 0.22, 0.42)] + [tube([(0.02, 0.05, -0.05), (0.03, 0.075, -0.02), (0.02, 0.07, 0.02)], [0.007] * 3, brass(), seg=8)]


def gunner_guard(): return dict(STAND, two=(0.20, 0, 0), spine=(6, 0, -10), handR=(-0.26, -0.24, 1.16), haftR=(0.35, -1, 0.05), handL=(0.16, -0.46, 1.16), haftL=(0.35, -1, 0.10), elbowR=(-1, 0.3, -0.5), elbowL=(0.6, 0.2, -1), head=(0, 0, 16))


def crossbows(v):
    """Steel crossbows with a crank. Slow to load, and nothing survives being worth the bolt."""
    w = "abcd".index(v); f = dwarf(0.36); g = f.rig; team = paint(TEAM); legs(f, paint((0x5a4a3a, 0x4a4640, 0x64523c, 0x4c4238)[w]), tall=17); padded(f, team, 0.36, 5 + w, 1.03); girdle(f, wide=1.06); f.on("pelvis", pouch((0.20, -0.10, 0.60), None, 1.2)); f.on("pelvis", bolts((-0.225, -0.05, 0.56)))
    sleeves(f, paint((0x8a7654, 0x6f6a5a, 0x7d6a4c, 0x6a5f4e)[w]), 1.16, glove=leather(0x4a3222)); shoulders(f, leather(0x5c3c24), 1.52, 1); h = dwarf_head(f, (1, 2, 0, 3)[w], 8.0, (2, 3, 1, 2)[w]); fur_cap(f, h, w)
    crossbow_in_hand(f, 1.15); guard = gunner_guard(); return steady(f, guard, dict(guard, hips=(0, 0, -4), spine=(8, 0, -4)), moves.aimed(guard, 0.35))


def bolts(at): p = V(at); return [box((0.075, 0.10, 0.17), at, leather(0x5a3c24), 0.015, (0, 8, 0))] + [arrow(p + V((x, y, 0.02)), (0.12, 0, 1), 0.17, 0xc8b890, False) for x in (-0.018, 0.018) for y in (-0.03, 0, 0.03)]


def handgunners(v):
    """Brass-bound barrels on forked rests. Loud, smoky and proud of both."""
    w = "abcd".index(v); f = dwarf(0.36); g = f.rig; team = paint(TEAM); legs(f, paint((0x4a4038, 0x564636, 0x443e3a, 0x5a4c3c)[w]), tall=17); coat(f, leather((0x6a4428, 0x5a3a26, 0x74502e, 0x50362a)[w]), 0.36, 1.03, 8 + w); girdle(f, wide=1.04); o, tie = flap(g, "front", (0, -0.200, 0.62), 0.13, 0.36, team, w, rag=0.0); f.by(tie, lay(o, f.skirt))
    f.skin(["spine", "chest"], *fit(f, sash([(0.17, 0.14, 1.36), (0.18, 0.0, 1.43), (0.12, -0.15, 1.35), (0.0, -0.18, 1.21), (-0.12, -0.15, 1.08), (-0.17, -0.02, 1.01)], 0.055, leather(0x3f2a1a), w), [tube([(x, y - 0.035, z + 0.035), (x, y - 0.035, z - 0.035)], [0.015, 0.017], brass(), seg=12) for x, y, z in ((0.10, -0.145, 1.33), (0.045, -0.175, 1.27), (-0.01, -0.180, 1.20), (-0.065, -0.172, 1.14))]))
    sleeves(f, team, 1.16, skin=FACES[(3, 0, 2, 1)[w]]["skin"], to=0.80, glove=leather(0x3f2a1c)); h = dwarf_head(f, (3, 0, 2, 1)[w], 7.5, (1, 2, 3, 2)[w]); f.on("head", h.add(wide_hat(leather((0x4a3020, 0x2f2a26)[w % 2]))), h.add(ostrich([(7.5, -7.0, 10.5), (9.5, -3.0, 16.0), (8.5, 4.0, 20.5), (6.0, 11.0, 20.0), (4.0, 15.5, 15.5)])))
    f.on("handR", held(g, "R", handgun(), 1.1, 1.18, -90)); guard = gunner_guard(); return steady(f, guard, dict(guard, hips=(0, 0, -4), spine=(8, 0, -4)), moves.aimed(guard, 1.0, True))


def ostrich(path):
    """A curled feather for a hat: a quill with soft barbs that droop to both sides."""
    P, m, n = np.array(path, float), paint(TEAM, rough=0.9), 90 if kit.fine else 36; T = np.linspace(0, 1, len(P)); at = PchipInterpolator(T, P); rnd = random.Random(3); out = [tube([V(p) for p in at(np.linspace(0, 1, 12))], [0.30] * 11 + [0.10], m, seg=8, n=1)]
    for i in range(n):
        t = 0.04 + 0.94 * i / (n - 1); p = at(t); d = at(min(1, t + 0.03)) - at(t - 0.03); d /= np.linalg.norm(d); long = 3.6 * math.sin(math.pi * (0.10 + 0.72 * t)) ** 0.7; r = 0.20 if kit.fine else 0.45
        for s in (-1, 1): u = np.cross(d, (1, 0, 0)); u = (u / np.linalg.norm(u) * s + d * 0.75 + np.array((rnd.uniform(-0.5, 0.5), 0, 0))) * long * rnd.uniform(0.85, 1.1); out.append(tube([V(p), V(p + u * 0.5), V(p + u * 0.9 - (0, 0, 0.35 * long)), V(p + u - (0, 0, 0.75 * long))], [r * 0.7, r, r * 0.9, r * 0.2], m, seg=5, n=3))
    return out


def wide_hat(mat):
    """Felt, one side pinned up, a brass pin."""
    if kit.fine: return [*headgear.felt_hat(mat, paint(TEAM), 15.6, pinned=1), ball((10.6, -2.0, 9.4), (0.35, 0.9, 0.9), brass())]
    n = 60; ring = lambda k, z: [V((9.0 * k * math.cos(q), 0.8 + 10.6 * k * math.sin(q), z + max(0, k - 1.08) * (6.5 * max(0, math.cos(q)) ** 2 - 1.8 * max(0, -math.cos(q)) + 0.8 * math.sin(2 * q)))) for q in np.linspace(0, 6.283, n, endpoint=False)]
    o = loft([ring(k, z) for k, z in ((1.72, 5.6), (1.45, 5.2), (1.15, 4.9), (1.02, 5.2), (0.99, 7.5), (0.93, 11.0), (0.75, 13.0), (0.35, 13.4), (0.01, 13.4))], mat); o["room"] = (8.2, 9.8, 0.8, 5.2, 99, 11.5)
    return [o, loft([ring(k, z) for k, z in ((1.03, 5.3), (1.04, 6.4), (1.03, 7.4))], paint(TEAM)), ball((10.4, -2.5, 9.0), 0.9, brass())]


def clansmen(v):
    """Miners with their own hammers and helmets, out for the day."""
    w = "abcd".index(v); f = dwarf(0.38); g = f.rig; shirt = paint((0x9a8a66, 0x7f7a66, 0xa8926a, 0x857558)[w]); skin = FACES[w]["skin"]; legs(f, paint((0x5a4a38, 0x4c463c, 0x62523e, 0x504438)[w]), tall=11); coat(f, shirt, 0.40, 1.02, 7 + w); girdle(f); o, tie = flap(g, "apron", (0, -0.200, 0.63), 0.17, 0.34, paint(TEAM), w, rag=0.0); f.by(tie, lay(o, f.skirt)); f.skin(TORSO, *fit(f, bib(paint(TEAM))))
    sleeves(f, shirt, 1.16, skin=skin, to=0.62); h = dwarf_head(f, w, 9.0, (1, 2, 0, 1)[w]); f.on("head", h.add(pit_helmet(old_iron()))); f.on("handR", held(g, "R", hammer() if w % 2 == 0 else pick(), 1.2, 1.15)); f.trail = blade_line(g, "R", 0.26, 0.56, 1.2, 1.15); f.on("pelvis", lamp((0.235, -0.02, 0.50)))
    f.on("chest", [place(o, (-x * 0.20, 0.262 + 0.03 * (x > 0), 0.98), (-4, 32 * x, 0), 1.18) for x, tool in ((1, pick(0.95)), (-1, shovel())) for o in R.flat(tool)], *fit(f, [tube([(x * 0.15, 0.20, 1.34), (x * 0.16, 0.02, 1.445), (x * 0.14, -0.15, 1.34), (x * 0.17, -0.10, 1.14), (x * 0.15, 0.20, 1.08)], [(0.006, 0.018)] * 5, leather(0x3f2a1a), seg=8, side=(1, 0, 0)) for x in (-1, 1)]))  # pick and shovel crossed on the back
    guard = dict(STAND, handR=(-0.50, -0.26, 1.12), haftR=(-0.55, 0.42, 0.9), handL=(0.34, -0.28, 1.04)); return steady(f, guard, dict(guard, hips=(0, 0, -6), handR=(-0.40, -0.16, 1.08)), moves.slash(guard, 1.0))


def shovel(length=0.98):
    """A miner's shovel: a short blade, worn bright at the edge."""
    z = length - 0.22; return [tube([(0, 0, -0.18), (0, 0, z - 0.05)], [0.018, 0.018], paint(0x7a5230, kind="leather", grain=0.8), seg=14), plate([(-0.030, z - 0.10), (0.030, z - 0.10), (0.085, z - 0.05), (0.095, z + 0.10), (0.045, z + 0.185), (0.0, z + 0.205), (-0.045, z + 0.185), (-0.095, z + 0.10), (-0.085, z - 0.05)], 0.012, iron(), 0.004)]


def pick(length=0.78): z = length - 0.22; return [tube([(0, 0, -0.18), (0, 0, z + 0.06)], [0.019, 0.018], paint(0x7a5230, kind="leather", grain=0.8), seg=14), tube([(-0.27, 0, z - 0.095), (-0.14, 0, z - 0.012), (0, 0, z + 0.012), (0.14, 0, z - 0.012), (0.29, 0, z - 0.11)], [(0.006, 0.005), (0.018, 0.018), (0.028, 0.030), (0.018, 0.018), (0.004, 0.004)], iron(), seg=12, n=5)]


def lamp(at):
    """A miner's lamp that is lit."""
    c = V(at); m = brass(); return [lathe([(0.0, -0.055), (0.040, -0.055), (0.042, -0.040), (0.036, -0.035)], m, 20, c, raw=True), lathe([(0.036, 0.030), (0.042, 0.035), (0.020, 0.060), (0.0, 0.066)], m, 20, c, raw=True), tube([c + V((0, 0, -0.035)), c + V((0, 0, 0.030))], [0.026, 0.026], paint(0xffb84a, glow=4.0), seg=16, n=1), tube([c + V((0.028 * math.cos(q), 0, 0.07 + 0.03 * math.sin(q))) for q in np.linspace(0, 3.14, 10)], [0.004] * 10, m, seg=6, n=1)] + [tube([c + V((0.034 * math.cos(q), 0.034 * math.sin(q), -0.04)), c + V((0.034 * math.cos(q), 0.034 * math.sin(q), 0.035))], [0.004] * 2, m, seg=6, n=1) for q in (0, 1.57, 3.14, 4.71)]


def sappers(v):
    """Leather caps, lamps and picks. If the ground hums, move."""
    w = "abcd".index(v); f = dwarf(0.36); g = f.rig; hide = leather((0x6a4a30, 0x5a4030, 0x74543a, 0x4e3a2c)[w]); k = (3, 1, 0, 2)[w]; skin = FACES[k]["skin"]; legs(f, leather(0x4a3a2c), tall=17); coat(f, hide, 0.36, 1.04, 9 + w); girdle(f, wide=1.04); f.skin(["pelvis", "spine"], tube([(0.240 * math.cos(q), 0.02 + 0.196 * math.sin(q), 0.690 + 0.01 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 40)], [(0.044, 0.014)] * 40, paint(TEAM), seg=10, n=1, side=(0, 0, 1)))
    scarf(f, paint(TEAM), (0.128, 0.114), 1.446, w, 1.05, 0); sleeves(f, hide, 1.16, glove=leather(0x3a281a)); h = dwarf_head(f, k, 6.5, (0, 1, 2, 1)[w], grime=0.5); f.on("head", h.add(leather_cap())); f.on("head", h.add([place(o, (0, -10.8, 7.2), size=52.0) for o in lamp((0, 0, 0))]))
    [f.by(tie, lay(o, f.skirt)) for o, tie in (flap(g, name, (0, y, 0.67), 0.125, 0.33, paint(TEAM), w, rag=0.03) for name, y in (("front", -0.212), ("rear", 0.250)))]
    f.on("handR", held(g, "R", pick(0.86), 1.2, 1.15)); f.trail = blade_line(g, "R", 0.44, 0.74, 1.2, 1.15); f.on("handL", held(g, "L", lamp((0, 0, -0.10)), 1.2)); f.on("chest", *fit(f, keg()))
    guard = dict(STAND, spine=(10, 0, -8), head=(-6, 0, 16), handR=(-0.50, -0.26, 1.14), haftR=(-0.55, 0.42, 0.9), handL=(0.34, -0.36, 1.18), haftL=(0, 0, 1)); return steady(f, guard, dict(guard, hips=(0, 0, -6)), moves.cleave(guard, 0.9))


def leather_cap():
    hide = leather(0x5c3e26)
    if kit.fine: return headgear.leather_cap(hide, leather(0x3f2a1a), 4)
    o = lathe([(0.1, 12.6), (4.4, 12.0), (7.8, 9.6), (9.2, 6.0), (9.3, 3.6)], hide, 64, (0, 0.8, 0), wobble=lambda q, k: 1.0 if math.sin(q) > 0 else 1.10); o["room"] = (8.0, 8.4, 0.8, 3.8, 99, 10.4)
    return [o, tube([(9.2 * math.cos(q), 0.8 + (10.6 if math.sin(q) < 0 else 9.6) * math.sin(q), 4.0) for q in np.linspace(0, 6.283, 50)], [(1.0, 0.5)] * 50, leather(0x3f2a1a), seg=8, n=1, side=(0, 0, 1))] + [tube([(0.3 * x, -10.8 + 0, 5), (x * 0.3, -6, 11.5), (x * 0.3, 2, 13.2), (x * 0.3, 10, 6)], [(0.28, 0.7)] * 4, leather(0x3f2a1a), seg=8, n=5, side=(1, 0, 0)) for x in (0,)]


def keg():
    """Black powder, on the back, away from the lamp."""
    c = V((0, 0.27, 1.20)); body_ = lathe([(0.0, -0.15), (0.085, -0.15), (0.105, -0.07), (0.110, 0.0), (0.105, 0.07), (0.085, 0.15), (0.0, 0.15)], paint(0x7a5632, kind="leather", grain=0.9), 28, c, raw=False); return [body_] + [tube([c + V((r * math.cos(q), r * math.sin(q), z)) for q in np.linspace(0, 6.283, 30)], [(0.014, 0.005)] * 30, iron(), seg=8, n=1, side=(0, 0, 1)) for z, r in ((-0.115, 0.098), (0.115, 0.098), (-0.04, 0.110), (0.04, 0.110))] + [tube([(x, 0.18, 1.37), (x * 1.1, 0.02, 1.44), (x, -0.14, 1.34), (x * 1.1, -0.10, 1.12), (x, 0.17, 1.06)], [(0.006, 0.020)] * 5, leather(0x3f2a1a), seg=8, side=(1, 0, 0)) for x in (-0.115, 0.115)]


def maul(length=1.05, metal=None, big=1.0):
    """A stone breaker, bound in iron. `big`: the size of its head."""
    m = metal or iron(); z = length - 0.34; b = big; return [tube([(0, 0, -0.32), (0, 0, z + 0.10)], [0.021, 0.020], paint(0x6a4528, kind="leather", grain=0.8), seg=14), tube([(0, 0, -0.35), (0, 0, -0.29)], [0.028, 0.028], brass(), seg=14), box((0.23 * b, 0.105 * b, 0.110 * b), (0, 0, z), m, 0.022), [box((0.026 * b, 0.113 * b, 0.118 * b), (x * b, 0, z), brass() if b > 1 else iron(), 0.006) for x in (-0.075, 0.075)], [box((0.016 * b, 0.090 * b, 0.094 * b), (x * 0.121 * b, 0, z), steel(), 0.012) for x in (-1, 1)], tube([(0, 0, z + 0.050 * b), (0, 0, z + 0.080 * b)], [0.026, 0.020], iron(), seg=14)]


def ram_riders(v):
    """Mountain rams with iron on the horns, ridden by people with low centres of gravity."""
    w = "abcd".index(v); f = dwarf(0.40, Mounted(DWARF, Steed(RAM))); f.size = 0.90; g = f.rig; ram(f, (0xb8aa8c, 0x8f8068, 0xcabfa6, 0x6f6250)[w], (0x3f3026, 0x2e241e, 0x54443a, 0x241c18)[w], w, steel()); tack(f, cloth=paint(TEAM))
    legs(f, leather(0x4c3a2a)); coat(f, mail(), 0.42, 1.05, 5 + w, fold=0.5); f.skin(TORSO, *fit(f, bib(paint(TEAM)))); girdle(f, wide=1.04); sleeves(f, mail(), 1.16, glove=leather(0x4a3222)); shoulders(f, steel(), 1.26, 1); h = dwarf_head(f, (0, 2, 1, 3)[w], 8.0, (2, 3, 1, 2)[w], hair_=False); f.on("head", h.add(mail_hood(h)), h.add(helm("spangen", steel(), brass(), nasal=w % 2 == 1, seed=w)), h.add(horned()))
    f.on("handR", held(g, "R", R.flat(maul(1.0, iron(), 0.86)), 1.2, 1.15)); f.trail = blade_line(g, "R", 0.60, 0.92, 1.2, 1.15); f.on("shield", place(round_shield(0.24, 1.0, boss=brass(), rim=iron(), sign=LINEN), V(g.bones["shield"][1]) + V((0, -0.13, 0))))
    f.moves, f.guard = ride(dict(handR=(-0.50, -0.14, 1.20), haftR=(-0.5, 0.42, 0.95), handL=(0.24, -0.36, 1.14), shield=(0.5, -1, 0.05), elbowL=(1, 0.4, -0.4), spine=(4, 0, 0), head=(0, 0, 6)), blow="cut", stride=0.34, tall=0.84, thick=0.24); f.moves["attack"] = clear_of(f.moves["attack"]); return f


def bombard(v):
    """A fat bronze barrel on two wheels, cast from the bells of a lost city."""
    w = "abcd".index(v); J = dict(pivot=(0, -0.02, 0.62), post=(0, -0.1, 0.5), load=(0, -0.60, 0.62)); f = dwarf(0.40, Crewed(DWARF, J, {"wheelL": (0.40, -0.02, 0.40), "wheelR": (-0.40, -0.02, 0.40)})); f.size = 0.90; g = f.rig; team = paint(TEAM); bronze = paint(0x9a6a34, metal=True); gold = brass()
    f.on("frame", [balk((x, -0.30, 0.52), (x * 0.55, 1.02, 0.10), 0.040, 0.075, oak(0)) for x in (-0.20, 0.20)], tube([(-0.44, -0.02, 0.40), (0.44, -0.02, 0.40)], [0.034] * 2, iron(), seg=14, n=1), [balk((-0.20 * k, y, z), (0.20 * k, y, z), 0.032, 0.040, oak(2)) for k, y, z in ((0.95, 0.10, 0.40), (0.72, 0.62, 0.24), (0.6, 0.95, 0.13))])
    f.on("beam", aim(lathe([(0.0, -0.44), (0.06, -0.43), (0.075, -0.40), (0.05, -0.37), (0.16, -0.33), (0.185, -0.28), (0.180, 0.0), (0.155, 0.06), (0.150, 0.42), (0.165, 0.46), (0.195, 0.52), (0.195, 0.56), (0.130, 0.565), (0.115, 0.50), (0.110, 0.2), (0.0, 0.18)], bronze, 48, raw=True), (0, -0.02, 0.62), (0, -1, 0.10)), [aim(tube([(r * math.cos(q), r * math.sin(q), z) for q in np.linspace(0, 6.283, 40)], [(0.018, 0.010)] * 40, gold, seg=8, n=1, side=(0, 0, 1)), (0, -0.02, 0.62), (0, -1, 0.10)) for z, r in ((-0.22, 0.186), (-0.02, 0.184), (0.10, 0.158), (0.36, 0.156))], tube([(-0.24, -0.02, 0.60), (0.24, -0.02, 0.60)], [0.036] * 2, bronze, seg=14, n=1))
    band = tube([(0.196 * math.cos(q), 0.196 * math.sin(q), -0.12) for q in np.linspace(0, 6.283, 40)], [(0.055, 0.006)] * 40, team, seg=8, n=1, side=(0, 0, 1)); f.on("beam", aim(band, (0, -0.02, 0.62), (0, -1, 0.10)))
    for n, c in g.wheels.items(): f.on(n, wheel(0.40, 0.070, 10, c))
    legs(f, leather(0x4a3a2c), tall=16); shirt = paint((0x9a8a66, 0x7f7a66, 0xa8926a, 0x857558)[w]); coat(f, shirt, 0.42, 1.02, 7 + w); girdle(f); o, tie = flap(g, "apron", (0, -0.200, 0.63), 0.17, 0.38, team, w, rag=0.0); f.by(tie, lay(o, f.skirt)); f.skin(TORSO, *fit(f, bib(team))); f.skin(["pelvis", "spine"], tube([(0.240 * math.cos(q), 0.02 + 0.196 * math.sin(q), 0.690) for q in np.linspace(0, 6.283, 40)], [(0.044, 0.014)] * 40, team, seg=10, n=1, side=(0, 0, 1)))
    k = (1, 0, 3, 2)[w]; sleeves(f, shirt, 1.16, skin=FACES[k]["skin"], to=0.62); h = dwarf_head(f, k, 7.5, (2, 1, 3, 2)[w], grime=0.4); f.on("head", h.add(leather_cap()) if w % 2 == 0 else h.add(cap(team))); f.on("handR", held(g, "R", [tube([(0, 0, -0.25), (0, 0, 0.62)], [0.014, 0.012], oak(1), seg=10), coil((0, 0, 0.50), (0, 0, 0.60), 0.016, 4, 0.006), ball((0, 0, 0.625), 0.011, paint(0xe8501a, glow=2.4))], 1.2, 1.1))
    x = 0.80 if w % 2 == 0 else -0.80; guard = dict(STAND, handR=(-0.36, -0.30, 1.14), haftR=(-0.2, -0.5, 1), handL=(0.30, -0.18, 1.02), spine=(4, 0, 0)); serve(f, guard, (x, 0.40, -30 if x > 0 else 30), (0, 1.35, 0), 0.0, 6.0, 0.34, bolt=True); return f


NEAR = dict(handL=(0.20, -0.36, 0.94), elbowL=(0.7, 0.6, -0.5))  # a free hand that keeps off the neighbour


def card_(a, b, c, look=(0.02, 0, 0.955), lens=182): return {**card(a, b, c, look, lens, CARD), "from": (0.0, -7.0, 1.10)}
axe_guard.card = card_(dict(handR=(-0.47, -0.34, 1.26), haftR=(-0.25, -0.05, 1), handL=(0.28, -0.36, 0.92), shield=(0, -1, 0.05)), NEAR, NEAR)
gatewardens.card = card_(dict(handR=(-0.42, -0.24, 1.22), haftR=(-0.08, 0.0, 1), handL=(0.30, -0.38, 0.86)), dict(haftR=(-0.08, 0.05, 1), handL=(0.2, -0.40, 0.92)), dict(haftR=(-0.05, 0.05, 1), handL=(0.2, -0.40, 0.92)))
crossbows.card = card_(dict(handR=(-0.40, -0.32, 0.98), haftR=(-0.30, 0.06, 1), two=(0, 0, 0), handL=(0.26, -0.36, 0.92), elbowL=(0.7, 0.6, -0.5)), dict(haftR=(0.3, -0.6, 0.6)), dict(haftR=(0.3, -0.6, 0.6)))
handgunners.card = card_(dict(handR=(-0.28, -0.30, 1.08), haftR=(0.40, -0.25, 0.95), handL=(0.06, -0.40, 1.24)), dict(haftR=(0.2, -0.4, 1)), dict(haftR=(0.2, -0.4, 1)))
clansmen.card = card_(dict(handR=(-0.36, -0.36, 1.28), haftR=(-0.2, 0, 1), handL=(0.24, -0.36, 0.92), elbowL=(0.7, 0.6, -0.5)), NEAR, NEAR); sappers.card = card_(dict(handR=(-0.36, -0.34, 1.26), haftR=(-0.25, 0.05, 1), handL=(0.30, -0.38, 1.22)), {**NEAR, "handL": (0.22, -0.38, 1.16)}, {**NEAR, "handL": (0.22, -0.38, 1.16)})
ram_riders.card = {**card_({}, {}, {}), "lens": 128, "look": (0.0, 0, 1.36), "who": [("a", dict(handR=(-0.50, -0.30, 1.24), haftR=(-0.5, 0.05, 1), head=(0, 0, -10), crane=(-4, 0, 12)), 18, (0.04, -0.55, 0)), ("b", dict(crane=(0, 0, -8), handR=(-0.36, -0.24, 1.04), haftR=(-0.15, 0.10, 1), elbowR=(-0.6, 0.8, -0.5)), -10, (-0.66, 0.80, 0)), ("c", dict(handR=(-0.36, -0.24, 1.04), haftR=(-0.15, 0.10, 1), elbowR=(-0.6, 0.8, -0.5)), 32, (0.70, 0.80, 0))]}
bombard.card = {**card_({}, {}, {}), "lens": 130, "look": (0.02, 0, 0.92), "who": [("a", dict(crew=(0.60, -0.60, -14), haftR=(0.05, 0.05, 1)), 14, (-0.36, 0.20, 0)), ("b", dict(crew=(-0.66, -0.10, 14)), 0, (0.26, 0.55, 0))]}
UNITS = (axe_guard, gatewardens, crossbows, handgunners, clansmen, sappers, ram_riders, bombard)
