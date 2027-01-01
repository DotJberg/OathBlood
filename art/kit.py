"""Sculpting tools for the fighters. Everything is built from code: no imported models or textures.

A fighter stands on z = 0 and faces -Y, towards the camera. Its right hand is at -X. One unit is about a metre.
"""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Euler, Vector as V, Matrix, noise

TEAMS = {"blue": 0x2f6fdc, "red": 0xcf3a2c, "teal": 0x3fb59a, "orange": 0xe58a25}
ELEVATION = 38  # degrees the camera looks down


# ---------------------------------------------------------------- colour and paint

TEAM = "team"      # a paint that takes the side's colour
team_hex = None    # a colour for cards; None paints it light grey and marks it in the mask, for the game to tint
fine = True        # False leaves out details too small to see on the board
cast = None        # (script, unit, place) of the fighter being built for a card: who wears which face (heads.someone)
silks = set()      # colours that are silk where silk is worn; the side's colour is there too
live_skin = True   # the skin of the cards: a little darker and pinker where it is pale, so the sun does not burn it to one flat yellow


def rgb(hex):
    if hex == TEAM: hex = team_hex if team_hex is not None else 0xe4e4e4
    c = [((hex >> s) & 255) / 255 for s in (16, 8, 0)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


def silken(): return bool(fine and cast and cast[0] in ("rivers", "deep", "ryole", "academy"))  # water elves and Ryole, on their cards


_paints = {}


class Nodes:
    """Short names for wiring up a material."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.N, self.L = self.m.node_tree.nodes, self.m.node_tree.links; self.out = self.N["Principled BSDF"]

    def node(self, kind, **props):
        n = self.N.new(kind)
        for k, v in props.items(): setattr(n, k, v)
        return n

    def link(self, a, b): self.L.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: self.L.new(x, n.inputs[i])
        return n.outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for i, x in ((0, fac), (6, a), (7, b)):
            if isinstance(x, (int, float, list)): n.inputs[i].default_value = x
            else: self.L.new(x, n.inputs[i])
        return n.outputs[2]

    def stored(self, name): return self.node("ShaderNodeAttribute", attribute_name=name).outputs

    def mark_team(self, share=None):
        a = self.node("ShaderNodeOutputAOV"); a.aov_name = "team"; a.inputs[0].default_value = (1, 1, 1, 1)
        if share: self.link(share, a.inputs[0])


_made = {}  # name of a paint -> what paint() was asked for


def paint(hex, metal=False, rough=None, glow=0.0, mail=False, grain=0.0, kind="cloth", tint=False, mark=False):
    """A real surface: "cloth", "feather", "skin", "leather", "bone", or metal, with stains, dust and wear where use leaves them. Real light makes the folds and edges: painting them in is what makes a miniature.
    With `tint` the colour comes from the mesh, and with `mark` so does how much of it wears the side's colour. Patterns follow the points of the neutral pose, so they move with the body."""
    if metal: kind = "metal"
    if kind == "cloth" and silken() and not (tint or mail or glow or grain): kind = "silk" if cast[0] in ("rivers", "deep") and (hex == TEAM or hex in silks) else "weave"  # the Ryole wear fine wool
    key = (hex, kind, rough, glow, mail, grain, tint, mark)
    if key in _paints: return _paints[key]
    t = Nodes(f"p{len(_paints)}"); node, math_, mix, link, out = t.node, t.math, t.mix, t.link, t.out
    base = rgb(hex); _paints[key] = t.m; base = [x * 0.88 for x in base[:3]] + [1] if kind in ("silk", "weave") and base[1] > 0.45 else base; t.m["mail"] = mail; _made[t.m.name] = key
    if hex == TEAM: t.mark_team()
    if glow:
        out.inputs["Base Color"].default_value = base
        out.inputs["Emission Color"].default_value = base
        out.inputs["Emission Strength"].default_value = glow
        return t.m
    if kind == "wet":
        out.inputs["Base Color"].default_value = base; out.inputs["Roughness"].default_value = 0.14
        return t.m
    coord = t.stored("rest")[1]

    def pattern(scale, detail=4, stretch=None):
        n = node("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        if stretch:
            f = node("ShaderNodeMapping"); f.inputs["Scale"].default_value = stretch
            link(coord, f.inputs[0]); link(f.outputs[0], n.inputs["Vector"])
        else: link(coord, n.inputs["Vector"])
        return n.outputs[0]

    def cells(scale, feature="F1"):
        n = node("ShaderNodeTexVoronoi", feature=feature); n.inputs["Scale"].default_value = scale; link(coord, n.inputs["Vector"])
        return n.outputs[0]

    #        folds  edges  roughness  bump  mottling
    look = {"cloth": (0.50, 0.0, 0.94, 0.45, 0.42), "silk": (0.60, 0.0, 0.58, 0.55, 0.14), "weave": (0.52, 0.0, 0.96, 0.45, 0.38), "feather": (0.45, 0.0, 0.66, 0.30, 0.16), "skin": (0.45, 0.0, 0.55, 0.34, 0.16), "leather": (0.55, 0.10, 0.66, 0.45, 0.50),
            "bone": (0.55, 0.06, 0.62, 0.15, 0.36), "metal": (0.55, 0.14, 0.52, 0.16, 0.50), "stone": (0.95, 0.30, 0.88, 0.70, 0.50), "ashlar": (0.95, 0.30, 0.88, 0.70, 0.60)}[kind]
    if tint:
        first = t.stored("tint")[0]
        if mark: k = t.stored("mark")[2]; first = mix(math_("MULTIPLY", k, 0.9), first, [x * 0.8 for x in rgb(TEAM)[:3]] + [1]) if kind == "skin" else mix(k, first, rgb(TEAM)); t.mark_team(k)
        dim = mix(1.0, first, [0.62, 0.62, 0.62, 1], "MULTIPLY"); dark = mix(1.0, first, [0.42, 0.20, 0.18, 1], "MULTIPLY"); light = mix(1.0, first, [1.25, 1.2, 1.2, 1], "MULTIPLY")
    else:
        first, dim = base, [x * 0.62 for x in base[:3]] + [1]
        dark = [base[0] * 0.16 + 0.003, base[1] * 0.13 + 0.002, base[2] * 0.15 + 0.003, 1]
        if kind == "skin": dark = [base[0] * 0.42, base[1] * 0.20, base[2] * 0.18, 1]
        if hex == TEAM: dark = [x * 0.20 for x in base[:3]] + [1]; dim = [x * 0.72 for x in base[:3]] + [1]
        light = [min(1, c * 1.5 + 0.10) for c in base[:3]] + [1]

    live = kind == "skin" and fine and live_skin and rough is None
    if live and tint: red = node("ShaderNodeSeparateColor"); link(first, red.inputs[0]); first = mix(math_("DIVIDE", math_("MULTIPLY", red.outputs[0], 0.60), math_("ADD", 1.0, math_("MULTIPLY", red.outputs[0], 0.60))), first, mix(1.0, first, [0.0, 0.0, 0.20, 1], "MULTIPLY"))
    elif live: q = 0.60 * base[0] / (1 + 0.60 * base[0]); first = [base[0] * (1 - q), base[1] * (1 - q), base[2] * (1 - 0.80 * q), 1]
    geo = node("ShaderNodeNewGeometry")
    c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(6, 6), 0.42, clamp=True), look[4] * 4, clamp=True), first, dim)
    if kind == "skin" and fine and rough is None:  # pores, small veins and spots
        c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(38, 5), 0.50, clamp=True), 2.4, clamp=True), c, mix(1.0, first, [1.0, 0.66, 0.60, 1], "MULTIPLY")); c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(110, 3), 0.55, clamp=True), 2.6, clamp=True), c, mix(1.0, first, [0.72, 0.60, 0.54, 1], "MULTIPLY"))
    if kind == "skin" and not tint: c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(3.2, 2), 0.5, clamp=True), 1.6, clamp=True), c, [min(1, base[0] * 1.12), base[1] * 0.78, base[2] * 0.72, 1])
    if grain: c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(5, 6, (3, 3, 2.2) if kind == "skin" else (7, 7, 0.7)), 0.4, clamp=True), 3 * grain, clamp=True), c, dark)
    if kind == "stone":  # each block its own shade, moss where rain settles
        own = node("ShaderNodeObjectInfo").outputs["Random"]
        c = mix(math_("MULTIPLY", own, 0.55), c, [x * 0.45 for x in base[:3]] + [1])
        up = node("ShaderNodeSeparateXYZ"); link(geo.outputs["Normal"], up.inputs[0])
        moss = math_("MULTIPLY", math_("SUBTRACT", math_("ADD", math_("MULTIPLY", up.outputs[2], 0.30), pattern(3.5, 6)), 0.73, clamp=True), 4.0, clamp=True)
        c = mix(moss, c, rgb(0x53662a))
    if kind in ("cloth", "weave"):  # washed out in patches, and stained
        c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(2.6, 5), 0.48, clamp=True), 1.0, clamp=True), c, [x * 0.78 + 0.045 for x in base[:3]] + [1]); c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(4.4, 7), 0.56, clamp=True), 2.6, clamp=True), c, [x * 0.45 + y for x, y in zip(base[:3], (0.030, 0.024, 0.014))] + [1])
    if kind == "bone": c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(16, 8, (5, 1, 0.8)), 0.56, clamp=True), 5.0, clamp=True), c, [x * 0.40 + 0.03 for x in base[:3]] + [1])  # scratches through the paint
    if kind == "metal": c = mix(math_("MULTIPLY", math_("SUBTRACT", pattern(8, 8), 0.53, clamp=True), 3.2, clamp=True), c, [base[0] * 0.42 + 0.030, base[1] * 0.34 + 0.014, base[2] * 0.28 + 0.005, 1])  # old rust, scoured off again and again
    ao = node("ShaderNodeAmbientOcclusion", samples=4 if fine else 1)
    ao.inputs["Distance"].default_value = 0.14 if kind == "skin" else 0.22
    shade = math_("SUBTRACT", 1.0, math_("POWER", ao.outputs["AO"], 1.7)); shade = math_("SUBTRACT", shade, 0.28, clamp=True) if kind == "skin" else shade  # on skin only the creases go dark: a hollow cheek is not a bruise
    c = mix(math_("MULTIPLY", shade, look[0]), c, dark)
    if fine:
        bevel = node("ShaderNodeBevel", samples=4); bevel.inputs["Radius"].default_value = 0.012
        dot = node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        link(bevel.outputs[0], dot.inputs[0]); link(geo.outputs["Normal"], dot.inputs[1])
        edge = math_("MULTIPLY", math_("SUBTRACT", 1.0, dot.outputs["Value"]), 9.0, clamp=True)
        c = mix(math_("MULTIPLY", math_("MULTIPLY", edge, math_("MULTIPLY", pattern(22), 1.6)), look[1], clamp=True), c, light)
    # Mud and dust climb from the feet.
    height = node("ShaderNodeSeparateXYZ"); link(coord, height.inputs[0])
    low = math_("SUBTRACT", 0.42, height.outputs[2], clamp=True)
    c = mix(math_("MULTIPLY", math_("MULTIPLY", low, pattern(9, 5)), 2.4, clamp=True), c, rgb(0x55452f))

    r_ = rough if rough is not None and kind != "silk" else look[2] + 0.12 * live  # skin near by is matt: a smooth one shines in broad patches under the strong lamp, like wax
    roughness = math_("ADD", math_("MULTIPLY", pattern(14, 5), 0.34), max(0.05, r_ - 0.17))
    if kind == "metal": roughness = math_("ADD", roughness, math_("MULTIPLY", math_("SUBTRACT", pattern(9, 3, (1, 14, 14)), 0.55, clamp=True), 0.6))
    link(roughness, out.inputs["Roughness"])
    out.inputs["Metallic"].default_value = 1.0 if kind == "metal" else 0.0
    if kind == "cloth": out.inputs["Sheen Weight"].default_value = 0.15; out.inputs["Specular IOR Level"].default_value = 0.2
    if kind == "weave": out.inputs["Sheen Weight"].default_value = 0.12; out.inputs["Specular IOR Level"].default_value = 0.2
    if kind == "silk": out.inputs["Sheen Weight"].default_value = 0.55 if base[1] < 0.3 else 0.12; out.inputs["Sheen Roughness"].default_value = 0.45; out.inputs["Specular IOR Level"].default_value = 0.35  # a broad soft shine, no hard lights
    if kind == "skin":
        out.inputs["Specular IOR Level"].default_value = 0.22 if live else 0.32
        out.inputs["Subsurface Weight"].default_value = (0.20 if live else 0.10) if fine else 0.0
        out.inputs["Subsurface Radius"].default_value = (1, 0.35, 0.2); out.inputs["Subsurface Scale"].default_value = 0.014
    depth = 0.010 if kind == "cloth" else 0.014
    if mail:  # rows of rings, each row half a ring aside
        uv = node("ShaderNodeSeparateXYZ"); link(t.stored("weave")[1], uv.inputs[0]); size = 0.021 if fine else 0.040; heights = []
        for shift in (0.0, 0.5):
            u = math_("SUBTRACT", math_("FRACT", math_("ADD", math_("DIVIDE", uv.outputs[0], size), shift)), 0.5)
            v = math_("SUBTRACT", math_("FRACT", math_("ADD", math_("DIVIDE", uv.outputs[1], size * 0.85), shift)), 0.5)
            far = math_("SQRT", math_("ADD", math_("MULTIPLY", u, u), math_("MULTIPLY", v, v)))
            ring = math_("SUBTRACT", 1.0, math_("MULTIPLY", math_("ABSOLUTE", math_("SUBTRACT", far, 0.36)), 7.5), clamp=True)
            heights.append(math_("MULTIPLY", ring, math_("ADD", 0.75, math_("MULTIPLY", v, 0.8 if shift else -0.8))))
        relief, strength, depth = math_("MAXIMUM", *heights), 1.0, 0.007 if fine else 0.012
        c = mix(math_("MULTIPLY", relief, 2.2, clamp=True), dark, c)
    elif kind == "cloth":
        relief, strength = math_("ADD", math_("ADD", math_("MULTIPLY", pattern(230, 2), 0.34), math_("MULTIPLY", pattern(60, 3), 0.22)), math_("MULTIPLY", pattern(13, 5), 0.55)), look[3]  # felted wool: straight threads draw contour lines on round parts
    elif kind == "silk": relief, strength = math_("ADD", math_("MULTIPLY", pattern(16, 3, (1, 1, 0.22)), 1.3), math_("MULTIPLY", pattern(420, 2), 0.06)), look[3]  # no nap: only long soft creases
    elif kind == "weave": relief, strength = math_("ADD", math_("ADD", math_("MULTIPLY", pattern(260, 2, (1, 1, 0.35)), 0.24), math_("MULTIPLY", pattern(260, 2, (0.35, 0.35, 1)), 0.24)), math_("ADD", math_("MULTIPLY", pattern(75, 3), 0.18), math_("MULTIPLY", pattern(15, 4, (1, 1, 0.5)), 0.42))), look[3]
    elif kind == "leather" and grain: relief, strength = math_("ADD", pattern(9, 6, (9, 9, 0.7)), math_("MULTIPLY", pattern(30, 3), 0.3)), 0.8  # wood and straw run lengthwise
    elif kind == "leather": relief, strength = math_("ADD", math_("MULTIPLY", cells(60), 0.35), math_("ADD", math_("MULTIPLY", pattern(18, 4), 0.7), math_("MULTIPLY", pattern(120, 3), 0.25))), look[3]
    elif kind == "skin": relief, strength, depth = math_("ADD", math_("MULTIPLY", cells(520), 0.6), math_("ADD", pattern(140, 4), math_("MULTIPLY", pattern(55, 3), 0.9))), look[3] * (1.15 + 1.4 * bool(grain)), 0.0017 + 0.004 * grain - 0.0004 * live
    else: relief, strength = pattern(18, 5), look[3]
    link(c, out.inputs["Base Color"])
    bump = node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = depth
    link(relief, bump.inputs["Height"]); link(bump.outputs[0], out.inputs["Normal"])
    return t.m


