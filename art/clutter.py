"""What stands about: rocks, hills, ruins, crates, the shrine and the camp."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from earth import *
from plants import *


def course(stone, rnd, x0, x1, y, z, h, deep, long=0.26, turn=0.0, gap=0.0, at=(0, 0), run=False):
    """One row of stones along x, or along y when turned. `run`: the row goes on in the next tile, so one stone lies across the border; see `joined`."""
    if run: w = long * rnd.uniform(0.9, 1.2); x0, x1 = -TILE / 2 + w * (1 - run), TILE / 2 - w * run; box((w * 0.985, deep, h * 0.97), (x0 - w / 2, y, z + h / 2), rnd.choice(stone), 0.014)
    x = x0
    while x < x1 - 0.02:
        w = min(long * rnd.uniform(0.7, 1.35), x1 - x); w = x1 - x if x1 - x - w < 0.45 * long else w
        if rnd.random() >= gap:
            p = (x + w / 2, y) if not turn else (y, x + w / 2)
            box((w * 0.985, deep * rnd.uniform(0.92, 1.06), h * rnd.uniform(0.95, 0.99)), (p[0] + at[0], p[1] + at[1], z + h / 2), rnd.choice(stone) if isinstance(stone, list) else stone, 0.014, (rnd.uniform(-1.5, 1.5), rnd.uniform(-1, 1), turn + rnd.uniform(-1, 1)))
        x += w


def joined(step=(TILE, 0)):
    """Sets a copy of everything on both sides. The picture is cut at the tile's borders, and what lies across closes up with the next tile."""
    for o in list(bpy.context.scene.objects):
        for k in (-1, 1): c = o.copy(); c.location.x += k * step[0]; c.location.y += k * step[1]; bpy.context.scene.collection.objects.link(c)


TURF = (0x353f1f, 0x4e5a2a, 0x696c37, 0x807b45)


def rubble(stone_=0x9b9484, wood_=0x5c432c, tiles=None):
    rnd = random.Random(9); stone = paint(stone_, kind="stone"); wood = paint(wood_, kind="leather", grain=0.8)
    from homes import stonework, dim  # homes itself builds on this file
    stonework([dim(stone_, k) for k in (1.0, 0.90, 1.07)], 12, -0.66, 0.52, 0.62, -0.02, 0.72, 0.17, 0.095, 0.17, top=lambda u: 0.44 * math.exp(-((u + 0.30) / 0.24) ** 2) + 0.17 + 0.06 * math.sin(17 * u + 1) + 0.05 * math.sin(37 * u))
    for i in range(26):
        q, r = rnd.uniform(0, 6.28), rnd.uniform(0.05, 1) ** 0.6; s = rnd.uniform(0.07, 0.15); box((s * 1.4, s, s * 0.8), (math.cos(q) * r * 0.60, 0.12 + math.sin(q) * r * 0.62, 0.05 + 0.20 * max(0, 0.75 - r)), stone, 0.014, tuple(rnd.uniform(-35, 35) for _ in range(2)) + (rnd.uniform(0, 180),))
    for x, y, t in ((-0.25, 0.25, 32), (0.32, 0.12, -50)): box((0.85, 0.055, 0.055), (x, y, 0.17), wood, 0.008, (4, 12, t))
    for i in range(12): rock((rnd.uniform(-0.65, 0.65), rnd.uniform(-0.75, 0.8), 0.02), rnd.uniform(0.03, 0.07), i + 80, 0x8d8778)
    grass_round(((-0.45, 0.45, 0.2), (0.0, 0.1, 0.40), (0.40, 0.0, 0.2), (-0.4, -0.2, 0.2)), 44)
    for i in range(26 if tiles else 0): box((0.10, 0.12, 0.018), (rnd.uniform(-0.5, 0.6), rnd.uniform(-0.55, 0.4), 0.03 + 0.10 * rnd.random()), paint(tiles[i % len(tiles)], rough=0.85), 0.004, (rnd.uniform(-40, 40), rnd.uniform(-40, 40), rnd.uniform(0, 180)))


def stumps():
    rnd = random.Random(10); bark = paint(0x4d3a28, kind="leather", grain=0.6); cut = paint(0xb08d5c, kind="leather", grain=0.5); q = np.linspace(0, 6.28, 24, endpoint=False)
    for x, y, r, h in ((-0.42, 0.45, 0.13, 0.22), (0.35, 0.62, 0.15, 0.17), (0.52, -0.20, 0.10, 0.20), (-0.55, -0.35, 0.09, 0.13)):
        lathe([(r * 1.35, 0), (r * 1.05, h * 0.35), (r, h)], bark, 24, (x, y, 0), raw=True)
        for k, m in ((1.0, bark), (0.88, cut), (0.45, paint(0x9a7748, kind="leather")), (0.38, cut)): mesh([(x + math.cos(a) * r * k, y + math.sin(a) * r * k, h + 0.004 * (1.01 - k) + 0.001) for a in q], [tuple(range(24))], m)
        for a in (0.4, 2.2, 4.3): tube([V((x, y, 0.05)), V((x + math.cos(a) * r * 1.9, y + math.sin(a) * r * 1.9, 0))], [0.045, 0.012], bark, seg=8)
    tube([V((-0.35, 0.02, 0.09)), V((0.05, 0.10, 0.09)), V((0.42, 0.20, 0.08))], [0.085, 0.08, 0.07], bark, seg=14); aim(ball((0, 0, 0), 0.078, cut), V((-0.355, 0.018, 0.09)), V((-1, -0.2, 0)))
    for i in range(26): box((0.05, 0.02, 0.008), (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.7), 0.02), cut, 0, (rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 180)))
    tufts(520, 45, 0.9)


def shrine():
    """A worn ring of flagstones round a tall rune stone: to be found at a glance. The banners take the owner's colour."""
    slab = masonry(0x9b9382, 0xaaa18e, 0x8c8474, 0xb3aa96); light = paint(0xffb24d, glow=1.3); gold = paint(0xc2953c, metal=True, rough=0.35); rnd = random.Random(12); K = 1.45
    spot = lambda r, a, z: V((math.cos(a) * r, math.sin(a) * r * K, z))
    def flags(r0, r1, z, h, n, turn):
        """A ring of rough wedges with open joints, no two alike."""
        cuts = [turn + (i + rnd.uniform(-0.18, 0.18)) / n * 6.283 for i in range(n)]
        for a, b in zip(cuts, cuts[1:] + [cuts[0] + 6.283]):
            g = 0.016 / max(r1, 0.2); q = np.linspace(a + g, b - g, 5); out = r1 * rnd.uniform(0.93, 1.03); low, top = z, z + h + rnd.uniform(-0.012, 0.012); edge = [spot(out * rnd.uniform(0.975, 1.0), t, 0) for t in q] + ([spot(r0 + 0.012, t, 0) for t in q[::-1]] if r0 else [spot(0.01, a, 0)]); k = len(edge)
            if rnd.random() < 0.22: edge[2] = edge[2] * 0.90  # a chipped corner
            bevelled(mesh([v + V((0, 0, low)) for v in edge] + [v + V((0, 0, top)) for v in edge], [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], rnd.choice(slab), smooth=False), 0.010)
    flags(0.50, 0.75, 0, 0.09, 15, 0.1); flags(0.22, 0.60, 0.05, 0.115, 11, 0.3); flags(0, 0.235, 0.06, 0.095, 5, 0.7); lathe([(0.0, 0.10), (0.56, 0.10), (0.70, 0.0)], paint(0x4a4030), 40, raw=True).scale = (1, K, 1)
    # Runes cut into the ring of stones, half of them still burning
    for i in range(9):
        a = i / 9 * 6.283 + 0.25; c = spot(0.42, a, 0.168); u, w = V((-math.sin(a), math.cos(a) * K, 0)).normalized(), V((math.cos(a), math.sin(a) * K, 0)).normalized(); mat = light if i % 3 else paint(0x3a3328)
        for p, q in rnd.sample((((-1, -1), (-1, 1)), ((-1, 1), (1, 0)), ((1, -1), (1, 1)), ((-1, 0), (1, -1)), ((-1, -1), (1, 1)), ((0, -1), (0, 1))), 3): tube([c + u * p[0] * 0.030 + w * p[1] * 0.052, c + u * q[0] * 0.030 + w * q[1] * 0.052], [0.0085, 0.0085], mat, seg=6, n=1)
    # The stone: a rough grey tooth with a line of runes
    Y = 0.52; rings = [(0.215, 0.12), (0.205, 0.46), (0.19, 0.90), (0.165, 1.34), (0.12, 1.70), (0.03, 1.90)]; n = 7; verts = []
    for r_, z in rings: verts += [(math.cos(i / n * 6.283 + 0.45) * r_ * rnd.uniform(0.90, 1.08), Y + math.sin(i / n * 6.283 + 0.45) * r_ * 0.8 * rnd.uniform(0.90, 1.08), z + rnd.uniform(-0.03, 0.03)) for i in range(n)]
    bevelled(mesh(verts, [(n * k + i, n * k + (i + 1) % n, n * k + n + (i + 1) % n, n * k + n + i) for k in range(len(rings) - 1) for i in range(n)] + [tuple(range(len(verts) - n, len(verts)))], paint(0x8d8778, kind="stone"), smooth=False), 0.014)
    for z in (0.62, 0.82, 1.02, 1.22):
        y = Y - 0.8 * float(np.interp(z, [v[1] for v in rings], [v[0] for v in rings])) - 0.012; s = rnd.choice((-1, 1)); tube([(-0.045 * s, y, z - 0.055), (-0.045 * s, y, z + 0.055)], [0.011] * 2, light, seg=6, n=1); tube([(-0.045 * s, y, z + 0.05), (0.045 * s, y, z), (-0.045 * s, y, z - 0.02)], [0.010] * 3, light, seg=6, n=1)
    for i in range(7): a = rnd.uniform(2.6, 6.8); crag(spot(0.70, a, 0.03), rnd.uniform(0.03, 0.06), i + 5, rnd.choice(slab))
    for s in (-1, 1):
        x = s * 0.53; tube([V((x, Y - 0.06, 0.0)), V((x + 0.006 * s, Y - 0.07, 0.75)), V((x, Y - 0.08, 1.50))], [0.026, 0.022, 0.019], paint(0x5c432c, kind="leather", grain=0.8), seg=10); ball((x, Y - 0.08, 1.52), 0.032, gold); tube([V((x - 0.17, Y - 0.10, 1.41)), V((x + 0.17, Y - 0.10, 1.41))], [0.013, 0.013], paint(0x5c432c, kind="leather"), seg=8, n=2)
        n, m = 25, 26; X, Z = np.meshgrid(np.linspace(-0.15, 0.15, n), np.linspace(0, 1, m)); rag = 0.03 * np.sin(X * 190 + s) * np.sin(X * 67) * (Z == 1); long = 0.58 + 0.10 * (1 - np.abs(X) / 0.15) + rag; a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
        o = solid(np.stack([x + X * (1 - 0.10 * Z), Y - 0.118 - 0.020 * np.cos(X * 62 + s) * (0.3 + Z) - 0.05 * Z + 0.012 * np.sin(Z * 9 + X * 14), 1.40 - Z * long * 1.15], -1).reshape(-1, 3), np.stack([a, a + 1, a + n + 1, a + n], 1), paint(TEAM)); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008
    tufts(420, 47, 1.5, 0.4, middle=-1.05)


def cloth_flag(top, wide, long, mat, border=None, seed=1, tails=0.10, wave=0.022, pole=None):
    """Cloth that hangs from a bar at `top`, its lower edge cut into two tails."""
    n, m = 41, 34; X, Z = np.meshgrid(np.linspace(-0.5, 0.5, n), np.linspace(0, 1, m)); cut = 1 - tails * (1 - np.abs(1 - np.abs(X) * 2 - 0.0)) ; P = np.stack([top[0] + X * wide * (1 - 0.05 * Z), top[1] - wave * np.cos(X * 17 + seed) * (0.25 + Z) - 0.03 * Z + 0.4 * wave * np.sin(Z * 8 + X * 9), top[2] - Z * long * (1 - tails * (1 - np.abs(X) * 2))], -1).reshape(-1, 3); a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([a, a + 1, a + n + 1, a + n], 1)
    edge = ((np.abs(X) > 0.42) | (Z < 0.035) | (Z > 0.93)).ravel()[F].mean(1) > 0.5
    for part, m_ in ((~edge, mat), (edge, border or mat)):
        if part.any(): o = solid(P, F[part], m_); o.modifiers.new("t", "SOLIDIFY").thickness = 0.010


def spears(x, y, n, wood, iron, seed=1, high=1.25):
    """Spears leaning together."""
    rnd = random.Random(seed)
    for i in range(n): q = i / n * 6.283 + 0.4; foot = V((x + math.cos(q) * 0.16, y + math.sin(q) * 0.13, 0)); top = V((x - math.cos(q) * 0.05, y - math.sin(q) * 0.04, high * rnd.uniform(0.94, 1.04))); tube([foot, top], [0.013, 0.012], wood, seg=8, n=1); d = (top - foot).normalized(); aim(lathe([(0.011, 0), (0.030, 0.035), (0.0, 0.14)], iron, 4, raw=True, smooth=False), top - d * 0.01, d)


