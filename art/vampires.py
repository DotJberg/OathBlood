"""The vampires: tall and narrow, black velvet with silk inside that shows when they move, silver, candle smoke. The side's colour is the lining, the sashes and the livery of those who serve them."""
from humans import *
from rig import Steed, Mounted
from elves import ELF
from highlands import gown
from kingdom import two
from horde import flames
from ryole import goes_out, lamp_in
from kit import strands_object
from mane import comb
from mathutils import noise
import headgear
import dwarves, bpy

PALE = dict(fair=0.75, blush=0.0, lip=0x8a4a48, lid=0.33, neck=0.90, eye=1.06)
FACES = [dict(PALE, fair=0.35, age=1.0, frown=0.45, skin=0xc6b3a8, iris=0x9a5a2a, nose=1.12, nose_long=0.4, hook=0.9, cheek=1.18, fat=-0.4, brow=0.95, jaw=0.95, chin=0.98, long=1.05, wide=0.95),  # a very old gentleman
         dict(PALE, fair=1.0, age=0.0, frown=0.0, skin=0xd2bfb6, lip=0x86333a, iris=0x7f8f9a, nose=0.66, snub=0.6, jaw=0.80, chin=0.74, brow=0.50, cheek=1.12, lips=1.2, eye=1.12, slant=0.35, fat=-0.12, wide=0.94, long=0.95),  # a girl who has been nineteen for a long time
         dict(PALE, fair=0.4, age=0.35, frown=0.35, skin=0xbca394, iris=0xa8782a, nose=1.0, jaw=1.10, chin=1.06, brow=1.02, cheek=1.14, fat=-0.2, stubble=0.45, stubble_hex=0x241c1c, long=1.02, lips=0.95),  # a soldier
         dict(PALE, fair=0.9, age=0.30, frown=0.1, skin=0x8d7265, lip=0x5e3a38, iris=0x8a5a2c, nose=0.92, snub=0.4, jaw=0.86, chin=0.84, brow=0.60, cheek=1.2, lips=1.35, eye=1.08, wide=0.98, fat=-0.2),  # a dark lady whose colour has gone to ash
         dict(PALE, fair=0.5, age=0.75, frown=0.3, skin=0xcdb7ab, iris=0x6a7a6a, nose=0.96, snub=0.3, jaw=1.10, chin=0.92, fat=0.45, lips=1.1, cheek=1.06, wide=1.07, long=0.95, lid=0.38),  # one who dined well
         dict(PALE, fair=0.7, age=0.08, frown=0.1, skin=0xc9b4a2, iris=0x8a3a2a, nose=0.88, nose_long=0.4, hook=0.2, jaw=0.90, chin=0.92, brow=0.74, cheek=1.22, fat=-0.38, slant=0.4, long=1.06, wide=0.93),  # a thin young man
         dict(PALE, fair=0.4, age=0.9, frown=0.35, skin=0xc4b2aa, lip=0x7a4a4a, iris=0x8f9aa2, nose=1.02, hook=0.6, nose_long=0.3, jaw=0.88, chin=0.94, brow=0.72, cheek=1.2, fat=-0.42, long=1.04, wide=0.94),  # somebody's grandmother
         dict(PALE, fair=0.5, age=0.25, frown=0.35, skin=0xa98a72, iris=0x3a2a20, nose=0.94, snub=0.4, jaw=1.0, chin=0.92, brow=0.82, cheek=1.22, slant=0.6, fat=-0.12, wide=1.06, lid=0.36)]  # broad cheeks, from far in the east
for k_ in (1, 3, 6): FACES[k_]["her"] = 1.0  # women
heads.KIN.update(vampires=(0.45, dict(long=0.03, cheek=0.05)), manor=(0.45, dict(long=0.03, cheek=0.05)))  # how far those on a card differ, near by
HAIR = (0xcdc8c0, 0x17120f, 0x2c211c, 0x141012, 0x7c6f66, 0x8f7a52, 0xa8a29c, 0x120f10)
VELVET = (0x1d1a20, 0x241a20, 0x1b1e24, 0x231d1a); CARD = 0x9c1f2c; EASY = (20, 34, 26)  # fingers of a hand that holds nothing


def silver(): return paint(0xb4b8bc, metal=True, rough=0.38)
def black_steel(): return paint(0x3a3c44, metal=True, rough=0.40)
def lace(): return paint(0xd9d3c6)


def visage(f, k, style="short", beard=None, only=None, trim={}, **change):
    """Face `k` of the house with its hair: "short", "long", "tail", "bun" or "none"."""
    if kit.fine and style == "bun": change = dict(hairline=6.5, **change)
    h = Head(heads.face(**{**FACES[k], "scalp": HAIR[k], **change}), head_at(f)); woman = k in (1, 3, 6); h.brows(HAIR[k], 0.7 if woman else 1.0); h.lashes()
    hue = lit(HAIR[k])
    if beard and only == "chin": h.beard(hue, beard, only="chin", chin=1.9, count=30000, clump=0.45, curl=0.10); h.beard(hue, min(beard, 2.6), only="lip", count=9000, clump=0.6); h.grow(hair_paint(hue), 2600, 1.1, lambda p, n: (np.abs(p[:, 0]) < 2.0) * (p[:, 2] < -7.0) * (p[:, 2] > -9.6) * (p[:, 1] < -6), lambda p: np.tile((0, -0.2, -1.0), (len(p), 1)), lift=0.2, thick=0.030, clump=0.5, steps=6); h.shaved()  # the cheeks are bare
    elif beard: h.beard(hue, beard, **trim); trim and h.beard(0xa89c8c, beard * 0.95, **{**trim, "count": 7000, "seed": 9, "moustache": False})  # going grey
    else: h.shaved()
    f.on("head", h.parts)
    if kit.fine and woman and style == "short": style = "tail"  # pinned up under the helmet, with a braid behind
    if kit.fine and style == "bun": swept(f, h, HAIR[k], (0, 8.0, 10.4), k, 1.3); coil(f, h, HAIR[k], (0, 8.2, 10.6), (5.0, 4.4, 4.8), k); return h
    if style in ("long", "tail"): tresses(f, h, HAIR[k], 0.34 if style == "long" else 0.24, k, 1.0 if style == "long" else 0.32)
    elif style != "none": f.on("head", h.hair(HAIR[k], 3.6 if style == "short" else 4.4, count=28000, back=(0.0, 1, -0.35), sides=(1.0, -0.4), lift=0.10, seed=k))
    if style == "bun": n = len(h.parts); h.add(ball((0, 7.8, 10.2), (4.4, 4.0, 4.2), paint(HAIR[k]))); f.on("head", h.parts[n:], fur(h.parts[n], hair_paint(HAIR[k]), 1600, 0.018, flow=(0.6, 0.2, 0.5), lift=0.12, thick=0.003, clump=0.5))
    return h


def round_head(h):
    """The middle of the head, and how far it reaches from there in any direction. In centimetres of the head."""
    from scipy.spatial import cKDTree
    mid = np.array((0, 1.5, 4.0)); D = h.V[(np.abs(h.V[:, 0]) < 7.7) & (h.V[:, 2] > -5)] - mid; far = np.linalg.norm(D, axis=1); tree = cKDTree(D / far[:, None])
    def reach(d): w, i = tree.query(d.reshape(-1, 3), 6); return far[i].mean(1).reshape(d.shape[:-1])
    return mid, reach


def arch(a, t): return np.stack([np.sin(a), -np.cos(a) * np.cos(t), np.cos(a) * np.sin(t)], -1)  # from ear to ear (`a`), `t` how far up and back from the brow


def scalp(h, n, seed):
    """Where `n` strands grow, seen from the middle of the head, and how far the head reaches in any direction. In centimetres of the head."""
    mid, reach = round_head(h); return mid, comb(h, "loose", -4, n, seed + 11)[0][:, 0], reach


def lit(hex): return 0x2b221c if kit.fine and hex < 0x202020 else hex  # near by, pure black hair is one black patch


