"""The bits that smoke, fire, blood and stone are made of, in one sheet: data/art/effects.png.

8 pictures of 128 pixels in a row, light from the upper left like everywhere else. Run: python3 art/effects.py
Rows: smoke, flame, stone, drop, glow, ice. Smoke, stone, drop, ice and the orb are pale, so that the game can colour them.
Then a row of things that fly, all pointing right: arrow, bolt, axe, a tentacle that grows up, ball, orb, leaves, and a root that grows up.
Then four of 256 pixels: a shock ring, a ward, a portal, a web. For the ground: two scorch marks, trodden earth, and a soft shadow.
Last, more that flies: dart, javelin, skull, egg, a ball of thread, a cog, a bone, a spring."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter as soft, map_coordinates

N, BIG, COLUMNS = 128, 256, 8
Y, X = np.mgrid[0:BIG, 0:BIG] / (BIG / 2) - 1
LIGHT = np.array([-0.5, -0.65, 0.57])

def noise(r, *sizes):
    out = np.zeros((BIG, BIG))
    for s in sizes:
        n = soft(r.standard_normal((BIG, BIG)), s, mode='wrap'); out += n / n.std() * s
    return out / sum(sizes)

def step(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def fade(): return step(1.0, 0.8, np.hypot(X, Y))
def warp(im, r, much, size):
    a, b = noise(r, size) * much, noise(r, size) * much
    return map_coordinates(im, [(Y + 1 + a) * BIG / 2, (X + 1 + b) * BIG / 2], order=1, mode='constant')

def balls(r, n, wide, low, high, tall=1.0):
    """The height of a heap of round billows."""
    h = np.zeros((BIG, BIG))
    for _ in range(n):
        a, d = r.uniform(0, 2 * np.pi), wide * np.sqrt(r.uniform(0, 1)); q = r.uniform(low, high) * (1.15 - 0.5 * d / wide)
        z = q * q - (X - d * np.cos(a)) ** 2 - ((Y - d * np.sin(a) * tall) / tall) ** 2
        h = np.maximum(h, np.sqrt(np.maximum(z, 0)) + 0.25 * (1 - d))  * (z > 0) + h * (z <= 0)
    return h

def lit(h, bump, low=0.42):
    gy, gx = np.gradient(h * BIG / 2 * bump); n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return low + (1 - low) * np.clip(n @ LIGHT * 1.15, 0, 1)

def picture(rgb, a): return np.dstack([np.clip(rgb, 0, 1) if np.ndim(rgb) == 3 else np.repeat(np.clip(rgb, 0, 1)[..., None], 3, 2), np.clip(a, 0, 1)])

def smoke(r):
    h = soft(balls(r, 22, 0.46, 0.22, 0.44), 9); h = soft(warp(h, r, 0.045, 16), 3) + 0.012 * noise(r, 9, 18)
    a = step(0.02, 0.62, soft(h, 7)) * (0.86 + 0.14 * np.tanh(noise(r, 18, 34))) * fade()
    return picture(lit(h, 0.62, 0.6), a)

def flame(r):
    # Tongues that lean and thin out upwards, hottest low in the middle, sooty at the tips, with gaps between them.
    t, high = np.zeros((BIG, BIG)), np.zeros((BIG, BIG)); n = noise(r, 9, 20)
    for i in range(6):
        x0 = r.uniform(-0.1, 0.1) + (i - 2.5) * 0.15; tip = -0.92 + 1.5 * abs(x0) + r.uniform(0, 0.35); h = (0.72 - Y) / (0.72 - tip)
        middle = x0 * (1 - 0.25 * h) + 0.11 * np.sin(4.2 * h + r.uniform(0, 6)) * h + 0.05 * n * (0.3 + h)
        wide = 0.15 * np.clip(1 - h, 0, 1) ** 0.75 * (0.55 + 0.45 * step(0, 0.3, h)) + 1e-3
        one = np.clip(1 - np.abs(X - middle) / wide, 0, 1) * (h < 1) * step(0.86, 0.6, Y + 0.05 * n); high = np.where(one > t, h, high); t = np.maximum(t, one)
    t = soft(t, 2.5) * (1 + 0.25 * noise(r, 4, 9)); heat = np.clip(t * (1.25 - 0.75 * soft(high, 6)), 0, 1.1)
    ramp = [(0, (0.2, 0.06, 0.03)), (0.2, (0.62, 0.17, 0.04)), (0.45, (0.93, 0.42, 0.09)), (0.75, (0.99, 0.72, 0.28)), (1.05, (1, 0.93, 0.7))]
    rgb = np.dstack([np.interp(heat, [q for q, _ in ramp], [c[i] for _, c in ramp]) for i in range(3)])
    return picture(rgb, step(0.03, 0.5, t) * 0.9 * fade())

def stone(r):
    # A lump cut by a few flat planes.
    h = np.full((BIG, BIG), 0.75)
    for i in range(9):
        a = i / 9 * 2 * np.pi + r.uniform(-0.3, 0.3); tilt = r.uniform(0.8, 2.2)
        h = np.minimum(h, (r.uniform(0.42, 0.66) - X * np.cos(a) - Y * np.sin(a)) * tilt)
    h = np.minimum(h, 0.5 + 0.3 * (X * r.uniform(-1, 1) + Y * r.uniform(-1, 1)))
    return picture(lit(soft(h, 1.5) + 0.006 * noise(r, 3, 8), 0.8, 0.3), step(0, 0.05, h))

def drop(r):
    h = balls(r, 5, 0.32, 0.14, 0.34) + 0; h = np.maximum(h, balls(r, 6, 0.62, 0.03, 0.1)); s = soft(h, 4)
    shine = np.clip(lit(s, 1.4, 0) - 0.8, 0, 1) * 2.5
    return picture(0.6 + 0.3 * lit(s, 0.8) + shine, step(0.03, 0.11, s))

def glow(r):
    d = np.hypot(X, Y); a = np.arctan2(Y, X); rays = 0.5 + 0.5 * np.cos(a * r.integers(2, 4) * 2 + r.uniform(0, 6))
    return picture(np.ones_like(d), (np.exp(-(d / 0.09) ** 2) + 0.55 * np.exp(-(d / 0.26) ** 2) + 0.35 * rays ** 6 * np.exp(-d / 0.22)) * step(1, 0.6, d))

def ice(r):
    t = r.uniform(-0.25, 0.25); u, v = X + t * Y, Y; h = np.minimum(0.24 * step(-0.95, 0.1, v) - np.abs(u), 0.24 * step(0.9, 0.5, v) - np.abs(u)); h = np.minimum(h, 0.14 + 0.35 * u)
    return picture(0.35 + 0.75 * lit(soft(h, 1.5), 1.6, 0.35), step(0, 0.02, h) * 0.92)

def solid(parts):
    """Things cut out of wood and steel: (corners, colour, how round) from the back to the front."""
    rgb, a = np.zeros((BIG, BIG, 3)), np.zeros((BIG, BIG))
    for corners, color, bulge in parts:
        im = Image.new('L', (BIG, BIG)); ImageDraw.Draw(im).polygon([((x + 1) * BIG / 2, (y + 1) * BIG / 2) for x, y in corners], fill=255)
        m = np.asarray(im) > 0; d = distance_transform_edt(m) / (BIG / 2); h = np.sqrt(np.clip(1 - (1 - np.clip(d / bulge, 0, 1)) ** 2, 0, 1)) * bulge
        shade = lit(soft(h, 1), 1.0, 0.35)[..., None]; cover = soft(m.astype(float), 0.7)[..., None]
        rgb = rgb * (1 - cover) + np.array(color) * shade * 1.25 * cover; a = np.maximum(a, cover[..., 0])
    return picture(rgb, a)

WOOD, STEEL, DARK = (0.5, 0.33, 0.18), (0.8, 0.83, 0.88), (0.2, 0.17, 0.15)
def bar(x0, x1, w): return [(x0, -w), (x1, -w), (x1, w), (x0, w)]
def arrow(r): return solid([([(-.92, -.13), (-.5, -.05), (-.5, .05), (-.92, .13), (-.8, 0)], (0.95, 0.92, 0.85), .1), (bar(-.85, .62, .035), WOOD, .035), ([(.55, -.09), (.95, 0), (.55, .09), (.64, 0)], STEEL, .06)])
def bolt(r): return solid([([(-.6, -.13), (-.3, -.06), (-.3, .06), (-.6, .13)], (0.55, 0.2, 0.15), .1), (bar(-.55, .4, .06), DARK, .06), ([(.3, -.11), (.7, 0), (.3, .11)], STEEL, .08)])
def axe(r):
    grip = [(-.62, .56), (-.52, .66), (.5, -.42), (.4, -.52)]
    return solid([(grip, WOOD, .06), ([(.12, -.36), (.3, -.18), (.62, .1), (.78, -.18), (.72, -.5), (.5, -.72), (.2, -.8), (-.08, -.62)], STEEL, .1), ([(.2, -.42), (.38, -.24), (.5, -.36), (.32, -.54)], DARK, .06)])
def arm(r):
    h, cups = np.zeros((BIG, BIG)), np.zeros((BIG, BIG))
    for i, t in enumerate(np.linspace(0, 1, 160)):
        a = 0.25 + 5.2 * t ** 2.2; q = 0.19 * (1.03 - t) ** 0.8 + 0.01
        x, y = (x + 0.0125 * np.sin(a), y - 0.0125 * np.cos(a)) if i else (-0.15, 0.97)
        h = np.maximum(h, np.sqrt(np.clip(q * q - (X - x) ** 2 - (Y - y) ** 2, 0, 1)))
        if i % 11 == 5: cups = np.maximum(cups, step(0.3 * q, 0.22 * q, np.hypot(X - x - 0.62 * q * np.cos(a), Y - y - 0.62 * q * np.sin(a))))
    s = lit(soft(h, 1.5), 1.1, 0.3); wet = np.clip(s - 0.84, 0, 1) * 0.5
    return picture(np.array((0.44, 0.36, 0.46))[None, None] * (1 + 0.16 * np.tanh(noise(r, 4, 10)))[..., None] * (s * (1 - 0.25 * step(0.1, 0.9, Y)))[..., None] * 1.3 * (1 - 0.6 * cups[..., None]) + np.array((0.8, 0.6, 0.68)) * 0.6 * (cups * s)[..., None] + wet[..., None], step(0, 0.03, h))
def ball(r):
    d = np.hypot(X, Y); h = np.sqrt(np.clip(0.36 - d * d, 0, 1)); s = lit(h, 1, 0.12)
    return picture(np.dstack([s * 0.42, s * 0.43, s * 0.48]) + (np.clip(s - 0.86, 0, 1) * 0.7 + 0.05 * np.tanh(noise(r, 3, 8)))[..., None], step(0.6, 0.575, d))
def orb(r):
    d, a = np.hypot(X, Y), np.arctan2(Y, X); wisp = 0.5 + 0.5 * np.cos(3 * a + 9 * d + 1.5 * noise(r, 14))
    t = np.exp(-(d / 0.2) ** 2) * 1.2 + 0.75 * wisp ** 3 * np.exp(-(d / 0.42) ** 2)
    return picture(0.72 + 0.4 * t, t * fade())
def leaves(r):
    out = np.zeros((BIG, BIG, 4)); out[..., :3] = (0.6, 0.9, 0.4); out[..., 3] = 0.5 * np.exp(-(np.hypot(X, Y) / 0.3) ** 2)
    for i in range(9):
        a, d = i * 2.4, 0.12 + 0.06 * i; cx, cy, t = d * np.cos(a), d * np.sin(a), a + 1.9
        u, v = (X - cx) * np.cos(t) + (Y - cy) * np.sin(t), -(X - cx) * np.sin(t) + (Y - cy) * np.cos(t)
        h = 0.09 * np.clip(1 - (u / 0.2) ** 2, 0, 1) - np.abs(v); m = step(0, 0.02, h)[..., None]; g = np.array([(0.45, 0.68, 0.22), (0.6, 0.78, 0.3), (0.32, 0.52, 0.2)][i % 3])
        out[..., :3] = out[..., :3] * (1 - m) + g * lit(soft(h, 1), 1.5, 0.5)[..., None] * 1.2 * m; out[..., 3] = np.maximum(out[..., 3], m[..., 0])
    return out
def root(r):
    h = np.zeros((BIG, BIG)); leaf = np.zeros((BIG, BIG))
    for lean, long, thick in ((0.55, 1.0, 0.13), (-0.5, 0.62, 0.08)):
        for t in np.linspace(0, 1, 90):
            x, y = lean * np.sin(2.6 * t) * t + 0.05 * np.sin(11 * t), 0.95 - 1.7 * long * t * (1 - 0.28 * t); q = thick * (1.02 - t) + 0.012
            h = np.maximum(h, np.sqrt(np.clip(q * q - (X - x) ** 2 - (Y - y) ** 2, 0, 1)))
            if t > 0.35 and round(t * 89) % 14 == 0:
                side = 0.1 * (1 if round(t * 89) % 28 else -1); leaf = np.maximum(leaf, np.sqrt(np.clip(1 - ((X - x - side) / 0.09) ** 2 - ((Y - y + 0.03) / 0.05) ** 2, 0, 1)) * 0.05)
    w = lit(soft(h, 1) + 0.004 * noise(r, 2, 5), 1.0, 0.3)[..., None] * (0.5, 0.36, 0.22) * 1.2; g = lit(soft(leaf, 1), 1.2, 0.45)[..., None] * (0.42, 0.6, 0.24) * 1.2; m = step(0, 0.01, leaf)[..., None]
    return picture(w * (1 - m) + g * m, np.maximum(step(0, 0.02, h), m[..., 0]))

def ring(r):
    d = np.hypot(X, Y) + 0.03 * noise(r, 7, 16); band = 0.7 * np.exp(-((d - 0.86) / 0.05) ** 2) + 0.5 * np.exp(-np.clip(0.88 - d, 0, 9) / 0.13) * (d < 0.88)
    return picture(np.ones_like(d), band * step(1.0, 0.95, np.hypot(X, Y)) * (0.55 + 0.45 * np.tanh(1.5 * noise(r, 7, 20))))
def ward(r):
    d = np.hypot(X, Y) + 0.02 * noise(r, 10, 22); mist = 0.5 + 0.5 * np.tanh(1.6 * noise(r, 8, 20)); rim = np.clip(d / 0.9, 0, 1) ** 4 * (0.35 + 0.65 * mist); shine = 0.25 * np.exp(-(((X + 0.38) / 0.3) ** 2 + ((Y + 0.5) / 0.2) ** 2)); net = np.abs(np.sin(9 * X + 2 * np.sin(4 * Y))) ** 14 * 0.12
    return picture(np.dstack([0.66 + 0.2 * shine, 0.8 + 0.1 * shine, 0.92 * np.ones_like(d)]), (0.08 + 0.7 * rim + 0.5 * shine + net) * step(0.98, 0.84, d))
def portal(r):
    d, a = np.hypot(X, Y) + 0.035 * noise(r, 8, 18), np.arctan2(Y, X); t = 0.5 + 0.5 * np.cos(4 * a + 13 * d + noise(r, 14)); edge = np.exp(-((d - 0.8) / 0.09) ** 2)
    glowing = np.clip(edge + 0.55 * t ** 2 * step(0.1, 0.8, d), 0, 1)[..., None]
    return picture(np.array((0.13, 0.05, 0.27)) * (1 - glowing) + np.array((0.66, 0.56, 0.82)) * glowing, step(0.97, 0.78, d))
def web(r):
    d, a = np.hypot(X, Y), np.arctan2(Y, X); n = 11; near = np.abs((a * n / (2 * np.pi) + 0.5) % 1 - 0.5) * 2 * np.pi / n * d; sag = d / (1 - 0.15 * np.abs(np.sin(a * n / 2)))
    t = np.exp(-(near / 0.011) ** 2) + 0.85 * np.exp(-(((sag * 6.5) % 1 - 0.5) / 0.09) ** 2) * (d > 0.08)
    return picture(np.ones_like(d) * 0.95, np.clip(t, 0, 1) * step(0.98, 0.75, d) * 0.9)

def scorch(r):
    # Charcoal and cracked earth in the middle, ash, splinters, and singed grass around it.
    d = np.hypot(X, Y) * (1 + 0.16 * noise(r, 5, 14)) ; n = noise(r, 2, 5); burnt = step(0.86, 0.3, d)
    cracks = step(0.09, 0.0, np.abs(noise(r, 9, 15))) * step(0.7, 0.4, d)
    rgb = np.array((0.105, 0.09, 0.078)) * (1 + 0.5 * n)[..., None] * burnt[..., None] + np.array((0.27, 0.2, 0.115)) * (1 + 0.35 * n)[..., None] * (1 - burnt)[..., None]
    rgb = rgb * (1 - 0.65 * cracks[..., None]) + np.array((0.36, 0.34, 0.31)) * (step(1.1, 2.0, noise(r, 3, 7)) * step(0.8, 0.3, d) * 0.55)[..., None]
    cover = step(0.94, 0.5, d + 0.09 * noise(r, 1.5, 4))
    for _ in range(16):
        a, t, far = r.uniform(0, 2 * np.pi), r.uniform(0, np.pi), r.uniform(0.25, 0.85); u, v = X - far * np.cos(a), Y - far * np.sin(a)
        chip = (np.abs(u * np.cos(t) + v * np.sin(t)) < r.uniform(0.03, 0.09)) & (np.abs(v * np.cos(t) - u * np.sin(t)) < 0.011); rgb[chip] = np.array((0.16, 0.1, 0.06)) * r.uniform(0.7, 1.8); cover = np.maximum(cover, chip * 0.95)
    return picture(rgb, cover * 0.96 * fade())
def trodden(r):
    d = np.hypot(X, Y) * (1 + 0.1 * noise(r, 8, 20)); n = noise(r, 2, 6)
    return picture(np.array((0.42, 0.33, 0.22)) * (0.86 + 0.16 * n)[..., None], step(0.95, 0.35, d + 0.12 * noise(r, 2, 5)) * 0.85 * fade())
def shadow(r):
    d = np.maximum(np.abs(X), np.abs(Y)); return picture(np.ones_like(d), step(1.0, 0.86, d) * step(1.32, 1.12, np.hypot(X, Y)))

def dart(r): return solid([([(-.5, -.16), (-.12, -.05), (-.12, .05), (-.5, .16), (-.4, 0)], (0.86, 0.36, 0.3), .1), (bar(-.35, .3, .035), WOOD, .035), ([(.25, -.05), (.62, 0), (.25, .05)], STEEL, .04)])
def javelin(r): return solid([(bar(-.95, .55, .045), WOOD, .045), (bar(-.2, .08, .07), (0.42, 0.24, 0.14), .06), ([(.48, -.12), (.96, 0), (.48, .12), (.58, 0)], STEEL, .08)])
def round_thing(h, color, bump=1.0): return np.asarray(color) * lit(soft(h, 1.5), bump, 0.3)[..., None] * 1.25
def oval(x, y, a, b): return np.sqrt(np.clip(1 - ((X - x) / a) ** 2 - ((Y - y) / b) ** 2, 0, 1))
def skull(r):
    h = np.maximum(oval(-.06, -.12, .5, .46) * .46, oval(.16, .3, .27, .26) * .3); m = step(0, .05, h)
    dark = np.maximum.reduce([step(0, .5, oval(.06, -.02, .12, .13)), step(0, .5, oval(.36, 0, .09, .12)), step(0, .5, oval(.25, .2, .045, .08)), *[step(0, .6, oval(x, .43, .014, .09)) for x in (.05, .13, .21, .29)]])
    return picture(round_thing(h + .004 * noise(r, 3, 9), (.86, .8, .66)) * (1 - .85 * dark[..., None]), m)
def egg(r):
    h = np.sqrt(np.clip(1 - (X / .42) ** 2 - ((Y + .04) / (.52 + .1 * Y)) ** 2, 0, 1)) * .42; n = noise(r, 4, 7)
    return picture(round_thing(h, (.93, .87, .76)) * (1 - .42 * step(.9, 1.3, n))[..., None], step(0, .08, h))
def thread(r):
    d, a = np.hypot(X, Y), np.arctan2(Y, X); h = np.sqrt(np.clip(.2 - d * d, 0, 1)); w = .5 + .5 * np.sin(34 * (X * np.cos(3 * d) + Y * np.sin(3 * d)) + 2 * noise(r, 10))
    loose = np.exp(-(np.sin(5 * a + 6 * d) / .22) ** 2) * step(.8, .42, d) * .55
    return picture(np.ones((BIG, BIG, 3)) * (.62 + .32 * w * lit(h, 1, .4))[..., None], np.maximum(step(.45, .42, d), loose))
def cog(r):
    d, a = np.hypot(X, Y), np.arctan2(Y, X); edge = .56 + .08 * np.tanh(5 * np.cos(10 * a)); hub = np.maximum(step(.15, .12, d), 0)
    m = step(0, .02, edge - d) * (1 - hub) * (1 - step(0, .02, .08 - np.abs(d - .27)) * (np.cos(4 * a) < .55))
    return picture(np.array((.86, .66, .3)) * lit(soft(m, 2) * .12, 1.3, .4)[..., None] * 1.25, m)
def bone(r):
    h = np.sqrt(np.clip(1 - (Y / .1) ** 2, 0, 1)) * .1 * (np.abs(X) < .5)
    for x in (-.52, .52):
        for y in (-.1, .1): h = np.maximum(h, oval(x, y, .15, .14) * .14)
    return picture(round_thing(h, (.88, .83, .7)), step(0, .02, h))
def spring(r):
    h = np.zeros((BIG, BIG))
    for t in np.linspace(0, 1, 260):
        a = 7 * np.pi * t; q = .06 + .4 * t; h = np.maximum(h, np.sqrt(np.clip(.032 ** 2 - (X - q * np.cos(a)) ** 2 - (Y - q * np.sin(a)) ** 2, 0, 1)))
    return picture(round_thing(h, (.68, .74, .86), 1.6), step(0, .012, h))

def paste(p, size, x, y):
    k = BIG // size; a = p[..., 3:]; q = np.concatenate([p[..., :3] * a, a], -1).reshape(size, k, size, k, 4).mean((1, 3)); q[..., :3] /= np.maximum(q[..., 3:], 1e-4)
    sheet.paste(Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA'), (x, y))

sheet = Image.new('RGBA', (N * COLUMNS, N * 12))
for row, make in enumerate((smoke, flame, stone, drop, glow, ice)):
    for i in range(COLUMNS): paste(make(np.random.default_rng(100 * row + i)), N, i * N, row * N)
for i, make in enumerate((arrow, bolt, axe, arm, ball, orb, leaves, root)): paste(make(np.random.default_rng(600 + i)), N, i * N, 6 * N)
for i, make in enumerate((ring, ward, portal, web)): paste(make(np.random.default_rng(700 + i)), 2 * N, i * 2 * N, 7 * N)
for i, make in enumerate((scorch, scorch, trodden, shadow)): paste(make(np.random.default_rng(800 + i)), 2 * N, i * 2 * N, 9 * N)
for i, make in enumerate((dart, javelin, skull, egg, thread, cog, bone, spring)): paste(make(np.random.default_rng(900 + i)), N, i * N, 11 * N)
sheet.save('data/art/effects.png', optimize=True)
