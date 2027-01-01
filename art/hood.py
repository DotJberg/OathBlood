"""Hoods cut from cloth: two flat halves, sewn along crown, back and throat as a tailor does it, that fall over the head and the clothes of whoever wears them.

`sewn(f, h, mat, …)` in outfit's place of `hood`. Lengths are centimetres of the head, y to the back, z up.
"""
import base64, hashlib, inspect, json, os, pathlib, zlib
import bpy
import numpy as np
from scipy.spatial import cKDTree
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
import clay, kit
from clay import curve, egg, limb, melt
from kit import paint, solid
from gear import tube

HERE = pathlib.Path(__file__).parent; KEPT = HERE / "falls"


def outline(deep, point, tail, throat, cape, rag, seed, stoop=0.0):
    """The edge of one half laid flat. Returns the points and what happens to each: 1 is sewn to the other half, 0 is free."""
    crown = 18.5; back = 11.6
    chin = -9.6 - 0.1 * deep; face = [(-10.0 - deep, crown), (-10.6 - deep, 7), (-9.8 - 0.8 * deep, -4), (chin, -10.3)]
    front = [(chin, -10.3), (-12.2, -14.0), (-17.0, -11 - 0.62 * cape), (-21.5, -11 - cape)]
    hem = [(-21.5, -11 - cape), (-10, -14 - cape), (3, -16.5 - cape), (16, -15.5 - cape), (27.0, -12 - cape)]
    rear = [(27.0, -12 - cape), (20, -14 - 0.50 * cape), (12.4, -15), (10.8, -9), (12.0, 0), (back, 6)]
    top = [(back, 6), (back - 0.6 + 0.7 * point, 13), (back - 3.0 + 1.3 * point, crown - 1.8 + 0.8 * point), (back - 8, crown + 0.2), (-10.0 - deep, crown)]
    if tail: top = [(back, 6), (back + 2.4, 9.0), (back + 0.55 * tail, 12.6), (back + tail, 14.4), (back + tail + 1.0, 17.0), (back + tail - 1.0, 18.8), (back + 0.5 * tail, crown + 0.2), (back - 5, crown + 0.6), (-10.0 - deep, crown)]
    rear = [(y, z + stoop * np.clip((4 - z) / 12, 0, 1)) for y, z in rear]; hem = [(y, z + stoop * np.clip((y + 12) / 24, 0, 1)) for y, z in hem]; P, sewn_ = [], []; rnd = np.random.default_rng(seed)
    for pts, joined in ((face, 0), (front, 1), (hem, 0), (rear, 1), (top, 1)):
        Q = curve(pts, 24); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(3, int(round(d[-1] / STEP()))); s = np.linspace(0, d[-1], n + 1); R = np.stack([np.interp(s, d, Q[:, i]) for i in (0, 1)], 1); e = np.full(len(R), joined)
        if pts is front: e[(s < throat) & (s < d[-1] - 1)] = 0
        if rag and not joined:  # worn away unevenly: whole stretches still have their edge, others are gone
            t = R[1:-1] - R[:-2]; t /= np.linalg.norm(t, axis=1, keepdims=True); own = np.stack([-t[:, 1], t[:, 0]], 1); a, b, c = rnd.uniform(0, 6.283, 3); s_ = s[1:-1]
            worn = np.clip(np.sin(s_ * 0.33 + a) + 0.6 * np.sin(s_ * 0.81 + b), 0, 2) * (1.1 if pts is hem else 0.45); ravel = 0.28 * rnd.uniform(-1, 1, len(s_)) * (worn > 0.1); fade = np.clip(np.minimum(s_, d[-1] - s_) / 4, 0, 1); R[1:-1] += own * (rag * fade * (worn + ravel))[:, None]
            if pts is hem:
                for at in (0.18, 0.47, 0.80): k = int(at * n + rnd.uniform(-2, 2)); R[k] += own[k - 1] * rag * rnd.uniform(0.25, 0.42) * cape  # a few real tears
        P += list(R[:-1]); sewn_ += list(np.minimum(e[:-1], 1))
    keep = [0]
    for i in range(1, len(P)):
        if np.linalg.norm(P[i] - P[keep[-1]]) > 0.4 * STEP() and np.linalg.norm(P[i] - P[0]) > 0.4 * STEP(): keep.append(i)  # stitches of no length tear the hood apart
    return np.array(P)[keep], np.array(sewn_)[keep]


def STEP(): return 0.85 if kit.fine else 1.5


