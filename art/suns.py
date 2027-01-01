"""The second eight of the Saurians: great blades, mud, collars and branches with eyes. Their great beasts are in dinosaurs.py."""
from lizards import *
from lizards import SCALES, TAIL, WARM, CARD, SUN, JADE
from flyers import EAGLE, talons
from rig import Bird, Steed, Strider, Mounted, Crewed, Body
from drakes import hunt
from flyers import soar
from mounts import quad_body, LEGS
import engines
from engines import balk, wheel, serve

TAU = 2 * math.pi


def stone_blade(length=1.34, wide=0.085):
    """A sword for two hands: a hardwood blade as broad as a door plank, black glass set along both edges."""
    wood, glass, L = paint(0x7a4c2c, kind="leather", grain=0.8), paint(0x14181c, kind="wet"), length; out = [plate([(-wide * 0.5, 0.10), (-wide, 0.26), (-wide * 1.15, L * 0.80), (-wide * 0.85, L), (0, L + 0.05), (wide * 0.85, L), (wide * 1.15, L * 0.80), (wide, 0.26), (wide * 0.5, 0.10)], 0.030, wood, 0.009), tube([(0, 0, 0.12), (0, 0, -0.16), (0, 0, -0.38)], [0.022, 0.021, 0.018], leather(0x4a2f1c), seg=14), ball((0, 0, -0.40), 0.034, jade()), lathe([(0.0, 0.03), (0.052, 0.02), (0.056, 0.0), (0.0, -0.02)], gold(), 28, (0, 0, 0.09))]
    for s in (-1, 1): out += [plate([(s * wide * 0.96, z), (s * (wide + 0.050), z + 0.014), (s * (wide + 0.060), z + 0.056), (s * (wide + 0.044), z + 0.094), (s * wide * 0.98, z + 0.100)][::s], 0.013, glass, 0.003) for z in np.arange(0.28, L - 0.08, 0.110)]
    for y in (-1, 1): out += [aim(sun_disc(0.050, False), (0, y * 0.016, L * 0.70), (0, y, 0)), tube([(-0.035, y * 0.018, 0.34), (0.035, y * 0.018, 0.44), (-0.035, y * 0.018, 0.54), (0.035, y * 0.018, 0.64), (-0.035, y * 0.018, 0.74)], [(0.010, 0.005)] * 5, paint(TEAM, kind="bone"), seg=8, n=1)]
    return out


def temple_blades(v):
    """Stone-edged swords as broad as a door, kept for holy days and invasions."""
    w = "abcd".index(v); f = lizard((0, 2, 1, 3)[w], THORNY, 1.14, 0.0178, crest=0x8a3a24, leg=1.05, arm=1.10); g = f.rig; loin(f, w, 0.16, (0.38, 0.42), a=0.226, b=0.192); neckpiece(f); shoulders(f, gold(), 1.12, 2, jade()); bands(f, limbs=("foreL", "foreR", "armL", "armR")); h = f.head_; band, spot = circlet(h, gold()); wearing(f, band, quills([(tuple(spot(q, 0.0)[0]), (0.8 * math.sin(q), 1.0, 0.5 * math.cos(q) + 0.1), (0, -0.4, 1), 14 - 2.5 * abs(q), 1.3, (None, 0xb8482a)[i % 2], 0.25) for i, q in enumerate(np.linspace(-1.2, 1.2, 11))], seed=w))
    f.on("handR", held(g, "R", R.flat(stone_blade()), 1.3, 1.12)); f.trail = blade_line(g, "R", 0.45, 1.36, 1.3, 1.12); guard = dict(WARM, handR=(-0.26, -0.40, 1.16), haftR=(-0.70, 0.35, 0.65), elbowL=(1, 0.3, -0.5), two=(-0.24, 0, 0), spine=(8, 0, -4)); return settled(f, guard, dict(guard, hips=(6, 0, -4), footL=(0.03, 0, 0), footR=(-0.03, 0, 0)), moves.cleave(guard, 1.08), 1.4, 0.25, 0.12, 1.4, thick=0.20, heavy=0.9, way=1)


