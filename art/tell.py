"""python3 art/tell.py UNIT...: squads of four (looks a and b) at the size of the board (a tile = 94 px, a man about 42 px), on grass, in red; then the same at the true size below, twice as large above -> build/art/tell.png. A beast wider than a tile stands alone, and the cells grow to hold the largest. No two units of a people may share hat, shield and colours, and every weapon has to read."""
import os, sys, numpy as np
from PIL import Image, ImageDraw
S = float(os.environ.get("S", 0.29)); cells = []
for u in sys.argv[1:]:
    fr = []
    for v in ("", ".b"):
        im = Image.open(f"data/art/units/{u}{v}.png").convert("RGBA"); m = Image.open(f"data/art/units/{u}{v}.mask.png").convert("L").resize(im.size); w, h = im.width // 8, im.height // (6 if im.height % 5 else 5)
        p = np.asarray(im).astype(float)[:h, :w]; k = np.asarray(m).astype(float)[:h, :w, None] / 255; p[..., :3] *= 1 - k + k * np.array([0xcf, 0x3a, 0x2c]) / 255; share = (k[..., 0] * p[..., 3]).sum() / max(1, p[..., 3].sum()); fr.append(Image.fromarray(p.astype(np.uint8))); print(u + v, f"{share:.0%}", end="  ")
    big = fr[0].getbbox(); many = [(0, -14), (-22, 4), (20, 6), (0, 24)] if (big[2] - big[0]) * S < 62 else [(0, 8)]; cells.append((u, fr, many))
W = max(104, *(int((f.getbbox()[2] - f.getbbox()[0]) * S) + 12 for _, fr, _ in cells for f in fr)); H = max(118, *(int((f.getbbox()[3] - f.getbbox()[1]) * S) + 44 for _, fr, _ in cells for f in fr))  # a dragon is three tiles wide
for k, (u, fr, many) in enumerate(cells):
    c = Image.new("RGBA", (W, H), (72, 92, 48, 255))
    for i, (x, y) in enumerate(many):
        f = fr[i % 2]; g = f.crop(f.getbbox()); g = g.resize((max(1, int(g.width * S)), max(1, int(g.height * S))), Image.LANCZOS); c.alpha_composite(g, (max(0, W // 2 + x - g.width // 2), max(0, H - 34 + y - g.height)))
    cells[k] = (u, c.convert("RGB"))
n = max(1, 1856 // (W * 2 + 3)); m = 1856 // (W + 2); rows = -(-len(cells) // n); small = -(-len(cells) // m); o = Image.new("RGB", (1856, rows * (H * 2 + 20) + small * (H + 2) + 6), (30, 26, 22)); d = ImageDraw.Draw(o)
for i, (u, c) in enumerate(cells): x, y = i % n * (W * 2 + 3), i // n * (H * 2 + 20); o.paste(c.resize((W * 2, H * 2), Image.LANCZOS), (x, y + 16)); d.text((x + 4, y + 2), u, fill="white"); o.paste(c, (i % m * (W + 2), rows * (H * 2 + 20) + 4 + i // m * (H + 2)))
o.save("build/art/tell.png"); print(o.size)
