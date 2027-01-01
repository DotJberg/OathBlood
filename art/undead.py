"""The undead: bones that stayed polite. Real bone is brown and ivory; bronze has gone green, linen has rotted, and the side's colour has faded in the ground. Whoever has no blood falls into a heap."""
from vampires import *
from orcs import teeth
from rig import Crewed, Biped
from clay import egg, limb, melt, carve, mirror, pool
from scipy.spatial.transform import Rotation
import rig as rig_
from mane import comb
import mane
from kit import strands_object

TAU = 2 * math.pi
BONE = (0xc2aa80, 0xb0966a, 0xcab690, 0xa58a62)
COLD = 0xa8e8dc  # what is left of the light in their eyes


def old_bone(w=0): return paint(BONE[w % 4], kind="bone", grain=0.75)
def rust(): return paint(0x7d5138, metal=True, rough=0.82)
def dark_rust(): return paint(0x55453c, metal=True, rough=0.80)
def patina(): return paint(0x5d8f78, metal=True, rough=0.80)
def old_gold(): return paint(0xc79a3a, metal=True, rough=0.42)
def linen(w=0): return paint((0xa89c80, 0x978a6e, 0xb3a78a, 0x8b806a)[w % 4])


# ------------------------------------------------------------------ what age does to cloth

def faded(o, share=0.78, hex=0x7a705c, seed=0):
    """Cloth in the side's colour that lay in the ground: the dye is left in some places more than in others."""
    P = np.array([v.co[:] for v in o.data.vertices]); k = np.array([noise.noise(V((*(p * 5.0),)) + V((seed, 0, 0))) for p in P]); store(o.data, "tint", np.tile(heads.linear(hex), (len(P), 1))); store(o.data, "mark", np.repeat(np.clip(share + 0.42 * k, 0.25, 1)[:, None], 3, 1)); o.data.materials.clear(); o.data.materials.append(paint(0xffffff, tint=True, mark=True)); return o


def eaten(o, gone, hem, seed, scale, top):
    """Holes as one sees them near by: the edge follows what the moths ate, thins out, and threads hang from it."""
    import bmesh
    rnd = random.Random(seed); u = 8.0 / scale; P = np.array([v.co[:] for v in o.data.vertices]); a, b = P[:, 2].min(), P[:, 2].max() if top is None else top; bm = bmesh.new(); bm.from_mesh(o.data)
    def lost(c): t = min(1, max(0, (b - c.z) / max(b - a, 1e-6))); n = noise.noise(c * scale + V((seed * 3.7, 1.3, 0))) + 0.45 * noise.noise(c * scale * 2.7 + V((0, seed, 5))) + 0.05 * noise.noise(c * scale * 9); s = noise.noise(V((c.x * 15 / u, c.y * 15 / u, seed))) + 0.25 * noise.noise(c * scale * 7); return max(n - (0.72 - 1.35 * gone - hem * t ** 4 * 1.2), t - (0.985 - 0.30 * hem - 0.28 * hem * s))
    for _ in range(3):
        G = {v: lost(v.co) for v in bm.verts}; E = {e for f_ in bm.faces if min(G[v] for v in f_.verts) < 0 and max(G[v] for v in f_.verts) > -0.05 for e in f_.edges if e.calc_length() > 0.0045 * u}
        if not E: break
        bmesh.ops.subdivide_edges(bm, edges=list(E), cuts=1, use_grid_fill=True)
    G = {v: lost(v.co) for v in bm.verts}; rim = set()
    for e in list(bm.edges):
        p, q = e.verts
        if (G[p] > 0) != (G[q] > 0): _, v = bmesh.utils.edge_split(e, p, min(0.98, max(0.02, G[p] / (G[p] - G[q])))); G[v] = 0.0; rim.add(v)
    bmesh.ops.connect_verts(bm, verts=list(rim)); gone_ = [f_ for f_ in bm.faces if (lambda L: sum(L) / len(L) if L else lost(f_.calc_center_median()))([G[v] for v in f_.verts if v not in rim]) > 0]; bmesh.ops.delete(bm, geom=gone_, context="FACES"); bm.normal_update()
    left = set(bm.faces); most = len(left)
    while left:  # what the holes cut loose falls off
        part = {left.pop()}; todo = list(part)
        while todo: todo = [g for f_ in todo for e in f_.edges for g in e.link_faces if g in left and not left.discard(g)]; part.update(todo)
        if len(part) < 0.04 * most: bmesh.ops.delete(bm, geom=list(part), context="FACES")
    edge = [v for v in rim if v.is_valid and v.is_boundary and v.link_faces]; thread = []
    for v in edge:
        if rnd.random() > eaten.threads: continue
        L = [e.other_vert(v).co - v.co for e in v.link_edges if e.is_boundary]; f_ = v.link_faces[0]; d = (L[0] - L[-1]).normalized() if len(L) > 1 else V((1, 0, 0)); out = f_.normal.cross(d); out = -out if out.dot(f_.calc_center_median() - v.co) > 0 else out; long = u * (rnd.uniform(0.003, 0.010) if rnd.random() < 0.85 else rnd.uniform(0.012, 0.024)); way = (out + d * rnd.uniform(-0.8, 0.8) + f_.normal * rnd.uniform(-0.2, 0.3)).normalized(); w = d * 0.0007 * u; row = []
        for i in range(5): t = i / 4; c = v.co + way * long * t + V((0, 0, -0.7)) * long * t * t + d * long * 0.12 * math.sin(4 * t + long * 900 / u); row.append([bm.verts.new(c + w * s * (1 - 0.7 * t), v) for s in (-1, 1)])
        for p, q in zip(row, row[1:]): bm.faces.new((p[0], p[1], q[1], q[0]), f_)
        thread += [x for p in row for x in p]
    bm.verts.index_update(); hang, worn = [v.index for v in thread], [v.index for v in edge]; bm.to_mesh(o.data); bm.free(); o.vertex_groups.clear(); g = o.vertex_groups.new(name="cloth"); g.add(range(len(o.data.vertices)), 1.0, "REPLACE"); g.add(worn, 0.40, "REPLACE"); g.add(hang, 0.12, "REPLACE")
    for m in o.modifiers:
        if m.type == "SOLIDIFY": m.vertex_group = "cloth"
    return o


eaten.threads = 0.45  # how many points of a frayed edge carry a thread


def moths(o, gone=0.10, hem=0.30, seed=0, scale=8.0, top=None):
    """Eats holes into a sheet of cloth, most of them near its lower edge."""
    if kit.fine: return eaten(o, gone, hem, seed, scale, top)
    import bmesh
    P = np.array([v.co[:] for v in o.data.vertices]); a, b = P[:, 2].min(), P[:, 2].max() if top is None else top; bm = bmesh.new(); bm.from_mesh(o.data); lost = []
    for f_ in bm.faces:
        c = f_.calc_center_median(); t = min(1, max(0, (b - c.z) / max(b - a, 1e-6))); n = noise.noise(c * scale + V((seed * 3.7, 1.3, 0))) + 0.45 * noise.noise(c * scale * 2.7 + V((0, seed, 5))); s = noise.noise(V((c.x * 15, c.y * 15, seed)))
        if n > 0.72 - 1.35 * gone - hem * t ** 4 * 1.2 or t > 0.985 - 0.30 * hem - 0.28 * hem * s: lost.append(f_)
    bmesh.ops.delete(bm, geom=lost, context="FACES"); bm.to_mesh(o.data); bm.free(); return o


def rotten(f, since, gone=0.08, hem=0.4, seed=0, fade=None):
    """Everything tied after `since` = len(f.ties) has lain in a grave; `fade`: and wears what is left of the side's colour."""
    for i, (o, *_ ) in enumerate(f.ties[since:]):
        if o.type != "MESH" or not any(m.type == "SOLIDIFY" for m in o.modifiers): continue
        if fade: faded(o, fade, seed=seed)
        tucked = min(v.co.z for v in o.data.vertices) > 0.90; moths(o, gone * (0.5 if tucked else 1), 0.0 if tucked else hem, seed + i)  # what the belt holds keeps its lower edge


# ------------------------------------------------------------------ bones

def shaft(a, b, r, mat, ends=1.0):
    """A long bone: thin in the middle, two knobs at each end."""
    a, b = V(a), V(b); d = (b - a).normalized(); x = d.cross(V((0, 1, 0.1))).normalized(); e = r * 0.75 * ends
    return [tube([a, a.lerp(b, 0.05), a.lerp(b, 0.17), a.lerp(b, 0.5), a.lerp(b, 0.83), a.lerp(b, 0.95), b], [r * 1.25 * ends, r * 1.55 * ends, r * 1.02, r * 0.86, r * 1.02, r * 1.6 * ends, r * 1.25 * ends], mat, seg=14, n=4)] + [ball(p + x * s * e, r * 1.12 * ends, mat) for p in (a, b) for s in (-1, 1)]


def carved(shape, key, lo, hi, mat, h=0.35):
    """A bone sculpted in hundredths of a board unit, where it lies in a human."""
    V_, F_, _ = clay.sculpt(shape, lo, hi, h if kit.fine else h * 1.7, key); return solid(V_ * 0.01, F_, mat)


def hips_shape(P):
    M = mirror(P); wing = carve(egg(M, (8.2, 3.5, 97.0), (8.6, 3.0, 8.2), (-12, -20, -42)), egg(M, (5.6, -0.6, 99.5), (8.4, 3.2, 8.2), (-12, -20, -42)), 1.0); rim = limb(M, [(13.0, -3.6, 97.5), (14.6, 1.0, 102.5), (10.5, 6.2, 103.6), (4.0, 8.0, 99.5)], (1.3, 1.15, 1.15, 1.3))
    ring = pool(limb(M, [(9.6, 0.5, 92.0), (6.0, -5.0, 88.5), (0.0, -6.8, 86.8)], (2.3, 1.45, 1.5)), limb(M, [(9.8, 1.8, 91.0), (7.4, 3.0, 83.5), (4.6, -1.8, 82.5), (1.2, -6.0, 85.4)], (2.2, 1.7, 1.35, 1.3)), k=1.2); cup = carve(egg(M, (11.0, 1.4, 90.8), (3.1, 3.1, 3.1)), egg(M, (13.4, 1.0, 89.6), (2.4, 2.4, 2.4)), 0.4); return pool(wing, rim, ring, cup, egg(M, (0, 7.2, 95.0), (4.6, 2.2, 7.4), (18, 0, 0)), k=1.5)


def blade_shape(P):
    M = mirror(P); flat_ = egg(M, (11.5, 10.6, 128.0), (5.2, 0.9, 9.2), (6, -14, -16)); return pool(flat_, limb(M, [(6.5, 11.4, 133.0), (13.5, 11.0, 136.0), (20.4, 3.0, 139.0)], (0.9, 1.0, 1.1)), limb(M, [(8.0, 10.6, 120.0), (15.2, 8.6, 128.0), (18.6, 4.0, 135.5)], (0.8, 0.9, 1.5)), k=1.2)


def foot_shape(P):
    """The ankle is at 0, the ground at -10, the toes towards -Y."""
    d = pool(egg(P, (0, 0.4, -2.2), (2.5, 3.2, 2.7)), egg(P, (0.2, 4.4, -6.2), (2.1, 3.2, 2.9)), egg(P, (0.2, -3.0, -4.8), (2.9, 2.8, 2.0)), k=1.6)
    for x, y, r in ((-2.6, -14.6, 0.95), (-1.1, -14.4, 0.66), (0.3, -13.7, 0.62), (1.6, -12.8, 0.6), (2.9, -11.6, 0.58)): d = melt(d, limb(P, [(x * 0.62, -4.0, -5.0), (x * 0.95, y + 6.0, -7.4), (x * 1.1, y + 2.6, -8.7)], (0.95, r * 0.86, r * 1.2)), 0.5); d = melt(d, limb(P, [(x * 1.1, y + 2.2, -8.8), (x * 1.16, y, -9.2)], (r * 1.05, r * 0.85)), 0.15)
    return d


def bald(P, detail=True):
    """A skull without its jaw, in centimetres of the head; the eyes are at height 0."""
    M = mirror(P); d = pool(egg(M, (0, 1.8, 4.4), (6.9, 8.4, 6.9)), egg(M, (0, -3.0, 4.3), (5.9, 5.3, 5.5)), k=2.5); d = melt(d, egg(M, (0, 4.8, -1.0), (4.6, 4.8, 3.4)), 2.5); d = melt(d, egg(M, (0, -4.4, -2.8), (4.4, 4.2, 4.8)), 2.0)
    d = melt(d, limb(M, [(2.6, -7.8, -2.7), (5.2, -6.4, -2.2), (6.7, -3.2, -1.2), (6.3, 0.6, -0.8), (4.7, 2.6, -0.3)], (1.35, 1.25, 0.75, 0.75, 1.1)), 0.9); d = melt(d, egg(M, (4.9, -4.0, 0.2), (1.5, 2.6, 2.8)), 0.8); d = melt(d, limb(M, [(0.4, -8.3, 1.6), (3.0, -8.2, 2.5), (5.6, -6.2, 1.2), (5.7, -5.6, -1.6)], (0.95, 0.85, 0.85, 0.75)), 0.9); d = melt(d, egg(M, (0, -6.5, -5.0), (3.3, 2.8, 2.5)), 1.2)
    if not detail: return d
    d = carve(d, egg(M, (8.1, -2.4, 1.6), (1.7, 3.2, 3.2)), 0.8); d = carve(d, egg(M, (3.0, -8.4, -0.05), (2.15, 4.4, 1.95), (0, 12, -8)), 0.5); d = carve(d, pool(limb(M, [(0.25, -9.8, -1.5), (0.75, -9.6, -3.7)], (0.5, 1.0)), k=1), 0.35); d = carve(d, egg(M, (5.4, -4.4, -4.6), (1.5, 2.6, 1.7)), 0.6)
    return d


def skull_shape_(P, f):
    d = bald(P)
    if f.get("crack"): d = clay.crease(d, limb(P, [(2.5, -7.0, 5.5), (3.2, -5.0, 7.4), (2.2, -2.5, 9.4), (4.0, 0.5, 10.4)], (0.02,) * 4), 0.16, 0.42)
    if f.get("dent"): d = carve(d, egg(P, (-5.0, 0.0, 9.0), (2.3, 2.6, 1.9)), 0.3)
    return d


def skull_tint(P, f):
    deep = np.clip((-bald(P, False) - 0.35) / 1.1, 0, 1); n = np.array([noise.noise(V(p * 0.33)) for p in P]); base = heads.linear(f["bone"]); c = np.tile(base, (len(P), 1)) * (1 + 0.30 * n[:, None]); c = c * (1 - 0.35 * np.clip((-P[:, 2:3] - 1) / 7, 0, 1)); return np.clip(c * (1 - 0.96 * deep[:, None]) + np.array((0.010, 0.007, 0.004)) * deep[:, None], 0, 1)


def jaw_shape(P):
    """A whole lower jaw: two branches up to the hinge, a high body that holds the teeth, a chin."""
    M = mirror(P); d = pool(limb(M, [(5.6, -0.4, -1.8), (5.3, -1.3, -6.6)], (0.95, 1.30), flat=((1, 0, 0), 0.6)), limb(M, [(5.3, -1.3, -6.8), (4.3, -5.0, -9.0), (2.4, -8.0, -10.0), (0, -8.9, -10.2)], (1.2, 1.10, 1.15, 1.25)), k=0.8)
    d = melt(d, limb(M, [(5.0, -2.2, -7.4), (3.9, -5.4, -8.45), (2.4, -7.55, -8.95), (0, -8.45, -9.1)], (0.70, 0.75, 0.80, 0.85)), 0.7); return melt(d, egg(M, (0.9, -9.3, -10.5), (1.5, 0.8, 0.8)), 0.7)


