"""Insects: shells, stings and numbers. Amber, black, moss green, wet light. All stand on rig.Crawler and move with moves.crawl. Shells, heads and legs come from chitin.py."""
from beasts import *
from humans import card
from chitin import *
from chitin import ANT, SQUARE, WASP, HOPPER, GROUND, TAU_
from lizards import mixed
import chitin as shells


def muted(hex): c = [(hex >> k) & 255 for k in (16, 8, 0)]; g = 0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]; return sum(int(x + (g - x) * 0.20) << k for x, k in zip(c, (16, 8, 0)))  # as dust and light leave it
def shell(hex, rough=0.36): return chitin(muted(hex), max(rough, 0.46))
def team_shell(): return chitin(TEAM, 0.52)
def clump(spec, at=(0, 0, 0), size=0.01, hexes=(0x3a2a1a, 0x6a4a2a, 0xa08050), h=0.55, rough=0.48, *a, **k): return shells.clump(spec, at, size, tuple(map(muted, hexes)), h, max(rough, 0.44), *a, **k)
def bug_head(f, spec, at, hexes, *a, rough=0.46, **k): return shells.bug_head(f, spec, at, tuple(map(muted, hexes)), *a, rough=rough, **k)


class Crawler(R.Crawler):
    """On its back it bends its legs in over the belly, each a little differently, as dead insects do. (`claws` 1: all the way.)"""
    def solve(self, c):
        out = super().solve(c)
        if abs(c.get("tilt", (0, 0, 0))[1]) < 60: return out
        c = {**R.STAND, **c}; u = min(1.0, max(0.0, c["claws"][0])); B, (T, p) = self.bones, out["trunk"]; home = B["trunk"][1]; at = lambda q: p + T @ (q - home)
        for s in "LR":
            for i in range(self.n):
                a, b = f"up{i}{s}", f"lo{i}{s}"; h, k, f = B[a][1], B[a][2], B[b][2]; odd = math.sin(2.3 * i + 2 * (s == "L")); far = np.linalg.norm(k - h) + np.linalg.norm(f - k); open_ = np.array((f[0] * 1.05, f[1] * 1.1, h[2] - 0.45 * far)); shut = np.array((f[0] * (0.42 + 0.14 * odd), h[1] + (f[1] - h[1]) * 0.75, h[2] - far * (0.46 + 0.06 * odd))); rest = R.unit(k - (h + f) / 2); hint = T @ R.unit(np.array((np.sign(f[0]), 0.4 * np.sign(f[1] - h[1]), 0.1)))
                kn, end = self.reach(at(h), at(open_ * (1 - u) + shut * u), np.linalg.norm(k - h), np.linalg.norm(f - k), hint); out[a] = (R.frame(kn - at(h), hint) @ R.frame(k - h, rest).T, at(h)); out[b] = (R.frame(end - kn, hint) @ R.frame(f - k, rest).T, kn)
        return out

CARD = 0xa02c3a


def crawl(guard, strike, stride, lift, k, *more):
    """moves.crawl, but a blow throws the animal off its feet for a moment: it lurches back and aside, half its legs in the air, then sags before it stands again."""
    m, g = moves.crawl(guard, strike, stride * 1.4, lift * 1.35, k, *more); to = lambda x, y, z: ("+", x * k, y * k, z * k)
    m["hit"] = moves.keys(g, (0, dict(trunk=to(0.05, 0.16, 0.05), tilt=("+", -20, -16, 10), crane=("+", -18, 0, 16), bite=(36, 0, 0), fan=("+", 22, 0, 14), hoofFL=(0.03, 0.06 * k, 0.20 * k), hoofFR=(0, 0.02, 0))), (1 / 3, dict(trunk=to(0.09, 0.17, -0.09), tilt=("+", 9, -13, 12), crane=("+", 14, 0, -12), bite=(18, 0, 0), fan=("+", -8, 0, 10), hoofFL=(0.06, 0.12 * k, 0), hoofFR=(0.04, 0.06 * k, 0.12 * k))), (2 / 3, dict(trunk=to(0.04, 0.08, -0.05), tilt=("+", 4, -4, 5), crane=("+", 4, 0, -4), hoofFL=(0.02, 0.05 * k, 0.05 * k))), (1, {})); return m, g


def falls(f, k, low, side=False):
    """Two more ends than on the back: the front legs give way and it sinks on its belly with the legs spread, or, with `side`, it tips over away from the blow and lies on its side, legs drawn in. `k` as in moves.crawl; `low`: how far under its place the trunk lies."""
    struck = (0, dict(trunk=("+", 0.02 * k, 0.10 * k, 0.04 * k), tilt=("+", -16, -6, 0), crane=("+", -18, 0, 10), bite=(30, 0, 0)))
    if side:
        lie = dict(trunk=(-0.14 * k, 0.05 * k, low), tilt=(2, -98, -44), claws=(0.92, 0, 0), crane=(16, 0, -10), fan=(-14, 0, 0), bite=(12, 0, 0))
        rows = (1 / 6, dict(trunk=(-0.05 * k, 0.08 * k, 0.05 * k), tilt=(-4, -36, -14), claws=(0.15, 0, 0), bite=(34, 0, 0))), (2 / 6, dict(trunk=(-0.11 * k, 0.06 * k, low * 0.6), tilt=(4, -80, -32), claws=(0.35, 0, 0), bite=(28, 0, 0))), (3 / 6, dict(lie, tilt=(0, -112, -42), claws=(0.40, 0, 0))), (4 / 6, dict(lie, tilt=(2, -94, -44), claws=(0.75, 0, 0)))
    else:
        lie = dict(trunk=(0, -0.10 * k, low), tilt=(5, 20, 12), claws=(0, 0, 0), hoofFL=(0.03 * k, -0.10 * k, 0), hoofFR=(-0.03 * k, 0.07 * k, 0), crane=(12, 0, 16), fan=(-6, 0, 8), bite=(14, 0, 0))
        rows = (1 / 6, dict(lie, trunk=(0, -0.02 * k, low * 0.30), tilt=(13, 8, 4), crane=(4, 0, 6), fan=(12, 0, 0), bite=(34, 0, 0))), (2 / 6, dict(lie, trunk=(0, -0.09 * k, low * 0.66), tilt=(20, 13, 8), crane=(-6, 0, 10), fan=(16, 0, 0), bite=(28, 0, 0))), (3 / 6, dict(lie, trunk=(0, -0.11 * k, low * 0.94), tilt=(10, 24, 11), crane=(4, 0, 14), fan=(6, 0, 4))), (4 / 6, dict(lie, tilt=(3, 17, 12)))
    f.moves["die"] = moves.keys(f.guard, struck, *rows, (5 / 6, lie), (1, lie)); return f


