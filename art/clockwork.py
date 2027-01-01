"""The clockmakers' first eight: painted tin, two grandfather clocks, alarm clocks, locksmiths, pikes on springs, pistols, a crossbow that winds itself and a lighthouse lens."""
from ryole import *
from kingdom import two
from forge import hinge, eight
from engines import balk, oak
from rig import Body, Biped, Crawler, Crewed
from bugs import steam
from scipy.spatial.transform import Rotation, Slerp
import rig as R, moves

CARD = 0x2a7a8c


# ---------------------------------------------------------------- the works

class Works:
    """What a machine has besides its limbs: keys and cogs that turn, a pendulum, arms on springs, and seams where it comes apart. Goes before a skeleton: class Tin(Works, Biped)."""
    def part(self, name, parent, at, axis=(0, 1, 0), by="wind", k=1.0):
        """A bone of its own. `by`: "wind" turns it round `axis`, "swing" swings it, "reach" pushes it out along `axis`."""
        self.bones[name] = (parent, R.A(*at), R.A(*at) + R.unit(R.A(*axis)) * 0.1); self.__dict__.setdefault("driven", {})[name] = (axis, by, k)

    def seam(self, name, to, lies=(0, 0, 0), jump=0.3, hidden=False):
        """Where this bone, and all that hangs on it, comes to lie when the machine falls apart (control `off`). `hidden`: one sees it only then, like the spring inside."""
        self.__dict__.setdefault("seams", {})[name] = (R.A(*to), lies if isinstance(lies, np.ndarray) else R.turn(*lies), jump, hidden)

    def solve(self, c):
        c = {**R.STAND, **c}; out = super().solve(c); B = self.bones; u = min(1.0, max(0.0, c["off"][0]))
        for n, (axis, by, k) in getattr(self, "driven", {}).items():
            M, p = out[B[n][0]]; at = p + M @ (B[n][1] - B[B[n][0]][1]); out[n] = (M @ R.turn(*c["swing"]), at) if by == "swing" else (M, at + M @ R.unit(R.A(*axis)) * c["reach"][0] * k) if by == "reach" else (M @ R.about(axis, c["wind"][0] * k), at)
        for n, (to, lies, jump, hidden) in getattr(self, "seams", {}).items():
            if n not in out: M, p = out[B[n][0]]; out[n] = (M, p + M @ (B[n][1] - B[B[n][0]][1]))
            M, p = out[n]
            if u > 0:
                N = Slerp((0, 1), Rotation.from_matrix([M, lies]))(u).as_matrix(); q = p + (to - p) * (u, u, u * u) + (0, 0, 4 * jump * u * (1 - u))
                for b in self.kin(n):
                    if b in out: K, r = out[b]; out[b] = (N @ M.T @ K, q + N @ M.T @ (r - p))
            elif hidden: out[n] = (M * 0, p)
        return out

    def kin(self, n):
        """The bone and all that hangs on it."""
        if n not in self.__dict__.setdefault("kins", {}):
            up = lambda b: b == n or self.bones[b][0] is not None and up(self.bones[b][0]); self.kins[n] = [b for b in self.bones if up(b)]
        return self.kins[n]


class Tin(Works, Biped): pass
class Trestle(Works, Crawler): pass
class Cart(Works, Crewed): pass


def ticking(move, n=4, jolt=0.14):
    """Clockwork does not flow: `n` times in a move it goes to its next pose at once, a hair too far, and stands."""
    def new(t): k = t * n + 1e-6; i = math.floor(k); return move((i + float(np.interp(k - i, (0, 0.5, 1), (0, 1 + jolt, 1)))) / n)
    return new


def ratchet(guard, cocked, struck, held_=None):
    """The blow of a machine: cocked in three even clicks, let go at once, held, and back in clicks."""
    a, b = moves.keys(guard, (0, {}), (1, cocked)), moves.keys(guard, (0, {}), (1, held_ or struck)); return moves.keys(guard, (0, {}), *((i / 8, a(i / 3)) for i in (1, 2, 3)), (4 / 8, struck), (5 / 8, held_ or struck), (6 / 8, b(0.66)), (7 / 8, b(0.33)), (1, {}))


def wound(move, *at):
    """The key turns with the move: `at` are its degrees at even times."""
    T = np.linspace(0, 1, len(at)); return lambda t: {**move(t), "wind": (float(np.interp(t, T, at)), 0, 0)}


SPENT = (0, -12, -26, -40, 150, 330, 345, 355, 360)  # the key during a blow: wound back click by click, then it whirls


def drill(f, guard, attack, march=None, stride=0.24, lift=0.17, thick=0.18, way=0, late=0.22, **more):
    """All five moves of a machine on two legs. Struck down, it stops, topples and comes apart at its seams."""
    g = {**STAND, **guard}; fall = moves.die(g, thick=thick, way=way); part = lambda t: {**fall(t), "off": (min(1.0, max(0.0, (t - late) / 0.5)), 0, 0)}
    f.moves = dict(idle=wound(ticking(moves.idle(g, 0.45), 3), 0, 60, 60, 120, 120, 180, 180), walk=wound(ticking(moves.walk({**g, **(march or {})}, stride, lift, 0.45, 0.016, 0.0, 0.16), 4), 0, 45, 45, 90, 90, 135, 135, 180, 180), attack=wound(attack, *SPENT), hit=wound(moves.hit(g, 0.8), 0, 140, 170, 180), die=wound(part, 0, 220, 250, 260, 260), **more); f.guard = g; f.blood = None; return f


def old_brass(rough=0.50): return paint(0x80663a, metal=True, rough=rough + 0.04)  # dull and oily
def blued(): return paint(0x3a4a66, metal=True, rough=0.40)
def tin(): return paint(0xa2a6aa, metal=True, rough=0.52)
def walnut(shade=0): return paint((0x5c3a24, 0x4c2f1e, 0x6a452a)[shade % 3], kind="leather", grain=0.9, rough=0.42)
def enamel(hex=0xe6decb): return paint(hex, kind="feather", rough=0.26)  # not "bone": its scratches make a dial look like wood


def clear():
    """Glass: what lies behind it shows, less so where one looks along it."""
    if "clear" not in kit._paints: t = kit.Nodes("clear"); o = t.out; kit._paints["clear"] = t.m; o.inputs["Base Color"].default_value = kit.rgb(0x5f9a9c); o.inputs["Roughness"].default_value = 0.05; w = t.node("ShaderNodeLayerWeight"); w.inputs[0].default_value = 0.5; t.link(t.math("ADD", 0.30, t.math("MULTIPLY", w.outputs["Facing"], 0.65)), o.inputs["Alpha"])
    return kit._paints["clear"]


def cuff(f, mat, r=1.0):
    """A turned-back end of a sleeve, open where the hand comes out."""
    for s in "LR": a, b = joint(f, f"fore{s}"), joint(f, f"hand{s}"); f.on(f"fore{s}", tube([a.lerp(b, k) for k in (0.74, 0.80, 0.95)], [x * r for x in (0.050, 0.056, 0.052)], mat, seg=28, n=2, round_ends=False))


def shell(profile, mat, at=(0, 0, 0), deep=1.0, seg=48, raw=False):
    """A turned body, flattened front to back."""
    o = lathe(profile, mat, seg, raw=raw); m = Matrix.Diagonal((1, deep, 1, 1)); m.translation = V(at); o.data.transform(m); return o


def hoop(r, z, mat, t=0.010, wide=0.020, deep=1.0, y=0.0, n=44): return tube([(r * math.cos(q), y + r * deep * math.sin(q), z) for q in np.linspace(0, 6.283, n)], [(wide, t)] * n, mat, seg=8, n=1, side=(0, 0, 1))


def studs(pts, r, mat): return [lathe([(0, -1 * r), (0.72 * r, -0.7 * r), (r, 0), (0.72 * r, 0.7 * r), (0, r)], mat, 10, tuple(p), raw=True) for p in pts]


def round_(r, z, n, deep=1.0, y=0.0, q0=0.0): return [(r * math.cos(q), y + r * deep * math.sin(q), z) for q in np.linspace(q0, q0 + 6.283, n + 1)[:-1]]


def cog(r, w, mat, at=(0, 0, 0), turn=(0, 0, 0), teeth=14, hub=None):
    """A toothed wheel that faces -Y, with holes to make it lighter and a hub."""
    q = 2 * math.pi / teeth; edge = [(math.sin((i + a) * q) * r * k, math.cos((i + a) * q) * r * k) for i in range(teeth) for a, k in ((-0.32, 0.84), (-0.17, 1), (0.17, 1), (0.32, 0.84))]; dark = paint(0x17120c)
    return place([plate(edge, w, mat, 0.003), tube([(0, -w * 1.1, 0), (0, w * 1.1, 0)], [r * 0.22] * 2, hub or blued(), seg=16, n=1), [tube([(math.sin(a) * r * 0.52, -w * 0.53, math.cos(a) * r * 0.52), (math.sin(a) * r * 0.52, w * 0.53, math.cos(a) * r * 0.52)], [r * 0.17] * 2, dark, seg=14, n=1, round_ends=False) for a in np.linspace(0, 6.283, 6)[:-1]]], at, turn)


def key(size=0.40, mat=None, stem=0.45):
    """A winding key: its stem runs along +Y from 0, its two loops stand in the XZ plane."""
    m = mat or old_brass(0.42); r = size * 0.24; y = size * stem + r * 0.4; return [tube([(0, 0, 0), (0, y, 0)], [size * 0.055] * 2, m, seg=14, n=1), tube([(0, size * 0.05, 0), (0, size * 0.12, 0)], [size * 0.10] * 2, blued(), seg=16, n=1), box((size * 0.34, size * 0.10, size * 0.16), (0, y, 0), m, size * 0.03), [tube([(x * r * 1.25 + r * math.cos(q), y, r * 1.12 * math.sin(q)) for q in np.linspace(0, 6.283, 30)], [(size * 0.050, size * 0.078)] * 30, m, seg=10, n=1, side=(0, 1, 0)) for x in (-1, 1)]]


def on_back(f, at, size=0.40, bone="chest", to=(0.62, 0.30, 0.05), **k):
    """The key in its back, on a bone of its own. It drops out when the machine falls."""
    f.rig.part("key", bone, at); f.on("key", place(R.flat(key(size, **k)), at)); f.rig.seam("key", to, (84, 0, 30), 0.35)


def spring(a, b, r, turns=7, thick=0.012, mat=None):
    """A coil of steel from a to b."""
    a, b = V(a), V(b); z = (b - a).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); n = turns * 12; return tube([a.lerp(b, i / n) + (x * math.cos(6.283 * i / 12) + y * math.sin(6.283 * i / 12)) * r for i in range(n + 1)], [thick] * (n + 1), mat or tin(), seg=6, n=1)


def spills(f, at, to=(-0.40, -0.52, 0.10), size=1.0, bone="chest"):
    """What was inside: a spring that has come loose, and two cogs."""
    g = f.rig; g.bones["spring"] = (bone, R.A(*at), R.A(*at) + (0, 0, 0.1)); g.seam("spring", to, (0, 0, 40), 0.55, True); p = V(at); curl = lambda i: p + V((0.11 * size * math.cos(0.55 * i) + 0.0055 * i * size, 0.11 * size * math.sin(0.55 * i), 0.0042 * i * size)); f.on("spring", tube([curl(i) for i in range(64)], [0.012 * size] * 64, tin(), seg=6, n=1))
    for i, (x, y) in enumerate(((0.30, 0.10), (-0.06, -0.24))): n = f"loose{i}"; g.bones[n] = (bone, R.A(*at), R.A(*at) + (0, 0, 0.1)); g.seam(n, (to[0] + x * size, to[1] + y * size, 0.03), (90, 0, 50 * i), 0.45, True); f.on(n, cog((0.085, 0.060)[i] * size, 0.022, old_brass(), at, teeth=(12, 10)[i]))


