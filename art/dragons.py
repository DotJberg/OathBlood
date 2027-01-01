"""The dragons: each its own kind of animal, all built with the bones, muscles and skin of `sinew`."""
from dinosaurs import *
from dinosaurs import growing, studs, extra_bone, resting
from rig import Winged, Body
from flyers import feather, plumage, feathered_wings
from lizards import sun
from scipy.spatial import cKDTree
import moves


class Grounded(Winged):
    """Wings on an animal that walks on its four legs."""
    flies = False


class Pack(Body):
    """A beast and people beside it, each a whole fighter of his own: `lead(man, place)`. In its poses his bones are called "0:chest" and so on. `chains`: from a place on the collar through both fists of a man, (place, which man, his nearer hand, his farther one); the links are on the bones "chain0:0" to "chain0:3"."""
    def __init__(self, rig): super().__init__(rig); self.men, self.chains = rig.__dict__.setdefault("mates", []), []

    def lead(self, man, place): man.place = place; self.men.append(man); return man

    def freeze(self):
        super().freeze(); n = len(self.X)
        for m in self.men: m.size = self.size; m.freeze(); self.parts += [(o, a + n, b + n) for o, a, b in m.parts]; n += len(m.X)
        self.guests = [(o,) for m in self.men for o, *_ in m.parts]  # so that check.py doesn't take them for loose
        return self

    def points(self, pose, facing=0.0, at=(0, 0, 0), floor=True, every=1):
        held_, B = {}, self.rig.bones
        for i, (c, m, *hands) in enumerate(self.chains):  # the links turn with the line of the chain. It gives a little and no more: then it slips through the hands
            if f"{m}:{hands[0]}" not in pose: continue
            rest = [B[f"chain{i}:{k}"][1] for k in (0, 1, 3)]; (M, p), at_ = pose["crest0"], [(lambda R_, q: q + R_ @ self.men[m].rig.haft[h[-1]][1] * 0.12)(*pose[f"{m}:{h}"]) for h in hands]; q = p + M @ (np.array(c) - B["crest0"][1]); d, long = at_[0] - q, 1.48 * np.linalg.norm(rest[1] - rest[0])
            if np.linalg.norm(d) > long: d = R.unit(d); at_ = [np.maximum(q + d * x, (-99, -99, 0.05)) for x in (long, long + np.linalg.norm(rest[2] - rest[1]))]
            ends = [q, *at_]; one, two = [R.swing(R.unit(rest[k + 1] - rest[k]), R.unit(ends[k + 1] - ends[k])) for k in (0, 1)]; held_.update({f"chain{i}:{k}": x for k, x in enumerate(((one, q), (one, at_[0]), (two, at_[0]), (two, at_[1])))})
        return np.vstack([super().points({**pose, **held_}, facing, at, floor, every)] + [m.points({n: pose[f"{i}:{n}"] for n in m.names}, facing, at, floor, every) for i, m in enumerate(self.men)])


def with_men(move, *men):
    """The move of the beast together with theirs: (move, place) for each."""
    f = lambda t: move(t); f.mates = men; return f


# ---------------------------------------------------------------- wings with fingers

def cut(quads, open_, columns, base=0):
    """Triangles of a sheet without what is open: `open_`, a number for each point from `base` on, is above 0 in a hole. The points on the rims are added to all the `columns`."""
    edge, F = {}, []
    def rim(p, q):
        p, q = min(p, q), max(p, q)
        if (p, q) not in edge: e = open_[p] / (open_[p] - open_[q]); edge[p, q] = len(columns[0]); [L.append(L[base + p] * (1 - e) + L[base + q] * e) for L in columns]
        return edge[p, q]
    for at4 in quads:
        face_ = []
        for p, q in zip(at4, at4[1:] + at4[:1]): face_ += ([base + p] if open_[p] <= 0 else []) + ([rim(p, q)] if (open_[p] > 0) != (open_[q] > 0) else [])
        F += [(face_[0], face_[c], face_[c + 1]) for c in range(1, len(face_) - 1)]
    return F


def fingered_wing(f, a, W, hues, web, torn=0.0, seed=0, dye=None, bone_hue=None, flesh_=True, horn=0x2a231c):
    """An arm, a clawed thumb and four fingers with skin between them, back to the flank. `W`: shoulder, bend, wrist, tips (from the first finger to the last), root (where the skin meets the body). `torn` (0 to 1): how much is gone. `dye(side, panel, u, t)`: 1 where it is painted. Returns nothing; bones are wa, wb, wc."""
    k = a.k; mat = hide(0.022 * k, 0.80); n, m = (26, 34) if kit.fine else (14, 20) if torn < 0.8 else (22, 34); dark, thin, vein = linear(hues[0]), linear(web), linear(hues[3]); horn_ = paint(horn, kind="bone", rough=0.55); P3 = lambda n_: at_(*W[n_])
    s0, e0, w0, root = P3("shoulder"), P3("bend"), P3("wrist"), P3("root"); tips = [at_(*p) for p in W["tips"]]; bow = lambda p, q, t, h=7.0: p + (q - p) * t[:, None] + np.outer(np.sin(math.pi * t), (0, 0, h)) + np.outer(np.sin(math.pi * t), (0, -0.05 * np.linalg.norm(q - p), 0))
    for sd, x in (("L", 1), ("R", -1)):
        X = at_(x, 1, 1); T = np.linspace(0, 1, 9); parts = []; g = W.get("girth", 1.0)
        f.skin(["trunk", f"wa{sd}", f"wb{sd}"], sleeve(a, [p * X for p in (s0 + (s0 - e0) * 0.35, s0, s0 * 0.55 + e0 * 0.45 + (0, 1, 1), e0, e0 * 0.65 + w0 * 0.35 + (0, 1, 1), w0)], [g * r for r in (6, 8.4, 7.4, 5.0, 5.4, 3.4)] if flesh_ else [g * r for r in (3, 4.2, 2.4, 3.6, 2.4, 3.2)], bone_hue or hues[0], mat), sharp=9)
        f.on(f"wc{sd}", [sleeve(a, bow(w0, q, T) * X, [g * r for r in np.linspace(2.9, 0.5, 9) * (1 + 0.28 * np.exp(-((T - 0.36) / 0.05) ** 2))], bone_hue or hues[0], mat, 12, 3) for q in tips], [tube([V((w0 + p) * X * 0.01 * k) for p in ((0, -1, 1), (1, -7, 6), (2, -12, 5), (2.4, -15, 0))], [r * g * 0.01 * k for r in (2.4, 1.9, 1.2, 0.1)], horn_, seg=12)], [tube([V((q + p) * X * 0.01 * k) for p in ((-1, 0, 0), (3, 1.0, -1), (6, 3.0, -4))], [r * g * 0.01 * k for r in (0.9, 0.7, 0.05)], horn_, seg=8) for q in tips])
        Vs, Fs, Ws, C, D = [], [], [], [], []; t = np.linspace(0, 1, m + 1)
        lines = [(bow(w0, q, t), None) for q in tips]; elbow = e0 + (root - e0) * t[:, None] + np.outer(np.sin(math.pi * t), (0, 0, -4)); side = s0 + (root * 0.55 + s0 * 0.45 - s0) * t[:, None] * (1, 1, 1)
        panels = [(lines[i][0], lines[i + 1][0], "hand") for i in range(len(tips) - 1)] + [(lines[-1][0], elbow, "inner"), (elbow, side, "arm")]
        for i, (A_, B_, kind) in enumerate(panels):
            base = len(Vs); us = np.linspace(0, 1, n + 1)
            for u in us:
                back = t * (1 - (0.17 if kind == "hand" else 0.12 if kind == "inner" else 0.0) * math.sin(math.pi * u) ** 0.8 - (0.10 * torn * (0.5 + 0.5 * math.sin(23 * u + 5 * i + 2 * x)) ** 3 + 0.05 * torn * (0.5 + 0.5 * math.sin(61 * u + i)))); at = lambda L: np.stack([np.interp(back, t, L[:, c]) for c in range(3)], 1); q = at(A_) + (at(B_) - at(A_)) * u; q[:, 2] -= 6.5 * math.sin(math.pi * u) * t ** 0.8
                c = thin + (dark - thin) * (0.65 * np.exp(-t * 3.5) + 0.25 * (1 - math.sin(math.pi * u)) ** 2)[:, None]; ribs = 0.5 + 0.5 * np.cos(2 * math.pi * (5 * u + 0.35 * np.sin(5 * t + i))); c = c + (vein - c) * (0.28 * ribs ** 8 * t)[:, None]; Vs += list(q); C += list(c * (1.05 - 0.20 * t[:, None] ** 3)); D += [dye(x, i, u, t_) if dye else 0.0 for t_ in t]
                if kind == "hand": w = np.stack([0 * t, 0 * t, 0 * t, 1 + 0 * t], 1)
                elif kind == "inner": s_ = u * u * (3 - 2 * u); w = np.stack([s_ * t, s_ * (1 - t) * 0.5, s_ * (1 - t) * 0.5 + 0.3 * s_ * (1 - s_), 1 - s_ + 0 * t], 1)
                else: w = np.stack([np.maximum(t, 0.15 + 0.85 * u * t ** 0.5), (1 - t), 0 * t, 0 * t], 1)
                Ws += list(w)
            open_ = mottle(np.array(Vs[base:]), 11, seed + 3 + (x > 0)) - 1.30 + 0.85 * torn - 8 * np.maximum(0, 0.30 - np.tile(t, n + 1)) if torn else np.full((n + 1) * (m + 1), -1.0)
            Fs += cut([(i_ * (m + 1) + j, i_ * (m + 1) + j + 1, (i_ + 1) * (m + 1) + j + 1, (i_ + 1) * (m + 1) + j) for i_ in range(n) for j in range(m)], open_, (Vs, C, D, Ws), base)
        Q = np.array(Vs); C = np.array(C) * (1 + 0.12 * mottle(Q, 12, 5) + 0.07 * mottle(Q, 3, 6))[:, None]; Ws = np.array(Ws); Ws /= Ws.sum(1, keepdims=True); Q = Q * X * 0.01 * k; o = solid(Q, Fs, mat, tint=np.clip(C, 0, 1), grain=np.tile((0.0, 0.08, 0), (len(Q), 1)), mark=np.repeat(np.array(D)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.007 * k; tree = cKDTree(Q)
        f.by(lambda P, tree=tree, W_=Ws, sd=sd: (lambda j: {b: W_[j, i] for i, b in enumerate(("trunk", f"wa{sd}", f"wb{sd}", f"wc{sd}"))})(tree.query(P)[1]), o)


def links(f, a_, b_, weigh, r=0.075, thick=0.022, sag=0.25, mat=None):
    """A chain between two points, every second link on edge; `weigh(t)` gives the bones for a link at the share `t` of its length."""
    a_, b_ = V(a_), V(b_); long = (b_ - a_).length * 1.04; n = max(3, int(long / (r * 1.15))); at = lambda t: a_.lerp(b_, t) - V((0, 0, sag * math.sin(math.pi * t) * long * 0.5)); mat = mat or paint(0x6a625c, metal=True, rough=0.62)
    for i in range(n):
        t = (i + 0.5) / n; c = at(t); d = (at(min(1, t + 0.01)) - at(max(0, t - 0.01))).normalized(); s = d.cross(V((0, 0, 1))).normalized(); s = s if i % 2 else d.cross(s); ring_ = [c + d * (r * math.cos(q) * 1.15) + s * (r * 0.70 * math.sin(q)) for q in np.linspace(0, TAU, 17)]; f.by(lambda P, w=weigh(t): {b: v + 0 * P[:, 0] for b, v in w.items()}, tube(ring_, [thick] * 17, mat, seg=8, n=1))


def stout(H, long, wide, size, y0=-14.0):
    """The same head with a snout `long` times as long in front of the eyes, `wide` times as broad, under a heavier brow."""
    Y = lambda y: y if y > y0 else y0 + (y - y0) * long; at = lambda p: (p[0] * wide, Y(p[1]), p[2]); rows = lambda R_: tuple((Y(y), z, x * wide, u, d) for y, z, x, u, d in R_); edge = lambda L: tuple((Y(y), z) for y, z in L)
    return {**H, "size": size, "top": rows(H["top"]), "jaw": rows(H["jaw"]), "lip": edge(H["lip"]), "low_lip": edge(H["low_lip"]), "cheek": tuple((at(c), (q[0] * wide, *q[1:])) for c, q in H["cheek"]), "brow": tuple((tuple(map(at, P)), tuple(1.3 * q for q in R_)) for P, R_ in H["brow"]), "hollow": tuple((at(c), q) for c, q in H["hollow"]), "eye": (*at(H["eye"]), H["eye"][3]), "nostril": (*at(H["nostril"]), H["nostril"][3] * 1.2)}


def lungs(f, a, at, r, parent="trunk"):
    """A chest that fills: whatever follows `parent` near `at`, within about `r` centimetres, swells with the control `swell` (0 to 1). Call it when everything is built."""
    c = at_(*at) * 0.01 * a.k; r = r * 0.01 * a.k; extra_bone(f.rig, "lungs", parent, c, lambda q: np.diag(1 + np.array((0.34, 0.10, 0.26)) * q["swell"][0]))
    def share(weigh):
        def w(P): W = weigh(P); k = W[parent] * np.exp(-(((P - c) / r) ** 2).sum(1)) if parent in W and len(W[parent]) == len(P) else None; return W if k is None else {**W, parent: W[parent] - k, "lungs": k}  # the skin knows its shares only for all its points: mane.Bed asks for a few, and needs no lungs
        return w
    f.ties = [(o, share(weigh), whole) for o, weigh, whole in f.ties]


def exhaled(base, wings=1.0, back=1.0, coil=None, drive=1.0, **man):
    """The breath, the greatest moment of a dragon. Two frames in: the head goes back over the shoulders, chin down, and the chest fills. With the third the neck comes forward and the jaws open, with the fourth it is stretched out, nose up, so that the breath goes along the ground and not into it; it sweeps across once, driving on, while the chest empties, and gives way under the push until the jaws close. `back`: how far the neck goes back; `wings`: how much they take part; `coil`: the bends of a body without legs; `drive`: how far the whole body goes with it; `man`: what a rider does meanwhile."""
    b = back; rows = ((0, (0, 0, 0), 0, -2, 8, 0, 8, 0, None, 0), (1, (0, 0.10, 0.05), -7, -30 * b, 8, 14 * b, 5, 0.55, (30, 14, 8), 0), (2, (0, 0.22, 0.10), -13, -58 * b, 8, 32 * b, 12, 1.0, (48, 22, 14), 0), (3, (0, -0.16, 0.01), -1, -11 * b, 11, -9, 46, 0.80, (24, 4, -4), 1), (4, (0, -0.30, -0.04), 3, 0, 5, -17, 50, 0.50, (-8, -8, -8), 1), (5, (0, -0.38, -0.06), 5, 1, 13, -20, 52, 0.24, (2, -4, -4), 1), (6, (0, -0.18, -0.01), 0, -7, 5, -12, 42, 0.06, (20, 8, 4), 1), (7, (0, -0.06, 0), 0, -3, 7, -3, 12, 0, (24, 10, 5), 0), (8, (0, 0, 0), 0, None, 0, 0, None, 0, None, 0))
    def pose(i, go, tilt, crane, aside, nod, bite, swell, wing, load): return {"trunk": ("+", go[0], go[1] * drive, go[2]), "tilt": ("+", tilt, 0, 0), "nod": (nod, 0, 0.7 * aside if load else 0), "swell": (swell, 0, 0), "load": (load, 0, 0), **({"crane": (crane, 0, aside)} if crane is not None else {}), **({"bite": (bite, 0, 0)} if bite is not None else {}), **({"wing": tuple(q * wings for q in wing)} if wing else {}), **({"coil": (i / 8, *coil)} if coil else {}), **(man if 0 < i < 8 else {})}
    m = moves.keys(base, *((r[0] / 8, pose(*r)) for r in rows)); return lambda t: {**m(t), "wag": (9 * math.sin(math.pi * t), t)}  # the tail swings against it


# ---------------------------------------------------------------- the orcs': fire on a chain

FIRE = dict(body=((206, 26, 1.4, 1.4, 1.4), (176, 30, 3.0, 3.0, 3.0), (144, 38, 5.0, 5.0, 5.0), (112, 49, 7.6, 7.6, 7.6), (82, 60, 10.8, 10.8, 11.0), (54, 70, 15.0, 15.5, 16.0), (28, 78, 20.0, 19.5, 20.5), (4, 82, 22.0, 20.5, 22.0), (-18, 84, 21.5, 20.5, 25.0), (-40, 87, 25.0, 23.5, 31.0), (-58, 91, 25.5, 23.5, 32.0), (-74, 98, 18.5, 18.5, 23.0), (-88, 107, 14.0, 14.8, 17.0), (-102, 115, 12.2, 13.0, 14.0), (-116, 120, 11.4, 11.6, 12.6), (-130, 122, 10.8, 10.2, 11.8)),
            hip=(11, 2, 72), knee=(20, -18, 47), hock=(18.5, 8, 24), ball=(19.0, -4, 7.8), toes=((-6.6, -11.5), (0.4, -15.5), (7.2, -11.0)), thigh=1.42, shank=1.45, foot=1.36, paw=dict(line=((17, -56, 84), (23.0, -43, 52), (21.5, -56, 22), (21.5, -59, 7.8)), thick=1.36, foot=1.32, toes=((-6.6, -10.5), (0, -13.5), (6.6, -10.5))), throat=(-86, 92, 11, 12, (0, -0.65, 0.75)), chest=(-34, 82), bars=0.16, bold=0.3,
            docks=((0, 32, 77), (0, 72, 64), (0, 114, 48), (0, 158, 34), (0, 206, 26)), neck=1.15, limbs=[("qf", "elbow", "carpus", 8.5), ("qc", "carpus", "fetlock", 6.0), ("qh", "fetlock", "hoof", 6.5), ("qt", "hip", "stifle", 17.0), ("qg", "stifle", "hock", 8.0), ("qk", "hock", "fetlock2", 5.6), ("qb", "fetlock2", "hoof2", 6.4)],
            J=dict(trunk=(0, -20, 84), saddle=(0, -46, 112), neck=(0, -70, 97), neck2=(0, -98, 113), poll=(0, -128, 122), nose=(0, -196, 114), jaw=(0, -136, 110), tail=(0, 32, 77), elbow=(22.5, -46, 56), carpus=(22, -54, 31), fetlock=(21.5, -58, 9.5), hoof=(21.5, -70, 3.0), hip=(13, 2, 68), stifle=(20, -18, 47), hock=(18.5, 8, 24), fetlock2=(19.0, -4, 7.8), hoof2=(19.4, -19, 2.8), shoulder=(14, -48, 112), bend=(50, -30, 132), wrist=(86, -60, 150), tip=(176, -20, 138)),
            head=dict(at=(0, -128, 123), pitch=8, size=1.34, square=2.6, reach=32, top=((5, 0, 8.4, 8.0, 9.0), (-6, 0.5, 9.8, 8.8, 9.0), (-15, 0.2, 8.0, 8.2, 7.6), (-24, -1.0, 6.2, 6.8, 6.4), (-33, -2.0, 5.2, 5.6, 5.6), (-42, -2.6, 4.8, 5.0, 5.2), (-49, -3.6, 3.6, 3.6, 4.2)), jaw=((2, -9.0, 6.4, 5.0, 4.6), (-9, -11.0, 6.8, 4.6, 5.0), (-20, -11.0, 5.2, 3.6, 4.2), (-32, -10.0, 4.4, 3.0, 3.4), (-43, -9.2, 3.8, 2.6, 3.0), (-47.5, -8.6, 2.8, 2.0, 2.2)),
                      lip=((0, -6.8), (-10, -6.6), (-18, -7.8), (-28, -7.6), (-38, -7.0), (-46, -7.6), (-51, -8.2)), low_lip=((0, -7.0), (-10, -6.8), (-18, -8.0), (-28, -7.8), (-38, -7.2), (-46, -7.8), (-51, -8.4)), corner=(-7.0, -6.8), cheek=(((6.8, -4, -2.5), (4.6, 7.4, 7.8)), ((4.2, 1.5, 4.8), (5.0, 5.5, 4.6))), brow=((((3.8, -22, 6.8), (6.6, -17, 8.4), (8.0, -11, 8.6), (8.0, -3, 8.0)), (1.0, 2.0, 2.4, 1.6)), (((6.6, -10, 1.0), (6.9, -15, -2.0), (5.8, -26, -3.4), (5.0, -40, -3.6)), (1.2, 1.2, 0.9, 0.6)), (((0, -44, 2.0), (0, -47, 4.6)), (2.0, 1.2))), hollow=(((7.2, -22.5, 1.2), (1.8, 5.0, 2.4)),),
                                eye=(6.9, -14.0, 4.4, 1.40), nostril=(3.2, -45.0, 0.6, 1.0), teeth=(3.2, 3.0), rough=1.5, iris=0xffb020, flush=0x3a1410, pale=1.1))
FIRE["head"] = stout(FIRE["head"], 0.60, 1.24, 1.52); FIRE["J"]["nose"] = (0, -182, 112)


def belly_plates(d, M, A, wide=9.0, deep=0.8, per=2.0):
    """Broad plates across throat, belly and the underside of the tail."""
    _, v, o, s = along(M, A["body"], 3); return d + deep * np.exp(-(M[:, 0] / wide) ** 4) * smooth(-v, 2, 6) * np.clip(np.cos(TAU * per * s), 0, 1) ** 6


def quadruped(A, more=None):
    """The shape of a dragon on four clawed legs."""
    def shape(M):
        d = torso(M, A["body"], 2.2); h, m = at_(*A["hip"]), A["thigh"]; d = melt(d, limb(M, [h + (-3, 34 * m, 2), h + (0, 18 * m, 3), h + (1.5, 5 * m, 0)], (5.0 * m, 7.0 * m, 6.5 * m)), 6); d = melt(d, leg_two(M, A), 3.6); d = melt(d, leg_paw(M, A), 3.2); x, y, z = M.T
        n = A["throat"]; k = np.exp(-(((y - n[0]) / n[2]) ** 2 + ((z - n[1]) / n[3]) ** 2)); d = folds(d, M, n[4], 5.4, 0.8, k); c = A["chest"]; ribs = np.exp(-((y - c[0]) / 22) ** 2 - ((z - c[1]) / 13) ** 2) * smooth(x, 8, 15); d = d + 0.55 * ribs * np.sin(y * 0.52 + z * 0.22) ** 2; d = belly_plates(d, M, A); return more(d, M) if more else d
    return shape


def spine_row(a, y0, y1, every, tall, mat, wide=1.0, broken=0.0, seed=0, skip=()):
    """Spikes along the ridge of neck, back and tail; `tall(y)` in centimetres."""
    rnd = random.Random(seed); row = a.A["body"]; mid = lambda y: float(np.interp(-y, [-r[0] for r in row], [r[1] for r in row])); out = []
    for y in np.arange(y0, y1, every):
        if any(p < y < q for p, q in skip): continue
        up = float(np.interp(-y, [-r[0] for r in row], [r[3] for r in row])); slope = (mid(y + 2) - mid(y - 2)) / 4; h = tall(y) * (rnd.uniform(0.3, 0.55) if rnd.random() < broken else rnd.uniform(0.9, 1.1)); out.append(((0, y + slope * up * -0.7, mid(y) + up * (1 - 0.35 * slope * slope) - 0.4), (0, -slope + 0.30, 1), 2.6 * wide + 0.20 * h, 0.9 * wide + 0.05 * h, h, 0.55))
    return studs(a, out, mat)


def broken_horn(a, pts, radii, mat, core):
    """A ringed horn that something bigger has snapped off: a ragged edge round a pale core."""
    P = np.array(spline(pts, 6), float); n = len(P); g = 0.0152 * a.k; R_ = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); d = P[-1] - P[-2]; d /= np.linalg.norm(d); s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); u = np.cross(s, d); e = P[-1]; end = a.head(*e); way = lambda q: V(a.head(*(e + d))) - V(end) if q is None else V(a.head(*(e + s * math.cos(q) + u * math.sin(q)))) - V(end)
    return [tube([a.head(*p) for p in P], [q * g * (1 + 0.07 * math.sin(2.1 * i)) for i, q in enumerate(R_)], mat, seg=18, n=1)] + [spike(V(end) + way(q) * R_[-1] * 0.62, tuple(way(None).normalized() + way(q).normalized() * 0.15), g * h, g * 1.3, m) for q, h, m in ((0.2, 5.0, mat), (1.3, 2.6, mat), (2.3, 4.0, mat), (3.4, 2.2, mat), (4.3, 5.6, mat), (5.4, 3.0, mat), (3.0, 3.4, core), (0.9, 3.6, core))]


