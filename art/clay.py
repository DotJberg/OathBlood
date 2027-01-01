"""Sculpting by distance. A shape is the distance from every point to its skin: below zero is inside.
Shapes melt into each other or carve each other, and `surface` turns the result into a mesh. No Blender needed.
"""
import math
import numpy as np
from skimage.measure import marching_cubes


def turned(degrees):
    """A rotation: first about x, then y, then z."""
    a, b, c = np.radians(degrees); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


def egg(P, c, r, turn=None):
    p = P - np.asarray(c, np.float32)
    if turn: p = p @ turned(turn).astype(np.float32)
    r = np.asarray(r if hasattr(r, "__len__") else (r, r, r), np.float32)
    k = np.linalg.norm(p / r, axis=1); g = np.linalg.norm(p / (r * r), axis=1)
    return k * (k - 1) / np.maximum(g, 1e-6)


def curve(pts, n=4):
    """Points on a smooth curve through `pts`, which may carry radii as extra numbers."""
    Q = np.array(pts, float)
    if len(Q) < 3: return Q
    Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n: out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [Q[-2]])


kept = {}  # the curves of limbs: the same ones are asked for thousands of times


def limb(P, pts, radii, n=4, flat=None):
    """A round limb along a curve. `flat` = (direction, share) squeezes it that way."""
    Q = np.array([(*p, r) for p, r in zip(pts, radii)], float); key = (Q.tobytes(), n)
    if key not in kept: kept[key] = curve(Q, n).astype(np.float32)
    rows = kept[key]; C, R = rows[:, :3], np.maximum(rows[:, 3], 1e-3)
    if flat:
        u = np.asarray(flat[0], np.float32); u /= np.linalg.norm(u); s = np.float32(1 / flat[1] - 1)
        P = P + np.outer(P @ u, u) * s; C = C + np.outer(C @ u, u) * s
    best = np.full(len(P), 1e9, np.float32); X, Y, Z = np.ascontiguousarray(P.T)  # column by column: this runs millions of times
    for a, b, ra, rb in zip(C[:-1], C[1:], R[:-1], R[1:]):
        ab = b - a; x, y, z = X - a[0], Y - a[1], Z - a[2]; t = np.minimum(np.maximum((x * ab[0] + y * ab[1] + z * ab[2]) / max(ab @ ab, 1e-9), 0), 1); x -= t * ab[0]; y -= t * ab[1]; z -= t * ab[2]
        best = np.minimum(best, np.sqrt(x * x + y * y + z * z) - (ra + (rb - ra) * t))
    return best * (flat[1] if flat else 1)


def block(P, c, half, round_=0.0, turn=None):
    p = P - np.asarray(c, np.float32)
    if turn: p = p @ turned(turn).astype(np.float32)
    q = np.abs(p) - np.asarray(half, np.float32) + round_
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - round_


def melt(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def carve(a, b, k): return -melt(-a, b, k)


def crease(d, line, width, depth):
    """Presses a soft furrow into `d` along another shape's skin, or raises it if `depth` is negative."""
    return d + depth * np.exp(-(line / width) ** 2)


def pool(*shapes, k):
    d = shapes[0]
    for s in shapes[1:]: d = melt(d, s, k)
    return d


def mirror(P):
    """Both halves at once: sculpt the side where x is positive."""
    return np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]])


def surface(f, lo, hi, h, tidy=2):
    """Points and triangles of the skin of `f` inside the box, with details of about `h`."""
    lo, hi = np.array(lo, np.float32), np.array(hi, np.float32); S = 4; H = h * S
    n = np.ceil((hi - lo) / H).astype(int)
    grid = lambda m, step: np.stack(np.meshgrid(*[lo[i] + np.arange(m[i]) * step for i in range(3)], indexing="ij"), -1).reshape(-1, 3).astype(np.float32)

    def ask(P): return np.concatenate([f(p) for p in np.array_split(P, max(1, len(P) // 8000))])  # pieces that fit the processor's cache. Threads only made it slower

    C = ask(grid(n + 1, H)).reshape(n + 1)
    near = np.abs(C) < 1.7 * H; cell = np.zeros(n, bool)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): cell |= near[i:n[0] + i, j:n[1] + j, k:n[2] + k]
    m = n * S + 1
    D = np.sign(C)[np.ix_(*[np.minimum((np.arange(m[i]) + S // 2) // S, n[i]) for i in range(3)])] * H
    want = np.zeros(m, bool); fine = cell.repeat(S, 0).repeat(S, 1).repeat(S, 2)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): want[i:m[0] - 1 + i, j:m[1] - 1 + j, k:m[2] - 1 + k] |= fine
    at = np.argwhere(want); D[want] = ask((lo + at * h).astype(np.float32))
    V, F, _, _ = marching_cubes(D.astype(np.float32), 0.0); V = (lo + V * h).astype(np.float32)
    for _ in range(tidy): V -= slope(ask, V, h * 0.5) * np.clip(ask(V), -h, h)[:, None]
    T = V[F[::max(1, len(F) // 3000)]]; out = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * slope(ask, T.mean(1), h * 0.5)).sum()
    return V, F if out > 0 else F[:, ::-1]  # normals point out of the body, whatever the library's habit


def slope(f, V, e):
    g = np.stack([f((V + d * e).astype(np.float32)) - f((V - d * e).astype(np.float32)) for d in np.eye(3, dtype=np.float32)], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)


def sculpt(f, lo, hi, h, key, tint=None):
    """`surface`, kept in build/art/cache until its key or the sculpting code changes. Also gives a colour per point."""
    import hashlib, os, pathlib
    here = pathlib.Path(__file__).parent
    code = b"".join((here / n).read_bytes() for n in ("clay.py", "heads.py", "people.py"))
    at = here.parent / "build/art/cache" / (hashlib.sha1(code + repr((key, lo, hi, h)).encode()).hexdigest() + ".npz")
    if at.exists(): z = np.load(at); return z["V"], z["F"], z["C"]
    V, F = surface(f, lo, hi, h); C = tint(V) if tint else np.zeros((0, 3))
    at.parent.mkdir(parents=True, exist_ok=True); tmp = at.with_suffix(f".{os.getpid()}.npz"); np.savez(tmp, V=V, F=F, C=C.astype(np.float32)); tmp.replace(at)  # whole or not at all: others may read
    return V, F, C
