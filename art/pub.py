"""The tavern behind the recruiting screen: a warm, crowded room at night, seen from a gallery, with guests of many factions.
blender -b -P art/pub.py -- [--rough] [--samples 24]   ->  data/art/interface/recruiting.png (3840 x 2400; --rough: build/art/pub/rough.png, half as wide)
The guests sit and stand along the back and the sides; the middle and the front of the floor stay empty and darker, because recruited squads appear there. Cut it from 16:10 down to 21:9 around the middle."""
import math, pathlib, random, sys, traceback
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, numpy as np
import kit, units, rig as R
from kit import V, paint, box, lathe, tube, ball, place, burning
from houses import beam, barrel, window
from homes import many, rug
from horde import flames, fire as fire_
from people import Head

ROOT = pathlib.Path(__file__).parent.parent
WOOD, DARK, STONE = (0x5a3f28, 0x644830, 0x503622, 0x6a4c32), (0x3a281a, 0x432e1e, 0x33231a), (0x6e675c, 0x7a7266, 0x625b52, 0x857c6e)
TABLE, SEAT = 0.80, 0.50  # how high a table top and a seat are


def timber(k=0): return paint(DARK[k % 3], kind="leather", grain=0.8)


def room():
    """Fourteen metres wide, eleven deep: boards, a stone foot under plastered walls, posts, two tie beams with lanterns."""
    W = 6.8; xs = np.arange(-W, W, 0.24) + 0.12; rnd = random.Random(3); at, size = [], []
    for x in xs:
        y = -5.0 + rnd.uniform(-2, 0)
        while y < 6: l = rnd.uniform(2.2, 3.6); at.append((x, y + l / 2, -0.02)); size.append((0.232, l - 0.008, 0.04)); y += l
    many(at, size, (0x3e2c1e, 0x463222, 0x38271b, 0x412f20), kind="leather", grain=0.8, bevel=0.004)
    plaster = paint(0x7a6444, rough=0.95)
    for a, s in (((0, 6.15, 2.2), (2 * W + 0.6, 0.3, 4.4)), ((-W - 0.15, 0.5, 2.2), (0.3, 11.6, 4.4)), ((W + 0.15, 0.5, 2.2), (0.3, 11.6, 4.4))): box(s, a, plaster, 0)
    at, size = [], []
    for row in range(4):  # the stone foot of the three walls
        for i in range(28): at.append((-W + (i + 0.5 * (row % 2)) * 0.5, 5.98, 0.14 + 0.27 * row)); size.append((0.48, 0.16, 0.25))
        for s in (-1, 1):
            for i in range(24): at.append((s * (W - 0.02), -5.5 + (i + 0.5 * (row % 2)) * 0.5, 0.14 + 0.27 * row)); size.append((0.16, 0.48, 0.25))
    many(at, size, STONE, turn=1.5, bevel=0.03, seed=2)
    for x in (-6.7, -3.3, -1.1, 1.1, 3.3, 6.7): beam((x, 5.9, 1.1), (x, 5.9, 4.3), 0.24, timber(1))
    for s in (-1, 1):
        for y in (-3.0, 0.2, 3.2): beam((s * (W - 0.1), y, 1.1), (s * (W - 0.1), y, 4.3), 0.24, timber(1))
        beam((s * (W - 0.08), -5.5, 1.16), (s * (W - 0.08), 6, 1.16), 0.16, timber(2))
    beam((-W, 5.92, 1.16), (W, 5.92, 1.16), 0.16, timber(2)); lamps = []
    for y, at_x in ((5.0, ()), (3.0, (-4.3, 3.4)), (1.0, (-3.1, 3.1))):  # low beams: a giant has to bend
        if y > 2: beam((-W, y, 3.05), (W, y, 3.05), 0.30, timber(0), 0.02)  # the nearest lanterns hang from a beam above the picture
        for x in at_x: lamps.append(lantern(x, y, 1.95, 2.90))
    box((2 * W, 11.6, 0.2), (0, 0.5, 3.6), paint(0x2a1e14, kind="leather", grain=0.8), 0)  # boards over the beams
    for x in (-3.3, -1.1, 1.1, 3.3):
        k = -1 if abs(x) > 2 and x < 0 or abs(x) < 2 and x > 0 else 1; beam((x, 5.88, 1.9), (x + k * 0.8, 5.88, 2.9), 0.14, timber(2))  # braces under the wall plate
    beam((-W, 4.7, 2.60), (W, 4.7, 2.60), 0.26, timber(1), 0.02)  # the low one that the giant ducks under
    for x in (-1.6, 1.5, 5.6): lamps.append(lantern(x, 4.7, 1.92, 2.47))
    for x in (-2.2, 2.2): window(x, 2.05, 0.9, 1.0, timber(2), 6.0)
    for n in paint(0x20282c, rough=0.35).node_tree.nodes:  # night behind the panes
        if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Color"].default_value = (0.015, 0.03, 0.16, 1); n.inputs["Emission Strength"].default_value = 0.03
    return lamps


