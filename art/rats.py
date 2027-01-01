"""Rats: slightly human. Stolen coats, tin lids, rope, candle stubs, clever hands. Small, so many fit on a tile."""
from beastfolk import *
from lizards import pipe_, puffing, mixed
from tides import eel_sling, slung
from saurians import quills
from mounts import WOLF as WOLF_J, LEGS, steed, tack, blanket, clear_of
from engines import *

from vermin import *

RAT = RATTY; CARD = 0x7a4a9a
PINK = tuple(c[3] for c in COATS_); FURS = tuple(c[:3] for c in COATS_); COATS = (0x6b4a34, 0x3f4a56, 0x55603a, 0x5a3a44); LEGS_ = (0x54483a, 0x3e4048, 0x5e5240, 0x3c3630)
def tin(): return paint(0x85888a, metal=True, rough=0.54)
def rusty(): return paint(0x7a5c48, metal=True, rough=0.6)
def twine(): return paint(0xa89468, kind="leather", grain=0.8)


def rope(f, z=0.69, a=0.158, b=0.150, y=0.018, knot=True):
    f.skin(["pelvis", "spine"], [tube([(a * math.sin(q), y - b * math.cos(q), z + 0.006 * math.sin(3 * q) + dz) for q in np.linspace(0, 6.283, 40)], [0.0080] * 40, twine(), seg=8, n=1) for dz in (0, 0.014)])
    if knot: f.on("pelvis", tube([(0.03, y - b - 0.002, z), (0.05, y - b - 0.022, z - 0.07), (0.04, y - b - 0.02, z - 0.15)], [0.008, 0.007, 0.005], twine(), seg=8), ball((0.03, y - b - 0.006, z + 0.006), (0.018, 0.013, 0.018), twine()))


