"""Headpieces for the cards, where one sees how a hat is made: cut from parts and sewn, with an edge that has thickness, a lining, a strap, and some wear.
In centimetres of the head (see heads.py). The board keeps its simple ones; those ask here when `kit.fine`.

How to make one: 1. sculpt the crown as a shape, with its seams, folds and dents in it, and hollow it out (`crown`). 2. Lay everything else ON it with `Skin`: bands, stitches, rivets.
3. Give it o["room"], the oval under which the hair is pressed flat, just inside the crown, so that nothing gapes. 4. A helmet gets o["strap"], the colour of a strap under the chin (people.Head.add ties it)."""
import math, pathlib, zlib
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import kit
from clay import carve, egg, limb, melt, sculpt
from kit import TEAM, ball, fur, hair_paint, loft, mesh, paint, solid, tube
from gear import leather

MINE = zlib.crc32(pathlib.Path(__file__).read_bytes())  # sculpted again when this file changes
CY = 0.9  # the middle of a hat, a little behind the middle of the eyes


class Skin:
    """The surface of a finished piece, to lay other things on."""
    def __init__(self, verts, faces): self.tree = BVHTree.FromPolygons(np.asarray(verts, float).tolist(), [tuple(int(i) for i in f) for f in faces])

    def hit(self, at, way):
        """The point where a ray from far outside, towards `at` against `way`, meets the surface, and the way out there."""
        w = V(way).normalized(); p, n, *_ = self.tree.ray_cast(V(at) + w * 40, -w); return (p, n if n.dot(w) > 0 else -n) if p else (V(at), w)

    def round(self, z, n=72, out=0.0, start=0.0, end=6.2832):
        """A line round the head at the height `z`, a number or a function of the angle (-pi/2 is the brow)."""
        line = [(q, self.hit((0, CY, z(q) if callable(z) else z), (math.cos(q), math.sin(q), 0))) for q in np.linspace(start, end, n)]; return [(p + m * out, m) for _, (p, m) in line]

    def over(self, turn, low, high, n=40, out=0.0, middle=5.0):
        """A line over the crown: `turn` is the direction it starts from, `low` and `high` the angles above the horizon, 90 is the top."""
        c = V((0, CY, middle)); return [(p + m * out, m) for p, m in (self.hit(c, (math.cos(turn) * math.cos(a), math.sin(turn) * math.cos(a), math.sin(a))) for a in np.radians(np.linspace(low, high, n)))]


