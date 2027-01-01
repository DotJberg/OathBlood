"""Looks for faults of movement in finished sheets, without rendering: python3 art/motion.py [--strips FOLDER] [--films FOLDER] [--draw] [--frames] [unit ...]

Prints one line for each fault it finds, `unit look: what`, and writes all numbers to build/art/motion.json.
`--strips` also draws every move in a row, at the size on a screen 1080 pixels high and twice that. `--films` draws GIFs in the
game's own time. `--frames` takes the single frames of a preview (build/art/frames) instead of data/art/units.

After a change in art/moves.py only some rows need new pictures: `--changed OLD NEW` compares what art/check.py printed with the
old and the new code and prints `unit row,row`. `--unpack unit ...` cuts the finished sheets into single frames first, so that
`art/units.py -- unit --only row,row` packs the untouched rows again too.
"""
import json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT = pathlib.Path(__file__).parent.parent; SHEETS = ROOT / "data/art/units"; WORK = ROOT / "build/art/frames"
ROWS = dict(idle=6, walk=8, attack=8, hit=3, die=6, breath=8); FOOT = (0.5, 0.82)
TIME = dict(idle=1 / 6, walk=1 / 13, attack=0.52 / 8, hit=0.1, die=0.55 / 6, breath=0.15)  # seconds a frame stays, from game/stage.blood and Actor.pose
SEEN = 0.42  # pixels on a screen 1080 high for one of the sheet: a tile is 118 there, see ROWS_NEAR, TILE_PIXELS, PEOPLE
BLUE = (0x2f, 0x6f, 0xdc, 255)


def cells(unit, look, single=False, k=1):
    """{row: [picture in the side's colour]}; None where a frame is missing. `k` 2: at half the size."""
    end = "" if look == "a" else ".b"; out = {}
    def tint(im, mask): im = im.convert("RGBA").reduce(k); return np.asarray(Image.composite(ImageChops.multiply(im, Image.new("RGBA", im.size, BLUE)), im, mask.convert("L").reduce(k)))
    if single:
        for r, n in ROWS.items():
            files = [WORK / f"{unit}.{look}.{r}.{i}.png" for i in range(n)]
            if any(p.exists() for p in files): out[r] = [tint(Image.open(p), Image.open(p.with_suffix(".mask.png"))) if p.exists() else None for p in files]
        return out
    big = tint(Image.open(SHEETS / f"{unit}{end}.png"), Image.open(SHEETS / f"{unit}{end}.mask.png")); rows = 5 if big.shape[0] % 5 == 0 else 6; h, w = big.shape[0] // rows, big.shape[1] // 8
    for y, r in enumerate(list(ROWS)[:rows]):
        cut = [big[y * h:(y + 1) * h, x * w:(x + 1) * w] for x in range(ROWS[r])]; out[r] = [c if c[..., 3].max() > 20 else None for c in cut]
    return out


def numbers(px):
    """What one frame measures: body without shadow, streak and drops as far as opacity tells them apart."""
    a = px[..., 3] > 200; ys, xs = np.nonzero(a)
    if not len(ys): return None
    h, w = a.shape; low, high = np.percentile(ys, 99.5), np.percentile(ys, 0.5); foot = xs[ys > low - 0.12 * (low - high)]
    return dict(area=int(a.sum()), x=float(xs.mean() - w * FOOT[0]), y=float(h * FOOT[1] - ys.mean()), low=float(h * FOOT[1] - low), top=float(h * FOOT[1] - high), foot=float(foot.mean() - w * FOOT[0]), light=float(np.median(px[a][:, :3].mean(1))))


def apart(p, q):
    """How different two frames are, 0 to 1: the share of what either covers where the pictures don't agree."""
    a, b = p[..., 3:] / 255, q[..., 3:] / 255; d = np.abs(p[..., :3] * a - q[..., :3] * b).mean(-1) / 255 * 2 + np.abs(a - b)[..., 0]; return float(np.minimum(d, 1).sum() / max(1.0, np.maximum(a, b).sum()))


