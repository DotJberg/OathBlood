"""Big animals, built as nature builds them: joints first, one line of measures for the body, muscles from bone to bone, the skin with its folds over them, then what people hang on it.

Everything here is in the animal's own centimetres, with the hip joint at y = 0, the nose towards -Y; `k` makes it as large as it is. An animal is a dictionary of measures:
`body`: rows from the tail to the skull (y, z of the middle, half width, how far up, how far down). `J`: its joints for the rig. `head`: see `skull`.
"""
from outfit import *
import clay
from clay import egg, limb, melt, carve, crease, pool, mirror, sculpt
from heads import linear
from fishes import mottle, eye_ball
from mounts import woven
import moves

CUT = 3
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
at_ = lambda *v: np.array(v, float)


# ---------------------------------------------------------------- shapes

def along(P, rows, n=4):
    """For each point the nearest place on the animal's middle line: its measures there, how far to the side, up (+) or down it lies, how far past the end."""
    C = clay.curve(rows, n).astype(np.float32); A, B = C[:-1], C[1:]; best, seg, share = np.full(len(P), 1e9, np.float32), np.zeros(len(P), int), np.zeros(len(P), np.float32); y, z = P[:, 1], P[:, 2]
    for i, (a, b) in enumerate(zip(A, B)):
        dy, dz = b[0] - a[0], b[1] - a[1]; t = np.clip(((y - a[0]) * dy + (z - a[1]) * dz) / (dy * dy + dz * dz), 0, 1); d = (y - a[0] - t * dy) ** 2 + (z - a[1] - t * dz) ** 2; k = d < best; best[k], seg[k], share[k] = d[k], i, t[k]
    a, b = A[seg], B[seg]; M = a + (b - a) * share[:, None]; d = b[:, :2] - a[:, :2]; d /= np.linalg.norm(d, axis=1, keepdims=True); oy, oz = y - M[:, 0], z - M[:, 1]
    return M, oy * d[:, 1] - oz * d[:, 0], np.abs(oy * d[:, 0] + oz * d[:, 1]), (seg + share) / n


def torso(P, rows, e=2.2):
    """The distance to a body of these measures. `e` above 2: squarer than an egg."""
    M, v, o, _ = along(P, rows); w, h = M[:, 2], np.where(v > 0, M[:, 3], M[:, 4]); x = np.abs(P[:, 0]); q = ((x / w) ** e + (np.abs(v) / h) ** e) ** (1 / e); q = np.sqrt(q * q + (o / (0.5 * (w + h))) ** 2); far = np.sqrt(x * x + v * v + o * o)
    return np.where(q > 0.35, (q - 1) * far / np.maximum(q, 0.35), -np.minimum(w, h) * (1 - q))


def leg_two(M, A):
    """One hind leg of an animal that walks on its toes: thigh in three muscles, the drumstick, tendons, spread toes with pads."""
    h, k, a, b = (at_(*A[n]) for n in ("hip", "knee", "hock", "ball")); m, l, c = A.get("thigh", 1.0), A.get("shank", 1.0), A.get("calf", 1.0); up = at_(0, 0, 1); T = limb
    front = T(M, [h + (0, -13 * m, 11 * m), (h + k) / 2 + (0.8, -7 * m, 3), k + (0, -1.0, 3)], (8.5 * m, 8.6 * m, 5.0 * l), flat=((1, 0, 0), 0.80)); mid = T(M, [h + (0.5, 1, 9 * m), (h + k) / 2 + (1.4, 2.0 * m, 1), k + (0.4, 3.0, 2)], (12.0 * m, 11.0 * m, 5.6 * l), flat=((1, 0, 0), 0.74))
    back = T(M, [h + (-0.4, 13 * m, 7 * m), (h + k) / 2 + (0.6, 11.0 * m, -1), k + (0.0, 6.0 * l, -2.5)], (9.5 * m, 7.4 * m, 3.6 * l), flat=((1, 0, 0), 0.80)); d = pool(mid, front, back, k=3.2)
    calf = T(M, [k + (0.5, 4.0 * l, 0), k * 0.62 + a * 0.38 + (0.6, 3.2 * l, 1.0), k * 0.2 + a * 0.8 + (0, 2.2 * l, 0), a + (0, 2.6 * l, 1)], (6.0 * l * c, 6.6 * l * c, 3.0 * l, 2.0 * l)); shin = T(M, [k + (0, -0.6, 0), k * 0.6 + a * 0.4 + (0.2, -1.4 * l, 0), a], (5.4 * l, (4.7 - 1.2 * (c - 1)) * l, (3.4 - 2.4 * (c - 1)) * l)); d = melt(d, pool(calf, shin, egg(M, k + (0.3, -1.8 * l * c * c, 0.8), (4.6 * l * c, 4.4 * l, 5.4 * l)), k=1.8), 3.0)
    f = A.get("foot", 1.0); t = c - 1; heel = egg(M, a + (0, (0.8 + 3.2 * t) * l, 0.6 + 4.0 * t), ((3.7 - 1.6 * t) * l, (4.3 - 2.4 * t) * l, (4.0 + 2.2 * t) * l)); cord = T(M, [a + (0, (3.2 + 2.4 * t) * l, 2 + 5 * t), (a + b) / 2 + (0, (3.0 + 2.0 * t) * l, 0), b + (0, 2.6 * f, 0)], (1.5 * l, 1.2 * l, 1.8 * f))
    d = melt(d, pool(T(M, [a, (a + b) / 2 + (0, 0.4 - 1.6 * t, 0), b], (3.5 * l, (2.9 - 1.1 * t) * l, 3.5 * f)), heel, cord, k=1.4 - 0.9 * t), 1.8)  # with a strong calf the heel stands out and the tendon behind the shin is free, and plates run down its front as on a bird
    if t: u = np.clip((a[2] - M[:, 2]) / (a[2] - b[2]), 0, 1); d = d - 0.42 * l * np.abs(np.sin(M[:, 2] * 1.15)) ** 0.6 * smooth(a[1] + (b[1] - a[1]) * u - M[:, 1], -1.0, 1.6) * smooth(u * (1 - u), 0.02, 0.10) * smooth(a[2] + 2 - M[:, 2], 0, 3)
    toes = [egg(M, b + (0, 0.6 * f, -b[2] + 3.0 * f), (4.4 * f, 4.8 * f, 3.4 * f))]
    for x, y in A["toes"]:
        t = at_(b[0] + x, b[1] + y, 2.3 * f); r0 = at_(b[0] + x * 0.22, b[1] - 1.0, b[2] * 0.62); toes.append(T(M, [r0, r0 * 0.45 + t * 0.55 + (0, 0, 0.9 * f), t], (3.0 * f, 2.6 * f, 1.9 * f)))
        for s in (0.42, 0.72, 1.0): p = r0 + (t - r0) * s; p[2] = 1.9 * f; toes.append(egg(M, p, (2.5 * f, 2.7 * f, 2.0 * f)))  # pads that spread on the ground
    return melt(d, np.maximum(pool(*toes, k=0.9), 0.25 - M[:, 2]), 1.6)