def grains(places, mat):
    """Many small ellipsoids in one mesh. Each place: middle, half sizes along three directions, as vectors."""
    a, b = np.meshgrid(np.linspace(0, math.pi, 6), np.linspace(0, 2 * math.pi, 9)[:-1], indexing="ij"); S = np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], -1).reshape(-1, 3); k = 8
    F = np.array([(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(5) for j in range(k)]); P = [np.array(c) + S @ np.array([u, v, w]) for c, u, v, w in places]
    return solid(np.concatenate(P), np.concatenate([F + i * len(S) for i in range(len(P))]), mat)


def stitches(line, mat, every=0.95, long=0.62, wide=0.085, slant=0.0, seed=0):
    """A thread that goes in and out along a line of (point, way out). `slant` leans every stitch, as in whipping an edge."""
    rnd = np.random.default_rng(seed); P = np.array([p[:] for p, _ in line]); N = np.array([n[:] for _, n in line]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; out = []
    for t in np.arange(every / 2, s[-1], every):
        t += rnd.normal(0, 0.05); at, n = (np.array([np.interp(t, s, X[:, i]) for i in range(3)]) for X in (P, N)); d = np.array([np.interp(t + 0.2, s, P[:, i]) - np.interp(t - 0.2, s, P[:, i]) for i in range(3)]); d /= max(np.linalg.norm(d), 1e-6); n /= np.linalg.norm(n); c = np.cross(n, d); d = d + c * (slant + rnd.normal(0, 0.06)); d /= np.linalg.norm(d)
        out.append((at + n * wide * 0.5, d * long / 2, np.cross(n, d) * wide, n * wide))
    return grains(out, mat)


def rivets(line, mat, count, size=0.30, flat=0.55, start=0.5):
    """Hammered heads, evenly along a line of (point, way out)."""
    rnd = np.random.default_rng(count); P = np.array([p[:] for p, _ in line]); N = np.array([n[:] for _, n in line]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; out = []
    for i in range(count):
        t = s[-1] * (i + start) / count; at, n = (np.array([np.interp(t, s, X[:, k]) for k in range(3)]) for X in (P, N)); n /= np.linalg.norm(n); u = np.cross(n, (0.3, 0.2, 0.93)); u /= np.linalg.norm(u); r = size * rnd.uniform(0.90, 1.08); out.append((at, n * r * flat, u * r, np.cross(n, u) * r))
    return grains(out, mat)


def strip(line, mat, high, thick=0.12, sag=0.0, seg=12):
    """A flat band along a line of (point, way out), `high` from edge to edge. It lies on what is under it."""
    n = len(line); rows = []
    for i, (p, m) in enumerate(line):
        d = (line[min(i + 1, n - 1)][0] - line[max(i - 1, 0)][0]).normalized(); up = m.cross(d).normalized(); up = up if up.z >= 0 else -up; h = high(i / (n - 1)) if callable(high) else high
        rows.append([p + up * h / 2 * math.copysign(abs(math.cos(q)) ** 0.6, math.cos(q)) + m * thick * (0.7 + math.copysign(abs(math.sin(q)) ** 0.8, math.sin(q))) - m * sag * math.sin(q) ** 2 for q in (2 * math.pi * j / seg for j in range(seg))])
    return loft(rows, mat)


def angle(P): return np.arctan2(P[:, 1] - CY, P[:, 0])
def near(d, w): return np.exp(-(d / w) ** 2)
def roll(phase): return 1.5 * np.abs(np.sin(phase)) - 0.95  # round folds with sharp creases between them


def over_skull(d, P, thick=0.6, soft=1.2):
    """The shape `d`, grown where it must be to hold a head: the skull reaches 10.0 to the front, 9.2 back, 7.4 aside and 11.4 up (from z = 0), and the hat lies round it with its own thickness."""
    return melt(d, egg(P, (0, 0.5, 4.2), (8.1 + thick, 10.3 + thick, 7.7 + thick)), soft)


def crown(name, shape, rim, thick=0.42, box=((-13, -13, 1), (13, 15, 17)), cell=0.17, *key):
    """Hollows a shape out and cuts it at the height `rim(angle)`; the cut edge is round. Returns points and faces."""
    def cut(P): d = shape(P); low = rim(angle(P)) - P[:, 2]; d = np.maximum(d, -(d + thick)); return melt(np.maximum(d, low), np.hypot(shape(P) + thick / 2, low + 0.15) - thick * 0.72, 0.15)
    return sculpt(cut, *box, cell, ("hat", name, MINE, *key))[:2]


def sweatband(skin_line, mat=None, high=1.5, inward=0.55):
    """The strip inside the edge that touches the brow; one sees its lower edge."""
    return strip([(p - n * inward + V((0, 0, -0.25)), n) for p, n in skin_line], mat or leather(0x4a3424), high, 0.10)


# ---------------------------------------------------------------- cloth, felt and fur

def fur_hat(mat, seed=3):
    """Four wedges of heavy felt sewn together. The crown sinks to one side under its own weight; the brim is a thick roll of sheepskin."""
    def shape(P):
        x, y, z = P.T; q = angle(P); up = np.clip((z - 5) / 7, 0, 1); lean = np.column_stack([x - 1.5 * up ** 2, y - 1.6 * up ** 2, z]); r = np.hypot(lean[:, 0], lean[:, 1] - CY)
        d = melt(egg(lean, (0, CY, 5.6), (9.0, 10.1, 7.4)), egg(lean, (0, CY, 4.0), (9.2, 10.3, 6.0)), 2.0); d = carve(d, egg(lean, (1.0, 0.0, 14.9), (5.0, 5.6, 2.6)), 2.6)  # it sank in at the top
        side = r * np.abs(np.sin(2 * (q - 0.79))) / 2; d = d + 0.42 * near(side, 0.26) - 0.30 * near(side - 0.75, 0.55) * np.clip(r / 3, 0, 1)  # the seams, with the cloth swelling beside them
        low = np.clip((8.5 - z) / 4, 0, 1); d = d - 0.42 * roll(q * 5.5 + 0.9 * np.sin(2 * q + 1) + z * 0.22) * low * 0.8 - 0.55 * roll(z * 0.75 + 0.8 * np.sin(q + 0.6) + 0.5 * np.sin(3 * q)) * near(z - 8.4, 2.3) * np.clip(0.55 + 0.6 * np.cos(q - 0.7), 0, 1)
        return d - 0.09 * np.sin(x * 1.3 + 2 * np.sin(z * 0.7)) * np.sin(y * 1.1 + z * 0.8)
    Vt, F = crown("fur", shape, lambda q: 3.6 + 0.4 * np.sin(q), 0.55); o = solid(Vt, F, mat); s = Skin(Vt, F); thread = paint(0x3a3a34); out = [o]
    for k in range(4):
        a = 0.79 + k * math.pi / 2
        for x in (-1, 1): out.append(stitches(s.over(a + x * 0.055, 18, 78), thread, 0.85, 0.50, 0.075, 0.15 * x, k))
    line = s.round(lambda q: 4.6 + 0.35 * math.sin(q), 60); rim = tube([p + n * 0.35 + V((0, 0, 0.10 * math.sin(5 * i))) for i, (p, n) in enumerate(line)], [(1.55 + 0.16 * math.sin(2.1 * i), 1.05 + 0.12 * math.sin(3.3 * i + 1)) for i in range(60)], leather(0x7a6a50), seg=14, n=1, side=(0, 0, 1))
    wool = fur(rim, hair_paint(0xcfc6b2), 26000, 1.35, flow=(0, 0.05, -0.5), lift=0.9, curl=0.45, clump=0.75, group=30, thick=0.034, seed=seed); under = fur(rim, hair_paint(0x9a8c74), 9000, 0.8, flow=(0, 0, -0.8), lift=0.6, curl=0.2, clump=0.4, group=20, thick=0.04, seed=seed + 1)
    p, n = s.over(0.4, 84, 90, 3)[0]; knot = [ball(p + n * 0.25, (0.62, 0.62, 0.5), mat), tube([p + n * 0.4, p + n * 0.9 + V((1.2, 0.8, -0.3)), p + V((2.3, 1.4, -1.6))], [0.14, 0.12, 0.10], leather(0x4a3424), seg=8, n=5)]
    o["room"] = (8.3, 9.2, CY, 3.6, 99, 11.0); return out + [rim, wool, under, *knot]


def wool_cap(mat, band=None):
    """A round of wool gathered into a band: every pleat starts at the stitches and runs out towards the crown, which has slipped to one side."""
    def shape(P):
        x, y, z = P.T; q = angle(P); up = np.clip((z - 4.5) / 6, 0, 1.3); L = np.column_stack([x - 1.9 * up ** 1.6, y - 2.0 * up ** 1.6, z + 0.22 * x * up + 0.20 * (y - CY) * up]); r = np.hypot(L[:, 0], L[:, 1] - CY)
        d = melt(egg(L, (0, CY, 6.3), (10.9, 11.9, 3.7)), np.maximum(limb(P, [(0, CY, -6.0), (0, CY, 12.0)], (10.1, 10.1), flat=((1, 0, 0), 0.90)), z - 5.5), 1.6); d = carve(d, egg(L, (-1.5, 1.8, 11.0), (6.6, 6.8, 1.7)), 2.4); d = over_skull(d, P, 0.25)
        fine = near(z - 5.4, 1.9); d = d - 0.24 * roll(q * 13 + 0.7 * np.sin(3 * q)) * fine - 0.22 * roll(q * 6.5 + 0.8 * np.sin(2 * q + 1) + 0.10 * r) * np.clip(r / 6 - 0.25, 0, 1) * np.clip((z - 5) / 2, 0, 1)
        return d - 0.30 * roll(r * 0.45 + 1.4 * np.sin(q + 0.6) + 0.6 * np.sin(q * 3)) * np.clip((z - 7) / 2, 0, 1) * np.clip(r / 3 - 0.3, 0, 1) - 0.06 * np.sin(x * 1.7 + 2 * np.sin(y)) * np.sin(y * 1.9 + z)
    Vt, F = crown("cap", shape, lambda q: 2.7 + 0.35 * np.sin(q), 0.38, ((-13, -13, 0.5), (15, 17, 14))); o = solid(Vt, F, mat); s = Skin(Vt, F); line = [(V((9.1 * math.cos(q), 0.5 + 10.6 * math.sin(q), 3.7 + 0.35 * math.sin(q))), V((math.cos(q), math.sin(q), 0.05)).normalized()) for q in np.linspace(0, 6.2832, 80)]
    b = strip(line, band or mat, lambda t: 2.3 + 0.10 * math.sin(20 * t), 0.24); lift = lambda dz: [(p + n * 0.40 + V((0, 0, dz)), n) for p, n in line]; thread = paint(0x4a4236)
    top, up = s.over(0.9, 82, 90, 3)[0]; lap = line[9]; o["room"] = (8.0, 9.0, 0.7, 2.9, 99, 9.4)
    return [o, b, stitches(lift(0.88), thread, 0.72, 0.42, 0.07), stitches(lift(-0.86), thread, 0.72, 0.42, 0.07), strip([(lap[0] + lap[1] * 0.18 + V((0, 0, z)), lap[1]) for z in (-1.1, 0, 1.1)], band or mat, 1.1, 0.13), ball(top + up * 0.15, (0.75, 0.75, 0.45), mat), sweatband(line[::2] + line[:1], paint(0x8a7c62), 1.2, 0.35)]


def felt_hat(mat, band, wide=17.0, high=14.6, pinned=0, bound=None, seed=1):
    """Blocked felt: a crown creased lengthwise and pinched in front, a brim as thick as a finger is wide at the nail, bound at the edge, a ribbon with a bow. `pinned`: the side (1 or -1) where the brim is turned up."""
    def brim(q, r): out = np.clip((r - 9.5) / (wide - 9.5), 0, 1.3); return 4.4 - 0.9 * out * np.clip(-np.sin(q), 0, 1) - 0.5 * out + 2.2 * out ** 2 * np.cos(q) ** 2 + 0.35 * out * np.sin(3 * q + seed) + (7.5 * out ** 1.3 * np.clip(np.cos(q) * pinned, 0, 1) ** 2 if pinned else 0)
    def crown_(P):
        x, y, z = P.T; q = angle(P); d = limb(P, [(0, CY, 1.0), (0, CY, 6.5), (0, CY + 0.3, high - 4.2)], (9.5, 9.1, 7.7), flat=((1, 0, 0), 0.90)); d = melt(d, limb(P, [(0, -4.0, high - 3.4), (0, 5.6, high - 3.6)], (5.4, 5.6), flat=((0, 0, 1), 0.72)), 2.2)
        d = carve(d, limb(P, [(0, -7.0, high + 1.6), (0, 0.5, high + 1.0), (0, 6.0, high + 1.5)], (2.3, 2.7, 2.1)), 2.4); d = carve(d, egg(np.column_stack([np.abs(x), y, z]), (6.9, -7.0, high - 2.0), (2.4, 2.8, 2.6)), 1.8)  # the crease, and a thumb on each side of it
        d = over_skull(d, P)
        return d - 0.14 * roll(q * 3 + z * 0.5 + 0.8 * np.sin(2 * q)) * np.clip((z - 6) / 3, 0, 1) - 0.05 * np.sin(x * 1.1 + z) * np.sin(y * 1.3)
    def whole(P):
        q = angle(P); r = np.hypot(P[:, 0], P[:, 1] - CY); d = crown_(P); d = np.maximum(np.maximum(d, -(d + 0.60)), 4.2 - P[:, 2]); edge = wide * (1 + 0.012 * np.sin(4 * q + seed) + 0.03 * np.sin(q)); b = np.abs(P[:, 2] - brim(q, r)) * 0.86 - 0.24; b = np.maximum(np.maximum(b, r - edge), 8.6 - r * (1 - 0.06 * np.sin(q) ** 2)); return melt(d, b, 0.9)
    lo, hi = (-wide - 1.5, -wide - 1, 0), (wide + 1.5, wide + 3, max(high + 3, 13 if pinned else 0)); Vt, F = sculpt(whole, lo, hi, 0.20, ("hat", "felt", MINE, wide, high, pinned, seed))[:2]; o = solid(Vt, F, mat); s = Skin(Vt, F[(np.hypot(Vt[F][:, :, 0], (Vt[F][:, :, 1] - CY) * 0.9) < 10.6).all(1)]); Q = np.linspace(0, 6.2832, 120); out = [o]  # the ribbon lies on the crown, not on a brim that stands up
    edge = [V((wide * (1 + 0.012 * math.sin(4 * q + seed) + 0.03 * math.sin(q)) * math.cos(q), CY + wide * (1 + 0.012 * math.sin(4 * q + seed) + 0.03 * math.sin(q)) * math.sin(q), float(brim(np.array([q]), np.array([wide]))[0]))) for q in Q]; out.append(tube(edge, [0.34] * 120, bound or band, seg=10, n=1))
    inner = [(V((p.x * 0.965, CY + (p.y - CY) * 0.965, float(brim(np.array([q]), np.array([wide * 0.965]))[0]) + 0.20)), V((0, 0, 1))) for p, q in zip(edge, Q)]; out.append(stitches(inner, paint(0x2a2420), 0.8, 0.45, 0.06, seed=seed))
    line = s.round(6.0, 90, 0.02); ribbon = strip(line, band, lambda t: 2.0 + 0.14 * math.sin(17 * t), 0.13); p, n = line[6]; along = (line[7][0] - line[5][0]).normalized()
    bow = [tube([p + n * 0.3, p + n * 0.75 + along * x * 1.1 + V((0, 0, 0.25)), p + n * 0.45 + along * x * 2.3], [(0.5, 0.16), (0.95, 0.22), (0.75, 0.10)], band, seg=10, n=5, side=(0, 0, 1)) for x in (-1, 1)] + [ball(p + n * 0.6, (0.55, 0.55, 0.8), band)]
    o["room"] = (8.4, 9.2, CY, 4.6, 99, high - 2.2); return out + [ribbon, *bow, sweatband(s.round(4.6, 60, -0.3), None, 1.3, 0.2)]


# ---------------------------------------------------------------- metal

def circlet(mat, gem=None):
    """A band that presses the hair in, with a beaded edge above and below; over the brow a leaf with a midrib, and a stone in a setting."""
    at = lambda q, k=1.0, dz=0.0: V((7.75 * k * math.cos(q), 0.6 + 9.45 * k * math.sin(q), 5.2 - 0.55 * math.sin(q) + dz)); n = 90; line = [(at(q), V((math.cos(q), math.sin(q), 0.12)).normalized()) for q in np.linspace(0, 6.2832, n)]
    band = strip(line, mat, lambda t: 1.05 + 0.75 * math.exp(-((t - 0.75) / 0.045) ** 2), 0.17); band["room"] = (7.75, 9.45, 0.6, 4.95, 5.7, 99); out = [band]  # the hair swells above and below it
    for dz in (-0.52, 0.52): out.append(tube([p + m * 0.20 + V((0, 0, dz * (1 + 0.70 * math.exp(-((i / (n - 1) - 0.75) / 0.045) ** 2)))) for i, (p, m) in enumerate(line)], [0.13] * n, mat, seg=8, n=1))
    out.append(rivets([(p + m * 0.28, m) for p, m in line], mat, 64, 0.13, 0.9)); c = V((0, -8.95, 5.8)); up = V((0, 0.22, 1)).normalized(); side = V((1, 0, 0)); fore = V((0, -1, 0.22)).normalized()
    for x, tall, lean in ((0, 3.3, 0.0), (-1, 2.2, 0.85), (1, 2.2, 0.85)):  # three leaves, each folded along its midrib
        d = (up * math.cos(lean) + side * x * math.sin(lean)).normalized(); w = d.cross(fore).normalized(); rows = [[c + d * (tall * t + 0.4) + w * (u * 0.92 * math.sin(math.pi * min(1, t * 0.93 + 0.07)) ** 0.8 * (0.8 if x else 1)) + fore * (0.30 + 0.32 * (1 - abs(u)) + 0.35 * math.sin(3.1 * t)) - fore * 0.10 * x * x for u in np.linspace(-1, 1, 9)] for t in np.linspace(0, 1, 14)]
        leaf = mesh([p for r in rows for p in r], [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(13) for j in range(8)], mat); leaf.modifiers.new("t", "SOLIDIFY").thickness = 0.16; out.append(leaf)
    stone = c + fore * 0.72 + V((0, 0, -0.15)); ring_ = [stone - fore * 0.12 + (side * math.cos(q) * 0.62 + up * math.sin(q) * 0.80) for q in np.linspace(0, 6.2832, 26)]
    return out + [tube(ring_, [0.15] * 26, mat, seg=8, n=1), ball(stone, (0.55, 0.36, 0.72), gem or paint(TEAM, kind="wet")), *[ball(stone + side * x * 0.50 + up * z * 0.62 + fore * 0.16, 0.15, mat) for x in (-1, 1) for z in (-1, 1)]]


def dents(o, deep=0.10, seed=0):
    """Hammered by hand, and hit since: no plate is quite smooth."""
    P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); N = P - np.array((0, 0.5, 4)); N /= np.linalg.norm(N, axis=1, keepdims=True); rnd = np.random.default_rng(seed); k = 0
    for _ in range(9): c = rnd.normal(0, 1, 3); c = np.array((0, 0.5, 4)) + c / np.linalg.norm(c) * (9, 11, 9); k = k - rnd.uniform(0.5, 2.0) * near(np.linalg.norm(P - c, axis=1), rnd.uniform(0.8, 1.9))
    k = k + 0.45 * np.sin(P @ (1.7, 0.9, 1.3) + seed) * np.sin(P @ (-0.8, 1.9, 1.1)); o.data.vertices.foreach_set("co", (P + N * (k * deep)[:, None]).ravel().astype(np.float32)); o.data.update(); return o


def fitted(parts, rim, rx, ry, cy, metal, lining=None, strap=0x4a3020):
    """What every helmet has at its edge: the iron rolled over a wire, a quilted lining that looks out under it, and a strap."""
    at = lambda q, k, dz: V((math.cos(q) * rx * k, cy + math.sin(q) * ry * k, rim(q) + dz)); Q = np.linspace(0, 6.2832, 90); parts = kit.flat(parts)
    roll_ = tube([at(q, 1.03, -0.12) for q in Q], [0.27] * 90, metal, seg=10, n=1); quilt = tube([at(q, 0.935, -0.42) for q in np.linspace(0, 6.2832, 144)], [(0.62 + 0.10 * abs(math.sin(i * math.pi / 6)), 0.42 + 0.20 * abs(math.sin(i * math.pi / 6))) for i in range(144)], lining or paint(0x8a7a5a), seg=10, n=1, side=(0, 0, 1)); roll_["strap"] = strap; return [*parts, roll_, quilt]


def helm(kind, metal, trim, nasal=False, rim=3.5, seed=0):
    """Four plates under four ribs, or a kettle hat hammered from one piece and riveted to its brim. Same place on the head as people.helm."""
    rx, ry, cy = 8.6, 10.5, 0.5; rim += 1.3 * (kind == "kettle"); fall = lambda q: 0.55 * math.sin(q) ** 2 * (1 if math.sin(q) < 0 else -1.6); n = 144
    ring = lambda k, z, dz=0.0: [V((math.cos(q) * rx * k, cy + math.sin(q) * ry * k, z + fall(q) * max(0, 1 - max(0, z - rim) / 6))) for q in (2 * math.pi * j / n for j in range(n))]
    profile = [(1.0, 0), (1.0, 1.2), (0.985, 3.0), (0.93, 5.2), (0.80, 7.6), (0.58, 9.7), (0.30, 11.2), (0.08, 12.1), (0.01, 12.3)] if kind != "kettle" else [(1.0, 0), (0.995, 1.2), (0.97, 3.4), (0.89, 5.8), (0.73, 7.9), (0.47, 9.4), (0.2, 10.0), (0.01, 10.1)]
    rows = kit.spline(profile, 8); shell = loft([ring(k, rim + z) for k, z in rows], metal)
    if kind != "kettle":  # each plate is domed between its ribs
        for v in shell.data.vertices: q = math.atan2((v.co.y - cy) / ry, v.co.x / rx); up = min(1, max(0, (v.co.z - rim - 2) / 3)) * min(1, math.hypot(v.co.x, v.co.y - cy) / 3); s = 1 + 0.035 * up * abs(math.sin(2 * q)); v.co.x *= s; v.co.y = cy + (v.co.y - cy) * s
    dents(shell, 0.11, seed); shell["room"] = (rx - 0.55, ry - 0.7, cy, rim, 99, 11.0); skin = Skin([v.co[:] for v in shell.data.vertices], [tuple(p.vertices) for p in shell.data.polygons]); parts = [shell]; low = lambda q: rim + fall(q)
    band = [(V((math.cos(q) * rx * 1.02, cy + math.sin(q) * ry * 1.02, rim + 0.95 + fall(q))), V((math.cos(q), math.sin(q), 0))) for q in np.linspace(0, 6.2832, 110)]; parts.append(dents(strip(band, trim, 2.0, 0.17), 0.05, seed + 1)); parts += [tube([p + m * 0.26 + V((0, 0, dz)) for p, m in band], [0.10] * 110, trim, seg=6, n=1) for dz in (-0.78, 0.78)]; parts.append(rivets([(p + m * 0.26, m) for p, m in band], metal, 22, 0.33, 0.7))
    if kind == "kettle":
        brim = [(1.00, 1.0), (1.10, 0.66), (1.22, 0.15), (1.33, -0.52), (1.39, -0.98), (1.385, -1.12), (1.30, -0.62), (1.20, -0.05), (1.08, 0.36), (0.99, 0.6)]; parts.append(dents(loft([ring(k, rim + z) for k, z in brim], metal), 0.13, seed + 2)); parts.append(tube([v for v in ring(1.39, rim - 1.02)] + ring(1.39, rim - 1.02)[:1], [0.33] * (n + 1), trim, seg=10, n=1)); ridge = skin.over(-math.pi / 2, 12, 168, 50, 0.02); parts.append(tube([p for p, _ in ridge], [(0.30, 0.28)] * 50, metal, seg=10, n=1))
        parts += [rivets([(V((math.cos(q) * rx * 1.10, cy + math.sin(q) * ry * 1.10, rim + 0.78 + fall(q))), V((math.cos(q) * 0.5, math.sin(q) * 0.5, 0.85))) for q in np.linspace(0, 6.2832, 60)], metal, 16, 0.30, 0.6)]
    else:
        for i in range(4):
            q = i * math.pi / 2 - math.pi / 2; line = skin.over(q, 10, 82, 26, 0.03, rim); parts += [strip(line, trim, lambda t: 2.0 - 1.0 * t, 0.16), rivets([(p + m * 0.26, m) for p, m in line], metal, 5, 0.28, 0.7)]
        top = V((0, cy, rim + 12.3)); parts += [ball(top - V((0, 0, 0.25)), (1.7, 1.7, 0.45), trim), rivets([(top + V((1.2 * math.cos(q), 1.2 * math.sin(q), 0.05)), V((0, 0, 1))) for q in np.linspace(0, 6.2832, 20)], metal, 6, 0.2, 0.7), tube([top, top + V((0, 0, 0.7)), top + V((0, 0, 1.5))], [0.62, 0.42, 0.10], trim, seg=14)]
    if nasal: line = [(0, -10.75, rim + 1.6), (0, -11.35, rim - 1.0), (0, -12.0, rim - 3.6), (0, -12.55, rim - 6.0)]; parts += [tube(line, [(1.25, 0.26), (0.80, 0.24), (0.85, 0.24), (1.20, 0.22)], trim, seg=14, side=(1, 0, 0)), tube([(x, y - 0.24, z) for x, y, z in line], [(0.16, 0.16)] * 4, trim, seg=8, side=(1, 0, 0)), rivets([(V((x, -11.0 - 0.05, rim + z)), V((0, -1, 0.2))) for x, z in ((-0.6, 1.5), (0.6, 1.5), (0.6, 1.4))], metal, 2, 0.25, 0.7)]
    return fitted(parts, low, rx, ry, cy, trim if kind != "kettle" else metal)


def shell_helm(mat, trim, fin=None, seed=0):
    """Water elves: a bowl of ribbed shell in a silver rim, a guard of three plates over the neck, a fin of skin on bony rays from brow to nape."""
    cy = 0.6; rib = lambda q, z: 0.050 * abs(math.sin(6.5 * (q + math.pi / 2))) * min(1, max(0, (13.4 - z) / 4)); wide = lambda q: 1.12 if math.sin(q) < 0 else 1.10; o = kit.lathe([(0.1, 13.6), (4.2, 13.0), (7.4, 10.6), (8.8, 7.2), (9.0, 4.2), (8.9, 3.0)], mat, 208, (0, cy, 0), n=9)
    for v in o.data.vertices: q = math.atan2(v.co.y - cy, v.co.x); s = wide(q) * (1 + rib(q, v.co.z) - 0.006 * math.sin(v.co.z * 2.6)); v.co.x *= s * 0.965; v.co.y = cy + (v.co.y - cy) * s
    dents(o, 0.05, seed); o["room"] = (8.2, 9.3, cy, 3.4, 99, 11.0); s = Skin([v.co[:] for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); low = lambda q: 3.0; line = s.round(3.9, 100, 0.0); out = [o, dents(strip(line, trim, lambda t: 1.6 + 0.9 * math.exp(-((t - 0.75) / 0.06) ** 2), 0.18), 0.04, seed), rivets([(p + n * 0.28, n) for p, n in line], trim, 26, 0.24, 0.8)]
    for i, (z, y, w) in enumerate(((2.6, 10.6, 8.3), (0.0, 11.5, 7.6), (-2.6, 12.6, 6.6))):  # the lowest plate lies under the one above it
        arc = [(V((w * math.sin(a), y - 3.6 * (1 - math.cos(a)) * 1.6, z + 0.5 * math.cos(3 * a) * 0.4)), V((math.sin(a) * 0.8, math.cos(a), 0.1)).normalized()) for a in np.linspace(-1.05, 1.05, 24)]; out += [strip(arc, mat, 3.3, 0.24), tube([p - V((0, 0.0, 1.62)) + n * 0.12 for p, n in arc], [0.17] * 24, trim, seg=8, n=1), rivets([arc[2], arc[21]], trim, 2, 0.32, 0.8)]
    if fin is not False:
        n = 19; A = np.linspace(0.42, 2.95, n); base = [s.hit((0, cy, 3.6), (0, -math.cos(a), math.sin(a)))[0] for a in A]; tips = [p + V((0, -math.cos(a - 0.25), math.sin(a - 0.25))) * (0.8 + 4.3 * math.sin(math.pi * i / (n - 1)) ** 0.8 * (1 if i % 2 == 0 else 0.80)) for i, (p, a) in enumerate(zip(base, A))]; m = 7; P = [b.lerp(t, k / (m - 1)) + V((0.22 * math.sin(i * 1.9 + k), 0, 0)) for i, (b, t) in enumerate(zip(base, tips)) for k in range(m)]
        web = mesh(P, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(n - 1) for k in range(m - 1)], fin or paint(TEAM)); web.modifiers.new("t", "SOLIDIFY").thickness = 0.16; out += [web, [tube([b, b.lerp(t, 0.6), t], [0.24, 0.17, 0.05], trim, seg=8, n=3) for b, t in list(zip(base, tips))[::2]], tube([p + V((0, 0, 0.05)) for p in base], [(0.55, 0.30)] * n, trim, seg=10, n=2, side=(1, 0, 0))]
    p, d = s.hit((0, cy, 5.2), (0, -1, 0.1)); return fitted(out + [tube([p + d * 0.3 + V((0.95 * math.cos(q), 0, 0.95 * math.sin(q))) for q in np.linspace(0, 6.2832, 24)], [0.20] * 24, trim, seg=8, n=1), ball(p + d * 0.25, (0.85, 0.65, 0.85), mat)], low, 8.95 * 0.965 * 1.1, 9.0 * 1.11, cy, trim, paint(0x6f8a8a), 0x3a4a4c)


def strap(h, hex):
    """A strap from the helmet under the chin, on whatever is there: skin or a hood of mail. A buckle sits on one side. A woman's jaw is shorter: there it closes further forward (`fore`), on the chin and not on the throat."""
    P, F, at = [], [], 0
    for o in h.parts:
        if o.type == "MESH" and (o.get("sculpted") and len(o.data.vertices) > 3000): Q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", Q); Q = (Q.reshape(-1, 3) - h.at) / h.size; P += Q.tolist(); F += [tuple(at + i for i in p.vertices) for p in o.data.polygons if Q[p.vertices[0], 2] > -12.3]; at += len(Q)  # not the skirt of a hood: the strap closes under the chin
    s = Skin(P, F); fore = 3.4 + 3.6 * h.f.get("her", 0); mid = lambda a: V((0, -1.2 - fore * max(0, -math.sin(a)) ** 2, -3.4)); line = [s.hit(mid(a), (math.cos(a), 0, math.sin(a))) for a in np.linspace(0.62, -math.pi - 0.62, 46)]
    for _ in range(3): line = [line[0]] + [((a[0] + b[0] * 2 + c[0]) / 4, (a[1] + b[1] * 2 + c[1]).normalized()) for a, b, c in zip(line, line[1:], line[2:])] + [line[-1]]
    hide = leather(hex); p, n = line[9]; d = (line[10][0] - line[8][0]).normalized(); w = n.cross(d); out = [strip([(p + n * 0.05, n) for p, n in line], hide, 1.15, 0.13)]
    out += [tube([p + n * 0.34 + d * 0.75 * math.copysign(abs(math.cos(q)) ** 0.5, math.cos(q)) + w * 0.85 * math.copysign(abs(math.sin(q)) ** 0.5, math.sin(q)) for q in np.linspace(0, 6.2832, 25)], [0.13] * 25, paint(0x9c7840, metal=True, rough=0.5), seg=8, n=1), tube([p + n * 0.42 - d * 0.75, p + n * 0.46 + d * 0.85], [0.10, 0.08], paint(0x9c7840, metal=True, rough=0.5), seg=6)]
    if kit.fine:
        for o in out: o["fits"] = True  # laid on a head that is already wide or long: Head.add must not stretch it a second time
    return out


# ---------------------------------------------------------------- the rest

def straw(mat, band, seed=0):
    """Plaited straw, sewn round and round from the top of the crown to the edge of the brim, which has begun to come apart."""
    rows = kit.spline([(0.05, 13.0), (3.6, 12.8), (6.6, 11.4), (8.1, 8.6), (8.7, 6.4), (11.5, 6.0), (15.2, 5.2)], 16); s = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(rows, rows[1:])])]; n = 300; wave = lambda q, r: 0.5 * max(0, r - 9) / 6 * math.sin(2 * q + 0.8) + 0.25 * max(0, r - 9) / 6 * math.sin(5 * q + seed); rings = []
    for side_ in (1, -1):
        for i in range(len(rows)) if side_ == 1 else range(len(rows) - 1, 48, -1):
            r, z = rows[i]; out = 0.13 * abs(math.sin(math.pi * s[i] / 0.95)); rings.append([V((math.cos(q) * r * k, 1.0 + math.sin(q) * r * 1.10 * k, z + wave(q, r) + (o_ if side_ == 1 else -0.32 - o_))) for q in (2 * math.pi * j / n for j in range(n)) for o_ in [out * (0.75 + 0.5 * math.sin(q * 75 + 3.1 * int(s[i] / 0.95)))] for k in [1 + 0.012 * o_ / 0.13 + (0.012 * math.sin(11 * q) + 0.008 * math.sin(31 * q)) * (i > len(rows) - 4)]])
    o = loft(rings, mat); o["room"] = (7.9, 8.8, 1.0, 5.4, 99, 11.0); s_ = Skin([v.co[:] for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons if all(math.hypot(o.data.vertices[i].co.x, o.data.vertices[i].co.y - 1) < 10.5 for i in p.vertices)]); line = s_.round(7.3, 90, 0.05); rnd = np.random.default_rng(seed); p, m = line[8]
    ends = [tube([a := V((math.cos(q) * 14.9, 1 + math.sin(q) * 16.3, 5.15 + wave(q, 15.0))), a + V((math.cos(q), math.sin(q), rnd.normal(0, 0.4))) * rnd.uniform(0.5, 1.5)], [0.07, 0.03], mat, seg=5, n=2) for q in rnd.uniform(0, 6.28, 26)]
    return [o, strip(line, band, lambda t: 1.7 + 0.15 * math.sin(23 * t), 0.14), ball(p + m * 0.3, (0.5, 0.5, 0.7), band), *[tube([p + m * 0.3, p + m * 0.9 + V((0.5 * x, 0.6, -0.9)), p + m * 1.2 + V((1.1 * x, 0.9, -2.4))], [(0.3, 0.14), (0.6, 0.12), (0.7, 0.08)], band, seg=8, n=5) for x in (-1, 1)], *ends]