def judge(job):
    unit, look, single = job; C = cells(unit, look, single, 2); bad = []; say = bad.append; N = {}; D = {}
    small = C
    for r, cs in C.items():
        for i, c in enumerate(cs):
            if c is None: say(f"{r} {i} missing"); continue
            e = c[..., 3]; edge = max(e[0].max(), e[-1].max(), e[:, 0].max(), e[:, -1].max())
            if edge > 30: say(f"{r} {i} cut off at the edge")
        N[r] = [None if c is None else numbers(c) for c in cs]
        if None in N[r]: continue
        s = small[r]; D[r] = [apart(s[i], s[(i + 1) % len(s)]) for i in range(len(s))]
    if "idle" not in D: return unit, look, bad, dict(N=N, D=D)
    rest, tall = N["idle"][0], N["idle"][0]["top"] - N["idle"][0]["low"]; at_rest = small["idle"][0]
    for r in ("idle", "walk"):
        if r not in D: continue
        d, mid = D[r], float(np.median(D[r]))
        if d[-1] > 1.8 * max(mid, 0.03): say(f"{r} loop does not close: last step {d[-1]:.2f}, others {mid:.2f}")
        for i, x in enumerate(d[:-1]):
            if x > 2.2 * max(mid, 0.03): say(f"{r} {i}>{i + 1} jumps: {x:.2f}, others {mid:.2f}")
        for k, most in (("area", 0.16 if r == "idle" else 0.30), ("light", 0.07 if r == "idle" else 0.12)):
            v = np.array([n[k] for n in N[r]]); m = np.median(v)
            if np.abs(v / m - 1).max() > most: say(f"{r} {k} swings {np.abs(v / m - 1).max():.0%} at {int(np.abs(v / m - 1).argmax())}")
    still = np.ptp([n["foot"] for n in N["idle"]]) / tall
    if still > 0.05: say(f"idle feet slide {still:.0%} of its height")
    if max(D["idle"]) < 0.03: say(f"idle hardly moves {max(D['idle']):.3f}")
    if "walk" in D and np.mean(D["walk"]) < 0.10: say(f"walk hardly moves {np.mean(D['walk']):.2f}")
    if "attack" in D:
        far = [apart(at_rest, s) for s in small["attack"]]; D["attack_far"] = far
        if max(far) < 0.35: say(f"attack hardly moves {max(far):.2f}")
        if D["attack"][3] < 0.12: say(f"attack has no blow: 3>4 {D['attack'][3]:.2f}")
        if far[7] > 0.62: say(f"attack ends away from the guard {far[7]:.2f}")
        if far[0] > 0.25: say(f"attack begins away from the guard {far[0]:.2f}")
    if "hit" in D:
        far = [apart(at_rest, s) for s in small["hit"]]; D["hit_far"] = far
        if max(far) < 0.20: say(f"hit hardly moves {max(far):.2f}")
        if far[2] > 0.55: say(f"hit ends away from the guard {far[2]:.2f}")
    if "die" in D:
        d = D["die"][:-1]; tops = [n["top"] for n in N["die"]]
        if d[-1] > 0.55: say(f"die is not over at its last frame {d[-1]:.2f}")
        if min(d[:3]) < 0.08: say(f"die stands still in the fall {min(d[:3]):.2f}")
        if max(d) > 0.93: say(f"die {int(np.argmax(d))}>{int(np.argmax(d)) + 1} jumps {max(d):.2f}")
        if any(tops[i + 1] > tops[i] + 0.12 * tall for i in range(1, 5)): say("die gets up again: " + " ".join(f"{t / tall:.2f}" for t in tops))
        if tops[-1] > 0.72 * tall: say(f"die still stands at {tops[-1] / tall:.0%} of its height")
    for r in ("attack", "hit", "die"):
        if r in N and None not in N[r]:
            v = np.array([n["light"] for n in N[r]]); k = np.abs(np.diff(v)) / max(rest["light"], 1)
            if k.max() > 0.30: say(f"{r} {int(k.argmax())}>{int(k.argmax()) + 1} brightness jumps {k.max():.0%}")
    return unit, look, bad, dict(N=N, D=D)


def bounds(C):
    """The part of the frame that is ever used, the same for every picture of a unit."""
    a = np.maximum.reduce([c[..., 3] for cs in C.values() for c in cs if c is not None]) > 20; y, x = np.nonzero(a); return x.min(), y.min(), x.max() + 1, y.max() + 1


def scaled(px, k):
    im = Image.fromarray(px); return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


GRASS = (92, 110, 62)


def strip(unit, out, single=False, look="a"):
    """Every move in one row, once at the size of the game and below at twice that."""
    C = cells(unit, look, single); x0, y0, x1, y1 = bounds(C); order = [(r, i) for r in C for i in range(len(C[r]))]; pages = []
    for k in (SEEN, 2 * SEEN):
        w, h = round((x1 - x0) * k) + 4, round((y1 - y0) * k) + 4
        rows = [order] if k == SEEN else [[o for o in order if o[0] in g] for g in (("idle", "walk"), ("attack", "hit"), ("die", "breath"))]
        for row in rows:
            page = Image.new("RGB", (w * len(row), h), GRASS)
            for n, (r, i) in enumerate(row):
                if C[r][i] is None: continue
                im = scaled(C[r][i][y0:y1, x0:x1], k); page.paste(im, (n * w + 2, 2), im)
            pages.append((page, " ".join(dict.fromkeys(r for r, _ in row))))
    all_ = Image.new("RGB", (max(p.width for p, _ in pages), sum(p.height + 14 for p, _ in pages)), (20, 20, 20)); d = ImageDraw.Draw(all_); y = 0
    for p, t in pages: d.text((3, y + 1), f"{unit}: {t}", fill="white"); all_.paste(p, (0, y + 14)); y += p.height + 14
    out.mkdir(parents=True, exist_ok=True); all_.save(out / f"{unit}.png")


