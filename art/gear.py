"""Things that soldiers wear and carry, sized to fit any people. Each function returns objects in the neutral pose; units.py ties them to bones."""
from kit import *
import kit, heads, clay
from people import HEAD, normals

HAND = 0.0110  # one centimetre of a real hand
STEEL, IRON, BRASS = 0x92959a, 0x5a5b5e, 0x8f7444
LEATHER, DARK, LINEN = 0x6a4326, 0x2e2622, 0xe8e0cc


def steel(): return paint(STEEL, metal=True)
def iron(): return paint(IRON, metal=True, rough=0.58)
def brass(): return paint(BRASS, metal=True, rough=0.5)
def leather(hex=LEATHER): return paint(hex, kind="leather")
def mail(hex=0x7c8087): return paint(hex, metal=True, mail=True)


def axes(rig, s):
    """Matrix from a hand's own centimetres (see heads.hand_shape) to the neutral pose."""
    thumb, finger = rig.haft[s]; back = np.cross(finger, thumb) * (1 if s == "R" else -1)
    m = Matrix.Identity(4)
    for i, a in enumerate((thumb, back, finger)):
        for j in range(3): m[j][i] = a[j]
    m.translation = V(rig.bones[f"hand{s}"][1]); return m


def hand(rig, s, mat, grip=1.3, curl=None, size=1.0, thick=1.0, spread=0.0, long=1.0, hex=None):
    """A hand closed round a haft, or open with its fingers bent by `curl`. Bare if `hex` gives the skin."""
    f = lambda P: heads.hand_shape(P, grip, curl, thick, spread, long)
    V_, F_, _ = clay.sculpt(f, (-8, -9, -6), (9, 5, 24 if curl else 13), 0.16 if kit.fine else 0.4, ("hand", grip, curl, thick, spread, long))
    more = {}
    if hex is not None:  # redder at the joints and tips
        base = heads.linear(hex); red = np.zeros(len(V_))
        for pts, _ in heads.finger_lines(grip, curl, spread, long):
            for p in pts: red = np.maximum(red, np.exp(-((V_ - np.array(p)) ** 2).sum(1) / 1.4))
        more["tint"] = base + (base * (1.05, 0.62, 0.55) - base) * (0.65 * red)[:, None]; mat = paint(0xffffff, kind="skin", tint=True)
    o = solid(V_, F_, mat, **more)  # both hands: the thumb side is the haft's direction, so a left hand is a mirror image
    if s == "L": o.data.flip_normals()
    m = axes(rig, s) @ Matrix.Scale(HAND * size, 4); o.data.transform(m)
    return o


EDGE = -60  # how far an axe is turned in the right hand: the broad side faces the viewer in the guard, and a blow lands edge down


def held(rig, s, things, grip=1.3, size=1.0, roll=0.0, slide=0.0):
    """Puts something built along +Z with its grip at 0 into a closed hand."""
    m = axes(rig, s) @ Matrix.Scale(HAND * size, 4) @ Matrix.Translation(V(heads.haft_at(grip)))
    at = m.translation; along = V(rig.haft[s][0]); back = m.to_3x3() @ V((0, 0, 1))  # the edge leads the knuckles
    x = back.normalized(); y = along.cross(x); q = Matrix((x, y, along)).transposed().to_4x4()
    m = Matrix.Translation(at + along * slide) @ q @ Matrix.Rotation(math.radians(roll), 4, "Z")
    things = flat(things)
    for o in things:
        if o.type == "CURVES":  # needles, a tuft, a fringe
            P = np.ones((len(o.data.points), 4), np.float32); q = np.empty(len(P) * 3, np.float32); o.data.points.foreach_get("position", q); P[:, :3] = q.reshape(-1, 3); o.data.points.foreach_set("position", (P @ np.array(m, np.float32).T)[:, :3].ravel()); continue
        if not kit.fine: plain(o)
        if "woody" not in o: woody(o)
        o.data.transform(m)
    return things