def hook_club(length=0.80):
    """A root with a hook of bone at its end, bound with reeds."""
    wood, ivory, L = paint(0x5a4028, kind="leather", grain=0.9), paint(0xd8ccac, kind="bone", rough=0.35), length; return [tube([(0, 0, -0.16), (0.004, 0, 0.20), (-0.012, 0, 0.50), (0.0, 0, L)], [0.020, 0.022, 0.028, 0.040], wood, seg=14), ball((0.0, 0, L), (0.052, 0.046, 0.056), wood), tube([(0.0, 0, L - 0.05), (0.09, 0, L + 0.08), (0.20, 0, L + 0.06), (0.25, 0, L - 0.08)], [0.034, 0.030, 0.022, 0.0015], ivory, seg=14), spike((-0.02, 0, L), (-1, 0, 0.3), 0.13, 0.020, ivory), engines.coil((0, 0, L - 0.16), (0, 0, L - 0.03), 0.040, 5, 0.008), engines.coil((0, 0, -0.08), (0, 0, 0.08), 0.024, 6, 0.007), tube([(0, 0.02, L - 0.16), (0.02, 0.05, L - 0.28), (0.01, 0.05, L - 0.40)], [(0.014, 0.003), (0.024, 0.003), (0.004, 0.002)], paint(TEAM), seg=8, side=(1, 0, 0))]


def mudlurkers(v):
    """Two eyes and a ripple. Crocodile people with hooked clubs, and all the time in the world."""
    w = "abcd".index(v); f = lizard((3, 2, 0, 1)[w], {**CROC_, "snout": ((-4.0, 0.0, 4.4), (-12.0, -1.6, 3.2), (-22.0, -2.4, 2.5), (-30.0, -2.2, 2.6)), "broad": 1.42, "warts": 0.9}, 1.10, 0.0172, crest=0x2a2e1c, leg=0.98, arm=1.06, tail=[(x, y, z, r * 1.25) for x, y, z, r in TAIL]); g = f.rig; loin(f, w, 0.15, (0.50, 0.54), a=0.222, b=0.190); bandolier(f, paint(TEAM), 0.060, 1.06, w); bands(f, leather(0x5a4028)); weed_ = [paint(c, kind="leather") for c in (0x4a6a2a, 0x3a5a2c, 0x6a7a34)]; mud = paint(0x4a3a28, kind="skin", rough=0.25); rnd = random.Random(7 + w); P, N, _ = skin_points(f.pelt)
    back = [i for i in range(len(P)) if P[i][2] > 0.95 and N[i][1] > 0.15 and abs(P[i][0]) < 0.30 and P[i][1] < 0.30]; body = ["neck", "chest", "spine", "pelvis", "armL", "armR"]
    for i in rnd.sample(back, min(20, len(back))): p = V(P[i]); n = V(N[i]); l = rnd.uniform(0.14, 0.30); f.skin(body, tube([p, p + n * 0.030 + V((0, 0, -l * 0.35)), p + n * 0.024 + V((rnd.uniform(-0.03, 0.03), 0.01, -l))], [(0.014, 0.004), (0.018, 0.004), (0.003, 0.002)], weed_[i % 3], seg=8, side=(1, 0, 0)))
    f.skin(body, [ball(V(P[i]) + V(N[i]) * 0.004, rnd.uniform(0.010, 0.022), weed_[2]) for i in rnd.sample(back, min(46, len(back)))]); low = [i for i in range(len(P)) if P[i][2] < 0.42]; f.skin([b + s for s in "LR" for b in ("shin", "hock", "foot")], [ball(V(P[i]), (rnd.uniform(0.02, 0.045), rnd.uniform(0.02, 0.045), 0.026), mud) for i in rnd.sample(low, 26)])
    f.on("handR", held(g, "R", R.flat(hook_club()), 1.3, 1.12)); f.trail = blade_line(g, "R", 0.45, 0.92, 1.3, 1.12); guard = dict(WARM, root=(0, 0, -0.12), spine=(22, 0, -10), head=(-32, 0, 14), handR=(-0.52, -0.22, 1.06), haftR=(-0.55, 0.42, 0.9), handL=(0.40, -0.42, 1.00), haftL=(0.4, -0.8, 0.2)); return settled(f, guard, trot(guard, spine=(26, 0, 0), head=(-34, 0, 0), handL=(0.40, -0.30, 0.98)), moves.amend(moves.slash(guard, 1.08), {3: dict(handR=(-0.62, -0.34, 1.46), haftR=(-0.50, -0.45, 0.85))}), 1.7, 0.24, 0.10, 1.6, thick=0.20)


