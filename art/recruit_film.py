"""Puts the layers of art/recruit.py together the way the game would, as a film with sound: python3 art/recruit_film.py -> build/art/recruit/film.mp4
First footmen (common) come in at the door, then the door opens for the chained dragon (legendary) and we go out to it. Needs the two cards: python3 art/card.py footmen chained-dragon"""
import json, pathlib, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = pathlib.Path(__file__).parent.parent; B = ROOT / "build/art/recruit"; SOUNDS = ROOT / "data/audio/sounds"
W, H, FPS, SR = 1920, 1080, 24, 48000
LEVELS = {"common": ((1.0, 0.80, 0.48), 0.25), "uncommon": ((1.0, 0.55, 0.20), 0.45), "rare": ((0.62, 0.78, 1.0), 0.6), "legendary": ((1.0, 0.30, 0.08), 1.0)}  # the colour of the level: the light through the door and the glow of the card, and how strong
LOOP = 0.8  # seconds for one loop of the walk, two steps

ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, t)))
load = lambda p: Image.open(p).convert("RGBA")
door = json.loads((B / "door.json").read_text()); yard = json.loads((B / "yard.json").read_text())
DOOR = [load(B / f"door/{i:03d}.png") for i in range(door["frames"])]; OUT = [load(p) for p in sorted((B / "out").glob("*.png"))]; YARD = load(B / "yard.png"); LIGHT = np.asarray(load(B / "light.png"), np.float32)[..., :3]
FONT = ImageFont.truetype(str(ROOT / "data/font/Carved.ttf"), 54)


class Layer:
    def __init__(self, name):
        self.meta = m = json.loads((B / f"units/{name}.json").read_text()); strip = load(B / f"units/{name}.png"); w, h = m["cell"]; cells = [strip.crop((i * w, 0, i * w + w, h)) for i in range(m["frames"])]; self.rows, i = {}, 0
        for row, n in m["rows"].items(): self.rows[row] = cells[i:i + n]; i += n

    def cell(self, row, at):
        r = self.rows[row]; return r[int(at) % len(r)]  # mixing two frames was tried for a smoother idle: whatever moves shows twice

    def put(self, canvas, c, x, y, depth=None, lit=1.0, mirror=False, tall=1.0, show=1.0):
        """A frame with its ground point at pixel (x, y); `depth` makes it smaller further off. `lit` from 0 to 1: the light climbs from the feet to the head; below, a dark shape."""
        k = (self.meta["depth"] / depth if depth else 1.0) / self.meta["scale"]; fx, fy = (v * self.meta["scale"] for v in self.meta["foot"])
        if mirror: c = ImageOps.mirror(c); fx = c.width - fx
        c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k * tall))), Image.LANCZOS); fy *= tall  # `tall`: a breath
        if show < 1: a = np.asarray(c, np.float32); a[..., 3] *= show; c = Image.fromarray(a.astype(np.uint8), "RGBA")  # out of the dark, not out of thin air
        if lit < 1: a = np.asarray(c, np.float32); up = 1 - np.arange(a.shape[0])[:, None, None] / (fy * k); a[..., :3] *= 0.05 + 0.95 * np.clip((lit * 2.3 - up) / 1.3, 0, 1); c = Image.fromarray(a.astype(np.uint8), "RGBA")  # a soft edge, more than a body long: no bright legs under a black head
        canvas.alpha_composite(c, (round(x - fx * k), round(y - fy * k)))


def lit(frame, level, much):
    """The light that falls in through the door, added in the level's colour."""
    colour, strong = LEVELS[level]; a = np.asarray(frame, np.float32); a[..., :3] = np.minimum(255, a[..., :3] + LIGHT * np.array(colour) * strong * much); return Image.fromarray(a.astype(np.uint8), "RGBA")