def dial(r, at=(0, 0, 0), hour=7.0, band=True, rim=None, frame=0.09):
    """An enamel dial that faces -Y: ticks, a ring in the side's colour, blued hands."""
    ink_ = paint(0x1a1c22, kind="bone"); b = rim or old_brass(0.42); y = -0.012; flat_ = lambda r0, r1, y, mat, n=48: mesh([(math.sin(q) * k, y, math.cos(q) * k) for k in (r0, r1) for q in np.linspace(0, 6.283, n + 1)[:-1]], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat)
    hand_ = lambda h, long, wide: place(plate([(-wide * 0.45, -long * 0.18), (-wide * 0.35, long * 0.55), (-wide, long * 0.70), (0, long), (wide, long * 0.70), (wide * 0.35, long * 0.55), (wide * 0.45, -long * 0.18)], 0.008, ink_, 0.0), (0, -0.030, 0), (0, 30 * h, 0))
    return place([ball((0, 0.004, 0), (r, 0.022, r), enamel()), ring(r, r * frame, b, (0, 0, 0), "y", 48), flat_(r * 0.72, r * 0.93, -0.0215, paint(TEAM, kind="bone"), 48) if band else [], [place(box((r * (0.075 if i % 3 == 0 else 0.045), 0.006, r * 0.16), (0, -0.026, r * 0.825), enamel() if band else ink_, 0.0), (0, 0, 0), (0, 30 * i, 0)) for i in range(12)], hand_(hour, r * 0.50, r * 0.10), hand_(12 * (hour % 1), r * 0.80, r * 0.065), tube([(0, -0.02, 0), (0, -0.045, 0)], [r * 0.075] * 2, b, seg=16, n=1)], at)


def limbs(f, mat, joint_=None, arm=(0.056, 0.050, 0.044), leg=(0.078, 0.066, 0.056), cap=None, foot=None, arms="LR"):
    """Arms and legs that are turned pieces with a pin at each joint: nothing bends, it hinges."""
    st, c = joint_ or tin(), cap or old_brass(); at = lambda n: joint(f, n)
    for s in arms: a, b, e = at(f"arm{s}"), at(f"fore{s}"), at(f"hand{s}"); f.on(f"arm{s}", ball(a, arm[0] * 1.35, mat), tube([a, a.lerp(b, 0.90)], arm[:2], mat, seg=20)); f.on(f"fore{s}", hinge(b, arm[1] * 0.80, arm[1] * 0.92, st, c), tube([b.lerp(e, 0.10), b.lerp(e, 0.55), e], (arm[1], arm[1] * 1.04, arm[2]), mat, seg=20))
    for s in "LR":
        h, k, n = at(f"thigh{s}"), at(f"shin{s}"), at(f"foot{s}"); f.on(f"thigh{s}", ball(h, leg[0] * 1.12, mat), tube([h, h.lerp(k, 0.90)], leg[:2], mat, seg=20)); f.on(f"shin{s}", hinge(k, leg[1] * 0.80, leg[1] * 0.96, st, c, (1, 0, 0)), tube([k.lerp(n, 0.10), k.lerp(n, 0.5), n], (leg[1], leg[1] * 1.05, leg[2]), mat, seg=20))
        if foot: f.on(f"foot{s}", ball(n + V((0, 0.0, -0.01)), leg[2] * 1.15, st), foot(n, 1 if s == "L" else -1))


# ---------------------------------------------------------------- the people

FACES = [dict(age=0.75, frown=0.5, skin=0xc0906e, iris=0x6a7a80, nose=1.22, hook=0.5, cheek=1.08, fat=-0.2, long=1.05, lid=0.32, stubble=0.7, stubble_hex=0x8c867c), dict(age=0.20, frown=0.25, skin=0xcf9f80, lip=0xa86456, iris=0x5a7a52, jaw=0.84, chin=0.84, brow=0.74, nose=0.84, snub=0.7, fat=0.35, eye=1.08, blush=0.6, freckles=0.7, her=1.0),
         dict(age=0.05, frown=0.2, skin=0x8a5c40, iris=0x2c1a10, jaw=0.92, chin=0.90, brow=0.80, nose=1.05, snub=0.6, lips=1.12, fat=0.25, eye=1.06, lid=0.22), dict(age=0.60, frown=0.45, skin=0xb98468, lip=0x90544a, iris=0x54687a, jaw=0.96, chin=1.02, brow=0.84, nose=1.10, nose_long=0.3, cheek=1.20, fat=0.7, wide=1.08, long=0.96, lid=0.30, her=1.0),
         dict(age=0.40, frown=0.7, skin=0xc89a7c, iris=0x4a5a40, jaw=1.14, chin=1.16, brow=1.16, nose=1.18, snub=0.2, fat=0.5, wide=1.08, lid=0.28, stubble=0.8, stubble_hex=0x6a3a1c), dict(age=0.95, frown=0.45, skin=0xd0a68c, lip=0x9a6258, iris=0x5a86a0, jaw=0.90, chin=0.96, brow=0.82, nose=1.08, hook=0.5, cheek=1.16, fat=-0.3, lid=0.30, long=1.04, her=1.0),
         dict(age=0.30, frown=0.35, skin=0xa8764f, iris=0x3a2616, jaw=0.98, chin=0.92, brow=0.98, nose=1.26, hook=0.9, nose_long=0.4, cheek=1.12, fat=-0.4, wide=0.93, long=1.08, lid=0.26, stubble=0.8, stubble_hex=0x1c1410), dict(age=0.12, frown=0.3, skin=0x6a4430, lip=0x5e3630, iris=0x24140c, jaw=0.86, chin=0.86, brow=0.76, nose=0.96, snub=0.5, lips=1.16, cheek=1.12, eye=1.08, lid=0.20, her=1.0)]  # odd numbers are women
HAIR = (0x9a9488, 0xa8683a, 0x1c1410, 0x5a4632, 0x7a3e1c, 0xd2ccc2, 0x201612, 0x18100c)


def flash(f, s, tip, way, *grip):
    """The fire at the muzzle of what hand `s` holds, there while control `reach` says so: its first number for the right hand, the second for the left."""
    g = f.rig; hot, red, grey = paint(0xffe6a8, glow=7.0), steam(0xffa040, 0.65, 2.2), steam(0xd8d0c4, 0.26)
    fire_ = [tube([(0, 0, 0), (0, 0, 0.09), (0, 0, 0.32)], [0.014, 0.034, 0.003], hot, seg=12), [ball((0.022 * math.sin(2.4 * i), 0.022 * math.cos(2.4 * i), 0.07 + 0.065 * i), 0.026 + 0.010 * i, red) for i in range(5)], [ball((0.05 * math.sin(2.1 * i), 0.05 * math.cos(2.1 * i), 0.05 + 0.10 * i), 0.050 + 0.014 * i, grey) for i in range(4)]]; n = f"flash{s}"; m = V(way).to_track_quat("Z", "Y").to_matrix().to_4x4(); m.translation = V(tip); fire_ = R.flat(fire_); [(o.data.transform(m), o.__setitem__("as_is", True)) for o in fire_]
    g.bones[n] = (f"hand{s}", g.bones[f"hand{s}"][1], g.bones[f"hand{s}"][2]); f.on(n, held(g, s, fire_, *grip)); whole = g.solve
    def solve(c): out = whole(c); M, p = out[f"hand{s}"]; out[n] = (M * float({**R.STAND, **c}["reach"]["RL".index(s)] > 0.5), p); return out
    g.solve = solve


def maker(f, k, beard=None, style="short", **change):
    """Face `k` of the guild with its hair: "short", "wild", "bald", "tail" or "bun"."""
    h = Head(heads.face(**{"fair": 0.6, **FACES[k], "scalp": HAIR[k] if style != "bald" else FACES[k]["skin"], **change}), head_at(f)); h.brows(HAIR[k], 0.8 if k % 2 else 1.1); h.lashes(); h.beard(HAIR[k], beard) if beard else h.shaved(); f.on("head", h.parts)
    if style == "tail": tresses(f, h, HAIR[k], 0.24, k, 0.4)
    elif style != "bald": f.on("head", h.hair(HAIR[k], dict(short=3.0, wild=4.4, bun=4.4)[style], count=28000, back=(0.3, 1, -0.3), sides=(1.0, -0.4), lift=dict(short=0.28, wild=0.50, bun=0.05)[style], parted=1.4 if style == "short" else 0.0, seed=k))
    if style == "bun": n = len(h.parts); h.add(ball((0, 9.4, 7.0), (3.6, 3.2, 3.4), paint(HAIR[k]))); f.on("head", h.parts[n:], fur(h.parts[n], hair_paint(HAIR[k]), 5000 if kit.fine else 1600, 0.018, flow=(0.6, 0.2, 0.5), lift=0.12, thick=0.0010 if kit.fine else 0.003, clump=0.5))
    return h


def add(f, h, *things): n = len(h.parts); h.add(R.flat(things)); f.on("head", h.parts[n:])


def loupe(h, s=1, up=False, hug=0.0):
    """A watchmaker's glass on a wire: over one eye, or pushed up on the brow."""
    x, y, z = h.EYE; b = old_brass(0.42); dz = 6.6 if up else 0.0; dy = 0.6 if up else 0.0; c = lambda k: (s * x, y - k + dy, z + dz); return [tube([c(0.9), c(3.8)], [1.55, 2.05], paint(0x1c1a18, kind="leather"), seg=22, round_ends=False), ring(2.0, 0.26, b, c(3.8), "y", 26), ball(c(3.6), (1.8, 0.35, 1.8), paint(0x6f9aa4, kind="wet")), tube([(s * (x + 2.0), y - 2.0 + dy, z + dz), (s * 7.9, -1.0, z + 2.5 + 0.5 * dz), (s * 8.9, 2.0, z + 3.5 + 0.4 * dz)], [0.22] * 3, b, seg=8), tube([((8.9 - hug) * math.cos(q), 0.5 + (10.1 - hug) * math.sin(q), z + 4.6) for q in np.linspace(0, 6.283, 40)], [(0.75, 0.28)] * 40, leather(0x3a2618), seg=8, n=1, side=(0, 0, 1))]


def goggles_up(h):
    """Goggles pushed up into the hair."""
    o = R.flat(goggles(h)); [x.data.transform(Matrix.Diagonal((1.22, 1.25, 1.10, 1))) for x in o]; return place(o, (0, 1.0, 5.8), (-14, 0, 0))


def workshop(f, w, shirt=None, vest=None, hide=0x6a4528, hem=0.62, low=0.44, bare=0.62, k=0, legs=None, gloves=None, grip=(1.25, 1.25), shoe=0x3a2618):
    """What one wears at the bench: shirt with rolled sleeves, a waistcoat, a leather apron with things in its pocket."""
    trousers(f, paint(legs or (0x5a5248, 0x4a4a50, 0x5e4e3c, 0x4e5048)[w]), leather(shoe), tall=11, r=(0.092, 0.074, 0.056)); shirt = shirt or paint((0xcfc4a8, 0xc4b89c, 0xd6ccb4, 0xbcb096)[w]); coat(f, vest or shirt, 0.74, 1.0, 5 + w, loose=0.010, fold=0.5); sleeves(f, shirt, 1.06, to=bare, skin=FACES[k]["skin"], glove=gloves, grip=grip)
    ap = leather(hide); top_, *straps_ = bib(ap); f.skin(TORSO, over(f, top_, 0.045), straps_); o, tie = flap(f.rig, "apron", (0, -0.170, 0.99), 0.165, low, ap, 3 + w, rag=0.0); f.by(tie, lay(o, f.skirt)); f.skin(["pelvis", "spine"], *belt(0.985, 0.196, 0.160, leather(0x3c2818)))


def tool(kind, z=0.0):
    """Small things for a pocket or a belt, upright from 0."""
    st, wood = tin(), walnut(2); return dict(file=lambda: [tube([(0, 0, -0.07), (0, 0, 0.02)], [0.011, 0.013], wood, seg=10), box((0.020, 0.008, 0.15), (0, 0, 0.09), st, 0.002)], driver=lambda: [tube([(0, 0, -0.06), (0, 0, 0.03)], [0.012, 0.016], wood, seg=10), tube([(0, 0, 0.03), (0, 0, 0.13)], [0.005, 0.006], st, seg=8)], tongs=lambda: [tube([(x * 0.018, 0, -0.06), (x * 0.012, 0, 0.05), (0, 0, 0.09), (-x * 0.014, 0, 0.14)], [0.006] * 4, blued(), seg=8) for x in (-1, 1)])[kind]()


