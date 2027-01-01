"""One quick picture of a unit at rest from any side, while it is being built: blender -b -P art/look.py -- thunder-jaw side board card moves [--fine] [--variant b] [--at attack.4]. Views: board side front three back card -> build/art/look/. `moves`: every frame of every move on one sheet, seen as on the board (`--rows attack,die` for some of them)"""
import pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent)); args = sys.argv[sys.argv.index("--") + 1:]
import bpy, numpy as np
from PIL import Image
import kit, moves, rig as R, sheet, units

VIEWS = dict(board=(40, 38), side=(90, 8), front=(12, 10), three=(55, 14), back=(150, 30)); OUT = sheet.ROOT / "build/art/look"; OUT.mkdir(parents=True, exist_ok=True); t = time.time(); given = lambda name, other: args[args.index(name) + 1] if name in args else other
v = given("--variant", "a"); row, n = given("--at", "idle.0").split(".")


def on(path, hex): im = Image.open(path).convert("RGBA"); g = Image.new("RGBA", im.size, hex); g.alpha_composite(im); g.convert("RGB").save(path)


for name in [a for a in args if a in units.UNITS]:
    views = [a for a in args if a in VIEWS]
    if "card" in args: sheet.CARDS_OUT = OUT; sheet.card(name, units.UNITS[name], 8); on(OUT / f"{name}.png", (74, 84, 104, 255)); (OUT / f"{name}.png").rename(OUT / f"{name}.card.png")
    if "moves" in args:  # one row for each move, all through the same camera
        kit.clear(); kit.fine = False; kit.team_hex = 0x1f9a8a; f = units.UNITS[name](v).freeze(); rows = [r for r in moves.FRAMES if r in given("--rows", ",".join(moves.FRAMES)).split(",") and r in f.moves]; Q = {r: [f.points(p, sheet.FACING) for p in R.play(f.rig, f.moves[r], moves.FRAMES[r], r in moves.LOOPS)] for r in rows}; every = np.concatenate([q[::7] for r in rows for q in Q[r]]); lo, hi = every.min(0), every.max(0); size = hi - lo; N = 250; print("BUILT", name, round(time.time() - t, 1), "s", flush=True)
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in ("LIGHT", "CAMERA")]; kit.studio((N, N), 1.04 * max(size[0], size[2] + 0.6 * size[1]), float(lo[2] + hi[2]) / 2, int(given("--samples", 3)), 38, key=(-1.4, -4.6, 5.2)); s = bpy.context.scene; s.camera.location.x += float(lo[0] + hi[0]) / 2; s.cycles.max_bounces = 1; page = Image.new("RGB", (N * max(moves.FRAMES[r] for r in rows), N * len(rows)), (92, 110, 62)); s.render.filepath = str(OUT / f"{name}.part.png")
        for y, r in enumerate(rows):
            for x, q in enumerate(Q[r]): f.show(q); bpy.ops.render.render(write_still=True); im = Image.open(s.render.filepath).convert("RGBA"); page.paste(im, (x * N, y * N), im)
        (OUT / f"{name}.part.png").unlink(); page.save(OUT / f"{name}.{v}.moves.png"); print("DONE moves", round(time.time() - t, 1), "s", flush=True)
    if not views: continue
    kit.clear(); kit.fine = "--fine" in args; kit.team_hex = 0x1f9a8a; f = units.UNITS[name](v).freeze(); pose = R.play(f.rig, f.moves[row], moves.FRAMES[row], row in moves.LOOPS)[int(n)]; print("BUILT", name, round(time.time() - t, 1), "s", len(f.X), "points", flush=True)
    for view in views:
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in ("LIGHT", "CAMERA")]; yaw, high = VIEWS[view]; Q = f.points(pose, yaw); f.show(Q); lo, hi = Q.min(0), Q.max(0); size = hi - lo; wide = 1.06 * max(size[0], size[2] + 0.6 * size[1] * (high > 20))
        kit.studio((640, 640), wide, float(lo[2] + hi[2]) / 2, int(given("--samples", 5)), high, key=(-1.4, -4.6, 5.2)); s = bpy.context.scene; s.camera.location.x += float(lo[0] + hi[0]) / 2; s.cycles.max_bounces = 2; p = OUT / f"{name}.{v}.{view}.png"; s.render.filepath = str(p); bpy.ops.render.render(write_still=True); on(p, (92, 110, 62, 255) if view == "board" else (120, 122, 126, 255)); print("DONE", p.name, round(time.time() - t, 1), "s", flush=True)
