"""Clothes and kit for whole people, on top of gear.py: a soldier is a few of these calls. Everything ties itself to the soldier `f`."""
from gear import *
from scipy.spatial import cKDTree
from people import *
import moves, rig as R
from rig import Biped, Body
from shoulders import Yoke
import headgear
from mane import mane, plaits, under_hood

TORSO, NECK = ["pelvis", "spine", "chest"], ["chest", "neck", "head"]


def joint(f, n): return V(f.rig.bones[n][1])


def person(joints=None, skirt=(0.97, 0.60), build=(1.0, 1.0, 0.0), rig=None):
    """A body with nothing on. `skirt`: from the belt to where the coat ends. `build`: how much wider and deeper than a human, and how much lower the shoulders are. `rig`: a Mounted or Crewed one."""
    g = rig or Biped(joints or R.HUMAN); g.skirt_span, g.build = skirt, build
    if skirt: panels(g, skirt[0], skirt[1], 0.17 * build[0], 0.135 * build[1])
    return Body(g)


def build(f): return getattr(f.rig, "build", (1.0, 1.0, 0.0))


def fit(f, *things):
    """Clothes cut for a human torso, let out and lowered for whoever wears them."""
    a, b, drop = build(f); m = Matrix.Diagonal((a, b, 1, 1)); m.translation = V((0, 0.02 * (1 - b), -drop)); things = R.flat(things)
    for o in things: o.data.transform(m)
    return things


def trousers(f, mat, shoe=None, r=(0.098, 0.074, 0.054), tall=15.0, size=1.0, wrap=None, crease=1.0):
    for s in "LR":
        hip, knee, ankle = (joint(f, n + s) for n in ("thigh", "shin", "foot"))
        f.skin([f"thigh{s}", f"shin{s}"], rumple(tube([hip + V((0, 0, 0.05)), hip.lerp(knee, 0.55), knee, knee.lerp(ankle, 0.45), ankle], [r[0], (r[0] + r[1]) / 2 + 0.006, r[1], r[1] * 0.98, r[2]], mat, seg=40, n=16), (hip, knee, ankle), 0.0085 * crease, 2.0 if s == "L" else 0.4))
        b, under = boots(f.rig, s, shoe or leather(), size, tall); f.skin([f"shin{s}", f"foot{s}"], b, sharp=8); f.on(f"foot{s}", under)
        if wrap: f.on(f"shin{s}", wraps(f.rig, f"shin{s}", (r[1] * 1.02, r[2] * 1.10), (0.22, 0.88), wrap, 6, 0.016))


def trunk(f, wide=1.0):
    """Notes how wide the coat is cut, for the shoulders."""
    from shoulders import ROWS
    wx, wy, z0 = build(f); f.trunk = [(z - z0, a * wide * wx, b * wide * wy) for z, a, b in ROWS]


def coat(f, mat, hem=0.60, wide=1.0, seed=3, stripe=0.0, fold=1.0, edge=None, rag=0.012, loose=0.0, flare=1.0):
    """A tunic to the hips or knees, belted at skirt[0]. `edge` paints a border on the hem, `flare`: how wide the skirt falls."""
    top, low = f.rig.skirt_span; wx, wy, z0 = build(f); w = wide * wx; a = fold; d = wy / wx
    body_ = draped([(top - 0.03, 0.178 * w, 0.140 * w * d, 0.02, 0.8 * a), (top + 0.015, (0.165 + loose) * w, (0.130 + loose) * w * d, 0.02, 0.6 * a), (1.04 - z0, (0.180 + loose) * w, (0.142 + loose) * w * d, 0.02, 1.7 * a), (1.16 - z0, 0.205 * w, 0.154 * w * d, 0.012, 1.4 * a), (1.30 - z0, 0.215 * w, 0.148 * w * d, 0.012, 1.0 * a), (1.385 - z0, 0.188 * w, 0.120 * w * d, 0.015, 0.5 * a), (1.44 - z0, 0.102 * w, 0.090 * w * d, 0.02, 0.0)], mat, 220, seed, 0.034, 8)
    f.under = body_; trunk(f, wide); f.skin(TORSO, striped(body_, stripe) if stripe else body_); k = lambda z: flare * (top - z) / (0.385 if not z0 else 0.30)  # the skirt widens downwards
    rows = [(z, (0.166 + 0.124 * k(z)) * w, (0.131 + 0.119 * k(z)) * w * d, 0.02, (0.4 + 2.0 * k(z)) * a) for z in (top + 0.005, top - (top - hem) * 0.25, top - (top - hem) * 0.6, hem)]
    f.skirt = draped(rows, mat, 130, seed + 2, 0.032, 8, rag=rag); f.by(skirt_weights(f.rig, top, low), f.skirt)
    f.skin(["chest", "neck"], tube([(0.089 * w * math.sin(q), 0.02 - 0.080 * w * d * math.cos(q), 1.440 - z0 - 0.016 * math.cos(q)) for q in np.linspace(0, 6.283, 30)], [(0.022, 0.012)] * 30, paint(0x8a7c62), seg=10, n=1, side=(0, 0, 1)))  # the shirt under it, closed at the neck
    if edge: f.by(skirt_weights(f.rig, top, low), draped([(z, x + 0.004, y + 0.004, c, d) for z, x, y, c, d in [(hem + q, (0.166 + 0.124 * k(hem + q)) * w, (0.131 + 0.119 * k(hem + q)) * w, 0.02, (0.4 + 2.0 * k(hem + q)) * a) for q in (0.045, 0.02, -0.006)]], edge, 130, seed + 2, 0.032, 8, 0.016))


def grown(f, o, hair): f.layer[hair.name] = f.layer.get(o.name); return hair


