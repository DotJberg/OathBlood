"""One slope from the neck over the shoulder into the arm. Coats, vests, collars and sleeves are cut as separate pieces; before
they are tied to the bones this moves them all onto one body, melted together at the armpit, so nothing looks like a jointed doll.

`Yoke` knows two shapes: the cut (a barrel, and a tube for each arm) and the body. A point keeps its height above the cloth: what lay
1 cm over the coat lies 1 cm over it afterwards."""
import math
import numpy as np
from scipy.spatial import cKDTree
from clay import limb, melt, curve, slope

ROWS = ((0.95, 0.178, 0.140), (1.04, 0.180, 0.142), (1.16, 0.205, 0.154), (1.30, 0.215, 0.148), (1.385, 0.188, 0.120), (1.44, 0.102, 0.090), (1.452, 0.075, 0.066), (1.458, 0.0, 0.0))
step = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
unit = lambda v: v / np.linalg.norm(v)


class Yoke:
    seam, inner = -0.012, np.array((-0.062, 0.0, 0.010))  # how far past the shoulder joint the sleeve is sewn in; where it starts inside the trunk, from the joint

    def past(self, M):
        """How far a point is past the seam. On top of the shoulder the seam runs nearer to the neck, as far as a coat reaches."""
        return (M - self.A) @ self.out / self.k - self.seam + 0.048 * step((M[:, 2] - self.A[2]) / self.k / 0.055)

    def __init__(self, rig, rows=None, r=1.0, bare=False, folds=0.006):
        """`rows` of the trunk: (height, half width, half depth). `r`: how wide the sleeves are, `bare`: arms in their own skin."""
        B = rig.bones; self.rows = np.array(rows or ROWS, float); self.A, self.E, self.W = (np.array(B[f"{n}L"][i], float) for n, i in (("arm", 1), ("arm", 2), ("fore", 2))); self.k = k = np.linalg.norm(self.E - self.A) / 0.291
        self.bare, self.folds = bare, 0 if bare else folds * k; self.y = 0.016
        self.cut = [0.070 * r] + [x * r for x in ((0.080, 0.078, 0.071, 0.056, 0.053, 0.060, 0.049, 0.038) if bare else (0.077, 0.068, 0.058, 0.053, 0.043))]
        at = lambda a, b, t: a + (b - a) * t; A, E, W = self.A, self.E, self.W
        self.line = [A + self.inner * k] + [at(A, E, t) for t in ((0.0, 0.14, 0.42, 0.78) if bare else (0.0, 0.35))] + [E] + [at(E, W, t) for t in ((0.22, 0.60, 1.0) if bare else (0.5, 1.0))]
        self.out = unit(unit(E - A) + (0.6, 0, 0)); R = self.rows; z = R[:, 0]; self.half = lambda h: np.interp(h, z, R[:, 1])
        self.poly = curve([(a, h) for h, a, _ in R], 5); self.flat = lambda h: np.interp(h, z[:-1], R[:-1, 1] / R[:-1, 2])
        # the body: the muscle from the neck to the tip of the shoulder, and an arm that starts slimmer than its sleeve
        neck = R[-3]; cap = min(self.cut[0], 0.064 * k * r ** 0.5); tip = A + (0.004 * k, 0, -0.012 * k); self.trap = [np.array((0, 0.024, neck[0] - 0.050 * k)), np.array((neck[1], 0.022, neck[0] - 0.045 * k)), np.array(((neck[1] + A[0]) / 2, 0.018, (neck[0] + A[2]) / 2 - 0.022 * k)), tip]; self.trap_r = [0.045 * k, 0.047 * k, 0.052 * k, cap]
        i = 3 if bare else 2; self.arm = [tip, at(A, E, 0.18) + (0.004 * k, 0, 0)] + self.line[i:]; self.arm_r = [cap, (cap + self.cut[i]) / 2 + 0.003 * k] + self.cut[i:]

    def trunk(self, M):
        """How far a point is from the barrel, by its outline."""
        far, high = np.hypot(M[:, 0], (M[:, 1] - self.y) * self.flat(M[:, 2])), np.ascontiguousarray(M[:, 2]); best = np.full(len(M), 81.0)
        for u, v in zip(self.poly[:-1], self.poly[1:]): d = v - u; x, z = far - u[0], high - u[1]; t = np.minimum(np.maximum((x * d[0] + z * d[1]) / max(d @ d, 1e-12), 0), 1); x -= t * d[0]; z -= t * d[1]; best = np.minimum(best, x * x + z * z)
        inside = (far < np.interp(high, self.poly[:, 1], self.poly[:, 0])) & (high < self.poly[-1, 1]); best = np.sqrt(best); return np.where(inside, -best, best)

    def shape(self, P):
        M = np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]]); k = self.k; d = melt(self.trunk(M), limb(M, self.trap, self.trap_r), 0.050 * k); d = melt(d, limb(M, self.arm, self.arm_r), 0.062 * k)
        if self.folds:  # cloth drags from the armpit, in front and behind
            pit = self.A + np.array((-0.040, 0, -0.085)) * k; v = M - pit; far = np.hypot(v[:, 0], v[:, 2]); q = np.arctan2(v[:, 2], v[:, 0]); side = np.sign(M[:, 1] - self.A[1]) + 0.35 * np.sign(P[:, 0])
            d = d - self.folds * np.cos(7.5 * q + 2.1 * side + 9 * far / k) * np.exp(-((far / k - 0.065) / 0.055) ** 2) * step((far / k - 0.02) / 0.05) * step(np.abs(M[:, 1] - self.A[1]) / 0.03 / k)
        return d

    def refine(self, me, cuts):
        """Finer cloth along the armhole, so its edge is a clean hem and not a row of teeth."""
        import bmesh
        b = bmesh.new(); b.from_mesh(me); P = np.array([v.co[:] for v in b.verts]).reshape(-1, 3); M = np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]]); u = self.past(M)
        near = (np.abs(u) < 0.040) & (np.linalg.norm((M - self.A) * (1, 0, 1), axis=1) < 0.19 * self.k); bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if near[e.verts[0].index] and near[e.verts[1].index]], cuts=cuts, use_grid_fill=True)
        b.to_mesh(me); b.free()

    def fit(self, P, sleeve=False, skin=False, plate=False):
        """Moves points from the cut to the body. `plate`: metal takes the shape but not the folds."""
        if plate and self.folds: keep, self.folds = self.folds, 0; out = self.fit(P, sleeve, skin); self.folds = keep; return out
        if len(P) > 12000: return np.concatenate([self.fit(p, sleeve, skin) for p in np.array_split(P, len(P) // 6000)])  # small pieces stay in the processor's cache
        P = np.asarray(P, float); near = (P[:, 2] > self.A[2] - 0.26 * self.k) & (np.linalg.norm(np.abs(P) * (1, 0, 1) - self.A * (1, 0, 1), axis=1) < 0.30 * self.k); out = P.copy(); X = P[near]
        if not len(X): return out
        M = np.abs(X) * (1, 0, 0) + X * (0, 1, 1); want = limb(M, self.line, self.cut, 16) if sleeve else self.trunk(M); fade = step((X[:, 2] - self.A[2] + 0.26 * self.k) / (0.10 * self.k)) * step((0.30 * self.k - np.linalg.norm((M - self.A) * (1, 0, 1), axis=1)) / (0.09 * self.k))
        u = self.past(M); tuck = 0.016 * self.k  # where the sleeve is sewn in; beyond it the other piece dives under
        want = want - 1.6 * tuck * step((0.004 - 0.016 * step((M[:, 2] - self.A[2]) / self.k / 0.055) - u) / 0.02) if sleeve else want * (1 - 0.8 * np.exp(-(u / 0.035) ** 2) * (np.abs(want) < 0.014)) + (0 if skin else 0.0025 * self.k * step((M[:, 0] - 0.10 * self.k) / 0.04) + 0.0045 * self.k * np.exp(-((u + 0.007) / 0.006) ** 2)) 
        if not sleeve: under = step(u / 0.018); want = want * (1 - 0.4 * under) - (tuck + 0.0025) * under  # a vest worn over the coat dives as deep as the coat
        Q = X.copy(); most = 0.034 * self.k
        for i in range(4):
            have = self.shape(Q); go = np.clip(want - have, -most, most); far = np.linalg.norm(Q - X, axis=1); go = go * step((1.6 * most - far) / (0.6 * most)); Q = Q + slope(lambda p: self.shape(p), Q, 0.003) * go[:, None]
        out[near] = X + (Q - X) * fade[:, None]; return out

    def above(self, P, gap=0.024):
        """Lifts cloth until it lies this far over the body. Neighbours go together, so its two sides keep apart and the hem stays whole."""
        P = np.asarray(P, float).copy(); d, n = cKDTree(P).query(P, k=60 if len(P) > 6000 else 24); near = np.exp(-(d / (0.6 * d[:, -1:] + 1e-6)) ** 2); near /= near.sum(1, keepdims=True); low = step((self.A[2] + 0.11 * self.k - P[:, 2]) / 0.03)
        for _ in range(5):
            go = slope(lambda p: self.shape(p), P, 0.003) * (np.maximum(gap * self.k - self.shape(P), 0) * low)[:, None]
            for _ in range(6): go = (go[n] * near[..., None]).sum(1)
            P += go
        return P

    def share(self, P):
        """How much a point follows the upper arm (1) and not the chest (0). The same for cloth and sleeve, so they never part."""
        M = np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]]); u = (M - self.A) @ self.out / self.k; d = self.E - self.A; t = np.clip((M - self.A) @ d / (d @ d), 0, 1); far = np.linalg.norm(M - self.A - t[:, None] * d, axis=1) / self.k
        return step((u + 0.075) / 0.155), 1 - step((far - 0.072) / 0.058)

    def tie(self, P, w, sleeve):
        """Shares out the weights `w` of points round the shoulder: chest, a bone that turns half as far as the arm, arm."""
        a, close = self.share(P); s = np.where(P[:, 0] > 0, "L", "R"); n = len(P); w = {b: np.array(v, float) for b, v in w.items()}
        if sleeve: free = sum(w.pop(b, 0) for b in ("chest", "armL", "armR"))
        else: a = a * close; free = w.get("chest", np.zeros(n)) * 1.0; rest = {b: v * (1 - a) for b, v in w.items() if b != "chest"}; free = free + sum(v * a for b, v in w.items() if b != "chest"); w = rest
        half = 1 - np.abs(2 * a - 1); w["chest"] = np.clip(1 - 2 * a, 0, 1) * free
        for x in "LR": m = s == x; w[f"delt{x}"] = half * free * m; w[f"arm{x}"] = np.clip(2 * a - 1, 0, 1) * free * m
        return w
