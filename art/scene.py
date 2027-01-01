"""Puts the pictures together as a stretch of board, to judge them as they will be seen: python3 art/scene.py

Squads are laid out from the sheets in data/art/units, as the game does it. With a name it shows that unit's moves instead,
as build/art/<name>.gif: python3 art/scene.py footmen
"""
import functools, math, pathlib, random, sys
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).parent.parent; ART, UNITS = ROOT / "build/art", ROOT / "data/art/units"; T = 128
TEAMS = {"blue": 0x2f6fdc, "red": 0xcf3a2c, "teal": 0x3fb59a, "orange": 0xe58a25}
ROWS = dict(idle=6, walk=8, attack=8, hit=3, die=6); FOOT = (0.5, 0.82); ON_BOARD = 0.52  # a fighter's size on the board, of its size in the sheet
SCALE, LOOK = T / 1.54, math.cos(math.radians(38))


@functools.lru_cache(None)
def sheets(name, variant):
    a, b = Image.open(UNITS / f"{name}{variant}.png"), Image.open(UNITS / f"{name}{variant}.mask.png"); a.load(); b.load(); return a, b


@functools.lru_cache(None)
def frame(name, row, i, team, variant="", flip=False):
    """One fighter from the sheets in a side's colour: the same sums as the game."""
    big, mask = sheets(name, variant); w, h = big.width // 8, big.height // (6 if big.height % 5 else 5)  # six rows for those who breathe
    box = (i * w, list(ROWS).index(row) * h, (i + 1) * w, (list(ROWS).index(row) + 1) * h); px, m = np.asarray(big.crop(box).convert("RGBA")).astype(float), np.asarray(mask.crop(box))[..., None] / 255
    hue = np.array([(TEAMS[team] >> s) & 255 for s in (16, 8, 0)]) / 255; px[..., :3] *= 1 - m + m * hue; im = Image.fromarray((px + 0.5).astype(np.uint8))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def places(count, seed=0):
    """Where the fighters of a squad stand in their tile, in tiles from its middle: loose rows, nobody quite in line."""
    rnd = random.Random(seed); rows = {1: (1,), 2: (2,), 3: (1, 2), 4: (2, 2), 5: (2, 3), 6: (3, 3), 7: (2, 3, 2), 8: (3, 2, 3), 9: (3, 3, 3), 10: (3, 4, 3), 11: (4, 3, 4), 12: (4, 4, 4)}[count]; out = []
    for r, n in enumerate(rows):
        for i in range(n): out.append(((i - (n - 1) / 2) * (0.33 if n < 4 else 0.25) + 0.08 * (r % 2 - 0.5) + rnd.uniform(-0.025, 0.025), (r - (len(rows) - 1) / 2) * (0.36 if len(rows) == 2 else 0.27) + rnd.uniform(-0.03, 0.03)))
    return out


def put(board, im, x, y, k): im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); board.paste(im, (round(x - im.width * FOOT[0]), round(y - im.height * FOOT[1])), im)


MAP = ("FGHr.T..",  # . plain  r road  F G P forests  H hill  1 2 3 buildings  L low wall  W wall  T shrine  R rubble  S stumps  B base  w water  f ford  m marsh
       "P..r.1L.",
       "B..rrrrr",
       "wwwf..2H",
       "mmwwS.RG",
       "LL.ww3WW")
LAND = {"r": "road", "F": "forest", "G": "forest", "P": "forest", "H": "hill", "w": "water", "f": "ford", "m": "marsh"}
STANDS = {"F": "forest", "G": "forest-2", "P": "forest-3", "H": "hill", "1": "house-1x1-1", "2": "house-1x1-2", "3": "house-1x1-3", "L": "low-wall-10", "W": "wall-10", "T": "shrine", "R": "rubble", "S": "stumps", "B": "base"}


@functools.lru_cache(None)
def ground(name): return Image.open(ROOT / f"data/art/ground/{name}.png").convert("RGB").resize((T * 4, T * 4), Image.LANCZOS)


