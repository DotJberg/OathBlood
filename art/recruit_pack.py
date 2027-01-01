"""Recruiting: the rendered layers as the game reads them. python3 art/recruit_pack.py [scene] [UNIT...]

From build/art/recruit to data/art/recruit. A unit's frames become one sheet at half the size of a 1080 row picture, as a
pair: the colours in a JPG and the opacity in 32 steps (16 show as bands in a soft shadow). `units.txt` there says how
each sheet is laid out. The door, the way out and the yard are whole pictures at 720 rows.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent; B = ROOT / "build/art/recruit"; D = ROOT / "data/art/recruit"; Image.MAX_IMAGE_PIXELS = None
src = (ROOT / "pack/shrink").read_text(); tool = {}; exec(src[:src.index("def off(")], tool)  # its way of calming the colours where nothing shows
HALF, QUALITY, STEPS, WIDEST = 0.5, 80, 32, 4096


def sheet(name):
    """One layer: its line for units.txt."""
    m = json.loads((B / f"units/{name}.json").read_text()); strip = Image.open(B / f"units/{name}.png").convert("RGBA"); w, h = m["cell"]; k = HALF / m["scale"]; rows = m["rows"]; n = sum(rows.values())
    cells = [strip.crop((i * w, 0, i * w + w, h)).resize((round(w * k), round(h * k)), Image.LANCZOS) for i in range(n)]
    boxes = [c.getbbox() for c in cells]; l, t, r, b = min(x[0] for x in boxes), min(x[1] for x in boxes), max(x[2] for x in boxes), max(x[3] for x in boxes); cw, ch = r - l, b - t; cols = min(n, WIDEST // cw)
    out = Image.new("RGBA", (cols * cw, -(-n // cols) * ch))
    for i, c in enumerate(cells): out.paste(c.crop((l, t, r, b)), (i % cols * cw, i // cols * ch))
    a = np.array(out); hh, ww = a.shape[:2]; big = np.pad(a, ((0, -hh % 8), (0, -ww % 8), (0, 0)), mode="edge"); calm = np.concatenate([tool["smooth"](big[y:y + 512], False) for y in range(0, big.shape[0], 512)])[:hh, :ww]
    (D / "units").mkdir(parents=True, exist_ok=True); Image.fromarray(calm).save(D / f"units/{name}.jpg", quality=QUALITY, subsampling=0, optimize=True)
    Image.fromarray(np.round(np.round(a[..., 3] / 255 * (STEPS - 1)) * 255 / (STEPS - 1)).astype(np.uint8)).save(D / f"units/{name}.alpha.png", optimize=True)
    fx, fy = (v * HALF for v in m["foot"]); size = sum((D / f"units/{name}{e}").stat().st_size for e in (".jpg", ".alpha.png"))
    print(f"{name}: {cw}x{ch} x {n}, {size // 1024} KB"); return f"{name} {cw} {ch} {cols} {round((fx - l) * 10)} {round((fy - t) * 10)} {round(m['at'][0] * 10)} {round(m['at'][1] * 10)} {round(m['depth'] * 1000)} {round(m['stride'] * 1000)} {','.join(f'{k}:{v}' for k, v in rows.items())}"


def scene():
    for folder in ("door", "out"):
        for f in sorted((B / folder).glob("*.png")): Image.open(f).convert("RGB").resize((1280, 720), Image.LANCZOS).save(D / f"{folder}-{f.stem}.jpg", quality=QUALITY, optimize=True)
    Image.open(B / "light.png").convert("RGB").resize((1280, 720), Image.LANCZOS).save(D / "light.jpg", quality=QUALITY, optimize=True)
    if (B / "near.png").exists(): n = Image.open(B / "near.png").convert("RGBA").resize((2560, 720), Image.LANCZOS); n.convert("RGB").save(D / "near.jpg", quality=QUALITY, optimize=True); n.getchannel("A").save(D / "near.alpha.png", optimize=True)  # what slides past in front of the yard
    y = Image.open(B / "yard.png").convert("RGB"); y.resize((y.width * 2 // 3, 720), Image.LANCZOS).save(D / "yard.jpg", quality=QUALITY, optimize=True)


def main():
    D.mkdir(parents=True, exist_ok=True); names = sys.argv[1:]; at = D / "units.txt"; lines = {l.split()[0]: l for l in at.read_text().splitlines() if l and not l.startswith("#")} if at.exists() else {}
    if "scene" in names: scene(); names.remove("scene")
    for u in names:
        for kind in ("enter", "enter.b", "wait"):
            if (B / f"units/{u}.{kind}.png").exists(): lines[f"{u}.{kind}"] = sheet(f"{u}.{kind}")
    head = "# The recruiting layers, written by art/recruit_pack.py. Whole numbers, because the game reads no others: tenths of a pixel and millimetres. The sheet has half as many pixels as a picture 1080 rows high:\n# name  cell-width cell-height columns  ground-x ground-y in the cell  ground-x ground-y in the whole picture at 1080 rows  from-the-eye  a-walk-loop-carries  rows\n"
    at.write_text(head + "\n".join(lines[k] for k in sorted(lines)) + "\n"); print(f"{sum(f.stat().st_size for f in D.rglob('*') if f.is_file()) / 1e6:.1f} MB in {D}")


if __name__ == "__main__": main()