def pocketful(f, z=0.86, y=-0.215): f.skin(["pelvis"], [place(R.flat(tool(n)), (x, y, z), (4, a, 0)) for n, x, a in (("file", -0.07, -6), ("driver", 0.0, 3), ("tongs", 0.07, 8))], box((0.21, 0.018, 0.10), (0, y - 0.004, z - 0.03), leather(0x55361f), 0.006))


# ---------------------------------------------------------------- the units

ASIDE = dict(handL=(0.46, -0.06, 1.04), shield=(0.75, -0.65, 0.02))  # the shield makes room for the blade
STRAP = ((0.104, -0.020, 0.072), (0.100, -0.034, 0.0), (0.090, -0.046, -0.066), (0.056, -0.054, -0.118), (0.0, -0.056, -0.134))  # of the shako: down the cheek and under the chin


def tin_soldiers(v):
    """Painted coats, one size, one face. They march beautifully until they do not."""
    w = "abcd".index(v); f = Body(Tin(R.HUMAN)); g = f.rig; g.build = (1, 1, 0); f.w = w; f.size = 0.98; team, white, b, st = paint(TEAM, kind="bone", rough=0.58), enamel(0xdcd6c6), old_brass(0.42), tin(); black = paint(0x23242a, kind="bone", rough=0.30); D = 0.76; y0 = 0.012; at = lambda n: joint(f, n)
    trunk_ = [(0.0, 0.965), (0.165, 0.970), (0.176, 1.06), (0.206, 1.22), (0.210, 1.34), (0.150, 1.425), (0.075, 1.452), (0.0, 1.455)]; out = lambda x, z, more=0.0: V((x, y0 - more - D * math.sqrt(max(1e-4, float(np.interp(z, [p[1] for p in trunk_[1:]], [p[0] for p in trunk_[1:]])) ** 2 - x * x)), z))
    f.on("chest", shell(trunk_, team, (0, y0, 0), D), hoop(0.180, 0.985, white, 0.010, 0.026, D, y0), [tube([out(s * x, z, 0.004) for x, z in ((0.150, 1.385), (0.10, 1.29), (0.04, 1.18), (-0.02, 1.08), (-0.08, 1.00))], [(0.020, 0.006)] * 5, white, seg=8, side=(1, 0, 0)) for s in (-1, 1)], box((0.060, 0.014, 0.052), out(0, 1.155, 0.012), b, 0.006), studs([out(s * 0.060, z, 0.002) for z in (1.06, 1.25, 1.32, 1.38) for s in (-1, 1)], 0.0125, b), hoop(0.078, 1.448, white, 0.014, 0.022, 0.95, 0.01), [tube([(s * 0.13, 0.0, 1.425), (s * 0.235, 0.0, 1.415)], [(0.052, 0.012), (0.066, 0.014)], b, seg=14, side=(0, 1, 0)) for s in (-1, 1)], [tube([(s * 0.235 + 0.058 * math.cos(q), 0.062 * math.sin(q), 1.415), (s * 0.248 + 0.066 * math.cos(q), 0.070 * math.sin(q), 1.365)], [0.009, 0.007], b, seg=6, n=1) for s in (-1, 1) for q in np.linspace(0, 6.283, 13)[:-1]], tube([(0.0, y0 + D * 0.205, 1.02), (0.0, y0 + D * 0.214, 1.38)], [(0.007, 0.004)] * 2, st, seg=6, n=2))
    f.on("pelvis", shell([(0.0, 0.990), (0.160, 0.985), (0.196, 0.90), (0.238, 0.79), (0.246, 0.745), (0.232, 0.742), (0.0, 0.80)], team, (0, y0, 0), 0.84), hoop(0.247, 0.757, white, 0.007, 0.020, 0.84, y0))
    boot = lambda n, x: [ball(n + V((0, -0.075, -0.050)), (0.056, 0.125, 0.046), black), box((0.090, 0.210, 0.020), n + V((0, -0.065, -0.093)), black, 0.006)]; limbs(f, white, st, leg=(0.080, 0.068, 0.058), foot=boot, arms="")
    for s in "LR": k, n, a, e, p = at(f"shin{s}"), at(f"foot{s}"), at(f"arm{s}"), at(f"fore{s}"), at(f"hand{s}"); f.on(f"shin{s}", tube([k.lerp(n, 0.36), k.lerp(n, 0.66), n], [0.077, 0.070, 0.064], black, seg=22), tube([k.lerp(n, 0.33), k.lerp(n, 0.39)], [0.080] * 2, b, seg=22, n=1)); f.on(f"arm{s}", ball(a, 0.072, team), tube([a, a.lerp(e, 0.90)], [0.064, 0.054], team, seg=20)); f.on(f"fore{s}", hinge(e, 0.040, 0.050, st, b), tube([e.lerp(p, 0.08), p], [0.055, 0.050], team, seg=20), tube([e.lerp(p, 0.70), e.lerp(p, 1.0)], [0.063, 0.066], white, seg=20)); f.on(f"hand{s}", hand(g, s, white, 1.25))
    H = at("head") + V((0, -0.008, 0.115)); skin = enamel(0xd8a486); f.on("head", tube([at("neck"), H], [0.052, 0.052], st, seg=18), place(shell([(0.0, -0.125), (0.052, -0.118), (0.084, -0.070), (0.094, 0.0), (0.096, 0.070), (0.090, 0.12), (0.0, 0.13)], skin, deep=1.06), H), tube([H + V((0, -0.098, 0.028)), H + V((0, -0.120, -0.012)), H + V((0, -0.096, -0.022))], [0.010, 0.016, 0.010], skin, seg=12), [ball(H + V((s * 0.052, -0.082, -0.030)), (0.021, 0.010, 0.019), enamel(0xc47a62)) for s in (-1, 1)], [ball(H + V((s * 0.036, -0.094, 0.026)), (0.014, 0.008, 0.017), white) for s in (-1, 1)], [ball(H + V((s * 0.036, -0.102, 0.025)), (0.0075, 0.004, 0.012), black) for s in (-1, 1)], [tube([H + V((s * 0.018, -0.099, 0.056)), H + V((s * 0.040, -0.096, 0.062)), H + V((s * 0.058, -0.084, 0.054))], [0.004] * 3, black, seg=6) for s in (-1, 1)], [tube([H + V((0, -0.112, -0.034)), H + V((s * 0.028, -0.108, -0.038)), H + V((s * 0.054, -0.090, -0.026)), H + V((s * 0.066, -0.078, -0.008))], [0.006, 0.010, 0.007, 0.002], black, seg=8) for s in (-1, 1)], tube([H + V((-0.014, -0.099, -0.058)), H + V((0.014, -0.099, -0.058))], [0.0045] * 2, enamel(0x9a3c34), seg=8), [ball(H + V((s * 0.096, 0.0, 0.0)), (0.010, 0.018, 0.024), skin) for s in (-1, 1)])
    T = H + V((0, 0.004, 0.072)); f.on("head", place(lathe([(0.102, 0.0), (0.103, 0.05), (0.106, 0.14), (0.116, 0.235), (0.112, 0.245), (0.0, 0.240)], black, 40), T), hoop(0.106, T.z + 0.012, b, 0.006, 0.014, 1, T.y), hoop(0.117, T.z + 0.228, white, 0.006, 0.016, 1, T.y), place(plate([(0.105 * math.sin(q), -0.060 * math.cos(q)) for q in np.linspace(-1.5, 1.5, 15)], 0.010, black, 0.002), T + V((0, -0.095, 0.004)), (68, 0, 0)), ball(T + V((0, -0.110, 0.12)), (0.040, 0.010, 0.050), b), tube([H + V((x * a, y, z_)) for x, a, y, z_ in [(1, *q) for q in STRAP] + [(-1, *q) for q in STRAP[-2::-1]]], [0.006] * 9, b, seg=6)); top = T + V((0, -0.085, 0.215)); f.on("head", tube([top, top + V((0, -0.012, 0.09)), top + V((0, 0.0, 0.19)), top + V((0, 0.012, 0.235))], [0.017, 0.033, 0.030, 0.006], team, seg=16))
    out_ = [(0.215 * math.copysign(abs(math.sin(q)) ** 0.62, math.sin(q)), 0.330 * math.copysign(abs(math.cos(q)) ** 0.62, math.cos(q))) for q in np.linspace(0, 6.283, 33)[:-1]]; bend = 1.0; face = lambda x, z, y=-0.020: V((x, y + bend * x * x, z)); c = at("shield") + V((0, -0.12, -0.02)); bar = lambda pts, r=0.017: tube([face(*p) for p in pts], [(r, 0.004)] * len(pts), white, seg=8, side=(0, 1, 0), n=4)
    f.on("shield", place([plate(out_, 0.022, team, 0.004, bend), tube([face(x, z, 0) for x, z in out_ + out_[:1]], [0.0125] * 33, white, seg=8, n=1), [bar([(s * 0.062 + 0.046 * math.cos(q), 0.150 + 0.050 * math.sin(q)) for q in np.linspace(0, 6.283, 20)], 0.013) for s in (-1, 1)], bar([(0, 0.14), (0, -0.21)], 0.019), bar([(0, -0.16), (0.080, -0.16)], 0.016), bar([(0, -0.10), (0.060, -0.10)], 0.016)], c))
    f.on("handR", held(g, "R", sword(0.80, 0.036, 0.10, trim=b, wrap=black), 1.25)); f.trail = blade_line(g, "R", 0.30, 0.80); on_back(f, (0, 0.165, 1.24), 0.46); spills(f, (0, 0.0, 1.20))
    g.seam("head", (0.10, -0.72, 0.13), (12, 96, 30), 0.55); g.seam("armR", (-0.78, 0.10, 0.09), (4, 62, 20), 0.35); g.seam("shinL", (0.52, -0.62, 0.10), (-84, 0, 60), 0.20)
    guard = dict(handR=(-0.36, -0.22, 1.02), haftR=(-0.10, 0.02, 1), handL=(0.18, -0.34, 1.08), shield=(0.10, -1, 0.02), spine=(0, 0, -4), hips=(0, 0, -8), head=(0, 0, 10)); return drill(f, guard, ratchet({**STAND, **guard}, dict(handR=(-0.42, 0.02, 1.62), haftR=(-0.42, 0.42, 0.90), elbowR=(-1, 0.2, 0.2), spine=(-6, 0, -20), root=("+", 0, 0.05, 0), footL=("+", 0, -0.05, 0.10)), dict(handR=(-0.12, -0.52, 1.22), haftR=(0.12, -1, 0.10), elbowR=(-1, 0.2, -0.3), spine=(14, 0, 18), root=("+", 0, -0.20, -0.07), footL=("+", 0, -0.24, 0), stepR=("+", 18, 0, 0), **ASIDE), dict(ASIDE, handR=(0.02, -0.46, 1.00), haftR=(0.55, -0.85, -0.20), elbowR=(-1, 0, -0.4), spine=(18, 0, 24), root=("+", 0, -0.21, -0.09), footL=("+", 0, -0.24, 0), stepR=("+", 22, 0, 0))), dict(hips=(0, 0, 0), spine=(0, 0, 0)), 0.27, 0.22)


CASE = dict(hip=(0.135, 0.02, 0.60), spine=(0, 0.02, 0.66), chest=(0, 0.02, 0.72), neck=(0, 0, 1.40), head=(0, 0, 1.52), shoulder=(0.30, 0, 1.40), elbow=(0.34, 0.05, 1.12), wrist=(0.36, -0.05, 0.90), knee=(0.15, -0.035, 0.34), ankle=(0.155, 0.02, 0.095), toe=(0.17, -0.18, 0.03))


