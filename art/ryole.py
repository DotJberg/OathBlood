"""The mages of Ryole: long white coats, brass frames, clear blue light in glass. Scholars first and soldiers since Tuesday."""
from humans import *
from rig import Steed, Mounted, Crewed
from highlands import aside, gown, mantle as cape_
from elves import TRAIL
from rivers import cuffs, cloths, afoot, EASY
from beastfolk import comet, conjure

COLD = 0x5ab4f2; CARD = 0x5a6fd0
import bpy, engines, moves

FACES = [dict(age=0.45, frown=0.5, skin=0xbd8866, iris=0x4f86b0, nose=0.98, nose_long=0.4, cheek=1.16, fat=-0.35, long=1.06, wide=0.95, stubble=0.7, stubble_hex=0x3a2a20), dict(age=0.12, frown=0.15, skin=0x7c5038, lip=0x74403a, iris=0x3a2a1a, jaw=0.82, chin=0.80, brow=0.72, nose=0.86, snub=0.3, lips=1.14, fat=0.12, wide=0.97, lid=0.18, low=0.20, eye=1.12, blush=0.3, her=1.0),
         dict(age=1.0, frown=0.6, skin=0xc89c80, iris=0x7f98a8, nose=1.18, hook=0.8, cheek=1.18, fat=-0.5, wide=0.97, lid=0.35, stubble=0.5, stubble_hex=0xb0aca4), dict(age=0.10, frown=0.25, skin=0xcd9c7e, lip=0xa0584e, iris=0x5a7f4a, jaw=0.81, chin=0.78, brow=0.76, nose=0.78, snub=0.6, fat=0.10, wide=0.94, long=0.98, lid=0.16, low=0.20, eye=1.14, freckles=0.9, her=1.0),
         dict(age=0.22, frown=0.35, skin=0xc0926c, iris=0x2a1c14, jaw=0.98, chin=0.94, brow=0.82, nose=0.92, snub=0.4, cheek=1.22, fat=0.35, wide=1.05, lid=0.34, slant=0.2, stubble=0.3, stubble_hex=0x17110f), dict(age=0.85, frown=0.5, skin=0xb98a6c, lip=0x8a544c, iris=0x6a5a3a, jaw=0.90, chin=0.90, brow=0.80, nose=1.02, hook=0.6, cheek=1.20, fat=-0.35, long=1.04, wide=0.94, lid=0.34, her=1.0),
         dict(age=0.55, frown=0.55, skin=0x5a3b2a, lip=0x54342e, iris=0x2c1a10, jaw=1.08, chin=1.05, brow=1.06, nose=1.18, snub=0.4, lips=1.18, fat=0.8, wide=1.07, lid=0.31, stubble=0.4, stubble_hex=0x1c1410), dict(age=0.30, frown=0.45, skin=0xd0a286, lip=0xa0645a, iris=0x4a78a0, jaw=0.90, chin=0.92, brow=0.76, nose=0.92, nose_long=0.4, hook=0.3, cheek=1.26, fat=-0.4, long=1.06, wide=0.95, lid=0.29, her=1.0)]  # even numbers are men, odd ones women
HAIR = (0x3a2a20, 0x17110f, 0xcfccc6, 0x7a3e20, 0x14100e, 0x8c857c, 0x1c1614, 0xa88654)
WHITE = (0xd8d2c4, 0xcfcabf, 0xddd8cc, 0xc8c4ba); kit.silks |= {*WHITE}


def light(glow=3.0, hex=COLD): return paint(hex, glow=0.5 * glow)  # weaker than white-hot, so it stays blue
def brass_(rough=0.36): return paint(0x7f6238, metal=True, rough=rough + 0.17)  # handled every day, never polished
def ring(r, thick, mat, at=(0, 0, 0), axis="z", n=36, flat=None):
    at = V(at); f = {"z": lambda c, s: V((c, s, 0)), "y": lambda c, s: V((c, 0, s)), "x": lambda c, s: V((0, c, s))}[axis]; return tube([at + f(math.cos(q), math.sin(q)) * r for q in np.linspace(0, 6.283, n)], [flat or thick] * n, mat, seg=10, n=1, side=dict(z=(0, 0, 1), y=(0, 1, 0), x=(1, 0, 0))[axis])


def scholar(f, k, glasses=False, beard=None, style="short", grow=None, **change):
    """Face `k` of the academy with its hair: "short", "long", "tail" or "bun"."""
    h = Head(heads.face(**{"fair": 0.8, **FACES[k], "scalp": HAIR[k], **change}), head_at(f)); h.brows(HAIR[k], 0.75 if k % 2 else 1.0); h.lashes(); h.beard(HAIR[k], beard) if beard else h.shaved()
    f.on("head", h.parts)
    if style in ("long", "tail"): tresses(f, h, HAIR[k], 0.30 if style == "long" else 0.22, k, 1.0 if style == "long" else 0.35)
    else: f.on("head", h.hair(HAIR[k], 3.4 if style == "short" else 4.4, count=28000, back=(0.3, 1, -0.3), sides=(1.0, -0.4), lift=0.28 if style == "short" else 0.05, parted=1.6 if style == "short" else 0.0, seed=k))
    if style == "bun": n = len(h.parts); h.add(ball((0, 9.4, 7.0), (3.6, 3.2, 3.4), paint(HAIR[k]))); f.on("head", h.parts[n:], fur(h.parts[n], hair_paint(HAIR[k]), 5000 if kit.fine else 1600, 0.018, flow=(0.6, 0.2, 0.5), lift=0.12, thick=0.0010 if kit.fine else 0.003, clump=0.5))
    if glasses:
        x, y, z = h.EYE; m = brass_(); n = len(h.parts); h.add([ring(1.95, 0.17, m, (s * x, y - 2.35, z - 0.1), "y", 26) for s in (-1, 1)] + [tube([(-1.35, y - 2.5, z + 0.35), (0, y - 2.9, z + 0.75), (1.35, y - 2.5, z + 0.35)], [0.16] * 3, m, seg=8)] + [tube([(s * (x + 1.9), y - 2.0, z + 0.3), (s * 7.4, -2.0, z + 0.6), (s * 7.9, 1.2, z + 0.2)], [0.15] * 3, m, seg=8) for s in (-1, 1)]); f.on("head", h.parts[n:])
    return h


