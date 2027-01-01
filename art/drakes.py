"""Jaws, teeth and fins for beasts whose head comes from beasts.py."""
from lizards import *
from mounts import *
from mounts import LEGS, quad_body


def maw(f, h, spec, teeth=0, jaw=0x8a3a44, cheeks=True, hair=None):
    """Nostrils, teeth and a lower jaw of its own, on the bone "mouth", for a bare head already seated. `cheeks`: the bulging muscles of a lizard, too wide for a cat; `hair`: the colour of a furry chin."""
    S = spec["snout"]; ivory = paint(0xe6dcc0, kind="bone", rough=0.3); at_ = lambda q, k: np.interp(q, [-t[0] for t in S], [t[k] for t in S])
    if teeth and not cheeks:  # a cat: two fangs above, small teeth between them
        q = -S[-1][0] + 0.3; h.add([spike((x, -q, at_(q, 1) - at_(q, 2) * 0.62), (x * 0.03, 0, -1), l, w_, ivory) for x, l, w_ in [(k * at_(q, 2) * 0.62, teeth * 1.45, teeth * 0.27) for k in (-1, 1)] + [(k * 0.42, teeth * 0.42, teeth * 0.10) for k in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)]])
    if teeth and cheeks: h.add([spike((x * at_(q, 2) * spec["wide"] * 0.90, -q, at_(q, 1) - at_(q, 2) * 0.56), (x * 0.12, 0, -1), teeth * (1.0 if i % 2 else 0.68), teeth * 0.24, ivory) for x in (-1, 1) for i, q in enumerate(np.linspace(-S[0][0] + 2, -S[-1][0] + 0.8, 10))])
    y, z, k = S[-1]; h.add([ball((x * k * 0.42, y - k * 0.70, z + k * 0.40), (k * 0.17, k * 0.17, k * 0.13), paint(0x0c0a08)) for x in (-1, 1)]); f.on("muzzle", h.parts); up = len(h.parts)
    w = spec["wide"]; grid = 0.24 if kit.fine else 0.5; box = ((-13, S[-1][0] - S[-1][2] - 2, S[-1][1] - 14), (13, 8, S[0][1] + 2)); skin_ = paint(0xffffff, kind="skin", tint=True, rough=0.35); pale = linear(spec["pale"] if spec["pale"] is not None else spec["skin"])
    if cheeks:
        low = [(0, a * 0.93, b - c * 1.02) for a, b, c in S]; jv, jf, _ = sculpt(lambda P: (lambda M: carve(pool(limb(M, [(0, 1.0, S[0][1] - S[0][2] * 1.05)] + low, [S[0][2] * 0.62] + [c * 0.52 for *_, c in S], flat=((1, 0, 0), w)), egg(M, (4.6 * w, -3.5, S[0][1] - S[0][2] * 0.80), (2.8, 6.0, 2.6)), k=2.5), limb(M, [(a, b, c + S[0][2] * 0.42) for a, b, c in low], [c * 0.42 for *_, c in S], flat=((1, 0, 0), w)), 0.8))(mirror(P)), *box, grid, ("drakejaw", tuple(S), w))
        inside = lambda P, d=0.0: P[:, 2] > np.interp(-P[:, 1], [-t[0] * 0.93 for t in S], [b - c * 0.86 for _, b, c in S]) - d
        chin = solid(jv, jf, skin_, tint=np.where(inside(jv)[:, None], linear(jaw), pale)); h.add(chin)
        h.add([spike((x * at_(q, 2) * w * 0.72, -q * 0.93, at_(q, 1) - at_(q, 2) * 0.86), (x * 0.1, 0, 1), teeth * (0.8 if i % 2 else 0.55), teeth * 0.21, ivory) for x in (-1, 1) for i, q in enumerate(np.linspace(-S[0][0] + 3, -S[-1][0] + 0.5, 9))] if teeth else [])
    else:  # a cat: one flat jaw from the hinge below the ear, nearly as wide as the lips above it (the head has no chin: `open`), a trough with the tongue in it
        assert spec["open"], "a head with a chin of its own would show two"
        flat = ((1, 0, 0), w * 2.1); low = [(0, a * 0.93, b - c * 0.98) for a, b, c in S]; bed = [(a, min(b, S[0][0] - 1.6), c + r * 0.36) for (a, b, c), (*_, r) in zip(low, S)]; trough = lambda P: limb(mirror(P), bed, [c * 0.26 for *_, c in S], flat=flat)
        jv, jf, _ = sculpt(lambda P: carve(limb(mirror(P), [(0, 2.6, S[0][1] - S[0][2] * 0.70)] + low, [S[0][2] * 0.42] + [c * 0.42 for *_, c in S], flat=flat), trough(P), 0.5), *box, grid, ("catjaw 2", tuple(S), w))
        chin = solid(jv, jf, skin_, tint=np.where((trough(jv) < 0.25)[:, None], linear(jaw), pale))
        if hair: h.add(fur(chin, hair_paint(hair), 12000 if kit.fine else 4000, 0.7, flow=(0, 0.8, -0.5), lift=0.25, thick=0.045 if kit.fine else 0.08, clump=0.2, group=8, where=lambda P, N: (trough(P) > 0.45) * (P[:, 1] < 1.0)))
        h.add(chin); _, y, z = low[-1]; r = S[-1][2]  # the lower fangs stand before the upper ones and inside them, so they pass each other
        if teeth: h.add([spike((x * r * 0.52, y - 0.85, z + 0.95), (x * 0.08, 0, 1), teeth * 0.85, teeth * 0.21, ivory) for x in (-1, 1)] + [spike((x, y - 1.22, z + 1.05), (0, -0.1, 1), teeth * 0.32, teeth * 0.10, ivory) for x in (-1.2, -0.4, 0.4, 1.2)])
        h.add(tube([(0, y_, z_ - c * 0.26 + 0.35) for (_, y_, z_), (*_, c) in zip(bed, S)], [(S[-1][2] * 0.42, 0.42), (S[-1][2] * 0.40, 0.38), (S[-1][2] * 0.26, 0.26)][:len(low)], paint(0xdc8088, kind="skin", rough=0.25), side=(1, 0, 0), seg=14))
    f.on("mouth", h.parts[up:])




def sail(f, pts, out, bones, mat, rays=None, thick=0.012):
    """A fin between a line of points and their tips; every point has a ray."""
    n = len(pts); o = mesh([V(p) for p in pts] + [V(p) for p in out], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = thick; f.skin(bones, o, [tube([p, V(p).lerp(V(q), 0.6), V(q) + (V(q) - V(p)) * 0.08], [thick * 1.1, thick * 0.8, 0.002], rays or mat, seg=8, n=3) for p, q in zip(pts, out)])