def fire(x, y, stone, wood, size=1.0):
    """A ring of stones, burning logs and a pot over them."""
    ash, ember = paint(0x2a2623, rough=1.0), paint(0xd9702a, glow=0.45); ball((x, y, 0.0), (0.12 * size, 0.12 * size, 0.02), ash)
    for i in range(9): q = i / 9 * 6.283; rock((x + math.cos(q) * 0.155 * size, y + math.sin(q) * 0.155 * size, 0.02), 0.040 * size, i + 3, stone)
    for i in range(4): q = i * 0.8 + 0.3; tube([(x + math.cos(q) * 0.13 * size, y + math.sin(q) * 0.13 * size, 0.025), (x - math.cos(q) * 0.05, y - math.sin(q) * 0.05, 0.08)], [0.020, 0.016], wood, seg=8, n=1)
    for i in range(7): q = i * 2.4; r = 0.045 * size * math.sqrt(i / 7); l = 0.17 * size * (1 - 0.10 * i); tube([(x + math.cos(q) * r, y + math.sin(q) * r, 0.03), (x + math.cos(q) * r * 1.3, y + math.sin(q) * r, 0.03 + l * 0.5), (x + math.cos(q) * r * 0.6 + 0.012, y + math.sin(q) * r * 0.6, 0.03 + l)], [0.015, 0.012, 0.001], ember, seg=8)


def pavilion(x, y, wide, deep, wall_, ridge, team, cream, wood, gold, seed=1, stripes=9):
    """A long tent whose roof slopes towards the camera, striped in the side's colour, with the entrance drawn back."""
    n = 6; hx, hy = wide / 2, deep / 2
    def sheet_(points, u0, u1, mat): return mesh(points(u0, u1), [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(len(points(u0, u1)) // 2 - 1)], mat)
    roof = lambda s: lambda a, b: [v for t in np.linspace(0, 1, n) for v in ((x + (a - 0.5) * wide * (1.05 - 0.05 * t), y + s * (hy + 0.07) * (1 - t), wall_ - 0.03 + (ridge - wall_ + 0.03) * t - 0.07 * math.sin(math.pi * t)), (x + (b - 0.5) * wide * (1.05 - 0.05 * t), y + s * (hy + 0.07) * (1 - t), wall_ - 0.03 + (ridge - wall_ + 0.03) * t - 0.07 * math.sin(math.pi * t)))]
    for i in range(stripes):
        a, b = i / stripes, (i + 1) / stripes; mat = team if i % 2 == 0 else cream; mid = (a + b) / 2
        for s in (-1, 1): sheet_(roof(s), a, b, mat)
        tip = [(x + (a - 0.5) * wide * 1.05, y - hy - 0.075, wall_ - 0.025), (x + (b - 0.5) * wide * 1.05, y - hy - 0.075, wall_ - 0.025), (x + (b - 0.5) * wide * 1.05, y - hy - 0.085, wall_ - 0.10), (x + (mid - 0.5) * wide * 1.05, y - hy - 0.090, wall_ - 0.16), (x + (a - 0.5) * wide * 1.05, y - hy - 0.085, wall_ - 0.10)]; mesh(tip, [(0, 1, 2, 3, 4)], cream if i % 2 == 0 else team, smooth=False)
        if abs(mid - 0.5) > 0.14:
            k = 9; V_ = [(x + (a + (b - a) * j / (k - 1) - 0.5) * wide, y - hy + 0.018 * math.cos(j / (k - 1) * 6.283), z) for z in (0.0, wall_) for j in range(k)]; mesh(V_, [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)], mat if i % 2 == 0 else cream)
    for s in (-1, 1): mesh([(x + s * hx, y - hy, 0), (x + s * hx, y + hy, 0), (x + s * hx, y + hy, wall_), (x + s * hx * 0.98, y, ridge - 0.02), (x + s * hx, y - hy, wall_)], [(0, 1, 2, 3, 4)], cream, smooth=False)
    box((wide * 0.96, 0.02, wall_), (x, y - hy + 0.22, wall_ / 2), paint(0x1c1510), 0); box((wide * 0.30, 0.30, 0.01), (x, y - hy + 0.05, 0.006), paint(0x5a4a34), 0)
    for s in (-1, 1): tube([V((x + s * wide * 0.15, y - hy - 0.01, wall_ - 0.02)), V((x + s * wide * 0.185, y - hy - 0.03, wall_ * 0.45)), V((x + s * wide * 0.17, y - hy - 0.03, 0.0))], [(0.045, 0.03), (0.022, 0.022), (0.05, 0.03)], cream, seg=14)
    tube([V((x - hx - 0.03, y, ridge)), V((x + hx + 0.03, y, ridge))], [0.016, 0.016], wood, seg=8, n=1)
    for s in (-1, 1): tube([V((x + s * hx, y, ridge - 0.05)), V((x + s * hx, y, ridge + 0.12))], [0.014, 0.012], wood, seg=8, n=1); ball((x + s * hx, y, ridge + 0.13), 0.026, gold); tube([V((x + s * hx * 1.02, y - hy - 0.06, wall_ - 0.04)), V((x + s * (hx + 0.13), y - hy - 0.20, 0))], [0.005, 0.005], paint(0xb09a70), seg=6, n=1)


def stake(x, y, high, wood, lean=(0, 0), r=0.032):
    """A sharpened stake."""
    d = V((lean[0], lean[1], 1)).normalized(); aim(lathe([(r, -0.05), (r, high - 3.2 * r), (r * 0.25, high - 0.2 * r), (0, high)], wood, 10, raw=True), V((x, y, 0)), d)


def base():
    """The camp a side fights for: a striped tent in its colour, its banner, a fire and spears."""
    team, cream, wood, gold, iron = paint(TEAM), paint(0xb9a985), paint(0x6b4c2e, kind="leather", grain=0.8), paint(0xa5823c, metal=True, rough=0.5), paint(0x8a8d90, metal=True, rough=0.45); rnd = random.Random(13)
    pavilion(-0.12, 0.52, 1.06, 0.78, 0.62, 1.20, team, cream, wood, gold); fire(0.10, -0.42, 0x857f72, paint(0x33271d, kind="leather", grain=0.8)); spears(-0.56, -0.24, 5, wood, iron)
    tube([V((0.62, 0.16, -0.02)), V((0.62, 0.15, 1.95))], [0.026, 0.020], wood, seg=10, n=2); tube([V((0.42, 0.13, 1.86)), V((0.82, 0.13, 1.86))], [0.014, 0.014], wood, seg=8, n=1); ball((0.62, 0.15, 1.98), 0.035, gold); cloth_flag((0.62, 0.115, 1.86), 0.36, 0.86, team, cream)
    for i, x in enumerate((-0.72, -0.60, 0.56, 0.68)): stake(x, -0.62 - 0.04 * (i % 2), 0.46 + 0.03 * (i % 3), wood, (0.45 if x > 0 else -0.45, -0.12))
    box((0.20, 0.17, 0.13), (0.42, -0.22, 0.065), wood, 0.010, (0, 0, 14)); sack(0.60, -0.16, 0.22, paint(0x94805c), 3); grass_round(((-0.40, 0.12, 0.10), (0.62, 0.16, 0.05), (0.42, -0.22, 0.13), (0.60, -0.16, 0.12), (-0.56, -0.24, 0.18)), 48)


def arch_door(x, y, z, wide, high, stone, planks, iron):
    """A round-headed door of oak and iron in a stone frame, facing the camera."""
    q = np.linspace(0, math.pi, 13); r = wide / 2; line = [(-r, 0)] + [(-math.cos(a) * r, high - r + math.sin(a) * r) for a in q] + [(r, 0)]; place(plate(line, 0.05, paint(0x1a140f), 0), (x, y + 0.01, z))
    for i in range(5):
        u = (i - 2) * wide / 5; h = high - r + math.sqrt(max(0, r * r - (abs(u) + wide / 12) ** 2)); box((wide / 5 - 0.006, 0.05, h), (x + u, y - 0.012, z + h / 2), planks[i % len(planks)], 0.004)
    for v in (0.22, 0.62): box((wide * 0.92, 0.055, 0.030), (x, y - 0.018, z + high * v), iron, 0.004)
    for i, a in enumerate(np.linspace(0.12, math.pi - 0.12, 7)): box((0.11, 0.09, 0.122), (x - math.cos(a) * (r + 0.05), y - 0.012, z + high - r + math.sin(a) * (r + 0.05)), stone[i % len(stone)], 0.010, (0, math.degrees(a), 0))
    for s in (-1, 1):
        for i in range(4): h = (high - r) / 4; box((0.10 + 0.03 * (i % 2), 0.09, h - 0.006), (x + s * (r + 0.05), y - 0.012, z + (i + 0.5) * h), stone[i % len(stone)], 0.010)


def keep():
    """The prize of a siege: a squat tower with the owner's banner over its door."""
    from walls import tower
    m = masonry(0x958f84, 0x9d978b, 0x8b867b); wood, iron = [paint(h, kind="leather", grain=0.8) for h in (0x5f452c, 0x553d27, 0x694d32)], paint(0x34302c, metal=True, rough=0.6); team, cream, gold = paint(TEAM), paint(0xb9a985), paint(0xa5823c, metal=True, rough=0.5); Y = 0.58; front = Y - 0.62
    tower(0, 1.92, 0.68, 0.56, y=Y, many=5, slits=0); arch_door(0, front - 0.03, 0.10, 0.40, 0.66, m, wood, iron)
    for i in range(3): box((0.72 - 0.10 * i, 0.12, 0.05), (0, front - 0.26 + 0.09 * i, 0.02 + 0.045 * i), m[i], 0.012)
    top = 1.70; face = front + 0.115 * top / 1.8 - 0.05; tube([V((-0.31, face - 0.05, top)), V((0.31, face - 0.05, top))], [0.018, 0.018], wood[0], seg=8, n=1); [ball((s * 0.32, face - 0.05, top), 0.028, gold) for s in (-1, 1)]; cloth_flag((0, face - 0.07, top), 0.54, 0.86, team, cream, wave=0.014)
    for s in (-1, 1): walls_slit(s * 0.42, front + 0.03, 1.05)
    tube([V((0.30, Y + 0.10, 1.85)), V((0.30, Y + 0.10, 2.95))], [0.022, 0.014], wood[2], seg=8, n=2); ball((0.30, Y + 0.10, 2.97), 0.03, gold); pennant(0.31, Y + 0.10, 2.88, 0.52, 0.30, team)
    for i in range(6): crag((random.Random(i).choice((-1, 1)) * random.Random(i + 9).uniform(0.40, 0.74), front - random.Random(i + 5).uniform(0.05, 0.16), 0.02), 0.04 + 0.006 * i, i + 5, m[i % 3])
    tufts(260, 47, 1.45, 0.10, 0.09, middle=front - 0.06)


def walls_slit(x, y, z):
    from walls import slit
    slit(x, y, z, 4)


def pennant(x, y, z, long, high, mat):
    """A flag that blows to the right from its pole."""
    n, m = 30, 8; U, W = np.meshgrid(np.linspace(0, 1, n), np.linspace(-0.5, 0.5, m)); P = np.stack([x + U * long, y - 0.05 * np.sin(U * 7) * U, z - high / 2 + W * high * (1 - 0.72 * U) - 0.05 * U + 0.02 * np.sin(U * 7)], -1).reshape(-1, 3); a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); o = solid(P, np.stack([a, a + 1, a + n + 1, a + n], 1), mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008


BRIDGES = (5, 7, 10, 11, 13, 14, 15)


def bridge(n):
    """Old planks on two beams, with a low rail where the water is. `n` has the sides without one, as for walls: there the deck goes on, along the path (up and down for 5) and into a second lane or a road beside it."""
    down = n & 10 != 10; free = (n & 8, n & 2) if down else (n & 4, n & 1)
    rnd = random.Random(19); wood = [paint(h, kind="leather", grain=0.9) for h in (0x8a6c48, 0x7a5d3c, 0x967a55, 0x6d5337, 0x86704f)]; dark = paint(0x5a4229, kind="leather", grain=0.9); nail = paint(0x34302c, metal=True, rough=0.6)
    long, across = (DEPTH, TILE) if down else (TILE, DEPTH); half, n, top, tall = across * 0.40, 14, 0.11, 0.40; at = lambda a, b, z: (b, a, z) if down else (a, b, z); size = lambda a, b, z: (b, a, z) if down else (a, b, z); pitch = long / n
    for b in (-0.62, 0.62): box(size(long, 0.10, 0.10), at(0, b * half, 0.03), dark, 0.0)
    for i in range(n):
        a = -long / 2 + (i + 0.5) * pitch; b = rnd.uniform(-0.012, 0.012); lift = rnd.uniform(0, 0.008); w = 2 * half + rnd.uniform(-0.05, 0.03); lo, hi = -across * 0.7 if free[0] else b - w / 2, across * 0.7 if free[1] else b + w / 2
        box(size(pitch * rnd.uniform(0.89, 0.94), hi - lo, 0.045), at(a, (lo + hi) / 2, top - 0.022 + lift), wood[i * 3 % 5], 0.010, (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.8, 0.8)))
        for e in (-0.62, 0.62): ball(at(a + rnd.uniform(-0.01, 0.01), e * half, top + lift), (0.010, 0.010, 0.006), nail)
    for e in (-1, 1):
        if free[e > 0]: continue
        y = e * (half - 0.035)
        for a in (-0.25, 0.25): tube([at(a * long, y, -0.06), at(a * long + 0.004, y, top + tall + 0.03)], [0.036, 0.032], dark, seg=10, n=2)
        tube([at(a, y + 0.006 * math.sin(2 * math.pi * a / long), top + tall - 0.012 * math.cos(4 * math.pi * a / long)) for a in np.linspace(-long / 2, long / 2, 17)], [0.026] * 17, wood[2], seg=10, n=1, round_ends=False)
        for a in (-0.25, 0.25): tube([at(a * long + 0.045 * math.cos(q) * 0.35, y + 0.040 * math.sin(q), top + tall + 0.012 + 0.040 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 14)], [0.010] * 14, paint(0xb79c68, kind="leather", grain=0.8), seg=6, n=1)
    joined((0, DEPTH) if down else (TILE, 0))


# ---------------------------------------------------------------- cover

def boulder(at, size, seed, mat, flat=0.8, rough=0.20, facets=15, more=None):
    """A weathered boulder: broad planes where frost split it, worn round between them. `size` is one number or three. `more` gives each direction's reach a share of its own."""
    rnd = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); B = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); r = np.ones(len(B))
    if facets: cut = rnd.normal(size=(facets, 3)); cut /= np.linalg.norm(cut, axis=1, keepdims=True); reach = rnd.uniform(0.62, 0.92, facets); d = B @ cut.T; r = np.min(np.where(d > 0.05, reach / np.maximum(d, 0.05), 9), 1); r = np.minimum(r, 1.15)
    if more: r = r * more(B)
    P = B * r[:, None]; wave = sum(np.sin(P @ rnd.normal(0, f, 3) + rnd.uniform(0, 6)) / f for f in (4, 8, 13, 21, 34, 55)); P = P * (1 + rough * 0.6 * wave)[:, None]; o = solid(P * np.array((1, 1, flat)) * np.array(size), F, mat); o["rock"] = 1; return place(o, at, (0, 0, rnd.uniform(0, 360)))