def woody(o, turn=(0, 0, 0)):
    """Remembers how the wood of a part built along +Z runs, before it is turned into its place: without this the grain of a club held level goes across it, and it looks like gravel. `turn` for a part that lies otherwise."""
    if o.type == "MESH": P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", P); kit.store(o.data, "rest", P.reshape(-1, 3) @ np.array(Euler([math.radians(a) for a in turn]).to_matrix(), np.float32).T); o["woody"] = True
    return o


def plain(o):
    """For the board: a held weapon in brighter metal and paler wood, its shaft a third thicker. A club is thick enough to be seen as it is, and so is what has "as_is" set."""
    if o.get("as_is"): return
    a = b = np.zeros(3)
    if o.type == "MESH" and len(o.data.vertices): P = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); a, b = P.min(0), P.max(0)
    for i, x in enumerate(o.data.materials):
        if min(b[:2] - a[:2]) < 0.10 or x.name in kit._made and kit._made[x.name][1] == "metal": o.data.materials[i] = kit.lifted(x)
    if b[2] - a[2] > 0.7 and max(b[:2] - a[:2]) < 0.055: c = V(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)); o.data.transform(Matrix.Translation(c) @ Matrix.Diagonal((1.35, 1.35, 1, 1)) @ Matrix.Translation(-c))


def blade_line(rig, s, inner, outer, grip=1.3, size=1.0):
    """The part of a held weapon that leaves a streak (see sheet.trail)."""
    p = axes(rig, s) @ Matrix.Scale(HAND * size, 4) @ V(heads.haft_at(grip)); d = V(rig.haft[s][0]); return f"hand{s}", tuple(p + d * inner), tuple(p + d * outer)


def boots(rig, s, mat, size=1.0, tall=17.0, sole=None):
    c = V(rig.bones[f"foot{s}"][1]); k = c.z / 9.3
    V_, F_, _ = clay.sculpt(lambda P: heads.boot_shape(P, tall), (-8, -18, -10), (8, 9, tall + 1), 0.3 if kit.fine else 0.6, ("boot", tall))
    low = (V_[:, 2] < -8.2); b = solid(V_ * (size, size, 1), F_, mat)
    ring = [V((math.copysign(abs(math.cos(q)) ** 0.8, math.cos(q)) * (3.9 if math.sin(q) > 0 else 4.4), -5.0 - 11.8 * -math.sin(q) if math.sin(q) < 0 else -5.0 + 11.0 * math.sin(q), 0)) * size for q in (2 * math.pi * j / 30 for j in range(30))]
    under = loft([[v + V((0, 0, z)) for v in ring] for z in (-9.3, -8.1)], sole or leather(DARK), smooth=False)
    m = Matrix.Translation(c) @ Matrix.Rotation(math.atan2((rig.bones[f"foot{s}"][2] - rig.bones[f"foot{s}"][1])[0], 0.18), 4, "Z") @ Matrix.Scale(k, 4)
    shin = V(rig.bones[f"shin{s}"][1]) - c; lean = Matrix.Identity(4); lean[0][2], lean[1][2] = shin.x / shin.z, shin.y / shin.z - 0.03  # the shaft follows the shin
    for o in (b, under): o.data.transform(m)
    for v in b.data.vertices:
        if v.co.z > c.z: v.co += V((lean[0][2], lean[1][2], 0)) * (v.co.z - c.z)
    return [b, under]


# ---------------------------------------------------------------- cloth

