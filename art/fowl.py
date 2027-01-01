"""Bodies, feathers and heads of the Avians: hollow and light, weight on the toes, a head that moves first. Every unit is one species: its proportions, its beak, its colours. Feathers lie in rows like tiles, never as fur."""
from rats import *
from clay import egg, limb, melt, carve, crease, mirror, pool as pool_
from heads import linear
from fishes import thin, mottle
from vermin import garment
from lizards import mixed, limp, harder
import clay, kit, beasts, lizards, people

HATCH = 2  # count up after a change to the shapes: finished ones are kept until their key changes
TAU = 2 * math.pi
YELLOW, HORN = 0xc08a2a, 0x2a231c
def wood(hex=0x7a5836): return paint(hex, kind="leather", grain=0.9)
BONES_ = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin")]


def build_of(leg=1.0, neck=1.0, wide=1.0, arm=1.0, lean=0.0):
    """Joints of a bird that stands up. `leg`, `neck`, `wide`, `arm`: lengths against a crow's."""
    z = 0.62 * leg; h = z + 0.44; return dict(hip=(0.082 * wide, 0.05, z + 0.04), spine=(0, 0.05, z + 0.12), chest=(0, 0.0 - lean, z + 0.29), neck=(0, -0.045 - lean, h + 0.10), head=(0, -0.085 - lean - 0.02 * neck, h + 0.10 + 0.155 * neck), shoulder=(0.130 * wide, -0.015 - lean, h + 0.015), elbow=(0.130 * wide + 0.095 * arm, 0.075 - lean, h + 0.015 - 0.170 * arm), wrist=(0.130 * wide + 0.185 * arm, -0.040 - lean, h + 0.015 - 0.325 * arm), knee=(0.115 * wide, -0.100 * leg, z * 0.80), hock=(0.112 * wide, 0.125 * leg, z * 0.46), ankle=(0.116 * wide, 0.0, 0.055), toe=(0.124 * wide, -0.110, 0.018))


def carcass(P, J, girth=1.0, breast=1.0, thigh=1.0, neck=1.0, arm=1.0, rump=1.0):
    """The bird under its feathers: a keel in front, drumsticks, a neck that comes out of the shoulders in a curve."""
    M = mirror(P); j = {n: np.array(v, float) * 100 for n, v in J.items()}; s, c, n, h = j["spine"], j["chest"], j["neck"], j["head"]; q = girth
    d = pool_(egg(M, s + (0, 0, 1), (12.5 * q, 12.5 * q, 12.5)), egg(M, c + (0, -3.6 * breast, 1), (13.6 * q, 13.0 * q * breast, 16), (12, 0, 0)), egg(M, s + (0, 9, 1), (8.5 * q * rump, 12 * rump, 8.5 * rump), (18, 0, 0)), k=8)
    d = melt(d, limb(M, [c + (0, 0, 10), n + (0, 1.0, -1), (n + h) / 2 + (0, 1.6 * abs(h[2] - n[2]) / 16, 0), h + (0, 0.5, 1)], (11.5 * q, 8.0 * neck * q ** 0.5, 5.6 * neck, 5.4 * neck)), 5); a, e, w = j["shoulder"], j["elbow"], j["wrist"]
    d = melt(d, pool_(egg(M, a + (0.5, 0, -0.5), (6.4 * arm, 6.6 * arm, 7.4 * arm)), limb(M, [a, e], (5.4 * arm, 3.7 * arm)), limb(M, [e, e * 0.7 + w * 0.3, w], (3.7 * arm, 4.0 * arm, 2.5 * arm)), k=2), 3.5); p, k, o = j["hip"], j["knee"], j["hock"]
    return melt(d, pool_(limb(M, [p + (0, 0, 3), p * 0.45 + k * 0.55 + (0.5, 0.5, 0), k], (10.5 * thigh, 9.4 * thigh, 5.8 * thigh)), limb(M, [k, k * 0.55 + o * 0.45 + (0, 1, 0), o * 0.92 + k * 0.08], (5.8 * thigh, 5.0 * thigh, 2.3)), k=3), 5)


# ---------------------------------------------------------------- feathers

VT, VW = np.array((0, 0.10, 0.35, 0.65, 0.86, 0.96, 1.0)), np.array((0.15, 0.55, 0.92, 1.0, 0.80, 0.45, 0.06))