def skin_of(at, size, mat, shape, n=120, m=60):
    """A closed stone from `shape(q, t)`: how far out it reaches and how high, round `q` and from the ground (`t` 0) to its top (1), in shares of `size`. It stands where `boulder` would."""
    t, q = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 6.283, n, endpoint=False), indexing="ij"); R_, Z = shape(q, t); top = at[2] + 0.95 * size[2]; P = np.stack([np.cos(q) * R_ * size[0], np.sin(q) * R_ * size[1], -0.05 + Z * (top + 0.05)], -1).reshape(-1, 3)
    i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); o = solid(P, np.stack([i, j, j + n, i + n], 1), mat); o["rock"] = 1; return place(o, (at[0], at[1], 0))


def rocks_in(): return [o for o in bpy.context.scene.objects if "rock" in o]


def broken(at, size, seed, mat, square=0.0, rough=0.09, joints=0, chips=46, beds=0.0):
    """A crag that split off along flat planes, with chipped edges. `square`: how much it breaks into blocks; `joints`: cracks that run through it; `beds`: ledges, for rock that was once mud."""
    r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6 if max(size) > 0.55 else 5, radius=1); B = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); unit = lambda D: D / np.linalg.norm(D, axis=1, keepdims=True); cut = lambda D, reach: np.min(np.where(B @ D.T > 0.05, reach / np.maximum(B @ D.T, 0.05), 9), 1)
    axes = unit(np.concatenate([np.eye(3), -np.eye(3)]) + r.normal(0, 0.10 if square else 0.0, (6, 3))); k = np.minimum(cut(unit(r.normal(size=(9 if not square else 5, 3))), r.uniform(0.66 + 0.24 * square, 0.94 + 0.24 * square, 9 if not square else 5)), 1.15 + 0.2 * square)
    if square: k = np.minimum(k, cut(axes, r.uniform(0.66, 0.86, 6)))
    D = unit(r.normal(size=(chips, 3))); k = np.minimum(k, cut(D, ((B * k[:, None]) @ D.T).max(0) * r.uniform(0.86, 0.975, chips))); P = B * k[:, None]
    for _ in range(joints): n = unit(r.normal(size=(1, 3)) * ((0.25, 0.25, 1) if square and r.random() < 0.6 else (1, 1, 0.25)))[0]; P = P * (1 - 0.13 * np.exp(-((P @ n - r.uniform(-0.45, 0.45) + 0.025 * np.sin(P @ r.normal(0, 7, 3))) / 0.030) ** 2))[:, None]
    if beds: u = (P[:, 2] + 0.10 * P[:, 0]) * beds + 0.9 * np.sin(1.7 * P[:, 2] * beds + r.uniform(0, 6)) + 0.12 * np.sin(P @ r.normal(0, 3.0, 3)); hard = np.clip(np.sin(3.14159 * u) * 3.5, -1, 1); P = P * np.stack([1 + 0.085 * hard, 1 + 0.085 * hard, np.ones(len(P))], 1) * (1 + 0.018 * np.sin(9 * u))[:, None]  # of uneven thickness, and only the flanks step back
    wave = sum(np.sin(P @ r.normal(0, f, 3) + r.uniform(0, 6)) / f for f in (4, 8, 13, 21, 34, 55, 89)); o = solid(P * (1 + rough * 0.6 * wave)[:, None] * np.array(size), F, mat); o["rock"] = 1; return place(o, at, (0, 0, r.uniform(-22, 22) if square else r.uniform(0, 360)))


def tor(at, size, seed, mat, flat=1.0, rough=0.0): return broken(at, size, seed, mat, 1.0, 0.06, 3)  # granite: great squared blocks, cracked through


def slate(at, size, seed, mat, flat=1.0, rough=0.0): return broken(at, size, seed, mat, 0.0, 0.14, 1)  # what the frost has split off the mountain


def river_stone(at, size, seed, mat, flat=1.0, rough=0.0): return boulder(at, size, seed, mat, flat, 0.05, facets=7)


def pitted(at, size, seed, mat, flat=1.0, rough=0.0, holes=150, deep=0.16):
    """Rock that small mouths and salt have eaten: lumps, and holes of every size."""
    r = np.random.default_rng(seed + 1); D = r.normal(size=(holes, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); w = (4 / holes) ** 0.5 * r.uniform(0.25, 0.75, holes)
    def eat(B): d = np.sqrt(np.maximum(2 - 2 * B @ D.T, 0)) / w; return 1.10 - deep * np.exp(-d ** 3).max(1) + 0.10 * np.sin(B @ r.normal(0, 3.0, 3)) + 0.05 * np.sin(B @ r.normal(0, 7.0, 3))
    return boulder(at, size, seed, mat, flat, 0.06, facets=0, more=eat)


def hollowed(at, size, seed, mat, flat=1.0, rough=0.0): return broken(at, size, seed, mat, 0.0, 0.24, 1, 12)  # old green stone, worn round under its moss


def split_stone(at, size, seed, mat, flat=1.0, rough=0.0):
    """A great round stone that the sun has split."""
    a = 0.4 + 2.3 * ((seed * 0.618) % 1); return boulder(at, size, seed, mat, flat, 0.07, facets=8, more=lambda B: 1.04 - 0.30 * np.exp(-((B @ np.array((math.cos(a), 0.35 * math.sin(a), 0.25)) - 0.12 + 0.05 * np.sin(9 * B[:, 2])) / 0.045) ** 2))


def termite_clay(at, size, seed, mat, flat=1.0, rough=0.0):
    """A spire that insects raised: fluted, leaning, with buttresses at its foot."""
    r = np.random.default_rng(seed); a, b, c, d = r.uniform(0, 6.283, 4); return skin_of(at, size, mat, lambda q, t: (1.12 * (1 - t) ** 0.62 * (1 + (0.24 * (1 - t) + 0.05) * np.abs(np.sin(3.5 * (q + 0.5 * np.sin(3 * t + a)) + b)) + 0.05 * np.sin(13 * q + 7 * t + c) + 0.05 * np.sin(23 * t + 3 * q + d)), t * (1 + 0.10 * np.sin(2 * q + d) * t * (1 - t) * 4)))


def karst(at, size, seed, mat, flat=1.0, rough=0.0): return broken(at, size, seed, mat, 0.0, 0.05, 4, 70)  # dark rock with sharp edges, full of cracks for roots


def wind_cut(at, size, seed, mat, flat=1.0, rough=0.0): return broken(at, size, seed, mat, 0.5, 0.05, 1, 30, 2.6)  # layers, hard and soft, and the wind has been at the soft ones


def carve(o, at, size, lines, hexes=(0x1b1914, 0x8f8a78), thick=0.020, turn=0.0):
    """Cuts signs into the front of a stone: `lines` of (across, up) places from -1 to 1, laid on its surface wherever that is. Each is a dark groove whose lower lip catches the light, gone where the weather has been at it."""
    bpy.context.view_layer.update(); back = o.matrix_world.inverted(); far = V((0, 1, -0.55)).normalized(); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); groove, lip = (paint(h, rough=0.95) for h in hexes)
    for line in lines:
        P = [V(p) for p in line]; n = max(4, int(sum((b - a).length for a, b in zip([V((*p[:2], 0)) for p in line], [V((*p[:2], 0)) for p in line[1:]])) * 9)) if len(line) == 2 else 0; Q = [P[0].lerp(P[1], i / (n - 1)) for i in range(n)] if n else P; hit = []
        for p in Q:
            u, v = p[0] * c - p[1] * s, p[0] * s + p[1] * c; from_ = V((at[0] + u * size, at[1], at[2] + v * size)) - far * 4; ok, w, _, _ = o.ray_cast(back @ from_, (back.to_3x3() @ far).normalized()); hit.append(o.matrix_world @ w if ok else None)
        hit = [p for p in hit if p is not None]
        if len(hit) > 2: k = len(hit); tube([p + far * thick * 0.35 for p in hit], [thick * (0.55 + 0.45 * math.sin(math.pi * (i + 0.5) / k) ** 0.5) for i in range(k)], groove, seg=8, n=1); tube([p + V((0.15, 0, -0.95)) * thick + far * thick * 0.55 for p in hit], [thick * 0.55] * k, lip, seg=6, n=1)


ARC = lambda x, y, r, a, b, n=12: [(x + r * math.cos(q), y + r * math.sin(q)) for q in np.linspace(a, b, n)]
SIGNS = {"moon": [ARC(0, 0, 0.8, 0.7, 5.5, 18), ARC(0.35, 0, 0.62, 1.2, 5.0, 14)], "root": [((0, 0.9), (0, -0.2)), ((0, -0.2), (-0.6, -0.9)), ((0, -0.2), (0.55, -0.8)), ((0, 0.35), (0.45, 0.75))], "eye": [ARC(0, -0.75, 1.1, 0.8, 2.35), ARC(0, 0.75, 1.1, 3.94, 5.48), ARC(0, 0, 0.22, 0, 6.28, 10)], "horn": [ARC(-0.45, 0.45, 0.45, 3.2, 6.2), ARC(0.45, 0.45, 0.45, 3.2, 6.2), ((0, 0.3), (0, -0.9)), ((-0.35, -0.5), (0.35, -0.6))],
         "wind": [ARC(0, 0, 0.75, 0.3, 4.6, 16), ARC(0.12, 0.05, 0.38, -2.2, 2.6, 12)], "leaf": [ARC(0.55, 0, 1.0, 2.2, 4.1), ARC(-0.55, 0, 1.0, -0.95, 0.95), ((0, 0.7), (0, -1.0))], "bars": [((-0.5, 0.8), (-0.55, -0.7)), ((0, 0.9), (0.02, -0.9)), ((0.5, 0.6), (0.55, -0.8)), ((-0.8, 0.1), (0.8, -0.1))]}


def grass_round(spots, seed, length=0.085):
    """Grass round the feet of things: (x, y, reach)."""
    rnd = np.random.default_rng(seed); S = []
    for x, y, r in spots: q = rnd.uniform(0, 6.283, 90); d = r + np.abs(rnd.normal(0, 0.05, 90)); S.append(np.stack([x + np.cos(q) * d, y + np.sin(q) * d, 0 * q], 1))
    S = np.concatenate(S); n = len(S); blades(np.stack([S[:, 0], S[:, 1], np.arange(n), rnd.uniform(0.5, 1.3, n), rnd.integers(len(GRASS), size=n)], 1), GRASS, length, seed=seed)