def robe_(f, w, hem=0.34, seed=3, mat=None, wide=1.0, buttons=True):
    """The coat of the academy: white wool, a hem and a stand-up collar in the side's colour, brass buttons to the belt."""
    top = f.rig.skirt_span[0]; (gown if hem < 0.6 else coat)(f, mat or paint(WHITE[w]), hem, wide, seed, fold=1.15, edge=paint(TEAM)); f.skin(["pelvis", "spine"], *belt(top, 0.174, 0.140, leather(0x5a3a24))); f.skin(["chest", "neck"], tube([(0.088 * math.sin(q), 0.020 - 0.082 * math.cos(q), 1.462 - 0.016 * math.cos(q)) for q in np.linspace(0.25, 6.033, 30)], [(0.032, 0.008)] * 30, paint(TEAM), seg=10, n=1, side=(0, 0, 1)))
    if not buttons: return
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); cloth = f.under.evaluated_get(dg); front = lambda x, z: (lambda hit: hit[1].y if hit[0] else -0.160)(cloth.ray_cast((x, -1.0, z), (0, 1, 0)))
    f.skin(["spine", "chest"], [ball((x, front(x, z) - 0.003, z), (0.0115, 0.007, 0.0115), brass_()) for z in np.linspace(1.05, 1.32, 5) for x in (-0.048, 0.048)])  # sewn on where the cloth is


def travel_hat(mat, band):
    """Soft felt with a wide brim, for people who ride in all weathers."""
    if kit.fine: return headgear.felt_hat(mat, band)
    o = lathe([(0.1, 15.6), (4.2, 15.5), (6.9, 14.4), (8.3, 11.4), (9.0, 7.2), (9.6, 5.6), (13.5, 4.9), (17.2, 5.3), (17.3, 4.8), (13.5, 4.3), (9.0, 4.6)], mat, 80, (0, 0.9, 0), wobble=lambda q, k: 1.08 + 0.02 * k * math.sin(3 * q + 1)); o["room"] = (8.4, 9.2, 0.9, 4.4, 99, 12.4)
    for v in o.data.vertices: r = math.hypot(v.co.x, v.co.y - 0.9); v.co.z += 0.045 * max(0, r - 10) * abs(v.co.x) * 0.5 - 0.10 * max(0, r - 10) * (v.co.y < 0) * (abs(v.co.x) < 9)
    return [o, tube([(9.45 * math.cos(q), 0.9 + 9.75 * math.sin(q), 6.9) for q in np.linspace(0, 6.283, 40)], [(0.5, 1.2)] * 40, band, seg=8, n=1, side=(0, 0, 1))]


def gunner_cap(mat):
    """A close cap of leather against the sparks."""
    if kit.fine: return headgear.leather_cap(mat)
    o = lathe([(0.1, 13.4), (3.6, 13.0), (6.6, 11.2), (8.5, 7.8), (8.9, 4.4), (8.7, 2.6)], mat, 64, (0, 0.9, 0), wobble=lambda q, k: 1.08); o["room"] = (8.4, 9.2, 0.9, 3.0, 99, 10.6)
    seam = lambda a: tube([(r * 1.09 * math.cos(a) * s, 0.9 + r * 1.09 * math.sin(a) * s, z) for s, r, z in [(1, 8.8, 4.4), (1, 8.5, 7.8), (1, 6.7, 11.2), (1, 3.7, 13.0), (0, 0, 13.6), (-1, 3.7, 13.0), (-1, 6.7, 11.2), (-1, 8.5, 7.8), (-1, 8.8, 4.4)]], [(0.16, 0.55)] * 9, leather(0x2e1f14), seg=8, n=5, side=(-math.sin(a), math.cos(a), 0))  # sewn from six pieces
    return [o, *map(seam, (0.52, 1.57, 2.62)), tube([(9.3 * math.cos(q), 0.9 + 9.7 * math.sin(q), 3.3) for q in np.linspace(0, 6.283, 40)], [(0.35, 0.9)] * 40, leather(0x2e1f14), seg=8, n=1, side=(0, 0, 1))]


def goggles(h):
    """Round smoked glass in brass cups on a strap: one sees the glass, and the window in it."""
    x, y, z = h.EYE; b, hide = brass_(), leather(0x3a2618); return [[tube([(s * x, y - 0.4, z), (s * x, y - 2.2, z)], [2.05, 1.85], hide, seg=24), ring(1.80, 0.27, b, (s * x, y - 2.3, z), "y", 28), ball((s * x, y - 2.05, z), (1.72, 0.62, 1.72), paint(0x3f6f80, kind="wet")), ball((s * x - 0.55, y - 2.60, z + 0.62), (0.42, 0.08, 0.26), paint(0xffffff, glow=0.9))] for s in (-1, 1)] + [tube([(-0.85, y - 2.0, z + 0.2), (0.85, y - 2.0, z + 0.2)], [0.32] * 2, hide, seg=8), tube([(8.5 * math.cos(q), 0.4 + 9.3 * math.sin(q), z + 0.3) for q in np.linspace(-0.62, 3.76, 26)], [(0.75, 0.22)] * 26, hide, seg=8, n=1, side=(0, 0, 1))]


def focus_key(f):
    """What the crew of a light gun carries on the card: a brass rod with a lens in a ring, to turn the glasses with."""
    b = brass_(); kit.fine and f.on("handL", held(f.rig, "L", R.flat([tube([(0, 0, -0.55), (0, 0, 0.36)], [0.012, 0.011], b, seg=12), tube([(0, 0, -0.10), (0, 0, 0.12)], [0.018] * 2, leather(0x3a2616), seg=12), ring(0.062, 0.010, b, (0, 0, 0.43), "y", 28), ball((0, 0, 0.43), (0.056, 0.012, 0.056), paint(0x6fb4d0, kind="wet"))]), 1.2))


def mantle(f, mat=None, low=1.20, clasp=True, seed=4):
    """A short cape of the side's colour round the shoulders, over the seams of the sleeves."""
    cape_(f, mat or paint(TEAM), low, seed=seed, folds=0.085)
    if clasp: f.on("chest", ball((0, -0.112, 1.435), (0.022, 0.012, 0.022), brass_()), ball((0, -0.124, 1.435), (0.011, 0.007, 0.011), light(2.5)))