def pendulum_men(v):
    """Two grandfather clocks with legs. The pendulum has an edge."""
    w = "abcd".index(v); f = Body(Tin(CASE)); g = f.rig; g.build = (1.3, 1.3, 0); f.w = w; f.size = 1.10; b, st, wd, wd2, team = old_brass(0.42), tin(), walnut(w), walnut(w + 1), paint(TEAM, kind="bone", rough=0.36); dark = paint(0x140f0c); f.on("pelvis", box((0.40, 0.26, 0.10), (0, 0.02, 0.61), blued(), 0.02), tube([(-0.17, 0.02, 0.60), (0.17, 0.02, 0.60)], [0.050] * 2, st, seg=18, n=1))
    slab = lambda wide, deep, lo, hi, mat, e=0.012: box((wide, deep, hi - lo), (0, 0.02, (hi + lo) / 2), mat, e); f.on("chest", slab(0.56, 0.40, 0.655, 1.00, wd, 0.016), slab(0.60, 0.44, 0.645, 0.690, wd2), slab(0.60, 0.44, 0.985, 1.020, wd2, 0.014), slab(0.44, 0.31, 1.00, 1.60, wd), slab(0.60, 0.42, 1.575, 1.615, wd2, 0.014), slab(0.56, 0.38, 1.60, 2.06, wd, 0.016), slab(0.64, 0.45, 2.05, 2.095, wd2, 0.016))
    f.on("chest", box((0.44, 0.016, 0.22), (0, -0.184, 0.838), team, 0.006), [box((0.016, 0.28, 0.22), (s * 0.284, 0.02, 0.838), team, 0.006) for s in (-1, 1)], [tube([(x0, -0.196, z0), (x1, -0.196, z1)], [0.009] * 2, b, seg=8, n=1) for x0, z0, x1, z1 in ((-0.22, 0.728, 0.22, 0.728), (-0.22, 0.948, 0.22, 0.948), (-0.22, 0.728, -0.22, 0.948), (0.22, 0.728, 0.22, 0.948))], box((0.30, 0.012, 0.50), (0, -0.137, 1.30), dark, 0.0), [tube([(s * 0.165, -0.148, 1.04), (s * 0.165, -0.148, 1.56)], [(0.022, 0.012)] * 2, team, seg=8, n=1, side=(1, 0, 0)) for s in (-1, 1)], [[tube([(s * 0.082, -0.146, 1.56), (s * 0.082, -0.146, z)], [0.005] * 2, b, seg=6, n=1), tube([(s * 0.082, -0.150, z), (s * 0.082, -0.150, z - 0.17)], [0.030] * 2, b, seg=16, n=1)] for s, z in ((-1, 1.42), (1, 1.28))], [tube([(s * 0.262, -0.165, 1.62), (s * 0.262, -0.165, 2.04)], [0.022, 0.022], b, seg=12, n=1) for s in (-1, 1)])
    f.on("chest", place(R.flat(dial(0.215, hour=(11.9, 3.0, 11.9, 8.4)[w])), (0, -0.176, 1.830))); crown = [(-0.31, 2.09), (-0.31, 2.13), (-0.22, 2.18), (-0.12, 2.27), (-0.055, 2.27), (-0.045, 2.20), (0, 2.17), (0.045, 2.20), (0.055, 2.27), (0.12, 2.27), (0.22, 2.18), (0.31, 2.13), (0.31, 2.09)]; f.on("chest", place(plate(crown, 0.060, wd2, 0.008), (0, -0.12, 0)), [[ring(0.030, 0.012, b, (s * 0.085, -0.155, 2.235), "y", 20), place(lathe([(0.0, 0.0), (0.030, 0.01), (0.014, 0.035), (0.036, 0.075), (0.026, 0.110), (0.004, 0.165), (0.0, 0.170)], b, 20), (s * 0.285, -0.10, 2.115))] for s in (-1, 1)], place(lathe([(0.0, 0.0), (0.032, 0.01), (0.015, 0.04), (0.042, 0.085), (0.030, 0.125), (0.005, 0.20), (0.0, 0.205)], b, 20), (0, -0.12, 2.165)))
    foot = lambda n, x: [ball(n + V((0, -0.03, -0.035)), (0.088, 0.125, 0.058), wd2), [ball(n + V((i * 0.045, -0.140, -0.060)), (0.030, 0.045, 0.030), b) for i in (-1, 0, 1)]]; limbs(f, wd, st, leg=(0.090, 0.074, 0.060), foot=foot, arms="")
    for s in "LR": h, k, n = (joint(f, m + s) for m in ("thigh", "shin", "foot")); f.on(f"shin{s}", tube([k.lerp(n, t) for t in (0.18, 0.42, 0.75)], [0.068, 0.094, 0.066], wd2, seg=22), [tube([k.lerp(n, t), k.lerp(n, t + 0.08)], [0.080] * 2, b, seg=20, n=1) for t in (0.14, 0.78)])
    P = V((0, -0.262, 1.62)); long = 0.94; g.part("pend", "chest", P, by="swing"); edge = lambda a0, a1, r0, r1, n=24: [(r0 * math.sin(q), -r0 * math.cos(q)) for q in np.linspace(a0, a1, n)] + [(r1 * math.sin(q), -r1 * math.cos(q) + 0.055) for q in np.linspace(a1, a0, n)]; B = P - V((0, 0, long)); bright = paint(0xc2c8d0, metal=True, rough=0.34)
    f.on("chest", tube([(0, -0.16, 1.62), (0, -0.29, 1.62)], [0.026] * 2, b, seg=16, n=1)); f.on("pend", tube([P + V((0, 0, 0.05)), B + V((0, 0, 0.12))], [(0.017, 0.012)] * 2, bright, seg=10, n=2, side=(1, 0, 0)), place(plate(edge(-1.95, 1.95, 0.265, 0.185), 0.016, bright, 0.006), B), ball(B, (0.150, 0.036, 0.150), b), ring(0.150, 0.014, b, B, "y", 36), ball(B + V((0, -0.034, 0)), (0.050, 0.014, 0.050), team), tube([B + V((0, 0, -0.14)), B + V((0, 0, -0.20))], [0.022, 0.030], b, seg=12)); f.trail = "pend", tuple(B + V((0, 0, 0.0))), tuple(B - V((0, 0, 0.265)))
    on_back(f, (0, 0.20, 1.40), 0.46, to=(0.62, 0.50, 0.05)); spills(f, (0, 0.0, 1.50), (-0.55, -0.40, 0.10), 1.15); g.seam("pend", (-0.35, -1.02, 0.05), (-86, 0, 62), 0.10)
    guard = dict(root=(0, 0, 0), spine=(0, 0, 0), hips=(0, 0, -6), swing=(-3, 0, 0)); G = {**STAND, **guard}; f = drill(f, guard, None, stride=0.27, lift=0.16, thick=0.24); sway = lambda move, n, a: lambda t: {**move(t), "swing": (-3, a * math.sin(2 * math.pi * n * t + 0.4), 0)}; f.moves["idle"], f.moves["walk"] = sway(f.moves["idle"], 1, 15), sway(f.moves["walk"], 1, 24)
    f.moves["attack"] = wound(ratchet(G, dict(swing=(-14, 118, 0), hips=(0, -6, 8), spine=(-4, -4, 0), root=("+", 0, 0.04, 0), footL=("+", 0, -0.05, 0.09)), dict(swing=(-22, 8, 0), hips=(8, 0, 20), spine=(10, 0, 0), root=("+", 0, -0.22, -0.05), footL=("+", 0, -0.26, 0), stepR=("+", 14, 0, 0)), dict(swing=(-22, -78, 0), hips=(6, 6, -4), spine=(8, 5, 0), root=("+", 0, -0.22, -0.04), footL=("+", 0, -0.26, 0), stepR=("+", 14, 0, 0))), *SPENT)
    fall = f.moves["die"]; f.moves["die"] = lambda t: {**fall(t), "swing": (-3 - 20 * min(1, 2 * t), 40 * (1 - t), 0)}; return f


ALARM = dict(hip=(0.155, 0.0, 0.33), spine=(0, 0.0, 0.36), chest=(0, 0.0, 0.42), neck=(0, 0, 1.00), head=(0, 0, 1.06), shoulder=(0.385, 0.0, 0.74), elbow=(0.545, 0.03, 0.58), wrist=(0.600, -0.10, 0.42), knee=(0.180, -0.035, 0.205), ankle=(0.185, 0.02, 0.075), toe=(0.195, -0.15, 0.03))


def tick_tocks(v):
    """Alarm clocks on little feet, all set for the same time."""
    w = "abcd".index(v); f = Body(Tin(ALARM)); g = f.rig; g.build = (1.4, 1.4, 0); f.w = w; f.size = 1.08; b, st, team = old_brass(0.40), tin(), paint(TEAM, kind="bone", rough=0.32); c = V((0, 0, 0.71)); r = 0.365; shine = paint(0xb4b8bc, metal=True, rough=0.36)
    drum = lambda y0, y1, rr, mat: tube([c + V((0, y0, 0)), c + V((0, y1, 0))], [rr] * 2, mat, seg=56, n=1, round_ends=False); f.on("chest", drum(-0.150, 0.135, r, team), drum(0.130, 0.175, r * 0.92, b), ring(r * 1.01, 0.021, b, c + V((0, 0.13, 0)), "y", 56), studs([c + V((math.cos(q) * r * 1.02, 0.0, math.sin(q) * r * 1.02)) for q in np.linspace(0.26, 6.54, 13)[:-1]], 0.014, b))
    g.bones["face"] = ("chest", R.A(*c), R.A(*c) + (0, 0, 0.1)); f.on("face", place(R.flat(dial(r * 0.965, hour=7.0, band=False, frame=0.060)), c + V((0, -0.152, 0))), [place(cog(0.052, 0.012, b, teeth=10), c + V((0, -0.176, -0.155)))], ring(0.068, 0.006, blued(), c + V((0, -0.176, -0.155)), "y", 24))
    if w == 1: f.on("face", [tube([c + V((0.10, -0.179, 0.10)), c + V((0.17 * math.cos(q) + 0.10, -0.179, 0.10 + 0.17 * math.sin(q)))], [0.0035, 0.0015], paint(0x3a3c40), seg=5, n=1) for q in (0.3, 1.3, 2.6, 4.0, 5.2)])
    if w == 2: f.on("chest", place(box((0.13, 0.020, 0.10), (0, 0, 0), b, 0.004), c + V((0.27, -0.02, 0.255)), (90, 46, 0)))
    up = lambda s: V((s * 0.40, 0, 0.92)).normalized()
    for s, n in ((1, "bellL"), (-1, "bellR")): p = c + up(s) * (r + 0.055); g.bones[n] = ("chest", R.A(*p), R.A(*p) + (0, 0, 0.1)); f.on(n, aim(R.flat([lathe([(0.145, 0.0), (0.142, 0.035), (0.112, 0.085), (0.055, 0.112), (0.0, 0.118)], shine, 36), tube([(0.145 * math.cos(q), 0.145 * math.sin(q), 0.002) for q in np.linspace(0, 6.283, 36)], [0.010] * 36, b, seg=6, n=1), ball((0, 0, 0.125), 0.020, b)]), p, up(s))); f.on("chest", tube([c + up(s) * r * 0.96, p + up(s) * 0.03], [0.016] * 2, st, seg=10, n=1))
    f.on("chest", tube([c + V((0.25 * math.sin(q), 0.02, r + 0.05 + 0.20 * math.cos(q))) for q in np.linspace(-1.75, 1.75, 21)], [0.013] * 21, b, seg=8, n=1)); g.part("clapper", "chest", c + V((0, -0.02, r - 0.01)), by="swing"); f.on("clapper", tube([c + V((0, -0.02, r - 0.02)), c + V((0, -0.02, r + 0.125))], [0.012] * 2, st, seg=8, n=1), tube([c + V((-0.050, -0.02, r + 0.135)), c + V((0.050, -0.02, r + 0.135))], [0.030] * 2, st, seg=14, n=1))
    foot = lambda n, x: [ball(n + V((0, -0.055, -0.022)), (0.074, 0.120, 0.052), b), tube([n + V((0, 0, 0.02)), n + V((0, 0, -0.03))], [0.050, 0.062], b, seg=16)]; limbs(f, st, b, arm=(0.034, 0.030, 0.027), leg=(0.050, 0.045, 0.040), foot=foot)
    blade = lambda long, wide: [plate([(-0.010, 0.05), (-0.013, long * 0.50), (-wide, long * 0.66), (0, long), (wide, long * 0.66), (0.013, long * 0.50), (0.010, 0.05)], 0.013, paint(0xb8c0ca, metal=True, rough=0.32), 0.003), ring(0.024, 0.008, b, (0, 0, 0.03), "y", 18), tube([(0, 0, -0.07), (0, 0, 0.05)], [0.013] * 2, b, seg=10)]
    for s, l, wd in (("R", 0.70, 0.052), ("L", 0.46, 0.066)): f.on(f"hand{s}", hand(g, s, tin(), 1.25, size=1.05), held(g, s, R.flat(blade(l, wd)), 1.25, 0.95))
    f.trail = blade_line(g, "R", 0.25, 0.66); on_back(f, tuple(c + V((0, 0.17, 0))), 0.34, to=(0.55, 0.40, 0.04)); spills(f, tuple(c), (-0.42, -0.45, 0.10), 1.2)
    g.seam("face", (0.12, -0.72, 0.05), (-88, 0, 25), 0.65); g.seam("bellL", (0.72, -0.18, 0.08), (0, 150, 20), 0.75); g.seam("bellR", (-0.72, 0.02, 0.05), (0, -20, 0), 0.85)
    guard = dict(handR=(-0.42, -0.42, 1.30), haftR=(-0.42, 0.10, 0.90), handL=(0.42, -0.40, 1.16), haftL=(0.45, -0.45, 1), spine=(-3, 0, 0), hips=(0, 0, -8), root=(0, 0, 0)); G = {**STAND, **guard}
    f = drill(f, guard, None, stride=0.22, lift=0.24, thick=0.20, late=0.12); f.moves["attack"] = wound(ratchet(G, dict(handR=(-0.46, 0.0, 1.70), haftR=(-0.2, 0.35, 0.9), handL=(0.46, -0.10, 1.60), haftL=(0.2, 0.2, 1), spine=(-14, 0, 0), root=(0, 0.06, -0.10)), dict(handR=(-0.24, -0.70, 1.34), haftR=(0.10, -1, 0.05), handL=(0.30, -0.62, 1.20), haftL=(-0.10, -1, 0.0), spine=(20, 0, 8), root=(0, -0.42, 0.10), footL=(0, -0.50, 0.12), footR=(0, -0.22, 0.18), stepR=(30, 0, 0)), dict(handR=(-0.22, -0.72, 1.16), haftR=(0.15, -1, -0.25), handL=(0.28, -0.66, 1.08), haftL=(-0.15, -1, -0.2), spine=(24, 0, -6), root=(0, -0.46, -0.05), footL=(0, -0.52, 0), footR=(0, -0.26, 0.04), stepR=(16, 0, 0))), *SPENT)
    rattle = lambda move, a, n: lambda t: {**(c_ := move(t)), "swing": (0, a * (1 if int(t * n + 0.01) % 2 else -1), 0), "root": tuple(np.array(c_["root"]) + (0.012 * (a > 20) * (1 if int(t * n + 0.01) % 2 else -1), 0, 0))}
    for row, a, n in (("idle", 9, 6), ("walk", 13, 8), ("attack", 32, 8), ("hit", 28, 3)): f.moves[row] = rattle(f.moves[row], a, n)
    return f


