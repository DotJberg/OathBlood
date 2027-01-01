"""Recruiting: the tavern's front door, the yard behind it at night, and the layers of a unit that comes in or waits outside.
The dear pictures are made once for all units; a unit adds only a few small frames, and the game puts them together (art/recruit_film.py does the same for a film).

blender -b -P art/recruit.py -- door [--frames 0-19]    build/art/recruit/door/NNN.png: the door swings open; light.png: only the light that falls in, for the level's colour
blender -b -P art/recruit.py -- out [--frames 0-47]     out/NNN.png: through the door into the yard; the last one is the left end of yard.png
blender -b -P art/recruit.py -- yard                    yard.png, 3200 wide: the game slides along it to the unit
blender -b -P art/recruit.py -- enter footmen           units/footmen.enter.png: the leader walks towards us in 12 frames, then stands on guard and at ease; two thirds of the size
blender -b -P art/recruit.py -- wait chained-dragon     units/chained-dragon.wait.png: its 6 idle frames in the yard; --roar adds the 8 of its attack, for a legendary unit
--samples N for a fast look. Each call writes its places into a .json beside the pictures."""
import json, math, pathlib, random, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, numpy as np
from bpy_extras.object_utils import world_to_camera_view
import kit, moves, pub, units, rig as R
from kit import V, paint, box, tube, ball
from houses import beam, barrel, window
from homes import many
from people import Head

OUT = pub.ROOT / "build/art/recruit"
W, H, WIDE, LENS = 1920, 1080, 3840, 32
OUT_N, SLIDE, LAP = 48, 2.4, 0.5                                   # frames of the way out; seconds the picture slides to the unit; how long both run together, so the camera never stands still
DOOR, HALF, HIGH = 4.0, 0.85, 2.3                                  # the door wall's inner face, half the opening's width, its height
EYE, LOOK = (0, -3.5, 1.45), (0, DOOR, 1.2)                        # the camera in the room
YARD_EYE, YARD_YAW, YARD_PITCH = (0, 7.0, 1.7), math.degrees(math.atan((WIDE - W) / 2 / (W * LENS / 36))), 3.0  # outside: turned so that the wide picture's left end looks straight out of the door
STOP, MATES = (0, 1.5, 0), ((-0.75, 1.3), (0.7, 1.9))              # where the leader stops; his mates, to the side and behind
far = lambda d: (YARD_EYE[0] + d * math.sin(math.radians(2 * YARD_YAW)), YARD_EYE[1] + d * math.cos(math.radians(2 * YARD_YAW)), 0)
WAIT = far(12.0)                                                   # where a great beast waits: the middle of the wide picture's right end
WARM = (1.0, 0.60, 0.28)


def ease(t): return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the set

