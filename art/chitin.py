"""Hard skin and what is made of it: shells with pits, dust and scratches, sculpted heads and bodies, jointed legs, bodies in rings, eyes of a thousand facets. For The Hive, and for crabs."""
from beasts import *
from clay import egg, limb, block, melt, carve, crease, mirror
from heads import linear
from fishes import thin, mottle, outward
import clay, kit

CUT = 1  # count up after a change to `clump`: finished shapes are kept until their key changes


def chitin(hex=None, rough=0.36, sheen=None, pits=1.0, bare=0x30241a, mark=False):
    """Grown shell: pores, blotches, scuffs, dust on top and mud below. `sheen`: a second colour where it turns away. The side's colour is painted on by hand and wears off. Without `hex` the colour comes from the mesh, with `mark` its share of the side's colour too."""
    key = ("chitin", hex, rough, sheen, pits, bare, mark)
    if key in kit._paints: return kit._paints[key]
    t = kit.Nodes(f"c{len(kit._paints)}"); node, math_, mix, link, out = t.node, t.math, t.mix, t.link, t.out; kit._paints[key] = t.m; t.m["hex"] = -1 if hex is None else hex; coord = t.stored("rest")[1]
    def pattern(scale, detail=4): n = node("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; link(coord, n.inputs["Vector"]); return n.outputs[0]
    some = lambda x, over, k: math_("MULTIPLY", math_("SUBTRACT", x, over, clamp=True), k, clamp=True); times = lambda c, by: mix(1.0, c, [*by, 1], "MULTIPLY"); worn = some(pattern(8, 8), 0.36, 9)
    first = t.stored("tint")[0] if hex is None else kit.rgb(bare if hex == TEAM else hex)
    if hex is None or hex == TEAM: base = first if hex is None else mix(0.0, first, first)
    else: base = mix(0.0, first, first)
    paint_ = [x * 0.85 for x in kit.rgb(TEAM)[:3]] + [1]
    if hex == TEAM: base = mix(worn, base, paint_); t.mark_team(worn)
    elif mark: share = math_("MULTIPLY", t.stored("mark")[2], worn); base = mix(share, base, paint_); t.mark_team(share)
    dark, light = times(base, (0.30, 0.24, 0.22)), times(base, (1.5, 1.4, 1.25)); geo = node("ShaderNodeNewGeometry")
    c = mix(math_("MULTIPLY", some(pattern(6, 6), 0.46, 4), 0.55), base, times(base, (0.55, 0.50, 0.50))); c = mix(math_("MULTIPLY", some(pattern(21, 5), 0.55, 5), 0.40), c, light)
    v = node("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 85 if kit.fine else 48; link(coord, v.inputs["Vector"]); pit = math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("MULTIPLY", v.outputs[0], 3.4), clamp=True), some(pattern(5, 3), 0.36, 4)); c = mix(math_("MULTIPLY", pit, 0.55 * pits), c, dark)
    ao = node("ShaderNodeAmbientOcclusion", samples=4 if kit.fine else 1); ao.inputs["Distance"].default_value = 0.08; c = mix(math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("POWER", ao.outputs["AO"], 1.6)), 0.75), c, dark)
    if sheen is not None: f_ = node("ShaderNodeLayerWeight"); f_.inputs[0].default_value = 0.40; c = mix(math_("MULTIPLY", f_.outputs["Facing"], 0.75), c, kit.rgb(sheen))
    if kit.fine: b = node("ShaderNodeBevel", samples=4); b.inputs["Radius"].default_value = 0.008; dot = node("ShaderNodeVectorMath", operation="DOT_PRODUCT"); link(b.outputs[0], dot.inputs[0]); link(geo.outputs["Normal"], dot.inputs[1]); c = mix(math_("MULTIPLY", math_("MULTIPLY", math_("SUBTRACT", 1.0, dot.outputs["Value"]), 8.0, clamp=True), some(pattern(26, 3), 0.40, 4)), c, light)
    up = node("ShaderNodeSeparateXYZ"); link(geo.outputs["Normal"], up.inputs[0]); c = mix(math_("MULTIPLY", math_("MULTIPLY", up.outputs[2], some(pattern(11, 7), 0.47, 5), clamp=True), 0.22), c, kit.rgb(0x9c8a68))
    high = node("ShaderNodeSeparateXYZ"); link(coord, high.inputs[0]); c = mix(math_("MULTIPLY", math_("MULTIPLY", math_("SUBTRACT", 0.26, high.outputs[2], clamp=True), pattern(12, 5)), 3.6, clamp=True), c, kit.rgb(0x5a4a34))
    link(c, out.inputs["Base Color"]); link(math_("ADD", math_("MULTIPLY", pattern(17, 6), 0.55), math_("ADD", rough - 0.26, math_("MULTIPLY", pit, 0.25)), clamp=True), out.inputs["Roughness"]); out.inputs["Specular IOR Level"].default_value = 0.42
    relief = math_("ADD", math_("ADD", math_("MULTIPLY", pattern(38, 5), 0.8), math_("MULTIPLY", pattern(150, 3), 0.22)), math_("MULTIPLY", pit, -0.75 * pits)); bump = node("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.0065; link(relief, bump.inputs["Height"]); link(bump.outputs[0], out.inputs["Normal"]); return t.m


def shell(hex, rough=0.36): return chitin(hex, max(rough, 0.30))
def team_shell(): return chitin(TEAM, 0.40)
def hue(m): return linear(m if isinstance(m, int) else m["hex"])


def eye_shell(hex, bands=False):
    """An eye of many small lenses: honeycomb, darkest where it looks at you."""
    key = ("lenses", hex, bands)
    if key not in kit._paints:
        t = kit.Nodes("lenses"); kit._paints[key] = t.m; coord = t.stored("rest")[1]; v = t.node("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 210 if kit.fine else 90; v.inputs["Randomness"].default_value = 0.35; t.link(coord, v.inputs["Vector"]); w = t.node("ShaderNodeLayerWeight"); w.inputs[0].default_value = 0.35; a = kit.rgb(hex); c = t.mix(w.outputs["Facing"], [x * 0.45 for x in a[:3]] + [1], [min(1, x * 1.7 + 0.02) for x in a[:3]] + [1])
        c = t.mix(t.math("MULTIPLY", v.outputs[0], 0.7), c, [x * 0.2 for x in a[:3]] + [1]); t.link(c, t.out.inputs["Base Color"]); t.out.inputs["Roughness"].default_value = 0.22; t.out.inputs["Specular IOR Level"].default_value = 0.5; b = t.node("ShaderNodeBump", invert=True); b.inputs["Strength"].default_value = 0.35; b.inputs["Distance"].default_value = 0.002; t.link(v.outputs[0], b.inputs["Height"]); t.link(b.outputs[0], t.out.inputs["Normal"])
    return kit._paints[key]


def clump(spec, at=(0, 0, 0), size=0.01, hexes=(0x3a2a1a, 0x6a4a2a, 0xa08050), h=0.55, rough=0.36, sheen=None, seed=0, pits=1.0):
    """One sculpted piece of shell, both halves alike, in centimetres. `spec`: add ((middle, radii[, turn]), ...), limbs ((points, radii), ...), boxes ((middle, half, round), ...), cut ((points, radii, softness), ...), lines ((points, width, depth), ...) pressed in or, with depth below zero, raised, seams ((point, way), ...) all round, k how softly it melts; pale and dark: blobs of colour; mark(points) → share painted in the side's colour; ribs (waves per cm, depth): fine ridges."""
    s = {"add": (), "limbs": (), "boxes": (), "cut": (), "lines": (), "seams": (), "k": 2.5, "pale": (), "dark": (), "ribs": None, **spec}; mark = s.pop("mark", None); unit = lambda v: np.asarray(v, np.float32) / np.linalg.norm(v); reach = [np.abs(c) + np.max(r) for c, r, *_ in s["add"]] + [np.abs(c) + np.array(b) for c, b, _ in s["boxes"]] + [np.abs(p) + np.max(r) for pts, r in s["limbs"] for p in pts]; hi = np.max(reach, 0) + 1.5
    def shape(P):
        M = mirror(P); d = None
        for part in [egg(M, *a) for a in s["add"]] + [block(M, c, b, r) for c, b, r in s["boxes"]] + [limb(M, *a) for a in s["limbs"]]: d = part if d is None else melt(d, part, s["k"])
        for pts, r, k in s["cut"]: d = carve(d, limb(M, pts, r), k)
        for p, n in s["seams"]: q = (M - np.asarray(p, np.float32)) @ unit(n); d = d + 0.55 * np.exp(-(q / 0.42) ** 2) - 0.30 * np.exp(-((q - 1.3) / 0.8) ** 2)
        for pts, w, deep in s["lines"]: d = crease(d, np.maximum(thin(M, pts, (0.05,) * len(pts)), 0), w, deep)
        if s["ribs"]: d = d + s["ribs"][1] * np.sin(M[:, 0] * s["ribs"][0])
        return d - (0.16 if h > 0.5 else 0.06) * mottle(P, 3.2, 5)
    V_, F_, _ = clay.sculpt(shape, tuple(-hi), tuple(hi), h if kit.fine else h * 1.9, ("clump", CUT, h > 0.5, s)); M = mirror(V_); dark, mid, pale = (linear(x) for x in hexes); to = lambda C, c, k: C + (c - C) * np.clip(k, 0, 1)[:, None]; blob = lambda c, r: 1.25 - np.linalg.norm((M - np.array(c)) / np.array(r), axis=1)
    C = np.tile(mid, (len(V_), 1)) * (1 + 0.16 * mottle(V_, 5, seed + 1))[:, None]
    for c, r in s["pale"]: C = to(C, pale, blob(c, r) * 2.2 + 0.25 * mottle(V_, 2.5, seed + 3))
    for c, r in s["dark"]: C = to(C, dark, blob(c, r) * 2.2 + 0.25 * mottle(V_, 2.5, seed + 4))
    for p, n in s["seams"]: C = to(C, dark * 0.55, 0.95 * np.exp(-(((M - np.array(p)) @ unit(n)) / 0.55) ** 2))
    for pts, w, deep in s["lines"]: C = to(C, dark * 0.7 if deep > 0 else pale, 0.75 * np.exp(-(np.maximum(thin(M, pts, (0.05,) * len(pts)), 0) / (w * 1.3)) ** 2))
    m = None if mark is None else np.clip(mark(M) + 0.10 * mottle(V_, 2.0, seed + 6), 0, 1); return solid(V_ * size + np.array(at), outward(V_, F_), chitin(None, rough, sheen, pits, mark=m is not None), tint=np.clip(C, 0, 1), **({} if m is None else {"mark": np.repeat(m[:, None], 3, 1)}))


def rings(pts, radii, mats, n=6, flat=1.0, side=(1, 0, 0), marks=(), skin=None, stretch=0.0, step=0.035, seed=0, seg=48, rough=0.36, sheen=None, gap=None):
    """A hind body in overlapping plates from the first point to the last, one skin, the colours by turns. `radii`: (share of the way, radius). `marks`: which plates wear the side's colour. `skin`, `stretch`: the soft skin between plates that a full belly pulls apart, and how much of each part it takes."""
    P = [V(p) for p in spline([tuple(p) for p in pts], 12)]; L = len(P) - 1; at = lambda t: P[int(min(t, 0.9999) * L)].lerp(P[min(int(min(t, 0.9999) * L) + 1, L)], min(t, 0.9999) * L % 1); r = lambda t: float(np.interp(t, [a for a, _ in radii], [b for _, b in radii])); us = np.array((0.0, 0.03, 0.09, 0.18, 0.30, 0.45, 0.60, 0.74, 0.85, 0.92, 0.965, 0.99)); ks = np.array((-2.2, -1.6, -0.6, 0.0, 0.4, 0.7, 0.9, 1.0, 1.0, 0.7, 0.0, -1.2)); soft = None if skin is None else linear(skin); rows, C, K = [], [], []; rnd = np.random.default_rng(seed)
    for i in range(n):
        base = hue(mats[i % len(mats)]); base = base * (1 + rnd.uniform(-0.08, 0.08))
        for u, k in zip(us, ks):
            t = (i + u) / n; c = at(t); d = (at(min(1, t + 0.012)) - at(max(0, t - 0.012))).normalized(); a = V(side) - d * d.dot(V(side)); a.normalize(); b = d.cross(a); thinr = u < stretch; g = r(t) * (1 + (step * k if not thinr else step * (0.4 + 1.6 * math.sin(math.pi * u / stretch)))); row = []
            for q in np.linspace(0, TAU_, seg, endpoint=False):
                w = 1 + 0.010 * math.sin(3 * q + i * 2.1) + 0.008 * math.sin(7 * q + 5 * t); p = c + a * math.cos(q) * g * w + b * math.sin(q) * g * flat * w; low = max(0.0, -(p.z - c.z) / max(g, 1e-6)); col = soft * (1 - 0.25 * abs(math.cos(4 * q))) if thinr else base * (1 - 0.62 * max(0, (u - 0.80) / 0.19) ** 1.5) * (0.55 + 0.45 * min(1, u / 0.12)); col = col + (col * 1.35 + 0.02 - col) * low * 0.7; row.append(p); C.append(col); K.append(0.0 if thinr or i not in marks or low > 0.45 else min(1.0, min((u - 0.05) * 12, (0.93 - u) * 14)))
            rows.append(row)
    o = loft(rows, chitin(None, rough, sheen, mark=bool(marks))); store(o.data, "tint", np.clip(np.array(C), 0, 1))
    if marks: store(o.data, "mark", np.repeat(np.clip(np.array(K), 0, 1)[:, None], 3, 1))
    return o


TAU_ = 2 * math.pi


def bristle(f, bone, o, hex=0x2a2018, length=0.018, count=700, where=None, seed=1, lift=0.75, thick=0.0008, flow=(0, 0.7, -0.2)):
    """Single stiff hairs, far apart, as they stand on shells."""
    if kit.fine: f.on(bone, fur(o, hair_paint(hex), count, length, flow=flow, lift=lift, thick=thick, where=where, stiff=0.5, seed=seed))
    else: f.on(bone, fur(o, hair_paint(hex), count // 4, length * 1.2, flow=flow, lift=lift, thick=thick * 2.6, where=where, stiff=0.5, seed=seed))


def legs_of(f, legs, mat, thick=0.030, hairs=True, joint_=None, foot=None, first=0, fat=1.0, hair_=0x2a2018, spurs=True, hairy=1):
    """Insect legs: a cone at the body, a strong thigh, a thin shin with spurs, a foot of small beads and two claws. `thick` may be a list, one per leg."""
    joint_ = joint_ or mat
    for s, x in (("L", 1), ("R", -1)):
        for i, (h, k, e) in enumerate(legs):
            if i < first: continue
            t = thick[i] if isinstance(thick, (list, tuple)) else thick; h, k, e = (V((p[0] * x, p[1], p[2])) for p in (h, k, e)); out = (k - (h + e) / 2).normalized(); d = k - h; at = lambda q, b=0.0: h + d * q + out * t * b
            up = tube([at(0.0), at(0.14, 0.22), at(0.36, 0.40), at(0.62, 0.30), at(0.86, 0.06), at(1.0)], [t * 0.62, t * 0.92 * fat, t * 1.14 * fat, t * 0.92 * fat, t * 0.60, t * 0.62], mat, seg=16, n=5); f.on(f"up{i}{s}", up, tube([at(-0.16, -0.1), at(-0.02), at(0.07, 0.05)], [t * 1.15, t * 1.10, t * 0.66], joint_, seg=16, n=4), ball(k, t * 0.64, joint_))
            d2 = e - k; at2 = lambda q, b=0.0: k + d2 * q + out * t * b; A_ = at2(0.74, 0.10); lo = tube([k, at2(0.10, 0.16), at2(0.34, 0.34), at2(0.60, 0.22), A_], [t * 0.50, t * 0.56, t * 0.47, t * 0.42, t * 0.50], mat, seg=14, n=5); run = V((d2.x, d2.y - 0.25 * abs(d2.x), 0)); run = run.normalized() if run.length > 1e-4 else V((0, -1, 0)); P = [A_, A_.lerp(e, 0.34), A_.lerp(e, 0.66), e + V((0, 0, t * 0.10)), e + run * t * 1.0 + V((0, 0, t * 0.06))]; parts = [tube([a, a.lerp(b, 0.8), b], [t * 0.20, t * (0.33 - 0.03 * j), t * 0.20], joint_, seg=10, n=3) for j, (a, b) in enumerate(zip(P, P[1:]))]; end = P[-1]; across = V((-run.y, run.x, 0)); f.on(f"lo{i}{s}", lo, parts, [tube([end, end + (run * 0.55 + across * 0.42 * z) * t + V((0, 0, t * 0.22)), end + (run * 1.05 + across * 0.50 * z) * t - V((0, 0, t * 0.12))], [t * 0.13, t * 0.10, t * 0.01], joint_, seg=6, n=4) for z in (-1, 1)])
            if spurs: f.on(f"lo{i}{s}", [spike(A_ + across * z * t * 0.3, tuple(d2.normalized() + across * 0.5 * z), t * 1.5, t * 0.13, joint_) for z in (-1, 1)])
            if hairs: f.on(f"lo{i}{s}", [spike(at2(q, -0.2), tuple(out * -0.7 + d2.normalized() * 0.9 + across * 0.5 * (-1) ** j), t * 0.95, t * 0.095, joint_) for j, q in enumerate(np.linspace(0.18, 0.66, 6))])
            for b, o, j in ((f"up{i}{s}", up, 0), (f"lo{i}{s}", lo, 1)): bristle(f, b, o, hair_, t * (0.6 + 0.15 * hairy), 170 * hairy ** 2, seed=i * 4 + j, lift=0.75 if hairy < 2 else 0.42, flow=tuple(d2.normalized()))


def feelers(f, root, points, r=0.010, mat=None, stiff=30, clubs=0.0):
    """Two antennae of many beads that lag behind the head. `clubs`: how much the last beads swell."""
    mat = mat or shell(0x1c1614); m = 26 if kit.fine else 16
    for s, x in (("L", 1), ("R", -1)):
        P = [V(root) + V((p[0] * x, p[1], p[2])) for p in [(0, 0, 0), *points]]; name = f"feeler{s}"; f.rig.hang(name, "muzzle", tuple(P[0]), tuple(P[-1]), stiff, 3.5, 0.0); Q = [V(q) for q in spline([tuple(p) for p in P], 12)]; Q = [Q[int(t * (len(Q) - 1))] for t in np.linspace(0, 1, m)]; share = 1 / (len(P) - 1); f.on(name, tube(Q, [r * (1.0 if j / m < share else (1 - 0.55 * j / m) * (1.10 if j % 2 else 0.78)) * (1 + clubs * max(0, j / m - 0.75) * 4) for j in range(m)], mat, seg=10, n=2), ball(P[0], r * 1.7, mat))


def jaws(f, at, long=0.16, wide=0.05, thick=0.020, mat=None, teeth=3, hook=0.8, up=0.0, bone="jaw"):
    """A pair of mandibles that close sideways: broad at the hinge, a hooked point, teeth on the inner edge that grow out of it."""
    mat = mat or shell(0x2a1610)
    for s, x in (("L", 1), ("R", -1)):
        a = V((at[0] * x, at[1], at[2])); w0 = wide * 0.9 - (at[0] + wide) * hook; pts = [a + V((0, thick * 0.8, 0)), a + V((x * wide * 0.7, -long * 0.16, up * 0.1)), a + V((x * wide, -long * 0.42, up * 0.4)), a + V((x * wide * 0.80, -long * 0.74, up * 0.75)), a + V((x * w0, -long, up))]; line = [V(q) for q in spline([tuple(p) for p in pts], 8)]; q_ = lambda t: line[int(t * (len(line) - 1))]
        f.on(f"{bone}{s}", ball(a, thick * 1.15, mat), tube(pts, [(thick * 1.05, thick * 1.00), (thick * 1.10, thick * 0.85), (thick * 0.90, thick * 0.62), (thick * 0.60, thick * 0.46), 0.0015], mat, seg=18, n=7), [tube([q_(q) + V((x * thick * 0.35, 0, 0)), q_(q) + V((-x * thick * 0.55, -thick * 0.15, 0)), q_(q) + V((-x * thick * (1.75 - 0.5 * q), -thick * 0.55, 0))], [thick * 0.62, thick * 0.40, 0.001], mat, seg=10, n=3) for q in np.linspace(0.36, 0.84, teeth)])


def facets(f, spots, hex=0x2a1a10, bone="muzzle"):
    """Eyes: (x, y, z, three radii, and perhaps a turn) on the left, and the same on the right."""
    for x, y, z, rx, ry, rz, *turn_ in spots: a = turn_[0] if turn_ else (0, 0, 0); [f.on(bone, ball((s * x, y, z), (rx, ry, rz), eye_shell(hex), (a[0], a[1] * s, a[2] * s))) for s in (-1, 1)]


def beetle_shell(f, z, long=0.62, wide=0.30, high=0.24, mat=None, y0=0.08, ribs=True, bone="belly", trim=None, band=None):
    """Two hard wing cases that meet in a seam, with rows of furrows and a rolled rim."""
    mat = mat or shell(0x2a3a20); groove = lambda q: 1 - (0.020 * math.exp(-(math.sin(q * 6.4) / 0.24) ** 2) if ribs else 0.0)
    for x in (-1, 1):
        rows = []
        for t in np.linspace(0, 1, 33): k = max(math.sin(math.pi * min(1, 0.16 + 0.84 * t) ** 0.85) ** 0.62 if t < 1 else 0.02, 0.03); y = y0 + long * t; edge = lambda q: 1 + 0.035 * math.exp(-((q - 1.66) / 0.05) ** 2); rows.append([V((x * (0.004 + wide * k * math.sin(q) * groove(q) * edge(q)), y - 0.018 * math.cos(q) * (t < 0.05), z + high * k * math.cos(q) * groove(q) * edge(q) - 0.10 * t * t)) for q in np.linspace(0, 1.75, 56)] + [V((x * wide * k * 0.92 * math.sin(q), y, z + high * k * 0.92 * math.cos(q) - 0.10 * t * t)) for q in np.linspace(1.75, 0.02, 20)])
        f.on(bone, loft(rows, mat))
        if band: f.on(bone, loft([[V((p.x * 1.012, p.y, z + (p.z - z) * 1.012)) for p in r] for r in rows[band[0]:band[1]]], team_shell()))
        if trim: f.on(bone, tube([r[53] for r in rows], [0.009] * 33, trim, seg=8, n=1))


# ---------------------------------------------------------------- heads, in centimetres, the face towards -Y

ANT = dict(add=(((0, 0, 0), (9.4, 12.0, 7.6)), ((4.6, 6.2, 0.8), (5.2, 6.2, 6.0)), ((0, -9.8, -1.4), (5.0, 4.2, 3.7)), ((5.4, -7.0, -1.6), (3.8, 6.0, 4.0))), cut=(([(0, 15.0, 1.5), (0, 10.5, 1.0)], (3.4, 1.4), 3.0),), lines=(([(0, -6.0, 6.4), (0, 0, 7.8), (0, 7, 7.0)], 0.30, 0.50), ([(0, -7.0, 4.8), (4.0, -8.2, 2.4), (5.8, -10.6, -1.6)], 0.42, 0.70), ([(3.2, -7.8, 4.6), (5.2, -3.0, 6.0), (6.4, 2.0, 5.4)], 1.0, 0.95)), pale=(((0, -11.0, -1.0), (4.5, 4, 4)),), dark=(((0, 9, 5), (9, 7, 6)),), eyes=(((8.1, -2.4, 2.4), (1.9, 3.1, 2.6)),), root=(3.4, -8.6, 4.4), jaw=(4.6, -12.0, -2.4))
SQUARE = dict(boxes=(((0, 0, 0), (11.0, 11.0, 7.0), 5.8),), add=(((6.2, 6.5, 1.0), (5.6, 6.6, 6.8)), ((0, -11.0, -1.0), (6.0, 3.4, 3.6)), ((7.6, -8.0, -1.4), (4.0, 5.0, 4.4))), cut=(([(0, 16.0, 2.0), (0, 11.0, 1.4)], (4.6, 2.0), 3.0),), lines=(([(0, -8.0, 6.0), (0, 0, 7.4), (0, 9, 6.6)], 0.36, 0.70), ([(0, -8.6, 5.0), (4.8, -10.0, 2.4), (7.0, -12.0, -1.8)], 0.42, 0.80), ([(4.2, -9.0, 4.8), (6.6, -3.0, 6.8), (8.0, 3.0, 6.2)], 1.0, 0.95), ([(10.6, -6, -1), (11.0, 4, 0)], 0.5, 0.5)), ribs=(2.6, 0.07), pale=(((0, -13.0, -1.0), (5, 3, 4)),), dark=(((0, 6, 7), (10, 8, 5)),), eyes=(((11.0, -2.0, 2.6), (1.5, 2.9, 2.5)),), root=(4.2, -10.2, 4.0), jaw=(6.2, -13.0, -1.6))
WASP = dict(add=(((0, 0, 0), (8.6, 5.6, 9.0)), ((4.4, -1.0, -4.8), (4.2, 4.4, 4.8)), ((0, -4.4, -4.4), (4.7, 2.8, 4.6)), ((2.2, -5.2, 1.6), (1.7, 1.4, 1.7)), ((0, 1.0, 6.0), (5.6, 4.6, 4.4))), k=2.0, lines=(([(0, -7.4, 0.2), (3.4, -6.8, -1.0), (4.9, -5.4, -5.0), (3.4, -4.6, -8.6)], 0.34, 0.60), ([(0, -6.6, 1.0), (0, -5.2, 7.0)], 0.30, 0.55), ([(6.6, -4.4, -4.5), (6.4, -2.0, -8.5)], 0.35, 0.45)), pale=(((0, -6.6, -4.6), (3.9, 3.6, 4.0)), ((2.0, -6.0, 3.4), (1.6, 3, 1.6))), dark=(((0, 0, 8.4), (6.5, 6, 3.6)), ((2.2, -6.2, 1.0), (1.8, 2, 1.4))), eyes=(((7.0, -1.2, 1.4), (2.7, 4.3, 6.0), (0, -12, 14)),), dots=((0, -3.6, 8.0, 0.75), (1.7, -2.4, 8.9, 0.75)), root=(2.3, -6.2, 1.9), jaw=(3.2, -5.4, -7.8))
HOPPER = dict(limbs=(([(0, 2.0, 7.0), (0, -0.6, 2.0), (0, -3.0, -5.0), (0, -3.8, -11.0)], (6.6, 7.4, 6.2, 4.2)),), add=(((4.6, 1.0, -3.5), (3.7, 5.4, 7.2)), ((0, -3.8, 9.6), (3.0, 4.6, 2.8)), ((0, -5.4, -9.6), (4.3, 3.2, 4.0))), cut=(([(5.8, -5.0, -9.0), (6.4, -1.0, -12.0)], (1.6, 1.8), 1.5),), lines=(([(1.5, -8.0, 8.0), (1.9, -8.6, 2.0), (2.6, -9.2, -5.5)], 0.42, -0.62), ([(5.6, -4.6, 1.6), (5.8, -5.0, -6.4)], 0.35, 0.70), ([(0, -9.8, -6.2), (3.6, -8.0, -6.8), (5.8, -4.0, -6.6)], 0.36, 0.75), ([(0, -8.8, -10.6), (3.8, -6.4, -10.8)], 0.36, 0.60), ([(6.8, 1.5, 6), (7.2, 2.5, -8)], 0.5, 0.55)), k=2.0, pale=(((3.0, -7.0, -9.0), (4.6, 5, 4.2)), ((6.4, -1, -3), (3, 4, 5))), dark=(((0, 0, 10.4), (3.4, 9, 2.6)), ((6.2, -5.0, -1.0), (1.5, 2.0, 4.6))), eyes=(((6.0, -2.4, 6.4), (2.7, 3.8, 5.0), (14, 0, 0)),), root=(2.1, -7.4, 8.6), jaw=(3.0, -6.0, -12.4))
STAG = dict(boxes=(((0, 0, 0), (18.0, 9.0, 6.4), 5.4),), limbs=(([(0, -7.0, 5.0), (8, -7.4, 6.0), (14.5, -5.0, 6.2), (17.5, 0.0, 4.8)], (1.4, 1.8, 2.0, 1.0)),), add=(((8.8, -8.4, -0.4), (6.0, 5.0, 5.2)), ((0, 7, 1), (15, 5, 5.6)), ((0, -9.4, -1.0), (5.5, 4.0, 2.6))), cut=(([(0, -10.5, 5.6), (7, -9.0, 6.4)], (3.0, 2.0), 2.0),), lines=(([(0, -3, 6.6), (0, 8, 6.4)], 0.4, 0.5), ([(5, -2, 6.6), (8, 7, 6)], 0.5, 0.5), ([(3.0, -10.6, 2.5), (3.4, -12.0, -2.0)], 0.4, 0.8)), k=2.2, dark=(((0, 6, 5), (15, 6, 5)),), pale=(((9, -12, 0), (6, 3.4, 4)),), eyes=(((17.4, -3.4, 0.2), (2.2, 3.7, 3.0)),), root=(15.0, -8.2, 0.6), jaw=(9.0, -11.0, -0.6))
GROUND = dict(add=(((0, 0, 0), (8.2, 10.6, 6.4)), ((0, 9.0, 0), (6.2, 5.2, 5.6)), ((0, -9.6, -1.6), (5.0, 3.8, 3.0)), ((5.0, -5.6, -0.8), (3.8, 5.0, 4.0))), lines=(([(2.6, -8.0, 4.0), (3.2, -2.0, 6.0), (2.6, 3.0, 5.8)], 0.7, 0.80), ([(0, -8.0, 3.4), (4.6, -9.0, 1.0), (5.4, -10.4, -2.0)], 0.40, 0.65)), dark=(((0, 8, 3), (8, 5, 5)),), pale=(((0, -11, -1), (4.6, 3.4, 3.4)),), eyes=(((7.6, -1.4, 1.8), (2.4, 3.5, 3.1)),), root=(5.2, -7.0, 1.4), jaw=(4.4, -11.4, -2.4))
MANTIS = dict(limbs=(([(0, 0.4, 6.4), (0, -0.4, -1.0), (0, -1.4, -8.6)], (3.9, 3.3, 1.7)), ([(0, 0.2, 6.6), (6.4, -0.4, 6.0)], (3.6, 2.7)), ([(4.8, -0.6, 4.4), (1.0, -1.2, -5.4)], (2.4, 1.6))), add=(((0, -2.9, 1.4), (2.6, 1.3, 2.0)), ((0, 1.6, 9.0), (3.4, 2.2, 1.7))), k=1.6, lines=(([(0, -4.0, 3.8), (2.8, -3.6, 2.6), (2.4, -3.2, 0.2), (0, -3.6, -0.6)], 0.24, 0.42), ([(0, -3.0, -3.4), (2.2, -2.2, -3.4)], 0.24, 0.42), ([(2.6, -3.0, 6.6), (2.0, -1.0, 9.6)], 0.28, 0.40)), pale=(((0, -3.0, -5.6), (2.2, 2.4, 3.4)), ((0, -4, 1.4), (2.0, 1.6, 1.6))), dark=(((0, 2, 9.6), (3, 3, 1.6)),), eyes=(((7.6, -0.8, 6.0), (2.9, 3.3, 4.7), (0, -24, 0)),), dots=((0, -2.6, 9.0, 0.55), (1.2, -2.4, 9.9, 0.55)), root=(1.6, -3.0, 6.4), jaw=(1.4, -2.2, -8.8))
LION = dict(add=(((0, 0, 0), (10.6, 11.2, 5.0)), ((6.4, -6.4, 0), (5.0, 5.4, 4.6)), ((0, 9.5, 0), (7.0, 4.0, 4.4)), ((0, -10.4, -0.4), (5.4, 2.6, 2.6))), lines=(([(0, -4, 5.0), (0, 9, 4.6)], 0.4, 0.6), ([(2.6, -7.0, 4.4), (5.0, 0.0, 4.8), (5.6, 7.0, 3.8)], 0.7, 0.7)), cut=(([(8.4, -13.0, 0), (7.8, -10.0, 0)], (2.4, 1.6), 1.2),), pale=(((3.8, -2, 5), (2.0, 7, 3)),), dark=(((0, 3, 5), (2.4, 9, 3)), ((9, 0, 3), (3, 9, 3))), eyes=(((10.4, -6.6, 3.0), (1.5, 1.7, 1.6)), ((8.8, -8.0, 3.8), (1.1, 1.2, 1.2))), root=(7.4, -9.2, 3.2), jaw=(6.6, -11.4, 0.2))
LAMP = dict(add=(((0, 0, 0), (6.2, 5.6, 5.2)), ((0, -4.4, -2.0), (3.4, 2.8, 2.6)), ((2.0, -4.2, 1.6), (1.6, 1.8, 1.8))), k=1.6, lines=(([(0, -5.6, 1.0), (0, -3, 5)], 0.26, 0.4), ([(0, -6.0, -0.2), (3.0, -4.6, -1.4)], 0.26, 0.4)), pale=(((0, -6, -2), (3, 2.6, 2)),), eyes=(((4.7, -2.4, 0.4), (3.3, 3.6, 4.0)),), root=(2.0, -5.4, 2.4), jaw=(1.6, -6.0, -3.0))
PEDE = dict(add=(((0, 0, 0), (12.2, 10.6, 5.8)), ((0, -7.4, -0.8), (8.4, 5.4, 4.5)), ((6.6, 3.6, -0.6), (6.0, 6.6, 4.8))), lines=(([(0, -4.6, 5.6), (6.0, -3.4, 4.8), (11.4, 0.6, 1.6)], 0.40, 0.65), ([(3.4, 0, 5.4), (4.2, 8.4, 3.6)], 0.40, 0.55)), dark=(((0, 4, 5), (4, 8, 3)), ((11, 2, 0), (3, 8, 4))), pale=(((0, -11, -1), (6, 3.4, 3)),), eyes=(((7.2, -7.6, 3.0), (1.5, 1.7, 1.4)), ((9.4, -5.6, 2.2), (1.3, 1.5, 1.3)), ((8.8, -7.0, 0.8), (1.1, 1.2, 1.1))), root=(4.4, -10.6, 1.8), jaw=(5, -10, -4))


def face_at(at, tall, drop=1.3):
    """Tells the card where the face is, in metres as built, and how tall: it is framed like the head of a person, only lower: a beast fills the picture above and below its face."""
    from types import SimpleNamespace
    from people import Head
    Head.made.append(SimpleNamespace(at=np.array(at, float) + (0, 0, drop * tall), size=tall / 24))


def bug_head(f, spec, at, hexes, size=0.01, eye=0x2a1a10, key=0, h=0.42, rough=0.36, hair_=0x3a2a1c, sheen=None, hairs=140, drop=1.3):
    """Sculpts a head on the bone "muzzle" with its eyes and hairs. Gives the places of the feelers' root and the jaws' hinge in metres."""
    s = dict(spec); eyes, dots, root, jaw = s.pop("eyes"), s.pop("dots", ()), s.pop("root"), s.pop("jaw"); s["lines"] = (*s.get("lines", ()), ); s["add"] = (*s.get("add", ()), *[(c, tuple(x * 1.10 + 0.25 for x in r), t[0] if t else None) for c, r, *t in eyes]); at = V(at); face_at(at, 19 * size, drop); put = lambda p: at + V(p) * size; o = f.on("muzzle", clump(s, tuple(at), size, hexes, h, rough, sheen, key)); out = lambda c, r: V(c) + V((r[0] * 0.30, -r[1] * 0.10, r[2] * 0.06)); facets(f, [(*put(out(c, r)), *(x * size for x in r), t[0] if t else (0, 0, 0)) for c, r, *t in eyes], eye); f.on("muzzle", [ball(put((x * q, y, z)), r * size, paint(0x140c08, kind="wet")) for x, y, z, r in dots for q in ((-1, 1) if x else (1,))]); hairs and bristle(f, "muzzle", o, hair_, size * 1.6, hairs, seed=3 + key, flow=(0, -0.6, 0.3)); return tuple(put(root)), tuple(put(jaw))
