"""Renders a unit: its sheet of frames, the mask for the side's colour, and the picture for its card.

blender -b -P art/units.py -- footmen                 everything: data/art/units/footmen{,.b}{,.mask}.png and data/art/cards/footmen.png
blender -b -P art/units.py -- footmen --only attack   one row again (also: --only card), then packs what there is
"""
import atexit, json, math, os, pathlib, subprocess, sys, time
import bpy
import numpy as np
from PIL import Image, ImageFilter
import black, kit, moves, rig as R
from people import Head

ROOT = pathlib.Path(__file__).parent.parent; WORK = ROOT / "build/art/frames"; UNITS_OUT = ROOT / "data/art/units"; CARDS_OUT = ROOT / "data/art/cards"
RAW = WORK / f"raw{os.getpid()}.exr"; atexit.register(lambda: RAW.unlink(missing_ok=True))  # several units may render at the same time
DENSITY, FACING, FOOT = 96, 40, (0.5, 0.82)  # pixels per unit of length; degrees from the camera; where the ground point is in a frame
UP, DEEP = math.cos(math.radians(kit.ELEVATION)), math.sin(math.radians(kit.ELEVATION))
ROWS = list(moves.FRAMES)


def on_screen(Q): return Q[:, 0] * DENSITY, (Q[:, 2] * UP + Q[:, 1] * DEEP) * DENSITY


def frame_size(all_points):
    wide = tall = deep = 0
    for Q in all_points: x, y = on_screen(Q); wide, tall, deep = max(wide, np.abs(x).max()), max(tall, y.max()), max(deep, -y.min())
    four = lambda v: int(math.ceil(v / 4) * 4)
    return four(2 * wide + 10), four(max((tall + 6) / FOOT[1], (deep + 6) / (1 - FOOT[1])))


def read(path):
    """The picture (straight from the light, 0 to 1), how much of each pixel is covered, and the team mask."""
    import OpenImageIO as oiio
    f = oiio.ImageInput.open(str(path)); at, part = {}, 0
    while f.seek_subimage(part, 0):
        px = f.read_image(part, 0, 0, f.spec().nchannels, "float"); at.update({n: px[..., i] for i, n in enumerate(f.spec().channelnames)}); part += 1
    f.close(); get = lambda name: next(v for k, v in at.items() if k.endswith(name))
    px = np.stack([get("Combined." + c) for c in "RGBA"], -1); px[..., 3] = np.maximum(px[..., 3], np.minimum(px[..., :3].max(-1), 1)); return px, get("team.R")  # light without a surface, such as the thin edge of a flame, covers as much as it shines: else its colour turns lime


def halve(a, k=2): return a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, *a.shape[2:]).mean((1, 3))


def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def finish(path, Q=None, line=0.62):
    """Puts a soft contact shadow (from the points Q) and a thin dark line round the fighter. Returns picture and mask, 0 to 255."""
    px, team = read(path); px, team = halve(np.maximum(px, 0)), halve(team); a = np.clip(px[..., 3], 0, 1); safe = np.maximum(a, 1e-4)
    colour = srgb(px[..., :3] / safe[..., None]); mask = np.clip(team / safe, 0, 1) * (a > 0.01); h, w = a.shape
    under = np.zeros_like(a)
    if Q is not None:
        z = np.maximum(Q[:, 2], 0); x = w * FOOT[0] + (Q[:, 0] + 0.16 * z) * DENSITY; y = h * FOOT[1] - (Q[:, 1] + 0.10 * z) * DEEP * DENSITY
        i = (np.clip(y, 0, h - 1).astype(int), np.clip(x, 0, w - 1).astype(int)); low = float(np.percentile(z, 1)) if len(z) else 0.0; aloft = min(1.0, max(0.0, low - 0.12)); S = np.zeros_like(a); np.maximum.at(S, i, np.exp(-(z - low * (aloft > 0)) / (0.55 + 0.6 * aloft)) * (1 - 0.25 * aloft))  # a flyer keeps a wide soft shadow below it
        blur = lambda im, r: np.asarray(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) / 255
        S = blur(np.asarray(Image.fromarray((S * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) / 255, 2.2 + 3 * aloft); S = 0.62 * np.maximum(S, 0.8 * blur(S, 4))
        fy, fx = np.mgrid[0:h, 0:w]; edge = np.minimum(np.minimum(fx, w - 1 - fx), np.minimum(fy, h - 1 - fy)) / 8; under = S * np.clip(edge, 0, 1)
    if line:
        ring = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.45))) / 255 * line; under = np.maximum(under, ring)
    whole = a + under * (1 - a); out = (colour * a[..., None] + np.array((20, 16, 19)) / 255 * (under * (1 - a))[..., None]) / np.maximum(whole, 1e-4)[..., None]
    out = np.dstack([out, whole]); out[whole < 0.006] = 0
    return (out * 255 + 0.5).astype(np.uint8), (mask * a / np.maximum(whole, 1e-4) * 255 + 0.5).astype(np.uint8)