def crowbar(long=1.18):
    """A bar of steel as thick as a thumb: a claw at one end, a chisel at the other."""
    m = paint(0x8a929e, metal=True, rough=0.42); z = long * 0.62; return [tube([(0, 0, z - long), (0, 0, 0), (0, 0, z - 0.06), (0.035, 0, z + 0.02), (0.110, 0, z + 0.03), (0.165, 0, z - 0.03)], [0.0165] * 5 + [0.013], m, seg=8, n=6), [tube([(0.155, y, z - 0.015), (0.215, y * 2.0, z - 0.095)], [(0.010, 0.013), (0.013, 0.003)], m, seg=8, side=(0, 1, 0)) for y in (-0.012, 0.012)], tube([(0, 0, z - long), (0, 0, z - long - 0.05), (0, 0, z - long - 0.10)], [(0.017, 0.017), (0.024, 0.010), (0.028, 0.003)], m, seg=8, side=(1, 0, 0)), tube([(0, 0, -0.12), (0, 0, 0.12)], [0.021] * 2, leather(0x3a2416), seg=12)]


def lock_plate():
    """The lock of a city gate, worn on the arm: iron, rivets, a brass keyhole with its cover pushed aside."""
    out = [(x * 0.205, z * 0.275) for x, z in ((-1, -0.86), (-0.82, -1), (0.82, -1), (1, -0.86), (1, 0.86), (0.82, 1), (-0.82, 1), (-1, 0.86))]; b = old_brass(0.42); hole = paint(0x100c08); return [plate(out, 0.055, iron(), 0.010), place(plate([(x * 0.74, z * 0.80) for x, z in out], 0.030, paint(TEAM, kind="bone"), 0.006), (0, -0.032, 0)), place(plate([(0.066 * math.sin(q) * (1 - 0.25 * (math.cos(q) < 0)), 0.115 * math.cos(q)) for q in np.linspace(0, 6.283, 25)[:-1]], 0.018, b, 0.004), (0, -0.054, 0.0)), tube([(0, -0.062, 0.030), (0, -0.068, 0.030)], [0.025] * 2, hole, seg=18, n=1, round_ends=False), place(plate([(-0.012, 0.02), (0.012, 0.02), (0.021, -0.066), (-0.021, -0.066)], 0.012, hole, 0.0), (0, -0.062, 0)), studs([(x * 0.178, -0.030, z) for x in (-1, 1) for z in (-0.24, -0.08, 0.08, 0.24)], 0.016, b), tube([(-0.12, 0.0, 0.27), (-0.12, 0.0, 0.36), (-0.07, 0.0, 0.41), (0.07, 0.0, 0.41), (0.12, 0.0, 0.36), (0.12, 0.0, 0.27)], [0.021] * 6, tin(), seg=12)]


def lock_breakers(v):
    """Locksmiths with crowbars and files. Every wall is a kind of lock."""
    w = "abcd".index(v); k = (4, 3, 0, 6)[w]; f = person(skirt=(0.97, 0.62), build=(1.06, 1.06, 0)); f.size = 1.0; g = f.rig; workshop(f, w, vest=paint(TEAM), k=k, hide=(0x5a3a22, 0x6e4a2c, 0x4e3422, 0x64442a)[w], low=0.50); scarf(f, paint(TEAM), (0.112, 0.100), 1.452, w, 1.0, 0.0); pocketful(f)
    h = maker(f, k, beard=(5.0, None, 2.6, 1.6)[w], style=("short", "bun", "bald", "short")[w]); add(f, h, loupe(h, 1, up=w in (0, 3), hug=0.7 * (w == 2))); w in (0, 3) and add(f, h, gunner_cap(leather((0x4a3020, 0, 0, 0x3a2c22)[w])))
    f.on("pelvis", ring(0.052, 0.006, tin(), (0.215, -0.05, 0.90), "x", 24), [place([tube([(0, 0, 0), (0, 0, -0.10)], [0.006] * 2, m, seg=8, n=1), ring(0.018, 0.005, m, (0, 0, 0.016), "x", 14), box((0.006, 0.030, 0.024), (0, 0.015, -0.090), m, 0.002)], (0.222, -0.05 + 0.024 * i, 0.835), (12 * i, 0, 0)) for i, m in ((-1, old_brass()), (0, tin()), (1, old_brass()))])
    f.on("handR", held(g, "R", R.flat(crowbar()), 1.2, 1.15, EDGE)); f.trail = blade_line(g, "R", 0.45, 0.74, 1.2, 1.15)
    if w % 2: f.on("shield", place(R.flat(lock_plate()), joint(f, "shield") + V((0, -0.13, 0.0)))); guard = dict(STAND, handR=(-0.46, -0.30, 1.12), haftR=(-0.42, 0.05, 1), handL=(0.22, -0.34, 1.06), shield=(0.12, -1, 0.05), spine=(6, 0, -6)); return settle(f, guard, dict(guard, hips=(0, 0, -5)), moves.cleave(guard))
    guard = two(dict(STAND, handR=(-0.30, -0.32, 1.14), haftR=(-0.50, 0.0, 1), elbowL=(1, 0.3, -0.5), spine=(6, 0, -6)), -0.26); return settle(f, guard, dict(guard, hips=(0, 0, -5), handR=(-0.34, -0.40, 1.16), haftR=(-0.60, -0.10, 1)), moves.cleave(guard, 1.05))


PIKER = dict(R.HUMAN, hip=(0.125, 0.02, 0.86), spine=(0, 0.03, 0.96), chest=(0, 0.02, 1.12), neck=(0, -0.05, 1.42), head=(0, -0.085, 1.46), shoulder=(0.285, 0.0, 1.33), elbow=(0.475, 0.04, 1.08), wrist=(0.600, -0.06, 0.86), knee=(0.150, -0.035, 0.48), ankle=(0.165, 0.03, 0.105), toe=(0.18, -0.16, 0.03))


