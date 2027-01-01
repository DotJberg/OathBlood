"""Ground and the things that stand on it: data/art/ground/[<land>/]<name>.png and data/art/terrain/[<land>/]<name>.png

nice -n 10 env -u DISPLAY blender -b -t 4 -P art/terrain.py -- plain forest wall-*    pictures every land shares, by name or pattern
... -- orcs/*                       one land; without names everything
... -- thing:hill ground:hill       hill and forest are both
... -- --samples 6 --to build/art/try wall-10      a quick look, somewhere else

A tile is TILE units wide. The board draws tiles as squares, so the ground is stretched away from the camera until it
fills one: TILE across is DEPTH deep. Ground repeats over 4 by 4 tiles. Things have their tile's middle at sheet.FOOT, like units.
What there is stands in lands.py: a land is a palette, a set of plants and a way of building.
"""
import sys, pathlib, time
from fnmatch import fnmatch
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
import sheet
from PIL import Image, ImageFilter
import earth, lands
from earth import TILE, DEPTH, MANY

OUT = pathlib.Path(__file__).parent.parent / "data/art"
sheet.DENSITY = 192  # pixels for each unit: things are seen close up, so they have twice what a unit's sheet has
HALF_TILE, UP = TILE / 2 * sheet.DENSITY, sheet.UP * sheet.DENSITY  # half a tile, and one unit upwards, in pixels
OVER = 4  # pixels that things which join reach over the tile's edge, so no gap shows when they are scaled


def calm(im, share=0.80, by=1):
    """The ground must be calmer than the squads on it: blades and pebbles keep this share of their contrast, broad patches all of it. It still wraps around."""
    a = np.asarray(im).astype(float); w = 64 * by; big = Image.fromarray(np.pad(a, ((w, w), (w, w), (0, 0)), "wrap").astype(np.uint8)).filter(ImageFilter.GaussianBlur(14 * by)); broad = np.asarray(big).astype(float)[w:-w, w:-w]; return Image.fromarray((broad + share * (a - broad) + 0.5).clip(0, 255).astype(np.uint8))


def render_ground(build, path, samples, by=1):
    """Seen from the unit's camera, lit evenly, and cut to exactly 4 tiles. `by` 2 is the fine one, for quality above Low."""
    px = 592 * by; build(); studio(px * 2, MANY * TILE, 0.0, samples, sun=True)
    shoot(sheet.RAW.with_suffix(".png"), False); calm(Image.open(sheet.RAW.with_suffix(".png")).convert("RGB").resize((px, px), Image.BOX), by=by).save(path, optimize=True); sheet.RAW.with_suffix(".png").unlink()