def set_up(w, h, samples, scale=2, **more):
    kit.studio((w * scale, h * scale), max(w, h) / DENSITY, 0, samples, **more); s = bpy.context.scene
    s.render.image_settings.media_type = "MULTI_LAYER_IMAGE"; s.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; s.render.image_settings.color_depth = "16"
    v = bpy.context.view_layer; a = v.aovs.add(); a.name = "team"; v.name = "ViewLayer"
    s.render.use_persistent_data = True; s.cycles.debug_bvh_type = "DYNAMIC_BVH"  # most of a small frame is setting up
    return s


def aim_camera(h):
    """The ground point under the fighter lands at FOOT."""
    cam = bpy.context.scene.camera; lift = (FOOT[1] - 0.5) * h / DENSITY; e = math.radians(kit.ELEVATION)
    centre = np.array((0, math.sin(e), math.cos(e))) * lift; cam.location = centre + np.array((0, -math.cos(e), math.sin(e))) * 12


def frame_border(Q, w, h, wide):
    """Renders only the part of the frame with something in it."""
    x, y = on_screen(Q); m = 40 if wide else 6; r = bpy.context.scene.render; r.use_border, r.use_crop_to_border = True, False; cut = lambda v: min(1.0, max(0.0, v))
    r.border_min_x, r.border_max_x = cut(0.5 + (x.min() - m) / w), cut(0.5 + (x.max() + m) / w); r.border_min_y, r.border_max_y = cut(1 - FOOT[1] + (y.min() - m) / h), cut(1 - FOOT[1] + (y.max() + m) / h)


# ---------------------------------------------------------------- blood

def blood(kind, i, pose, facing, rnd, hex=0x6e0b0b, scale=1.0, spill=1.0):
    """Drops in the air when struck, a pool under the fallen. Returns the objects."""
    if kind not in ("hit", "die") or hex is None: return []
    red = kit.paint(hex, kind="wet"); M = R.turn(yaw=facing); chest = M @ np.array(next(pose[b][1] for b in ("chest", "trunk", "seg0") if b in pose)) * scale; k_ = max(0.8, scale) ** 0.7; out = []
    if (kind, i) in (("hit", 0), ("hit", 1), ("die", 0), ("die", 1)):
        t = 0.05 + 0.10 * i
        for _ in range(11 if kind == "hit" else 15):
            v = M @ np.array((rnd.normal(-1.3, 1.1), rnd.normal(-0.2, 1.0), rnd.normal(1.7, 0.8))); p = chest + (0, -0.26, 0.22) + v * t + M @ np.array((-0.06, -0.20, 0)); p = p - (0, 0, 4.9 * t * t)
            r = rnd.uniform(0.010, 0.024) * (1 - 0.25 * i); d = v - (0, 0, 9.8 * t); d = d / np.linalg.norm(d); out.append(kit.tube([p - d * r * 1.8, p, p + d * r * 1.2], [r * 0.25, r, r * 0.6], red, seg=8, n=2))
    if kind == "die" and i >= 3:
        size = (0.13, 0.27, 0.35)[i - 3] * k_ * spill; c = chest * (1, 1, 0) + (-0.04, -0.30, 0.004); q = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        r = size * (1 + 0.16 * np.sin(3 * q + 1) + 0.10 * np.sin(5 * q + 2) + 0.05 * np.sin(9 * q)); ring = [kit.V((c[0] + math.cos(a) * b * 1.25, c[1] + math.sin(a) * b, c[2])) for a, b in zip(q, r)]
        out.append(kit.mesh([kit.V(c) + kit.V((0, 0, 0.006))] + [v.lerp(kit.V(c), 0.12) + kit.V((0, 0, 0.006)) for v in ring] + ring, [(0, 1 + j, 1 + (j + 1) % 48) for j in range(48)] + [(1 + j, 49 + j, 49 + (j + 1) % 48, 1 + (j + 1) % 48) for j in range(48)], red))
        for k in range(5): a = rnd.uniform(0, 6.28); b = size * rnd.uniform(1.25, 1.7); out.append(kit.ball((c[0] + math.cos(a) * b * 1.2, c[1] + math.sin(a) * b, 0.002), (0.016 * rnd.uniform(0.5, 1.3), 0.013, 0.003), red))
    return out