def card(canvas, name, level, t, left):
    """The unit's card slides in from the side, in a glow of its level's colour that swells and then breathes; the level's name under it."""
    c = load(ROOT / f"build/art/card-{name}.png"); c = c.resize((round(c.width * 720 / c.height), 720), Image.LANCZOS); e = ease(t / 0.45); x = (80 - (1 - e) * 700) if left else (W - 80 - c.width + (1 - e) * 700); y = 150
    colour, strong = LEVELS[level]; much = (0.35 + 0.65 * strong) * ease((t - 0.2) / 0.5) * (1 + 0.6 * max(0, 1 - (t - 0.7) / 0.6) * (t > 0.7)) * (0.9 + 0.1 * np.sin(t * 3.2)); rgb = tuple(int(255 * v) for v in colour)
    for spread, blur, alpha in ((46, 60, 150), (14, 16, 230)):  # a wide soft one and a bright rim
        g = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((x - spread, y - spread, x + c.width + spread, y + c.height + spread), 30 + spread, rgb + (min(255, int(alpha * much)),))
        g = np.asarray(g.filter(ImageFilter.GaussianBlur(blur)), np.float32); a = np.asarray(canvas, np.float32); a[..., :3] = np.minimum(255, a[..., :3] + g[..., :3] * g[..., 3:] / 255); canvas.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))  # light adds
    canvas.alpha_composite(c, (round(x), y))
    word = level.upper(); d = ImageDraw.Draw(canvas); w = d.textlength(word, FONT); tint = tuple(int(255 * min(1, 0.35 + 0.75 * v)) for v in colour); d.text((x + c.width / 2 - w / 2 + 2, y + c.height + 26), word, (0, 0, 0, 255), FONT); d.text((x + c.width / 2 - w / 2, y + c.height + 23), word, tint + (255,), FONT)


def inside(name, level):
    """Door closed, door opens, the leader and two mates walk in from the dark and stop, the card comes. Gives frames and (second, sound, level, end)."""
    u = Layer(f"{name}.enter"); s, o = door["stop"], door["before"]; k = (s[1] - o[1]) / (1 / s[2] - 1 / o[2]); y_of = lambda d: s[1] + k * (1 / d - 1 / s[2])  # ground pixel from distance
    way = o[2] - s[2]; speed = u.meta["stride"] / LOOP; took = way / speed; t0 = 1.2; frames = []; n = len(u.rows["walk"])
    men = [(s[0], 0.0, 0.0, 0, False)] + [(W / 2 + x * door["metre"] / (s[2] + back), back, ph, 1, flip) for (x, back), ph, flip in zip(((-1.05, 0.1), (0.72, 0.9)), (0.37, 0.71), (False, True))]  # two mates: one stops in front of the open door, one a little behind; they stand at ease, one the other way round
    far = -1.0; took += far / speed + 0.71 * 0.9; omen = level in ("rare", "legendary"); t0 += 1.2 * omen; tc0 = t0 + 0.5 + took + 0.6  # they are already on their way across the yard when the door opens
    for f in range(int((tc0 + 3.4) * FPS)):
        t = f / FPS; open_ = (t - t0) / (door["frames"] / FPS); c = lit(DOOR[int(np.clip(open_ * (door["frames"] - 1), 0, door["frames"] - 1))], level, ease((open_ - 1) / 0.35)).copy(); tw = t - t0 - 0.5; gap = door["metre"] * 0.83 / door["door"][2]; hole = (round(W / 2 - gap), 0, round(W / 2 + gap), round(door["door"][1]) + 4)  # the doorway in the picture
        for x_end, back, phase, stand, flip in sorted(men, key=lambda m: -m[1]):
            tm = tw - phase * 0.9  # one after the other, not as a clump, and each stops in his own moment
            if tm < 0: continue
            d = max(s[2] + back, o[2] + back + far - speed * tm); going = d > s[2] + back; x = W / 2 + (x_end - W / 2) * (s[2] + back) / d * (0.3 + 0.7 * ease((door["door"][2] - 0.3 - d) / (door["door"][2] - 0.3 - s[2] - back)))  # they spread all the way from the door to their place: sideways slowly, or the boots skate
            on = Image.new("RGBA", c.size, (0, 0, 0, 0)) if d > door["door"][2] else c  # whoever is still outside shows only through the doorway
            u.put(on, u.rows["walk"][int((tm / LOOP + phase) * n) % n] if going else u.rows["stand"][stand], x, y_of(d), d, ease((door["door"][2] + 0.8 - d) / 1.6), flip, 1.0 if going else 1 + 0.006 * np.sin(t * 2.1 + phase * 9), ease(tm / 0.5))
            if on is not c: c.alpha_composite(on.crop(hole), hole[:2])
        if (tc := t - tc0) > 0: card(c, name, level, tc, False)
        frames.append(c)
    steps = [(t0 + 0.6 + i * 1.0, "step-boots" + "-2" * (i % 2), min(0.9, 0.25 + 0.15 * i), None) for i in range(int(took))]
    return frames, [(0, "tavern-room", 0.8, 99), (t0 - 0.03, "door-opens", 0.9, None), *steps, (tc0, "card-flip", 0.6, None), (tc0 + 0.3, f"recruit-{level}", 1.0, None)] + [(0.1, "recruit-omen", 0.9, None)] * omen