def room():
    """The end of the tavern with its front door, in the pub's own wood, stone and plaster. Gives the door (an empty to turn) and the places of the lamps."""
    X = 5.4; rnd = random.Random(5); at, size = [], []
    for x in np.arange(-X, X, 0.24) + 0.12:
        y = -6.5 + rnd.uniform(-2, 0)
        while y < DOOR: l = rnd.uniform(2.2, 3.6); at.append((x, y + l / 2, -0.02)); size.append((0.232, l - 0.008, 0.04)); y += l
    many(at, size, (0x3e2c1e, 0x463222, 0x38271b, 0x412f20), kind="leather", grain=0.8, bevel=0.004)
    plaster = paint(0x7a6444, rough=0.95); side = (X - HALF) / 2 + 0.3
    for s in (-1, 1): box((2 * side, 0.3, 3.7), (s * (HALF + side), DOOR + 0.15, 1.85), plaster, 0); box((0.3, 11, 3.7), (s * (X + 0.15), -1.2, 1.85), plaster, 0)
    box((2 * HALF, 0.3, 3.7 - HIGH), (0, DOOR + 0.15, (3.7 + HIGH) / 2), plaster, 0)
    at, size = [], []
    for row in range(4):  # the stone foot
        for i in range(22):
            x = -X + (i + 0.5 * (row % 2)) * 0.5
            if abs(x) > HALF + 0.42: at.append((x, DOOR - 0.02, 0.14 + 0.27 * row)); size.append((0.48, 0.16, 0.25))
        for s in (-1, 1):
            for i in range(22): at.append((s * (X - 0.02), -6.8 + (i + 0.5 * (row % 2)) * 0.5, 0.14 + 0.27 * row)); size.append((0.16, 0.48, 0.25))
    many(at, size, pub.STONE, turn=1.5, bevel=0.03, seed=2)
    for x in (-X + 0.1, -3.4, -HALF - 0.12, HALF + 0.12, 3.4, X - 0.1): beam((x, DOOR - 0.1, 0), (x, DOOR - 0.1, 3.6), 0.24, pub.timber(1))
    beam((-HALF, DOOR - 0.12, HIGH + 0.11), (HALF, DOOR - 0.12, HIGH + 0.11), 0.22, pub.timber(0)); beam((-X, DOOR - 0.08, 1.16), (-HALF - 0.24, DOOR - 0.08, 1.16), 0.16, pub.timber(2)); beam((HALF + 0.24, DOOR - 0.08, 1.16), (X, DOOR - 0.08, 1.16), 0.16, pub.timber(2))
    for s in (-1, 1):
        for y in (-2.6, 0.6): beam((s * (X - 0.1), y, 1.1), (s * (X - 0.1), y, 3.6), 0.24, pub.timber(1))
    box((2 * X, 11, 0.2), (0, -1.3, 3.7), paint(0x2a1e14, kind="leather", grain=0.8), 0); lamps = []
    for y in (2.6, -0.4): beam((-X, y, 3.2), (X, y, 3.2), 0.30, pub.timber(0), 0.02)
    for x, y in ((-2.3, 2.6), (2.5, 2.6)): lamps.append(pub.lantern(x, y, 2.2, 3.05))
    for x in (-4.1, 4.1): window(x, 2.05, 0.9, 1.0, pub.timber(2), DOOR)
    for n in paint(0x20282c, rough=0.35).node_tree.nodes:  # night behind the panes
        if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Color"].default_value = (0.015, 0.03, 0.16, 1); n.inputs["Emission Strength"].default_value = 0.03
    for s in (-1, 1):  # braces under the plate, stops for the door, a shelf of bottles and a bench under each window
        beam((s * (HALF + 0.24), DOOR - 0.1, 2.5), (s * (HALF + 1.1), DOOR - 0.1, 3.5), 0.14, pub.timber(2)); beam((s * 3.4, DOOR - 0.1, 2.5), (s * 2.6, DOOR - 0.1, 3.5), 0.14, pub.timber(2)); box((0.09, 0.06, HIGH), (s * (HALF - 0.03), DOOR + 0.13, HIGH / 2), pub.timber(2), 0.004)
        box((1.5, 0.22, 0.04), (s * 2.2, DOOR - 0.12, 1.75), pub.timber(0), 0.008); [pub.bottle(s * 2.2 - 0.6 + 0.2 * i, DOOR - 0.12, 1.77, i + (s > 0)) for i in range(7) if i != 3 + s]; [pub.mug(s * 2.2 + 0.1 * s, DOOR - 0.12, 1.77, seed=3)]
        many([(s * 4.1, DOOR - 0.35, 0.46), (s * 4.1 - 0.6, DOOR - 0.35, 0.22), (s * 4.1 + 0.6, DOOR - 0.35, 0.22)], [(1.6, 0.32, 0.05), (0.06, 0.28, 0.44), (0.06, 0.28, 0.44)], pub.WOOD, kind="leather", grain=0.8, bevel=0.008)
    box((2 * HALF, 0.06, 0.09), (0, DOOR + 0.13, HIGH - 0.03), pub.timber(2), 0.004)
    box((2 * HALF + 0.3, 0.5, 0.08), (0, DOOR + 0.15, 0.0), paint(pub.STONE[2], kind="ashlar"), 0.02)  # the threshold
    # the door: boards on two ledges, iron bands, a ring. It turns on the left post, into the room.
    iron = paint(0x2a2826, metal=True, rough=0.6); n = 6; wide = 2 * HALF - 0.04; leaf = many([((i + 0.5) * wide / n, 0, HIGH / 2) for i in range(n)], [(wide / n - 0.006, 0.05, HIGH - 0.03)] * n, pub.WOOD, turn=0.3, kind="leather", grain=0.8, seed=9, bevel=0.006)
    leaf = list(leaf) if isinstance(leaf, (list, tuple)) else [leaf]
    for z in (0.35, HIGH - 0.35): leaf += [box((wide - 0.1, 0.03, 0.14), (wide / 2, -0.04, z), pub.timber(2), 0.006), box((wide * 0.8, 0.008, 0.05), (wide * 0.4, -0.058, z), iron, 0.002), box((wide * 0.8, 0.008, 0.05), (wide * 0.4, 0.03, z), iron, 0.002)]
    leaf.append(tube([(wide - 0.14 + 0.05 * math.cos(q), -0.07, 1.1 + 0.05 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 17)], [0.008] * 17, iron, seg=6, n=1))
    hinge = bpy.data.objects.new("door", None); bpy.context.scene.collection.objects.link(hinge); hinge.location = (-HALF + 0.02, DOOR + 0.05, 0)
    for o in kit.flat(leaf): o.parent = hinge
    # a table with two guests on the left, two more standing on the right, a keg with a candle
    pub.table(-2.7, 2.2, 1.8); pub.candle(-2.7, 2.6, pub.TABLE, lamps); barrel(3.5, 3.3, 0.30, paint(0x6a4a2c, kind="leather", grain=0.8), iron); pub.candle(3.5, 3.3, 0.75, lamps)
    for i, (x, y) in enumerate(((-2.8, 1.7), (-2.5, 2.3), (-2.85, 2.9))): pub.mug(x, y, pub.TABLE, seed=i)
    guests = (("hammerers", "a", pub.sit, dict(spine=(12, 0, -8), head=(-4, 0, 30)), 90, (-3.35, 2.3, 0), False), ("raiders", "b", pub.sit, dict(spine=(14, 0, 8), head=(0, 0, -30)), -90, (-2.05, 2.0, 0), False),
              ("clansmen", "a", pub.stand, dict(handR=(-0.26, -0.36, 1.30), head=(0, 0, 30)), -60, (2.75, 2.5, 0), "R"))
    from homes import rug
    rug(0.0, 0.9, 0.0, 2.4, 1.5, (0x4a1c18, 0x6a4a26, 0x241a1c), 4)
    for bx, by, r_, z in ((1.75, 3.55, 0.34, 0), (2.45, 3.6, 0.30, 0), (2.1, 3.6, 0.24, 0.80), (-4.6, 3.4, 0.36, 0)): barrel(bx, by, r_, paint(0x6a4a2c, kind="leather", grain=0.8), iron, z)
    guests += (("goblins", "a", pub.stand, dict(handR=(-0.30, -0.20, 1.5), spine=(-6, 0, 0), jaw=(14, 0, 0), head=(0, 0, -30)), -120, (-4.2, 1.9, 0), "R"),)
    smoke = box((2 * X, 9.5, 1.3), (0, DOOR - 4.9, 2.75), None, 0); m = bpy.data.materials.new("smoke"); m.use_nodes = True; N = m.node_tree.nodes; v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = 0.022; v.inputs["Color"].default_value = (0.8, 0.75, 0.7, 1)
    N.remove(N["Principled BSDF"]); m.node_tree.links.new(v.outputs[0], N["Material Output"].inputs["Volume"]); smoke.data.materials.clear(); smoke.data.materials.append(m)  # smoke hangs under the beams, as in the pub
    for i, who in enumerate(guests): pub.guest(i, *who); print(f"GUEST {who[0]}", flush=True)
    return hinge, lamps