def tied_band(mat, high=1.0, seed=0):
    """A strip of cloth folded twice and tied at the back: three folds that cross, a knot, two frayed ends."""
    out = []
    for k in range(3): out.append(tube([(8.1 * math.cos(q) + 0.12 * math.cos(q) * (k == 1), 0.7 + (9.75 + 0.12 * (k == 1)) * math.sin(q), 5.2 + 0.7 * math.sin(q) + high * (0.72 * (k - 1) + 0.28 * math.sin(3 * q + 2.1 * k + seed)) * (0.55 + 0.45 * abs(math.cos(q / 2 - math.pi / 4)))) for q in np.linspace(math.pi / 2, math.pi * 2.5, 90)], [(0.62 * high + 0.07 * math.sin(i * 0.7 + k), 0.26 + 0.04 * math.sin(i * 1.3)) for i in range(90)], mat, seg=10, n=1, side=(0, 0, 1)))
    out[0]["room"] = (7.75, 9.35, 0.7, 4.2, 6.3, 99); back = V((0, 10.7, 5.9))
    return out + [tube([back + V((-0.8, 0, 0.5)), back + V((0, 0.5, 0)), back + V((0.8, 0, -0.5))], [(0.5, 0.4), (0.9, 0.55), (0.5, 0.4)], mat, seg=12)] + [tube([back, back + V((x * 1.4, 1.5, -1.8)), back + V((x * 1.9, 1.1, -3.9)), back + V((x * 2.4, 1.5, -6.2))], [(0.35, 0.25), (0.85, 0.16), (0.8, 0.13), (1.15, 0.10)], mat, seg=10, n=6) for x in (-1, 1)]