def leg_pillar(M, A, end):
    """A leg that carries tons: `end` "fore" or "hind". A column with a sagging knee, on a round foot that spreads, with blunt toes round its front."""
    g = A[end]; top, joint, low, foot = (at_(*p) for p in g["line"]); r0, r1, r2, r3 = g["thick"]; f = g.get("foot", 1.0); flat_ = ((1, 0, 0), g.get("flat", 0.80)); y = 5.0 if end == "hind" else 2.5
    d = limb(M, [top, (top + joint) / 2 + (1.0, 0.25 * y, 0), joint], (r0, (r0 + r1) / 2 + 1.0, r1), flat=flat_); d = melt(d, limb(M, [joint, joint * 0.55 + low * 0.45 + (0.3, 0.18 * y, 0), low, foot + (0, 1.0, 5)], (r1 * 0.96, (r1 + r2) / 2, r2, r3)), 3.0); d = melt(d, egg(M, joint + (0.6, -0.22 * r1 if end == "hind" else 0.35 * r1, 0), (r1 * 0.80, r1 * 0.84, r1 * 1.05)), 2.4)
    pad = [egg(M, foot + (0, 0.5, 3.2), (r3 * 1.16 * f, r3 * 1.24 * f, 5.0))] + [egg(M, foot + (r3 * 1.02 * f * math.sin(q), -r3 * 1.12 * f * math.cos(q), 2.5), (r3 * 0.42 * f, r3 * 0.46 * f, 3.1)) for q in g["toes"]]; return melt(d, np.maximum(pool(*pad, k=1.0), 0.25 - M[:, 2]), 3.0)


def leg_paw(M, A):
    """A foreleg that walks on a clawed paw: shoulder blade, upper arm back to the elbow, forearm, wrist, spread toes."""
    g = A["paw"]; s, e, w, b = (at_(*p) for p in g["line"]); m = g.get("thick", 1.0); T = limb
    d = pool(T(M, [s + (-3, -2, 14), s + (-1, 0, 4), (s + e) / 2 + (1.0, 0, 0), e], (8.0 * m, 10.0 * m, 8.0 * m, 5.6 * m), flat=((1, 0, 0), 0.80)), T(M, [s + (0, 8 * m, 2), (s + e) / 2 + (0.6, 6 * m, 0), e + (0, 2, 1)], (7.0 * m, 6.4 * m, 4.4 * m)), k=3.0); d = melt(d, pool(T(M, [e, e * 0.6 + w * 0.4 + (0.6, -1.2, 0), w], (5.6 * m, 5.8 * m, 3.6 * m)), T(M, [e + (0, 2.4 * m, 1), e * 0.5 + w * 0.5 + (0, 2.2 * m, 0), w + (0, 1.2, 0)], (4.4 * m, 4.0 * m, 2.6 * m)), k=1.6), 2.6)
    f = g.get("foot", 1.0); d = melt(d, T(M, [w, b], (3.7 * m, 4.2 * f)), 1.8); toes = [egg(M, b + (0, 0.5 * f, 3.0 * f - b[2]), (4.8 * f, 5.0 * f, 3.4 * f))]
    for x, y in g["toes"]: t = at_(b[0] + x, b[1] + y, 2.3 * f); r0 = at_(b[0] + x * 0.25, b[1] - 1, b[2] * 0.7); toes += [T(M, [r0, r0 * 0.45 + t * 0.55 + (0, 0, 1.0 * f), t], (3.0 * f, 2.7 * f, 2.0 * f)), egg(M, t * (1, 1, 0) + (0, 0, 1.9 * f), (2.5 * f, 2.8 * f, 2.0 * f))]
    return melt(d, np.maximum(pool(*toes, k=0.9), 0.25 - M[:, 2]), 1.6)


def frill(M, F):
    """A shield of bone that grows from the back of the skull, thick at its root and at its scalloped rim. `at`: its middle, `lean`: degrees back from upright, `r`: half width, half height; `bowl`: how far its sides come forward."""
    e = math.radians(F["lean"]); up, out = np.array((0, math.sin(e), math.cos(e)), np.float32), np.array((0, -math.cos(e), math.sin(e)), np.float32); q = M - np.array(F["at"], np.float32); x, s, t = q[:, 0], q @ up, q @ out; rx, rs = F["r"]; a = np.arctan2(x, s); r = np.sqrt((x / rx) ** 2 + (s / rs) ** 2); edge = 1 + 0.045 * np.abs(np.cos(a * F.get("lobes", 6))) ** 0.7
    mid = F["bowl"] * (x / rx) ** 2 - 2.5 * np.clip(s / rs, 0, 2) ** 2 + 1.0 * np.exp(-(x / 3.5) ** 2); half = 2.6 + 1.5 * np.exp(-((r / edge - 0.95) / 0.10) ** 2) + 5.0 * np.clip(0.55 - r, 0, 1); d = np.abs(t - mid) - half; o = (r / edge - 1) * min(rx, rs); return np.where((d > 0) & (o > 0), np.sqrt(np.maximum(d, 0) ** 2 + np.maximum(o, 0) ** 2), np.maximum(d, o)) - 0.6, r / edge, a


def folds(d, M, way, period, deep, where, seed=0.0):
    """Loose skin in rolls across `way`, strongest where `where` (0 to 1) says."""
    s = (M @ np.asarray(way, np.float32)) * 2 * math.pi / period + 1.1 * np.sin(M[:, 0] * 0.21 + seed) + 0.7 * np.sin(M[:, 2] * 0.17 + M[:, 1] * 0.11 + 2 * seed); return d + deep * where * (0.5 + 0.5 * np.cos(s)) ** 5


# ---------------------------------------------------------------- heads

def in_head(P, H): return ((P - np.asarray(H["at"], np.float32)) @ clay.turned((H.get("pitch", 0), 0, 0)).astype(np.float32)) / np.float32(H.get("size", 1.0))
def out_of_head(Q, H): return clay.turned((H.get("pitch", 0), 0, 0)) @ (np.asarray(Q, float) * H.get("size", 1.0)) + np.asarray(H["at"], float)


def lip(y, H, low=False): L = H["low_lip" if low else "lip"]; return np.interp(-y, [-p[0] for p in L], [p[1] for p in L])


def skull(M, H):
    """The skull from its joint with the neck (0) to the nose (-Y), in its own centimetres. `top`: rows as in a body. `lip`: the edge of the upper mouth (y, z). `corner`: where the mouth ends. `eye`: x, y, z, radius. `brow`, `cheek`: limbs and eggs that make the face."""
    d = torso(M, H["top"], H.get("square", 2.5))
    for c, r in H["cheek"]: d = melt(d, egg(M, c, r), 2.4)
    for pts, r in H["brow"]: d = melt(d, limb(M, pts, r), 1.3)
    for c, r in H["hollow"]: d = carve(d, egg(M, c, r), 2.4)
    if "frill" in H: d = melt(d, frill(M, H["frill"])[0], 5.0)
    x, y, z = M.T; ex, ey, ez, er = H["eye"]; E = np.array((ex, ey, ez), np.float32); q = np.linalg.norm(M - E, axis=1); u = np.array(H.get("gaze", (0.90, -0.42, 0.10)), np.float32); u /= np.linalg.norm(u); w = (M - E) @ u
    d = carve(d, egg(M, (ex + er * 0.9, ey, ez), (er * 1.0, er * 2.1, er * 1.5)), er * 0.8); d = melt(d, q - er * 1.24, er * 0.6)  # lids like a ball in a hollow under the brow
    slit = np.maximum(np.maximum(np.maximum(q - er * 1.8, er * 0.30 - w), (z - ez) - er * (0.62 - 0.16 * (y - ey) / er)), -(z - ez) - er * 0.66); d = np.maximum(d, -slit); d = np.maximum(d, er * 1.01 - q)
    for i in (1, 2): d = crease(d, q - er * (1.24 + 0.40 * i), er * 0.13, er * 0.12)
    nx, ny, nz, nr = H["nostril"]; d = melt(d, egg(M, (nx * 0.9, ny + nr * 0.4, nz), (nr * 1.5, nr * 2.0, nr * 1.5)), nr * 0.9); d = carve(d, egg(M, (nx + nr * 0.9, ny - nr * 0.1, nz), (nr * 0.95, nr * 1.15, nr * 0.6), (24, 0, 0)), nr * 0.4)
    n = H.get("rough", 0.0); line = np.exp(-(x / (0.32 * H["top"][-2][2] + 0.6)) ** 2) * smooth(z, 0, 3) * smooth(-y, 6, 12); d = d - n * line * np.abs(np.sin(y * 1.05 + 0.6 * np.sin(y * 0.37))) ** 1.5  # the row of knobs on the bridge of the nose
    under = np.maximum(z - lip(y, H), y - H["corner"][0]); d = carve(d, under, 0.35)
    row = H["top"]; w_ = np.interp(-y, [-r[0] for r in row], [r[2] for r in row]); return carve(d, np.maximum(np.maximum(z - lip(y, H) - 1.3, x - w_ * 0.66), y - H["corner"][0]), 0.6)  # the roof of the mouth is hollow