def cut(**how):
    """Both halves as one mesh: flat points (y, z), a side (-1, 0 on a seam, 1), triangles, and how far each point is from a free edge."""
    P, e = outline(**how); n, h = len(P), STEP(); lo, hi = P.min(0), P.max(0); rows = np.arange(lo[1], hi[1], h * 0.866); X = np.array([(x + (i % 2) * h / 2, z) for i, z in enumerate(rows) for x in np.arange(lo[0], hi[0], h)]); X += np.random.default_rng(1).uniform(-0.12, 0.12, X.shape) * h
    X = X[within(X, P) & (away(X, P) > 0.62 * h)]; Q, _, T, *_ = geometry.delaunay_2d_cdt([tuple(p) for p in np.vstack([P, X])], [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-5, False); Q = np.array([tuple(q) for q in Q]); T = np.array([t for t in T if len(t) == 3]); T = T[within(Q[T].mean(1), P)]; assert len(Q) == n + len(X), "the pattern crosses itself"
    joined = np.zeros(len(Q), bool); joined[:n] = (e > 0) | (np.roll(e, 1) > 0); other = np.arange(len(Q)); own = ~joined; other[own] = len(Q) + np.arange(own.sum())
    T = T[~joined[T].all(1)]  # there both halves would be the same triangle twice, which flies apart
    free = np.flatnonzero(~joined[:n] | (e == 0) | (np.roll(e, 1) == 0)); edge = np.linalg.norm(Q[:, None] - P[free][None], axis=2).min(1)
    return np.vstack([Q, Q[own]]), np.r_[np.where(joined, 0, 1), -np.ones(own.sum(), int)], np.vstack([T, other[T][:, ::-1]]), np.r_[edge, edge[own]], np.r_[seam(Q, P[joined[:n]]), seam(Q[own], P[joined[:n]])]


def within(X, P):
    """Which of the points X lie inside the outline P."""
    a, b = P[:, None], np.roll(P, -1, 0)[:, None]; up = b[..., 1] - a[..., 1]; return (((a[..., 1] > X[:, 1]) != (b[..., 1] > X[:, 1])) & (X[:, 0] < (b[..., 0] - a[..., 0]) * (X[:, 1] - a[..., 1]) / np.where(up == 0, 1, up) + a[..., 0])).sum(0) % 2 == 1


def away(X, P):
    """How far the points X are from the outline P."""
    a, d = P[:, None], (np.roll(P, -1, 0) - P)[:, None]; t = np.clip(((X - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1); return np.linalg.norm(X - a - t[..., None] * d, axis=-1).min(0)


def seam(Q, S): return np.linalg.norm(Q[:, None] - S[None], axis=2).min(1)


def wearer(f, h, bare):
    """What the cloth falls on: the head and all the clothes that are there already, in centimetres of the head."""
    V, F, at = [], [], 0
    def to(o, P=None):
        P = np.array([v.co[:] for v in o.data.vertices]) if P is None else P; kind = f.layer.get(o.name)
        if f.yoke and kind in ("trunk", "sleeve"): P = f.yoke.fit(P, kind == "sleeve", o.name in f.layer.get("skin", ()), kit.of_plate(o))  # as `Body.freeze` will sew coat and sleeves together
        return (P - h.at) / h.size
    for o in [h.skin] + [o for o, *_ in f.ties if o.type == "MESH" and o.name not in {x.name for x in h.parts}]:
        if "over" in o.modifiers: P, _, T = kit.skin_points(o); P = to(o, P)  # straps lie further out than their points say
        else: P = to(o); o.data.calc_loop_triangles(); T = np.array([t.vertices[:] for t in o.data.loop_triangles])
        if o is h.skin:
            if bare: far = np.abs(P[:, 0]) > 7.6; P[far, 0] = np.sign(P[far, 0]) * 7.6  # long ears go through the cloth, not under it
        else:
            T = T[(P[T][:, :, 2] > -46).any(1) & (P[T][:, :, 2] < -9).all(1)]
        if len(T): V.append(P); F.append(T + at); at += len(P)
    V, F = np.concatenate(V), np.concatenate(F); cell, F_ = np.unique(np.floor(V / 0.8).astype(int), axis=0, return_inverse=True); F_ = F_.reshape(-1); n = np.bincount(F_); V = np.stack([np.bincount(F_, V[:, i]) / n for i in range(3)], 1); F = np.unique(F_[F], axis=0); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]  # cloth of this size does not feel more, and falls thirty times as fast
    used, F = np.unique(F, return_inverse=True); return V[used], F.reshape(-1, 3), *((np.array(f.rig.bones[n][1]) - h.at) / h.size for n in ("armL", "foreL"))


def fall(body_, deep, point, tail, throat, cape, rag, stiff, seed, helm):
    """Lets the hood fall. The result is kept in art/falls and belongs in git: computers fold the same cloth differently, and the moves of a unit are drawn on several."""
    B, BF, sh, el = body_; stoop = float(np.clip(0.75 * (sh[2] + 21), 0, 11)); Q, side, T, edge, seams = cut(deep=deep, point=point, tail=tail, throat=throat, cape=cape, rag=rag, seed=seed, stoop=stoop)
    how = hashlib.sha1("".join(map(inspect.getsource, (outline, STEP, cut, fall))).encode() + repr((deep, point, tail, throat, cape, rag, stiff, seed, helm, kit.fine)).encode()).hexdigest()[:10]; shape = np.quantile(B, np.linspace(0.05, 0.95, 10), axis=0).ravel()
    for at in sorted(KEPT.glob(f"{how}-*.txt")):
        d = json.loads(at.read_text())
        if d["points"] == len(Q) and np.abs(np.array(d["body"]) - shape).max() < 0.15: return np.frombuffer(zlib.decompress(base64.b64decode(d["fall"])), "<i2").reshape(-1, 3) / 100, Q, T, edge, seams
    # It starts held wide open above the head, clear of everything
    room = 1 - np.exp(-seams / 2.2); wide = np.interp(-Q[:, 1], [-12, 10, 20, 34], [12.5, 11.5, 17, 25]); S = np.column_stack([side * np.where(Q[:, 0] > 12, np.minimum(wide * room, seams), wide * room), Q[:, 0], Q[:, 1] + 1.5])
    S[:, 1] = np.where(S[:, 1] > 0, S[:, 1] * 0.92, S[:, 1])
    out = np.clip(Q[:, 0] - 13, 0, 99) * bool(tail); S[:, 0] += (1 if seed % 2 else -1) * 0.8 * out; S[:, 1] -= 0.75 * out  # the tip goes over to one side, where one sees it
    low = np.clip((-2 - S[:, 2]) / 10, 0, 1); behind = np.clip((S[:, 1] + 6) / 12, 0, 1); S[:, 2] += max(0, sh[2] + 21) * low * (0.35 + 0.65 * behind) - stoop * low * behind; S[:, 1] += (sh[1] - 1) * low  # who stoops has the shoulders behind the head, not under it
    def body(P): M = clay.mirror(P); return melt(melt(egg(M, (0, 0.5, 2.0), (9.0, 11.2, 11.0)), limb(M, [(0, -1.0, -4), (0, sh[1] - 1, sh[2] + 6)], (9.0, 9.5)), 3), limb(M, [(0, sh[1], sh[2] + 1), sh, el], (11.0, 7.6, 7.0)), 4)
    for _ in range(12): P32 = S.astype(np.float32); d = body(P32); S += clay.slope(body, P32, 0.2) * np.clip(1.2 - d, 0, 1.5)[:, None]; S[side == 0, 0] = 0
    # The brim is folded double and felted: it keeps its arch beside the eyes instead of dropping over them; the seam at the throat stays below the chin
    face = np.abs(B[(np.abs(B[:, 2]) < 3) & (B[:, 1] < -2) & (B[:, 1] > -6), 0]).max(); wide_ = np.clip(face + 1.5, 8.3, 10.0); up_ = 12.3 - 2 * max(deep - 1, 0); grow = np.clip(face / 7.5, 1, 1.15)  # a broad head needs more cloth
    held = np.flatnonzero((edge < 0.9) & (Q[:, 0] < -5) & (Q[:, 1] > -10)); q = np.linspace(0, np.pi, 200); arch = np.column_stack([wide_ * np.sin(q), -11.3 - 0.5 * deep - (1.8 + 0.5 * deep) * np.cos(q) + (2.4 + 0.3 * deep) * np.sin(q) ** 2, -0.2 + np.where(q < np.pi / 2, up_, 12.3) * np.cos(q)]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arch[:, [0, 2]], axis=0), axis=1))]; t = (Q[:, 1].max() if tail == 0 else 18.5) - Q[held, 1]; t = t / 28.9 * run[-1]
    S[held] = np.stack([np.interp(t, run, arch[:, i]) for i in range(3)], 1) * np.column_stack([side[held], 0 * held + 1, 0 * held + 1]); hold = np.interp(t, [0, 8, 16, 23, 30], [0.6, 0.5, 0.4, 0.25, 0.4])
    brim = seam(Q, Q[held])  # how far from the edge round the face
    k = 0.1; scene = bpy.context.scene; o = solid(S * k, T, paint(0x808080)); o.shape_key_add(name="worn"); flat_ = o.shape_key_add(name="flat"); flat_.data.foreach_set("co", (np.column_stack([side * 0.02, Q * grow]) * k).astype(np.float32).ravel()); flat_.value = 0
    b = solid(B * k, BF, paint(0x808080)); b.modifiers.new("c", "COLLISION"); b.collision.thickness_outer = 0.025; b.collision.cloth_friction = 25
    pin = o.vertex_groups.new(name="pin"); [pin.add([int(i)], float(w), "REPLACE") for i, w in zip(held, hold) if w > 0]
    m = o.modifiers.new("cloth", "CLOTH"); c = m.settings; c.rest_shape_key = flat_; c.quality = 6; c.mass = 0.30 if rag else 0.55; c.tension_stiffness = 50; c.compression_stiffness = 12; c.shear_stiffness = 15; c.bending_model = "LINEAR" if rag else "ANGULAR"; c.bending_stiffness = stiff * (1.0 if rag else 0.5); stay = o.vertex_groups.new(name="brim"); [stay.add([int(i)], 1.0, "REPLACE") for i in np.flatnonzero(brim < 2.0)]; c.vertex_group_mass = "pin"; c.pin_stiffness = 1.0; c.vertex_group_bending = "brim"; c.bending_stiffness_max = 10 * stiff; c.bending_damping = 0.5; c.air_damping = 2.5; e = m.collision_settings; e.distance_min = 0.02; e.collision_quality = 3; e.use_self_collision = True; e.self_distance_min = 0.015; m.point_cache.frame_start, m.point_cache.frame_end = 1, FRAMES
    for t, v in ((1, 1.0), (22, 1.0), (38, 0.4)): c.pin_stiffness = v; c.keyframe_insert("pin_stiffness", frame=t)  # once it hangs, the brim goes nearly free and its creases fall out
    for t in range(1, FRAMES + 1): scene.frame_set(t)
    P = np.empty(len(Q) * 3, np.float32); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", P); scene.frame_set(1); P = P.reshape(-1, 3) / k; bpy.data.objects.remove(o); bpy.data.objects.remove(b)
    E = np.unique(np.sort(np.vstack([T[:, :2], T[:, 1:], T[:, ::2]]), 1), axis=0); n_ = np.bincount(E.ravel(), minlength=len(P)); soft = (np.where(Q[:, 1] < -9, 0.32, 0.12) + 0.35 * np.clip((7 - brim) / 4, 0, 1))[:, None] * (0.25 if rag else 1.0)
    for _ in range(8 if kit.fine else 2): M = np.stack([np.bincount(E[:, 0], P[E[:, 1], i], len(P)) + np.bincount(E[:, 1], P[E[:, 0], i], len(P)) for i in range(3)], 1) / n_[:, None]; rim = np.where((edge < 1e-6)[:, None], 0.25, 1.0); P = P + (M - P) * soft * rim  # wool does not keep creases as narrow as one stitch
    skin = BVHTree.FromPolygons([tuple(p) for p in B], [tuple(map(int, t)) for t in BF])
    R = E[(edge[E] < 1e-6).all(1)]; rn = np.maximum(np.bincount(R.ravel(), minlength=len(P)), 1); on = np.bincount(R.ravel(), minlength=len(P)) == 2
    lies = np.clip((-11 - Q[:, 1]) / 3, 0, 1)[:, None] * np.where(edge < 1e-6, 0.12, 0.45)[:, None]
    for go in range(3):  # nothing under it pokes through
        if helm: high = np.clip(P[:, 2] / 4, 0, 1); hat = lambda p: egg(clay.mirror(p), (0, 0.5, 3.0), (8.6, 10.8, 9.4)); P32 = P.astype(np.float32); P = P - clay.slope(hat, P32, 0.1) * (np.maximum(hat(P32), 0) * high)[:, None]
        for i, p in enumerate(P):
            at_, n, _, d = skin.find_nearest(tuple(p)); n = -n if p[2] < -12 and n.x * at_.x + n.y * (at_.y - sh[1]) < -0.2 * at_.xy.length else n  # the back of a strap is no way out
            gap = 1.35 if p[2] < -8 else 1.0 if not kit.fine else 0.8  # at the chin the head turns, on the chest lie straps
            if helm and p[2] > 3: gap = 0.35
            if d < 1.5 and (deep_ := (Vector(p) - at_) @ n) < gap: P[i] = p + np.array(n * (gap - deep_))
        if go == 2 or rag: break
        for _ in range(9): M = np.stack([np.bincount(E[:, 0], P[E[:, 1], i], len(P)) + np.bincount(E[:, 1], P[E[:, 0], i], len(P)) for i in range(3)], 1) / n_[:, None]; P = P + (M - P) * lies  # on the shoulders heavy cloth keeps no pinches and no rolls
        r = np.hypot(P[:, 0] / wide_, P[:, 2] / 12.3); nip = (P[:, 1] < -5) & (np.abs(P[:, 2]) < 9) & (side != 0) & (edge < 3); P[nip, 0] *= np.maximum(0.95 / np.maximum(r[nip], 0.3), 1)  # no fold nips in over an eye
        for _ in range(12): M = np.stack([np.bincount(R[:, 0], P[R[:, 1], i], len(P)) + np.bincount(R[:, 1], P[R[:, 0], i], len(P)) for i in range(3)], 1) / rn[:, None]; P[on] += (M - P)[on] * 0.5  # a hem runs smooth, without steps
    if not rag:
        for _ in range(4): M = np.stack([np.bincount(E[:, 0], P[E[:, 1], i], len(P)) + np.bincount(E[:, 1], P[E[:, 0], i], len(P)) for i in range(3)], 1) / n_[:, None]; P = P + (M - P) * lies
    assert np.isfinite(P).all() and np.abs(P).max() < 90, "the hood flew away"
    KEPT.mkdir(exist_ok=True); at = KEPT / f"{how}-{hashlib.sha1(np.round(shape, 1).tobytes()).hexdigest()[:6]}.txt"; tmp = at.with_suffix(f".{os.getpid()}"); P = np.round(P * 100).astype("<i2")
    tmp.write_text(json.dumps(dict(points=len(Q), body=np.round(shape, 3).tolist(), fall=base64.b64encode(zlib.compress(P.tobytes(), 9)).decode()))); tmp.replace(at); return P / 100, Q, T, edge, seams