def silk_like(m): return paint(_made[m.name][0], kind="silk") if m.name in _made and _made[m.name][1] == "weave" else m


def lifted(m):
    """The same paint, brighter, if it is bare metal or wood: on the board a blade or a shaft is one or two pixels wide and has to stand out from clothes and grass."""
    hex, kind, rough, glow, mail, grain, tint, mark = _made.get(m.name, (TEAM, "", None, 0, 0, 0, 0, 0)); k = 0.45 if kind == "metal" else 0.34 if kind == "leather" and grain else 0
    if hex == TEAM or glow or mail or not k: return m
    steel = kind == "metal"; m = paint(sum(int(c + (255 - c) * k) << n for n in (16, 8, 0) for c in [hex >> n & 255]), steel, 0.451 if steel else rough, glow, mail, grain * 0.6, kind, tint, mark)
    if steel: next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 0.35  # a mirror this small shows only the dark ground
    return m


def of_plate(o):
    """Whether something is made of metal plate: that has no folds. Mail has."""
    m = o.data.materials[0] if o.data.materials else None; b = m and next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None); return bool(b and b.inputs["Metallic"].default_value > 0.5 and not m.get("mail"))


def tint_paint(rough=0.08, coat=0.0):
    """Plain colour from the mesh: eyes, and small painted things."""
    key = ("tint", rough, coat)
    if key not in _paints:
        t = Nodes("tint"); t.link(t.stored("tint")[0], t.out.inputs["Base Color"]); t.out.inputs["Roughness"].default_value = rough; t.out.inputs["Coat Weight"].default_value = coat; t.out.inputs["Specular IOR Level"].default_value = 0.25
        _paints[key] = t.m
    return _paints[key]