def kerchief(f, mat, seed=0, k=1.0):
    """A big neckerchief: rolled round the neck, a corner over the chest."""
    ring = lambda q, r=1.0: (0.112 * k * r * math.sin(q), -0.020 - 0.108 * k * r * math.cos(q), 0.966 - 0.034 * math.cos(q) + 0.005 * math.sin(4 * q + seed)); f.skin(["chest", "neck"], [tube([ring(q, r) for q in np.linspace(0, 6.283, 40)], [(0.027 + 0.004 * math.sin(3 * i + seed), 0.021) for i in range(40)], mat, seg=14, n=1) for r in (1.0,)])
    n = 13; rows = [[V((u * 0.105 * k * (1 - 0.92 * t), -0.122 * k - 0.030 * math.sin(math.pi * min(1, t * 0.9)) + 0.05 * (u * (1 - t)) ** 2 + 0.006 * math.cos(9 * u + seed), 0.955 - 0.150 * k * t)) for u in np.linspace(-1, 1, n)] for t in np.linspace(0, 1, 10)]; o = mesh([v for r in rows for v in r], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(9) for j in range(n - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.009; f.skin(["chest", "neck"], o)


DRESS = ("waistcoat", "tailcoat", "shirt", "rags")


def rat(v, coat_=None, legs=None, rig=None, sleeves_=None, hem=0.40, seed=0, gloves=None, grips=(1.4, 1.4), curl=(None, None), sash_=False, scarf=True, sizes=1.0, dress=None, breech=True, kin=None):
    """A rat in stolen clothes with nothing in its hands. Every squad mate is another kind of rat and wears another thing unless `dress` says which. `coat_`: the cloth of the main piece; without it one piece on each has the side's colour."""
    w = "abcd".index(v); k = (w + seed) % 4 if kin is None else kin; dress = dress or DRESS[w]; team = paint(TEAM); stuff = lambda i: paint(COATS[(k + i) % 4], rough=0.95); trousers_ = legs or (team if dress == "rags" else paint(LEGS_[(w + seed) % 4])); cloth = coat_ or (stuff(0) if dress == "rags" or dress == "shirt" else team); low = {"waistcoat": 0.66, "tailcoat": 0.50, "shirt": 0.52, "rags": 9}[dress]
    arms = 0.30 if dress in ("tailcoat", "shirt") or sleeves_ else 0.16
    def worn(p): x = np.abs(p[:, 0]); body_ = (x < 0.165) * (p[:, 2] > low) * (p[:, 2] < 0.955) * (1 if dress in ("shirt",) else np.clip((p[:, 1] + 0.055) * 60 + 18 * (x > 0.052) + 18 * (p[:, 2] < 0.82), 0, 1)); return np.maximum(np.maximum(body_, breech * (p[:, 2] < 0.69) * (p[:, 2] > 0.36)), (x > (0.10 if arms > 0.2 else 0.15)) * (x < arms) * (p[:, 2] > 0.70))
    g = rig or Biped(RAT); f = nude(k, g, (1.08, 0.94, 1.0, 1.0)[k], worn, 0.86 * sizes, grips, curl, gloves); g.skirt_span = (0.69, 0.46); at = lambda n: V(g.bones[n][1])
    if breech: breeches(f, trousers_, 0.92, 1.0, w + seed, twine())
    if dress != "rags": panels(g, 0.69, min(hem, 0.52), 0.17, 0.15)
    skirt = skirt_weights(g, 0.69, min(hem, 0.52)); tall = [(0.975, 0.108, 0.098, -0.010, 0.1), (0.945, 0.160, 0.122, -0.004, 0.3), (0.90, 0.168, 0.133, 0.004, 0.5), (0.80, 0.157, 0.148, 0.004, 0.7), (0.73, 0.155, 0.155, 0.008, 0.8), (0.685, 0.153, 0.150, 0.014, 0.5)]; wide_ = (1.06, 0.97, 1.0, 1.0)[k]
    piece = lambda rows, gaps=None: [(z, a * wide_, b * wide_, y, d, *(() if gaps is None else (o,))) for (z, a, b, y, d), o in zip(rows, gaps or [0] * len(rows))]
    if dress == "waistcoat":
        f.skin(TORSO, garment(piece(tall[:-1] + [(0.655, 0.160, 0.156, 0.020, 0.7)], (0.95, 0.80, 0.62, 0.36, 0.22, 0.50)), cloth, seed=w + seed, curl=0.05)); f.skin(TORSO, [ball((0.030 * x - 0.004, -0.142 * wide_ - 0.012 * (z < 0.79), z), (0.011, 0.007, 0.011), brass()) for z, x in ((0.80, 1.5), (0.755, 1.2), (0.71, 1.2))]); f.skin(["pelvis", "spine"], tube([(0.012, -0.156, 0.80), (0.06, -0.170, 0.755), (0.10, -0.150, 0.765)], [0.0035] * 3, brass(), seg=6))
        if sleeves_: arm_cloth(f, sleeves_, 1.35, seed=w, cuff=sleeves_)
    elif dress == "tailcoat":
        f.skin(TORSO, garment(piece(tall, (0.95, 0.80, 0.62, 0.46, 0.42, 0.44)), cloth, seed=w + seed, curl=0.06)); f.by(skirt, garment(piece([(0.695, 0.153, 0.150, 0.014, 0.4), (0.62, 0.176, 0.170, 0.020, 1.0), (0.52, 0.198, 0.196, 0.030, 1.5), (min(hem, 0.46), 0.212, 0.212, 0.040, 1.9)], (0.44, 0.62, 0.95, 1.35)), cloth, seed=w + seed + 1, rag=0.035)); arm_cloth(f, sleeves_ or cloth, 1.45, 1.06, w, paint(0x8a7a5a)); f.skin(["chest", "neck"], tube([(0.128 * math.sin(q), -0.004 - 0.112 * math.cos(q), 0.965 + 0.012 * (1 - math.cos(q)) / 2) for q in np.linspace(0.75, 5.53, 30)], [(0.030, 0.010)] * 30, cloth, seg=10, n=1, side=(0, 0.2, 1)))
        f.skin(TORSO, [ball((x * 0.088, -0.130 * wide_, z), (0.011, 0.008, 0.011), brass()) for z in (0.83, 0.775, 0.72) for x in (-1, 1)])
    elif dress == "shirt":
        f.skin(TORSO, garment(piece(tall), cloth, seed=w + seed)); f.by(skirt, garment(piece([(0.695, 0.154, 0.152, 0.014, 0.4), (0.62, 0.180, 0.176, 0.020, 1.2), (min(hem + 0.10, 0.52), 0.204, 0.204, 0.028, 1.9)]), cloth, seed=w + seed + 1, rag=0.045)); arm_cloth(f, sleeves_ or team, 1.25, 1.0, w, sleeves_ or team); rope(f)
    else:
        rope(f, 0.695, 0.150, 0.146); sash_ = True
    if sash_: f.skin(["chest", "spine"], sash([V((-0.138, -0.060, 0.972)), V((-0.050, -0.142, 0.875)), V((0.045, -0.172, 0.785)), V((0.150, -0.110, 0.700))], 0.034, team, w)); f.skin(["chest", "spine"], sash([V((-0.138, -0.060, 0.972)), V((-0.080, 0.135, 0.90)), V((0.060, 0.170, 0.79)), V((0.152, 0.080, 0.70)), V((0.150, -0.110, 0.700))], 0.030, team, w + 1))
    if scarf: kerchief(f, team, w)
    h = rat_head(f, KIN[k], COATS_[k], joint(f, "head") + V((0, -0.020, 0.068)), 0.0147 * (1.03, 0.98, 1.0, 0.98)[k]); f.on("head", h.parts); f.kin = k
    if w == 1: a, out, tall_, *_ = KIN[k]["ear"]; x = (-1, 1)[w == 1]; f.head_.add(tube([(x * (a[0] + out * 0.9 + 1.6) + 0.8 * math.cos(q), 1.3, a[2] + tall_ * 0.45 + 0.9 * math.sin(q)) for q in np.linspace(0, 6.28, 14)], [0.18] * 14, brass(), seg=6, n=1)); f.on("head", f.head_.parts[-1])
    return f


def tilted(things, up=0.0, back=8, roll=0, y=0.8): return [place(o, (0, y, up), (-back, roll, 0)) for o in R.flat(things)]


def wear(f, *things): n = len(f.head_.parts); [f.head_.add(o) for o in R.flat(things)]; f.on("head", f.head_.parts[n:])


SKULK = dict(STAND, root=(0, 0, -0.08), spine=(18, 0, -8), head=(-16, 0, 14), handR=(-0.46, -0.24, 1.14), haftR=(-0.55, 0.42, 0.9), handL=(0.30, -0.36, 1.12), haftL=(0.3, -0.3, 1), kneeL=(0.5, -1, 0), kneeR=(-0.7, -1, 0), hips=(0, 0, -10), footL=(0.02, -0.12, 0), footR=(-0.04, 0.12, 0), stepR=(0, 0, -22))
def scurry(guard, **more): return {**guard, "hips": (6, 0, 0), "footL": (0.02, 0, 0), "footR": (-0.02, 0, 0), **more}
def rush(f, guard, attack, going=None, stride=0.44, lift=0.23, lean=15, **k):
    """Every squad mate falls another way: on the back, across, on the face."""
    settled(f, guard, going or scurry(guard), attack, 1.4, stride, lift, 1.4, 0.050, lean, 0.12, thick=0.12, **k); f.moves["die"] = moves.die(guard, thick=0.12, head=(-14, 0, 40), way=f.kin % 3); return f


def splayed(f):
    """A cart that breaks down: its axle gives way and the wheels lean out, but nothing rolls off."""
    d = f.moves["die"]; f.moves["die"] = lambda t: (lambda c: {**c, "off": (0.42 * c["off"][0], 0, 0), "frame": (0, 0, 0.62 * c["frame"][2])})(d(t)); return f


def shiv(kind=0):
    """What a rat fights with: a table knife, half a pair of scissors, a cleaver, a nail in a stick."""
    m = tin(); grip = tube([(0, 0, 0.06), (0, 0, -0.07)], [(0.014, 0.011)] * 2, paint(0x5a4030, kind="leather", grain=0.8), seg=10)
    if kind == 0: return [plate([(-0.012, 0.05), (-0.014, 0.30), (0.004, 0.37), (0.016, 0.30), (0.012, 0.05)], 0.008, m, 0.002), grip]
    if kind == 2: return [plate([(0.0, 0.06), (0.070, 0.065), (0.080, 0.26), (0.0, 0.27)], 0.010, rusty(), 0.003), grip]
    keep(grip, 0)
    if kind == 1: return [tube([(0, 0, 0.0), (0.012, 0, 0.16), (0, 0, 0.36)], [(0.012, 0.007), (0.017, 0.007), (0.001, 0.001)], m, seg=8, side=(1, 0, 0)), tube([(0.026 * math.cos(q), 0, -0.045 + 0.045 * math.sin(q)) for q in np.linspace(0, 6.283, 20)], [0.0075] * 20, m, seg=8, n=1)]
    return [tube([(0, 0, -0.10), (0.004, 0, 0.30)], [0.013, 0.017], paint(0x6a5238, kind="leather", grain=0.9), seg=10), tube([(-0.05, 0, 0.27), (0.075, 0, 0.275)], [0.006, 0.001], rusty(), seg=8), coil((0, 0, 0.235), (0, 0, 0.30), 0.021, 4, 0.005)]


def lid(r=0.17):
    """The lid of a cooking pot, dented, with its knob."""
    m = tin(); o = lathe([(0.0, 0.050), (r * 0.55, 0.042), (r * 0.86, 0.024), (r * 0.92, 0.010), (r, 0.006), (r, 0.0), (r * 0.9, 0.002)], m, 48, wobble=lambda q, k: 1 + 0.012 * math.sin(3 * q + 1)); knob = ball((0, 0, 0.066), (0.026, 0.026, 0.020), paint(0x2c2420, kind="bone")); face = lathe([(r * 0.62, 0.0425), (r * 0.78, 0.0345), (r * 0.79, 0.030), (r * 0.62, 0.038)], paint(TEAM, rough=0.8), 48, raw=True); return aim([o, knob, face, tube([(0, 0, 0.045), (0, 0, 0.060)], [0.012, 0.012], m, seg=10)], (0, 0, 0), (0, -1, 0))


def sieve():
    """A kitchen sieve worn as a helmet: a dome of wire, a rim, a handle behind."""
    m = tin(); c = V((0, 0, 4.4)); R0 = 8.1; at = lambda a, e: c + V((math.cos(a) * math.cos(e) * R0, math.sin(a) * math.cos(e) * R0 * 1.14, math.sin(e) * R0 * 0.86)); out = [lathe([(0.1, 11.0), (4.4, 9.9), (6.9, 7.7), (7.8, 4.6)], paint(0x565a5e, metal=True, rough=0.6), 40, wobble=lambda q, k: 1.0 if abs(math.cos(q)) > 0.99 else 1.08), tube([at(a, 0) for a in np.linspace(0, 6.283, 44)], [(0.8, 0.55)] * 44, m, seg=10, n=1, side=(0, 0, 1)), tube([at(1.57, 0), at(1.57, 0) + V((0, 6, 0.6)), at(1.57, 0) + V((0, 11.5, 1.4))], [0.7, 0.6, 0.9], paint(0x6a4a30, kind="leather", grain=0.8), seg=10)]
    return tilted(out + [tube([at(a, e) + (at(a, e) - c) * 0.03 for e in np.linspace(0, 1.5, 9)], [0.15] * 9, m, seg=5, n=1) for a in np.linspace(0, 6.283, 25)[:-1]] + [tube([at(a, e) + (at(a, e) - c) * 0.03 for a in np.linspace(0, 6.283, 33)], [0.15] * 33, m, seg=5, n=1) for e in (0.2, 0.4, 0.6, 0.8, 1.0, 1.2)], 0.4, 9)


def candle(at, h=3.4): a = V(at); return [tube([a, a + V((0, 0, h))], [1.0, 0.85], paint(0xe8dcb8, kind="skin"), seg=12), lathe([(0.0, 0.7), (1.7, 0.4), (2.1, -0.2)], paint(0xe8dcb8, kind="skin"), 16, tuple(a), wobble=lambda q, k: 1 + 0.2 * math.sin(4 * q)), tube([a + V((0, 0, h)), a + V((0.1, 0, h + 1.0)), a + V((0, 0, h + 2.6))], [0.35, 0.62, 0.05], paint(0xffc050, glow=5.0), seg=8)]


def flat_cap(hex=0x4a4238, roll=7):
    """A workman's cap: a limp round of cloth over a band, with a stiff peak."""
    o = lathe([(0.1, 10.9), (3.6, 10.8), (6.6, 10.0), (8.5, 8.6), (8.3, 7.4), (6.6, 6.6), (6.4, 5.6)], paint(hex), 60, (0, 0.4, 0), wobble=lambda q, k: (1.10 - 0.05 * math.sin(q)) * (1 + 0.03 * math.sin(3 * q + 1) + 0.018 * math.sin(8 * q))); n = 13; peak = mesh([V((6.5 * math.sin(q) * (1 + 0.05 * t), 0.4 - 7.1 * math.cos(q) - 3.6 * t * max(0, math.cos(q * 1.45)), 5.9 - 0.9 * t ** 1.5 + 0.5 * math.cos(q) * t - 0.5 * abs(math.sin(q)))) for q in np.linspace(-1.05, 1.05, n) for t in np.linspace(0, 1, 6)], [(i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j) for i in range(n - 1) for j in range(5)], paint(hex)); peak.modifiers.new("t", "SOLIDIFY").thickness = 0.45; return tilted([o, peak, ball((0, 0.4, 10.9), (0.8, 0.8, 0.35), paint(hex))], 0.2, 6, roll)




def gutter_mob(v):
    """Twelve rats, nine knives. They work it out."""
    w = "abcd".index(v); f = rat(v, sleeves_=paint(TEAM)); g = f.rig; wear(f, flat_cap((0x6a5a40, 0x3a4438, 0x5a3a34, 0x4a4238)[w])); f.on("handR", held(g, "R", R.flat(shiv((2, 3, 1, 2)[w])), 1.4, 1.55)); f.trail = blade_line(g, "R", 0.18, 0.56, 1.4); f.on("handL", held(g, "L", R.flat(shiv((1, 0, 0, 1)[w])), 1.4, 1.3))
    return rush(f, SKULK, moves.slash(SKULK, 1.1))


def fork_pike(length=1.75):
    """A kitchen fork tied to a broom handle."""
    b = length * 0.60; m = tin(); return [tube([(0, 0, -length * 0.40), (0, 0, b)], [0.0140, 0.0130], paint(0xa8844e, kind="leather", grain=0.8), seg=10), tube([(0, 0, b - 0.08), (0, 0, b + 0.05)], [0.009, 0.010], m, seg=8), tube([(-0.045, 0, b + 0.12), (-0.03, 0, b + 0.06), (0.03, 0, b + 0.06), (0.045, 0, b + 0.12)], [0.008] * 4, m, seg=8), [tube([(x * 0.045, 0, b + 0.10), (x * 0.048, 0.004, b + 0.20), (x * 0.040, -0.006, b + 0.30)], [0.0075, 0.006, 0.001], m, seg=8) for x in (-1, -0.33, 0.33, 1)], coil((0, 0, b - 0.09), (0, 0, b - 0.01), 0.019, 6, 0.006)]


def long_tails(v):
    """Kitchen forks tied to broom handles, and somehow it is a proper pike wall."""
    w = "abcd".index(v); f = rat(v, seed=1); g = f.rig; wear(f, tilted([lathe([(0.1, 13.0), (6.9, 12.8), (7.5, 5.2)], tin(), 40, raw=True, wobble=lambda q, k: 1 + 0.02 * math.sin(2 * q)), tube([(7.8 * math.cos(q), 7.8 * math.sin(q), 5.2) for q in np.linspace(0, 6.283, 40)], [0.42] * 40, tin(), seg=8, n=1), tube([(0, 7.5, 9.0), (0, 13, 9.4), (0, 19, 8.6)], [(0.9, 0.45), (0.7, 0.4), (1.1, 0.4)], tin(), seg=8, side=(1, 0, 0))], 0.4, 10, 5)); f.on("handR", held(g, "R", R.flat(fork_pike()), 1.4, 0.98)); f.trail = blade_line(g, "R", 0.95, 1.30, 1.4); f.thrusts = 0.045
    f.on("shield", place(R.flat(lid(0.135)), joint(f, "shield") + V((0, -0.085, 0)))); guard = dict(SKULK, handR=(-0.42, -0.20, 1.18), haftR=(-0.10, 0.32, 1), handL=(0.24, -0.38, 1.10), shield=(0.2, -1, 0.05)); return rush(f, guard, moves.thrust(guard, 1.1), stride=0.36, lift=0.19)


def straw_brim(w=0):
    """A farmer's straw hat, too big: the brim sags and is chewed, a ribbon in the side's colour."""
    s = paint((0xc8a860, 0xb89850, 0xd0b470, 0xa88a48)[w], kind="leather", grain=0.9); sag = lambda q, k: 1 + 0.05 * math.sin(3 * q + w) + 0.03 * math.sin(7 * q)
    return tilted([lathe([(0.1, 12.6), (4.6, 12.2), (6.9, 10.0), (7.6, 6.6), (11.0, 5.9), (15.6, 4.2), (15.8, 3.7), (11.0, 5.2), (7.2, 5.8)], s, 56, wobble=sag), [tube([(r_ * 0.99 * math.cos(q), r_ * 0.99 * math.sin(q), z_) for q in np.linspace(0, 6.283, 50)], [(1.15, 0.5)] * 50, paint(TEAM), seg=8, n=1, side=(0, 0, 1)) for r_, z_ in ((7.9, 7.7),)]], 0.6, 10, 4)


def pebble_slingers(v):
    """Slings made of stockings. The pebbles are free."""
    w = "abcd".index(v); f = rat(v, seed=2, hem=0.46); g = f.rig; wear(f, straw_brim(w)); eel_sling(f, 0.40, 0xb0a088, paint(0x8a8880, kind="stone"), 0.032, 1.0)
    sock = paint(0xb8a888); f.on("pelvis", ball((0.178, -0.060, 0.600), (0.040, 0.042, 0.062), sock), tube([(0.150, -0.055, 0.700), (0.172, -0.060, 0.655)], [0.016, 0.028], sock, seg=12), [ball((0.172 + 0.018 * math.cos(i), -0.066 + 0.02 * math.sin(i * 2), 0.655 + 0.006 * i), 0.015, paint(0x8a8880, kind="stone")) for i in range(4)]); guard = dict(SKULK, handR=(-0.44, -0.24, 1.26), haftR=(-0.05, -0.2, -1)); return rush(f, guard, slung(guard))


DOG = dict(WOLF_J, trunk=(0, 0.02, 0.50), saddle=(0, -0.02, 0.665), neck=(0, -0.33, 0.60), neck2=(0, -0.41, 0.69), poll=(0, -0.47, 0.765), nose=(0, -0.80, 0.67), jaw=(0, -0.55, 0.70), tail=(0, 0.40, 0.61), elbow=(0.105, -0.26, 0.38), carpus=(0.110, -0.28, 0.20), fetlock=(0.110, -0.27, 0.075), hoof=(0.112, -0.34, 0.03), hip=(0.110, 0.27, 0.50), stifle=(0.130, 0.15, 0.35), hock=(0.115, 0.36, 0.21), fetlock2=(0.115, 0.32, 0.075), hoof2=(0.115, 0.25, 0.03))
TERRIER = animal(skull=(6.6, 7.6, 6.2), cheek=(4.4, -1.8, -1.6, 3.8, 4.8, 4.2), snout=((-4.5, 0.2, 4.6), (-9.5, -1.4, 3.6), (-13.5, -2.0, 3.1), (-15.5, -2.2, 2.6)), brow=1.1, ear=((4.8, 1.0, 5.6), (7.6, -1.0, 9.0), (8.6, -4.6, 6.2), 2.8, 2.4, 0.42), neck=(6.0, 7.0, 8.0), beady=(4.2, -6.6, 2.0, 1.35, 0x180c06))


def dog(f, coats, patch=0x5a3a22, seed=0):
    """A rough-haired terrier: white with patches, a beard and eyebrows, tail up."""
    J = steed(f).J; few = 1 if kit.fine else 3; thick = 0.0016 if kit.fine else 0.0048; skin = quadruped(f, paint(0xffffff, kind="skin", tint=True), coat_of((coats[0], coats[2]), coats[1], 0.0, seed), 0.74, 0.70, 0.95, 0.0, 0.95, True); P_, _, F_ = skin_points(skin); outward(P_, F_) is F_ or skin.data.flip_normals(); bones = ["trunk", "crest0", "crest1"] + LEGS
    spot = lambda p: np.clip(np.sin(p[:, 1] * 7.5 + 1.2 * np.sign(p[:, 0]) + seed) * 3 - 0.6, 0, 1) * (p[:, 2] > 0.42); grow = dict(flow=lambda p: np.stack([0 * p[:, 0], 0 * p[:, 0] + 0.7, -0.6 - 0.4 * (p[:, 2] < 0.5)], 1), size=lambda p: np.where(p[:, 2] < 0.10, 0.3, 1.0), thick=thick, clump=0.7, group=18, stiff=0.5, curl=0.12, steps=4)
    f.skin(bones, fur(skin, hair_paint(coats[0]), 46000 // few, 0.048, lift=0.4, where=lambda p, n: 1 - spot(p), seed=seed, **grow), fur(skin, hair_paint(patch), 30000 // few, 0.048, lift=0.4, where=lambda p, n: spot(p), seed=seed + 1, **grow), whole=True)
    h = head(f, TERRIER, (coats[0], patch, coats[2]), 0.0165, fuzz=0.9, seat=V(J["poll"]) + V((0, -0.05, -0.005)), pick=lambda p, n: (lambda s: [1 - s, s, 0.05 + 0 * s])(np.clip((p[:, 1] + 6) * 0.5, 0, 1) * (np.abs(p[:, 0]) > 2.2) + 0.0)); h.grow(hair_paint(coats[0]), 5000, 4.2, lambda p, n: np.clip((-9 - p[:, 1]) / 2, 0, 1) * (p[:, 1] > -14.5) * np.clip((-1.6 - p[:, 2]) * 1.5, 0, 1), lambda p: np.stack([p[:, 0] * 0.2, 0 * p[:, 0] - 0.3, 0 * p[:, 0] - 1], 1), lift=0.35, clump=0.7, group=20, thick=0.055, seed=9)
    f.on("muzzle", h.parts); up = len(h.parts); h.add(tube([(0.4, -12.0, -5.0), (0.6, -14.0, -6.2), (0.8, -14.6, -8.6)], [(1.2, 0.35), (1.35, 0.35), (0.9, 0.3)], paint(0xc86a70, kind="skin", rough=0.25), seg=12, side=(1, 0, 0))); f.on("mouth", h.parts[up:]); c = V(J["neck2"]) + V((0, 0.05, -0.02)); f.on("crest0", tube([c + V((0.118 * math.sin(q), 0.035 * math.cos(q), 0.122 * math.cos(q))) for q in np.linspace(0, 6.283, 30)], [(0.018, 0.007)] * 30, paint(TEAM), seg=8, n=1, side=(0, 1, 0)), ball(c + V((0, -0.05, -0.125)), 0.020, brass())); horse_tail(f, hair_paint(coats[0]), 0.16, 0.7, up=0.9); return h


def dog_riders(v):
    """Terriers with tiny saddles. The dogs think it is a game, the rats do not."""
    w = "abcd".index(v); f = rat(v, seed=3, rig=Mounted(RAT, Steed(DOG)), hem=0.50); f.size = 0.98; g = f.rig; mine = f.head_; dog(f, ((0xe8e0d0, 0x2a2420, 0xd8cdb8), (0xd8cbb0, 0x2a2420, 0xc8b898), (0xe0dcd4, 0x2a2420, 0xd0c8ba), (0xb8a890, 0x2a2420, 0xa89880))[w], (0x7a4a26, 0x2a2624, 0x9a6430, 0x3a2e26)[w], w); c = V(DOG["saddle"])
    blanket(f, paint(TEAM), 3.0, 0.26, 0.19, leather(0x5a3a22)); f.on("trunk", lathe([(0.0, 0.030), (0.06, 0.028), (0.085, 0.0)], leather(0x5a3a22), 24, (0, c.y + 0.02, c.z + 0.005)), tube([(0.148 * math.sin(q), c.y - 0.03, 0.50 + 0.17 * math.cos(q)) for q in np.linspace(0, 6.283, 28)], [(0.014, 0.005)] * 28, leather(0x4a2f1c), seg=8, n=1, side=(0, 1, 0)))
    f.head_ = mine; wear(f, one_of(w, keep(sieve(), 3), flat_cap(0x3a3c44), [], keep(sieve(), 3))); lance_ = [tube([(0, 0, -0.35), (0, 0, 0.62)], [0.013, 0.011], paint(0xa8844e, kind="leather", grain=0.8), seg=10), plate([(-0.012, 0.58), (-0.014, 0.80), (0.004, 0.88), (0.016, 0.80), (0.012, 0.58)], 0.008, tin(), 0.002), coil((0, 0, 0.55), (0, 0, 0.62), 0.017, 5, 0.005)]; f.on("handR", held(g, "R", R.flat(one_of(w % 2, lance_, shiv(2))), 1.4, 0.98)); f.trail = blade_line(g, "R", 0.25, 0.86 if w % 2 == 0 else 0.30, 1.4)
    f.moves, f.guard = ride(dict(handR=(-0.50, -0.14, 1.20), haftR=(-0.5, 0.42, 0.95), handL=(0.22, -0.40, 1.08), haftL=(-0.3, -1, 0.3), spine=(16, 0, 0), head=(-12, 0, 6)), blow="cut" if w % 2 else "thrust", stride=0.30, tall=0.52, thick=0.14)
    if w % 2 == 0: f.thrusts = 0.045; f.moves["attack"] = mixed(f.moves["attack"], (0.30, 0.46, 0.66, 0.82), haftR=(-0.20, -1, 0.46), handR=(-0.47, -0.44, 1.42))  # past the dog's neck, not through it
    else: f.moves["attack"] = moves.amend(clear_of(f.moves["attack"]), {4: dict(handR=(-0.56, -0.62, 1.50), haftR=(-0.28, -1, 0.55))})
    f.moves["die"] = mixed(f.moves["die"], (0.30, 0.66, 2, 3), root=(1.06, 0.26, -0.76), haftR=(-0.9, -0.35, -0.05))  # clear of the dog, which is short
    return f


def gob(P):
    """What flies out of the pot: one torn sheet of slime with strings and drops."""
    d = limb(P, [(0, -8, 88), (3, -24, 96), (-2, -42, 95), (2, -58, 86)], (7.5, 6.5, 5.0, 2.2), flat=((1, 0, 0), 1.5)); d = melt(d, limb(P, [(-6, -14, 88), (-13, -30, 92), (-12, -44, 84)], (4, 2.6, 1.2)), 3); d = melt(d, limb(P, [(6, -16, 90), (14, -28, 98), (16, -42, 95)], (3.5, 2.2, 1.0)), 3)
    for c, r in (((6, -64, 80), 2.4), ((-14, -52, 78), 1.8), ((18, -50, 91), 1.6), ((-5, -66, 88), 1.3), ((2, -36, 80), 1.7)): d = np.minimum(d, egg(P, c, (r, r * 1.25, r)))
    return d - 0.8 * mottle(P, 16, 2)


def stink_thrower(v):
    """A soup cauldron on a cart. It was soup once."""
    J = dict(pivot=(0, 0.16, 0.52), post=(0, 0.0, 0.40), load=(0, -0.20, 0.96)); C = {n: (x * 0.34, y, 0.20) for n, x, y in (("wheelFL", 1, -0.30), ("wheelFR", -1, -0.30), ("wheelBL", 1, 0.40), ("wheelBR", -1, 0.40))}; w = "abcd".index(v); f = rat(v, seed=1, rig=Crewed(RAT, J, C), grips=(1.2, 1.2), scarf=w % 2 == 1); f.size = 1.0; g = f.rig; pot = paint(0x3a3c40, metal=True, rough=0.55); ooze = paint(0x56601c, kind="wet", rough=0.35); wood = paint(0x6a5238, kind="leather", grain=0.9)
    f.on("frame", [box((0.070, 0.98, 0.06), (x * 0.20, 0.05, 0.27), wood, 0.01) for x in (-1, 1)], [box((0.50, 0.09, 0.035), (0, y, 0.315), wood, 0.006, (0, 0, 3 * i)) for i, y in enumerate((-0.38, -0.22, 0.02, 0.24, 0.44))], [tube([(-0.36, y, 0.20), (0.36, y, 0.20)], [0.022] * 2, iron(), seg=10, n=1) for y in (-0.30, 0.40)], [tube([(x * 0.23, 0.16, 0.30), (x * 0.24, 0.16, 0.54)], [0.030, 0.026], wood, seg=10) for x in (-1, 1)], tube([(-0.24, 0.62, 0.42), (0.24, 0.62, 0.42)], [0.018] * 2, wood, seg=10), [tube([(x * 0.20, 0.48, 0.28), (x * 0.22, 0.62, 0.42)], [0.022, 0.020], wood, seg=10) for x in (-1, 1)])
    kettle = lambda: [lathe([(0.0, -0.20), (0.12, -0.185), (0.205, -0.08), (0.215, 0.03), (0.180, 0.13), (0.195, 0.165), (0.180, 0.165), (0.165, 0.13), (0.19, 0.03)], pot, 44, (0, 0.10, 0.62), raw=False), lathe([(0.0, 0.142), (0.10, 0.146), (0.176, 0.138)], ooze, 36, (0, 0.10, 0.62), wobble=lambda q, k: 1 + 0.02 * math.sin(5 * q)), [ball((0.09 * math.cos(q), 0.10 + 0.09 * math.sin(q), 0.768), 0.026 + 0.012 * (i % 3), ooze) for i, q in enumerate(np.linspace(0, 6.283, 6)[:-1])], [tube([(0.176, 0.10 + 0.05 * i, 0.77), (0.205, 0.08 + 0.05 * i, 0.68), (0.212, 0.08 + 0.05 * i, 0.60 - 0.04 * i)], [0.014, 0.018, 0.010], ooze, seg=10) for i in range(-1, 2)], [tube([(x * 0.20, 0.10, 0.66), (x * 0.255, 0.16, 0.56)], [0.020, 0.022], iron(), seg=10) for x in (-1, 1)]]
    f.on("beam", kettle(), box((0.05, 0.012, 0.16), (0, -0.115, 0.62), paint(TEAM), 0.004), tube([(-0.10, -0.112, 0.70), (0.10, -0.112, 0.70)], [0.007] * 2, wood, seg=6), draped([(0.60, 0.222, 0.222, 0.10, 0.2), (0.56, 0.222, 0.222, 0.10, 0.4), (0.50, 0.205, 0.205, 0.10, 0.6)], paint(TEAM), 80, 4, 0.03, 7)); V_, F_, _ = clay.sculpt(lambda P: gob(P), (-22, -72, 70), (22, 8, 112), 0.9 if kit.fine else 1.6, ("gob", 1)); f.on("load", solid(V_ * 0.0125 + (0, 0.04, 0.52), F_, ooze), tube([(0, 0.05, 0.80), (0.02, -0.10, 1.12), (-0.01, -0.22, 1.36), (0, -0.34, 1.56)], [0.085, 0.050, 0.034, 0.075], ooze, seg=14), [ball((0.13 * math.sin(2.4 * i), -0.20 - 0.05 * i, 1.10 + 0.10 * i), 0.016 + 0.007 * (i % 3), ooze) for i in range(9)])  # it leaves the pot in one long gulp
    for n, c in C.items(): f.on(n, wheel(0.20, 0.045, 0 if n[-1] == "L" else 6, c, solid_=n[-1] == "L"))
    wear(f, muzzle_rag(paint(TEAM) if w % 2 == 0 else paint(0xb8a888), w)); x = 0.62; guard = dict(SKULK, handR=(-0.34, -0.34, 1.10), haftR=(-0.2, -1, 0.1), handL=(0.34, -0.34, 1.10), haftL=(0.2, -1, 0.1)); serve(f, guard, (x, 0.30, -28), (0, 1.05, 0), -14.0, 52.0, 0.14, strain=20.0); del f.trail; splayed(f); own = dict(f.moves)
    for n in own: f.moves[n] = lambda t, n=n: {**own[n](t), "load": (float(np.interp(t, (0.44, 0.45, 0.5, 0.625, 0.68, 0.69), (0, 0.6, 0.72, 1.12, 1.15, 0))) if n == "attack" else 0, 0, 0)}  # the slime is in the air only while it flies
    return f


def whistle(): m = tin(); return [tube([(0, 0, -0.20), (0, 0, 0.16)], [0.0115, 0.0095], m, seg=12)] + [ball((0.0095, 0, z), 0.0045, paint(0x1a1612)) for z in (-0.16, -0.12, -0.08, 0.05, 0.08)] + [tube([(0, 0, 0.14), (0, 0, 0.17)], [0.014, 0.014], brass(), seg=12)]


def pipers(v):
    """Tin whistles and a smoke pot. When the tune changes, a thousand feet change with it."""
    w = "abcd".index(v); f = rat(v, paint(TEAM), seed=2, hem=0.40, scarf=False, dress="tailcoat"); g = f.rig; f.size = 0.92; c = joint(f, "neck"); f.skin(["chest", "neck"], ruff([(0.128 * math.sin(q), c.y + 0.03 - 0.118 * math.cos(q), c.z - 0.012 - 0.03 * math.cos(q)) for q in np.linspace(0, 6.283, 18)], [0.030] * 18, (0xe0d6c0, 0xb8a888), 9000, 0.045, lambda p: np.stack([p[:, 0] * 2.6, (p[:, 1] - c.y) * 2.4, 0 * p[:, 0] - 0.7], 1), 5))
    hat = [lathe([(0.1, 16.5), (6.2, 16.8), (6.6, 12.0), (6.9, 7.2), (12.0, 6.6), (12.2, 6.1), (6.8, 6.3)], paint((0x3a2e38, 0x2c3440, 0x4a3428, 0x2a2a30)[w]), 48, (0, 0.6, 0), raw=False, wobble=lambda q, k: 1 + 0.03 * math.sin(2 * q + 1)), tube([(6.95 * math.cos(q), 0.6 + 6.95 * math.sin(q), 8.0) for q in np.linspace(0, 6.283, 36)], [(1.0, 0.3)] * 36, paint(TEAM), seg=8, n=1, side=(0, 0, 1))]; wear(f, hat); wear(f, quills([((6.4, 1.5, 7.6), (0.45, 0.5, 1.0), (0, -1, 0.3), 14, 1.5, 0xe0d4b8, 0.35)], 0x6a5a48))
    if w % 2 == 0: f.on("handR", held(g, "R", R.flat(shiv(0)), 1.4, 0.98)); f.on("handL", held(g, "L", R.flat(whistle()), 1.4, 0.98))
    else:
        f.on("handR", held(g, "R", R.flat(shiv(1)), 1.4, 0.98)); m = axes(g, "L") @ Matrix.Scale(HAND, 4); a = m @ V(heads.haft_at(1.4)); g.hang("pot", "handL", tuple(a), tuple(a + V(g.haft["L"][0]) * -0.26), 26, 3, 1.2); d = V(g.haft["L"][0]) * -1; at = lambda t, r=0, q=0: a + d * t + (d.orthogonal().normalized() * math.cos(q) + d.cross(d.orthogonal()).normalized() * math.sin(q)) * r
        f.by(lambda P: {"pot": np.ones(len(P))}, [tube([at(0), at(0.17, 0.045, q)], [0.004, 0.004], iron(), seg=6, n=1) for q in (0, 2.1, 4.2)], tube([at(0.17), at(0.20), at(0.26), at(0.29)], [0.058, 0.066, 0.060, 0.030], paint(0xa06a3a, metal=True), seg=20), [ball(at(0.15 - 0.055 * i, 0.012 * i, i * 1.8), 0.024 + 0.011 * i, smoke_(0xc8c4b8, 0.22)) for i in range(5)])
    f.trail = blade_line(g, "R", 0.12, 0.36, 1.4); guard = dict(SKULK, spine=(12, 0, -8), handL=(0.03, -0.58, 1.16) if w % 2 == 0 else (0.44, -0.40, 1.34), haftL=(-0.08, 0.5, 0.85) if w % 2 == 0 else (0, 0.05, 1)); f.thrusts = 0.045; return rush(f, guard, moves.amend(moves.thrust(guard, 1.0), {1: dict(root=(0, 0.08, -0.13), spine=(20, 0, -20), handR=(-0.50, 0.04, 1.02)), 2: dict(root=(0, 0.16, -0.10), hips=(0, 0, -34), spine=(-8, 0, -26), head=(-6, 0, 44), handR=(-0.50, 0.24, 1.30), haftR=(0.1, -1, 0.35), footL=(0.04, -0.22, 0.10)), 3: dict(root=(0, -0.10, -0.08), spine=(6, 0, -8), handR=(-0.36, -0.12, 1.32), haftR=(0.05, -1, 0.1), footL=(0.05, -0.48, 0.02)), 4: dict(root=(0, -0.32, -0.15), spine=(24, 0, 20), handR=(-0.10, -0.74, 1.10), handL=(0.44, 0.10, 1.16)), 5: dict(root=(0, -0.33, -0.17), spine=(28, 0, 24), handR=(-0.06, -0.76, 1.02), handL=(0.46, 0.14, 1.12))}))


def sewer_guard(v):
    """Pan-lid shields, sieve helmets and a discipline that shames the palace."""
    w = "abcd".index(v); f = rat(v, leather((0x6a5038, 0x5a4a40, 0x745a3c, 0x4e4036)[w]), seed=1, hem=0.44, dress="shirt"); g = f.rig; wear(f, sieve(), *([candle((0, -1.5, 12.0))] if w == 0 else [])); f.skin(TORSO, [place(plate([(-0.055, -0.040), (0.055, -0.040), (0.050, 0.040), (-0.050, 0.040)], 0.008, (tin(), rusty())[(i + k) % 2], 0.003), (0.062 * (2 * k - 1), -0.158 + 0.010 * (i == 2), 0.755 + 0.075 * i), (4, 0, (2 * k - 1) * 22)) for i in range(3) for k in range(2)])
    f.on("shield", place(R.flat(lid(0.20)), joint(f, "shield") + V((0, -0.09, 0)))); poker = [tube([(0, 0, -0.16), (0, 0, 0.42)], [0.011, 0.010], iron(), seg=10), tube([(0, 0, 0.40), (0, 0, 0.56)], [(0.017, 0.007), (0.001, 0.001)], tin(), seg=10, side=(1, 0, 0)), tube([(-0.05, 0, 0.055), (0.05, 0, 0.055)], [0.009, 0.009], brass(), seg=8), tube([(0, 0, -0.06), (0, 0, 0.045)], [0.016, 0.016], leather(0x3a2616), seg=10)]; f.on("handR", held(g, "R", poker, 1.4, 0.98)); f.trail = blade_line(g, "R", 0.25, 0.56, 1.4); f.thrusts = 0.045
    guard = dict(SKULK, spine=(10, 0, -6), head=(-10, 0, 12), handR=(-0.40, -0.20, 1.12), haftR=(-0.20, 0.20, 1), handL=(0.18, -0.42, 1.12), shield=(0.10, -1, 0.05)); return rush(f, guard, moves.thrust(guard, 1.0), stride=0.32, lift=0.16, lean=9)


def cutpurses(v):
    """Black coats and thin knives, fast up a leg and gone before the scream."""
    w = "abcd".index(v); f = rat(v, paint((0x2a2830, 0x26282c, 0x302a2a, 0x222026)[w]), seed=0, hem=0.38, sash_=True, legs=paint(0x2a2628), dress="tailcoat"); g = f.rig; wear(f, [tube([(8.0 * math.cos(q), 0.6 + 9.2 * math.sin(q), 5.0 + 0.4 * math.sin(q)) for q in np.linspace(0, 6.283, 40)], [(1.7, 0.4)] * 40, paint(TEAM), seg=10, n=1, side=(0, 0, 1))] if w % 2 == 0 else [cowl_(paint(TEAM), w)])
    f.skin(["pelvis", "spine"], tube([(0.172 * math.sin(q), 0.012 - 0.168 * math.cos(q), 0.715 + 0.010 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 48)], [(0.052, 0.012)] * 48, paint(TEAM), seg=12, n=1, side=(0, 0, 1)))
    f.rig.build = (0.78, 0.92, 0.45); cape(f, paint((0x2a2830, 0x26282c, 0x302a2a, 0x222026)[w]), 0.34, 0.24, w, collar=paint(0x1e1c22)); [f.on(f"hand{s}", held(g, s, [tube([(0, 0, 0.0), (0, 0, 0.18), (0, 0, 0.36)], [(0.013, 0.006), (0.012, 0.005), (0.001, 0.001)], steel(), seg=8, side=(1, 0, 0)), tube([(0, 0, 0.05), (0, 0, -0.06)], [0.012, 0.012], leather(0x1e1816), seg=10), tube([(-0.03, 0, 0.05), (0.03, 0, 0.05)], [0.006] * 2, brass(), seg=8)], 1.4, 0.98)) for s in "LR"]; f.trail = blade_line(g, "R", 0.12, 0.36, 1.4); f.on("pelvis", pouch((-0.160, -0.085, 0.66), leather(0x7a4a2a), 0.7), pouch((0.155, -0.09, 0.66), leather(0x8a3a34), 0.6))
    guard = dict(SKULK, root=(0, 0, -0.12), spine=(26, 0, -10), head=(-24, 0, 14), handR=(-0.40, -0.28, 1.12), haftR=(-0.1, -1, 0.3), handL=(0.34, -0.36, 1.18), haftL=(0.2, -0.9, 0.4)); return rush(f, guard, moves.dance(guard, 0.95), stride=0.42, lift=0.22, lean=20)


def nest(a, b, c, **k): return {**card(a, b, c), "team": CARD, "lens": 166, "close": 0.277, "look": (0.0, -0.05, 0.98), "from": (0.0, -7.0, 1.20), **k}
gutter_mob.card = nest(dict(handR=(-0.54, -0.32, 1.20), haftR=(-0.55, -0.20, 1), spine=(12, 0, 6), head=(-12, -3, -14)), {}, {}); long_tails.card = nest(dict(handR=(-0.52, -0.30, 0.96), haftR=(-0.42, -0.38, 1), spine=(10, 0, 6), head=(-10, 0, -14)), dict(handR=(-0.44, -0.26, 1.04), haftR=(0.10, -0.2, 1)), dict(handR=(-0.44, -0.26, 1.04), haftR=(-0.16, -0.1, 1)), lens=140, look=(0.0, -0.05, 1.26), close=0.243); pebble_slingers.card = nest(dict(handR=(-0.56, -0.30, 1.42), spine=(10, 0, 6), head=(-10, 0, -14)), {}, {}, close=0.25); pipers.card = nest(dict(handL=(0.03, -0.58, 1.18), haftL=(-0.08, 0.5, 0.85), handR=(-0.50, -0.30, 1.10), spine=(8, 0, 4), head=(-6, 0, -12)), {}, {}, lens=154, look=(0.0, -0.05, 1.04)); sewer_guard.card = nest(dict(handR=(-0.54, -0.30, 1.14), haftR=(-0.4, -0.1, 1), handL=(0.26, -0.40, 0.94), shield=(0, -1, 0.05), spine=(6, 0, 6), head=(-6, 0, -12)), {}, {}, look=(0.0, -0.05, 1.0)); cutpurses.card = nest(dict(handR=(-0.50, -0.36, 1.16), haftR=(-0.7, -0.2, 0.9), handL=(0.28, -0.40, 1.16), haftL=(0.6, -0.2, 0.8), spine=(14, 0, 6), head=(-14, 0, -12)), {}, {})
long_tails.card["loose"] = True
dog_riders.card = {**nest({}, {}, {}, lens=100), "look": (0.04, 0, 1.20), "who": [("a", dict(crane=(4, 0, 12), nod=(4, 0, 0)), 26, (0.10, -0.40, 0)), ("b", dict(crane=(0, 0, -8)), 40, (-0.60, 0.55, 0)), ("c", {}, 34, (0.56, 0.60, 0))]}; stink_thrower.card = {**nest({}, {}, {}, lens=120), "close": 0, "look": (-0.34, 0, 0.66), "from": (0.0, -7.0, 2.7), "who": [("a", dict(crew=(0.02, 0.94, 26), load=(0, 0, 0), draw=(0, 0, 0), spine=(14, 0, 4), head=(-12, 0, -4), handR=(-0.16, -0.46, 0.92), haftR=(1, 0, 0.1), handL=(0.30, -0.40, 0.92), haftL=(-1, 0, 0.1)), 62, (-0.10, 0.20, 0))]}
UNITS = (gutter_mob, long_tails, pebble_slingers, dog_riders, stink_thrower, pipers, sewer_guard, cutpurses)
