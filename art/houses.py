"""Parts of houses: beams, windows, ladders, barrels, chimneys. The houses themselves are in `homes.py`."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *
from plants import *
from walls import spans, fieldstone

def timber(hex): return paint(hex, kind="leather", grain=0.8)


def beam(a, b, thick, mat, bevel=0.008):
    """A squared timber from a to b."""
    a, b = V(a), V(b); return aim(box((thick, thick, (b - a).length), (0, 0, (b - a).length / 2), mat, bevel), a, b - a)


def window(x, z, wide, high, wood, y, lit=False, shutters=None, day=False):
    """A small window of leaded panes, dark by day. In a few a lamp burns. `day` is how it looks from inside."""
    box((wide + 0.05, 0.05, high + 0.05), (x, y - 0.045, z), wood, 0.006); box((wide, 0.05, high), (x, y - 0.050, z), paint(0x63452a, glow=0.09, rough=0.5) if lit else paint(0x8c948c, glow=0.30) if day else paint(0x20282c, rough=0.35), 0); lead = paint(0x4a4a46 if not lit else 0x2a211a, rough=0.7); a, b, g = wide / 2, high / 2, 0.085
    for k in (-1, 1):  # crossed lines: x + k z = c
        for i in range(-9, 10):
            c = i * g; ends = [(u, k * (c - u)) for u in (-a, a) if abs(c - u) <= b] + [(c - k * v, v) for v in (-b, b) if abs(c - k * v) < a]
            if len(ends) > 1: (p, q), (r, s) = ends[0], ends[-1]; beam((x + p, y - 0.076, z + q), (x + r, y - 0.076, z + s), 0.007, lead, 0)
    box((0.016, 0.05, high), (x, y - 0.056, z), wood, 0); box((wide + 0.10, 0.09, 0.03), (x, y - 0.06, z - high / 2 - 0.03), wood, 0.006)
    if shutters:
        for s in (-1, 1): box((wide * 0.55, 0.025, high + 0.03), (x + s * (wide * 0.80 + 0.03), y - 0.05, z), shutters, 0.006, (0, 0, s * 12))


def ladder(x, z, wood, y, high, lean=0.16):
    for s in (-1, 1): beam((x + s * 0.075, y - lean, z), (x + s * 0.070, y, z + high), 0.026, wood, 0.004)
    for i in range(1, int(high / 0.13)): t = i * 0.13 / high; beam((x - 0.08, y - lean * (1 - t), z + t * high), (x + 0.08, y - lean * (1 - t), z + t * high), 0.020, wood, 0.003)


def barrel(x, y, size, wood, iron, z=0.0, tip=None):
    """Staves and hoops. `tip` lays it on its side, turned by that many degrees."""
    parts = [lathe([(size * 0.80, 0), (size * 0.98, size * 0.7), (size, size * 1.2), (size * 0.98, size * 1.7), (size * 0.80, size * 2.4), (size * 0.74, size * 2.4), (size * 0.72, size * 2.30), (0, size * 2.30)], wood, 28, wobble=lambda q, k: 1 - 0.035 * (abs(math.sin(q * 7)) < 0.18), raw=True)]
    for h, r in ((0.35, 0.93), (0.85, 1.01), (1.55, 1.01), (2.05, 0.93)): parts.append(lathe([(size * r * 0.98, size * (h - 0.09)), (size * r * 1.035, size * (h - 0.08)), (size * r * 1.035, size * (h + 0.08)), (size * r * 0.98, size * (h + 0.09))], iron, 28, raw=True))
    return place(parts, (x, y, z)) if tip is None else place(place(parts, (0, 0, -size * 1.2), (0, 0, 0)), (x, y, z + size), (90, 0, tip))


def chimney(mats, x, y, z, high, seed=3):
    rnd = random.Random(seed); n = round(high / 0.085)
    for i in range(n):
        for s in (-1, 1): box((0.13, 0.22, 0.08), (x + s * 0.068, y, z + (i + 0.5) * 0.085), rnd.choice(mats), 0.010, (0, 0, rnd.uniform(-2, 2)))
    box((0.34, 0.29, 0.05), (x, y, z + n * 0.085 + 0.02), mats[0], 0.010); box((0.16, 0.13, 0.02), (x, y, z + n * 0.085 + 0.046), paint(0x100d0b), 0)