def trail(f, move, t, facing, span=0.17, strength=1.0):
    """The streak a blade leaves in the last moment before `t`. `f.trail` is (bone, inner point, outer point) in the neutral pose."""
    bone, a, b = f.trail; M = R.turn(yaw=facing); rows = []; n, w = 33, 9
    for k in np.linspace(max(0, t - span), t, n):
        rot, p = f.rig.solve(move(k))[bone]; rows.append([M @ (p + rot @ (np.array(x) - f.rig.bones[bone][1])) for x in (a, b)])
    P = np.array(rows) * f.size; P[..., 2] = np.maximum(P[..., 2], 0.01); step = np.diff(P[:, 1], axis=0); blade = P[-1, 1] - P[-1, 0]; fade = np.linspace(0, 1, n) ** 1.8  # the floor is the same as in Body.points
    if not f.thrusts and np.linalg.norm(step, axis=1).sum() < 0.5: return []  # too slow to blur
    if f.thrusts:  # a dart of air round the blade
        side = np.cross(blade, (0, -UP, DEEP)); side *= (0.17 if f.thrusts is True else f.thrusts) / np.linalg.norm(side); tip = P[-1, 1] + 0.12 * blade / np.linalg.norm(blade); start = P[-1, 0] - 0.55 * blade; k = np.linspace(0, 1, n)[:, None]; mid = start + (tip - start) * k; P = np.stack([mid - side * (1 - k ** 3), mid + side * (1 - k ** 3)], 1); fade = np.sin(math.pi * k[:, 0] ** 1.5) ** 0.8
    V_ = np.array([P[i, 0] + (P[i, 1] - P[i, 0]) * j / (w - 1) for i in range(n) for j in range(w)]); g = strength * np.array([[fade[i] * math.sin(math.pi * j / (w - 1)) ** 0.8] * 3 for i in range(n) for j in range(w)])
    o = kit.solid(V_, [(i * w + j, i * w + j + 1, i * w + w + j + 1, i * w + w + j) for i in range(n - 1) for j in range(w - 1)], kit.streak_paint(), tint=g); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return [o]


# ---------------------------------------------------------------- the command

def shoot(path):
    bpy.context.scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)


def save(im, path, lossy=False):
    path.parent.mkdir(parents=True, exist_ok=True); im.save(path)
    tool = pathlib.Path.home() / ".cargo/bin/oxipng"; subprocess.run([str(tool), "-q", "-o", "4", "--strip", "all", str(path)] if tool.exists() else ["optipng", "-quiet", str(path)], check=False)


def reach(f, poses):
    """What lies outside the fighter and must fit in the frame too: the pool of blood and the way of the blade."""
    M = R.turn(yaw=FACING); c = M @ np.array(next(poses["die"][-1][b][1] for b in ("chest", "trunk", "seg0") if b in poses["die"][-1])) * f.size * (1, 1, 0) + (-0.04, -0.30, 0); r = 0.60 * max(0.8, f.size) ** 0.7; q = np.linspace(0, 2 * np.pi, 16); out = [c + np.stack([np.cos(q) * r * 1.2, np.sin(q) * r, 0 * q], 1)] if getattr(f, "blood", 1) is not None else []
    if hasattr(f, "trail"): bone, _, b = f.trail; out += [np.array([M @ (p + rot @ (np.array(b) * 1.03 - f.rig.bones[bone][1])) for rot, p in (f.rig.solve(f.moves["attack"](k))[bone] for k in np.linspace(0.2, 0.75, 24))]) * f.size]
    return out


def measure(f, poses):
    w, h = frame_size([f.points(p, FACING, every=5) for row in poses.values() for p in row] + reach(f, poses))
    return w, h + 4 * ("breath" in poses and h % 5 == 0)  # scene.py, tell.py and black.py take a sheet for one of five rows if five divides its height


def play_all(f): return {r: R.play(f.rig, f.moves[r], moves.FRAMES[r], r in moves.LOOPS) for r in ROWS if r in f.moves}