def lower_jaw(M, H):
    x, y, z = M.T; row = H["jaw"]; d = torso(M, row, H.get("square", 2.5)); w = np.interp(-y, [-r[0] for r in row], [r[2] for r in row])
    edge = lip(y, H, True); d = carve(d, np.maximum(edge - z, y - H["corner"][0] - 1.0), 0.35); return carve(d, np.maximum(np.maximum(edge - 1.8 - z, x - w * 0.62), y - H["corner"][0]), 0.6)


def bristling(P, *rest):
    """Teeth: (root, way, back, length, radius) in one mesh of cones that bend back."""
    V_, F_ = [], []; n = 8
    for p, d, b, l, r in rest:
        p, d, b = (np.asarray(v, float) for v in (p, d, b)); s = np.cross(d, b); s /= np.linalg.norm(s); c = np.cross(s, d); base = len(V_)
        for t in (-0.25, 0.0, 0.3, 0.6, 0.85, 1.0):
            m = p + d * l * t + b * l * 0.20 * max(t, 0) ** 2; w = r * (1 - max(t, 0) ** 1.7) + 0.02; V_ += [m + (s * 0.72 * math.cos(q) + c * math.sin(q)) * w for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        F_ += [(base + i * n + j, base + i * n + (j + 1) % n, base + (i + 1) * n + (j + 1) % n, base + (i + 1) * n + j) for i in range(5) for j in range(n)]
    return np.array(V_), F_


# ---------------------------------------------------------------- skin

def hide(size=0.03, wet=0.86, mark=True):
    """Dry skin: scales of two sizes, a knob here and there, wrinkles, dust in the grooves. The mesh says the colour ("tint"), the share of big scales and how moist it is ("grain": x, y), and what is painted in the side's colour ("mark")."""
    key = ("hide", size, wet, mark)
    if key in kit._paints: return kit._paints[key]
    t = kit.Nodes("hide"); node, math_, mix, link, out = t.node, t.math, t.mix, t.link, t.out; kit._paints[key] = t.m; coord = t.stored("rest")[1]; first = t.stored("tint")[0]; own = node("ShaderNodeSeparateXYZ"); link(t.stored("grain")[1], own.inputs[0]); big, moist = own.outputs[0], own.outputs[1]
    def noise(scale, detail=4, stretch=None):
        n = node("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; m = coord
        if stretch: m_ = node("ShaderNodeMapping"); m_.inputs["Scale"].default_value = stretch; link(coord, m_.inputs[0]); m = m_.outputs[0]
        link(m, n.inputs["Vector"]); return n.outputs[0]
    bent = node("ShaderNodeVectorMath", operation="ADD"); wob = node("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 0.35 / size; link(coord, wob.inputs["Vector"]); far = node("ShaderNodeVectorMath", operation="SCALE"); link(wob.outputs[1], far.inputs[0]); far.inputs["Scale"].default_value = size * 1.1; link(coord, bent.inputs[0]); link(far.outputs[0], bent.inputs[1])
    def cells(s, feature, k=0): n = node("ShaderNodeTexVoronoi", feature=feature); n.inputs["Scale"].default_value = 1 / s; n.inputs["Randomness"].default_value = 0.85; link(bent.outputs[0], n.inputs["Vector"]); return n.outputs[k]
    plate_ = math_("POWER", math_("MULTIPLY", cells(size, "DISTANCE_TO_EDGE"), 3.4, clamp=True), 0.55); fine_ = math_("POWER", math_("MULTIPLY", cells(size * 0.36, "DISTANCE_TO_EDGE"), 3.4, clamp=True), 0.55); shade = node("ShaderNodeSeparateColor"); link(cells(size, "F1", 1), shade.inputs[0]); knob = math_("MULTIPLY", math_("GREATER_THAN", shade.outputs[1], 0.86), plate_)
    keep_ = math_("SUBTRACT", 1.0, big, clamp=True); relief = math_("ADD", math_("MULTIPLY", math_("ADD", plate_, math_("MULTIPLY", knob, 0.8)), big), math_("MULTIPLY", math_("ADD", math_("MULTIPLY", fine_, 0.42), math_("MULTIPLY", math_("ABSOLUTE", math_("SUBTRACT", noise(0.55 / size, 5), 0.5)), 3.0)), keep_))
    c = first
    if mark: k = math_("MULTIPLY", t.stored("mark")[2], math_("MULTIPLY", math_("SUBTRACT", noise(0.30 / size, 7), 0.30, clamp=True), 5.0, clamp=True), clamp=True); c = mix(math_("MULTIPLY", k, 0.90), first, [x * 0.82 for x in kit.rgb(TEAM)[:3]] + [1]); t.mark_team(k)  # chalk and dye, rubbed off on the high places
    c = mix(math_("MULTIPLY", shade.outputs[0], math_("MULTIPLY", big, 0.34)), c, mix(1.0, c, [1.45, 1.38, 1.28, 1], "MULTIPLY")); c = mix(math_("MULTIPLY", math_("SUBTRACT", noise(0.12 / size, 6), 0.45, clamp=True), 1.5, clamp=True), c, mix(1.0, c, [0.64, 0.64, 0.66, 1], "MULTIPLY"))
    seam = math_("MULTIPLY", math_("SUBTRACT", 1.0, plate_), big); seam = math_("ADD", seam, math_("MULTIPLY", math_("SUBTRACT", 1.0, fine_), math_("MULTIPLY", keep_, 0.45)), clamp=True); c = mix(math_("MULTIPLY", seam, 0.50), c, mix(1.0, c, [0.42, 0.38, 0.34, 1], "MULTIPLY"))
    ao = node("ShaderNodeAmbientOcclusion", samples=4 if kit.fine else 1); ao.inputs["Distance"].default_value = 0.20; c = mix(math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("POWER", ao.outputs["AO"], 1.5)), 0.60), c, mix(1.0, c, [0.30, 0.24, 0.20, 1], "MULTIPLY")); link(c, out.inputs["Base Color"])
    link(math_("SUBTRACT", math_("ADD", wet - 0.05, math_("MULTIPLY", noise(0.4 / size), 0.14)), math_("MULTIPLY", moist, 0.55), clamp=True), out.inputs["Roughness"]); out.inputs["Specular IOR Level"].default_value = 0.22
    bump = node("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.80 if kit.fine else 0.55; bump.inputs["Distance"].default_value = size * 0.24; link(relief, bump.inputs["Height"]); link(bump.outputs[0], out.inputs["Normal"]); return t.m


def coloured(P, A, hues, seed=0):
    """Colours of a real animal: dark above and paler below without an edge, bars and blotches that break up and fade, dust on the back, mud up the legs. `hues`: back, flank, below, bars. Gives colour and grain."""
    back, flank, below, bar = (linear(h) for h in hues); M, v, _, _ = along(P.astype(np.float32), A["body"], 3); high = v / np.where(v > 0, M[:, 3], M[:, 4]); x, y, z = P.T; a, b, c = mottle(P, 26, seed + 1), mottle(P, 9, seed + 2), mottle(P, 3.2, seed + 3); to = lambda C, h, k: C + (h - C) * np.clip(k, 0, 1)[:, None]
    H = A["head"]; q = in_head(P, H); inside = smooth(-q[:, 1], -4, 6) * smooth(q[:, 2], -26, -18); high = high * (1 - inside) + np.clip((q[:, 2] + 2) / 9, -1.2, 1.2) * inside; legs = smooth(np.abs(x), 6, 10) * smooth(A["knee"][2] + 12 - z, 0, 14) if "knee" in A else 0 * x
    h = high + 0.22 * a + 0.12 * b; C = np.tile(flank, (len(P), 1)); C = to(C, back, smooth(h, -0.05, 0.85)); C = to(C, below, smooth(-h, 0.30, 1.05) * (1 - 0.75 * legs)); C = to(C, back * 0.8 + flank * 0.1, legs * smooth(A["hock"][2] + 14 - z, 0, 26) * 0.85 if "hock" in A else 0 * x)
    f = A.get("bars", 0.30); s = np.sin(y * f + 0.9 * a + 0.55 * b + 0.020 * z * np.sign(y) + seed); bold = A.get("bold", 0.0); k = smooth(s + 0.25 * b, 0.20 - 0.4 * bold, 0.75 - 0.5 * bold) * smooth(h, -0.75, 0.10) * smooth(0.75 + bold + 0.6 * mottle(P, 15, seed + 5), 0.0, 0.6) * (1 - 0.7 * inside); C = to(C, bar, 0.92 * k); C = to(C, bar, 0.42 * smooth(c + 0.4 * b, 0.55, 1.0) * smooth(h, -0.7, 0.1) * (1 - k)); C = to(C, below * 1.05, 0.30 * smooth(-c + 0.3 * a, 0.6, 1.1) * smooth(np.abs(h), 0.9, 0.2))
    if "blush" in A: hot, y0, y1 = A["blush"]; k = smooth(y1 - y, 0, 14) * smooth(y - y0, 0, 8) * (smooth(h, 0.62, 0.95) + 0.8 * smooth(-h, 0.40, 0.85)); C = to(C, linear(hot), 0.85 * k * smooth(0.8 + b, 0.2, 0.8))  # colour along the nape and the throat
    for y0, z0, y1, z1, wide, side in A.get("scars", ()): t = np.clip(((y - y0) * (y1 - y0) + (z - z0) * (z1 - z0)) / ((y1 - y0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.hypot(y - y0 - t * (y1 - y0) - 0.8 * b, z - z0 - t * (z1 - z0) - 0.5 * c); C = to(C, linear(0xb87a66), 0.75 * smooth(-far, -wide, -0.3 * wide) * np.sin(math.pi * np.clip(t, 0.06, 0.94)) ** 0.5 * (x * side > 4))
    C = C * (1 + 0.10 * c + 0.07 * mottle(P, 1.4, seed + 6))[:, None]; dust, mud = linear(0xa58c66), linear(0x4f3f2b); C = C if A.get("clean") else to(C, dust, 0.30 * smooth(h + 0.35 * b, 0.6, 1.3) + 0.25 * legs * smooth(b, -0.2, 0.8)); C = C if A.get("clean") else to(C, mud, 0.88 * smooth(12 + 9 * b + 5 * c - z, 0, 9)); C = C if A.get("clean") else to(C, dust, 0.55 * smooth(24 + 12 * a + 6 * c - z, 0, 16) * smooth(z, 4, 13))
    big = np.clip(0.25 + 0.75 * smooth(h, -0.35, 0.55), 0, 1) * (1 - 0.55 * legs); return np.clip(C, 0, 1), np.stack([big, 0 * x, 0 * x], 1)


def face(P, A, hues, C, G):
    """What only the head has: a dark mask round the eye, a flush of colour on the brow, moist flesh inside the mouth."""
    H = A["head"]; Q = in_head(P, H); M = mirror(Q); x, y, z = M.T; to = lambda C, h, k: C + (h - C) * np.clip(k, 0, 1)[:, None]; on = smooth(-y, -2, 3) * smooth(z, H["jaw"][0][1] - 12, H["jaw"][0][1] - 7); C = C * (1 + (H.get("pale", 1.0) - 1) * on)[:, None]; ex, ey, ez, er = H["eye"]; q = np.linalg.norm(M - np.array((ex, ey, ez)), axis=1); m = mottle(Q, 4, 3)
    C = to(C, linear(hues[3]), 0.75 * np.exp(-np.maximum(q - er * 1.3, 0) / (er * 1.2)) * on); C = to(C, linear(H.get("flush", hues[0])), 0.75 * on * smooth(z + 1.2 * m, H["top"][1][1] + H["top"][1][3] * 0.70, H["top"][1][1] + H["top"][1][3] * 1.15) * smooth(-y, 5, 9))
    if "frill" in H:  # two great eyes of colour and a dark rim: what it shows to a rival
        _, r, a = frill(M, H["frill"]); k = smooth(z, 4, 10) * smooth(r, 0.30, 0.45); C = to(C, linear(hues[2]) * 1.15, 0.7 * k * (M[:, 1] < 12 + 0.8 * z)); spot = np.sqrt(((r - 0.60) / 0.33) ** 2 + ((np.abs(a) - 0.88) / 0.62) ** 2) + 0.12 * m; C = to(C, linear(hues[3]), 0.85 * k * smooth(-np.abs(spot - 1.05), -0.42, -0.12)); C = to(C, linear(H["show"]), 0.92 * k * smooth(-spot, -0.98, -0.72)); C = to(C, linear(hues[2]), 0.6 * k * smooth(-spot, -0.30, -0.15))
    C = to(C, C * 0.45, on * smooth(-np.abs(z - lip(y, H)), -0.8, -0.1) * (y < H["corner"][0] + 1)); G = G.copy(); G[:, 0] = np.where(on > 0.5, 0.55 * G[:, 0], G[:, 0]); G[:, 1] = np.maximum(G[:, 1], on * np.exp(-np.maximum(q - er * 1.12, 0) * 3)); return C, G


# ---------------------------------------------------------------- the animal on its bones

class Animal:
    """Builds the skin, head, jaw and claws of `A` on the beast of `f` and ties them. `shape(M)` gives its body in centimetres; straps press into it if they are named in `A["straps"]`: (y, z of a point, lean in degrees, half width). `A["end"]`: how far back the skin reaches if `shape` adds something behind the last row of the body."""
    def __init__(self, f, A, shape, hues, paint_=None, seed=0, k=1.0, key="", scales=0.030, rough=0.86):
        self.f, self.A, self.k, self.hues = f, A, k, hues; H = A["head"]; s = self.s = f.rig.steed if hasattr(f.rig, "steed") else f.rig; fine = kit.fine; self.seed = seed; self.paint_ = paint_
        def whole(P):
            M = mirror(P); d = shape(M)
            for y, z, lean, wide in A.get("straps", ()): e = np.radians(lean); g = np.abs((P[:, 1] - y) * math.cos(e) + (P[:, 2] - z) * math.sin(e)); d = d + 0.9 * smooth(-g, -wide * 1.7, -wide) * (torso(P, A["body"], 2.3) < 3)  # round the body, not across the legs
            Q = in_head(M, H); near_ = Q[:, 1] < H.get("reach", 30) / H.get("size", 1.0); out = d.copy()
            if near_.any(): S = H.get("size", 1.0); q = Q[near_]; h = np.maximum(-np.maximum(q[:, 2] - lip(q[:, 1], H), q[:, 1] - H["corner"][0]), d[near_] / S); out[near_] = melt(h * S, skull(q, H) * S, 2.2)
            return out
        self.whole = whole; s.body = lambda P: whole(np.asarray(P, np.float32) / k) * k; at = np.array(H["at"], float); R_ = A["body"]; wide = max(r[2] for r in R_) + 14; y0, y1 = A.get("end", R_[0][0] + 6), at[1] + 2; top = max(max(r[1] + r[3] for r in R_), at[2] + 14) + 6
        nose = min(r[0] for r in H["top"]) * H.get("size", 1.0); tall = max(r[1] + r[3] for r in H["top"]) * H.get("size", 1.0); cache = ("sinew", CUT, key, repr({n: v for n, v in A.items() if n not in ("bars",)}))
        self.skin = [self.part(whole, (-wide, H.get("from", y1 - 6), 0.2), (wide, y0, top), 1.1 if fine else 1.9, (*cache, "body"), scales, rough), self.part(whole, *(H["box"] if "box" in H else ((-20 * H.get("size", 1), at[1] + nose * 1.12 - 5, at[2] - 24 * H.get("size", 1)), (20 * H.get("size", 1), y1 + 3, at[2] + tall + 8))), H.get("grid", 0.36) if fine else 0.8, (*cache, "head"), scales * 0.55, rough, True)]
        if "box" in H: self.part_ways()
        self.segs = self.bones(); [f.by(self.tie, o) for o in self.skin]; self.mouth(cache, scales, rough); self.eyes()

    def part(self, shape, lo, hi, h, key, scales, rough, head=False):
        P, F, _ = sculpt(shape, lo, hi, h, key); C, G = coloured(P, self.A, self.hues, self.seed)
        if head: C, G = face(P, self.A, self.hues, C, G); C, G = self.flesh(P, C, G)
        m = np.clip(self.paint_(P), 0, 1) if self.paint_ else np.zeros(len(P)); return solid(P * 0.01 * self.k, F, hide(scales * self.k, rough), tint=C, grain=G, mark=np.repeat(m[:, None], 3, 1))

    def part_ways(self):
        """A large head shares a stretch of skin with the body. Each keeps its own side: two skins in one place shimmer through each other."""
        H = self.A["head"]; lo, hi = H["box"]; F = H.get("frill")
        def ahead(P):  # centimetres in front of the seam: right behind the frill, or where the head's box ends
            if not F: return np.minimum(hi[1] - P[:, 1], P[:, 2] - lo[2]) - 2
            e = math.radians(F["lean"]); return (in_head(P, H) - np.array(F["at"])) @ np.array((0, -math.cos(e), math.sin(e))) + 8
        for o, way in zip(self.skin, (1, -1)):
            m = bmesh.new(); m.from_mesh(o.data); d = way * ahead(np.array([v.co[:] for v in m.verts]) * 100 / self.k); bmesh.ops.delete(m, geom=[v for v, q in zip(m.verts, d) if q > 1.0], context="VERTS"); m.to_mesh(o.data); m.free()

    def flesh(self, P, C, G, low=False):
        H = self.A["head"]; Q = mirror(in_head(P, H)); x, y, z = Q.T; row = H["jaw" if low else "top"]; w = np.interp(-y, [-r[0] for r in row], [r[2] for r in row]); e = lip(y, H, low); k = ((z > e - 0.25) if low else (z < e + 0.18)) & (y < H["corner"][0] + 0.6); k = k * smooth(w * 0.93 - x, 0, 0.6); C = C + (linear(0x8a3f3a) * (0.55 + 0.45 * smooth(-y, 6, 26))[:, None] - C) * k[:, None]; G[:, 1] = np.maximum(G[:, 1], 0.9 * k); G[:, 0] *= 1 - k; return C, G

    def bones(self):
        """Which stretch of the animal follows which bone: (from, to, thickness)."""
        if "segs" in self.A: return {b: [(at_(*p), at_(*q), r) for p, q, r in rows] for b, rows in self.A["segs"].items()}
        A, J = self.A, {n: np.array(v, float) for n, v in self.A["J"].items()}; out = {}; row = [np.array((0, r[0], r[1])) for r in A["body"]]; size = [(r[2] + (r[3] + r[4]) / 2) / 2 for r in A["body"]]; mid = [i for i, r in enumerate(row) if J["neck"][1] - 1 <= r[1] <= J["tail"][1] + 1]
        out["trunk"] = [(row[a], row[a + 1], (size[a] + size[a + 1]) / 2) for a in mid[:-1]]; n = A["body"][-1]; out["crest0"] = [(J["neck"], J["neck2"], 12.5 * A.get("neck", 1))]; out["crest1"] = [(J["neck2"], J["poll"], 11.5 * A.get("neck", 1))]; h = self.A["head"]; out["muzzle"] = [(np.array(h["at"], float), out_of_head((0, h["top"][-1][0], h["top"][-1][1]), h), 10.0 * h.get("size", 1))]
        for i, (a, b) in enumerate(zip(A["docks"], A["docks"][1:])): r = lambda y: float(np.interp(-y, [-q[0] for q in A["body"]], size)); out[f"dock{i}"] = [(np.array(a, float), np.array(b, float), (r(a[1]) + r(b[1])) / 2)]
        for s, x in (("L", 1), ("R", -1)):
            q = lambda n: J[n] * (x, 1, 1)
            for b, a, c, r in A["limbs"]: out[b + s] = [(q(a), q(c), r)]
        return out

    def tie(self, P, only=None, sharp=6):
        P = np.asarray(P, float) * 100 / self.k; W = {}
        for b, segs in self.segs.items():
            if only and b not in only: continue
            for a, c, r in segs: d = c - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); w = (r / (np.linalg.norm(P - a - t[:, None] * d, axis=1) + 1.0)) ** sharp; W[b] = np.maximum(W[b], w) if b in W else w
        s = sum(W.values()); return {b: w / s for b, w in W.items()}

    def at(self, x, y, z): return V(at_(x, y, z) * 0.01 * self.k)
    def head(self, x, y, z): return V(out_of_head((x, y, z), self.A["head"]) * 0.01 * self.k)

    def mouth(self, cache, scales, rough):
        """The lower jaw on its own bone, teeth, tongue, and the skin that stretches at the corner."""
        A, f, H, k = self.A, self.f, self.A["head"], self.k; S = H.get("size", 1.0); fine = kit.fine; row = H["jaw"]; nose = min(r[0] for r in row); wide = max(r[2] for r in row) + 3; low = min(r[1] - r[4] for r in row) - 3; high = max(r[1] + r[3] for r in row) + 3
        P, F, _ = sculpt(lambda P: lower_jaw(mirror(P), H), (-wide, nose - 6, low), (wide, row[0][0] + 8, high), 0.36 if fine else 0.8, (*cache, "jaw")); T = clay.turned((H.get("pitch", 0), 0, 0)); own = lambda Q: Q @ T.T * S + np.array(H["at"], float); W = own(P); C, G = coloured(W, A, self.hues, self.seed); C, G = face(W, A, self.hues, C, G); C, G = self.flesh(W, C, G, True); m = np.clip(self.paint_(W), 0, 1) if self.paint_ else np.zeros(len(P))
        jaw = solid(W * 0.01 * k, F, hide(scales * 0.55 * k, rough), tint=C, grain=G, mark=np.repeat(m[:, None], 3, 1)); c = H["corner"][0]; f.by(lambda X: (lambda j: {"mouth": j, "muzzle": 1 - j})(smooth(-in_head(X * 100 / k, H)[:, 1], -c - 5, -c + 3)), jaw)
        tongue = tube([self.head(0, c - 1, lip(c, H, True) - 1.2), self.head(0, (c + nose) / 2, lip((c + nose) / 2, H, True) - 0.7), self.head(0, nose * 0.80, lip(nose * 0.80, H, True) - 0.5)], [(w * 0.01 * k * S, 0.010 * k * S) for w in (row[1][2] * 0.55, row[-2][2] * 0.55, row[-1][2] * 0.35)], paint(0x9a4c48, kind="skin", rough=0.38), seg=14, side=(1, 0, 0)); f.on("mouth", tongue)
        rnd = random.Random(self.seed + 4); ivory = paint(0xd9c9a2, kind="bone", rough=0.42)
        for up, bone in ((True, "muzzle"), (False, "mouth")):
            rows, top = [], H["top" if up else "jaw"]; size = H["teeth"]
            if not size: continue
            side = lambda y: np.interp(-y, [-r[0] for r in top], [r[2] for r in top]) * (0.86 if up else 0.80); ys = np.arange(c - 3.0, min(r[0] for r in top) + 1.2, -size[1])
            for x in (-1, 1):
                for y in ys + np.array([rnd.uniform(-0.28, 0.28) for _ in ys]) * size[1]:
                    if rnd.random() < 0.10: continue  # lost in somebody
                    s = (c - y) / (c - nose); l = size[0] * (0.45 + 0.75 * math.sin(math.pi * min(1, 0.12 + 0.95 * s)) ** 0.8) * rnd.choice((0.50, 0.80, 1.0, 1.0, 1.25)) * rnd.uniform(0.88, 1.12) * (1 if up else 0.72)
                    rows.append(((x * side(y), y, float(lip(y, H, not up)) + (0.15 if up else -0.15)), (x * 0.10, -0.06, -1 if up else 1), (0, 1, 0), l, 0.19 * l + 0.10 * size[0]))
                f.on(bone, tube([self.head(x * side(y), y, float(lip(y, H, not up)) + (0.10 if up else -0.10) * size[0]) for y in ys], [0.0016 * k * S * size[0]] * len(ys), paint(0x9a4a44, kind="skin", rough=0.45), seg=8, n=2))  # gums
            P_, F_ = bristling(None, *rows); f.on(bone, solid(own(P_) * 0.01 * k, F_, ivory))

    def eyes(self):
        H = self.A["head"]; ex, ey, ez, er = H["eye"]; u = H.get("gaze", (0.90, -0.42, 0.10)); T = clay.turned((H.get("pitch", 0), 0, 0)); g = lambda x: tuple(T @ np.array((u[0] * x, u[1], u[2]))); self.f.on("muzzle", [eye_ball(tuple(self.head(x * ex, ey, ez)), er * 0.01 * self.k * H.get("size", 1), g(x), H.get("iris", 0xe0921c), pupil=0.46) for x in (-1, 1)])

    # -------------------------------------------------- what people hang on it

    def ring(self, y, z, lean=0.0, n=72, span=(0.0, 2 * math.pi), lift=0.6, girth=False):
        """`girth`: it goes round the belly and not round the legs. Points on the skin round the body in a plane through (y, z), leaning forward at the top by `lean` degrees. Angle 0 is up."""
        e = math.radians(lean); up = np.array((0, -math.sin(e), math.cos(e))); q = np.linspace(*span, n); D = np.outer(np.sin(q), (1, 0, 0)) + np.outer(np.cos(q), up); r = np.linspace(1, 48, 190); X = (np.array((0, y, z)) + D[:, None] * r[None, :, None]).reshape(-1, 3).astype(np.float32); d = self.whole(X).reshape(n, -1)
        if girth: d = np.maximum(d, torso(mirror(X), self.A["body"], 2.3).reshape(n, -1) - np.interp(np.cos(q), (-0.2, 0.35), (1.5, 20))[:, None] + lift)
        return np.array((0, y, z)) + D * r[np.argmax(d > lift, 1)][:, None]

    def strap(self, y, z, lean, wide, mat, bones=None, span=(0.0, 2 * math.pi), lift=0.5, thick=0.7):
        """A strap round the body, as wide as twice `wide`."""
        e = math.radians(lean); step = np.linspace(-1, 1, 5); G = np.array([self.ring(y + s * wide * math.cos(e), z + s * wide * math.sin(e), lean, 90, span, lift, True) for s in step])
        if getattr(self, "rugs", ()): low = np.array([self.ring(y + s * wide * math.cos(e), z + s * wide * math.sin(e), lean, 90, span, 0.6 if any(abs(q[0] - y) < 5 for q in self.A.get("straps", ())) else 1.5, True) for s in step]); G = np.where(self.over_rug(G)[..., None], G, low)  # below the hem it lies on the skin
        closed = span[1] - span[0] > 6; o = woven(G * 0.01 * self.k, mat, False, 0, thick * 0.01 * self.k); self.f.by(lambda P: self.tie(P, bones), o); return o

    def over_rug(self, G, lift=0.7):
        """Moves points of a strap that would run behind a hanging cloth out in front of it, down to the hem; returns which ones lie on a cloth."""
        on = np.zeros(G.shape[:2], bool)
        for y0, y1, half in getattr(self, "rugs", ()):
            for at in np.ndindex(on.shape):
                p = G[at]
                if y0 <= p[1] <= y1:
                    L = half[:, round((p[1] - y0) / (y1 - y0) * (half.shape[1] - 1))]
                    if p[2] > L[-1, 2]: p[0] = math.copysign(max(abs(p[0]), np.interp(-p[2], -L[:, 2], L[:, 0]) + lift), p[0]); on[at] = True
        return on

    def head_ring(self, y, z, wide, mat, lean=0.0, thick=0.35):
        """A strap round the snout, over the closed mouth: `y`, `z` in the head's own centimetres."""
        H = self.A["head"]; e = math.radians(lean); up = np.array((0, -math.sin(e), math.cos(e))); q = np.linspace(-2.1, 2.1, 60); r = np.linspace(1, 20, 160); D = np.outer(np.sin(q), (1, 0, 0)) + np.outer(np.cos(q), up); rows = []
        for s in np.linspace(-1, 1, 4): c = np.array((0, y + s * wide, 0)); X = (c + D[:, None] * r[None, :, None]).reshape(-1, 3).astype(np.float32); d = skull(mirror(X), H).reshape(60, -1); X = c + D * (len(r) and r[np.maximum(np.argmax(d > 0.25, 1), 1)])[:, None]; rows.append([out_of_head(p, H) for p in X])
        return woven(np.array(rows) * 0.01 * self.k, mat, False, 0, thick * 0.01 * self.k)

    def rug(self, y0, y1, drop, mat, z=None, n=30, lift=1.0, wave=0.6, seed=0):
        """Cloth over the back from `y0` to `y1`, hanging `drop` below the ridge. Returns its two lower edges, front to back."""
        rows = []; ys = np.linspace(y0, y1, n); m = 30
        for i, y in enumerate(ys):
            zc = z if z is not None else float(np.interp(-y, [-r[0] for r in self.A["body"]], [r[1] for r in self.A["body"]])); X = self.ring(y, zc, 0, 60, (0, 2.2), lift); j = int(np.argmax(X[:, 0])); top = X[0, 2]; low = top - drop * (1 - 0.06 * math.sin(3 * i / n + seed)); j = max(3, min(j, int(np.argmax(X[:, 2] < low + 1.5)) or j)); L = np.vstack([X[:j + 1, [0, 2]], np.stack([np.full(14, X[j, 0]), np.linspace(X[j, 2], min(low, X[j, 2] - 1), 15)[1:]], 1)]); s = np.append(0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))); full = np.interp(0, [0], [s[-1]]); q = np.linspace(0, full, m); a, b = np.interp(q, s, L[:, 0]), np.interp(q, s, L[:, 1]); h = np.clip((X[0, 2] - 6 - b) / max(drop, 1), 0, 1); a = a + wave * h * (1 + math.sin(2.6 * math.pi * 2 * i / n + seed + 0.8 * math.sin(5 * i / n))); rows.append(np.stack([a, np.full(m, y), b], 1))
        S = np.array(rows).transpose(1, 0, 2); G = np.concatenate([(S * (-1, 1, 1))[:0:-1], S]); k = np.ones(3) / 3; G[:, 1:-1, 0] = (G[:, :-2, 0] + G[:, 1:-1, 0] + G[:, 2:, 0]) / 3; self.rugs = [*getattr(self, "rugs", ()), (y0, y1, G[m - 1:])]; o = woven(G * 0.01 * self.k, mat, False, 0, 0.012); self.f.by(lambda P: self.tie(P, [b for b in self.segs if b == "trunk" or b == "crest0"]), o); return G[0] * 0.01 * self.k, G[-1] * 0.01 * self.k


def sleeve(a, path, radii, hue, mat, seg=20, n=5, big=0.7):
    """A tube of skin for an arm or a finger, spotted like the rest: points and radii in the animal's centimetres."""
    k = a.k; o = tube([V(p * 0.01 * k) for p in path], [r * 0.01 * k for r in radii], mat, seg=seg, n=n); Q = np.array([v.co[:] for v in o.data.vertices]) * 100 / k; q = len(Q); C = linear(hue) * (1 + 0.16 * mottle(Q, 5, 3))[:, None]
    for name, val in (("tint", np.column_stack([C, np.ones(q)])), ("grain", np.tile((big, 0, 0, 1), (q, 1)))):
        if name in o.data.attributes: o.data.attributes.remove(o.data.attributes[name])
        o.data.attributes.new(name, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.asarray(val, np.float32).ravel())
    return o


def tail_bones(f, A, k=1.0, stiff=(90, 70, 52, 40)):
    """The tail as a chain that lags behind the hips."""
    f.rig.rest, f.rig.limp, f.rig.ground = 8, 4.0, 0.05 * k  # how much a dead one's tail hangs, and how high the middle of its tip lies then
    for i, (a, b) in enumerate(zip(A["docks"], A["docks"][1:])): f.rig.hang(f"dock{i}", "trunk" if i == 0 else f"dock{i - 1}", tuple(at_(*a) * 0.01 * k), tuple(at_(*b) * 0.01 * k), stiff[min(i, len(stiff) - 1)], 1.5 * stiff[min(i, len(stiff) - 1)] ** 0.5, 0.0, limit=26)  # heavy: it follows, but doesn't whip


def claws(f, a, spots, mat, bones=("qb",)):
    """Blunt, worn claws on the toes: (x, y, length, radius, how far down) in centimetres, for the left foot."""
    for bone in bones:
        for s, x in (("L", 1), ("R", -1)):
            for px, py, pz, l, r, side in spots: f.on(bone + s, tube([a.at(x * px, py + l * 0.35, pz), a.at(x * (px + side * 0.5), py - l * 0.35, pz + 0.35 * r), a.at(x * (px + side), py - l, max(0.4, pz - r * 1.1))], [r * 0.01 * a.k, r * 0.82 * 0.01 * a.k, 0.12 * 0.01 * a.k], mat, seg=12, n=5))


# ---------------------------------------------------------------- how it moves: everything in the animal's own metres

TWO = dict(hoofBL=0.0, hoofFR=0.5)  # when each foot comes down, as a part of the step
FOUR = dict(hoofBL=0.0, hoofFL=0.75, hoofBR=0.5, hoofFR=0.25)
wave = lambda t, at=0.0: math.cos(2 * math.pi * (t - at))


def step(t, stride, lift, stand):
    """One foot: on the ground for the part `stand` of the step, then up and forward."""
    t %= 1.0
    if t < stand: return (0, stride * (2 * t / stand - 1), 0)
    u = (t - stand) / (1 - stand); return (0, stride * math.cos(math.pi * u), lift * math.sin(math.pi * u) ** 0.9)


def tread(g, feet, stride, lift, stand=0.62, sink=0.03, sway=3.0, nod=4.0, lean=0.0, bounce=0.0):
    """Walk (or run, with `stand` below a half and `bounce`): the body sinks on each foot, rolls over it, and head and hips swing against each other. The tail follows by itself."""
    sh = moves.shift; mid = stand / 2
    def move(t):
        c = dict(g); c.update({n: tuple(np.add(step(t + p, stride, lift, stand), (g[n][0], 0, 0))) for n, p in feet.items()}); a, b = wave(t, mid), wave(2 * t, 2 * (mid + (0.25 if bounce else -0.10)))
        c["wag"] = (1.6 * sway, t)
        return sh(c, trunk=(0.35 * sink * a, 0, -sink * (0.5 + 0.5 * b) + bounce * 0.5), tilt=(lean + 0.8 * b, sway * a, 1.3 * sway * wave(t, 0.5)), crane=(-lean * 0.6 - nod * 0.5 * b, 0, -1.7 * sway * wave(t, 0.5)), nod=(nod * 0.5 * wave(2 * t, 2 * mid), 0, 0), spine=(0.8 * lean + 4.5 * b, -1.1 * sway * a, 0), head=(-0.5 * lean - 3.0 * b, 0.5 * sway * a, 0), root=(0, 0, 0.022 * b), handR=(0, 0, 0.030 * b))
    return move


def breathing(g, sway=1.0):
    """Stands: breathes, shifts its weight, looks about."""
    return lambda t: moves.shift(dict(g), trunk=(0.008 * sway * wave(t, 0.2), 0, -0.009 * wave(t)), tilt=(0.5 * wave(t, 0.1), 0.7 * sway * wave(t, 0.2), 0.8 * sway * wave(t, 0.45)), crane=(2.4 * wave(t, 0.15), 0, 4.0 * wave(t, 0.3)), nod=(2.0 * wave(t, 0.3), 0, 2.0 * wave(t, 0.35)), bite=(1.5 + 1.5 * wave(t, 0.5), 0, 0), spine=(1.6 * wave(t, 0.1), 0, 2 * wave(t, 0.4)), head=(-1.0 * wave(t), 0, 3 * wave(t, 0.4)), handR=(0, 0, 0.012 * wave(t, 0.2)), handL=(0, 0, 0.008 * wave(t, 0.3)))


def struck(g):
    """A blow lands: the head flies up and aside, the body gives way over the hind foot and comes back."""
    return moves.keys(g, (0, dict(trunk=("+", 0.03, 0.05, -0.02), tilt=("+", -6, 6, 5), crane=("+", -16, 0, 16), nod=("+", -8, 10, 0), bite=(22, 0, 0), spine=("+", -12, -6, -10), head=("+", -8, 8, 8), handR=("+", -0.05, 0.05, 0.06))), (1 / 3, dict(trunk=("+", 0.02, 0.06, -0.06), tilt=("+", 3, 4, 2), crane=("+", 8, 0, 8), bite=(12, 0, 0), spine=("+", 14, 4, 4), head=("+", 8, 0, 4))), (2 / 3, dict(trunk=("+", 0, 0.02, -0.02), tilt=("+", 1, 1, 0), crane=("+", 3, 0, 2), bite=(3, 0, 0), spine=("+", 5, 0, 2))), (1, {}))


def felled(g, low, off=(1.2, 0.0), knees=0.5, curl=(0.0, 0.0), rest=None):
    """It dies on its feet first: the head goes up, the hind legs give way, so that the tail comes down with them, and all that weight comes down on its left side, shakes once and lies. `low`: how far the trunk is then below its place. The rider is thrown over its back, `off` from his seat. `rest`: other controls when it lies."""
    d = -low; legs = dict(hoofBL=(0, -0.05, 0.05), hoofFR=(0, -0.22, 0.10), hoofFL=(0, 0.05, 0.05), hoofBR=(0, -0.16, 0.10)); man = dict(hips=(-90, 0, 24), spine=(0, 0, 0), head=(-48, 0, 34), handR=(-0.50, 0.04, 1.10), handL=(0.52, 0.04, 1.10), haftR=(-0.30, 0.0, -1), footR=(-0.16, -0.36, 0.0), footL=(0.12, -0.64, 0.0), stepR=(-10, 0, -45), stepL=(-62, 0, 40), kneeR=(-0.4, -1, 0), kneeL=(0.8, -1, 0), seat=(0, 0, 0)); x, y = off; more = rest or {}
    lies = {**legs, **dict(trunk=(0.06, 0.02, d), tilt=(curl[0], 84, 6), crane=(8 + curl[1], 0, 6), nod=(4, 0, 0), bite=(10, 0, 0)), **more}
    return moves.keys(g, (0, dict(trunk=("+", 0, 0.05, 0.01), tilt=("+", -7, -3, 0), crane=("+", -20, 0, 10), nod=("+", -10, 0, 0), bite=(30, 0, 0), spine=(-14, -4, -8), head=(-10, 8, 8))),
        (1 / 6, dict(trunk=(0.0, 0.0, d * 0.36 * knees * 2), tilt=(-6, 10, 2), crane=(-6, 0, 14), nod=(6, 0, 0), bite=(20, 0, 0), hoofBL=(0, 0.06, 0), hoofFR=(0, -0.08, 0), spine=(24, -10, 0), head=(18, 8, 6), handR=(-0.52, -0.24, 1.10), haftR=(-0.75, -0.6, 0.35), handL=(0.36, -0.36, 1.10))),
        (2 / 6, {**lies, "trunk": (0.05, 0.0, d * 0.72), "tilt": (-5, 46, 4), "crane": (4, 0, 16), "bite": (16, 0, 0), "hoofBL": (0, 0.02, 0), "hoofFR": (0, -0.14, 0.04), "spine": (18, 20, 0), "head": (20, 12, 10), "handR": (-0.50, -0.26, 1.04), "haftR": (-0.15, -0.9, -0.45), "handL": (0.52, -0.28, 1.04), "root": (0.50 * x, 0.6 * y, 0.32), "hips": (-34, 34, 10), "seat": (0.35, 0, 0), "footL": (0.20, -0.30, 0.20), "footR": (-0.20, -0.10, 0.30)}),
        (3 / 6, {**lies, "trunk": (0.06, 0.02, d * 1.0), "tilt": (curl[0], 86, 6), **man, "hips": (-74, 14, 20), "head": (-20, 6, 30), "haftR": (-0.40, -0.2, -0.9), "root": (0.94 * x, 0.96 * y, -0.74)}),
        (4 / 6, {**lies, "trunk": (0.06, 0.02, d * 0.955), "tilt": (curl[0], 80, 6), "crane": (2 + curl[1], 0, 8), **man, "root": (x, y, -0.70)}), (5 / 6, {**lies, **man, "root": (x, y, -0.76)}), (1, {**lies, **man, "root": (x, y, -0.76)}))


def level(f, far=0.42):
    """The jaws of one that flies are open when it strikes and shut only then, and its neck goes for the enemy and not for the ground; `far`: how far the body goes with the blow. When it falls, neck and head come down together and the wings crumple."""
    g = f.guard; at = lambda y, z: tuple(np.add(g["trunk"], (0, y, z))); f.moves["attack"] = moves.amend(f.moves["attack"], {3: dict(bite=(30, 0, 0), crane=(-26, 0, 9)), 4: dict(trunk=at(-far, -0.10), tilt=(6, 0, 2), crane=(1, 0, 11), nod=(-21, 0, 5), bite=(48, 0, 0)), 5: dict(trunk=at(-far - 0.04, -0.16), tilt=(10, 4, 0), crane=(9, 0, 2), nod=(-6, 10, 0), bite=(5, 0, 0)), 6: dict(crane=(2, 0, 11), nod=(-2, -8, 4))})
    heap = dict(wing=(-4, -8, 0), wrist=(30, 8, 34)); f.moves["die"] = moves.amend(f.moves["die"], {1: dict(tilt=(4, 14, 8), crane=(-6, 0, 12), nod=(-2, 6, 0), bite=(22, 0, 0)), 2: dict(tilt=(14, 18, 16), crane=(4, 0, 18), nod=(-4, 6, 0), bite=(18, 0, 0)), 3: dict(tilt=(10, 14, 22), crane=(14, 0, 24), nod=(0, 8, 0), bite=(14, 0, 0)), 4: dict(heap, crane=(18, 0, 28), nod=(4, 10, 0), bite=(12, 0, 0)), 5: dict(heap, crane=(20, 0, 30), nod=(6, 10, 0), bite=(12, 0, 0)), 6: dict(heap, crane=(20, 0, 30), nod=(6, 10, 0), bite=(12, 0, 0))}, 6)
    for n, much in (("idle", 4), ("walk", 6)): f.moves[n] = lambda t, m=f.moves[n], much=much: {**m(t), "wag": (much, t)}
    f.moves["hit"] = moves.amend(f.moves["hit"], {1: dict(tilt=(2, -4, 0), crane=(-2, 0, 9), nod=(-6, 0, 3))}, 3); return f


def together(rider, beast):
    """The arms of one move and the legs, neck and jaws of another."""
    own = ("trunk", "tilt", "crane", "nod", "bite", *FOUR); return lambda t: {**rider(t), **{n: v for n, v in beast(t).items() if n in own}}
