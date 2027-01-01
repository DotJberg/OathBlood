"""Long hair for the cards. Every strand is rooted in the scalp, runs over the skull and behind the ears, and its length lies on whatever the fighter wears.
In centimetres of the head (see heads.py): the eyes at height 0, the face towards -Y. outfit.tresses() decides who gets which style."""
import math, zlib
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import heads, kit
from kit import hair_paint, strands_object, paint, TEAM
from gear import leather, tube

SKULL = ((0, 0.8, 3.3), (7.65, 9.6, 8.4)), ((0, -0.6, -3.5), (6.3, 7.6, 7.0)), ((0, 1.6, -12), (5.6, 5.9, 13.0))  # head, the back of the jaw, neck
STYLES = ("open", "braid", "half", "front", "short")


def style_of(length, wide):
    """Which style the fighter being built wears: the three on a card never share one."""
    if length < 0.17: return "short"
    _, unit, place = kit.cast or ("", "", 0); n = zlib.crc32(unit.encode()) + place
    return ("tail", "braid")[n % 2] if wide < 0.6 else STYLES[n % (5 if length < 0.36 else 4)]


def plaits(): return not kit.fine or not kit.cast or (zlib.crc32(kit.cast[1].encode()) // 7 + kit.cast[2]) % 2 == 0  # the small braids before the ears: on every second one


def out_of(P, gap, hold):
    """Pushes points out of the head until they lie `gap` above it; `hold` (0 to 1) also draws them down to it."""
    for i, (c, r) in enumerate(SKULL):
        q = P - np.array(c); r = np.array(r); k = np.linalg.norm(q / r, axis=1); g = q / (r * r); s = np.linalg.norm(g, axis=1); d = k * (k - 1) / np.maximum(s, 1e-6); n = g / np.maximum(s, 1e-6)[:, None]
        P = P + n * (np.maximum(gap - d, 0) - (np.clip(d - gap, 0, 1.5) * hold if i == 0 else 0))[:, None]
    q = P - np.sign(P[:, :1]) * np.array((7.4, 0, 0)) - np.array((0, 1.0, -0.6)); r = np.array((2.2, 2.5, 2.9)); k = np.linalg.norm(q / r, axis=1)[:, None]  # round the ear
    return P + np.where(k < 1, q * (1 / np.maximum(k, 0.3) - 1), 0) * (0.2, 0.8, 0.8)


def comb(h, style, low, count, seed, wild=0.0, long=None):
    """The strands, from the root to the height `low`, still without the body under them. Also: which of them fall in front of a shoulder, on which side. `long`: how low those beside the neck reach."""
    rnd = np.random.default_rng(seed); Vt, F = h.V, h.F; k = heads.scalp_area(Vt, h.f["hairline"]) * ((Vt[:, 2] > 2.2) | (Vt[:, 1] > 3.6)) * (np.abs(Vt[:, 0]) < 7.9)
    area = np.linalg.norm(np.cross(Vt[F[:, 1]] - Vt[F[:, 0]], Vt[F[:, 2]] - Vt[F[:, 0]]), axis=1) * k[F].mean(1); w = rnd.dirichlet((1, 1, 1), count)[:, :, None]; P = (Vt[F[rnd.choice(len(F), count, p=area / area.sum())]] * w).sum(1).astype(float)
    root = P.copy(); depth = np.clip((root[:, 2] + 5) / 17, 0, 1) * 0.75 + rnd.uniform(0, 0.25, count); side = 1 if seed % 2 else -1; gather = np.zeros(count, bool); knot = np.array((0, 10.6, 2.0) if style == "half" else (0, 9.0, -4.2))
    if style in ("tail", "braid"): gather[:] = True
    if style == "half": gather = root[:, 2] + rnd.normal(0, 1.1, count) > 4.6 - 0.25 * np.abs(root[:, 0])  # no seam where the gathered hair ends
    if h.f["her"] and h.f["ears"] == "long": gather &= (np.abs(root[:, 0]) < 5.2) | (root[:, 1] > 3.0) | (rnd.random(count) < 0.12)  # some of it is left beside the neck
    front = np.where((style == "front") & (root[:, 0] * side > 1.0), side, 0); beside = (np.isin(style, ("open", "half")) | (bool(h.f["her"]) & (style != "short") & (style != "front"))) & ~gather & (np.abs(root[:, 0]) > 5.2) & (rnd.random(count) < np.where(style in ("open", "half"), 0.6, 0.9)); front = np.where(beside, np.sign(root[:, 0]).astype(int), front); aim = knot + rnd.normal(0, 0.42, (count, 3)) * (1, 1, 0.6); part = 1.6 * side
    path = [P]; tied = ~gather; was = np.zeros(count)
    for i in range(80):
        x, y, z = P.T; back = np.clip((5.5 - y) / 6, 0, 1); D = np.stack([np.sign(root[:, 0] - part) * 0.30 * back * (z > 5), back + 0.12, -np.clip((y + 1.5) / 6, 0.05, 1.3)], 1)
        fall = np.clip((1.5 - z) / 5, 0, 1) * (y > 2.5); D[:, 0] += fall * np.sign(x) * (0.10 * np.clip(np.abs(x) / 4, 0, 1) - 0.12 * np.clip(np.abs(x) - 9.5, 0, 3)); D[:, 1] += fall * 0.055 * (9.6 - y); D[:, 2] -= fall
        m = (front != 0) & (z < 0); D[m] = np.stack([(front[m] * (6.2 + 3.0 * depth[m] - beside[m] * (2.4 * np.exp(-((z[m] + 12) / 4.5) ** 2) + 1.2 * np.clip((-17 - z[m]) / 8, 0, 1))) - x[m]) * np.where(beside[m], 0.16, 0.10), (np.where(beside[m], -1.2 + (10.5 * np.exp(-((z[m] + 9) / 5) ** 4) if h.f["her"] else 2.0 * np.exp(-((z[m] + 11) / 4) ** 2)), -3.4) - 3.0 * depth[m] - y[m]) * np.where(beside[m] & bool(h.f["her"]), 0.30, 0.085), -np.ones(m.sum())], 1)
        m = gather & ~tied; to = aim - P; far = np.linalg.norm(to, axis=1); over = np.clip((y[m] + 1) / 5, 0, 1)[:, None]; D[m] = D[m] * (1 - over) + (to[m] / np.maximum(far[m], 1e-6)[:, None] + (0, 0.25, 0)) * over; tied = tied | (far < 0.9)
        m = gather & tied; D[m] = np.stack([(aim[m, 0] * (1.6 if style != "half" else 3.2) - x[m]) * 0.12, (9.9 + aim[m, 1] - knot[1] - y[m]) * 0.10, -np.ones(m.sum())], 1)
        step = 0.8 * D / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); was += 0.8; Q = P + step; grown = np.clip(was / 9, 0, 1)
        P = out_of(Q, 0.12 + (0.25 + 2.5 * depth) * grown * np.where(gather & ~tied, 0.35, 1), np.where(z > -1, 0.6, 0) * (1 - fall)); path.append(P)
        if (P[:, 2] < (low if long is None else min(low, long)) - 6).all(): break
    S = np.stack(path, 1); n, m = S.shape[:2]
    # locks: strands draw together towards the lock's middle, and swing with it
    from scipy.spatial import cKDTree
    lead = rnd.choice(count, count // 85, replace=False); mid = S[:, min(m - 1, 26)] * (1, 1, 0.3) + root * 0.15; own = lead[cKDTree(mid[lead]).query(mid)[1]]; t = np.clip(np.arange(m) / 40, 0, 1)[None, :, None]
    S = S + (S[own] + (S - S[own]) * 0.38 - S) * t ** 1.2 * (0.80 - 0.4 * wild); phase, amp = rnd.uniform(0, 6.28, count)[own][:, None], (0.30 + 0.5 * wild) * rnd.uniform(0.5, 1.3, count)[own][:, None]; s = np.arange(m)[None] * 0.8
    S[:, :, 0] += amp * np.sin(s * 0.42 + phase) * t[:, :, 0]; S[:, :, 1] += 0.6 * amp * np.cos(s * 0.42 + phase) * t[:, :, 0]
    loose = rnd.random(count) < 0.025 + 0.06 * wild; S += np.where(loose, 1.0, 0.10)[:, None, None] * rnd.normal(0, 1, (count, 3))[:, None] * (0.5 + 0.8 * wild) * t ** 1.5
    # each strand ends at its own height
    end = np.where(beside & (long is not None), long, low) + rnd.normal(0, 1.1 + wild, count)[own] + (rnd.uniform(-0.6, 1.8, count) if style == "short" else np.where(beside, 11, 5.5) * rnd.random(count) ** np.where(beside, 1.5, 2.2) - 0.6)  # it thins out towards the ends
    first = np.where((S[:, :, 2] < end[:, None]).any(1), (S[:, :, 2] < end[:, None]).argmax(1), m - 1).astype(float); K = 26; T = np.linspace(0, 1, K)[None] * first[:, None]; a = np.minimum(T.astype(int), m - 2); u = (T - a)[:, :, None]; i = np.arange(n)[:, None]
    return S[i, a] * (1 - u) + S[i, a + 1] * u, front, knot, side


class Bed:
    """How far the clothes stand out behind and before, as two maps of heights: hair lies on them."""
    def __init__(self, body, X, parts):
        keep = {"chest", "neck", "spine", "pelvis", "deltL", "deltR", "armL", "armR"}; verts, faces, at = [], [], 0
        for o, a, b in parts:
            if o.type != "MESH" or not len(o.data.polygons): continue
            P = X[a:b]; w = body.weights_of(o, P[::max(1, len(P) // 40)])
            if sum(float(v.mean()) for b_, v in w.items() if b_ in keep or b_.startswith("cape")) < 0.6: continue
            verts += P.tolist(); faces += [tuple(at + i for i in p.vertices) for p in o.data.polygons]; at += len(P)
        self.xs = np.arange(-0.30, 0.301, 0.006); z = body.rig.bones["neck"][1][2]; self.zs = np.arange(z - 0.45, z + 0.09, 0.006); tree = BVHTree.FromPolygons(verts, faces) if faces else None
        def look(way): return np.array([[(lambda hit: hit[0].y if hit and hit[0] else np.nan)(tree.ray_cast(V((x, way, z_)), V((0, -way, 0)), abs(way) + 0.03)) if tree else np.nan for z_ in self.zs] for x in self.xs])
        self.back, self.front = look(1.0), look(-1.0); mid = np.nanmedian(np.where(np.abs(self.xs)[:, None] < 0.12, self.back, np.nan), 0) if tree else 0; self.back = np.where(self.back > mid + 0.055, np.nan, self.back)  # not over a quiver

    def at(self, grid, P):
        i = np.clip((P[..., 0] - self.xs[0]) / 0.006, 0, len(self.xs) - 1.001); j = np.clip((P[..., 2] - self.zs[0]) / 0.006, 0, len(self.zs) - 1.001); return np.where(P[..., 2] > self.zs[-1], np.nan, grid[np.rint(i).astype(int), np.rint(j).astype(int)])

    def lay(self, S, front, gap):
        """Lifts strands (count, points, 3) out of the clothes, `gap` above them, and lets the bend run up the strand."""
        for turn in range(5):
            b, f = self.at(self.back, S), self.at(self.front, S); rest = np.clip((self.zs[-1] - 0.115 - S[..., 2]) / 0.09, 0, 1); d = f - gap - S[..., 1]; up = np.where(front[:, None] == 0, np.maximum(b + gap - S[..., 1], 0), np.where(d > 0, d * rest, d)); up = np.nan_to_num(up)  # what falls in front comes to rest on the chest
            if turn < 4:
                for _ in range(8): m = up.copy(); m[:, 1:-1] = (up[:, :-2] + 2 * up[:, 1:-1] + up[:, 2:]) / 4; up = np.where(np.abs(m) > np.abs(up), m, up)
            S[..., 1] += up
        return S


def braid(f, h, hex, pts, over, seed=0, r=1.45):
    """One thick braid along `pts`, bound in the side's colour, with a tuft of loose ends. `over`: the side of the chest it lies on, 0 for the back."""
    hue = hair_paint(hex, root=0.75); d = np.array(pts[-1], float) - pts[-2]; d /= np.linalg.norm(d); q_ = np.clip(np.random.default_rng(seed).normal(0, 1, (260, 3)), -1.6, 1.6); thin = r / 1.45
    loose = h.add(strands_object([[np.array(pts[-1]) - d * 0.8 + q * 0.42 * thin * (1 + 0.9 * math.sin(2.6 * t) * (1 - 0.6 * t)) + d * (0.8 + 3.6 * t * (0.8 + 0.07 * q[0])) for t in np.linspace(0, 1, 26)] for q in q_], hue, 0.040))
    knot = h.add(tube([np.array(pts[-1]) - d * 0.7, np.array(pts[-1]) + d * 0.7], [1.05 * thin, 1.0 * thin], paint(TEAM), seg=14)); o = h.plait(hex, pts, r=r, twist=2.5 * thin, seed=seed)
    return tie(f, h, [o, loose, knot], {o.name: (np.full(len(o.data.curves), over), None), loose.name: None, knot.name: None})  # the ends go where the end of the braid goes


def tie(f, h, hair, beds):
    """The top goes with the head, what lies on shoulders and back stays there."""
    top, end = h.at[2] - 5.5 * h.size, f.rig.bones["neck"][1][2] - 0.035
    def weigh(P): t = np.clip((top - P[:, 2]) / (top - end), 0, 1); t = t * t * (3 - 2 * t); return {"head": (1 - t) ** 2, "neck": 2 * t * (1 - t), "chest": t * t}
    f.by(weigh, *hair); f.manes.update(beds)


def mane(f, h, hex, length, seed=0, wide=1.0, wild=0.0, style=None, over=None):
    """Grows the hair on head `h` and ties it to the fighter. `over`: a braid hangs over a shoulder, or down the back."""
    style = style or style_of(length, wide); low = -9.5 if style == "short" else 1.0 - 1.12 * length / h.size
    S, front, knot, side = comb(h, style, low if style != "braid" else -4.0, 15000 if style != "short" else 12000, seed + 11, wild, low); hair = h.add(strands_object(S, hair_paint(hex, root=0.75), 0.040))
    tie(f, h, [hair], {hair.name: (front, 0.004 + 0.012 * np.random.default_rng(seed).random(len(S))[:, None])})
    if style == "braid":
        over = seed % 3 == 0 if over is None else over; x = side * 6.0; pts = [(0, 8.6, -4.4), (0, 9.4, -7), (0.2, 9.9, -12), (0.4, 10.6, (low - 16) / 2), (0.2, 11.0, low - 4)] if not over else [(0, 8.6, -4.4), (side * 3.4, 7.4, -7.5), (x, 4.0, -12), (x * 1.15, -2.0, -16), (x * 1.05, -8.5, -21), (x * 0.95, -9.8, low - 4)]
        braid(f, h, hex, pts, side if over else 0, seed)
    if style in ("tail", "braid", "half"):
        r = 1.25 if style != "half" else 1.0; y = knot + (0, 0.1 if style != "half" else 0.4, -0.5 if style != "braid" else 0.9); band = h.add(tube([y + np.array((r * 1.15 * math.cos(q), r * math.sin(q), 0.12 * math.sin(2 * q))) for q in np.linspace(0, 6.283, 24)], [(0.30, 0.55)] * 24, leather(0x4a3020), seg=8, n=1, side=(0, 0, 1))); f.on("head", band)


def under_hood(f, h, hex, seed=0):
    """A woman's braid that comes out of a hood beside the jaw and lies on her chest."""
    x = 1 if seed % 2 else -1; braid(f, h, hex, [(x * 4.9, -4.6, -4.0), (x * 4.7, -7.0, -8.5), (x * 4.8, -9.6, -13.0), (x * 5.2, -11.0, -19.0), (x * 5.0, -11.5, -27.0)], x, seed, 1.15)