def lantern(x, y, z, top):
    """Hangs on a chain from a beam. Gives the place of its light."""
    iron = paint(0x2a2826, metal=True, rough=0.6); tube([V((x, y, top)), V((x, y, z + 0.30))], [0.012, 0.012], iron, seg=6, n=1)
    lathe([(0.0, 0.30), (0.05, 0.28), (0.11, 0.23), (0.12, 0.22)], iron, 8, (x, y, z), raw=True); lathe([(0.10, 0.0), (0.11, 0.01), (0.11, 0.03), (0.0, 0.03)], iron, 8, (x, y, z), raw=True)
    for i in range(4): q = math.pi / 4 + i * math.pi / 2; tube([V((x + 0.10 * math.cos(q), y + 0.10 * math.sin(q), z + h)) for h in (0.02, 0.23)], [0.010, 0.010], iron, seg=6, n=1)
    ball((x, y, z + 0.12), (0.075, 0.075, 0.09), paint(0xff6a14, glow=6.0)); return (x, y, z + 0.12)


def table(x, y, long, across=False, wide=0.85):
    """A long table of boards on two trestles. `across`: it runs from left to right instead of from the back to the front."""
    sx, sy = (long, wide) if across else (wide, long); n = 4; cut = lambda i: ((x, y - wide / 2 + (i + 0.5) * wide / n, TABLE - 0.03) if across else (x - wide / 2 + (i + 0.5) * wide / n, y, TABLE - 0.03))
    many([cut(i) for i in range(n)], [(long, wide / n - 0.008, 0.06) if across else (wide / n - 0.008, long, 0.06)] * n, WOOD, turn=0.4, kind="leather", grain=0.8, seed=int(7 * x + y), bevel=0.012)
    for k in (-1, 1):
        c = V((x + k * (long / 2 - 0.4), y, 0)) if across else V((x, y + k * (long / 2 - 0.4), 0)); side = V((0, 1, 0)) if across else V((1, 0, 0))
        for s in (-1, 1): beam(c + side * s * (wide / 2 - 0.06), c + side * s * 0.10 + V((0, 0, TABLE - 0.06)), 0.09, timber(2))
        beam(c - side * (wide / 2 - 0.1) + V((0, 0, TABLE - 0.10)), c + side * (wide / 2 - 0.1) + V((0, 0, TABLE - 0.10)), 0.08, timber(2))


def stool(x, y, high=SEAT, r=0.19):
    lathe([(0, high), (r, high), (r + 0.01, high - 0.02), (r, high - 0.05), (0, high - 0.05)], paint(WOOD[1], kind="leather", grain=0.8), 14, (x, y, 0), raw=True)
    for i in range(3): q = 0.5 + i * 2.094; beam((x + r * 0.6 * math.cos(q), y + r * 0.6 * math.sin(q), high - 0.05), (x + r * 1.05 * math.cos(q), y + r * 1.05 * math.sin(q), 0), 0.045, timber(2), 0.004)


def mug(x, y, z, size=1.0, seed=0):
    """A wooden tankard with foam on it."""
    r = 0.052 * size; lathe([(0, 0), (r, 0), (r * 1.04, 0.01), (r * 0.94, 0.15 * size), (r * 0.80, 0.15 * size), (r * 0.80, 0.13 * size), (0, 0.13 * size)], paint(WOOD[seed % 4], kind="leather", grain=0.6), 14, (x, y, z), raw=True)
    for h in (0.03, 0.12): lathe([(r * 1.0, (h - 0.008) * size), (r * 1.08, h * size), (r * 1.0, (h + 0.008) * size)], paint(0x3a3835, metal=True, rough=0.6), 14, (x, y, z), raw=True)
    q = seed * 2.4; d = V((math.cos(q), math.sin(q), 0)); c = V((x, y, z)); tube([c + d * r * 0.95 + V((0, 0, 0.12 * size)), c + d * r * 1.7 + V((0, 0, 0.10 * size)), c + d * r * 1.7 + V((0, 0, 0.05 * size)), c + d * r * 0.98 + V((0, 0, 0.03 * size))], [0.011 * size] * 4, paint(WOOD[2], kind="leather"), seg=8)
    ball((x, y, z + 0.14 * size), (r * 0.82, r * 0.82, 0.022 * size), paint(0xe8dcc0, rough=0.9))