def combed(f, h, hex, S, seed, clump=0.55, each=70, stray=0.9):
    """Strands drawn together into locks, which part again at the tips."""
    from scipy.spatial import cKDTree
    rnd = np.random.default_rng(seed); lead = rnd.choice(len(S), len(S) // each, replace=False); own = cKDTree(S[lead, 13]).query(S[:, 13])[1]; t = np.linspace(0, 1, S.shape[1])[None, :, None]; S = S + (S[lead][own] - S) * clump * np.sin(np.pi * np.clip(t * 0.90, 0, 1)) ** 1.3; loose = rnd.random(len(S)) < 0.02
    f.on("head", h.add(strands_object(S + rnd.normal(0, 1, (len(S), 1, 3)) * np.where(loose, stray, 0.05)[:, None, None] * t ** 1.5, hair_paint(lit(hex), root=0.75), 0.040)))


def swept(f, h, hex, knot, seed=0, full=1.0):
    """All of the hair drawn up and back to a `knot`, in centimetres of the head. `full`: how far it stands off on the way there."""
    n = 17000; rnd = np.random.default_rng(seed); mid, root, reach = scalp(h, n, seed); d0 = (root - mid) / np.linalg.norm(root - mid, axis=1, keepdims=True); k = np.array(knot, float) - mid; to = k + rnd.normal(0, 1.3, (n, 3)); far = np.linalg.norm(to, axis=1); to /= far[:, None]
    t = np.linspace(0, 1, 26)[None, :, None]; D = d0[:, None] * (1 - t) + to[:, None] * t; D /= np.linalg.norm(D, axis=2, keepdims=True); r = reach(D) + 0.10 + full * (0.3 + 1.1 * rnd.random(n))[:, None] * np.sin(np.pi * np.clip(t[..., 0], 0, 1)) ** 1.3; r = np.maximum(r, far[:, None] * t[..., 0] ** 6); combed(f, h, hex, soft_line(h, mid + D * r[..., None], seed), seed, 0.62, 90)


def gauze(o, least=0.62, most=1.0, thin=None):
    """Cloth so thin that one sees through it, except where one looks along it; `thin` per point makes it fainter still. On cards; the board needs all of its colour."""
    if not kit.fine: return o
    m = o.data.materials[0].copy(); T = m.node_tree; out = next(n for n in T.nodes if n.type == "OUTPUT_MATERIAL"); was = out.inputs[0].links[0].from_socket; w, r, c, x = (T.nodes.new(f"ShaderNode{n}") for n in ("LayerWeight", "MapRange", "BsdfTransparent", "MixShader")); r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = least, most; solid_ = r.outputs[0]
    if thin is not None: kit.store(o.data, "thin", np.repeat(np.asarray(thin, float)[:, None], 3, 1)); a, k = T.nodes.new("ShaderNodeAttribute"), T.nodes.new("ShaderNodeMath"); a.attribute_name = "thin"; k.operation = "MULTIPLY"; T.links.new(solid_, k.inputs[0]); T.links.new(a.outputs["Fac"], k.inputs[1]); solid_ = k.outputs[0]
    for a, b in ((w.outputs["Facing"], r.inputs["Value"]), (solid_, x.inputs[0]), (c.outputs[0], x.inputs[1]), (was, x.inputs[2]), (x.outputs[0], out.inputs[0])): T.links.new(a, b)
    o.data.materials[0] = m; return o


def soft_line(h, S, seed=0):
    """Hair does not begin along a ruler: the strands next to the hairline start a little lower, here more and there less, and round off the corners of the brow."""
    rnd = np.random.default_rng(seed + 5); mid, reach = round_head(h); root = S[:, 0]; near_ = (root[:, 1] < -1.5) & (heads.scalp_area(root - (0, 0, 1.3), h.f["hairline"]) < 0.5); x = root[:, 0]; wave = np.array([noise.noise(V((a * 0.75, seed * 3.1, 0))) for a in x])
    down = near_ * (0.20 + 0.75 * wave + 0.55 * np.exp(-(x / 1.3) ** 2) + 2.6 * np.clip((np.abs(x) - 2.2) / 3.6, 0, 1) ** 1.6) * rnd.random(len(S)) ** 1.7; w = np.clip(1 - np.arange(S.shape[1]) / 7, 0, 1)[None]; Q = S - np.stack([0 * w * down[:, None]] * 2 + [w * down[:, None]], -1); d = Q - mid; r = np.linalg.norm(d, axis=2); D = d / r[..., None]; return np.where((near_[:, None] & (w > 0))[..., None], mid + D * np.maximum(r, reach(D) + 0.05)[..., None], S)


def upward(h, o):
    """Strands over the brow that fall on the forehead are laid back over the head."""
    at = o.data.attributes["position"].data; P = np.empty(len(at) * 3, np.float32); at.foreach_get("vector", P); S = (P.reshape(len(o.data.curves), -1, 3) - np.array(h.at)) / h.size; mid, reach = round_head(h); z0 = S[:, :1, 2]; low = (S[:, 0, 1] < -4.5) & (S[..., 2] < z0 - 0.05).any(1)
    Q = S[low]; Q[..., 2] = z0[low] + np.abs(Q[..., 2] - z0[low]); d = Q - mid; r = np.linalg.norm(d, axis=2); D = d / r[..., None]; S[low] = mid + D * np.maximum(reach(D) + 0.12, np.minimum(r, reach(D) + 0.5))[..., None]; at.foreach_set("vector", (S * h.size + np.array(h.at)).astype(np.float32).ravel())


def coil(f, h, hex, c, rad, seed=0):
    """A heavy knot of hair, wound round itself at the back of the head."""
    rnd = np.random.default_rng(seed); n = 7000; t = np.linspace(0, 1, 26)[None]; A = np.array((0, 0.62, 0.785)); U_ = np.array((1.0, 0, 0)); W = np.cross(A, U_); a0 = rnd.uniform(0.25, 2.2, n); a0 = a0 + 0.62 * (np.round(a0 * 3.2) / 3.2 - a0); al = a0[:, None] + 0.30 * (0.5 - t) + 0.05 * np.sin(5 * t + a0[:, None] * 9); q = rnd.uniform(0, 6.2832, n)[:, None] + 2.7 * t
    r = 1 + 0.09 * np.cos((al - a0[:, None] + 0.0) * 9) + rnd.normal(0, 0.012, n)[:, None] - 0.10 * np.abs(np.sin(a0 * 3.2 * math.pi))[:, None]; P = np.array(c) + ((A * np.cos(al)[..., None]) + (U_ * np.cos(q)[..., None] + W * np.sin(q)[..., None]) * np.sin(al)[..., None]) * np.array(rad) * r[..., None]
    m = len(h.parts); h.add(ball(c, tuple(x * 0.90 for x in rad), paint(hex)), strands_object(P, hair_paint(lit(hex), root=0.60), 0.048)); f.on("head", h.parts[m:])


def ringlet(f, h, hex, line, r=0.85, seed=0):
    """A long lock that winds down beside the neck and thins out."""
    rnd = np.random.default_rng(seed); C = np.array([tuple(p) for p in spline(line, 16)]); k = len(C); t = np.linspace(0, 1, k)[None]; n = 620; w, b = rnd.uniform(0, 6.2832, n)[:, None], np.sqrt(rnd.random(n))[:, None]; big = r * np.clip(3 * t, 0.25, 1) * (1 - 0.70 * t ** 2); q = 3.6 * 6.2832 * t + seed; stop = rnd.uniform(0.80, 1.0, n)[:, None]
    P = C[None] + np.stack([big * (0.8 * np.cos(q) + 0.95 * b * np.cos(w)), big * (0.8 * np.sin(q) + 0.95 * b * np.sin(w)), 0 * q + 0.5 * big * b * np.sin(w + 1)], -1); i = np.clip(t * stop * (k - 1), 0, k - 1.001); j = i.astype(int); u = (i - j)[..., None]; row = np.arange(n)[:, None]; m = len(h.parts); h.add(strands_object(P[row, j] * (1 - u) + P[row, j + 1] * u, hair_paint(lit(hex), root=0.60), 0.045)); f.on("head", h.parts[m:])


def tower(f, h, hex, seed=0):
    """Hair combed up over a cushion, in long sweeps from the brow and the nape to the top."""
    n = 26000; rnd = np.random.default_rng(seed); mid, root, _ = scalp(h, n, seed); cy = 1.0; q = np.arctan2((root[:, 1] - cy) / 9.6, root[:, 0] / 7.6); r0 = np.hypot(root[:, 0] / 7.6, (root[:, 1] - cy) / 9.6); deep = rnd.random(n); lock_ = np.round(q * 5 + 1.5 * np.sin(root[:, 2])); own = np.sin(lock_ * 12.9 + seed); top = 22.35 - 3.8 * deep ** 2 + 0.25 * (own - 1); t = np.linspace(0, 1, 26)[None]; z = root[:, 2][:, None] * (1 - t) + top[:, None] * t
    prof = np.interp(z, [-8, 3, 7, 11, 15, 18, 20, 21.4, 22.4], [1.02, 1.06, 1.09, 1.10, 1.06, 0.93, 0.70, 0.36, 0.0]) * (1 - 0.10 * deep[:, None]); ease_ = np.clip(t * 4.5, 0, 1); ease_ = ease_ * ease_ * (3 - 2 * ease_); r = (r0[:, None] + 0.01) * (1 - ease_) + prof * ease_ + 0.030 * np.sin(lock_[:, None] * 2.1 + 3 * t) * ease_; a = q[:, None] + (0.42 + 0.16 * own[:, None]) * t ** 1.3
    S = np.stack([7.6 * r * np.cos(a), cy + 2.4 * np.clip((z - 8) / 12, 0, 1) + 9.6 * r * np.sin(a) * np.interp(z, [6, 16], [1, 0.84]), z], -1); m = len(h.parts); h.add(lathe([(7.0, 6.5), (7.4, 11), (7.1, 15), (6.0, 18), (3.0, 20.2), (0.1, 20.8)], paint(0xa8a298), 48, (0, 2.4, 0), wobble=lambda q, k: 1.0 + 0.14 * abs(math.sin(q)))); f.on("head", h.parts[m:]); combed(f, h, hex, soft_line(h, S, seed), seed, 0.60, 110, 0.2)


def rolled(x, z, hex, seed=0):
    """A curl of a wig: hair wound round a finger, one looks into its dark end from the front and from the side."""
    rnd = np.random.default_rng(seed); n = 1500; t = np.linspace(0, 1, 48)[None]; s = rnd.uniform(-1, 1, n)[:, None]; s = s + 0.60 * (np.round(s * 4) / 4 - s); A = np.array((x * 0.62, -0.785, 0.0)); U_ = np.array((0, 0, 1.0)); W = np.cross(A, U_); r = (0.62 + 0.90 * t + rnd.uniform(0, 0.10, n)[:, None]) * (1 - 0.15 * s ** 2) * (1 - 0.05 * np.cos(s * 4 * 6.2832)); q = 2.0 + 10.0 * t + rnd.normal(0, 0.12, n)[:, None]; s = s * (1 - 0.10 * (1 - t))
    c = np.array((x * 8.3, 0.6, z)); P = c + A * (1.75 * s)[..., None] + U_ * (r * np.sin(q))[..., None] + W * (r * np.cos(q))[..., None]; dark = paint(0x2a2624); return [strands_object(P, hair_paint(hex, root=0.55), 0.052), tube([V(c - A * 1.5), V(c + A * 1.25)], [0.60] * 2, dark, seg=20, n=2)]


def wear(f, h, *things): n = len(h.parts); [h.add(o) for o in flat(things)]; [o.__setitem__("worn", 1) for o in h.parts[n:]]; f.on("head", h.parts[n:])


def stand_collar(f, outer, lining=None, tall=0.15, flare=0.075, gape=0.62, points=0.35, r=0.096):
    """A high collar that stands open round the back of the head: velvet outside, silk inside."""
    n, m = 48, 9; wx, wy, z0 = build(f)
    def sheet_(e, mat):
        P = [V(((r * wx + flare * t ** 1.4 + e) * math.sin(q), 0.020 - (r * 0.93 * wy + flare * 0.9 * t ** 1.4 + e) * math.cos(q), 1.425 - z0 - 0.016 * math.cos(q) + tall * t * (0.80 + 0.20 * math.cos(math.pi * u) + points * abs(u) ** 6))) for u in np.linspace(-1, 1, n) for q in [math.pi + u * (math.pi - gape)] for t in np.linspace(0, 1, m)]
        o = mesh(P, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.005; return o
    f.on("chest", sheet_(0.0, outer), sheet_(-0.008, lining or paint(TEAM)))


def lined_cape(f, outer, low=0.30, wide=0.30, seed=2, lining=None, clasp=True):
    """A cape of velvet with silk inside: the silk is a second cape, a finger's breadth nearer to the body."""
    n = len(f.ties); cape(f, outer, low, wide, seed); o, weigh, _ = f.ties[n]
    for x, *_ in f.ties[n + 1:]: bpy.data.objects.remove(x)  # the band over the chest that a soldier's cape has
    del f.ties[n + 1:]; wx, wy, z0 = build(f); y = on_front(f); f.on("chest", tube([((0.150 + 0.014 * abs(math.sin(q))) * wx * math.sin(q), 0.02 - (0.112 + 0.012 * (math.cos(q) < 0)) * wy * math.cos(q), 1.428 - z0 - 0.022 * abs(math.sin(q))) for q in np.linspace(1.35, 4.93, 34)], [(0.010 + 0.016 * math.sin(math.pi * i / 33) ** 0.5, 0.008) for i in range(34)], outer, seg=12, n=1, side=(0, 0, 1)))
    if clasp: at = [V((x, y(x, z) - 0.010, z)) for x, z in ((u * 0.128 * wx, 1.378 - z0 - 0.050 * (1 - u * u)) for u in np.linspace(-1, 1, 11))]; f.skin(["chest"], tube(at, [0.0055] * 11, silver(), seg=8, n=2), [ball(at[i], (0.019, 0.009, 0.019), silver()) for i in (0, 10)])
    d = o.copy(); d.data = o.data.copy(); bpy.context.scene.collection.objects.link(d); d.data.materials[0] = lining or paint(TEAM); P = np.empty(len(d.data.vertices) * 3, np.float32); d.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); P[:, 0] *= 0.985; P[:, 1] -= 0.016; d.data.vertices.foreach_set("co", P.ravel()); f.by(weigh, d); return o


def long_coat(f, mat, hem=0.40, wide=0.98, seed=3, slit=0.85, lining=None, out=0.105, trim=None):
    """A coat to the calves, buttoned to the waist and open below, so that the silk inside shows at every step. Its fighter needs person(…, skirt=(top, hem))."""
    top = f.rig.skirt_span[0]; coat(f, mat, top - 0.02, wide, seed, fold=0.9, rag=0.0); k = lambda z: max(0, (top - z) / (top - hem)) ** 0.8; d = build(f)[1] / build(f)[0]; w = wide * build(f)[0]; zs = [top + 0.010, *(top - (top - hem) * q for q in (0.2, 0.5, 0.8, 1.0))]; weigh = skirt_weights(f.rig, top, hem)
    n, m = 36, 90
    def side(e, m_, low=0.0):
        P = []
        for i in range(n + 1):
            z = float(np.interp(i / n, np.linspace(0, 1, 5), zs)) + low * (i == n); g = k(z); open_ = 0.05 + slit * g ** 0.8
            for j in range(m + 1):
                q = open_ + (2 * math.pi - 2 * open_) * j / m; fold = (0.030 * g * (math.cos(9 * q + seed) + 0.5 * math.cos(5 * q + 2 * seed + 4 * z)) + 0.02 * g * math.sin(3 * q + seed)) * 0.6; r = 1 + fold; P.append(V(((0.170 * w + out * g + e) * r * math.sin(q), 0.02 - (0.136 * w * d + out * g + e) * r * math.cos(q), z)))
        o = mesh(P, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], m_); o.modifiers.new("t", "SOLIDIFY").thickness = 0.006; f.by(weigh, o); return P
    P = side(0.0, mat); side(-0.012, lining or paint(TEAM))
    if trim: f.by(weigh, *[tube([P[i * (m + 1) + j] for i in range(0, n + 1, 3)], [(0.005, 0.011)] * (n // 3 + 1), trim, seg=8, n=1) for j in (0, m)], tube([P[n * (m + 1) + j] for j in range(0, m + 1, 2)], [(0.005, 0.010)] * (m // 2 + 1), trim, seg=8, n=1))
    f.skin(["pelvis", "spine"], *belt(top + 0.004, 0.176 * w, 0.141 * w * d, leather(0x1f1a1a)))


def on_front(f):
    """Tells how far forward the cloth of the chest is at (x, z)."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); cloth = f.under.evaluated_get(dg); return lambda x, z: (lambda hit: hit[1].y if hit[0] else -0.150)(cloth.ray_cast((x, -1.0, z), (0, 1, 0)))


def buttons(f, xs=(-0.045, 0.045), z=(1.06, 1.33), n=6, mat=None, r=0.0095):
    y = on_front(f); f.skin(["spine", "chest"], [ball((x, y(x, h) - 0.003, h), (r, r * 0.6, r), mat or silver()) for h in np.linspace(*z, n) for x in xs])


def waistcoat(f, mat, wide=0.075, z=(1.00, 1.38), gap=0.007):
    """The silk front between the two halves of an open coat."""
    y = on_front(f); n, m = 24, 13; P = [V((x, y(x, h) - gap, h)) for h in np.linspace(*z, n) for t in np.linspace(-1, 1, m) for x in [t * wide * (0.62 + 0.38 * ((h - z[0]) / (z[1] - z[0])))]]; o = mesh(P, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.006; f.skin(["spine", "chest"], o)


def frill(c, axis, r0, r1, long, mat, waves=9, seed=0):
    """A ruffle of lace: it starts as a ring round `c` and falls open along `axis` in soft waves."""
    d = V(axis).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); n, m = 22 * waves, 9; P = []
    for t in np.linspace(0, 1, m):
        for q in np.linspace(0, 2 * math.pi, n, endpoint=False): a = waves * q + seed + 0.8 * math.sin(2 * q + seed); e = q + 0.32 / waves * t * math.sin(2 * a); P.append(V(c) + d * long * (t - 0.10 * t * math.cos(a)) + (u * math.cos(e) + v * math.sin(e)) * (r0 + (r1 - r0) * math.sin(1.9 * t) / 0.946 * (1 + 0.0 * t) + 0.105 * r1 * t ** 0.8 * math.sin(a)))
    o = mesh(P, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.0026; return o


def millstone(f, r=0.128, tall=0.030, folds=26, mat=None):
    """A starched ruff: one long band of linen laid in figures of eight round the neck."""
    n, m = folds * 14, 8; P = []
    for t in np.linspace(0, 1, m):
        for q in np.linspace(0, 2 * math.pi, n, endpoint=False): a = folds * q; e = q + 0.55 / folds * t * math.sin(2 * a); d = 0.074 + (r - 0.074) * t; P.append(V((d * math.sin(e), 0.018 - d * 0.98 * math.cos(e), 1.462 - 0.024 * math.cos(q) * (0.4 + t) + tall * (0.25 + 0.75 * t ** 0.7) * math.cos(a) * 0.5)))
    o = mesh(P, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], mat or lace()); o.modifiers.new("t", "SOLIDIFY").thickness = 0.0024
    f.skin(["chest", "neck"], tube([(0.080 * math.sin(q), 0.018 - 0.078 * math.cos(q), 1.452 - 0.012 * math.cos(q)) for q in np.linspace(0, 6.283, 30)], [(0.026, 0.008)] * 30, mat or lace(), seg=10, n=1, side=(0, 0, 1))); f.on("neck", o)


def lace_cuffs(f, k=1.0, hands="LR"):
    for i, s in enumerate(hands): a, b = joint(f, f"fore{s}"), joint(f, f"hand{s}"); d = b - a; f.on(f"fore{s}", frill(a.lerp(b, 0.84), d, 0.040, 0.066 * k, 0.075 * k, lace(), 9, i), frill(a.lerp(b, 0.80), d, 0.043, 0.058 * k, 0.055 * k, lace(), 8, i + 2))


def turned_cuffs(f, mat, r=1.0, hands="LR"):
    for s in hands: a, b = joint(f, f"fore{s}"), joint(f, f"hand{s}"); f.on(f"fore{s}", tube([a.lerp(b, k) for k in (0.55, 0.60, 0.82, 0.86)], [x * r for x in (0.058, 0.066, 0.060, 0.052)], mat, seg=28, n=2))


def jabot(f, k=1.0):
    """A neckcloth, knotted once, with two falls of lace that lie on the chest in soft pleats."""
    y = on_front(f); flat_ = [min(y(x, z) for x in (-0.02, 0, 0.02)) for z in np.linspace(1.44, 1.16, 15)]; front = lambda z: float(np.interp(-z, np.linspace(-1.44, -1.16, 15), flat_)); out = []
    for i, (z0, long, w0, w1) in enumerate(((1.408, 0.175, 0.016, 0.052), (1.412, 0.110, 0.018, 0.047))):
        n, m = 14, 61; P = []
        for t in np.linspace(0, 1, n):
            for u in np.linspace(-1, 1, m): a = 3.5 * math.pi * u + 0.7 * i + 0.5 * math.sin(3 * t + i); w = (w0 + (w1 - w0) * t ** 0.65) * k; z = z0 - long * k * t * (1 - 0.10 * u * u) + 0.007 * t * math.cos(a); P.append(V((u * w + 0.004 * t * math.sin(2 * a), front(z) - 0.012 - 0.011 * i + 0.016 * u * u * t - 0.0075 * t ** 0.6 * (1 + math.cos(a)), z)))
        o = mesh(P, [(a * m + b, a * m + b + 1, (a + 1) * m + b + 1, (a + 1) * m + b) for a in range(n - 1) for b in range(m - 1)], lace()); o.modifiers.new("t", "SOLIDIFY").thickness = 0.0026; out.append(o)
    f.skin(["chest"], out, ball((0, front(1.415) - 0.020, 1.418), (0.023 * k, 0.017, 0.019), lace()), tube([(0.086 * math.sin(q), 0.018 - 0.080 * math.cos(q), 1.455 - 0.012 * math.cos(q)) for q in np.linspace(0, 6.283, 30)], [(0.024, 0.010)] * 30, lace(), seg=10, n=1, side=(0, 0, 1)))


def sleeve_heads(f, mat, r=1.0):
    """The sleeve gathered into the shoulder of the coat; it covers the seam whatever the arm does."""
    for s in "LR": a, b = joint(f, f"arm{s}"), joint(f, f"fore{s}"); f.skin(["chest", f"arm{s}"], rumple(tube([a.lerp(b, k) for k in (-0.20, -0.06, 0.10, 0.26, 0.38)], [x * r for x in (0.080, 0.097, 0.097, 0.086, 0.062)], mat, seg=36, n=9), (a, a.lerp(b, 0.2), a.lerp(b, 0.38)), 0.006 * r, 1))


def stockings(f, shoe, pale=0xb9b3a8, breeches=None, r=(0.086, 0.064, 0.044)):
    trousers(f, paint(pale), shoe, r=r, tall=5, size=0.94, crease=0.45)
    if breeches:
        for s in "LR": hip, knee, ankle = (joint(f, n + s) for n in ("thigh", "shin", "foot")); f.skin([f"thigh{s}", f"shin{s}"], rumple(tube([hip + V((0, 0, 0.05)), hip.lerp(knee, 0.5), knee, knee.lerp(ankle, 0.16)], [r[0] + 0.014, r[0] + 0.004, r[1] + 0.016, r[1] + 0.004], breeches, seg=36, n=14), (hip, knee, ankle), 0.009, 1.0)); f.on(f"shin{s}", tube([knee.lerp(ankle, 0.15), knee.lerp(ankle, 0.19)], [r[1] + 0.009] * 2, silver(), seg=24))


# ------------------------------------------------------------------ the first eight

def fluted(f, plate_, edge, size=1.0):
    """Breast and back, closed at the waist, with ribs that fan out upwards like the vault of a chapel."""
    rows = [(0.985, 0.186, 0.152, 0.02), (1.03, 0.180, 0.150, 0.02), (1.14, 0.206, 0.178, 0.010), (1.26, 0.218, 0.188, 0.006), (1.35, 0.202, 0.160, 0.012), (1.412, 0.146, 0.124, 0.016)]; n = 260; rings, R_ = [], spline(rows, 8)
    for i, (z, a, b, y) in enumerate(R_): t = i / (len(R_) - 1); rings.append([V((math.sin(q) * a * k * size, y - math.cos(q) * b * k * size, z)) for q in np.linspace(0, 2 * math.pi, n, endpoint=False) for k in [1 + 0.026 * math.sin(math.pi * min(1, t * 1.08)) ** 0.5 * (abs(math.cos(10 * q)) ** 0.7 - 0.5) + 0.05 * math.exp(-(math.sin(q / 2) / 0.05) ** 2)]])
    o = mesh([p for r in rings for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)], plate_); o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
    f.skin(["spine", "chest"], o, [tube(r[::4] + r[:1], [0.0075] * (n // 4 + 1), edge, seg=8, n=1) for r in (rings[0], rings[-1])])
    for i in range(3): z = 0.975 - 0.055 * i; f.skin(["pelvis", "spine"], tube([(math.sin(q) * (0.184 + 0.012 * i) * size, 0.02 - math.cos(q) * (0.150 + 0.012 * i) * size, z) for q in np.linspace(0, 6.283, 60)], [(0.036, 0.007)] * 60, plate_, seg=10, n=1, side=(0, 0, 1)))


def spired(plate_, edge, visor=False):
    """A fluted helmet that rises to a point like a small tower, with a tail over the neck."""
    n = 96; prof = spline([(9.5, 1.2), (9.6, 4.6), (9.0, 8.6), (6.6, 12.8), (3.2, 16.6), (1.1, 21.0), (0.35, 25.0)], 6)
    def ring(r, z, i): t = i / (len(prof) - 1); back = max(0.0, 1 - t * 5); return [V((r * m_ * math.cos(q), 0.9 + r * 1.08 * m_ * math.sin(q) + 3.4 * back * max(0, math.sin(q)) ** 2, z - (2.6 * back * max(0, math.sin(q)) if back else 0))) for q in np.linspace(0, 2 * math.pi, n, endpoint=False) for m_ in [1 + 0.035 * (abs(math.cos(9 * q)) ** 0.7 - 0.5) * min(1, t * 6)]]
    bowl = loft([ring(r, z, i) for i, (r, z) in enumerate(prof)], plate_); bowl["room"] = (8.6, 9.4, 0.9, 1.6, 99, 11.4)
    out = [bowl, tube([p + V((0, 0, 0.1)) for p in ring(9.62, 1.2, 0)[::2] + ring(9.62, 1.2, 0)[:1]], [0.42] * (n // 2 + 1), edge, seg=8, n=1), ball((0, 0.9, 25.0), 0.85, edge)]
    if kit.fine and not visor: [setattr(p.co, "z", p.co.z + 1.7) for o in out for p in o.data.vertices]; bowl["room"] = (8.6, 9.4, 0.9, 3.3, 99, 13.1); headgear.dents(bowl, 0.07); return headgear.fitted(out, lambda q: 2.9 - 2.6 * max(0, math.sin(q)), 9.4, 10.4, 0.9, edge, paint(0x4a2028), 0x2a2222)
    if visor: V_ = lambda q, z, r: V((r * math.sin(q), 0.9 - r * 1.16 * math.cos(q), z)); m = 26; P = [V_(q, z, 10.2 + 1.9 * math.exp(-(q / 0.35) ** 2) * k) for z, k in ((4.6, 0.2), (2.6, 0.6), (1.4, 0.8)) for q in np.linspace(-1.35, 1.35, m)]; Q = [V_(q, z, 10.0 + 2.6 * math.exp(-(q / 0.32) ** 2) * k - max(0, -z - 4) * 0.25) for z, k in ((0.5, 0.9), (-2.5, 1.0), (-6.0, 0.8), (-9.5, 0.4)) for q in np.linspace(-1.35, 1.35, m)]; grid = lambda S: mesh(S, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(S) // m - 1) for j in range(m - 1)], plate_); parts = [grid(P), grid(Q)]; [setattr(o.modifiers.new("t", "SOLIDIFY"), "thickness", 0.5) for o in parts]; out += parts + [tube(Q[:m], [0.26] * m, edge, seg=8, n=1)] + [ball(V_(x * 1.3, 2.4, 10.4), 1.2, edge) for x in (-1, 1)] + [tube([V_(q, z - 0.7, 12.0 - 0.8 * abs(q) * 3), V_(q, z + 0.7, 12.0 - 0.8 * abs(q) * 3)], [0.22] * 2, paint(0x08080a), seg=6) for q in (-0.30, -0.20, 0.20, 0.30) for z in (-3.6, -6.0)]
    return out


def blood_knights(v):
    """Black plate fluted like a chapel, on horses that only eat meat. They bow before they charge."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.70), rig=Mounted(ELF, Steed(HORSE))); f.size = 0.80; g = f.rig; bk, st, team = black_steel(), silver(), paint(TEAM); arch = lambda y, z, k: [(y + a * k, z + b * k) for a, b in ((-0.07, 0), (0.07, 0), (0.07, 0.15), (0.045, 0.21), (0, 0.27), (-0.045, 0.21), (-0.07, 0.15))]
    horse(f, ((0x211d1f, 0x171416), (0x2a2526, 0x1c191a), (0x1d1b20, 0x141216), (0x262122, 0x1a1617))[w], 0x121013, 0.5, girth=0.98, leg=1.02, seed=w); caparison(f, paint(0x26222a), 0.66, team, st, [(arch(y, 0.86, 1.0), team) for y in (0.30, 0.50)] + [(arch(-0.46, 0.92, 0.9), team)]); chanfron(f, bk, st); P0 = V(g.steed.J["poll"]); f.on("muzzle", spike(P0 + V((0, -0.115, 0.02)), (0, -0.75, 0.75), 0.17, 0.016, st)); tack(f, leather(0x1f1a1a))
    trousers(f, mail(0x55575e), bk, tall=18, size=0.95)
    for s in "LR":
        f.on(f"shin{s}", knee_plate(g, s, bk, 1.05), greave(g, s, bk)); f.on(f"thigh{s}", tube([joint(f, f"thigh{s}").lerp(joint(f, f"shin{s}"), t) + V((0, -0.012, 0)) for t in (0.25, 0.6, 0.92)], [0.100, 0.092, 0.076], bk, seg=24)); f.on(f"shin{s}", [tube([joint(f, f"shin{s}").lerp(joint(f, f"foot{s}"), t) + V((x, -0.076 + 0.012 * abs(x) * 40 * 0.2, 0)) for t in (0.18, 0.85)], [0.004] * 2, st, seg=6) for x in (-0.02, 0.02)])
    coat(f, paint(0x26222a), 0.74, 0.97, 5 + w, edge=team); fluted(f, bk, st); sleeves(f, mail(0x55575e), 0.96, glove=bk); shoulders(f, bk, 1.06, 3, st)
    for s in "LR": f.on(f"fore{s}", bracer(g, s, bk, (0.064, 0.050), (0.30, 0.98))); c = joint(f, f"arm{s}"); m = 1 if s == "L" else -1; f.on(f"delt{s}", spike(c + V((0.035 * m, 0, 0.075)), (0.25 * m, 0.15, 1), 0.11, 0.013, st))
    lined_cape(f, paint(0x1d1a20), 0.72, 0.25, 3 + w, clasp=False); stand_collar(f, bk, bk, 0.085, 0.045, 0.9, 0.1); h = visage(f, (2, 0, 3, 5)[w], "short", beard=(2.2, None, None, None)[w], only="chin"); wear(f, h, spired(bk, st, v == "b")); f.skin(["neck", "chest"], tube([joint(f, "neck") + V((0, 0.0, z)) for z in (-0.02, 0.05, 0.12)], [0.092, 0.076, 0.080], mail(0x55575e), seg=30, n=5)) if v == "b" else None
    top = head_at(f) + V((0, 0.012, HEAD * 21.0)); g.hang("plume", "head", tuple(top), tuple(top + V((0, 0.30, -0.10))), 30, 5, 0.6); f.by(lambda P: (lambda k: {"head": 1 - k, "plume": k})(np.clip(np.linalg.norm(P - np.array(top), axis=1) / 0.16, 0, 1)), crest(hair_paint(TEAM), [(top + V((0, 0.012, -0.012 * i)), (0.25 * math.sin(i * 2.1), 0.9, 0.6 - 0.2 * i)) for i in range(4)], 0.34))
    flag = [tube([(0, 0.004, 1.52), (0.0, 0.10, 1.50 + 0.05 * i), (0.02 * i, 0.24, 1.46 + 0.07 * i), (0.0, 0.42, 1.42 + 0.10 * i)], [(0.004, 0.045), (0.004, 0.048), (0.004, 0.034), (0.003, 0.004)], team, seg=10, n=5, side=(0, 0, 1)) for i in (-1, 1)]; [o.data.transform(Matrix.Rotation(math.radians(55), 4, "Z")) for o in flag]
    L = [tube([(0, 0, -0.75), (0, 0, -0.16), (0, 0, 1.62)], [0.022, 0.026, 0.015], paint(0x8d8274, kind="leather", grain=0.6), seg=14), lathe([(0.018, 0.17), (0.075, 0.10), (0.082, 0.085), (0.020, 0.12)], bk, 32), plate([(0, 1.98), (0.030, 1.76), (0.012, 1.60), (-0.012, 1.60), (-0.030, 1.76)], 0.016, st, 0.006), *flag]
    f.on("handR", held(g, "R", L, 1.25)); f.trail = blade_line(g, "R", 1.35, 1.92); f.thrusts = True; f.moves, f.guard = ride(dict(handR=(-0.38, -0.14, 1.12), haftR=(-0.20, -0.16, 1), handL=(0.18, -0.36, 1.10), haftL=(-0.3, -1, 0.3), elbowL=(1, 0.4, -0.4), spine=(1, 0, 0)), blow="lance")
    f.moves["attack"] = moves.amend(f.moves["attack"], {1: dict(spine=(26, 0, 4), head=(18, 0, -6), crane=(24, 0, 0), nod=(14, 0, 0), handR=(-0.36, -0.08, 1.12), haftR=(-0.16, -0.34, 1), hoofFR=(0, -0.12, 0.10))}); return f


def rapier(length=0.98):
    """A long thin blade behind a basket of silver bars."""
    st, m = silver(), steel(); bars = [tube([(0.030 * math.cos(q), 0.030 * math.sin(q), 0.085), (0.056 * math.cos(q + 0.5), 0.056 * math.sin(q + 0.5), 0.045), (0.046 * math.cos(q + 1.1), 0.046 * math.sin(q + 1.1), -0.005), (0.016 * math.cos(q + 1.6), 0.016 * math.sin(q + 1.6), -0.075)], [0.0045] * 4, st, seg=6, n=5) for q in np.linspace(0, 5.24, 6)]
    return [tube([(0, 0, 0.05), (0, 0, 0.30), (0, 0, length * 0.8), (0, 0, length)], [(0.0125, 0.006), (0.0115, 0.0055), (0.0075, 0.004), 0.001], m, seg=8, n=3, side=(1, 0, 0)), tube([(0, 0, 0.06), (0, 0, -0.08)], [0.0125, 0.011], leather(0x1c1718), seg=12), ball((0, 0, -0.095), 0.019, st), tube([(-0.115, 0, 0.082), (0, 0, 0.080), (0.115, 0, 0.082)], [0.007, 0.009, 0.007], st, seg=8), lathe([(0.012, 0.100), (0.044, 0.088), (0.050, 0.078), (0.014, 0.090)], st, 28), *bars]


def courtiers(v):
    """Lace cuffs, rapiers and three hundred years of practice. The party followed them out."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.50)); g = f.rig; team = paint(TEAM); vel = paint((0x211b26, 0x2b1b22, 0x1c2028, 0x261f1c)[w]); stockings(f, leather(0x1a1617), breeches=vel); long_coat(f, vel, 0.52, 0.94, 4 + w, slit=1.15, out=0.135, trim=silver()); waistcoat(f, team, 0.080); buttons(f, (-0.085, 0.085), (1.03, 1.30), 6); f.skin(TORSO, *fit(f, sash([(-0.17, 0.12, 1.38), (-0.17, -0.02, 1.43), (-0.11, -0.16, 1.33), (0.01, -0.19, 1.18), (0.14, -0.14, 1.05), (0.18, 0.02, 1.00), (0.10, 0.17, 1.10)], 0.036, team, w))); jabot(f)
    sleeves(f, vel, 0.90, skin=FACES[(5, 1, 4, 7)[w]]["skin"], curl=(None, EASY)); sleeve_heads(f, vel, 0.90); turned_cuffs(f, team); lace_cuffs(f, 1.15); stand_collar(f, vel, team, 0.085, 0.040, 0.75, 0.15)
    k = (5, 1, 4, 7)[w]; powder = 0xd2ccc4; HAIR_ = HAIR[k]; h = Head(heads.face(**{**FACES[k], "scalp": powder, **({5: dict(jaw=0.82), 4: dict(jaw=0.92, chin=0.86), 7: dict(jaw=0.88)}.get(k, {}) if kit.fine else {})}), head_at(f)); h.brows(HAIR_, 0.8); h.lashes(); h.shaved(); f.on("head", h.parts)
    if k == 1 and kit.fine: tower(f, h, powder, w)
    elif k == 1: f.on("head", h.hair(powder, 4.4, count=30000, back=(0, 0.6, 0.9), sides=(0.2, 0.9), lift=0.12, seed=w)); n = len(h.parts); h.add(ball((0, 3.4, 13.0), (6.4, 6.6, 7.6), paint(powder))); f.on("head", h.parts[n:], fur(h.parts[n], hair_paint(powder), 12000 if kit.fine else 3600, 0.030, flow=(0.1, 0.4, 0.9), lift=0.10, thick=0.0010 if kit.fine else 0.003, clump=0.6))
    else:
        n = len(h.parts); tresses(f, h, powder, 0.22, w, 0.30)
        if kit.fine: upward(h, h.parts[n])
    curl = lambda x, z: tube([(x * 7.6, 0.5 + 1.7 * math.cos(q), z + 1.5 * math.sin(q)) for q in np.linspace(0, 6.283, 14)], [0.95] * 14, paint(0xc6c0b8), seg=10, n=1); wear(f, h, [rolled(x, z, powder, w + i) if kit.fine else curl(x, z) for x in (-1, 1) for i, z in enumerate((2.6, -0.7))], [tube([(0, 11.2, 0.8), (x * 3.0, 11.8, 2.0), (x * 4.6, 12.0, -0.6), (0, 11.4, 0.2)], [(0.5, 1.3), (0.5, 1.7), (0.5, 1.4), (0.4, 0.8)], team, seg=8, n=5) for x in (-1, 1)])
    f.on("handR", held(g, "R", rapier(), 1.25)); f.trail = blade_line(g, "R", 0.35, 0.98); f.thrusts = True; f.on("pelvis", scabbard((0.175, 0.05, 0.98), 0.90))
    guard = dict(STAND, hips=(0, 0, -30), spine=(-2, 0, -12), head=(0, 0, 34), footL=(-0.02, 0.10, 0), footR=(0.03, -0.16, 0), stepR=(0, 0, 14), stepL=(0, 0, 34), handR=(-0.32, -0.42, 1.16), haftR=(-0.62, -0.45, 0.72), handL=(0.25, 0.16, 1.04), haftL=(0.5, 0.3, -1), elbowL=(1, 0.5, 0)); march = dict(guard, hips=(0, 0, -6), spine=(1, 0, -4), head=(0, 0, 8), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0), stepL=(0, 0, 0), handL=(0.30, 0.10, 1.00), handR=(-0.36, -0.30, 1.06), haftR=(-0.35, -0.2, 1))
    lunge = dict(root=(0.02, -0.36, -0.22), hips=(6, 0, 10), spine=(10, 0, 14), head=(-10, 0, -20), footR=(-0.02, -0.62, 0), footL=(0, 0.16, 0.02), stepL=(16, 0, 30), stepR=(0, 0, 4), handR=(-0.10, -0.62, 1.42), haftR=(-0.16, -1, 0.06), elbowR=(-1, 0.4, -0.2), handL=(0.50, 0.34, 1.10), haftL=(0.6, 0.6, 0.3))
    attack = moves.keys(guard, (0, {}), (1 / 8, dict(root=("+", 0, 0.03, -0.03), handR=(-0.36, -0.40, 1.30), haftR=(-0.30, -0.3, 1), spine=(2, 0, -14))), (2 / 8, dict(root=(0, 0.10, -0.10), spine=(-6, 0, -20), handR=(-0.38, -0.18, 1.40), haftR=(-0.42, -0.95, 0.20), elbowR=(-1, 0.5, 0.2), footR=(0.02, -0.12, 0.06), handL=(0.42, 0.10, 1.58))), (3 / 8, dict(lunge, root=(0, -0.12, -0.10), footR=(0, -0.44, 0.12), handR=(-0.26, -0.44, 1.42))), (4 / 8, lunge), (5 / 8, dict(lunge, root=(0.02, -0.39, -0.24), handR=(-0.08, -0.64, 1.40))), (6 / 8, dict(root=(0, -0.18, -0.12), footR=(0, -0.42, 0.04), handR=(-0.28, -0.44, 1.26), haftR=(-0.55, -0.70, 0.45))), (7 / 8, dict(root=("+", 0, -0.03, -0.02), footR=(0.02, -0.22, 0))), (1, {})); return settle(f, guard, march, attack)


def billhook(length=0.60):
    """What one cuts a hedge with: a broad blade with a beak."""
    m = steel(); L = length; edge = [(0.030, 0.10), (0.052, 0.24 * L + 0.10), (0.050, 0.55 * L + 0.08), (0.085, 0.80 * L + 0.08), (0.120, 0.86 * L + 0.06)]; back = [(0.070, 0.98 * L + 0.06), (0.0, 0.94 * L + 0.06), (-0.030, 0.72 * L + 0.06), (-0.024, 0.10)]
    return [plate([(x, z) for x, z in clay.curve(edge, 5)] + [(x, z) for x, z in clay.curve(back, 5)], 0.013, m, 0.005), tube([(0, 0, 0.12), (0, 0, 0.0), (0.006, 0, -0.14)], [(0.017, 0.014), (0.016, 0.014), (0.020, 0.016)], paint(0x9a7446, kind="leather", grain=0.7), seg=12), tube([(0, 0, 0.09), (0, 0, 0.13)], [0.021, 0.019], iron(), seg=12)]


def torch(length=0.62):
    return [tube([(0, 0, -0.20), (0.004, 0, 0.1), (0, 0, length * 0.62)], [0.016, 0.018, 0.020], paint(0x7a5a38, kind="leather", grain=0.9), seg=10), tube([(0, 0, length * 0.55), (0, 0, length * 0.68), (0, 0, length * 0.80)], [0.030, 0.042, 0.034], paint(0x2a2018), seg=14, n=5)]


def thralls(v):
    """Villagers with scarves around their necks, very loyal and a little anaemic."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.70)); g = f.rig; team = paint(TEAM); ill = dict(blush=0.0, grime=0.35, lid=0.42, lip=0x8a625a); wool = paint((0x5b4a38, 0x4f5046, 0x63503c, 0x4a4038)[w]); shirt = paint((0xb5a88c, 0xa89c84, 0xbdb096, 0xa2967c)[w])
    trousers(f, wool, leather(0x4a3626), tall=8, wrap=paint(0x8f8468)); coat(f, shirt, 0.70, 1.0, 4 + w); f.skin(["spine", "chest"], over(f, draped([(0.985, 0.186, 0.150, 0.02, 0.5), (1.14, 0.214, 0.166, 0.012, 0.5), (1.30, 0.222, 0.160, 0.012, 0.4), (1.38, 0.198, 0.134, 0.015, 0.2), (1.42, 0.150, 0.118, 0.018, 0)], leather((0x5e4128, 0x4a3524, 0x6a4a2e, 0x443226)[w]), 120, w, 0.04, 8, 0.012), 0.010)); f.skin(["pelvis", "spine"], tube([(0.186 * math.cos(q), 0.02 + 0.152 * math.sin(q), 0.985 + 0.012 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 44)], [(0.052, 0.013)] * 44, team, seg=10, n=1, side=(0, 0, 1)))
    o, tie = flap(g, "sash", (0.13, -0.135, 0.98), 0.055, 0.60, team, w, rag=0.02); f.by(tie, o); skin = (0xc09a86, 0xc7a690, 0xb68e78, 0x9a7562)[w]; sleeves(f, shirt, 1.06, skin=skin, to=0.62)
    look = (dict(age=0.45, frown=0.3, nose=1.12, hook=0.4, cheek=1.12, fat=-0.4, long=1.04, wide=0.96, stubble=0.7, stubble_hex=0x4a3626), dict(her=1.0, age=0.12, jaw=0.86, chin=0.84, brow=0.74, nose=0.82, snub=0.6, lips=1.1, fat=0.2, wide=0.96, freckles=0.7), dict(age=0.9, frown=0.4, nose=1.2, snub=0.4, fat=0.5, jaw=1.08, wide=1.05, stubble=0.5, stubble_hex=0x9a948a), dict(age=0.3, jaw=1.0, nose=1.05, lips=1.25, cheek=1.1, brow=1.05, stubble=0.4, stubble_hex=0x1c1410))[w]
    hue = (0x5a4028, 0x8a5a30, 0x9a9288, 0x1c1614)[w]; h = Head(heads.face(**{**ill, **look, "skin": skin, "scalp": hue, "iris": (0x6a7a7a, 0x5a6a4a, 0x7a8a92, 0x3a2a1c)[w]}), head_at(f)); h.brows(hue, 0.8 if w == 1 else 1.0); h.lashes(); h.beard(hue, 3.4) if w == 2 else h.shaved(); f.on("head", h.parts)
    if w == 1:
        n = len(h.parts); tresses(f, h, hue, 0.24, 3, 0.5)
        if kit.fine: upward(h, h.parts[n])
    else: f.on("head", h.hair(hue, 3.4, count=24000, lift=0.35, curl=0.08, seed=w))
    if w in (0, 2): wear(f, h, cap(paint((0x4a4a42, 0, 0x54402e)[w])))
    scarf(f, team, (0.118, 0.110), 1.468, w, 1.45, 0.34, 1); f.on("handR", held(g, "R", billhook(), 1.25, roll=90)); f.trail = blade_line(g, "R", 0.28, 0.62); stick = held(g, "L", [*torch(), *flames((0, 0, 0.46), 0.052, 0.23, w)], 1.25); f.on("handL", stick[:2]); lamp_in(f, "L", stick[2:])
    guard = dict(STAND, handR=(-0.42, -0.22, 1.06), haftR=(-0.42, 0.10, 1), handL=(0.44, -0.30, 1.30), haftL=(0.22, -0.12, 1), spine=(7, 0, -6), head=(-3, 0, 12)); return goes_out(settle(f, guard, dict(guard, hips=(0, 0, -6), handL=(0.40, -0.34, 1.34), spine=(8, 0, 0)), moves.slash(guard)), "glowL")


def coffin(wide=0.25, tall=1.50, deep=0.13, ajar=False):
    """Oak boards, six sides, brass handles, a cross of nails; stands on its foot, lid towards the enemy, middle at 0."""
    h = tall / 2; out = [(-0.60 * wide, -h), (0.60 * wide, -h), (wide, 0.42 * h), (0.62 * wide, h), (-0.62 * wide, h), (-wide, 0.42 * h)]; wood = paint(0x6a4526, kind="leather", grain=1.0); lid = [(x * 1.05, z * 1.015) for x, z in out]; br = paint(0xb08a3c, metal=True, rough=0.38)
    parts = [place(plate(out, deep, wood, 0.012), (0, 0.075, 0)), place(plate(lid, 0.030, paint(0x7c5430, kind="leather", grain=1.0), 0.010), (0, -0.006, 0), (0, 3 if ajar else 0, 0)), place(plate([(x * 0.78, z * 0.90) for x, z in out], 0.022, paint(0x744d2b, kind="leather", grain=1.0), 0.010), (0, -0.022, 0), (0, 3 if ajar else 0, 0))]
    parts += [tube([(x * a, -0.022, z * c) for (x, z), a, c in ((out[i % 6], 0.955, 0.965) for i in range(7))], [0.007] * 7, br, seg=8, n=1)] + [ball((x * 0.98 + (x2 - x) * t * 0.98, -0.025, (z + (z2 - z) * t) * 0.99), 0.0095, br) for (x, z), (x2, z2) in zip(out, out[1:] + out[:1]) for t in (0.12, 0.5, 0.88)]
    for s in (-1, 1):
        for z in (-0.42, 0.10): x = wide * (0.60 + 0.40 * (z + h) / (1.42 * h)) + 0.006; parts += [tube([(s * x, 0.075, z + 0.055), (s * (x + 0.036), 0.070, z + 0.045), (s * (x + 0.036), 0.070, z - 0.045), (s * x, 0.075, z - 0.055)], [0.0085] * 4, br, seg=8, n=5), *[ball((s * x, 0.075, z + d), (0.007, 0.018, 0.018), br) for d in (-0.055, 0.055)]]
    if ajar: parts += [tube([(wide * 1.00, 0.020, z), (wide * 1.05, -0.006, z), (wide * 1.00, -0.034, z - 0.004), (wide * 0.94, -0.038, z - 0.006)], [0.0095, 0.0095, 0.0085, 0.006], paint(0xc6b8ae, kind="skin"), seg=10, n=4) for z in (0.40, 0.424, 0.448, 0.470)]
    return parts


def pall(wide=0.17, long=0.86, tall=1.50, fringe=None):
    """A cloth of the side's colour laid over the head of the coffin, its end hanging down the lid."""
    n, m = 34, 15; h = tall / 2; way = spline([(0.165, h - 0.22), (0.165, h + 0.010), (0.075, h + 0.026), (-0.040, h + 0.014), (-0.052, h - 0.12), (-0.050, h - long * 0.6), (-0.054, h - long)], 6); P = [V((u * wide * (1 + 0.05 * math.sin(9 * i / len(way))), y - 0.010 * math.cos(u * 8 + 0.2 * i) * min(1, max(0, i - 16) / 8), z)) for i, (y, z) in enumerate(way) for u in np.linspace(-1, 1, m)]; k = len(way)
    o = mesh(P, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(k - 1) for j in range(m - 1)], paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008; return [o] + [tube([P[(k - 1) * m + j], P[(k - 1) * m + j] + V((0, -0.004, -0.045))], [0.006, 0.004], fringe or silver(), seg=6) for j in range(m)]


def top_hat(band=None):
    if kit.fine:  # brushed plush: a short nap, all laid the same way round
        o = headgear.top_hat(paint(0x1a181b, rough=0.55), band or paint(TEAM)); m = o[1].modifiers.new("d", "DISPLACE"); m.strength, m.mid_level = 0.16 * HEAD, 0; return [*o, fur(o[0], hair_paint(0x242126, rough=0.45, root=0.8), 60000, 0.6, where=lambda p, n: (p[:, 2] > 7.5) * 1.0, flow=lambda p: np.stack([-(p[:, 1] - 0.9), p[:, 0], 0 * p[:, 0] - 1.0], 1), lift=0.12, thick=0.035, clump=0.0, stiff=0.0, rough=0.03, steps=4)]
    felt = paint(0x1a181b, rough=0.55); o = lathe([(0.1, 21.4), (7.6, 21.5), (8.9, 21.0), (8.7, 16.0), (8.8, 10.0), (9.3, 6.4), (9.9, 5.8), (13.0, 5.9), (13.6, 6.5), (13.5, 5.7), (9.6, 5.0)], felt, 80, (0, 0.9, 0), wobble=lambda q, k: 1.05 + 0.010 * math.sin(3 * q + 5 * k)); o["room"] = (8.3, 9.0, 0.9, 4.6, 99, 11.8)
    for p in o.data.vertices: r = math.hypot(p.co.x, p.co.y - 0.9); p.co.z += 0.055 * max(0, r - 10) * abs(p.co.x) * 0.6
    return [o, tube([(9.45 * math.cos(q), 0.9 + 9.5 * math.sin(q), 8.4) for q in np.linspace(0, 6.283, 50)], [(0.35, 2.1)] * 50, band or paint(TEAM), seg=8, n=1, side=(0, 0, 1))]


def coffin_bearers(v):
    """Six feet of oak and brass handles between them and the arrows. Someone inside knocks for quiet."""
    w = "abcd".index(v); f = person(skirt=(0.97, 0.62), build=(1.09, 1.08, 0.0)); g = f.rig; cloth, team = paint((0x24222a, 0x2a2627, 0x201f25, 0x2b2824)[w]), paint(TEAM); trousers(f, paint((0x3c3a3e, 0x44403c, 0x36363c, 0x403a36)[w]), leather(0x1c1818), r=(0.100, 0.078, 0.058), tall=9); long_coat(f, cloth, 0.64, 1.0, 4 + w, slit=1.0, lining=paint(0x3a363c), out=0.10); buttons(f, (-0.055, 0.055), (1.05, 1.32), 5, brass()); y = on_front(f); f.skin(["chest"], [tube([(x * 0.050, y(0.05, 1.40) - 0.006, 1.425), (0, y(0, 1.33) - 0.010, 1.31)], [(0.020, 0.005), (0.004, 0.004)], paint(0xcfc8ba), seg=8, side=(1, 0, 0)) for x in (-1, 0, 1)])
    sleeves(f, cloth, 1.08, glove=paint(0xc9c2b4), grip=(1.25, 1.2)); sleeve_heads(f, cloth, 1.08); f.skin(["armR", "armL"], *[tube([joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), k) for k in (0.46, 0.62)], [0.086, 0.081], team, seg=26) for s in "LR"])
    k = (4, 2, 0, 7)[w]; h = visage(f, k, "short", beard=(3.2, None, None, 2.4)[w]); wear(f, h, top_hat()); c = head_at(f)
    for i, x in enumerate((-1, 1)): a = c + V((x * 0.022, 0.135, 0.112)); g.hang(f"weep{i}", "head", tuple(a), (a.x + x * 0.02, a.y + 0.10, a.z - 0.42), 22, 3.5, 0.6); f.by(lambda P, n=f"weep{i}", z=a.z: (lambda t: {"head": 1 - t, n: t})(np.clip((z - P[:, 2]) / 0.10, 0, 1)), tube([a + V((0, -0.008, 0.012)), a + V((x * 0.006, 0.030, -0.12)), a + V((x * 0.016, 0.050, -0.27)), a + V((x * 0.020, 0.080, -0.42))], [(0.003, 0.018), (0.003, 0.026), (0.003, 0.030), (0.003, 0.034)], team, seg=10, side=(1, 0.2, 0)))
    f.on("shield", place(coffin(ajar=w == 1) + pall(), joint(f, "shield") + V((0.02, -0.17, -0.02)))); f.on("handR", held(g, "R", axe(0.86, silver(), paint(0x9a7446, kind="leather", grain=0.6)), 1.25)); f.trail = blade_line(g, "R", 0.36, 0.60)
    guard = dict(STAND, root=(0, 0, -0.05), handR=(-0.50, -0.14, 1.12), haftR=(-0.42, 0.25, 1), handL=(0.26, -0.34, 0.90), shield=(0.10, -1, 0.04), spine=(4, 0, -8), head=(0, 0, 10), footL=(0.02, -0.18, 0), footR=(-0.05, 0.14, 0)); march = dict(guard, footL=(0, 0, 0), footR=(0, 0, 0), handL=(0.26, -0.34, 0.98), spine=(-2, 0, -4))
    ram = dict(root=(0, -0.24, -0.12), spine=(18, 0, 6), head=(-14, 0, -2), handL=(0.34, -0.44, 0.92), shield=(0.5, -1, 0.1), footL=(0, -0.42, 0), footR=(0, 0.06, 0.05), stepR=(22, 0, -20)); chop = dict(ram, handR=(-0.26, -0.66, 1.26), haftR=(-0.30, -1, 0.10), elbowR=(-1, 0.1, -0.2))
    attack = moves.keys(guard, (0, {}), (1 / 8, dict(root=(0, 0.06, -0.06), spine=(-4, 0, -10), handL=(0.27, -0.32, 0.92), handR=(-0.50, 0.0, 1.36))), (2 / 8, dict(root=(0, 0.10, -0.05), spine=(-10, 0, -18), head=(4, 0, 18), handL=(0.28, -0.30, 0.94), footL=(0, -0.10, 0.06), handR=(-0.46, 0.06, 1.62), haftR=(-0.35, 0.50, 0.9), elbowR=(-1, 0.2, 0.2))), (3 / 8, dict(ram, root=(0, -0.10, -0.06), spine=(2, 0, -8), head=(-4, 0, 6), footL=(0, -0.36, 0.06), handR=(-0.40, -0.16, 1.80), haftR=(-0.20, 0.05, 1), elbowR=(-1, 0, 0.3), handL=(0.30, -0.36, 0.94))), (4 / 8, chop), (5 / 8, dict(chop, root=(0, -0.26, -0.15), spine=(24, 0, 12), handR=(-0.16, -0.64, 1.02), haftR=(-0.10, -1, -0.25))), (6 / 8, dict(root=(0, -0.12, -0.08), spine=(12, 0, 0), footL=(0, -0.28, 0.03), handR=(-0.42, -0.40, 1.08), haftR=(-0.45, -0.5, 0.7))), (7 / 8, dict(root=("+", 0, -0.03, 0))), (1, {})); return settle(f, guard, march, attack)


def haze(hex, thick):
    """Fog in a ball: nothing at its edge, so that no line shows where it ends."""
    key = ("haze", hex, thick)
    if key not in kit._paints:
        t = kit.Nodes("haze"); o = t.out; kit._paints[key] = t.m; o.inputs["Base Color"].default_value = o.inputs["Emission Color"].default_value = kit.rgb(hex); o.inputs["Emission Strength"].default_value = 0.45; o.inputs["Roughness"].default_value = 1.0; o.inputs["Specular IOR Level"].default_value = 0.0
        w = t.node("ShaderNodeLayerWeight"); w.inputs[0].default_value = 0.5; t.link(t.math("MULTIPLY", t.math("POWER", t.math("SUBTRACT", 1.0, w.outputs["Facing"]), 2.4), thick), o.inputs["Alpha"])
    return kit._paints[key]


def mist(f, r=0.42, tall=0.24, seed=0, hexes=(0xb9c2cc, 0x9aa6b4, 0xd0d6da)):
    """Fog that lies round the feet, thin at every edge. It hangs on two rings that turn against each other a little: see `drift`."""
    rnd = random.Random(seed); g = f.rig; g.bones["fog0"], g.bones["fog1"] = ((None, np.array((0, 0.02, 0.0)), np.array((0, 0.02, 0.2))) for _ in range(2)); whole = g.solve
    for ring_, (n, far) in enumerate(((8, 0.62), (11, 0.96))):
        for i in range(n):  # puffs one can see through, larger near the ground; now and then one rises
            q = 6.283 * i / n + rnd.uniform(-0.2, 0.2); d = r * far * rnd.uniform(0.85, 1.15); k = rnd.uniform(0.16, 0.24); up = tall * rnd.uniform(0.3, 0.8) if i % 4 == ring_ else rnd.uniform(0.03, 0.07)
            f.on(f"fog{ring_}", ball((math.sin(q) * d, 0.02 - math.cos(q) * d * 0.92, up), (k, k * 0.9, k * rnd.uniform(0.42, 0.60)), haze(hexes[i % 3], 0.33)))
    def solve(c):
        out = whole(c); p = out["pelvis"][1]; a = 14 * c.get("wave", (0, 0, 0))[1]; at = np.array((p[0] * 0.8, p[1] * 0.8, 0.0))
        for n, m in (("fog0", 1), ("fog1", -1)): out[n] = (R.turn(yaw=a * m), at)
        return out
    g.solve = solve


def drift(f):
    for n, m in list(f.moves.items()): f.moves[n] = lambda t, m=m: {**m(t), "wave": (0, math.sin(2 * math.pi * t), 0)}
    return f


def mist_walkers(v):
    """Fog from the ankles down. They come in under the door."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.12)); g = f.rig; grey = paint((0x6d7480, 0x767a82, 0x646c7a, 0x7a7c80)[w]); team = paint(TEAM); gown(f, grey, 0.16, 0.95, 3 + w, fold=1.7, out=0.11); f.skin(["pelvis", "spine"], tube([(0.172 * math.cos(q), 0.02 + 0.140 * math.sin(q), 1.015 + 0.010 * math.sin(3 * q)) for q in np.linspace(0, 6.283, 44)], [(0.050, 0.012)] * 44, team, seg=10, n=1, side=(0, 0, 1)))
    for i, x in enumerate((-0.07, 0.03)): o, tie = flap(g, f"end{i}", (x, -0.160, 1.00), 0.045, 0.34 + 0.08 * i, team, w + i, rag=0.05); f.by(tie, o)
    lined_cape(f, grey, 0.10, 0.36, 5 + w, clasp=False)
    sleeves(f, grey, 0.92, skin=FACES[(5, 6, 1, 3)[w]]["skin"]); sleeve_heads(f, grey, 0.86 if kit.fine else 0.95); [f.on(f"fore{s}", wraps(g, f"fore{s}", (0.052, 0.042), (0.42, 0.92), paint(0xb4b2ac), 6, 0.014)) for s in "LR"]; k = (5, 6, 1, 3)[w]; h = visage(f, k, "none", **(dict(ear=0.30, **(dict(long=0.94, wide=0.96, jaw=0.86, chin=0.84, iris=0xb4c4cc, lid=0.28, eye=1.10, fat=0.0, cheek=1.04, nose_long=0.0, hook=0.0, blush=0.25) if k == 5 else {})) if kit.fine else {})); grey_ = paint((0x59606c, 0x62666e, 0x505866, 0x66686c)[w], kind="weave" if kit.fine else "cloth"); o = cloth_hood(f, h, grey_, deep=0.4 if w else -0.6, point=4.0 if w else 2.0, stiff=0.9 if w else 1.4, thick=0.16, seed=w) if kit.fine else hood(f, h, grey_, 2)
    o["worn"] = 1
    for x in () if kit.fine else (-1, 1): f.on("head", h.plait(HAIR[6], [V((x * 6.0, -5.2, 2.0)), V((x * 6.6, -7.0, -5.0)), V((x * 6.2, -8.6, -13.0)), V((x * 5.6, -9.4, -21.0))], 0.8, seed=w))
    long = lambda: [plate([(0.010, 0.05), (0.020, 0.16), (0.012, 0.36), (-0.014, 0.52), (-0.010, 0.34), (-0.006, 0.05)], 0.010, steel(), 0.004), tube([(0, 0, 0.05), (0, 0, -0.09)], [0.013, 0.012], leather(0x2a2426), seg=10), ball((0, 0, -0.10), 0.016, silver()), tube([(-0.04, 0, 0.05), (0.04, 0, 0.05)], [0.007] * 2, silver(), seg=8)]; [f.on(f"hand{s}", held(g, s, long(), 1.15, roll=90)) for s in "LR"]; f.trail = blade_line(g, "R", 0.16, 0.52, 1.15); mist(f, 0.44, 0.26, w)
    guard = dict(STAND, hips=(0, 0, -10), spine=(5, 0, -8), head=(4, 0, 12), handR=(-0.40, -0.30, 0.98), haftR=(-0.96, -0.10, 0.30), handL=(0.40, -0.26, 1.00), haftL=(0.62, -0.42, 0.55)); march = dict(guard, spine=(14, 0, 0), handR=(-0.34, 0.16, 0.98), haftR=(-0.45, 0.8, -0.1), elbowR=(-0.5, 1, 0.2), handL=(0.34, 0.16, 0.98), haftL=(0.45, 0.8, -0.1), elbowL=(0.5, 1, 0.2))
    low = dict(kneeL=(0.6, -1, 0), kneeR=(-0.6, -1, 0)); up = dict(root=(0, -0.26, 0.05), spine=(-6, 0, 10), head=(6, 0, 0), handR=(-0.30, -0.46, 1.66), haftR=(-0.42, -0.55, 0.85), elbowR=(-1, 0, 0.2), handL=(0.30, -0.44, 1.60), haftL=(0.42, -0.55, 0.85), elbowL=(1, 0, 0.2), footL=(0, -0.24, 0), footR=(0, -0.16, 0.03)); attack = moves.keys(guard, (0, {}), (1 / 8, dict(low, root=(0, 0.04, -0.16), spine=(18, 0, -4), head=(-6, 0, 6))), (2 / 8, dict(low, root=(0, 0.02, -0.34), spine=(34, 0, 0), head=(-20, 0, 0), handR=(-0.36, -0.10, 0.90), haftR=(-0.5, 0.7, -0.2), handL=(0.36, -0.10, 0.90), haftL=(0.5, 0.7, -0.2))), (3 / 8, dict(low, root=(0, -0.16, -0.24), spine=(24, 0, 0), head=(-18, 0, 0), handR=(-0.40, -0.34, 1.04), haftR=(-0.5, -0.9, 0.1), handL=(0.40, -0.34, 1.04), haftL=(0.5, -0.9, 0.1), footL=(0, -0.20, 0))), (4 / 8, up), (5 / 8, dict(up, spine=(14, 0, 0), handR=(0.06, -0.50, 1.24), haftR=(0.85, -0.5, 0.25), handL=(-0.02, -0.46, 1.36), haftL=(-0.85, -0.5, 0.25))), (6 / 8, dict(root=(0, -0.14, -0.06), spine=(10, 0, 0), handR=(-0.20, -0.40, 1.06))), (7 / 8, dict(root=(0, -0.05, -0.03))), (1, {}))
    f = settle(f, guard, march, attack); f.moves["walk"] = moves.walk(march, 0.24, 0.05, sway=1.3, bounce=0.016, lean=8.0, arms=0.12); return drift(f)


def stake(length=2.25, r=0.021):
    """Ash, straight from the wood pile, whittled to a point at both ends."""
    a, b = -length * 0.42, length * 0.58; bark = paint(0x9a7a52, kind="leather", grain=1.0); raw = paint(0xdcc294, kind="leather", grain=0.5)
    return [tube([(0, 0, a + 0.16), (0.006, 0, a * 0.3), (-0.004, 0, b * 0.45), (0, 0, b - 0.24)], [r, r * 1.08, r * 1.05, r], bark, seg=12, n=6), tube([(0, 0, b - 0.26), (0, 0, b - 0.22), (0.002, 0, b - 0.10), (0, 0, b)], [r * 1.0, r * 1.02, r * 0.62, 0.0015], raw, seg=7, n=3, round_ends=False), tube([(0, 0, a + 0.18), (0, 0, a + 0.14), (0, 0, a)], [r * 1.0, r * 1.0, 0.0015], raw, seg=7, n=3, round_ends=False)]


def stake_bearers(v):
    """They collected every stake that was ever meant for them, and sharpened both ends."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.72)); g = f.rig; team, bk, st = paint(TEAM), paint(0x4a4c54, metal=True, rough=0.60), silver(); trousers(f, paint((0x35323a, 0x3d3836, 0x30333a, 0x3a3531)[w]), leather(0x2a2222), r=(0.090, 0.070, 0.050), tall=22, size=0.95); padded(f, team, 0.72, 5 + w, 0.96)
    f.skin(["spine", "chest"], place(cuirass(bk, st), (0, 0.001, 0.02), size=0.97)); f.skin(["pelvis", "spine"], *belt(1.005, 0.180, 0.148, leather(0x2a2222))); sleeves(f, team, 1.16, glove=leather(0x2c2424)); shoulders(f, bk, 0.92, 2, st)
    for s in "LR": f.on(f"fore{s}", bracer(g, s, bk, (0.064, 0.048), (0.40, 0.96), leather(0x2a2222)))
    a, b = V((0.16, 0.225, 0.86)), V((-0.15, 0.205, 1.62)); d = (b - a).normalized(); rnd = random.Random(w)  # the collection, on the back
    for i in range(7): q = 6.283 * i / 6; o = V((0.036 * math.cos(q), 0.036 * math.sin(q), 0)) if i < 6 else V((0, 0, 0)); e = rnd.uniform(-0.05, 0.07); f.on("chest", tube([a + o + d * e, a + o + d * (e + 0.10), b + o * 1.2 + d * (e - 0.14), b + o * 1.3 + d * e], [0.002, 0.019, 0.019, 0.0015], (paint(0xc9a874, kind="leather", grain=0.8), paint(0xa88658, kind="leather", grain=0.9), paint(0xdcc294, kind="leather", grain=0.6))[i % 3], seg=8, n=3))
    f.on("chest", [tube([a.lerp(b, t - 0.03), a.lerp(b, t + 0.03)], [0.066] * 2, m, seg=18) for t, m in ((0.30, team), (0.72, team))])
    h = visage(f, (7, 3, 4, 2)[w], "short", beard=(2.0, None, None, None)[w], only="chin"); wear(f, h, morion(bk, st, team)); L = [*stake(), *[tube([(0.021 * math.cos(6 * q), 0.021 * math.sin(6 * q), 0.92 + 0.055 * q) for q in np.linspace(0, 3.1, 40)], [(0.010, 0.0035)] * 40, team, seg=6, n=1, side=(0, 0, 1))]]; f.on("handR", held(g, "R", L, 1.1)); f.trail = blade_line(g, "R", 0.85, 1.28, 1.1); f.thrusts = True
    guard = two(dict(STAND, hips=(0, 0, -16), spine=(5, 0, -10), head=(0, 0, 18), handR=(-0.34, -0.16, 1.06), haftR=(-0.44, 0.16, 1), footL=(0.02, -0.18, 0), footR=(-0.05, 0.14, 0), stepR=(0, 0, -26)), 0.30); march = dict(guard, hips=(0, 0, -6), footL=(0, 0, 0), footR=(0, 0, 0), stepR=(0, 0, 0)); f = settle(f, guard, march, moves.thrust(guard, 1.1)); f.moves["die"] = moves.die(guard, **moves.beside(0)); return f


def morion(metal, edge, plume=None):
    """An iron hat with a comb like a cock's and a brim that rises before and behind."""
    bowl = lathe([(0.1, 13.0), (4.6, 12.4), (7.8, 9.9), (9.0, 6.6), (9.2, 4.6)], metal, 72, (0, 0.9, 0), wobble=lambda q, k: 1.09 if math.sin(q) < 0 else 1.05); bowl["room"] = (8.4, 9.2, 0.9, 3.8, 99, 10.6); at = lambda q, r, z: V((r * 0.86 * math.cos(q), 0.9 + r * 1.24 * math.sin(q), z + 3.4 * abs(math.sin(q)) ** 2.2 * (r - 9) / 4)); n = 72
    brim = mesh([at(q, r, z) for r, z in ((9.0, 4.8), (10.6, 4.3), (13.0, 4.2)) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)], metal); brim.modifiers.new("t", "SOLIDIFY").thickness = 0.35
    if kit.fine:  # a crest beaten up out of the bowl itself, thin above, with a rolled edge; a brim of the same iron
        A = np.linspace(0.10, math.pi - 0.10, 60); up = lambda a: 4.6 * math.sin(a) ** 0.55; at_ = lambda a, d, x: V((x, 0.9 + (9.7 + d) * math.cos(a), 4.9 + (7.9 + d) * math.sin(a))); rib = loft([[at_(a, d * up(a) - 0.4, x) for x, d in ((1.5, 0), (0.75, 0.22), (0.34, 0.60), (0.26, 1.0), (-0.26, 1.0), (-0.34, 0.60), (-0.75, 0.22), (-1.5, 0))] for a in A], metal); top = tube([at_(a, up(a) - 0.4, 0) for a in A], [0.36] * 60, edge, seg=10, n=1)
        for o in (bowl, brim): headgear.dents(o, 0.10, 3)
        studs = headgear.rivets([(V((9.35 * math.cos(q), 0.9 + 9.75 * math.sin(q) * (1.03 if math.sin(q) < 0 else 1.0), 6.0)), V((math.cos(q), math.sin(q), 0.1))) for q in np.linspace(0, 6.2832, 90)], edge, 20, 0.34, 0.7); out = [*headgear.fitted([bowl], lambda q: 4.6, 9.0, 9.7, 0.9, metal, paint(0x4a2028), 0x2a2222), brim, rib, top, studs, tube([at(q, 13.0, 4.2) for q in np.linspace(0, 6.283, 90)], [0.30] * 90, edge, seg=8, n=1)]
        return out + ([tube([(-8.7, 2.9, 5.6), (-9.1, 3.4, 7.2), (-9.6, 4.1, 9.2)], [0.62, 0.66, 0.50], edge, seg=16, n=4), tube([(-9.55, 4.05, 9.0), (-9.65, 4.15, 9.4)], [0.74, 0.74], edge, seg=16, n=2), ball((-9.0, 3.1, 6.2), (0.5, 1.2, 1.2), edge)] + barbs([(-9.1, 3.4, 7.2), (-10.6, 5.5, 13.0), (-11.0, 10.0, 17.4), (-10.2, 16.0, 17.6), (-9.0, 21.0, 13.0), (-8.6, 22.6, 8.0)], 2.9, paint(TEAM), (0.75, -0.1, 0.5)) if plume else [])
    comb = plate([(9.2, 5.5), (8.6, 11.0), (5.2, 15.8), (0, 17.6), (-5.2, 15.8), (-8.8, 11.0), (-9.4, 5.5)], 0.55, metal, 0.12); comb = place(comb, (0, 0.9, 0), (0, 0, 90)); out = [bowl, brim, comb, tube([at(q, 13.0, 4.2) for q in np.linspace(0, 6.283, 60)], [0.28] * 60, edge, seg=8, n=1)]
    return out + (barbs([(-7.4, 2.5, 6.6), (-9.6, 6.0, 13.5), (-9.8, 12.5, 18.0), (-8.6, 20.0, 15.5), (-7.4, 24.0, 9.5)], 2.7, paint(TEAM), (0.75, -0.1, 0.5)) if plume else [])


def barbs(way, wide, mat, side=(1, 0, 0), n=90):
    """An ostrich feather in centimetres of the head: a quill, and on both sides soft barbs that curl down at the tip."""
    if kit.fine:  # near by every barb is a hair, and they cling together in small tufts
        rnd = np.random.default_rng(n); Q = np.array([tuple(p) for p in spline(way, 24)]); N = 5200; t = 0.05 + 0.95 * rnd.random(N) ** 0.85; x = t * (len(Q) - 1); D = np.gradient(Q, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); pick = lambda A: np.stack([np.interp(x, np.arange(len(Q)), A[:, i]) for i in range(3)], 1); a, d = pick(Q), pick(D); s = np.where(rnd.random(N) < 0.5, -1.0, 1.0)[:, None]; W = np.array(side) - d * (d @ np.array(side))[:, None]; W /= np.linalg.norm(W, axis=1, keepdims=True); U = np.cross(d, W)
        tuft = np.floor(t * 46) + 100 * (s[:, 0] > 0); own = np.sin(tuft[:, None] * (12.9, 7.7, 4.1)); long = wide * 1.45 * np.sin(np.pi * np.minimum(1, 0.16 + 0.80 * t)) ** 0.6 * rnd.uniform(0.80, 1.08, N) * (1 + 0.10 * own[:, 0]); u = np.linspace(0, 1, 12)[None, :, None]; L = long[:, None, None]
        S = a[:, None] + L * (W[:, None] * s[:, None] * np.sin(1.35 * u) * (0.80 + 0.12 * own[:, None, 1:2]) + d[:, None] * (0.35 * u + 0.45 * u ** 2) + U[:, None] * (0.16 * own[:, None, 2:3] * u + 0.10 * u) + np.array((0, 0, -0.55)) * u ** 2.4) + rnd.normal(0, 0.05, (N, 1, 3)) * u * long[:, None, None]
        return [tube([V(p) for p in Q], [0.20 - 0.14 * i / (len(Q) - 1) for i in range(len(Q))], mat, seg=8, n=1), strands_object(S, hair_paint(TEAM if mat == paint(TEAM) else 0x2e2a30, root=0.80), 0.050)]
    P = [V(p) for p in spline(way, 12)]; m = len(P) - 1; out = []; rnd = random.Random(n); n = n // 2
    for i in range(n):
        t = 0.10 + 0.90 * i / (n - 1); x = t * m; j = min(m - 1, int(x)); a = P[j].lerp(P[j + 1], x - j); d = (P[j + 1] - P[j]).normalized(); w = V(side) - d * V(side).dot(d); w.normalize(); u = d.cross(w)
        for s in (-1, 1): long = wide * math.sin(math.pi * min(1, 0.22 + 0.72 * t)) ** 0.6 * rnd.uniform(0.85, 1.1); e = rnd.uniform(-0.25, 0.25); out.append(tube([a, a + (w * s * 0.62 + d * 0.30 + u * (0.10 + 0.2 * e)) * long, a + (w * s * 1.0 + d * (0.62 + 0.3 * e) + V((0, 0, -0.34))) * long], [(0.05, 0.10), (0.07, 0.30), (0.02, 0.05)], mat, seg=5, n=3, side=tuple(d)))
    return [tube(P, [0.16] * len(P), mat, seg=6, n=1), *out]


def aged(parts, band, seed=0, edge=None):
    """A felt hat as one sees it near by: pushed in here and there, its brim bound and stitched, a ribbon that lies on the crown, leather inside."""
    o = parts[0]; headgear.dents(o, 0.22, seed); P = np.array([p.co[:] for p in o.data.vertices]); q = np.arctan2(P[:, 1] - 0.9, P[:, 0]); r = np.hypot(P[:, 0], P[:, 1] - 0.9); n = 90; cell = ((q + math.pi) / 6.2832 * n).astype(int) % n; R_ = np.array([P[i[np.argmax(r[i])]] for i in (np.where(cell == c)[0] for c in range(n))])
    for _ in range(4): R_ = (np.roll(R_, 1, 0) + 2 * R_ + np.roll(R_, -1, 0)) / 4  # the dents move the edge, the binding evens it out
    rim = [V(p) for p in R_]; rim += rim[:1]
    s = headgear.Skin(P, [tuple(p.vertices) for p in o.data.polygons if max(r[i] for i in p.vertices) < 11.5]); line = s.round(7.4, 100, 0.03); p, m = line[96]; along = (line[97][0] - line[95][0]).normalized()
    inner = [(V((a.x * 0.955, 0.9 + (a.y - 0.9) * 0.955, a.z + 0.18)), V((0, 0, 1))) for a in rim]; bow = [tube([p + m * 0.3, p + m * 0.7 + along * x * 1.2 + V((0, 0, 0.3)), p + m * 0.4 + along * x * 2.5 + V((0, 0, -0.3 * x))], [(0.5, 0.16), (1.0, 0.22), (0.7, 0.10)], band, seg=10, n=5, side=(0, 0, 1)) for x in (-1, 1)]
    return [o, tube(rim, [0.34] * len(rim), edge or band, seg=10, n=1), headgear.stitches(inner, paint(0x2a2420), 0.8, 0.45, 0.06, seed=seed), headgear.strip(line, band, lambda t: 2.3 + 0.14 * math.sin(17 * t), 0.14), *bow, ball(p + m * 0.6, (0.55, 0.55, 0.85), band)]


def slouch(mat, band, tall=1.0):
    """A tall felt crown and a very wide brim, bent down in front."""
    o = lathe([(0.1, 18.2 * tall), (3.8, 18.4 * tall), (6.4, 17.0 * tall), (7.8, 12.4), (9.0, 7.2), (9.7, 5.6), (14.0, 5.2), (18.6, 6.0), (18.7, 5.5), (14.0, 4.6), (9.1, 4.6)], mat, 90, (0, 0.9, 0), wobble=lambda q, k: 1.07 + 0.02 * k * math.sin(3 * q + 1)); o["room"] = (8.4, 9.2, 0.9, 4.4, 99, 12.4)
    for p in o.data.vertices: r = math.hypot(p.co.x, p.co.y - 0.9); e = max(0, r - 10); p.co.z += 0.05 * e * (p.co.x if p.co.x > 0 else -0.15 * p.co.x) * 0.55 - 0.16 * e * (p.co.y < 0) * abs(math.cos(math.atan2(p.co.x, -p.co.y)))
    return [o, tube([(9.45 * math.cos(q), 0.9 + 9.75 * math.sin(q), 7.4) for q in np.linspace(0, 6.283, 40)], [(0.5, 1.8)] * 40, band, seg=8, n=1, side=(0, 0, 1)), tube([(-9.6, 1.0, 7.8), (-9.9, 1.0, 9.0)], [1.5, 1.4], silver(), seg=16)]


def night_hunters(v):
    """Long coats and repeating crossbows. They shoot once and then simply follow the drops."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.34)); g = f.rig; team = paint(TEAM); hide = leather((0x3a2c26, 0x2f2a2a, 0x44342a, 0x33302c)[w]); trousers(f, paint(0x2e2b2e), leather(0x241d1b), r=(0.086, 0.066, 0.048), tall=24, size=0.96); long_coat(f, hide, 0.36, 0.98, 4 + w, slit=0.95, out=0.12); buttons(f, (-0.05, 0.05), (1.05, 1.33), 6, brass()); sleeves(f, hide, 0.98, glove=leather(0x241d1b)); from_ = len(f.ties)
    import highlands; highlands.mantle(f, hide, 1.22, team, seed=w, folds=0.03); f.skin(["pelvis", "spine"], tube([(0.180 * math.cos(q), 0.02 + 0.148 * math.sin(q), 1.000 + 0.010 * math.sin(2 * q)) for q in np.linspace(0, 2 * math.pi, 44)], [(0.040, 0.012)] * 44, team, seg=10, n=1, side=(0, 0, 1))); f.skin(TORSO, *fit(f, sash([(-0.17, 0.13, 1.38), (-0.17, -0.02, 1.44), (-0.10, -0.17, 1.33), (0.02, -0.20, 1.19), (0.15, -0.14, 1.06), (0.185, 0.02, 1.02)], 0.024, leather(0x5a3a24), w))); f.on("pelvis", dwarves.bolts((-0.215, -0.02, 0.96)), pouch((0.18, -0.08, 0.965), leather(0x4a3426)))
    k = (2, 7, 3, 0)[w]; h = visage(f, k, "tail", beard=(None, None, None, None)[w], stubble=(0.0, 0.5, 0.0, 0.6)[w], stubble_hex=0x1c1614); scarf(f, team, (0.116, 0.108), 1.474, w, 1.5, 0.42, -1); felt = paint((0x2a2526, 0x241f1e, 0x2f2826, 0x262224)[w]); wear(f, h, aged(slouch(felt, team), team, w, leather(0x1c1818)) if kit.fine else slouch(felt, team))
    p = g.bones["handR"][1]; o = dwarves.crossbow(); ash = paint(0x9c7a4c, kind="leather", grain=0.7); [o[i].data.materials.__setitem__(0, m) for i, m in ((0, ash), (1, silver()))]; slack = tube([(x, 0.034, 0.44 - 0.66 * 0.36 ** 2) for x in (-0.36, 0, 0.36)], [0.0052] * 3, paint(0xd8cfb8), seg=6, n=1); box_ = [box((0.040, 0.095, 0.24), (0, 0.092, 0.20), paint(0x6a4a2c, kind="leather", grain=0.8), 0.006), *[box((0.046, 0.100, 0.014), (0, 0.092, z), brass(), 0.003) for z in (0.095, 0.305)], tube([(0.028, 0.12, 0.06), (0.032, 0.16, -0.06), (0.032, 0.15, -0.17)], [0.008, 0.008, 0.011], iron(), seg=8)]
    for n in ("nut", "slack"): g.bones[n] = ("handR", p, p + (0, 0, 0.1))
    q = held(g, "R", [*o, *box_, slack], 1.1, 1.08, -90); loose = (2, 5, 6); f.on("handR", *[x for i, x in enumerate(q[:-1]) if i not in loose]); f.on("nut", *[q[i] for i in loose]); f.on("slack", q[-1])
    guard = dict(dwarves.gunner_guard(), head=(4, 0, 14)); return settle(f, guard, dict(guard, hips=(0, 0, -4), spine=(8, 0, -4)), moves.aimed(guard, 0.45))


def score_(w=0):
    """Two sheets of music, folded in the middle, with real lines on them."""
    page = paint(0xe6dcc4, kind="skin", rough=0.8); ink = paint(0x2a2220); out = []
    for x in (-1, 1):
        at = lambda u, z, e=0.0: V((x * u, 0.10 * u - 0.45 * u * u - e, z)); out.append(mesh([at(u, z) for u in np.linspace(0, 0.155, 7) for z in np.linspace(-0.10, 0.125, 3)], [(i * 3 + j, i * 3 + j + 1, (i + 1) * 3 + j + 1, (i + 1) * 3 + j) for i in range(6) for j in range(2)], page)); out[-1].modifiers.new("t", "SOLIDIFY").thickness = 0.003
        if kit.fine: out += [tube([at(u, z, 0.0028) for u in (0.016, 0.08, 0.142)], [0.0007] * 3, ink, seg=5, n=2) for z0 in (0.085, 0.030, -0.025, -0.080) for z in (z0 + 0.004 * i for i in range(5))]
    return out


def bell(f, silk_, under, wide=0.215, seed=0, lace_=0x141216):
    """A gown that falls to the ground like a bell: silk of another colour shows under it, and lace lies over it. Its fighter needs person(…, skirt=(1.00, 0.07))."""
    kx, ky, _ = build(f); coat(f, silk_, 0.98, 0.95, 3 + seed, fold=0.5, rag=0.0); top, hem = 1.00, 0.055; K = lambda z: max(0, (top - z) / (top - hem)) ** 0.62; weigh = skirt_weights(f.rig, top, hem)
    row = lambda z, more=0.0: (z, (0.166 + wide * K(z)) * 0.97 * kx + more, (0.132 + wide * K(z) * 1.08) * 0.97 * ky + more, 0.02 + 0.07 * K(z), (0.5 + 1.7 * K(z)) * 1.25)
    f.by(weigh, draped([row(z) for z in (top + 0.01, 0.90, 0.70, 0.45, 0.22, hem + 0.14)], silk_, 170, seed + 4, 0.030, 11, rag=0.02)); f.by(weigh, draped([row(z, -0.012) for z in (0.42, 0.24, 0.12, hem)], under, 170, seed + 4, 0.034, 13, rag=0.012))
    if lace_: f.by(weigh, draped([row(z, 0.010) for z in (0.60, 0.50, 0.44)], paint(lace_, rough=0.6), 170, seed + 9, 0.05, 15, rag=0.03))


def blood_singers(v):
    """An opera trio in mourning dress. The high note opens old wounds."""
    w = "abcd".index(v); stout = (1.24, 0.96, 1.12, 1.0)[w]; f = person(ELF, (1.00, 0.07), build=(stout, stout, 0.0)); g = f.rig; team = paint(TEAM); silk_ = paint((0x201c22, 0x262028, 0x1c1d24, 0x241f1f)[w], rough=0.5); stockings(f, leather(0x1a1617), r=(0.045, 0.055, 0.042)); wide = 0.215 if w != 2 else 0.12
    bell(f, silk_, team, wide, w)
    sleeves(f, silk_, 0.96, glove=paint((0x1b181c, 0x1b181c, 0xc9c2b4, 0x1b181c)[w]), curl=(EASY, None)); lace_cuffs(f, 0.95)
    if w != 2: import highlands; highlands.mantle(f, team, 1.24, edge=paint(0x141216), seed=w, folds=0.05)
    else: jabot(f); waistcoat(f, team, 0.075); buttons(f, (-0.09, 0.09), (1.05, 1.30), 5); stand_collar(f, silk_, team, 0.10, 0.05, 0.8, 0.2)
    k = (3, 6, 4, 1)[w]; h = visage(f, k, "bun" if w != 2 else "short", beard=2.2 if w == 2 else None, trim=dict(cheeks=0.06, chin=1.9, clump=0.70, curl=0.12, count=30000) if kit.fine else {}, **(dict(stubble=0.75, stubble_hex=0x5c5046) if kit.fine and w == 2 else {}), mouth=(0.9, 0.7, 0.9, 0.8)[w], fat=(0.35, -0.42, 0.7, -0.1)[w], frown=0.2, lid=0.40); black = paint(0x17141a, kind="feather")
    if w in (0, 3): wear(f, h, [barbs([(x * 1.4, 3.4, 11.0), (x * 3.4 + i, 4.0, 17.5), (x * 6.0 + 2 * i, 7.0, 22.0 - abs(i)), (x * 9.4 + 2.5 * i, 11.5, 21.0 - 2 * abs(i)), (x * 11.4 + 2.5 * i, 14.5, 16.5 - 2 * abs(i))], 2.3, black if i else team, (0.8, -0.2, 0.4), 70 + i) for x, i in ((-1, 0), (0.2, 1), (-0.4, -1))], tiara(h, 2.0) if kit.fine else tiara())
    if w == 1: wear(f, h, veil(h if kit.fine else None))
    f.on("handL", held(g, "L", [place(o, (0, -0.02, 0.10)) for o in score_()], 1.15)); spark(f, 0xd83040, 0.9)
    guard = dict(STAND, spine=(-3, 0, -4), head=(-8, 0, 10), hips=(0, 0, -8), handR=(-0.40, -0.40, 1.22), haftR=(-0.5, -0.6, 0.7), elbowR=(-1, 0.4, -0.4), handL=(0.24, -0.42, 1.18), haftL=(0.05, 0.20, 1), draw=(0, 0, 0)); march = dict(guard, head=(-2, 0, 0), handR=(-0.30, -0.34, 1.06)); f = settle(f, guard, march, moves.amend(moves.cast(guard, True), {3: dict(spine=(-18, 0, -8), head=(-20, 0, 0)), 4: dict(spine=(-6, 0, 6), head=(-22, 0, 4), handR=(-0.56, -0.44, 1.62), handL=(0.56, -0.40, 1.56)), 5: dict(spine=(-8, 0, 6), head=(-24, 0, 4), handR=(-0.60, -0.40, 1.66), handL=(0.60, -0.36, 1.60))})); f.moves["walk"] = moves.walk(march, 0.31, 0.12, sway=1.8, bounce=0.034, lean=5.0, arms=0.15); return f


def tiara(h=None, out=1.0):
    """A silver band with points. With a head: it lies on the hair from ear to ear, `out` centimetres above the scalp."""
    if h:
        mid, reach = round_head(h); st = silver(); on = lambda a, up=0.0, t=0.98: V((mid + arch(np.array([a]), np.array([t])) * (reach(arch(np.array([a]), np.array([t]))) + out)[:, None])[0]) + V(arch(np.array([a]), np.array([t]))[0]) * (0.45 * up) + V((0, -0.20, 1)) * (0.72 * up)
        A = np.linspace(-1.12, 1.12, 60); tall = lambda a: 0.7 + 3.3 * math.cos(a * 1.25) ** 1.6; at = np.linspace(-1.0, 1.0, 9); points = [tube([on(a), on(a, tall(a) * 0.5), on(a, tall(a))], [0.26, 0.17, 0.05], st, seg=10, n=4) for a in at]; swags = [tube([on(a + (b - a) * u, (0.62 * (1 - u) * tall(a) + 0.62 * u * tall(b)) * (1 - 0.62 * math.sin(math.pi * u))) for u in np.linspace(0, 1, 9)], [0.11] * 9, st, seg=8, n=1) for a, b in zip(at, at[1:])]
        return [tube([on(a) for a in A], [(0.20, 0.46)] * 60, st, seg=10, n=1, side=(0, 0, 1)), *points, *swags, *[ball(on(a, tall(a) * 0.62) + V((0, -0.12, 0)), 0.30 + 0.32 * (a == 0), paint(TEAM, kind="wet")) for a in at[1:-1]], *[ball(on(a, 0.05) + V((0, -0.2, 0)), 0.20, st) for a in np.linspace(-0.9, 0.9, 17)]]
    return [tube([(8.6 * math.cos(q), 0.6 + 9.6 * math.sin(q), 7.4 - 0.8 * math.sin(q)) for q in np.linspace(3.5, 5.92, 24)], [(0.35, 0.5)] * 24, silver(), seg=8, n=1, side=(0, 0, 1))] + [tube([(8.6 * math.cos(q), 0.6 + 9.6 * math.sin(q), 7.8 - 0.8 * math.sin(q)), (8.5 * math.cos(q), 0.8 + 9.5 * math.sin(q), 8.4 - 0.8 * math.sin(q) + h)], [0.34, 0.12], silver(), seg=8) for q, h in ((3.9, 1.2), (4.2, 1.9), (4.45, 2.6), (4.712, 3.6), (4.97, 2.6), (5.22, 1.9), (5.52, 1.2))] + [ball((0, -8.9, 11.6), 0.7, paint(TEAM, kind="wet"))]


def veil(h=None):
    """Black lace over the hair, down to the shoulders."""
    if h:  # laid over head and knot from ear to ear, then it falls in folds
        mid, reach = round_head(h); knot, k_ = np.array((0, 7.8, 10.2)), 5.6; m, top, fall = 320, 40, 56; a = np.linspace(-1.5, 1.5, m); t = np.linspace(0.92, 3.05, top); A_, T_ = np.meshgrid(a, t); D = arch(A_, T_); r = reach(D) + 2.2; b = D @ (knot - mid); hit = b ** 2 - ((knot - mid) @ (knot - mid) - k_ ** 2); r = np.maximum(r, np.where(hit > 0, b + np.sqrt(np.maximum(hit, 0)), 0))
        for _ in range(40): e = np.pad(r, 1, "edge"); r = np.maximum(r, (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4)  # cloth spans a hollow
        r = r + 0.17 * np.sin(24 * A_ + 1.6 * np.sin(2.5 * T_)) * np.clip((T_ - 0.95) * 2, 0, 1) + 0.10 * np.sin(41 * A_ + 2 * T_); P = mid + D * r[..., None]; s = np.linspace(0, 1, fall)[1:, None]; q = np.arctan2(P[-1, :, 0], P[-1, :, 1] - 1.0)[None]; R0 = np.hypot(P[-1, :, 0], P[-1, :, 1] - 1.0)[None]; fold = 0.8 * np.sin(27 * q + 2.0 * np.sin(4 * q) + 2.2 * s) + 0.5 * np.sin(16 * q + 2 + 1.2 * s) + 0.25 * np.sin(61 * q); wide = R0 + 1.2 * s + 10.0 * np.clip((s - 0.50) / 0.50, 0, 1) ** 1.4 + (0.10 + 0.36 * s ** 0.8) * fold * np.minimum(1, s * 4); fore = q * (1 + 0.34 * np.minimum(1, s * 1.6))
        z = P[-1, :, 2][None] * (1 - s) + (-18.0 - 3.5 * np.abs(np.cos(q)) + 0.8 * np.cos(4 * q) + 0.45 * np.sin(27 * q + 2.0 * np.sin(4 * q))) * s; P = np.concatenate([P, np.stack([wide * np.sin(fore) * 0.95, 1.0 + wide * np.cos(fore), z], -1)]); n = len(P); lace_ = paint(0x1c191f, kind="weave"); o = mesh([V(p) for p in P.reshape(-1, 3)], [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], lace_); o.modifiers.new("t", "SOLIDIFY").thickness = 0.05; gauze(o, 0.42, 0.80, np.concatenate([np.ones(top * m), np.repeat(np.clip((1 - s[:, 0]) / 0.16, 0.10, 1), m)]))
        rim = [V(p) for p in P[:, 0][::-1]] + [V(p) for p in P[0]] + [V(p) for p in P[:, -1]]; rim = spline(rim[::3], 4); step = 7; return [o, tube(rim, [(0.06, 0.26)] * len(rim), paint(0x2a262e), seg=8, n=1, side=(0, 0, 1)), *[ball(rim[i], (0.24, 0.24, 0.24), paint(0x2a262e)) for i in range(0, len(rim), step)]]
    n, m = 22, 60; P = []
    for i in range(n):
        t = i / (n - 1)
        for q in np.linspace(0.70, 2 * math.pi - 0.70, m): r = np.interp(t, (0, 0.18, 0.38, 0.55, 1.0), (0.8, 7.2, 10.2, 10.8, 15.0)); z = np.interp(t, (0, 0.18, 0.38, 0.55, 1.0), (16.4, 14.2, 8.0, 1.0, -21)); wave_ = 0.8 * t * math.cos(8 * q + 1); P.append(V(((r + wave_) * math.sin(q) * 0.92, 1.6 - (r + wave_) * math.cos(q) * (1.0 if t < 0.6 else 0.9), z)))
    o = mesh(P, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], paint(0x1c191f)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.35; return [o]


def salon(a, b, c, **k): return card(a, b, c, **{"team": CARD, "look": (0.02, 0, 1.58), "lens": 172, **k})
blood_knights.card = {**salon({}, {}, {}, look=(0.02, 0, 1.70), lens=160), "who": [("a", dict(handR=(-0.48, -0.24, 1.10), haftR=(-0.30, 0.04, 1), spine=(5, 0, 4), head=(-3, 0, -14), crane=(4, 0, 8)), 18, (0.02, -0.55, 0)), ("b", dict(handR=(-0.40, -0.22, 1.24), haftR=(-0.12, 0.10, 1), head=(0, 0, 8), crane=(0, 0, 8)), -14, (-0.62, 0.75, 0)), ("c", dict(handR=(-0.46, -0.22, 1.16), haftR=(-0.24, 0.10, 1), head=(0, 0, -14)), 30, (0.64, 0.75, 0))]}
courtiers.card = salon(dict(handR=(-0.46, -0.26, 0.98), haftR=(-0.55, -0.30, -1), handL=(0.30, -0.24, 1.02), haftL=(0.2, -0.4, 1), footL=(0, 0, 0), footR=(0, 0, 0)), dict(handL=(0.32, -0.10, 1.02), handR=(-0.38, -0.32, 1.08), haftR=(-0.2, 0.1, 1), hips=(0, 0, 0), spine=(0, 0, 0)), dict(handL=(0.32, -0.10, 1.02), handR=(-0.46, -0.20, 0.98), haftR=(-0.55, -0.30, -1), hips=(0, 0, 0), spine=(0, 0, 0)))
thralls.card = salon(dict(handR=(-0.52, -0.24, 0.86), haftR=(-0.62, 0.05, 1), handL=(0.50, -0.20, 1.30), haftL=(0.24, 0, 1)), dict(handL=(0.44, -0.10, 1.34)), dict(handL=(0.50, -0.10, 1.32), haftL=(0.2, 0, 1)), look=(0.02, 0, 1.50))
coffin_bearers.card = salon(dict(handR=(-0.42, -0.26, 1.10), haftR=(-0.42, 0.05, 1), handL=(0.40, -0.30, 0.82), shield=(0.35, -1, 0.05)), dict(handL=(0.44, -0.16, 0.66), shield=(0.5, -1, 0.05)), dict(handL=(0.54, 0.0, 0.42), shield=(0.3, -1, 0.05)), look=(0.02, 0, 1.54)); coffin_bearers.card["who"][2] = ("c", coffin_bearers.card["who"][2][1], -12, coffin_bearers.card["who"][2][3])  # turned, so that the coffin does not hide the face
mist_walkers.card = salon(dict(head=(-16, 0, -24), handR=(-0.30, -0.42, 1.14), haftR=(-0.80, -0.1, 0.62), handL=(0.32, -0.38, 1.08), haftL=(0.9, -0.1, 0.45)), dict(handR=(-0.36, -0.30, 1.10), haftR=(-0.5, 0.1, 1)), dict(handL=(0.36, -0.30, 1.10), haftL=(0.5, 0.1, 1)))
stake_bearers.card = salon(dict(two=(0, 0, 0), handR=(-0.40, -0.24, 1.14), haftR=(-0.20, 0.06, 1), handL=(0.34, -0.22, 0.98)), dict(two=(0, 0, 0), handR=(-0.40, -0.22, 1.20), haftR=(-0.12, 0.10, 1), handL=(0.34, -0.2, 0.98)), dict(two=(0, 0, 0), handR=(-0.40, -0.22, 1.20), haftR=(-0.02, 0.10, 1), handL=(0.34, -0.2, 0.98)))
night_hunters.card = salon(dict(handR=(-0.22, -0.34, 1.10), haftR=(0.62, -0.42, 0.62), two=(0.20, 0, 0), head=(2, 0, -14)), dict(handR=(-0.24, -0.30, 1.14), haftR=(0.5, -0.5, 0.7)), dict(handR=(-0.36, -0.06, 0.90), haftR=(0.05, -0.5, -1), two=(0, 0, 0), handL=(0.34, -0.2, 0.98), haftL=(0, 0, 1)))
blood_singers.card = salon(dict(handR=(-0.44, -0.44, 1.26), handL=(0.30, -0.42, 1.08), draw=(0, 0, 0)), dict(handR=(-0.18, -0.36, 1.22), haftR=(0.6, -0.2, 0.7), handL=(0.32, -0.36, 1.06)), dict(handR=(-0.18, -0.36, 1.22), haftR=(0.6, -0.2, 0.7), handL=(0.32, -0.36, 1.06)))
UNITS = (blood_knights, courtiers, thralls, coffin_bearers, mist_walkers, stake_bearers, night_hunters, blood_singers)