def draped(rows, mat, k=100, seed=0, fold=0.03, count=9, thick=0.012, gap=None, rag=0.0):
    """Cloth hung round the body. Each row is (height, half width, half depth, middle y, how deep the folds are there).
    `gap` = (angle, width) leaves a slit; `rag` tears the hem."""
    crumple = 1.0
    if kit.silken(): k, count, fold, thick, crumple = int(k * 1.6), count + 5, fold * 1.05, thick * 0.6, 0.50  # thin stuff falls in many small folds
    R = spline(rows, 12); R = [np.array((R[0][0] + 0.001, 0.0004, 0.0004, R[0][3], 0.0))] + list(R) if R[0][1] < 0.03 else R; rnd = random.Random(seed); p = [rnd.uniform(0, 6.28) for _ in range(6)]; rings = []
    for i, (z, w, d, y, a) in enumerate(R):
        ring = []; last = i == len(R) - 1
        for j in range(k):
            q = 2 * math.pi * j / k
            f = 1.6 * (1 - abs(math.sin((count * q + p[0] + 0.8 * math.sin(z * 9 + p[1])) / 2))) ** 1.5 - 0.6 + 0.4 * math.cos(count * q + p[0]) + 0.6 * math.cos((count * 2 - 3) * q + p[2] + z * 6) + 0.5 * math.sin(4 * q + p[3])
            m = 1 + fold * a * f
            m += crumple * 0.075 * min(a, 1.4) * noise.noise(V((math.cos(q) * 3.4, math.sin(q) * 3.4 + seed, z * 5 + math.cos(q) * 2.5))) + crumple * 0.036 * min(a, 1.4) * noise.noise(V((math.cos(q) * 8, math.sin(q) * 8 + seed, z * 15 + math.sin(q) * 6)))  # wrinkles
            ring.append(V((math.cos(q) * w * m, y + math.sin(q) * d * m, z + (rag * (0.5 + 0.5 * math.sin(17 * q + p[4]) * math.sin(41 * q)) if last else 0) - 0.15 * a * fold * f)))
        rings.append(ring)
    verts = [v for r in rings for v in r]
    faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rings) - 1) for j in range(k)]
    o = mesh(verts, faces, mat); t = o.modifiers.new("t", "SOLIDIFY"); t.thickness = thick
    P = np.array(verts); store(o.data, "weave", np.stack([np.arctan2(P[:, 0], -P[:, 1]) * 0.24, P[:, 2], P[:, 2] * 0], 1))
    return o


def striped(o, half, pale=LINEN, low=-9, high=9):
    """Cloth in the side's colour with a pale stripe down the front. Returns the cloth."""
    P = np.array([v.co[:] for v in o.data.vertices]); edge = np.clip((np.abs(P[:, 0]) - half) * 220 + 0.5, 0, 1); edge = np.where((P[:, 1] < 0) & (P[:, 2] > low) & (P[:, 2] < high), edge, 1)
    store(o.data, "tint", np.tile(heads.linear(pale), (len(P), 1))); store(o.data, "mark", np.repeat(edge[:, None], 3, 1)); o.data.materials.clear(); o.data.materials.append(paint(0xffffff, tint=True, mark=True)); return o


def skirt_weights(rig, top, low, base="pelvis"):
    """Ties cloth to the hanging panels of `rig.skirt`: the belt follows the hips, the hem swings."""
    names = list(rig.skirt); out = np.array([rig.skirt[n][:2] for n in names])
    def weigh(P):
        d = P[:, :2] - np.array((0, 0.02)); d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); near_ = np.maximum(d @ out.T, 0) ** 6; near_ /= near_.sum(1, keepdims=True)
        k = np.clip((top - P[:, 2]) / (top - low), 0, 1) ** 0.8 * 0.95
        return {base: 1 - k, **{n: k * near_[:, i] for i, n in enumerate(names)}}
    return weigh


def panels(rig, z, low, wide, deep, count=8, stiff=95, damp=13, y=0.02):
    """Adds the bones that make a skirt swing."""
    for i in range(count):
        q = 2 * math.pi * (i + 0.5) / count; d = np.array((math.cos(q), math.sin(q), 0)); a = np.array((d[0] * wide, y + d[1] * deep, z))
        rig.hang(f"skirt{i}", "pelvis", a, (a[0] * 1.35, y + (a[1] - y) * 1.35, low), stiff, damp, 0.30, push=d)