def chain_holder(f, v, n, place):
    """An orc who has drawn the short straw."""
    import orcs; o = f.lead(orcs.orc(v, face=(n + "abcd".index(v)) % 4, belt_skull=n == 0, sash_=True, grips=(1.6, 1.6)), place)
    o.guard = {**R.STAND, **(dict(handR=(-0.08, -0.40, 1.06), haftR=(0.72, -0.34, 0.60), handL=(0.13, -0.50, 1.24), haftL=(0.72, -0.34, 0.60)) if n == 0 else dict(handL=(0.10, -0.38, 1.06), haftL=(0.05, -0.86, 0.50), handR=(-0.02, -0.58, 1.20), haftR=(0.05, -0.86, 0.50))), **dict( elbowR=(-1, 0.4, -0.4), elbowL=(1, 0.4, -0.4), spine=(-10, 0, 8), root=(0, 0.10, -0.12), footL=(0.08, -0.26, 0), footR=(-0.10, 0.24, 0), stepR=(0, 0, -30), head=(4, 0, -4))}; return o


def chained_dragon(v):
    """It burned four villages before they caught it. The orcs were so pleased that they gave it a fifth."""
    w = "abcd".index(v); k = 2.10; A = {**FIRE, "straps": ((-94, 111, 32, 3.4),), "scars": ((-10, 100, 14, 74, 2.0, -1), (-16, 96, 6, 72, 1.4, -1), (-62, 112, -44, 84, 1.8, -1), (30, 92, 48, 70, 1.6, 1), (-30, 104, -52, 78, 2.0, 1))}; J = {n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}; f = Pack(Grounded(J, k)); f.w = w; f.size = 0.92; f.lamps = 2.0; g = f.rig; tail_bones(f, A, k, (230, 180, 140, 110))
    hues, web = (((0x20100e, 0x6c1e14, 0xa85632, 0x0e0606), 0x8a2e18), ((0x1e1a1a, 0x5a2a20, 0xa06a44, 0x0c0808), 0x6e2c1c))[w % 2]
    a = Animal(f, A, quadruped(A), hues, lambda P: (lambda s: smooth(s, 0.35, 0.6) * smooth(26 - np.abs(P[:, 1] - 26), 0, 3) * smooth(P[:, 2], 62, 68) * smooth(np.abs(P[:, 0]), 7, 10))(np.cos((P[:, 1] + 0.7 * P[:, 2] + 1.5 * mottle(P, 9, 2)) * 0.42)), w, k, "firedragon", 0.040); horn = paint(0x2c2420, kind="bone", rough=0.55); pale = paint(0x8a7a62, kind="bone", rough=0.55)
    for spots, b_, bone in ((A["toes"], A["ball"], "qb"), (A["paw"]["toes"], A["paw"]["line"][3], "qh")): claws(f, a, [(b_[0] + x, b_[1] + y - 1.0, 3.0, 7.4, 2.1, x * 0.10) for x, y in spots], horn, (bone,))
    spine_row(a, -122, 200, 7.4, lambda y: 5.0 + 5.5 * math.exp(-((y + 46) / 40) ** 2) + 2.5 * math.exp(-((y - 60) / 60) ** 2), horn, 1.1, 0.22, w, ((-102, -86),))
    f.on("muzzle", [broken_horn(a, P, R_, horn, pale) for P, R_ in ((((6.6, -1, 7.6), (11.6, 6, 13.0), (15.6, 18, 15.0), (16.0, 28, 11.6), (15.4, 31, 10.2)), (4.6, 4.3, 3.6, 3.0, 2.3)), (((-6.6, -1, 7.6), (-11.0, 5, 13.0), (-13.0, 11, 14.6), (-13.3, 13, 14.4)), (4.6, 4.2, 3.8, 2.7)))], [growing([(x * 10.4, 0, z), (x * 14.0, 6, z - 1), (x * 16.0, 14, z + 1)], r, horn, a, "muzzle", 4) for x in (-1, 1) for z, r in ((3.0, 2.0), (-4.0, 1.7))], [growing([(x * 3.6, -28 - 1.5 * i, 2.4), (x * 4.4, -27 - 1.5 * i, 5.4)], 1.2, horn, a, "muzzle", 2) for x in (-1, 1) for i in (0, 2)]); f.on("mouth", [growing([(x * 6.2, y, -14.0), (x * 8.0, y + 3, -18.5)], 1.4, horn, a, "mouth", 2) for x in (-1, 1) for y in (-6, -13, -20)], [growing([(x * 4.6, -29.5, -8.0), (x * 6.4, -32.0, -3.0), (x * 6.0, -31.0, 3.4)], 1.7, pale, a, "mouth", 3) for x in (-1, 1)])
    ch = lambda x, i, u, t: float(i < 3 and any(abs(u - 0.24 - 0.26 * j - 0.10 * (t - 0.5)) < 0.085 * math.sin(math.pi * min(1, max(0, (t - 0.22) / 0.62))) for j in range(3))); W = dict(shoulder=J_(A, "shoulder"), bend=J_(A, "bend"), wrist=J_(A, "wrist"), tips=((176, -20, 138), (172, 34, 128), (142, 78, 120), (98, 98, 114)), root=(15, 26, 92), girth=1.15); fingered_wing(f, a, W, hues, web, 0.55, 5 + w, ch)
    iron, team = paint(0x6a625c, metal=True, rough=0.60), paint(TEAM); a.rug(*((-26, 26, 31) if kit.fine else (-30, 30, 40)), team, lift=1.4, wave=0.6 if kit.fine else 2.0, seed=w); [a.strap(y, float(np.interp(-y, [-r[0] for r in A["body"]], [r[1] for r in A["body"]])), 0, 1.9, leather(0x3a281c), lift=2.0 if kit.fine else 3.4) for y in ((-17, 16) if kit.fine else (16,))]; a.strap(-94, 111, 32, 3.0, iron, ["crest0", "crest1", "trunk"], lift=0.8, thick=1.6); f.on("muzzle", a.head_ring(-23, 0, 1.6, iron, thick=0.8)); ring_ = a.ring(-94, 111, 32, 25, (0, TAU), 1.8)
    f.by(lambda P: a.tie(P, ["crest0", "crest1", "trunk"]), [spike(a.at(*p), tuple(V(p - (0, -94, 111)).normalized()), 0.24, 0.045, iron) for p in ring_[1:-1:3]])
    side_ = [a.at(*(p + (p - (0, -94, 111)) * 0.05)) for p in (ring_[8], ring_[16])]
    for i, (c, place, m) in enumerate(((side_[1], (-1.75, -2.75, 52), ("handL", "handR")), (side_[0], (2.85, -1.15, -76), ("handR", "handL")))):
        o = chain_holder(f, v, i, place); T = R.turn(yaw=place[2]); near, far = [T @ (np.array(o.guard[h]) + (0, -0.12, 0)) + (*place[:2], 0) for h in m]
        for n, x in enumerate((c, near, near, far)): x = np.array(x, float); g.bones[f"chain{i}:{n}"] = (None, x, x + (0, 0, 0.1))
        for p, q, n, sag in ((c, near, 0, 0.16), (near, far, 2, 0)): links(f, tuple(p), tuple(q), lambda t, n=n: {f"chain{i}:{n}": 1 - t, f"chain{i}:{n + 1}": t}, 0.115, 0.032, sag, iron)  # from the collar through both fists
        f.chains.append((tuple(c), i, *m))
    whole = g.solve; g.solve = lambda c: {**whole(c), **{n: (np.eye(3), b[1]) for n, b in g.bones.items() if n.startswith("chain")}}
    g_ = f.guard = resting(crane=(-4, 0, 8), bite=(6, 0, 0), hoofFL=(0, -0.10, 0), hoofBR=(0, -0.10, 0), hoofFR=(0, 0.03, 0), wing=(20, 6, -6), wrist=(12, -14, 26)); still, going = breathing(g_), tread(g_, FOUR, 0.20, 0.13, 0.64, 0.035, 4.0, 6.0); flap = lambda t, h: dict(wing=(h * wave(t, 0.1), 0.6 * h * wave(t, 0.2), 0.8 * h * wave(t, 0.3)))
    bite = moves.keys(g_, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.05, -0.03), crane=(-14, 0, 8), wing=(34, 10, 0))), (2 / 8, dict(trunk=("+", 0, 0.09, 0.02), tilt=(-9, 0, 0), crane=(-24, 0, 10), bite=(26, 0, 0), wing=(52, 16, 6), hoofFR=(0, -0.10, 0.26))), (3 / 8, dict(trunk=("+", 0, -0.06, 0.03), tilt=(-6, 0, 0), crane=(-6, 0, 4), nod=(-10, 0, 0), bite=(42, 0, 0), wing=(44, 10, 0), hoofFR=(0, -0.36, 0.30))), (4 / 8, dict(trunk=("+", 0, -0.22, -0.05), tilt=(4, 0, 0), crane=(5, 0, 9), nod=(-18, 0, 5), bite=(44, 0, 0), wing=(4, -4, -12), hoofFR=(0, -0.42, 0), hoofBL=(0, -0.10, 0.03))),
                      (5 / 8, dict(trunk=("+", 0, -0.23, -0.08), tilt=(5, 4, 0), crane=(8, 0, 2), nod=(-4, 12, 0), bite=(5, 0, 0), wing=(6, 0, -10), hoofFR=(0, -0.40, 0), hoofBL=(0, -0.12, 0))), (6 / 8, dict(trunk=("+", 0, -0.12, -0.03), crane=(2, 0, 11), nod=(-2, -10, 4), hoofFR=(0, -0.26, 0))), (7 / 8, dict(trunk=("+", 0, -0.04, 0), hoofFR=(0, -0.10, 0.04))), (1, {}))
    mouth_ = a.head(0, -13, -7.5); g.spit(tuple(mouth_)); fire = kit.burning(0xffa040, 6.0); f.on("load", ball(mouth_, 0.085, fire), [tube([mouth_, mouth_ + V((math.cos(q), -0.4, math.sin(q))) * 0.30], [0.018, 0.001], fire, seg=6, n=1) for q in np.linspace(0, TAU, 8)[:-1]])
    breath = exhaled(g_, back=0.85); lungs(f, a, (0, -48, 82), 34)  # the chains hold its neck
    o = f.men; places = [m.place for m in o]; hold_ = lambda t, m, c: {**c, **{n: m.guard[n] for n in ("handR", "handL", "haftR", "haftL")}}; march = lambda m: (lambda t, w=moves.walk(dict(m.guard, spine=(-4, 0, 8), root=(0, 0, -0.05), footL=(0.04, 0, 0), footR=(-0.04, 0, 0), stepR=(0, 0, 0)), 0.34, 0.12, 0.6, 0.03, -3): hold_(t, m, w(t)))
    tug = lambda m, by, t0: (lambda t: moves.shift(dict(m.guard), spine=(by * wave(t, t0), 0, 2 * wave(t, t0)), root=(0, 0.03 * wave(t, t0), 0)))
    def haul(m, *rows): return moves.keys(m.guard, (0, {}), *((i / 8, dict(root=("+", 0, y, z), spine=("+", s_, 0, 0), handR=("+", 0, p, u), handL=("+", 0, p, u), footL=("+", 0, max(0, y) * 0.6, 0), footR=("+", 0, max(0, y) * 0.6, 0))) for i, y, z, s_, p, u in rows), (1, {}))  # he is pulled towards the neck, digs his heels in and drags it back
    him = lambda fs, ps=places: [(q, p) for q, p in zip(fs, ps)]; f.moves = dict(idle=with_men(lambda t: {**still(t), "wing": tuple(np.add(g_["wing"], flap(t, 3)["wing"]))}, *him([tug(m, -4, 0.3 * i) for i, m in enumerate(o)])), walk=with_men(lambda t: {**going(t), "wing": tuple(np.add(g_["wing"], flap(2 * t, 9)["wing"]))}, *him([march(m) for m in o], [(p[0], p[1], 0.45 * p[2]) for p in places])), attack=with_men(bite, *him([haul(m, (1, 0.04, -0.03, -4, 0.02, 0), (2, -0.05, 0.02, 12, -0.08, 0.12), (3, 0.0, -0.02, 2, -0.04, 0.06), (4, 0.10, -0.08, -12, 0.02, -0.02), (5, 0.16, -0.10, -18, 0.05, -0.04), (6, 0.12, -0.07, -12, 0.03, 0), (7, 0.04, -0.03, -4, 0, 0)) for m in o])), hit=with_men(struck(g_), *him([moves.hit(m.guard, 1.0) for m in o])), die=with_men(felled(g_, 0.52, rest=dict(wing=(72, 6, 4), wrist=(16, 0, 14), bank=(0, 18, 0))), *him([moves.die(m.guard, thick=0.24) for m in o])), breath=with_men(breath, *him([haul(m, (1, -0.06, 0.01, 10, -0.06, 0.10), (2, -0.12, 0.03, 18, -0.10, 0.18), (3, 0.02, -0.04, 0, -0.02, 0.04), (4, 0.14, -0.10, -16, 0.04, -0.02), (5, 0.18, -0.12, -20, 0.05, -0.03), (6, 0.14, -0.09, -14, 0.03, -0.01), (7, 0.05, -0.04, -5, 0, 0)) for m in o])))
    return f