def brass_pikes(v):
    """The spring in the arm drives the pike two feet farther than you expected."""
    w = "abcd".index(v); f = Body(Tin(PIKER)); g = f.rig; g.build = (1.25, 1.25, 0); f.w = w; f.size = 1.04; b, st, bl, team = old_brass(0.52), tin(), blued(), paint(TEAM, kind="bone", rough=0.36); D = 0.86; at = lambda n: joint(f, n)
    f.on("chest", shell([(0.0, 0.985), (0.170, 0.99), (0.215, 1.06), (0.268, 1.20), (0.274, 1.32), (0.215, 1.42), (0.12, 1.465), (0.0, 1.47)], b, (0, 0.01, 0), D, 56), hoop(0.222, 1.065, bl, 0.010, 0.022, D, 0.01), hoop(0.276, 1.26, bl, 0.010, 0.018, D, 0.01), studs(round_(0.284, 1.26, 20, D, 0.01), 0.0115, st), studs(round_(0.230, 1.065, 16, D, 0.01), 0.0115, st)); f.on("pelvis", shell([(0.0, 0.80), (0.155, 0.80), (0.200, 0.86), (0.196, 0.94), (0.160, 0.985), (0.0, 0.99)], bl, (0, 0.015, 0), D), hoop(0.206, 0.89, b, 0.012, 0.030, D, 0.015))
    y = lambda x, z: 0.01 - D * math.sqrt(max(0.001, float(np.interp(z, (0.99, 1.06, 1.20, 1.32, 1.42), (0.170, 0.215, 0.268, 0.274, 0.215))) ** 2 - x * x)) - 0.012; bib_ = mesh([V((u * (0.150 + 0.02 * k), y(u * (0.150 + 0.02 * k), z), z)) for k, z in zip(np.linspace(0, 1, 9), np.linspace(1.08, 1.385, 9)) for u in np.linspace(-1, 1, 15)], [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(8) for j in range(14)], team); bib_.modifiers.new("t", "SOLIDIFY").thickness = 0.016; f.on("chest", bib_, place(R.flat(dial(0.070, hour=3 + w, band=False, frame=0.14)), (0, y(0, 1.235) - 0.012, 1.235)))
    for name, y_, low in (("front", -0.195, 0.50), ("rear", 0.215, 0.50)): g.hang(name, "pelvis", (0, y_, 0.88), (0, y_ * 1.1, low), 30, 5, 0.4); f.on(name, [place(plate([(-0.105, 0.16 - 0.32 * 0), (0.105, 0.16), (0.095, 0.0), (0, -0.055), (-0.095, 0.0)], 0.012, team if i != 1 else st, 0.004), (0, y_ * (1.0 + 0.06 * i), 0.76 - 0.125 * i), (0, 0, 0)) for i in range(3)])
    foot = lambda n, x: [box((0.135, 0.255, 0.075), n + V((0, -0.065, -0.062)), b, 0.022), box((0.120, 0.080, 0.050), n + V((0, -0.195, -0.070)), st, 0.016)]; limbs(f, b, st, arm=(0.058, 0.050, 0.046), leg=(0.082, 0.070, 0.062), cap=bl, foot=foot, arms="L"); a, e, p = at("armR"), at("foreR"), at("handR"); f.on("armR", ball(a, 0.098, b), place(cog(0.105, 0.030, st, teeth=16), a + V((-0.055, 0, 0.0)), (0, 0, 78)), tube([a, a.lerp(e, 0.9)], [0.062, 0.050], bl, seg=18)); f.on("foreR", hinge(e, 0.052, 0.072, st, bl), tube([e.lerp(p, 0.06), p], [0.036, 0.036], bl, seg=16), spring(e.lerp(p, 0.10), e.lerp(p, 0.92), 0.068, 7, 0.0145), [tube([e.lerp(p, t), e.lerp(p, t + 0.07)], [0.086] * 2, b, seg=22, n=1) for t in (0.05, 0.90)]); f.on("armL", place(shell([(0.112, 0.0), (0.108, 0.05), (0.070, 0.095), (0.0, 0.108)], team, deep=1.0, seg=30), at("armL") + V((0.012, 0, -0.012)), (0, 22, 0)))
    for s in "LR": f.on(f"hand{s}", hand(g, s, st, 1.25, size=1.12, thick=1.1))
    H = at("head") + V((0, -0.010, 0.085)); f.on("head", tube([at("neck") + V((0, 0, -0.02)), H], [0.062, 0.062], bl, seg=18), place(lathe([(0.0, -0.105), (0.098, -0.105), (0.112, -0.085), (0.112, 0.055), (0.098, 0.110), (0.050, 0.150), (0.0, 0.158)], b, 40), H), hoop(0.115, H.z - 0.082, bl, 0.008, 0.018, 1, H.y), hoop(0.115, H.z + 0.060, bl, 0.008, 0.014, 1, H.y), box((0.150, 0.040, 0.034), H + V((0, -0.100, 0.012)), paint(0x0e0b08), 0.004), [ball(H + V((s * 0.036, -0.116, 0.012)), (0.015, 0.008, 0.013), paint(0x3a2412, kind="wet")) for s in (-1, 1)], [box((0.012, 0.012, 0.060), H + V((0.030 * i, -0.108 + 0.0045 * abs(i), -0.052)), paint(0x0e0b08), 0.002) for i in (-1, 0, 1)], tube([H + V((0, 0, 0.14)), H + V((0, 0, 0.36))], [0.008, 0.006], st, seg=8, n=1), ball(H + V((0, 0, 0.365)), 0.013, b), flag(H + V((0, 0, 0.35)), 0.22, 0.12, (1, 0.3, 0)))
    grip = at("handR"); thumb = g.haft["R"][0]; g.part("pike", "handR", grip, tuple(thumb), "reach"); f.on("pike", held(g, "R", R.flat([spear(2.15, wood=paint(0x7a5632, kind="bone", rough=0.55), blade=0.30, wide=0.046, low=0.36), tube([(0, 0, -0.30), (0, 0, 0.30)], [0.024] * 2, b, seg=14, n=1)]), 1.25, 1.05)); f.on("handR", held(g, "R", [tube([(0, 0, -0.09), (0, 0, 0.13)], [0.034] * 2, bl, seg=16, n=1)], 1.25, 1.05)); _, i, o = blade_line(g, "R", 0.95, 1.36, 1.25, 1.05); f.trail = "pike", i, o; f.thrusts = 0.08
    on_back(f, (0, 0.235, 1.26), 0.44); spills(f, (0, 0.0, 1.20)); g.seam("head", (0.16, -0.78, 0.10), (80, 0, 50), 0.50); g.seam("armL", (0.80, -0.20, 0.09), (0, -40, 60), 0.35); g.seam("pike", (-0.10, -0.52, 0.06), R.swing(R.unit(thumb), R.A(0.766, -0.643, 0)), 0.10)
    guard = dict(handR=(-0.32, -0.24, 0.98), haftR=(-0.14, -0.04, 1), handL=(0.50, -0.14, 0.92), haftL=(0, -1, 0.1), elbowL=(1, 0.5, -0.2), spine=(2, 0, -10), root=(0, 0, -0.02)); G = {**STAND, **guard}; low = dict(elbowR=(-1, 0.7, 0.1), elbowL=(1, 0.5, -0.3))
    return drill(f, guard, ratchet(G, dict(low, handR=(-0.40, 0.14, 1.16), haftR=(0.46, -0.88, 0.14), spine=(4, 0, -16), root=("+", 0, 0.08, -0.05), handL=(0.56, -0.20, 1.02), reach=(-0.14, 0, 0)), dict(low, handR=(-0.24, -0.34, 1.22), haftR=(0.10, -0.99, 0.06), spine=(12, 0, 12), root=("+", 0, -0.18, -0.09), footL=("+", 0, -0.22, 0), stepR=("+", 18, 0, 0), handL=(0.50, 0.16, 1.02), reach=(0.44, 0, 0)), dict(low, handR=(-0.22, -0.42, 1.18), haftR=(0.10, -0.99, 0.0), spine=(20, 0, 20), root=("+", 0, -0.28, -0.14), footL=("+", 0, -0.32, 0), stepR=("+", 26, 0, 0), handL=(0.46, 0.30, 1.16), elbowL=(1, 0.2, 0.3), head=("+", -8, 0, -6), reach=(0.56, 0, 0))), dict(haftR=(-0.06, -0.10, 1), hips=(0, 0, -4)), 0.22, 0.17, 0.24)


def pistol():
    """A wheel-lock: a grip in the fist along +Z with a brass ball below, the barrel along +X, and on its side the wheel that strikes the spark."""
    st, wood, b = paint(0x8c949e, metal=True, rough=0.42), walnut(2), old_brass(0.42); return [tube([(-0.030, 0, -0.085), (-0.005, 0, -0.02), (0.02, 0, 0.040), (0.09, 0, 0.066), (0.22, 0, 0.066)], [(0.018, 0.022), (0.017, 0.021), (0.018, 0.024), (0.018, 0.022), (0.014, 0.014)], wood, seg=12), ball((-0.036, 0, -0.100), 0.030, b), tube([(0.035, 0, 0.084), (0.40, 0, 0.084)], [0.0175, 0.0150], st, seg=14, n=1, round_ends=False), tube([(0.385, 0, 0.084), (0.415, 0, 0.084)], [0.019, 0.023], b, seg=14, n=1, round_ends=False), tube([(0.075, -0.030, 0.066), (0.075, 0.030, 0.066)], [0.031] * 2, b, seg=20, n=1, round_ends=False), tube([(0.075, -0.035, 0.066), (0.075, 0.035, 0.066)], [0.012] * 2, st, seg=12, n=1), tube([(0.12, -0.022, 0.075), (0.105, -0.026, 0.125), (0.080, -0.022, 0.112)], [0.006, 0.007, 0.005], st, seg=8), tube([(0.045, 0, 0.030), (0.055, 0, 0.0), (0.030, 0, -0.012)], [0.004] * 3, st, seg=6)]


def brace_of(guard):
    """Two pistols: the left one while the right waits beside the ear, then the right one before the smoke has gone."""
    ready = dict(handR=(-0.34, -0.26, 1.50), haftR=(0.05, 0.85, 0.50), elbowR=(-0.7, 0.2, -0.8)); aim_ = dict(ready, spine=(0, 0, -22), hips=(0, 0, -14), head=(2, 0, 26), handL=(0.62, -0.36, 1.44), haftL=(-0.02, 0.03, 1), elbowL=(0.2, 0.3, -1), footL=("+", 0, -0.12, 0), root=("+", 0, -0.04, -0.03)); second = dict(aim_, spine=(-2, 0, 24), hips=(0, 0, 0), head=(2, 0, -14), handR=(-0.52, -0.42, 1.46), haftR=(0.02, 0.03, 1), elbowR=(-0.2, 0.3, -1), handL=(0.34, -0.26, 1.50), haftL=(-0.05, 0.85, 0.50))
    return moves.keys(guard, (0, {}), (1 / 8, dict(aim_, handL=(0.46, -0.40, 1.20), root=("+", 0, 0, -0.02))), (2 / 8, aim_), (3 / 8, dict(aim_, head=(4, -4, 28))), (4 / 8, dict(aim_, spine=(-3, 0, -22), root=("+", 0, 0.02, -0.02), reach=(0, 1, 0))), (5 / 8, dict(second, spine=(-3, 0, 24), root=("+", 0, 0.04, -0.02), reach=(1, 0, 0))), (6 / 8, dict(second, handR=(-0.40, -0.40, 1.60), haftR=(0.02, 0.60, 0.80), spine=(-8, 0, 18), head=(4, 0, -8), root=("+", 0, 0.08, -0.02))), (7 / 8, dict(handR=(-0.24, -0.36, 1.12), haftR=(0.2, 0.4, 0.9), handL=(0.14, -0.38, 1.10), spine=(13, 0, 0), head=(16, 0, 4))), (1, {}))


def pistoleers(v):
    """Apprentices in leather aprons with a brace of wheel-lock pistols and no sense of danger."""
    w = "abcd".index(v); k = (1, 2, 7, 6)[w]; f = person(skirt=(0.97, 0.66), build=(0.94, 0.96, 0)); f.size = 0.94; g = f.rig; workshop(f, w, paint(TEAM), k=k, hide=(0x8a5a32, 0x7a4e2c, 0x94663c, 0x6e4a30)[w], low=0.56, bare=0.56, gloves=None, shoe=0x4a2e1c)
    h = maker(f, k, style=("wild", "wild", "bun", "short")[w], beard=None, age=0.0); add(f, h, goggles_up(h) if w != 1 else goggles(h)); scarf(f, paint((0xb8a47c, 0xa8946c, 0xc0b08c, 0x9c8a68)[w]), (0.108, 0.096), 1.446, w, 0.8, 0.0)
    f.skin(["spine", "chest"], *fit(f, sash([(0.17, 0.14, 1.36), (0.18, 0.0, 1.43), (0.12, -0.165, 1.35), (0.0, -0.200, 1.21), (-0.12, -0.180, 1.08), (-0.18, -0.02, 1.01)], 0.050, leather(0x3a2416), w))); f.skin(["spine", "chest"], [place(R.flat(pistol()), p, (0, a, 90 + 86), 0.92) for p, a in (((0.10, -0.232, 1.20), 38), ((0.0, -0.236, 1.06), 34))]); f.on("pelvis", place(R.flat(lathe([(0.0, 0.0), (0.040, 0.01), (0.044, 0.06), (0.020, 0.12), (0.012, 0.16), (0.0, 0.165)], old_brass(), 24)), (-0.215, -0.04, 0.78), (0, 14, 0)))
    for s in "RL": f.on(f"hand{s}", held(g, s, R.flat(pistol()), 1.25, 1.25)); flash(f, s, (0.42, 0, 0.084), (1, 0, 0), 1.25, 1.25)
    guard = dict(STAND, handR=(-0.34, -0.30, 1.46), haftR=(0.05, 0.80, 0.45), elbowR=(-0.8, 0.3, -0.8), handL=(0.34, -0.42, 1.06), haftL=(0, -0.1, 1), elbowL=(1, 0.5, -0.4), spine=(0, 0, -6)); return settle(f, guard, dict(guard, hips=(0, 0, -5)), brace_of(guard), 2.0)