ROCK = (0x7f7a6e, 0x8a8477, 0x736f66)


def rocks_group(hexes=ROCK, seed=1, kind="ashlar", rock=boulder, at=None):
    """Boulders shoulder to shoulder, or what a land has for boulders. `at`: other places for them."""
    m = [paint(h, kind=kind, grain=0.25) for h in hexes]; all_ = ((-0.26, 0.20, 0.30, (0.52, 0.44, 0.92)), (0.34, 0.30, 0.42, (0.46, 0.44, 0.98)), (0.44, -0.16, 0.14, (0.34, 0.30, 0.50)), (-0.12, -0.24, 0.10, (0.36, 0.28, 0.42)), (-0.58, -0.18, 0.08, (0.20, 0.20, 0.30))) if at is None else at
    for i, (x, y, z, s) in enumerate(all_): rock((x, y, z), s, seed + i, m[i % 3], 1.0)
    rnd = random.Random(seed)
    for i in range(7): crag((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.62, -0.38), 0.02), rnd.uniform(0.03, 0.07), seed + i, m[i % 3])
    grass_round([(x, y, s[0]) for x, y, _, s in all_], seed)


def standing_stones(hexes=ROCK, seed=2):
    """Two tall stones that somebody set up long ago, and one that fell."""
    rnd = random.Random(seed); m = [paint(h, kind="ashlar", grain=0.25) for h in hexes]
    def stone(x, y, wide, deep, high, lean, turn, mat):
        n = 9; rings = ((1.0, 0), (1.04, 0.25), (0.98, 0.55), (0.86, 0.82), (0.60, 0.96), (0.25, 1.0)); V_ = [(math.cos(i / n * 6.283) * wide * r * (1 + 0.10 * math.sin(i * 2.7 + seed)), math.sin(i / n * 6.283) * deep * r * (1 + 0.10 * math.cos(i * 1.9)), high * z + 0.05 * math.cos(i / n * 6.283 + turn) * (z > 0.7)) for r, z in rings for i in range(n)]
        o = mesh(V_, [(n * k + i, n * k + (i + 1) % n, n * k + n + (i + 1) % n, n * k + n + i) for k in range(len(rings) - 1) for i in range(n)] + [tuple(range(len(V_) - n, len(V_)))], mat, smooth=False); place(o, (x, y, -0.03), (lean, lean * 0.6, turn)); bevelled(o, 0.02, 2)
    stone(-0.32, 0.12, 0.27, 0.17, 1.52, 4, 12, m[0]); stone(0.34, 0.20, 0.24, 0.16, 1.24, -5, -15, m[1]); boulder((0.10, -0.32, 0.09), (0.40, 0.17, 0.16), seed + 7, m[2], 1.0)
    grass_round(((-0.32, 0.10, 0.27), (0.34, 0.18, 0.24), (0.10, -0.32, 0.30)), seed)


def broken_pillar(hexes=(0x968f80, 0xa19a8a, 0x8a8375), seed=3):
    """A fluted column that broke off, and its drums in the grass."""
    m = masonry(*hexes); rnd = random.Random(seed); flutes = lambda q, k: 1 - 0.045 * (0.5 + 0.5 * math.cos(q * 16))
    drum = lambda r, h: lathe([(0, 0), (r * 0.96, 0), (r, 0.02), (r, h - 0.02), (r * 0.96, h), (0, h)], m[rnd.randrange(3)], 96, wobble=flutes, raw=True)
    box((0.66, 0.66, 0.12), (-0.18, 0.18, 0.06), m[0], 0.02, (0, 0, 7)); lathe([(0.30, 0.12), (0.32, 0.16), (0.30, 0.21), (0.26, 0.23)], m[1], 48, (-0.18, 0.18, 0))
    for i, h in enumerate((0.36, 0.34, 0.33)): place(drum(0.245 - 0.004 * i, h), (-0.18 + 0.006 * i, 0.18, 0.23 + sum((0.36, 0.34, 0.33)[:i])), (0, 0, i * 9))
    top = 0.23 + 1.03; boulder((-0.20, 0.20, top - 0.05), (0.21, 0.20, 0.24), 8, m[2], 1.0)  # the jagged break
    place(drum(0.24, 0.34), (0.32, -0.12, 0.235), (90, 0, 62)); place(drum(0.24, 0.26), (0.52, 0.42, 0.235), (90, 0, -20)); place(drum(0.23, 0.20), (-0.42, -0.42, 0.0), (6, -5, 0))
    for i in range(9): crag((rnd.uniform(-0.65, 0.65), rnd.uniform(-0.65, 0.1), 0.02), rnd.uniform(0.03, 0.075), i + 3, m[i % 3])
    grass_round(((-0.18, 0.18, 0.38), (0.32, -0.12, 0.27), (-0.42, -0.42, 0.24), (0.52, 0.42, 0.2)), seed)


def wheel(at, r, wood, iron, turn):
    """A spoked cart wheel standing in x and z before it is turned."""
    q = np.linspace(0, 2 * math.pi, 33); ring = lambda r_, t, m: tube([(math.cos(a) * r_, 0, math.sin(a) * r_) for a in q], [t] * 33, m, seg=8, n=1, round_ends=False)
    parts = [ring(r - 0.028, (0.026, 0.030), wood), ring(r, (0.008, 0.026), iron), place(lathe([(0, -0.06), (0.032, -0.06), (0.045, 0), (0.032, 0.06), (0, 0.06)], wood, 16, raw=True), (0, 0, 0), (90, 0, 0))] + [tube([(0, 0, 0), (math.cos(a) * (r - 0.03), 0, math.sin(a) * (r - 0.03))], [0.014, 0.011], wood, seg=8, n=1) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    return place(parts, at, turn)


def sack(x, y, size, mat, seed, z=0.0, lying=False):
    """A tied sack that sags under its own weight."""
    rnd = random.Random(seed); s = size; o = lathe([(0.10 * s, 0), (0.52 * s, 0.03 * s), (0.60 * s, 0.28 * s), (0.52 * s, 0.62 * s), (0.36 * s, 0.86 * s), (0.13 * s, 0.98 * s), (0.11 * s, 1.03 * s), (0.20 * s, 1.14 * s), (0.0, 1.10 * s)], mat, 40, wobble=lambda q, k: 1 + 0.07 * math.sin(q * 3 + seed) + 0.05 * math.sin(q * 11 + seed) * (k > 0.45))
    tie = lathe([(0.12 * s, 0.97 * s), (0.155 * s, 1.0 * s), (0.12 * s, 1.03 * s)], paint(0x4b3a28), 20, raw=True); return place([o, tie], (x, y, z + (0.36 * s if lying else 0)), ((78 if lying else rnd.uniform(-6, 6)), rnd.uniform(-6, 6), rnd.uniform(0, 360)))


WOOD, SACK = (0x7a5c3b, 0x6d5135, 0x866845), (0xa08b63, 0x94805c, 0x8c7750)


def cart(wood=WOOD, cloth=SACK, seed=4):
    """A cart lying on its side with its load spilled in front: 0.6 high, to kneel behind."""
    from houses import barrel, beam
    m = [paint(h, kind="leather", grain=0.8) for h in wood]; iron = paint(0x3a3634, metal=True, rough=0.6); sacks = [paint(h) for h in cloth]; rnd = random.Random(seed); lean = 14; parts = []
    for i in range(4): parts.append(box((1.02, 0.03, 0.125), (0, 0, 0.09 + 0.13 * i), m[i % 3], 0.006, (0, rnd.uniform(-0.6, 0.6), 0)))  # its floor, standing on edge
    for x in (-0.42, 0.0, 0.42): parts.append(box((0.05, 0.045, 0.56), (x, 0.035, 0.29), m[1], 0.006))
    for v in (0.04, 0.55): parts += [box((1.02, 0.24, 0.028), (0, -0.13, v), m[2], 0.006)]
    parts += [box((0.028, 0.24, 0.50), (-0.50, -0.13, 0.30), m[0], 0.006)]
    for s in (-1, 1): parts.append(beam((s * 0.17, 0.09, 0.30), (s * 0.17 + 0.95 * (1), 0.09, 0.30), 0.035, m[1]) if s > 0 else beam((0.17, 0.09, 0.12), (1.12, 0.09, 0.06), 0.035, m[1]))
    place(parts, (-0.12, 0.10, 0.0), (-lean, 0, 5)); wheel((-0.06, 0.30, 0.52), 0.25, m[2], iron, (-78, 0, 5)); wheel((0.50, -0.44, 0.045), 0.23, m[2], iron, (84, 0, 0))
    barrel(0.34, -0.10, 0.125, m[0], iron); barrel(-0.50, -0.42, 0.115, m[2], iron, tip=68); [sack(x, y, s, sacks[i % 3], i, lying=l) for i, (x, y, s, l) in enumerate(((-0.18, -0.22, 0.32, False), (0.06, -0.30, 0.30, False), (-0.08, -0.52, 0.26, True)))]
    grass_round(((-0.40, 0.08, 0.16), (0.10, 0.06, 0.14), (0.34, -0.10, 0.15), (0.50, -0.44, 0.24), (-0.18, -0.22, 0.20), (-0.50, -0.42, 0.18), (-0.08, -0.50, 0.17)), seed)


def crates(wood=WOOD, cloth=SACK, seed=5):
    """Boxes and barrels stacked as a breastwork."""
    from houses import barrel
    m = [paint(h, kind="leather", grain=0.8) for h in wood]; iron = paint(0x3a3634, metal=True, rough=0.6); sacks = [paint(h) for h in cloth]
    def crate(x, y, z, s, turn):
        parts = [box((s - 0.02, s - 0.02, s - 0.02), (0, 0, s / 2), paint(0x2c2118), 0)]
        for k in range(4):
            v = (k + 0.5) * s / 4
            for side in (-1, 1): parts += [box((s, 0.018, s / 4 - 0.006), (0, side * s / 2, v), m[k % 3], 0.004), box((0.018, s, s / 4 - 0.006), (side * s / 2, 0, v), m[(k + 1) % 3], 0.004)]
            parts.append(box((s, s / 4 - 0.006, 0.018), (0, v - s / 2, s), m[(k + 2) % 3], 0.004))
        for a in (-1, 1): parts += [box((0.045, 0.02, s), (a * (s / 2 - 0.02), -s / 2 - 0.014, s / 2), m[1], 0.004), box((0.045, s, 0.02), (a * (s / 2 - 0.02), 0, s + 0.014), m[1], 0.004)]
        parts.append(box((0.04, 0.02, s * 1.18), (0, -s / 2 - 0.013, s / 2), m[1], 0.004, (0, 45, 0))); return place(parts, (x, y, z), (0, 0, turn))
    crate(-0.42, 0.06, 0, 0.36, 6); crate(-0.03, 0.10, 0, 0.32, -9); crate(-0.36, 0.05, 0.38, 0.24, 22); barrel(0.36, 0.08, 0.135, m[2], iron); barrel(0.58, -0.12, 0.115, m[0], iron); barrel(-0.12, -0.34, 0.11, m[2], iron, tip=100); sack(0.20, -0.22, 0.30, sacks[0], 3); sack(-0.60, -0.26, 0.27, sacks[1], 4, lying=True)
    grass_round(((-0.42, 0.06, 0.24), (-0.03, 0.10, 0.22), (0.36, 0.08, 0.16), (0.58, -0.12, 0.15), (-0.12, -0.34, 0.18), (0.20, -0.22, 0.20), (-0.60, -0.26, 0.17)), seed)


def sacks(wood=WOOD, cloth=SACK, seed=6):
    """A bank of filled sacks, as at a mill door or a trench."""
    m = [paint(h) for h in cloth]; rnd = random.Random(seed); n = 0
    for row, (many, y) in enumerate(((5, 0.05), (4, 0.06), (3, 0.08))):
        for i in range(many):
            x = (i - (many - 1) / 2) * 0.27 + rnd.uniform(-0.02, 0.02); o = lathe([(0.0, -0.16), (0.075, -0.155), (0.105, -0.09), (0.11, 0.0), (0.105, 0.09), (0.075, 0.155), (0.0, 0.16)], m[(i + row) % 3], 32, wobble=lambda q, k, s=n: 1 + 0.06 * math.sin(q * 2 + s) + 0.03 * math.sin(q * 9 + s)); place(o, (0, 0, 0), (0, 90, 0)); place(o, (x, y, 0.10 + 0.175 * row), (rnd.uniform(-5, 5), rnd.uniform(-5, 5), rnd.uniform(-8, 8))); n += 1
    sack(0.46, -0.26, 0.34, m[0], 1); sack(-0.44, -0.30, 0.30, m[2], 2); sack(-0.16, -0.36, 0.26, m[1], 5, lying=True); grass_round([(x / 4, -0.02, 0.10) for x in range(-2, 3)] + [(0.46, -0.26, 0.22), (-0.44, -0.30, 0.20), (-0.16, -0.36, 0.17)], seed)


POWDER = (0x5a4128, 0x4a3522, 0x664a2e)
DANGER = 0xb42614  # the red band round everything that blows up, in every land


def powder_heap(r, z, seed=1):
    """Black powder up to the rim of something open."""
    g = np.random.default_rng(seed); n = int(9000 * r * r) + 60; q, d = g.uniform(0, 6.283, n), r * 0.92 * np.sqrt(g.random(n)); up = lambda d: z + r * 0.30 * (1 - (d / r) ** 2); m = paint(0x0b0b0d, rough=1.0)
    return [lathe([(r, z)] + [(r * k, up(r * k)) for k in (0.8, 0.6, 0.4, 0.2, 0.0)], m, 28)] + [ball((d_ * math.cos(q_), d_ * math.sin(q_), up(d_)), 0.008, m) for q_, d_ in zip(q[:60], d[:60])]


def warning(x, y, high=0.86, seed=1, lean=5):
    """A stake with a red rag: from far away, and in the dark, it says what lies beside it."""
    m = paint(0x4a3a2a, kind="leather", grain=0.9); place(lathe([(0.030, -0.04), (0.027, high * 0.5), (0.024, high - 0.05), (0.006, high)], m, 9, wobble=lambda q, k: 1 + 0.10 * math.sin(3 * q + seed), raw=True), (x, y, 0), (0, lean, 0)); d = math.sin(math.radians(lean)); at = V((x + d * (high - 0.10), y - 0.03, high - 0.10)); tube([at + V((0.032 * math.cos(q), 0.03 + 0.032 * math.sin(q), 0.008 * math.sin(2 * q))) for q in np.linspace(0, 6.283, 11)], [0.016] * 11, paint(DANGER, rough=0.9), seg=6, n=1)
    u, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 15)); long = 0.36 * (1 - 0.30 * (np.abs(np.sin(9 * v + seed)) ** 3)); P = np.stack([at.x + 0.02 + u * long, at.y - 0.035 * np.sin(7 * u + 2 * v + seed) * u, at.z + 0.03 - 0.21 * v * (1 - 0.25 * u) - 0.16 * u ** 1.6 + 0.012 * np.sin(11 * u + seed)], -1).reshape(-1, 3); a = (np.arange(14)[:, None] * 26 + np.arange(25)).ravel(); solid(P, np.stack([a, a + 1, a + 27, a + 26], 1), paint(DANGER, rough=0.9)).modifiers.new("t", "SOLIDIFY").thickness = 0.008