def goes_out(f, *names):
    """The light on these bones is gone once its bearer is down."""
    g = f.rig; whole, fall = g.solve, f.moves["die"]; f.moves["die"] = lambda t: {**fall(t), "draw": (0, 0, -1 if t > 0.15 else 0)}
    def solve(c):
        out = whole(c); dark = c.get("draw", (0, 0, 0))[2] < -0.5
        for n in names:
            if n not in out: up, at, _ = g.bones[n]; turned, p = out[up]; out[n] = (turned, p + turned @ (np.array(at) - g.bones[up][1]))
            if dark: out[n] = (out[n][0] * 0, out[n][1])
        return out
    g.solve = solve; return f


def lamp_in(f, s, *parts):
    """Light that burns in hand `s`, on a bone of its own (see goes_out)."""
    B = f.rig.bones; B[f"glow{s}"] = (f"hand{s}", *B[f"hand{s}"][1:]); f.on(f"glow{s}", *parts)


def leggings(f, w, tall=17): trousers(f, paint((0x4a4e5a, 0x54504c, 0x3f4654, 0x5a5650)[w]), leather(0x4a3224), r=(0.064, 0.072, 0.054), tall=tall)


def flask(r=0.05, at=(0, 0, 0), glow=3.0):
    """A glass ball with light in it, in a cage of brass."""
    c = V(at); return [ball(c, r * 0.80, light(glow)), *[ring(r, r * 0.10, brass_(), c, a, 24) for a in "xyz"], ball(c + V((-r * 0.35, -r * 0.62, r * 0.45)), r * 0.16, paint(0xffffff, glow=5.0))]


def pane(wide=0.30, tall=0.44, runes=True, hex=COLD):
    """A sheet of light in a thin frame: bright edges, a pale middle one can nearly see through, writing that burns."""
    out = [(-wide * 0.5, tall * 0.42), (0, tall * 0.56), (wide * 0.5, tall * 0.42), (wide * 0.5, -tall * 0.30), (0, -tall * 0.56), (-wide * 0.5, -tall * 0.30)]; edge = [V((x, 0, z)) for x, z in out]; bars = [tube([edge[i], edge[(i + 1) % 6]], [0.0050] * 2, light(4.0, hex), seg=8, n=1) for i in range(6)]
    lines = [tube([edge[i].lerp(edge[j], t), edge[k].lerp(edge[l], t)], [0.0013] * 2, light(1.6, hex), seg=6, n=1) for (i, j, k, l) in ((0, 5, 2, 3),) for t in np.linspace(0.08, 0.92, 9)] + [tube([edge[0].lerp(edge[2], t) + V((0, 0, 0.03)), edge[5].lerp(edge[3], t)], [0.0013] * 2, light(1.6, hex), seg=6, n=1) for t in np.linspace(0.12, 0.88, 6)]
    sign = [ring(wide * 0.24, 0.005, light(5.0, hex), (0, -0.004, 0.02), "y", 26), *[tube([V((math.cos(q) * wide * 0.24, -0.004, 0.02 + math.sin(q) * wide * 0.24)), V((math.cos(q + 2.094) * wide * 0.24, -0.004, 0.02 + math.sin(q + 2.094) * wide * 0.24))], [0.0045] * 2, light(5.0, hex), seg=6, n=1) for q in (1.571, 3.665, 5.760)]] if runes else []; return bars + lines + sign + [ball(p, 0.010, brass_()) for p in edge]


def straight(length=0.86, glow=True):
    """A plain, very good sword with a line of light let into the blade."""
    return sword(length, 0.030, trim=brass_()) + ([tube([(0, y, 0.12), (0, y, length * 0.80)], [(0.0045, 0.0030)] * 2, light(4.0), seg=6, n=1) for y in (-0.007, 0.007)] if glow else [])


def wardblades(v):
    """Long coats, straight blades and a pane of light in front of the chest."""
    w = "abcd".index(v); f = person(skirt=(0.98, 0.34)); g = f.rig; leggings(f, w); robe_(f, w, 0.36, 4 + w); sleeves(f, paint(WHITE[w]), 0.94, glove=leather(0x4a3224)); mantle(f, seed=w); [f.on(f"fore{s}", bracer(g, s, brass_(), (0.066, 0.052), (0.36, 0.92), leather(0x4a3224))) for s in "LR"]; f.on("pelvis", scabbard((0.175, 0.05, 0.96)))
    scholar(f, (0, 3, 2, 1)[w], glasses=w == 2, beard=(1.8, None, 3.0, None)[w], style=("short", "tail", "short", "bun")[w]); f.on("handR", held(g, "R", straight(0.84), 1.25, roll=90)); f.trail = blade_line(g, "R", 0.35, 0.90)
    f.on("shield", place(pane(0.32, 0.50), joint(f, "shield") + V((0, -0.16, 0.05)))); lamp_in(f, "L", ball(joint(f, "handL") + V((0.0, -0.02, 0.0)), 0.024, light(4.0))); guard = dict(STAND, handR=(-0.50, -0.20, 1.12), haftR=(-0.55, 0.42, 0.9), handL=(0.18, -0.36, 1.18), shield=(0.10, -1, 0.05)); return goes_out(settle(f, guard, dict(guard, hips=(0, 0, -6)), moves.slash(guard, 1.05)), "shield", "glowL")