def repeaters(v):
    """A crossbow, a crank and a drum of forty bolts on three legs. It never blinks."""
    w = "abcd".index(v); z = 0.86; J = dict(trunk=(0, 0, z), waist=(0, 0.16, z), tail=(0, 0.4, z), neck=(0, 0, z + 0.20), nose=(0, -0.6, z + 0.20), jaw=(0.05, -0.3, z + 0.2)); L = [((0.09, -0.07, z - 0.02), (0.30, -0.24, z - 0.24), (0.42, -0.40, 0.02)), ((0.004, 0.10, z - 0.02), (0.006, 0.36, z - 0.22), (0.008, 0.56, 0.02))]; f = Body(Trestle(J, L)); f.w = w; f.size = 1.08; g = f.rig; g.build = (1, 1, 0); b, st, bl, team, wd = old_brass(0.48), tin(), blued(), paint(TEAM, kind="bone", rough=0.36), walnut(w)
    f.on("trunk", place(lathe([(0.0, -0.12), (0.10, -0.12), (0.150, -0.07), (0.158, 0.02), (0.130, 0.07), (0.06, 0.09), (0.0, 0.09)], team, 40), (0, 0, z)), hoop(0.160, z - 0.02, b, 0.012, 0.026), studs(round_(0.170, z - 0.02, 12), 0.012, st), tube([(0, 0, z + 0.06), (0, 0, z + 0.18)], [0.046] * 2, bl, seg=18, n=1)); g.part("ring", "trunk", (0, 0, z + 0.105), (0, 0, 1), k=0.5); f.on("ring", place(cog(0.125, 0.024, b, teeth=18), (0, 0, z + 0.105), (90, 0, 0)))
    for s, x in (("L", 1), ("R", -1)):
        for i, (h, k, n) in enumerate(L):
            if i == 1 and s == "R": continue
            h, k, n = (V((p[0] * x, p[1], p[2])) for p in (h, k, n)); f.on(f"up{i}{s}", ball(h, 0.052, st), tube([h, k], [0.036, 0.030], wd, seg=14), tube([h.lerp(k, 0.55), h.lerp(k, 0.75)], [0.042] * 2, b, seg=14, n=1), ball(k, 0.046, b)); f.on(f"lo{i}{s}", tube([k, k.lerp(n, 0.5), k.lerp(n, 0.86)], [0.030, 0.034, 0.024], wd, seg=14), tube([k.lerp(n, 0.80), n], [0.028, 0.010], st, seg=12), tube([k.lerp(n, 0.24), k.lerp(n, 0.34)], [0.040] * 2, b, seg=14, n=1))
    t = z + 0.26; f.on("muzzle", balk((0, 0.44, t), (0, -0.56, t), 0.034, 0.040, wd), [box((0.012, 0.86, 0.030), (s * 0.040, -0.08, t), b, 0.003) for s in (-1, 1)], box((0.15, 0.24, 0.15), (0, 0.06, t - 0.03), bl, 0.014), studs([(s * 0.078, 0.06 + dy, t - 0.03 + dz) for s in (-1, 1) for dy in (-0.09, 0.09) for dz in (-0.05, 0.05)], 0.010, b)); bright = paint(0x98a2b0, metal=True, rough=0.36); prod = lambda s, back: tube([(0, -0.52, t + 0.01), (s * 0.20, -0.53 + 0.10 * back, t + 0.01), (s * 0.42, -0.50 + 0.36 * back, t + 0.01), (s * 0.52, -0.46 + 0.56 * back, t + 0.01)], [(0.030, 0.015), (0.028, 0.013), (0.020, 0.010), (0.013, 0.008)], bright, seg=8, side=(0, 0, 1), n=8)
    g.bones["load"] = ("muzzle", R.A(0, 0, t), R.A(0, 0, t + 0.1)); g.bones["slack"] = ("muzzle", R.A(0, 0, t), R.A(0, 0, t + 0.1)); cord = paint(0xd8ccae); f.on("load", [prod(s, 0.42) for s in (-1, 1)], [tube([(s * 0.52, -0.46 + 0.2352, t + 0.01), (0, -0.02, t + 0.045)], [0.006] * 2, cord, seg=6, n=1) for s in (-1, 1)], tube([(0, -0.02, t + 0.050), (0, -0.66, t + 0.050)], [0.010] * 2, paint(0xb08a54, kind="leather", grain=0.8), seg=8, n=1), spike((0, -0.64, t + 0.050), (0, -1, 0), 0.10, 0.020, bright)); f.on("slack", [prod(s, 0.12) for s in (-1, 1)], [tube([(s * 0.52, -0.46 + 0.0672, t + 0.01), (0, -0.40, t + 0.03)], [0.006] * 2, cord, seg=6, n=1) for s in (-1, 1)])
    d = V((0, 0.06, t + 0.21)); g.part("drum", "muzzle", d, (0, 1, 0), k=1.0); f.on("drum", tube([d + V((0, -0.150, 0)), d + V((0, 0.150, 0))], [0.158] * 2, team, seg=40, n=1, round_ends=False), [ring(0.160, 0.014, b, d + V((0, y, 0)), "y", 40) for y in (-0.150, 0.0, 0.150)], [tube([d + V((0.115 * math.cos(q), -0.215, 0.115 * math.sin(q))), d + V((0.115 * math.cos(q), -0.14, 0.115 * math.sin(q)))], [0.004, 0.015], bright, seg=8, n=1) for q in np.linspace(0, 6.283, 13)[:-1]], tube([d + V((0, -0.18, 0)), d + V((0, 0.18, 0))], [0.038] * 2, bl, seg=16, n=1)); f.on("muzzle", [tube([(s * 0.070, 0.20, t), (s * 0.052, 0.225, d.z), (0, 0.225, d.z + 0.02)], [0.014] * 3, b, seg=8) for s in (-1, 1)])
    c = V((-0.085, 0.06, t - 0.02)); g.part("crank", "muzzle", c, (1, 0, 0), k=-2.0); f.on("crank", tube([c, c + V((-0.07, 0, 0))], [0.018] * 2, st, seg=12, n=1), place(cog(0.082, 0.020, b, teeth=12), c + V((-0.030, 0, 0)), (0, 0, 90)), tube([c + V((-0.07, 0, 0)), c + V((-0.075, 0, 0.15))], [(0.014, 0.008)] * 2, st, seg=8, n=1), tube([c + V((-0.07, 0, 0.15)), c + V((-0.16, 0, 0.15))], [0.020] * 2, wd, seg=12, n=1))
    e = V((0.125, -0.13, t + 0.045)); f.on("muzzle", tube([e + V((0, 0.13, 0)), e + V((0, -0.02, 0)), e + V((0, -0.09, 0))], [0.040, 0.052, 0.068], b, seg=24, n=2, round_ends=False), ring(0.068, 0.011, bl, e + V((0, -0.09, 0)), "y", 28), ball(e + V((0, -0.080, 0)), (0.060, 0.022, 0.060), paint(0x1c3a44, kind="wet")), ring(0.036, 0.004, b, e + V((0, -0.098, 0)), "y", 24), tube([e + V((-0.05, 0.05, 0)), (0.03, -0.08, t)], [0.014] * 2, st, seg=8))
    pole = V((0.045, 0.40, t)); f.on("muzzle", tube([pole, pole + V((0, 0.02, 0.62))], [0.010, 0.008], b, seg=8, n=1), ball(pole + V((0, 0.02, 0.63)), 0.018, b), flag(pole + V((0, 0.02, 0.60)), 0.30, 0.17)); on_back(f, (0, 0.44, t), 0.30, "muzzle", (0.50, 0.55, 0.04), stem=0.35)
    spills(f, (0, 0.06, t), (0.45, -0.45, 0.10), 0.95, "muzzle"); g.seam("muzzle", (-0.10, 0.0, 0.10), (6, 14, 38), 0.05); g.seam("drum", (-0.55, -0.30, 0.16), (0, 0, 70), 0.30)
    legs, gd = moves.crawl({"load": (1, 0, 0)}, "spit", 0.23, 0.17, 0.8, -0.60, 0.4); aim_ = dict(tilt=(3, 0, 0), crane=(-3, 0, 0)); shot = lambda y, l, c: dict(aim_, trunk=(0, y, 0.0), crane=(c, 0, 0), load=(l, 0, 0)); fire = moves.keys(gd, (0, {}), (1 / 8, dict(trunk=(0, 0, -0.08), crane=(10, 0, 12))), (2 / 8, dict(aim_, trunk=(0, -0.08, -0.16), tilt=(8, 0, 0))), (3 / 8, dict(shot(-0.12, 1, -4), trunk=(0, -0.12, -0.18), tilt=(9, 0, 0))), (4 / 8, dict(shot(0.34, 0, -14), tilt=(-15, 0, 0))), (5 / 8, dict(shot(-0.06, 1, -4), trunk=(0, -0.06, -0.14), tilt=(6, 0, 0))), (6 / 8, dict(shot(0.30, 0, -12), tilt=(-13, 0, 0))), (7 / 8, dict(trunk=(0, 0.04, 0))), (1, {}))
    sink = moves.keys(gd, (0, dict(trunk=(0.02, 0.10, 0.03), tilt=(-10, 8, 0))), (1 / 6, dict(trunk=(0.02, 0.06, -0.12), tilt=(8, -12, 0), hoofFL=(0.10, -0.06, 0))), (2 / 6, dict(trunk=(0.0, 0.02, -0.45), tilt=(-6, 16, 0), hoofFL=(0.22, -0.12, 0), hoofFR=(-0.16, 0.10, 0))), (3 / 6, dict(trunk=(0, 0, -0.68), tilt=(-4, 12, 0), hoofFL=(0.26, -0.16, 0), hoofFR=(-0.20, 0.12, 0))), (1, dict(trunk=(0, 0, -0.68), tilt=(-4, 12, 0), hoofFL=(0.26, -0.16, 0), hoofFR=(-0.20, 0.12, 0))))
    look = lambda t: {**gd, "crane": (0, 0, (-14, 2, 14)[int(t * 3 + 0.01) % 3] + 0.0), "load": (1, 0, 0)}
    f.moves = dict(idle=wound(look, 0, 0, 30, 30, 60, 60, 90), walk=wound(ticking(legs["walk"], 4), 0, 45, 45, 90, 90, 135, 135, 180, 180), attack=wound(fire, 0, 10, 20, 30, 90, 180, 270, 330, 360), hit=wound(moves.keys({**gd, "load": (1, 0, 0)}, (0, dict(trunk=(0.03, 0.16, 0.03), tilt=(-20, 12, 0), crane=(-12, 0, 24))), (1 / 3, dict(trunk=(0.02, 0.10, -0.12), tilt=(10, -10, 0), crane=(10, 0, -16))), (2 / 3, dict(trunk=(0, 0.03, -0.04), tilt=(-3, 3, 0), crane=(0, 0, 8))), (1, {})), 0, -30, 0), die=wound(lambda t: {**sink(t), "off": (min(1, max(0, (t - 0.2) / 0.5)), 0, 0)}, 0, 120, 160, 160)); f.guard = {**gd, "load": (1, 0, 0)}; f.blood = None; f.lens = tuple(e)
    whole = g.solve
    def solve(c_): out = whole(c_); M, p = out["muzzle"]; full = {**R.STAND, **c_}["load"][0] > 0.5; q = p + M @ (g.bones["load"][1] - g.bones["muzzle"][1]); out["load"], out["slack"] = (M * float(full), q), (M * float(not full), q); return out
    g.solve = solve; return f


def rolling(f, guard, attack, roll=90, stand=None, fall=None):
    """All five moves of a machine on wheels that nobody pushes: it winds down its spring in even jerks."""
    g = {**R.STAND, "load": (1, 0, 0), **guard}; TAU = 2 * math.pi
    walk = ticking(lambda t: {**g, "roll": (roll * t, 0, 0), "frame": (0, 0, 0.012 * abs(math.sin(2 * TAU * t))), "lean": (2.4 * math.sin(2 * TAU * t), 2.0 * math.sin(TAU * t), 0)}, 4, 0.2)
    hit = moves.keys(g, (0, dict(frame=(0, 0.06, 0.05), lean=(-7, 6, 0), beam=("+", -8, 0, 0))), (1 / 3, dict(frame=(0, 0.05, 0), lean=(3, -3, 0), beam=("+", 4, 0, 0))), (2 / 3, dict(frame=(0, 0.02, 0), lean=(-1, 0, 0))), (1, {}))
    die = moves.keys(g, (0, dict(frame=(0, 0.05, 0.06), lean=(-7, 7, 0))), (1 / 6, dict(frame=(0, 0.03, 0.0), lean=(4, -8, 2), off=(0.15, 0, 0))), (2 / 6, dict(frame=(0, 0, -0.10), lean=(6, -11, 4), off=(0.45, 0, 0), roll=(30, 0, 0))), (3 / 6, dict(frame=(0, 0, -0.17), lean=(9, -19, 7), post=(8, 14, 0), off=(0.8, 0, 0), roll=(46, 0, 0))), (4 / 6, dict(frame=(0, 0, -0.12), lean=(8, -25, 8), post=(12, 22, 0), off=(1, 0, 0), roll=(50, 0, 0))), (1, dict(frame=(0, 0, -0.13), lean=(8, -24, 8), post=(12, 22, 0), off=(1, 0, 0), roll=(50, 0, 0))))
    f.moves = dict(idle=wound(stand or (lambda t: g), 0, 60, 60, 120, 120, 180, 180), walk=wound(walk, 0, 45, 45, 90, 90, 135, 135, 180, 180), attack=wound(attack, *SPENT), hit=wound(hit, 0, 140, 170, 180), die=wound(die, 0, 220, 250, 260, 260)); f.guard = g; f.blood = None; return f