J_ = lambda A, n: A["J"][n]
chained_dragon.card = dict(team=0xb8352a, lens=46, look=(0.55, 0, 2.05), close=0, **{"from": (0.4, -9.0, 2.2)}, who=[("a", dict(bite=(26, 0, 0), crane=(-6, 0, -12), wing=(36, 10, 0), wrist=(4, -8, 10)), 44, (0.0, 0, 0))])

# ---------------------------------------------------------------- the Saurians': a serpent of feathers

class Coiled(Winged):
    """A long body without legs that hangs in the air on two wings. `docks`: the joints of the body behind the wings, in centimetres. `coil`: how far a wave has run down it (0 to 1), how far it bends up and down and to the sides, in degrees; `drape`: degrees that each joint hangs or curls, the same all along."""
    flies = True
    def __init__(self, J, docks, k):
        super().__init__(J, k); self.row = [f"dock{i}" for i in range(len(docks) - 1)]; P = [np.array(p, float) * 0.01 * k for p in docks]
        for s in "LR":
            for b in ("qf", "qc", "qh", "qt", "qg", "qk", "qb"): del self.bones[b + s]
        for i, n in enumerate(self.row): self.bones[n] = ("trunk" if i == 0 else self.row[i - 1], P[i], P[i + 1])

    def limbs(self, s): return ()

    def solve(self, c):
        c = {**R.STAND, **c}; out = super().solve(c); (t, up, side), (curl, twist, _) = c["coil"], c["drape"]; B, M = self.bones, out["trunk"][0]
        for i, n in enumerate(self.row):
            e = min(1, 0.35 + 0.16 * i); M = M @ R.turn(e * up * math.sin(TAU * t - 0.95 * i) + curl, 0, e * side * math.sin(TAU * t - 0.95 * i + 1.3) + twist); q, S = out[B[n][0]][1], out[B[n][0]][0]; out[n] = (M, q + S @ (B[n][1] - B[B[n][0]][1]))
        return out


R.STAND.update(coil=(0, 0, 0), drape=(0, 0, 0))
LOOPS = ((-26, 128, 19.5), (-40, 106, 18.6), (-36, 82, 17.0), (-14, 64, 15.4), (16, 60, 13.8), (44, 72, 12.2), (64, 94, 10.6), (88, 110, 9.0), (116, 108, 7.4), (140, 92, 5.6), (160, 74, 3.8), (176, 60, 2.0))
SERPENT = dict(body=(*((y, z, r, r, r) for y, z, r in LOOPS[::-1]), (-16, 150, 19.8, 19.0, 19.4), (-24, 172, 16.4, 16.0, 16.6), (-46, 188, 13.4, 13.0, 13.6), (-74, 193, 11.6, 11.2, 11.8), (-96, 191, 9.9, 9.4, 10.4)), throat=(-44, 178, 10, 10, (0, -0.8, 0.5)), bars=0.0, docks=(), limbs=(),
               J=dict(trunk=(0, -18, 150), saddle=(0, -18, 164), neck=(0, -22, 168), neck2=(0, -52, 190), poll=(0, -92, 191), nose=(0, -156, 184), jaw=(0, -99, 181), tail=(0, -26, 128), elbow=(5, -20, 140), carpus=(5, -20, 130), fetlock=(5, -20, 122), hoof=(5, -20, 116), hip=(5, -10, 140), stifle=(5, -10, 132), hock=(5, -10, 126), fetlock2=(5, -10, 120), hoof2=(5, -10, 116), shoulder=(15, -20, 163), bend=(52, -4, 177), wrist=(94, -26, 187), tip=(188, 6, 183)),
               head=dict(at=(0, -93, 192), pitch=8, size=1.22, square=2.3, reach=30, box=((-22, -166, 156), (22, -78, 226)), top=((5, 0, 6.8, 6.6, 7.2), (-5, 0.4, 8.2, 7.4, 7.6), (-14, 0.2, 7.2, 7.0, 6.6), (-24, -0.8, 5.6, 5.8, 5.6), (-34, -1.8, 4.4, 4.6, 4.8), (-44, -2.6, 3.6, 3.6, 4.2), (-51, -3.8, 2.4, 2.4, 3.0)), jaw=((2, -8.0, 5.6, 4.0, 3.8), (-8, -9.4, 6.2, 3.8, 4.2), (-20, -9.2, 4.8, 3.0, 3.6), (-33, -8.4, 3.6, 2.4, 2.8), (-44, -7.8, 2.8, 2.0, 2.2), (-49, -7.4, 1.9, 1.5, 1.6)),
                         lip=((0, -5.6), (-10, -5.4), (-20, -6.6), (-32, -6.2), (-44, -6.2), (-53, -6.8)), low_lip=((0, -5.8), (-10, -5.6), (-20, -6.8), (-32, -6.4), (-44, -6.4), (-53, -7.0)), corner=(-7.0, -5.6), cheek=(((5.4, -4, -2.0), (3.8, 6.6, 6.0)),), brow=((((3.0, -23, 5.6), (5.6, -17, 7.0), (7.0, -11, 7.2), (7.2, -3, 7.4)), (0.8, 1.6, 1.9, 1.0)),), hollow=(((5.8, -22, 0.8), (1.3, 5.0, 2.0)),), eye=(6.0, -14.0, 3.6, 1.55), nostril=(2.3, -47.0, -1.0, 0.8), teeth=(2.2, 2.9), rough=0.3, iris=0xffd040, flush=0xd8a024))
SERPENT["segs"] = {"trunk": [((0, -26, 132), (0, -20, 164), 19)], "crest0": [((0, -24, 170), (0, -50, 189), 14.5)], "crest1": [((0, -54, 190), (0, -92, 191), 11.5)], "muzzle": [((0, -93, 192), (0, -150, 182), 10)], **{f"dock{i}": [((0, *p[:2]), (0, *q[:2]), (p[2] + q[2]) / 2)] for i, (p, q) in enumerate(zip(LOOPS, LOOPS[1:]))}}