def glyph_spears(v):
    """The spear writes as it moves, and what it writes keeps arrows out."""
    w = "abcd".index(v); f = person(skirt=(0.98, 0.52)); g = f.rig; leggings(f, w, 20); robe_(f, w, 0.54, 6 + w); f.skin(["spine", "chest"], cuirass(brass_(0.34), paint(TEAM))); sleeves(f, paint(TEAM), 1.0, glove=leather(0x4a3224)); shoulders(f, brass_(0.34), 1.0, 3, steel()); [f.on(f"fore{s}", bracer(g, s, brass_(0.34), (0.064, 0.050), (0.36, 0.92))) for s in "LR"]
    k = (3, 0, 1, 2)[w]; h = scholar(f, k, beard=(None, 1.2, None, 2.4)[w], style=("bun", "short", "bun", "short")[w]); band = tube([(8.5 * math.cos(q), 0.6 + 10.0 * math.sin(q), 5.0) for q in np.linspace(0, 6.283, 40)], [(0.75, 0.35)] * 40, brass_(), seg=8, n=1, side=(0, 0, 1)); band["room"] = (8.0, 9.5, 0.6, 4.2, 5.8, 99); f.on("head", h.add([band, ball((0, -9.8, 5.0), 0.85, light(3.0))]))
    head_ = [ring(0.075, 0.008, brass_(), (0, 0, 1.10), "y"), ring(0.055, 0.0055, light(5.0), (0, 0, 1.10), "y"), *[tube([(0.055 * math.cos(q), 0, 1.10 + 0.055 * math.sin(q)), (0.055 * math.cos(q + 2.4), 0, 1.10 + 0.055 * math.sin(q + 2.4))], [0.0035] * 2, light(5.0), seg=6, n=1) for q in np.linspace(0, 6.283, 5, endpoint=False)]]; f.on("handR", held(g, "R", spear(2.15, steel(), paint(0x9a7c54, kind="leather", grain=0.8), blade=0.34, wide=0.030) + head_, 1.1)); f.trail = blade_line(g, "R", 0.80, 1.45, 1.1); f.thrusts = True
    c = joint(f, "shield") + V((0, -0.16, 0.02)); f.on("shield", [ring(0.24, 0.0085, light(4.5), c, "y", 44), ring(0.18, 0.004, light(3.0), c, "y", 36)] + [tube([c + V((math.cos(q) * 0.185, 0, math.sin(q) * 0.185)), c + V((math.cos(q + 0.10 * (-1) ** i) * 0.21, 0, math.sin(q + 0.10 * (-1) ** i) * 0.21)), c + V((math.cos(q + 0.05) * 0.235, 0, math.sin(q + 0.05) * 0.235))], [0.0042] * 3, light(4.5), seg=6, n=2) for i, q in enumerate(np.linspace(0, 6.283, 16, endpoint=False))] + [tube([c + V((math.cos(q) * 0.18, 0, math.sin(q) * 0.18)), c + V((math.cos(q + 2.513) * 0.18, 0, math.sin(q + 2.513) * 0.18))], [0.0035] * 2, light(3.0), seg=6, n=1) for q in np.linspace(1.571, 7.854, 5, endpoint=False)])
    guard = dict(STAND, handR=(-0.42, -0.16, 1.16), haftR=(-0.12, 0.12, 1), handL=(0.22, -0.35, 1.14), shield=(0.12, -1, 0.05)); return goes_out(settle(f, guard, dict(guard, hips=(0, 0, -6)), moves.thrust(guard, 1.05)), "shield")


def gauntlet(f, s, k=1.0):
    """A brass glove to the elbow with a barrel on the back of it and a flask of light behind."""
    g = f.rig; b = brass_(0.32); f.on(f"fore{s}", bracer(g, s, b, (0.086 * k, 0.070 * k), (0.18, 0.98), leather(0x4a3224))); a, c = joint(f, f"fore{s}"), joint(f, f"hand{s}"); d = (c - a).normalized(); up = V((0, -1, 0)); up = (up - d * up.dot(d)).normalized(); o = a.lerp(c, 0.52) + up * 0.088 * k; e = c + d * 0.07 + up * 0.075 * k
    f.on(f"fore{s}", tube([o, o.lerp(e, 0.5), e], [0.026 * k, 0.024 * k, 0.027 * k], b, seg=18, round_ends=False), [ball(e, (0.018 * k), light(4.0))], [place(p, tuple(a.lerp(c, 0.30) + up * 0.095 * k)) for p in flask(0.046 * k)], [tube([o.lerp(e, t) - d * 0.006, o.lerp(e, t) + d * 0.006], [0.033 * k] * 2, steel(), seg=16) for t in (0.2, 0.6, 0.95)])


def bolt_casters(v):
    """Three gunners of the academy with brass gauntlets that spit white fire."""
    w = "abcd".index(v); f = person(skirt=(0.98, 0.40)); g = f.rig; k = (0, 1, 3, 2)[w]; leggings(f, w); hide = leather((0x5e4430, 0x4c382a, 0x6a4e36, 0x54402e)[w]); robe_(f, w, 0.42, 8 + w, mat=hide); sleeves(f, hide, 0.95, glove=brass_(0.4), grip=(0.4, 0.4)); cloths(f, w, 0.12, 0.44); scarf(f, paint(TEAM), (0.120, 0.106), 1.455, w, 1.15); [gauntlet(f, s, 0.90) for s in "LR"]; f.on("chest", [tube([(x * 0.05, 0.16, 1.02), (x * 0.05, 0.19, 1.22), (x * 0.05, 0.16, 1.40)], [0.05, 0.055, 0.045], brass_(0.34), seg=18) for x in (-1, 1)], ball((0, 0.235, 1.24), 0.034, light(3.0)))
    f.skin(["chest", "armR", "foreR"], tube([(-0.06, 0.20, 1.34), (-0.22, 0.13, 1.30), tuple(joint(f, "foreR") + V((-0.03, 0.05, 0.04))), tuple(joint(f, "foreR").lerp(joint(f, "handR"), 0.3) + V((0, -0.05, 0.02)))], [0.013] * 4, leather(0x3a2616), seg=10)); f.skin(["chest", "armL", "foreL"], tube([(0.06, 0.20, 1.34), (0.22, 0.13, 1.30), tuple(joint(f, "foreL") + V((0.03, 0.05, 0.04))), tuple(joint(f, "foreL").lerp(joint(f, "handL"), 0.3) + V((0, -0.05, 0.02)))], [0.013] * 4, leather(0x3a2616), seg=10))
    h = scholar(f, k, beard=(2.0, None, None, 1.4)[w], style=("short", "bun", "tail", "short")[w]); n = len(h.parts); h.add(goggles(h)); f.on("head", h.parts[n:])
    spark(f, 0x8cc4f0, 1.2, grip=0.4); guard = dict(STAND, handR=(-0.34, -0.36, 1.08), haftR=(-0.2, -1, 0.3), handL=(0.32, -0.38, 1.12), haftL=(0.2, -1, 0.3), draw=(0, 0, 0)); blast(f, "R"); blast(f, "L"); return settle(f, guard, dict(guard, hips=(0, 0, -6)), volley(guard))


