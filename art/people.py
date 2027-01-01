"""Heads with their eyes, hair and beards, and hands, as objects in the scene. The shapes come from heads.py."""
from kit import *
import kit, heads, clay
from heads import EYE_R

HEAD = 0.0130  # one centimetre of a real head: a seventh of the height with a helmet on, as in life


def normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros((len(V), 3))
    for i in range(3): np.add.at(N, F[:, i], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


class Head:
    """`at` is the point between the eyes' height and the middle of the skull. Everything about it is in centimetres.
    `mark(points)` gives 0 to 1: skin painted in the side's colour."""
    made = []  # every head since it was last emptied: a card looks at the leader's (sheet.frame)

    def __init__(self, f, at, size=HEAD, shape=heads.head_shape, tint=heads.head_tint, box=((-15, -13, -19), (15, 12, 13)), eyes=True, mark=None, rough=0.0):
        if kit.fine and shape is heads.head_shape and not f["tuck"]: f = {**(heads.someone(f, *kit.cast) if kit.cast and kit.cast[0] in heads.KIN else f), "flesh": 1.0}  # only near by: the board keeps its faces
        if kit.fine and shape is heads.head_shape and kit.cast: f = {**f, **heads.MEND.get(tuple(kit.cast[1:]), {})}
        self.f, self.at, self.size, self.parts = f, np.array(at, float), size, []; Head.made.append(self)
        lo, hi = box
        if f.get("stoop"): hi = (hi[0], hi[1] + 10 * f["stoop"], hi[2])
        if f.get("ears") == "round": lo, hi = (-10, *lo[1:]), (10, *hi[1:])
        self.EYE = EYE = np.array(f["eye_at"]); self.V, self.F, C = clay.sculpt(lambda P: shape(P, f), lo, hi, 0.16 if kit.fine else 0.34, (shape.__name__, {k: v for k, v in f.items() if k != "paint"}, "paint" if f.get("paint") else ""), lambda V: tint(V, f))
        if kit.fine and kit.live_skin and "skin" in f: base = heads.linear(f["skin"]); C = np.maximum(base + (C - base) * 1.35, C * 0.35)  # blood, shade and freckles speak louder on a card
        self.N = normals(self.V, self.F)
        more = {"tint": C, **({"mark": np.repeat(mark(self.V)[:, None], 3, 1)} if mark else {})}
        self.skin = self.add(solid(self.V, self.F, paint(0xffffff, kind="skin", tint=True, mark=bool(mark), grain=rough), **more))
        if eyes:
            for x in (-1, 1):
                V_, F_, C_ = heads.eyeball(f, 96 if kit.fine else 40); a = math.radians(2 * x)  # eyes that rest on something near
                V_ = V_ @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
                self.add(solid(V_ + EYE * (x, 1, 1), F_, tint_paint(0.30), tint=C_))

    def add(self, o, *more):
        """Takes a part made in centimetres of the head, or several, and puts it in its place."""
        if more: return [self.add(x) for x in (o, *more)]
        for x in flat([o]):
            if x.get("room"): self.press(*x["room"])
        ties = []
        for x in flat([o]):
            if x.type == "MESH":
                if (self.f.get("wide", 1) != 1 or self.f.get("long", 1) != 1) and not x.get("fits"): P = np.empty(len(x.data.vertices) * 3, np.float32); x.data.vertices.foreach_get("co", P); x.data.vertices.foreach_set("co", self.stretch(P.reshape(-1, 3)).ravel())
                x.data.transform(Matrix.Translation(V(self.at)) @ Matrix.Scale(self.size, 4))
                for m in x.modifiers:
                    for name in ("width", "thickness"):
                        if hasattr(m, name): setattr(m, name, getattr(m, name) * self.size)
            else:
                P = np.empty(len(x.data.points) * 3, np.float32); x.data.points.foreach_get("position", P); x.data.points.foreach_set("position", (self.stretch(P.reshape(-1, 3)) * self.size + self.at).astype(np.float32).ravel())
                R = np.empty(len(x.data.points), np.float32); x.data.points.foreach_get("radius", R); x.data.points.foreach_set("radius", R * self.size)
            self.parts.append(x)
            if x.get("strap") is not None: import headgear; ties.append(self.add(headgear.strap(self, x["strap"])))
        return [o, ties] if ties else o

    def press(self, rx, ry, cy, low, high, top):
        """Hair lies flat under a hat or a band: between the heights `low` and `high` nothing stands out further than the oval (rx, ry) round (0, cy), nothing rises above `top`. A hat says so itself, in o["room"]; put it on after the hair."""
        for o in [x for x in self.parts if x.type == "CURVES"]:
            pts = o.data.points; P = np.empty(len(pts) * 3, np.float32); pts.foreach_get("position", P); Q = (P.reshape(-1, 3) - self.at) / self.size; far = np.hypot(Q[:, 0] / rx / self.f.get("wide", 1), (Q[:, 1] - cy) / ry)
            if kit.fine and high > 90: far = far / np.sqrt(np.maximum(1 - (np.clip(np.minimum(Q[:, 2], top) - 4.2, 0, 7.5) / 7.7) ** 2, 0.05))  # under a crown the oval closes towards the top
            w = np.clip((Q[:, 2] - low) / 0.8 + 1, 0, 1) * np.clip((high - Q[:, 2]) / 0.8 + 1, 0, 1); k = 1 + (np.minimum(1, 1 / np.maximum(far, 1e-6)) - 1) * w
            Q[:, 0] *= k; Q[:, 1] = cy + (Q[:, 1] - cy) * k; Q[:, 2] += (np.minimum(Q[:, 2], top) - Q[:, 2]) * w; pts.foreach_set("position", (Q * self.size + self.at).astype(np.float32).ravel())

    def stretch(self, P):
        """Makes the face wider or longer below the eyes, with all that sits on it."""
        w, l = self.f.get("wide", 1), self.f.get("long", 1); P = P.copy(); P[:, 0] *= w + (1 - w) * np.clip((-11 - P[:, 2]) / 6, 0, 1); P[:, 2] += (l - 1) * np.clip(P[:, 2], -10, 0); return P

    def grow(self, mat, count, length, where, flow, **k):
        if not kit.fine: count = count // 3; k["thick"] = k.get("thick", 0.05) * 1.8; k["steps"] = 5
        return self.add(fur((self.V, self.N, self.F), mat, count, length, flow=flow, where=where, **{"thick": 0.05, **k}))

    # ---- hair, in styles that fit any face
    def brows(self, hex, heavy=1.0, seed=1):
        s = self.f.get("snarl", 0); line = lambda x: np.interp(x, [0.6, 2.6, 4.4, 5.9], [0.70 - 0.75 * s, 1.35 - 0.45 * s, 1.60 + 0.30 * s, 0.5 + 0.8 * s]); half = lambda x: np.interp(x, [0.6, 1.2, 3.5, 5.9], [0.34, 0.50, 0.36, 0.08]) * heavy
        if self.f["her"] and self.f["flesh"]: heavy, old = 0.62 * heavy, line; line = lambda x: old(x) + np.interp(x, [0.6, 2.6, 4.4, 5.9], [0.50, 0.46, 0.58, 0.40])  # thinner, and set higher
        def where(p, n):
            x = np.abs(p[:, 0]); return np.clip((half(x) - np.abs(p[:, 2] - line(x))) * 4 + 0.5, 0, 1) * (x > 1.15) * (x < 5.9) * (p[:, 1] < -4)
        def flow(p):
            x = np.abs(p[:, 0]); return np.stack([np.sign(p[:, 0]) * np.clip(x - 0.4, 0.2, 1), 0.25 * (x > 3), np.interp(x, [0.6, 1.6, 3.5, 5.5], [1.1, 0.45, 0.0, -0.5])], 1)
        self.grow(hair_paint(hex), int(2600 * heavy), 0.85 * heavy ** 0.5, where, flow, lift=0.22, stiff=0.1, thick=0.028, seed=seed)

    def plait(self, hex, pts, r=0.62, twist=1.15, seed=0):
        """A braid along a line of points: three locks that pass over each other. `twist`: centimetres a lock needs to cross over."""
        rnd = np.random.default_rng(seed); path = np.array([p[:] for p in spline([tuple(p) for p in pts], 14)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; n, k = (330, 90) if kit.fine else (60, 30); t = np.linspace(0, s[-1], k)
        C = np.stack([np.interp(t, s, path[:, i]) for i in range(3)], 1); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); u = np.cross(d, (0.0, -1.0, 0.15)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(d, u); thin = np.interp(t / s[-1], [0, 0.12, 1], [0.8, 1.0, 0.7])[:, None] * r; S = []
        for i in range(n):
            q = 2 * math.pi * (t / (3 * twist) / 1.0 + (i % 3) / 3); a, b = rnd.uniform(0, 6.283), 0.50 * rnd.uniform(0, 1) ** 0.5
            S.append(C + thin * (u * (np.sin(q) * 0.85 + b * math.cos(a))[:, None] + v * (np.sin(2 * q) * 0.42 + b * math.sin(a))[:, None]))
        return self.add(strands_object(np.array(S), hair_paint(hex), 0.045 if kit.fine else 0.12))

    def lashes(self, hex=0x1c1210):
        if not kit.fine: return
        S = []; f = self.f; EYE = self.EYE; rnd = np.random.default_rng(3); r = EYE_R * f["eye"] + 0.16
        for x in (-1, 1):
            for s in np.linspace(-0.62, 0.95, 60):
                for upper in (True, False):
                    if not upper and rnd.random() < 0.88: continue
                    P = EYE + np.array([[math.sin(s), -math.cos(s), 0]]) * r; _, _, top, low = heads.eye_angles(P.astype(np.float32), f)
                    a = float((top if upper else low)[0]); d = np.array((math.sin(s) * math.cos(a), -math.cos(s) * math.cos(a), math.sin(a)))
                    l = (0.75 if upper else 0.35) * rnd.uniform(0.7, 1.1) * (0.6 + 0.4 * min(1, s + 0.8)); out = d + np.array((0.35 * s + rnd.normal(0, 0.08), 0, 0.05 if upper else -0.5))
                    S.append([(EYE + d * r + out * l * t + np.array((0, 0, 0.55 if upper else -0.1)) * l * t * t) * (x, 1, 1) for t in np.linspace(0, 1, 5)])
        self.add(strands_object(S, hair_paint(hex), 0.014))

    def shaved(self):
        """The short hairs of a chin that saw a razor some days ago; only near by."""
        if kit.fine and self.f.get("stubble", 0) > 0.2: self.grow(hair_paint(self.f["stubble_hex"]), int(16000 * self.f["stubble"]), 0.30, lambda p, n: heads.beard_soft(heads.warp(p, self.f) if self.f["flesh"] else p) ** 1.5, lambda p: np.tile((0.0, -0.3, -1.0), (len(p), 1)), lift=0.55, thick=0.017, seed=8, steps=3)

    def beard(self, hex, length=3.0, cheeks=1.0, chin=1.6, moustache=True, curl=0.10, count=46000, seed=2, clump=0.55, only=None):
        """`length` in centimetres; `chin` makes it longer there. With `only`=lip, a moustache alone."""
        rest = lambda p: heads.warp(p, self.f) if self.f["flesh"] else p  # the beard is laid out on the face as it was built
        over = lambda p: (p[:, 2] > -6.2) & (np.abs(p[:, 0]) < 3.3) & (p[:, 1] < -7)
        def where(p, n):
            p = rest(p); k = heads.beard_area(p, thin=True)
            if only == "lip": k = k * over(p)
            if only == "chin": k = k * (np.abs(p[:, 0]) < 3.4) * (p[:, 1] < -6)
            if not moustache: k = k * ~over(p)
            return k * np.where(over(p), 2.2, 1) / 2.2
        def size(p):
            p = rest(p); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
            short = 1 - np.clip((x - 2.6) / 1.4, 0, 1) * np.interp(heads.beard_depth(p), [-1, 0, 2.6], [0.92, 0.80, 0])  # the hairs along the edge are the shortest
            return np.where(over(p), 0.42 + 0.10 * x, short * np.interp(z, [-13, -9.5, -6, -1], [0.8 * chin, chin, min(0.62, 0.35 + cheeks), 0.32 * cheeks]))
        def flow(p):
            p = rest(p); x, y, z = p.T; lip = over(p)
            return np.stack([np.where(lip, np.sign(x) * (0.55 + 0.35 * np.abs(x)) * (np.clip(np.abs(x) / 0.8, 0.05, 1) if self.f["flesh"] else 1), x * 0.05), np.where(lip, 0.05, -0.22), np.where(lip, -0.62, -1.0)], 1)
        S = self.grow(hair_paint(hex), count, length, where, flow, size=size, lift=0.16 if only == "lip" else 0.26, curl=curl, clump=clump, group=30, stiff=0.55, thick=0.026, seed=seed, steps=8)
        if self.f["flesh"] and moustache and only is None: self.beard(hex, min(length, 3.2), only="lip", count=9000, clump=0.3, seed=seed + 20)  # no bare skin under the nose
        return S

    def hair(self, hex, length=3.0, line=None, under=None, seed=4, count=22000, back=(0, 1, -0.55), curl=0.05, clump=0.45, lift=0.22, parted=0.0, sides=(0.45, -1)):
        """`under` is the height of a helmet's rim: no hair grows above it. `sides`: which way it lies beside the face, back and up."""
        def where(p, n):
            k = heads.scalp_area(p, line or self.f["hairline"]); ears = np.exp(-(((np.abs(p[:, 0]) - 7.6) / 1.2) ** 2 + ((p[:, 1] - 1.0) / 2.0) ** 2 + ((p[:, 2] + 1.0) / 2.8) ** 2) * 1.2)
            k = k * (1 - np.clip(ears * 2, 0, 1)) * (np.abs(p[:, 0]) < 7.9); return k * (p[:, 2] < under) if under is not None else k
        def flow(p):
            top = np.clip((p[:, 2] - 6) / 4, 0, 1)[:, None]; away = np.stack([np.sign(p[:, 0] - parted) * 0.7, 0 * p[:, 0] + 0.7, 0 * p[:, 0]], 1)
            down = np.stack([p[:, 0] * 0.03, 0 * p[:, 0] + sides[0], 0 * p[:, 0] + sides[1]], 1); return (np.array(back) if not parted else away) * top + down * (1 - top)
        return self.grow(hair_paint(hex), count, length, where, flow, lift=lift, stiff=0.6, curl=curl, clump=clump, group=40, thick=0.036, seed=seed, steps=8)


# ---------------------------------------------------------------- headgear, in centimetres of the head

def helm(kind="spangen", metal=None, trim=None, nasal=False, rim=3.5, seed=0):
    """A riveted helmet that sits on the brow, not on the eyes, with room for a hood of mail under it."""
    metal = metal or paint(0xaab4c2, metal=True); trim = trim or metal; parts = []
    if kit.fine: import headgear; return headgear.helm(kind, metal, trim, nasal, rim, seed)
    rx, ry, cy = 8.6, 10.5, 0.5
    ring = lambda k, z, n=72: [V((math.cos(q) * rx * k, cy + math.sin(q) * ry * k, z + 0.55 * math.sin(q) ** 2 * (1 if math.sin(q) < 0 else -1.6) * (z < rim + 2))) for q in (2 * math.pi * j / n for j in range(n))]
    profile = [(1.0, 0), (1.0, 1.2), (0.985, 3.0), (0.93, 5.2), (0.80, 7.6), (0.58, 9.7), (0.30, 11.2), (0.08, 12.1), (0.01, 12.3)]
    if kind == "kettle": rim += 1.3; profile = [(1.0, 0), (1.0, 1.2), (0.98, 3.4), (0.90, 5.8), (0.74, 7.9), (0.48, 9.4), (0.2, 10.1), (0.01, 10.2)]
    rows = spline(profile, 5); shell = loft([ring(k, rim + z) for k, z in rows], metal); parts.append(shell); shell["room"] = (rx - 0.5, ry - 0.6, cy, rim, 99, 11.0)
    at = lambda q, k, z, out=0.0: V((math.cos(q) * (rx * k + out), cy + math.sin(q) * (ry * k + out), rim + z))
    if kind == "kettle":
        brim = loft([ring(1.0, rim + 0.9), ring(1.16, rim + 0.35), ring(1.34, rim - 0.75), ring(1.36, rim - 0.85), ring(1.345, rim - 1.0), ring(1.15, rim + 0.05), ring(0.99, rim + 0.5)], metal); parts.append(brim)
        parts.append(tube([v for v in ring(1.36, rim - 0.88)] + ring(1.36, rim - 0.88)[:1], [0.28] * 73, trim, seg=8, n=1, side=(0, 0, 1)))
    band = loft([ring(1.0, rim - 0.1), ring(1.035, rim - 0.1), ring(1.045, rim + 0.4), ring(1.045, rim + 1.5), ring(1.035, rim + 1.9), ring(1.0, rim + 1.95)], trim); parts.append(band)
    if kind != "kettle":
        for i in range(4):  # four ribs to the top
            q = i * math.pi / 2 - math.pi / 2
            parts.append(tube([at(q, k, z, 0.12) for k, z in rows[6:-3]], [(1.0 * max(0.35, k), 0.22) for k, z in rows[6:-3]], trim, seg=10, n=1, side=(-math.sin(q), math.cos(q), 0)))
        parts.append(ball(V((0, cy, rim + 12.4)), (0.75, 0.75, 0.6), trim))
    for i in range(20):
        q = 2 * math.pi * (i + 0.5) / 20; parts.append(ball(at(q, 1.045, 0.95 + 0.55 * math.sin(q) ** 2 * (1 if math.sin(q) < 0 else -1.6), 0.02), 0.27, metal))
    if nasal: parts.append(tube([(0, -10.75, rim + 1.0), (0, -11.5, rim - 1.6), (0, -12.2, rim - 4.2), (0, -12.7, rim - 6.0)], [(1.0, 0.25), (0.72, 0.24), (0.85, 0.24), (1.15, 0.24)], trim, seg=12, side=(1, 0, 0)))
    return parts


def over_face(d, P, on, back=0.0):
    """The hood `d` laid over the face `on` (a head's measures), so that the skin runs on under its rim and nothing has to be pressed; `back` takes it further back and down, for cloth, which shows every spot of skin. Only near by."""
    if not (kit.fine and on): return d
    y, z = P[:, 1], P[:, 2]; return clay.melt(d, heads.head_shape(P.astype(np.float32), on) - 0.42 - 0.1 * back + 2 * np.maximum(y - back, 0) + 2 * np.maximum(-11.5 - 1.5 * back - z, 0) + 2 * np.maximum(z - 7, 0), 1.0)


def measures(on): return {k: v for k, v in on.items() if k != "paint"} if kit.fine and on else 0


def coif(mat, face=(5.75, 7.9), low=-24, width=15.5, loose=False, on=None):
    """A hood of mail that leaves the face free and lies on the shoulders; `loose` is a cloth one with a tail and deep folds."""
    from clay import egg, limb, melt, carve, sculpt
    def shape(P, solid_=False):
        M = clay.mirror(P)
        d = melt(egg(M, (0, 0.8, 3.0), (8.1, 9.9, 8.7)), egg(M, (0, -2.6, -5.5), (7.0, 6.6, 6.8)), 2.5)
        d = melt(d, egg(M, (6.6, 1.3, -1.2), (2.6, 3.8, 4.4)), 1.5)
        d = melt(d, limb(M, [(0, 1.5, -6), (0, 2.2, -15)], (7.0, 9.4)), 3.0)
        d = melt(d, egg(M, (0, 2.4, -20.5), (width, 9.6, 6.8)), 6.0)
        if loose:
            d = melt(melt(d, egg(M, (0, -0.6, 2.6), (9.5, 11.6, 10.2)), 2.0), limb(M, [(0, 6, 8), (0, 13, 7.5), (0, 16.5, 1), (0, 16.5, -8)], (6.0, 3.6, 2.4, 1.0)), 4.0); d = melt(d, egg(M, (0, 0.5, -11), (9.6, 9.0, 4.0)), 3.0)
            d = d + 0.42 * np.sin(P[:, 1] * 0.55 + np.abs(P[:, 0]) * 0.35 + P[:, 2] * 0.8 + 0.6 * np.sin(P[:, 0] * 0.4)) * np.clip((P[:, 1] + 6) / 6, 0, 1) * np.clip((10 - P[:, 2]) / 6, 0.2, 1)
        folds = (0.28 + 0.4 * loose) * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 9 + P[:, 2] * 0.35) * np.clip((-P[:, 2] - 9) / 5, 0, 1); d = d + folds
        d = over_face(d, P, on); d = np.maximum(d, -(d + 0.75))
        hole = np.maximum(egg(M, (0, -8.5, -3.6), (face[0], 60, face[1])), M[:, 1] + 1.0); d = carve(d, hole, 0.5)
        return np.maximum(d, low + 1.2 * np.cos(np.arctan2(P[:, 0], -P[:, 1]) * 2) - P[:, 2])
    V_, F_, _ = sculpt(shape, (-18, -14, -27), (18, 14 + 6 * loose, 14), 0.26 if kit.fine else 0.5, ("coif", face, low, width, loose, *([measures(on)] if kit.fine and on else [])))
    q = np.arctan2(V_[:, 0], -V_[:, 1]); r = np.interp(V_[:, 2], [-24, -18, -12, 8, 12], [13, 11, 7.5, 9, 3])
    along = V_[:, 2] - np.clip(np.hypot(V_[:, 0], V_[:, 1]) - 8, 0, 20) * 0.8
    return solid(V_, F_, mat, weave=np.stack([q * r, along, along * 0], 1) * HEAD)