def surface_points(count=240000):
    """Points spread evenly over everything in the scene, for the soft shadow on the ground."""
    deps = bpy.context.evaluated_depsgraph_get(); rnd = np.random.default_rng(1); A = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH": continue
        e = o.evaluated_get(deps); me = e.to_mesh(); me.calc_loop_triangles(); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T)
        P = np.column_stack([P.reshape(-1, 3), np.ones(len(P) // 3)]) @ np.array(e.matrix_world).T; A.append(P[T.reshape(-1, 3), :3]); e.to_mesh_clear()
    if not A: return np.zeros((1, 3))
    A = np.concatenate(A); size = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); k = rnd.choice(len(A), count, p=size / size.sum()); u = rnd.dirichlet((1, 1, 1), count)
    return (A[k] * u[..., None]).sum(1)


def hair_points():
    """Where grass, stalks and straw are."""
    out = []
    for o in bpy.context.scene.objects:
        if o.type == "CURVES": P = np.empty(len(o.data.points) * 3, np.float32); o.data.points.foreach_get("position", P); out.append(P.reshape(-1, 3) + np.array(o.matrix_world.translation))
    return out


def shadow(Q, w, h, fy, cast=True):
    """What the things keep the light from: dark at their feet, soft and fainter to the right of what is tall."""
    Q = Q[Q[:, 2] > -0.01]; z = np.maximum(Q[:, 2], 0); D = sheet.DENSITY; blur = lambda A, r: np.asarray(Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) / 255; out = np.zeros((h, w))
    for reach, fade, strength, soft in ((0.0, 0.12, 0.60, 5), (0.34, 1.1, 0.52, 11))[:1 + cast]:
        S = np.zeros((h, w)); i = (np.clip(fy - (Q[:, 1] + reach * 0.6 * z) * sheet.DEEP * D, 0, h - 1).astype(int), np.clip(w / 2 + (Q[:, 0] + reach * z) * D, 0, w - 1).astype(int)); np.maximum.at(S, i, np.exp(-z / fade))
        S = np.asarray(Image.fromarray((S * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) / 255; out = np.maximum(out, strength * blur(S, soft))
    return out


def inside(n, zero, low, high):
    """How much of each of n rows or columns lies between two borders, counted from `zero`."""
    c = np.arange(n) - zero; return np.clip(c + 1 - low, 0, 1) * np.clip(high - c, 0, 1)


def render_thing(build, path, samples, joins=None):
    """`joins` is (sides, height, half): the sides on which the picture is cut to meet its neighbour, how high the cut across the top of a strip lies, and how far the strip reaches from the middle."""
    build(); bpy.context.view_layer.update(); Q = surface_points(); seen = np.concatenate([Q] + hair_points()); w, h = sheet.frame_size([seen]); w += 420; h = math.ceil((h + 200) / 100) * 100; fy = h * 82 // 100
    sheet.set_up(w, h, samples, sun=True, key=(-1.4, -4.6, 5.2)).cycles.max_bounces = 2; sheet.aim_camera(h); sides, high, half = joins or (0, 0, 0); lift, far = high * UP, 1e6
    left, right, top, low = (-HALF_TILE if sides & 8 else -far), (HALF_TILE if sides & 2 else far), (-HALF_TILE if sides & 1 else -far), (HALF_TILE if sides & 4 else far)
    y0, y1 = earth.own.pop("pit", (0, 0)); hole = mesh([(x, y, -0.004) for y in (-9, y0, y1, 9) for x in (-9, 9)], [(0, 1, 3, 2), (4, 5, 7, 6)]); hole.is_holdout = True; hole.visible_shadow = hole.visible_diffuse = hole.visible_glossy = False  # what lies under the ground isn't seen
    x, y = sheet.on_screen(seen); part = np.array(((max(x.min(), left) - 24, min(x.max(), right) + 24), (max(y.min(), -low) - 24, min(y.max(), lift - top) + 24))) / ((w,), (h,)) + ((0.5,), (1 - fy / h,)); r = bpy.context.scene.render; r.use_border = True  # only what will be seen
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = np.clip(part.ravel(), 0, 1)
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT" and o.data.use_shadow: o.data.angle = 0.14
    for m in bpy.data.materials:
        if m.node_tree and not m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value: m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.12  # weathered wood and stone don't shine
    sheet.shoot(sheet.RAW); im, mask = sheet.finish(sheet.RAW, None, 0 if path.stem.startswith(("detail", "crops", "spores")) else 0.5); under = shadow(np.concatenate([earth.own.pop("cast", Q), earth.own.pop("shade", Q[:0])]), w, h, fy, not path.stem.startswith("house-")) * (0 if path.stem.endswith("-front") or path.stem in ("crops-cut", "breach") else 0.35 if path.stem.startswith("crops") else 1)  # the game casts a house's shadow itself; what is drawn over a squad's legs throws none, and between the tiles of one field there is none
    if joins:
        keep = inside(h, fy, top - lift - OVER, far)[:, None] * inside(w, w / 2, left - OVER, right + OVER)[None]; under = under * inside(h, fy, top, low)[:, None] * inside(w, w / 2, left, right)[None]
        if sides & 4: strip = 1 - inside(w, w / 2, -half * sheet.DENSITY, half * sheet.DENSITY)[None] * inside(h, fy, low - lift + OVER, far)[:, None]; keep *= strip * inside(h, fy, -far, low + OVER)[:, None]; under = under * strip
        im = im.astype(float); im[..., 3] *= keep; mask = mask * keep
    a = im[..., 3] / 255; whole = a + under * (1 - a); out = np.dstack([(im[..., :3] * a[..., None] + np.array((20, 16, 19)) * (under * (1 - a))[..., None]) / np.maximum(whole, 1e-4)[..., None], whole * 255]); mask = mask * a / np.maximum(whole, 1e-4)
    out[whole < 0.008] = 0; out, mask = (out + 0.5).astype(np.uint8), (mask + 0.5).astype(np.uint8)
    y, x = np.nonzero(out[..., 3]); wide = math.ceil(max(w / 2 - x.min(), x.max() + 1 - w / 2)) + 2; tall = math.ceil(max((fy - y.min() + 2) / 41, (y.max() + 3 - fy) / 9)) * 50; up = tall * 82 // 100  # the ground point stays on a whole pixel
    if min(x.min(), y.min(), w - 1 - x.max(), h - 1 - y.max()) < 2: print("CUT OFF at the frame's edge:", path)
    out, mask = (np.pad(A, ((up, tall), (wide, wide)) + ((0, 0),) * (A.ndim - 2))[fy:fy + tall, w // 2:w // 2 + 2 * wide] for A in (out, mask))
    sheet.save(Image.fromarray(out), path)
    if mask.max() > 200: sheet.save(Image.fromarray(mask), path.with_name(path.stem + ".mask.png"))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; take = lambda name, other: (args.pop(args.index(name) + 1), args.remove(name))[0] if name in args else other
    samples, out = int(take("--samples", 0)), pathlib.Path(take("--to", OUT)); did = 0; fine = "--fine" in args; args = [a for a in args if a != "--fine"]
    for land, there in lands.LANDS.items():
        for kind, names in (("ground", there.grounds), ("terrain", there.things)):
            for name, build in names.items():
                full = f"{land}/{name}".lstrip("/")
                if args and not any(fnmatch(full, a.split(":")[-1]) and (":" not in a or a.startswith(kind[:2]) or kind == "terrain" and a.startswith("thing")) for a in args): continue
                t = time.time(); path = out / kind / f"{full}.png"; path.parent.mkdir(parents=True, exist_ok=True); sheet.WORK.mkdir(parents=True, exist_ok=True); clear(); earth.own["grass"] = there.grass; did += 1
                if kind == "ground": render_ground(build, path.with_suffix(".fine.png") if fine else path, samples or 24, 1 + fine)
                else: render_thing(build, path, samples or (12 if name.startswith("open") else 8), lands.joins(there, name))
                print(f"DONE {kind}:{full} {time.time() - t:.0f} s", flush=True)
    if not did: sys.exit(f"nothing is called {' '.join(args)}")