FRAMES = 56


def clear(P, h, helm):
    """The coarse cloth of the board leaves no skin of the head showing through the crown."""
    V = (np.array([v.co[:] for v in h.skin.data.vertices]) - h.at) / h.size; skin = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(q.vertices) for q in h.skin.data.polygons]); P = np.array(P, float)
    for i in np.flatnonzero(P[:, 2] > -5):
        at_, n, _, d = skin.find_nearest(tuple(P[i])); deep = (Vector(P[i]) - at_) @ n; gap = 0.5 if helm and P[i, 2] > 3 else 1.3
        if deep < gap and d < 6: P[i] = np.array(at_ + n * gap)
    return P


def sewn(f, h, mat, deep=0.5, point=1.0, tail=0, throat=0.0, cape=12.0, thick=0.22, stiff=1.6, rag=0.0, seed=0, bare=False, helm=False):
    """`deep`: how far it stands out over the brow; beyond 1 it also comes down over it. `point`: how pointed behind the crown; `tail`: a long tip that hangs. `throat`: open so far down from the chin. `cape`: from throat to hem. `stiff`: heavy wool falls in few round folds, thin cloth in many. `rag`: worn edges and tears. `bare`: long ears come out through slits. `helm`: the crown lies flat, for a helmet worn over it. The line of the brim is kept in the hood's `rim`."""
    P, Q, T, edge, _ = fall(wearer(f, h, bare), deep, point, tail, throat, cape, rag, stiff, seed, helm)
    if not kit.fine: P = clear(P, h, helm)
    whole = T
    if bare: ear = (np.array([v.co[:] for v in h.skin.data.vertices]) - h.at) / h.size; ear = ear[np.abs(ear[:, 0]) > 9.2]; T = T[cKDTree(ear).query(P[T].mean(1))[0] > 1.15]  # a slit round each ear, a little wider than the ear
    o = solid(P, T, mat, weave=np.column_stack([Q, 0 * edge]) * h.size); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 2 if kit.fine else 0; o.modifiers.new("t", "SOLIDIFY").thickness = thick; o["fits"] = 1
    face = np.flatnonzero((edge < 1e-6) & (Q[:, 0] < -8.5) & (Q[:, 1] > -10.6)); one, two = (face[(P[face, 0] * x > 0) | (np.abs(P[face, 0]) < 1e-3)] for x in (1, -1)); one, two = one[np.argsort(-Q[one, 1])], two[np.argsort(Q[two, 1])]; line = P[np.r_[one, two]]; line = line[np.linalg.norm(line - np.roll(line, 1, 0), axis=1) > 0.1]; o["rim"] = line.ravel().tolist()
    hem = []
    if not rag:  # folded back and stitched
        A = line[::2 if kit.fine else 1] + np.array((0, 0.25, 0))
        for _ in range(4): A = A / 2 + (np.roll(A, 1, 0) + np.roll(A, -1, 0)) / 4  # no knot where the sides meet
        A = np.vstack([A, A[:1]]); q = tube([tuple(p) for p in A], [0.34 if kit.fine else 0.5] * len(A), mat, seg=10, n=2); q["fits"] = 1; hem = [q]
    return [o, *hem, *(mended(P, Q, whole, edge, seed, h.size, mat) if rag and kit.fine else [])]