def cart_wheel(r, w, at, spokes=8, mat=None, rim=None):
    """A light wheel: brass rim, steel tyre, turned spokes in the side's colour."""
    c = V(at); m, b = mat or paint(TEAM, kind="bone", rough=0.4), rim or old_brass(); go = lambda q, k: c + V((0, math.cos(q) * r * k, math.sin(q) * r * k)); q_ = np.linspace(0, 6.283, 41); return [tube([go(q, 0.92) for q in q_], [(w * 0.5, r * 0.075)] * 41, b, seg=8, n=1, side=(1, 0, 0)), tube([go(q, 1.0) for q in q_], [(w * 0.58, 0.009)] * 41, iron(), seg=8, n=1, side=(1, 0, 0)), tube([c + V((-w * 1.2, 0, 0)), c + V((w * 1.2, 0, 0))], [r * 0.17] * 2, b, seg=18, n=1), tube([c + V((-w * 1.6, 0, 0)), c + V((w * 1.6, 0, 0))], [r * 0.08] * 2, blued(), seg=12, n=1), [tube([go(q, 0.14), go(q, 0.5), go(q, 0.88)], [r * 0.045, r * 0.062, r * 0.045], m, seg=10, n=3) for q in np.linspace(0, 6.283, spokes + 1)[:-1]]]


def burning_glass(v):
    """A lighthouse lens on a cart. On clear days it can light a pipe at two hundred paces, or a general."""
    w = "abcd".index(v); C = {n: (x * 0.44, y, r) for n, x, y, r in (("wheelL", 1, 0.40, 0.34), ("wheelR", -1, 0.40, 0.34), ("smallL", 1, -0.46, 0.24), ("smallR", -1, -0.46, 0.24))}; z = 1.30; f = Body(Cart(R.HUMAN, dict(pivot=(0, 0.0, z), post=(0, 0.62, 0.5), load=(0, -0.42, z)), C)); f.w = w; f.size = 1.12; g = f.rig; b, st, bl, wd, team = old_brass(0.42), tin(), blued(), walnut(w), paint(TEAM, kind="bone", rough=0.36); glass = pale = clear()
    [f.on(n, cart_wheel(c[2], 0.040, c)) for n, c in C.items()]; f.on("frame", [balk((s * 0.27, -0.62, 0.46), (s * 0.27, 0.72, 0.46), 0.032, 0.046, wd) for s in (-1, 1)], [balk((-0.28, y, 0.46), (0.28, y, 0.46), 0.032, 0.040, wd) for y in (-0.60, 0.10, 0.70)], [tube([(-0.44, c[1], c[2]), (0.44, c[1], c[2])], [0.022] * 2, bl, seg=12, n=1) for c in (C["wheelL"], C["smallL"])], [balk((s * 0.27, c[1], 0.44), (s * 0.27, c[1], c[2]), 0.022, 0.030, bl) for s in (-1, 1) for c in (C["wheelL"], C["smallL"])])
    f.on("frame", place(lathe([(0.0, 0.0), (0.30, 0.0), (0.30, 0.045), (0.24, 0.06), (0.0, 0.06)], bl, 44), (0, 0, 0.50)), studs(round_(0.275, 0.555, 14), 0.013, b), box((0.36, 0.30, 0.24), (0, 0.44, 0.62), team, 0.014), [box((0.38, 0.32, 0.024), (0, 0.44, q), b, 0.006) for q in (0.50, 0.74)], place(R.flat(dial(0.085, hour=11.2, band=False, frame=0.12)), (0.196, 0.44, 0.62), (0, 0, 90)), [tube([(s * 0.20, 0.0, 0.54), (s * 0.44, 0.0, 0.72), (s * 0.640, 0.0, 0.98), (s * 0.660, 0.0, z)], [0.034, 0.032, 0.028, 0.030], b, seg=16) for s in (-1, 1)], [ball((s * 0.665, 0.0, z), 0.050, bl) for s in (-1, 1)])
    for i, (n, at, r, k) in enumerate((("cog1", (0.0, 0.262, 0.60), 0.115, 1.0), ("cog2", (0.172, 0.262, 0.655), 0.075, -1.5))): g.part(n, "frame", at, k=k); f.on(n, cog(r, 0.024, (b, st)[i], at, teeth=(18, 12)[i]))
    O = V((0, 0, z)); rr = 0.575; f.on("beam", ring(rr, 0.044, b, O, "y", 72), ring(rr + 0.012, 0.030, team, O + V((0, -0.045, 0)), "y", 72), ring(rr + 0.012, 0.030, team, O + V((0, 0.045, 0)), "y", 72), studs([O + V((math.cos(q) * (rr + 0.046), 0, math.sin(q) * (rr + 0.046))) for q in np.linspace(0, 6.283, 25)[:-1]], 0.015, bl), ball(O + V((0, -0.02, 0)), (0.170, 0.090, 0.170), pale), [tube([O + V((k * math.cos(q), -0.022, k * math.sin(q))) for q in np.linspace(0, 6.283, 61)], [(0.024, 0.030 + 0.005 * (i % 2))] * 61, (glass, pale)[i % 2], seg=6, n=1, side=(0, 1, 0)) for i, k in enumerate((0.205, 0.255, 0.305, 0.355, 0.405, 0.455, 0.505))], [tube([O + V((math.cos(q) * 0.175, 0.012, math.sin(q) * 0.175)), O + V((math.cos(q) * 0.55, 0.012, math.sin(q) * 0.55))], [0.011] * 2, b, seg=8, n=1) for q in np.linspace(0.393, 6.676, 9)[:-1]], ring(0.182, 0.013, b, O + V((0, -0.03, 0)), "y", 40), [tube([O + V((s * (rr - 0.01), 0, 0)), O + V((s * (rr + 0.10), 0, 0))], [0.030] * 2, st, seg=14, n=1) for s in (-1, 1)])
    e = O + V((0, -0.44, 0)); f.on("beam", [tube([O + V((math.cos(q) * rr, -0.02, math.sin(q) * rr)), e + V((math.cos(q) * 0.125, 0, math.sin(q) * 0.125))], [0.013, 0.011], b, seg=8, n=1) for q in (0.785, 2.356, 3.927, 5.498)], ring(0.125, 0.020, b, e, "y", 36), ball(e, (0.112, 0.036, 0.112), pale), tube([O + V((0.33, 0.06, 0.50)), O + V((0.33, -0.10, 0.50)), O + V((0.33, -0.26, 0.50))], [0.026, 0.032, 0.040], bl, seg=16, n=1), [tube([O + V((0.33, y, 0.42)), O + V((0.33, y, 0.50))], [0.010] * 2, b, seg=8, n=1) for y in (0.0, -0.06)])
    hot = paint(0xffe49a, glow=5.0); beam_ = steam(0xffdc8a, 0.13, 1.3); g.bones["load"] = ("beam", R.A(*(e + V((0, -0.04, 0)))), R.A(*(e + V((0, -0.04, 0.1))))); f.on("load", ball(e + V((0, -0.05, 0)), (0.070, 0.035, 0.070), hot), tube([e + V((0, -0.05, 0)), e + V((0, -0.50, 0)), e + V((0, -1.10, 0))], [0.012, 0.008, 0.004], hot, seg=16), tube([e + V((0, -0.02, 0)), e + V((0, -0.60, 0)), e + V((0, -1.20, 0))], [0.125, 0.075, 0.030], beam_, seg=20))
    p = V((-0.20, 0.66, 0.52)); f.on("post", tube([p, p + V((0, 0.03, 1.42))], [0.015, 0.011], b, seg=8, n=1), ball(p + V((0, 0.03, 1.44)), 0.026, b), flag(p + V((0, 0.03, 1.39)), 0.44, 0.27, (-1, 0, 0))); g.part("key", "frame", (0.04, 0.60, 0.62)); f.on("key", place(R.flat(key(0.42)), (0.04, 0.60, 0.62))); spills(f, (0, 0.40, 0.62), (0.62, -0.66, 0.10), 1.1, "frame"); g.seam("beam", (-0.10, -0.62, 0.62), (-28, 14, 10), 0.10)
    guard = dict(beam=(-10, 0, 0), load=(0, 0, 0), crew=(0, 0, 0)); G = {**R.STAND, **guard}; aim_ = ratchet(G, dict(beam=(-46, 0, 0), lean=(-2, 0, 0)), dict(beam=(6, 0, 0), lean=(3, 0, 0), frame=(0, 0.03, 0), load=(1, 0, 0)), dict(beam=(8, 0, 0), lean=(-2, 0, 0), frame=(0, 0.06, 0.01), load=(1, 0, 0)))
    def attack(t): c = aim_(t); return {**c, "load": (float(np.interp(t * 8, (1, 2, 3, 3.6, 4, 5, 6, 7), (0, 0.16, 0.30, 0.34, 1.0, 0.72, 0.18, 0))), 0, 0)}
    whole = g.solve  # `load` is how long the ray is
    def solve(c): out = whole(c); M, p = out["beam"]; out["load"] = (M * {**R.STAND, **c}["load"][0], p + M @ (g.bones["load"][1] - g.bones["beam"][1])); return out
    g.solve = solve
    return rolling(f, guard, attack, 135, lambda t: {**G, "beam": (-10 - 4 * (int(t * 3 + 0.01) % 3), 0, 0)})


def guild(a, b, c, **k): return card(a, b, c, **{"team": CARD, "look": (0.02, 0, 1.50), **k})
def alone(look, lens, facing=16, at=(0, 0, 0), pose=None, v="a"): return {**guild({}, {}, {}, lens=lens), "look": look, "close": 0, "from": (0.0, -7.0, max(1.2, look[2] + 0.1)), "who": [(v, pose or {}, facing, at)]}
def three(look, lens, a, b, c, near=0.0): return {**guild({}, {}, {}, lens=lens), "look": look, "close": 0, "who": [("a", a, 18, (0.02, -0.45, 0)), ("b", b, -20, (-0.62 - near, 0.55, 0)), ("c", c, 34, (0.62 + near, 0.55, 0))]}


stiff = dict(hips=(0, 0, 0), spine=(0, 0, 0), head=(0, 0, 0)); tin_soldiers.card = three((0.02, 0, 1.52), 150, dict(stiff, handL=(0.30, -0.32, 0.90)), dict(stiff, handL=(0.32, -0.28, 0.98)), dict(stiff, handL=(0.32, -0.28, 0.98)), -0.06); pendulum_men.card = {**three((0.0, 0, 1.62), 98, {}, {}, {}), "look": (0.0, 0, 1.54), "who": [("a", dict(swing=(-4, 20, 0)), 20, (-0.40, -0.35, 0)), ("b", dict(swing=(-4, -24, 0)), -14, (0.62, 0.45, 0))]}
tick_tocks.card = {**three((0.0, 0, 0.84), 89, {}, {}, {}, 0.46), "from": (0.0, -7.0, 1.30)}; lock_breakers.card = guild(dict(handR=(-0.36, -0.34, 1.12), haftR=(-0.42, -0.10, 1), two=(0, 0, 0), handL=(0.30, -0.34, 1.04)), dict(handL=(0.34, -0.28, 0.94)), dict(two=(0, 0, 0), handR=(-0.40, -0.24, 1.10), haftR=(-0.30, -0.25, -1), handL=(0.32, -0.20, 0.98)))
brass_pikes.card = three((0.02, 0, 1.40), 142, dict(handR=(-0.42, -0.26, 1.06), haftR=(-0.30, -0.10, 1), two=(0, 0, 0), handL=(0.40, -0.26, 1.00), head=(0, 0, -8)), dict(two=(0, 0, 0), haftR=(-0.05, 0.05, 1)), dict(two=(0, 0, 0), haftR=(-0.05, 0.05, 1)), 0.04); pistoleers.card = guild(dict(handR=(-0.52, -0.22, 1.30), haftR=(-0.45, 0.75, 0.50), elbowR=(-0.7, 0.2, -0.8), handL=(0.40, -0.10, 0.88)), dict(handL=(0.36, -0.10, 0.86), handR=(-0.42, -0.22, 1.42), haftR=(0.05, 0.85, 0.50), elbowR=(-0.7, 0.2, -0.8)), dict(handL=(0.36, -0.20, 1.46), haftL=(-0.05, 0.85, 0.50), elbowL=(0.7, 0.2, -0.8), handR=(-0.36, -0.08, 0.86)))
repeaters.card = {**three((0.02, 0, 1.20), 138, dict(crane=(2, 0, 4)), {}, {}, 0.12), "from": (0.0, -7.0, 1.50)}; burning_glass.card = alone((0.02, 0, 1.30), 98, 24, pose=dict(beam=(-6, 0, 0)))
UNITS = (tin_soldiers, pendulum_men, tick_tocks, lock_breakers, brass_pikes, pistoleers, repeaters, burning_glass)