def sheet(name, build, only, samples, variants="ab"):
    """Renders both variants of a fighter, frame by frame."""
    shots = {}; kept = WORK / f"{name}.size.json"; rows = [r for r in ROWS if not only or r in only]
    kit.fine, kit.team_hex = False, None; took = []
    for v in variants:
        if v == variants[0] and not (samples <= 6 and kept.exists()):  # one frame for both looks; a quick preview keeps the last one
            other = [x for x in "ab" if x != v][0]; kit.clear(); f = build(other).freeze(); far = measure(f, play_all(f)); kit.clear(); f = build(v).freeze(); poses = play_all(f); size = tuple(map(max, far, measure(f, poses), json.loads(kept.read_text()) if only and kept.exists() else (0, 0)))  # rows that are kept must not lose an edge
            WORK.mkdir(parents=True, exist_ok=True); kept.write_text(json.dumps(size))
        else: kit.clear(); f = build(v).freeze(); poses = play_all(f); size = tuple(json.loads(kept.read_text()))
        w, h = size
        def light(): set_up(w, h, samples, key=(-1.4, -4.6, 5.2), far=getattr(f, "lamps", 1.0)).cycles.max_bounces = 2; aim_camera(h)
        light()
        def one(r, i):
            Q = f.points(poses[r][i], FACING); f.show(Q); rnd = np.random.default_rng(i + 5); drops = blood(r, i, poses[r][i], FACING, rnd, getattr(f, "blood", 0x5f6a12 if isinstance(f.rig, (R.Crawler, R.Chain)) else 0x6e0b0b), f.size, getattr(f, "spill", 1))
            if r == "attack" and i in moves.STRIKE and hasattr(f, "trail"): late = i - moves.STRIKE[0]; drops += trail(f, f.moves[r], i / moves.FRAMES[r], FACING, (0.17 + 0.10 * late) * getattr(f, "blur", 1), 1 - 0.35 * late)
            frame_border(np.concatenate([Q, *(np.array([v.co[:] for v in o.data.vertices]).reshape(-1, 3) for o in drops if o.type == "MESH")]), w, h, bool(drops)); shoot(RAW); out = finish(RAW, Q)
            for o in drops: bpy.data.objects.remove(o)
            return out
        again, dark = True, []
        for r in [r for r in rows if r in poses]:
            for i in range(len(poses[r])):
                t = time.time(); im, mask = one(r, i)
                if black.blob(im).sum() > 8 and again:  # Blender on the Mac now and then loses the colours of a part for a whole run: build the fighter anew, once, and draw this frame again
                    again = False; kit.clear(); f = build(v).freeze(); light(); im, mask = one(r, i)
                if black.blob(im).sum() > 8: dark.append(f"{r} {i}")
                Image.fromarray(im).save(WORK / f"{name}.{v}.{r}.{i}.png"); Image.fromarray(mask).save(WORK / f"{name}.{v}.{r}.{i}.mask.png")
                took.append(time.time() - t)
        if dark: print(f"WRONG black {name}.{v}: {', '.join(dark)}", flush=True)  # or it is meant to be that dark: look at it
        print(f"ROWS {name}.{v} {' '.join(rows)}: {np.mean(took):.2f} s per frame, {w}x{h}", flush=True)
    return "breath" in poses