def mended(P, Q, T, edge, seed, size, mat):
    """What a rag has besides holes: patches sewn on with long stitches, and threads that come loose at the edges."""
    rnd = np.random.default_rng(seed + 50); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P); [np.add.at(N, T[:, i], n) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); half = len(T) // 2; thread = paint(0xcabf98); out = []

    def onto(X, own, lift):
        """Points of the flat pattern, on the cloth as it hangs."""
        a, b, c = (Q[own[:, i]] for i in range(3)); u, v = b - a, c - a; d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; R = []
        for x in X: w = x - a; s = (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / d; t = (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / d; i = int(np.argmax(np.minimum(np.minimum(s, t), 1 - s - t))); k = np.clip([1 - s[i] - t[i], s[i], t[i]], 0, 1); k /= k.sum(); m = k @ N[own[i]]; R.append(k @ P[own[i]] + m / np.linalg.norm(m) * lift)
        return np.array(R)

    for own, (y, z), r, turn, hue in ((T[:half], (-7.4, 15.6), 1.5, 0.25, 0x7a6a48), (T[half:], (-7.4, 14.6), 1.5, -0.35, 0x5a4a34), (T[half:], (-9.0, -15.5), 1.5, 0.6, 0x86754e)):
        c, s = np.cos(turn), np.sin(turn); at = lambda X: np.asarray(X) @ np.array([[c, s], [-s, c]]) * r + (y, z); g = np.linspace(-1, 1, 13); X = np.array([(a * (1 + 0.05 * np.sin(5 * b)), b * (1 + 0.06 * np.sin(4 * a + 1))) for a in g for b in g]); F = [(i * 13 + j, i * 13 + j + 1, i * 13 + j + 14, i * 13 + j + 13) for i in range(12) for j in range(12)]
        V_ = onto(at(X), own, 0.30); p = solid(V_, F, paint(hue), weave=np.column_stack([at(X), 0 * V_[:, 0]]) * size); p.modifiers.new("t", "SOLIDIFY").thickness = 0.12; p["fits"] = 1; out.append(p)
        for k in range(16): e = -0.8 + 0.53 * (k % 4) + rnd.uniform(-0.06, 0.06); A = [((e, 0.80), (e, 1.18)), ((e, -0.80), (e, -1.18)), ((0.80, e), (1.18, e)), ((-0.80, e), (-1.18, e))][k // 4]; L = onto(at(A), own, 0.42); q = tube([tuple(x) for x in (L[0], L.mean(0), L[1])], [0.07] * 3, thread, seg=6, n=2); q["fits"] = 1; out.append(q)
    rim = np.flatnonzero(edge < 1e-6)
    for i in rnd.choice(rim, min(26, len(rim)), replace=False): l = rnd.uniform(0.6, 1.7); w = rnd.uniform(-0.35, 0.35, (3, 3)); q = tube([tuple(P[i]), tuple(P[i] + N[i] * 0.2 + w[0] * 0.5 + (0, 0, -0.35 * l)), tuple(P[i] + N[i] * 0.3 + w[1] + (0, 0, -0.7 * l)), tuple(P[i] + N[i] * 0.3 + w[2] * 1.5 + (0, 0, -l))], [0.05, 0.045, 0.04, 0.02], mat, seg=5, n=3); q["fits"] = 1; out.append(q)
    return out