def woolly(f, since, hex, length=0.045, count=26000, curl=0.45, lift=0.6, seed=0):
    """Grows fleece or fur on every piece of cloth tied after `since` = len(f.ties)."""
    for o, weigh, _ in [t for t in f.ties[since:] if t[0].type == "MESH"]: f.ties.append((grown(f, o, fur(o, hair_paint(hex), count if kit.fine else count // 3, length, flow=(0, 0.1, -1), lift=lift, curl=curl, thick=0.0018 if kit.fine else 0.0054, clump=0.8, group=22, seed=seed)), weigh, True))


def quilt(o, mat=None, step=0.052):
    """Presses the vertical seams of a padded coat into draped cloth."""
    P = np.array([v.co[:] for v in o.data.vertices]); q = np.arctan2(P[:, 0], -P[:, 1]) * 0.19; k = 1 - 0.045 * np.exp(-((((q / step) % 1) - 0.5) / 0.16) ** 2); P[:, 0] *= k; P[:, 1] = 0.02 + (P[:, 1] - 0.02) * k; o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); return o


def over(f, vest, gap=0.016):
    """A vest worn over the coat or gambeson: pushed out wherever the cloth under it would show through."""
    m = vest.modifiers.new("over", "SHRINKWRAP"); m.target = f.under; m.wrap_mode = "OUTSIDE"; m.offset = gap; vest.modifiers.move(len(vest.modifiers) - 1, 0); return vest


def lay(o, on, gap=0.020):
    """Moves the points of a strip outwards until it lies on the cloth `on`, seen from the middle of the body."""
    P, Q = (np.array([v.co[:] for v in x.data.vertices]) for x in (o, on)); seen = lambda X: (np.hypot(X[:, 0], X[:, 1] - 0.02), np.stack([np.arctan2(X[:, 0], 0.02 - X[:, 1]) * 0.25, X[:, 2]], 1)); (rp, up), (rq, uq) = seen(P), seen(Q); d, n = cKDTree(uq).query(up, k=9)
    need = np.where(d < 0.05, rq[n], 0).max(1) + gap; k = np.maximum(need / np.maximum(rp, 1e-3), 1); P[:, 0] *= k; P[:, 1] = 0.02 + (P[:, 1] - 0.02) * k; o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); o.data.update(); return o


def padded(f, mat, hem=0.62, seed=5, wide=1.04):
    """A gambeson: thick, sewn in columns, nearly without folds."""
    top, low = f.rig.skirt_span; wx, wy, z0 = build(f); w = wide * wx; d = wy / wx; s = (top - hem) / 0.35; trunk(f, wide)
    f.under = f.skin(TORSO, quilt(draped([(top - 0.03, 0.182 * w, 0.146 * w * d, 0.02, 0), (top + 0.015, 0.170 * w, 0.136 * w * d, 0.02, 0.1), (1.05 - z0, 0.186 * w, 0.150 * w * d, 0.02, 0.3), (1.16 - z0, 0.208 * w, 0.160 * w * d, 0.012, 0.3), (1.30 - z0, 0.218 * w, 0.154 * w * d, 0.012, 0.2), (1.385 - z0, 0.192 * w, 0.126 * w * d, 0.015, 0.1), (1.46 - z0, 0.098 * w, 0.092 * w * d, 0.015, 0)], mat, 300, seed, 0.03, 8)))
    f.skirt = quilt(draped([(top + 0.005, 0.172 * w, 0.138 * w * d, 0.02, 0), (top - 0.09 * s, 0.196 * w, 0.162 * w * d, 0.02, 0.2), (top - 0.23 * s, 0.225 * w, 0.190 * w * d, 0.02, 0.4), (hem, 0.246 * w, 0.212 * w * d, 0.02, 0.7)], mat, 300, seed + 1, 0.03, 6, 0.022)); f.by(skirt_weights(f.rig, top, low), f.skirt)


def rumple(o, line, size=0.007, seed=0, long=1.0):
    """Presses the folds of a sleeve or trouser leg into a tube along `line` (start, joint, end): rings bunched at the joint and the cuff, slack twisting between them. `long`: longer waves for legs thicker than a man's."""
    A_ = np.array([list(p) for p in line]); P = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); best = np.full(len(P), 9.0); C = np.zeros_like(P); S = np.zeros(len(P)); run = 0; stops = [0]
    for a, b in zip(A_, A_[1:]):
        L = np.linalg.norm(b - a); t = np.clip((P - a) @ (b - a) / L ** 2, 0, 1); c = a + t[:, None] * (b - a); d = np.linalg.norm(P - c, axis=1); m = d < best; best[m], C[m], S[m] = d[m], c[m], run + t[m] * L; run += L; stops.append(run)
    D = (P - C) / np.maximum(best, 1e-4)[:, None]; ax = A_[-1] - A_[0]; ax /= np.linalg.norm(ax); u = np.cross(ax, (0, 1, 0)); u /= np.linalg.norm(u); q = np.arctan2(D @ np.cross(ax, u), D @ u)
    near_ = lambda at, w: np.exp(-((S - at) / w / long) ** 2); ring = lambda wave, tilt, p: 1 - 2 * np.abs(np.sin(math.pi * S / wave / long + tilt * np.sin(q + p))) ** (0.7 * long)
    h = near_(stops[1], 0.09) * ring(0.040, 0.9, 1.2 + seed) + 0.9 * near_(run - 0.03, 0.07) * ring(0.028, 0.6, 0.4 + seed) + 0.7 * near_(0.10, 0.07) * np.sin(q * 3 + S * 40 / long + seed) + 0.55 * np.sin(q * 2 + S * 26 / long + seed) * np.sin(S * 17 / long + q + 2 * seed)
    if long > 1: h = np.maximum(h, -0.45)
    P += D * (h * size * np.clip(best / 0.05, 0, 1.2))[:, None]; o.data.vertices.foreach_set("co", P.ravel()); o.data.update(); return o


def sleeves(f, mat, r=1.0, to=0.96, skin=None, glove=None, grip=(1.25, 1.25), curl=(None, None), hands="LR", bare_=False):
    """Sleeves to the wrist (`bare_`: no folds, for arms in their own skin), and hands: bare in the colour `skin`, or in gloves. `grip` and `curl` go right hand first."""
    if not hasattr(f, "trunk"): trunk(f)
    f.yoke = Yoke(f.rig, f.trunk, r, bare_)
    for i, s in enumerate("RL"):
        a, b, c = (joint(f, n + s) for n in ("arm", "fore", "hand"))
        start = a + V(f.yoke.inner * f.yoke.k * ((1, 1, 1) if s == "L" else (-1, 1, 1)))
        if bare_: o = tube([start] + [a.lerp(b, k) for k in (0.0, 0.14, 0.42, 0.78)] + [b] + [b.lerp(c, k) for k in (0.22, 0.60, 1.0)], [x * r for x in (0.070, 0.080, 0.078, 0.071, 0.056, 0.053, 0.060, 0.049, 0.038)], mat, seg=40, n=5)  # shoulder, upper arm, elbow, forearm, wrist
        else: o = tube([start, a, a.lerp(b, 0.35), b, b.lerp(c, 0.5), b.lerp(c, to)], [0.070 * r, 0.077 * r, 0.068 * r, 0.058 * r, 0.053 * r, 0.043 * r], mat, seg=40, n=16)
        f.skin(["chest", f"arm{s}", f"fore{s}"], o if bare_ else rumple(o, (a, b, b.lerp(c, to)), 0.0085 * r, i * 1.7))
        if s in hands: f.on(f"hand{s}", hand(f.rig, s, glove, grip[i], curl[i], hex=None if glove else skin))
        if to < 0.9 and not bare_: f.skin([f"fore{s}", f"hand{s}"], tube([b.lerp(c, to - 0.05), b.lerp(c, 1.0)], [0.043, 0.034], paint(skin, kind="skin"), seg=20))


def shoulders(f, mat, size=1.0, lames=3, trim=None, sides="LR"):
    for s in sides:
        top, low = pauldron(f.rig, s, mat, size, lames, trim); f.on(f"delt{s}", top); f.on(f"arm{s}", low)


def head_at(f): return joint(f, "head") + V((0, -0.02, 0.130))


def hood(f, h, mat, loose=False, low=-21):
    """Mail or cloth round the face, over the shoulders; `low=-15.5` ends it inside the collar of a mantle worn over it; `loose` for a forester's hood with a tail, 2 for one that also stands forward over the brow."""
    o = h.add(coif(mat, (6.2, 7.8), -21, 15.0, on=h.f) if mat.get("mail") else cowl(mat, loose, low, h.f)); tuck(h, bool(mat.get("mail"))); f.skin(NECK, o, sharp=4)
    for x in flat([o]): f.layer[x.name] = "mantle"
    if kit.fine and h.f["her"]: under_hood(f, h, h.f["scalp"] or 0x4a2e18, len(h.parts))
    return o


def covered(o, cape, inside):
    """Takes away what of a strap or a coat lies `inside` or more above the hem of a cape: the cape turns with the head, they do not, and would come through."""
    import bmesh
    way = lambda P: np.arctan2(P[:, 0], 0.02 - P[:, 1]); P = np.array([v.co[:] for v in o.data.vertices]); a, b = way(P), way(cape); near = np.abs((a[:, None] - b[None] + np.pi) % (2 * np.pi) - np.pi) < 0.15
    under = P[:, 2] > np.where(near, cape[None, :, 2], 9).min(1) + inside; m = bmesh.new(); m.from_mesh(o.data); m.verts.ensure_lookup_table(); bmesh.ops.delete(m, geom=[m.verts[i] for i in np.flatnonzero(under)], context="VERTS"); m.to_mesh(o.data); m.free()


def behind(hair, h, rim):
    """Ends each strand where it goes in behind the rim of a hood: there it is not seen, and must not come through."""
    P = np.empty(len(hair.data.points) * 3, np.float32); hair.data.points.foreach_get("position", P); C = P.reshape(len(hair.data.curves), -1, 3); q = (C - np.array(h.at)) / h.size
    way = lambda p: np.arctan2(p[..., 0], p[..., 2] + 2); hid = (q[..., 1] > np.interp(way(q), *zip(*sorted(zip(way(rim), rim[:, 1]))), period=2 * np.pi) + 0.6) & ((q[..., 2] > -3) | (q[..., 1] > 0))
    last = np.where(hid.any(1), np.maximum(hid.argmax(1) - 1, 0), C.shape[1] - 1); at = np.minimum(np.arange(C.shape[1]), last[:, None]); hair.data.points.foreach_set("position", np.take_along_axis(C, at[:, :, None], 1).ravel())


def cloth_hood(f, h, mat, **cut):
    """A hood cut from cloth that falls by itself (hood.py). Call it after the clothes and the hair: it lies on what is there."""
    from hood import sewn
    side = len(h.parts) + 1  # her braid falls on the side it always fell
    if not cut.get("bare"): tuck(h, False, skin=not kit.fine)  # near by the face stays as it is
    if kit.fine and h.f["scalp"]: f.on("head", h.hair(h.f["scalp"], 2.0, count=16000, back=(0, 1, -0.25), sides=(1.0, -0.5), curl=0.03, clump=0.4, lift=0.015))  # a brim that stands off shows the hairline
    def weigh(P):  # round the skull it goes with the head alone, or the brow comes through when the head turns
        t = np.clip(((P[:, 2] - h.at[2]) / h.size + 10) / 8, 0, 1); w = {b: v * (1 - t) for b, v in R.near(f.rig, P, NECK + ["armL", "armR"], 4).items()}; w["head"] += t; return w
    made = sewn(f, h, mat, **cut)
    if kit.fine and not cut.get("bare"): [behind(x, h, np.array(made[0]["rim"]).reshape(-1, 3)) for x in h.parts if x.type == "CURVES" and len(x.data.curves) > 1000]  # not lashes and plaits
    lies = np.array([v.co[:] for v in made[0].data.vertices]); [covered(x, lies * h.size + np.array(h.at), 0.035 if x.get("strap") else 0.05 if f.layer.get(x.name) == "sleeve" else 0.012) for x, *_ in f.ties if x.type == "MESH" and (x.get("strap") or not kit.fine and f.layer.get(x.name) == "sleeve" or f.layer.get(x.name) == "trunk" and x.name not in f.layer.get("skin", ()))]; o, *more = h.add(made); f.by(weigh, o, more)
    for x in (o, *more): f.layer[x.name] = "mantle"
    if kit.fine and h.f["her"]: under_hood(f, h, h.f["scalp"] or 0x4a2e18, side); [x.__setitem__("lift", 0.046) for x, *_ in f.ties if x.name in f.manes]  # the cape turns with the head, more than the braid does
    return o


def tuck(h, mail, wide=False, skin=True):
    """What a hood covers lies flat under it: ears, cheeks and the beard at their sides. The beard of the chin hangs out over the hood. `wide`: a hood laid back, which shows the jaw as well. `skin`: the face too, not only the hair."""
    from clay import egg, melt
    w, l = h.f.get("wide", 1), h.f.get("long", 1); k = 0.95 if mail else 1.0; long_ears = h.f.get("ears", "round") != "round"
    def off(P): Q = (P - h.at) / h.size; Q[:, 2] = np.where(Q[:, 2] > -10 * l, np.where(Q[:, 2] < 0, Q[:, 2] / l, Q[:, 2]), Q[:, 2] + 10 * (l - 1)); Q[:, 0] /= w + (1 - w) * np.clip((-11 - Q[:, 2]) / 6, 0, 1); return Q
    def on(Q): return h.stretch(Q) * h.size + h.at
    def cover(Q): M = np.abs(Q) * (1, 0, 0) + Q * (0, 1, 1); d = melt(egg(M, (0, 0.5, 3.0), (8.6 * k, 10.8 * k, 9.4 * k)), egg(M, (0, -2.4, -5.2), (7.0, 6.9 * k, 6.8)), 2.5); return melt(d, egg(M, (6.7, 1.5, -0.6), (2.9 * k, 4.0, 5.4 * k)), 1.5), np.maximum(egg(M, (0, -8.5, -3.6 - 1.4 * wide), (6.2 + 0.2 * wide, 60, 7.5 + 1.8 * wide)), Q[:, 1] + 1.0)
    def press(Q, ok):
        for _ in range(3):
            d, hole = cover(Q); up = np.maximum(d - np.interp(hole + 0.35 * wide, [-2.2, -0.2, 0.6], [1.4, -0.3, -1.05]), 0) * ok * (hole > -2.2) * np.clip((Q[:, 2] + 11.5) / 3, 0, 1); step = np.stack([cover(Q + e)[0] - d for e in 0.05 * np.eye(3)], 1); step /= np.maximum(np.linalg.norm(step, axis=1, keepdims=True), 1e-6); Q = Q - step * up[:, None]
        return Q
    for o in [x for x in h.parts if skin and len(getattr(x.data, "vertices", ())) == len(h.V) or x.type == "CURVES"]:
        pts, name = (o.data.vertices, "co") if o.type == "MESH" else (o.data.points, "position"); P = np.empty(len(pts) * 3, np.float32); pts.foreach_get(name, P); Q = off(P.reshape(-1, 3).astype(float))
        if o.type == "MESH": ok = ~(long_ears & (np.abs(Q[:, 0]) > 5.5) & (Q[:, 1] > -3)) * np.maximum(not kit.fine or (np.abs(Q[:, 0]) > (6.2 if mail else 5.2)) & (Q[:, 1] > -1.8), (not mail) * (Q[:, 2] < -9.0) * np.clip(np.abs(Q[:, 0]) - 1.5, 0, 1))  # near by only the ears, and under cloth the corners of the jaw: the hood is made to fit the face. Towards the chin it fades out: a hard end left a sliver of skin in the cloth
        else: n = len(o.data.curves); C = Q.reshape(n, -1, 3); root = C[:, 0]; short = kit.fine & (np.linalg.norm(C[:, -1] - root, axis=1) < 0.6); ok = np.repeat((cover(root)[1] > -0.7) & ((root[:, 2] > -8.5) | short), len(Q) // n)  # stubble lies under the hood at the jaw too; a beard hangs out over it
        pts.foreach_set(name, on(press(Q, ok)).astype(np.float32).ravel())


def cowl(mat, loose=False, low=-21, on=None, thin=False):
    """A hood sewn from two halves of wool: a seam over the crown, rolled hems, slack that bunches at the throat. `thin`: light cloth, with a narrow hem and creases instead of rolls."""
    from clay import egg, limb, melt, carve, sculpt
    roll = lambda phase: 1.5 * np.abs(np.sin(phase)) - 0.95  # round folds with sharp creases between them
    if thin: roll = lambda phase: 2.0 * np.clip(1 - np.sqrt(np.sin(phase) ** 2 + 0.05), 0, 1) ** 1.2 - 0.55  # narrow ridges with slack between them
    def shape(P):
        M = clay.mirror(P); x, y, z = P.T; q = np.arctan2(x, -y); mid = np.abs(x); near_ = lambda v, w: np.exp(-(v / w) ** 2)
        d = melt(egg(M, (0, 0.5, 3.0), (8.6, 10.8, 9.4)), egg(M, (0, -2.4, -5.2), (7.0, 6.9, 6.8)), 2.5); d = melt(d, egg(M, (6.7, 1.5, -0.6), (2.9, 4.0, 5.4)), 1.5)
        d = melt(d, limb(M, [(0, 1.5, -6), (0, 2.0, -15)], (7.0, 9.2)), 3.0); d = melt(d, egg(M, (0, 2.4, -20.5), (15.0, 9.6, 6.8)), 5.0)
        if loose: d = melt(d, limb(M, [(0, 5, 7.6), (0, 10.5, 7.4), (0, 13.6, 3.2), (0, 14.4, -3.5)], (4.6, 3.1, 2.0, 0.8)), 3.5)
        if loose == 2: d = melt(d, limb(M, [(0, -1.0, 3.6), (0, -8.6, 3.2)], (10.4, 9.0), flat=((1, 0, 0), 0.86)), 2.5); d = melt(d, limb(M, [(0, -3, 11.5), (0, -11.5, 11.0)], (3.0, 1.2)), 3.5)
        elif loose: d = melt(d, limb(M, [(0, -1.0, 4.0), (0, -4.6, 3.8)], (9.7, 8.8), flat=((1, 0, 0), 0.90)), 2.5); d = melt(d, limb(M, [(0, -3, 11.0), (0, -9.2, 10.2)], (2.6, 1.0)), 3.5)  # stands off the brow and comes to a soft point
        slack = 1.35 if loose else 1.0
        d = d - 0.62 * slack * roll(z * 0.72 + 0.9 * np.cos(q) + 0.55 * np.sin(2 * q + 0.7) + 0.35 * np.sin(3 * q + 2)) * near_(z + 10.8, 4.2)
        d = d - 0.50 * slack * roll(q * 4.5 + z * 0.10 + 0.5 * np.sin(q * 2 + 1)) * np.clip((-z - 13.5) / 4, 0, 1)
        d = d - 0.34 * slack * roll(y * 0.42 + z * 0.30 + 0.9 * np.sin(z * 0.22 + 0.8 * np.sign(x)) + 0.3 * mid) * np.clip((y + 4) / 5, 0, 1) * np.clip((11 - z) / 6, 0, 1) * np.clip((z + 9) / 5, 0, 1)
        d = d - 0.16 * np.sin(x * 0.9 + 2 * np.sin(z * 0.5)) * np.sin(y * 0.8 + z * 0.6)
        back = np.clip((y + 9) / 2, 0, 1) + (z < -14); d = d + (0.20 * near_(mid - 1.0, 0.42) - 0.24 * near_(mid, 0.45) + 0.10 * near_(mid, 1.8) * np.sin((y - z) * 2.1)) * np.minimum(back, 1)
        d = over_face(d, P, on, 1.6); hole = np.maximum(egg(M, (0, -8.5, -3.6), (6.2, 60, 7.5)) if not loose else egg(M, (0, -8.5, -2.6), (6.7, 60, 8.4)), y + 1.0); cut = low + 1.2 * np.cos(2 * q) + 0.5 * np.sin(5 * q + 1) - z
        if thin: d = d - 0.20 * roll(hole * 0.95 + 0.8 * np.sin(z * 0.33 + 1.2 * np.sign(x)) + 0.25 * z) * np.clip(mid / 2, 0, 1) * np.clip((hole - 1.0) / 2, 0, 1) * np.clip((9 - hole) / 4, 0, 1) * np.clip((z + 9) / 4, 0, 1)  # pulled along by the brim
        d = d + 0.16 * near_(hole - 1.7, 0.4) + 0.16 * near_(cut + 1.9, 0.4) - 0.12 * np.clip(cut + 2.2, 0, 1)
        rim = np.hypot(d + 0.20, hole - 0.35) - (0.25 if thin else 0.58); d = np.maximum(d, -(d + (0.44 if thin else 0.7))); d = carve(d, hole, 0.3)
        return np.maximum(melt(d, rim, 0.3), cut)
    V_, F_, _ = sculpt(shape, (-18, -14, -26), (18, 18, 16.5 if loose else 15), 0.17 if thin else 0.24 if kit.fine else 0.46, ("cowl", 9 if loose else 7, low, loose, *(("thin", 7) if thin else ()), *([measures(on)] if kit.fine and on else [])))  # the number: raise it when the shape changes
    return solid(V_, F_, mat)


def scarf(f, mat, r=(0.106, 0.098), z=1.462, seed=0, thick=1.0, tail=0.24, side=1):
    """A strip of cloth wound round the neck: it twists, creases and sags in front, and one end hangs on the breast."""
    if kit.silken(): mat = kit.silk_like(mat)
    rnd = random.Random(seed); p = [rnd.uniform(0, 6.28) for _ in range(4)]; n, k = 110, 40; rows = []
    for i in range(n):
        q = 2 * math.pi * i / n; front = 0.5 + 0.5 * math.cos(q); c = V((r[0] * (1 + 0.05 * math.sin(3 * q + p[0])) * math.sin(q), 0.006 - r[1] * (1 + 0.10 * front) * math.cos(q), z + 0.012 - 0.050 * front ** 1.5 + 0.005 * math.sin(4 * q + p[1]))); out = V((math.sin(q), -math.cos(q), 0)); w = thick * (1 + 0.16 * math.sin(2 * q + p[2]) + 0.10 * math.sin(5 * q + p[3])); row = []
        for j in range(k):
            a = 2 * math.pi * j / k; twist = a * 2.5 + 2.0 * q + 0.9 * math.sin(2 * q + p[1]) + 0.35 * math.sin(7 * q + 2 * a); fold = 0.74 + 0.36 * abs(math.sin(twist)) ** 0.7; row.append(c + out * (0.026 * math.cos(a) * fold * w) + V((0, 0, 0.034 * math.sin(a) * fold * w)))
        rows.append(row)
    o = mesh([v for row in rows for v in row], [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)], mat); f.skin(["chest", "neck"], *fit(f, o))
    if tail: a = V((side * 0.040, 0.006 - r[1] * 1.10 - 0.020, z - 0.045)); f.skin(["chest"], *fit(f, sash([a, a + V((side * 0.014, -0.022, -0.35 * tail)), a + V((side * 0.020, -0.030, -0.70 * tail)), a + V((side * 0.032, -0.026, -tail))], 0.036, mat, seed + 1, 2, side=(1, 0, 0))))
    return o


def blossoms(P, N, mat, seed=0, size=0.030, heart=0xf0d060):
    """Open flowers of five petals at the points `P`, each looking along its row of `N`."""
    rnd = np.random.default_rng(seed); X, F, H, G = [], [], [], []
    for p, d in zip(np.asarray(P, float), np.asarray(N, float)):
        d = d / np.linalg.norm(d) + rnd.normal(0, 0.28, 3); d /= np.linalg.norm(d); u = np.cross(d, (0.31, 0.2, 0.93)); u /= np.linalg.norm(u); v = np.cross(d, u); s = size * rnd.uniform(0.75, 1.2); a0 = rnd.uniform(0, 6.28); at = lambda a, r, h: p + (u * math.cos(a) + v * math.sin(a)) * r * s + d * h * s; i = len(X); X.append(p.copy())
        for k in range(5): a = a0 + k * 1.2566; j = len(X); X += [at(a - 0.50, 0.62, 0.22), at(a - 0.34, 1.02, 0.30), at(a, 1.14, 0.20), at(a + 0.34, 1.02, 0.30), at(a + 0.50, 0.62, 0.22), at(a, 0.62, 0.10)]; F += [(i, j, j + 5), (i, j + 5, j + 4), (j, j + 1, j + 5), (j + 1, j + 2, j + 5), (j + 2, j + 3, j + 5), (j + 3, j + 4, j + 5)]
        g = len(H); H += [p + d * 0.34 * s] + [at(a0 + k * 1.2566, 0.24, 0.14) for k in range(5)]; G += [(g, g + 1 + k, g + 1 + (k + 1) % 5) for k in range(5)]
    return [mesh(X, F, mat, smooth=False), mesh(H, G, paint(heart), smooth=False)]


def tresses(f, h, hex, length=0.30, seed=0, wide=1.0, **style):
    """Long hair combed back behind the ears; its length hangs down the back and swings."""
    if kit.fine and not h.f["tuck"]: n = len(h.parts); h.hair(hex, 3.6, count=24000, back=(0, 1, -0.30), sides=(1.0, -0.50), curl=0.06, clump=0.4, lift=0.03, seed=seed); f.on("head", h.parts[n:]); return mane(f, h, hex, length, seed, wide, 1.0 * (length >= 0.40 and bool(kit.cast) and kit.cast[0] == "wildwood"), **style)
    f.on("head", h.hair(hex, 4.2, count=30000, back=(0, 1, -0.30), sides=(1.0, -0.50), curl=0.10, clump=0.6, lift=0.07, seed=seed)); k = h.size; c = V(h.at); top = c + V((0, 8.8 * k, 2 * k)); f.rig.hang("tress", "head", tuple(top), tuple(top + V((0, 0.07, -length))), 120, 14, 3.0, limit=22)  # the weight wins: when the head bows the hair falls, it does not stand up
   
    spots = [(c + V((x * k * wide, (8.6 - 0.055 * x * x) * k, z * k)), (x * 0.03, 0.34, -1)) for z in (4.5, 1.0, -2.5) for x in np.linspace(-6.4, 6.4, 7)]; thin = 0.0011 if kit.fine else 0.0040
    f.by(lambda P: (lambda s: {"head": 1 - s, "tress": s})(np.clip((top.z + 0.01 - P[:, 2]) / (0.6 * length), 0, 1)), locks(spots, hair_paint(hex), length, 0.012, 0.25, seed, 0.07, 300 if kit.fine else 60, thin, 0.50, stray=0.07, wave=0.016))


def straw_hat(): 
    straw = paint(0xc9a659, kind="leather", grain=0.7)
    if kit.fine: return headgear.straw(straw, leather(0x5a3a22))
    o = lathe([(0.1, 13.4), (3.6, 13.2), (6.6, 11.6), (7.9, 8.6), (8.6, 6.4), (11.5, 6.2), (14.8, 5.6), (15.0, 5.3), (11.4, 5.7), (8.7, 5.9)], straw, 56, (0, 1.0, 0), raw=False); o["room"] = (7.4, 7.4, 1.0, 5.9, 99, 11.5)
    return [o, tube([(8.5 * math.cos(q), 1.0 + 8.6 * math.sin(q), 7.2) for q in np.linspace(0, 6.283, 40)], [(0.9, 0.35)] * 40, leather(0x5a3a22), seg=8, n=1, side=(0, 0, 1))]


def cap(mat, band=None):
    """A soft wool cap, its edge rolled up, the crown sagging back."""
    if kit.fine: return headgear.wool_cap(mat, band)
    o = lathe([(0.1, 12.9), (4.4, 12.7), (8.0, 11.3), (10.0, 8.9), (10.0, 6.8), (9.4, 5.3), (9.3, 3.6)], mat, 160, (0, 0.9, 0), wobble=lambda q, k: (1 + 0.030 * math.sin(5 * q + 9 * k) * (0.3 + k) + 0.012 * math.sin(26 * q + 0.8 * math.sin(3 * q)) * math.sin(math.pi * k) ** 0.5) * (1.10 if math.sin(q) < 0 else 1.06))
    for v in o.data.vertices: s = max(0, v.co.z - 7) / 6.5; v.co.y += 2.4 * s * s; v.co.x += 2.4 * s * s; v.co.z -= 0.5 * s * s * (v.co.y > 1)
    band_ = tube([(9.1 * math.cos(q), 0.9 + (10.2 if math.sin(q) < 0 else 9.8) * math.sin(q), 5.0 + 0.5 * math.sin(q) + 0.12 * math.sin(7 * q)) for q in np.linspace(0, 6.283, 60)], [(0.55 + 0.08 * math.sin(3 * i), 1.75) for i in range(60)], band or mat, seg=12, n=1, side=(0, 0, 1))
    for x in (o, band_): x.data.transform(Matrix.Translation((0, 0, -1.1)))
    o["room"] = (8.1, 9.1, 0.8, 3.6, 99, 9.9)
    return [o, band_]


def leafage(P, mat, seed=0, count=900, size=0.040):
    """Leaves sewn in rows on a sheet of points, tips down."""
    rnd = np.random.default_rng(seed); count = count * 2 if kit.fine else count; at = P[rnd.integers(len(P), size=count)] + rnd.normal(0, 0.012, (count, 3)) + (0, 0.014, 0); verts, faces = [], []
    for p in at:
        s = size * rnd.uniform(0.7, 1.25); d = np.array((rnd.normal(0, 0.35), 0.18 + abs(rnd.normal(0, 0.18)), -1)); d /= np.linalg.norm(d); w = np.cross(d, (0, 1, 0)); w /= np.linalg.norm(w); i = len(verts); verts += [p - d * s * 0.6, p + w * s * 0.42 + (0, 0.006, 0), p + d * s, p - w * s * 0.42 + (0, 0.006, 0), p + d * s * 0.1 + (0, 0.012, 0)]; faces += [(i, i + 1, i + 4), (i + 1, i + 2, i + 4), (i + 2, i + 3, i + 4), (i + 3, i, i + 4)]
    return mesh(verts, faces, mat, smooth=False)


def cape(f, mat, low=0.42, wide=0.27, seed=2, collar=None, leaves=None):
    """Hangs from the shoulders behind the back and trails. `leaves`: a leaf_paint, to cover it."""
    names = []; n, k = 20, 33; rnd = random.Random(seed); p = [rnd.uniform(0, 6) for _ in range(3)]; wx, wy, z0 = build(f); top = 1.42 - z0; wide = wide * wx
    for i, x in enumerate((-0.18, -0.06, 0.06, 0.18)): name = f"cape{i}"; f.rig.hang(name, "chest", (x * wx, 0.13 * wy, top), (x * 1.7 * wx, 0.13 * wy + 0.17, low), 26, 4.5, 0.4); names.append((name, x * wx))
    rows = [[V((u * (0.19 * wx + (wide - 0.19 * wx) * (r / n) ** 0.7), 0.135 - 0.10 * u * u * (1 - r / n) + 0.13 * (r / n) + (0.012 + 0.028 * r / n) * math.cos(u * 10 + p[0] + 0.8 * math.sin(r * 0.25)) + 0.012 * math.sin(u * 23 + p[1]), top + 0.02 * (1 - u * u) - (top - low) * r / n)) + V((0, 0.13 * (wy - 1), 0)) for u in np.linspace(-1, 1, k)] for r in range(n + 1)]
    o = mesh([v for r in rows for v in r], [(i * k + j, i * k + j + 1, i * k + j + k + 1, i * k + j + k) for i in range(n) for j in range(k - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012; P = np.array([v for r in rows for v in r]); store(o.data, "weave", P[:, [0, 2, 1]])
    def weigh(Q):
        t = np.clip((top - 0.03 - Q[:, 2]) / 0.22, 0, 1); near_ = np.stack([np.exp(-((Q[:, 0] / (1 + 0.7 * (top - Q[:, 2])) - x) / 0.07) ** 2) for _, x in names], 1) + 1e-6; near_ /= near_.sum(1, keepdims=True); return {"chest": 1 - t, **{nm: t * near_[:, i] for i, (nm, _) in enumerate(names)}}
    f.by(weigh, o, *([leafage(P, leaves, seed)] if leaves else [])); f.skin(["chest"], *[over(f, o, 0.011) if hasattr(f, "under") else o for o in fit(f, tube([((0.142 + 0.016 * abs(math.sin(q))) * math.sin(q), 0.02 - (0.128 if math.cos(q) > 0 else 0.110) * math.cos(q), 1.425 - 0.055 * max(0, math.cos(q)) - 0.026 * abs(math.sin(q))) for q in np.linspace(0, 6.283, 40)], [(0.034 + 0.005 * math.sin(3.1 * i), 0.010 + 0.002 * math.sin(7 * i)) for i in range(40)], collar or mat, seg=12, n=1, side=(0, 0, 1)))])


def quiver(f, mat=None, feather=0xe8e0cc, count=7):
    """On the back, its mouth behind the right shoulder."""
    a, b = V((0.10, 0.20, 0.98)), V((-0.17, 0.19, 1.47)); d = (b - a).normalized(); rnd = random.Random(3); mat = mat or leather(0x5a3a22)
    f.on("chest", tube([a, a.lerp(b, 0.5), b], [0.050, 0.058, 0.064], mat, seg=20), tube([b - d * 0.02, b + d * 0.012], [0.068, 0.068], leather(0x3a2616), seg=20))
    strap = tube([(-0.16, 0.13, 1.40), (-0.12, -0.14, 1.36), (0.04, -0.158, 1.18), (0.145, -0.095, 1.07), (0.182, 0.02, 1.03), (0.12, 0.15, 1.0)], [(0.004, 0.020)] * 6, leather(0x3a2616), seg=8, side=(0.6, 0, 0.8)); strap["strap"] = 1; f.skin(["chest"], over(f, strap, 0.007) if hasattr(f, "under") else strap)
    for i in range(count): c = b + V((rnd.uniform(-0.035, 0.035), rnd.uniform(-0.03, 0.03), 0)); f.on("chest", *arrow(c - d * 0.3, d, 0.46, feather, False))


def arrow(nock, along, length=0.74, feather=0xe8e0cc, point=True):
    """From its nock forwards. Fletching sits behind the point `nock`-side; quivered arrows show that end."""
    a, d = V(nock), V(along).normalized(); u = d.cross(V((0.3, 0.2, 1))).normalized(); w = d.cross(u); end = a + d * length; tail = a if point else end; back = d if point else -d; pale = paint(feather)
    out = [tube([a, end], [0.0052 if kit.fine else 0.0085] * 2, paint(0x9a7a4e, kind="leather"), seg=8, n=1)]
    for q in (0.5, 2.6, 4.7): n = u * math.cos(q) + w * math.sin(q); out.append(mesh([tail + back * 0.02, tail + back * 0.035 + n * 0.024, tail + back * 0.13 + n * 0.018, tail + back * 0.16], [(0, 1, 2, 3)], pale, smooth=False))
    if point: out.append(tube([end - d * 0.005, end + d * 0.022, end + d * 0.065], [(0.006, 0.004), (0.014, 0.004), (0.001, 0.001)], steel(), seg=8, n=1, round_ends=False))
    return out


def bow(f, half=0.62, wood=None, feather=0xe8e0cc, curve=0.16, recurve=0.0, thick=1.0, size=1.0, grip=1.25, light=None, dart=0.74):
    """In the left hand, with a string and an arrow the right hand pulls (moves.shoot). `light`: a glowing paint; then there is no string, only a line of light."""
    g = f.rig; wood = wood or paint(0x8a5a2e, kind="leather", grain=0.5); z = np.linspace(-1, 1, 21); x = -curve * np.abs(z) ** 1.7 + recurve * np.clip(np.abs(z) - 0.78, 0, 1) ** 1.2 * 2.2; tip = float(x[0])
    stout, on = (1.12 if kit.fine else 1.40) * thick, 0.050; stave = tube([(float(a), 0, float(b) * half) for a, b in zip(x, z)], [((0.0175 - 0.0090 * abs(float(b))) * stout, (0.0145 - 0.0065 * abs(float(b))) * stout) for b in z], wood, seg=12, n=2); grip_ = tube([(0, 0, -0.055), (0, 0, 0.055)], [0.0165 * stout + 0.003] * 2, leather(0x3d2616), seg=14); nocks = [ball((tip, 0, s * half), 0.012, paint(0xddd0b0, kind="bone")) for s in (-1, 1)]
    cord = tube([(tip, 0, -half), (tip, 0, on), (tip, 0, half)], [0.0062 if not kit.fine else 0.0024] * 3, paint(0xd8cfb8), seg=6, n=1); shaft = [tube([(tip, 0, on), (tip + 0.55, 0, on), (tip + 0.80, 0, on)], [0.006, 0.013, 0.001], light, seg=10)] if light else arrow((tip, 0, on), (1, 0, 0), dart, feather)
    m = axes(g, "L") @ Matrix.Scale(HAND * size, 4); at = m @ V(heads.haft_at(grip)); held(g, "L", [stave, grip_, *nocks, cord, *shaft], grip, size); fore, up = V(g.haft["L"][1]).normalized(), V(g.haft["L"][0]).normalized()
    spot = lambda x_, z_: np.array(at + fore * x_ + up * z_); mid = spot(tip, on); g.bow = dict(reach=float((at - V(g.bones["handL"][1])) @ fore)); g.bones["string"] = g.bones["arrow"] = ("handL", mid, mid + (0, 0, 0.1)); g.bones["limbU"], g.bones["limbD"] = (("handL", spot(0, 0.12 * half * s), spot(tip, half * s)) for s in (1, -1))
    high = lambda P: ((P - np.array(at)) @ np.array(up)) / half; bend = lambda P: (lambda h: {"handL": 1 - np.clip((abs(h) - 0.08) / 0.62, 0, 1), "limbU": np.clip((h - 0.08) / 0.62, 0, 1), "limbD": np.clip((-h - 0.08) / 0.62, 0, 1)})(high(P))
    f.on("handL", grip_); f.by(bend, stave, *nocks); f.on("arrow", *shaft)
    if light: kit.bpy.data.objects.remove(cord)
    else: f.by(lambda P: (lambda h: {"limbU": (h > 0.6) * 1.0, "string": (abs(h) <= 0.6) * 1.0, "limbD": (h < -0.6) * 1.0})(high(P)), cord)


def spear(length=2.0, head=None, wood=None, blade=0.24, wide=0.036, low=0.42):
    """Along +Z, held `low` of its length from the butt."""
    a, b = -length * low, length * (1 - low); metal = head or steel(); wood = wood or paint(0x9a7446, kind="leather", grain=0.6)
    leaf = loft([[V((x * wide * s, y * 0.010 * (0.35 + 0.65 * s), b + z)) for x, y in ((1, 0), (0.25, 1), (-0.25, 1), (-1, 0), (-0.25, -1), (0.25, -1))] for z, s in ((0.03, 0.30), (0.075, 1.0), (blade * 0.6, 0.72), (blade, 0.02))], metal, smooth=False)
    return [tube([(0, 0, a), (0, 0, b)], [0.0165, 0.0145], wood, seg=12), leaf, tube([(0, 0, b - 0.10), (0, 0, b + 0.05)], [0.0185, 0.0125], metal, seg=12), tube([(0, 0, a - 0.05), (0, 0, a + 0.05)], [0.004, 0.0185], iron(), seg=10)]


def round_shield(r=0.29, tall=1.0, face=None, boss=None, rim=None, bend=0.10, sign=None):
    """Planks under paint, an iron boss. `tall` over 1 makes it oval. Middle at 0, facing -Y."""
    face = face or paint(TEAM, kind="bone"); boss = boss or steel(); rim = rim or leather(0x5a3a22); at = lambda q, k: V((r * k * math.cos(q), bend * k * k - bend, r * tall * k * math.sin(q))); n = 48; qs = [2 * math.pi * i / n for i in range(n)]
    front = mesh([at(q, k) for k in (0.02, 0.3, 0.6, 0.85, 1.0) for q in qs], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)], face); front.modifiers.new("t", "SOLIDIFY").thickness = 0.020
    out = [front, tube([at(q, 1.0) for q in qs + qs[:1]], [(0.012, 0.015)] * (n + 1), rim, seg=10, n=1), *aim(dome(0.072, 0.050, boss, 0.007), V((0, -bend - 0.008, 0)), (0, -1, 0)), place(plate([(0.96 * r * math.cos(q), 0.96 * r * tall * math.sin(q)) for q in qs], 0.008, paint(0x7a5a38, kind="leather", grain=0.6), 0), (0, 0.010, 0))]
    for i in range(10): q = 0.628 * i; out.append(ball(at(q, 0.90) + V((0, -0.012, 0)), 0.010, boss))
    if sign:  # painted quarters, or a pale cross
        for a, b in (((-1, 0), (1, 0)), ((0, -1), (0, 1))): pts = [V((r * 0.94 * (a[0] + (b[0] - a[0]) * t), 0, r * tall * 0.94 * (a[1] + (b[1] - a[1]) * t))) for t in np.linspace(0, 1, 13)]; out.append(tube([V((c.x, bend * ((c.x / r) ** 2 + (c.z / r / tall) ** 2) - bend - 0.013, c.z)) for c in pts], [(0.030, 0.004)] * 13, paint(sign, kind="bone"), seg=8, n=1, side=(0, 0, 1) if a[1] == 0 else (1, 0, 0)))
    return out


def spark(f, hex=0x7fd8ff, size=1.0, s="R", grip=1.25):
    """The light of moves.cast, in one hand: a small hot core, wisps that chase each other round it, and motes that drift off."""
    g = f.rig; at = axes(g, s) @ Matrix.Scale(HAND, 4) @ V(heads.haft_at(grip)) + V(g.haft[s][1]) * 0.09; hot, m = paint(hex, glow=2.6), paint(hex, glow=1.1); r = 0.060 * size; g.bones["arrow"] = ("handR", g.bones[f"hand{s}"][1], g.bones[f"hand{s}"][2]); rnd = np.random.default_rng(7)
    def wisp(i):
        u = rnd.normal(size=3); u /= np.linalg.norm(u); v = np.cross(u, rnd.normal(size=3)); v /= np.linalg.norm(v); q0, far = rnd.uniform(0, 6.28), rnd.uniform(1.1, 1.9)
        return tube([at + V((u * math.cos(q0 + q) + v * math.sin(q0 + q)) * r * (far + 0.28 * q)) for q in np.linspace(0, 1.9, 10)], [0.0005 + 0.0085 * size * (1 - j / 9) ** 1.4 for j in range(10)], m, seg=8, n=2)
    motes = [at + V(d / np.linalg.norm(d) * r * k) for d, k in zip(rnd.normal(size=(16, 3)) + (0, 0, 0.5), rnd.uniform(1.3, 3.1, 16))]
    f.on("arrow", ball(at, r * 0.62, hot), [wisp(i) for i in range(7)], [ball(p, r * rnd.uniform(0.05, 0.15), hot) for p in motes])


def loose_spear(f, things, grip=1.1, size=1.0):
    """Something to hurl: in the right hand until it flies."""
    g = f.rig; g.bones["arrow"] = ("handR", g.bones["handR"][1], g.bones["handR"][2]); f.on("arrow", held(g, "R", things, grip, size))


def staff(length=1.75, wood=None, top=None):
    """A walking staff, held in the middle, with whatever `top(z)` puts on its end."""
    a, b = -length * 0.52, length * 0.48; return [tube([(0, 0, a), (0.008, 0, a * 0.4), (-0.006, 0, b * 0.5), (0, 0, b)], [0.016, 0.018, 0.017, 0.019], wood or paint(0x7a6040, kind="leather", grain=0.9), seg=12, n=6), tube([(0, 0, a - 0.02), (0, 0, a + 0.05)], [0.021, 0.019], iron(), seg=12)] + (top(b) if top else [])