def vanes(at, along, up, length, wide, C, mat=None, bend=0.12, tips=0.62, worn=0.62):
    """Many feathers in one object. `at`, `along`, `up`, `C` (linear colour): one row for each. The ends darken to `tips` of the colour, or to a colour of their own if `tips` is one row for each."""
    at, d, up, C = (np.atleast_2d(np.asarray(v, float)) for v in (at, along, up, C)); n = len(at); d = d / np.linalg.norm(d, axis=1, keepdims=True); w = np.cross(d, np.broadcast_to(up, d.shape)); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9); u = np.cross(w, d); L, B = (np.broadcast_to(np.asarray(v, float), (n,))[:, None, None, None] for v in (length, wide)); bend = np.broadcast_to(np.asarray(bend, float), (n,))[:, None, None, None]
    t, k, s = VT[None, :, None, None], VW[None, :, None, None], np.array((-1.0, 0, 1))[None, None, :, None]; e = lambda v: v[:, None, None, :]; P = e(at) + e(d) * L * t - e(u) * bend * L * t * t + e(w) * B * s * k + e(u) * 0.12 * B * (1 - np.abs(s)); q = np.array([(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(6) for j in range(2)]); F = (np.arange(n)[:, None, None] * 21 + q[None]).reshape(-1, 4)
    C = np.broadcast_to(C, (n, 3)); end = C * tips if np.ndim(tips) == 0 else np.broadcast_to(np.atleast_2d(tips), (n, 3)); col = e(C) + (e(end) - e(C)) * np.clip((t - worn) / (1 - worn), 0, 1); col = col * np.array((1.07, 0.74, 1.07))[None, None, :, None] * np.where(t < 0.2, 0.75, 1.0); return solid(P.reshape(-1, 3), F, mat or paint(0xffffff, kind="feather", tint=True, rough=0.6), tint=np.clip(np.broadcast_to(col, P.shape).reshape(-1, 3), 0.002, 1))


def tiles(P, N, cell, seed=0):
    """One place for each small cube of the skin, so that feathers overlap evenly."""
    i = np.random.default_rng(seed).permutation(len(P)); return i[np.unique((P[i] // cell).astype(int), axis=0, return_index=True)[1]]


def feathers(P, N, colour, cell=0.024, long=0.062, wide=0.017, flow=None, stretch=None, where=None, lift=0.16, seed=0, tips=0.72, coarse=1.4):
    """Clothes a skin. `colour(P, N)`: linear; `flow(P)`: where they point (down and back); `stretch(P)`: longer in some places."""
    cell, wide, long = (v if kit.fine else v * k for v, k in ((cell, coarse), (wide, coarse), (long, 1.12))); i = tiles(P, N, cell, seed); i = i[where(P[i])] if where else i; p, n = P[i], N[i]; d = flow(p) if flow else np.stack([0.15 * p[:, 0], 0 * p[:, 0] + 0.45, 0 * p[:, 0] - 1], 1); d = d / np.linalg.norm(d, axis=1, keepdims=True); d = d - n * (d * n).sum(1, keepdims=True); d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 0.05) + n * lift
    rnd = np.random.default_rng(seed + 1); k = rnd.uniform(0.85, 1.15, len(p)) * (stretch(p) if stretch else 1.0); C = colour(p, n) * rnd.uniform(0.86, 1.12, (len(p), 1)); return vanes(p - n * 0.003, d, n, long * k, wide * np.minimum(1.25, k ** 0.5), C, tips=tips)


def blend(*steps):
    """Colour by regions. First a hex, then pairs (weight(P, N) from 0 to 1, hex)."""
    def go(P, N):
        C = np.repeat(np.array(linear(steps[0]), float)[None], len(P), 0)
        for w, hue in steps[1:]: k = np.clip(np.broadcast_to(w(P, N), (len(P),)), 0, 1)[:, None]; C = C + (np.array(linear(hue)) - C) * k
        return C
    return go


soft = lambda x, k=40: np.clip(x * k + 0.5, 0, 1)
front = lambda edge=0.2, k=4.0: lambda P, N: soft(-N[:, 1] - edge, k) * (np.abs(P[:, 0]) < 0.20)


# ---------------------------------------------------------------- a head

class Head:
    """A place on the head in its own centimetres."""
    def __init__(self, f, at, size, spec): self.f, self.at, self.size, self.spec = f, np.array(at, float), size, spec; people.Head.made.append(self)  # a card looks for its leader here
    def w(self, x, y, z): return V(self.at) + V((x, y, z)) * self.size


BEAK = dict(skull=((0, 0, 2.0), (6.6, 7.6, 6.6)), cheek=((2.8, -2.4, 0.4), (4.0, 4.4, 4.2)), nape=5.4, up=(((0, -5.4, 1.6), (0, -10, 1.4), (0, -14.5, -0.6)), (2.6, 1.9, 0.35)), low=(((0, -5.0, -0.8), (0, -9.5, -1.2), (0, -12.5, -1.6)), (1.9, 1.2, 0.3)), flat=0.80, eye=(5.0, -4.2, 2.8, 1.25), iris=0xc87a18, lid=0x2a2420, beak=(0x3a322a, 0x1e1a18), cut=-6.0, feather=(1.35, 3.0, 0.85), stub=(2.5, -8.0))  # stub: where the neck leaves the skull, back and down


def bird_head(f, spec, colour, at=None, size=0.0150, bone="head", jaw=None):
    """Skull and beak, both sculpted; feathers from the face backwards, none on the eye. `colour(Q, N)` counts in the head's centimetres. `spec`: changes to BEAK."""
    s = {**BEAK, **spec}; at = V(at) if at is not None else joint(f, "head") + V((0, -0.022, 0.045)); h = Head(f, at, size, s); ex, ey, ez, er = s["eye"]; (c, r), (cc, cr) = s["skull"], s["cheek"]; key = lambda *more: ("fowl", HATCH, *more, *(s[n] for n in ("skull", "cheek", "nape", "up", "low", "flat", "eye", "stub")))
    def skull(P): M = mirror(P); d = melt(egg(M, c, r), egg(M, cc, cr), 3); d = melt(d, limb(M, [(c[0], c[1] + 1.5, c[2] - 1), (0, c[1] + s["stub"][0], c[2] + s["stub"][1])], (s["nape"], s["nape"])), 3.5); d = melt(d, limb(M, [(0, c[1] - r[1] * 0.5, s["up"][0][0][2]), s["up"][0][0]], (s["up"][1][0] * 1.5, s["up"][1][0] * 1.12)), 2.5); return carve(d, egg(M, (ex + 0.5, ey - 0.2, ez), (er * 1.15,) * 3), 0.6)
    def bill(P, upper):
        pts, rad = s["up" if upper else "low"]; d = limb(P, [(0, pts[0][1] + 3.0, pts[0][2]), *pts], (rad[0] * 0.95, *rad), flat=((1, 0, 0), s["flat"])); n = len(pts); Y, Z = np.array([p[1] for p in pts]), np.array([p[2] for p in pts])
        if not upper: return d
        mouth = np.interp(-P[:, 1], -Y, Z - np.array(rad) * 0.55); d = np.where(P[:, 1] > Y[-1] * 0.93, np.maximum(d, mouth - P[:, 2]), d); return carve(d, egg(mirror(P), (rad[0] * 0.62 * s["flat"], Y[0] * 0.78 + Y[1] * 0.22, Z[0] + rad[0] * 0.32), (0.34, 0.95, 0.30)), 0.2)
    lo, hi = np.minimum(np.array(c) - r, (0, 0, c[2] - 13)) - 3, np.array(c) + r + 3; hi[0] = max(hi[0], cc[0] + cr[0] + 2); hi[1] = max(hi[1], c[1] + s["stub"][0] + s["nape"] + 2); V_, F_, _ = clay.sculpt(skull, tuple(lo), tuple(hi), 0.45 if kit.fine else 0.8, key("skull")); N = normals(V_, F_); put = lambda Q: Q * size + np.array(at); f.on(bone, solid(put(V_), F_, paint(0xffffff, kind="skin", tint=True), tint=np.clip(colour(V_, N) * 0.7, 0.002, 1)))
    P_ = np.array(s["up"][0]); reach = lambda pts, rad: ((-max(rad) - 1.5, min(p[1] for p in pts) - 2, min(p[2] for p in pts) - max(rad) - 1.5), (max(rad) + 1.5, pts[0][1] + 4, max(p[2] for p in pts) + max(rad) + 1.5)); a, b = (np.array(linear(x)) for x in s["beak"][:2])
    for upper in (True, False):
        pts, rad = s["up" if upper else "low"]; Q, G, _ = clay.sculpt(lambda P: bill(P, upper), *reach(pts, rad), 0.22 if kit.fine else 0.5, key("bill", upper)); t = np.clip((pts[0][1] - Q[:, 1]) / (pts[0][1] - pts[-1][1]), 0, 1)[:, None]; C = a + (b - a) * np.clip((t - s.get("turn", 0.35)) * 2.2, 0, 1); f.on(bone if upper else jaw or bone, solid(put(Q), G, paint(0xffffff, kind="bone", tint=True, rough=0.50), tint=np.clip(C * (0.9 + 0.12 * np.sin(Q[:, 1:2] * 5)), 0.002, 1)))
    cell, long, wide = s["feather"]; bare = s.get("bare"); base = s["up"][0][0]; br = s["up"][1][0]
    def grow(q): e = np.linalg.norm(q - np.stack([np.sign(q[:, 0]) * ex, 0 * q[:, 0] + ey, 0 * q[:, 0] + ez], 1), axis=1); return (e > er * 1.42) & ((q[:, 1] > base[1] + 1.1) | (np.hypot(q[:, 0], q[:, 2] - base[2]) > br * 1.25)) & (~bare(q) if bare else True)
    o = feathers(V_, N, colour, cell, long, wide, lambda q: np.stack([0.10 * q[:, 0], 0 * q[:, 0] + 1.0, -0.12 - 0.05 * (c[2] + 4 - q[:, 2])], 1), lambda q: 0.55 + 0.45 * np.clip((q[:, 1] - base[1]) / 8, 0, 1.4), grow, 0.21, 5, 0.52); W = np.array([v.co[:] for v in o.data.vertices]); o.data.vertices.foreach_set("co", put(W).ravel()); f.on(bone, o)
    (a_, b_), (ra, rb) = (s["up"][0][0], s["low"][0][0]), (s["up"][1][0], s["low"][1][0]); f.on(bone, ball(h.w(0, a_[1] - 0.8, (a_[2] + b_[2]) / 2), (min(ra, rb) * 0.72 * s["flat"] * size, 3.6 * size, (a_[2] - b_[2]) * 0.42 * size), paint(0x3a1412, kind="skin", rough=0.6)))  # the throat, seen when the beak is open
    rim = s.get("ring")
    for x in (-1, 1): f.on(bone, ball(h.w(x * ex * 0.90, ey + 0.1, ez), er * 1.22 * size, paint(s["lid"], kind="skin")), ball(h.w(x * ex, ey - 0.15, ez), er * size, paint(s["iris"], kind="wet")), ball(h.w(x * (ex + er * 0.62), ey - er * 0.42, ez + 0.05), er * s.get("pupil", 0.62) * size, paint(0x050404, kind="wet")), ball(h.w(x * (ex + er * 0.95), ey - er * 0.75, ez + er * 0.42), er * 0.16 * size, paint(0xffffff, glow=1.2)), *([tube([h.w(x * (ex + 0.12 * er), ey + math.cos(q) * er * 1.22, ez + math.sin(q) * er * 1.22) for q in np.linspace(0, TAU, 21)], [er * 0.20 * size] * 21, paint(rim, kind="skin"), seg=8, n=1)] if rim else []))
    return h


def crest_(h, spots, mat=None, bone="head", bend=0.10, tips=0.6, worn=0.62):
    """Single feathers on the head: (place, way, up, length, width, hex)."""
    s = h.size; h.f.on(bone, vanes([tuple(h.w(*p)) for p, *_ in spots], [d for _, d, *_ in spots], [u for _, _, u, *_ in spots], [l * s for *_, l, _, _ in spots], [w * s for *_, w, _ in spots], [linear(c) for *_, c in spots], mat, bend, tips, worn))


# ---------------------------------------------------------------- the bird

def fowl(v, J, coat, head_, hues, girth=1.0, breast=1.0, thigh=1.0, neck=1.0, arm=1.0, rump=1.0, skin=YELLOW, foot=1.0, webbed=False, rig=None, long=1.0, stretch=None, grips=(1.3, 1.3), curl=(None, None), hands_=0.86, size=0.0150, claw=HORN, tail=None, wing=None, head_up=0.0, trousers_=None, mitt=None):
    """A bare bird with its head on. `coat(P, N)`: colour of the body in metres; `head_`: changes to BEAK; `hues(Q, N)`: colour of the head; `tail`, `wing`: see `fan_of` and `sleeves_of`; `mitt`: hands of another colour than the feet."""
    w = "abcd".index(v); g = rig or Biped(J, hock=True); f = Body(g); f.w = w; g.skirt_span = (J["spine"][2], J["knee"][2] - 0.05); g.build = (1.0, 1.0, 0.0); g.fat.update(pelvis=1.9 * girth, spine=1.9 * girth, chest=2.0 * girth, neck=1.0, thighL=1.2 * thigh, thighR=1.2 * thigh); top = J["head"][2] * 100 + 9; x = J["wrist"][0] * 100 + 7
    V_, F_, _ = clay.sculpt(lambda P: carcass(P, J, girth, breast, thigh, neck, arm, rump), (-max(x, 24 * girth), -30 * girth * breast ** 0.5 - 6, J["hock"][2] * 100 - 6), (max(x, 24 * girth), 34 * max(girth, rump), top), 0.8 if kit.fine else 1.4, ("carcass", HATCH, girth, breast, thigh, neck, arm, rump, sorted((n, tuple(p)) for n, p in J.items()))); P = V_ * 0.01; N = normals(P, F_); C = coat(P, N); f.pelt = f.skin(BONES_, solid(P, F_, paint(0xffffff, kind="skin", tint=True), tint=np.clip(C * 0.6, 0.002, 1))); f.flesh = P, N
    f.skin(BONES_, feathers(P, N, coat, 0.026, 0.066 * long, 0.0175, None, stretch, None, 0.15, 3 + w), sharp=6); hide = paint(skin, kind="skin", grain=0.6, rough=0.45); horn = paint(claw, kind="bone", rough=0.3); feet(f, J, hide, horn, foot, webbed)
    for i, s in enumerate("RL"): f.on(f"hand{s}", hand(g, s, None, grips[i], curl[i], size=hands_, thick=0.80, long=1.14, hex=mitt or dusk(skin)), cuff(g, s, coat, hands_))
    f.head_ = bird_head(f, head_, hues, joint(f, "head") + V((0, -0.022, 0.045 + head_up)), size)
    if tail: fan_of(f, J, **tail)
    if wing: sleeves_of(f, J, **wing)
    return f


def dusk(hue, k=0.70): return sum(int(((hue >> n) & 255) * k) << n for n in (16, 8, 0))


def cuff(g, s, coat, k=1.0):
    """Short feathers that grow from the wrist over the back of the hand: only the claws look out."""
    p, q = (np.array(g.bones[f"hand{s}"][i], float) for i in (1, 2)); d = (q - p) / np.linalg.norm(q - p); u = np.cross(d, (0, 1.0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); A_ = [[], [], [], [], []]
    for j in range(2):
        for i in range(11): a = TAU * (i + 0.5 * j) / 11; o = u * math.cos(a) + v * math.sin(a); [n.append(e) for n, e in zip(A_, (p - d * (0.022 + 0.018 * j) * k + o * (0.019 + 0.004 * j) * k, d + o * 0.22, o, (0.066 - 0.012 * j) * k, 0.0135 * k))]
    P = np.array(A_[0]); return vanes(*A_, coat(P, np.array(A_[2])) * np.tile((1.0, 0.86), len(P))[: len(P), None], None, 0.10)


def feet(f, J, hide, horn, k=1.0, webbed=False):
    """Thin shanks with rings of scale, three long toes and one behind."""
    g = f.rig
    for s, x in (("L", 1), ("R", -1)):
        a, t = (V(g.bones[f"foot{s}"][i]) for i in (1, 2)); h = V(J["hock"]); h.x *= x; n = 17; f.skin([b for b in (f"shin{s}", f"hock{s}") if b in g.bones], tube([h.lerp(a, i / (n - 1)) for i in range(n)], [(0.0185 + 0.0045 * abs(math.cos(3.14 * i / (n - 1))) ** 3 + 0.0012 * (i % 2)) * k for i in range(n)], hide, seg=12, n=1)); toes = []
        for q, l in ((-34, 0.135), (0, 0.160), (34, 0.135), (180, 0.085)): d = V((math.sin(math.radians(q)), -math.cos(math.radians(q)), 0)); p = [V((a.x, a.y, 0.045)), V((a.x, a.y, 0.026)) + d * l * 0.42 * k, V((a.x, a.y, 0.013)) + d * l * k]; toes.append(p); f.on(f"foot{s}", tube(p, [0.018 * k, 0.0150 * k, 0.0105 * k], hide, seg=10, n=6), spike(p[2] + V((0, 0, 0.004)), d + V((0, 0, -0.30)), 0.042 * k, 0.0090 * k, horn))
        if webbed: q = [toes[0][0], toes[0][2], toes[0][2].lerp(toes[1][2], 0.5) + V((0, 0.022, 0)), toes[1][2], toes[1][2].lerp(toes[2][2], 0.5) + V((0, 0.022, 0)), toes[2][2]]; o = mesh([V((p.x, p.y, 0.012 if i else 0.036)) for i, p in enumerate(q)], [(0, i, i + 1) for i in range(1, 5)], hide); o.modifiers.new("t", "SOLIDIFY").thickness = 0.010; f.on(f"foot{s}", o)


def fan_of(f, J, hexes=(0x2a2420, 0x4a4038), n=11, long=0.40, wide=0.040, spread=0.42, drop=-0.55, at=(0, 0.17, 0.02), middle=0.0, arch=0.05, tips=0.6, team=0, layers=2, stiff=48):
    """The tail: feathers side by side on a bone of its own. `middle`: how much longer the middle ones are; `arch`: how far they bend; `team`: how many in the middle wear a painted end."""
    g = f.rig; a = V((0, J["spine"][1], J["spine"][2])) + V(at); d0 = V((0, 1, drop)).normalized(); g.hang("fan", "pelvis", tuple(a), tuple(a + d0 * long * 0.6), stiff, 5, 0.06); rows = [[], [], [], [], [], []]; dyed = []
    for k in range(layers):
        for i in range(n - k): u = (i - (n - k - 1) / 2) / max(1, (n - k - 1) / 2); l = long * (1 - 0.30 * k) * (1 + middle * (1 - abs(u)) ** 1.3 - 0.10 * u * u); p = a + V((0.050 * u, 0.0, 0.010 * k - 0.010 * abs(u) + 0.0016 * (i % 2))); d = V((spread * u, 1, drop)); up = V((0.25 * u, -drop, 1)); [r.append(e) for r, e in zip(rows, (tuple(p), tuple(d), tuple(up), l, wide * (1 - 0.12 * k), linear(hexes[(i + k) % len(hexes)])))]; dyed += [(tuple(p + V((0, 0, 0.007)) + d.normalized() * l * 0.62 - up.normalized() * arch * l * 0.38), tuple(d - up * arch * 1.3), tuple(up), l * 0.40, wide * 0.98)] if team and k == 0 and abs(i - (n - 1) / 2) < team / 2 else []
    f.by(lambda P: (lambda t: {"pelvis": 1 - t, "fan": t})(np.clip(((P - np.array(a)) @ np.array(d0) + 0.02) / 0.08, 0, 1)), vanes(*rows, None, arch, tips))
    if dyed: f.on("fan", vanes(*zip(*dyed), np.ones((len(dyed), 3)), paint(TEAM, kind="feather", rough=0.6), arch))


def sleeves_of(f, J, hexes=(0x2a2420, 0x4a4038), long=0.30, rows=3, wide=0.021, n=13, tips=0.6, team=True, back=0.75, out=0.35, tight=1.0):
    """The wing on the arm: great feathers from the hand to the elbow, shorter ones over them, the longest at the wrist. Their ends are painted in the side's colour."""
    for s, x in (("L", 1), ("R", -1)):
        a, b, c = (np.array(J[k]) * (x, 1, 1) for k in ("shoulder", "elbow", "wrist")); A_ = [[], [], [], [], [], []]; dyed = []
        for r in range(rows):
            for i in range(n):
                t = 0.25 + 1.70 * i / (n - 1); p = a + (b - a) * t if t < 1 else b + (c - b) * (t - 1); l = long * (1 - 0.32 * r) * (0.55 + 0.45 * math.sin(min(1.57, 0.95 * t))) * tight; d = np.array((x * out * (0.3 + 0.35 * t), back * (1.15 - 0.30 * t), -0.95)); d /= np.linalg.norm(d); up = np.array((x, 0.15, 0.30)); p = p + (x * (0.006 + 0.010 * r), 0.014 - 0.006 * r, 0.010 + 0.006 * r)
                for q, e in zip(A_, (p, d, up, l, wide * (1 - 0.08 * r), linear(hexes[(r + (i % 2) * (len(hexes) > 2)) % len(hexes)]))): q.append(e)
                if team and r == 0 and i > 2: dyed.append((p + d * l * 0.66 + np.array((x * 0.004, 0, 0)), d, up, l * 0.36, wide * 1.02))
        f.skin([f"arm{s}", f"fore{s}"], vanes(*A_, None, 0.10, tips), *([vanes(*zip(*dyed), np.ones((len(dyed), 3)), paint(TEAM, kind="feather", rough=0.6), 0.06)] if dyed else []), sharp=9)


# ---------------------------------------------------------------- what they wear: beads, woven belts, harness

def line_on(f, pts, n=60, closed=False, gap=0.016):
    """Points on the body under a line drawn near it: places, the ways out, and the ways along."""
    Q = np.array(spline([tuple(p) for p in pts] + ([tuple(pts[0])] if closed else []), max(2, n // (len(pts) - (not closed)))))[:, :3]; Q = Q[:-1] if closed else Q; P, N = f.flesh; axis = Q.mean(0) if closed else np.array((0, 0.0, 0)); i = np.array([np.argmin(((P - q) ** 2).sum(1)) for q in Q]); C, O = P[i].copy(), N[i].copy(); roll_ = lambda X, k: (np.roll(X, k, 0) if closed else np.concatenate((X[:1],) * k + (X[:-k],)) if k > 0 else np.concatenate((X[-k:],) + (X[-1:],) * -k))
    for _ in range(4): C = (roll_(C, 1) + 2 * C + roll_(C, -1)) / 4; O = (roll_(O, 1) + 2 * O + roll_(O, -1)) / 4
    O /= np.linalg.norm(O, axis=1, keepdims=True); T = roll_(C, -1) - roll_(C, 1); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); return C + O * gap, O, T


def around(f, z, tilt=0.0, n=24, y=None, wide=0.5):
    """A ring of places round the body at the height `z`, higher at the back by `tilt`."""
    P, _ = f.flesh; near = P[(np.abs(P[:, 2] - z) < 0.03) & (np.abs(P[:, 0]) < wide * 0.4)]; c = near.mean(0) if y is None else np.array((0, y, z)); c[0] = 0; r = np.percentile(np.linalg.norm(near[:, :2] - c[:2], axis=1), 80); return [(c[0] + r * math.sin(q), c[1] - r * math.cos(q), z - tilt * math.cos(q)) for q in np.linspace(0, TAU, n, endpoint=False)]


def band_on(f, pts, wide, mat, closed=False, gap=0.017, n=60, thick=0.007, stitch=None, zig=0):
    """A strap or a woven belt that lies on the feathers. `stitch`: hex of a pattern woven into it."""
    C, O, T = line_on(f, pts, n, closed, gap); S = np.cross(T, O); m = len(C); u = np.linspace(-1, 1, 5); G = np.concatenate([C + S * wide * k / 2 - O * 0.10 * wide * k * k for k in u]); quads = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(4) for i in range(m if closed else m - 1)]; o = mesh([tuple(p) for p in G], quads, mat); o.modifiers.new("t", "SOLIDIFY").thickness = thick; out = [o]
    if stitch is not None: k = zig or max(6, int(m / 3.2)); t = np.arange(k * 2 + 1) / (k * 2) * (m if closed else m - 1); at = lambda X, q: X[int(q) % m] * (1 - q % 1) + X[(int(q) + 1) % m if closed else min(int(q) + 1, m - 1)] * (q % 1); out.append(tube([V(at(C, q) + at(O, q) * (thick * 0.6 + 0.001) + at(S, q) * wide * 0.27 * (1 if i % 2 else -1)) for i, q in enumerate(t)], [0.0042] * len(t), paint(stitch, kind="cloth"), seg=6, n=1))
    return out


BALL = None
def bead_row(C, r, mat, seed=0):
    """Many round beads in one object."""
    q = [(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)) for a in np.linspace(0, math.pi, 7) for b in np.linspace(0, TAU, 10, endpoint=False)]; F = [(i * 10 + j, (i + 1) * 10 + j, (i + 1) * 10 + (j + 1) % 10, i * 10 + (j + 1) % 10) for i in range(6) for j in range(10)]; r = np.broadcast_to(np.asarray(r, float), (len(C),)); return solid((np.array(C)[:, None] + np.array(q)[None] * r[:, None, None]).reshape(-1, 3), (np.arange(len(C))[:, None, None] * 70 + np.array(F)[None]).reshape(-1, 4), mat)


def bead_collar(f, z, rows=4, tilt=0.05, step=0.021, r=0.0105, hexes=(None, 0xd8cdb0, None, 0xb8482a), gap=0.022, bones=("chest", "neck")):
    """Rows of beads round the root of the neck, lying on the breast. None: the side's colour."""
    for k in range(rows):
        C, O, _ = line_on(f, around(f, z - step * k, tilt + 0.012 * k), 72, True, gap); d = np.linalg.norm(np.roll(C, -1, 0) - C, axis=1); s = np.concatenate(((0,), np.cumsum(d))); m = max(10, int(s[-1] / (2.05 * r))); q = np.arange(m) / m * s[-1]; D = np.concatenate((C, C[:1])); at = np.stack([np.interp(q, s, D[:, i]) for i in range(3)], 1); hue = hexes[k % len(hexes)]; f.skin(list(bones), bead_row(at, r, paint(TEAM if hue is None else hue, kind="wet", rough=0.25)))


def woven_belt(f, z=None, wide=0.050, tilt=-0.015, stitch=0xe0d4b4, ends=True, gap=0.020, side=0.09):
    """A belt woven in the side's colour with a pale zigzag, its fringed ends hanging at the hip."""
    J = f.rig.J; z = z or J["spine"][2] + 0.01; f.skin(["pelvis", "spine"], *band_on(f, around(f, z, tilt), wide, paint(TEAM), True, gap, stitch=stitch, zig=18))
    if ends:
        P, _ = f.flesh; near = P[(np.abs(P[:, 2] - z) < 0.02) & (np.abs(P[:, 0] - side) < 0.03)]; y = near[:, 1].min() - gap - 0.012; g = f.rig
        for i, (dx, l) in enumerate(((0.0, 0.24), (0.034, 0.19))): g.hang(f"end{i}", "pelvis", (side + dx, y, z), (side + dx + 0.01, y - 0.01, z - l), 40, 5, 0.3, push=(0, -1, 0)); f.by(lambda P, z=z, i=i: (lambda t: {"pelvis": 1 - t, f"end{i}": t})(np.clip((z - P[:, 2]) / 0.06, 0, 1)), tube([V((side + dx, y - 0.004 * i, z + 0.012)), V((side + dx + 0.004, y - 0.012, z - l * 0.5)), V((side + dx + 0.010, y - 0.004, z - l))], [(0.019, 0.005), (0.021, 0.005), (0.020, 0.005)], paint(TEAM), seg=8, side=(1, 0, 0)), [tube([V((side + dx + 0.010 + 0.007 * u, y - 0.004, z - l + 0.004)), V((side + dx + 0.012 + 0.010 * u, y - 0.006, z - l - 0.045))], [0.0032, 0.0022], paint(0xe0d4b4), seg=5, n=2) for u in (-2, -1, 0, 1, 2)])


def harness(f, mat=None, wide=0.030, cross=True, stud=0xb08a3a, low=None):
    """Two straps over the shoulders that cross on the breast, and a stud where they meet."""
    J = f.rig.J; c, s = J["chest"], J["shoulder"]; z = low or J["spine"][2] + 0.02; mat = mat or leather(0x5a3a24); P, _ = f.flesh
    for x in ((1, -1) if cross else (1,)): f.skin(["chest", "spine", "pelvis"], *band_on(f, [(x * 0.11, 0.14, z + 0.10), (x * 0.085, 0.10, s[2] - 0.02), (x * 0.080, s[1], s[2] + 0.075), (x * 0.060, c[1] - 0.12, s[2] - 0.02), (0.0, c[1] - 0.20, c[2] + 0.03), (-x * 0.09, c[1] - 0.14, z + 0.05), (-x * 0.13, 0.0, z)], wide, mat, n=54, gap=0.020 + 0.004 * (x < 0)))
    if cross: C, O, _ = line_on(f, [(0, c[1] - 0.2, c[2] + 0.06), (0, c[1] - 0.2, c[2])], 3, gap=0.034); f.on("chest", aim([lathe([(0.0, 0.010), (0.016, 0.008), (0.024, 0.002), (0.0, -0.004)], paint(stud, metal=True, rough=0.4), 20, raw=True)], tuple(C[1]), tuple(O[1])))


# ---------------------------------------------------------------- how they move

PERCH = dict(beasts.PROWL, root=(0, 0, -0.045), hips=(4, 0, -12), spine=(6, 0, -8), head=(-12, 0, 14), handR=(-0.50, -0.20, 1.16), haftR=(-0.45, 0.30, 1), handL=(0.40, -0.32, 1.18), haftL=(0.6, -0.4, 0.7))


def quick(f, turn_=18.0, bob=9.0):
    """The head moves first and in jerks: a look this way, a look that way; and with every step it goes forward and waits for the body."""
    still, go = f.moves["idle"], f.moves["walk"]; add = lambda c, p, r, y: {**c, "head": tuple(a + b for a, b in zip(c.get("head", (0, 0, 0)), (p, r, y)))}
    f.moves["idle"] = lambda t: add(still(t), float(np.interp(t, (0, 0.12, 0.17, 0.48, 0.53, 0.80, 0.85, 1), (0, 0, -5, -5, 6, 6, 0, 0))), float(np.interp(t, (0, 0.12, 0.17, 0.48, 0.53, 0.80, 0.85, 1), (0, 0, 9, 9, -7, -7, 0, 0))), turn_ * float(np.interp(t, (0, 0.12, 0.17, 0.48, 0.53, 0.80, 0.85, 1), (0, 0, 1, 1, -0.8, -0.8, 0, 0))))
    f.moves["walk"] = lambda t: add(go(t), bob * float(np.interp((2 * t) % 1, (0, 0.25, 1), (-1, 1, -1))), 0, 0); return f


def sooner(f):
    """Struck, a bird is off its feet at once: light bones, small feet."""
    fall = f.moves["die"]; f.moves["die"] = lambda t: fall(float(np.interp(t, (0, 0.2, 0.4, 0.6, 1), (0, 0.34, 0.60, 0.80, 1)))); return f


def flock(f, guard, attack, going=None, breath=1.1, stride=0.34, lift=0.17, sway=1.4, bounce=0.034, lean=8.0, arms=0.10, thick=0.15, heavy=1.1, way=0, turn_=18.0, bob=9.0):
    """`way`: how the first look falls, see moves.die; its mates fall the other ways."""
    way = (way + f.w * 2) % 3
    lizards.settled(f, guard, going or beasts.trot(guard, hips=(4, 0, -4)), attack, breath, stride, lift, sway, bounce, lean, arms, thick=thick, heavy=heavy, way=way)
    if way != 2: f.moves["die"] = mixed(f.moves["die"], (0.45, 0.80, 2, 3), haftR=(-0.34, 0.06, 0.94))  # the weapon drops beside the body and does not stick out
    limp(f, 44); sooner(f); return quick(f, turn_, bob)


def roost(a, b, c, **k): return {**card(a, b, c), "team": 0xc8862a, "lens": 166, "close": 0.31, "look": (0.0, -0.05, 1.10), "from": (0.0, -7.0, 1.26), **k}