def stand(name, team):
    """A terrain picture, with the side's colour where it has a mask."""
    p = ROOT / "data/art/terrain" / f"{name}.png"; px = np.asarray(Image.open(p).convert("RGBA")).astype(float); m = p.with_suffix(".mask.png")
    if m.exists(): k = np.asarray(Image.open(m).convert("L"))[..., None] / 255; px[..., :3] *= 1 - k + k * np.array([(TEAMS[team] >> s) & 255 for s in (16, 8, 0)]) / 255
    return Image.fromarray((px + 0.5).astype(np.uint8))


def scene():
    H, W = len(MAP), len(MAP[0]); board = Image.new("RGB", (W * T, H * T)); things = []; k = SCALE / 96
    for y, row in enumerate(MAP):
        for x, c in enumerate(row):
            a, b = x % 4 * T, y % 4 * T; board.paste(ground(LAND.get(c, "plain")).crop((a, b, a + T, b + T)), (x * T, y * T))
            if c in STANDS: things.append(((y + 0.5) * T, lambda im=stand(STANDS[c], "blue" if x < 4 else "red"), x=x, y=y: put(board, im, (x + 0.5) * T, (y + 0.56) * T, k)))
    for n, (name, x, y, team, count, row, flip, floor) in enumerate((("footmen", 1, 2, "blue", 5, "idle", 0, 0), ("footmen", 3, 1, "blue", 5, "walk", 0, 0), ("footmen", 4, 1, "blue", 5, "attack", 0, 0), ("raiders", 5, 2, "red", 6, "attack", 1, 0), ("raiders", 6, 3, "red", 4, "idle", 1, (1, 2)), ("wolfkin", 1, 1, "blue", 5, "walk", 0, 0), ("wolfkin", 7, 2, "red", 5, "idle", 1, 0), ("footmen", 5, 1, "red", 3, "hit", 1, (0, 1)), ("wolfkin", 4, 3, "teal", 2, "die", 0, 0), ("raiders", 0, 0, "red", 6, "idle", 0, 0))):
        if not (UNITS / f"{name}.png").exists(): continue
        f, floors = floor or (0, 1); small = 0.9 / (0.6 + 0.4 * floors) if floor else 1; Y0 = y + (floors - f) / floors - 0.20 if floor else y + 0.62
        for i, (dx, dy) in enumerate(places(count, n)):
            at = 5 if row == "die" else 4 - i % 3 if row == "attack" else (i * 3 + n) % ROWS[row]; im = frame(name, row, at, team, ("", ".b")[i % 2], flip); X, Y = (x + 0.5 + dx * small) * T, (Y0 + dy * 0.9 * small * (0.5 if floor else 1)) * T
            things.append((Y + (T if floor else 0), lambda im=im, X=X, Y=Y, small=small: put(board, im, X, Y, ON_BOARD * k * small)))
    for _, draw in sorted(things, key=lambda t: t[0]): draw()
    board.save(ART / "scene.png")


def gif(name, team="blue", k=0.6):
    """The five moves side by side, both variants, at the speed of the game."""
    w, h = (v // n for v, n in zip(Image.open(UNITS / f"{name}.png").size, (8, 5))); ground = Image.open(ROOT / "data/art/ground/plain.png").convert("RGB"); shots = []
    for t in range(48):
        board = Image.new("RGB", (w * 5, h * 2))
        for x in range(0, board.width, 592):
            for y in range(0, board.height, 592): board.paste(ground, (x, y))
        for y, v in enumerate(("", ".b")):
            for x, (row, n) in enumerate(ROWS.items()):
                i = (t // 2) % n if row == "idle" else t % n if row == "walk" else max(0, t % 16 - 4) if row == "attack" and t % 16 < 12 else 0 if row == "attack" else min(n - 1, t % 24 // 1) if row == "die" else (t % 12) if t % 12 < 3 else None
                im = frame(name, "idle", 0, team, v) if i is None else frame(name, row, i, team, v); board.paste(im, (x * w, y * h), im)
        shots.append(board.resize((round(board.width * k), round(board.height * k)), Image.LANCZOS).quantize(200))
    shots[0].save(ART / f"{name}.gif", save_all=True, append_images=shots[1:], duration=100, loop=0)


if __name__ == "__main__":
    for name in sys.argv[1:]: gif(name)
    if not sys.argv[1:]: scene()