def outside(name, level, voice):
    """Door closed, an omen, it opens on the level's light, we go out and the picture slides on to the unit without a stop, it roars and breathes, the card comes."""
    u = Layer(f"{name}.wait"); t0, n, m = 1.6, door["frames"], len(OUT); t1 = t0 + n / FPS + 0.5; t2 = t1 + m / FPS; t3 = t2 + yard["slide"] - yard["lap"]; tc0 = t3 + 2.4; frames = []; end = YARD.width - W; tr = t3 - 0.7; roar = u.rows.get("roar")
    for f in range(int((tc0 + 3.6) * FPS)):
        t = f / FPS
        if t < t1: open_ = (t - t0) / (n / FPS); c = lit(DOOR[int(np.clip(open_ * (n - 1), 0, n - 1))], level, ease((open_ - 1) / 0.35) * (0.85 + 0.15 * np.sin(t * 9))).copy()
        elif t < t2: c = OUT[min(m - 1, int((t - t1) * FPS))].copy()
        else:
            whole = YARD.copy(); cell = roar[int((t - tr) * 6)] if roar and 0 <= (t - tr) * 6 < len(roar) else u.cell("idle", (t - t2) * 6); u.put(whole, cell, *u.meta["at"])
            x = round(end * ease((t - t2 + yard["lap"]) / yard["slide"])); c = whole.crop((x, 0, x + W, H))
        if (tc := t - tc0) > 0: card(c, name, level, tc, True)
        frames.append(c)
    return frames, [(0, "tavern-room", 0.8, t1 + 0.8), (0.1, "recruit-omen", 0.9, None), (t0 - 0.03, "door-opens", 0.9, None), (t1 - 0.6, "yard-night", 1.0, 99), (t2, "chains", 0.4, None), (tr, voice, 0.75, None), (tc0, "card-flip", 0.6, None), (tc0 + 0.3, f"recruit-{level}", 1.0, None)]


def sound(name):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(SOUNDS / f"{name}.ogg"), "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True, check=True).stdout, np.float32)


def main():
    parts = [inside("footmen", "common"), outside("chained-dragon", "legendary", "roar-dragon")]; frames, track = [], np.zeros(1); black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for shots, cues in parts:
        for i, c in enumerate(shots): k = min(1.0, i / 10, (len(shots) - 1 - i) / 12); frames.append(Image.blend(black, c, k) if k < 1 else c)
        long = len(shots) / FPS; part = np.zeros(int(long * SR))
        for t, name, level, until in cues:  # with `until`, a sound repeats as a bed, comes in softly and goes out softly by then
            x = sound(name)
            if until: x = np.tile(x, int(long / (len(x) / SR)) + 1)[:int((min(until, long) - t) * SR)]; k = int(1.4 * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
            x = x[:max(0, len(part) - int(t * SR))]; part[int(t * SR):int(t * SR) + len(x)] += x * level
        k = int(0.4 * SR); part[:k] *= np.linspace(0, 1, k); part[-k:] *= np.linspace(1, 0, k); track = np.concatenate([track, part])
    track = track / max(1.0, np.abs(track).max() / 0.9)  # nothing clips
    wav = B / "film.f32"; wav.write_bytes(track.astype(np.float32).tobytes()); out = B / "film.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(wav), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], stdin=subprocess.PIPE)
    for c in frames: p.stdin.write(c.convert("RGB").tobytes())
    p.stdin.close(); p.wait(); wav.unlink(); print(f"FILM {out}: {len(frames) / FPS:.1f} s, {out.stat().st_size // 1024} KB")


if __name__ == "__main__": main()