def feather_coat(f, a, hexes, size=1.0, cell=0.05, bare=None, seed=3):
    """Feathers laid like tiles along a body of any curve, root towards the head. `hexes`: back, flank, a few among them."""
    A = a.A; o = a.skin[0]; P = np.array([v.co[:] for v in o.data.vertices]); N = np.array([v.normal[:] for v in o.data.vertices]); own = P * 100 / a.k; row = np.array(A["body"], float); _, v, _, u = along(own.astype(np.float32), A["body"], 3); T = np.gradient(row[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); i = np.clip(u, 0, len(row) - 1.001); j = i.astype(int); d = T[j] + (T[j + 1] - T[j]) * (i - j)[:, None]; high = v / np.interp(u, np.arange(len(row)), row[:, 2]); rnd = np.random.default_rng(seed); cell = cell * (0.8 if kit.fine else 1.15); taken, fs = set(), []
    for n in rnd.permutation(len(P)):
        key_ = tuple((P[n] // cell).astype(int))
        if key_ in taken or high[n] < -0.55 or (bare and bare(own[n])): continue
        taken.add(key_); w = np.array((0.04 * own[n][0], -d[n][0], -d[n][1])); w = w - N[n] * (w @ N[n]) + N[n] * 0.15; r = float(np.interp(u[n], np.arange(len(row)), row[:, 2])) / 14; band = math.sin(u[n] * 2.6) > 0.55; hue = hexes[2] if band and high[n] > -0.2 else hexes[0] if high[n] + rnd.uniform(-0.3, 0.3) > 0.35 else hexes[1]; hue = hexes[3] if rnd.random() < 0.05 else hue; fs.append((feather(P[n], w, N[n], 0.060 * a.k * (0.45 + 0.6 * r) * size, 0.020 * a.k * (0.5 + 0.5 * r) * size, None, 0.10), hue))
    f.by(a.tie, plumage(fs, paint(0xffffff, kind="feather", tint=True)))


def sun_serpent(v):
    """The Saurians did not tame it. They built the temple where it was already sleeping."""
    w = "abcd".index(v); k = 2.0; A = SERPENT; J = {n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}; f = Body(Coiled(J, [(0, y, z) for y, z, _ in LOOPS], k)); f.w = w; f.size = 1.03; f.lamps = 2.0; g = f.rig
    hues, quill = (((0x0f4a34, 0x1c7a4c, 0xd8a838, 0x0a3040), (0x0c6a44, 0x22a060, 0x0b3a34, 0xe0b040)), ((0x14503c, 0x4c8a3a, 0xd8a838, 0x1c2c14), (0x2c6a2c, 0x7a9c30, 0x243c20, 0xe0b040)))[w % 2]
    def shape(M): d = torso(M, A["body"], 2.0); d = melt(d, limb(M, [(5, -14, 152), (16, -18, 162), (21, -16, 165)], (13, 10.4, 7.5)), 6); n = A["throat"]; q = np.exp(-(((M[:, 1] - n[0]) / n[2]) ** 2 + ((M[:, 2] - n[1]) / n[3]) ** 2)); return belly_plates(folds(d, M, n[4], 4.6, 0.6, q), M, A, 11.0, 1.0, 2.0)
    a = Animal(f, A, shape, hues, None, w, k, "serpent", 0.026); feather_coat(f, a, quill, 1.15, 0.052); horn = paint(0xd8b050, metal=True, rough=0.35); feathered_wings(f, (quill[0], quill[1], quill[2], 0xd8c79a), 1.55, band=paint(TEAM), tips=0xe0b040, deep=1.10, broad=1.9)
    rnd = random.Random(w); rows = []
    for ring_, (y, n, l) in enumerate(((3, 13, 0.62), (-1, 11, 0.50), (-5, 9, 0.36))):  # the crown stands up when it is angry, which is always
        for q in np.linspace(-1.9, 1.9, n): r = 7.4; rows.append((tuple(a.head(r * math.sin(q), y, 1.0 + r * math.cos(q))), (0.75 * math.sin(q), 1.0 - 0.10 * ring_, 0.72 * math.cos(q) + 0.10), (math.sin(q), -0.5, math.cos(q)), l * rnd.uniform(0.9, 1.08), 0.050, (quill[2], quill[1], 0xe0b040)[(ring_ + int(3 * q)) % 3], 0.16))
    f.on("muzzle", quills(rows, None, seed=w)); f.on("muzzle", [growing([(x * 5.6, -4, 7.0), (x * 8.2, 4, 12), (x * 9.4, 14, 14), (x * 8.4, 24, 12)], 1.9, horn, a, "muzzle", 6) for x in (-1, 1)], growing([(0, -45, 0.5), (0, -46, 4.5)], 1.2, horn, a, "muzzle", 2))
    y0, z0, _ = LOOPS[-1]; tail_ = []
    for i in range(15): u = (i - 7) / 7; tail_.append((tuple(a.at(0.8 * u, y0 - 6 + 0.6 * abs(i - 7), z0 + 6)), (0.55 * u, 1.0 - 0.2 * abs(u), -0.55 - 0.25 * (1 - abs(u))), (0, 0.5, 1), (1.55 if i % 7 == 0 else 1.25 if i in (6, 8) else 0.70) * (1 - 0.15 * abs(u)), 0.075, (quill[0], quill[1], quill[2])[i % 3], 0.14))
    f.on(g.row[-1], quills(tail_, 0xe0b040, seed=w))
    gold_ = gold(); a.strap(-56, 190, -80, 2.6, gold_, ["crest0", "crest1"], lift=1.4, thick=1.0); ring_ = a.ring(-56, 190, -80, 49, (0, TAU), 2.0); f.by(lambda P: a.tie(P, ["crest0", "crest1"]), quills([(tuple(a.at(*p)), tuple(V(p - (0, -56, 190)).normalized() * o + V((0, 0.7, -0.75))), tuple(V(p - (0, -56, 190)).normalized()), l, 0.052, None, 0.08) for o, l in ((0.30, 0.78), (0.55, 0.52)) for p in ring_[:-1]], 0xe0b040, seed=w), aim(sun_disc(0.19, True), a.at(0, -58, 173), (0, -0.35, -1)))  # one broad collar is the side's, whole
    mouth_ = a.head(0, -17, -7.0); g.spit(tuple(mouth_)); hot = kit.burning(0xfff4c8, 7.0); f.on("load", ball(mouth_, 0.085, hot), [tube([mouth_, mouth_ + V((math.cos(q), -0.4, math.sin(q))) * 0.30], [0.016, 0.001], hot, seg=6, n=1) for q in np.linspace(0, TAU, 8)[:-1]])
    g_ = f.guard = resting(crane=(4, 0, 8), bite=(5, 0, 0), wing=(26, 10, 4), wrist=(4, 0, 6), trunk=(0, 0, 0.10), coil=(0, 9, 9))
    def flap(t, big): u, l, m = wave(t), wave(t, 0.14), wave(t, 0.27); fold = max(0.0, -math.sin(TAU * t)); return dict(wing=(16 + 30 * u * big, 8 + 18 * l * big, 4 + 20 * m * big), wrist=(4 + 6 * fold, -8 * fold, 18 * fold))
    def hang_(t): return {**g_, **flap(t, 0.8), "coil": (t, 9, 10), "trunk": (0, 0, 0.10 - 0.035 * wave(t, 0.08)), "crane": (4 + 3 * wave(t, 0.4), 0, 8 + 5 * wave(t, 0.2)), "nod": (3 * wave(t, 0.6), 0, 0), "bite": (6 + 3 * wave(t, 0.5), 0, 0), "tilt": (1.5 * wave(t, 0.2), 0, 2 * wave(t, 0.3))}
    def glide(t): return {**hang_(t), **flap(t, 1.05), "coil": (t, 13, 14), "tilt": (16, 2 * wave(t), 3 * wave(t, 0.3)), "crane": (-10 + 4 * wave(t, 0.4), 0, 0), "drape": (-3, 0, 0)}
    strike = moves.keys(g_, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.08, 0.06), tilt=(-8, 0, 0), crane=(-14, 0, 6), wing=(46, 18, 10))), (2 / 8, dict(trunk=("+", 0, 0.16, 0.12), tilt=(-15, 0, 0), crane=(-26, 0, 4), nod=(10, 0, 0), bite=(24, 0, 0), wing=(58, 24, 14), coil=(0.2, 14, 6), drape=(4, 0, 0))), (3 / 8, dict(trunk=("+", 0, -0.10, 0.04), tilt=(4, 0, 0), crane=(-4, 0, 0), nod=(-12, 0, 0), bite=(52, 0, 0), wing=(20, 4, 10), coil=(0.35, 12, 6))), (4 / 8, dict(trunk=("+", 0, -0.88, -0.10), tilt=(5, 0, 2), crane=(0, 0, 11), nod=(-22, 0, 5), bite=(48, 0, 0), wing=(-12, -8, 0), coil=(0.5, 8, 6), drape=(-4, 0, 0))),
                        (5 / 8, dict(trunk=("+", 0, -0.94, -0.15), tilt=(8, 5, -2), crane=(4, 0, 6), nod=(-6, 12, 0), bite=(5, 0, 0), wing=(-6, -4, 6), coil=(0.6, 10, 10), drape=(-4, 0, 0))), (6 / 8, dict(trunk=("+", 0, -0.22, -0.04), tilt=(5, 0, 2), crane=(2, 0, 11), nod=(-2, -8, 0), wing=(30, 14, 8), coil=(0.75, 10, 10))), (7 / 8, dict(trunk=("+", 0, -0.06, 0), coil=(0.88, 9, 9))), (1, dict(coil=(1, 9, 9))))
    breath = exhaled(g_, 0.82, coil=(11, 8), drive=1.7); lungs(f, a, (0, -24, 146), 30)
    hurt = moves.keys(g_, (0, dict(trunk=("+", 0.04, 0.12, 0.02), tilt=(-12, 8, 6), crane=(-22, 0, 14), nod=(-8, 8, 0), bite=(34, 0, 0), wing=(48, 30, 34), wrist=(16, -8, 24), coil=(0.3, 18, 10))), (1 / 3, dict(trunk=("+", 0.02, 0.10, -0.10), tilt=(4, -5, 0), crane=(10, 0, 6), bite=(14, 0, 0), wing=(-8, 0, 12), coil=(0.5, 14, 12))), (2 / 3, dict(trunk=("+", 0, 0.03, -0.04), wing=(18, 6, 4), coil=(0.8, 10, 10))), (1, dict(coil=(1, 9, 9)))); d = -1.33
    lies = dict(trunk=(0.04, 0, d), tilt=(6, 22, 20), crane=(12, 0, 18), nod=(2, 14, 6), bite=(8, 0, 0), wing=(-8, -6, -4), wrist=(36, 14, 44), bank=(22, -22, 0), coil=(0.15, 5, 5), drape=(2, 5, 0)); fall = moves.keys(g_, (0, dict(trunk=("+", 0, 0.10, 0.04), tilt=(-16, 8, 0), crane=(-30, 0, 14), bite=(40, 0, 0), wing=(54, 34, 40), wrist=(18, -8, 28), coil=(0.2, 20, 8))), (1 / 6, dict(trunk=(0, 0.06, -0.22), tilt=(10, 22, 6), crane=(10, 0, 14), bite=(24, 0, 0), wing=(48, 40, 46), wrist=(22, 0, 30), coil=(0.3, 14, 14))), (2 / 6, {**lies, "trunk": (0.03, 0.02, 0.56 * d), "tilt": (22, 30, 14), "crane": (4, 0, 16), "wing": (44, 34, 34), "bank": (0, 6, 0)}), (3 / 6, lies), (4 / 6, {**lies, "trunk": (0.04, 0, d + 0.04), "crane": (9, 0, 18)}), (5 / 6, lies), (1, lies))
    f.moves = dict(idle=hang_, walk=glide, attack=strike, hit=hurt, die=fall, breath=breath); return f


sun_serpent.card = {**sun({}, {}, {}, lens=42), "close": 0, "look": (0.15, 0, 3.2), "from": (0.2, -9.0, 2.6), "who": [("a", dict(bite=(24, 0, 0), crane=(0, 0, -10), wing=(40, 14, 6)), 42, (0.0, 0, 0))]}
# ---------------------------------------------------------------- the mountain elves': the cold that has learnt to fly

FROST = dict(body=((300, 74, 0.8, 0.8, 0.8), (256, 76, 2.4, 2.4, 2.4), (208, 82, 4.4, 4.4, 4.4), (162, 88, 6.6, 6.6, 6.6), (120, 93, 9.2, 9.0, 9.4), (82, 97, 12.4, 11.6, 12.6), (48, 100, 16.0, 14.4, 15.6), (20, 101, 18.6, 16.0, 18.0), (-8, 102, 19.0, 16.4, 20.5), (-34, 104, 24.0, 19.5, 30.0), (-56, 108, 24.5, 19.5, 32.0), (-74, 115, 20.5, 17.5, 26.5), (-90, 124, 16.8, 15.4, 21.0), (-106, 134, 14.0, 13.4, 16.8), (-122, 143, 12.2, 12.0, 14.2), (-138, 149, 11.4, 11.0, 12.8), (-152, 151, 11.2, 10.4, 12.2)),
             hip=(11, 6, 88), knee=(20.0, -14, 58), hock=(18, 12, 30), ball=(18.4, 1, 7.8), toes=((-6.6, -12.0), (0.2, -16.0), (7.0, -11.5)), thigh=1.62, shank=1.62, foot=1.46, paw=dict(line=((17, -54, 98), (24.0, -42, 62), (22.5, -53, 32), (22.0, -57, 8.0)), thick=1.62, foot=1.46, toes=((-6.8, -11.0), (0, -14.5), (6.8, -11.0))), throat=(-78, 100, 12, 13, (0, -0.70, 0.70)), chest=(-34, 94), bars=0.20, bold=0.15,
             docks=((0, 32, 100), (0, 82, 97), (0, 138, 91), (0, 208, 82), (0, 300, 74)), neck=1.3, limbs=[("qf", "elbow", "carpus", 8.6), ("qc", "carpus", "fetlock", 6.4), ("qh", "fetlock", "hoof", 6.8), ("qt", "hip", "stifle", 17.0), ("qg", "stifle", "hock", 8.2), ("qk", "hock", "fetlock2", 6.0), ("qb", "fetlock2", "hoof2", 6.8)],
             J=dict(trunk=(0, -12, 102), saddle=(0, -26, 122), neck=(0, -62, 110), neck2=(0, -104, 133), poll=(0, -150, 151), nose=(0, -212, 142), jaw=(0, -158, 138), tail=(0, 32, 100), elbow=(24, -42, 62), carpus=(22.5, -53, 32), fetlock=(22, -57, 9), hoof=(22, -71, 3), hip=(11, 6, 88), stifle=(20, -14, 58), hock=(18, 12, 30), fetlock2=(18.4, 1, 7.8), hoof2=(18.6, -15, 2.6), shoulder=(15, -46, 124), bend=(48, -20, 152), wrist=(94, -58, 172), tip=(202, -26, 160)),
             head=dict(at=(0, -151, 152), pitch=8, size=1.18, square=2.4, reach=32, top=((5, 0, 6.6, 6.4, 7.0), (-6, 0.4, 7.6, 7.4, 7.2), (-15, 0.0, 6.4, 6.6, 6.2), (-26, -1.0, 4.8, 5.2, 5.2), (-38, -2.0, 3.9, 4.0, 4.6), (-50, -2.8, 3.3, 3.2, 4.0), (-58, -3.8, 2.2, 2.2, 2.8)), jaw=((2, -7.6, 5.2, 3.8, 3.6), (-8, -9.0, 5.6, 3.6, 4.0), (-22, -8.6, 4.2, 2.8, 3.4), (-38, -8.0, 3.2, 2.2, 2.6), (-51, -7.6, 2.6, 1.9, 2.1), (-56, -7.2, 1.8, 1.4, 1.5)),
                       lip=((0, -5.4), (-10, -5.2), (-22, -6.2), (-38, -5.9), (-50, -6.0), (-60, -6.6)), low_lip=((0, -5.6), (-10, -5.4), (-22, -6.4), (-38, -6.1), (-50, -6.2), (-60, -6.8)), corner=(-7.0, -5.4), cheek=(((5.0, -4, -2.0), (3.6, 6.4, 5.8)), ((3.2, 1.5, 3.8), (4.0, 5.0, 4.0))), brow=((((2.8, -23, 5.0), (5.2, -17, 6.6), (6.4, -11, 6.8), (6.6, -3, 7.0)), (0.7, 1.5, 1.8, 1.0)), (((5.2, -10, 0.6), (5.2, -16, -1.6), (4.0, -28, -2.8), (3.4, -44, -3.2)), (0.9, 0.9, 0.7, 0.4))), hollow=(((5.6, -22, 0.8), (1.4, 5.4, 2.2)),),
                                 eye=(5.7, -14.0, 3.5, 1.45), nostril=(2.2, -54.0, -1.0, 0.75), teeth=(2.2, 2.7), rough=0.9, iris=0x7fe0ff, flush=0x5c86a8))