def woven_band(mat, thread=None):
    """A woven strip sewn to a ring, with a line of crosses along it."""
    line = [(V((7.95 * math.cos(q), 0.6 + 9.65 * math.sin(q), 5.4 - 0.5 * math.sin(q))), V((math.cos(q), math.sin(q), 0.1)).normalized()) for q in np.linspace(0, 6.2832, 90)]; b = strip(line, mat, 2.1, 0.15); b["room"] = (7.8, 9.4, 0.6, 4.7, 6.2, 99); t = thread or paint(0xd9cfb4); up = lambda dz: [(p + m * 0.27 + V((0, 0, dz)), m) for p, m in line]
    return [b, stitches(up(0.82), t, 0.7, 0.45, 0.06), stitches(up(-0.82), t, 0.7, 0.45, 0.06), stitches(up(0), t, 1.15, 0.95, 0.08, 1.0), stitches(up(0), t, 1.15, 0.95, 0.08, -1.0)]


def leather_cap(mat, edge=None, gores=6, seed=0):
    """A close cap of wedges of leather, every seam sewn twice, a stitched edge."""
    def shape(P): x, y, z = P.T; q = angle(P); r = np.hypot(x, y - CY); d = melt(egg(P, (0, CY, 4.6), (9.0, 10.15, 8.7)), np.maximum(limb(P, [(0, CY, -6), (0, CY, 12)], (9.8, 9.8), flat=((1, 0, 0), 0.90)), z - 5.0), 1.0); a = np.abs(np.sin(gores / 2 * q)) * r * 2 / gores; return d + 0.34 * near(a, 0.20) - 0.16 * near(a - 0.55, 0.40) - 0.10 * np.sin(1.1 * x + 2 * np.sin(0.8 * z)) * np.sin(y + 0.7 * z) - 0.12 * roll(z * 0.9 + np.sin(3 * q)) * near(z - 5, 2)
    Vt, F = crown("leather", shape, lambda q: 2.9 + 0.3 * np.sin(q), 0.36, ((-12, -12, 0.5), (12, 13, 15)), 0.17, gores); o = solid(Vt, F, mat); o["room"] = (8.2, 9.2, CY, 3.0, 99, 10.8); s = Skin(Vt, F); dark, thread = edge or leather(0x2e1f14), paint(0xa8946a); line = s.round(lambda q: 3.7 + 0.3 * math.sin(q), 90, 0.02); up = lambda dz: [(p + m * 0.26 + V((0, 0, dz)), m) for p, m in line]
    return [o, strip(line, dark, 1.5, 0.15), stitches(up(0.5), thread, 0.6, 0.36, 0.055), stitches(up(-0.5), thread, 0.6, 0.36, 0.055), *[stitches(s.over(k * 2 * math.pi / gores + x * 0.06, 8, 80), thread, 0.6, 0.36, 0.055) for k in range(gores) for x in (-1, 1)], ball(s.over(0, 89.5, 90, 2)[1][0] + V((0, 0, 0.1)), (0.7, 0.7, 0.35), dark), sweatband(s.round(3.0, 60, -0.1))]


