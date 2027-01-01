"""Recruiting: every unit as it stands at the end of its scene, side by side, to look them over. python3 art/recruit_sheet.py OUT.png [UNIT...]

Reads what the game reads (data/art/recruit), and places the frames as game/entrance.blood does.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
D = Path(__file__).resolve().parent.parent / "data/art/recruit"; STOP_Y, STOP, METRE = 973.85, 5.0455, 1706.67; BEFORE_Y, BEFORE = 742.57, 9.543


def layer(name):
    for l in (D / "units.txt").read_text().splitlines():
        w = l.split()
        if w and w[0] == name:
            n = [int(x) for x in w[1:10]]; rows = [(a, int(b)) for a, b in (p.split(":") for p in w[10].split(","))]; im = Image.open(D / f"units/{name}.jpg").convert("RGB"); im.putalpha(Image.open(D / f"units/{name}.alpha.png").convert("L"))
            return dict(im=im, w=n[0], h=n[1], cols=n[2], foot=(n[3] / 10, n[4] / 10), at=(n[5] / 10, n[6] / 10), depth=n[7] / 1000, rows=rows)


def cell(s, row, i):
    first = 0
    for name, n in s["rows"]:
        if name == row: k = first + i % n; return s["im"].crop((k % s["cols"] * s["w"], k // s["cols"] * s["h"], k % s["cols"] * s["w"] + s["w"], k // s["cols"] * s["h"] + s["h"]))
        first += n


def put(canvas, s, c, x, y, size, mirror=False):
    fx = s["w"] - s["foot"][0] if mirror else s["foot"][0]; c = ImageOps.mirror(c) if mirror else c; c = c.resize((round(c.width * size), round(c.height * size)), Image.LANCZOS); canvas.alpha_composite(c, (round(x - fx * size), round(y - s["foot"][1] * size)))


def scene(u):
    a = layer(f"{u}.enter")
    if a:
        b = layer(f"{u}.enter.b") or a; c = Image.open(D / "door-019.jpg").convert("RGBA").resize((1920, 1080)); slope = (STOP_Y - BEFORE_Y) / (1 / STOP - 1 / BEFORE)
        apart = min(1.5, max(0.9, 0.55 * a["w"] * 2 * a["depth"] / METRE))
        size = next(int(l.split()[4]) for l in (D.parent.parent / "units.txt").read_text().splitlines() if l.split()[:1] == [u])
        for way, back, mirror in ((1, 0.6, True), (-1, 0.45, False), (0, 0, False))[3 - min(3, size):]:
            side = way * apart; s = a if not back else b; d = STOP + back; put(c, s, cell(s, "stand", 0 if not back else dict(s["rows"])["stand"] - 1), 960 + side * METRE / d, STOP_Y + slope * (1 / d - 1 / STOP), 2 * s["depth"] / d, mirror)
        return c.crop((360, 0, 1560, 1080))
    a = layer(f"{u}.wait"); y = Image.open(D / "yard.jpg").convert("RGBA"); y = y.resize((3840, 1080)); put(y, a, cell(a, "idle", 0), *a["at"], 2); return y.crop((1920 + 360, 0, 1920 + 1560, 1080))


def main():
    out, names = sys.argv[1], sys.argv[2:] or sorted({l.split(".")[0] for l in (D / "units.txt").read_text().splitlines() if l and not l.startswith("#")}); cols = min(10, len(names)); w, h = 400, 360
    sheet = Image.new("RGB", (cols * w, -(-len(names) // cols) * h))
    for i, u in enumerate(names): t = scene(u).resize((w, h), Image.LANCZOS).convert("RGB"); ImageDraw.Draw(t).text((8, 6), u, (255, 255, 255)); sheet.paste(t, (i % cols * w, i // cols * h))
    sheet.save(out); print(out, sheet.size)


if __name__ == "__main__": main()