def blast(f, s, k=1.0):
    """White fire out of the barrel on the back of hand `s`: a star and a lance of light. Shows while "draw" says so."""
    c, a = joint(f, f"hand{s}"), joint(f, f"fore{s}"); d = (c - a).normalized(); u = d.cross(V((0, 0, 1))).normalized(); v = d.cross(u); o = c + d * 0.16 + V((0, -0.05, 0)); hot = light(4.5, 0x9ad4ff); B = f.rig.bones; name = "arrow" if s == "R" else "blastL"
    if s == "L": B[name] = ("handL", *B["handL"][1:]); whole = f.rig.solve; f.rig.solve = lambda q: (lambda out: {**out, name: ((out["handL"][0] if q.get("draw", (0, 0, 0))[1] > 0.5 else out["handL"][0] * 0), out["handL"][1])})(whole(q))
    if kit.fine: return  # the card shows the spark in the palm
    f.on(name, ball(o, 0.060 * k, hot), [tube([o, o + (u * math.cos(q) + v * math.sin(q)) * 0.07 * k + d * 0.12 * k, o + (u * math.cos(q) + v * math.sin(q)) * 0.09 * k + d * (0.30 + 0.10 * (i % 3)) * k], [0.004, 0.014 * k, 0.001], light(2.0), seg=8) for i, q in enumerate(np.linspace(0, 6.283, 7)[:-1])], tube([o, o + d * 0.35 * k, o + d * 0.85 * k], [0.042 * k, 0.032 * k, 0.003], hot, seg=12))


def volley(guard):
    """Both fists come up from the hip, straighten at the enemy, fire, and are thrown back."""
    aim_ = dict(spine=(8, 0, 4), root=(0, -0.06, -0.08), footL=(0.05, -0.24, 0), footR=(-0.05, 0.16, 0), handR=(-0.15, -0.62, 1.36), haftR=(-1, 0, 0.1), elbowR=(-1, 0.2, -0.5), handL=(0.17, -0.60, 1.33), haftL=(1, 0, 0.1), elbowL=(1, 0.2, -0.5), head=(-6, 0, 2)); hit_ = {**aim_, "draw": (0, 1, 0)}
    return moves.keys(guard, (0, {}), (1 / 8, dict(spine=("+", 10, 0, -10), root=(0, 0.03, -0.09), handR=(-0.36, -0.12, 1.06), handL=(0.34, -0.14, 1.06))), (2 / 8, {**aim_, "handR": (-0.24, -0.44, 1.26), "handL": (0.25, -0.42, 1.22), "spine": (2, 0, -4)}), (3 / 8, aim_), (4 / 8, {**hit_, "spine": (-2, 0, 2), "handR": (-0.17, -0.57, 1.50), "handL": (0.19, -0.55, 1.46)}), (5 / 8, {**hit_, "spine": (-8, 0, 0), "root": (0, 0.08, -0.08), "handR": (-0.20, -0.46, 1.44), "handL": (0.22, -0.44, 1.40), "head": (4, 0, 2)}), (6 / 8, dict(spine=(-5, 0, 0), root=(0, 0.04, -0.05), handR=(-0.30, -0.36, 1.30), handL=(0.30, -0.36, 1.28))), (1, {}))


def blink_riders(v):
    """Riders who are here, and then there, on horses that have learned not to mind."""
    w = "abcd".index(v); f = person(skirt=(0.98, 0.70), rig=Mounted(R.HUMAN, Steed(HORSE))); f.size = 0.82; g = f.rig; J = g.steed.J; k = (3, 2, 1, 0)[w]; horse(f, ((0xc8c6c8, 0xa8a8ae), (0x8f9098, 0x6f707a), (0xdad4c8, 0xb8b2a6), (0x5a5c66, 0x44464e))[w], (0xe8e8ec, 0x2a2c34, 0xf0ece2, 0x1c1e24)[w], 0.4, 0.98, 0.96, w); tack(f, leather(0x4a3224), paint(TEAM)); chanfron(f, brass_(0.32), steel())
    P0 = V(J["poll"]); f.on("muzzle", [place(p, tuple(P0 + V((0, -0.115, 0.050)))) for p in flask(0.030, glow=4.0)], [ball(P0 + V((x * 0.053, -0.133, -0.083)), 0.0225, light(2.2)) for x in (-1, 1)]); [f.on(b + s, [ring(r, 0.008, brass_(), tuple(q * (x if i == 0 else 1) for i, q in enumerate(V(J[a]).lerp(V(J[c]), t))), "z", 26, (0.007, 0.016)), ring(r * 1.04, 0.004, light(4.0), tuple(q * (x if i == 0 else 1) for i, q in enumerate(V(J[a]).lerp(V(J[c]), t))), "z", 26)]) for s, x in (("L", 1), ("R", -1)) for b, a, c, t, r in (("qh", "fetlock", "hoof", 0.0, 0.050), ("qb", "fetlock2", "hoof2", 0.0, 0.052))]
    leggings(f, w, 19); robe_(f, w, 0.72, 5 + w); sleeves(f, paint(WHITE[w]), 0.94, glove=leather(0x4a3224)); scarf(f, paint(TEAM), (0.112, 0.102), 1.452, w, 1.1); cape(f, paint(TEAM), 0.78, 0.26, w); [f.on(f"fore{s}", bracer(g, s, brass_(), (0.064, 0.050), (0.36, 0.92))) for s in "LR"]; h = scholar(f, k, beard=(None, 2.4, None, 1.6)[w], style=("tail", "short", "tail", "short")[w], glasses=w == 1); f.on("head", h.add(travel_hat(paint((0x4a4038, 0x5a4c3c, 0x3f3a3a, 0x54483a)[w]), paint(TEAM))))
    f.on("handR", held(g, "R", straight(0.92), 1.25, roll=90)); f.trail = blade_line(g, "R", 0.35, 0.98); f.moves, f.guard = ride(dict(handR=(-0.50, -0.14, 1.20), haftR=(-0.5, 0.42, 0.95), handL=(0.18, -0.42, 1.10), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(3, 0, 0)), blow="cut", stride=0.34); f.moves["attack"] = clear_of(f.moves["attack"]); return f


def ray(o, reach, k=1.0, hexes=(COLD,)):
    """A shot of light along -Y: a thin white core, rings of light that it has pushed through, and streaks that leave with it."""
    o = V(o); core = light(4.5, 0xb4e0ff); hue = lambda i: light(2.0, hexes[i % len(hexes)]); go = lambda r, q, y: o + V((math.cos(q) * r * k, -y * reach, math.sin(q) * r * k))
    return [ball(o, 0.075 * k, core), tube([go(0, 0, 0), go(0, 0, 0.45), go(0, 0, 1)], [0.045 * k, 0.034 * k, 0.003], core, seg=12), [ring(r * k, 0.0075 * k, hue(i), go(0, 0, y), "y", 30) for i, (r, y) in enumerate(((0.20, 0.05), (0.15, 0.22), (0.105, 0.40), (0.065, 0.57)))], [tube([go(0.05, q, 0.02), go(0.13, q, 0.10), go(0.11, q, 0.24 + 0.11 * (i % 3))], [0.004, 0.015 * k, 0.001], hue(i), seg=8) for i, q in enumerate(np.linspace(0.4, 6.7, 8)[:-1])]]