def belt(z, w, d, mat=None, y=0.02, tall=0.05, buckle=True):
    mat = mat or leather(); o = lathe([(1.0, z - tall / 2), (1.05, z - tall / 2), (1.06, z), (1.05, z + tall / 2), (1.0, z + tall / 2)], mat, 60, (0, 0, 0), raw=True)
    for v in o.data.vertices: v.co = (v.co.x * w, v.co.y * d + y, v.co.z)
    out = [o]
    if buckle:
        f = y - d * 1.07; ring = [V((0.034 * math.cos(q), f - 0.008, z + 0.036 * math.sin(q))) for q in np.linspace(0.785, 0.785 + 2 * math.pi, 5)]
        out += [tube(ring, [0.0065] * 5, brass(), seg=8, n=1), tube([(0, f - 0.013, z), (0.036, f - 0.010, z)], [0.005, 0.004], brass(), seg=6)]
        out.append(tube([(0.045, f - 0.001, z), (0.09, f + 0.004, z - 0.04), (0.10, f - 0.002, z - 0.17)], [(0.019, 0.006)] * 3, mat, side=(1, 0, 0), seg=10))
    return out


def pouch(at, mat=None, size=1.0):
    mat = mat or leather(0x5a3a22); x, y, z = at; q = math.degrees(math.atan2(x, -y))
    o = [box((0.085, 0.045, 0.095), (0, 0, -0.045), mat, 0.02), box((0.092, 0.052, 0.045), (0, -0.002, -0.018), leather(0x74502f), 0.014), ball((0, -0.03, -0.04), 0.009, brass())]
    return place(o, at, (0, 0, q), size)


def scabbard(hip, length=0.80):
    a = V(hip); d = V((0.10, 0.42, -0.62)).normalized()
    return [tube([a, a + d * length * 0.5, a + d * length], [(0.030, 0.014), (0.028, 0.013), (0.018, 0.010)], leather(0x4a2f1c), side=(0, 0.8, 0.6), seg=12),
            tube([a + d * (length - 0.10), a + d * (length + 0.012)], [(0.027, 0.017), (0.012, 0.012)], brass(), side=(0, 0.8, 0.6), seg=12), tube([a - d * 0.005, a + d * 0.05], [(0.033, 0.018)] * 2, brass(), side=(0, 0.8, 0.6), seg=12)]


def body(shape, key, J, mat, box, h=0.011, **k):
    """A bare body from heads.py, sculpted straight onto the joints `J`."""
    lo, hi = ([v * 100 for v in b] for b in box); V_, F_, _ = clay.sculpt(lambda P: shape(P, J, **k), lo, hi, h * 100 if kit.fine else h * 180, (key, sorted(J.items()), sorted(k.items())))
    return solid(V_ * 0.01, F_, mat)


