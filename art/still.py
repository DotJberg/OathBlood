"""One face of a card, close up: blender -b -P art/still.py -- wave-dancers:0 [--samples 8] -> build/art/stills/wave-dancers-0.png
wave-dancers:0:90 turns the fighter: 0 looks at the camera, 90 shows the side, 145 the back."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import units, sheet, kit
args = sys.argv[sys.argv.index("--") + 1:]; samples = int(args[args.index("--samples") + 1]) if "--samples" in args else 8
sheet.CARDS_OUT = pathlib.Path(__file__).parent.parent / "build/art/stills"; sheet.CARDS_OUT.mkdir(parents=True, exist_ok=True)
for a in args:
    if ":" not in a: continue
    name, i, *turn = a.split(":"); i = int(i); real = units.UNITS[name]
    def build(v): kit.cast = (real.__module__, name, i); return real(v)
    v, change, facing, at = real.card["who"][i]
    if turn: facing, change = float(turn[0]), {**change, "hips": (0, 0, 0), "spine": (0, 0, 0), "head": (0, 0, 0)}
    build.card = {**real.card, "close": 0.50 if "--hat" in args else 0.62, "who": [(v, change, facing, (0.02, -0.35, 0))]}; build.__module__ = real.__module__; sheet.card(a.replace(":", "-"), build, samples)