def skull(f, w=0, at=None, size=HEAD, gape=5.0, eyes=COLD, bone="head", teeth=True, jaw=True, **look):
    """The head of the dead on `bone`. `gape`: degrees the jaw hangs open. Returns the Head, for hats and what is left of the hair."""
    hue = look.pop("bone", BONE[w % 4]); wide, long_ = ((1.0, 1.0), (0.93, 1.06), (1.07, 0.95), (0.97, 1.03))[w % 4]; F = {**heads.face(), "wide": wide, "long": long_, "bone": hue, "crack": w % 4 in (1, 2), "dent": w % 4 == 3, "wall": 2, **look}  # "wall": the cache knows a new shape only by a new key
    h = Head(F, head_at(f) if at is None else at, size, skull_shape_, skull_tint, ((-9, -12, -9), (9, 12, 13)), eyes=False); h.skin.data.materials[0] = paint(0xffffff, kind="bone", tint=True); mat, ivory = paint(hue, kind="bone", grain=0.75), paint(0xd8c8a0, kind="bone"); rnd = random.Random(w + 11); n = len(h.parts)
    if teeth: h.add([ball((3.05 * math.sin(q), -5.6 - 3.35 * math.cos(q), -7.35), (0.44, 0.40, 0.92), ivory) for q in np.linspace(-1.35, 1.35, 12) if rnd.random() > 0.14])
    if jaw:
        V_, F_, _ = clay.sculpt(jaw_shape, (-8, -12, -12), (8, 3, 1), 0.2 if kit.fine else 0.4, "jaw of the dead 2"); tone = np.tile(np.array(heads.linear(hue)) * (0.90, 1.03, 1.02), (len(V_), 1)) * (0.68 * (1 + 0.30 * np.array([noise.noise(V(p * 0.33)) for p in V_])) * np.where(np.abs(V_[:, 0]) + 0.6 * V_[:, 1] < -2.6, 1, 0.92))[:, None]; parts = [solid(V_, F_, paint(0xffffff, kind="bone", tint=True), tint=np.clip(tone, 0, 1))] + [ball((2.85 * math.sin(q), -5.4 - 3.2 * math.cos(q), -8.10), (0.40, 0.38, 0.92), ivory) for q in np.linspace(-1.3, 1.3, 11) if rnd.random() > 0.12]; m = Matrix.Translation((0, 0, -1.2)) @ Matrix.Rotation(math.radians(gape), 4, "X") @ Matrix.Translation((0, 0, 1.2)); [o.data.transform(m) for o in parts]; h.add(parts); h.jaw = V_, normals(V_, F_), np.array(m)
    if eyes: h.add([ball((x * 2.85, -6.1, 0.0), 0.62 if kit.fine else 0.95, paint(eyes, glow=2.4)) for x in (-1, 1)])
    f.on(bone, h.parts); return h


