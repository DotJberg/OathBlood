"""Builds units without rendering them and tries every move: blender -b -P art/check.py -- troll goblins

`@module` loads the units of a file that is not in units.py yet. Without names all units are built.
"""
import importlib, pathlib, sys, time, traceback
sys.path.insert(0, str(pathlib.Path(__file__).parent)); args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
import numpy as np
import kit, sheet, rig as R

units = {u.__name__.replace("_", "-"): u for a in args if a[0] == "@" for u in importlib.import_module(a[1:]).UNITS}
names = [a for a in args if a[0] != "@"]
if not units or any(n not in units for n in names): import units as all_; units = {**all_.UNITS, **units}


def weapon(f):
    """How much of the blade's length the camera sees in the guard; when little, the nearest way to hold it that shows more."""
    if not hasattr(f, "trail"): return ""
    bone, a, b = f.trail; pose = {**f.guard, **f.moves["idle"](0)}; key = "haft" + bone[-1]; now = np.array(pose.get(key, (0, 0, 1)), float); now /= np.linalg.norm(now)
    def seen(haft): d = R.turn(yaw=sheet.FACING) @ f.rig.solve({**pose, key: tuple(haft)})[bone][0] @ (np.array(b, float) - a); d /= np.linalg.norm(d); return np.linalg.norm(d - eye * (d @ eye))
    s = seen(now); tries = [h for h in np.random.default_rng(0).normal(size=(600, 3)) if h @ now > 0.4 * np.linalg.norm(h) and (h[0] < 0) == (key == "haftR")] if s < 0.6 and bone[:4] == "hand" else []
    good = [h / np.linalg.norm(h) for h in tries if seen(h) > 0.85]; return f"blade seen {s:.0%}" + (f" POINTS AT THE VIEWER, {key}={tuple(now.round(2).tolist())}, try {tuple(max(good, key=lambda h: h @ now).round(2).tolist())}" if good else "")


def frame(f):
    """The size of its frames. A sheet has 40, twice with the second look; big ones cost the game memory."""
    w, h = sheet.measure(f, sheet.play_all(f)); return f"frame {w}x{h}" + (" LARGE: swing closer to the body" if w * h > 260000 else "")


def bones(pose):
    """Every bone's turn and place, also of the crew or the birds whose whole poses hang in the pose of some engines."""
    if isinstance(pose, dict): pose = [pose[k] for k in sorted(pose)]
    elif not isinstance(pose, (list, tuple)): return []
    elif len(pose) == 2 and isinstance(pose[0], np.ndarray) and pose[0].shape == (3, 3): return [pose]
    return [b for part in pose for b in bones(part)]


def marks(f):
    """One number for each row of the sheet: `python3 art/motion.py --changed OLD NEW` compares the output of two versions and names the rows to render again."""
    def mark(row): X = np.concatenate([np.concatenate([M.ravel(), p]) for pose in row for M, p in bones(pose)]); return X @ np.random.default_rng(1).normal(size=len(X))
    return " MARKS " + " ".join(f"{r}={mark(row):.3f}" for r, row in sheet.play_all(f).items())


def loose(f):
    """Parts tied to no bone: they would stay behind when the body moves."""
    tied = {o.name for o, *_ in f.ties + getattr(f, "guests", [])}; n = [o.name for o in kit.bpy.context.scene.objects if o.type in ("MESH", "CURVES") and o.name not in tied]; return f" LOOSE: {len(n)} parts are tied to nothing" if n else ""


def rests():
    """An apron rests on the coat however few points of the coat look upwards (`Body.settle`)."""
    B = np.random.default_rng(0).random((40, 3)) * (0.04, 0.04, 1); A = np.vstack([B[:5] * (1, 1, 0), [(9, 9, 0.5)]])
    for n in (1, 3, 8, 40):
        z = R.resting(A, B[:n]); assert z.shape == (6,) and z[0] >= B[0, 2] + 0.0099 and z[5] == 0.5, f"cloth on {n} points"
    body = R.Body.__new__(R.Body); body.limbs = np.arange(3); body.of = np.zeros(3); body.shins = []; body.heads = [np.zeros(3)]; body.fold = body.gap = np.zeros(4); body.loose = np.ones(4)
    for up in (-1, 1):  # no point of the coat looks up, then all of them do
        out = np.vstack([B[:3], B[:4]]); body.over = np.arange(3, 7), np.tile((0.0, 0, up), (4, 1)), np.zeros(4), 0; body.upon = [(np.arange(3, 6), np.arange(6, 7))]
        body.settle(out, [R.turn(pitch=80)], np.zeros((1, 3)), 1); assert np.isfinite(out).all()


eye = np.array((0, -np.cos(np.radians(kit.ELEVATION)), np.sin(np.radians(kit.ELEVATION)))); broken = 0; rests()
for n in names or list(units):
    for v in "ab":
        t = time.time()
        try:
            kit.clear(); kit.fine = False; f = units[n](v); f.freeze()
            for row in ("idle", "walk", "attack", "hit", "die"):
                for k in (0, 0.3, 0.5, 0.8, 1.0):
                    pose = f.rig.solve({**f.guard, **f.moves[row](k)}); assert all(np.isfinite(M).all() and np.isfinite(p).all() for M, p in bones(pose)), f"{row} at {k} is not a pose"
            print("BUILT", n, v, len(f.X), "points", round(time.time() - t, 1), "s", weapon(f), frame(f) + loose(f) + marks(f), flush=True)
        except Exception: broken += 1; print("BROKEN", n, v); print("\n".join(traceback.format_exc().splitlines()[-6:]))
sys.exit(broken > 0)