def fuzz(f, bone, o, hex, length=0.03, count=9000, where=None, seed=1, lift=0.7): f.on(bone, fur(o, hair_paint(hex), count if kit.fine else count // 3, length, flow=(0, 0.5, -0.3), lift=lift, thick=0.0014 if kit.fine else 0.0042, where=where, clump=0.3, seed=seed))


painted = lambda y0, y1, z0, soft=0.8: (lambda M: np.clip((M[:, 1] - y0) * soft, 0, 1) * np.clip((y1 - M[:, 1]) * soft, 0, 1) * np.clip((M[:, 2] - z0) * soft, 0, 1))  # the side's colour, brushed over the back between two lines
THORAX = dict(add=(((0, -10, 4.5), (8.8, 10.0, 8.8)), ((0, 1.5, 5.2), (6.6, 8.6, 7.4)), ((0, 12.0, 2.4), (6.0, 8.6, 6.4)), ((3.0, -2, -1.0), (4.6, 12, 4.4)), ((5.8, -12, -3.0), (3.4, 3.4, 4.2)), ((6.2, 1, -3.4), (3.4, 3.4, 4.0)), ((5.4, 13, -2.8), (3.4, 3.4, 4.0)), ((0, 20.6, 2.6), (3.0, 2.4, 5.4))), limbs=(([(0, -17, 4.8), (0, -24, 6.0)], (4.4, 3.6)), ([(0, 17, 0.6), (0, 24, 0.2)], (2.4, 2.0))), k=2.2, seams=(((0, -2.4, 4), (0, 1, -0.25)), ((0, 7.4, 4), (0, 1, 0.30))), lines=(([(8.2, -14, 0.5), (7.0, -4, 0.8), (6.2, 8, 0.2)], 0.35, 0.55),), dark=(((0, 20, 3), (5, 4, 7)), ((5.6, 0, -5), (5, 20, 3.4))))


def ant(v, hexes, size=1.0, head_="oval", belly=1.0, jaw=0.15, thick=0.029, legs=None, band=True, skull=0.01, bite=0.034, skin=None, tall=0.0, spines=False, light=1.0):
    """A worker: a chest of three plates, a narrow waist with a knob, a hind body in rings, six legs."""
    w = "abcd".index(v); dark, mid, pale = hexes[w % len(hexes)]; z = 0.355 + tall; J = dict(trunk=(0, 0.02, z), waist=(0, 0.21, z - 0.01), tail=(0, 0.66, z + 0.02), neck=(0, -0.20, z + 0.06), nose=(0, -0.52, z), jaw=(0.050, -0.44, z - 0.01)); L = legs or [((0.060, -0.12, z - 0.05), (0.30, -0.33, z + 0.12), (0.45, -0.58, 0.012)), ((0.065, 0.01, z - 0.055), (0.38, 0.00, z + 0.13), (0.60, -0.03, 0.012)), ((0.060, 0.13, z - 0.05), (0.32, 0.32, z + 0.13), (0.50, 0.64, 0.012))]
    f = Body(Crawler(J, L)); f.w = w; f.size = size; a, b, c = shell(dark), shell(mid), shell(pale); spec = dict(THORAX); hexes_ = (dark, mid, pale)
    if spines: spec["limbs"] = (*spec["limbs"], ([(3.4, 14, 6.0), (4.6, 18, 10.0), (5.4, 23, 13.0)], (1.7, 0.9, 0.15)), ([(4.4, -14.5, 9.4), (6.2, -17, 14.0)], (1.6, 0.12)))
    if band: spec["mark"] = painted(-19, 6.0, 4.0)
    o = f.on("trunk", clump(spec, (0, 0, z), 0.01, hexes_, 0.5, seed=w)); bristle(f, "trunk", o, dark, 0.022, 420, lambda p, n: n[:, 2] > 0.0, 2)
    k = belly; tail_ = [(0, 0.225, z - 0.005), (0, 0.33, z + 0.045 * k), (0, 0.48, z + 0.040 * k), (0, 0.63 + 0.10 * (k - 1), z - 0.015)]; o = f.on("belly", rings(tail_, [(0, 0.030), (0.07, 0.082 * k), (0.20, 0.124 * k), (0.45, 0.150 * k), (0.72, 0.118 * k), (0.92, 0.050), (1, 0.010)], [b, c] if skin is None else [a], 6, marks=(1, 3) if band else (), skin=skin, stretch=0.0 if skin is None else 0.62, seed=w, rough=0.36 if skin is None else 0.30)); bristle(f, "belly", o, pale if skin is None else dark, 0.026, 900, lambda p, n: n[:, 2] > -0.4, 3)
    root, hinge = bug_head(f, {"oval": ANT, "square": SQUARE}[head_], (0, -0.330 - 6 * (skull - 0.01), z + 0.055), hexes_, skull, key=w); jaws(f, hinge, jaw, bite, bite * 0.53, a, 4); feelers(f, root, ((0.045, -0.06, 0.13), (0.075, -0.09, 0.19), (0.100, -0.22, 0.15), (0.115, -0.32, 0.07)), 0.0095, a, clubs=0.25); legs_of(f, L, b, thick, joint_=a); return f


AMBER = ((0x5a3210, 0xb8741e, 0xe0a848), (0x4a2a14, 0x9a5c1c, 0xc89038), (0x6a3a14, 0xc88430, 0xe8bc64), (0x3a2210, 0x84501c, 0xb47c30))
ACID = ((0x2a3a14, 0x55702a, 0x8aa844), (0x34301a, 0x6a6228, 0x9a9440), (0x203420, 0x3f6034, 0x70904a), (0x2a3a14, 0x55702a, 0x8aa844))
JET = ((0x15110f, 0x2c2320, 0x4a3a32), (0x1a120c, 0x3a2618, 0x5a4028), (0x111214, 0x24282c, 0x3e444a), (0x15110f, 0x2c2320, 0x4a3a32))


def drones(v):
    """Hatched on Monday, marching on Tuesday. Nobody has met one from Wednesday."""
    f = ant(v, AMBER, 0.98); f.moves, f.guard = crawl({}, "bite", 0.17, 0.10, 1.6, -0.18); return f


def soldier_ants(v):
    """Square heads, locked jaws, shoulder to shoulder, without one thought of their own."""
    f = ant(v, JET, 1.12, "square", 0.80, 0.29, 0.037, spines=True, skull=0.0150, bite=0.052); f.moves, f.guard = crawl(dict(crane=(6, 0, 0)), "bite", 0.13, 0.08, 1.6, -0.18); f.moves["attack"] = moves.amend(f.moves["attack"], {2: dict(crane=(-20, 0, 0), bite=(48, 0, 0)), 3: dict(crane=(8, 0, 0), bite=(52, 0, 0)), 4: dict(crane=(16, 0, 0), nod=(-6, 0, 0)), 5: dict(crane=(-22, 14, 0), nod=(-6, 0, 0), tilt=(-8, 6, 0))}); return falls(f, 1.6, -0.24)  # it lifts what it has caught


def acid_():
    """A sour green one can see through."""
    if "acid" not in kit._paints: t = kit.Nodes("acid"); o = t.out; o.inputs["Base Color"].default_value = kit.rgb(0xb4d428); o.inputs["Roughness"].default_value = 0.08; o.inputs["Alpha"].default_value = 0.72; o.inputs["Emission Color"].default_value = kit.rgb(0x8aa81c); o.inputs["Emission Strength"].default_value = 0.25; kit._paints["acid"] = t.m
    return kit._paints["acid"]


def acid_ants(v):
    """They bend double and spray. It goes through a shield, then through the arm."""
    f = ant(v, ACID, 1.06, belly=1.28, jaw=0.11, skin=0xa4b428, tall=0.035); z = 0.39; g = f.rig; drops = acid_(); f.on("belly", tube([(0, 0.62, z - 0.015), (0, 0.72, z - 0.02)], [0.030, 0.013], shell(0x2a3a14), seg=14)); g.spit((0, 0.74, z), "belly"); rnd = random.Random(4); f.on("load", tube([(0, 0.74, z), (0, 0.86, z + 0.006), (0, 1.00, z + 0.01)], [0.008, 0.011, 0.004], drops, seg=10), [ball((t * 0.10 * rnd.gauss(0, 1), 0.80 + 0.46 * t, z + 0.02 * t + t * 0.10 * rnd.gauss(0, 1)), rnd.uniform(0.004, 0.009 + 0.012 * t), drops) for t in np.linspace(0.05, 1, 46)], [tube([(0, 0.76, z), (0.03 * math.sin(2.1 * i), 0.95, z + 0.02 + 0.03 * math.cos(2.1 * i)), (0.11 * math.sin(2.1 * i), 1.24, z + 0.02 + 0.10 * math.cos(2.1 * i))], [0.007, 0.011, 0.001], drops, seg=8) for i in range(6)])
    f.moves, f.guard = crawl({}, "spray", 0.15, 0.09, 1.0, -0.18); return falls(f, 1.0, -0.24, True)


def long_stingers(v):
    """Slim wasps without wings who hold their sting in front like a pike."""
    w = "abcd".index(v); dark, pale = ((0x1a1410, 0xe0a81c), (0x1c1210, 0xd07a1c), (0x201a12, 0xe8c040), (0x1a1410, 0xe0a81c))[w]; a, b = shell(dark), shell(pale); z = 0.66; leg = shell((0x7a4a1c, 0x6a3014, 0x86602a, 0x7a4a1c)[w])
    J = dict(trunk=(0, 0.0, z), waist=(0, 0.06, z - 0.08), tail=(0, -0.30, 0.42), neck=(0, -0.10, z + 0.18), nose=(0, -0.32, z + 0.14), jaw=(0.030, -0.27, z + 0.12), shoulder=(0.085, -0.08, z + 0.09), elbow=(0.24, -0.02, z - 0.06), wrist=(0.15, -0.30, z - 0.10), tip=(0.14, -0.40, z - 0.12)); L = [((0.070, 0.0, z - 0.02), (0.32, -0.18, z - 0.02), (0.43, -0.40, 0.012)), ((0.070, 0.09, z - 0.03), (0.32, 0.28, z), (0.45, 0.56, 0.012))]
    f = Body(Crawler(J, L)); f.w = w; f.size = 1.10; g = f.rig; hexes = (dark, pale, 0xe8d08a); o = f.on("trunk", clump(dict(add=(((0, -3, 9.0), (8.6, 10.4, 11.4)), ((0, 6, 1.0), (6.8, 8.0, 9.0)), ((3.4, -2, 1.5), (4.8, 7.5, 6.0)), ((0, 2.6, 15.0), (4.4, 4.2, 4.0)), ((5.4, 0, -2.4), (3.2, 3.2, 3.4)), ((5.4, 9, -3.4), (3.2, 3.2, 3.4)), ((6.6, -8, 8.0), (3.0, 3.0, 3.2))), limbs=(([(0, -8, 15), (0, -13, 19)], (3.8, 3.2)), ([(0, 8, -4), (0, 10.5, -12)], (2.6, 1.7))), k=2.0, seams=(((0, 2.0, 9), (0, 1, 0.45)),), lines=(([(8.0, -10, 9), (7.4, -1, 6), (6.0, 8, 3)], 0.35, 0.55),), dark=(((0, 8, 0), (8, 5, 12)), ((0, -10, 14), (6, 5, 5))), mark=lambda M: np.clip((1.6 - M[:, 1] - 0.45 * (M[:, 2] - 9)) * 0.8, 0, 1) * np.clip((M[:, 2] - 5.0) * 0.8, 0, 1)), (0, 0, z), 0.01, (dark, 0x7a5418, 0xe8d08a), 0.5, seed=w)); bristle(f, "trunk", o, 0x3a2a18, 0.026, 700)
    curve_ = [(0, 0.10, z - 0.11), (0, 0.17, z - 0.24), (0, 0.10, z - 0.38), (0, -0.10, z - 0.38), (0, -0.28, z - 0.30)]; f.on("belly", rings(curve_, [(0, 0.022), (0.16, 0.088), (0.40, 0.112), (0.65, 0.092), (0.88, 0.046), (1, 0.022)], [b, a], 8, marks=(2, 4)), tube([(0, -0.26, z - 0.31), (0, -0.50, z - 0.250), (0, -0.98, z - 0.18)], [0.036, 0.024, 0.0015], shell(0x5a2c10, 0.12), seg=14, n=5), [tube([(x * 0.018, -0.27, z - 0.30), (x * 0.030, -0.38, z - 0.25)], [0.010, 0.003], a, seg=8) for x in (-1, 1)])
    root, hinge = bug_head(f, WASP, (0, -0.205, z + 0.195), (dark, pale, 0xb88a3c), size=0.0106, eye=0x24100a, key=w); jaws(f, hinge, 0.092, 0.026, 0.017, a, 3); feelers(f, root, ((0.05, -0.06, 0.10), (0.09, -0.16, 0.14), (0.12, -0.28, 0.08)), 0.0085, a); legs_of(f, L, leg, 0.040, joint_=a)
    for s, x in (("L", 1), ("R", -1)): S, E, W, T = (V(J[n]) for n in ("shoulder", "elbow", "wrist", "tip")); [setattr(p, "x", p.x * x) for p in (S, E, W, T)]; f.on(f"arm{s}", tube([S, S.lerp(E, 0.5), E], [0.028, 0.032, 0.018], leg, seg=12), ball(E, 0.016, a)); f.on(f"fore{s}", tube([E, E.lerp(W, 0.35), W], [0.019, 0.023, 0.010], leg, seg=12), [spike(E.lerp(W, q), (0, -0.4, -1), 0.030, 0.004, a) for q in (0.3, 0.5, 0.7)]); f.on(f"hand{s}", [spike(W, (x * 0.4 * k, -1, -0.2), 0.055, 0.007, a) for k in (-1, 1)])
    f.moves, f.guard = crawl(dict(handR=(-0.15, -0.30, z - 0.10), handL=(0.15, -0.30, z - 0.10), haftR=(0, -1, -0.2), haftL=(0, -1, -0.2), elbowR=(-1, 0.4, -0.3), elbowL=(1, 0.4, -0.3)), "stab", 0.16, 0.10, 1.0, -0.42); f.moves["attack"] = moves.amend(f.moves["attack"], {1: dict(trunk=(0, 0.14, -0.04), tilt=(8, 0, 0), fan=(-18, 0, 0)), 2: dict(trunk=(0, 0.34, -0.02), tilt=(16, 0, 0), fan=(-44, 0, 0), crane=(-14, 0, 0), hoofFL=(0, 0.04, 0.10)), 3: dict(trunk=(0, 0.04, 0.12), tilt=(-6, 0, 0), fan=(-14, 0, 0), hoofFL=(0, -0.20, 0.18), hoofFR=(0, -0.10, 0.12)), 4: dict(trunk=(0, -0.58, 0.10), tilt=(-24, 0, 0), fan=(20, 0, 0), crane=(20, 0, 0), hoofFL=(0, -0.46, 0), hoofFR=(0, -0.34, 0)), 5: dict(trunk=(0, -0.68, 0.08), tilt=(-26, 0, 0), fan=(24, 0, 0), crane=(22, 0, 0), hoofFL=(0, -0.48, 0), hoofFR=(0, -0.38, 0))})  # the belly is drawn back under the body, then thrown forward sting first
    f.trail, f.thrusts = ("belly", (0, -0.50, z - 0.25), (0, -0.98, z - 0.18)), 0.10; f.moves["die"] = mixed(f.moves["die"], (0.1, 0.42, 2, 3), tilt=(8, 96, 20), trunk=(0.10, 0.04, -0.52), fan=(26, 0, 0)); return f


SADDLE = dict(add=(((0, -3, 0.0), (10.8, 20, 11.4)), ((4.6, -2, -4.4), (6.0, 17, 6.0)), ((0, -16.5, 3.0), (11.6, 10.4, 12.4)), ((0, 0.5, 4.6), (12.0, 12.0, 11.6)), ((7.0, -17, -5), (3.4, 3.6, 4.0)), ((7.6, -2, -6), (3.6, 3.8, 4.2)), ((8.6, 13, -2.4), (4.4, 5.0, 5.2))), limbs=(([(0, -26, 15.0), (0, -8, 17.4), (0, 11, 14.2)], (0.9, 1.3, 0.9)),), k=2.0, lines=(([(11.4, -24, -2.6), (13.4, -10, -3.4), (13.2, 8, -1.0)], 0.5, 0.9), ([(0, -8.0, 16.0), (9, -8.6, 11), (13, -9.4, 0)], 0.4, 0.7), ([(0, 0.0, 16.4), (9, -0.4, 12), (13, -1.0, 1)], 0.4, 0.6)), pale=(((10, -4, -5), (6, 16, 4)),), dark=(((0, 14, 4), (12, 4, 12)),), mark=lambda M: np.clip((M[:, 2] + 1.6 + 0.10 * M[:, 1]) * 0.8, 0, 1) * np.clip((10.0 - M[:, 1]) * 0.8, 0, 1))  # the shield on a grasshopper's neck


class Leaper(Crawler):
    """`kick` 1: the hind legs are stretched out behind, as in the moment after the leap."""
    def solve(self, c):
        k = c.get("kick", (0, 0, 0))[0]; out = super().solve(c)
        if k < 0.02: return out
        T, p = out["trunk"]; home = self.bones["trunk"][1]
        for s, x in (("L", 1), ("R", -1)):
            a, b = f"up2{s}", f"lo2{s}"; h, kn, ft = self.bones[a][1], self.bones[a][2], self.bones[b][2]; u, l = np.linalg.norm(kn - h), np.linalg.norm(ft - kn); hip = p + T @ (h - home); old = hip + out[a][0] @ (kn - h); end = old + out[b][0] @ (ft - kn); goal = end + (hip + T @ np.array((x * 0.06, 0.93 * (u + l), -0.12)) - end) * k; hint = T @ np.array((x * 0.3, 0.1, 1.0)); rest = R.unit(kn - (h + ft) / 2)
            knee, tip = self.reach(hip, goal, u, l, R.unit(hint)); out[a] = (R.frame(knee - hip, hint) @ R.frame(kn - h, rest).T, hip); out[b] = (R.frame(tip - knee, hint) @ R.frame(ft - kn, rest).T, knee)
        return out


def leapers(v):
    """Green grasshoppers the size of ponies. One click, and they are on top of you."""
    w = "abcd".index(v); mid, dark, pale = ((0x6a9a2c, 0x34541a, 0xc0cc70), (0x8a8430, 0x4a441a, 0xd0c080), (0x4f8a3a, 0x24481f, 0xa8c878), (0x7a9a2c, 0x3a541a, 0xc8cc70))[w]; a, b, c = shell(mid, 0.32), shell(dark, 0.3), shell(pale, 0.35); z = 0.52
    J = dict(trunk=(0, 0.0, z), waist=(0, 0.16, z), tail=(0, 0.86, z - 0.04), neck=(0, -0.26, z + 0.08), nose=(0, -0.50, z - 0.02), jaw=(0.034, -0.42, z - 0.06)); L = [((0.09, -0.18, z - 0.06), (0.27, -0.30, z + 0.02), (0.31, -0.46, 0.012)), ((0.10, -0.02, z - 0.07), (0.32, -0.02, z + 0.02), (0.42, -0.10, 0.012)), ((0.115, 0.14, z - 0.03), (0.25, 0.58, z + 0.50), (0.27, 0.72, 0.012))]
    f = Body(Leaper(J, L)); f.w = w; f.size = 1.02; body_ = [(0, 0.02, z), (0, 0.30, z + 0.02), (0, 0.60, z - 0.01), (0, 0.90, z - 0.06)]; o = f.on("trunk", clump(SADDLE, (0, 0, z), 0.01, (dark, mid, pale), 0.55, seed=w)); bristle(f, "trunk", o, dark, 0.016, 300)
    o = f.on("belly", rings(body_, [(0, 0.105), (0.25, 0.120), (0.6, 0.100), (0.9, 0.055), (1, 0.030)], [c, a], 9, seed=w)); wing = lambda x: loft([[V((x * (0.045 + 0.062 * math.sin(q)) * k, y, z + 0.115 * k + 0.055 * math.cos(q) * k + dz)) for q in np.linspace(-0.5, 2.3, 12)] + [V((x * (0.040 + 0.056 * math.sin(q)) * k, y, z + 0.108 * k + 0.050 * math.cos(q) * k + dz)) for q in np.linspace(2.3, -0.5, 12)] for y, k, dz in ((0.03, 0.9, 0), (0.20, 1.1, 0.0), (0.50, 1.05, -0.005), (0.80, 0.85, -0.02), (1.02, 0.35, -0.01))], b); f.on("belly", wing(1), wing(-1))
    root, hinge = bug_head(f, HOPPER, (0, -0.335, z + 0.045), (dark, mid, pale), 0.0115, 0x4a3018, w); jaws(f, hinge, 0.040, 0.012, 0.012, b, 1); feelers(f, root, ((0.05, -0.12, 0.10), (0.10, -0.26, 0.14), (0.14, -0.40, 0.10)), 0.0080, b); legs_of(f, L, a, [0.022, 0.023, 0.030], joint_=b)
    for s, x in (("L", 1), ("R", -1)): h, k = V((L[2][0][0] * x, *L[2][0][1:])), V((L[2][1][0] * x, *L[2][1][1:])); f.on(f"up2{s}", tube([h, h.lerp(k, 0.18), h.lerp(k, 0.42), h.lerp(k, 0.75), k], [0.040, (0.052, 0.080), (0.046, 0.070), (0.028, 0.036), 0.024], a, seg=22, side=(1, 0, 0)), [tube([h.lerp(k, q) + V((x * 0.040, 0.02, 0.055 * (1 - q))), h.lerp(k, q + 0.08) + V((x * 0.052, 0, 0)), h.lerp(k, q) + V((x * 0.040, -0.02, -0.055 * (1 - q)))], [0.004] * 3, b, seg=6) for q in np.linspace(0.12, 0.68, 8)], tube([h.lerp(k, 0.78), h.lerp(k, 0.90)], [0.031, 0.029], team_shell(), seg=16, round_ends=False), ball(k, 0.027, b))
    f.moves, f.guard = crawl(dict(tilt=(-4, 0, 0)), "leap", 0.29, 0.19, 1.0, -0.34); leap, go = f.moves["attack"], f.moves["walk"]; f.moves["walk"] = lambda t: (lambda c, up: moves.shift(c, trunk=(0, 0, 0.13 * up), tilt=(-9 * math.cos(6.283 * t), 0, 0)))(go(t), math.sin(3.1416 * t) ** 2); f.moves["attack"] = moves.amend(lambda t: {"kick": (0, 0, 0), **leap(t)}, {2: dict(trunk=(0, 0.20, -0.20), tilt=(-14, 0, 0)), 3: dict(kick=(1, 0, 0), claws=(0.3, 0, 0)), 4: dict(kick=(0.8, 0, 0))}); return falls(f, 1.0, -0.3)


def steam(hex, alpha, glow=0.0):
    """Hot breath one can see through, thinnest at its edge."""
    key = ("steam", hex, alpha, glow)
    if key not in kit._paints:
        t = kit.Nodes("steam"); o = t.out; kit._paints[key] = t.m; o.inputs["Base Color"].default_value = kit.rgb(hex); o.inputs["Roughness"].default_value = 1.0; w = t.node("ShaderNodeLayerWeight"); w.inputs[0].default_value = 0.5; t.link(t.math("MULTIPLY", t.math("SUBTRACT", 1.0, w.outputs["Facing"]), alpha), o.inputs["Alpha"])
        if glow: o.inputs["Emission Color"].default_value = kit.rgb(hex); o.inputs["Emission Strength"].default_value = glow
    return kit._paints[key]


def bombardiers(v):
    """Beetles that mix two things in the belly that should never meet."""
    w = "abcd".index(v); z = 0.40; J = dict(trunk=(0, -0.06, z), waist=(0, 0.06, z), tail=(0, 0.72, z), neck=(0, -0.24, z + 0.02), nose=(0, -0.50, z - 0.04), jaw=(0.045, -0.42, z - 0.05)); L = [((0.13, -0.16, z - 0.09), (0.36, -0.30, z + 0.04), (0.44, -0.46, 0.012)), ((0.16, 0.02, z - 0.10), (0.44, 0.00, z + 0.05), (0.56, -0.03, 0.012)), ((0.15, 0.20, z - 0.09), (0.40, 0.34, z + 0.06), (0.50, 0.56, 0.012))]
    f = Body(Crawler(J, L)); f.w = w; f.size = 1.28; g = f.rig; rust, blue = shell(0xb0501c, 0.25), shell((0x1f3a4a, 0x2a2e4a, 0x1f4a3e, 0x1f3a4a)[w], 0.16); black = shell(0x15110f); o = f.on("trunk", clump(dict(add=(((0, -12, 2.4), (17.0, 11.5, 9.4)), ((0, 5, -3.0), (19.5, 17, 9.4)), ((9, -14, -5), (5, 5, 5)), ((11, 2, -6), (5, 5, 5)), ((10, 17, -6), (5, 5, 5))), limbs=(([(10.5, -21.5, 1.5), (16.0, -15, 2.0), (17.2, -8, 1.6), (13.5, -1.6, 1.8)], (1.0, 1.2, 1.2, 0.8)),), cut=(([(0, -27, 1), (0, -22.6, 1)], (7, 5), 2.0),), k=2.2, lines=(([(0, -22, 10), (0, -2, 11)], 0.5, 0.8), ([(6, -4.6, 10), (8, -2.6, 8.4)], 1.0, 1.0)), dark=(((0, 6, -4), (24, 10, 8)),), mark=lambda M: np.clip((-1.5 - M[:, 1]) * 0.8, 0, 1) * np.clip((M[:, 2] - 1.5) * 0.8, 0, 1)), (0, 0, z), 0.01, (0x15110f, 0x5a2a14, 0xc07038), 0.6, seed=w)); bristle(f, "trunk", o, 0x4a3018, 0.018, 300)
    f.on("belly", rings([(0, 0.05, z - 0.02), (0, 0.35, z - 0.005), (0, 0.62, z - 0.03), (0, 0.80, z - 0.05)], [(0, 0.18), (0.4, 0.225), (0.75, 0.175), (1, 0.07)], [rust, black], 6, flat=0.72)); beetle_shell(f, z + 0.005, 0.60, 0.268, 0.215, blue, 0.05, trim=team_shell(), band=(11, 17)); nozzle = tube([(0, 0.76, z - 0.05), (0, 0.86, z - 0.04), (0, 0.92, z - 0.035)], [0.056, 0.042, 0.052], paint(0x7a4a22, metal=True, rough=0.4), seg=18, round_ends=False); f.on("belly", nozzle, ball((0, 0.915, z - 0.035), (0.036, 0.008, 0.036), paint(0xff8a20, glow=3.0)))
    hot, smoke = steam(0xffa040, 0.55, 2.5), steam(0xe0dccc, 0.24); g.spit((0, 0.95, z - 0.03), "belly"); f.on("load", tube([(0, 0.92, z - 0.03), (0, 1.12, z - 0.01), (0.01, 1.34, z + 0.02)], [0.024, 0.060, 0.030], hot, seg=16), [ball((0.10 * math.sin(i * 2.4) * (0.4 + 0.1 * i), 1.00 + 0.060 * i, z + 0.02 + 0.07 * math.cos(i * 1.8) + 0.012 * i), 0.050 + 0.007 * i, smoke) for i in range(9)])
    root, hinge = bug_head(f, GROUND, (0, -0.340, z), (0x15110f, 0x9a4418, 0xd08040), 0.0115, 0x1c120e, w); jaws(f, hinge, 0.11, 0.026, 0.017, black, 2); feelers(f, root, ((0.08, -0.08, 0.06), (0.15, -0.20, 0.08), (0.20, -0.32, 0.04)), 0.0100, rust); legs_of(f, L, rust, 0.030, joint_=black); f.moves, f.guard = crawl({}, "spray", 0.12, 0.07, 0.9, -0.12); return falls(f, 0.9, -0.16, True)


def brood_mother(v):
    """Pale, huge and gentle with her own. She hums, and the wounded stand up."""
    w = "abcd".index(v); z = 0.62; J = dict(trunk=(0, -0.24, z), waist=(0, -0.06, z - 0.02), tail=(0, 1.0, 0.36), neck=(0, -0.44, z + 0.14), nose=(0, -0.74, z + 0.08), jaw=(0.050, -0.66, z + 0.05), shoulder=(0.12, -0.38, z + 0.04), elbow=(0.36, -0.40, z + 0.12), wrist=(0.28, -0.70, z + 0.02), tip=(0.26, -0.84, z - 0.02)); L = [((0.13, -0.28, z - 0.08), (0.40, -0.46, z - 0.02), (0.58, -0.76, 0.012)), ((0.14, -0.16, z - 0.09), (0.50, -0.14, z + 0.00), (0.80, -0.16, 0.012)), ((0.12, -0.06, z - 0.08), (0.52, 0.22, z - 0.02), (0.80, 0.42, 0.012))]
    f = Body(Crawler(J, L)); f.w = w; f.size = 1.62; g = f.rig; ivory, gold_, dark = shell((0xe0cfa8, 0xd8c8b8)[w % 2], 0.30), shell(0x8a5c28, 0.5), shell(0x4a2a14, 0.4); milk = paint(0xffffff, kind="skin", tint=True, rough=0.58, grain=0.9)
    def sac(P):
        M = mirror(P); d = egg(M, (0, 46, 46), (38, 58, 34)); d = melt(d, egg(M, (0, 0, 56), (18, 18, 17)), 10); d = melt(d, egg(M, (0, 98, 30), (13, 14, 12)), 14); s = P[:, 1] - 0.22 * P[:, 2]; return np.maximum(d + 1.5 * np.exp(-((((s / 14.5) % 1) - 0.5) / 0.14) ** 2) + 0.35 * np.sin(P[:, 0] * 0.35 + 1) * np.sin(P[:, 1] * 0.3), 1.5 - P[:, 2])
    V_, F_, _ = sculpt(sac, (-44, -22, 0), (44, 116, 86), 1.3 if kit.fine else 2.2, "broodsac"); s = V_[:, 1] - 0.22 * V_[:, 2]; band = np.exp(-((((s / 14.5) % 1) - 0.5) / 0.20) ** 2)[:, None]; glowy = linear(0xf0dcc0) + (linear(0xc88a60) - linear(0xf0dcc0)) * band * 0.8; f.on("belly", solid(V_ * 0.01, F_, milk, tint=np.clip(glowy * (0.86 + 0.16 * mottle(V_, 9, 3) + 0.10 * mottle(V_, 3, 4))[:, None] * np.where(np.abs(mottle(V_, 13, 7)) < 0.045, 0.80, 1.0)[:, None], 0, 1)))
    for i in range(5): y = 0.12 + 0.145 * i; r = math.sqrt(max(0, 1 - ((y - 0.44) / 0.60) ** 2)); f.on("belly", loft([[V((math.sin(q) * (0.385 * r + e), y + dy - 0.03 * math.cos(q), 0.46 + math.cos(q) * (0.350 * r + e))) for q in np.linspace(-0.85, 0.85, 24)] for dy, e in ((-0.050, 0.0), (-0.045, 0.012), (0.045, 0.014), (0.052, 0.0))], team_shell() if i in (1, 3) else gold_))
    o = f.on("trunk", clump(dict(add=(((0, -30, 5.0), (13.6, 14, 13.6)), ((0, -14, 3.0), (11.4, 12, 11.4)), ((5, -22, -3), (6.5, 14, 6.0)), ((10.0, -36, 3.5), (4.4, 4.4, 4.6)), ((10.4, -28, -6), (4.8, 4.8, 5)), ((11, -16, -7), (4.8, 4.8, 5)), ((10, -6, -6), (4.8, 4.8, 5))), limbs=(([(0, -40, 10), (0, -48, 15)], (6.4, 5.2)), ([(0, -30, 18.0), (0, -16, 14.5)], (1.6, 1.2))), k=2.6, seams=(((0, -20.5, 4), (0, 1, -0.2)), ((0, -8, 3), (0, 1, 0.2))), lines=(([(13, -36, -1), (12, -20, -2), (10.6, -6, -1)], 0.5, 0.8),), dark=(((0, -2, 0), (12, 5, 12)), ((8, -20, -8), (6, 26, 5))), pale=(((0, -44, 12), (7, 5, 7)),), mark=painted(-43, -21.5, 5.0)), (0, 0, z), 0.01, (0x5a3418, 0xb07c30, 0xe0cfa8), 0.6, seed=w)); bristle(f, "trunk", o, 0xc8a060, 0.034, 900, lift=0.6)
    root, hinge = bug_head(f, {**ANT, "limbs": tuple(([(x, y0, 5.0), (x * 1.25, y0 + 0.6, 10.0), (x * 1.55, y0 + 2.6, l)], (1.9, 1.4, 0.5)) for x, y0, l in ((1.9, -1.0, 10.6), (4.8, 1.0, 10.0))), "eyes": (((7.7, -2.2, 2.4), (2.5, 4.4, 3.7)),)}, (0, -0.570, z + 0.160), (0x4a2a14, (0x9a6c34, 0x8a5a3a)[w % 2], 0xc8a068), 0.0125, 0x2a0c08, w, h=0.4); f.on("muzzle", tube([(0, -0.40, z + 0.11), (0, -0.48, z + 0.15)], [0.055, 0.050], dark, seg=16)); jaws(f, hinge, 0.105, 0.034, 0.022, dark, 3, 0.6); feelers(f, root, ((0.10, -0.08, 0.20), (0.18, -0.22, 0.24), (0.22, -0.38, 0.14)), 0.012, gold_); legs_of(f, L, gold_, 0.050, joint_=dark)
    for s_, x in (("L", 1), ("R", -1)): S, E, W, T = (V(J[n]) for n in ("shoulder", "elbow", "wrist", "tip")); [setattr(p, "x", p.x * x) for p in (S, E, W, T)]; f.on(f"arm{s_}", tube([S, S.lerp(E, 0.5), E], [0.034, 0.031, 0.022], gold_, seg=12), ball(E, 0.026, dark)); f.on(f"fore{s_}", tube([E, E.lerp(W, 0.5), W], [0.022, 0.020, 0.013], gold_, seg=12)); f.on(f"hand{s_}", tube([W, W.lerp(T, 0.5), T], [0.012, 0.010, 0.007], dark, seg=10), [spike(T, (x * 0.45 * k, -1, -0.5), 0.045, 0.006, dark) for k in (-1, 1)], [spike(W.lerp(T, q), (0, -0.3, -1), 0.030, 0.004, dark) for q in (0.2, 0.5)])
    amber = steam(0xffc050, 0.75, 1.8); g.spit((0, -0.86, z + 0.10)); c = V((0, -0.92, z + 0.12)); rnd = random.Random(6); f.on("load", ball(c, 0.050, amber), ball(c, 0.090, steam(0xffc050, 0.30, 0.8)), [ball(c + V((rnd.gauss(0, 0.085), rnd.gauss(0, 0.07), rnd.gauss(0.03, 0.09))), rnd.uniform(0.004, 0.013), amber) for _ in range(40)])
    f.moves, f.guard = crawl(dict(handR=(-0.28, -0.70, z + 0.02), handL=(0.28, -0.70, z + 0.02), haftR=(0.1, -1, -0.2), haftL=(-0.1, -1, -0.2), elbowR=(-1, 0, 0.6), elbowL=(1, 0, 0.6)), "cast", 0.13, 0.11, 1.2, -0.26, 0.9); step = f.moves["walk"]; f.moves["walk"] = lambda t: moves.shift(step(t), fan=(3 * math.sin(4 * math.pi * t), 0, 7 * math.sin(2 * math.pi * t)), trunk=(0.03 * math.sin(2 * math.pi * t), 0, 0.02 * math.sin(4 * math.pi * t))); f.moves["attack"] = moves.amend(f.moves["attack"], {1: dict(trunk=(0, 0.06, -0.10), tilt=(6, 0, 0), crane=(14, 0, 0)), 2: dict(trunk=(0, 0.14, 0.14), tilt=(-26, 0, 0), crane=(-30, 0, 0), fan=(24, 0, 0), hoofFL=(0, -0.06, 0.16)), 3: dict(trunk=(0, 0.14, 0.18), tilt=(-32, 0, 0), crane=(-36, 0, 0), fan=(30, 0, 0), bite=(30, 0, 0), hoofFL=(0, -0.08, 0.20)), 4: dict(trunk=(0, -0.26, -0.16), tilt=(16, 0, 0), crane=(26, 0, 0), fan=(-14, 0, 0), bite=(44, 0, 0), hoofFL=(0, -0.16, 0)), 5: dict(trunk=(0, -0.28, -0.18), tilt=(18, 0, 0), crane=(30, 0, 0), fan=(-15, 0, 0), bite=(40, 0, 0), hoofFL=(0, -0.16, 0))}); return falls(f, 1.0, -0.38)


def eye_ball_(c, r):
    """A black, wet spider's eye in a pale rim."""
    c = V(c); u = V((c.x * 3.2, -1, 0.15)).normalized(); return [ball(c, r, paint(0x0a0708, kind="wet")), aim(tube([(r * 0.93 * math.cos(q), r * 0.93 * math.sin(q), 0) for q in np.linspace(0, 6.283, 20)], [r * 0.16] * 20, shell(0x5a4838), seg=6, n=1), c + u * r * 0.25, tuple(u))]


def web_spinners(v):
    """Not insects, they will tell you. They came for the food and stayed for the company."""
    w = "abcd".index(v); dark, mid, hair_ = ((0x2a221c, 0x4a3a2c, 0x7a6248), (0x1c1a1e, 0x34303a, 0x5a5464), (0x3a2a18, 0x6a4c28, 0xa07c48), (0x2a221c, 0x4a3a2c, 0x7a6248))[w]; z = 0.40; J = dict(trunk=(0, -0.04, z), waist=(0, 0.10, z + 0.02), tail=(0, 0.62, z + 0.10), neck=(0, -0.20, z + 0.02), nose=(0, -0.40, z - 0.05), jaw=(0.040, -0.26, z - 0.02)); a, b = shell(dark, 0.4), shell(mid, 0.45)
    L = [((0.10, -0.14, z - 0.01), (0.34, -0.52, z + 0.32), (0.44, -0.86, 0.012)), ((0.12, -0.06, z - 0.01), (0.50, -0.24, z + 0.32), (0.78, -0.40, 0.012)), ((0.12, 0.02, z - 0.01), (0.50, 0.14, z + 0.32), (0.80, 0.28, 0.012)), ((0.10, 0.09, z - 0.01), (0.36, 0.46, z + 0.34), (0.50, 0.84, 0.012))]
    f = Body(Crawler(J, L)); f.w = w; f.size = 0.98; g = f.rig; o = f.on("trunk", clump(dict(add=(((0, -4, 2.0), (14.4, 15, 8.0)), ((0, -16, 3.4), (8.6, 7.0, 7.4)), ((0, -4, -4), (10, 15, 5.0)), ((10, -13, -1), (4, 4, 4)), ((12, -6, -1), (4, 4, 4)), ((12, 2, -1), (4, 4, 4)), ((10, 9, -1), (4, 4, 4))), k=2.4, lines=(([(0, 0, 9), (0, 6, 8)], 0.8, 1.0), ([(2, 0, 9), (12, -11, 4)], 0.9, 0.7), ([(2, 1, 9), (13, -3, 3)], 0.9, 0.7), ([(2, 2.5, 9), (12, 5, 3)], 0.9, 0.7)), pale=(((0, -14, 9), (2.0, 9, 4)), ((13, -2, 1), (3, 14, 4))), dark=(((6, -4, 9), (4, 10, 5)),), mark=lambda M: np.clip((M[:, 2] - 4.5) * 0.7, 0, 1) * np.clip(1.4 - 0.75 * np.abs(np.abs(M[:, 0] - 5.4) - 0.0), 0, 1) * np.clip((9 - M[:, 1]) * 0.5, 0, 1)), (0, 0, z), 0.01, (dark, mid, hair_), 0.55, seed=w)); fuzz(f, "trunk", o, hair_, 0.036, 11000); belly = f.on("belly", clump(dict(add=(((0, 36, 11.5), (21.0, 26.5, 19.6)), ((0, 20, 13), (14, 12, 14)), ((0, 58, 6), (6, 6, 5))), limbs=(([(0, 7, 2), (0, 16, 5)], (3.2, 4.0)), ([(1.8, 60, 5.6), (3.4, 67, 5.0)], (1.8, 0.8))), lines=(([(3.4, 26, 30), (3.6, 27, 30)], 0.7, 0.8), ([(3.0, 38, 31), (3.2, 39, 31)], 0.7, 0.8)), dark=(((0, 40, 0), (16, 26, 8)),), pale=(((17, 30, 16), (5, 5, 6)), ((16, 44, 16), (5, 5, 6)), ((9, 55, 18), (5, 4, 6))), mark=lambda M: np.clip((np.interp(M[:, 1], (14, 24, 32, 43, 58), (0, 17.0, 12.0, 18.0, 0)) - np.abs(M[:, 0])) * 0.9, 0, 1) * np.clip((M[:, 2] - 14) * 0.5, 0, 1)), (0, 0, z), 0.01, (dark, mid, hair_), 0.7, seed=w + 4)); fuzz(f, "belly", belly, hair_, 0.034, 14000, lambda p, n: (np.hypot(p[:, 0], (p[:, 1] - 0.36) * 0.62) > 0.125) + 0.06, 2)
    o = f.on("muzzle", clump(dict(add=(((0, -21.5, 3.6), (9.0, 7.0, 7.0)), ((0, -24.6, 8.0), (6.4, 3.6, 3.6)), ((3.4, -25.6, 0.5), (3.6, 3.0, 3.6))), k=1.8, lines=(([(0, -28, 3), (0, -27, 9)], 0.3, 0.4),), pale=(((0, -28, 3.6), (8, 2.2, 1.6)),)), (0, 0, z), 0.01, (dark, mid, hair_), 0.4, seed=w)); fuzz(f, "muzzle", o, hair_, 0.018, 2600, lambda p, n: (p[:, 2] < z + 0.045) + 0.12, 5); shine = eye_ball_; [f.on("muzzle", shine((x * q, y, z + u), r)) for q, y, u, r in ((0.031, -0.268, 0.068, 0.027), (0.076, -0.246, 0.066, 0.019), (0.027, -0.258, 0.112, 0.014), (0.062, -0.232, 0.106, 0.013)) for x in (-1, 1)]
    for s, x in (("L", 1), ("R", -1)): f.on(f"jaw{s}", tube([(x * 0.038, -0.255, z + 0.01), (x * 0.044, -0.300, z - 0.04), (x * 0.038, -0.300, z - 0.10)], [0.034, 0.036, 0.022], a, seg=14), tube([(x * 0.038, -0.300, z - 0.10), (x * 0.040, -0.312, z - 0.15), (x * 0.014, -0.292, z - 0.19)], [0.015, 0.010, 0.001], shell(0x6a1810), seg=10)); fuzz(f, f"jaw{s}", f.ties[-2][0], hair_, 0.018, 900); palp = f.on("muzzle", tube([(x * 0.075, -0.24, z + 0.0), (x * 0.12, -0.33, z + 0.06), (x * 0.13, -0.40, z + 0.01), (x * 0.115, -0.43, z - 0.07)], [0.017, 0.019, 0.015, 0.008], b, seg=12)); fuzz(f, "muzzle", palp, hair_, 0.026, 1500)
    face_at((0, -0.24, z + 0.02), 0.17); silk = steam(0xf4f2ea, 0.95); g.spit((0, -0.34, z)); f.on("load", [tube([(0.02 * math.sin(i), -0.32, z), (0.05 * math.sin(i * 1.7), -0.62, z + 0.05 + 0.02 * i), (0.11 * math.sin(i * 2.3), -0.96, z + 0.03 + 0.03 * math.cos(i * 2))], [0.003, 0.0035, 0.001], silk, seg=6) for i in range(22)], [ball((0.09 * math.sin(i * 2.3), -0.62 - 0.016 * i, z + 0.07 + 0.05 * math.cos(i * 1.9)), 0.007, silk) for i in range(20)]); legs_of(f, L, b, 0.036, joint_=a, hair_=hair_, hairy=2); f.moves, f.guard = crawl({}, "spit", 0.24, 0.18, 1.0, -0.18); f.moves["attack"] = moves.amend(f.moves["attack"], {1: dict(trunk=(0, 0.12, -0.12), tilt=(7, 0, 0)), 2: dict(trunk=(0, 0.18, 0.12), tilt=(-26, 0, 0), hoofFL=(0, -0.10, 0.40)), 3: dict(trunk=(0, 0.20, 0.17), tilt=(-32, 0, 0), hoofFL=(0, -0.16, 0.50)), 4: dict(trunk=(0, -0.24, -0.04), tilt=(6, 0, 0), hoofFL=(0, -0.26, 0)), 5: dict(trunk=(0, -0.28, -0.10), tilt=(9, 0, 0), hoofFL=(0, -0.26, 0))}); return f


def swarm(a, b, c, look=(0.0, -0.1, 0.52), lens=108, **k): return {"team": CARD, "lens": lens, "look": look, "from": (0.0, -6.8, 2.9), "close": 0.115, "who": [("a", {"crane": (4, 0, 10), "tilt": (-10, 0, 0), **a}, 26, (0.0, -0.45, 0)), ("b", {"crane": (14, 0, -24), "tilt": (4, 0, 0), "bite": (30, 0, 0), "hoofFR": (0, -0.12, 0), **b}, -32, (-0.64, 0.85, 0)), ("c", {"crane": (-10, 0, 20), "tilt": (-17, 0, 0), "trunk": (0, 0, 0.05), "hoofFL": (0, -0.12, 0.24), **c}, 34, (0.62, 1.10, 0))], **k}
drones.card = swarm(dict(bite=(20, 0, 0)), {}, {}, close=0.102); soldier_ants.card = swarm(dict(bite=(26, 0, 0)), {}, {}, close=0.155); acid_ants.card = swarm(dict(fan=(40, 0, 0), bite=(14, 0, 0)), {}, {}, look=(0.0, -0.1, 0.60), close=0.102); long_stingers.card = {**swarm({}, {}, {}, look=(0.0, -0.1, 0.72), lens=112, close=0.140), "who": [("a", dict(crane=(4, 0, 10), tilt=(-6, 0, 0)), 26, (0.0, -0.45, 0)), ("b", dict(crane=(10, 0, -20), bite=(30, 0, 0)), -26, (-0.84, 1.15, 0)), ("c", dict(crane=(-6, 0, 16), tilt=(-10, 0, 0)), 40, (0.80, 1.35, 0))]}; leapers.card = swarm({}, {}, {}, look=(0.05, 0, 0.66), lens=92, close=0.118, who=[("a", dict(crane=(4, 0, 10), tilt=(-10, 0, 0)), 30, (0.05, -0.45, 0)), ("b", dict(crane=(0, 0, -6), tilt=(-6, 0, 0)), -26, (-0.62, 0.70, 0)), ("c", dict(tilt=(-6, 0, 0)), 44, (0.70, 0.98, 0))]); bombardiers.card = swarm({}, {}, {}, look=(0.0, 0, 0.60), lens=84); web_spinners.card = swarm({}, {}, {}, look=(0.0, 0.1, 0.50), lens=76, close=0, who=[("a", dict(crane=(4, 0, 10), tilt=(-10, 0, 0)), 24, (-0.10, -0.45, 0)), ("b", dict(tilt=(-6, 0, 0)), -30, (-0.95, 1.15, 0)), ("c", dict(tilt=(-6, 0, 0)), 34, (1.00, 1.25, 0))])
brood_mother.card = {**swarm({}, {}, {}), "lens": 64, "look": (0.0, 0, 0.92), "from": (0.0, -8.0, 2.2), "close": 0.138, "who": [("a", dict(crane=(4, 0, 10)), 40, (0.0, 0, 0))]}
UNITS = (drones, long_stingers, acid_ants, leapers, bombardiers, brood_mother, soldier_ants, web_spinners)
