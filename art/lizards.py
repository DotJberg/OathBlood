"""Lizards: scales, gold leaf, feathers, polished stone. Bodies from beasts.py, and what they wear."""
from beastfolk import *
from mounts import clear_of, quad_body, LEGS, steed, WOLF as WOLF_J
from rig import Strider
from saurians import *
import beasts

GECKO = {**LIZ, "eye": (4.9, -4.0, 2.9, 1.72), "gaze": (0.9, -1, 0.15), "brow": 0.8, "lid": 0.12, "snout": ((-4.0, 0.7, 4.4), (-8.4, -0.4, 3.8), (-12.2, -1.5, 3.2), (-14.2, -2.0, 2.6)), "broad": 1.22, "ridge": 0.35, "teeth": 0.0, "plates": 0.3, "neck": (5.0, 6.0, 5.6)}
# back, belly, bars, and the pale of the jaw
SCALES = ((0x4c7034, 0xd0c48c, 0x22361a), (0x3f6474, 0xc8ccb4, 0x1a2c3a), (0x8c6c3a, 0xdcc898, 0x46301a), (0x6c743a, 0xd4c88c, 0x323a1a))
JADE, SUN = 0x2f9a78, 0xe0a82c; PLUME = (0x1f8a70, 0x2fa8a0, 0xe0b030); CARD = 0x1f9a8a
TAIL = [(0, 0.16, 0.92, 9.5), (0.02, 0.36, 0.70, 8.0), (0.06, 0.58, 0.46, 6.2), (0.12, 0.80, 0.30, 4.2), (0.20, 1.02, 0.26, 1.2)]


def gold(): return old_gold()
def jade(hex=0x2f8f78): return chitin(hex, 0.34, pits=0.5)


