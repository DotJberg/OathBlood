"""Where the side of a house is broken open, in pieces that fit every land and every size: `spill` is the gap in the wall with its stones on the ground outside, `breach` the hole in the edge of the roof above it. Both are for a west side; the game turns them round for an east side."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *
from homes import *

WOODS, DUST = (0x5a4632, 0x6a543b, 0x4b3a2a), (0x4d4131, 0x6a5b46)
EDGE, NEAR, FAR = -(TILE / 2 - FREE - WALL / 2), -0.30 * DEPTH, 0.40 * DEPTH  # the middle of the wall, and where the gap begins and ends
MID = (NEAR + FAR) / 2


def ragged(q, seed, k=1.0): return 1 + k * (0.10 * np.sin(3 * q + seed) + 0.08 * np.sin(7 * q + 2 * seed) + 0.05 * np.sin(13 * q))


def high(x, y):
    """The heap lies outside. The gap itself is low, so that it looks like a way in."""
    v = np.clip(1 - ((y - MID) / (0.62 * (FAR - NEAR))) ** 2, 0, 1); return 0.15 * v * np.clip(1 - np.abs(x - EDGE + 0.36) / 0.40, 0, 1)


def patch(cx, cy, left, right, deep, seed):
    """Places in a ragged round, from its middle to its edge: how far out, x and y."""
    r, q = np.meshgrid(np.linspace(0, 1, 40), np.linspace(-math.pi, math.pi, 200)); k = r * ragged(q, seed) * (1 + 0.02 * np.sin(41 * q)); k[-1] = k[0]; return r, cx + np.where(np.cos(q) < 0, left, right) * k * np.cos(q), cy + deep * k * np.sin(q)


def spill():
    rnd = np.random.default_rng(5); r, X, Y = patch(EDGE, MID, 0.66, 0.30, 0.56 * (FAR - NEAR), 2.0)
    k = np.clip(0.5 + 0.3 * np.sin(6 * X) * np.sin(5 * Y) + rnd.normal(0, 0.2, X.shape), 0, 1)[..., None]; skin(X, Y, 0.012 + high(X, Y), hue(DUST[0]) * (1 - k) + hue(DUST[1]) * k, paint(0x808080, kind="ashlar", tint=True, rough=0.95))
    # The broken end of the wall behind the gap, and its torn top before it.
    stonework(STONE_, 3, EDGE - WALL / 2 - 0.02, EDGE + WALL / 2 + 0.02, FAR, 0.0, LOW + 0.10, 0.12, 0.10, 0.12)
    stonework(STONE_, 4, FAR - 0.30, FAR, EDGE, 0.0, LOW + 0.05, WALL + 0.04, 0.10, 0.16, axis=1, top=lambda u: 0.06 + 1.1 * (u - FAR + 0.30))
    stonework(STONE_, 7, NEAR - 0.02, NEAR + 0.36, EDGE, 0.0, LOW + 0.10, WALL + 0.04, 0.10, 0.18, axis=1, top=lambda u: 0.50 - 1.15 * (u - NEAR))
    n = 110; x, y = EDGE - 0.38 + rnd.normal(0, 0.17, n), MID + rnd.normal(0, 0.40, n); m = 16; x, y = np.append(x, EDGE + rnd.uniform(-0.12, 0.26, m)), np.append(y, MID + rnd.uniform(-0.62, 0.62, m)); keep = (x > EDGE - 0.80) & (np.abs(y - MID) < 0.75); x, y = x[keep], y[keep]; n = len(x)
    s = rnd.uniform(0.07, 0.18, (n, 1)); many(np.column_stack([x, y, high(x, y) + 0.35 * s[:, 0]]), s * np.array((1.35, 1.0, 0.8)), STONE_ + (0xa29a88,), turn=np.column_stack([rnd.normal(0, 22, (n, 2)), rnd.uniform(0, 180, n)]), seed=8, bevel=0.014)
    wood = [timber(h) for h in WOODS]; beam((EDGE + 0.04, MID + 0.52, 0.36), (EDGE - 0.74, MID + 0.16, 0.10), 0.085, wood[0]); beam((EDGE - 0.10, MID - 0.62, 0.14), (EDGE - 0.66, MID - 0.36, 0.12), 0.065, wood[1])


def breach():
    rnd = np.random.default_rng(3); cx, cy, a, b, back = -0.46, MID, 0.60, 0.92, -0.80
    r, X, Y = patch(cx, cy, a, a, b, 1.0); X = np.maximum(X, back); n, m = X.shape; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); P = np.stack([X, Y, 0.02 + 0 * X], -1).reshape(-1, 3)
    solid(P, np.stack([i, i + 1, i + m + 1, i + m], 1), paint(0x0b0806, rough=1.0), rest=P + 15)  # far above the mud that kit.py puts at the feet of everything
    # The bare rafters: some broken off, one whole, one that hangs out over the wall.
    lit = (0x7d6348, 0x8b7053, 0x6b543c)
    def rafter(x0, y0, x1, y1, z0, z1, thick, k): l, t = math.hypot(x1 - x0, y1 - y0), math.degrees(math.atan2(y1 - y0, x1 - x0)); wooden([((x0 + x1) / 2, cy + (y0 + y1) / 2, (z0 + z1) / 2)], (l, thick, thick), (lit[k],), turn=np.array([[0.0, math.degrees(math.atan2(z0 - z1, l)), t]]), seed=k, bevel=0.008)
    for x, y0, y1, k in ((-0.66, 1.00, 0.34, 0), (-0.66, -0.98, -0.50, 1), (-0.36, 1.02, -1.00, 2), (-0.06, 0.86, 0.36, 1), (-0.06, -0.84, -0.12, 0)): rafter(x, y0, x + 0.03, y1, 0.09, 0.07, 0.075, k)
    rafter(-0.16, 0.44, -1.04, -0.10, 0.18, 0.05, 0.080, 1)
    for y, x0, x1 in ((0.62, -0.78, -0.10), (0.20, -0.38, 0.06), (-0.40, -0.74, -0.34), (-0.68, -0.40, 0.04)): rafter(x0, y, x1, y + 0.02, 0.13, 0.13, 0.034, 2)
    # Splinters along the torn edge, and the wall below it, which has lost its top.
    n = 90; q = np.linspace(-0.78 * math.pi, 0.78 * math.pi, n) + rnd.normal(0, 0.05, n); k = ragged(q, 1.0) * rnd.uniform(0.93, 1.05, n); l = rnd.uniform(0.08, 0.26, n)
    wooden(np.column_stack([cx + a * k * np.cos(q), cy + b * k * np.sin(q), np.full(n, 0.05)]), np.column_stack([l, rnd.uniform(0.02, 0.05, n), np.full(n, 0.02)]), WOODS + lit, turn=np.column_stack([np.zeros(n), rnd.normal(4, 6, n), 90 + rnd.normal(0, 22, n)]), seed=2, bevel=0.004)
    stonework(STONE_, 6, cy - 0.94, cy + 0.94, -0.745, 0.02, 0.24, WALL, 0.07, 0.17, axis=1, top=lambda u: 0.55 * max(0.0, abs(u - cy) - 0.42) + 0.02 * math.sin(23 * u))


THINGS = {"spill": spill, "breach": breach}
