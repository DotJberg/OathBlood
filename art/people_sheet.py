"""All squads of one people side by side, standing and striking: python3 art/people_sheet.py humans -> build/art/people-humans.png"""
import sys
from PIL import ImageDraw, ImageFont
from scene import *


def people(name, team="blue"):
    units = [l.split() for l in open(ROOT / "data/units.txt") if len(l.split()) > 8 and l.split()[1] == name and l[0] != "#"]; w, h, k = *((640, 430) if name == "giants" else (480, 290)), 1.5; t = T * k
    board = Image.new("RGB", (4 * w, -(-len(units) // 4) * h)); g = ground("plain"); font = ImageFont.load_default(18)
    for x in range(0, board.width, g.width): [board.paste(g, (x, y)) for y in range(0, board.height, g.height)]
    for n, u in enumerate(units):
        x0, y0 = n % 4 * w, n // 4 * h; count = int(u[4]); cell = board.crop((x0, y0, x0 + w, y0 + h))
        if (UNITS / f"{u[0]}.png").exists():
            for row, X in (("idle", 0.27), ("attack", 0.73)):
                for i, (dx, dy) in sorted(enumerate(places(count, n)), key=lambda p: p[1][1]): put(cell, frame(u[0], row, 4 - i % 3 if row == "attack" else i % 6, team, ("", ".b")[i % 2]), X * w + dx * t, h * 0.70 + dy * 0.9 * t, ON_BOARD * SCALE / 96 * k)
        ImageDraw.Draw(cell).text((8, 6), u[0], fill="white", font=font, stroke_width=2, stroke_fill="black"); board.paste(cell, (x0, y0))
    board.save(ART / f"people-{name}.png"); print(ART / f"people-{name}.png")


if __name__ == "__main__": [people(n) for n in sys.argv[1:]]