def ridge(f, hex, size=0.040, n=16, tail=True, bones=None):
    """Horny plates down the back and along the tail."""
    P, _, _ = skin_points(f.pelt); T = f.rig; horn = paint(hex, kind="bone", rough=0.4); back = [P[np.argmax(P[:, 1] - 9 * np.abs(P[:, 2] - z) - 6 * np.abs(P[:, 0]))] for z in np.linspace(1.46, 1.02, n // 2)]; names = [b for b in T.bones if b.startswith("tail")]
    f.skin(bones or ["neck", "chest", "spine", "pelvis"], [spike(V(p) - V((0, 0.012, 0)), (0, 1, 0.45), size * (0.8 + 0.5 * math.sin(3.1 * i / (n // 2))), size * 0.42, horn) for i, p in enumerate(back)])
    for b in names if tail else (): _, a, c = T.bones[b]; f.on(b, [spike(V(a).lerp(V(c), t) + V((0, 0, 0.055 * (1 - 0.18 * int(b[-1])))), (0, 0.5, 1), size * (1.1 - 0.2 * int(b[-1])), size * 0.40, horn) for t in (0.15, 0.5, 0.85)])


def lizard(w, spec=LIZ, girth=1.0, size=0.0172, crest=None, tail=TAIL, **k):
    """A bare lizard with its head on, a tail and a ridge. The caller dresses it."""
    hues = SCALES[w]; beasts.animal_body = barrel  # folk() sculpts whatever stands there; `bumps` keeps its kept shape apart from the beastfolk's
    try: f = folk(w, None, girth=girth, feet="claw", tail=tail, tint=liz_hide(*hues, w), bumps=0.361, palm=hues[0], horn=0x2a241a, **k)
    finally: beasts.animal_body = animal_body
    f.pelt.data.materials[0] = SKIN()
    h = liz_head(f, kind(spec, w), hues, joint(f, "head") + V((0, -0.055, 0.095)), size); f.on("head", h.parts); ridge(f, crest or hues[2]); return f


def wearing(f, *things):
    """Puts things in centimetres of the head on it."""
    h = f.head_; n = len(h.parts); h.add(list(things)); f.on("head", h.parts[n:])


def plumes(f, h, spots, length=9.0, hexes=PLUME, wide=1.1, team=True, seed=0):
    """Feathers on a head, in its centimetres: (x, y, way). Every second one wears the side's colour."""
    rows = [(crown(h, x, y), d, (0, -1, 0.3) if abs(d[1]) < 0.8 else (0, 0, 1), length * (1 - 0.13 * (i % 3)), wide, None if team and i % 2 == 0 else hexes[i % len(hexes)], 0.22 + 0.05 * (i % 2)) for i, (x, y, d) in enumerate(spots)]; wearing(f, quills(rows, seed=seed))


def settled(f, guard, *a, thick=0.17, way=0, **k):
    """As in beasts.py, but a long snout turns to the side when its owner lies down. `way` it falls: see moves.die."""
    beasts.settled(f, guard, *a, thick=thick, **k); f.moves["die"] = moves.die(guard, thick=thick, head=(-22, 0, 80), way=way); return f


def mixed(move, when, **to):
    """The same move, but around `when` (begins, there, still there, over) these controls are drawn to other places."""
    def go(t): c = {**R.STAND, **move(t)}; k = float(np.interp(t, when, (0, 1, 1, 0))); return {**c, **{n: tuple(a + (b - a) * k for a, b in zip(c[n], v)) for n, v in to.items()}}
    return go


def harder(f, k=1.9):
    """A great beast feels a blow in its whole body: the move `hit` of a horse, only stronger."""
    hit = f.moves["hit"]; f.moves["hit"] = lambda t: {n: tuple(f.guard[n][i] + (a - f.guard[n][i]) * k for i, a in enumerate(v)) if n in f.guard and n != "load" else v for n, v in hit(t).items()}; return f


def limp(f, stiff=42, damp=6.0, weight=0.9):
    """Everything that hangs from the belt as thin wet cloth: it lags behind a step, and on a fallen body it sinks instead of standing."""
    f.rig.springs = [(n, stiff, damp, weight) if n in f.rig.skirt else (n, *more) for n, *more in f.rig.springs]


def loin(f, w, wide=0.13, low=(0.44, 0.48), z=0.94, a=0.200, b=0.166):
    """A cloth in the side's colour under a belt of gold and green stone."""
    for name, y, l in (("flapF", -0.150, low[0]), ("flapB", 0.215, low[1])):
        o, tie = flap(f.rig, name, (0, y, z + 0.005), wide * (0.8 if name == "flapB" else 1), l, paint(TEAM), len(name) + w, rag=0.0); f.by(tie, o)
    limp(f)
    f.skin(["pelvis", "spine"], *belt(z, a, b, leather(0x4a3420), 0.04, 0.050, False)); f.skin(["pelvis", "spine"], [ball((a * 1.06 * math.sin(q), 0.04 - b * 1.06 * math.cos(q), z), (0.020, 0.012, 0.024), gold() if i % 2 else jade()) for i, q in enumerate(np.linspace(-1.5, 1.5, 11))])


def neckpiece(f, broad=1.0, centre=(0, -0.025, 1.36), **k):
    """A broad collar of beads: gold, green stone and the side's colour."""
    g = gold(); collar(f, [(g, 0.5, 0), (jade(), 0.9, 44), (g, 0.35, 90), (paint(TEAM), 1.2, 36), (g, 0.35, 90), (chitin(SUN, 0.36), 0.9, 40)], centre, 58, 58 - 62 * broad, 58 - 30 * broad, **k)


def bands(f, mat=None, limbs=("foreL", "foreR")):
    for b in limbs: f.on(b, cuff(f, b, (0.46, 0.86) if b.startswith("fore") else (0.40, 0.60), mat))


def shell_shield(r=0.30, tall=1.12, hexes=(0x6a5a34, 0x4f4a2c), rim=None):
    """The back of a turtle: thirteen horn plates with grooves between them. Middle at 0, facing -Y."""
    n, m = 60, 22; seeds = [(0, 0)] + [(0.46 * math.cos(q), 0.46 * math.sin(q)) for q in np.linspace(0.52, 6.8, 7)[:-1]] + [(0.90 * math.cos(q), 0.90 * math.sin(q)) for q in np.linspace(0, 6.283, 13)[:-1]]; S = np.array(seeds); P, C, F = [], [], []; a, b = linear(hexes[0]), linear(hexes[1])
    for i in range(m + 1):
        for j in range(n): k = i / m; q = 6.283 * j / n; u, v = k * math.cos(q), k * math.sin(q); d = np.sort(np.hypot(S[:, 0] - u, S[:, 1] - v)); g = min(1.0, (d[1] - d[0]) / 0.09); own = int(np.argmin(np.hypot(S[:, 0] - u, S[:, 1] - v))); P.append((u * r, -0.125 * (1 - k * k) - 0.014 * g + 0.006 * math.sin(d[0] * 60) * g, v * r * tall)); C.append((a + (b - a) * (0.4 + 0.6 * math.sin(own * 2.4) ** 2)) * (0.35 + 0.65 * g) * (1.25 - 0.8 * d[0]))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]; o = solid(np.array(P), F, chitin(None, 0.44), tint=np.clip(np.array(C) * 0.8, 0, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.018
    ring = [V((math.cos(q) * r, 0.0, math.sin(q) * r * tall)) for q in np.linspace(0, 6.283, n + 1)]; return [o, tube(ring, [(0.017, 0.022)] * (n + 1), rim or paint(TEAM), seg=10, n=1), [ball(p + V((0, -0.022, 0)), 0.012, gold()) for p in ring[:-1:5]]]


def stone_club(length=0.78, wide=0.050, tone=0x7a5230):
    """Flat hardwood with blades of black glass let into both edges."""
    wood = paint(tone, kind="leather", grain=0.8); glass = paint(0x14181c, kind="wet"); L = length; out = [plate([(-wide * 0.55, 0.05), (-wide, 0.16), (-wide * 1.1, L), (-wide * 0.6, L + 0.03), (wide * 0.6, L + 0.03), (wide * 1.1, L), (wide, 0.16), (wide * 0.55, 0.05)], 0.026, wood, 0.008), tube([(0, 0, 0.08), (0, 0, -0.13)], [0.020, 0.018], leather(0x4a2f1c), seg=12), ball((0, 0, -0.14), 0.026, jade())]
    for s in (-1, 1): out += [plate([(s * wide * 0.98, z), (s * (wide + 0.040), z + 0.012), (s * (wide + 0.046), z + 0.050), (s * (wide + 0.034), z + 0.082), (s * wide * 0.98, z + 0.088)][::s], 0.011, glass, 0.003) for z in np.arange(0.18, L - 0.06, 0.098)]
    return out + [tube([(-wide * 0.8, -0.016, z), (wide * 0.8, -0.016, z)], [(0.004, 0.010)] * 2, gold(), seg=8, n=1) for z in (0.14, L - 0.02)]


def fang_spear(length=2.1):
    b = length * 0.58; ivory = paint(0xe8dcc0, kind="bone", rough=0.3); return [tube([(0, 0, -length * 0.42), (0, 0, b)], [0.0170, 0.0150], paint(0x7a5a34, kind="leather", grain=0.8), seg=12), tube([(0, 0, b - 0.04), (0.012, 0, b + 0.10), (0.006, 0, b + 0.24), (-0.040, 0, b + 0.38)], [(0.030, 0.026), (0.036, 0.028), (0.026, 0.020), (0.002, 0.002)], ivory, seg=16), tube([(0, 0, b - 0.10), (0, 0, b + 0.015)], [0.024, 0.030], leather(0x8a3a24), seg=12), tube([(0, 0, b - 0.015), (0, 0, b + 0.01)], [0.033, 0.033], gold(), seg=16)] + [tube([(0.0, 0.02 * i, b - 0.08), (0.02 * i, 0.03, b - 0.20), (0.03 * i, 0.03, b - 0.30)], [(0.010, 0.003), (0.020, 0.003), (0.003, 0.002)], paint(TEAM), seg=8, side=(1, 0, 0)) for i in (-1, 0, 1)]


WARM = dict(PROWL, spine=(8, 0, -8), head=(-16, 0, 12), hips=(6, 0, -10), handL=(0.34, -0.34, 1.14), haftL=(0.2, -0.5, 1))


def scale_guard(v):
    """Broad jaws and turtle-shell shields, cold and patient until noon."""
    w = "abcd".index(v); f = lizard(w, CROC_, 1.16, 0.0168, leg=1.06, arm=1.08); g = f.rig; loin(f, w, 0.16, a=0.232, b=0.198); neckpiece(f); shoulders(f, shell(0x6a5a34, 0.44), 1.22, 3, gold()); bands(f); f.on("handR", held(g, "R", R.flat(stone_club()), 1.3, 1.12)); f.trail = blade_line(g, "R", 0.25, 0.84, 1.3, 1.12)
    f.on("shield", place(R.flat(shell_shield(0.32)), joint(f, "shield") + V((0, -0.14, 0.0)))); guard = dict(WARM, handR=(-0.52, -0.20, 1.14), haftR=(-0.55, 0.42, 0.9), handL=(0.22, -0.40, 1.10), shield=(0.12, -1, 0.05)); return settled(f, guard, trot(guard, handL=(0.24, -0.34, 1.08)), mixed(moves.slash(guard, 1.05), (0.30, 0.46, 0.68, 0.86), handL=(0.50, -0.10, 1.10), shield=(0.75, -0.7, 0.05)), 1.6, 0.24, 0.11, 1.5, thick=0.20, heavy=0.85)


def fang_spears(v):
    """Tipped with the teeth of an ancestor, with the family's permission."""
    w = "abcd".index(v); f = lizard((1, 0, 3, 2)[w], MONITOR); g = f.rig; loin(f, w); neckpiece(f, 0.8); bands(f); h = f.head_; plumes(f, h, [(x * 1.2, 3.0 + abs(x) * 0.5, (x * 0.20, 0.85, 0.7)) for x in range(-3, 4)], 12); f.on("handR", held(g, "R", R.flat(fang_spear()), 1.3, 1.12)); f.trail = blade_line(g, "R", 1.10, 1.55, 1.3, 1.12); f.thrusts = 0.09
    f.on("shield", place(R.flat(shell_shield(0.21, 1.0)), joint(f, "shield") + V((0, -0.12, 0.0)))); guard = dict(WARM, handR=(-0.50, -0.18, 1.18), haftR=(-0.10, 0.10, 1), handL=(0.26, -0.38, 1.12), shield=(0.15, -1, 0.05)); return settled(f, guard, trot(guard, haftR=(-0.10, 0.12, 1)), moves.thrust(guard, 1.08), 1.4, 0.28, 0.14, way=1)


def javelin(length=1.55): b = length * 0.5; return [tube([(0, 0, -length * 0.5), (0, 0, b)], [0.0125, 0.0135], paint(0xb08a4a, kind="leather", grain=0.7), seg=10), tube([(0, 0, b - 0.02), (0, 0, b + 0.07), (0, 0, b + 0.22)], [(0.012, 0.010), (0.032, 0.010), (0.001, 0.001)], gold(), seg=12, side=(1, 0, 0)), tube([(0, 0, b - 0.10), (0, 0, b - 0.01)], [0.018, 0.018], paint(TEAM), seg=10)] + [mesh([V((0, 0, -length * 0.5)), V((c * 0.035, s * 0.035, -length * 0.5 + 0.02)), V((c * 0.030, s * 0.030, -length * 0.5 + 0.16)), V((0, 0, -length * 0.5 + 0.20))], [(0, 1, 2, 3)], paint(0xe0b030), smooth=False) for c, s in ((1, 0), (-0.5, 0.87), (-0.5, -0.87))]


def sun_javelins(v):
    """They stand quite still with a throwing arm raised, all day if need be."""
    w = "abcd".index(v); f = lizard((2, 1, 0, 3)[w], IGUANA, crest=0xa8582a); g = f.rig; loin(f, w); neckpiece(f, 0.8); bands(f, limbs=("foreL", "foreR", "armL", "armR")); h = f.head_; plumes(f, h, [(0.0 if i % 2 else 0.5, -2.5 + 1.5 * i, (0.06 * (-1) ** i, 0.45 + 0.08 * i, 1.0 - 0.06 * i)) for i in range(6)], 9.5); disc = aim([lathe([(0.0, 0.020), (0.050, 0.016), (0.072, 0.004), (0.0, -0.004)], gold(), 36, raw=True)] + [spike((math.cos(q) * 0.066, math.sin(q) * 0.066, 0.006), (math.cos(q), math.sin(q), 0), 0.034, 0.012, gold()) for q in np.linspace(0, 6.283, 13)[:-1]], (0, -0.205, 1.24), (0, -1, 0.15)); f.skin(["chest"], disc)
    loose_spear(f, [place(o, (0, 0, 0.26)) for o in R.flat(javelin())], 1.3, 1.12); f.on("chest", [place(o, (0.08 + 0.05 * i, 0.27, 1.16), (0, 18 + 6 * i, 0)) for i in range(3) for o in javelin(1.3)], tube([(-0.08, 0.27, 0.70), (0.05, 0.275, 0.98), (0.12, 0.27, 1.14)], [0.046, 0.064, 0.070], leather(0x6a4424), seg=18, round_ends=False), tube([(0.10, 0.272, 1.10), (0.12, 0.27, 1.145)], [0.076, 0.077], paint(TEAM), seg=18, n=1, round_ends=False)); bandolier(f, leather(0x4a3020), 0.030, 0.90, w); guard = dict(WARM, hips=(0, 0, -34), spine=(-2, 0, -14), head=(-14, 0, 42), handR=(-0.62, -0.02, 1.52), haftR=(-0.16, 0.10, 1), elbowR=(-1, 0.4, 0), handL=(0.48, -0.40, 1.30), haftL=(0, 0, 1)); going = trot(guard, hips=(6, 0, -4), spine=(8, 0, 0), head=(-16, 0, 4), haftR=(-0.05, -0.8, 0.5)); return settled(f, guard, going, moves.amend(moves.hurl(guard, 1.05), {1: dict(handR=(-0.66, 0.14, 1.58), haftR=(0.10, -0.80, 0.55), root=(0, 0.08, -0.06)), 2: dict(handR=(-0.66, 0.24, 1.62), haftR=(0.16, -1, 0.10), root=(0, 0.16, -0.12), spine=(-18, -4, -34), footL=(0.06, -0.26, 0.12), stepL=(-16, 0, 8)), 3: dict(handR=(-0.56, -0.10, 1.86), haftR=(0.12, -1, -0.10), root=(0, -0.12, -0.05), spine=(-4, 0, -14), footL=(0.05, -0.46, 0)), 4: dict(handR=(-0.24, -0.72, 1.52), handL=(0.50, 0.16, 1.10), head=(-22, 0, -10), root=(0, -0.26, -0.12)), 5: dict(handR=(0.06, -0.62, 0.98), handL=(0.52, 0.24, 1.14), head=(-24, 0, -14), root=(0, -0.28, -0.16), spine=(30, 4, 28))}), 1.0, 0.32, 0.16, way=2)


# ---------------------------------------------------------------- raptors


STRIDES = ["trunk", "crest0", "crest1"] + [b + s for s in "LR" for b in ("qt", "qg", "qk", "qb")] + ["dock0", "dock1", "dock2"]


def beast_tint(back, belly, bars, seed=0, top=1.10, low=0.52, J=None):
    """`J`: the joints of the neck, whose underside is pale too."""
    a, b, c = linear(back), linear(belly), linear(bars)
    def tint(P):
        k = np.clip((P[:, 2] - low) / (top - low) + 0.25 * (P[:, 1] > 0.6), 0, 1)[:, None]; C = b + (a - b) * k; s = np.clip(np.sin(P[:, 1] * 24 + 2.5 * np.abs(P[:, 0]) * 6 + 1.2 * np.sin(P[:, 2] * 9 + seed)) * 2.2 - 0.9, 0, 1)[:, None] * np.clip(k * 1.4 - 0.25, 0, 1); C = C + (c - C) * s * 0.85
        if J: L = np.array([J["trunk"], J["neck"], J["neck2"], J["poll"]], float); L = np.array([L[i] + (L[i + 1] - L[i]) * t for i in range(3) for t in np.linspace(0, 1, 9)]); i = np.argmin(np.linalg.norm(P[:, None, 1:] - L[None, :, 1:], axis=2), 1); T = np.gradient(L, axis=0)[i]; T /= np.linalg.norm(T, axis=1, keepdims=True); off = (P[:, 1] - L[i, 1]) * -np.abs(T[:, 2]) + (P[:, 2] - L[i, 2]) * -np.abs(T[:, 1]); u = np.clip((off - 0.015 + 0.02 * mottle(P, 0.1, 2)) * 22, 0, 1) * np.clip((J["trunk"][1] - 0.20 - P[:, 1]) * 8, 0, 1); C = C + (b - C) * (0.92 * u)[:, None]
        return C * (1 + 0.13 * np.sin(P @ (31, 17, 23)) * np.sin(P @ (-19, 29, 13)))[:, None]
    return tint


def small_lizard(f, w, k, spec=MONITOR, tail=True):
    """A slim lizard for a saddle or a war machine, on any person's rig. `k`: which of SCALES."""
    slim(f, w, SCALES[k], tail); h = liz_head(f, kind(spec, w + 1), SCALES[k], joint(f, "head") + V((0, -0.045, 0.105)), 0.0156); f.on("head", h.parts); plumes(f, h, [(x * 1.2, 3.0, (x * 0.22, 0.85, 0.7)) for x in range(-2, 3)], 11)
    f.skin(["pelvis", "thighL", "thighR"], garment([(1.00, 0.140, 0.122, 0.022, 0.2), (0.93, 0.158, 0.140, 0.022, 0.5), (0.82, 0.182, 0.165, 0.020, 1.0)], paint(TEAM), seed=w)); f.skin(["pelvis", "spine"], *belt(1.0, 0.146, 0.128, leather(0x4a3020))); bands(f); neckpiece(f, 0.85, (0, 0.01, 1.32)); return h


# ---------------------------------------------------------------- the beast that spits


def sun_disc(r=0.090, face=False):
    out = [lathe([(0.0, 0.026), (r * 0.62, 0.022), (r * 0.70, 0.030), (r, 0.006), (0.0, -0.004)], gold(), 44, raw=True)] + [spike((math.cos(q) * r * 0.95, math.sin(q) * r * 0.95, 0.008), (math.cos(q), math.sin(q), 0), r * (0.50 if i % 2 else 0.32), 0.013, gold()) for i, q in enumerate(np.linspace(0, 6.283, 17)[:-1])]; return out + ([ball((x * r * 0.24, r * 0.12, 0.024), 0.010, jade()) for x in (-1, 1)] + [tube([(-r * 0.28, -r * 0.20, 0.026), (0, -r * 0.30, 0.028), (r * 0.28, -r * 0.20, 0.026)], [0.006] * 3, jade(), seg=8)] if face else [])


def sun_priests(v):
    """Gold discs that catch the light, bend it and burn a field with it."""
    w = "abcd".index(v); f = lizard((3, 1, 2, 0)[w], spec=IGUANA, girth=0.94); g = f.rig; loin(f, w, 0.17, (0.26, 0.40)); neckpiece(f); f.skin(["chest"], aim(sun_disc(0.095), (0, -0.215, 1.215), (0, -1, 0.12))); bands(f, limbs=("foreL", "foreR", "armL", "armR")); names = []
    for i, x in enumerate((-0.17, 0.0, 0.17)): g.hang(f"mantle{i}", "chest", (x, 0.19, 1.42), (x * 1.8, 0.36, 0.66), 30, 4.5, 0.3); names.append((f"mantle{i}", x))
    fs = [((0.235 * math.sin(q) * (1 + 0.10 * r), 0.05 + 0.17 * -math.cos(q) * (1 + 0.12 * r), 1.47 - 0.11 * r), (0.55 * math.sin(q), 0.35 - 0.07 * r, -1), (math.sin(q), -math.cos(q), 0.4), 0.25 + 0.035 * r, 0.023, (None, PLUME[0], SUN, PLUME[1])[r % 4], 0.06) for r in range(6, -1, -1) for i, q in enumerate(np.linspace(1.22, 5.06, 25) + 0.08 * (r % 2))]
    def tie(P): t = np.clip((1.40 - P[:, 2]) / 0.25, 0, 1); n = np.stack([np.exp(-((P[:, 0] / 1.3 - x) / 0.09) ** 2) for _, x in names], 1) + 1e-6; n /= n.sum(1, keepdims=True); return {"chest": 1 - t, **{nm: t * n[:, i] for i, (nm, _) in enumerate(names)}}
    f.by(tie, quills(fs, 0xe0c878, seed=w)); h = f.head_; band, spot = circlet(h, gold()); p, d = spot(0, 0.9); wearing(f, band, aim(sun_disc(2.0, False), tuple(p + (0, -1.0, 0.6)), (0, -1, 0.5))); rows = []
    for k, (n, l) in enumerate(((13, 17), (12, 11))):
        for i, q in enumerate(np.linspace(-1.35, 1.35, n)): p, d = spot(q, 0.0); rows.append((tuple(p + (0, 0.7 - 0.8 * k, 0)), (d[0], 0.55 - 0.15 * k, d[2] + 0.1), (0, -1, 0.3), l * (1 - 0.12 * abs(q)), 1.5 - 0.3 * k, (None, PLUME[0])[i % 2] if k == 0 else (SUN, None)[i % 2], 0.20))
    wearing(f, quills(rows, seed=w))
    top = lambda z: aim(sun_disc(0.085, False), (0, 0, z + 0.09), (1, 0, 0)) + [tube([(0, 0, z - 0.01), (0, 0, z + 0.03)], [0.024, 0.030], jade(), seg=12)]; f.on("handL", held(g, "L", R.flat(staff(1.7, paint(0x7a5230, kind="leather", grain=0.8), top)), 1.3, 1.12)); spark(f, 0xffc840, 1.25, grip=1.3)
    guard = dict(WARM, handR=(-0.36, -0.40, 1.22), haftR=(-0.6, -0.2, 0.7), handL=(0.46, -0.30, 1.14), haftL=(0.05, 0.03, 1), draw=(0, 0, 0)); return settled(f, guard, trot(guard, handL=(0.46, -0.26, 1.12)), mixed(moves.cast(guard), (0.38, 0.5, 0.64, 0.80), handR=(-0.14, -0.68, 1.74), elbowR=(-1, 0.3, -0.4), handL=(0.50, -0.24, 1.46), spine=(6, 0, 16), head=(-16, 0, -8)), 1.2, 0.22, 0.10, way=2)


def swamp_runners(v):
    """They run on the water. If they stop they sink."""
    w = "abcd".index(v); J = dict(R.BEAST, hip=(0.11, 0.05, 0.92), knee=(0.18, -0.16, 0.61), hock=(0.19, 0.20, 0.31)); f = lizard((1, 3, 0, 2)[w], {**LIZ, "broad": 0.95, "stripe": 1.0}, 0.76, 0.0160, crest=0x2fb8a0, J=J, leg=0.82, arm=0.68, hand_size=1.0, build_=(1.0, 1.05, 0), tail=[(x, y, z, r * 0.8) for x, y, z, r in TAIL]); f.size = 0.90; g = f.rig; loin(f, w, 0.11, (0.52, 0.56), a=0.158, b=0.134); bandolier(f, paint(TEAM), 0.045, 0.82, w); [f.on(f"fore{s}", wraps(g, f"fore{s}", (0.052, 0.040), (0.4, 0.9), leather(0x8a6a3a), 5, 0.014)) for s in "LR"]
    h = f.head_; roots = [crown(h, 0, y, -0.4) for y in np.linspace(-4.5, 8, 7)]; wearing(f, *fin(roots, [(0, p[1] + 2.2 + 0.4 * i, p[2] + (3.2, 5.2, 6.4, 6.8, 6.2, 4.8, 2.6)[i]) for i, p in enumerate(roots)], None, 0.16, paint(TEAM), SCALES[f.w][0]))
    glass = lambda: [plate([(-0.015, 0.05), (-0.026, 0.10), (-0.021, 0.14), (-0.029, 0.19), (-0.022, 0.24), (-0.025, 0.30), (-0.013, 0.38), (0.004, 0.47), (0.016, 0.37), (0.023, 0.28), (0.019, 0.22), (0.027, 0.17), (0.020, 0.12), (0.015, 0.05)], 0.022, paint(0x1c2428, kind="wet"), 0.010), tube([(0, 0, 0.07), (0, 0, -0.08)], [0.018, 0.016], leather(0x5a3a26), seg=12), ball((0, 0, -0.09), 0.022, jade())]; [f.on(f"hand{s}", held(g, s, glass(), 1.3, 1.3)) for s in "LR"]; f.trail = blade_line(g, "R", 0.14, 0.54)
    guard = dict(WARM, root=(0, 0, -0.09), spine=(18, 0, -8), head=(-24, 0, 12), handR=(-0.46, -0.24, 1.10), haftR=(-0.2, -0.9, 0.4), handL=(0.40, -0.34, 1.16), haftL=(0.3, -0.8, 0.5)); return settled(f, guard, trot(guard, root=(0, 0, -0.05), spine=(4, 0, 0), head=(-14, 0, 0), handR=(-0.42, -0.10, 1.08), haftR=(-0.1, -0.9, 0.5), handL=(0.42, -0.14, 1.08), haftL=(0.1, -0.9, 0.5), elbowR=(-0.5, 1, -0.5), elbowL=(0.5, 1, -0.5)), mixed(moves.slash(guard, 1.1), (0.40, 0.5, 0.66, 0.86), handR=(0.02, -0.66, 1.02), handL=(0.46, 0.06, 0.98), haftL=(0.3, 0.6, -0.4), elbowL=(0.7, 0.8, -0.3), head=(-26, 0, -26)), 1.0, 0.42, 0.24, 1.4, 0.05, 6, 0.16, thick=0.14, way=2)


def pipe_(length=1.15, mat=None, band=None):
    """A blowpipe along +Z, held near the mouthpiece (which is behind the hand)."""
    m = mat or paint(0xa8884a, kind="leather", grain=0.7); return [tube([(0, 0, -0.12), (0, 0, length - 0.12)], [0.0175, 0.0165], m, seg=12), tube([(0, 0, -0.15), (0, 0, -0.10)], [0.026, 0.018], paint(0xe0d4b4, kind="bone"), seg=12)] + [tube([(0, 0, z), (0, 0, z + 0.035)], [0.0205, 0.0205], band or paint(TEAM), seg=12) for z in (0.18, 0.52, length - 0.18)]


def puffing(f, guard, length, size, up=0.0):
    """moves.blow with the pipe well up, so that the dart flies in a bow; it is seen as it leaves, with the breath behind it, and the head jerks."""
    g = f.rig; g.bones["arrow"] = ("handR", g.bones["handR"][1], g.bones["handR"][2]); z = length - 0.12; mist = paint(0xe8ecdc, kind="wet"); f.on("arrow", held(g, "R", [tube([(0, 0, z + 0.16), (0, 0, z + 0.34)], [0.004, 0.009], paint(0xe0d4b4, kind="bone"), seg=8), tube([(0, 0, z + 0.13), (0, 0, z + 0.18)], [0.016, 0.007], paint(TEAM), seg=10)] + [ball((0.011 * i ** 0.6 * math.cos(2.4 * i), 0.011 * i ** 0.6 * math.sin(2.4 * i), z + 0.02 + 0.009 * i), 0.004 + 0.004 * (i % 3), mist) for i in range(14)], 1.3, size))
    aim = dict(handR=(-0.07, -0.42, 1.57 + up), handL=(0.09, -0.62, 1.71 + up), haftR=(0.05, -1, 0.70), haftL=(0.05, -1, 0.70), head=(-20, 0, 14)); m = mixed(moves.blow({**guard, "draw": (0, 0, 0)}), (0.1, 0.25, 0.56, 0.80), **aim); m = mixed(m, (0.26, 0.375, 0.38, 0.48), spine=(-3, 0, -12), root=(0, 0.07, -0.02), haftR=(0.05, -1, 0.42), haftL=(0.05, -1, 0.42)); m = mixed(m, (0.40, 0.5, 0.52, 0.70), spine=(10 - 60 * up, 0, -4), root=(0, -0.09, -0.05), head=(-20 + 60 * up, 0, 14)); return lambda t: {**m(t), "draw": (0, float(0.45 < t < 0.57), 0)}


def frog(at, hex, k=1.0): m = paint(hex, kind="wet"); a = V(at); return [ball(a, (0.024 * k, 0.030 * k, 0.018 * k), m)] + [ball(a + V((x * 0.013 * k, -0.018 * k, 0.016 * k)), 0.008 * k, paint(0x0c0c0c, kind="wet")) for x in (-1, 1)] + [ball(a + V((x * 0.022 * k, 0.010 * k, -0.008 * k)), (0.010 * k, 0.016 * k, 0.008 * k), m) for x in (-1, 1)]


def blowpipes(v):
    """Little bright frogs in a basket, and darts dipped by careful fingers."""
    w = "abcd".index(v); f = lizard((0, 2, 1, 3)[w], GECKO, 0.86, 0.0168, leg=0.90, arm=0.78, hand_size=1.05, build_=(1.1, 1.12, 0)); f.size = 0.92; g = f.rig; loin(f, w, 0.13, (0.46, 0.50), a=0.176, b=0.148); neckpiece(f, 0.7); bandolier(f, leather(0x4a3020), 0.030, 0.90, w); h = f.head_; plumes(f, h, [(x * 2.0, 3.6, (x * 0.35, 0.85, 0.6)) for x in (-1, 0, 1)], 10)
    c = V((-0.205, 0.02, 0.86)); straw = paint(0xb08a4a, kind="leather", grain=0.8); f.on("pelvis", lathe([(0.0, -0.075), (0.050, -0.070), (0.074, -0.02), (0.070, 0.055)], straw, 24, tuple(c), raw=False), tube([c + V((0.072 * math.cos(q), 0.072 * math.sin(q), 0.055)) for q in np.linspace(0, 6.283, 24)], [0.009] * 24, straw, seg=8, n=1), frog(c + V((-0.02, -0.03, 0.055)), 0xe8a010), frog(c + V((0.028, 0.012, 0.050)), 0x2f7fe8), frog(c + V((-0.02, 0.035, 0.050)), 0xd83a2a, 0.9)); f.on("chest", [tube([V((0.10 - 0.025 * i, -0.150, 1.20 + 0.035 * i)), V((0.085 - 0.025 * i, -0.215, 1.29 + 0.035 * i))], [0.004, 0.005], paint(0xe0d4b4, kind="bone"), seg=6) for i in range(5)])
    f.on("handR", held(g, "R", R.flat(pipe_()), 1.3, 1.05)); guard = dict(WARM, draw=(0, 0, 0), spine=(10, 0, -8), handR=(-0.34, -0.36, 1.12), haftR=(0.45, -0.7, 0.35), handL=(0.16, -0.46, 1.12), haftL=(0.45, -0.7, 0.35)); return settled(f, guard, trot(guard, spine=(4, 0, 0), handR=(-0.40, -0.10, 1.02), haftR=(-0.10, -0.66, 0.75), elbowR=(-0.5, 1, -0.5), elbowL=(0.5, 1, -0.5)), puffing(f, guard, 1.15, 1.05, 0.15), 1.2, 0.30, 0.17, way=1)


def sun(a, b, c, **k): return {**card(a, b, c), "team": CARD, "lens": 146, "look": (0.0, -0.1, 1.46), "from": (0.0, -8.0, 1.60), **k}
UPRIGHT = dict(handR=(-0.42, -0.24, 1.14), haftR=(-0.30, 0.04, 1), handL=(0.32, -0.30, 0.94), haftL=(0, -0.4, 1)), dict(handR=(-0.44, -0.16, 1.18), haftR=(0.02, 0.10, 1), handL=(0.34, -0.30, 1.02), haftL=(0, -0.4, 1))
scale_guard.card = sun(dict(handR=(-0.40, -0.34, 1.16), haftR=(-0.2, -0.1, 1), handL=(0.30, -0.36, 0.96), shield=(0, -1, 0.05)), {}, {}, close=0.205); fang_spears.card = sun(dict(handR=(-0.44, -0.26, 1.08), haftR=(-0.20, 0.04, 1), handL=(0.30, -0.36, 0.94)), dict(haftR=(-0.08, 0.12, 1)), dict(haftR=(-0.02, 0.12, 1)), close=0.147); sun_javelins.card = sun(dict(handR=(-0.44, -0.26, 1.18), haftR=(-0.16, 0.06, 1), handL=(0.30, -0.36, 1.0), hips=(0, 0, 10), spine=(6, 0, 6)), dict(hips=(0, 0, 0), spine=(6, 0, 0), head=(-14, 0, 0), haftR=(-0.08, 0.12, 1), handR=(-0.42, -0.1, 1.2)), dict(hips=(0, 0, 0), spine=(6, 0, 0), head=(-14, 0, 0), haftR=(-0.02, 0.12, 1), handR=(-0.42, -0.1, 1.2), handL=(0.30, -0.16, 0.98)), close=0.180)
sun_priests.card = sun(dict(handL=(0.42, -0.30, 1.14), handR=(-0.28, -0.44, 1.24), draw=(0, 1, 0)), {}, {}, close=0.205); swamp_runners.card = sun(dict(handR=(-0.36, -0.36, 1.20), haftR=(-0.4, -0.3, 0.8), spine=(10, 0, 6), head=(-14, 0, -12)), dict(handL=(0.30, -0.34, 1.08)), dict(handL=(0.30, -0.34, 1.08), haftL=(0.1, -0.5, 0.9)), close=0.215); blowpipes.card = sun(dict(handR=(-0.24, -0.40, 1.16), haftR=(0.7, -0.4, 0.5), handL=(0.16, -0.48, 1.30), haftL=(0.7, -0.4, 0.5)), *UPRIGHT, close=0.22)
UNITS = (scale_guard, fang_spears, sun_javelins, sun_priests, swamp_runners, blowpipes)