def spilled(x, y, seed=1, wide=0.46, deep=0.52):
    """Powder that ran out of a keg over the grass: one round patch, close in the middle."""
    g = np.random.default_rng(seed); patch(wide, deep, (0x121214, 0x1a1a1c, 0x232326), seed, 900, 0.020, z=0.010, shape=lambda u, v: (u + x, v + y)); n = 260; q, d = g.uniform(0, 6.283, n), np.abs(g.normal(0, 0.10, n)); [ball((x + math.cos(a) * e, y + math.sin(a) * e * 1.4, 0.012 + 0.03 * math.exp(-(e / 0.09) ** 2)), 0.007 + 0.007 * (i % 3) / 2, paint(0x0f0f11, rough=1.0)) for i, (a, e) in enumerate(zip(q[:90], d))]


def keg(x, y, size, kind=0, z=0.0, turn=0.0, seed=1, full=False):
    """A powder keg, always upright: bright iron hoops and a red band. `full` has no lid and shows its powder."""
    from houses import barrel
    parts = [barrel(0, 0, size, paint(POWDER[kind], kind="leather", grain=0.6), paint(0xb4b6b8, metal=True, rough=0.35)), lathe([(size * 0.99, size * 0.94), (size * 1.022, size * 0.95), (size * 1.03, size * 1.2), (size * 1.022, size * 1.45), (size * 0.99, size * 1.46)], paint(DANGER, rough=0.7), 28, raw=True)]
    parts += powder_heap(size * 0.73, size * 2.32, seed) if full else [box((size * 1.3, size * 0.16, size * 0.05), (0, 0, size * 2.32), paint(POWDER[kind], kind="leather", grain=0.6), 0.004)]
    return place(flat(parts), (x, y, z), (0, 0, math.degrees(turn)))


STACKS = {1: ((-0.40, 0.16, 0.170, 0), (-0.03, 0.20, 0.170, 1), (0.36, 0.12, 0.170, 2), (-0.21, 0.18, 0.150, 2, 0.41), (0.08, -0.26, 0.165, 0, 0, True)),
          2: ((-0.36, 0.18, 0.170, 1), (0.01, 0.20, 0.170, 0), (0.38, 0.17, 0.170, 1), (-0.17, 0.19, 0.150, 0, 0.41), (0.20, 0.18, 0.150, 2, 0.41), (-0.30, -0.24, 0.165, 2, 0, True)),
          3: ((-0.20, 0.20, 0.175, 2), (0.18, 0.18, 0.170, 0), (-0.01, 0.19, 0.155, 1, 0.42), (0.40, -0.18, 0.165, 1, 0, True), (-0.44, -0.16, 0.140, 0))}


def powder(kind=1):
    """A small stack of powder kegs, one of them open. The red bands tell it from harmless barrels and crates."""
    for i, (x, y, size, wood, *rest) in enumerate(STACKS[kind]): keg(x, y, size, wood, *rest[:1], turn=0.5 * i, seed=i + 7 * kind, full=len(rest) > 1)
    x, y = next((k[0], k[1]) for k in STACKS[kind] if len(k) > 5); side = {1: 1, 2: 1, 3: -1}[kind]; spilled(x + 0.17 * side, y - 0.20, kind); warning(*{1: (0.60, -0.10), 2: (0.52, -0.16), 3: (-0.62, 0.20)}[kind], 0.92, kind, {1: 6, 2: -5, 3: 4}[kind])
    grass_round([(x, y - 0.02, size * 0.95) for x, y, size, _, *rest in STACKS[kind] if not rest or not rest[0]], 5 + kind)


def handcart(wood=WOOD, cloth=SACK):
    """A whole handcart, set down on its leg, with a load under a cloth."""
    from houses import barrel, beam
    m = [paint(h, kind="leather", grain=0.8) for h in wood]; iron = paint(0x3a3634, metal=True, rough=0.6); z = 0.27; parts = [box((0.86, 0.105, 0.025), (0, -0.21 + 0.107 * i, z), m[i % 3], 0.005) for i in range(5)]
    parts += [box((0.90, 0.024, 0.075), (0, k * 0.275, z + 0.05 + 0.085 * i), m[(i + (k > 0)) % 3], 0.005) for k in (-1, 1) for i in range(2)] + [box((0.024, 0.55, 0.16), (k * 0.44, 0, z + 0.09), m[1], 0.005) for k in (-1, 1)] + [box((0.035, 0.035, 0.26), (a, k * 0.292, z + 0.08), m[2], 0.004) for k in (-1, 1) for a in (-0.38, 0.0, 0.38)] + [beam((-0.40, k * 0.17, z - 0.035), (0.92, k * 0.20, z + 0.02), 0.042, m[1]) for k in (-1, 1)] + [tube([V((0.86, -0.22, z + 0.015)), V((0.86, 0.22, z + 0.015))], [0.018, 0.018], m[0], seg=10, n=1), beam((0.34, 0, 0), (0.34, 0, z), 0.045, m[0]), tube([V((-0.10, -0.40, 0.235)), V((-0.10, 0.40, 0.235))], [0.022, 0.022], iron, seg=10, n=1)]
    parts += flat([wheel((-0.10, k * 0.355, 0.235), 0.235, m[2], iron, (0, 11, 0)) for k in (-1, 1)]); X, Y = np.meshgrid(np.linspace(-1, 1, 40), np.linspace(-1, 1, 30)); hill_ = (1 - np.abs(X) ** 3) * (1 - np.abs(Y) ** 3); parts.append(solid(np.stack([X * 0.39, Y * 0.25, z + 0.12 + 0.24 * np.clip(hill_, 0, 1) ** 0.6 * (0.82 + 0.18 * np.sin(4 * X + 1) * np.sin(3 * Y)) + 0.012 * np.sin(17 * X + 5 * Y)], -1).reshape(-1, 3), np.stack([(q := (np.arange(29)[:, None] * 40 + np.arange(39)).ravel()), q + 1, q + 41, q + 40], 1), paint(0x6f6a55)))
    place(parts, (-0.12, 0.04, 0), (0, 0, 7)); barrel(0.52, -0.38, 0.100, m[2], iron); grass_round(((-0.22, -0.32, 0.12), (0.22, 0.05, 0.08), (-0.20, 0.38, 0.12), (0.52, -0.38, 0.13)), 14)


def timber_stack(seed=15):
    """Sawn beams, stacked on battens to dry, and the trestle they were sawn on."""
    rnd = random.Random(seed); side, cut = [paint(h, kind="leather", grain=0.85) for h in (0x84704e, 0x957f5a, 0x766344)], paint(0xa89066, kind="leather", grain=0.4); long = 0.94
    for row, n in enumerate((5, 5, 4, 3)):
        z = 0.075 + 0.125 * row; [box((0.05, 0.60, 0.022), (-0.18 + a, 0.10, z - 0.058), side[2], 0.003) for a in (-0.30, 0.30)]
        for i in range(n): y = 0.10 + (i - (n - 1) / 2) * 0.122; l = long * rnd.uniform(0.92, 1.05); x = -0.18 + rnd.uniform(-0.05, 0.05); t = rnd.uniform(-1.5, 1.5); box((l, 0.105, 0.095), (x, y, z), rnd.choice(side), 0.006, (0, 0, t)); [box((0.004, 0.095, 0.085), (x + k * (l / 2 + 0.001), y + k * l / 2 * math.radians(t), z), cut, 0.001, (0, 0, t)) for k in (-1, 1)]
    from houses import beam
    for x in (0.50, 0.76): [beam((x, -0.30 + k * 0.17, 0), (x, -0.30 - k * 0.08, 0.34), 0.036, side[2]) for k in (-1, 1)]
    beam((0.44, -0.30, 0.25), (0.82, -0.30, 0.25), 0.05, side[0]); patch(0.55, 0.5, (0xa58c60, 0x8f7850, 0x7a6646), 4, 240, 0.014, shape=lambda x, y: (x + 0.55, y - 0.36)); grass_round(((-0.5, -0.15, 0.10), (-0.1, -0.18, 0.10), (0.25, -0.12, 0.10), (0.76, -0.30, 0.08)), seed)


def tuns(wood=WOOD, cloth=SACK):
    """Two great barrels, sacks leaned against them, and a basket of apples."""
    from houses import barrel
    m = [paint(h, kind="leather", grain=0.8) for h in wood]; iron, stuff = paint(0x3a3634, metal=True, rough=0.6), [paint(h) for h in cloth]; barrel(-0.34, 0.16, 0.205, m[0], iron); barrel(0.10, 0.20, 0.190, m[2], iron); barrel(0.47, 0.08, 0.135, m[1], iron)
    sack(-0.12, -0.20, 0.34, stuff[0], 21); sack(-0.55, -0.18, 0.28, stuff[2], 22); sack(0.62, -0.24, 0.27, stuff[1], 24, lying=True); lathe([(0.10, 0), (0.135, 0.06), (0.15, 0.13), (0.158, 0.135), (0.150, 0.145), (0.13, 0.11), (0, 0.10)], paint(0x8a7146, kind="leather", grain=0.9), 30, (0.24, -0.33, 0), raw=True); rnd = random.Random(5)
    for i in range(17): q, r = i * 2.4, 0.028 * math.sqrt(i); ball((0.24 + r * math.cos(q), -0.33 + r * math.sin(q), 0.135 + 0.028 * (i < 7)), (0.027, 0.027, 0.025), paint(rnd.choice((0x7a3a26, 0x8a6a34, 0x6f3322)), rough=0.5))
    grass_round(((-0.34, 0.16, 0.22), (0.47, 0.08, 0.16), (-0.12, -0.20, 0.2), (-0.55, -0.18, 0.17), (0.24, -0.33, 0.16)), 25)


# ---------------------------------------------------------------- crops and trenches, which join to the left and right

STRAW = (0xa08350, 0xae9260, 0x8a6f42)


def beyond(x, y):
    """How far a place lies outside a field, across and backwards, below zero inside. The border winds, and the same way on opposite sides, so that fields interlock and never show the tiles."""
    return np.abs(x - 0.095 * np.sin(2 * math.pi * y / DEPTH + 1) - 0.045 * np.sin(6 * math.pi * y / DEPTH)) - TILE / 2, np.abs(y - 0.120 * np.sin(2 * math.pi * x / TILE + 0.5) - 0.055 * np.sin(6 * math.pi * x / TILE)) - DEPTH / 2