def collar_fan(h, hues, r=25.0, span=2.35):
    """Skin on rays round the neck, in head centimetres: it stands open all through a fight. Blotched near the throat, painted in the side's colour outside."""
    n, k = (145, 18) if kit.fine else (73, 9); rays = 12; at = lambda q, t: V((math.sin(q) * (6 + (r - 6) * t) * (1 - 0.10 * abs(math.sin(q * 0.5)) * t), 1.5 + 4.5 * t * t - 2.0 * t + 1.3 * t * (abs(math.sin(rays * math.pi * (q + span) / (2 * span))) - 0.5), 1.0 + math.cos(q) * (6 + (r - 6) * t) * 0.92 - 1.5 * t)); qs = np.linspace(-span, span, n); saw = lambda q: abs(math.sin(rays * math.pi * (q + span) / (2 * span))); P, C, M = [], [], []; a, b, c = linear(0xd8862c), linear(hues[2]), linear(hues[0])
    for i, q in enumerate(qs):
        for t in np.linspace(0, 1, k):
            p = at(q, t * (1 - 0.13 * saw(q) ** 0.7 + 0.015 * math.sin(q * 41))); P.append(p[:]); m = float(mottle(np.array([p[:]]), 2.2, 3)[0]); d = float(mottle(np.array([p[:]]), 5.0, 6)[0]); C.append((c + (a - c) * min(1, max(0, 1.3 - 2.2 * abs(t - 0.40) + 0.3 * d))) * (0.85 + 0.2 * m) + (b * 0.8 - a * 0.5) * max(0, min(1, 3 * m - 1.2)) * 0.6); M.append(min(1, max(0, (t - 0.56 + 0.10 * d) * 9)) * min(1, max(0, (0.985 - t) * 40)) * (0.93 if m < 0.7 else 0.55))
    o = solid(np.array(P), [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], paint(0xffffff, kind="skin", tint=True, mark=True, rough=0.5, grain=0.4), tint=np.clip(np.array(C), 0, 1), mark=np.repeat(np.array(M)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.35
    ray = scaly(hues[2], size=0.01, wet=0.58, coat=0.03); return [o, [tube([at(q, 0.0), at(q, 0.55) + V((0, 0.2, 0)), at(q, 1.0), at(q, 1.07)], [0.70, 0.46, 0.26, 0.04], ray, seg=8, n=3) for q in np.linspace(-span, span, rays + 1)]]


def frill_guard(v):
    """They open their collars, hiss in one voice, and brave men find other places to be."""
    w = "abcd".index(v); k = (2, 0, 3, 1)[w]; f = lizard(k, FRILLED, 1.0, 0.0172); g = f.rig; h = f.head_; wearing(f, *collar_fan(h, SCALES[k])); loin(f, w); bands(f); f.skin(["chest"], aim(sun_disc(0.070), (0, -0.200, 1.20), (0, -1, 0.12)))
    f.on("handR", held(g, "R", R.flat(fang_spear(2.0)), 1.3, 1.12)); f.trail = blade_line(g, "R", 1.05, 1.48, 1.3, 1.12); f.thrusts = 0.09; f.on("shield", place(R.flat(shell_shield(0.24, 1.05)), joint(f, "shield") + V((0, -0.12, 0.0)))); guard = dict(WARM, head=(-20, 0, 10), handR=(-0.52, -0.18, 1.12), haftR=(-0.30, 0.35, 1), handL=(0.28, -0.38, 1.02), shield=(0.15, -1, 0.05)); return settled(f, guard, trot(guard, haftR=(-0.20, 0.08, 1)), moves.thrust(guard, 1.08), 1.8, 0.27, 0.13)


CURL = [(0, 0.16, 0.92, 8.6), (0.01, 0.38, 0.70, 7.0), (0.02, 0.62, 0.60, 5.2), (0.03, 0.84, 0.68, 4.0), (0.04, 0.92, 0.88, 3.2), (0.05, 0.80, 1.02, 2.6), (0.06, 0.68, 0.94, 2.0), (0.07, 0.73, 0.84, 1.2)]


def leaves(spots, hexes, seed=0): return quills([(p, d, (0.2, 0.3, 1) if abs(d[2]) < 0.8 * V(d).length else (0, 1, 0.2), l, l * 0.24, hexes[i % 3], 0.25) for i, (p, d, l) in enumerate(spots)], None, seed)


def chameleons(v):
    """The left eye looks at you, the right eye looks at your captain. You see a branch."""
    w = "abcd".index(v); k = (0, 3, 1, 2)[w]; f = lizard(k, CHAM, 0.90, 0.0176, crest=SCALES[k][0], leg=0.92, arm=0.82, hand_size=1.1, build_=(1.1, 1.14, 0), tail=CURL); f.size = 0.95; g = f.rig; h = f.head_; loin(f, w, 0.13, (0.46, 0.50), a=0.184, b=0.156); bandolier(f, leather(0x4a3a20), 0.030, 0.92, w); f.skin(["chest", "neck"], [tube([((0.140 + 0.017 * math.cos(6 * q + a)) * math.sin(q), -(0.124 + 0.017 * math.cos(6 * q + a)) * math.cos(q), 1.430 - 0.045 * math.cos(q) + 0.019 * math.sin(6 * q + a)) for q in np.linspace(0, TAU, 70)], [0.021 + 0.004 * math.sin(11 * q) for q in np.linspace(0, TAU, 70)], paint(TEAM), seg=10, n=1) for a in (0, 2.1, 4.2)])
    rnd = random.Random(3 + w); P, N, _ = skin_points(f.pelt); back = [i for i in range(len(P)) if P[i][2] > 0.96 and N[i][1] > 0.0 and P[i][1] < 0.30]; tints = ((0x5a8a34, 0x3f6a2a, 0x8a9a3c), (0x7a7a34, 0x9a7a34, 0x5a6a2a))[w % 2]; f.skin(["neck", "chest", "spine", "pelvis", "armL", "armR"], leaves([(tuple(V(P[i])), tuple(V(N[i]) * 0.7 + V((rnd.uniform(-0.5, 0.5), 0.3, -0.7))), rnd.uniform(0.11, 0.19)) for i in rnd.sample(back, min(54, len(back)))], tints, w)); wearing(f, leaves([(crown(h, x, 4.5 + 1.2 * i), (0.4 * x, 1, 0.5 - 0.3 * i), 10 - i) for i in range(3) for x in (-1.6, 0.1, 1.5)], tints, 3))
    f.on("handR", held(g, "R", R.flat(pipe_(1.55, paint(0x6a6a34, kind="leather", grain=0.8))), 1.3, 1.05)); guard = dict(WARM, draw=(0, 0, 0), root=(0, 0, -0.10), spine=(12, 0, -8), head=(-18, 0, 8), handR=(-0.32, -0.36, 1.10), haftR=(0.40, -0.75, 0.32), handL=(0.14, -0.48, 1.12), haftL=(0.40, -0.75, 0.32)); return settled(f, guard, trot(guard, spine=(6, 0, 0), handR=(-0.40, -0.10, 1.00), haftR=(-0.10, -0.60, 0.80), elbowR=(-0.5, 1, -0.5), elbowL=(0.5, 1, -0.5)), puffing(f, guard, 1.55, 1.05, 0.15), 0.8, 0.26, 0.16, 2.2, way=2)


def bust(f, bone, seat, k, w, turn_=0.0, spear_=True):
    """A small lizard from the waist up, who sits in something."""
    hues = SCALES[k]; c = V(seat); arms = (((-11.5, 0, 32), (-23, -6, 17), (-20, -23, 27)), ((11.5, 0, 32), (21, -10, 16), (13, -24, 20))); P, F, _ = sculpt(lambda P: pose_body(P, arms), (-31, -34, -8), (30, 16, 58), 0.7 if kit.fine else 1.3, ("bust", 1)); P = P * 0.01; o = solid(P, F, SKIN(), tint=liz_hide(*hues, w)(P + (0, 0, 0.95), normals(P, F)))
    h = liz_head(f, kind(MONITOR, w), hues, (0, -0.075, 0.555), 0.0150); wear_ = quills([(crown(h, x * 1.2, 3.0), (x * 0.22, 0.85, 0.7), (0, -1, 0.3), 11, 1.1, None if x % 2 == 0 else SUN, 0.22) for x in range(-2, 3)]); h.add([wear_]); parts = [o, h.parts, tube([(0.142 * math.sin(q), -0.108 * math.cos(q), 0.345 - 0.03 * math.cos(q)) for q in np.linspace(0, TAU, 40)], [(0.022, 0.030)] * 40, paint(TEAM), seg=12, n=1)]
    if spear_: parts += [aim(R.flat(fang_spear(1.5)), (-0.29, -0.28, 0.40), (-0.72, -0.16, 1))]
    f.on(bone, place(R.flat(parts), tuple(c), (0, 0, turn_)))


temple_blades.card = sun(dict(handR=(-0.36, -0.42, 0.98), haftR=(-0.88, -0.15, 0.36), two=(-0.24, 0, 0)), dict(haftR=(-0.42, 0.1, 1)), dict(handR=(-0.10, -0.44, 1.02), haftR=(0.62, 0.1, 1)), close=0.195); mudlurkers.card = sun(dict(handR=(-0.42, -0.34, 1.16), haftR=(-0.3, -0.1, 1), spine=(12, 0, 6), head=(-20, 0, -10)), {}, {}, close=0.205); frill_guard.card = sun(dict(handR=(-0.50, -0.26, 1.02), haftR=(-0.20, 0.02, 1), handL=(0.30, -0.36, 0.90)), dict(haftR=(-0.10, 0.12, 1)), dict(haftR=(-0.02, 0.12, 1)), close=0.155); chameleons.card = sun(dict(handR=(-0.24, -0.40, 1.14), haftR=(0.7, -0.4, 0.5), handL=(0.16, -0.48, 1.28), haftL=(0.7, -0.4, 0.5)), *UPRIGHT, close=0.172)
UNITS = (temple_blades, mudlurkers, frill_guard, chameleons)