FROST["head"] = stout(FROST["head"], 0.58, 1.34, 1.50)


def ice_mane(f, a, mats, rows, seed=0):
    """Needles of ice that lie back like hair. `rows`: (y from, y to, how many, length in centimetres, how far round from the top in radians)."""
    rnd = np.random.default_rng(seed); body = np.array(a.A["body"], float); V_ = [[] for _ in mats]; at = lambda y, c: np.interp(-y, -body[:, 0], body[:, c])
    for y0, y1, n, long, wide in rows:
        for i in range(n):
            y = rnd.uniform(y0, y1); q = np.clip(rnd.normal(0, 0.55), -1, 1) * wide; slope = (at(y + 3, 1) - at(y - 3, 1)) / 6; p = np.array((at(y, 2) * 0.90 * math.sin(q), y, at(y, 1) + at(y, 3) * 0.90 * math.cos(q))); back = np.array((0.30 * math.sin(q), 1.0, slope)); out = np.array((math.sin(q), -0.3 * slope, math.cos(q))); d = back + out * rnd.uniform(0.35, 0.80) + rnd.normal(0, 0.07, 3); l = long * rnd.uniform(0.55, 1.15) * (1.1 - 0.35 * abs(q) / wide)
            V_[int(rnd.integers(len(mats)))].append((p, d / np.linalg.norm(d), (0, 0.3, -1), l, 0.030 * l + 0.28))
    for m, r in zip(mats, V_):
        P, F = bristling(None, *r); o = solid(P * 0.01 * a.k, F, m); o.data.shade_flat(); root = np.repeat(np.array([q[0] for q in r]), 48, 0) * 0.01 * a.k; f.by(lambda P, root=root: a.tie(root), o)  # each needle is stiff and follows its root


def ice_plates(a, mats, seed=0):
    """Plates of ice that have grown on breast, belly, thighs and shins, the largest on the breast; each on its own spot of the skin."""
    o = a.skin[0]; P = np.array([v.co[:] for v in o.data.vertices]) * 100 / a.k; N = np.array([v.normal[:] for v in o.data.vertices]); x, y, z = P.T; rnd = np.random.default_rng(seed); A = a.A; _, v, _, _ = along(P.astype(np.float32), A["body"], 3); trunk = (np.abs(x) < 15) & (y < 60) & (y > -100) & (N[:, 2] < -0.05) & (z > 60)
    legs = ((np.abs(x) > 12) & (z < 90) & (z > 13) & (N[:, 0] * np.sign(x) > 0.10)) | ((np.abs(x) > 12) & (z < 60) & (z > 13) & (N[:, 1] < -0.35)); big = np.where(trunk, 9.0 + 4.0 * np.exp(-((y + 58) / 26) ** 2), 4.6 + 5.0 * smooth(z, 18, 78)); mine = np.flatnonzero(trunk | legs); rnd.shuffle(mine); taken = np.zeros((0, 3)); rows = [[] for _ in mats]
    for i in mine:
        if len(taken) and np.min(np.linalg.norm(taken - P[i], axis=1)) < 1.12 * big[i]: continue
        taken = np.vstack([taken, P[i]]); q = big[i] * rnd.uniform(0.85, 1.1); n = N[i] / np.linalg.norm(N[i]); n = n + (0, 0, 0.02) if abs(n[1]) > 0.98 else n; rows[int(rnd.integers(len(mats)))].append((P[i], n * (1, 0.9, 1), 0.86 * q, 0.66 * q, 0.26 * q, 0.9))
    for m, r in zip(mats, rows): studs(a, r, m)


def held_so(f, bend):
    """Its own way to hold its wings, in all moves but the last: degrees added at shoulder, elbow and hand."""
    for n in f.moves: f.moves[n] = f.moves[n] if n == "die" else lambda t, m=f.moves[n]: moves.shift(m(t), wing=bend)


