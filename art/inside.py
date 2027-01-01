"""Measures what goes through what, in every frame of the sheet and on the card: blender -b -P art/inside.py -- @barrow corpse-cart "limb|post" "frame|wheel|beam"

Two patterns for the bones that carry the parts: nothing on the first may cross anything on the second. Prints the parts that do, the worst place, how many faces cross there, and how deep the deepest point lies, in centimetres.
What is put on the head carries the name "worn"; if one pattern names it, the strands of hair that come through it on the card are counted too.
"""
import importlib, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); args = sys.argv[sys.argv.index("--") + 1:]
import numpy as np
import kit, moves, rig as R
from mathutils.bvhtree import BVHTree

units = {u.__name__.replace("_", "-"): u for u in importlib.import_module(args[0][1:]).UNITS}; unit = units[args[1]]; first, second = (re.compile(a) for a in args[2:4]); total, found = 0, {}


def groups(f):
    out = ([], [])
    for o, a, b in f.parts:
        if o.type != "MESH": continue
        n = "worn" if o.get("worn") else f.names[np.bincount(f.I[a:b][f.W[a:b] > 0.5]).argmax()]; F = [tuple(p.vertices) for p in o.data.polygons]
        name = f"{n}/{o.data.materials[0].name if o.data.materials else '-'}#{sum(x[0].split('/')[0] == n for g in out for x in g)}"
        for k, want in enumerate((first, second)):
            if want.match(n): out[k].append((name, a, b, F)); break
    return out


def inside(tree, p):
    """How deep a point lies in a closed body, by counting its walls in three directions; 0 outside."""
    odd = 0
    for d in ((0.31, 0.17, 0.93), (-0.77, 0.52, 0.36), (0.21, -0.88, -0.42)):
        q, n = kit.V(p), 0
        while (hit := tree.ray_cast(q, kit.V(d)))[0] is not None and n < 60: q = hit[0] + kit.V(d) * 1e-5; n += 1
        odd += n % 2
    return tree.find_nearest(kit.V(p))[3] if odd >= 2 else 0.0


def hair(f, pose, where):
    """Strands that pierce a hat, a hood or a veil. Those that come out under its edge cross nothing."""
    Q = f.points(pose); worn = [(n, BVHTree.FromPolygons(Q[a:b].tolist(), F)) for g in f.pairs for n, a, b, F in g if n.startswith("worn/")]
    for o, a, b in f.parts if worn else ():
        if o.type != "CURVES" or o.get("worn"): continue
        S = Q[a:b].reshape(len(o.data.curves), -1, 3); D = np.diff(S, axis=1); L = np.linalg.norm(D, axis=2)
        for n, tree in worn:
            k = sum(any(l > 1e-7 and tree.ray_cast(kit.V(p), kit.V(d), l)[0] is not None for p, d, l in zip(s, e, m)) for s, e, m in zip(S, D, L))
            if k: print(f"HAIR {k} of {len(S)} strands ({o.data.materials[0].name if o.data.materials else '-'}) through {n} ({where})")


def look(f, pose, where):
    Q = f.points(pose); bad = {}; mine, theirs = f.pairs; trees = [(n, Q[a:b], BVHTree.FromPolygons(Q[a:b].tolist(), F)) for n, a, b, F in theirs]
    for n, a, b, F in mine:
        P = Q[a:b]; t = BVHTree.FromPolygons(P.tolist(), F); lo, hi = P.min(0), P.max(0)
        for m, B, u in trees:
            if (B.max(0) < lo).any() or (B.min(0) > hi).any(): continue
            c = len(t.overlap(u)); near = P[((P > B.min(0)) & (P < B.max(0))).all(1)][::2]; deep = max((inside(u, p) for p in near), default=0.0)
            if c or deep > 0.001: k = bad.setdefault((n, m), [0, 0.0]); k[0] += c; k[1] = max(k[1], deep)
    for pair, (c, d) in bad.items(): found.setdefault(pair, []).append((d, c, where))
    return len(bad)


for v in "ab":
    kit.clear(); kit.fine, kit.team_hex = False, None; f = unit(v).freeze(); f.pairs = groups(f); print("parts", len(f.pairs[0]), "against", len(f.pairs[1]))
    for r in ("idle", "walk", "attack", "hit", "die"):
        for i, pose in enumerate(R.play(f.rig, f.moves[r], moves.FRAMES[r], r in moves.LOOPS)): total += look(f, pose, f"{v} {r} {i}")
for place, (v, change, *_) in enumerate(unit.card["who"]):
    kit.clear(); kit.fine, kit.team_hex = True, unit.card["team"]; kit.cast = (args[0][1:], args[1], place); f = unit(v).freeze(); f.pairs = groups(f); g = {**f.guard, **change}; pose = R.play(f.rig, lambda t: g, 1, False)[0]; total += look(f, pose, f"card {place}"); hair(f, pose, f"card {place}")
for (n, m), L in sorted(found.items(), key=lambda x: -max(x[1])[0])[:40]: d, c, where = max(L); print(f"INSIDE {n} in {m}: {len(L)} times, at most {d * 100:.1f} cm deep, {c} faces cross ({where}); first {', '.join([x[2] for x in L[:4]] + [x[2] for x in L[4:] if 'card' in x[2]])}")
print(f"INSIDE TOTAL {args[1]}: {total} places")