def yard():
    """Trodden earth behind the tavern, a fence, pines beyond it, stars."""
    from earth import hue
    from plants import pine
    rnd = np.random.default_rng(4); x, y = np.meshgrid(np.arange(-40, 40.01, 0.1), np.arange(DOOR + 0.3, 60.01, 0.1)); n = x.shape; wave = lambda k, s: sum(np.sin(x * a + y * b + c) for a, b, c in rnd.uniform((-s, -s, 0), (s, s, 6.28), (k, 3))) / k
    h = 0.05 * wave(9, 0.6) + 0.010 * wave(12, 3.0) + 0.012 * wave(12, 12.0); h *= np.clip((y - DOOR - 0.6) / 2, 0, 1); k = np.clip(0.5 + 1.6 * wave(10, 1.2) + 1.2 * wave(10, 7.0), 0, 1)[..., None]; g = np.clip(wave(8, 0.4) * 2.5 + (np.hypot(x - 4, y - 14) - 11) / 4, 0, 1)[..., None]
    C = (hue(0x2e2519) * (1 - k) + hue(0x54452f) * k) * (1 - g) + hue(0x3a4424) * g; i = (np.arange(n[0] - 1)[:, None] * n[1] + np.arange(n[1] - 1)).ravel()
    kit.solid(np.stack([x, y, h], -1).reshape(-1, 3), np.stack([i, i + 1, i + n[1] + 1, i + n[1]], 1), kit.tint_paint(0.95), tint=C.reshape(-1, 3))
    from clutter import boulder
    from earth import blades
    from plants import tree
    stone = [paint(c, kind="ashlar") for c in (0x6a665c, 0x595449, 0x74695a)]
    for j in range(70): a = rnd.uniform((-16, 5.5), (26, 27)); r_ = float(rnd.uniform(0.05, 0.17) * (1 + 2.5 * (j % 17 == 0))); boulder((a[0], a[1], -0.25 * r_), (r_ * rnd.uniform(0.8, 1.5), r_, r_), j, stone[j % 3], flat=0.6, facets=5)
    c = rnd.uniform((-22, 5), (30, 28), (520, 2)); c = c[(np.hypot(c[:, 0] - WAIT[0], c[:, 1] - WAIT[1]) > 4.5) & ((np.abs(c[:, 0]) > 2.2) | (c[:, 1] > 13))]; n = 110  # none where feet and claws wore the ground bare
    spots = np.concatenate([np.repeat(c, n, 0) + rnd.normal(0, 0.22, (len(c) * n, 2)), np.arange(len(c) * n)[:, None], rnd.uniform(0.4, 1.0, (len(c) * n, 1)), rnd.integers(0, 3, (len(c) * n, 1))], 1); blades(spots, (0x3c4a22, 0x4d5528, 0x5e5a30), length=0.26, thick=0.009)
    wood = [paint(c, kind="leather", grain=0.8) for c in (0x4a3a2a, 0x54422e, 0x40332a)]; posts = [(x_, 28.0) for x_ in np.arange(-22, 30.1, 2.6)] + [(-22.0, y_) for y_ in np.arange(6, 28, 2.6)] + [(30.0, y_) for y_ in np.arange(6, 28, 2.6)]
    for j, (px, py) in enumerate(posts): beam((px, py, -0.2), (px + rnd.normal(0, 0.04), py + rnd.normal(0, 0.04), 1.45 + rnd.uniform(0, 0.12)), 0.16, wood[j % 3])
    for z in (0.55, 1.15):
        for a, b in (((-22, 28), (30, 28)), ((-22, 6), (-22, 28)), ((30, 6), (30, 28))):
            for t in np.arange(0, 1, 0.1): p, q = np.add(a, np.subtract(b, a) * t), np.add(a, np.subtract(b, a) * (t + 0.1)); beam((*p, z + rnd.normal(0, 0.03)), (*q, z + rnd.normal(0, 0.03)), 0.09, wood[int(t * 10) % 3])
    for j in range(30): px = rnd.uniform(-34, 52); (tree if j % 3 == 0 else pine)(float(px), float(rnd.uniform(31, 48)), float(rnd.uniform(7, 16)), j)
    post = (WAIT[0] + 6.2, WAIT[1] + 1.5); beam((*post, 0), (*post, 2.7), 0.16, wood[0]); beam((post[0], post[1], 2.6), (post[0] - 0.7, post[1], 2.6), 0.10, wood[1]); lamp = pub.lantern(post[0] - 0.6, post[1], 2.05, 2.55)
    for bx, by, r in ((2.2, 5.3, 0.36), (2.9, 5.5, 0.30), (-2.6, 5.6, 0.34)): barrel(bx, by, r, wood[1], paint(0x2f2c2a, metal=True, rough=0.6))
    beam((-6, 7.5, 0), (-6, 7.5, 1.1), 0.14, wood[0]); beam((-9, 8.2, 0), (-9, 8.2, 1.1), 0.14, wood[0]); beam((-6.2, 7.45, 1.0), (-8.8, 8.25, 1.0), 0.11, wood[2])  # a rail to tie horses to
    q = np.arange(14) * 2 * math.pi / 14; well = (-1.8, 20.0)  # a well: three rings of stone, two posts, a roller
    many([(well[0] + 0.95 * math.cos(a + 0.22 * r), well[1] + 0.95 * math.sin(a + 0.22 * r), 0.13 + 0.26 * r) for r in range(3) for a in q], (0.24, 0.40, 0.24), pub.STONE, turn=[(0, 0, math.degrees(a + 0.22 * r)) for r in range(3) for a in q], bevel=0.03, seed=6)
    for k in (-1, 1): beam((well[0] + k * 1.05, well[1], 0), (well[0] + k * 1.05, well[1], 2.1), 0.14, wood[0])
    beam((well[0] - 1.2, well[1], 2.0), (well[0] + 1.2, well[1], 2.0), 0.12, wood[1]); tube([V((well[0] - 0.9, well[1], 1.55)), V((well[0] + 0.9, well[1], 1.55))], [0.07, 0.07], wood[2], seg=10, n=1)
    for j in range(9): beam((6.5 + 0.34 * (j % 5) + 0.17 * (j // 5), 24.6, 0.17 + 0.3 * (j // 5)), (6.5 + 0.34 * (j % 5) + 0.17 * (j // 5), 27.4, 0.17 + 0.3 * (j // 5)), 0.3, wood[j % 3], 0.05)  # a stack of timber by the fence
    haze = box((120, 70, 9), (5, DOOR + 0.5 + 35, 4.4), None, 0); m = bpy.data.materials.new("haze"); m.use_nodes = True; N = m.node_tree.nodes; v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = 0.0035; v.inputs["Color"].default_value = (0.7, 0.8, 1.0, 1)
    N.remove(N["Principled BSDF"]); m.node_tree.links.new(v.outputs[0], N["Material Output"].inputs["Volume"]); haze.data.materials.clear(); haze.data.materials.append(m)  # night air: the far fence and the trees sink into it
    d = rnd.normal(0, 1, (700, 3)); d[:, 2] = np.abs(d[:, 2]) + 0.05; d = d / np.linalg.norm(d, axis=1)[:, None] * 300; s = rnd.uniform(0.12, 0.42, 700)[:, None]; u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u) / 300
    kit.mesh(np.concatenate([d + s * u, d + s * v, d - s * u, d - s * v]), np.arange(2800).reshape(4, 700).T, paint(0xdfe8ff, glow=5.0), smooth=False)
    return lamp


def lamp(at, watts, colour, r=0.1, name="l"):
    d = bpy.data.lights.new(name, "POINT"); d.energy = watts; d.color = colour; d.shadow_soft_size = r; o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = at; return o


def lights(lamps, yard_lamp):
    """Night: the room's lanterns, candles and a hearth out of the picture; outside a lantern over the door, one on a post, and the moon from behind."""
    s = bpy.context.scene; s.render.film_transparent = False
    for o in list(s.objects):
        if o.type == "LIGHT": bpy.data.objects.remove(o)
    N = s.world.node_tree.nodes
    for n in list(N):
        if n.type not in ("BACKGROUND", "OUTPUT_WORLD"): N.remove(n)
    N["Background"].inputs[0].default_value = (0.03, 0.06, 0.15, 1); N["Background"].inputs[1].default_value = 0.16
    for at in lamps: lamp((at[0], at[1], at[2] - (0.22 if at[2] > 1.5 else 0)), 85 if at[2] > 1.5 else 22, WARM, 0.10 if at[2] > 1.5 else 0.03)
    lamp((-4.9, -1.5, 0.7), 2200, (1.0, 0.42, 0.14), 0.35); lamp((1.5, -2.5, 2.6), 170, WARM, 0.3)  # the hearth, and the lanterns of the room behind us
    lamp((0.0, DOOR + 1.7, 2.75), 420, (1.0, 0.66, 0.34), 0.12, "over the door")
    if yard_lamp: lamp((yard_lamp[0], yard_lamp[1], yard_lamp[2] - 0.2), 900, WARM, 0.12)
    d = bpy.data.lights.new("spill", "AREA"); d.energy = 500; d.size = 1.5; d.color = WARM; o = bpy.data.objects.new("spill", d); s.collection.objects.link(o); o.location = (0, DOOR + 0.4, 1.3); o.rotation_euler = (math.radians(-90), 0, 0)  # the room's light on whatever stands outside
    d = bpy.data.lights.new("moon", "SUN"); d.energy = 1.1; d.angle = 0.02; d.color = (0.62, 0.76, 1.0); o = bpy.data.objects.new("moon", d); s.collection.objects.link(o); o.rotation_euler = V((0.5, -0.8, -0.42)).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA"); d.energy = 10; d.size = 9; d.color = (0.55, 0.62, 1.0); o = bpy.data.objects.new("fill", d); s.collection.objects.link(o); o.location = (0, -6, 6.5); o.rotation_euler = (V((0, 2, 0)) - V(o.location)).to_track_quat("-Z", "Y").to_euler()


def camera(u=0.0, wide=False, slid=0.0):
    """`u` 0: in the room, looking at the door. 1: in the yard. `wide`: the whole yard picture."""
    s = bpy.context.scene; cam = s.camera; cam.data.type = "PERSP"; cam.data.lens = LENS; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36 * (WIDE / W if wide else 1); cam.data.clip_end = 600
    s.render.resolution_x, s.render.resolution_y = (WIDE if wide else W), H; s.render.resolution_percentage = 50 if "--small" in sys.argv else 100; e = ease(u); cam.location = V(EYE).lerp(V(YARD_EYE), e); p0 = math.degrees(math.atan2(LOOK[2] - EYE[2], LOOK[1] - EYE[1]))
    yaw, pitch = math.radians(YARD_YAW * e), math.radians(p0 + (YARD_PITCH - p0) * e); cam.rotation_euler = V((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))).to_track_quat("-Z", "Y").to_euler()
    cam.data.shift_x = 0 if wide else (slid - e * (WIDE - W) / 2) / W; bpy.context.view_layer.update(); return cam


def pixel(p):
    """Where a point of the world lands in the picture, and how far off it is."""
    s = bpy.context.scene; c = world_to_camera_view(s, s.camera, V(p)); return [c.x * s.render.resolution_x, (1 - c.y) * s.render.resolution_y, c.z]


def begin(samples):
    kit.clear(); kit.fine = True; kit.team_hex = 0x2f62c0; kit.studio((W, H), 2.7, 0, samples); s = bpy.context.scene; s.cycles.max_bounces = 6
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGB"; return s


def shoot(path):
    t = time.time(); path.parent.mkdir(parents=True, exist_ok=True); bpy.context.scene.render.filepath = str(path); bpy.ops.render.render(write_still=True); print(f"SHOT {path.name}: {time.time() - t:.0f} s", flush=True)


def near(samples):
    """What stands close before us in the yard, alone: a rail and high grass at the lower edge. The yard is one flat picture
    that slides; these slide faster in front of it, which is what makes it a place one walks through."""
    from earth import blades
    s = begin(samples); s.render.image_settings.color_mode = "RGBA"; lights([(-2.3, 2.6, 2.32), (2.5, 2.6, 2.32)], (WAIT[0] + 5.6, WAIT[1] + 1.5, 2.17)); s.render.film_transparent = True; camera(1, True); rnd = np.random.default_rng(8)
    for o in s.objects:
        if o.type == "LIGHT": o.data.energy *= 0.12  # dark shapes against the yard: so near, the lantern's light would make toys of them
    spot = lambda px, d: (YARD_EYE[0] + d * math.sin(math.radians(YARD_YAW) + math.atan((px - WIDE / 2) / (W * LENS / 36))), YARD_EYE[1] + d * math.cos(math.radians(YARD_YAW) + math.atan((px - WIDE / 2) / (W * LENS / 36))))
    wood = [paint(c, kind="leather", grain=0.8) for c in (0x4a3a2a, 0x54422e, 0x40332a)]; posts = [spot(px, 2.7) for px in (1120, 1400, 1690)]
    for j, q in enumerate(posts): beam((*q, 0), (q[0] + rnd.normal(0, 0.03), q[1], 1.38 + 0.07 * j), 0.11, wood[j])
    for a, b in zip(posts, posts[1:]): beam((*a, 1.15 + rnd.normal(0, 0.03)), (*b, 1.15 + rnd.normal(0, 0.03)), 0.07, wood[2])
    c = np.array([spot(px, d) for px, d in zip(rnd.uniform(1080, 1720, 34), rnd.uniform(2.0, 3.2, 34))]); n = 90
    spots = np.concatenate([np.repeat(c, n, 0) + rnd.normal(0, 0.16, (len(c) * n, 2)), np.arange(len(c) * n)[:, None], rnd.uniform(0.5, 1.0, (len(c) * n, 1)), rnd.integers(0, 3, (len(c) * n, 1))], 1); blades(spots, (0x3c4a22, 0x4d5528, 0x5e5a30), length=0.42, thick=0.011)
    shoot(OUT / "near.png")


def scenes(what, frames, samples):
    OUT.mkdir(parents=True, exist_ok=True); s = begin(samples); hinge, lamps = room(); post = yard(); lights(lamps, post); swing = lambda u: setattr(hinge, "rotation_euler", (0, 0, math.radians(-104 * ease(u))))
    if what == "door":
        n = 20; camera(0); (OUT / "door.json").write_text(json.dumps(dict(frames=n, stop=pixel(STOP), door=pixel((0, DOOR + 0.15, 0)), before=pixel((0, DOOR + 2.0, 0)), mates=[pixel((x, STOP[1] + y, 0)) for x, y in MATES], metre=W * LENS / 36)))
        for i in frames or range(n): swing(i / (n - 1)); shoot(OUT / f"door/{i:03d}.png")
        if not frames or n - 1 in frames:  # only what comes in through the door, white: the game adds it in the level's colour
            for o in s.objects:
                if o.type == "LIGHT": o.data.energy = 4000 if o.name == "over the door" else 0
            s.world.node_tree.nodes["Background"].inputs[1].default_value = 0
            for m in bpy.data.materials:
                for node in (m.node_tree.nodes if m.use_nodes else ()):
                    if node.type == "EMISSION": node.inputs[1].default_value = 0
                    elif "Emission Strength" in node.inputs:
                        for l in list(node.inputs["Emission Strength"].links): m.node_tree.links.remove(l)
                        node.inputs["Emission Strength"].default_value = 0
            s.objects["over the door"].data.color = (1, 1, 1); s.objects["over the door"].location = (0, DOOR + 1.3, 2.1); swing(1); shoot(OUT / "light.png")
    elif what == "out":
        swing(1); long = OUT_N / 24  # in its last moments the picture already slides, as it will go on doing over yard.png
        for i in frames or range(OUT_N): t = (i + 1) / 24; camera(t / long, False, (WIDE - W) * ease(max(0, t - (long - LAP)) / SLIDE)); shoot(OUT / f"out/{i:03d}.png")
    else:
        swing(1); camera(1, True); (OUT / "yard.json").write_text(json.dumps(dict(wait=pixel(WAIT), slide=SLIDE, lap=LAP, metre=W * LENS / 36))); shoot(OUT / "yard.png")


# ---------------------------------------------------------------- a unit's layers

HOLDS = ("shieldbearers", "rune-smiths", "storm-caller", "horn-bearers")  # what their left hand holds is too big to hang at the hip: a shield through the tunic, a bell before the face, a horn in the floor
DARK = ("crow-mob", "bat-cloud", "soldier-ants", "web-spinners")           # black on a night yard: the same two lamps, stronger


def at_ease(f, name):
    """At ease in the room. Who holds something big in the left keeps that hand on guard and lowers only the other."""
    pose = pub.stand(f)
    if name in HOLDS: pose = {k: v for k, v in pose.items() if k not in ("handL", "elbowL")} | {k: f.guard[k] for k in ("handL", "elbowL") if k in f.guard}
    if name == "horn-bearers": x, y, z = pose["handL"]; pose["handL"] = (x, y, z + 0.16)  # the mate stands further back, where the horn's bell would be cut off under the picture: he lifts it off the floor
    return pose


def unit(what, name, samples):
    """The fighter alone in the light of its place, on a floor that only takes its shadow; cut to what it covers and laid side by side."""
    from PIL import Image
    real = units.UNITS[name]; inside = what == "enter"; at = STOP if inside else WAIT; took = time.time()
    for v in ("ab" if inside else "a"):  # the leader is look a, his mates look b: other people. Outside stands one alone
        s = begin(samples); s.render.image_settings.color_mode = "RGBA"; kit.cast = (real.__module__.replace("__main__", "units"), name, "ab".index(v)); kit.team_hex = real.card["team"]; Head.made.clear(); f = real(v).freeze()
        if inside: rows = dict(walk=R.play(f.rig, f.moves["walk"], 8, True), stand=R.play(f.rig, lambda t: f.guard, 1, False) * (v == "a") + R.play(f.rig, lambda t: at_ease(f, name), 1, False)); turn = 0  # the leader on guard and at ease, a mate only at ease
        else: rows = dict(idle=R.play(f.rig, f.moves["idle"], int(sys.argv[sys.argv.index("--idle") + 1]) if "--idle" in sys.argv else moves.FRAMES["idle"], True), **(dict(roar=R.play(f.rig, f.moves["attack"], moves.FRAMES["attack"], False)) if "--roar" in sys.argv else {})); turn = -35  # a beast shows its flank and looks our way
        poses = [p for r in rows.values() for p in r]
        lights([(-2.3, 2.6, 2.32), (2.5, 2.6, 2.32)], None if inside else (WAIT[0] + 5.6, WAIT[1] + 1.5, 2.17)); s.render.film_transparent = True; camera(0 if inside else 1, not inside); s.render.resolution_percentage = 33 if "--small" in sys.argv else 67
        floor = box((60, 60, 0.02), (at[0], at[1], -0.01), paint(0x4a3d2a, rough=0.95), 0); floor.is_shadow_catcher = True
        if not inside: Q = f.points(poses[0], turn, at); Q = Q[~np.isnan(Q).any(1)]; at = far(float(np.clip(3.2 * max(Q[:, 2].max(), 0.8 * np.ptp(Q[:, :2], 0).max()), 8.5, 12.0)))  # the smaller, the nearer: a horse or a cart is not lost in the yard, and a dragon still fits
        Qs = [f.points(p, turn, at) for p in poses]; spots = lambda: np.array([pixel(q)[:2] for Q in Qs for q in Q[::7] if not np.isnan(q).any()]); P = spots()
        while not inside and at[1] - YARD_EYE[1] < 24 and ((P.min(0) < (70, 20)).any() or (P.max(0) > (s.render.resolution_x - 70, s.render.resolution_y - 20)).any()):  # at no moment over the picture's edge: a wing raised or a hammer swung is counted too, and who does not fit steps back
            new = far(math.hypot(at[0] - YARD_EYE[0], at[1] - YARD_EYE[1]) + 0.5); Qs = [Q + (np.array(new) - at) for Q in Qs]; at = new; P = spots()
        if not inside: k = at[1] / 12; more = 2.4 if name in DARK else 1.0; lamp((at[0] + 3.5 * k, at[1] - 4.0 * k, 3.2 * k), 2600 * k * k * more, WARM, 0.5, "a warm side"); lamp((at[0] - 3.0 * k, at[1] + 5.0 * k, 4.5 * k), 5200 * k * k * more, (0.55, 0.70, 1.0), 0.6, "the moon on its back")  # only on who waits, not on the yard: the night stays dark and the creature stands out of it
        low = float(min(np.nanmin(Q[:, 2]) for Q in Qs)); r = s.render; res = np.array((r.resolution_x, r.resolution_y))
        lo, hi = np.clip(P.min(0) - (60, 40), 0, res), np.clip(P.max(0) + (60, 110), 0, res); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = lo[0] / res[0], hi[0] / res[0]; r.border_min_y, r.border_max_y = 1 - hi[1] / res[1], 1 - lo[1] / res[1]
        stride = 0.0; cells = []
        if inside and "footL" in f.rig.bones:  # how far a loop of the walk carries him: the speed of a foot while it stands on the ground. Faster or slower, and the boots slide
            fine_ = R.play(f.rig, f.moves["walk"], 24, True); Y, Z = (np.array([[(p[b][1] * f.size)[k] for b in ("footL", "footR")] for p in fine_]) for k in (1, 2)); stride = float(np.abs(np.roll(Y, -1, 0) - Y)[Z < Z.min(0) + 0.02].mean() * 24)
        alpha = lambda p: np.asarray(Image.open(p).convert("RGBA"), np.float32)[..., 3] / 255; bare = OUT / f"units/work/{name}.{what}.{v}.bare.png"; hide = lambda yes: [setattr(o, "hide_render", yes) for o, *_ in f.parts]
        f.show(Qs[0]); hide(True); shoot(bare); hide(False); bare = alpha(bare)  # the floor alone: what it shows without the fighter is no shadow
        for i, Q in enumerate(Qs):  # twice: with the floor, and quickly without it for the fighter's own outline. What the fighter adds on the floor becomes a plain dark shadow, or the floor's edge shows as a box
            f.show(Q); p = OUT / f"units/work/{name}.{what}.{v}.{i}.png"; shoot(p); floor.hide_render = True; s.cycles.samples = 6; s.cycles.use_denoising = False; shoot(p.with_suffix(".own.png")); floor.hide_render = False; s.cycles.samples = samples; s.cycles.use_denoising = True
            A = np.asarray(Image.open(p).convert("RGBA"), np.float32) / 255; own = alpha(p.with_suffix(".own.png")); a = A[..., 3]
            hh, ww = a.shape; yy, xx = np.mgrid[0:hh, 0:ww]; soft = np.clip(np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy)) / 48, 0, 1)  # a long shadow fades out before the cut
            shade = np.clip((a - bare - 0.02) / np.maximum(1e-3, 1 - bare), 0, 1) * 0.8 * (1 - own) * soft; whole = own + shade * (1 - own); A[..., :3] *= (own / np.maximum(whole, 1e-4))[..., None]; A[..., 3] = whole; A[whole < 0.01] = 0; cells.append(Image.fromarray((A * 255 + 0.5).astype(np.uint8), "RGBA"))
        w, h = cells[0].size; strip = Image.new("RGBA", (w * len(cells), h))
        for i, c in enumerate(cells): strip.paste(c, (i * w, 0))
        out = OUT / f"units/{name}.{what}{'.b' * (v == 'b')}.png"; strip.save(out, optimize=True)
        here = pixel(at); (out.with_suffix(".json")).write_text(json.dumps(dict(frames=len(cells), rows={k: len(r) for k, r in rows.items()}, scale=s.render.resolution_percentage / 100, cell=[w, h], foot=[here[0] - float(lo[0]), here[1] - float(lo[1])], at=here[:2], depth=here[2], stride=stride, seconds=time.time() - took)))
        print(f"UNIT {name} {what} {v}: {w}x{h} x {len(cells)}, stride {stride:.2f} m, {time.time() - took:.0f} s, {out.stat().st_size // 1024} KB", flush=True); took = time.time()


