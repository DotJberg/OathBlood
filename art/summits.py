"""The mountain elves, the second eight: twin swords from above, long pikes, one great bow, griffons, a bronze crossbow, white cats, monks and a cliff with a face."""
from highlands import *
from highlands import face, cloths, cap, brass
from kingdom import two, big_bow, great_bolt, carry
from flyers import feather, plumage, feathered_wings, eagle_face
from mounts import *
from mounts import soar
from prowlers import CAT_J, quadruped
from beasts import animal, head
from horde import GIANT
from kinfolk import wound
from rig import Winged, Steed, Mounted, Crewed, Body, Biped
from people import normals
import engines, clay

FLAGS = (None, 0xf0ece0, 0xd9a832, 0xb8402c, 0x4f8f5a)


def flag_line(a, b, n=7, sag=0.10, size=0.075, seed=0, wind=(0, 0.35, 0)):
    """Prayer flags on a cord, every other one in the side's colour."""
    a, b = V(a), V(b); rnd = random.Random(seed); at = lambda t: a.lerp(b, t) - V((0, 0, sag * 4 * t * (1 - t))); out = [tube([at(t) for t in np.linspace(0, 1, 12)], [0.0045] * 12, paint(0xd8cfb8), seg=6, n=1)]; along = (b - a).normalized()
    for i in range(n):
        t0 = (i + 0.12) / n; t1 = (i + 0.88) / n; l = size * rnd.uniform(1.1, 1.5); w = V(wind) * size * rnd.uniform(0.6, 1.4); rows = [[at(t0 + (t1 - t0) * u) + V((0, 0, -l * v)) + w * v * (1 + 0.5 * math.sin(3 * u + i)) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 5)]; hexes = paint(TEAM) if i % 2 == 0 else paint(FLAGS[1 + (i // 2) % 4]); o = mesh([p for r in rows for p in r], [(j * 5 + k, j * 5 + k + 1, j * 5 + k + 6, j * 5 + k + 5) for j in range(4) for k in range(4)], hexes); o.modifiers.new("t", "SOLIDIFY").thickness = 0.006; out.append(o)
    return out


def leaf_sword(length=0.62):
    """A bronze leaf blade, wide past the middle."""
    m = bronze(); return [plate([(0, 0.07 + length), (0.026, 0.07 + length * 0.82), (0.036, 0.07 + length * 0.60), (0.026, 0.07 + length * 0.25), (0.022, 0.07), (-0.022, 0.07), (-0.026, 0.07 + length * 0.25), (-0.036, 0.07 + length * 0.60), (-0.026, 0.07 + length * 0.82)], 0.013, m, 0.005), tube([(0, 0, 0.07), (0, 0, 0.07 + length * 0.9)], [(0.006, 0.010), (0.003, 0.008)], brass(), seg=8, n=1), tube([(-0.065, 0, 0.062), (0, 0, 0.055), (0.065, 0, 0.062)], [0.012, 0.016, 0.012], brass(), seg=10), tube([(0, 0, 0.055), (0, 0, -0.07)], [0.014, 0.014], leather(0x5a3a22), seg=12), ball((0, 0, -0.082), 0.022, brass())]


REST = dict(holdR=(0, 0, 0), handR=(-0.32, -0.10, 1.00), haftR=(0, -1, 0.1), elbowR=(-1, 0.6, -0.2))  # nobody holds a great bow drawn: the hand is off the string


def swoop(guard, reach=1.0):
    """A jump far above the ground, and down with both swords."""
    r = reach; air = dict(footL=(0.06, -0.16, 0.80), footR=(-0.06, 0.26, 0.64), stepL=(24, 0, 0), stepR=(58, 0, 0), kneeL=(0.6, -1, 0), kneeR=(-0.6, -1, 0)); up = dict(handR=(-0.34, 0.02, 1.70), haftR=(-0.3, 0.7, 0.5), handL=(0.34, 0.02, 1.70), haftL=(0.3, 0.7, 0.5), elbowR=(-1, 0.2, 0.3), elbowL=(1, 0.2, 0.3)); down = dict(handR=(-0.30, -0.56, 1.02), haftR=(-0.2, -1, -0.5), handL=(0.30, -0.56, 1.02), haftL=(0.2, -1, -0.5), elbowR=(-1, 0.2, 0.2), elbowL=(1, 0.2, 0.2))
    return moves.keys(guard, (0, {}), (1 / 8, dict(root=(0, 0.04, -0.26), spine=(26, 0, 0), head=(-20, 0, 0), handR=(-0.42, 0.20, 0.90), haftR=(-0.2, 0.9, -0.2), handL=(0.42, 0.20, 0.90), haftL=(0.2, 0.9, -0.2))), (2 / 8, {**air, **up, "root": (0, -0.06, 0.43), "spine": (-14, 0, 0), "head": (14, 0, 0)}), (3 / 8, {**air, **up, "root": (0, -0.24 * r, 0.48), "spine": (4, 0, 0), "head": (12, 0, 0), "footL": (0.05, -0.46 * r, 0.70), "footR": (-0.05, 0.06, 0.74)}), (4 / 8, {**down, "root": (0, -0.42 * r, -0.10), "spine": (26, 0, 0), "head": (-16, 0, 0), "footL": (0.05, -0.58 * r, 0), "footR": (-0.05, -0.22, 0.04), "stepR": (24, 0, 0)}), (5 / 8, dict(root=(0, -0.42 * r, -0.30), spine=(36, 0, 0), head=(-26, 0, 0), footL=(0.05, -0.58 * r, 0), footR=(-0.05, -0.16, 0.05), stepR=(34, 0, 0), handR=(-0.42, -0.46, 0.66), haftR=(-0.5, -0.8, -0.3), handL=(0.42, -0.46, 0.66), haftL=(0.5, -0.8, -0.3))), (6 / 8, dict(root=(0, -0.24 * r, -0.12), spine=(18, 0, 0), footL=(0, -0.36 * r, 0), footR=(0, -0.10, 0.03))), (7 / 8, dict(root=(0, -0.08, -0.04), footL=(0, -0.10, 0.03))), (1, {}))


def wind_blades(v):
    """They jump from a height that should kill them and land with both swords out."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.74)); g = f.rig; k = (1, 3, 2, 0)[w]; wool_legs(f, w, 18); coat(f, paint((0xd2cab6, 0xb8ad98, 0xddd6c4, 0xa39a86)[w]), 0.76, 0.95, 5 + w, stripe=0.04); f.skin(["spine", "chest"], *[tube([(x * 0.13, -0.10, 1.42), (x * 0.03, -0.185, 1.24), (-x * 0.13, -0.15, 1.05), (-x * 0.18, 0.02, 1.03), (-x * 0.10, 0.16, 1.14), (x * 0.05, 0.17, 1.33), (x * 0.13, 0.08, 1.44), (x * 0.13, -0.10, 1.42)], [(0.007, 0.022)] * 8, leather(0x5a3a22), seg=8, n=5, side=(0, 0, 1)) for x in (-1, 1)]); f.skin(["pelvis", "spine"], *belt(1.005, 0.172, 0.140, leather(0x5a3a22)))
    sleeves(f, paint(0xc9bfa8), 0.88, glove=leather(0x6a4a30)); [f.on(f"fore{s}", bracer(g, s, bronze(), (0.056, 0.045), (0.35, 0.92), brass())) for s in "LR"]
    for x in (-1, 1):  # two long scarf ends to fall behind them, each in two parts so that they bend
        a = V((x * 0.10, 0.13, 1.42)); m = a + V((x * 0.05, 0.13, -0.24)); e = m + V((x * 0.05, 0.08, -0.30)); g.hang(f"tail{x}", "chest", tuple(a), tuple(m), 60, 9.0, 0.15, limit=70); g.hang(f"end{x}", f"tail{x}", tuple(m), tuple(e), 34, 6.0, 0.15, limit=45)
        f.by(lambda P, x=x, a=np.array(a), l=(m - a).length: (lambda d: (lambda q, r_: {"chest": 1 - q, f"tail{x}": q * (1 - r_), f"end{x}": q * r_})(np.clip(d / (0.4 * l), 0, 1), np.clip((d - 0.7 * l) / (0.6 * l), 0, 1)))(np.linalg.norm(P - a, axis=1)), sash([a, a.lerp(m, 0.5) + V((0.015, 0.02, 0)), m, m.lerp(e, 0.5) - V((0.02, 0, 0)), e], 0.044, paint(TEAM), w + x, 3, side=(1, 0, 0)))
    scarf(f, paint(TEAM), (0.112, 0.102), 1.455, w, tail=0); [f.on(f"hand{s}", held(g, s, leaf_sword(), 1.05)) for s in "LR"]; h = face(f, k, 0.30, True); f.on("head", h.add(tube([(7.9 * math.cos(q), 0.6 + 9.6 * math.sin(q), 5.4 - 0.5 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(1.2, 0.35)] * 40, bronze(), seg=8, n=1, side=(0, 0, 1)), [plumage([(feather((x * 8.0, 2, 6), (x * 0.5, 0.9, 0.6 + 0.3 * i), (x, 0, 0), 11 + 2 * i, 1.3, None, 0.1), 0xf0ece0) for i in range(3)], paint(0xffffff, kind="feather", tint=True), tips=0x3a3a40) for x in (-1, 1)])); f.trail = blade_line(g, "R", 0.14, 0.66)
    guard = dict(STAND, spine=(8, 0, -8), hips=(0, 0, -14), root=(0, 0, -0.07), handR=(-0.42, -0.24, 1.02), haftR=(-0.95, -0.25, 0.4), handL=(0.40, -0.28, 1.10), haftL=(0.9, -0.3, 0.35), footR=(-0.05, 0.14, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -5), handR=(-0.44, 0.06, 1.00), handL=(0.44, 0.06, 1.00), haftR=(-0.4, 0.7, 0.3), haftL=(0.4, 0.7, 0.3)), swoop(guard), 0.36, 0.18, 14.0)


def summit_pikes(v):
    """Long pikes and heavy sheepskin. Below them is snow, behind them is home."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.54)); g = f.rig; k = (0, 2, 3, 1)[w]; wool_legs(f, w); fleece(f, w, 0.56, 1.14, 5 + w, 0.060, plated=True); cloths(f, w, 0.085, 0.42, 0.055); f.skin(["spine", "chest"], place(cuirass(bronze(), brass()), (0, -0.004, -0.088), size=1.115)); sleeves(f, paint(TEAM), 1.10, glove=leather(0x5a4028)); cuffs(f, 1.15); collar(f, r=0.062, long=0.13); h = face(f, k, 0.16, w % 2 == 0); f.on("head", h.add(shaggy(((WOOL[w], 0xb8ad96) if w != 1 else (0x7a6a56, 0x5a4c3e)), 0.86)))
    L = 2.8; b = L * 0.60; pike = [tube([(0, 0, -L * 0.36), (0, 0, b)], [0.019, 0.0155], paint(0x8a6a42, kind="leather", grain=0.8), seg=12), plate([(0, b + 0.34), (0.020, b + 0.24), (0.034, b + 0.12), (0.014, b + 0.02), (-0.014, b + 0.02), (-0.034, b + 0.12), (-0.020, b + 0.24)], 0.016, bronze(), 0.006), tube([(0, 0, b - 0.12), (0, 0, b + 0.06)], [0.022, 0.018], bronze(), seg=12), plate([(-0.10, b - 0.05), (-0.02, b - 0.02), (0.02, b - 0.02), (0.10, b - 0.05), (0.02, b - 0.07), (-0.02, b - 0.07)], 0.012, bronze(), 0.004), [tube([(0, 0.01, b - 0.13), (0.03 * x, 0.05, b - 0.26), (0.05 * x, 0.04, b - 0.42)], [(0.005, 0.016), (0.005, 0.026), (0.004, 0.018)], paint(TEAM), seg=8) for x in (-1, 1)]]
    f.on("handR", held(g, "R", R.flat(pike), 1.15, slide=-0.85 if kit.fine and w == 0 else 0.0)); f.trail = blade_line(g, "R", 1.30, 1.98, 1.15); f.thrusts = True; guard = two(dict(STAND, handR=(-0.32, -0.14, 1.10), haftR=(0.05, -1, 0.18), elbowR=(-1, 0.6, 0), elbowL=(1, 0.2, -0.6), spine=(5, 0, -8), head=(0, 0, 12)), 0.38); f = wild(f, guard, dict(guard, hips=(0, 0, -6), haftR=(0.05, -0.20, 1)), moves.thrust(guard, 1.05), 0.24, 0.12, 6.0); f.moves["die"] = moves.die(guard, way=0); return f


class Strung(Crewed):
    """A great bow whose string is drawn by hand: the second number of `load` says how far, 1 is all the way."""
    def solve(self, c):
        c = {**R.STAND, **c}; back = self.slack * (1 - c["load"][1]) * (c["load"][0] > 0.5)
        if any(c["holdR"]): c["holdR"] = tuple(np.array(c["holdR"]) - (0, back, 0))
        out = super().solve(c); M = out["beam"][0]
        if back: out["snap"] = (M, out["snap"][1] - M @ (0, back, 0)); out["load"] = (out["load"][0], out["load"][1] - M @ (0, back, 0))
        return out


def far_shots(v):
    """Two archers, one bow on a stand, and a patience that worries their friends."""
    w = "abcd".index(v); shooter = w % 2 == 0; k = (3, 2, 1, 0)[w]; J = dict(pivot=(0, 0.0, 1.16), post=(0, 0.0, 0.60), load=(0, -0.2, 1.22)); f = person(ELF, (1.00, 0.68), rig=Strung(ELF, J, {}) if shooter else None); g = f.rig; wool_legs(f, w); coat(f, paint(TEAM), 0.70, 1.02, 7 + w, stripe=0.045); f.skin(["pelvis", "spine"], *belt(1.005, 0.176, 0.142, leather(0x5a3a22))); collar(f, r=0.050, long=0.11); cape(f, paint(TEAM), 0.46, 0.25, 3 + w); sleeves(f, paint(0xb8ad96), 0.94, glove=leather(0x6a4a30)); cuffs(f); h = face(f, k, 0.20, True); f.on("head", h.add(cap(paint(TEAM)))) if shooter else f.on("head", h.add(shaggy()))
    if not shooter:  # the spotter: a brass spyglass and the next arrow
        glass = [tube([(0, 0, -0.10), (0, 0, 0.06)], [0.026, 0.026], leather(0x4a2f1c), seg=20, n=1), tube([(0, 0, 0.06), (0, 0, 0.18)], [0.022, 0.022], brass(), seg=20, n=1), tube([(0, 0, 0.18), (0, 0, 0.19)], [0.026, 0.026], brass(), seg=20, n=1), tube([(0, 0, -0.10), (0, 0, -0.125)], [0.030, 0.030], brass(), seg=20, n=1), ball((0, 0, -0.127), (0.024, 0.024, 0.004), paint(0x7fc4e8, glow=0.5))]; f.on("handR", held(g, "R", place(glass, (0, 0, 0), size=1.0), 1.0)); f.on("handL", held(g, "L", [tube([(0, 0, -0.55), (0, 0, 0.55)], [0.008, 0.008], paint(0x9a7a4e), seg=8, n=1), spike((0, 0, 0.55), (0, 0, 1), 0.12, 0.018, bronze()), [mesh([V((0, 0, -0.52)), V((math.cos(q) * 0.036, math.sin(q) * 0.036, -0.48)), V((math.cos(q) * 0.030, math.sin(q) * 0.030, -0.30)), V((0, 0, -0.26))], [(0, 1, 2, 3)], paint(TEAM), smooth=False) for q in (0.5, 2.6, 4.7)]], 1.1)); quiver(f, leather(0x7a5a3a), 0xf0ece0, 8)
        guard = dict(STAND, handR=(-0.10, -0.30, 1.56), haftR=(0.05, 1, 0.02), elbowR=(-1, 0.1, -0.2), handL=(0.40, -0.18, 1.02), haftL=(0.1, -0.1, 1), head=(0, 0, 0), spine=(5, 0, -6)); look = moves.keys(guard, (0, {}), (2 / 8, dict(spine=("+", 6, 0, 4))), (4 / 8, dict(handR=(-0.38, -0.40, 1.30), haftR=(-0.2, -1, 0.3), head=(-6, 0, 6))), (6 / 8, dict(handR=(-0.40, -0.42, 1.28), haftR=(-0.2, -1, 0.3), spine=("+", -3, 0, 6))), (1, {})); return wild(f, guard, dict(guard, hips=(0, 0, -5), handR=(-0.36, -0.22, 1.00), haftR=(0, -0.6, 0.8)), look, 0.26, 0.12, 6.0)
    m = bronze(); f.on("frame", [tube([(0, 0, 1.06), (math.sin(q) * 0.42, -math.cos(q) * 0.42, 0.02)], [0.020, 0.013], paint(0x8a6a42, kind="leather", grain=0.8), seg=10, n=1) for q in (0.0, 2.1, 4.2)], tube([(0, 0, 1.00), (0, 0, 1.14)], [0.032, 0.026], m, seg=16)); yew = paint(0x9a7446, kind="leather", grain=0.8); arm = [(0, -0.16 + 0.30 * abs(t) ** 1.8 - 0.10 * max(0, abs(t) - 0.82) * 5, 1.20 + 0.92 * t) for t in np.linspace(-1, 1, 25)]; arm = [(x + 0.42 * (z - 1.20), y, 1.20 + (z - 1.20) * 0.90) for x, y, z in arm]
    f.on("beam", tube(arm, [(0.012 + 0.016 * (1 - abs(i - 12) / 12), 0.014 + 0.022 * (1 - abs(i - 12) / 12)) for i in range(25)], yew, seg=14, n=2, side=(1, 0, 0)), [tube([arm[i], arm[i + 1]], [0.034, 0.034], m, seg=14, n=1) for i in (9, 14)], balk((0, -0.20, 1.17), (0, 0.10, 1.17), 0.030, 0.030, yew), box((0.07, 0.07, 0.05), (0, 0, 1.145), m, 0.01)); mid = np.array((0, 0.52, 1.215)); g.bones["snap"] = ("beam", mid, mid + (0, 0, 0.1)); g.slack = 0.47; f.by(lambda P: (lambda k: {"beam": 1.0 - k, "snap": k * 1.0})(np.abs(P[:, 2] - 1.2) < 0.4), tube([arm[0], tuple(mid), arm[-1]], [0.0055] * 3, paint(0xe8e0cc), seg=6, n=1)); f.on("load", [tube([(0, 0.52, 1.215), (0, -0.44, 1.215)], [0.009, 0.009], paint(0x9a7a4e), seg=8, n=1), spike((0, -0.44, 1.215), (0, -1, 0), 0.13, 0.020, m), [mesh([V((0, 0.50, 1.215)), V((math.cos(q) * 0.040, 0.46, 1.215 + math.sin(q) * 0.040)), V((math.cos(q) * 0.034, 0.28, 1.215 + math.sin(q) * 0.034)), V((0, 0.24, 1.215))], [(0, 1, 2, 3)], paint(TEAM), smooth=False) for q in (0.5, 2.6, 4.7)]])
    f.on("post", [flag_line((0, 0, 0.98), (0.0, 0.02, 0.50), 4, 0.02, 0.05, w)]); guard = dict(STAND, handR=(-0.04, -0.26, 1.30), haftR=(1, 0, 0.1), elbowR=(-1, 0.4, 0.1), handL=(0.16, -0.60, 1.18), haftL=(0, -0.1, 1), elbowL=(1, 0.2, -0.5), spine=(4, 0, -10), hips=(0, 0, -16), head=(2, 0, 14), holdR=(0, 0.52, 1.215), holdL=(0, 0.13, 1.14)); f = serve(f, guard, (-0.06, 0.78, 0), (-0.06, 0.80, 0), 0.0, 4.0, 0.03, own=True); at_ease = f.moves["attack"]
    f.guard = {**f.guard, **REST, "load": (1, 0, 0)}
    def loose(t):
        c = at_ease(t); u = t * 8; back = dict(spine=("+", -13, 0, -24), root=("+", 0, 0.05, -0.03), head=("+", 6, 0, 10), handR=(-0.38, 0.08, 1.36), elbowR=(-1, 0.3, 0.2)); held_ = 0.6 < u < 4.5
        q = moves.keys(f.guard, (0, {}), (1 / 8, dict(spine=("+", 9, 0, 6))), (2 / 8, dict(spine=("+", 4, 0, -4))), (3 / 8, dict(spine=("+", -3, 0, -10), root=("+", 0, 0.03, -0.02))), (4 / 8, dict(spine=("+", -5, 0, -12), root=("+", 0, 0.04, -0.03))), (5 / 8, back), (6 / 8, {**back, "spine": ("+", -7, 0, -16), "handR": (-0.36, 0.02, 1.20)}), (1, {}))(t)
        return {**c, **{n: q[n] for n in ("spine", "handR", "handL", "haftR", "haftL", "elbowR", "elbowL", "root", "head", "footL", "footR", "hips")}, "holdR": c["holdR"] if held_ else (0, 0, 0), "load": (float(u < 4.5 or u > 6.8), float(np.interp(u, (0.6, 1, 2, 3), (0, 0.25, 0.70, 1))) if held_ else 0.0, 0), "beam": (0.0 if u < 4.5 else -9.0 * max(0, 6.8 - u) / 2, 0, 0), "frame": (0, 0.0 if u < 4.5 else 0.05 * max(0, 7 - u) / 2, 0)}
    f.moves["attack"] = loose
    for n in ("idle", "walk", "hit", "die"): f.moves[n] = lambda t, m=f.moves[n], n=n: (lambda c: {**c, "load": (c.get("load", (1, 0, 0))[0] * (n != "walk"), 0, 0), **(REST if n != "walk" else dict({k: v for k, v in REST.items() if k in ("handR", "haftR", "elbowR", "holdR")}, lean=(-16, 0, 0), frame=(0, 0.04, 0.20 + 0.012 * math.sin(12.566 * t))))})(m(t))  # on the march the two lift it off the ground
    return f


GRIFFON = {n: tuple(np.array(p) * 1.30) for n, p in CAT_J.items()}; GRIFFON.update(trunk=(0, 0.02, 0.98), saddle=(0, 0.06, 1.22), neck=(0, -0.62, 1.12), neck2=(0, -0.78, 1.34), poll=(0, -0.88, 1.54), nose=(0, -1.20, 1.46), jaw=(0, -0.95, 1.47), elbow=(0.17, -0.48, 0.74), hip=(0.17, 0.52, 0.90), shoulder=(0.19, -0.34, 1.16), bend=(0.62, -0.26, 1.24), wrist=(1.10, -0.50, 1.28), tip=(2.06, -0.14, 1.24))


def griffon(f, coats, hexes, hood_, seed=0):
    """A lion's body, an eagle from the ribs forward. `coats`: coat, back, belly; `hexes`: feathers as for an eagle."""
    J = steed(f).J; coat, dark, pale = coats; skin = quadruped(f, paint(0xffffff, kind="skin", tint=True), coat_of((dark, coat), 0x2a2420, 0.0, seed), 1.05, 1.28, 1.05, 0.0, 0.8, True, 0x1c1814); few = 1 if kit.fine else 3; bones = ["trunk", "crest0", "crest1"] + LEGS; rear = lambda p: np.clip((p[:, 1] + 0.10) / 0.14, 0, 1)
    f.skin(bones, [fur(skin, hair_paint(c), n // few, 0.050 * l, lift=0.26, where=wh, seed=seed + i, flow=lambda p: np.stack([0 * p[:, 0], 0 * p[:, 0] + 0.8, -0.45 - 0.8 * (p[:, 2] < 0.75)], 1), size=lambda p: np.where(p[:, 2] < 0.12, 0.3, 1.0), thick=0.0018 if kit.fine else 0.0052, clump=0.5, group=14, stiff=0.4, steps=4) for i, (c, n, l, wh) in enumerate(((coat, 46000, 1.0, lambda p, n: rear(p) * (1 - 0.7 * np.clip(n[:, 2], 0, 1))), (dark, 18000, 1.2, lambda p, n: rear(p) * np.clip(n[:, 2] * 1.8 - 0.4, 0, 1) + 1e-4), (pale, 9000, 1.1, lambda p, n: rear(p) * np.clip(-n[:, 2] * 1.5, 0, 1) + 1e-4)))], whole=True)
    P, N, _ = skin_points(skin); rnd = np.random.default_rng(3 + seed); cell = 0.040 if kit.fine else 0.054; taken, fs = set(), []
    for i in rnd.permutation(len(P)):
        p = P[i]; key = tuple((p // cell).astype(int))
        if key in taken or p[1] > 0.02 + 0.06 * math.sin(9 * p[2] + 5 * p[0]) or p[2] < 0.56: continue
        taken.add(key); n = N[i]; d = np.array((0.15 * p[0], 1.0, -0.35 - 1.2 * (p[1] < -0.55) - 0.7 * (p[2] < 0.95))); d = d - n * (d @ n) + n * 0.18; high_ = p[2] > 1.26 and p[1] < -0.55; fs.append((feather(p, d, n, rnd.uniform(0.10, 0.14), 0.032 * cell / 0.040, None, 0.15), hood_[0 if rnd.random() < 0.6 else 1] if high_ else hexes[1 if rnd.random() < 0.4 else 2]))
    f.skin(bones, plumage(fs, paint(0xffffff, kind="feather", tint=True), tips=None)); feathered_wings(f, hexes, 1.0, band=paint(TEAM), tips=0x1c120a, deep=1.5); P0 = V(J["poll"]) + V((0, -0.02, 0.0)); eagle_face(f, hood_, P0, 0.0140); f.on("muzzle", plumage([(feather(tuple(P0 + V((x * 0.055, 0.02, 0.07))), (x * 0.35, 0.8, 0.9), (0, 0.7, -0.4), 0.17, 0.022, None, -0.1), hexes[1]) for x in (-1, 1)], paint(0xffffff, kind="feather", tint=True), tips=0x1c120a))
    yellow, horn = paint(0xd9a02c, kind="bone", rough=0.35), paint(0x1c1814, kind="bone", rough=0.3)
    for s, x in (("L", 1), ("R", -1)):  # scaled forelegs, four hooked toes
        c, t, o = (V(J[n] * (x, 1, 1)) for n in ("carpus", "fetlock", "hoof")); e = V(J["elbow"] * (x, 1, 1)); f.on(f"qf{s}", tube([e.lerp(c, 0.62), c], [0.066, 0.060], yellow, seg=18)); f.on(f"qc{s}", tube([c, c.lerp(t, 0.5), t], [0.062, 0.050, 0.056], yellow, seg=18), [tube([c.lerp(t, k) + V((0.050 * math.cos(q), 0.052 * math.sin(q) - 0.003, 0)) for q in np.linspace(3.4, 6.0, 8)], [0.008] * 8, paint(0xb8842a, kind="bone"), seg=6, n=1) for k in (0.2, 0.4, 0.6, 0.8)]); f.on(f"qh{s}", [[tube([t, o + V((i * 0.065, -0.05 - 0.02 * (1 - abs(i)), 0.035)), o + V((i * 0.095, -0.13, 0.012))], [0.040, 0.032, 0.024], yellow, seg=12), tube([o + V((i * 0.095, -0.13, 0.016)), o + V((i * 0.105, -0.185, 0.014)), o + V((i * 0.108, -0.205, -0.030))], [0.020, 0.014, 0.002], horn, seg=10)] for i in (-1, 0, 1)])
    T = V(J["tail"]); pts = [T, T + V((0, 0.26, 0.02)), T + V((0, 0.44, -0.20)), T + V((0, 0.62, -0.42)), T + V((0, 0.82, -0.44))]
    for i in range(4): f.rig.hang(f"dock{i}", "trunk" if i == 0 else f"dock{i - 1}", tuple(pts[i]), tuple(pts[i + 1]), (60, 34, 24, 20)[i], 4.5, 0.15)
    f.skin(["trunk", "dock0", "dock1", "dock2", "dock3"], tube(pts, [0.040, 0.032, 0.027, 0.023, 0.018], paint(coat), seg=14, n=8)); f.on("dock3", [plumage([(feather(tuple(pts[3].lerp(pts[4], k)), (0.6 * math.cos(q), 1, 0.6 * math.sin(q)), (math.cos(q + 1.57), 0, math.sin(q + 1.57)), 0.26, 0.030, None, 0.05), hexes[1]) for k in (0.35, 0.8) for q in np.linspace(0, 6.283, 8)[:-1]], paint(0xffffff, kind="feather", tint=True), tips=0x1c120a)])


def griffon_riders(v):
    """Eagle in front, lion behind, and a rider with a lance strapped in very tightly."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.74), rig=Mounted(ELF, Winged(GRIFFON))); f.size = 0.68; g = f.rig; k = (2, 0, 1, 3)[w]; griffon(f, ((0xb08448, 0x8a6030, 0xd8bc8a), (0x9a7a50, 0x6a4c2c, 0xc8b08a), (0xc09a60, 0x9a7440, 0xe2cca0), (0xb08448, 0x8a6030, 0xd8bc8a))[w], ((0x3a2616, 0x5a3c22, 0x7a5430, 0xd8ccb0), (0x2c2420, 0x4a3c34, 0x6a584a, 0xb8ac98), (0x4a2c14, 0x7a4c24, 0x94643a, 0xe0d4b8), (0x3a2616, 0x5a3c22, 0x74502e, 0xd8ccb0))[w], ((0xece6d8, 0xd2c8b4), (0xc89a5a, 0xe2c48a), (0xf0ece2, 0xdad0bc), (0xece6d8, 0xd2c8b4))[w], w); tack(f, leather(0x5a3a22), paint(TEAM), bridle=False)
    wool_legs(f, w, 18); fleece(f, w, 0.78, 0.98, 4 + w, 0.035, plated=True); f.skin(["spine", "chest"], place(cuirass(bronze(), brass()), (0, -0.002, -0.02), size=1.03)); sleeves(f, paint(TEAM), 0.94, glove=leather(0x6a4a30)); cuffs(f); shoulders(f, bronze(), 0.95, 2, brass()); collar(f, r=0.04, long=0.08); f.skin(["pelvis", "spine", "chest"], [tube([(x * 0.12, -0.10, 1.40), (x * 0.16, -0.17, 1.20), (x * 0.18, -0.10, 0.98)], [(0.006, 0.020)] * 3, leather(0x4a2f1c), seg=8, side=(1, 0, 0)) for x in (-1, 1)])
    h = face(f, k, 0.22, True); f.on("head", h.add(crested(w=w)))
    L = [tube([(0, 0, -0.60), (0, 0, -0.10), (0, 0, 1.75)], [0.018, 0.022, 0.014], paint(0xd9d2c0, kind="leather", grain=0.3), seg=14), lathe([(0.016, 0.16), (0.085, 0.10), (0.080, 0.09), (0.018, 0.13)], bronze(), 30), plate([(0, 2.05), (0.030, 1.86), (0.014, 1.72), (-0.014, 1.72), (-0.030, 1.86)], 0.014, bronze(), 0.005), tube([(0, 0.0, 1.62), (0.02, 0.10, 1.52), (0.05, 0.20, 1.46), (0.05, 0.32, 1.38)], [(0.005, 0.05), (0.005, 0.06), (0.004, 0.05), (0.003, 0.01)], paint(TEAM), seg=10, side=(0, 0, 1)), [tube([(0.021 * math.cos(q * 6), 0.021 * math.sin(q * 6), 0.25 + 0.24 * q) for q in np.linspace(0, 5.2, 70)], [(0.010, 0.003)] * 70, paint(TEAM), seg=6, n=1, side=(0, 0, 1))]]
    f.on("handR", held(g, "R", R.flat(L), 1.15)); f.trail = blade_line(g, "R", 1.30, 1.95, 1.15); f.thrusts = True; f.moves, f.guard = soar(dict(handR=(-0.38, -0.12, 1.12), haftR=(-0.10, -1, -0.15), handL=(0.18, -0.42, 1.10), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(6, 0, 0)), "lance", dict(hoofFL=(0, -0.10, 0.16), hoofFR=(0, -0.04, 0.10), hoofBL=(0, 0.16, 0.14), hoofBR=(0, 0.22, 0.10)), dict(hoofFL=(0, -0.34, 0.34), hoofFR=(0, -0.28, 0.28), hoofBL=(0, 0.06, 0.14), hoofBR=(0, 0.10, 0.10)), high=0.52, beat=0.95, strike="bite", drop=0.62); return f


def sky_bolt(v):
    """A bronze crossbow on a turntable, built to argue with dragons."""
    w = "abcd".index(v); J = dict(pivot=(0, 0.10, 0.98), post=(0, 0.1, 0.6), load=(0, -0.3, 1.10)); C = {n: (x * 0.42, y, 0.20) for n, x, y in (("wheelFL", 1, -0.34), ("wheelFR", -1, -0.34), ("wheelBL", 1, 0.54), ("wheelBR", -1, 0.54))}; f = person(ELF, (1.00, 0.62), rig=Crewed(ELF, J, C)); f.size = 0.92; g = f.rig; k = (1, 0, 2, 3)[w]; m = bronze(); wood = paint(0x7a5a38, kind="leather", grain=0.9)
    f.on("frame", box((0.62, 1.06, 0.08), (0, 0.10, 0.28), wood, 0.02), [tube([(-0.42, y, 0.20), (0.42, y, 0.20)], [0.026] * 2, m, seg=10, n=1) for y in (-0.34, 0.54)], lathe([(0.0, 0.32), (0.33, 0.32), (0.34, 0.345), (0.33, 0.375), (0.24, 0.385), (0.16, 0.40), (0.10, 0.50), (0.075, 0.80), (0.10, 0.90), (0.0, 0.92)], m, 56, (0, 0.10, 0)), [ball((0.305 * math.cos(q), 0.10 + 0.305 * math.sin(q), 0.378), 0.014, brass()) for q in np.linspace(0, 6.283, 17)[:-1]], tube([(0.345 * math.cos(q), 0.10 + 0.345 * math.sin(q), 0.352) for q in np.linspace(0, 6.283, 48)], [(0.020, 0.006)] * 48, paint(TEAM), seg=8, n=1, side=(0, 0, 1)), [tube([(x * 0.03, 0.10, 0.88), (x * 0.11, 0.10, 0.93), (x * 0.11, 0.10, 1.02)], [0.024, 0.026, 0.030], m, seg=12) for x in (-1, 1)])
    nock = big_bow(f, wood, m, 0.86, -0.46, 1.05, 0.62, 0.24, 1.25); f.on("load", great_bolt(nock, 1.12, metal=m))
    f.on("beam", [tube([(0, -0.62, 1.04), (0, -0.76, 1.10), (0, -0.84, 1.20), (0, -0.92, 1.18)], [0.040, 0.038, 0.034, 0.010], m, seg=16, n=6), [ball((x * 0.026, -0.862, 1.205), 0.009, paint(0x0a0806, kind="wet")) for x in (-1, 1)], [tube([(x * 0.03, -0.60, 1.06), (x * 0.15, -0.50, 1.20 + 0.04 * i), (x * (0.24 + 0.02 * i), -0.34, 1.26 + 0.08 * i)], [(0.010, 0.030), (0.008, 0.034), (0.003, 0.008)], m, seg=10, side=(0, 0, 1)) for x in (-1, 1) for i in range(3)]], tube([(0, 0.60, 1.05), (0, 0.76, 1.00), (0, 0.84, 0.86)], [0.022, 0.018, 0.016], wood, seg=10)); f.on("beam", flag_line((-0.80, -0.26, 1.03), (-0.10, -0.42, 1.03), 5, 0.03, 0.07, 1 + w), flag_line((0.10, -0.42, 1.03), (0.80, -0.26, 1.03), 5, 0.03, 0.07, 2 + w)); [f.on(n, wheel(0.20, 0.055, 6, c), tube([V(c) + V((0, math.cos(q) * 0.205, math.sin(q) * 0.205)) for q in np.linspace(0, 6.283, 30)], [(0.030, 0.010)] * 30, m, seg=8, n=1, side=(1, 0, 0))) for n, c in C.items()]
    engines.enlarge(f, 1.10); wool_legs(f, w); fleece(f, w, 0.64, 1.02, 6 + w); cloths(f, w); sleeves(f, paint(TEAM), 0.94, glove=leather(0x6a4a30)); cuffs(f); h = face(f, k, 0.22, True); f.on("head", h.add(cap(paint(TEAM), paint(0xd9d2c0)))); carry(f, great_bolt((-0.02, 0.42, 0.09), 1.0, metal=m)); x = 0.92 if w % 2 == 0 else -0.92; guard = dict(STAND, handR=(-0.30, -0.24, 1.08), handL=(0.28, -0.24, 1.08), haftR=(-0.2, -1, 0.1), haftL=(0.2, -1, 0.1), spine=(4, 0, 0)); f = serve(f, guard, (x, 0.52, -34 if x > 0 else 34), (0, 1.40, 0), -13.0, -22.0, 0.32, bolt=True)
    if x > 0:  # the kick sends this one a step back, an arm before the face
        back = dict(draw=(0, 1, 0), crew=(1.12, 0.74, -34), root=(0, 0.06, -0.10), spine=(-15, 0, 10), head=(8, 0, -16), handL=(0.10, -0.32, 1.60), elbowL=(1, -0.2, 0.1), handR=(-0.46, -0.16, 1.16), footR=(-0.06, 0.24, 0.0), footL=(0.04, -0.20, 0.05), stepL=(-14, 0, 0)); jolt = {4: {**back, "crew": (0.98, 0.60, -34)}, 5: back, 6: {**back, "handL": (0.26, -0.34, 1.34), "spine": (-6, 0, 6), "footL": (0.04, -0.14, 0), "stepL": (0, 0, 0)}}
    else:  # and this one has heard it before
        duck = dict(draw=(0, 1, 0), crew=(-1.00, 0.60, 34), root=(0, 0.04, -0.30), spine=(34, 0, 12), head=(14, 0, 20), handR=(-0.15, -0.05, 1.62), elbowR=(-1, -0.3, 0.1), handL=(0.17, -0.08, 1.60), elbowL=(1, -0.3, 0.1)); jolt = {4: {**duck, "root": (0, 0.02, -0.20)}, 5: duck, 6: {**duck, "root": (0, 0.02, -0.16), "spine": (20, 0, 6), "handR": (-0.30, -0.24, 1.30)}}
    f.moves["attack"] = moves.amend(f.moves["attack"], jolt); return f


def rosettes(cell=0.105, seed=1):
    """Broken dark rings on a grid that wanders, denser and solid on the legs."""
    def on(p):
        q = np.stack([np.arctan2(p[:, 0], p[:, 2] - 0.62) * 0.24, p[:, 1], (p[:, 2] < 0.5) * p[:, 2]], 1) / cell; q = q + 0.22 * np.sin(q[:, [1, 2, 0]] * 2.3 + seed); c = np.floor(q); j = np.stack([np.modf(np.sin(c @ v + seed) * 437.5)[0] for v in ((12.9, 78.2, 37.7), (39.3, 11.1, 83.1), (73.1, 52.2, 9.1))], 1) * 0.16; d = np.linalg.norm(((q - c - 0.5 - j) * (1, 1, 0.8)), axis=1); low_ = p[:, 2] < 0.50; ang = np.arctan2(q[:, 0] - c[:, 0] - 0.5, q[:, 1] - c[:, 1] - 0.5); return np.where(low_, d < 0.26, (np.abs(d - 0.29) < 0.085) & (np.sin(ang * 2 + c[:, 0]) > -0.75)).astype(float)
    return on


def stalk(made):
    """A cat's leap in place of a dog's lunge: down on its elbows, through the air, a blow with the left paw that rakes across, jaws open to the end."""
    # the hind feet stay behind the hips: a knee folded further comes out through the back
    m, g = made; low = dict(trunk=("+", 0, 0.05, -0.13), tilt=(4, 0, 0), crane=(14, 0, 0), nod=(-12, 0, 0), hoofBL=(0, 0.15, 0), hoofBR=(0, 0.12, 0)); fall, run = m["die"], m["walk"]; step = lambda q: (q[0], q[1] * 0.75 + 0.06, q[2] * 0.4); back = lambda t, *y: float(np.interp(t, (0, 0.2, 0.4, 0.6, 1), y)); air = dict(trunk=("+", 0, -0.24, 0.34), tilt=(-25, 0, 0), crane=(6, 0, 0), bite=(30, 0, 0), hoofFL=(0.03, -0.60, 0.72), hoofFR=(-0.03, -0.42, 0.60), hoofBL=(0, 0.12, 0.10), hoofBR=(0, 0.20, 0.06)); claw = dict(trunk=("+", 0, -0.44, 0.10), tilt=(-13, 0, 6), crane=(2, 0, -10), nod=(-14, 0, 6), bite=(44, 0, 0), hoofFL=(0.10, -0.92, 0.62), hoofFR=(-0.02, -0.46, 0.0), hoofBL=(0, -0.04, 0.0), hoofBR=(0, 0.04, 0.03)); down = dict(trunk=("+", 0, -0.50, -0.05), tilt=(5, 0, -4), crane=(6, 0, 14), nod=(-10, 0, -8), bite=(34, 0, 0), hoofFL=(-0.20, -0.80, 0.0), hoofFR=(-0.04, -0.50, 0.0), hoofBL=(0, -0.12, 0.0), hoofBR=(0, 0.0, 0.05))
    return {**m, "walk": lambda t: {**run(t), **{n: step(run(t)[n]) for n in ("hoofBL", "hoofBR")}}, "die": lambda t: {**fall(t), "hoofBL": (0, back(t, 0, 0.16, 0.30, 0.10, 0.12), 0), "hoofBR": (0, back(t, 0, 0.14, 0.26, -0.02, -0.04), 0.02)}, "attack": moves.keys(g, (0, {}), (1 / 8, low), (2 / 8, {**low, "trunk": ("+", 0, 0.08, -0.16), "nod": (-16, 0, 6)}), (3 / 8, air), (4 / 8, claw), (5 / 8, down), (6 / 8, dict(trunk=("+", 0, -0.26, 0), hoofFL=(0, -0.36, 0.04), hoofFR=(0, -0.28, 0), hoofBR=(0, -0.05, 0.03))), (7 / 8, dict(trunk=("+", 0, -0.09, 0), hoofFL=(0, -0.08, 0), hoofFR=(0, -0.12, 0.04))), (1, {}))}, g


LEOPARD_J = {**CAT_J, "trunk": (0, 0.02, 0.66), "saddle": (0, -0.04, 0.85), "neck": (0, -0.50, 0.76), "neck2": (0, -0.63, 0.82), "poll": (0, -0.75, 0.89), "nose": (0, -1.05, 0.79), "jaw": (0, -0.757, 0.83), "tail": (0, 0.66, 0.74), "hip": (0.130, 0.45, 0.64), "stifle": (0.155, 0.25, 0.45), "hock": (0.135, 0.57, 0.27), "fetlock2": (0.130, 0.51, 0.085), "hoof2": (0.130, 0.41, 0.035)}
LEOPARD = animal(skull=(8.4, 7.8, 6.4), cheek=(4.9, -3.4, -2.2, 4.3, 4.2, 3.6), snout=((-5, -0.6, 5.0), (-7.8, -1.9, 4.7), (-9.4, -2.6, 4.0)), chin=0.42, open=True, brow=1.35, mouth=0.5, ear=((5.4, 2.4, 5.4), (7.2, 2.6, 7.8), (8.2, 2.4, 9.4), 2.7, 2.3, 0.40), neck=(5.4, 4.8, 3.0), eye_at=(4.2, -6.6, 2.0), eye=1.12, lid=0.50, low=0.36, slant=1.6, paint=lambda P: cat_marks(P), skin=0xc9c4bb, pale=0xeceae4, inner=0xb8a49a)


def cat_marks(P):
    """What shows through the short fur of the face: black rims of the eyes that run down to the nose, the cleft under the nose, rows of dots where the whiskers grow."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; e = np.linalg.norm(np.stack([x - 4.2, y + 6.6, (z - 2.0) * 1.15], 1), axis=1); tear = np.exp(-((x - 2.9 - 0.22 * (z - 1.0)) / 0.32) ** 2) * (z < 1.6) * (z > -1.4) * (y < -6); cleft = np.exp(-(x / 0.16) ** 2) * (z < -1.6) * (z > -5.0) * (y < -11)
    dots = np.clip((0.24 - np.hypot((y * 0.9) % 1.1 - 0.55, (z + 0.35 * y) % 0.95 - 0.47)) * 12, 0, 1) * (x > 1.9) * (z < -1.9) * (z > -4.4) * (y < -8.4); return np.tile(heads.linear(0x17110f), (len(P), 1)), np.clip(np.clip((2.25 - e) * 1.8, 0, 1) + 0.8 * tear + 0.9 * cleft + 0.7 * dots, 0, 1)


def leopard(f, spec, coats, seed, marks):
    """Short dense fur over a cat that is all shoulder and tail. `coats`: coat, back, belly, marks."""
    J = f.rig.J; coat, dark, pale, black = coats; base = coat_of((dark, coat), 0x2a2420, 0.0, seed); tint = lambda P: (lambda C, k: C + (heads.linear(black) - C) * k)(base(P) * 0.82, 0.9 * marks(P)[:, None])  # the spots are on the skin too: on the legs the fur is too short to hide it
    skin = quadruped(f, paint(0xffffff, kind="skin", tint=True), tint, 0.80, 1.04, 0.98, 1.0, 1.0, 0.93, 0x2a2320, cat=True); few = 1 if kit.fine else 3; bones = ["trunk", "crest0", "crest1"] + LEGS
    grow = dict(flow=lambda p: np.stack([0 * p[:, 0], 0 * p[:, 0] + 0.9, -0.25 - 0.9 * (p[:, 2] < 0.46)], 1), size=lambda p: np.interp(p[:, 2], (0.05, 0.12, 0.45, 0.70), (0.30, 0.66, 0.85, 1.0)), thick=0.0014 if kit.fine else 0.0052, clump=0.35, group=10, stiff=0.5, steps=4, lift=0.16)
    back = lambda p, n: np.clip(n[:, 2] * 1.8 - 0.5, 0, 1) * (p[:, 2] > 0.62) * 0.7; low = lambda p, n: np.clip(-n[:, 2] * 1.5 + 0.1, 0, 1) * (p[:, 2] > 0.36); rows = ((coat, 90000, 0.034, lambda p, n: (1 - 0.85 * np.clip(back(p, n) + low(p, n), 0, 1)) * (1 - marks(p))), (dark, 26000, 0.036, lambda p, n: back(p, n) * (1 - marks(p))), (pale, 26000, 0.050, low), (black, 60000, 0.034, lambda p, n: marks(p) * (1 - low(p, n))), (coat, 60000, 0.030, lambda p, n: (p[:, 2] < 0.42) * (1 - 0.9 * marks(p))))  # the last: the legs and paws once more, or the skin shows
    f.skin(bones, [fur(skin, hair_paint(c), n // few, l, where=wh, seed=seed + i, **grow) for i, (c, n, l, wh) in enumerate(rows)], whole=True)
    def pick(p, n):  # rows of spots on the brow, a dark line down from each eye, white lips and chin
        x = np.abs(p[:, 0]); q = np.stack([x / 1.9 + 0.5, (p[:, 1] - p[:, 2]) / 2.3], 1); c = np.floor(q); spot = np.clip((0.33 - np.linalg.norm(q - c - 0.5, axis=1)) * 9, 0, 1) * ((p[:, 2] > 4.4) | ((x > 6.4) & (p[:, 1] > -5))) * (p[:, 2] < 8.6); line = np.exp(-((x - 2.7 - 0.25 * (1.2 - p[:, 2])) / 0.45) ** 2) * (p[:, 2] < 1.0) * (p[:, 2] > -1.6) * (p[:, 1] < -6); ear = np.clip((p[:, 2] - 6.8) * 1.5, 0, 1) * (x > 5.2) * np.clip(p[:, 1] * 0.8 - 1.4, 0, 1); black_ = np.clip(spot + 0.8 * line + ear, 0, 1); white = np.clip((-0.9 - p[:, 2]) * 0.9, 0, 1) * (p[:, 1] < -4) + 0.7 * np.exp(-((x - 3.6) / 1.6) ** 2 - ((p[:, 2] - 3.7) / 0.8) ** 2) * (p[:, 1] < -5); top = 0.5 * np.clip((n[:, 2] - 0.4) * 2, 0, 1); bare_ = np.clip((np.linalg.norm(np.stack([x, p[:, 1], p[:, 2]], 1) - spec["eye_at"], axis=1) - 1.85) * 3, 0, 1); return [bare_ * q for q in ((1 - np.clip(white + top, 0, 1)) * (1 - black_), top * (1 - black_), np.clip(white, 0, 1) * (1 - black_), black_)]
    h = head(f, spec, (coat, dark, pale, black), 0.0166, fuzz=0.40, pick=pick, nose=None, whiskers=10, count=1.6, seat=V(J["poll"]) + V((0, -0.05, -0.005))); y, z, r = spec["snout"][-1]; pad = paint(0x5a3c3a, rough=0.5); h.add([ball((x, y - r * 0.80, z + r * q), size, pad) for x, q, size in ((0, 0.46, (1.60, 0.85, 0.75)), (-1.25, 0.37, (0.85, 0.72, 0.62)), (1.25, 0.37, (0.85, 0.72, 0.62)), (0, 0.18, (0.75, 0.82, 1.15)))]); 
    lip = lambda q: np.interp(-q[:, 1], (5.0, 7.8, 9.4), (-3.7, -4.8, -5.1)); h.grow(hair_paint(pale), 15000, 0.95, lambda q, n: np.clip(-q[:, 1] - 6.5, 0, 1) * (np.abs(q[:, 2] - lip(q)) > 0.35) * (np.linalg.norm(q * (0.75, 0.5, 1) - (0, (y - r * 0.8) * 0.5, z + r * 0.32), axis=1) > 1.35) * (np.linalg.norm(np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1) - spec["eye_at"], axis=1) > 2.8), lambda q: np.stack([q[:, 0] * 0.25, 0 * q[:, 0] + 0.8, 0 * q[:, 0] - 0.25], 1), lift=0.22, stiff=0.4, thick=0.045, clump=0.2, group=8, seed=9)
    from drakes import maw
    maw(f, h, spec, 1.7, cheeks=False, hair=pale); c = V(J["neck2"]) + V((0, 0.05, -0.02)); r = 0.100
    f.skin(["trunk", "crest0", "crest1"], ruff([c + V((r * math.sin(q), 0.02, -r * 1.12 * math.cos(q))) for q in np.linspace(0, 6.28, 18)], [0.040] * 18, (coat, pale), 22000, 0.055, lambda p: np.stack([p[:, 0] * 2, 0 * p[:, 0] + 0.9, (p[:, 2] - c.z) * 1.5 - 0.3], 1), seed, lift=0.3), whole=True); return skin


def rim(o, n):
    """The points round the edge of a cloth woven in rows of `n`, for a hem that follows its folds."""
    P = [tuple(v.co) for v in o.data.vertices]; m = len(P) // n; at = lambda i, j: P[i * n + j]; return [at(0, j) for j in range(n)] + [at(i, n - 1) for i in range(1, m)] + [at(m - 1, j) for j in range(n - 2, -1, -1)] + [at(i, 0) for i in range(m - 2, -1, -1)]


def snow_leopards(v):
    """White cats that hunt with the elves and are never on a leash."""
    w = "abcd".index(v); f = Body(Steed(LEOPARD_J)); f.size = 1.06; f.w = w; g = f.rig; coats = ((0xc9c5bd, 0xa8a49c, 0xf4f2ee, 0x3a3634), (0xbfbbb5, 0x98948e, 0xeeece8, 0x2e2a2a), (0xd0cabe, 0xb2aa9c, 0xf6f2ea, 0x4a4038), (0xc4c2be, 0xa09e9a, 0xf0f0ee, 0x343030))[w]; spec = {**LEOPARD, "iris": (0xa8c8a0, 0x9fc4c8, 0xc0c890, 0xa8c8a0)[w]}
    skin = leopard(f, spec, coats, w, rosettes(seed=1 + w)); J = LEOPARD_J; T = V(J["tail"]); pts = [T, T + V((0, 0.22, -0.10)), T + V((0, 0.42, -0.30)), T + V((0, 0.64, -0.42)), T + V((0, 0.86, -0.36)), T + V((0, 1.02, -0.20))]
    for i in range(5): g.hang(f"dock{i}", "trunk" if i == 0 else f"dock{i - 1}", tuple(pts[i]), tuple(pts[i + 1]), (60, 36, 26, 22, 20)[i], 4.5, 0.15)
    line = [V(p) for p in spline([tuple(p) for p in [T + V((0, -0.12, 0.015))] + pts], 8)]; n = len(line); docks = ["trunk"] + [f"dock{i}" for i in range(5)]
    for i in range(0, n - 1, 3): dark = (i // 3) % 3 == 2 or i > n - 5; seg = line[i:min(n, i + 5)]; f.skin(docks, ruff([tuple(p) for p in seg], [0.036 + 0.026 * max(0, 1 - (i + j) / 16) for j in range(len(seg))], ((coats[3], 0x5a5450) if dark else (coats[0], coats[1])), 6500, 0.070, lambda p: np.stack([p[:, 0] * 6, 0 * p[:, 0] + 1.0, 0 * p[:, 0] - 0.35], 1), i, lift=0.45), whole=True)
    c = V(J["neck2"]) + V((0, 0.02, -0.02)); r = 0.134; f.skin(["crest0", "crest1"], wound(c, (r * 0.95, r * 1.04), 0.030, paint(TEAM), w)); f.on("crest0", [sash([c + V((0.02 * x, -0.07, -r * 1.04)), c + V((0.05 * x, -0.10, -r * 1.04 - 0.07 * l)), c + V((0.06 * x, -0.09, -r * 1.04 - 0.14 * l)), c + V((0.09 * x, -0.10, -r * 1.04 - 0.21 * l))], 0.034, paint(TEAM), w + x, 2, side=(1, 0, 0)) for x, l in ((-1, 0.75), (1, 1.0))], ball(c + V((0, -0.065, -r * 1.05)), 0.024, bronze()))
    cloth = blanket(f, paint(TEAM, rough=0.9), 3.4, 0.29, 0.21); mid = V(J["saddle"]).y + 0.02
    for q in cloth.data.vertices:  # it lies on fur and not on a board: folds across the back, corners that hang, ends that sink in
        p = q.co; e = abs(p.y - mid) / 0.21; k = min(1, abs(p.x) / 0.16); p.x += (1 if p.x > 0 else -1) * k * 0.009 * math.sin(52 * p.y + 9 * p.z + w); p.z += 0.005 * math.sin(31 * p.y + 14 * p.x + 2 * w) - 0.022 * e ** 5 * (1 - k) - 0.035 * k * e ** 3 * (p.z < J["saddle"][2] - 0.12)
    f.on("trunk", tube([V((x, y, z)) for x, y, z in rim(cloth, 34)], [(0.007, 0.011)] * len(rim(cloth, 34)), paint(LINEN), seg=8, n=1)); straps(f, leather(0x4a2f1c), 4.9, (-0.10, 0.12), 0.014)
    f.moves, f.guard = stalk(hunt("bite", 0.30, 0.36, 0.13, 1.25)); return f


def bald(w): return {**FACES[(2, 1, 3, 0)[w]], "scalp": None, "age": (0.7, 0.35, 0.5, 0.25)[w]}


def wind_speakers(v):
    """Bald monks with prayer flags. They ask the wind to push, politely."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.29)); g = f.rig; wool_legs(f, w, 14, 0.074); b = bald(w); skin = b["skin"]; ochre = paint((0xa8763a, 0x8f6a3c, 0xb0824a, 0x7f5c34)[w]); gown(f, ochre, 0.30, 1.0, 5 + w, 1.5, paint(TEAM)); f.skin(["pelvis", "spine"], *belt(1.02, 0.176, 0.142, paint(TEAM), buckle=False)); f.skin(["spine", "chest"], sash([(0.16, 0.15, 1.36), (0.195, 0.0, 1.445), (0.13, -0.190, 1.35), (0.0, -0.226, 1.21), (-0.14, -0.200, 1.08), (-0.205, -0.02, 1.02), (-0.12, 0.16, 1.10), (0.03, 0.19, 1.26), (0.16, 0.15, 1.36)], 0.085, paint(TEAM), 2 + w, 4)); sleeves(f, ochre, 1.12, skin=skin, to=0.66, grip=(1.25, 0.4)); [f.on(f"fore{s}", wraps(g, f"fore{s}", (0.050, 0.042), (0.60, 0.94), paint(0xd9d2c0), 5, 0.012)) for s in "LR"]
    n = 30; f.skin(["chest", "neck"], [ball((0.150 * math.sin(q), 0.015 - 0.150 * math.cos(q), 1.41 - 0.075 * math.cos(q)), 0.0155, paint(0x6a3c22, kind="bone", rough=0.3)) for q in np.linspace(0, 6.283, n + 1)[:-1]]); h = Head(soft_face(b), head_at(f)); h.brows((0xd8d4c8, 0x5a4030, 0x2a201a, 0x8a7a5a)[w], 1.2); h.lashes(); w % 2 == 0 and h.beard(0xe2ded2, 9.0, 0.7, 1.4, count=16000, curl=0.05); f.on("head", h.parts); f.on("head", h.add(tube([(0, -8.6, 6.2), (0, -8.3, 8.4)], [(0.45, 0.10)] * 2, paint(TEAM), seg=8, side=(1, 0, 0)), [tube([(x * 7.6, 0.6, -2.0 - 0.8), (x * 7.9, 0.8, -4.4)], [0.35, 0.5], bronze(), seg=8) for x in (-1, 1)]))
    top = [tube([(0, 0, -0.95), (0, 0, 1.30)], [0.017, 0.014], paint(0x8a6a42, kind="leather", grain=0.8), seg=12), tube([(-0.22, 0, 1.18), (0, 0, 1.22), (0.22, 0, 1.18)], [0.010, 0.013, 0.010], bronze(), seg=8), ball((0, 0, 1.32), 0.030, bronze()), [ball((x * 0.22, 0, 1.17), 0.016, bronze()) for x in (-1, 1)]]; f.on("handL", held(g, "L", R.flat(top), 1.2)); probe = lambda p: (lambda o: (V(np.array([q.co[:] for q in o.data.vertices]).mean(0)), keep(o, 0))[0])(one_(held(g, "L", ball(p, 0.005, bronze()), 1.2)))
    for x in (-1, 1): a = probe((x * 0.22, 0, 1.17)); e = a + V((x * 0.10, 0.62, -0.42)); g.hang(f"line{x}", "handL", tuple(a), tuple(e), 7, 1.8, 0.15); f.on(f"line{x}", flag_line(a, e, 7, 0.05, 0.085, w + x, (0.3 * x, 0.4, 0)))
    spark(f, 0xdff0f4, 0.85, grip=0.5); o = joint(f, "handR") + V(g.haft["R"][1]) * 0.10; gust = burning(0xdfeaee, 0.9); near = 0.5 if kit.fine else 1.0; f.on("arrow", [tube([o + V((math.cos(a + 5 * t) * r * (0.4 + t), -0.40 * t, math.sin(a + 5 * t) * r * (0.4 + t))) for t in np.linspace(0, 1, 16)], [near * (0.003 + 0.012 * math.sin(3.14 * t)) for t in np.linspace(0, 1, 16)], gust, seg=8, n=2) for a, r in ((0, 0.22 * near), (2.1, 0.17 * near), (4.2, 0.25 * near))])
    guard = dict(STAND, handR=(-0.16, -0.40, 1.20), haftR=(0.1, -0.3, 1), handL=(0.40, -0.20, 1.14), haftL=(0.05, 0.02, 1), elbowR=(-1, 0.1, -0.5), draw=(0, 0, 0)); return wild(f, guard, dict(guard, hips=(0, 0, -5)), moves.cast(guard), 0.20, 0.08, 4.0)


def one_(o): return one_(o[0]) if isinstance(o, (list, tuple)) else o


def ledges(P, tall=15.0, wide=24.0, seed=0.0):
    """Beds of rock of unequal height, broken into blocks that stand out or have slipped back: which bed and block each point lies in, how near a crack it is, and how far its block stands out (-1 to 1)."""
    z = (P[:, 2] + 0.10 * P[:, 0] + 4 * np.sin(P[:, 1] * 0.05 + seed)) / tall; z = z + 0.30 * np.sin(z * 2.3 + seed); bed = np.floor(z); hash_ = lambda *k: (np.modf(np.abs(np.sin(sum(a * b for a, b in zip(k, (12.9898, 78.233, 37.719))) + seed) * 43758.5453))[0])
    u, v = (P[:, 0] * 0.92 + P[:, 1] * 0.38) / wide + 7 * hash_(bed, 1.0), (P[:, 1] * 0.92 - P[:, 0] * 0.38) / wide + 7 * hash_(bed, 2.0); i, j = np.floor(u), np.floor(v); edge = lambda q: 0.5 - np.abs(q - np.floor(q) - 0.5); crack = np.minimum(edge(z) * tall, np.minimum(edge(u), edge(v)) * wide); return hash_(bed, i, j), crack


def cliff(P, J):
    """A giant of layered rock: the orc body, broken into the blocks it weathered into."""
    M = clay.mirror(P); h, k, a = (np.array(J[n]) * 100 for n in ("hip", "knee", "ankle")); d = heads.brute(P, J, 1.05); d = clay.melt(d, clay.egg(M, (0, 1, 104), (33, 27, 24)), 6); leg = clay.pool(clay.limb(M, [h + (1, 1, 3), (h + k) / 2 + (1, 0, 0), k], (19, 17, 14)), clay.limb(M, [k, (k + a) / 2, a], (14, 15, 15)), k=3); foot = np.maximum(clay.egg(M, a + (1, -8, -4), (16, 25, 13)), 0.5 - M[:, 2]); d = clay.melt(d, clay.melt(leg, foot, 4), 6)
    d = np.minimum(d, clay.egg(M, np.array(J["shoulder"]) * 100 + (6, 3, 5), (20, 21, 17))); d = clay.melt(d, clay.egg(M, (0, 12, 146), (34, 20, 18)), 6)  # the hump of a hill behind the neck
    out, crack = ledges(P); chip = np.sin(P @ (0.21, 0.13, 0.08)) * np.sin(P @ (-0.11, 0.24, 0.10)) * np.sin(P @ (0.09, -0.12, 0.27)); fine_ = np.sin(P @ (0.9, 0.5, 0.4)) * np.sin(P @ (-0.6, 0.8, 0.7))
    return d - 5.2 * (out - 0.5) + 1.6 * np.clip(1 - crack / 0.9, 0, 1) + 1.3 * chip + 0.22 * fine_


def stone_face(P):
    """An old face the weather made and the elves finished, in centimetres from the middle: a brow like an overhang, deep eyes, a broken nose, a beard of hanging slabs."""
    M = clay.mirror(P); box_ = lambda c, s, r=0.8, turn=None: clay.block(M, c, s, r, turn); d = clay.pool(clay.egg(M, (0, 1, 4.0), (10.5, 11.0, 12.5)), clay.block(P, (0, 0.5, -4), (7.8, 8.6, 9.0), 2.0), k=3)
    d = clay.melt(d, box_((4.2, -9.6, 5.9), (6.4, 3.2, 1.7), 0.7, (0, -5, 0)), 0.8); d = clay.melt(d, box_((6.6, -7.8, -1.6), (2.6, 2.6, 1.7), 0.8, (0, -14, 0)), 1.0)  # overhang, cheekbones
    d = clay.melt(d, clay.block(P, (0.3, -11.0, 0.6), (1.7, 3.0, 4.6), 0.6, (-14, 0, 3)), 0.8); d = clay.melt(d, clay.block(P, (0, -11.6, -3.0), (2.7, 2.3, 1.2), 0.6), 0.6); d = clay.carve(d, clay.egg(M, (4.3, -11.4, 2.3), (3.0, 4.0, 1.9)), 0.5); d = clay.carve(d, box_((0, -11.0, -6.6), (4.4, 3.6, 0.45), 0.2, (0, 4, 0)), 0.4)
    for x, y, z, w_, l in ((0.0, -9.0, -12.6, 2.5, 5.2), (4.0, -8.0, -11.4, 2.0, 4.6), (7.2, -5.6, -9.6, 1.8, 4.4)): d = np.minimum(d, clay.block(M, (x, y, z), (w_, 2.2, l), 0.5, (5, 0, 0)))
    out, crack = ledges(P * (1, 1, 1) + (40, 9, 100), 5.6, 9.0, 2.0); face_ = np.clip((P[:, 1] + 9) / 4, 0.25, 1); chip = np.sin(P @ (0.5, 0.3, 0.2)) * np.sin(P @ (-0.3, 0.6, 0.25)); return d - 1.7 * (out - 0.5) * face_ + 0.45 * np.clip(1 - crack / 0.35, 0, 1) * face_ + 0.40 * chip


def strata(hexes, seed=0):
    """Every block its own grey, dark in the cracks, stained under the ledges."""
    a, b, c = (linear(h) for h in hexes)
    def tint(P): out, crack = ledges(P * 100); n = (1 + 0.16 * np.sin(P @ (23, 17, 11) + seed) * np.sin(P @ (-13, 21, 19)))[:, None]; moss = np.clip(np.sin(P @ (5, 4, 3) + seed) * 1.5 - 0.5, 0, 1)[:, None] * 0.55; C = a + (b - a) * out[:, None]; return (C + (c - C) * moss) * n * np.clip(0.45 + 0.35 * crack, 0, 1.05)[:, None]
    return tint


def snowy(P): return 0.9 * np.sin(P @ (19, 11, 5)) * np.sin(P @ (-9, 17, 7)) + 0.4 * np.sin(P @ (41, 37, 13))


def slam(guard):
    """Both fists over the head, and down on the ground in front."""
    both = lambda x, y, z, **k: dict(handR=(-x, y, z), handL=(x, y, z), **k)
    return moves.keys(guard, (0, {}), (1 / 8, both(0.50, -0.20, 1.40, spine=(-4, 0, 0), root=(0, 0.03, -0.06))), (2 / 8, both(0.40, -0.10, 1.95, spine=(-14, 0, 0), head=(4, 0, 0), root=(0, 0.06, 0.0), footL=(0, -0.10, 0.08))), (3 / 8, both(0.30, -0.16, 2.08, spine=(-18, 0, 0), head=(8, 0, 0), root=(0, 0.04, 0.02), footL=(0, -0.26, 0.10))),
        (4 / 8, both(0.20, -0.74, 1.00, spine=(42, 0, 0), head=(-34, 0, 0), root=(0, -0.16, -0.14), footL=(0, -0.34, 0))), (5 / 8, both(0.20, -0.70, 0.90, spine=(46, 0, 0), head=(-36, 0, 0), root=(0, -0.17, -0.18), footL=(0, -0.34, 0))), (6 / 8, both(0.36, -0.52, 0.94, spine=(26, 0, 0), head=(-22, 0, 0), root=(0, -0.10, -0.09), footL=(0, -0.24, 0))), (7 / 8, both(0.54, -0.34, 0.96, spine=(14, 0, 0), head=(-14, 0, 0), root=(0, -0.04, -0.03), footL=(0, -0.08, 0.04))), (1, {}))


def stone_giant(v):
    """A cliff with a face. The elves carved the eyes, and one morning they were open."""
    w = "abcd".index(v); J = dict(GIANT); g = Biped(J); g.skirt_span, g.build = (0.96, 0.52), (1.7, 1.7, 0.0); panels(g, 0.96, 0.52, 0.31, 0.27); g.fat.update(pelvis=2.6, spine=2.7, chest=2.9, neck=1.7, thighL=1.4, thighR=1.4); f = Body(g); f.size = 2.02; f.w = w; at = lambda n: V(g.bones[n][1]); hexes = ((0x7d7b75, 0x4b4d50, 0x4c5636), (0x80766a, 0x544b41, 0x505638), (0x6c747a, 0x434a52, 0x434f36), (0x7d7b75, 0x4b4d50, 0x4c5636))[w]; few = 1 if kit.fine else 3; tint = strata(hexes, w); lo, hi = (-104, -46, 0), (104, 40, 180)
    V_, F_, _ = clay.sculpt(lambda P: cliff(P, J), lo, hi, 1.2 if kit.fine else 2.0, ("cliff2", sorted((n, tuple(p)) for n, p in J.items()))); stone = paint(0xffffff, kind="stone", tint=True); bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")]; P = V_ * 0.01; lies = np.clip((normals(P, F_)[:, 2] - 0.62) * 5 + snowy(P), 0, 1) * np.clip((P[:, 2] - 1.38) * 12, 0, 1); C = tint(P); C = C + (linear(0xe6ebf0) - C) * lies[:, None]; rock_ = f.skin(bones, solid(P + (0, 0, 0.022) * lies[:, None], F_, stone, tint=C), sharp=12)  # snow on the shoulders
    grass = lambda hexes_, n, l, where, seed: f.skin(bones, fur(rock_, hair_paint(hexes_), n // few, l, flow=(0, 0, -1), lift=0.6, thick=0.0022 if kit.fine else 0.006, where=where, clump=0.6, group=16, curl=0.2, seed=seed), whole=True); up = lambda p, n: np.clip(n[:, 2] * 1.6 - 0.5, 0, 1) * (np.clip((n[:, 2] - 0.62) * 5 + snowy(p), 0, 1) * (p[:, 2] > 1.38) < 0.4); grass(0x6a7a34, 12000, 0.050, lambda p, n: up(p, n) * (np.sin(p @ (9, 7, 3)) > 0.1) + 1e-5, 1); grass(0x4e6430, 9000, 0.065, lambda p, n: up(p, n) * (p[:, 2] > 1.2) + 1e-5, 2); s0 = V(J["shoulder"])
    needle = leaf_paint((0x2a4a2c, 0x56763a)); trunk_ = V((0.12, 0.16, 1.60)); f.on("chest", tube([trunk_ - V((0, 0, 0.08)), trunk_ + V((0.03, 0.02, 0.18)), trunk_ + V((0.01, 0.03, 0.40))], [0.020, 0.014, 0.004], paint(0x5a4030, kind="leather", grain=0.9), seg=8), [crown(trunk_ + V((0.02, 0.02, 0.10 + 0.085 * i)), 0.105 - 0.024 * i, 130 if kit.fine else 70, needle, i) for i in range(4)])
    f.skin(["pelvis", "spine"], tube([(0.350 * math.sin(q), 0.0 + 0.318 * math.cos(q), 0.965 + 0.01 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 50)], [0.030] * 50, paint(0xb79c68, kind="leather", grain=0.9), seg=12, n=1))
    for name, y, wd, low in (("flapF", -0.305, 0.20, 0.42), ("flapB", 0.310, 0.22, 0.42)): o, tie = flap(g, name, (0, y, 0.95), wd, low, paint(TEAM), len(name) + w, rag=0.05); f.by(tie, o)
    for s, x in (("L", 1), ("R", -1)):
        c = at(f"hand{s}"); d = (c - at(f"fore{s}")).normalized(); q_ = c + d * 0.10; rough_ = paint(hexes[0], kind="stone"); knob = lambda p, r, i: engines.rock(tuple(p), r, i, rough_); f.on(f"hand{s}", knob(q_, 0.135, 3 + w), [knob(q_ + d * 0.085 + V((-0.02 * x + 0.066 * (i - 1.2), -0.045 - 0.02 * (i % 2), -0.02)), 0.058, 5 + i) for i in range(4)], knob(q_ + V((-0.09 * x, -0.085, 0.02)), 0.058, 11)); side = d.cross(V((0, 1, 0))).normalized(); over_ = d.cross(side); ring = [q_ + (side * math.cos(q) + over_ * math.sin(q)) * 0.122 - d * 0.13 for q in np.linspace(0, 6.283, 30)]; f.on(f"fore{s}", tube(ring, [0.020] * 30, paint(0xb79c68, kind="leather", grain=0.9), seg=8, n=1))
    H = at("head") + V((0, -0.085, 0.115)); s = 0.0172; tone = strata(hexes, w); flesh(f, stone_face, "cliffface4", ((-16, -19, -22), (16, 15, 21)), stone, "head", H, s, lambda Q: (lambda C, k: C + (linear(0xe6ebf0) - C) * k[:, None])(tone(Q * 0.01 * 2.6 + (0.4, 0.1, 1.0)), np.clip((Q[:, 2] - 11.6) * 1.2 + 1.2 * snowy(Q * 0.03), 0, 1)), 0.5); glow = paint(0x6fb4cc, glow=0.9); crag = f.ties[-1][0]
    f.on("head", [ball(H + V((x * 4.2, -8.9, 2.1)) * s, (0.95 * s, 0.6 * s, 0.55 * s), glow) for x in (-1, 1)], [fur(crag, hair_paint(c), n // few, 0.075, flow=(0, 0.1, -1), lift=0.35, thick=0.0022 if kit.fine else 0.0065, where=lambda p, n_, z=z: ((p[:, 2] < H.z - z * s) & (p[:, 1] < H.y) & (np.sin(p @ (31, 9, 22)) > -0.1)) * 1.0 + 1e-6, clump=0.7, group=22, curl=0.15, seed=21 + i) for i, (c, n, z) in enumerate(((0x5e6e34, 5000, 8.5), (0x808a48, 2500, 11)))])
    f.head_ = None; guard = dict(STAND, hips=(4, 0, -8), spine=(8, 0, -4), head=(-10, 0, 10), handR=(-0.62, -0.22, 0.98), haftR=(-0.3, -0.6, 0.6), handL=(0.60, -0.26, 1.00), haftL=(0.3, -0.6, 0.6)); go = dict(guard, hips=(4, 0, 0), handR=(-0.62, -0.14, 0.94), handL=(0.62, -0.14, 0.94)); f = wild(f, guard, go, moves.cleave(guard, 0.8, across=0.7)); f.moves["attack"] = slam(guard); f.moves["walk"] = moves.walk(go, 0.22, 0.13, 2.4, 0.034, 7, 0.14); f.blood = None; return f


one = lambda lens, look, pose, turn_, at=(0, 0, 0), **k: {**high({}, {}, {}, lens=lens), "look": look, "who": [("a", pose, turn_, at)], **k}
wind_blades.card = high(dict(handR=(-0.40, -0.38, 1.16), haftR=(-0.5, 0.0, 0.9), handL=(0.38, -0.40, 1.08), haftL=(0.5, 0.0, 0.9)), {}, {}); summit_pikes.card = high(dict(handR=(-0.30, -0.16, 1.02), haftR=(-0.12, -1, 0.40)), dict(haftR=(-0.05, 0.05, 1)), dict(haftR=(-0.05, 0.05, 1))); far_shots.card = {**high({}, {}, {}, lens=120), "close": 0.19, "look": (-0.10, 0, 1.26), "who": [("a", {}, 34, (0.13, 0, 0)), ("b", dict(handR=(-0.34, -0.36, 1.22), haftR=(-0.3, -0.8, 0.5), handL=(0.26, -0.24, 0.96), haftL=(-1, -0.15, 0.25)), 14, (-0.96, 0.80, 0))]}
wind_speakers.card = high(dict(handR=(-0.42, -0.36, 1.20), haftR=(-0.5, -0.6, 0.3), handL=(0.40, -0.34, 1.08), draw=(0, 1, 0)), *[dict(handL=(0.48, -0.12, 1.10), haftL=(0.34, 0.05, 1))] * 2); griffon_riders.card = one(82, (0.0, 0, 1.22), dict(trunk=(0, 0, 0.06), wing=(4, 6, 10), wrist=(4, 0, 6), crane=(6, 0, 14)), 26, close=0.125); sky_bolt.card = one(116, (0.04, 0, 1.08), dict(crew=(1.02, -0.32, -16), draw=(0, 1, 0)), 26, (-0.18, 0, 0), close=0.135); stone_giant.card = one(70, (0.0, 0, 2.72), dict(hips=(4, 0, 8), head=(-8, 0, -12)), 16, (0.05, 0, 0))
snow_leopards.card = {**high({}, {}, {}, lens=104), "close": 0.32, "look": (0.0, 0, 0.86), "from": (0.0, -8.0, 1.10), "who": [("a", dict(crane=(6, 0, -14), trunk=(0, 0, -0.05), hoofFR=(0, -0.18, 0), bite=(20, 0, 0)), 30, (-0.16, 0, 0)), ("b", dict(crane=(2, 0, -6), bite=(5, 0, 0)), 4, (0.60, 0.85, 0.0))]}
UNITS = (wind_blades, summit_pikes, far_shots, griffon_riders, sky_bolt, snow_leopards, wind_speakers, stone_giant)
