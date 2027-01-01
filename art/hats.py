"""Builds every headpiece and tells where a skull or the hair pressed under it would come through: blender -b -P art/hats.py [-- cap felt]"""
import importlib, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
import numpy as np
from mathutils.bvhtree import BVHTree
import headgear as H, heads, kit
from kit import TEAM, V, flat, paint

kit.fine = True; of = lambda module, name, a: lambda: getattr(importlib.import_module(module), name)(*a())
cloth, iron = lambda: paint(TEAM), lambda: paint(0x8a9098, metal=True); shell = lambda: (0, iron())
HATS = dict(fur=lambda: H.fur_hat(cloth()), cap=lambda: H.wool_cap(cloth()), felt=lambda: H.felt_hat(cloth(), cloth()), pinned=lambda: H.felt_hat(cloth(), cloth(), pinned=1), straw=lambda: H.straw(cloth(), cloth()), leather=lambda: H.leather_cap(cloth()),
            peaked=lambda: H.peaked_cap(cloth(), cloth(), iron()), top=lambda: H.top_hat(cloth(), cloth()), shell=lambda: H.shell_helm(iron(), iron()), kettle=lambda: H.helm("kettle", iron(), iron()), spangen=lambda: H.helm("spangen", iron(), iron()),
            great=of("humans", "great_helm", lambda: (iron(), iron())), fan=of("deep", "fan_helm", shell), gill=of("deep", "gill_helm", shell), plume=of("deep", "plume_helm", shell), heron=of("deep", "heron_helm", shell), wide=of("dwarves", "wide_hat", lambda: (cloth(),)), miner=of("dwarves", "leather_cap", tuple))

face = {**heads.someone(heads.face(), "humans", "check", 0), "flesh": 1.0}; middle, reach = np.array((0, H.CY, 4.5)), np.arange(0, 16, 0.05)
WAYS = [np.array((math.cos(q) * math.cos(a), math.sin(q) * math.cos(a), math.sin(a))) for a in np.radians((12, 20, 30, 42, 55, 70, 88)) for q in np.linspace(0, 6.283, 48, endpoint=False)]
skull = [reach[np.nonzero(heads.head_shape((middle + reach[:, None] * w).astype(np.float32), face) < 0)[0][-1]] for w in WAYS]


def hair(room):
    """How far the hair reaches that people.Head.press leaves under a hat."""
    rx, ry, cy, _, _, top = room; out = []
    for w, r in zip(WAYS, skull):
        P = middle + reach[:, None] * w; narrow = np.sqrt(np.maximum(1 - (np.clip(np.minimum(P[:, 2], top) - 4.2, 0, 7.5) / 7.7) ** 2, 0.05)); i = np.nonzero((np.hypot(P[:, 0] / rx, (P[:, 1] - cy) / ry) <= narrow) & (P[:, 2] <= top))[0]; out.append(max(r, reach[i[-1]]) if len(i) else r)
    return out


broken = 0
for n in names or HATS:
    kit.clear(); parts = flat(HATS[n]()); P, F = [], []
    for o in parts:
        if o.type == "MESH": at = len(P); P += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(at + i for i in p.vertices) for p in o.data.polygons]
    tree = BVHTree.FromPolygons(P, F); room = next((tuple(o["room"]) for o in parts if o.get("room")), None)
    for what, far in (("skull", skull), *([("hair", hair(room))] if room else [])):
        bad = sum(tree.ray_cast(V((middle + w * (r + 0.02)).tolist()), V(w.tolist()))[0] is None for w, r in zip(WAYS, far)); broken += bad > 0; print(f"{'THROUGH' if bad else 'COVERED'} {n}: {what}, {bad} of {len(WAYS)} ways", flush=True)
sys.exit(broken > 0)