def frost_dragon(v):
    """It lets one elf ride it, and only uphill of everybody else."""
    import summits as S, deep, rivers; w = "abcd".index(v); k = 1.90; A = {**FROST, "clean": True, "straps": ((-14, 102, 4, 1.8), (-44, 106, -8, 1.8))}; J = {n: tuple(c * 0.01 * k for c in p) for n, p in A["J"].items()}; f = person(S.ELF, (1.00, 0.74), rig=Mounted(S.ELF, Winged(J))); f.w = w; f.size = 0.90; f.lamps = 2.0; g = f.rig; tail_bones(f, A, k, (150, 110, 80, 60))
    hues, web = (((0x4f7c9c, 0x9dbaca, 0xb6cad2, 0x2c4c66), 0x7fb0cc), ((0x6072a0, 0xa9b4cc, 0xbcc4d2, 0x343f62), 0x8c9ed0))[w % 2]; ice = [deep.clear_ice(h) for h in (0xb4dcec, 0xdff0f4, 0x86bcd8)]; m = rivers.silver(); team = paint(TEAM); hide_ = leather(0x4a4a50)
    a = Animal(f, A, quadruped(A), hues, None, w, k, "frost", 0.044, 0.72); horn = deep.clear_ice(0x8fc4de); ice_plates(a, [paint(h, kind="bone", rough=0.34) for h in (0xc4dce6, 0x9cc0d2, 0xe2ecee)], 3 + w)
    for spots, b_, bone in ((A["toes"], A["ball"], "qb"), (A["paw"]["toes"], A["paw"]["line"][3], "qh")): claws(f, a, [(b_[0] + x, b_[1] + y - 1.0, 3.2, 8.4, 2.3, x * 0.10) for x, y in spots], horn, (bone,))
    neck_ = lambda P: (lambda q: smooth(-q[:, 1], 52, 74) * (0.35 + 0.65 * smooth(q[:, 2] + 0.62 * q[:, 1], 58, 72)) * smooth(in_head(q, A["head"])[:, 1], -8, 0))(P * 100 / k)
    for o, n in zip(a.skin, (30000, 6000)): f.by(a.tie, [fur(o, hair_paint(h), n // (1 if kit.fine else 3), 0.13 * l, lift=0.40, where=lambda P, N: neck_(P) + 1e-9, flow=lambda P: np.stack([0.1 * P[:, 0], 0 * P[:, 0] + 1, 0 * P[:, 0] - 0.95], 1), size=lambda P: np.clip(neck_(P), 0.2, 1), thick=0.0018 if kit.fine else 0.0055, clump=0.6, group=16, stiff=0.3, steps=5, seed=i, rough=0.1) for i, (h, l) in enumerate(((0xd8e2e6, 1.0), (0x9dbccc, 1.25)))], whole=True)
    ice_mane(f, a, ice, ((-148, -60, 420 if kit.fine else 260, 17, 1.25), (-150, -96, 150, 24, 0.55), (276, 299, 46, 26, 2.8)), 5 + w); spine_row(a, -52, 270, 9.0, lambda y: 3.2 + 4.0 * math.exp(-((y - 40) / 60) ** 2), horn, 0.8, 0.0, w, ((-50, 2),))
    crown = [growing([(7.6 * math.sin(q), 1, 1.5 + 6.6 * math.cos(q)), (11.4 * math.sin(q), 8, 2.0 + 11.5 * math.cos(q)), ((13 + l * 0.42) * math.sin(q), 8 + 0.62 * l, 2.0 + (12 + l * 0.42) * math.cos(q))], 1.3 + 0.055 * l, horn, a, "muzzle", 4, 7) for q, l in ((q, 30 - 7.0 * abs(q) ** 1.5 - (5 if i % 2 else 0)) for i, q in enumerate(np.linspace(-1.95, 1.95, 11)))]; f.on("muzzle", crown)  # the crown of the lord of the mountains
    f.on("muzzle", [growing([(x * 5.6, -17 + 5 * i, 8.0), (x * 6.8, -13 + 5 * i, 11.0 + i)], 1.5, horn, a, "muzzle", 2, 7) for x in (-1, 1) for i in range(3)], growing([(0, -36, 2.4), (0, -34, 7.4)], 1.6, horn, a, "muzzle", 2, 7)); f.on("mouth", [growing([(x * 2.4 * (i % 2), -30 + 4.4 * i, -10.6), (x * 3.0 * (i % 2), -27 + 4.4 * i, -17.0 - 1.6 * i)], 1.3, horn, a, "mouth", 3, 7) for i in range(6) for x in ((-1, 1) if i % 2 else (1,))])
    band = lambda x, i, u, t: float(i < 3 and (0.40 < t + 0.06 * math.sin(math.pi * u) < 0.66 or 0.74 < t + 0.06 * math.sin(math.pi * u) < 0.82)); fingered_wing(f, a, dict(shoulder=J_(A, "shoulder"), bend=J_(A, "bend"), wrist=J_(A, "wrist"), tips=((200, -26, 158), (190, 38, 144), (154, 86, 132), (104, 104, 122)), root=(10, 26, 113), girth=0.86), (hues[0], hues[1], hues[2], 0xd8ecf4), web, 0.0, 5 + w, band)
    edges = a.rug(-48, 2, 30, team, lift=1.3, seed=w); a.strap(-14, 102, 4, 1.5, hide_, lift=1.8); a.strap(-44, 106, -8, 1.5, hide_, lift=1.8); f.by(lambda P: a.tie(P, ["trunk", "crest0"]), [spike(tuple(p), (0, 0, -1), 0.10, 0.026, m) for e in edges for p in e[1::4]]); S.tack(f, hide_, None, bridle=False); f.on("muzzle", a.head_ring(-25, 0, 0.8, m)); reins(f, a, [a.head(x * 6.2, -25, 0) for x in (-1, 1)], hide_)
    S.wool_legs(f, w, 18); S.fleece(f, w, 0.78, 0.98, 4 + w, 0.035, plated=True); f.skin(["spine", "chest"], place(S.cuirass(m, m), (0, -0.002, -0.02), size=1.03)); S.sleeves(f, team, 0.94, glove=leather(0x54626a)); S.cuffs(f); S.shoulders(f, m, 1.05, 3, m); S.collar(f, r=0.04, long=0.08); S.cape(f, team, 0.62, 0.26, 3 + w); h = S.face(f, (1, 0, 2, 3)[w], 0.22, True); f.on("head", h.add(S.crested(m, w)))
    f.on("handR", held(g, "R", R.flat([tube([(0, 0, -0.70), (0, 0, -0.10), (0, 0, 2.05)], [0.019, 0.024, 0.014], paint(0xc8ccc8, kind="leather", grain=0.3), seg=14), lathe([(0.016, 0.16), (0.085, 0.10), (0.080, 0.09), (0.018, 0.13)], m, 30), tube([(0, 0, 1.98), (0, 0, 2.16), (0, 0, 2.62)], [0.012, 0.036, 0.001], ice[0], seg=6, n=1), tube([(0, 0, 1.92), (0, 0, 2.04)], [0.024, 0.020], m, seg=12), [tube([(0, 0, 1.86), (0.03 * i, 0.08, 1.72), (0.05 * i, 0.22, 1.42)], [(0.005, 0.030), (0.005, 0.045), (0.003, 0.006)], team, seg=8, side=(1, 0, 0)) for i in (-1, 1)]]), 1.15)); f.trail = blade_line(g, "R", 1.60, 2.50, 1.15); f.thrusts = 0.10
    mouth_ = a.head(0, -15, -6.5); cold = kit.burning(0xbfeaff, 5.0); g.steed.spit(tuple(mouth_)); g.bones["load"] = g.steed.bones["load"]; f.on("load", ball(mouth_, 0.070, cold), [tube([mouth_, mouth_ + V((math.cos(q), -0.4, math.sin(q))) * 0.26], [0.014, 0.001], cold, seg=6, n=1) for q in np.linspace(0, TAU, 7)[:-1]])
    f.moves, f.guard = soar(dict(handR=(-0.36, -0.32, 1.24), haftR=(-0.10, -1, 0.10), root=(0, -0.10, 0.10), footL=(0.52, -0.14, 0.44), footR=(-0.52, -0.14, 0.44), stepL=(16, 0, 10), stepR=(16, 0, -10), kneeL=(1.2, -0.7, 0.4), kneeR=(-1.2, -0.7, 0.4), handL=(0.20, -0.36, 1.32), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(8, 0, 0), bite=(5, 0, 0), load=(0, 0, 0)), "lance", dict(hoofFL=(0, 0.30, 0.98), hoofFR=(0, 0.38, 0.90), hoofBL=(0, 1.62, 0.98), hoofBR=(0, 1.72, 0.86)), dict(hoofFL=(0, -0.50, 0.70), hoofFR=(0, -0.38, 0.60), hoofBL=(0, 1.35, 0.90), hoofBR=(0, 1.45, 0.78)), high=0.10, beat=0.85, strike="bite", drop=1.30)
    level(f, 0.62); f.moves["breath"] = exhaled({**f.guard, **f.moves["idle"](0)}, drive=1.7, spine=(-8, 0, 0), handR=(-0.44, -0.32, 1.32), haftR=(-0.30, -0.8, 0.62)); lungs(f, a, (0, -50, 98), 32); held_so(f, (8, -10, -16)); aim_ = dict(handR=(-0.54, -0.20, 1.30), haftR=(-0.22, -1, 0.42), elbowR=(-1, 0.6, 0.1)); f.moves["attack"] = moves.amend(f.moves["attack"], {3: aim_, 4: aim_, 5: aim_})
    off = dict(root=(-1.50, -1.95, -0.76), seat=(0, 0, 0), hips=(-90, 0, -74), spine=(0, 0, 0), head=(-10, 0, -40), handR=(-0.52, 0.04, 1.10), handL=(0.50, 0.04, 1.10), haftR=(-0.30, 0.0, -1), footL=(0.16, -0.36, 0.0), footR=(-0.12, -0.64, 0.0), stepL=(-10, 0, 45), stepR=(-62, 0, -40), kneeL=(0.4, -1, 0), kneeR=(-0.8, -1, 0)); f.moves["die"] = moves.amend(mixed(f.moves["die"], (0.40, 0.64, 2, 3), **off), {2: dict(off, root=(-1.00, -1.10, 1.25), hips=(-30, 0, -40)), 3: dict(off, root=(-1.46, -1.85, -0.74), hips=(-86, 0, -70), wing=(-12, -4, 0)), **{i: dict(wing=(-14, -5, -2), wrist=(16, 4, 16)) for i in (4, 5, 6)}}, 6); return harder(f, 1.6)


frost_dragon.card = dict(team=0x8a97a8, lens=44, look=(0.30, 0, 2.35), close=0, **{"from": (0.2, -9.0, 2.4)}, who=[("a", dict(bite=(20, 0, 0), crane=(0, 0, -10), wing=(34, 12, 4)), 42, (0.0, 0, 0))])
# ---------------------------------------------------------------- the undead's: an old one that was not finished

BONES = (0xc2aa80, 0xb0966a, 0xcab690, 0xa58a62); COLD = 0x9fe8cc
RELIC = dict(body=((284, 66, 1.5, 1.5, 1.5), (240, 70, 2.4, 2.4, 2.4), (200, 76, 3.3, 3.3, 3.3), (160, 84, 4.1, 4.1, 4.1), (122, 92, 5.1, 5.1, 5.1), (84, 99, 6.1, 6.1, 6.1), (50, 104, 7.1, 7.1, 7.1), (22, 107, 7.8, 7.8, 7.8), (-6, 109, 8.1, 8.1, 8.1), (-34, 111, 8.1, 8.1, 8.1), (-58, 115, 7.8, 7.8, 7.8), (-78, 122, 7.3, 7.3, 7.3), (-96, 132, 6.8, 6.8, 6.8), (-112, 141, 6.5, 6.5, 6.5), (-126, 147, 6.2, 6.2, 6.2), (-140, 150, 6.1, 6.1, 6.1)),
             docks=((0, 32, 106), (0, 84, 99), (0, 142, 88), (0, 206, 75), (0, 284, 66)), limbs=[("qf", "elbow", "carpus", 6.0), ("qc", "carpus", "fetlock", 5.0), ("qh", "fetlock", "hoof", 5.0), ("qt", "hip", "stifle", 8.0), ("qg", "stifle", "hock", 6.0), ("qk", "hock", "fetlock2", 5.0), ("qb", "fetlock2", "hoof2", 5.0)],
             J=dict(trunk=(0, -16, 104), saddle=(0, -26, 120), neck=(0, -62, 116), neck2=(0, -102, 136), poll=(0, -142, 150), nose=(0, -216, 140), jaw=(0, -152, 138), tail=(0, 32, 106), elbow=(20, -42, 64), carpus=(19, -54, 34), fetlock=(18.5, -58, 9), hoof=(18.5, -72, 3), hip=(11, 6, 92), stifle=(18, -18, 60), hock=(16, 12, 31), fetlock2=(16.6, 0, 7.4), hoof2=(17, -16, 2.6), shoulder=(12, -48, 122), bend=(52, -22, 150), wrist=(98, -62, 172), tip=(206, -26, 158)),
             head=dict(at=(0, -143, 152), pitch=8, size=1.42, square=2.5, top=((7, 1.0, 6.2, 5.0, 5.6), (-2, 1.0, 8.4, 6.6, 6.4), (-12, 0.4, 7.8, 7.2, 6.0), (-24, -1.0, 5.2, 5.4, 4.8), (-36, -2.0, 3.8, 4.0, 4.0), (-46, -2.8, 3.4, 3.4, 3.4), (-52, -3.6, 2.2, 2.2, 2.8)), jaw=((2, -8.0, 7.0, 3.6, 3.4), (-8, -9.2, 6.8, 3.4, 3.4), (-22, -9.0, 4.6, 2.4, 2.6), (-36, -8.4, 3.5, 2.0, 2.2), (-47, -8.0, 2.8, 2.0, 2.4), (-50.5, -7.6, 1.8, 1.4, 1.6)), lip=((0, -5.0), (-12, -5.4), (-24, -5.8), (-38, -5.4), (-46, -5.8), (-54, -6.2)), low_lip=((0, -6.6), (-12, -7.0), (-24, -7.6), (-38, -7.2), (-46, -7.2), (-54, -7.4)), corner=(-6.0, -6.0), teeth=(4.2, 3.0)))


class Bones(Animal):
    """The same table of measures without flesh: nothing is sculpted but the skull, and everything hangs on a string of vertebrae."""
    def __init__(self, f, A, k, mats): self.f, self.A, self.k, self.mats = f, A, k, mats; self.s = getattr(f.rig, "steed", f.rig); self.segs = self.bones(); self.rnd = random.Random(f.w + 11)
    def bone(self): return self.rnd.choice(self.mats)
    def stiff(self, p, *parts, only=None): W = {b: float(w[0]) for b, w in self.tie(np.array([p], float) * 0.01 * self.k, only).items()}; self.f.by(lambda P: {b: np.full(len(P), w) for b, w in W.items()}, *parts)  # one hard piece at `p`

    def line(self, pts, radii, mat=None, side=None, seg=12, n=5): g = 0.01 * self.k; return tube([V(at_(*p) * g) for p in pts], [tuple(q * g for q in r) if isinstance(r, tuple) else r * g for r in radii], mat or self.bone(), seg=seg, n=n, side=side)

    def shaft(self, a, b, r, ends=1.0):
        """A long bone, thin in the middle, with two knuckles at each end."""
        a, b = at_(*a), at_(*b); r = r * 1.22; d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 1, 0.1)); s /= np.linalg.norm(s); m = self.bone(); at = lambda t: a + (b - a) * t; bend = np.cross(d, s) * r * 0.35
        return [self.line([at(0), at(0.08), at(0.22), at(0.5) + bend, at(0.78), at(0.92), at(1)], [1.1 * r * ends, 1.45 * r * ends, 0.95 * r, 0.78 * r, 0.95 * r, 1.45 * r * ends, 1.1 * r * ends], m, seg=14)] + [ball(V((p + s * x * r * 0.75) * 0.01 * self.k), r * 1.12 * ends * 0.01 * self.k, m) for p in (a, b) for x in (-1, 1)]

    def spine(self, y0, y1, gap=0.86):
        """Vertebrae from tail to skull, with their thorns and side wings, on a cord of dry sinew."""
        R_ = np.array(self.A["body"], float); at = lambda y, c: float(np.interp(-y, -R_[:, 0], R_[:, c])); y = y0; cord = []
        while y > y1:
            r = at(y, 2); long = 1.75 * r + 0.8; c = np.array((0, y, at(y, 1))); d = np.array((0, -2.0, at(y - 1, 1) - at(y + 1, 1))); d /= np.linalg.norm(d); u = np.array((0, d[2], -d[1])) * np.sign(-d[1]); h = r * (2.5 if -70 < y < 20 else 1.5 if y < 90 else 0.9); w = r * (1.2 if -66 < y < 20 else 1.9 if y < 80 else 1.0); m = self.bone(); s = long * gap / 2; back = -d
            parts = [self.line([c - d * s, c - d * s * 0.72, c, c + d * s * 0.72, c + d * s], [r * 0.80, r * 0.92, r * 0.58, r * 0.92, r * 0.80], m, seg=16, n=3), self.line([c + u * r * 0.3, c + u * (r * 0.7 + h * 0.5) + back * h * 0.22, c + u * (r * 0.6 + h) + back * h * 0.55], [(r * 0.55, r * 0.26), (r * 0.42, r * 0.17), (r * 0.36, r * 0.22)], m, side=tuple(d), seg=10)]
            parts += [self.line([c + np.array((x * r * 0.3, 0, 0)), c + np.array((x * w, 0, 0)) + back * r * 0.35 - u * r * 0.15], [(r * 0.40, r * 0.20), (r * 0.26, r * 0.14)], m, side=tuple(d), seg=8, n=2) for x in (-1, 1)]; self.stiff(c, *parts); cord.append(c - u * r * 0.45); y -= long * -d[1]
        self.f.by(self.tie, self.line(cord, [max(0.4, 0.42 * at(p[1], 2)) for p in cord], paint(0x3a2a20, kind="leather", rough=0.8), n=2)); return cord


def bare_skull(M, H):
    """What is left of a dragon's head: sockets, windows in the cheek, the arch behind them, a hollow nose. The brows come last, so that no window cuts them loose."""
    x, y, z = M.T; d = torso(M, H["top"], H["square"]); d = melt(d, limb(M, [(5.6, -24, -4.0), (8.2, -14, -5.0), (9.4, -4, -4.6), (8.8, 5, -1.0)], (1.4, 1.5, 1.5, 1.6)), 1.6)
    for c, r, t in (((8.4, -12.5, 2.6), (6.0, 4.6, 4.0), (0, 0, 16)), ((7.6, -23.5, 0.4), (5.0, 4.6, 2.7), (14, 0, 0)), ((9.0, -1.5, 1.8), (5.0, 3.4, 4.0), None), ((3.6, -44.0, 1.0), (3.0, 3.8, 1.7), (14, 0, 0)), ((3.8, 0.0, 9.0), (2.6, 5.0, 2.6), None)): d = carve(d, egg(M, c, r, t), 0.8)
    d = d - 0.35 * np.exp(-(x / 1.3) ** 2) * smooth(z, 0, 3) * smooth(-y, 8, 14) * np.abs(np.sin(y * 0.9)); under = np.maximum(z - lip(y, H), y - H["corner"][0]); d = carve(d, under, 0.4); row = H["top"]; w = np.interp(-y, [-r[0] for r in row], [r[2] for r in row])
    d = carve(d, np.maximum(np.maximum(z - lip(y, H) - 3.0, x - w * 0.60), y - 4), 0.8); d = melt(d, limb(M, [(1.0, -30, 2.2), (4.6, -20, 5.4), (6.6, -12, 6.8), (7.2, -4, 7.0), (4.4, 2.5, 6.6), (0.6, 3.5, 6.0)], (1.0, 1.5, 1.9, 1.7, 1.5, 1.4)), 1.2); return d + 0.10 * mottle(M, 1.8, 3)


def bare_jaw(M, H): x, y, z = M.T; d = lower_jaw(M, H); row = H["jaw"]; w = np.interp(-y, [-r[0] for r in row], [r[2] for r in row]); d = carve(d, np.maximum(x - w * 0.60, -y - 41), 0.8); return carve(d, egg(M, (6.0, -8.0, -9.2), (3.2, 4.4, 1.7)), 0.5)


def bone_dragon(v):
    """It died of old age, twice."""
    w = "abcd".index(v); k = 2.10; A = RELIC; H = A["head"]; J = {n: tuple(c * 0.01 * k for c in p) for n, p in A["J"].items()}; f = Body(Winged(J)); f.w = w; f.size = 0.92; f.lamps = 2.0; f.blood = None; g = f.rig; tail_bones(f, A, k, (130, 100, 74, 54)); fine = kit.fine
    mats = [paint(h, kind="bone", rough=0.86, grain=0.75) for h in BONES]; a = Bones(f, A, k, mats); dry = paint(0x4a3426, kind="leather", rough=0.85); at = lambda y: float(np.interp(-y, [-q[0] for q in A["body"]], [q[1] for q in A["body"]])); cord = a.spine(282, -140)
    wide, deep_ = (lambda y: float(np.interp(y, (-64, -44, -20, 6, 20), (13, 21.5, 23.5, 19, 11)))), (lambda y: float(np.interp(y, (-64, -44, -20, 6, 20), (25, 41, 41, 30, 14)))); ys = np.linspace(-62, 16, 12)
    for i, y in enumerate(ys):  # ribs: the first eight meet the breastbone, the others end in the air, three are broken
        for x in (-1, 1):
            h, z, o = wide(y), at(y), deep_(y); P = [(x * 2.4, y, z - 1), (x * h * 0.72, y + 2.0, z - 0.02 * o), (x * h, y + 4.5, z - 0.36 * o), (x * h * 0.86, y + 3.5, z - 0.74 * o), (x * h * 0.30, y - 2.0, z - 1.02 * o)]; R_ = [(2.1, 1.2), (2.3, 1.2), (2.2, 1.1), (1.8, 1.0), (1.2, 0.8)]; n = 3 if (i, x) in ((3, 1), (7, -1), (9, 1)) else 4 if i > 7 else 5; a.stiff((0, y, z), a.line(P[:n], R_[:n], side=(0, 1, 0), seg=10), only=["trunk"])
    f.on("trunk", a.line([(0, -66, at(-66) - 27), (0, -52, at(-52) - 39), (0, -34, at(-34) - 43), (0, -16, at(-16) - 40)], [(1.6, 1.6), (2.6, 1.8), (3.0, 1.6), (1.6, 1.0)], side=(1, 0, 0)), [a.line([(x * wide(y) * 0.98, y + 4, at(y) - 0.4 * deep_(y)), (x * wide(y + 8) * 1.0, y + 12, at(y + 8) - 0.46 * deep_(y + 8))], [0.5, 0.35], dry, seg=6, n=2) for x in (-1, 1) for y in ys[1:9:2]])
    for s, x in (("L", 1), ("R", -1)):
        p = lambda *q: (x * q[0], q[1], q[2]); f.on("trunk", a.line([p(7, -30, 121), p(12, -42, 112), p(15, -52, 99)], [(5.0, 0.9), (3.4, 1.1), (2.2, 1.9)], side=(0, 1, 0.4)), a.shaft(p(15, -53, 98), p(20, -42, 65), 2.5), a.line([p(5, -10, 112), p(9, 6, 108), p(8, 26, 106)], [(3.0, 1.0), (4.6, 1.3), (2.4, 0.9)], side=(0, 0, 1)), a.line([p(9, 8, 98), p(7, 22, 88), p(4, 30, 82)], [2.4, 1.5, 1.2]), a.line([p(9, 2, 98), p(6, -8, 84), p(1, -14, 78)], [2.2, 1.4, 1.2]), ball(a.at(x * 10, 5, 95), 0.036 * k, mats[1]))
        f.on(f"qf{s}", a.shaft(p(20.6, -43, 63), p(19.4, -54, 35), 1.9), a.line([p(19.0, -37, 67), p(18.6, -41, 60), p(17.6, -50, 36)], [1.6, 1.5, 0.9])); f.on(f"qc{s}", [ball(a.at(x * (19 + q), -54 - abs(q) * 0.3, 32.5), 0.017 * k, a.bone()) for q in (-2.2, 0, 2.2)], [a.shaft(p(19 + 0.6 * q, -54, 31), p(18.5 + 1.1 * q, -59, 9), 1.0) for q in (-2.6, 0, 2.6)])
        f.on(f"qt{s}", a.shaft(p(11, 5, 93), p(18, -18, 61), 3.0)); f.on(f"qg{s}", a.shaft(p(18, -17, 59), p(16.2, 11, 32), 2.3), a.line([p(20.0, -15, 57), p(19.2, 0, 44), p(17.8, 11, 33)], [1.2, 0.7, 1.0]), ball(a.at(x * 18.2, -20.5, 61), 0.018 * k, mats[2])); f.on(f"qk{s}", a.line([p(16, 17, 34), p(16, 13, 31)], [1.6, 2.2]), [a.shaft(p(16 + 0.7 * q, 11, 30), p(16.6 + 1.2 * q, 0, 8), 1.2) for q in (-2.6, 0, 2.6)])
        for bone_, (bx, by), toes in (("qh", (18.5, -59), ((-7.0, -11.0), (0, -14.0), (7.0, -11.0))), ("qb", (16.6, 0), ((-7.0, -13.0), (0, -17.0), (7.2, -13.0)))): f.on(bone_ + s, [[a.shaft(p(bx + 0.42 * q, by, 7.6), p(bx + 0.72 * q, by + 0.52 * l, 5.4), 1.15), a.shaft(p(bx + 0.72 * q, by + 0.54 * l, 5.2), p(bx + q, by + l, 3.0), 0.95), a.line([p(bx + q, by + l, 3.2), p(bx + 1.1 * q, by + l - 5, 3.4), p(bx + 1.15 * q, by + l - 9.5, 0.4)], [1.5, 1.2, 0.1], paint(0x3a3128, kind="bone", rough=0.6))] for q, l in toes])
    S_ = H["size"]; own = lambda Q: np.array([out_of_head(q, H) for q in Q]) * 0.01 * k; tint = lambda Q: linear(BONES[w % 4])[None] * (1 + 0.18 * mottle(Q, 7, 1) + 0.12 * mottle(Q, 2.2, 2))[:, None]; mat = paint(0xffffff, kind="bone", rough=0.86, grain=0.75, tint=True)
    for bone_, shape, lo, hi, key in (("muzzle", bare_skull, (-13, -58, -9), (13, 14, 14), "top"), ("mouth", bare_jaw, (-10, -56, -15), (10, 9, -3), "jaw")): P, F, _ = sculpt(lambda P, q=shape: q(mirror(P), H), lo, hi, 0.36 if fine else 0.7, ("relic 2", CUT, repr(H), key)); f.on(bone_, solid(own(P), F, mat, tint=np.clip(tint(P), 0, 1)))
    rnd = random.Random(w + 5); ivory = paint(0xd2c090, kind="bone", rough=0.6)
    for up, bone_ in ((True, "muzzle"), (False, "mouth")): row = H["top" if up else "jaw"]; half = lambda y: float(np.interp(-y, [-q[0] for q in row], [q[2] for q in row])) * (0.84 if up else 0.80); P, F = bristling(None, *[((x * half(y), y, float(lip(y, H, not up))), (x * 0.10, -0.05, -1 if up else 1), (0, 1, 0), rnd.choice((2.0, 3.2, 4.2, 5.2)) * (1 if up else 0.75), rnd.uniform(0.85, 1.1)) for x in (-1, 1) for y in np.arange(-10, -50, -3.1) if rnd.random() > 0.16]); f.on(bone_, solid(own(P), F, ivory))
    horn = paint(0x4a4034, kind="bone", rough=0.7); f.on("muzzle", growing([(7.0, 3, 6.5), (11.5, 12, 11.5), (15.0, 27, 12.0), (15.0, 42, 6.0), (13.5, 52, 6.5)], 3.6, horn, a, "muzzle", 10), growing([(-7.0, 3, 6.5), (-11.5, 12, 11.5), (-13.5, 20, 12.4)], 3.6, horn, a, "muzzle", 5), [growing([(x * 8.8, 3, z), (x * 12.0, 10, z - 1), (x * 13.0, 19, z + 1)], q, horn, a, "muzzle", 4) for x in (-1, 1) for z, q in ((1.5, 1.7), (-3.5, 1.4))])
    glow, core = kit.burning(COLD, 1.6), kit.burning(0x8ff0c0, 3.0); f.on("muzzle", [ball(a.head(x * 5.4, -12.0, 2.4), 0.020 * k * S_, core) for x in (-1, 1)])
    zc = at(-34) - 23; f.on("trunk", ball(a.at(0, -36, zc), (0.050 * k, 0.090 * k, 0.055 * k), core), [a.line([(8 * math.cos(q), -48, zc + 6 * math.sin(q)), (9 * math.cos(q + 0.7), -34, zc + 9 * math.sin(q + 0.7)), (7 * math.cos(q + 1.5), -12, zc + 4 + 7 * math.sin(q + 1.5)), (3 * math.cos(q + 2.2), 10 + 4 * i % 9, zc + 11)], [1.0, 3.6, 2.2, 0.1], glow, seg=10) for i, q in enumerate(np.linspace(0, TAU, 7)[:-1])])  # corpse light, slow as smoke
    dyed = lambda x, i, u, t: float(np.clip(1.4 * (0.9 - abs(t - 0.52) / 0.30), 0, 1)) if i in (0, 1, 2) else 0.0; fingered_wing(f, a, dict(shoulder=J_(A, "shoulder"), bend=J_(A, "bend"), wrist=J_(A, "wrist"), tips=((206, -26, 158), (196, 40, 142), (160, 88, 130), (108, 104, 122)), root=(8, 26, 112), girth=0.92), (0x4a3c2e, 0x5e4c3a, 0x8a7458, 0x2a2018), 0x7a6248, 0.92, 7 + w, dyed, bone_hue=BONES[(w + 1) % 4], flesh_=False, horn=0x3a3128)
    n, m = (70, 44) if fine else (44, 28)  # a royal pall lies over the ribs; the moths had it first
    P, T_, M_ = [], [], []
    for i in range(n + 1):
        y = -56 + 66 * i / n
        for j in range(m + 1): q = (j / m * 2 - 1) * 1.72; h, z, o = wide(y) + 2.6, at(y) + 7.5, deep_(y); drop = max(0.0, abs(q) - 1.1); fold = 1.1 * math.sin(1.5 * y * 0.35 + 2 * q) * abs(q); P.append((math.copysign(h * math.sin(min(abs(q), 1.45)) ** 0.8 + fold * 0.5, q) if q else 0.0, y + fold, z - 0.42 * o * (1 - math.cos(min(abs(q), 1.5))) - 22 * drop))
    P = np.array(P); nz = mottle(P, 9, 21 + w) + 0.5 * mottle(P, 3.5, 22); i, j = np.divmod(np.arange(len(P)), m + 1); open_ = np.maximum(nz - 1.05, 5 * (np.abs(j / m * 2 - 1) + 0.10 * nz - 0.94 + 0.16 * (0.5 + 0.5 * np.sin(i * 0.9 + 3 * np.sin(i * 0.37)))))
    P, nz = list(P), list(nz); F = cut([(q, q + 1, q + m + 2, q + m + 1) for i in range(n) for q in range(i * (m + 1), i * (m + 1) + m)], open_, (P, nz)); P, nz = np.array(P), np.array(nz); o = solid(P * 0.01 * k, F, paint(0xffffff, tint=True, mark=True), tint=np.tile(linear(0x7a705c), (len(P), 1)), mark=np.repeat(np.clip(0.86 + 0.25 * nz, 0.3, 1)[:, None], 3, 1)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.006 * k; f.on("trunk", o)
    mouth_ = a.head(0, -17, -7.0); g.spit(tuple(mouth_)); f.on("load", ball(mouth_, 0.080, core), [tube([mouth_, mouth_ + V((math.cos(q), -0.4, math.sin(q))) * 0.28], [0.016, 0.001], core, seg=6, n=1) for q in np.linspace(0, TAU, 8)[:-1]])
    f.moves, f.guard = moves.fly(dict(bite=(9, 0, 0), load=(0, 0, 0), crane=(4, 0, 6), hoofFL=(0, 0.34, 0.96), hoofFR=(0, 0.46, 0.84), hoofBL=(0, 1.62, 1.00), hoofBR=(0, 1.74, 0.86)), high=0.10, beat=0.85, strike="bite", drop=1.60); level(f, 0.52); f.moves["breath"] = exhaled({**f.guard, **f.moves["idle"](0)}, drive=1.4); lungs(f, a, (0, -36, 86), 34); held_so(f, (-16, 8, 14)); return harder(f, 1.6)


bone_dragon.card = dict(team=0x6a5a78, lens=44, look=(0.30, 0, 2.45), close=0, **{"from": (0.2, -9.0, 2.5)}, who=[("a", dict(bite=(22, 0, 0), crane=(0, 0, -10), wing=(34, 12, 4)), 42, (0.0, 0, 0))])
# ---------------------------------------------------------------- the water elves': it brings its own sea

SWELL = ((-78, 132, 9.4), (-56, 129, 10.2), (-38, 117, 11.4), (-27, 96, 13.0), (-21, 70, 15.2), (-15, 42, 18.0), (-6, 14, 20.5), (8, -12, 20.5), (22, -26, 19.5), (34, -14, 19.0), (42, 8, 18.5), (54, 28, 18.0), (69, 36, 17.0), (84, 28, 16.0), (94, 6, 14.6), (103, -16, 13.4), (113, -18, 12.6), (122, -2, 11.8), (133, 14, 10.8), (145, 18, 9.6), (156, 8, 8.4), (164, -9, 7.4), (174, -12, 6.4), (184, 3, 5.6), (195, 24, 4.4), (204, 46, 3.4), (209, 62, 2.4))  # the line of its back from the skull to the tail; what lies below 0 is under the ground
BREAKS = ((6, 7), (9, 10), (14, 15), (17, 18), (20, 21), (22, 23))  # where it goes through the ground
JOINTS = (7, 9, 11, 13, 15, 17, 19, 21, 23, 26)
SEA = dict(clean=True, body=tuple((y, z, r * 0.92, r, r) for y, z, r in SWELL[::-1]), throat=(-36, 106, 11, 12, (0, -0.8, 0.5)), bars=0.24, bold=0.2, docks=(), limbs=(), straps=(),
           J=dict(trunk=(0, -6, 14), saddle=(0, -6, 30), neck=(0, -14, 42), neck2=(0, -29, 100), poll=(0, -78, 132), nose=(0, -154, 122), jaw=(0, -87, 121), tail=(0, 8, -12), elbow=(8, -4, 10), carpus=(8, -4, 7), fetlock=(8, -4, 4), hoof=(8, -4, 1), hip=(8, 0, 10), stifle=(8, 0, 7), hock=(8, 0, 5), fetlock2=(8, 0, 3), hoof2=(8, 0, 1), shoulder=(14, -8, 36), bend=(33, -8, 42), wrist=(48, -20, 38), tip=(100, -30, 20)),
           head=dict(at=(0, -79, 133), pitch=9, size=1.42, square=2.3, reach=30, box=((-26, -164, 92), (26, -62, 172)), top=((5, 0, 7.0, 6.4, 7.4), (-6, 0.2, 8.4, 7.2, 7.6), (-15, -0.2, 7.2, 6.8, 6.6), (-26, -1.6, 5.2, 5.0, 5.4), (-37, -2.6, 4.2, 4.0, 4.8), (-47, -3.0, 4.3, 3.8, 4.4), (-53, -4.0, 2.9, 2.6, 3.2)), jaw=((2, -8.0, 5.8, 4.0, 3.8), (-8, -9.6, 6.4, 4.0, 4.4), (-20, -9.6, 5.0, 3.2, 3.8), (-34, -9.0, 3.9, 2.6, 3.0), (-46, -8.4, 3.8, 2.4, 2.8), (-51, -8.0, 2.4, 1.7, 1.8)),
                     lip=((0, -5.6), (-10, -5.4), (-20, -6.8), (-32, -6.6), (-44, -7.0), (-55, -7.2)), low_lip=((0, -5.8), (-10, -5.6), (-20, -7.0), (-32, -6.8), (-44, -7.2), (-55, -7.4)), corner=(-6.0, -5.6), cheek=(((5.6, -4, -2.0), (4.0, 6.8, 6.2)),), brow=((((3.2, -23, 5.4), (5.8, -17, 7.0), (7.2, -11, 7.2), (7.4, -3, 7.0)), (0.9, 1.7, 2.0, 1.2)), (((5.8, -10, 0.6), (5.8, -16, -1.8), (4.8, -28, -3.0), (4.0, -42, -3.4)), (1.0, 1.0, 0.8, 0.5))), hollow=(((6.2, -22, 0.8), (1.5, 5.0, 2.2)),), eye=(6.2, -14.0, 3.7, 1.60), nostril=(2.6, -48.0, -0.6, 0.85), teeth=(3.6, 2.5), rough=0.8, iris=0xc8f070, flush=0x2f7a84))
SEA["segs"] = {"trunk": [((0, 8, -12), (0, -6, 14), 20), ((0, -6, 14), (0, -14, 42), 18)], "crest0": [((0, -14, 42), (0, -21, 70), 15), ((0, -21, 70), (0, -29, 100), 13)], "crest1": [((0, -29, 100), (0, -40, 119), 11.5), ((0, -40, 119), (0, -78, 132), 10.5)], "muzzle": [((0, -79, 133), (0, -150, 121), 11)], **{f"dock{i}": [((0, *SWELL[j][:2]), (0, *SWELL[j + 1][:2]), SWELL[j][2]) for j in range(a, b)] for i, (a, b) in enumerate(zip(JOINTS, JOINTS[1:]))}}


class Swimmer(Coiled):
    """A long body that goes in and out of the ground. Behind the chest it keeps to its place in the ground while a wave runs down it: `coil` = (how far the wave has run, how high and how far aside in centimetres), `drape` = (how much of its height it has lost, 0 to 1). The bones "foam0" and so on lie on the ground where it breaks through."""
    flies = False
    def __init__(self, J, k):
        self.rows = np.array([(0, y, z) for y, z, _ in SWELL]) * 0.01 * k; super().__init__(J, [(0, *SWELL[j][:2]) for j in JOINTS], k); of = lambda j: "trunk" if j <= JOINTS[0] else next(f"dock{i}" for i, (a, b) in enumerate(zip(JOINTS, JOINTS[1:])) if a < j <= b); self.cuts = [(of(a), self.rows[a], of(b), self.rows[b]) for a, b in BREAKS]
        for i, (_, p, _, q) in enumerate(self.cuts): x = p + (q - p) * p[2] / (p[2] - q[2]); self.bones[f"foam{i}"] = (None, x, x + (0, 0, 0.1))

    def solve(self, c):
        own = {n: self.bones.pop(n) for n in [n for n in self.bones if n.startswith("foam")]}; out = Winged.solve(self, {**R.STAND, **c}); self.bones.update(own); (t, up, side), flat = c.get("coil", (0, 0, 0)), c.get("drape", (0, 0, 0))[0]; M, at = out["trunk"]; m = 0.01 * self.k; P = []
        for i, j in enumerate(JOINTS): p = self.rows[j]; w = 0.45 ** i; e = min(1, 0.5 * i); q = p * (1, 1, 1 - flat * (p[2] > 0)); P.append(w * (at + M @ (p - self.bones["trunk"][1])) + (1 - w) * q + e * m * np.array((side * math.sin(TAU * t - 0.8 * i), 0, up * (1 - flat) * math.sin(TAU * t - 1.1 * i))))
        for i, n in enumerate(self.row): a, b = self.bones[n][1:]; out[n] = (R.swing(b - a, P[i + 1] - P[i]), P[i])
        n = self.row[-1]; out[n] = (R.turn(yaw=2.4 * side * (1 - flat) * math.sin(TAU * t - 2.6), roll=1.6 * side * (1 - flat) * math.sin(TAU * t - 2.0)) @ out[n][0], out[n][1])  # the fin at its end beats
        place = lambda b, p: out[b][1] + out[b][0] @ (p - self.bones[b][1])
        for i, (a, p, b, q) in enumerate(self.cuts): p, q = place(a, p), place(b, q); d = p[2] - q[2]; x = p + (q - p) * min(1.6, max(-0.6, p[2] / d if abs(d) > 1e-3 else 0.5)); x[2] = 0.0; out[f"foam{i}"] = (np.eye(3), x)
        return out


def sunk(o):
    """Nothing of it is seen below the ground."""
    for m in o.data.materials:
        if m.get("sunk"): continue
        m["sunk"] = 1; N, L = m.node_tree.nodes, m.node_tree.links; end = next(n for n in N if n.type == "OUTPUT_MATERIAL"); was = end.inputs[0].links[0].from_socket; g, x, c, clear, mix_ = (N.new(f"ShaderNode{n}") for n in ("NewGeometry", "SeparateXYZ", "Math", "BsdfTransparent", "MixShader")); c.operation = "GREATER_THAN"; c.inputs[1].default_value = 0.0045; L.new(g.outputs["Position"], x.inputs[0]); L.new(x.outputs[2], c.inputs[0]); L.new(c.outputs[0], mix_.inputs[0]); L.new(clear.outputs[0], mix_.inputs[1]); L.new(was, mix_.inputs[2]); L.new(mix_.outputs[0], end.inputs[0])


def beads(spots, mat):
    """Many small drops in one mesh: (point, radius)."""
    q = [(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)) for a in (0.02, 0.8, 1.57, 2.34, 3.12) for b in np.linspace(0, TAU, 7)[:-1]]; U = np.array(q); F = np.array([(r * 6 + c, (r + 1) * 6 + c, (r + 1) * 6 + (c + 1) % 6, r * 6 + (c + 1) % 6) for r in range(4) for c in range(6)]); return solid(np.vstack([np.array(p) + U * r for p, r in spots]), np.vstack([F + 30 * i for i in range(len(spots))]), mat)


def froth(at, r, seed):
    """Water that wells up round a body: a dark wet ring, a collar of foam, drops."""
    rnd = random.Random(seed); c = V(at); n = 72; water, foam = paint(0x2c5f70, kind="wet"), paint(0xd4e4e4, kind="skin", rough=0.55); wob = lambda q: 0.10 * math.sin(3 * q + seed) + 0.07 * math.sin(7 * q + 2 * seed) + 0.03 * math.sin(17 * q); spot = lambda q, s, z: tuple(c + V((r * s * (1 + wob(q)) * math.cos(q), r * 1.18 * s * (1 + wob(q)) * math.sin(q), z)))
    P = [spot(TAU * i / n, s, z + (0.020 * math.sin(5 * TAU * i / n + j) if 1 < j < 5 else 0)) for j, (s, z) in enumerate(((0.01, 0.03), (0.78, 0.03), (0.98, 0.080), (1.14, 0.045), (1.34, 0.030), (1.52, 0.010))) for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)]  # closed in the middle, for when the body leaves it
    lace = [(q, abs(rnd.gauss(0, 0.055)) + 0.97 + 0.40 * (rnd.random() < 0.22), rnd.random()) for q in (rnd.uniform(0, TAU) for _ in range(int(2600 * r)))]
    return [solid(np.array(P), F, water), beads([(spot(q, s, 0.052 + 0.05 * u * (s < 1.1) - 0.03 * (s > 1.25)), 0.007 + 0.020 * u ** 3) for q, s, u in lace if math.sin(5 * q + seed) + math.sin(11 * q) > -0.9], foam), beads([(spot(rnd.uniform(0, TAU), rnd.uniform(0.98, 1.30), rnd.uniform(0.10, 0.36)), rnd.uniform(0.007, 0.018)) for _ in range(int(60 * r) + 6)], foam)]