def flag(top, wide, tall, side=(1, 0, 0)):
    """Cloth on a pole, in folds, with a tail cut like a swallow's."""
    u_ = V(side); n = u_.cross(V((0, 0, 1))); m, k = 25, 11; at = lambda u, t: V(top) + u_ * (wide * u * (1 - 0.24 * (1 - abs(2 * t - 1)) * (u > 0.7) * (u - 0.7) / 0.3)) + n * (0.16 * wide * u ** 0.6 * math.sin(8.5 * u + 1.2 * t)) + V((0, 0, -tall * t * (1 - 0.15 * u) - wide * (0.20 * u ** 1.6 + 0.05 * math.sin(7 * u + 2 * t) * u)))
    o = mesh([at(u, t) for u in np.linspace(0, 1, m) for t in np.linspace(0, 1, k)], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(m - 1) for j in range(k - 1)], paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.005; return o


def flash(f):
    """A machine whose shot is light: what is on "load" shows only while it fires."""
    for n in list(f.moves): f.moves[n] = lambda t, m=f.moves[n], a=n == "attack": {**m(t), "load": (float(a and 0.44 < t < 0.70), 0, 0)}
    return f


def star_cannon(v):
    """A glass barrel full of captured daylight on four thin legs with wheels."""
    w = "abcd".index(v); J = dict(pivot=(0, 0.05, 0.92), post=(0, 0.42, 0.7), load=(0, -0.90, 0.99)); C = {n: (x * 0.46, y, 0.22) for n, x, y in (("wheelFL", 1, -0.44), ("wheelFR", -1, -0.44), ("wheelBL", 1, 0.58), ("wheelBR", -1, 0.58))}; g = Crewed(R.HUMAN, J, C); f = person(None, (0.98, 0.36), rig=g); f.size = 0.92; b, day = brass_(0.30), light(2.6, 0xbfe8ff); wood = paint(0x8a6844, kind="leather", grain=0.8)
    f.on("frame", [tube([(x * 0.13, y * 0.5, 0.76), (x * 0.32, y, 0.48), (x * 0.42, y, 0.22)], [0.040, 0.034, 0.030], wood, seg=14) for x in (-1, 1) for y in (-0.44, 0.58)], [ball((x * 0.32, y, 0.48), (0.042, 0.042, 0.050), b) for x in (-1, 1) for y in (-0.44, 0.58)], [tube([(-0.46, y, 0.22), (0.46, y, 0.22)], [0.020] * 2, b, seg=10, n=1) for y in (-0.44, 0.58)], box((0.30, 0.52, 0.055), (0, 0.06, 0.74), wood, 0.014), ring(0.15, 0.016, b, (0, 0.05, 0.79)), [tube([(x * 0.165, 0.05, 0.78), (x * 0.175, 0.05, 0.93)], [0.026, 0.024], b, seg=12) for x in (-1, 1)], [tube([(x * 0.33, -0.44, 0.46), (x * 0.33, 0.58, 0.46)], [0.022] * 2, wood, seg=10) for x in (-1, 1)])
    ax = lambda t, dz=0: V((0, 0.52 - 1.34 * t, 0.89 + 0.12 * t + dz)); f.on("beam", tube([ax(0.10), ax(0.5), ax(0.93)], [0.068, 0.078, 0.066], day, seg=24, round_ends=True), [ring(r, 0.015, b, ax(t), "y", 34, (0.014, 0.022)) for t, r in ((0.03, 0.105), (0.18, 0.118), (0.40, 0.124), (0.62, 0.120), (0.82, 0.112), (0.99, 0.120))], [tube([ax(t, 0) + V((math.cos(q) * r, 0, math.sin(q) * r)) for t, r in ((0.03, 0.100), (0.40, 0.121), (0.99, 0.112))], [0.0095] * 3, b, seg=8, n=6) for q in np.linspace(0.52, 6.8, 6, endpoint=False)], ball(ax(-0.03), (0.100, 0.075, 0.100), b), [ring(0.118, 0.011, paint(TEAM), ax(t), "y", 34, (0.020, 0.060)) for t in (0.29, 0.72)], [place(p, tuple(ax(0.12) + V((0, 0, 0.17)))) for p in flask(0.058, glow=4.0)], tube([ax(1.0) + V((0, 0, 0)), ax(1.06)], [0.085, 0.115], b, seg=26, round_ends=False), [ball(ax(1.055), (0.106, 0.020, 0.106), paint(0x24465e, kind="wet", rough=0.05)), ball(ax(1.065), (0.046, 0.022, 0.046), light(3.0))], tube([(-0.17, 0.05, 0.93), (0.17, 0.05, 0.93)], [0.018] * 2, b, seg=10))
    f.on("load", ray((0, -0.92, 1.02), 1.15)); [f.on(n, wheel(0.22, 0.040, 8, c)) for n, c in C.items()]; pole = V((0, 0.42, 0.78)); f.on("post", tube([pole, pole + V((0, 0.10, 0.70))], [0.010] * 2, b, seg=8)); top = pole + V((0, 0.10, 0.68)); f.on("post", flag(top, 0.34, 0.24))
    engines.enlarge(f, 1.15); k = (2, 1, 0, 3)[w]; leggings(f, w); robe_(f, w, 0.38, 4 + w); sleeves(f, paint(WHITE[w]), 0.94, glove=leather(0x4a3224), curl=(EASY, None if kit.fine else EASY)); focus_key(f); cuffs(f, paint(TEAM), 1.05); cloths(f, w, 0.12, 0.40); scarf(f, paint(TEAM), (0.120, 0.106), 1.455, w, 1.25); h = scholar(f, k, glasses=w % 2 == 0, beard=(3.4, None, 1.6, None)[w], style=("short", "short", "short", "tail")[w]); f.on("head", h.add(gunner_cap(leather((0x5a3a24, 0x4a3224, 0x64452c, 0x4a3224)[w])))); x = 0.84 if w % 2 == 0 else -0.84; guard = dict(STAND, handR=(-0.32, -0.30, 1.12), haftR=(-0.2, -1, 0.1), handL=(0.32, -0.30, 1.12), haftL=(0.2, -1, 0.1), spine=(4, 0, 0)); return afoot(flash(engines.heave(serve(f, guard, (x, 0.44, -36 if x > 0 else 36), (0, 1.26, 0), 0.0, 17.0, 0.50, bolt=True, sink=4), clear=0.22)), w)