def peaked_cap(mat, band, badge):
    """The wool cap of a courier, with a stiff leather peak sewn on under the band."""
    row = lambda a, b_, z: [V((math.sin(q) * a, 0.8 - math.cos(q) * b_, z - 0.9 * math.cos(q) * (a > 9.5) - 0.5 * math.sin(q) ** 2 * (a > 9.5))) for q in np.linspace(-1.2, 1.2, 41)]; hide = leather(0x201812); peak = loft([row(9.2, 10.3, 3.6), row(9.9, 12.6, 3.3), row(10.4, 14.6, 2.4), row(10.5, 14.8, 2.2), row(10.3, 14.6, 2.0), row(9.9, 12.6, 2.9), row(9.2, 10.3, 3.2)], hide)
    edge = [(V((math.sin(q) * k * 10.1, 0.8 - math.cos(q) * k * 13.9, 2.92 - 0.75 * math.cos(q) - 0.5 * math.sin(q) ** 2)), V((0, -0.2, 1)).normalized()) for k in (1.0,) for q in np.linspace(-1.15, 1.15, 60)]; at = V((0, -10.2, 6.0))
    return [*wool_cap(mat, band), peak, stitches(edge, paint(0x6a5a44), 0.6, 0.36, 0.05), ball(at, (1.35, 0.35, 1.55), badge), tube([at + V((1.35 * math.cos(q), -0.15, 1.55 * math.sin(q))) for q in np.linspace(0, 6.2832, 30)], [0.16] * 30, badge, seg=8, n=1), ball(at + V((0, -0.3, 0)), (0.55, 0.25, 0.7), badge)]