def film(unit, out, single=False, look="a", k=2 * SEEN):
    """At rest, a walk, a blow, a hit, and the fall, as long as in the game. In hundredths of a second, all a GIF knows."""
    C = cells(unit, look, single); x0, y0, x1, y1 = bounds(C); play = [(r, i) for r, times in (("idle", 1), ("walk", 2), ("idle", 1), ("attack", 1), ("idle", 1), ("hit", 1), ("idle", 1), ("breath", 1), ("die", 1)) if r in C for _ in range(times) for i in range(len(C[r]))]; ims, ms = [], []
    made = {}
    for r, i in play:
        if C[r][i] is None: continue
        if (r, i) not in made: im = scaled(C[r][i][y0:y1, x0:x1], k); page = Image.new("RGB", im.size, GRASS); page.paste(im, (0, 0), im); made[r, i] = page.quantize(96, Image.Quantize.FASTOCTREE)
        ims.append(made[r, i]); ms.append(round(TIME[r] * 100) * 10)
    ms[-1] = 900; out.mkdir(parents=True, exist_ok=True); ims[0].save(out / f"{unit}.gif", save_all=True, append_images=ims[1:], duration=ms, loop=0)


def draw(job): unit, strips, films, single = job; strips and strip(unit, pathlib.Path(strips), single); films and film(unit, pathlib.Path(films), single)


def changed(old, new):
    """{unit: rows whose movement differs}; the numbers come from different machines, so a hair's breadth is no difference."""
    def read(path): return {(w[1], w[2]): {k: float(x) for k, x in (m.split("=") for m in line.split(" MARKS ")[1].split())} for line in pathlib.Path(path).read_text().splitlines() if " MARKS " in line for w in [line.split()]}
    a, b = read(old), read(new); out = {}
    for key, rows in b.items():
        for r, x in rows.items():
            if abs(x - a.get(key, {}).get(r, 1e9)) > 0.02: out.setdefault(key[0], set()).add(r)
    return {u: [r for r in ROWS if r in rs] for u, rs in sorted(out.items())}


def unpack(unit):
    for look in "ab":
        end = "" if look == "a" else ".b"; big, mask = (Image.open(SHEETS / f"{unit}{end}{m}.png").convert(c) for m, c in (("", "RGBA"), (".mask", "L"))); rows = 5 if big.height % 5 == 0 else 6; w, h = big.width // 8, big.height // rows; WORK.mkdir(parents=True, exist_ok=True)
        for y, r in enumerate(list(ROWS)[:rows]):
            for x in range(ROWS[r]): box = (x * w, y * h, x * w + w, y * h + h); p = WORK / f"{unit}.{look}.{r}.{x}.png"; big.crop(box).save(p, compress_level=1); mask.crop(box).save(p.with_suffix(".mask.png"), compress_level=1)
    (WORK / f"{unit}.size.json").write_text(json.dumps([w, h]))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--changed"]: [print(u, ",".join(rs)) for u, rs in changed(*args[1:3]).items()]; sys.exit()
    if args[:1] == ["--unpack"]: [unpack(u) for u in args[1:]]; sys.exit()
    single = "--frames" in args; args = [a for a in args if a != "--frames"]; given = {}
    for name in ("--strips", "--films"):
        if name in args: i = args.index(name); given[name] = args[i + 1]; del args[i:i + 2]
    if "--draw" in args: args.remove("--draw"); [draw((u, given.get("--strips"), given.get("--films"), single)) for u in args]; sys.exit()
    names = args or sorted({p.name.split(".")[0] for p in SHEETS.glob("*.png")})
    with ProcessPoolExecutor(4) as pool:
        found = {}
        for unit, look, bad, n in pool.map(judge, [(u, l, single) for u in names for l in "ab" if not single or any(WORK.glob(f"{u}.{l}.*.png"))]):
            found[f"{unit}.{look}"] = dict(faults=bad, **n); [print(f"{unit} {look}: {b}", flush=True) for b in bad]
        if given: list(pool.map(draw, [(u, given.get("--strips"), given.get("--films"), single) for u in names]))
    p = ROOT / "build/art/motion.json"; p.parent.mkdir(parents=True, exist_ok=True); old = json.loads(p.read_text()) if p.exists() and args else {}; p.write_text(json.dumps({**old, **found}))
    print(f"DONE {len(found)} sheets, {sum(len(f['faults']) for f in found.values())} faults")