def lamp_top(z):
    """An open lantern on a hook: brass ribs round a flame that is not a flame."""
    b = brass_(); c = z + 0.16; return [tube([(0, 0, z - 0.03), (0, 0, z + 0.05)], [0.022, 0.034], b, seg=14), ball((0, 0, c), (0.052, 0.052, 0.066), light(3.6)), lathe([(0.0, 0.135), (0.018, 0.125), (0.062, 0.085), (0.066, 0.074)], b, 24, (0, 0, c)), lathe([(0.066, -0.072), (0.060, -0.090), (0.0, -0.095)], b, 24, (0, 0, c)), *[tube([(0.062 * math.cos(q), 0.062 * math.sin(q), c - 0.075), (0.074 * math.cos(q), 0.074 * math.sin(q), c), (0.062 * math.cos(q), 0.062 * math.sin(q), c + 0.080)], [0.0062] * 3, b, seg=8) for q in np.linspace(0, 6.283, 6, endpoint=False)], ring(0.020, 0.005, b, (0, 0, c + 0.150), "y", 18)]


def menders(v):
    """Field doctors with a lamp instead of a knife. Its light knits skin."""
    w = "abcd".index(v); f = person(skirt=(0.98, 0.26)); g = f.rig; k = (1, 2, 3, 0)[w]; leggings(f, w); robe_(f, w, 0.28, 10 + w); o, tie = flap(g, "apron", (0, -0.168, 1.00), 0.150, 0.40, paint(TEAM), 3, rag=0.0); f.by(tie, o); f.skin(TORSO, bib(paint(TEAM))); sleeves(f, paint(WHITE[w]), 1.02, skin=FACES[k]["skin"], to=0.78, grip=(1.0, 1.25)); cuffs(f, paint(TEAM), 1.06)
    f.on("pelvis", box((0.10, 0.17, 0.15), (-0.225, 0.0, 0.88), leather(0x6a4628), 0.02), box((0.012, 0.055, 0.055), (-0.279, 0.0, 0.885), paint(TEAM), 0.003)); scholar(f, k, glasses=w % 2 == 1, beard=(None, 2.6, None, 1.0)[w], style=("bun", "short", "tail", "short")[w])
    f.on("handL", held(g, "L", staff(1.62, paint(0x9a7c54, kind="leather", grain=0.8), lamp_top), 1.2)); spark(f, 0x7ad0b0, 1.0, grip=1.0); comet(f, 0x7ad0b0, 0.85); guard = dict(STAND, handR=(-0.26, -0.34, 1.16), haftR=(-0.6, -0.2, 0.7), handL=(0.38, -0.28, 1.14), haftL=(0.05, 0.02, 1), draw=(0, 0, 0)); return settle(f, guard, dict(guard, hips=(0, 0, -6)), conjure(guard))


def apprentices(v):
    """First-year students with sparks in their hands, told to stay behind the line."""
    w = "abcd".index(v); f = person(skirt=(0.98, 0.50)); g = f.rig; f.size = 0.86; k = (3, 1, 0, 1)[w]; leggings(f, w, 10); robe_(f, w, 0.52, 12 + w, buttons=False); young = dict(age=0.0, jaw=0.86, chin=0.82, nose=0.80, brow=0.70, stubble=0.0, cheek=1.04, blush=0.8, eye=1.02, frown=0.5, lid=0.30); sleeves(f, paint(WHITE[w]), 1.10, skin=FACES[k]["skin"], to=0.92, grip=(0.4, 0.4)); cuffs(f, paint(TEAM), 1.06)
    scarf(f, paint(TEAM), (0.110, 0.100), 1.445, w, tail=0.20); g.hang("scarf", "chest", (0.07, 0.10, 1.42), (0.12, 0.24, 1.00), 14, 2.6, 0.3); f.by(lambda P: (lambda q: {"chest": 1 - q, "scarf": q})(np.clip((1.42 - P[:, 2]) / 0.10, 0, 1)), tube([(0.07, 0.10, 1.43), (0.09, 0.15, 1.32), (0.11, 0.20, 1.14), (0.12, 0.22, 0.96)], [(0.010, 0.040), (0.009, 0.055), (0.008, 0.060), (0.006, 0.062)], paint(TEAM), seg=14, side=(1, 0, 0)))
    f.skin(["chest"], tube([(0.15, 0.08, 1.42), (0.05, -0.165, 1.27), (-0.12, -0.13, 1.10), (-0.20, 0.0, 0.98)], [(0.004, 0.016)] * 4, leather(0x5a3a24), seg=8, side=(0, 1, 0))); f.on("pelvis", box((0.075, 0.20, 0.16), (-0.215, 0.02, 0.86), leather(0x7a5230), 0.015), [box((0.045, 0.030, 0.17), (-0.215, 0.05 - 0.045 * i, 0.905), paint((0xb03a2a, 0x2f5a3a, 0xd8c890)[i]), 0.004) for i in range(3)]); scholar(f, k, glasses=w % 2 == 0, style=("tail", "bun", "short", "short")[w], **young)
    c = joint(f, "handL"); d = (c - joint(f, "foreL")).normalized(); e = c + d * 0.12 + V((0, -0.06, 0.02)); lamp_in(f, "L", ball(e, 0.034, light(5.0)), [tube([e, e + V((math.sin(i * 2.3) * 0.05, -0.02 + 0.05 * math.cos(i * 1.7), 0.05 * math.cos(i * 2.9))), e + V((math.sin(i * 2.3) * 0.085, 0.07 * math.cos(i * 1.7), 0.09 * math.cos(i * 2.9)))], [0.006, 0.005, 0.001], light(5.0), seg=6, n=2) for i in range(7)]); spark(f, COLD, 1.05, grip=0.4); comet(f, COLD, 0.8)
    guard = dict(STAND, handR=(-0.30, -0.36, 1.10), haftR=(-0.45, -0.15, 0.9), handL=(0.30, -0.38, 1.16), haftL=(0.45, -0.15, 0.9), spine=(6, 0, -6), draw=(0, 0, 0)); return goes_out(settle(f, guard, dict(guard, hips=(0, 0, -6)), conjure(guard), 1.2), "glowL")