def flap(rig, name, at, wide, low, mat, seed=0, push=None, rag=0.03, stiff=45):
    """A strip of cloth hanging from the belt, front or back, that swings on its own."""
    x, y, z = at; side = -1 if y < 0 else 1; rig.hang(name, "pelvis", at, (x * 1.1, y * 1.25, low), stiff, 5, 0.2, push=push or (0, side, 0)); rnd = random.Random(seed); p = [rnd.uniform(0, 6) for _ in range(3)]; n, k = 17, 25
    rows = [[V((x + u * wide * (1 - 0.12 * r / n + 0.04 * math.sin(r * 0.5 + p[0])), y + side * (0.05 * (r / n) ** 0.7 + 0.022 * (r / n) * math.cos(u * 8 + p[1] + r * 0.12)) + 0.12 * u * u * -side * wide * 4, z + (low - z) * r / n + (rag * (0.5 + 0.5 * math.sin(u * 17 + p[2]) * math.sin(u * 31)) if r == n else 0)))
             for u in np.linspace(-1, 1, k)] for r in range(n + 1)]
    o = mesh([v for r in rows for v in r], [(i * k + j, i * k + j + 1, i * k + j + k + 1, i * k + j + k) for i in range(n) for j in range(k - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.014
    P = np.array([v for r in rows for v in r]); store(o.data, "weave", P[:, [0, 2, 1]])
    return o, lambda Q, n_=name: (lambda t: {"pelvis": 1 - t, n_: t})(np.clip((z - Q[:, 2]) / 0.08, 0, 1))


def sash(pts, wide, mat, seed=0, pleats=3, side=(0.7, 0, 0.7), out=None):
    """A band of cloth laid over the body along a line, in pleats that wander."""
    C = [V(p) for p in spline(pts, 12)]; mid = V(np.mean(pts, axis=0)); k = 21; rows = []; rnd = random.Random(seed); a, b = rnd.uniform(0, 6), rnd.uniform(0, 6)
    for i, c in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); n = (c - V((mid.x * 0.3, mid.y, c.z))).normalized(); n = (n - t * n.dot(t)).normalized(); u = t.cross(n); s_ = i / (len(C) - 1); w = wide * (1 + 0.14 * math.sin(s_ * 11 + a))
        rows.append([c + u * x * w + n * (0.010 * math.cos(pleats * math.pi * x + 1.3 * math.sin(s_ * 7 + b)) + 0.005 * noise.noise(V((x * 3, s_ * 24, seed))) - 0.030 * x * x) for x in np.linspace(-1, 1, k)])
    o = mesh([v for r in rows for v in r], [(i * k + j, i * k + j + 1, i * k + j + k + 1, i * k + j + k) for i in range(len(rows) - 1) for j in range(k - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    return o


def ruff(pts, r, hexes, count, length, flow, seed=4, mat=None, lift=0.4):
    """A collar of fur along a line."""
    core = tube(pts, r, mat or leather(0x3a2a1e), seg=14); return [core] + [fur(core, hair_paint(h), count // len(hexes) // (1 if kit.fine else 3), length, flow=flow, lift=lift, thick=0.0016 if kit.fine else 0.0045, clump=0.7, group=26, stiff=0.6, seed=seed + i, steps=6 if kit.fine else 4) for i, h in enumerate(hexes)]


def small_skull(at, turn_=(0, 0, 0), size=0.0085):
    V_, F_, _ = clay.sculpt(heads.skull_shape, (-6, -7, -6), (6, 7, 8), 0.2, "skull"); o = solid(V_ * size, F_, paint(0xddd0b0, kind="bone")); return place(o, at, turn_)


def wraps(rig, bone, r, span, mat, turns=4, wide=0.014):
    """Straps wound round a limb."""
    _, a, b = rig.bones[bone]; a, b = V(a), V(b); d = (b - a).normalized(); u = d.cross(V((0.2, 1, 0))).normalized(); w = d.cross(u); out = []
    for i in range(turns):
        t = span[0] + (span[1] - span[0]) * i / max(1, turns - 1); c = a.lerp(b, t); q0 = r[0] + (r[1] - r[0]) * i / max(1, turns - 1); tilt = 0.18 if i % 2 else -0.18
        out.append(tube([c + (u * math.cos(q) + w * math.sin(q)) * q0 + d * tilt * q0 * math.cos(q) for q in np.linspace(0, 6.283, 26)], [(wide, 0.005)] * 26, mat, seg=8, n=1, side=tuple(d)))
    return out


def spike(at, direction, length, r, mat): a, d = V(at), V(direction).normalized(); return tube([a - d * length * 0.1, a + d * length * 0.45, a + d * length], [r, r * 0.62, 0.0015], mat, seg=12, n=4, round_ends=False)


# ---------------------------------------------------------------- armour

def dome(r, tall, mat, rim=0.008, open_=0.12, squash=(1, 1)):
    """A bowl of plate with a rolled edge, opening downwards."""
    o = lathe([(0.003, tall), (r * 0.45, tall * 0.93), (r * 0.8, tall * 0.62), (r * 0.97, tall * 0.25), (r, 0)], mat, 48, n=5)
    e = tube([(r * math.cos(q), r * math.sin(q), 0) for q in np.linspace(0, 2 * math.pi, 40)], [rim] * 40, mat, seg=8, n=1)
    for x in (o, e):
        for v in x.data.vertices: v.co.x *= squash[0]; v.co.y *= squash[1]
    return [o, e]


def pauldron(rig, s, mat=None, size=1.0, lames=3, trim=None):
    """Small plates that follow the shoulder and upper arm, no wider than the sleeve needs. Returns the cap, then the lower plates."""
    mat = mat or steel(); trim = trim or mat; size = max(0.80 * size, min(size, 0.74)); lames = min(lames, 2); _, a, b = rig.bones[f"arm{s}"]; a, b = V(a), V(b); d = (b - a).normalized(); x = 1 if s == "L" else -1
    up = (V((x * 1.1, -0.05, 1))).normalized(); cap = dome(0.122 * size, 0.074 * size, mat, 0.005, squash=(1, 1.05)); aim(cap, a + V((x * 0.010, 0, 0.002)) * size, up)
    rest = []
    for i in range(lames):
        r = (0.112 - 0.006 * i) * size; band = lathe([(r * 0.90, 0.035 * size), (r * 1.0, 0.012 * size), (r * 1.05, -0.028 * size)], mat, 44, raw=True)
        edge = tube([(r * 1.05 * math.cos(q), r * 1.05 * math.sin(q), -0.028 * size) for q in np.linspace(0, 2 * math.pi, 36)], [0.0042 * size] * 36, trim, seg=8, n=1)
        rest += aim([band, edge], a + d * (0.075 + 0.044 * i) * size, -d)
    rivet = [ball(a + V((x * 0.05, -0.108 * size, 0.030)), 0.007 * size, mat)]
    return cap + rivet, rest


def bracer(rig, s, mat=None, r=(0.066, 0.050), span=(0.30, 0.94), straps=None):
    mat = mat or steel(); _, a, b = rig.bones[f"fore{s}"]; a, b = V(a), V(b); p = [a.lerp(b, k) for k in (span[0], sum(span) / 2, span[1])]; d = (b - a).normalized()
    out = [tube(p, [r[0], (r[0] + r[1]) / 2, r[1]], mat, seg=28)]
    side = d.cross(V((0, 1, 0))).normalized(); w = d.cross(side)
    for c, q in ((p[0], r[0]), (p[2], r[1])): out.append(tube([c + (side * math.cos(t) + w * math.sin(t)) * q * 1.04 for t in np.linspace(0, 6.283, 28)], [0.007] * 28, mat, seg=8, n=1))
    for k in (0.3, 0.7) if straps else (): c = p[0].lerp(p[2], k); q = r[0] + (r[1] - r[0]) * k; out.append(tube([c + (side * math.cos(t) + w * math.sin(t)) * q * 1.03 for t in np.linspace(0, 6.283, 28)], [(0.012, 0.004)] * 28, straps, seg=8, n=1, side=tuple(d)))
    return out


def knee_plate(rig, s, mat=None, size=1.0):
    k = V(rig.bones[f"shin{s}"][1]); return aim(dome(0.075 * size, 0.055 * size, mat or steel(), 0.006, squash=(1, 1.25)), k + V((0, -0.030, 0)), (0, -1, 0.12))


# ---------------------------------------------------------------- weapons, built along +Z with the grip at 0

def sword(length=0.78, wide=0.034, guard=0.115, grip=0.085, metal=None, trim=None, wrap=None):
    metal, trim = metal or steel(), trim or brass(); w = wide * 0.80; g = 0.075; L = g + length
    rows = [(g, 1.0), (g + length * 0.72, 0.80), (g + length * 0.90, 0.60), (L, 0.02)]
    blade = loft([[V((a * w * s, b * 0.0085 * (0.35 + 0.65 * s), z)) for a, b in ((1, 0), (0.42, 1), (0.16, 0.55), (-0.16, 0.55), (-0.42, 1), (-1, 0), (-0.42, -1), (-0.16, -0.55), (0.16, -0.55), (0.42, -1))] for z, s in rows], metal, smooth=False)
    cross = tube([(-guard, 0, g + 0.022), (-guard * 0.5, 0, g + 0.002), (0, 0, g - 0.005), (guard * 0.5, 0, g + 0.002), (guard, 0, g + 0.022)], [(0.013, 0.014), (0.012, 0.013), (0.016, 0.019), (0.012, 0.013), (0.013, 0.014)], trim, seg=12)
    haft = tube([(0, 0, g), (0, 0, -grip)], [(0.0155, 0.0135), (0.0145, 0.0125)], wrap or leather(0x3d2616), seg=14)
    return [blade, cross, haft, ball((0, 0, -grip - 0.018), (0.030, 0.018, 0.028), trim)]


def axe(length=1.0, mat=None, wood=None, wrap=None, size=1.0, twin=False):
    mat = mat or iron(); size = 0.76 * size; top = length * 0.62; z = top - 0.06
    out = [tube([(0, 0, -length * 0.38), (0.006, 0, 0.1), (0, 0, top)], [0.023, 0.020, 0.024], wood or paint(0x74502f, kind="leather", grain=0.6), seg=14)]
    head = [(0.02, 0.06), (0.09, 0.055), (0.17, 0.10), (0.225, 0.185), (0.262, 0.10), (0.272, 0.0), (0.255, -0.10), (0.205, -0.185), (0.16, -0.10), (0.09, -0.06), (0.02, -0.06)]
    for side in ((1, 0.62) if twin else (1,)):
        pts = [(x * size * (1 if side == 1 else -side), z + y * size * (1 if side == 1 else 0.8)) for x, y in head]; pts = pts if side == 1 else pts[::-1]
        b = plate(pts, 0.030 * size, mat, 0.008)
        for v in b.data.vertices:  # thins towards the edge
            v.co.y *= 1 - 0.80 * min(1, abs(v.co.x) / (0.26 * size * side))
        out.append(b); e = pts[3:8] if side == 1 else pts[3:8]
        out.append(tube([(x * 0.985, 0, y) for x, y in e], [(0.012 * size, 0.0045)] * 5, steel(), seg=8, n=4, side=(1, 0, 0)))
    out += [box((0.075 * size, 0.056 * size, 0.15 * size), (0, 0, z), mat, 0.012), tube([(0, 0, top), (0, 0, top + 0.10 * size)], [0.022 * size, 0.003], mat, seg=10, round_ends=False)]
    for i in range(6): out.append(tube([(math.cos(q) * 0.024, math.sin(q) * 0.024, z - 0.24 * size + 0.017 * i + 0.0027 * q) for q in np.linspace(0, 6.28, 14)], [0.0085] * 14, wrap or leather(), seg=6, n=1))
    return out


def heater(sign="tower", w=0.26, h=0.40, face=None, pale=None, rim=None, bend=0.55):
    """A shield, middle at 0, facing -Y."""
    face = face or paint(TEAM, kind="bone"); pale = pale or paint(LINEN, kind="bone"); rim = rim or steel()
    outline = [(w * x, h * z) for x, z in ((1, 0.78), (0.5, 0.83), (0, 0.86), (-0.5, 0.83), (-1, 0.78))]
    side = [(1.03 * math.cos(q) ** 0.72, 0.30 - 1.30 * math.sin(q)) for q in np.linspace(0.0, 1.38, 10)]
    outline += [(-w * x, h * z) for x, z in side] + [(0, -1.02 * h)] + [(w * x, h * z) for x, z in side[::-1]]
    curve = lambda x, z, y=0.0: (x, y + bend * x * x * 2, z)
    parts = [plate(outline, 0.026, face, 0.004, bend * 2), tube([curve(x, z) for x, z in outline + outline[:1]], [0.0100] * (len(outline) + 1), rim, seg=10, n=2, side=(0, 1, 0))]
    back = plate([(x * 0.97, z * 0.97) for x, z in outline], 0.008, paint(0x7a5a38, kind="leather", grain=0.6), 0, bend * 2); place(back, (0, 0.016, 0)); parts.append(back)
    if sign == "tower":  # the sign of the kingdom: a gate tower under a star, on a pale stripe
        strip = plate([(0.40 * w * sx, z) for sx, z in ((1, 0.80 * h), (-1, 0.80 * h), (-1, -0.62 * h), (0, -0.92 * h), (1, -0.62 * h))], 0.006, pale, 0, bend * 2); place(strip, (0, -0.0155, 0)); parts.append(strip)
        ink_ = paint(0x3a3f4a, kind="bone")
        for x, z, a, b in ((0, -0.085, 0.115, 0.17), (0, 0.022, 0.145, 0.040), (-0.054, 0.058, 0.032, 0.036), (0, 0.058, 0.032, 0.036), (0.054, 0.058, 0.032, 0.036)): parts.append(box((a, 0.010, b), (x, -0.0195, z), ink_, 0.002))
        parts.append(tube([(0, -0.0245, -0.165), (0, -0.0245, -0.115)], [(0.026, 0.004)] * 2, pale, side=(1, 0, 0), seg=12))
        star = [(math.sin(i * math.pi / 5) * (0.060 if i % 2 == 0 else 0.026), 0.175 + math.cos(i * math.pi / 5) * (0.060 if i % 2 == 0 else 0.026)) for i in range(10)]
        parts.append(plate(star, 0.010, brass(), 0.002)); place(parts[-1], (0, -0.021, 0))
    for x, z in ((0.80, 0.62), (-0.80, 0.62), (0.80, 0.0), (-0.80, 0.0), (0.42, -0.62), (-0.42, -0.62)): parts.append(ball(curve(w * x, h * z, -0.018), 0.012, rim))
    return parts


def hooked_blade(length=0.72, metal=None, trim=None, glow=None, wrap=None):
    """The hooked sword of the beasts, with runes that shine."""
    metal, trim = metal or steel(), trim or paint(0xb0793c, metal=True); L = length
    line = [(0.020, 0.09), (0.036, 0.30 * L), (0.050, 0.52 * L), (0.034, 0.74 * L), (-0.03, 0.92 * L), (-0.15, 1.08 * L)]; back = [(-0.055, 0.88 * L), (-0.018, 0.70 * L), (-0.010, 0.50 * L), (-0.020, 0.28 * L), (-0.020, 0.09)]
    b = plate([(x, z) for x, z in clay.curve(line, 4)] + [(x, z) for x, z in clay.curve(back, 4)], 0.018, metal, 0.007)
    out = [b, tube([(0, 0, 0.085), (0, 0, -0.10)], [(0.017, 0.015)] * 2, wrap or leather(0x3a2a22), seg=14), ball((0, 0, -0.118), (0.026, 0.024, 0.024), trim), tube([(-0.075, 0, 0.072), (0, 0, 0.088), (0.075, 0, 0.110)], [(0.010, 0.012), (0.016, 0.018), (0.009, 0.010)], trim, seg=10)]
    for i, z in enumerate((0.30, 0.44, 0.58) if glow else ()): out.append(box((0.009, 0.0235, 0.045), (0.008 + 0.006 * i, 0, z * L), glow, 0.002, (0, 40 if i % 2 else -40, 0)))
    return out


def crest(mat, spots, length=0.30, seed=8, each=170, droop=0.75):
    """A horsehair plume along the top of a helmet."""
    return locks(spots, mat, length, 0.012, droop, seed, 0.10, each * 2 if kit.fine else each // 3, 0.0015 if kit.fine else 0.005, 0.25)