def sea_drake(v):
    """Long, finned and blue-black. It came up the river as a hatchling and stayed for the fish."""
    from deep import webbing; from rivers import pearl, silver; w = "abcd".index(v); k = 2.10; A = SEA; J = {n: tuple(c * 0.01 for c in p) for n, p in A["J"].items()}; f = Body(Swimmer(J, k)); f.w = w; f.size = 0.95; g = f.rig; R_ = [np.array((0, y, z)) for y, z, _ in SWELL]
    hues, web = (((0x15242f, 0x2a4e5e, 0x9ab4a6, 0x070d14), 0x3f8a92), ((0x1c1f36, 0x3c4a72, 0xa8b0b8, 0x0a0b18), 0x5f7ab4))[w % 2]
    def shape(M): d = torso(M, A["body"], 2.1); n = A["throat"]; q = np.exp(-(((M[:, 1] - n[0]) / n[2]) ** 2 + ((M[:, 2] - n[1]) / n[3]) ** 2)); return belly_plates(folds(d, M, n[4], 5.0, 0.6, q), M, A, 11.0, 1.1, 2.0)
    a = Animal(f, A, shape, hues, None, w, k, "seadragon", 0.034, 0.62); ray, horn = paint(hues[0], kind="skin", rough=0.5, grain=0.5), paint(0x8f8a74, kind="bone", rough=0.5); g_ = 0.01 * k
    def ridge(j0, j1, tall, bones, n, hexes):
        """A sail along the back between two points of the line."""
        u = np.linspace(j0, j1, n); at = lambda c: np.interp(u, range(len(SWELL)), [q[c] for q in SWELL]); Y, Z, r = at(0), at(1), at(2); d = np.stack([np.gradient(Y), np.gradient(Z)], 1); d /= -np.linalg.norm(d, axis=1, keepdims=True); up = np.stack([d[:, 1], -d[:, 0]], 1); t = np.linspace(0, 1, n); h = tall * np.sin(math.pi * np.clip(0.10 + 0.86 * t, 0, 1)) ** 0.7
        roots = [(0, (y + q[0] * s * 0.88) * g_, (z + q[1] * s * 0.88) * g_) for y, z, q, s in zip(Y, Z, up, r)]; tips = [(0, (y + q[0] * (s + l) - e[0] * l * 0.55) * g_, (z + q[1] * (s + l) - e[1] * l * 0.55) * g_) for y, z, q, s, l, e in zip(Y, Z, up, r, h, d)]; webbing(f, roots, tips, bones, ray, hexes, 0.012 * k)
    ridge(0.6, 6.4, 27, ["trunk", "crest0", "crest1"], 14, None); ridge(9.8, 14.4, 21, ["dock1", "dock2", "dock3"], 10, (hues[0], web)); ridge(17.6, 20.5, 14, ["dock5", "dock6"], 7, (hues[0], web)); end = R_[-1]
    for x in (-1, 1): webbing(f, [(0, *(R_[24] + (end - R_[24]) * t)[1:] * g_) for t in np.linspace(0, 1, 7)], [tuple((end + (x * q, y, z)) * g_) for q, y, z in ((20, -4, -14), (34, 0, -2), (44, 6, 12), (46, 14, 26), (38, 20, 32), (22, 18, 26), (5, 10, 14))], ["dock8"], ray, (hues[0], web) if x > 0 else (hues[0], web), 0.012 * k)
    band = lambda x, i, u, t: float(i < 3 and 0.42 < t + 0.05 * math.sin(math.pi * u) < 0.70); fingered_wing(f, a, dict(shoulder=J_(A, "shoulder"), bend=J_(A, "bend"), wrist=J_(A, "wrist"), tips=((100, -30, 20), (104, 8, 16), (88, 36, 15), (62, 44, 18)), root=(17, 10, 22), girth=1.1), (hues[0], hues[1], hues[2], 0x9fd8d0), web, 0.0, 5 + w, band, horn=0x8f8a74)
    for x in (-1, 1):  # ears of fin, open like a fan
        webbing(f, [a.head(x * (6.6 - 0.10 * (i - 3) ** 2), 1.0 + 0.10 * (i - 3) ** 2, 6.4 - 2.2 * i) for i in range(8)], [a.head(x * (7.0 + 0.62 * l), 2 + 0.80 * l, 6.4 - 2.2 * i + l * math.sin(0.95 - 0.29 * i)) for i, l in enumerate((11, 17, 21, 22, 20, 16, 12, 8))], ["muzzle"], ray, (hues[0], web), 0.010 * k); f.on("muzzle", growing([(x * 3.4, -2, 7.2), (x * 5.4, 6, 12.5), (x * 5.8, 18, 15.5), (x * 4.8, 32, 15.0)], 2.3, horn, a, "muzzle", 7), [tube([a.head(x * 3.4, -49, -4.4), a.head(x * 8.0, -53, -9), a.head(x * 10.0, -48, -17), a.head(x * 9.0, -40, -25)], [0.020, 0.015, 0.010, 0.002], ray, seg=8, n=5)]); f.on("mouth", [tube([a.head(x * 3.0, -40 + 11 * i, -11.5), a.head(x * 4.6, -39 + 11 * i, -18), a.head(x * 4.4, -34 + 11 * i, -25)], [0.016, 0.011, 0.002], ray, seg=8, n=5) for i in range(3)])
    m, team = silver(), paint(TEAM); a.strap(-24, 84, -78, 3.4, team, ["crest0", "trunk", "crest1"], lift=1.2, thick=1.0); [a.strap(-24 + 1.0 * s, 84 + 5.2 * s, -78, 0.8, m, ["crest0", "trunk", "crest1"], lift=1.7, thick=1.0) for s in (-1, 1)]; ring_ = a.ring(-24, 84, -78, 29, (0, TAU), 2.2); f.by(lambda P: a.tie(P, ["crest0", "trunk", "crest1"]), [ball(a.at(*p), 0.021 * k if i % 2 else 0.013 * k, pearl(0xe4e2dc) if i % 2 else m) for i, p in enumerate(ring_[:-1])])
    mouth_ = a.head(0, -25, -6.5); g.spit(tuple(mouth_)); jet = kit.burning(0xbff4ff, 4.0); f.on("load", ball(mouth_, 0.085, jet), [ball(mouth_ + V((0.12 * math.cos(q), -0.10 - 0.05 * (i % 3), 0.12 * math.sin(q))), 0.022, jet) for i, q in enumerate(np.linspace(0, TAU, 10)[:-1])])
    [sunk(o) for o, *_ in f.ties if o.type == "MESH"]
    for i, (p, q) in enumerate(BREAKS): f.on(f"foam{i}", froth(tuple(g.bones[f"foam{i}"][1]), 0.0118 * k * (SWELL[p][2] + SWELL[q][2]) / 2, 3 * i + w))
    rest_ = f.guard = resting(crane=(4, 0, 8), bite=(6, 0, 0), wing=(4, 0, 0), coil=(0, 4, 3)); row_ = lambda t, big: dict(wing=(4 + 16 * big * wave(t), 10 * big * wave(t, 0.14), 14 * big * wave(t, 0.27)), wrist=(-14 * big * math.sin(TAU * t), 0, 10 * big * max(0, math.sin(TAU * t))))
    def still(t): return {**rest_, **row_(t, 0.5), "coil": (t, 4, 3), "trunk": (0.02 * wave(t, 0.3), 0, 0.05 * wave(t)), "tilt": (2 * wave(t, 0.2), 0, 2.5 * wave(t, 0.4)), "crane": (4 + 3 * wave(t, 0.3), 0, 8 + 5 * wave(t, 0.15)), "nod": (3 * wave(t, 0.5), 0, 0), "bite": (6 + 3 * wave(t, 0.5), 0, 0)}
    def swim(t): return {**rest_, **row_(t, 1.2), "coil": (t, 15, 9), "trunk": (0, 0, 0.10 * wave(t)), "tilt": (9 + 7 * wave(t, 0.25), 0, 2 * wave(t)), "crane": (2 - 7 * wave(t, 0.30), 0, 3 * wave(t, 0.5)), "nod": (-4 + 4 * wave(t, 0.4), 0, 0)}
    bite = moves.keys(rest_, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.06, -0.06), tilt=(-6, 0, 0), crane=(-12, 0, 8), wing=(18, 8, 8))), (2 / 8, dict(trunk=("+", 0, 0.12, 0.16), tilt=(-14, 0, 0), crane=(-26, 0, 6), nod=(10, 0, 0), bite=(26, 0, 0), wing=(34, 18, 14), coil=(0.2, 8, 3))), (3 / 8, dict(trunk=("+", 0, -0.06, 0.20), tilt=(4, 0, 0), crane=(-8, 0, 2), nod=(-12, 0, 0), bite=(50, 0, 0), wing=(20, 4, 4), coil=(0.35, 9, 4))), (4 / 8, dict(trunk=("+", 0, -0.44, 0.03), tilt=(7, 0, 2), crane=(0, 0, 12), nod=(-24, 0, 5), bite=(48, 0, 0), wing=(-6, -6, -8), coil=(0.5, 8, 4))),
                      (5 / 8, dict(trunk=("+", 0, -0.48, -0.02), tilt=(10, 4, -1), crane=(5, 0, 8), nod=(-8, 12, 0), bite=(5, 0, 0), wing=(-8, -6, -6), coil=(0.6, 6, 5))), (6 / 8, dict(trunk=("+", 0, -0.14, 0.02), tilt=(10, 0, 0), crane=(8, 0, 12), nod=(0, -12, 0), coil=(0.75, 5, 4))), (7 / 8, dict(trunk=("+", 0, -0.04, 0), coil=(0.88, 4, 3))), (1, dict(coil=(1, 4, 3))))
    breath = exhaled(rest_, 0.6, 0.8, (5, 3), 1.2); lungs(f, a, (0, -22, 70), 30, "crest0")
    hurt = moves.keys(rest_, (0, dict(trunk=("+", 0.04, 0.10, -0.04), tilt=(-12, 8, 6), crane=(-22, 0, 16), nod=(-8, 8, 0), bite=(34, 0, 0), wing=(30, 20, 20), coil=(0.3, 11, 7))), (1 / 3, dict(trunk=("+", 0.02, 0.08, -0.10), tilt=(4, -5, 0), crane=(12, 0, 6), bite=(14, 0, 0), coil=(0.5, 8, 5))), (2 / 3, dict(trunk=("+", 0, 0.02, -0.03), coil=(0.8, 5, 3))), (1, dict(coil=(1, 4, 3))))
    lies = dict(trunk=(0.10, 0.10, -0.03), tilt=(78, 0, 26), crane=(-36, 0, 34), nod=(-32, 24, 0), bite=(16, 0, 0), wing=(-6, -4, -8), wrist=(24, 6, 10), bank=(0, 0, -66), coil=(0.15, 5, 3), drape=(0.92, 0, 0)); fall = moves.keys(rest_, (0, dict(trunk=("+", 0, 0.08, 0.10), tilt=(-14, 0, 0), crane=(-28, 0, 14), bite=(40, 0, 0), wing=(40, 24, 20), coil=(0.2, 12, 6))), (1 / 6, dict(trunk=("+", 0.02, 0.06, 0.06), tilt=(6, 0, 10), crane=(-6, 0, 22), bite=(28, 0, 0), wing=(30, 20, 10), coil=(0.3, 10, 6))), (2 / 6, {**lies, "tilt": (38, 0, 18), "crane": (-10, 0, 26), "trunk": (0.05, 0.05, -0.02), "wing": (24, 14, 8), "bank": (0, 0, -30), "drape": (0.3, 0, 0)}), (3 / 6, lies), (4 / 6, {**lies, "crane": (-40, 0, 34)}), (5 / 6, lies), (1, lies))
    f.moves = dict(idle=still, walk=swim, attack=bite, hit=hurt, die=fall, breath=breath); return f


sea_drake.card = dict(team=0x2f7a8a, lens=52, look=(0.55, 0, 1.75), close=0, **{"from": (0.2, -9.0, 2.1)}, who=[("a", dict(bite=(22, 0, 0), crane=(0, 0, -10), wing=(16, 6, 0)), 42, (0.0, 0, 0))])
UNITS = (chained_dragon, sun_serpent, frost_dragon, bone_dragon, sea_drake)