def loosed_(guard):
    """moves.shoot, but the string makes its own arrow: after the shot the right hand stays by the jaw, then comes down in front."""
    out = dict(elbowR=(-0.8, 0.4, -0.35)); return moves.amend(moves.shoot(guard), {4: dict(out, handR=(-0.10, -0.24, 1.45)), 5: dict(out, handR=(-0.12, -0.26, 1.38)), 6: dict(out, handR=(-0.10, -0.32, 1.18))})


def lumen_archers(v):
    """Brass bows strung with a line of light."""
    w = "abcd".index(v); f = person(skirt=(0.98, 0.50)); g = f.rig; k = (1, 0, 3, 2)[w]; leggings(f, w); robe_(f, w, 0.52, 14 + w); cape(f, paint(TEAM), 0.52, 0.25, w); scarf(f, paint(TEAM), (0.124, 0.112), 1.450, w, 1.3); sleeves(f, paint(WHITE[w]), 0.98, glove=leather(0x4a3224), grip=(0.5, 1.25)); f.on("foreL", bracer(g, "L", brass_(), (0.064, 0.050), (0.32, 0.94))); cap_, low = pauldron(g, "L", brass_(0.34), 1.08, 3, leather(0x4a3224)); f.by(lambda P: {"chest": 0.35 + 0 * P[:, 0], "armL": 0.65 + 0 * P[:, 0]}, cap_); f.on("armL", low); scholar(f, k, beard=(None, 1.4, None, 2.0)[w], style=("tail", "short", "long", "short")[w])
    bow(f, 0.74, brass_(0.26), curve=0.17, recurve=0.26, thick=1.25, light=light(6.0)); B = g.bones; tips = [V(B[n][2]) for n in ("limbU", "limbD")]; mid = V(B["string"][1]); u = (tips[0] - tips[1]).normalized(); far = (tips[0] - mid) @ u; f.by(lambda P: (lambda q: {"limbU": (q > 0.6) * 1.0, "string": (abs(q) <= 0.6) * 1.0, "limbD": (q < -0.6) * 1.0})((P - np.array(mid)) @ np.array(u) / far), tube([tips[1], mid, tips[0]], [0.0026 if kit.fine else 0.0055] * 3, light(4.0), seg=6, n=1)); guard = dict(STAND, hips=(0, 0, -24), root=(0, 0, -0.03), head=(-1, 0, 24), handL=(0.39, -0.33, 1.13), haftL=(0.16, -0.05, 1), handR=(0.10, -0.32, 1.04), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0)); return settle(f, guard, dict(guard, hips=(0, 0, -8), **TRAIL), loosed_(guard))


def hall(a, b, c, **k): return card(a, b, c, **{"team": CARD, "look": (0.02, 0, 1.50), **k})
away = dict(haftR=(0.05, 0.10, 1)); rest = dict(moves.RESTED, handL=(0.36, -0.30, 1.10), haftL=(0.22, 0.1, 1)); calm = dict(draw=(0, 0, 0))
DOWN_ = dict(handR=(-0.33, -0.08, 0.84), haftR=(0, -1, 0.15), elbowR=(-1, 0.5, 0))  # an empty hand that hangs
LOW = dict(handR=(-0.42, -0.10, 0.94), haftR=(-0.10, -0.25, -1))  # a sword held down at the side
wardblades.card = hall(dict(handR=(-0.40, -0.30, 1.12), haftR=(-0.55, -0.12, 1), handL=(0.32, -0.34, 0.90), shield=(0, -1, 0.05)), {}, LOW); glyph_spears.card = hall(dict(handR=(-0.36, -0.28, 1.02), haftR=(-0.45, -1, 0.50), elbowR=(-1, 0.5, 0.1), handL=(0.30, -0.32, 0.90)), away, away); bolt_casters.card = hall(dict(handR=(-0.36, -0.42, 1.16), handL=(0.34, -0.36, 0.98), draw=(0, 1, 0)), calm, calm)
menders.card = hall(dict(handL=(0.36, -0.30, 1.06), haftL=(0.06, 0.02, 1), handR=(-0.26, -0.40, 1.14), draw=(0, 1, 0)), *[dict(calm, handL=(0.40, -0.24, 0.94), haftL=(0.16, 0.05, 1))] * 2); apprentices.card = hall(dict(handR=(-0.32, -0.40, 1.16), handL=(0.32, -0.40, 1.10), draw=(0, 1, 0)), calm, calm, look=(0.02, 0, 1.30)); lumen_archers.card = aside(hall(moves.DRAWN, rest, dict(rest, haftL=(0.12, 0.1, 1))))
blink_riders.card = {**hall({}, {}, {}, lens=156), "look": (0.02, 0, 1.62), "who": [("a", dict(handR=(-0.40, -0.24, 1.18), haftR=(-0.10, 0.02, 1), head=(-1, 0, -12), crane=(4, 0, 12)), 24, (0.12, -0.55, 0)), ("b", dict(crane=(0, 0, -8)), -10, (-0.56, 0.75, 0)), ("c", LOW, 32, (0.60, 0.75, 0))]}
star_cannon.card = {**hall({}, {}, {}, lens=136), "look": (0.02, 0, 1.32), "who": [("a", dict(load=(0, 0, 0), crew=(0.58, -0.02, -16), head=(-1, 0, 4), handR=(-0.36, -0.20, 1.20), haftR=(0, -1, 0.1), elbowR=(-1, 0.4, 0.2), handL=(0.34, -0.26, 1.10), haftL=(0.16, 0.02, 1), draw=(0, 1, 0)), 22, (-0.30, 0.10, 0)), ("c", dict(load=(0, 0, 0), crew=(-0.80, -0.10, 14), handL=(0.14, -0.38, 0.98), haftL=(0.04, 0, 1), handR=(0.10, -0.40, 1.24), haftR=(0.04, 0, 1), elbowR=(-1, 0.2, -0.2), draw=(0, 1, 0)), 0, (1.55, 0.9, 0))]}
_, pose, _, _ = lumen_archers.card["who"][2]; lumen_archers.card["who"][2] = ("c", pose, 16, (0.80, 0.60, 0))  # clear of the leader's bow
UNITS = (wardblades, glyph_spears, bolt_casters, blink_riders, star_cannon, menders, apprentices, lumen_archers)