def field(tall, count, seed, front=False, stray=0.16, left=0.08):
    """Where the stalks of a field stand: in rows, dense up to the border, and a few astray beyond it, shorter. They stand `left` of it, as their heads hang to the right. `front` is only the quarter nearest the camera."""
    rnd = np.random.default_rng(seed); far = 0.17; y = rnd.uniform(-DEPTH / 2 - far, DEPTH / 2 + far, count); row = DEPTH / 19; y = np.round(y / row) * row + rnd.normal(0, 0.022, count); x = rnd.uniform(-TILE / 2 - far, TILE / 2 + far, count); a_, b_ = beyond(x + left, y); loose = np.random.default_rng(seed + 77).uniform(0, 1.1, count); x = x + np.sign(x) * np.maximum(a_, 0) * loose; y = y + np.sign(y) * np.maximum(b_, 0) * loose * (y > 0); stray = min(1, stray * 1.7); out = np.maximum(a_, b_); bite = y + DEPTH / 2 - 0.15 - 0.10 * np.sin(5 * x + 1) - 0.07 * np.sin(13 * x) - 0.05 * np.sin(29 * x)  # the near side is bitten into: a field in front hides that. Those astray stand further out, so a field has no straight edge
    size = rnd.normal(1, 0.07, count) * (1 - 0.30 * (out > 0) * rnd.random(count)) * np.clip(1 + 1.6 * np.minimum(bite - 0.12 * rnd.random(count), 0), 0.45, 1); n = np.arange(count)
    k = (rnd.random(count) < 1 + 4.5 * np.minimum(bite, 0)) & ((out < 0) | (rnd.random(count) < stray * (1 - out / far))) & ((y < -DEPTH / 4) | (not front)); return x[k], y[k], size[k] * tall, n[k]


def leaning(x, y, seed, most=0.55):
    """Stalks at the edge of a field lean out of it, each as it likes."""
    a, b = beyond(x, y); b = np.where(y < 0, b + 0.16, b); u = np.clip(np.maximum(a, b) / 0.10 + 0.6, 0, 1) * np.random.default_rng(seed).uniform(0, most, len(x)) ** 1.5; return np.stack([np.where(a > b, np.sign(x), 0) * u, np.where(a > b, 0, np.sign(y)) * u], 1)


def wheat(front=False, hexes=STRAW, tall=0.80, count=3600, seed=7, ears=None, big=1.0, weeds=None):
    """Ripe corn as high as a man's chest, each ear bent by its weight. The stalks lean a little to the left and the ears hang to the right, so that these are above the roots: otherwise bare stalks would show as a stripe on the left of every tile. `ears` colours those apart from the stalks, `big` is their size, `weeds` are flowers between them: colours and a number."""
    x, y, l, n = field(tall, count, seed, front, 0.40, 0); rnd = np.random.default_rng(seed + 1); lean, bend, shade = rnd.normal((-(0.06 + 0.03 * big) / tall, -0.02), 0.045, (count, 2))[n], rnd.uniform(0.02, 0.10, count)[n], rnd.integers(3, size=count)[n]; lean = lean + leaning(x, y, seed, 0.30); t = np.linspace(0, 1, 6)[None, :]
    X = x[:, None] + lean[:, :1] * t * l[:, None] + bend[:, None] * t ** 4; Y = y[:, None] + lean[:, 1:] * t * l[:, None]; Z = l[:, None] * (t * 0.86); S = np.stack([X, Y, Z], -1)
    for c in range(3): strands_object(S[shade == c], hair_paint(hexes[c], tips=1.1), 0.0052)
    # The ears: grains in two rows with whiskers
    tip = S[:, -1]; d = np.stack([0.30 + 4 * bend, 0 * bend + lean[:, 1], 0.9 - 3 * bend], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); V_, F, C = [], [], []; side = np.array((0.62, -0.62, 0.48)); long, wide = 0.115 * big, 0.017 * big
    grain = np.array([(0, 0), (-1, 0.12), (-0.55, 0.3), (-1, 0.42), (-0.5, 0.6), (-0.8, 0.72), (0, 1), (0.8, 0.72), (0.5, 0.6), (1, 0.42), (0.55, 0.3), (1, 0.12)]); base = np.array([hue(h) for h in ears or hexes])
    for turn in (np.array((1.0, 0, 0)), np.array((0, 0.75, 0.6))):
        P = tip[:, None] + d[:, None] * (grain[:, 1:] * long)[None] + (turn - d * (d @ turn)[:, None])[:, None] * (grain[:, :1] * wide)[None]; k = len(V_); V_.append(P.reshape(-1, 3)); a = np.arange(len(P))[:, None] * 12 + k * len(P) * 12; F += [a + f for f in ((0, 1, 2, 11), (2, 3, 4, 10), (4, 5, 6, 8), (2, 10, 11, 11), (4, 8, 9, 10), (6, 7, 8, 8))]; C.append(np.repeat(base[shade] * rnd.uniform(0.85, 1.2, count)[n][:, None], 12, 0))
    F = np.concatenate(F); V_ = np.concatenate(V_); solid(V_, np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]][F[:, 2] != F[:, 3]]]), tint_paint(0.75), tint=np.concatenate(C)); k = np.repeat(np.arange(len(tip)), 3); q = np.random.default_rng(seed + 2).normal(0, 0.18, (len(k), 3)); u = np.linspace(0.25, 1.6, 4)[None, :, None]; strands_object(tip[k][:, None] + (d[k] + q)[:, None] * u * long, hair_paint((ears or hexes)[1], tips=1.2), 0.0022)
    if weeds: X, Y, l, n = field(tall * 0.98, weeds[1], seed + 5, front); bloom(X, Y, l, weeds[0], 0.030, seed)
    if not front: soil()


def bloom(x, y, z, hexes, size, seed, petals=5, heart=0x1d1712, up=(0, -0.45, 0.9)):
    """Flower heads at these places, turned a little towards the camera."""
    rnd = np.random.default_rng(seed); n = len(x); k = 2 * petals; c = np.stack([x, y, z], 1); N = np.array(up) + rnd.normal(0, 0.16, (n, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); u = np.cross(N, (0, 1.0, 0.2)); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(N, u); q = np.linspace(0, 2 * math.pi, k, endpoint=False)[None] + rnd.uniform(0, 6, (n, 1)); r = np.where(np.arange(k) % 2, 1.0, 0.62)[None] * size * rnd.uniform(0.85, 1.15, (n, 1))
    P = np.concatenate([c[:, None], c[:, None] + (np.cos(q) * r)[..., None] * u[:, None] + (np.sin(q) * r)[..., None] * w[:, None] + N[:, None] * size * 0.25], 1).reshape(-1, 3); i = np.arange(n)[:, None] * (k + 1); C = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=n)] * rnd.uniform(0.8, 1.15, (n, 1)); C = np.repeat(C[:, None], k + 1, 1); C[:, 0] *= 0.6
    solid(P, np.concatenate([i + (0, 1 + j, 1 + (j + 1) % k) for j in range(k)]), tint_paint(0.8), tint=np.clip(C.reshape(-1, 3), 0, 1)); m = 8; a = np.linspace(0, 2 * math.pi, m, endpoint=False); h = size * 0.42; H = (c + N * size * 0.16)[:, None] + h * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None]); solid(np.concatenate([(c + N * size * 0.30)[:, None], H], 1).reshape(-1, 3), np.concatenate([np.arange(n)[:, None] * (m + 1) + (0, 1 + j, 1 + (j + 1) % m) for j in range(m)]), paint(heart))


def soil(hexes=(0x4d3b24, 0x5e4a2d), high=0.02, near=0.15):
    """Bare earth in furrows under a crop, up to its winding border. On the side nearest the camera it ends `near` earlier, in grass: a field in front covers that."""
    n, m, more = 120, 190, 0.26; X, Y = np.meshgrid(np.linspace(-TILE / 2 - more, TILE / 2 + more, n), np.linspace(-DEPTH / 2 - more, DEPTH / 2 + more, m)); A, B = beyond(X, Y); edge = np.maximum(A, B + near * (Y < 0)) - 0.020 - 0.022 * np.sin(Y * 23 + 5 * X) - 0.016 * np.sin(X * 41 + 9 * Y); Z = high * (0.6 + 0.4 * np.cos(2 * math.pi * Y / (DEPTH / 19))) - 0.8 * np.clip(edge, 0, 1); a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([a, a + 1, a + n + 1, a + n], 1); k = np.random.default_rng(3).uniform(0, 1, (m, n))[..., None]; C = hue(hexes[0]) * (1 - k) + hue(hexes[1]) * k; solid(np.stack([X, Y, Z], -1).reshape(-1, 3), F, tint_paint(0.95), tint=C.reshape(-1, 3))
    if near: g = np.random.default_rng(6); x = g.uniform(-TILE / 2, TILE / 2, 230); blades(np.column_stack([x, -DEPTH / 2 + near + g.normal(-0.03, 0.05, 230), np.arange(230), g.uniform(0.5, 1.3, 230), g.integers(3, size=230)]), GRASS, 0.10, seed=6)


def stubble(hexes=(0x8a7038, 0x6e572c, 0x463826), seed=8):
    """What is left when a field was trampled and burnt."""
    x, y, l, n = field(0.09, 2600, seed, stray=0.5); soil((0x40321f, 0x54432a), near=0); g = np.random.default_rng(seed + 4); u, v = g.uniform(-1, 1, (2, 16000)) * np.array(((TILE / 2 + 0.30,), (DEPTH / 2 + 0.34,))); far = np.maximum(*beyond(u, v)); keep = np.flatnonzero((far > 0) & (g.random(16000) < 0.25 * np.clip(1 - (far - 0.06 * np.sin(5 * u + 2 * v)) / 0.24, 0, 1) ** 2))[:3000]; patch(1, 1, (0x40321f, 0x54432a, 0x4a3a25), seed, len(keep) * 2, 0.020, 0.004, shape=lambda x, y: (np.resize(u[keep], len(x)), np.resize(v[keep], len(x))))  # burnt crumbs scatter into the grass
    rnd = np.random.default_rng(seed); burnt = (np.sin(4 * math.pi * x / TILE + 3 * np.sin(2 * math.pi * y / DEPTH)) + np.sin(6 * math.pi * y / DEPTH + 0.5) + np.random.default_rng(2).normal(0, 0.8, len(x)) > 1.2).astype(int) * 2; shade = np.where(burnt, 2, rnd.integers(2, size=2600)[n]); lean = rnd.normal(0, 0.03, (2600, 2))[n]; t = np.linspace(0, 1, 4)[None, :, None]; P = np.stack([x, y, 0 * x], 1); T_ = P + np.column_stack([lean, l * np.where(burnt, 0.6, 1)])
    for c in range(3): strands_object((P[:, None] * (1 - t) + T_[:, None] * t)[shade == c], hair_paint(hexes[c]), 0.0055)
    flat = rnd.random(2600)[n] < 0.35; a = rnd.uniform(0, math.pi, 2600)[n]; d = np.stack([np.cos(a), np.sin(a), 0.0 * a], 1) * (0.16 * rnd.uniform(0.5, 1.2, 2600)[n])[:, None]; Q = P + (0, 0, 0.035)
    for c in range(2): strands_object((Q[:, None] + d[:, None] * (t - 0.5))[flat & (shade == c)], hair_paint(hexes[c]), 0.0050)


EARTH = (0x4a3824, 0x5f4a30, 0x6f5a3c)