def top_hat(mat, band, seed=0):
    """Silk plush over a stiff body, dented by a hundred doorways; the edge of the brim is bound and curls."""
    n = 160; prof = kit.spline([(0.1, 21.9), (8.2, 22.1), (9.2, 21.6), (8.8, 16.5), (8.7, 9.0), (9.0, 5.8), (11.2, 5.0), (13.9, 5.5), (14.0, 5.1), (11.2, 4.5), (9.0, 4.6)], 8); curl = lambda x, r: 0.035 * max(0, abs(x) - 9.5) ** 2 * (r > 9.4)
    o = loft([[V((x := r * math.cos(q), 0.9 + r * 1.10 * math.sin(q), z + 0.7 + (curl(x, r) if z < 7 else 0.35 * math.sin(q + 0.6) * (z > 20)))) for q in (2 * math.pi * j / n for j in range(n))] for r, z in prof], mat); dents(o, 0.16, seed); o["room"] = (8.2, 9.1, 0.9, 4.6, 99, 18.0); s = Skin([v.co[:] for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons if all(math.hypot(o.data.vertices[i].co.x, (o.data.vertices[i].co.y - 0.9) / 1.10) < 9.5 for i in p.vertices)]); line = s.round(8.4, 90, 0.03); p, m = line[8]
    edge = [V((x := 13.97 * math.cos(q), 0.9 + 13.97 * 1.10 * math.sin(q), 6.0 + curl(x, 14))) for q in np.linspace(0, 6.2832, 120)]; return [o, tube(edge, [0.32] * 120, band, seg=10, n=1), strip(line, band, lambda t: 3.1 + 0.1 * math.sin(19 * t), 0.14), strip([(p + m * 0.2 + V((0, 0, z)), m) for z in (-1.7, 0, 1.7)], band, 1.5, 0.18), sweatband([(V((8.8 * math.cos(q), 0.9 + 9.68 * math.sin(q), 5.8)), V((math.cos(q), math.sin(q), 0))) for q in np.linspace(0, 6.2832, 60)], None, 1.2, 0.2)]