def burning(hex, glow=4.0):
    """Fire: it glows, and it is thin at its edges, so that tongues melt into each other."""
    key = ("burning", hex, glow)
    if key in _paints: return _paints[key]
    m = _paints[key] = bpy.data.materials.new("burning"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; e, c, x, w, p = (N.new(f"ShaderNode{n}") for n in ("Emission", "BsdfTransparent", "MixShader", "LayerWeight", "Math"))
    e.inputs[0].default_value = rgb(hex); e.inputs[1].default_value = glow; p.operation = "POWER"; p.inputs[1].default_value = 0.65; L.new(w.outputs["Facing"], p.inputs[0]); L.new(p.outputs[0], x.inputs[0]); L.new(e.outputs[0], x.inputs[1]); L.new(c.outputs[0], x.inputs[2]); L.new(x.outputs[0], N["Material Output"].inputs[0]); return m


def leaf_paint(hexes):
    """Every leaf its own shade between two colours."""
    if ("leaf", *hexes) in _paints: return _paints["leaf", *hexes]
    m = _paints["leaf", *hexes] = bpy.data.materials.new("leaf"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    g, ramp = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = rgb(hexes[0]); ramp.color_ramp.elements[1].color = rgb(hexes[1])
    L.new(g.outputs["Random Per Island"], ramp.inputs[0]); b = N["Principled BSDF"]; L.new(ramp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6; b.inputs["Transmission Weight"].default_value = 0.0; b.inputs["Subsurface Weight"].default_value = 0.15
    return m


def streak_paint():
    """Moving air: white, and as strong as the colour of the mesh says."""
    if "streak" not in _paints:
        t = Nodes("streak"); _paints["streak"] = t.m; t.out.inputs["Emission Color"].default_value = (1, 1, 1, 1); t.out.inputs["Emission Strength"].default_value = 0.9
        t.link(t.math("MULTIPLY", t.stored("tint")[2], 0.9), t.out.inputs["Alpha"])
    return _paints["streak"]


def hair_paint(hex, rough=0.72, tips=1.35, root=0.40):
    """Hair whose strands differ a little and are darker at the root."""
    key = ("hair", hex, rough, tips, root)
    if key in _paints: return _paints[key]
    t = Nodes("hair"); _paints[key] = t.m; info = t.node("ShaderNodeHairInfo"); c = rgb(hex)
    if hex == TEAM: t.mark_team(); c = [x * 0.55 for x in c[:3]] if team_hex is not None else c; tips = 1.05  # dyed horsehair, not neon
    ramp, along = t.node("ShaderNodeValToRGB"), t.node("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = [x * 0.55 for x in c[:3]] + [1]; ramp.color_ramp.elements[1].color = [min(1, x * tips + 0.015) for x in c[:3]] + [1]
    along.color_ramp.elements[0].color = (root, root * 0.95, root * 0.90, 1); along.color_ramp.elements[1].position = 0.7
    t.link(info.outputs["Random"], ramp.inputs[0]); t.link(info.outputs["Intercept"], along.inputs[0])
    t.link(t.mix(1.0, ramp.outputs[0], along.outputs[0], "MULTIPLY"), t.out.inputs["Base Color"])
    t.out.inputs["Roughness"].default_value = rough; t.out.inputs["Specular IOR Level"].default_value = 0.08
    return t.m


# ---------------------------------------------------------------- shapes

def mesh(verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new("o", me)
    bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o


def store(me, name, values):
    """Keeps a value per point: "tint" (colour), "weave" (lengths round and along) and "rest" (vectors)."""
    a = np.asarray(values, np.float32); colour = name == "tint"
    if colour: a = np.column_stack([a, np.ones(len(a), np.float32)])
    at = me.attributes.get(name) or me.attributes.new(name, "FLOAT_COLOR" if colour else "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("color" if colour else "vector", a.ravel())


def solid(verts, faces, mat, **stored):
    """An object straight from arrays."""
    me = bpy.data.meshes.new("s"); F = np.asarray(faces, np.int32); k = F.shape[1]
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    me.update(calc_edges=True); me.shade_smooth()
    for name, values in stored.items(): store(me, name, values)
    o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o["sculpted"] = True
    return o


def flat(things):
    """One list out of lists in lists."""
    out = []
    for t in things if isinstance(things, (list, tuple)) else [things]: out += flat(t) if isinstance(t, (list, tuple)) else [t]
    return [t for t in out if t]


def keep(things, n):
    """The first `n` things. The rest are deleted, or they would stand about in the picture."""
    things = flat(things)
    for o in things[n:]: bpy.data.objects.remove(o)
    return things[:n]


def one_of(k, *options):
    """Option number `k`. The parts of the others were built as well, so they are deleted."""
    for i, o in enumerate(options): i != k and keep(o, 0)
    return options[k]


def remember():
    """Notes where every point is before anything moves: patterns are painted there."""
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and "rest" not in o.data.attributes:
            P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", P); store(o.data, "rest", P.reshape(-1, 3))


def spline(pts, n):
    """Points along a smooth curve through all of `pts`; each may be a tuple of any length."""
    P = np.array(pts, float)
    if len(P) == 2: return [P[0] + (P[1] - P[0]) * i / n for i in range(n + 1)]
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for s in range(n):
            t = s / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def loft(rings, mat=None, smooth=True):
    k = len(rings[0])
    verts = [v for r in rings for v in r]
    faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)
             for i in range(len(rings) - 1) for j in range(k)]
    faces += [tuple(range(k - 1, -1, -1)), tuple((len(rings) - 1) * k + j for j in range(k))]
    o = mesh(verts, faces, mat, smooth); P = np.array(verts, float).reshape(len(rings), k, 3)
    around = np.linalg.norm(np.roll(P, -1, 1) - P, axis=2).sum(1).max(); along = np.append(0, np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1) + np.abs(np.diff(np.linalg.norm(P - P.mean(1)[:, None], axis=2).mean(1)))))
    U, W = np.meshgrid(np.abs(np.arange(k) - k // 2) * around / k, along); store(o.data, "weave", np.stack([U, W, W * 0], -1).reshape(-1, 3))
    return o


def tube(pts, radii, mat=None, seg=20, n=8, side=None, round_ends=True):
    """A limb through `pts`. Each radius is one number, or (along `side`, across it)."""
    R = [(r, r) if isinstance(r, (int, float)) else r for r in radii]
    if len(R) == 1: R = R * len(pts)
    row = spline([tuple(p) + tuple(r) for p, r in zip(pts, R)], n)
    C = [V(r[:3]) for r in row]
    S = [(max(r[3], 1e-4), max(r[4], 1e-4)) for r in row]
    T = [(C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized() for i in range(len(C))]
    if round_ends:
        for at, sign in ((0, -1), (-1, 1)):
            c, (a, b), t = C[at], S[at], T[at] * sign
            caps = [(c + t * min(a, b) * math.sin(q), (a * math.cos(q), b * math.cos(q)), T[at]) for q in (0.45, 0.9, 1.25, 1.5)]
            for cc, ss, tt in caps:
                if at == 0: C.insert(0, cc); S.insert(0, ss); T.insert(0, tt)
                else: C.append(cc); S.append(ss); T.append(tt)
    ref = V(side) if side else (V((1, 0, 0)) if abs(T[len(T) // 2].x) < 0.8 else V((0, 1, 0)))
    rings = []
    for c, (a, b), t in zip(C, S, T):
        u = (ref - t * ref.dot(t))
        u = u.normalized() if u.length > 1e-4 else V((0, 1, 0))
        w = t.cross(u)
        rings.append([c + u * a * math.cos(q) + w * b * math.sin(q) for q in (2 * math.pi * j / seg for j in range(seg))])
    return loft(rings, mat)


def ball(c, r, mat=None, turn=None):
    r = (r, r, r) if isinstance(r, (int, float)) else r
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.shade_smooth()
    o = bpy.data.objects.new("b", me); bpy.context.scene.collection.objects.link(o)
    m = Matrix.Diagonal((*r, 1))
    if turn: m = Matrix.Rotation(math.radians(turn[2]), 4, "Z") @ Matrix.Rotation(math.radians(turn[1]), 4, "Y") @ Matrix.Rotation(math.radians(turn[0]), 4, "X") @ m
    me.transform(Matrix.Translation(V(c)) @ m)
    if mat: me.materials.append(mat)
    return o


def lathe(profile, mat=None, seg=48, at=(0, 0, 0), wobble=None, smooth=True, n=6, raw=False):
    """Spins (radius, height) pairs round the z axis. `wobble(angle, height share)` scales the radius."""
    rows = [tuple(p) for p in profile] if raw else [tuple(p) for p in spline(profile, n)]
    rings = []
    for i, (r, z) in enumerate(rows):
        k = i / (len(rows) - 1)
        rings.append([V(at) + V((math.cos(q), math.sin(q), 0)) * max(r, 1e-4) * (wobble(q, k) if wobble else 1) + V((0, 0, z))
                      for q in (2 * math.pi * j / seg for j in range(seg))])
    return loft(rings, mat, smooth)


def bevelled(o, width, segments=2):
    b = o.modifiers.new("bevel", "BEVEL"); b.width = width; b.segments = segments; b.limit_method = "ANGLE"
    b.angle_limit = math.radians(35)
    return o


def plate(outline, thick, mat=None, bevel=0.012, bend=0.0):
    """A flat shape in x and z, `thick` deep, bent backwards at the sides by `bend`."""
    if bend:  # enough points to follow the curve
        full = []
        for (x, z), (x2, z2) in zip(outline, outline[1:] + outline[:1]): n = max(1, math.ceil(math.hypot(x2 - x, z2 - z) / 0.03)); full += [(x + (x2 - x) * i / n, z + (z2 - z) * i / n) for i in range(n)]
        outline = full
    k = len(outline)
    c = V((sum(p[0] for p in outline) / k, 0, sum(p[1] for p in outline) / k))
    steps = 6
    verts, faces = [], []
    for y in (-thick / 2, thick / 2):
        verts.append((c.x, y, c.z))
        for s in range(1, steps + 1):
            verts += [(c.x + (x - c.x) * s / steps, y, c.z + (z - c.z) * s / steps) for x, z in outline]
    half = 1 + steps * k
    for f in (0, half):
        faces += [(f, f + 1 + j, f + 1 + (j + 1) % k) for j in range(k)]
        faces += [(f + 1 + s * k + j, f + 1 + (s + 1) * k + j, f + 1 + (s + 1) * k + (j + 1) % k, f + 1 + s * k + (j + 1) % k)
                  for s in range(steps - 1) for j in range(k)]
    e = 1 + (steps - 1) * k
    faces += [(e + j, half + e + j, half + e + (j + 1) % k, e + (j + 1) % k) for j in range(k)]
    o = mesh([(x, y + bend * (x - c.x) ** 2, z) for x, y, z in verts], faces, mat, smooth=bool(bend))
    if bend: o.data.set_sharp_from_angle(angle=math.radians(35))
    if bevel: bevelled(o, bevel)
    return o


def box(size, at=(0, 0, 0), mat=None, bevel=0.02, turn=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    o = mesh([(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)],
             [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, smooth=False)
    place(o, at, turn)
    if bevel: bevelled(o, bevel)
    return o


def move(x, m):
    """Moves a mesh, or hair, by a matrix."""
    if x.type == "MESH": return x.data.transform(m)
    n = len(x.data.points); P, R = np.empty(n * 3, np.float32), np.empty(n, np.float32); x.data.points.foreach_get("position", P); x.data.points.foreach_get("radius", R); M = np.array(m); x.data.points.foreach_set("position", (P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]).astype(np.float32).ravel()); x.data.points.foreach_set("radius", R * m.median_scale)


def place(o, at=(0, 0, 0), turn=(0, 0, 0), size=1.0):
    m = Matrix.Translation(V(at))
    for a, deg in zip("ZYX", (turn[2], turn[1], turn[0])): m = m @ Matrix.Rotation(math.radians(deg), 4, a)
    for x in flat([o]): move(x, m @ Matrix.Scale(size, 4))
    return o


def aim(o, at, direction, roll=0.0):
    """Moves a part built along +z so that it starts at `at` and points along `direction`."""
    q = V(direction).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z")
    for x in flat([o]): move(x, Matrix.Translation(V(at)) @ q)
    return o


def skin_points(o):
    """Points, normals and triangles of a finished object."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles()
    P, M, F = np.empty(len(me.vertices) * 3), np.empty(len(me.vertices) * 3), np.empty(len(me.loop_triangles) * 3, int)
    me.vertices.foreach_get("co", P); me.vertices.foreach_get("normal", M); me.loop_triangles.foreach_get("vertices", F); ev.to_mesh_clear()
    return P.reshape(-1, 3), M.reshape(-1, 3), F.reshape(-1, 3)


def fur(o, mat, count, length, flow=(0, 0.25, -1), lift=0.35, thick=0.0045, where=None, size=None, seed=1, curl=0.0, clump=0.0, group=24, stiff=0.35, rough=0.13, steps=6):
    """Grows real strands over the skin of `o`. `flow` is the way they lie: a direction, or a function of the points.
    `where(points, normals)` gives 0 to 1: how dense the hair is there; `size(points)` how long. `clump` draws groups together at the tip."""
    if isinstance(o, tuple) or o.get("sculpted"): lift = lift * 0.5  # on a head or a hide hair lies close; only on tubes and cloth it stands as told
    rnd = np.random.default_rng(seed); P, M, F = skin_points(o) if not isinstance(o, tuple) else o
    k = np.clip(where(P, M), 0, 1) if where else np.ones(len(P))
    area = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) * k[F].mean(1)
    if not area.sum(): area, count, length = area + 1, 1, length * 0.01  # nowhere to grow
    pick = rnd.choice(len(F), count, p=area / area.sum()); w = rnd.dirichlet((1, 1, 1), count)[:, :, None]
    p, n, k = (P[F[pick]] * w).sum(1), (M[F[pick]] * w).sum(1), (k[F[pick]][:, :, None] * w).sum(1)[:, 0]
    if size: k = size(p)
    unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6); n = unit(n)
    f = unit(np.asarray(flow(p), float) if callable(flow) else np.tile(np.array(flow, float), (count, 1)))
    d = unit(unit(f - n * (f * n).sum(1, keepdims=True)) * (1 - lift) + n * lift + rnd.normal(0, rough, (count, 3)))
    l = (length * (k if size else 0.35 + 0.65 * k) * rnd.uniform(0.7, 1.15, count))[:, None]; t = np.linspace(0, 1, steps)[None, :, None]
    bend = f * stiff + rnd.normal(0, rough * 0.8, (count, 3))
    S = (p - n * thick)[:, None] + (d * l)[:, None] * t + (bend * l * 0.5)[:, None] * t * t
    if clump:
        from scipy.spatial import cKDTree
        lead = rnd.choice(count, max(1, count // group), replace=False); own = lead[cKDTree(p[lead]).query(p)[1]]
        S += (S[own] + (p - p[own])[:, None] * 0.12 - S) * (clump * t ** 1.3)
        phase = rnd.uniform(0, 6.28, count)[own][:, None, None]; side = unit(np.cross(d, n))[own]
        if curl: S += (side[:, None] * np.sin(phase + t * 7) + n[own][:, None] * (np.cos(phase + t * 7) - np.cos(phase))) * curl * l[own][:, None] * t
    elif curl:
        phase = rnd.uniform(0, 6.28, count)[:, None, None]; S += (unit(np.cross(d, n))[:, None] * (np.sin(phase + t * 7) - np.sin(phase))) * curl * l[:, None]
    return strands_object(S, mat, thick)


def strands_object(strands, mat, thick):
    S = np.asarray(strands, np.float32); n, k = S.shape[:2]
    h = bpy.data.hair_curves.new("hair"); h.add_curves([k] * n); h.points.foreach_set("position", S.ravel())
    h.points.foreach_set("radius", np.tile(np.interp(np.linspace(0, 1, k), [0, 0.5, 0.75, 1], [1, 0.8, 0.55, 0.12]).astype(np.float32) * thick, n))
    h.materials.append(mat)
    o = bpy.data.objects.new("hair", h); bpy.context.scene.collection.objects.link(o)
    return o


def locks(spots, mat, length=0.12, spread=0.02, droop=0.3, seed=1, jitter=0.2, each=26, thick=0.0045, clump=0.75, stray=0.18, wave=0.0):
    """Hair that falls in locks: strands that start apart and meet at the tip. Each spot is (point, direction). `wave`: how far a lock swings to and fro on its way down."""
    rnd = np.random.default_rng(seed); out = []
    for p, d in spots:
        p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d)
        d = d + rnd.normal(0, jitter, 3); d /= np.linalg.norm(d); l = length * rnd.uniform(0.75, 1.3)
        sway = rnd.normal(0, stray, 3); side = np.array((math.cos(p[0] * 40), math.sin(p[0] * 40), 0)) * wave; turn, start = (rnd.uniform(9, 13), rnd.uniform(0, 6.28)) if wave else (0, 0)
        for _ in range(each):
            off = rnd.normal(0, spread, 3); m_ = l * rnd.uniform(0.7, 1.1)
            out.append([p + off * (1 - clump * t) + d * m_ * t + (sway + np.array((0, 0, -droop))) * m_ * t * t + side * t * math.sin(turn * t + start) for t in ((0, 0.25, 0.5, 0.75, 1) if not wave else np.linspace(0, 1, 11))])
    return strands_object(out, mat, thick)


# ---------------------------------------------------------------- the studio

def ground():
    """Catches the fighter's shadow and nothing else, so it stands on whatever the board draws."""
    o = mesh([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)])
    o.is_shadow_catcher = True


def rock(at, size, seed, hex=0x8a8880):
    o = ball((0, 0, 0), size, paint(hex, rough=0.9))
    for v in o.data.vertices: v.co *= 1 + 0.45 * noise.noise(v.co * (1.3 / size) + V((seed, 0, 0)))
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = 0.05
    for p in o.data.polygons: p.use_smooth = False
    place(o, at, (seed % 90, seed % 47, seed % 180))
    return o


def studio(px=512, width=2.7, centre=0.86, samples=64, elevation=ELEVATION, sun=False, key=(-3.2, -3.4, 5.4), drama=0.0, far=1.0):
    """`far`: how many times further off the lamps stand, equally bright at the middle, for a beast whose wing tips would come right beside them."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.cycles.max_bounces = 4; s.cycles.sample_clamp_direct = 3.0; s.cycles.sample_clamp_indirect = 1.5; s.cycles.use_adaptive_sampling = True
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = px if isinstance(px, tuple) else (px, px)
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    remember()
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    coord = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); ramp = N.new("ShaderNodeValToRGB")
    L.new(coord.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs[2], ramp.inputs[0]); L.new(ramp.outputs[0], N["Background"].inputs[0])
    ramp.color_ramp.elements[0].color = (0.20, 0.19, 0.15, 1); ramp.color_ramp.elements[1].color = (0.75, 0.85, 1.0, 1)
    N["Background"].inputs[1].default_value = 0.75 * (1 - 0.62 * drama)  # `drama` 1: a low sky, a hard key and a bright rim, for portraits
    lights = ((key, 560 * (1 + 0.45 * drama), 0.9, (1, 0.92, 0.78)), ((4.5, -2.5, 2.5), 90 * (1 - 0.6 * drama), 3, (0.65, 0.8, 1)), ((2.4, 4.2, 4.0), 330 * (1 + 1.3 * drama), 1.2, (0.80, 0.90, 1)))
    if sun:  # even light for wide ground
        for at, power, size, color in lights:
            d = bpy.data.lights.new("l", "SUN"); d.energy = power / 130; d.angle = 0.06; d.color = color; d.use_shadow = power > 500
            o = bpy.data.objects.new("l", d); s.collection.objects.link(o)
            o.rotation_euler = (V((0, 0, 0.8)) - V(at)).to_track_quat("-Z", "Y").to_euler()
        lights = ()
    for at, power, size, color in lights:
        at = tuple(V((0, 0, 0.8)) + (V(at) - V((0, 0, 0.8))) * far)
        d = bpy.data.lights.new("l", "AREA"); d.energy = power * far ** 2; d.size = size * far; d.color = color; d.use_shadow = power > 500
        o = bpy.data.objects.new("l", d); s.collection.objects.link(o); o.location = at
        o.rotation_euler = (V((0, 0, 0.8)) - V(at)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = width
    o = bpy.data.objects.new("c", cam); s.collection.objects.link(o); s.camera = o
    e, a = math.radians(elevation), 0.0
    o.location = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 12 + V((0, 0, centre))
    o.rotation_euler = (V((0, 0, centre)) - o.location).to_track_quat("-Z", "Y").to_euler()


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _paints.clear()


def shoot(path, line=True):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    if line: ink(path)


def ink(path, feet=None):
    """A thin dark line round the soldier, and a shadow that fades out before the picture's edge."""
    from PIL import Image, ImageFilter
    im = Image.open(path).convert("RGBA")
    px = np.asarray(im).astype(float)
    whole = px[..., 3] / 255
    body = np.clip((whole - 0.84) / 0.14, 0, 1)
    k = max(1, round(im.width / 400))
    solid = Image.fromarray((body * 255).astype(np.uint8))
    line = np.asarray(solid.filter(ImageFilter.MaxFilter(2 * k + 1)).filter(ImageFilter.GaussianBlur(k * 0.6))) / 255 * 0.8
    y, x = np.mgrid[0:im.height, 0:im.width]
    fx, fy = feet or (0.5, 0.75)
    far = np.hypot((x / im.width - fx) / 0.40, (y / im.height - fy) / 0.21)
    shadow = np.where(body > 0.5, 0, whole) * 2.1 * np.clip(1.25 - far, 0, 1) ** 0.8
    under = np.maximum(line, np.minimum(shadow, 0.66))
    a = body + under * (1 - body)
    rgb_ = (px[..., :3] * body[..., None] + np.array((22, 17, 20)) * (under * (1 - body))[..., None]) / np.maximum(a, 1e-6)[..., None]
    Image.fromarray(np.dstack([rgb_, a * 255]).clip(0, 255).astype(np.uint8)).save(path)