def trench(front=False, earth=EARTH, wood=WOOD, seed=9):
    """A ditch across the tile, really dug: its floor lies below the ground, boards hold its far side, and the earth from it is heaped along both edges."""
    if "end" in own: return trench_end(earth, own.pop("end"), seed)
    rnd = np.random.default_rng(seed); r = random.Random(seed); T_ = TILE / 2; near, far, deep = -0.50, 0.42, 0.44; own["pit"] = (near, far); n = 100; U = np.linspace(-T_ - 0.2, T_ + 0.2, n); a, b, c = (hue(h) for h in earth)
    def sheet_(V, at, dark=1.0, keep=None):  # a strip of earth along the ditch; at(X, V) gives y and z
        X, V = np.meshgrid(U, V); w = 2 * math.pi * X / TILE; clod = sum(np.sin(k * w + rnd.uniform(0, 6) + V * q) * 0.010 for k, q in ((7, 23), (11, -31), (17, 41), (5, -17))); Y, Z = at(w, V, clod); k = np.clip(0.45 + 9 * clod + rnd.normal(0, 0.12, V.shape), 0, 1)[..., None]; C = np.where(k < 0.5, a + (b - a) * 2 * k, b + (c - b) * (2 * k - 1)) * dark
        q = (np.arange(len(V) - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([q, q + 1, q + n + 1, q + n], 1); F = F[(Z.ravel()[F] > -0.005).any(1)] if keep else F; solid(np.stack([X, Y, Z], -1).reshape(-1, 3), F, tint_paint(0.95), tint=C.reshape(-1, 3))
    def heap(low, top, high, end):  # it rises from the grass at `low` and falls into the ditch at `end`
        def at(w, V, clod): ragged = 0.035 * np.sin(2 * w + 1) + 0.025 * np.sin(5 * w); Y = low + ragged + (end - low - ragged) * V; t = np.clip(np.where(V < top, V / top, (1 - V) / (1 - top)), 0, 1); s = t * t * (3 - 2 * t); return Y, high * (0.85 + 0.15 * np.sin(3 * w + 2)) * s + clod * s * 1.6 - 0.012 * (V <= 0)
        return at
    sheet_(np.linspace(0, 1, 60), heap(-0.97, 0.62, 0.24, near + 0.02), keep=True); x = rnd.uniform(-T_, T_, 160)
    if not front:
        sheet_(np.linspace(0, 1, 30), heap(0.73, 0.55, 0.11, far), keep=True); sheet_(np.linspace(near - 0.02, far, 40), lambda w, V, clod: (V, -deep + 1.2 * clod), 0.30)
        from homes import many  # which needs this file
        dim = lambda f: [sum(int((h >> k & 255) * f) << k for k in (16, 8, 0)) for h in wood]; tall = deep / 3 - 0.006
        for v, f in enumerate((0.9, 0.5, 0.26)):  # darker the deeper; what lies behind the joints is darkest
            z = 0.03 - deep / 3 * (v + 0.5); x_ = [((i % 4 - 1.5) * TILE / 4 + (i // 4) * TILE) for i in range(-1, 5)]
            many([(x, far - 0.015, z) for x in x_], (TILE / 4 - 0.006, 0.03, tall), dim(f), seed=v, kind="leather", grain=0.8); many([(i * TILE / 2 + TILE / 4, far - 0.05, z) for i in range(-2, 3)], (0.06, 0.05, tall), dim(f * 0.9)[1:2], seed=v, kind="leather", grain=0.8)
        box((TILE * 1.4, 0.01, deep), (0, far + 0.012, 0.02 - deep / 2), paint(0x0c0806), 0); many([(0, 0.12 + 0.105 * v, 0.03 - deep) for v in range(3)], (TILE * 1.4, 0.09, 0.02), dim(0.36), seed=4, kind="leather", grain=0.8)  # boards to walk on
    y = np.where(rnd.random(160) < 0.5, -0.97, -0.97 if front else 0.74) + rnd.normal(0, 0.03, 160); s, g = rnd.uniform(0.5, 1.2, 160), rnd.integers(3, size=160); i = np.arange(160); blades(np.concatenate([np.stack([x + k * TILE, y, i, s, g], 1) for k in (-1, 0, 1)]), GRASS, 0.10, seed=seed)


# Where earth slides out of a trench: the side it is on, how far towards the back most of it lies, and how far that runs out. A trench of one tile shows hardly any.
ENDS = {"trench-left": ((-1, 0.30, 0.34),), "trench-left-2": ((-1, -0.62, 0.24),), "trench-right": ((1, -0.55, 0.36),), "trench-right-2": ((1, 0.36, 0.27),),
        "trench-short": ((-1, -0.55, 0.09), (1, 0.30, 0.13)), "trench-short-2": ((-1, 0.35, 0.14), (1, -0.60, 0.07))}


def trench_end(earth, name, seed=9):
    """The open end of a trench: earth that slid down into it and ran out into the grass, more on one side than on the other."""
    near, far, deep = -0.48, 0.42, 0.44; own["pit"] = (near, far); a, b, c = (hue(h) for h in earth); smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); rnd = np.random.default_rng(seed + 7 * list(ENDS).index(name))
    for k, where, runs in ENDS[name]:
        X, Y = np.meshgrid(np.linspace(-0.36, 0.52, 150), np.linspace(-1.02, 0.84, 260)); w = rnd.uniform(0, 6, 9); n = X.shape[1]
        clod = sum(np.sin(p * X + q * Y + f) * np.sin(0.7 * q * X - p * 0.6 * Y + 2 * f) * z for p, q, z, f in ((13, 9, 0.016, w[0]), (23, -19, 0.013, w[1]), (41, 31, 0.010, w[2]), (67, -53, 0.006, w[3])))
        wave = 0.5 + 0.22 * np.sin(6 * Y + w[4]) + 0.17 * np.sin(13 * Y + w[5]) + 0.11 * np.sin(29 * Y + w[6]); round_ = np.sqrt(smooth((Y + 0.97) / 0.30) * smooth((0.77 - Y) / 0.24))
        out = (0.03 + 0.10 * wave * min(1, runs / 0.2) + runs * (0.75 + 0.5 * wave) * np.exp(-((Y - where) / 0.34) ** 2)) * round_ + 1e-3
        up = lambda low, top, end, high: high * smooth(np.where((Y - low) / (end - low) < top, (Y - low) / (end - low) / top, (1 - (Y - low) / (end - low)) / (1 - top))); ridge = up(-0.95, 0.62, near, 0.17) + up(0.76, 0.55, far, 0.08); mid = smooth((Y - near + 0.07) / 0.10) * smooth((far + 0.05 - Y) / 0.08)
        t = np.clip(X / out, 0, 1); Z = np.where(X > 0, (ridge + 0.055 * mid) * (1 - t) * (1 + 0.5 * t) + 0.6 * clod * (1 - t) ** 0.5 * round_, ridge + mid * (0.055 - 0.52 * smooth((-X - 0.05 * wave) / 0.27)) + 0.8 * clod)
        keep = np.where(X > 0, X < out, np.where(mid > 0.5, Z > -deep, X > -0.03 - 0.10 * wave)); m = np.clip(0.42 + 14 * clod + rnd.normal(0, 0.13, X.shape), 0, 1)[..., None]
        C = np.where(m < 0.5, a + (b - a) * 2 * m, b + (c - b) * (2 * m - 1)) * np.clip(1 + 1.7 * np.minimum(Z, 0), 0.28, 1)[..., None]; q = (np.arange(len(X) - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([q, q + 1, q + n + 1, q + n], 1); F = F[keep.ravel()[F].all(1)]
        solid(np.stack([k * (TILE / 2 + X), Y, Z + 0.004], -1).reshape(-1, 3), F if k > 0 else F[:, ::-1], tint_paint(0.95), tint=C.reshape(-1, 3))
        at = lambda y: int(np.argmin(np.abs(Y[:, 0] - y)))
        for i in range(16 if runs > 0.2 else 7):  # crumbs and a few stones at the edge of it
            y = np.clip(rnd.normal(where, 0.30), -0.88, 0.66); x = out[at(y), 0] * rnd.uniform(0.35, 1.2); s = 0.018 + 0.035 * rnd.random() ** 2; boulder((k * (TILE / 2 + x), y, s * 0.3), s * (1.7 if i % 6 == 0 else 1), i + seed, paint(0x8d8778 if i % 6 == 0 else earth[i % 3], rough=1.0), 0.8)
        y = rnd.uniform(-0.95, 0.74, 70 if runs > 0.2 else 40); x = np.array([out[at(v), 0] for v in y]) * rnd.uniform(0.82, 1.10, len(y)); blades(np.column_stack([k * (TILE / 2 + x), y, np.arange(len(y)), rnd.uniform(0.6, 1.3, len(y)), rnd.integers(3, size=len(y))]), GRASS, 0.11, seed=seed)


# ---------------------------------------------------------------- small flat things that break up the grass

def patch(wide, deep, hexes, seed, count=2600, crumb=0.030, z=0.004, shape=None):
    """Bare ground: crumbs that lie close in the middle and thin out towards the edge, so it has none."""
    rnd = np.random.default_rng(seed); q, r = rnd.uniform(0, 6.283, count), np.abs(rnd.normal(0, 0.42, count)); r = r * (1 + 0.22 * np.sin(3 * q + seed) + 0.12 * np.sin(5 * q)); k = r < 1.05; q, r = q[k], r[k]; n = len(q); x, y = np.cos(q) * r * wide / 2, np.sin(q) * r * deep / 2
    if shape: x, y = shape(x, y)
    a = np.linspace(0, 6.283, 7)[:-1]; s = crumb * rnd.uniform(0.5, 1.4, n) * (1.25 - 0.75 * r); R_ = rnd.uniform(0.7, 1.3, (n, 6)) * s[:, None]; P = np.stack([x[:, None] + np.cos(a) * R_, y[:, None] + np.sin(a) * R_ * STRETCH * 0.8, z + 0 * R_ + (np.arange(n) % 600)[:, None] * 0.00002], -1).reshape(-1, 3); i = np.arange(n)[:, None] * 6
    C = np.array([hue(h) for h in hexes])[rnd.integers(len(hexes), size=n)] * rnd.uniform(0.85, 1.15, (n, 1)); solid(P, np.concatenate([i + (0, 1, 2, 3), i + (0, 3, 4, 5)]), tint_paint(0.95), tint=np.repeat(C, 6, 0))


def cluster(count, wide, deep, seed, hexes, length, middle=0.0, thick=0.006, at=0.0):
    rnd = np.random.default_rng(seed); x, y = at + rnd.normal(0, wide / 4, count), rnd.normal(middle, deep / 4, count); blades(np.stack([x, y, np.arange(count), rnd.uniform(0.5, 1.3, count), rnd.integers(len(hexes), size=count)], 1), hexes, length, seed=seed, thick=thick); return x, y


def flowers(hexes=(0xb8b19a, 0xa8925a), seed=1, count=30, stem=0.10, size=0.024, heart=0x9a7a2c):
    """A few small flowers among longer grass."""
    cluster(170, 0.62, 0.9, seed, GRASS, 0.085); rnd = np.random.default_rng(seed + 1); petal = [paint(h, rough=0.9) for h in hexes]; mid = paint(heart, rough=0.9)
    for i in range(count):
        x, y, h = rnd.normal(0, 0.15), rnd.normal(0, 0.22), stem * rnd.uniform(0.7, 1.2); c = V((x + rnd.normal(0, 0.012), y, h)); tube([V((x, y, 0)), c], [0.0035, 0.003], paint(0x54682f), seg=5, n=1); q0 = rnd.uniform(0, 6); s = size * rnd.uniform(0.8, 1.2); k = petal[i % len(petal)]
        mesh([c + V((0, 0, 0.002))] + [c + V((math.cos(q0 + j * 0.6283) * s * (1 if j % 2 else 0.55), math.sin(q0 + j * 0.6283) * s * (1 if j % 2 else 0.55), 0.004 * (j % 2))) for j in range(10)], [(0, 1 + j, 1 + (j + 1) % 10) for j in range(10)], k, smooth=False); ball(c + V((0, 0, 0.004)), 0.0055, mid)


def puddle(water=(0x3d4a48, 0x55645f), mud=(0x4b3d28, 0x57482f, 0x40341f), seed=2):
    """Rain that stayed in a hollow, with a rim of mud."""
    patch(0.74, 0.86, mud, seed, 3400); q = np.linspace(0, 2 * math.pi, 64, endpoint=False); r = 1 + 0.16 * np.sin(2 * q + 1) + 0.09 * np.sin(5 * q) + 0.05 * np.sin(9 * q + 2); rings = np.linspace(0.02, 1, 8); P = np.concatenate([np.stack([np.cos(q) * r * 0.215 * k, np.sin(q) * r * 0.25 * k, 0 * q + 0.014], 1) for k in rings]); i = (np.arange(7)[:, None] * 64 + np.arange(64)).ravel(); j = (np.arange(7)[:, None] * 64 + (np.arange(64) + 1) % 64).ravel(); shade = np.clip(0.5 + 0.35 * np.sin(P[:, 1] * 22 + 2 * np.sin(P[:, 0] * 9)) + 0.4 * P[:, 1] / 0.25, 0, 1)[:, None]; edge = np.repeat(rings, 64)[:, None] ** 6; C = (hue(water[0]) * (1 - shade) + hue(water[1]) * shade) * (1 - 0.45 * edge); solid(P, np.stack([i, j, j + 64, i + 64], 1), tint_paint(0.2), tint=C); cluster(40, 0.7, 0.9, seed + 3, GRASS, 0.09)


def bare_earth(hexes=(0x5a4930, 0x665338, 0x4f3f29), seed=3, pebbles=(0x857d6d, 0x736b5c)):
    patch(0.76, 0.95, hexes, seed, 3600)
    for i in range(8): r = random.Random(seed * 50 + i); rock((r.uniform(-0.26, 0.26), r.uniform(-0.30, 0.30), 0.006), r.uniform(0.010, 0.024), i + seed, pebbles[i % 2])


def pebbles(hexes=(0x857d6d, 0x736b5c, 0x958c7a), seed=4, count=17):
    rnd = np.random.default_rng(seed); cluster(60, 0.6, 0.8, seed, GRASS, 0.075)
    for i in range(count): rock((rnd.normal(0, 0.15), rnd.normal(0, 0.20), 0.008), 0.016 + 0.036 * rnd.random() ** 2.5, i + seed, hexes[i % len(hexes)])


def fallen_branch(bark=0x574636, seed=5, leaf=None):
    """A bough that the wind took down."""
    m = paint(bark, kind="leather", grain=0.7); line = [V((-0.33, 0.10, 0.03)), V((-0.08, 0.02, 0.045)), V((0.14, 0.05, 0.04)), V((0.34, -0.10, 0.03))]; tube(line, [0.030, 0.026, 0.019, 0.007], m, seg=10)
    for (x, y), (u, v), r in (((-0.08, 0.02), (0.05, -0.24), 0.014), ((0.10, 0.05), (0.27, 0.24), 0.012), ((-0.20, 0.06), (-0.12, 0.26), 0.010), ((0.20, 0.02), (0.31, -0.24), 0.008)): tube([V((x, y, 0.04)), V(((x + u) / 2 + 0.02, (y + v) / 2, 0.06)), V((u, v, 0.02))], [r, r * 0.7, r * 0.3], m, seg=8)
    if leaf: rnd = np.random.default_rng(seed); P = np.stack([rnd.normal(0.2, 0.11, 60), rnd.normal(0.02, 0.15, 60), rnd.uniform(0.01, 0.05, 60)], 1); leafy(P, np.tile((0, 0, 1.0), (60, 1)), 0.022, leaf, seed)
    cluster(80, 0.7, 0.6, seed, GRASS, 0.075)


def dry_grass(hexes=(0x8a8048, 0x9a8c55, 0x757040), seed=6, length=0.17):
    for i, (x, y) in enumerate(((-0.16, 0.12), (0.14, 0.02), (-0.04, -0.20))): cluster(85, 0.16, 0.16, seed + i, hexes, length * (1 - 0.12 * i), y, 0.0055, x)


def ruts(hexes=(0x57462e, 0x4a3b26, 0x625038), seed=7):
    """Two tracks that a cart left when the ground was wet."""
    for s in (-1, 1): patch(0.78, 0.17, hexes, seed + s, 1500, 0.020, shape=lambda x, y, s=s: (x, y + s * 0.21 + 0.03 * np.sin(x * 6)))
    cluster(70, 0.7, 0.3, seed, GRASS, 0.08)


def old_bones(hex=0x9c9379, seed=8):
    """What is left of a cow: ribs, a backbone and the skull."""
    m = paint(hex, kind="bone", rough=0.85); tube([V((-0.24, 0.02, 0.022)), V((0.02, 0.06, 0.03)), V((0.22, 0.03, 0.02))], [0.013, 0.015, 0.012], m, seg=8)
    for i in range(6): x = -0.18 + 0.065 * i; l = 0.17 - 0.012 * abs(i - 2); tube([V((x, 0.045, 0.03)), V((x + 0.02, 0.045 - l * 0.55, 0.075)), V((x + 0.045, 0.045 - l * 1.25, 0.012))], [0.0085, 0.0075, 0.005], m, seg=7)
    x, y = 0.30, -0.10; tube([V((x, y, 0.045)), V((x + 0.02, y - 0.09, 0.035)), V((x + 0.03, y - 0.17, 0.022))], [(0.050, 0.034), (0.036, 0.028), (0.020, 0.016)], m, seg=14); [tube([V((x + s * 0.03, y + 0.02, 0.055)), V((x + s * 0.085, y + 0.03, 0.07)), V((x + s * 0.105, y - 0.015, 0.085))], [0.013, 0.010, 0.002], paint(0x6d604a, kind="bone"), seg=8) for s in (-1, 1)]; [ball((x + 0.012 + s * 0.026, y - 0.045, 0.060), 0.011, paint(0x1e1811)) for s in (-1, 1)]; cluster(90, 0.7, 0.7, seed, GRASS, 0.08)


def film_paint(hex):
    """Something thin on the ground, which shows through it: as dense as the colour of the mesh says."""
    t = Nodes("film"); t.out.inputs["Base Color"].default_value = rgb(hex); t.out.inputs["Roughness"].default_value = 0.8; t.link(t.stored("tint")[2], t.out.inputs["Alpha"]); return t.m


def glow_paint(strength):
    """The mesh's own colours, with a little light in them."""
    t = Nodes("glow"); c = t.stored("tint")[0]; t.link(c, t.out.inputs["Base Color"]); t.link(c, t.out.inputs["Emission Color"]); t.out.inputs["Emission Strength"].default_value = strength; t.out.inputs["Roughness"].default_value = 0.45; return t.m


def toadstool(x, y, high, wide, hexes, r, mat):
    """One mushroom with a broad cap that leans a little towards the camera: darker in the middle, streaked, with a pale rim and scales."""
    from homes import skin, many
    m = 40; P = np.array([(0.34, 0.0), (0.24, 0.25), (0.20, 0.72), (0.60, 0.70), (0.93, 0.66), (1.0, 0.70), (0.985, 0.76), (0.92, 0.82), (0.80, 0.885), (0.62, 0.94), (0.40, 0.975), (0.18, 0.995), (0.0, 1.0)]); q = np.linspace(0, 2 * math.pi, m + 1); a = r.uniform(0, 6.283, 4); wave = 1 + 0.045 * np.sin(3 * q + a[0]) + 0.03 * np.sin(5 * q + a[1])
    R_ = P[:, :1] * wide * np.where(P[:, 1:] < 0.3, 1, wave); rise = max(0.0, high - wide * 0.55); z = np.where(P[:, 1] < 0.66, P[:, 1] / 0.66 * rise, rise + (P[:, 1] - 0.66) / 0.34 * (high - rise))[:, None]; X, Y = R_ * np.cos(q), R_ * np.sin(q); top = P[:, 1:] >= 0.66; tx, ty = r.normal(0, 0.16), r.normal(0.20, 0.10); Z = z + top * (X * tx + Y * ty)
    dark, light = hue(hexes[0]), hue(hexes[1]); k = np.clip(P[:, :1] * 1.05 + 0.10 * np.sin(17 * q + a[2]) * np.sin(6 * P[:, :1] + a[3]) + 0.05 * np.sin(31 * q), 0, 1); C = blend(np.broadcast_to(dark, (*k.shape, 3)), light, k ** 1.4); C[5:7] = np.clip(light * 1.35, 0, 1); C[:3] = hue(0x9a8e76); C[2] *= 0.6; C[3:5] = hue(0x4f4436)
    skin(x + X, y + Y + 0.0, np.maximum(Z, 0), C, mat)
    if wide > 0.085: n = int(r.integers(4, 9)); b, g = r.uniform(0, 6.283, n), np.sqrt(r.uniform(0.02, 0.62, n)); h = np.interp(-g, -P[5:, 0], z[:, 0][5:]); many(np.column_stack([x + g * wide * np.cos(b), y + g * wide * np.sin(b), h + g * wide * (np.cos(b) * tx + np.sin(b) * ty) + 0.002]), np.column_stack([r.uniform(0.012, 0.030, n), r.uniform(0.012, 0.028, n), np.full(n, 0.012)]) * wide / 0.16, (0x8d826a, 0x786d57), turn=np.column_stack([np.zeros((n, 2)), r.uniform(0, 180, n)]), seed=int(1e3 * wide), bevel=0.004)


def spore_bed(seed=1):
    """What the sporelings leave behind on any ground: clumps of mushrooms, the large ones out where no soldier stands, and round them a damp film of fine threads that lets the ground show and thins out over the next tiles. Beds side by side grow into one; each of the four has others."""
    from homes import skin; from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(840 + seed); a = r.uniform(0, 6.283, 6); edge = lambda q: 1 + 0.12 * np.sin(2 * q + a[0]) + 0.09 * np.sin(3 * q + a[1]) + 0.06 * np.sin(5 * q + a[2])  # places are in tiles: v is as long as u on the screen
    RED, VIOLET, CREAM, OCHRE = (0x37180f, 0x613424), (0x2a2034, 0x55455f), (0x685b41, 0x968a6c), (0x4c3315, 0x7e6233); BIG, SOME, FEW, TINY = (0.215, 0.165, 0.125, 0.11, 0.085, 0.07, 0.05, 0.045), (0.15, 0.115, 0.10, 0.075, 0.06, 0.045), (0.105, 0.08, 0.06, 0.045), (0.05, 0.04, 0.035)
    clumps = [((-0.34, 0.27, BIG, RED, 0), (0.36, -0.30, SOME, CREAM, 1), (0.40, 0.33, FEW, RED, 0), (-0.34, -0.36, TINY, CREAM, 1)),
              ((0.35, 0.25, BIG, VIOLET, 1), (-0.36, -0.33, SOME, OCHRE, 0), (-0.40, 0.30, TINY, VIOLET, 1)),
              ((0.38, -0.27, BIG, OCHRE, 0), (-0.38, 0.12, SOME, CREAM, 1), (0.22, 0.42, FEW, VIOLET, 1), (-0.18, -0.42, TINY, OCHRE, 0)),
              [(0.42 * math.cos(q), 0.40 * math.sin(q), L, c, c is VIOLET) for q, L, c in zip(np.arange(7) * 0.8976 + 0.35, ((0.15, 0.07), (0.10, 0.06, 0.045), (0.185, 0.09, 0.05), (0.12, 0.055), (0.095, 0.075, 0.04), (0.17, 0.10, 0.06), (0.11, 0.05)), (RED, OCHRE, RED, VIOLET, OCHRE, RED, OCHRE))]][seed - 1]
    plain, lit = tint_paint(0.45), glow_paint(0.22); S = []
    for u, v, sizes, hexes, glow in clumps:
        own_ = []
        for w in sizes:  # each as near to the middle of its clump as the others let it
            for i in range(400):
                q, d = r.uniform(0, 6.283), 0.0015 * i; x, y = u * TILE + d * math.cos(q), v * DEPTH + 1.35 * d * math.sin(q)
                if all(math.hypot(x - b, (y - c) / 1.35) > 0.80 * (w + e) for b, c, e in own_): break
            w *= r.uniform(0.92, 1.08); own_.append((x, y, w)); high = min(0.33, w * r.uniform(1.25, 1.75) + 0.02); toadstool(x, y, high, w, hexes, r, lit if glow else plain); S.append((x, y, high, w))
    for i in range(5): q, d = r.uniform(0, 6.283), r.uniform(0.05, 0.24); w = r.uniform(0.026, 0.04); x, y = d * math.cos(q) * TILE, d * math.sin(q) * DEPTH; toadstool(x, y, 1.5 * w, w, clumps[i % len(clumps)][3], r, plain); S.append((x, y, 1.5 * w, w))
    S = np.array(S); n = 300; u, v = np.meshgrid(np.linspace(-0.88, 0.88, n), np.linspace(-0.88, 0.88, n)); d = np.hypot(u, v) / (0.80 * edge(np.arctan2(v, u))); fade = np.clip(1 - d, 0, 1); fade = np.clip(fade * 1.6, 0, 1); fade = fade * fade * (3 - 2 * fade)
    near = np.max([np.exp(-(np.hypot(u - x / TILE, v - y / DEPTH) / (0.05 + 1.0 * w)) ** 2) for x, y, _, w in S], 0); near = gaussian_filter(near, 4); veil = lambda size: (lambda g: np.exp(-(g / g.std() / 0.22) ** 2))(gaussian_filter(r.normal(0, 1, (n, n)), size)); web = np.maximum(veil(3.0), 0.8 * veil(6.0)); blot = gaussian_filter(r.normal(0, 1, (n, n)), 9); blot = np.clip(0.75 + 0.25 * blot / blot.std(), 0.2, 1.2)
    grey = lambda A: np.repeat(np.clip(A, 0, 0.95)[..., None], 3, 2); X, Y = u * TILE, v * DEPTH; skin(X, Y, 0 * u + 0.003, grey(fade * blot * (0.26 + 0.42 * near)), film_paint(0x1c1713), d < 1); skin(X, Y, 0 * u + 0.006, grey(fade * blot * (0.10 + 0.50 * near) * (0.25 + 0.75 * web)), film_paint(0x77725f), d < 1)
    L = []
    def thread(x, y, q, long):
        m = 14; q = q + np.cumsum(r.normal(0, 0.20, m)); L.append(np.column_stack([np.clip(x + np.cumsum(np.cos(q)) * long / m, -0.88, 0.88) * TILE, np.clip(y + np.cumsum(np.sin(q)) * long / m, -0.88, 0.88) * DEPTH, np.full(m, 0.010)]))
    for x, y, _, w in S: [thread(x / TILE, y / DEPTH, r.uniform(0, 6.283), r.uniform(0.8, 1.6) * (0.06 + 1.3 * w)) for _ in range(int(10 + 130 * w))]
    for _ in range(150): q, k = r.uniform(0, 6.283), math.sqrt(r.random()) * 0.55; thread(k * math.cos(q), k * math.sin(q), q + r.normal(0, 0.9), r.uniform(0.10, 0.26))
    strands_object(np.array(L), hair_paint(0x706b59, 0.8, 1.0), 0.0030)
    f, q = np.sqrt(r.random((300, len(S)))) * S[:, 3], r.uniform(0, 6.283, (300, len(S))); disc = lambda k, dx, dy, z: np.stack([S[:, 0] + dx * S[:, 2] + k * f * np.cos(q), S[:, 1] + dy * S[:, 2] + k * f * np.sin(q), 0 * f + z], -1).reshape(-1, 3); own["cast"] = np.concatenate([disc(0.9, 0.20, -0.10, 0.02), disc(1.0, 0, 0, S[:, 2] * 0.8)])