def rule(name):
    """What the rule of in or out needs to know of a unit, without a picture: its body, and how tall and wide it stands."""
    begin(1); real = units.UNITS[name]; kit.cast = (real.__module__.replace("__main__", "units"), name, 0); kit.team_hex = real.card["team"]; Head.made.clear(); f = real("a").freeze(); Q = f.points(R.play(f.rig, lambda t: f.guard, 1, False)[0], 0, (0, 0, 0))
    (OUT / "rule").mkdir(parents=True, exist_ok=True); (OUT / f"rule/{name}.json").write_text(json.dumps(dict(rig=type(f.rig).__name__, high=float(Q[:, 2].max()), wide=float(np.ptp(Q[:, 0])), long=float(np.ptp(Q[:, 1])), walk="walk" in f.moves)))


def main():
    a = sys.argv[sys.argv.index("--") + 1:]; samples = int(a[a.index("--samples") + 1]) if "--samples" in a else 32; frames = None
    if "--frames" in a: lo, _, hi = a[a.index("--frames") + 1].partition("-"); frames = range(int(lo), int(hi or lo) + 1)
    if a[0] in ("door", "out", "yard"): scenes(a[0], frames, samples)
    elif a[0] == "near": near(samples)
    elif a[0] == "rule": [rule(n) for n in a[1:] if n in units.UNITS]
    else: [unit(a[0], n, samples) for n in a[1:] if n in units.UNITS]


if __name__ == "__main__": main()