def refit(im, w, h):
    """A frame rendered at another size, with its ground point where the new size has it: `measure` counts every pose, so nothing is lost but empty edge."""
    new = Image.new(im.mode, (w, h)); new.paste(im, ((w - im.width) // 2, round(FOOT[1] * (h - im.height)))); return new


def pack(name, breathes):
    w, h = json.loads((WORK / f"{name}.size.json").read_text()); rows = [r for r in ROWS if r != "breath" or breathes]  # the game counts on six rows for all who breathe, even while the last is not rendered
    for v in "ab":
        big, mask = Image.new("RGBA", (w * 8, h * len(rows))), Image.new("L", (w * 8, h * len(rows)))
        for y, r in enumerate(rows):
            for x in range(moves.FRAMES[r]):
                p = WORK / f"{name}.{v}.{r}.{x}.png"
                if not p.exists(): print("MISSING", p.name); continue
                im = Image.open(p)
                if im.size != (w, h): im = refit(im, w, h); Image.fromarray(np.asarray(refit(Image.open(p.with_suffix(".mask.png")), w, h))).save(p.with_suffix(".mask.png")); im.save(p); print("moved into the new frame:", p.name)
                a = np.asarray(im)[..., 3]; edge = max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())
                if edge > 40: print("CUT OFF at the frame's edge:", p.name)
                big.paste(im, (x * w, y * h)); mask.paste(Image.open(p.with_suffix(".mask.png")), (x * w, y * h))
        end = "" if v == "a" else ".b"; save(big, UNITS_OUT / f"{name}{end}.png"); save(mask, UNITS_OUT / f"{name}{end}.mask.png")


def frame(spec, f, pose, head, facing, at):
    """Where a card's camera looks, and its lens: the leader's head takes the share `close` of the picture's height and stands in the upper third. `close` 0, or a beast without a Head: as `look` and `lens` say."""
    close = spec.get("close", 0.20 if type(f.rig) is R.Crewed else 0.20 if type(f.rig) is R.Mounted else 0.25 if len(spec["who"]) > 1 else 0.30); look, eye = np.array(spec["look"], float), np.array(spec["from"], float)
    if not close or head is None: return look, spec["lens"]
    bone = "head" if "head" in f.rig.bones else "muzzle"; M, p = pose[bone]; c = R.turn(yaw=facing) @ (p + M @ (head.at - f.rig.bones[bone][1])) * f.size + np.array(at); high = 24 * head.size * f.size / close; wide = high * 1.25
    return np.array((np.clip(look[0], c[0] - 0.2 * wide, c[0] + 0.2 * wide), c[1], c[2] - 0.17 * high)), 36 * np.linalg.norm(eye - c) / wide


def crumbs(a, most=1100):
    """Where a card holds the cut-off end of a thing that is itself outside the picture: small islands at the border. `a`: how opaque each point is."""
    h, w = a.shape; ok = a > 8 / 255; big, out = set(), np.zeros(a.shape, bool)
    for p in [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]:
        if not ok[p] or p in big or out[p]: continue
        isle, todo, small = {p}, [p], True
        while todo and small:
            y, x = todo.pop()
            for q in [(i, j) for i in range(max(0, y - 1), min(h, y + 2)) for j in range(max(0, x - 1), min(w, x + 2)) if ok[i, j]]:
                if q in big: small = False
                elif q not in isle: isle.add(q); todo.append(q)
            small = small and len(isle) <= most
        if small: out[tuple(np.array(list(isle)).T)] = True
        else: big |= isle
    return out


def card(name, build, samples):
    """The leader and mates, close up and in the faction's colour. Each of them is built, posed, and left standing in the scene."""
    spec = build.card; kit.clear(); kit.fine, kit.team_hex = True, spec["team"]; t = time.time()
    look, lens = None, 0
    for place, (v, change, facing, at) in enumerate(spec["who"]):
        kit.cast = (build.__module__.replace("__main__", "units"), name, place); Head.made.clear(); f = build(v).freeze(); g = {**f.guard, **change}; pose = R.play(f.rig, lambda t: g, 1, False)[0]; f.show(f.points(pose, facing, at))
        if look is None: look, lens = frame(spec, f, pose, Head.made[0] if Head.made else None, facing, at)
    set_up(720, 576, samples, 2 if samples >= 16 else 1, key=(-4.2, -3.4, 3.4), drama=1.0); cam = bpy.context.scene.camera; cam.data.type = "PERSP"; cam.data.lens = lens
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.location.z += max(0, look[2] - 1.9)  # a face high up gets the same light as a man's
    look, at = kit.V(look), kit.V(spec["from"]); cam.location = at; cam.rotation_euler = (look - at).to_track_quat("-Z", "Y").to_euler()
    shoot(RAW); px, _ = read(RAW); px = halve(np.maximum(px, 0)) if samples >= 16 else px; a = np.clip(px[..., 3], 0, 1)
    if not spec.get("loose"): a = np.where(crumbs(a), 0, a)  # `loose`: this card keeps them, they belong to something in sight
    im = np.dstack([srgb(px[..., :3] / np.maximum(a, 1e-4)[..., None]) * (a > 0.004)[..., None], a]); save(Image.fromarray((im * 255 + 0.5).astype(np.uint8)), CARDS_OUT / f"{name}.png")
    print(f"CARD {name}: {time.time() - t:.0f} s", flush=True)


def main(units):
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; only = []
    for a in args[args.index("--only") + 1:] if "--only" in args else []:  # "attack,hit" or "attack hit"
        if a.startswith("--"): break
        only += a.split(",")
    if bad := set(only) - {*ROWS, "card"}: sys.exit(f"no such row: {' '.join(sorted(bad))}")
    samples = int(args[args.index("--samples") + 1]) if "--samples" in args else 0; names = [a for a in args if a in units]
    if not names: sys.exit(f"which unit? {' '.join(units)}")
    for name in names:
        if not only or set(only) & set(ROWS): six = sheet(name, units[name], [o for o in only if o in ROWS], samples or 7, args[args.index("--variant") + 1] if "--variant" in args else "ab"); samples and samples <= 6 or pack(name, six)  # a preview stays out of data/art
        if not only or "card" in only: card(name, units[name], samples or 20)