def candle(x, y, z, lamps):
    """A stub of tallow on a dish, burning. Adds the place of its light to `lamps`."""
    lathe([(0.0, 0.008), (0.06, 0.006), (0.075, 0.018), (0.07, 0.0), (0.0, 0.0)], paint(0x4a4038, metal=True, rough=0.6), 12, (x, y, z), raw=True); tube([V((x, y, z)), V((x, y, z + 0.09))], [0.019, 0.017], paint(0xd8cca8, kind="skin"), seg=8, n=1)
    ball((x, y, z + 0.125), (0.012, 0.012, 0.030), paint(0xffc060, glow=20.0)); lamps.append((x, y, z + 0.16))


def bottle(x, y, z, k=0): lathe([(0.0, 0.0), (0.040, 0.003), (0.042, 0.13), (0.016, 0.19), (0.015, 0.26), (0.020, 0.265), (0.0, 0.27)], paint((0x2c4a2a, 0x5a3a1c, 0x24323c)[k % 3], rough=0.12), 14, (x, y, z), raw=True)


def flame(colour, glow):
    """Fire that adds its light to what is behind it: where tongues lie over each other it burns brighter, and their edges fade out."""
    m = bpy.data.materials.new("flame"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; e, c, x, w, p = (N.new(f"ShaderNode{n}") for n in ("Emission", "BsdfTransparent", "AddShader", "LayerWeight", "Math"))
    e.inputs[0].default_value = (*colour, 1); p.operation = "MULTIPLY"; p.inputs[1].default_value = glow; w.inputs[0].default_value = 0.35; L.new(w.outputs["Facing"], p.inputs[0]); p2 = N.new("ShaderNodeMath"); p2.operation = "SUBTRACT"; p2.inputs[0].default_value = glow; L.new(p.outputs[0], p2.inputs[1]); L.new(p2.outputs[0], e.inputs[1])  # bright where we look straight at it, nothing at its rim
    L.new(e.outputs[0], x.inputs[0]); L.new(c.outputs[0], x.inputs[1]); L.new(x.outputs[0], N["Material Output"].inputs[0]); return m


def hearth(x):
    """In the back wall: a stone mouth with a fire in it. Gives the place of its light."""
    at, size = [], []
    for i in range(7):
        for k in (-1, 1): at.append((x + k * 1.05, 5.72, 0.15 + 0.3 * i)); size.append((0.42, 0.55, 0.28))
    for i in range(6): at.append((x - 0.95 + 0.38 * i, 5.72, 2.26)); size.append((0.37, 0.60, 0.34))
    for i in range(8): at.append((x - 0.9 + 0.26 * i, 5.80, 2.62)); size.append((0.25, 0.42, 0.4))
    many(at, size, STONE, turn=2.0, bevel=0.04, seed=5); box((1.7, 0.2, 2.1), (x, 5.92, 1.05), paint(0x0c0908, rough=1.0), 0); box((2.6, 0.9, 0.08), (x, 5.5, 0.04), paint(STONE[2], kind="ashlar"), 0.02)
    box((2.7, 0.7, 0.10), (x, 5.66, 2.50), timber(0), 0.02)
    for i, (dx, t) in enumerate(((-0.25, 12), (0.2, -18), (0.0, 80))): place(tube([V((-0.36, 0, 0)), V((0.36, 0, 0))], [0.075, 0.068], paint(0x241812, kind="leather", grain=0.9), seg=10, n=1), (x + dx, 5.55, 0.17 + 0.09 * (i == 2)), (0, 8 * (i == 2), t))
    rnd = random.Random(8); outer, core = flame((1.0, 0.16, 0.02), 1.1), flame((1.0, 0.50, 0.08), 1.9)  # many thin tongues one sees through, a bright heart, sparks
    for k in range(26):
        inner = k % 3 == 0; dx = rnd.uniform(-0.5, 0.5) * (0.55 if inner else 1); tall = rnd.uniform(0.35, 0.95) * (1 - 0.8 * abs(dx)) * (0.6 if inner else 1); r_ = rnd.uniform(0.045, 0.085) * (0.8 if inner else 1); a = rnd.uniform(0, 6.28); y_ = 5.5 + rnd.uniform(-0.12, 0.12)
        tube([V((x + dx + 0.10 * tall * math.sin(a + 3.2 * t), y_, 0.14 + tall * t)) for t in (0, 0.2, 0.45, 0.7, 0.88, 1.0)], [r_ * q for q in (0.8, 1.0, 0.8, 0.5, 0.25, 0.03)], core if inner else outer, seg=10, n=6)
    for k in range(9): ball((x + rnd.uniform(-0.5, 0.5), 5.5 + rnd.uniform(-0.1, 0.1), rnd.uniform(0.9, 1.7)), 0.012, paint(0xffa040, glow=8.0))
    for dx, t in ((-0.45, 70), (0.42, 100)): place(tube([V((-0.3, 0, 0)), V((0.3, 0, 0))], [0.07, 0.06], paint(0x1a120e, kind="leather", grain=0.9), seg=10, n=1), (x + dx, 5.5, 0.13), (0, 0, t))
    [ball((x - 0.4 + 0.11 * i, 5.5 + 0.1 * math.sin(i * 2.1), 0.10), (0.05, 0.05, 0.03), paint(0xff5a14, glow=6.0)) for i in range(8)]
    for n in fire_().node_tree.nodes:
        if n.type == "EMISSION": n.inputs[0].default_value = (1.0, 0.30, 0.05, 1); n.inputs[1].default_value = 2.2  # seen close, a camp fire's glow burns out to white
    return (x, 5.0, 0.7)


def bar(x0, x1, y):
    """The counter before the back wall, kegs on a rack behind it, bottles on a shelf."""
    n = int((x1 - x0) / 0.3); many([(x0 + (i + 0.5) * (x1 - x0) / n, y, 0.53) for i in range(n)], ((x1 - x0) / n - 0.006, 0.12, 1.06), WOOD, turn=0.3, kind="leather", grain=0.8, bevel=0.008, seed=4)
    box((x1 - x0 + 0.2, 0.72, 0.07), ((x0 + x1) / 2, y + 0.24, 1.10), paint(0x4a301c, kind="leather", grain=0.8, rough=0.45), 0.02); box((0.12, 0.7, 1.06), (x0 + 0.06, y + 0.30, 0.53), timber(2), 0.01); box((0.12, 0.7, 1.06), (x1 - 0.06, y + 0.30, 0.53), timber(2), 0.01)
    iron = paint(0x2f2c2a, metal=True, rough=0.6); wood = paint(0x6a4a2c, kind="leather", grain=0.8)
    for i, x in enumerate(np.arange(x0 + 0.6, x1 - 0.3, 1.05)): barrel(x, 5.45, 0.36, wood, iron, 1.25, tip=0.0); beam((x - 0.4, 5.5, 0.0), (x - 0.4, 5.5, 1.25), 0.10, timber(2)); beam((x + 0.4, 5.5, 0.0), (x + 0.4, 5.5, 1.25), 0.10, timber(2))
    beam((x0, 5.5, 1.20), (x1, 5.5, 1.20), 0.10, timber(1)); box((x1 - x0, 0.24, 0.04), ((x0 + x1) / 2, 5.80, 2.55), timber(0), 0.008)
    for i, x in enumerate(np.arange(x0 + 0.2, x1 - 0.1, 0.21)):
        if i % 7 != 5: bottle(x, 5.80, 2.57, i * 7 % 5)
    for i, x in enumerate((x0 + 0.3, x0 + 1.1, x0 + 2.2, x1 - 0.5)): mug(x, y + 0.20 + 0.1 * (i % 2), 1.135, seed=i)


# ---------------------------------------------------------------- the guests

def held(f, far=0.26):
    """The things a fighter holds: parts that hang on a hand or the shield arm and reach further than a hand does."""
    out = []
    for o, a, b in f.parts:
        I, W = f.I[a:b], f.W[a:b]; n = f.names[np.bincount(I[W > 0.5] if (W > 0.5).any() else I.ravel()).argmax()]
        if n in ("shield", "string", "arrow", "limbU", "limbD") or n in ("handR", "handL") and np.linalg.norm(f.X[a:b] - np.asarray(f.rig.bones[n][1], np.float32), axis=1).max() > far: out.append(o)
    return out


def sit(f, lean=8, **more):
    """Controls of a fighter on a seat: the hips at seat height, the feet before it."""
    g = f.rig; drop = (SEAT + 0.10) / f.size - g.bones["pelvis"][1][2]; drop = min(drop, 0.0) / g.legs
    return {**f.guard, "root": (0, 0.0, drop), "hips": (-6, 0, 0), "spine": (lean, 0, 0), "head": (-lean * 0.5, 0, 0), "footL": (0.05, -0.34, 0), "footR": (-0.05, -0.34, 0), "kneeL": (0.3, -1, 0.2), "kneeR": (-0.3, -1, 0.2), "handL": (0.26, -0.40, 1.22), "handR": (-0.26, -0.40, 1.22), "elbowL": (0.7, 0.2, -0.8), "elbowR": (-0.7, 0.2, -0.8), **more}


def stand(f, **more): return {**f.guard, "handL": (0.30, -0.10, 0.98), "handR": (-0.30, -0.10, 0.98), "elbowL": (0.6, 0.8, -0.5), "elbowR": (-0.6, 0.8, -0.5), **more}


# who, variant, how (sit or stand), controls, facing (0 looks at us, 90 to the right, -90 to the left, 180 away), place, what he keeps in his hands
CALM = {"young-giants": 0x7a4a3a}  # a faction colour that shouts in a dark room
LAUGH = dict(jaw=(16, 0, 0), spine=(-8, 0, 0), head=(-12, 0, 0))
GUESTS = [
    # the left table: two dwarves arm-wrestle, a goblin and a badger watch
    ("hammerers", "a", sit, dict(spine=(16, 0, -10), handR=(-0.02, -0.46, 1.36), elbowR=(-0.2, -0.2, -1), handL=(0.34, -0.36, 1.16), head=(-6, 0, 4)), 90, (-3.12, 3.75, 0), False),
    ("axe-guard", "b", sit, dict(spine=(16, 0, 10), handR=(-0.40, -0.44, 1.36), elbowR=(-0.5, -0.2, -1), handL=(0.30, -0.40, 1.16), head=(-6, 0, -4)), -90, (-1.88, 3.57, 0), False),
    ("goblins", "a", stand, dict(handR=(-0.30, -0.20, 1.66), handL=(0.30, -0.20, 1.62), spine=(-6, 0, 0), jaw=(14, 0, 0)), 40, (-2.3, 5.5, 0), "R"),
    ("badgerkin", "a", sit, dict(spine=(12, 0, -14), head=(0, 0, -20)), -90, (-1.85, 4.75, 0), False),
    # the middle table: an orc and a man at dice, a wolf and an elf behind them
    ("raiders", "a", sit, dict(spine=(18, 0, -8), handR=(-0.10, -0.52, 1.20), handL=(0.36, -0.30, 1.10), head=(8, 0, 0)), 90, (1.08, 3.7, 0), False),
    ("militia", "b", sit, dict(spine=(10, 0, 8), handR=(-0.30, -0.30, 1.50), elbowR=(-0.8, 0.1, -0.6), handL=(0.30, -0.42, 1.16), head=(6, 0, 0)), -90, (2.32, 3.7, 0), "R"),
    ("bullkin", "a", stand, dict(spine=(20, 0, 0), head=(8, 0, 0), handR=(-0.30, -0.34, 1.26)), -20, (0.4, 5.35, 0), "R"),
    # a giant bent under the beams, at the back
    ("young-giants", "a", stand, dict(spine=(44, 0, 6), head=(-6, 6, 14), hips=(10, 0, 0), handR=(-0.36, -0.30, 1.12), handL=(0.40, -0.16, 1.00)), -14, (3.25, 5.3, 0), False),
    # the bar: a bear keeps it, a cat sits on it, a rat, a penguin and a tin soldier before it
    ("bearkin", "a", stand, dict(handR=(-0.30, -0.36, 1.26), handL=(0.34, -0.34, 1.18), spine=(8, 0, 0)), 6, (5.1, 5.0, 0), "R"),
    ("catkin", "c", sit, dict(spine=(2, 0, 0), handR=(-0.26, -0.20, 1.02), handL=(0.26, -0.20, 1.02)), 10, (4.3, 4.99, 1.14 - SEAT - 0.02), False),
    ("cutpurses", "a", stand, dict(spine=(6, 0, 14), handL=(0.30, -0.30, 1.20), head=(0, 0, 20)), 150, (3.8, 3.75, 0), False),
    ("tin-soldiers", "a", stand, dict(), 30, (5.2, 3.9, 0), True),
    # the fire: a saurian warms its hands, an owl sits by, a fox with her lantern, a dwarf and a hare with their mugs
    ("scale-guard", "a", stand, dict(handR=(-0.20, -0.50, 1.16), handL=(0.20, -0.50, 1.16), spine=(12, 0, 0), elbowL=(0.7, 0.2, -0.8), elbowR=(-0.7, 0.2, -0.8)), -105, (-3.0, 5.3, 0), False),
    ("owlkin", "a", sit, dict(spine=(4, 0, 0), head=(0, 0, -24)), 50, (-5.1, 4.7, 0), False),
    ("foxkin", "a", stand, dict(), 40, (-4.5, 3.6, 0), True),
    ("clansmen", "a", stand, dict(handR=(-0.26, -0.36, 1.30), head=(0, 0, -16), jaw=(14, 0, 0)), 70, (-4.5, 3.0, 0), "R"),
    ("harekin", "a", stand, dict(handL=(0.26, -0.36, 1.26), head=(0, 0, 14)), -80, (-3.7, 3.05, 0), "L"),
    # music on the right: a piper, a drummer, a mushroom that listens, a small one that dances
    ("pipers", "a", stand, dict(), -60, (4.2, 2.7, 0), True),
    ("sprouts", "a", stand, dict(handR=(-0.40, -0.10, 1.50), handL=(0.40, -0.10, 1.50), spine=(0, 8, 0), footL=(0, -0.05, 0.10)), 75, (-1.75, 2.3, 0), False),
    # on their feet in the middle of the room: an orc tells an elf a joke, a captain and a thane drink to each other, a hog joins the dwarves
    ("brutes", "a", stand, {**LAUGH, "two": (0, 0, 0), "handR": (-0.30, -0.44, 1.30), "handL": (0.34, -0.58, 1.14), "haftL": (1, 0, 0.2), "elbowL": (0.4, 0.3, -1), "elbowR": (-0.7, 0.6, -0.6), "spine": (-4, 0, -8)}, 38, (-0.8, 2.3, 0), "R"),
    ("glade-runners", "b", stand, dict(handR=(-0.24, -0.34, 1.34), head=(0, 0, -8), spine=(-4, 0, 0)), -36, (0.15, 2.3, 0), "R"),
    ("footmen", "a", stand, dict(handR=(-0.20, -0.44, 1.72), elbowR=(-0.8, 0.1, -0.5), head=(-6, 0, 0), jaw=(10, 0, 0)), 75, (2.9, 2.2, 0), "R"),
    ("thane", "a", stand, dict(handR=(-0.20, -0.44, 1.78), elbowR=(-0.8, 0.1, -0.5), head=(-14, 0, 0), jaw=(12, 0, 0)), -78, (3.6, 2.3, 0), "R"),
    ("hogkin", "a", stand, {**LAUGH, "handR": (-0.30, -0.34, 1.30)}, 60, (-4.0, 2.2, 0), "R"),
    # the frame below, dark and near: backs at two tables in the corners, a face across each
    ("badgerkin", "b", sit, dict(spine=(14, 0, 6), head=(0, 0, 10)), 180, (-1.75, -1.05, 0), False),
    ("raiders", "b", sit, dict(spine=(14, 0, -6), head=(0, 0, -10)), 180, (1.95, -1.05, 0), False),
]


def guest(i, name, v, how, change, facing, at, keeps):
    real = units.UNITS[name]
    for k in [k for k in kit._paints if isinstance(k, tuple) and kit.TEAM in k]: del kit._paints[k]  # each guest wears the colour of its own faction
    kit.cast = (real.__module__.replace("__main__", "units"), name, i % 3); kit.team_hex = CALM.get(name, real.card["team"]); Head.made.clear()
    if name == "brutes":  # the orc tells a tale: his left hand is open
        import orcs; fist = orcs.hand; orcs.hand = lambda g, s, mat, grip, **more: fist(g, s, mat, grip, **(dict(more, curl=(12, 22, 18), spread=0.5) if s == "L" else more))
    try: f = real(v).freeze()
    finally:
        if name == "brutes": orcs.hand = fist
    g = {**how(f), **change}; pose = R.play(f.rig, lambda t: g, 1, False)[0]; Q = f.points(pose, facing, (at[0], at[1], 0)); Q[:, 2] += at[2]; f.show(Q)
    if name == "glowcaps":  # its bowl is a lamp on the board; here it only smoulders
        for m in bpy.data.materials:
            for n in (m.node_tree.nodes if m.use_nodes and (lambda k: k[3] and isinstance(k[0], int) and ((k[0] >> 8) & 255) > max(k[0] >> 16, k[0] & 255))(kit._made.get(m.name, (0,) * 4)) else ()):  # the green ones only
                if n.type == "BSDF_PRINCIPLED" and not m.get("calm"): n.inputs["Emission Strength"].default_value *= 0.25; m["calm"] = 1
    hand = lambda s: R.turn(yaw=facing) @ pose[f"hand{s}"][1] * f.size + np.array(at)
    if keeps is not True:
        for o in held(f, 0.5 if name == "brutes" else 0.26): o.hide_render = True
    for o, *_ in f.parts:  # no skill lights in a tavern: whatever glows blue is put out
        for m in getattr(o.data, "materials", ()):
            key = kit._made.get(m.name) if m else None; key = next((k for k, v in kit._paints.items() if v is m and k[0] == "burning"), (0,) * 4)[1:] + (1, 1) if m and not key else key
            if key and isinstance(key[0], int) and key[3] and (key[0] & 255) > 1.3 * (key[0] >> 16) and (key[0] & 255) >= 0.75 * ((key[0] >> 8) & 255): o.hide_render = True
    if keeps in ("R", "L"):
        h = hand(keeps); big = name == "brutes"; ahead = R.turn(yaw=facing) @ np.array((0, -0.10 * big, 0))  # a big mug before a big fist, or it is lost in it
        mug(h[0] + ahead[0], h[1] + ahead[1], h[2] - (0.12 if big else 0.05), 1.6 if big else 1.0, seed=i)
    if how is sit and name != "catkin": back = R.turn(yaw=facing) @ np.array((0, 0.06, 0)); stool(at[0] + back[0], at[1] + back[1])
    return f, hand


def lights(lamps, fire):
    s = bpy.context.scene; s.render.film_transparent = False
    for o in list(s.objects):
        if o.type == "LIGHT": bpy.data.objects.remove(o)
    N = s.world.node_tree.nodes
    for n in list(N):
        if n.type not in ("BACKGROUND", "OUTPUT_WORLD"): N.remove(n)
    N["Background"].inputs[0].default_value = (0.05, 0.06, 0.10, 1); N["Background"].inputs[1].default_value = 0.015
    for k, m in kit._paints.items():  # fires made for the board burn out to white from this near, and the mushroom's bowl is a lamp there
        if isinstance(k, tuple) and k[0] == "burning" and k[2] not in (1.61, 3.01):
            red, green, blue = k[1] >> 16, (k[1] >> 8) & 255, k[1] & 255
            for n in m.node_tree.nodes:
                if n.type == "EMISSION" and red > green > blue: n.inputs[0].default_value = (1.0, 0.26, 0.04, 1); n.inputs[1].default_value = 1.6
                elif n.type == "EMISSION" and green > red: n.inputs[1].default_value = 0.12
    for m in bpy.data.materials:
        k = kit._made.get(m.name)
        if k and k[3] and isinstance(k[0], int) and ((k[0] >> 8) & 255) > 1.2 * max(k[0] >> 16, k[0] & 255):
            for n in m.node_tree.nodes:
                for i in n.inputs:
                    if i.name == "Emission Strength":
                        for l in list(i.links): m.node_tree.links.remove(l)
                        i.default_value = 0.12
    def lamp(at, watts, colour, r):
        d = bpy.data.lights.new("l", "POINT"); d.energy = watts; d.color = colour; d.shadow_soft_size = r; o = bpy.data.objects.new("l", d); s.collection.objects.link(o); o.location = at
    for at in lamps: lamp((at[0], at[1], at[2] - (0.22 if at[2] > 1.5 else 0)), (150 if at[2] > 1.5 else 22 if at[1] > 0 else 3), (1.0, 0.60, 0.28), 0.10 if at[2] > 1.5 else 0.03)
    lamp((-0.3, 1.2, 2.35), 110, (1.0, 0.62, 0.32), 0.25)  # on the faces of the two in the middle, as from a lantern above the picture
    lamp(fire, 2000, (1.0, 0.42, 0.14), 0.35)
    smoke = box((13.4, 8.0, 1.3), (0, 1.5, 2.55), None, 0); m = bpy.data.materials.new("smoke"); m.use_nodes = True; N = m.node_tree.nodes; v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = 0.018; v.inputs["Color"].default_value = (0.8, 0.75, 0.7, 1)
    N.remove(N["Principled BSDF"]); m.node_tree.links.new(v.outputs[0], N["Material Output"].inputs["Volume"]); smoke.data.materials.clear(); smoke.data.materials.append(m)  # smoke hangs under the beams
    d = bpy.data.lights.new("fill", "AREA"); d.energy = 12; d.size = 9; d.color = (0.55, 0.62, 1.0); o = bpy.data.objects.new("fill", d); s.collection.objects.link(o); o.location = (0, -7, 7.5); o.rotation_euler = (V((0, 3, 0)) - V(o.location)).to_track_quat("-Z", "Y").to_euler()  # so that the dark is not black


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; rough = "--rough" in args; samples = int(args[args.index("--samples") + 1]) if "--samples" in args else (12 if rough else 48)
    kit.clear(); kit.fine = True; kit.team_hex = 0x2f62c0; lamps = room(); fire = hearth(-4.3)
    table(-2.5, 4.2, 2.4); table(1.7, 4.3, 2.4); bar(3.4, 5.7, 4.4); table(-2.2, -0.3, 2.0, True); table(2.4, -0.3, 2.0, True)
    rug(0.0, 1.15, 0.0, 2.6, 1.2, (0x4a1c18, 0x6a4a26, 0x241a1c), 4)
    for x, y, z in ((-2.5, 4.95, TABLE), (1.7, 4.4, TABLE), (-2.3, -0.25, TABLE), (2.5, -0.25, TABLE), (4.4, 4.62, 1.135), (-4.1, 2.85, 0.63)): candle(x, y, z, lamps)
    for i, (x, y) in enumerate(((-2.6, 3.3), (-2.3, 4.6), (-2.7, 5.1), (1.5, 4.75), (1.9, 5.1), (1.6, 3.3), (-2.7, -0.1), (-1.7, -0.5), (1.9, -0.1), (2.9, -0.5))): mug(x, y, TABLE, seed=i)
    for i, (x, y) in enumerate(((1.62, 3.78), (1.78, 3.62), (1.66, 3.55))): box((0.06, 0.06, 0.06), (x, y, TABLE + 0.03), paint(0xe8e0c8, kind="bone"), 0.006, (0, 0, 30 * i))
    for i, (x, y, r) in enumerate(((-4.1, 2.85, 0.26),)): barrel(x, y, r, paint(0x6a4a2c, kind="leather", grain=0.8), paint(0x2f2c2a, metal=True, rough=0.6))
    for x, y, r_, z in ((-1.25, 5.5, 0.36, 0), (-0.53, 5.55, 0.33, 0), (-0.9, 5.5, 0.26, 0.82)): barrel(x, y, r_, paint(0x6a4a2c, kind="leather", grain=0.8), paint(0x2f2c2a, metal=True, rough=0.6), z)
    for i, who in enumerate(GUESTS):
        try: guest(i, *who); print(f"GUEST {who[0]}", flush=True)
        except Exception: print(f"MISSING guest {who[0]}", flush=True); traceback.print_exc()
    w = 1920 if rough else 3840; kit.studio((w, w * 10 // 16), 2.7, 0, samples); lights(lamps, fire); s = bpy.context.scene; s.cycles.max_bounces = 6
    cam = s.camera; cam.data.type = "PERSP"; cam.data.lens = 34; cam.data.sensor_width = 36; cam.location = (0, -5.2, 3.0); cam.rotation_euler = (V((0, 5.62, 0)) - V(cam.location)).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 9.0; cam.data.dof.aperture_fstop = 0.8  # the near tables go soft
    out = ROOT / ("build/art/pub/rough.png" if rough else "data/art/interface/recruiting.png"); out.parent.mkdir(parents=True, exist_ok=True)
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGB"; s.render.filepath = str(out); bpy.ops.render.render(write_still=True); print(f"CARD pub -> {out}", flush=True)


if __name__ == "__main__": main()