def barrel_helm(parts, metal, trim, rim, seed=0):
    """What people see on a closed helmet from near by: hammer marks, rivets along the cross and round the seams, a rolled lower edge."""
    parts = kit.flat(parts); dents(parts[0], 0.12, seed); ring = lambda z, a, b: [(V((math.cos(q) * a, 0.4 + math.sin(q) * b * (1.10 if math.sin(q) < 0 else 1.0), z + 1.4 * max(0, -math.sin(q)) ** 3 * (z < 0))), V((math.cos(q), math.sin(q), 0))) for q in np.linspace(0, 6.2832, 100)]; f = lambda x, z: (V((x, 0.4 - 11.2 * 1.10 * math.sqrt(max(0, 1 - (x / 9.5) ** 2)) - 0.5, z)), V((x * 0.1, -1, 0)).normalized())
    return parts + [tube([p for p, _ in ring(rim - 3, 8.95, 10.65)], [0.30] * 100, trim, seg=10, n=1), strip(ring(8.2, 9.0, 10.65), metal, 1.5, 0.12), rivets([(p + m * 0.2, m) for p, m in ring(8.2, 9.0, 10.65)], metal, 26, 0.28, 0.7), rivets([f(0, z) for z in np.linspace(rim - 2, 8.5, 12)], metal, 6, 0.24, 0.7), rivets([f(x, 1.6) for x in np.linspace(-7.8, 7.8, 14)], metal, 6, 0.24, 0.7)]