def wisps(f, h, hex=0x8a8070, length=9.0, seed=0, count=1500):
    """What the grave left of the hair."""
    f.on("head", h.hair(hex, length, count=count if kit.fine else count // 2, lift=0.05, curl=0.35, clump=0.90, back=(0, 1, -0.5), sides=(0.7, -1.0), seed=seed))


def out_of_bone(P, near, far=None):
    """Points of hair or cloth, never less than `near` above the skull; with `far` (one number, or one per point) not further off than that either. In centimetres of the head."""
    Q = P.reshape(-1, 3).astype(np.float32); far = np.full(len(Q), 99.0) if far is None else np.broadcast_to(far, P.shape[:-1]).ravel(); E = np.eye(3, dtype=np.float32) * 0.06
    for _ in range(5):
        d = bald(Q); at = np.flatnonzero((d < near) | (d > far))
        if not len(at): break
        q = Q[at]; n = np.stack([bald(q + e) - bald(q - e) for e in E], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); Q[at] = q + n * (np.maximum(near + 0.02 - d[at], 0) - np.clip(d[at] - far[at], 0, 1.5))[:, None]
    return Q.reshape(P.shape)


def lock_up(S, rnd, each=70, short=0.35, clump=0.75):
    """Strands gather into locks of unequal length, and every lock runs out into a point."""
    from scipy.spatial import cKDTree
    lead = rnd.choice(len(S), max(4, len(S) // each), replace=False); own = cKDTree(S[lead, 0]).query(S[:, 0])[1]; n, k = S.shape[:2]; L = rnd.uniform(short, 1, len(lead))[own] * rnd.uniform(0.72, 1, n); T = np.linspace(0, 1, k); x = T[None] * L[:, None] * (k - 1); i = np.minimum(x.astype(int), k - 2); u = (x - i)[:, :, None]; row = np.arange(n)[:, None]
    S = S[row, i] * (1 - u) + S[row, i + 1] * u; return S + (S[lead][own] - S) * (clump * T ** 1.3)[None, :, None]


def off_the_face(h, S):
    """The strands without those that cross the teeth or the sockets; and it says how many there were."""
    m = h.jaw[2]; low = float((m[:3, :3] @ np.array((0, -8.6, -9.0)) + m[:3, 3])[2]); x, y, z = np.moveaxis(S, -1, 0); bad = ((y < -2.5) & ((np.abs(x) < 3.5) & (z > low) & (z < -5.0) | (np.hypot(np.abs(x) - 3.0, z) < 2.3))).any(1); print(f"FACE {bad.sum()} of {len(S)} strands crossed teeth or sockets", flush=True); return S[~bad]


def lank(f, h, hex, low, keep=0.8, seed=0):
    """What still hangs on the head of someone who was buried with it: thin, damp locks, combed for the funeral and not since. For cards."""
    rnd = np.random.default_rng(seed); S = comb(h, "open", low, 15000, seed + 11, 0.7)[0]; bare = np.array([noise.noise(V(p * 0.24) + V((seed * 3.1, 0, 0))) for p in S[:, 0]]) + rnd.normal(0, 0.07, len(S)); S = lock_up(S[bare > np.quantile(bare, 1 - keep)], rnd, 60, 0.55, 0.72); f.on("head", h.add(strands_object(S, hair_paint(hex, root=0.65), 0.040)))


def remains(f, h, hex, low=-20, keep=0.5, top=99, seed=0, count=11000, behind=False, bed=None):
    """Hair on a skull: thin, in locks, flat on the bone at the root, and gone in places. `keep`: how much of it is left; `top`: none grows higher than that, under a crown; `behind`: only from the back and the sides, and never across the face; `bed`: takes the strands, lays them on what is under them and gives them back."""
    rnd = np.random.default_rng(seed); S = comb(h, "loose" if behind else "open", low, count if kit.fine else count // 9, seed + 11, 0.4)[0]; S = S[S[:, 0, 1] > -0.5] if behind else S; bare = np.array([noise.noise(V(p * 0.24) + V((seed * 3.1, 0, 0))) for p in S[:, 0]]) + rnd.normal(0, 0.07, len(S)); S = lock_up(S[(bare > np.quantile(bare, 1 - keep)) & (S[:, 0, 2] < top)], rnd)
    z = S[..., 2]; S = out_of_bone(S, 0.06, 0.12 + 0.22 * rnd.random(len(S))[:, None] + 3.5 * np.clip((2.5 - z) / 6, 0, 1) ** 2 + 90 * (z < -5))
    for _ in range(6): S[:, 1:-1] = np.where(S[:, 1:-1, 2:] < 4, (S[:, :-2] + 2 * S[:, 1:-1] + S[:, 2:]) / 4, S[:, 1:-1])  # it leaves the bone in a curve
    if behind: S[..., 0] += np.sign(S[:, -1:, 0]) * 4.2 * np.clip((0.5 - S[..., 2]) / 14, 0, 1) ** 1.2  # it falls beside the neck, onto the shoulders
    S = out_of_bone(S, 0.05); S = S[~((S[..., 1] < -2.5) & (S[..., 2] < (3 if behind else -3))).any(1)]; S = off_the_face(h, S if bed is None else bed(S, rnd)); o = h.add(strands_object(S, hair_paint(hex, root=0.75), 0.040 if kit.fine else 0.24)); f.on("head", o) if bed is None else f.by(lambda p: (lambda t: {"head": t, "chest": 1 - t})(np.clip((p[:, 2] - 1.50) / 0.08, 0, 1)), o)  # what lies on the collar stays there when the head turns


def bone_beard(f, h, hex, tails=0, long=15.0, out=13.4, seed=0, drop=2.6, plaited=True, aside=0.0):
    """A beard that grows from the chin and along the edge of the jaw, under the teeth. `tails`: 1 or 2 braids with bronze rings, 0 lets it hang to a ragged point. `out`: how far forward its end hangs, over the clothes; `drop`: how far under the chin the first ring sits; without `plaited` it runs loose from there to a point."""
    P, N, m = h.jaw; rnd = np.random.default_rng(seed); w = np.clip((-9.0 - P[:, 2]) * 2, 0, 1) * np.clip((-1.5 - P[:, 1]) / 3, 0, 1) * (N[:, 2] < 0.25) * (N[:, 1] < 0.45) * np.clip(1.6 + 2.6 * np.array([noise.noise(V(p * 1.1)) for p in P]) + 2.2 * (-9.4 - P[:, 2]), 0, 1); n = (6200 if kit.fine else 420); i = rnd.choice(len(P), n, p=w / w.sum()); move = lambda q, k: q @ m[:3, :3].T + m[:3, 3] * k
    R_, U = move(P[i] + rnd.normal(0, 0.06, (n, 3)), 1), move(N[i], 0); t = np.linspace(0, 1, 22)[None, :, None]; x = R_[:, 0]; hue = hair_paint(hex, root=0.65); thin = 0.042 if kit.fine else 0.26; chin = R_[:, 2].min()
    if not tails:
        L = long * np.clip(1 - 0.60 * (np.abs(x) / 4.6) ** 1.1, 0.2, 1); end = np.stack([x * 0.30 + 0.8 * np.sin(seed), np.interp(L / long, [0.2, 1], [R_[:, 1].min() - 0.3, -out]), R_[:, 2] - L], 1); S = R_[:, None] * (1 - t) + end[:, None] * t + U[:, None] * 1.3 * np.sin(np.pi * np.minimum(1, t * 1.6)) * (1 - t); S[..., 1] -= 1.6 * np.sin(np.pi * t[..., 0]) * (L / long)[:, None]
        S = lock_up(S, rnd, 90, 0.55, 0.80); q = rnd.uniform(0, 6.28, n)[:, None] * 0.15 + x[:, None] * 0.9; S[..., 0] += 0.35 * t[..., 0] * np.sin(8 * t[..., 0] + q); f.on("head", h.add(strands_object(off_the_face(h, S), hue, thin))); return
    for j, X in enumerate((0.0,) if tails == 1 else (-2.1, 2.1)):
        mine = np.ones(n, bool) if tails == 1 else (x + rnd.normal(0, 0.5, n) > 0) == (j == 1); r = 1.75 if tails == 1 else 1.25; tie = np.array((X, -11.2 if plaited else -11.2 - (out - 11.2) * drop / long, chin - drop)); tip = np.array((aside + X * 1.15 + 0.5 * math.sin(seed + j), -out, chin - long)); S = R_[mine][:, None]; goal = tie + np.clip(rnd.normal(0, 1, (mine.sum(), 3)), -1.7, 1.7) * (r * 0.42, r * 0.36, 0.25)
        S = S * (1 - t) ** 1.4 + goal[:, None] * (1 - (1 - t) ** 1.4) + U[mine][:, None] * 1.5 * np.sin(np.pi * t) * (1 - t) ** 0.5; from_ = rnd.choice(len(S), max(4, len(S) // 55), replace=False); own = np.argmin(np.linalg.norm(S[:, None, 0] - S[None, from_, 0], axis=2), 1); S = S + (S[from_][own] - S) * 0.80 * np.sin(np.pi * np.minimum(1, t * 1.25)) ** 1.5 + U[mine][:, None] * (rnd.uniform(0, 0.9, len(from_))[own][:, None, None] * np.sin(np.pi * t)) + np.stack([np.sin(9 * t[..., 0] + own[:, None]), np.cos(8 * t[..., 0] + own[:, None]), 0 * t[..., 0] + 0 * own[:, None]], -1) * 0.16 * np.sin(np.pi * t); f.on("head", h.add(strands_object(off_the_face(h, S), hue, thin))); mid = (tie + tip) / 2 + (0, -0.7, 0); d = (tip - mid) / np.linalg.norm(tip - mid); plaited and f.on("head", h.plait(hex, [tie + (0, 0, 0.6), mid, tip], r=r, twist=3.0 if tails == 1 else 2.3, seed=seed + j))
        end, run = (tip, 3.4) if plaited else (tie, float(np.linalg.norm(tip - tie))); k = (260 if plaited else 3400) if kit.fine else (40 if plaited else 200); off = np.clip(rnd.normal(0, 1, (k, 3)), -1.6, 1.6); off /= np.maximum(1, np.linalg.norm(off, axis=1, keepdims=True) / 1.5); u = np.linspace(0, 1, 26)[None, :, None]; T = end - d * 0.6 + off[:, None] * r * 0.42 * (1 + (0.8 if plaited else 1.7) * np.sin(2.6 * np.maximum(0, u - 0.05)) * (1 - u)) * (1 - 0.65 * u ** 2) + d * run * u * (0.72 + 0.17 * off[:, None, 1:2])
        if not plaited: T = lock_up(T, rnd, k // 16, 0.60, 0.85); T += np.stack([np.sin(7.5 * u[..., 0] + off[:, :1] * 0.8), 0.5 * np.cos(6.0 * u[..., 0] + off[:, 1:2]), 0 * u[..., 0] + 0 * off[:, :1]], -1) * 0.42 * u
        f.on("head", h.add(strands_object(T, hue, thin)))
        gd = paint(0xb8923e, metal=True, rough=0.45); f.on("head", h.add([tube([c - e * z for z in ((0.55, 0.4, -0.4, -0.55) if plaited else (0.95, 0.75, -0.75, -0.95))], [r * z * (1 if plaited else 1.12) for z in (1.02, 1.14, 1.14, 1.02)], gd, seg=22, n=2) for c, e in ((tie, (mid - tie) / np.linalg.norm(mid - tie)), (tip, d))[:1 + plaited]]))


def blindfold(f, h, w=0):
    """A strip of linen over the empty sockets: taut from brow to cheekbone, a little sunk into each socket, round the head above the ears, knotted behind. It is laid on the outside of the skull: what the bone needs is measured, not guessed."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    n, m = (220, 26) if kit.fine else (72, 9); q = np.linspace(-math.pi, math.pi, n, endpoint=False); a = np.abs(q); v = np.linspace(-1, 1, m); mid = np.interp(a, [0, 0.8, 1.5, 2.4, math.pi], [0.35, 0.65, 2.1, 2.6, 2.4]); half = np.interp(a, [0, 0.7, 1.4, 2.5, math.pi], [2.45, 2.25, 1.60, 1.15, 0.75])
    Z = mid[:, None] + half[:, None] * v; D = np.stack([np.sin(q), -np.cos(q)], 1); far = np.arange(13.5, 3.0, -0.05); P = np.zeros((n, m, len(far), 3), np.float32); P[..., :2] = D[:, None, None] * far[None, None, :, None]; P[..., 1] += 0.8; P[..., 2] = Z[:, :, None]; bone = far[(bald(P.reshape(-1, 3)).reshape(n, m, -1) < 0).argmax(2)]
    C = np.cos(q[:, None] - q[None]); reach_ = np.stack([(bone[:, j, None] * np.maximum(C, 0)).max(0) for j in range(m)], 1); hull = np.stack([np.where(C > 0.2, reach_[:, j, None] / np.maximum(C, 0.2), 99).min(0) for j in range(m)], 1)  # the taut line round each height
    sunk = gaussian_filter(np.minimum(hull - bone, 1.6), (n / 80, m / 14), mode=("wrap", "nearest")); need = gaussian_filter(hull, (n / 110, m / 16), mode=("wrap", "nearest")) - 0.38 * sunk; under = 0.34 + 0.22 * np.clip((a - 1.1) / 0.6, 0, 1)[:, None]  # behind the temples there is hair under it
    crease = 0.13 * np.abs(np.sin(5.2 * v[None] + 0.9 * np.sin(2 * q + w)[:, None] + 1.1 * np.sin(5 * q)[:, None])) ** 2 * np.interp(a, [0, 0.5, 1.4, math.pi], [0.35, 0.6, 1, 1.3])[:, None]; r = np.maximum(need, bone) + under + crease; edge = np.array([[noise.noise(V((math.cos(b) * 9, math.sin(b) * 9, e * 5 + w))) for b in q] for e in (-1, 1)]); Z[:, 0] += 0.30 * edge[0]; Z[:, -1] += 0.30 * edge[1]
    B = h.V[(np.abs(h.V[:, 2]) < 6)]; bq, br = np.arctan2(B[:, 0], 0.8 - B[:, 1]), np.hypot(B[:, 0], B[:, 1] - 0.8); i0 = np.floor((bq + math.pi) / (2 * math.pi) * n).astype(int) % n; low_, high_ = Z[i0, 0], Z[i0, -1]; w_ = (B[:, 2] - low_) / (high_ - low_) * (m - 1); on = (w_ >= 0) & (w_ <= m - 1); i0, br = i0[on], br[on]; j0 = np.minimum(w_[on].astype(int), m - 2)
    for last in (False, False, True):  # every point of the bone lies under the cloth, by 0.2 cm at least; where it did not, the cloth rises in a wide, soft swell
        around = [((i0 + x) % n, j0 + y) for x in (0, 1) for y in (0, 1)]; gap = np.min([r[k] for k in around], 0) - br; up_ = np.zeros_like(r); [np.maximum.at(up_, k, np.clip(0.24 - gap, 0, None)) for k in around]
        if last: print(f"BLINDFOLD at least {gap.min():.2f} cm over the bone, 0.15 thick", flush=True)
        else: r = r + gaussian_filter(maximum_filter(up_, (n // 14, m // 2), mode=("wrap", "nearest")), (n / 60, m / 9), mode=("wrap", "nearest"))
    o = solid(np.stack([D[:, None, 0] * r, D[:, None, 1] * r + 0.8, Z], -1).reshape(-1, 3), [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)], paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.15; o.modifiers["t"].offset = -1; faded(o, 0.92, 0x8a8674, w); wear(f, h, o)
    if kit.fine:  # its edges fray
        rnd = np.random.default_rng(w); k = 420; i, e = rnd.integers(0, n, k), rnd.integers(0, 2, k); j = e * (m - 1); root = np.stack([D[i, 0] * r[i, j], D[i, 1] * r[i, j] + 0.8, Z[i, j]], 1); go = np.stack([D[i, 0] * 0.35, D[i, 1] * 0.35, e * 2.0 - 1], 1) + rnd.normal(0, 0.45, (k, 3)); u = np.linspace(0, 1, 7)[None, :, None]; wear(f, h, strands_object(root[:, None] + go[:, None] * u * (rnd.uniform(0.15, 1.0, k) ** 2)[:, None, None] * 0.8 + np.array((0, 0, -0.25)) * u ** 2, hair_paint(TEAM, tips=1.1), 0.030))
    b = V((0, 0.8 + r[0].mean() + 0.35, 2.4)); team = paint(TEAM); wear(f, h, [faded(x, 0.92, 0x8a8674, w) for x in (tube([b + V((-1.5, -0.35, 0.5)), b + V((-0.5, 0.25, 0.2)), b + V((0.6, 0.30, -0.3)), b + V((1.4, -0.3, -0.7))], [(0.45, 0.5), (0.75, 0.62), (0.70, 0.60), (0.45, 0.5)], team, seg=14, n=6), tube([b + V((1.3, -0.35, 0.6)), b + V((0.4, 0.55, 0.3)), b + V((-0.4, 0.55, -0.3)), b + V((-1.3, -0.3, -0.6))], [(0.4, 0.45), (0.62, 0.5), (0.62, 0.5), (0.4, 0.45)], team, seg=14, n=6))]); return (V(h.at) + b * h.size)


RIBS = [(0.074, 0.060), (0.104, 0.082), (0.124, 0.098), (0.136, 0.108), (0.143, 0.114), (0.146, 0.117), (0.145, 0.117), (0.139, 0.112), (0.127, 0.103), (0.110, 0.090)]


def ribcage(f, mat, missing=(), at=(0, 0, 0), size=1.0):
    """Ten pairs of ribs, a breastbone, collar bones and shoulder blades. Returns the parts, for the bone "chest"."""
    thick = 1.0 if kit.fine else 1.35; out = [tube([(0, -0.092, 1.405), (0, -0.108, 1.36), (0, -0.124, 1.24), (0, -0.122, 1.185)], [(0.024, 0.008), (0.018, 0.007), (0.021, 0.007), (0.006, 0.004)], mat, seg=12, n=6, side=(1, 0, 0))]
    for i, (a, b) in enumerate(RIBS):
        z0 = 1.408 - 0.0325 * i; drop = 0.030 + 0.0095 * i; end = 1.0 if i < 7 else (0.80, 0.70, 0.58)[i - 7]; goal = 1.385 - 0.031 * i if i < 7 else None
        for s in (-1, 1):
            if (i, s) in missing: end_ = 0.34
            else: end_ = end
            P = []
            for t in np.linspace(0, end_, 16):
                q = t * 2.95; z = z0 - drop * (1 - math.cos(q)) * 0.95; z = z + ((goal - z) * max(0, (t - 0.72) / 0.28) ** 1.3 if goal else 0); P.append((s * max(0.016, a * math.sin(q) ** 0.8 if q < 2.9 else 0.02), 0.018 + b * math.cos(q) * (1.0 if q < 1.6 else 1.06), z))
            out.append(tube(P, [(0.0100 * thick, 0.0052 * thick)] * 16, mat, seg=8, n=2, side=(0, 0, 1)))
    out += [o for x in (-1, 1) for o in [tube([(x * 0.018, -0.090, 1.408), (x * 0.085, -0.072, 1.420), (x * 0.150, -0.020, 1.412), (x * 0.202, 0.004, 1.402)], [0.0105 * thick, 0.0082 * thick, 0.0082 * thick, 0.0105 * thick], mat, seg=10, n=5)]]
    out.append(carved(blade_shape, "shoulder blades", (-24, -2, 112), (24, 16, 144), mat)); return out


def spine_(f, mat, z=(1.00, 1.46), n=17):
    """Vertebrae, each on the nearest of the bones of the back."""
    way = spline([(0, 0.055, 0.985), (0, 0.040, 1.06), (0, 0.060, 1.18), (0, 0.075, 1.30), (0, 0.055, 1.42), (0, 0.030, 1.50)], 40); Z = [p[2] for p in way]; B = f.rig.bones; cuts = (B["chest"][1][2], B["neck"][1][2]); k = 1.0 if kit.fine else 1.2
    for i, h in enumerate(np.linspace(0.995, 1.505, n)):
        p = V(way[int(np.argmin([abs(z_ - h) for z_ in Z]))]); r = float(np.interp(h, (1.0, 1.2, 1.5), (0.024, 0.019, 0.015))) * k; bone = "spine" if h < cuts[0] else "chest" if h < cuts[1] else "neck"
        f.on(bone, tube([p - V((0, 0, 0.010)), p + V((0, 0, 0.010))], [r, r * 0.95], mat, seg=12, n=2), tube([p + V((0, r * 0.6, 0)), p + V((0, r * 2.3, -0.016))], [r * 0.42, r * 0.28], mat, seg=6), tube([p + V((-r * 1.9, 0.008, 0)), p + V((r * 1.9, 0.008, 0))], [r * 0.30] * 2, mat, seg=6))


def skeleton(f, w=0, grip=(1.25, 1.25), curl=(None, None), feet="LR", ribs=True, missing=(), hands="LR", snug=1.0):
    """Every bone below the skull, each rigid on its own. `snug` below 1 draws the ribs in, so that they lie under a coat."""
    g, mat = f.rig, old_bone(w); J = lambda n: joint(f, n); k = 1.0 if kit.fine else 1.22; f.blood = None; move_ = V((0, 0, B_ if (B_ := g.bones["pelvis"][2][2] - 1.00) else 0)); hips_ = carved(hips_shape, "hips of the dead", (-20, -12, 78), (20, 14, 108), mat); snug < 1 and hips_.data.transform(Matrix.Translation((0, 0.02, 0)) @ Matrix.Diagonal((0.90, 0.90, 1, 1)) @ Matrix.Translation((0, -0.02, 0))); f.on("pelvis", place(hips_, move_)); spine_(f, mat)
    if ribs: cage = ribcage(f, mat, missing); f.on("chest", cage); c_ = V((0, 0.02, 0)); snug < 1 and [o.data.transform(Matrix.Translation(c_) @ Matrix.Diagonal((snug, snug, 1, 1)) @ Matrix.Translation(-c_)) for o in flat(cage)]
    for i, s in enumerate("RL"):
        x = 1 if s == "L" else -1; a, b, c = J(f"arm{s}"), J(f"fore{s}"), J(f"hand{s}"); f.on(f"arm{s}", shaft(a, a.lerp(b, 0.97), 0.0140 * k, mat, 1.15)); d = (c - b).normalized(); side = d.cross(V((0, 1, 0.3))).normalized() * 0.0135 * k
        f.on(f"fore{s}", tube([b - d * 0.012 + side, b.lerp(c, 0.12) + side * 1.1, b.lerp(c, 0.5) + side * 1.5, c - d * 0.015 + side * 0.7], [0.0135 * k, 0.0105 * k, 0.0075 * k, 0.0085 * k], mat, seg=10, n=5), tube([b + d * 0.02 - side, b.lerp(c, 0.12) - side * 0.9, b.lerp(c, 0.55) - side * 1.6, c - d * 0.010 - side * 0.8], [0.0100 * k, 0.0080 * k, 0.0078 * k, 0.0125 * k], mat, seg=10, n=5))
        if s in hands: f.on(f"hand{s}", hand(g, s, mat, grip[i], curl[i], thick=0.70, long=1.08))
        h, kn, an = J(f"thigh{s}"), J(f"shin{s}"), J(f"foot{s}"); top = h + V((x * 0.030, 0, -0.012)); f.on(f"thigh{s}", ball(h, 0.022 * k, mat), tube([h, top], [0.012 * k, 0.015 * k], mat, seg=10), shaft(top, h.lerp(kn, 0.97), 0.0165 * k, mat, 1.2)); f.on(f"shin{s}", ball(kn + V((0, -0.034, 0.004)), (0.021 * k, 0.012 * k, 0.023 * k), mat), shaft(h.lerp(kn, 1.02) + V((0, 0, -0.022)), an + V((0, 0, 0.004)), 0.0150 * k, mat, 1.1), tube([kn + V((x * 0.026, 0.012, -0.035)), kn.lerp(an, 0.5) + V((x * 0.024, 0.010, 0)), an + V((x * 0.022, 0.004, -0.006))], [0.0085 * k, 0.0058 * k, 0.0100 * k], mat, seg=8, n=5))
        if s in feet: o = carved(foot_shape, "foot of the dead", (-6, -17, -11), (6, 9, 3), mat, 0.3); q = math.degrees(math.atan2((g.bones[f"foot{s}"][2] - g.bones[f"foot{s}"][1])[0], 0.18)); o.data.transform(Matrix.Diagonal((-1 if s == "R" else 1, 1, 1, 1))); s == "R" and o.data.flip_normals(); f.on(f"foot{s}", place(o, an, (0, 0, q), an.z / 0.102))
    return mat


# ------------------------------------------------------------------ how they fall

#        where the middle of a bone comes to lie round the pelvis (x, y, z), and the way it points
HEAP = dict(pelvis=(0.02, 0.06, 0.075, 160), spine=(0.06, 0.16, 0.10, 120), chest=(-0.06, 0.12, 0.125, 200), neck=(0.17, 0.10, 0.06, 40), armL=(0.30, 0.10, 0.04, 70), deltL=(0.28, 0.13, 0.06, 80), foreL=(0.38, -0.12, 0.035, 20), handL=(0.44, -0.26, 0.035, -20), armR=(-0.30, 0.14, 0.04, 130), deltR=(-0.27, 0.16, 0.06, 120), foreR=(-0.38, -0.04, 0.035, 200), handR=(-0.40, -0.20, 0.05, 190),
            thighL=(0.13, -0.12, 0.055, 35), shinL=(0.26, -0.32, 0.035, 115), footL=(0.44, -0.44, 0.04, -30), thighR=(-0.15, -0.13, 0.065, 150), shinR=(-0.10, -0.36, 0.035, 10), footR=(-0.32, -0.42, 0.04, 210), shield=(0.34, 0.20, 0.10, 0), head=(0.12, -0.24, 0.115, -28), jaw=(0.02, -0.38, 0.03, -10))


def heaped(rig, out, u, table=HEAP, middle="pelvis", aside=(0, 0), spread=1.0, seed=0):
    """Nothing holds them together any more: each bone drops by its own weight, turns over once and lies where there is room."""
    B = rig.bones; mid = out[middle][1] * (1, 1, 0) + (*aside, 0); rnd = np.random.default_rng(seed + 3)
    for b, (x, y, z, yaw) in table.items():
        jit = rnd.normal(0, 1, 4)
        if b not in out or abs(np.linalg.det(out[b][0])) < 0.5: continue
        R0, p0 = out[b]; a = math.radians(yaw + 14 * jit[3]); goal = mid + np.array((x + 0.035 * jit[0], y + 0.035 * jit[1], z)) * spread; along = B[b][2] - B[b][1]; half = along / 2; lie = np.array((math.sin(a), -math.cos(a), 0.0))
        if b == "head": T, half = rig_.turn(-16, 16, yaw), np.array((0, -0.01, 0.13))
        elif b == "shield": T, half = rig_.swing(np.array((0, -1.0, 0)), np.array((-0.12, -0.34, 1.0))) @ rig_.turn(roll=24), np.array((0, -0.13, 0))
        elif b == "trunk": T, half = rig_.turn(0, 82, yaw), 0 * along
        elif b[:4] == "hand" and b[-1] in rig.holds: T = rig_.swing(rig.haft[b[-1]][0], lie + (0, 0, -0.04))  # what it held lies flat
        else: T = rig_.swing(along, lie)
        m0 = p0 + R0 @ half; k = min(1.0, u); way = Rotation.from_matrix(R0.T @ T).as_rotvec(); R1 = R0 @ Rotation.from_rotvec(way * min(1.0, k * 1.1) ** 0.9).as_matrix(); m = m0 + (goal - m0) * k; m[2] = max(goal[2], m0[2] - 1.9 * k * k); out[b] = (R1, m - R1 @ half)
    return out


class Loose:
    """For the rig of anyone made of bones: the control `off` lets go of them, 0 to 1. `piles`: each heap with the bone it lies under; `holds`: the hands that keep something long."""
    spread = 1.0; seed = 0; holds = ""; piles = ((HEAP, "pelvis", (0, 0)),)
    def solve(self, c):
        out = super().solve(c); u = c.get("off", (0, 0, 0))[0]
        if u > 0: [heaped(self, out, u, *pile, self.spread, self.seed) for pile in self.piles]
        return out


class Dead(Loose, Biped): pass


def dead(v, joints=None, skirt=(0.97, 0.60), rig=None, **k):
    w = "abcd".index(v); f = person(skirt=skirt, rig=rig or Dead({**R.HUMAN, **(joints or {})}), **k); f.w = f.rig.seed = w; return f, w


def crumble(f, guard, long="R"):
    """Struck; and then they remember that they are dead."""
    g = {**rig_.STAND, **guard}; f.rig.holds = long; blow = moves.hit(guard)
    def die(t): c = blow(min(1, t) * 0.45); return {**c, "off": (min(1.0, max(0.0, (t - 0.06) / 0.62)), 0, 0), "two": (0, 0, 0), "draw": (0, 0, 0) if g["draw"][0] > 0 else g["draw"]}
    f.moves["die"] = die; return f


def march_past(f, guard, march, attack, breath=1.2, long="R", **gait): f = settle(f, guard, march, attack, breath); f.moves["walk"] = moves.walk(march, **{**dict(stride=0.29, lift=0.15, sway=0.7, lean=3.0), **gait}); return crumble(f, guard, long)


# ------------------------------------------------------------------ the first eight

def old_shield(w=0, wide=0.25, tall=0.92, team=0.85):
    """Five boards of a tall shield, bent round the arm: some shorter than they were, the paint half gone. Middle at 0, facing -Y."""
    rnd = random.Random(w + 5); out = []; n = 5; bend = lambda x: 1.7 * x * x; q = tall / 2
    for i in range(n):
        x = (i - 2) * wide * 2 / n; b = wide / n * 0.965; top, low = (rnd.choice((0.0, 0.0, -0.05, -0.14)) if i in (0, 3, 4) else 0.0), (rnd.choice((0.0, 0.03, 0.10)) if i != 2 else 0.0); round_ = 0.07 * (abs(i - 2) / 2) ** 2; pts = [(x + b, -q + low + round_), (x + b * 0.2, -q + low + round_ * 0.8 + 0.012), (x - b, -q + low + round_), (x - b, q + top - round_), (x - b * 0.3, q + top - round_ + (0.02 if top else 0)), (x + b, q + top - round_ - (0.03 if top else 0))]
        o = plate(pts, 0.020, None, 0.003); [setattr(v.co, "y", v.co.y + bend(v.co.x)) for v in o.data.vertices]; P = np.array([v.co[:] for v in o.data.vertices]); store(o.data, "tint", np.tile(heads.linear(0x6a5236), (len(P), 1))); store(o.data, "mark", np.repeat((np.clip(team + 0.25 * np.array([noise.noise(V(p * 6)) for p in P]), 0, 1) * (P[:, 1] < bend(P[:, 0]) + 0.002))[:, None], 3, 1)); o.data.materials.clear(); o.data.materials.append(paint(0xffffff, kind="bone", tint=True, mark=True)); out.append(o)
    m = rust(); pale = paint(0xcfc2a0, kind="bone"); out += [tube([(x, bend(x) - 0.014, z) for x in np.linspace(-wide * 0.97, wide * 0.97, 9)], [(0.022, 0.005)] * 9, m, seg=8, n=2, side=(0, 0, 1)) for z in (0.27, -0.27)] + aim(dome(0.080, 0.062, m, 0.008), V((0, -0.012, 0)), (0, -1, 0)) + [ball((x, bend(x) - 0.020, z), 0.010, m) for x in (-0.2, -0.1, 0, 0.1, 0.2) for z in (0.27, -0.27)]
    out += [tube([(0.056 * math.cos(q_), bend(0.05) - 0.018, 0.155 + 0.056 * math.sin(q_)) for q_ in np.linspace(0, TAU, 20)], [(0.004, 0.010)] * 20, pale, seg=6, n=1, side=(0, 0, 1))]  # the ring of a king whose name is gone
    return out


def bone_soldiers(v):
    """The army of a king nobody remembers, still in step. Rusted helmets, and no lips to complain with."""
    f, w = dead(v); g = f.rig; m = rust(); skeleton(f, w, missing=((3, -1), (5, 1)) if w == 1 else ((6, -1),), snug=0.84); n = len(f.ties); coat(f, mail(0x6a5648), 0.70, 0.88, 3 + w, fold=0.5, rag=0.03); rotten(f, n, 0.20, 0.45, w)
    n = len(f.ties); f.skin(["pelvis", "spine"], *belt(0.975, 0.160, 0.128, leather(0x4a3322))); o, tie = flap(g, "front", (0.0, -0.140, 0.97), 0.085, 0.50, paint(TEAM), w); f.by(tie, moths(faded(o, 0.85, seed=w), 0.05, 0.4, w)); [f.on(f"shin{s}", tube([joint(f, f"shin{s}").lerp(joint(f, f"foot{s}"), t) + V((0, -0.006, 0)) for t in (0.10, 0.45, 0.86)], [0.050, 0.047, 0.036], m, seg=20, n=4, round_ends=False)) for s in ("LR", "L", "R", "LR")[w]]
    top, low = pauldron(g, "R", m, 1.0, 2); f.on("deltR", top); f.on("armR", low); h = skull(f, w, gape=(3, 7, 4, 10)[w]); wear(f, h, helm("spangen", m, dark_rust(), nasal=w % 2 == 0)); crest_ = [tube([(0, 0.9 + 10.6 * math.sin(q), 6.2 + 11.2 * math.cos(q)) for q in np.linspace(-0.95, 1.25, 14)], [(0.35, 1.5)] * 14, dark_rust(), seg=8, n=2, side=(0, 0, 1))]; wear(f, h, crest_)
    f.on("handR", held(g, "R", sword(0.60, 0.050, 0.070, metal=paint(0x9a8878, metal=True, rough=0.7), trim=patina()), 1.25, roll=90)); f.on("shield", place(old_shield(w), joint(f, "shield") + V((0, -0.115, 0.02)))); f.trail = blade_line(g, "R", 0.30, 0.68); f.thrusts = True
    guard = dict(STAND, hips=(0, 0, -10), spine=(2, 0, -6), head=(2, 4, 12), footL=(0.0, -0.10, 0), footR=(0, 0.10, 0), stepR=(0, 0, -16), handR=(-0.44, -0.18, 1.08), haftR=(-0.62, 0.10, 0.85), handL=(0.20, -0.32, 1.10), shield=(0.10, -1, 0.0)); march = dict(guard, hips=(0, 0, 0), spine=(0, 0, 0), head=(0, 0, 0), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0)); return march_past(f, guard, march, moves.amend(moves.thrust(guard), {1: dict(handR=(-0.50, -0.10, 1.08), haftR=(-0.12, -1, 0.30), elbowR=(-1, 0.6, -0.6)), 2: dict(handR=(-0.52, -0.02, 1.14), haftR=(-0.06, -1, 0.20), elbowR=(-1, 0.8, -0.5)), 3: dict(handR=(-0.46, -0.20, 1.20), haftR=(-0.10, -1, 0.16), elbowR=(-1, 0.7, -0.4)), 6: dict(handR=(-0.48, -0.16, 1.14), haftR=(-0.16, -0.95, 0.40), elbowR=(-1, 0.6, -0.5))}), long="R")


GREY = dict(blush=0.0, grime=0.7, lid=0.30, lip=0x5a4a4a, eye=1.06, fat=-0.25, cheek=1.10, age=0.6)


def umbrella(open_=True):
    """Somebody's good umbrella, a rib or two through the cloth. The handle is at 0."""
    st, cane = silver(), paint(0x8a6236, kind="leather", grain=0.5); out = [tube([(0, 0, -0.10), (0, 0, 0.30), (0, 0, 0.86)], [0.0105] * 3, cane, seg=10), tube([(0, 0, -0.10), (0, 0, -0.16), (0.035, 0, -0.195), (0.070, 0, -0.165), (0.068, 0, -0.140)], [0.014] * 5, cane, seg=10, n=6), tube([(0, 0, 0.86), (0, 0, 0.98)], [0.008, 0.003], st, seg=8)]
    if not open_: return out + [lathe([(0.012, 0.90), (0.030, 0.74), (0.044, 0.50), (0.036, 0.34), (0.026, 0.30)], paint(TEAM), 40, wobble=lambda q, t: 1 + 0.16 * math.sin(8 * q + 5 * t)), tube([(0.044 * math.cos(q), 0.044 * math.sin(q), 0.52) for q in np.linspace(0, TAU, 20)], [(0.010, 0.004)] * 20, leather(0x2a2020), seg=6, n=1, side=(0, 0, 1))]
    n, m = 8, 12; R_, H = 0.50, 0.24; at = lambda q, t: (lambda sag: V((R_ * t * math.cos(q) * sag, R_ * t * math.sin(q) * sag, 0.86 - H * t ** 2.1 + 0.030 * t * t * abs(math.sin(q * n / 2)))))(1 - 0.10 * t * abs(math.sin(q * n / 2))); K = 64
    P = [at(TAU * j / K, t) for t in np.linspace(0.02, 1, m) for j in range(K)]; F_ = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(m - 1) for j in range(K) if not (i > 5 and 43 <= j <= 46) and not (i > 8 and 12 <= j <= 15)]; o = mesh(P, F_, paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.005; out.append(o)
    return out + [tube([at(TAU * i / n, t) - V((0, 0, 0.006)) for t in np.linspace(0.02, 1.05, 9)], [0.0035] * 9, st, seg=6, n=2) for i in range(n)] + [tube([(0, 0, 0.50), at(TAU * i / n, 0.5) - V((0, 0, 0.008))], [0.0035] * 2, st, seg=6) for i in range(n)]


def railing(length=0.92):
    """A bar of the churchyard fence with its iron spearhead."""
    m = dark_rust(); return [tube([(0, 0, -0.26), (0, 0, length * 0.72)], [0.0135] * 2, m, seg=8), tube([(0, 0, length * 0.68), (0, 0, length * 0.76), (0, 0, length * 0.86), (0, 0, length)], [(0.012, 0.012), (0.040, 0.012), (0.026, 0.009), (0.002, 0.002)], m, seg=10, n=5, side=(1, 0, 0)), *[tube([(0, 0, length * 0.66), (x * 0.040, 0, length * 0.70), (x * 0.052, 0, length * 0.64)], [0.009, 0.008, 0.004], m, seg=8, n=5) for x in (-1, 1)], ball((0, 0, length * 0.64), (0.022, 0.022, 0.014), m)]


def lurch(guard, umbrella_):
    """No blow anyone has practised: the arm drifts up, the whole body falls after it, and what it holds comes along."""
    side = lambda y, z, *h: dict(handL=(0.58, y, z), haftL=h or (0.72, 0.12, 0.72)) if umbrella_ else {}; reach = {} if umbrella_ else dict(handL=(0.26, -0.56, 1.30))
    return moves.keys(guard, (0, {}), (1 / 8, dict(root=(0.04, 0.05, -0.04), hips=(-2, 7, -8), spine=(2, 8, -14), head=(12, -24, 6), handR=(-0.48, -0.04, 1.08), haftR=(-0.40, 0.50, 0.80), **side(-0.08, 1.08))), (2 / 8, dict(root=(0.06, 0.10, -0.05), hips=(-5, 9, -10), spine=(-7, 11, -22), head=(16, -28, 10), handR=(-0.50, 0.10, 1.30), haftR=(-0.45, 0.65, 0.60), **side(0.02, 1.04, 0.62, 0.40, 0.68))),
        (3 / 8, dict(root=(0.02, -0.06, -0.03), hips=(6, 4, -2), spine=(8, 5, -10), head=(4, -20, 2), handR=(-0.60, -0.14, 1.34), haftR=(-0.90, 0.05, 0.45), footL=("+", 0, -0.16, 0.04), **side(-0.12, 1.20))), (4 / 8, dict(root=(0, -0.28, -0.14), hips=(18, -4, 8), spine=(26, -6, 16), head=(-18, -14, -8), handR=(-0.28, -0.54, 1.22), haftR=(-0.40, -1, 0.15), footL=("+", 0, -0.34, 0), footR=("+", 0, -0.04, 0.05), stepR=(28, 0, -38), **side(-0.26, 1.22), **reach)),
        (5 / 8, dict(root=(0, -0.32, -0.20), hips=(24, -6, 14), spine=(34, -8, 24), head=(-24, -10, -14), handR=(0.0, -0.50, 0.98), haftR=(0.45, -0.95, -0.20), footL=("+", 0, -0.34, 0), footR=("+", 0, -0.04, 0.06), stepR=(32, 0, -38), **side(-0.24, 1.20), **reach)), (6 / 8, dict(root=(0, -0.18, -0.13), hips=(14, 0, 4), spine=(26, 2, 8), handR=(-0.18, -0.42, 0.94), haftR=(0.15, -1, -0.15), footL=("+", 0, -0.18, 0.02), **side(-0.16, 1.16))), (7 / 8, dict(root=("+", 0, -0.05, -0.04), spine=("+", 6, 0, 0), **side(-0.18, 1.16, 0.45, 0.10, 0.88))), (1, {}))


def shamblers(v):
    """They got up as they were buried: Sunday clothes, one shoe, somebody's good umbrella."""
    w = "abcd".index(v); lady = w in (1, 3); f = person(R.HUMAN, (0.98, 0.16) if lady else (0.97, 0.52)); f.w = w; f.blood = 0x2a1a14; g = f.rig; team = paint(TEAM); flesh_ = (0x8a8f78, 0x9a9684, 0x7c8474, 0x8c8a7c)[w]; black = paint((0x35302c, 0x5a5348, 0x3f3a32, 0x4a4238)[w])
    legs = paint((0x4a443c, 0xa39a84, 0x54493c, 0xa39a84)[w])
    for s in "LR":
        hip, knee, ankle = (joint(f, n + s) for n in ("thigh", "shin", "foot")); f.skin([f"thigh{s}", f"shin{s}"], rumple(tube([hip + V((0, 0, 0.05)), hip.lerp(knee, 0.55), knee, knee.lerp(ankle, 0.45), knee.lerp(ankle, 0.93 if s == "L" else 0.62)], [0.088, 0.074, 0.062, 0.058, 0.050], legs, seg=40, n=16), (hip, knee, ankle), 0.009, 1.0))
        shod = s == "L"; b, under = boots(g, s, leather(0x2c211c) if shod else paint(flesh_, kind="skin", grain=0.6), 1.0 if shod else 0.86, 6 if shod else 14); f.skin([f"shin{s}", f"foot{s}"], b, sharp=8); f.on(f"foot{s}", under) if shod else keep(under, 0); shod or f.on("footR", [ball(ankle + V((x * 0.011 - 0.005, -0.150 + abs(x) * 0.006, -0.082)), (0.0085, 0.018, 0.011), paint(flesh_, kind="skin")) for x in (-2.4, -1, 0.2, 1.4, 2.5)])
    n = len(f.ties)
    if lady:
        coat(f, black, 0.90, 0.92, 4 + w); K = lambda z: (max(0, 0.98 - z) / 0.82) ** 0.75; f.by(skirt_weights(g, 0.98, 0.16), draped([(z, 0.160 + 0.155 * K(z), 0.128 + 0.150 * K(z), 0.02 + 0.03 * K(z), 0.5 + 1.6 * K(z)) for z in (0.985, 0.85, 0.65, 0.40, 0.20)], team, 170, 6 + w, 0.032, 10, rag=0.05)); rotten(f, n, 0.04, 0.55, w); f.skin(["pelvis", "spine"], tube([(0.168 * math.cos(q), 0.02 + 0.136 * math.sin(q), 0.990) for q in np.linspace(0, TAU, 40)], [(0.030, 0.010)] * 40, linen(w), seg=8, n=1, side=(0, 0, 1))); f.skin(["chest", "neck"], frill((0, 0.012, 1.445), (0, 0, 1), 0.078, 0.120, 0.030, linen(2), 12, w))
    else: long_coat(f, black, 0.56, 0.96, 4 + w, slit=1.0, out=0.085, lining=paint(0x4a4038)); rotten(f, n, 0.03, 0.5, w); waistcoat(f, team, 0.095); buttons(f, (0.0,), (1.05, 1.30), 5, brass()); f.skin(["chest", "neck"], kerchief(linen(2), w, 0.106))
    sleeves(f, black, 0.86, skin=flesh_, to=0.92, grip=(1.25, 1.1)); hue = (0x3a2e26, 0x8a7a64, 0x9a968c, 0x2a2320)[w]
    look = (dict(long=1.08, wide=0.93, nose=1.1, hook=0.6, frown=0.4, jaw=0.86 if kit.fine else 0.98), dict(her=1.0, jaw=0.84, chin=0.86, brow=0.70, nose=0.80, snub=0.4, lips=1.1, wide=0.95, age=0.35), dict(age=1.0, nose=1.2, snub=0.4, jaw=1.06, wide=1.04, frown=0.7), dict(her=1.0, jaw=0.92, chin=0.94, brow=0.8, nose=0.95, hook=0.5, long=1.05, wide=0.94, age=0.9))[w]
    if lady and kit.fine: look = {**look, **dict(jaw=0.79, chin=0.70, brow=0.58, nose=0.72, hook=0.0, fill=1.0, eye=1.14, lid=0.33, low=0.25, slant=0.2, lips=1.25, lip=0x8a605c, cheek=1.04, neck=0.84, frown=0.0, age=0.10 if w == 1 else 0.7, grime=0.25)}
    h = Head(heads.face(**{**GREY, **look, "skin": flesh_, "scalp": hue, "iris": (0xc8ccc0, 0xb8c0bc, 0xd0ccb8, 0xc0c4c4)[w]}), head_at(f), rough=0.12 if lady and kit.fine else 0.5); h.brows(hue, 0.7); h.lashes(); h.shaved(); f.on("head", h.parts)
    if lady: lank(f, h, hue, -12.5, 1, w) if kit.fine else tresses(f, h, hue, 0.26, w, 0.9); wear(f, h, [ball((8.6 * math.sin(q), 1.0 - 9.0 * math.cos(q), 6.6 + 1.6 * math.cos(q)), (1.5, 1.3, 1.4), paint((0xd8cfc0, 0x8a6a72, 0xb8a888)[i % 3], kind="skin")) for i, q in enumerate(np.linspace(0, TAU, 15)[:-1])] if not kit.fine else [blossoms([(8.9 * math.sin(q), 1.0 - 9.4 * math.cos(q), 6.7 + 1.6 * math.cos(q)) for q in Q_], [(math.sin(q), -math.cos(q), 0.35) for q in Q_], paint(c), w + i, 1.75, 0xa89058) for i, c in enumerate((0xcfc6b4, 0x8f6c76, 0xb09c78)) for Q_ in [np.linspace(0, TAU, 25)[i:-1:3]]], [ball((8.9 * math.sin(q), 1.0 - 9.3 * math.cos(q), 6.0 + 1.6 * math.cos(q)), (1.6, 0.8, 0.7), paint(0x59603c)) for q in np.linspace(0.2, TAU + 0.2, 15)[:-1]])  # the wreath she was buried with
    elif kit.fine: lank(f, h, hue, (-7, 0, -9, -6)[w], (0.86, 1, 0.66, 0.8)[w], w)
    else: f.on("head", h.hair(hue, 5.5, count=9000 if w == 2 else 15000, lift=0.30, curl=0.15, clump=0.8, seed=w))
    if w % 2 == 0: f.on("handL", held(g, "L", umbrella(True), 1.1)); f.on("handR", held(g, "R", railing(), 1.25));
    else: f.on("handR", held(g, "R", umbrella(False), 1.25)); f.on("handL", held(g, "L", [tube([(0, 0, -0.10), (0, 0, 0.16)], [0.006] * 2, paint(0x59603c), seg=6), *blossoms([(0.03 * math.cos(q), 0.03 * math.sin(q), 0.17 + 0.02 * i % 0.03) for i, q in enumerate(np.linspace(0, 5, 6))], [(math.cos(q), math.sin(q), 1.2) for q in np.linspace(0, 5, 6)], paint(0xd8cfc0), w, 0.034)], 1.1))
    guard = dict(STAND, root=(0.02, 0, -0.03), hips=(4, 5, -8), spine=(12, 8, -8), head=(4, -20, 14), footL=(0.02, -0.12, 0), footR=(-0.03, 0.14, 0), stepR=(0, 0, -38), handR=(-0.46, -0.30, 1.02), haftR=(-0.15, 0.32, 1), handL=(0.40, -0.26, 1.16) if w % 2 == 0 else (0.34, -0.40, 1.12), haftL=(0.18, 0.10, 1), elbowL=(1, 0.3, -0.6)); march = dict(guard, hips=(6, 0, 0), spine=(14, 4, 0), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, -20)); f = settle(f, guard, march, lurch(guard, w % 2 == 0), 1.0)
    if w % 2 == 0: out = dict(handL=(0.58, 0.02, 1.14), haftL=(0.80, 0.25, 0.60)); flat_ = dict(handL=(0.62, 0.10, 1.06), haftL=(1, -0.55, 0.15)); f.moves["hit"] = moves.amend(f.moves["hit"], {0: out, 1: out, 2: out}, 3); f.moves["die"] = moves.amend(f.moves["die"], {0: out, 1: out, 2: out, 3: dict(out, haftL=(0.9, -0.2, 0.4)), 4: flat_, 5: flat_, 6: flat_}, 6)  # the umbrella comes to lie on its rim
    f.moves["walk"] = moves.walk(march, 0.31, 0.07, sway=3.2, bounce=0.034, lean=9, arms=0.05); return f


def round_bronze(r=0.33):
    """A chief's shield: rings of small bosses round a great one, green from the ground, gold where a thumb has rubbed it. Facing -Y."""
    p, gd = patina(), paint(0xa8843e, metal=True, rough=0.5); y = lambda k: -0.075 * (1 - k * k); ring = lambda k, m, th, e=0.0: tube([(r * k * math.cos(q), y(k) - e, r * k * math.sin(q)) for q in np.linspace(0, TAU, 60)], [th] * 60, m, seg=8, n=1)
    n = 60; face = mesh([V((r * k * math.cos(q), y(k), r * k * math.sin(q))) for k in np.linspace(0.02, 1, 9) for q in np.linspace(0, TAU, n, endpoint=False)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(8) for j in range(n)], p); face.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    team = mesh([V((r * k * math.cos(q), y(k) - 0.009, r * k * math.sin(q))) for k in (0.47, 0.60, 0.74) for q in np.linspace(0, TAU, n, endpoint=False)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)], paint(TEAM, kind="bone")); team.modifiers.new("t", "SOLIDIFY").thickness = 0.004
    return [face, team, ring(1.0, gd, 0.013), ring(0.78, gd, 0.007, 0.006), ring(0.43, gd, 0.007, 0.006), *aim(dome(0.095, 0.070, p, 0.009), V((0, y(0) - 0.002, 0)), (0, -1, 0)), ball((0, y(0) - 0.078, 0), 0.016, gd)] + [ball((r * k * math.cos(q), y(k) - 0.008, r * k * math.sin(q)), 0.013, gd) for k, m in ((0.89, 18), (0.605, 8)) for q in np.linspace(0, TAU, m, endpoint=False)]


def moon_axe(length=1.05):
    """A bronze axe with the edge of a half moon, on ash."""
    p, gd = patina(), paint(0xc6a45a, metal=True, rough=0.42); z = 0.66 * length; return [tube([(0, 0, -0.36 * length), (0.004, 0, 0.1), (0, 0, 0.74 * length)], [0.019, 0.017, 0.020], paint(0xa07e52, kind="leather", grain=0.7), seg=12), plate([(0.0, z + 0.035), (0.10, z + 0.050), (0.175, z + 0.150), (0.225, z + 0.06), (0.240, z - 0.02), (0.222, z - 0.11), (0.170, z - 0.19), (0.095, z - 0.065), (0.0, z - 0.040)], 0.010, p, 0.003), tube([(0.172, 0, z + 0.150), (0.226, 0, z + 0.06), (0.242, 0, z - 0.02), (0.224, 0, z - 0.11), (0.168, 0, z - 0.19)], [(0.014, 0.0045)] * 5, gd, seg=8, n=4, side=(1, 0, 0)), box((0.062, 0.042, 0.090), (0, 0, z), p, 0.010), tube([(-0.030, 0, z), (-0.075, 0, z + 0.004)], [0.017, 0.012], gd, seg=10)] + [tube([(0.021 * math.cos(q), 0.021 * math.sin(q), z - 0.10 - 0.016 * i) for q in np.linspace(0, TAU, 14)], [0.0065] * 14, gd, seg=6, n=1) for i in range(5)]


def boar_helm():
    """Bronze, with a ridge for a crest and two horns, as they are dug up once in a hundred years."""
    p, gd = patina(), paint(0xb8923e, metal=True, rough=0.48); parts = helm("spangen", p, gd, rim=3.0); horns = [tube([(x * 7.6, 0.4, 9.0), (x * 12.4, -0.6, 11.0), (x * 15.0, -2.0, 15.6), (x * 13.6, -3.6, 20.6)], [1.7, 1.45, 1.0, 0.30], p, seg=14, n=6) for x in (-1, 1)]
    return parts + horns + [ball((x * 7.8, 0.4, 9.0), (1.2, 2.3, 2.3), gd) for x in (-1, 1)] + [ball((x * 13.5, -3.7, 20.8), 0.75, gd) for x in (-1, 1)]


def barrow_guard(v):
    """Chiefs from the burial mounds, in green bronze and gold collars, with shields that went into the earth with them."""
    f, w = dead(v, build=(1.10, 1.08, 0.0)); f.size = 1.10; g = f.rig; p, gd = patina(), old_gold(); skeleton(f, w + 1, snug=0.86); n = len(f.ties); coat(f, paint((0x6a5a40, 0x5c4c3a, 0x73644a, 0x584a40)[w]), 0.62, 0.96, 5 + w, rag=0.04, edge=paint(0x9a7c4a))
    if kit.fine: whole = f.under.copy(); whole.data = whole.data.copy(); bpy.context.scene.collection.objects.link(whole); whole.hide_render = True  # the bronze is fitted over the coat as it was before the moths: over a hole it would fall in
    rotten(f, n, 0.03, 0.4, w)
    if kit.fine: f.under = whole
    y = on_front(f); f.skin(["spine", "chest"], over(f, draped([(1.02, 0.176, 0.146, 0.02, 0), (1.10, 0.190, 0.156, 0.02, 0), (1.22, 0.214, 0.172, 0.012, 0), (1.34, 0.206, 0.150, 0.012, 0), (1.405, 0.160, 0.122, 0.016, 0)], p, 120, w, 0.0, 6, 0.012), 0.012)); f.skin(["pelvis", "spine"], *belt(0.985, 0.182, 0.150, leather(0x4a3322))); f.on("pelvis", ball((0, -0.150, 0.985), (0.052, 0.014, 0.052), gd), ball((0, -0.164, 0.985), (0.018, 0.012, 0.018), p))
    f.skin(["chest"], [tube([((a + 0.012) * math.sin(q), 0.008 - (a - 0.004) * math.cos(q), 1.440 - 0.030 * i - (0.030 + 0.016 * i) * math.cos(q)) for q in np.linspace(0, TAU, 50)], [(0.0165, 0.007)] * 50, gd, seg=10, n=1, side=(0, 0, 1)) for i, a in enumerate((0.112, 0.138, 0.164))])  # the gold collar, three crescents
    [f.on(f"fore{s}", [tube([joint(f, f"fore{s}").lerp(joint(f, f"hand{s}"), t + e) for e in (0.0, 0.06)], [0.044, 0.042], gd, seg=20) for t in (0.50, 0.62, 0.74)]) for s in "LR"]; [f.on(f"shin{s}", tube([joint(f, f"shin{s}").lerp(joint(f, f"foot{s}"), t) + V((0, -0.006, 0)) for t in (0.08, 0.45, 0.88)], [0.054, 0.052, 0.038], p, seg=20, n=4, round_ends=False)) for s in "LR"]
    n = len(f.ties); cape(f, paint(TEAM), 0.34, 0.30, 3 + w); faded(f.ties[n][0], 0.88, seed=w); moths(f.ties[n][0], 0.02, 0.5, w)
    if kit.fine: [bpy.data.objects.remove(x) for x, *_ in f.ties[n + 1:]]; del f.ties[n + 1:]  # the band over the chest comes through the bronze
    h = skull(f, w + 1, gape=(9, 11, 8, 10)[w], eyes=0xffd890); wear(f, h, boar_helm()); bone_beard(f, h, (0x9a5a30, 0x8a8478, 0x6a4a30, 0xb09060)[w], (1, 0, 2, 0)[w], (19.5, 17.5, 17.0, 18.0)[w], 15.6, w)
    f.on("handR", held(g, "R", moon_axe(), 1.25, roll=90)); f.on("shield", place(round_bronze(), joint(f, "shield") + V((0, -0.115, 0.0)))); f.trail = blade_line(g, "R", 0.55, 0.80); guard = dict(STAND, root=(0, 0, -0.03), hips=(0, 0, -14), spine=(3, 0, -6), head=(0, 0, 14), footL=(0.05, -0.16, 0), footR=(-0.06, 0.15, 0), stepR=(0, 0, -30), handR=(-0.48, -0.20, 1.12), haftR=(-0.44, 0.10, 1), handL=(0.24, -0.34, 1.10), shield=(0.12, -1, 0.05)); march = dict(guard, hips=(0, 0, -4), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0)); return march_past(f, guard, march, moves.cleave(guard, 0.9), sway=1.3, lean=5.0)


GHOUL = dict(hip=(0.105, 0.10, 0.80), spine=(0, 0.10, 0.90), chest=(0, 0.06, 1.08), neck=(0, -0.02, 1.38), head=(0, -0.06, 1.46), shoulder=(0.205, 0.02, 1.32), elbow=(0.40, 0.06, 0.98), wrist=(0.52, -0.06, 0.66), knee=(0.145, -0.05, 0.47), ankle=(0.150, 0.08, 0.095), toe=(0.175, -0.12, 0.03))


def gaunt(P, J, belly=1.0):
    """A starved body, in centimetres: ribs, knobs of the spine, hollow flanks."""
    M = mirror(P); j = {n: np.array(v) * 100 for n, v in J.items()}; h, sp, c, n, s, e, w, k, a, t = (j[x] for x in ("hip", "spine", "chest", "neck", "shoulder", "elbow", "wrist", "knee", "ankle", "toe")); x, y, z = P.T
    d = pool(egg(M, (0, c[1] + 0.5, c[2] + 10), (14.2, 11.2, 17.5)), egg(M, (0, sp[1] + 1.5, sp[2] + 4), (9.0, 7.0, 13)), egg(M, (0, h[1], h[2] + 2), (12.5, 9.0, 9.5)), k=6); d = melt(d, egg(M, (0, sp[1] - 5.0, sp[2] - 1), (7.5, 5.6, 7.0)), 4)
    d = melt(d, limb(M, [(0, c[1] + 1, c[2] + 24), n, n + (0, -3, 8)], (7.0, 5.2, 4.9)), 4); d = melt(d, limb(M, [(4, n[1] + 2.0, n[2] - 2), s + (-2, 1, 1), s + (1, 0, -1)], (4.0, 4.6, 5.6)), 4)
    ribs = 0.62 * np.cos((z - np.abs(x) * 0.35 + (y - c[1]) * 0.25) * TAU / 4.3) * np.exp(-((z - c[2] - 8) / 11) ** 2) * (np.abs(x) > 2.0) * (np.abs(x) < 15); d = d - ribs * 0.8; d = d - 1.1 * np.exp(-(x / 1.5) ** 2) * (0.5 + 0.5 * np.cos(z * TAU / 4.4)) * (y > sp[1] + 2)
    d = melt(d, egg(M, (6.5, c[1] + 10.5, c[2] + 14), (5.6, 2.6, 9), (8, -12, 0)), 2.0)
    arm = pool(limb(M, [s, s + (e - s) * 0.4 + (0, 0.6, 0), e], (5.4, 4.0, 3.2)), limb(M, [e, e + (w - e) * 0.3, w], (3.5, 3.8, 2.4)), egg(M, e + (0.3, 1.0, 0), (3.1, 3.4, 3.6)), k=1.6); d = melt(d, arm, 3.5)
    leg = pool(limb(M, [h + (0.5, 0, 0), (h + k) / 2 + (0.5, 0.5, 2), k], (8.2, 6.2, 4.6)), egg(M, k + (0, -1.0, 0), (4.4, 4.6, 5.0)), limb(M, [k, k + (a - k) * 0.35 + (0, 2.0, 0), a], (4.2, 4.6, 2.9)), k=2); foot = pool(limb(M, [a, a + (0.6, -7, -4), (t[0], t[1] - 3, 2.6)], (3.2, 3.2, 2.4)), egg(M, a + (0, 3.6, -5.2), (2.7, 3.2, 3.2)), *[limb(M, [(t[0] + q * 0.7, t[1] - 2, 2.4), (t[0] + q, t[1] - 7.5 + abs(q) * 0.6, 1.6)], (1.5, 1.1)) for q in (-3.0, -1.0, 0.9, 2.7)], k=1.4); return melt(d, melt(leg, np.maximum(foot, 0.4 - M[:, 2]), 2.0), 4.0)


def earthy(P, hue):
    """Skin that has not been washed since the funeral: bruised in the hollows, livid along the back, earth up to the elbows and knees."""
    x, y, z = P.T; to = lambda C, hex, k: C + (np.array(heads.linear(hex)) - C) * np.clip(k, 0, 1)[:, None]; n = np.sin(P @ (0.31, 0.17, 0.23)) * np.sin(P @ (-0.19, 0.29, 0.13)) + 0.5 * np.sin(P @ (0.83, 0.61, -0.72)) * np.sin(P @ (0.55, -0.91, 0.47)); C = np.tile(heads.linear(hue), (len(P), 1)) * (1 + 0.16 * n)[:, None]
    C = to(C, 0x6f7480, 0.35 + 0.35 * n + 0.03 * (y - 6)); C = to(C, 0x6a4a48, 0.55 * (np.cos((z - np.abs(x) * 0.35 + (y - 6) * 0.25) * TAU / 4.3) < -0.2) * np.exp(-((z - 116) / 11) ** 2) * (np.abs(x) < 15) + 0.4 * np.clip(-n - 0.35, 0, 1)); return to(C, 0x3c3024, (np.where(np.abs(x) > 34, 100, 46) - z) / 40 * (0.75 + 0.5 * n))


def ghouls(v):
    """Long arms, pale backs, always hungry. They run on all fours and tidy up after battles."""
    w = "abcd".index(v); f = person(GHOUL, (0.90, 0.52), build=(0.86, 0.86, 0.04)); f.w = w; f.blood = 0x3a1a16; g = f.rig; g.fat.update(pelvis=1.8, spine=1.8, chest=2.2, neck=1.1); hue = (0xb8b0a2, 0xa8a49a, 0xc2b6a4, 0xa39c8e)[w]; skin = paint(hue, kind="skin", rough=0.62, grain=0.55); claw = paint(0x4a3e30, kind="bone", rough=0.4)
    bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "foot")]; V_, F_, C_ = clay.sculpt(lambda P: gaunt(P, GHOUL), (-62, -34, 0), (62, 34, 152), 0.8 if kit.fine else 1.45, ("ghoul4", w), lambda P: earthy(P, hue)); f.skin(bones, solid(V_ * 0.01, F_, paint(0xffffff, kind="skin", rough=0.66, grain=0.6, tint=True), tint=C_))
    for s in "LR":
        f.on(f"hand{s}", hand(g, s, None, 1.3, (18, 26, 22), size=1.28, thick=0.86, long=1.30, spread=1.3, hex=(0x9c9184, 0x90897c, 0xa29888, 0x8c8476)[w] if kit.fine else 0x7d7262)); m = axes(g, s) @ Matrix.Scale(HAND * 1.28, 4)
        for pts, _ in heads.finger_lines(1.3, (18, 26, 22), 1.3, 1.30): a, b = V(pts[-2]), V(pts[-1]); d = (b - a).normalized(); o = tube([b - d * 0.4, b + d * 1.1, b + d * 2.6 + V((0, -0.8, 0))], [0.62, 0.42, 0.05], claw, seg=8, n=3); o.data.transform(m); f.on(f"hand{s}", o)
        t = V(g.bones[f"foot{s}"][2]); x = 1 if s == "L" else -1; f.on(f"foot{s}", [spike(t + V((q * 0.01 * x, -0.082 + abs(q) * 0.006, -0.012)), (0, -1, -0.35), 0.028, 0.0075, claw) for q in (-3.0, -1.0, 0.9, 2.7)])
    team = paint(TEAM); f.skin(["chest", "neck"], [place(o, (0, -0.02, -0.085)) for o in [*kerchief(team, w, 0.118)]]); f.skin(["pelvis", "spine"], tube([(0.128 * math.cos(q), 0.095 + 0.100 * math.sin(q), 0.885 + 0.014 * math.sin(2 * q + w)) for q in np.linspace(0, TAU, 40)], [(0.036 + 0.006 * math.sin(3 * i), 0.012) for i in range(40)], team, seg=10, n=1, side=(0, 0, 1)))
    for name, y, wd, low in (("flapF", -0.010, 0.115, 0.46), ("flapB", 0.200, 0.160, 0.34)): o, tie = flap(g, name, (0, y, 0.89), wd, low, team, len(name) + w, rag=0.08); f.by(tie, moths(o, 0.05, 0.45, w))
    o = scarf(f, team, (0.070, 0.066), 1.405, w, 0.85, 0.0)  # a burial cloth round the neck, for a napkin
    look = (dict(jaw=1.06, long=1.05, wide=0.98), dict(jaw=0.96, wide=1.05, long=0.97, nose=0.60), dict(jaw=1.12, age=1.0, wide=1.02), dict(jaw=0.98, long=1.08, wide=0.94))[w]; h = Head(heads.face(**{**dict(skin=hue, age=0.75, frown=0.9, blush=0.0, grime=0.55, lip=0x6a4844, lid=0.10, eye=1.22, iris=0xd8c060, nose=0.66, snub=1.0, fat=-0.55, cheek=1.18, brow=1.15, chin=0.90, ears="point", ear=1.25, mouth=0.55, snarl=0.35, scalp=hue), **look}), joint(f, "head") + V((0, -0.035, 0.105)), 0.0135, rough=0.4); teeth(h, 0.55, w, 1.7, 0xc4b48c); f.on("head", h.parts)
    if kit.fine: P = np.empty(len(h.V) * 3, np.float32); vs = h.skin.data.vertices; vs.foreach_get("co", P); P = P.reshape(-1, 3); k = np.clip((-10.5 - h.V[:, 2]) / 3.5, 0, 1); c = P[k > 0].mean(0); P[:, :2] += (c - P)[:, :2] * 0.5 * k[:, None]; vs.foreach_set("co", P.ravel())  # the end of its neck stays inside the scarf
    if w in (1, 3) and kit.fine: lank(f, h, 0x6a6458, -10, 0.30, w)
    elif w in (1, 3): f.on("head", h.hair(0x6a6458, 9.0, count=1600, back=(0, 1, -0.8), sides=(0.5, -1), lift=0.10, clump=0.8, seed=w))
    guard = dict(STAND, root=(0, 0.10, -0.24), hips=(48, 0, -8), spine=(22, 0, -6), head=(-58, 0, 12), footL=(0.05, -0.10, 0), footR=(-0.05, 0.12, 0), stepL=(0, 0, 14), stepR=(10, 0, -16), kneeL=(0.6, -1, 0), kneeR=(-0.6, -1, 0), handR=(-0.40, -0.78, 1.26), haftR=(0.9, -0.25, 0.15), elbowR=(-1, 0.6, 0.4), handL=(0.40, -0.72, 1.22), haftL=(-0.9, -0.25, 0.15), elbowL=(1, 0.6, 0.4)); f = settle(f, guard, guard, None, 1.5)
    def run(t):
        a = TAU * t; b = lambda p: math.sin(a + p); up = lambda p: max(0.0, math.cos(a + p)); hind = lambda p: (0, -0.30 * b(p), 0.16 * up(p)); return moves.shift(dict(guard), root=(0, 0, 0.05 * math.cos(a - 0.6)), hips=(9 * b(1.2), 0, 5), spine=(-12 * b(1.2), 0, 4), head=(3 * b(1.0), 0, -4)) | dict(footL=tuple(x + y for x, y in zip((0.02, 0, 0), hind(0.0))), footR=tuple(x + y for x, y in zip((-0.02, 0, 0), hind(0.7))), stepL=(26 * up(0.6), 0, 6), stepR=(26 * up(1.3), 0, -6), handR=(-0.32, -0.82 - 0.24 * b(3.4), 1.22 + 0.20 * up(3.4)), handL=(0.32, -0.82 - 0.24 * b(2.6), 1.22 + 0.20 * up(2.6)))
    f.moves["walk"] = run; wide_ = dict(haftR=(0.5, -0.3, 0.9), haftL=(-0.5, -0.3, 0.9)); f.moves["attack"] = moves.keys(guard, (0, {}), (1 / 8, dict(root=("+", 0, 0.08, -0.10), hips=("+", 6, 0, 0))), (2 / 8, dict(wide_, root=(0, 0.10, -0.22), hips=(38, 0, -10), spine=(16, 0, -16), head=(-48, 0, 16), handR=(-0.56, -0.40, 1.44), handL=(0.40, -0.66, 1.18), haftL=(-0.8, -0.3, 0.4))), (3 / 8, dict(wide_, root=(0, -0.12, 0.0), hips=(28, 0, -8), spine=(10, 0, -18), head=(-38, 0, 18), handR=(-0.52, -0.34, 1.70), handL=(0.46, -0.58, 1.44), footL=("+", 0, -0.16, 0.16), footR=("+", 0, -0.02, 0.08), stepR=(34, 0, -10))), (4 / 8, dict(root=(0, -0.32, -0.08), hips=(30, 0, 8), spine=(18, 0, 10), head=(-44, 0, -8), handR=(-0.16, -0.72, 1.36), haftR=(0.8, -0.4, 0.4), handL=(0.38, -0.58, 1.40), haftL=(-0.5, -0.3, 0.9), elbowL=(1, 0.3, 0.7), footL=("+", 0, -0.34, 0), footR=("+", 0, -0.10, 0.04), stepR=(30, 0, -10))), (5 / 8, dict(root=(0, -0.36, -0.16), hips=(40, 0, 0), spine=(24, 0, -8), head=(-56, 0, 0), handR=(-0.06, -0.62, 1.04), haftR=(0.9, -0.2, 0.2), handL=(0.12, -0.74, 1.22), haftL=(-0.9, -0.3, 0.2), footL=("+", 0, -0.34, 0), footR=("+", 0, -0.10, 0.03))), (6 / 8, dict(root=(0, -0.18, -0.20), hips=(46, 0, -4), footL=("+", 0, -0.20, 0.04))), (7 / 8, dict(root=("+", 0, -0.08, 0), footL=("+", 0, -0.06, 0.02))), (1, {})); f.moves["die"] = moves.amend(moves.die(guard, 0.80, 0.10, way=2), {0: dict(root=(0, 0.16, -0.24), hips=(38, -6, -10), spine=(10, -6, -8), head=(-72, 12, 14), handR=(-0.52, -0.42, 1.32), handL=(0.44, -0.62, 1.24)), 1: dict(root=(0.02, 0.12, -0.34), hips=(54, -10, -8), spine=(24, -6, 0), head=(-34, 8, 10), handR=(-0.42, -0.76, 1.18), handL=(0.32, -0.80, 1.10)), 2: dict(root=(0.02, 0.05, -0.48), hips=(68, -12, -6), spine=(20, -4, 0), head=(-14, 4, 14), handR=(-0.48, -0.56, 1.32), handL=(0.42, -0.60, 1.20)), 3: dict(root=(0, -0.03, -0.62), hips=(80, -8, -3), spine=(10, 0, 0), head=(-12, 0, 20), handR=(-0.50, -0.30, 1.46), handL=(0.46, -0.32, 1.24))}, 6)
    return f


def empty_sleeve(a, b, x, mat, seed=0):
    """A short sleeve with nothing but a bone in it: the cloth has fallen in, lies on the bone and hangs in long folds."""
    way = [V(p) for p in spline([tuple(a + V((-0.060 * x, 0, 0.004))), tuple(a + V((-0.015 * x, 0, 0.004))), tuple(a.lerp(b, 0.16)), tuple(a.lerp(b, 0.40)), tuple(a.lerp(b, 0.74))], 11)]; n, m = 72, len(way); P = []
    for i, c in enumerate(way):
        t = i / (m - 1); d = (way[min(i + 1, m - 1)] - way[max(i - 1, 0)]).normalized(); u_ = d.cross(V((0, 1, 0))).normalized(); w_ = d.cross(u_); r = np.interp(t, [0, 0.22, 0.42, 0.65, 1], [0.052, 0.050, 0.040, 0.032, 0.037]); deep = np.interp(t, [0, 0.25, 0.6, 1], [0.03, 0.12, 0.26, 0.30])
        for j in range(n): q = 2 * math.pi * j / n; k = r * (1 + deep * (math.sin(4 * q + 1.6 * t + seed + x) + 0.5 * math.sin(7 * q - 2.4 * t + 2 * seed))) + 0.0022 * math.sin(46 * t + 2.0 * math.sin(q + seed)) * math.sin(math.pi * min(1, t * 1.2)); P.append(c + (u_ * math.cos(q) + w_ * math.sin(q) * 0.82) * max(0.023, k))
    o = mesh(P, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.005; return moths(o, 0.02, 0.30, seed + 5)


def grave_pikes(v):
    """Skeletons with pikes longer than their coffins were. Cavalry has never frightened them."""
    f, w = dead(v, skirt=(0.97, 0.36)); g = f.rig; skeleton(f, w + 2, missing=((4, 1),) if w else (), snug=0.80); n = len(f.ties)
    for s, x in ("L", 1), ("R", -1): a, b = joint(f, f"arm{s}"), joint(f, f"fore{s}"); f.skin(["chest", f"arm{s}"], empty_sleeve(a, b, x, linen(w), w) if kit.fine else rumple(tube([a + V((-0.07 * x, 0, 0.012)), a + V((0, 0, 0.004)), a.lerp(b, 0.30), a.lerp(b, 0.62)], [0.058, 0.061, 0.058, 0.063], linen(w), seg=36, n=10, round_ends=False), (a, b, b), 0.012, w + x))
    coat(f, linen(w), 0.36, 0.84, 6 + w, fold=1.3, rag=0.10, flare=0.60); rotten(f, n, 0.10, 0.75, w + 2); f.skin(["pelvis", "spine"], rope_belt(w)); h = skull(f, w + 2, gape=(4, 9, 3, 6)[w]); n = len(f.ties); o = cloth_hood(f, h, paint(TEAM), deep=0.6, rag=1.0, stiff=0.6, seed=w); o["worn"] = 1; faded(o, 0.90, seed=w)
    k = paint(0xb09060, kind="leather", grain=0.8); long = 1.20 if w == 2 else 2.8; e = 0.64 * (long - 2.8); pike = [*spear(long, paint(0xa8a29a, metal=True, rough=0.6), k, 0.30, 0.044, low=0.36), tube([(0, 0, 1.56 + e), (0.05, 0.02, 1.48 + e), (0.10, 0.03, 1.32 + e), (0.09, 0.02, 1.18 + e)], [(0.004, 0.012), (0.004, 0.030), (0.004, 0.026), (0.003, 0.010)], paint(TEAM), seg=8, n=6, side=(1, 0, 0.4))]; f.on("handR", held(g, "R", pike, 1.0)); f.trail = blade_line(g, "R", 1.45, 2.00, 1.0); f.thrusts = True
    guard = dict(STAND, hips=(0, 0, -26), spine=(3, 0, -8), head=(6, -8, 26), footL=(0.02, -0.17, 0), footR=(-0.04, 0.16, 0), stepR=(0, 0, -34), handR=(-0.34, -0.26, 1.06), haftR=(-0.26, 0.02, 1), two=(0.42, 0, 0), elbowL=(0.5, 0.2, -1)); march = dict(guard, hips=(0, 0, -6), head=(4, -4, 6), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0), haftR=(-0.18, 0.05, 1)); att = moves.keys(guard, (0, {}), (1 / 8, dict(root=("+", 0, 0.05, -0.04), handR=(-0.32, -0.06, 1.10), haftR=(0.12, -0.18, 1))), (2 / 8, dict(root=(0, 0.10, -0.08), spine=(-3, 0, -18), handR=(-0.36, 0.12, 1.14), haftR=(0.75, -1, 0.10))), (3 / 8, dict(root=(0, -0.06, -0.08), spine=(4, 0, -8), handR=(-0.34, 0.0, 1.16), haftR=(0.75, -1, 0.04), footL=("+", 0, -0.18, 0.04))), (4 / 8, dict(root=(0, -0.24, -0.14), spine=(16, 0, 8), head=(-8, 0, 6), handR=(-0.24, -0.36, 1.18), haftR=(0.75, -1, 0.0), footL=("+", 0, -0.26, 0), stepR=(20, 0, -30))), (5 / 8, dict(root=(0, -0.26, -0.15), spine=(18, 0, 10), head=(-10, 0, 4), handR=(-0.23, -0.38, 1.17), haftR=(0.75, -1, -0.02), footL=("+", 0, -0.26, 0), stepR=(22, 0, -30))), (6 / 8, dict(root=(0, -0.12, -0.08), handR=(-0.32, -0.10, 1.12), haftR=(0.52, -0.64, 0.62), footL=("+", 0, -0.14, 0.03))), (7 / 8, dict(handR=("+", 0, 0.04, 0.02), haftR=(0.02, -0.12, 1))), (1, {})); return march_past(f, guard, march, att, stride=0.34, sway=1.6, lean=5.0)


def rope_belt(w=0): c = paint(0x9a8258, kind="leather", grain=0.8); return [tube([(0.158 * math.cos(q), 0.02 + 0.128 * math.sin(q), 0.978 + 0.008 * math.sin(2 * q + i)) for q in np.linspace(0, TAU, 40)], [0.0105] * 40, c, seg=8, n=1) for i in (0, 3)] + [tube([(0.03, -0.118, 0.975), (0.05, -0.150, 0.90), (0.045, -0.160, 0.78)], [0.010, 0.009, 0.013], c, seg=8, n=5)]


def bone_archers(v):
    """Their eyes went first, and they shoot no worse for it. The arrows are ribs."""
    f, w = dead(v, skirt=(0.97, 0.62)); g = f.rig; mat = skeleton(f, w, missing=((2, 1), (3, 1), (5, -1), (6, -1))); hide = leather((0x5a4230, 0x4c3a2c, 0x654a34, 0x443428)[w]); f.skin(["pelvis", "spine"], *belt(0.975, 0.160, 0.128, hide)); team = paint(TEAM)
    for name, x, y, wd, low in (("flapF", 0.0, -0.140, 0.080, 0.50), ("flapB", 0.0, 0.165, 0.110, 0.46), ("flapL", 0.105, -0.055, 0.050, 0.62), ("flapR", -0.105, -0.055, 0.050, 0.60)): o, tie = flap(g, name, (x, y, 0.965), wd, low, linen(w + 1) if x else team, w + len(name)); f.by(tie, moths(o, 0.06, 0.5, w))
    a, b = V((0.10, 0.19, 1.00)), V((-0.16, 0.17, 1.44)); d = (b - a).normalized(); f.on("chest", tube([a, a.lerp(b, 0.5), b], [0.050, 0.058, 0.066], hide, seg=20), tube([b - d * 0.02, b + d * 0.012], [0.070, 0.070], leather(0x33241a), seg=20), tube([(-0.150, 0.12, 1.39), (-0.10, -0.100, 1.35), (0.05, -0.140, 1.20), (0.150, -0.08, 1.09), (0.165, 0.05, 1.05), (0.12, 0.15, 1.02)], [(0.005, 0.021)] * 6, hide, seg=8, side=(0.6, 0, 0.8)))
    rnd = random.Random(w); f.on("chest", [tube([b - d * 0.2 + o_, b + d * 0.10 + o_, b + d * 0.21 + o_ + s_ * 0.045, b + d * 0.27 + o_ + s_ * 0.11], [0.0085, 0.0085, 0.0075, 0.004], old_bone(i), seg=8, n=5) for i in range(8) for o_ in [V((rnd.uniform(-0.036, 0.036), rnd.uniform(-0.03, 0.03), 0))] for s_ in [V((rnd.uniform(-1, 1), rnd.uniform(-0.6, 1), 0))]])
    h = skull(f, w, eyes=None, gape=(6, 3, 9, 5)[w]); remains(f, h, (0x8a7a5c, 0x6a5844, 0x9a948a, 0x54463a)[w], (-19, -15, -22, -17)[w], (0.34, 0.24, 0.42, 0.30)[w], seed=w + 3); back = blindfold(f, h, w)
    for i, x in enumerate((-1, 1)): o = tube([back, back + V((x * 0.02, 0.05, -0.05)), back + V((x * 0.045, 0.09, -0.17)), back + V((x * 0.06, 0.10, -0.30))], [(0.005, 0.012), (0.004, 0.022), (0.004, 0.026), (0.003, 0.022)], team, seg=8, n=6, side=(1, 0, 0)); g.hang(f"tail{i}", "head", tuple(back), tuple(back + V((x * 0.06, 0.10, -0.30))), 30, 5, 0.5); f.by(lambda P, i=i: (lambda t: {"head": 1 - t, f"tail{i}": t})(np.clip(np.linalg.norm(P - np.array(back), axis=1) / 0.12, 0, 1)), o)
    bow(f, 0.64, paint(0xd2bd92, kind="bone", grain=0.4), 0xb8b0a0, curve=0.15, recurve=0.22, thick=1.25); guard = dict(STAND, hips=(0, 0, -22), spine=(4, 0, 0), head=(-10, 12, 20), handL=(0.40, -0.34, 1.10), haftL=(0.24, -0.06, 1), handR=(0.12, -0.32, 1.04), haftR=(0.1, -0.2, 1), elbowR=(-1, 0.5, -0.4), draw=(0.05, 1, 0), footL=(0.05, -0.12, 0), footR=(-0.04, 0.13, 0), stepR=(0, 0, -30)); march = dict(guard, hips=(0, 0, -6), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0), **moves.TRAIL); return march_past(f, guard, march, moves.amend(moves.shoot(guard), {2: dict(handL=(0.69, -0.33, 1.62), haftL=(-0.24, 0.0, 1), handR=(0.18, -0.24, 1.53)), 3: dict(handL=(0.69, -0.33, 1.64), haftL=(-0.24, 0.0, 1)), 4: dict(handL=(0.71, -0.33, 1.66), haftL=(-0.24, 0.0, 1)), 5: dict(handL=(0.69, -0.33, 1.60), haftL=(-0.18, 0.0, 1))}), long="L")


class Flame:
    """A light over the marsh. Controls: `trunk` and `tilt` move and lean it, `wave` = (share of a beat, how high it burns, how wide its mouth is), `off` = how far it has gone out."""
    n = 20
    def __init__(self):
        A = rig_.A; self.fat, self.springs, self.skirt, self.clear, self.legs, self.arms = {}, [], {}, 0.1, 1.0, 1.0; h = A(0, 0, 0.95); self.J = dict(trunk=h); self.bones = {"trunk": (None, h, h + (0, 0, 0.2)), "wreath": (None, h - (0, 0, 0.36), h - (0, 0, 0.2)), "mouth": ("trunk", A(0, -0.155, 0.87), A(0, -0.2, 0.87))}
        for i in range(self.n): q = TAU * i / self.n; b = A(0.10 * math.sin(q), -0.10 * math.cos(q), 1.02) if i else A(0, 0.02, 1.06); self.bones[f"lick{i}"] = ("trunk", b, b + (0, 0, 0.3))
    hang = Biped.hang

    def solve(self, c):
        c = {**rig_.STAND, **c}; A, B, T = rig_.A, self.bones, rig_.turn; t, big, wide = c["wave"]; u = c["off"][0]; out = {}; k = max(0.0, 1 - u) ** 0.8; W = T(*c["tilt"]); p = B["trunk"][1] + A(*c["trunk"]); p = p * (1, 1, 1) + A(0, 0, -0.62 * u); S = np.diag((k * (1 + 0.03 * math.sin(TAU * 2 * t)), k, k * (1 + 0.25 * big + 0.05 * math.cos(TAU * 2 * t)))); out["trunk"] = (W @ S, p); follow = lambda b: p + W @ S @ (B[b][1] - B["trunk"][1])
        out["mouth"] = (W @ S @ np.diag((1 + 0.25 * wide, 1, 1 + 1.5 * wide)), follow("mouth"))
        for i in range(self.n): a = TAU * (t * (2 if i % 2 else 1) + i * 0.37); out[f"lick{i}"] = (W @ S @ T(10 * math.sin(a), 13 * math.cos(a + i), 0) @ np.diag((1, 1, 1 + 0.30 * math.sin(a + 1.3) + 0.5 * big)), follow(f"lick{i}"))
        q = B["wreath"][1] + A(*c["trunk"]) * (1, 1, 0.9); q[2] = q[2] * (1 - u) ** 2 + 0.035 * (1 - (1 - u) ** 2) if u else q[2]; out["wreath"] = (T(*(np.array(c["tilt"]) * (0.5 * (1 - u)))) @ T(5 * math.sin(TAU * t) * (1 - u), 5 * math.cos(TAU * t) * (1 - u), 0), q); return out


def ember(hex, glow, thick, edge):
    """Fire that is mostly air: brightest where one looks into the middle of it, nothing at its rim."""
    key = ("ember", hex, glow, thick, edge)
    if key not in kit._paints:
        t = kit.Nodes("ember"); kit._paints[key] = t.m; e, c, x, w = (t.node(f"ShaderNode{n}") for n in ("Emission", "BsdfTransparent", "MixShader", "LayerWeight")); e.inputs[0].default_value = kit.rgb(hex); e.inputs[1].default_value = glow; t.link(t.math("MULTIPLY", t.math("POWER", t.math("SUBTRACT", 1.0, w.outputs["Facing"]), edge), thick), x.inputs[0]); t.link(c.outputs[0], x.inputs[1]); t.link(e.outputs[0], x.inputs[2]); t.link(x.outputs[0], t.N["Material Output"].inputs[0])
    return kit._paints[key]


def corpse_lights(v):
    """Blue flames over the marsh, each with a sad little face in it. Do not follow them."""
    w = "abcd".index(v); g = Flame(); f = Body(g); f.w = w; f.blood = None; f.size = 0.92; rnd = random.Random(w + 2); h = V((0, 0, 0.95)); outer, mid, core = ember(0x2f7fd8, 1.7, 0.50, 1.1), ember(0x6cc0f4, 2.2, 0.62, 1.2), ember(0xd4f2ff, 2.8, 0.85, 1.4); bpy.context.scene.cycles.transparent_max_bounces = 48; d = lambda pts, r, m, **k: tube([h + V(p) for p in pts], r, m, seg=24, n=8, **k)
    f.on("trunk", d([(0, 0, -0.36), (0.015, 0, -0.27), (0, 0, -0.12), (0, 0, 0.02), (0, 0.01, 0.16)], [0.004, 0.075, 0.165, 0.180, 0.110], outer), d([(0, -0.02, -0.26), (0, -0.02, -0.12), (0, -0.02, 0.01), (0, 0, 0.13)], [0.01, 0.105, 0.130, 0.060], mid), d([(0, 0.0, -0.20), (0, 0.0, -0.09), (0, 0.0, 0.02), (0, 0, 0.10)], [0.01, 0.070, 0.085, 0.03], core))
    for i in range(g.n): b = V(g.bones[f"lick{i}"][1]); q = TAU * i / g.n; tall = rnd.uniform(0.22, 0.60) if i else 0.62; slim = rnd.uniform(0.55, 1.0) if i else 1.0; o_ = V((math.sin(q), -math.cos(q), 0)) * (1 if i else 0); s = rnd.choice((-1, 1)); f.on(f"lick{i}", tube([b - V((0, 0, 0.12)), b + o_ * 0.02 + V((0, 0, tall * 0.25)), b - o_ * 0.03 + V((s * 0.02, 0, tall * 0.6)), b - o_ * 0.05 + V((-s * 0.02, 0, tall))], [0.040 * slim, 0.046 * slim if i else 0.075, 0.020 * slim, 0.0006], (outer, mid)[i % 3 == 0], seg=14, n=7))
    deep = ember(0x0b2a66, 0.4, 0.95, 0.5); y = lambda x, z: -0.004 - 0.182 * math.sqrt(max(0.05, 1 - (x / 0.19) ** 2 - (z / 0.30) ** 2))  # the face is only where the flame burns darker
    slope, long, wide = ((0.020, 1.0, 1.0), (0.006, 0.55, 1.25), (0.030, 1.25, 0.80), (0.012, 0.8, 1.1))[w]  # one weeps, one is frightened, one is worn out
    for x in (-1, 1): e = h + V((x * 0.058, y(0.058, 0.02) + 0.020, 0.014)); f.on("trunk", tube([e + V((-x * slope, -0.006, 0.040)), e + V((x * 0.002, -0.008, 0.014)), e + V((x * slope, -0.004, -0.022 * long)), e + V((x * slope * 1.2, 0.006, -0.085 * long))], [(0.010 * wide, 0.010), (0.027 * wide, 0.014), (0.024 * wide, 0.014), (0.002, 0.004)], deep, seg=18, n=7, side=(1, 0, 0)))
    m = V((0, -0.164, 0.846)); P, R_ = (([(-0.034, 0.010, -0.022), (-0.016, 0, 0), (0.016, 0, 0), (0.034, 0.010, -0.022)], [0.007, 0.020, 0.020, 0.007]), ([(0, 0.004, 0.024), (0, 0, 0.008), (0, 0, -0.016), (0, 0.006, -0.036)], [0.008, 0.021, 0.022, 0.008]), ([(-0.036, 0.010, -0.010), (-0.014, 0, 0.004), (0.012, 0, -0.008), (0.036, 0.010, 0.002)], [0.005, 0.010, 0.010, 0.005]))[w % 3]; f.on("mouth", tube([m + V(q) for q in P], R_, deep, seg=14, n=7))
    c = V(g.bones["wreath"][1]); team = paint(TEAM); r = 0.175; ring = [c + V((r * math.cos(q), r * math.sin(q), 0.012 * math.sin(3 * q))) for q in np.linspace(0, TAU, 40)]; P = np.array([p + V((rnd.gauss(0, 0.024), rnd.gauss(0, 0.024), rnd.gauss(0, 0.018))) for p in ring for _ in range(3)]); f.on("wreath", tube(ring, [0.022] * 40, paint(0x4a3f28, kind="leather", grain=0.8), seg=10, n=1), leafage(P, leaf_paint((0x3c4426, 0x7a6a3c)), w, 420, 0.045), blossoms([ring[i] + V((0, 0, 0.03)) for i in (3, 12, 22, 33)], [(math.cos(TAU * i / 39), math.sin(TAU * i / 39), 0.9) for i in (3, 12, 22, 33)], paint(0xd0c8b8), w, 0.034))
    k = c + V((-0.04, -r - 0.012, 0.0)); f.on("wreath", [tube([k, k + V((s * 0.04, -0.012, 0.030)), k + V((s * 0.092, -0.005, 0.018)), k + V((s * 0.075, 0.0, -0.016)), k], [(0.007, 0.014), (0.007, 0.028), (0.007, 0.032), (0.007, 0.024), (0.007, 0.014)], team, seg=8, n=5, side=(0, 1, 0.3)) for s in (-1, 1)], ball(k, 0.018, team), tube([q_ + V((0, 0, 0.003)) for q_ in ring[24:34]], [(0.030, 0.026)] * 10, team, seg=10, n=1, side=(0, 0, 1)))
    for i, (s, l) in enumerate(((-1, 0.40), (1, 0.34))): g.hang(f"end{i}", "wreath", tuple(k), tuple(k + V((s * 0.05, -0.02, -l))), 22, 4, 0.5); f.by(lambda P, i=i: (lambda t: {"wreath": 1 - t, f"end{i}": t})(np.clip((k.z - P[:, 2]) / 0.08, 0, 1)), moths(ribbon(k, V((s * 0.05, -0.02, -l)), 0.036, team, i + w), 0.0, 0.3, w))
    f.moves, f.guard = drifting(); return f


def ribbon(a, d, wide, mat, seed=0):
    """A loose end of silk from `a` along `d`."""
    n, m = 18, 7; side = V((1, 0, 0)); P = [V(a) + V(d) * t + side * u * wide * (0.6 + 0.4 * t) + V((0, 0.020 * t * math.sin(9 * t + seed + u), 0)) for t in np.linspace(0, 1, n) for u in np.linspace(-1, 1, m)]; o = mesh(P, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.005; return o


def drifting():
    base = dict(rig_.STAND, wave=(0, 0, 0)); beat = lambda m: (lambda t: (lambda c: {**c, "wave": (t, *c["wave"][1:])})(m(t))); idle = lambda t: {**base, "wave": (t, 0, 0.12 * math.sin(TAU * t)), "trunk": (0.02 * math.sin(TAU * t), 0, 0.045 * math.sin(TAU * t)), "tilt": (0, 3 * math.sin(TAU * t + 1), 0)}; go = lambda t: {**base, "wave": (t, 0.10, 0), "trunk": (0.10 * math.sin(TAU * t), -0.03, 0.07 * math.cos(2 * TAU * t)), "tilt": (22, 14 * math.sin(TAU * t + 0.4), 0)}
    attack = beat(moves.keys(base, (0, {}), (1 / 8, dict(trunk=(0, 0.06, -0.06), wave=(0, -0.25, 0))), (2 / 8, dict(trunk=(0, 0.10, -0.08), wave=(0, -0.35, 0.2), tilt=(-10, 0, 0))), (3 / 8, dict(trunk=(0, 0.04, 0.14), wave=(0, 0.6, 1.0), tilt=(-12, 0, 0))), (4 / 8, dict(trunk=(0, -0.46, 0.02), wave=(0, 1.7, 2.4), tilt=(92, 0, 0))), (5 / 8, dict(trunk=(0, -0.50, -0.04), wave=(0, 1.3, 2.4), tilt=(98, 0, 0))), (6 / 8, dict(trunk=(0, -0.12, 0.0), wave=(0, 0.2, 0.8), tilt=(8, 0, 0))), (7 / 8, dict(trunk=(0, -0.03, -0.02), wave=(0, -0.1, 0.2))), (1, {})))
    hit = beat(moves.keys(base, (0, dict(trunk=(0, 0.10, -0.04), wave=(0, -0.30, 1.4), tilt=(-22, 8, 0))), (1 / 3, dict(trunk=(0, 0.14, -0.10), wave=(0, -0.40, 0.8), tilt=(8, -6, 0))), (2 / 3, dict(trunk=(0, 0.05, -0.03), wave=(0, -0.15, 0.3))), (1, {}))); die = beat(moves.keys(base, (0, dict(trunk=(0, 0.08, -0.02), wave=(0, 0.2, 1.8), tilt=(-16, 6, 0))), (1 / 6, dict(trunk=(0, 0.08, -0.06), wave=(0, -0.2, 1.5), off=(0.22, 0, 0))), (2 / 6, dict(trunk=(0, 0.06, -0.10), wave=(0, -0.2, 1.0), off=(0.50, 0, 0))), (3 / 6, dict(trunk=(0, 0.05, -0.12), off=(0.78, 0, 0))), (4 / 6, dict(trunk=(0, 0.05, -0.12), off=(0.985, 0, 0))), (1, dict(trunk=(0, 0.05, -0.12), off=(0.99, 0, 0))))); return dict(idle=idle, walk=go, attack=attack, hit=hit, die=die), base


def adrift(P, low, cur):
    """Hair and veil hang in the air as if under water: the further down a point is, the more it is carried back, outwards and along with the current `cur`. In centimetres of the head."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; e = np.clip((1 - z) / (1 - low), 0, 1.1)
    return np.stack([x + cur * 15 * e ** 2 + x / 9 * 8 * e + 2.2 * e * np.sin(6 * e + 0.30 * x + 0.2 * y), y + 17 * e ** 1.2 + 1.8 * e * np.sin(5 * e + 0.35 * x), z + (1 - low) * (0.52 * e ** 1.4 + 0.05 * e * np.sin(7 * e + 0.25 * x))], -1)


def floating(f, h, hex, low, cur, seed=0):
    """Long loose hair that streams. The head carries its roots, the bone "drift" the rest."""
    if kit.fine:
        rnd = np.random.default_rng(seed); S = comb(h, "open", low - 12, 15000, seed + 11, 0.08)[0]; temple = (S[:, 0, 1] < 0.5) & (np.abs(S[:, 0, 0]) > 4.2); S = S[~temple | (rnd.random(len(S)) < 0.40)]; temple = (S[:, 0, 1] < 0.5) & (np.abs(S[:, 0, 0]) > 4.2); x, y, z = np.moveaxis(S, -1, 0); S = np.stack([x, y + (temple * np.where(S[:, 0, 1] < -3.2, 1.2, 6.5))[:, None] * np.clip((4.5 - z) / 15, 0, 1) ** 1.1, z], -1)  # at the temples few, and the same wind takes them back
        S = lock_up(soft_line(h, S, seed), rnd, 130, 0.72, 0.86); part = 1.6 * (1 if (seed + 11) % 2 else -1); near_ = (np.exp(-((S[..., 0] - part) / 3.0) ** 2) * np.clip((S[..., 2] - 3) / 2, 0, 1) * np.clip(np.arange(S.shape[1]) / 6 - 0.5, 0, 1)[None])[..., None]; flat_ = S.reshape(-1, 3)  # the roots stay where the hairline put them, or the brow goes bare
        for _ in range(3): flat_ = mane.out_of(flat_, 0.40, 1.0)
        flat_ = flat_.reshape(S.shape); S = S + (flat_ - S) * near_  # beside the parting the hair lies on the head, or its edge stands there as a ridge
        x, y, z = np.moveaxis(S, -1, 0); far = np.sqrt((x / 11.4) ** 2 + ((y - 1.2) / 13.0) ** 2 + (np.maximum(z - 1.6, 0) / 12.5) ** 2); k = np.where((y > -3) | (z > 6), np.minimum(1, 0.925 / np.maximum(far, 1e-6)), 1); S = np.stack([x * k, 1.2 + (y - 1.2) * k, np.where(z > 1.6, 1.6 + (z - 1.6) * k, z)], -1)  # under the veil
    else:
        S = comb(h, "open", low, 1600, seed + 11, 0.5)[0]; x, y, z = np.moveaxis(S, -1, 0); side = np.clip((np.abs(x) - 4.5) / 2, 0, 1) * np.clip((6.5 - z) / 5, 0, 1) * np.exp(-((y - 2.0) / 4.5) ** 2) * np.clip((z + 22) / 14, 0, 1)
        S = np.stack([np.sign(x) * np.maximum(np.abs(x), side * (8.7 + 0.035 * (np.arange(len(S)) % 29)[:, None])), y - 3.4 * side, z], -1);
    S = adrift(S, low, cur); o = h.add(strands_object(S, hair_paint(hex, root=0.70), 0.060 if kit.fine else 0.36)); c, k = V(h.at), h.size
    f.rig.hang("drift", "head", tuple(c + V((0, 6, 2)) * k), tuple(c + V((cur * 9, 24, -18)) * k), 26, 5, 0.0, limit=40); c = np.array(c); f.by(lambda P: (lambda t: {"head": 1 - t, "drift": t})(np.clip((np.linalg.norm(P - c, axis=1) / k - 11) / 16, 0, 1)), o)


def shroud(w, low, cur):
    """A veil laid over the crown like a kerchief: its front edge runs over the top of the head from ear to ear, it lies on the hair, floats away with it, and is torn at the hem. In centimetres of the head."""
    n, m = 170, 46; P = []; rim = []
    for t in np.linspace(0.012, 1, m):
        for q in np.linspace(-math.pi, math.pi, n, endpoint=False): a = min(1.0, t / 0.36) * math.pi / 2; lo = max(0.0, t - 0.36) / 0.64; r = math.sin(a) * (1 + 0.10 * lo) + 0.075 * lo ** 0.6 * math.sin(11 * q + 2 * w + 3 * lo) + 0.016 * math.sin(a) * math.sin(17 * q + w); P.append((r * 11.4 * math.sin(q), 1.2 + r * 13.0 * math.cos(q), 1.6 + 12.5 * math.cos(a) + (low * 0.80 - 1.6) * lo))
    P = np.array(P); edge = np.interp(P[:, 2], [-10, -2, 5, 10, 14], [3.0, -0.5, -3.0, -5.6, -6.2]) + 0.35 * np.sin(P[:, 0] * 0.9 + w); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; F = [x for x in F if (P[list(x), 1] > edge[list(x)]).any()]; P[:, 1] = np.maximum(P[:, 1], edge)
    o = mesh([V(p) for p in adrift(P, low, cur)], F, paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.035 if kit.fine else 0.14; eaten.threads = 0.0; o = moths(faded(o, 0.95, 0x8a9094, w), 0.03, 0.75, w, 0.13); eaten.threads = 0.45; return gauze(o, 0.40)  # seen through, loose threads are crumbs in the air


def wail(h, wide=1.55):
    """The dark of an open mouth: deepest in the middle, soft towards the lips."""
    f = h.f; gap = f["mouth"]; M = h.V; k = np.sqrt((M[:, 0] / wide) ** 2 + ((M[:, 2] + 6.42 + gap / 2) / (gap * 0.46 + 0.05)) ** 2); dark = np.clip((1.15 - k) / 0.45, 0, 1) * (M[:, 1] < -6.5); a = h.skin.data.attributes["tint"].data; C = np.empty(len(M) * 4, np.float32); a.foreach_get("color", C); C = C.reshape(-1, 4); C[:, :3] += (np.array((0.016, 0.006, 0.006)) - C[:, :3]) * dark[:, None]; a.foreach_set("color", C.ravel())


class Wraith(Biped):
    """There was never anybody in the dress. The control `off` lets it sink: what is flesh is gone, and the cloth comes down where it stood."""
    def solve(self, c):
        out = super().solve(c); out["veil"] = out["head"]; u = c.get("off", (0, 0, 0))[0]
        if u <= 0: return out
        mid = out["pelvis"][1] * (1, 1, 0); A = np.diag((1 + 0.30 * u, 1 + 0.30 * u, 1 - 0.93 * u)); gone = max(0.002, 1 - 1.6 * u)
        return {b: (A @ R_ * (gone if b in ("head", "handL", "handR", "footL", "footR") else 1), mid + A @ (p - mid)) for b, (R_, p) in out.items()}


SISTER = dict(ELF, shoulder=(0.172, 0.01, 1.375), elbow=(0.332, 0.03, 1.125), wrist=(0.445, -0.06, 0.895))  # a woman's narrow shoulders


def slender(o):
    """A bodice instead of a coat: drawn in at the waist, fuller at the breast."""
    P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); x, y, z = P.T; k = 1 - 0.15 * np.exp(-((z - 1.09) / 0.085) ** 2) + 0.05 * np.exp(-((z - 0.92) / 0.07) ** 2)
    P[:, 0] *= k; P[:, 1] = 0.02 + (y - 0.02) * k - 0.030 * np.exp(-((np.abs(x) - 0.062) / 0.050) ** 2 - ((z - 1.275) / 0.060) ** 2) * (y < -0.02); o.data.vertices.foreach_set("co", P.ravel()); o.data.update()


def banshees(v):
    """Three grey sisters in torn veils. Whoever hears them remembers something they would rather not."""
    w = "abcd".index(v); f = person(skirt=(1.00, 0.12), rig=Wraith(SISTER)); f.w = w; f.blood = None; g = f.rig; grey = paint((0x8d9296, 0x7d848a, 0x9b9c9a, 0x858a8e)[w]); pale = (0xb4b8b4, 0xa6acac, 0xbeb8ac, 0xaab0b0)[w]; n = len(f.ties); gown(f, grey, 0.14, 0.80, 3 + w, fold=1.8, out=0.11); [slender(o) for o, *_ in f.ties[n:] if o.type == "MESH"]; rotten(f, n, 0.05, 1.0, w)
    f.skin(["pelvis", "spine"], tube([(0.134 * math.cos(q), 0.02 + 0.110 * math.sin(q), 1.075 + 0.010 * math.sin(2 * q + w)) for q in np.linspace(0, TAU, 44)], [(0.030, 0.008)] * 44, paint(TEAM), seg=8, n=1, side=(0, 0, 1))); sleeves(f, grey, 0.62, skin=pale, to=0.70, curl=((10, 18, 14), (10, 18, 14)))
    for s in "LR":  # wide sleeves, gathered at the forearm, hanging from the wrist in deep pleats
        a, b = joint(f, f"fore{s}"), joint(f, f"hand{s}"); c = a.lerp(b, 0.62); name = f"trail{s}"; g.hang(name, f"fore{s}", tuple(c), tuple(c + V((0, 0.10, -0.62))), 18, 4, 1.4); d = (b - a).normalized(); n_, m_ = 30, 110; P = []
        for t in np.linspace(0, 1, n_):
            for q in np.linspace(0, TAU, m_, endpoint=False): pleat = 1 + 0.42 * t ** 0.7 * math.sin(9 * q + 1.5 * t + w); P.append(c + d * ((0.075 + 0.055 * t) * math.cos(q) * pleat) + V(((0.050 + 0.030 * t) * math.sin(q) * pleat, 0.05 * t * t, 0.02 - 0.50 * t * (1 + 0.30 * math.cos(q) + 0.06 * math.sin(5 * q)))))
        o = mesh(P, [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(n_ - 1) for j in range(m_)], grey); o.modifiers.new("t", "SOLIDIFY").thickness = 0.004; faded(o, 0.74, 0x8a9094, w + 2); f.by(lambda P_, s=s, z=c.z, name=name: (lambda t: {f"fore{s}": 1 - t, name: t})(np.clip((z - P_[:, 2]) / 0.12, 0, 1)), moths(o, 0.04, 0.9, w + ord(s)))
    look = (dict(age=0.10, jaw=0.82, chin=0.76, nose=0.78), dict(age=0.45, jaw=0.84, chin=0.82, nose=0.88, hook=0.3, long=1.05), dict(age=0.0, jaw=0.81, chin=0.74, nose=0.72, snub=0.4, wide=0.96), dict(age=0.3, jaw=0.83, nose=0.82))[w]; hue = (0xb8b4a8, 0xd4d0c8, 0x6a6660, 0x9a968c)[w]; h = Head(heads.face(**{**{**dict(her=1.0, skin=pale, fair=0.75, blush=0.0, lips=0.62, lip=0x9c9496, lid=0.20, eye=1.20, slant=-0.25, iris=0xe8f0ee, frown=0.0, brow=0.60, cheek=1.10, fat=-0.12, neck=0.74, grime=0.1, scalp=hue), **(dict(mouth=0.32, cheek=1.03, fat=0.0, lid=0.36, bags=0.6, neck=0.88, fill=0.8, blush=0.35, grime=0.3, lip=0x927f80) if kit.fine else dict(mouth=(1.9, 1.3, 1.6, 1.4)[w]))}, **look}), head_at(f) - V((0, -0.004, 0.024)) * kit.fine)
    was, h.f = h.f, {**h.f, "snarl": -0.9}; h.brows(hue, 0.5); h.f = was; h.lashes(); wail(h); f.on("head", h.parts)  # brows that rise in the middle: grief, not anger
    low, cur = -40, (1, -1, 1, -1)[w]; floating(f, h, hue, low, cur, w); g.bones["veil"] = ("head", g.bones["head"][1], g.bones["head"][2]); o = h.add(shroud(w, low, cur)); o["worn"] = 1; f.on("veil", o)
    guard = dict(STAND, root=(0, 0, 0.10), hips=(6, 0, -6), spine=(4, 0, -4), head=(-8, (6, -8, 4, 0)[w], 10), handR=(-0.36, -0.42, 1.10), haftR=(-0.9, -0.2, 0.3), elbowR=(-1, 0.3, -0.2), handL=(0.38, -0.40, 1.06), haftL=(0.9, -0.2, 0.3), elbowL=(1, 0.3, -0.2), footL=(0, 0.10, 0.02), footR=(0, 0.16, 0.06), stepL=(48, 0, 0), stepR=(54, 0, 0)); cry = burning(0xc4e8ea, 1.0); m = V(head_at(f)) + V((0, -0.115, -0.075)); g.bones["arrow"] = ("head", np.array(m), np.array(m) + (0, 0, 0.1)); f.on("arrow", [tube([m + V((r_ * math.cos(q) * (1 + 0.05 * math.sin(5 * q + i)), -d_, r_ * math.sin(q) * (1 + 0.05 * math.cos(4 * q + i)))) for q in np.linspace(0, TAU, 40)], [th] * 40, cry, seg=8, n=1) for i, (r_, d_, th) in enumerate(((0.050, 0.05, 0.0085), (0.105, 0.17, 0.0105), (0.170, 0.31, 0.0115), (0.240, 0.46, 0.0095)))])  # the cry
    guard["draw"] = (0, 0, 0); f = settle(f, guard, guard, None, 1.6); float_ = f.moves["idle"]; f.moves["idle"] = lambda t: moves.shift(float_(t), root=(0, 0, 0.035 * math.sin(TAU * t)), footL=(0, 0, 0.03 * math.sin(TAU * t)), footR=(0, 0, 0.03 * math.sin(TAU * t)))
    f.moves["walk"] = lambda t: moves.shift(dict(guard), root=(0.05 * math.sin(TAU * t), 0, 0.045 * math.cos(TAU * t)), hips=(22, 10 * math.sin(TAU * t), 8 * math.sin(TAU * t)), spine=(4, 0, -5 * math.sin(TAU * t)), head=(-12, 0, 3 * math.sin(TAU * t)), footL=(0, 0.12 + 0.04 * math.sin(TAU * t), 0.03), footR=(0, 0.14 - 0.04 * math.sin(TAU * t), 0.03), handR=(0.04, 0.10 + 0.05 * math.sin(TAU * t), -0.06), handL=(-0.04, 0.10 - 0.05 * math.sin(TAU * t), -0.06))
    f.moves["attack"] = moves.keys(guard, (0, {}), (1 / 8, dict(root=(0, 0.05, 0.04), spine=(18, 0, 0), head=(22, 0, 0), handR=(-0.20, -0.36, 1.20), handL=(0.20, -0.36, 1.20))), (2 / 8, dict(root=(0, 0.08, 0.04), spine=(22, 0, 0), head=(26, 0, 0), handR=(-0.10, -0.32, 1.32), haftR=(-0.3, -0.2, 1), handL=(0.10, -0.32, 1.32), haftL=(0.3, -0.2, 1))), (3 / 8, dict(root=(0, 0.02, 0.18), spine=(-6, 0, 0), head=(-12, 0, 0), handR=(-0.36, -0.34, 1.62), haftR=(-0.6, -0.1, 0.8), handL=(0.36, -0.34, 1.62), haftL=(0.6, -0.1, 0.8))), (4 / 8, dict(draw=(0, 1, 0), root=(0, -0.26, 0.16), spine=(16, 0, 0), head=(-16, 0, 0), handR=(-0.62, 0.10, 1.40), haftR=(-0.9, 0.5, 0.3), handL=(0.62, 0.10, 1.40), haftL=(0.9, 0.5, 0.3))), (5 / 8, dict(draw=(0, 1, 0), root=(0, -0.30, 0.14), spine=(20, 0, 0), head=(-20, 0, 0), handR=(-0.64, -0.12, 1.50), haftR=(-0.9, 0.2, 0.4), handL=(0.64, -0.12, 1.50), haftL=(0.9, 0.2, 0.4))), (6 / 8, dict(root=(0, -0.10, 0.14), handR=(-0.52, -0.30, 1.26), handL=(0.52, -0.30, 1.24))), (7 / 8, dict(root=(0, -0.03, 0.11))), (1, {}))
    blow = moves.hit(guard); f.moves["die"] = lambda t: {**blow(min(1, t) * 0.45), "off": (min(1.0, max(0.0, (t - 0.08) / 0.62)) ** 1.3, 0, 0)}; return f


def grim(a, b, c, **k): return {**card(a, b, c), "team": 0x4a7a86, "look": (0.02, 0, 1.53), "lens": 170, **k}
bone_soldiers.card = grim(dict(handR=(-0.50, -0.20, 0.94), haftR=(-0.75, 0.05, 1), handL=(0.26, -0.34, 0.86)), dict(handR=(-0.42, -0.14, 1.0), haftR=(-0.5, 0.2, 0.9), handL=(0.24, -0.32, 0.90)), dict(handR=(-0.40, -0.14, 0.95), haftR=(-0.3, 0.3, 0.9), handL=(0.26, -0.32, 0.90)))
shamblers.card = grim(dict(handR=(-0.42, -0.24, 0.96), handL=(0.50, -0.06, 1.30), haftL=(0.30, 0.20, 1)), dict(handR=(-0.42, -0.2, 0.96)), dict(handR=(-0.42, -0.2, 0.90), handL=(0.60, 0.05, 1.16), haftL=(0.5, 0.25, 0.8)))
W_ = shamblers.card["who"]; W_[0] = (W_[0][0], dict(W_[0][1], handR=(-0.34, -0.32, 0.96)), *W_[0][2:]); W_[1] = (*W_[1][:3], (-0.54, 0.45, 0)); W_[2] = (W_[2][0], dict(W_[2][1], handL=(0.76, -0.04, 1.10), haftL=(0.25, 0.25, 0.9)), 8, (0.36, 0.45, 0))  # the spear clear of the hair, the third turned so that the umbrella stands beside the face and in the frame
barrow_guard.card = grim(dict(handR=(-0.42, -0.24, 0.78), haftR=(-1, -0.10, 0.50), handL=(0.26, -0.34, 0.86)), dict(handL=(0.22, -0.32, 0.92)), dict(handL=(0.26, -0.32, 0.92)), look=(0.02, 0, 1.72), lens=158)
ghouls.card = grim(dict(handL=(0.36, -0.60, 0.90)), {}, dict(hips=(34, 0, -26), spine=(16, 0, -16), head=(-40, 0, 4), stepL=(0, 0, 0), kneeL=(0.1, -1, 0), footL=(0.02, 0.10, 0)), look=(0.0, 0, 0.98), lens=150, **{"from": (0.0, -7.0, 1.45)})
rest_ = dict(two=(0, 0, 0), handL=(0.26, -0.16, 0.90), haftL=(0, -1, 0), elbowL=(0.7, 0.8, -0.4), elbowR=(-0.6, 0.8, -0.8), hips=(0, 0, 0))
grave_pikes.card = grim(dict(rest_, head=(4, -4, -22), handR=(-0.38, -0.30, 1.02), haftR=(-0.14, 0.04, 1)), dict(rest_, handR=(-0.32, -0.24, 0.98), haftR=(-0.10, 0.06, 1)), dict(rest_, handR=(-0.32, -0.24, 0.98), haftR=(-0.02, 0.06, 1)), look=(0.02, 0, 1.56))
bone_archers.card = grim(moves.DRAWN, dict(moves.RESTED, handL=(0.34, -0.30, 1.05), haftL=(0.25, 0.1, 1)), dict(moves.RESTED, handL=(0.34, -0.30, 1.05), haftL=(0.12, 0.1, 1))); bone_archers.card["who"] = [(v_, c_, turn_ + (26 if v_ == "a" else 0), (x_ * 1.25, y_ + (0.15 if v_ != "a" else 0), z_)) for v_, c_, turn_, (x_, y_, z_) in bone_archers.card["who"]]  # turned, so that one sees the string drawn
corpse_lights.card = {**grim({}, {}, {}, look=(0.0, 0, 0.94), lens=175), "who": [("a", {}, 10, (0.02, -0.3, 0)), ("b", dict(trunk=(0, 0, 0.10)), -22, (-0.52, 0.6, 0)), ("c", dict(trunk=(0, 0, -0.04)), 30, (0.54, 0.7, 0))], "close": 0}
banshees.card = grim(dict(handR=(-0.34, -0.44, 1.24), handL=(0.36, -0.42, 1.20)), dict(head=(-2, 6, -12)), dict(head=(-2, -6, 8)), look=(0.02, 0, 1.66))
UNITS = (bone_soldiers, shamblers, barrow_guard, ghouls, grave_pikes, bone_archers, corpse_lights, banshees)
