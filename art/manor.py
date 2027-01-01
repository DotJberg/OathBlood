"""The second eight of the vampires: the household, its pets, its music, its lamps, its bats and its lady."""
from vampires import *
from rig import Crewed, Biped
from mounts import WOLF, blanket, straps, hunt, skin_points
from engines import balk, wheel, serve, oak
from beasts import animal, animal_body, animal_shape, animal_tint
from clay import egg, limb, melt, carve, mirror, sculpt
import rig as rig_
from mane import comb
from kit import strands_object

TAU = 2 * math.pi


def ebony(): return paint(0x2c2326, kind="leather", grain=0.8, rough=0.55)
def wrought(): return paint(0x3b3b42, metal=True, rough=0.55)
def candle(at, h=0.09, r=0.014, seed=0, lit=True):
    """Wax that has run down, and a flame. Returns the candle and the fire."""
    a = V(at); wax = paint(0xe2d6b8, kind="skin"); rnd = random.Random(seed); return [tube([a, a + V((0, 0, h * 0.6)), a + V((0, 0, h))], [r * 1.15, r, r * 0.92], wax, seg=10), *[ball(a + V((math.cos(q) * r, math.sin(q) * r, h * rnd.uniform(0.2, 0.8))), (r * 0.35, r * 0.35, h * 0.16), wax) for q in (rnd.uniform(0, 6) for _ in range(3))]], [tube([a + V((0, 0, h * 1.02)), a + V((0, 0, h + r * 1.6)), a + V((r * 0.2, 0, h + r * 4.6))], [r * 0.35, r * 0.72, 0.0008], burning(0xffc860, 5.0), seg=10, n=4)] if lit else []


def goblet(k=1.0, wine=True):
    """A silver cup on a foot, wide enough for two hands, full of something dark."""
    st = silver(); out = [lathe([(0.0, -0.105), (0.040, -0.102), (0.036, -0.092), (0.010, -0.070), (0.008, -0.030), (0.015, -0.020), (0.009, -0.008), (0.022, 0.010), (0.048, 0.040), (0.054, 0.090), (0.057, 0.112), (0.053, 0.112), (0.049, 0.090), (0.0, 0.080)], st, 40)] + [ball((0.050 * math.cos(q), 0.050 * math.sin(q), 0.060), 0.0065, paint(TEAM, kind="wet")) for q in np.linspace(0, TAU, 9)[:-1]]
    return [place(o, (0, 0, 0), (0, 0, 0), k) for o in out + ([ball((0, 0, 0.096), (0.050, 0.050, 0.003), paint(0x4a0408, kind="wet"))] if wine else [])]


def cup_bearers(v):
    """Pale pages with silver goblets. What is in them does everyone good."""
    w = "abcd".index(v); f = person(ELF, (1.00, 0.80)); g = f.rig; team = paint(TEAM); black = paint(0x25222a)
    trousers(f, paint((0xb7b0a6, 0xa9a39c, 0xbdb5a8, 0xa39c94)[w]), leather(0x221d1c), r=(0.060, 0.064, 0.044), tall=4, size=0.92, crease=0.35); coat(f, team, 0.76, 0.97, 4 + w, fold=1.1, edge=silver(), flare=1.5); f.skin(["pelvis", "spine"], *belt(1.005, 0.176, 0.142, leather(0x221d1c))); buttons(f, (0.0,), (1.05, 1.36), 8)
    sleeves(f, paint((0xcfc8bb, 0xc6bfb4, 0xd4ccbd, 0xc2bab0)[w]), 1.10, skin=FACES[(1, 5, 3, 7)[w]]["skin"], grip=(1.0, 1.25)); shoulders_ = [f.skin(["chest", f"arm{s}"], rumple(tube([joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), k) for k in (-0.16, 0.06, 0.34, 0.50)], [0.092, 0.124, 0.116, 0.070], team, seg=34, n=8), (joint(f, f"arm{s}"), joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), 0.3), joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), 0.5)), 0.012, 1)) for s in "LR"]
    lined_cape(f, black, 0.62, 0.22, 3 + w, lining=paint(0x6b6670)); millstone(f)
    k = (1, 5, 3, 7)[w]; h = visage(f, k, "none", age=0.0, frown=0.1); bob(f, h, HAIR[k] if k != 5 else BLOND, w)
    wear(f, h, headgear.wool_cap(black, team) if kit.fine else lathe([(0.1, 12.4), (5.0, 12.3), (8.8, 11.2), (9.9, 9.4), (9.2, 8.2), (8.4, 7.6)], black, 64, (0.8, 1.2, 0.6), wobble=lambda q, t: 1.03 + 0.012 * math.sin(4 * q + 5 * t)), barbs([(8.6, -3.0, 10.0), (10.6, 0.5, 14.5), (11.6, 7.0, 16.6), (11.6, 13.5, 13.6), (11.2, 17.0, 9.0)], 2.2, team, (0.7, -0.2, 0.6)))
    f.on("handR", held(g, "R", goblet(1.25), 1.0)); jug = [lathe([(0.0, -0.13), (0.050, -0.128), (0.030, -0.110), (0.060, -0.060), (0.068, -0.010), (0.040, 0.060), (0.028, 0.100), (0.040, 0.135), (0.034, 0.135), (0.0, 0.10)], silver(), 36), tube([(0.030, 0, 0.115), (0.088, 0, 0.100), (0.096, 0, 0.030), (0.064, 0, -0.030)], [0.008, 0.009, 0.009, 0.007], silver(), seg=8, n=6), tube([(-0.026, 0, 0.115), (-0.060, 0, 0.150)], [(0.016, 0.012), (0.008, 0.005)], silver(), seg=10)]; f.on("handL", held(g, "L", [place(o, (-0.082, 0, -0.035)) for o in jug], 1.25))
    guard = dict(STAND, handR=(-0.44, -0.30, 1.54), haftR=(-0.08, -0.03, 1), elbowR=(-1, 0.1, -0.7), handL=(0.34, -0.28, 0.98), haftL=(0, 0.05, 1), spine=(3, 0, -4), head=(4, 0, 10)); march = dict(guard, hips=(0, 0, -4))
    back = dict(root=("+", 0, 0.08, -0.05), spine=(-6, 0, -26), head=(2, 0, 24), handR=(-0.56, 0.06, 1.40), haftR=(-0.35, 0.15, 1), elbowR=(-1, 0.4, -0.3), handL=(0.40, -0.34, 1.06)); throw = dict(root=("+", 0, -0.18, -0.07), footL=("+", 0, -0.24, 0), spine=(14, 0, 18), head=(-6, 0, -12), handR=(-0.16, -0.70, 1.44), haftR=(0.35, -1, -0.10), elbowR=(-1, 0.1, -0.4), handL=(0.46, -0.06, 1.02))
    attack = moves.keys(guard, (0, {}), (1 / 8, dict(root=("+", 0, 0.03, -0.03), spine=(2, 0, -14), handR=(-0.50, -0.14, 1.36))), (2 / 8, back), (3 / 8, dict(back, root=("+", 0, -0.02, -0.04), footL=("+", 0, -0.18, 0.05), spine=(0, 0, -12), handR=(-0.50, -0.30, 1.56), haftR=(-0.20, -0.35, 1))), (4 / 8, throw), (5 / 8, dict(throw, spine=(16, 0, 30), handR=(0.12, -0.66, 1.30), haftR=(0.9, -0.8, -0.35))), (6 / 8, dict(root=("+", 0, -0.08, -0.03), footL=("+", 0, -0.12, 0.03), spine=(6, 0, 10), handR=(-0.16, -0.50, 1.26), haftR=(0.3, -0.4, 0.8))), (7 / 8, {}), (1, {})); f = settle(f, guard, march, attack); f.moves["walk"] = moves.walk(march, 0.27, 0.10, arms=0.05); return f


def page_cut(f, h, hex, seed=0, fringe=2.9, low=-8.4, loose=0.0):
    """Straight, heavy hair that falls from the crown all round and is cut level: over the brow, and at the jaw. `loose`: 1 for soft hair in waves, of uneven length."""
    n = 17000; rnd = np.random.default_rng(seed); mid, root, reach = scalp(h, n, seed); d = root - mid; q = np.arctan2(d[:, 0], -d[:, 1]); up = np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])); D = lambda e, q: np.stack([np.cos(e) * np.sin(q), -np.cos(e) * np.cos(q), np.sin(e)], -1); depth = rnd.random(n)
    t = np.linspace(0, 1, 13)[None]; e = np.maximum(up, 0)[:, None] * (1 - t); over = D(e, np.repeat(q[:, None], 13, 1)); A_ = mid + over * (reach(over) + 0.12 + (0.25 + 1.0 * depth[:, None]) * t ** 0.7)[..., None]; A_ = np.where((up > 0)[:, None, None], A_, root[:, None] + (A_[:, -1:] - root[:, None]) * (t[..., None] * 0.8))
    end = np.where(np.abs(q) < 0.80 + 0.06 * rnd.random(n), fringe + 0.25 * np.abs(q), low + 0.5 * np.cos(q)) + rnd.normal(0, 0.12, n) + loose * (np.abs(q) >= 0.80) * (1.3 * np.sin(5 * q + 1) + 0.8 * np.sin(13 * q) - 1.6 * depth ** 2 + rnd.normal(0, 0.45, n)); u = np.linspace(0, 1, 14)[None, 1:]; a = A_[:, -1]; side = np.abs(q) >= 0.80; B = np.repeat(a[:, None], 13, 1); B[..., 2] = a[:, 2:3] + (end - a[:, 2])[:, None] * u; tuck = np.where(side, 0.90, 0.2)[:, None] * u ** 3; B[..., 0] -= np.sin(q)[:, None] * tuck; B[..., 1] += np.cos(q)[:, None] * tuck; keep = a[:, 2] > end + 0.4
    flat_ = np.hypot(B[..., 0], B[..., 1] - 1.5); over_ear = np.exp(-((np.abs(q) - 1.75) / 0.42) ** 4)[:, None] * np.minimum(1, 3 * u); grow = 1 + over_ear * np.maximum(0, (9.5 + 0.5 * depth[:, None]) / flat_ - 1); B[..., 0] *= grow; B[..., 1] = 1.5 + (B[..., 1] - 1.5) * grow
    if loose: wave = 1 + loose * side[:, None] * (0.075 * np.sin(7.5 * u + 2.2 * np.sin(4 * q[:, None])) * u - 0.10 * u ** 4); B[..., 0] *= wave; B[..., 1] = 1.5 + (B[..., 1] - 1.5) * wave; B[..., 1] += loose * side[:, None] * 0.55 * u * np.sin(6 * u + 5 * q[:, None])
    combed(f, h, hex, np.concatenate([A_, B], 1)[keep], seed)


BLOND = 0xb79a62


def bob(f, h, hex, seed=0):
    """Straight hair cut level with the chin, a fringe over the brow."""
    if kit.fine: return page_cut(f, h, 0xa8967a, seed, loose=1.0) if hex == BLOND else page_cut(f, h, hex, seed)
    f.on("head", h.hair(hex, 4.0, count=30000, back=(0, 0.4, -0.9), sides=(0.7, -0.9), lift=0.12, seed=seed)); k = h.size; c = V(h.at); thin = 0.0011 if kit.fine else 0.0042; spots = [(c + V((8.0 * math.sin(q), 0.8 - 8.6 * math.cos(q), 4.0)) * k, (0.10 * math.sin(q), -0.10 * math.cos(q), -1)) for q in np.linspace(0.80, TAU - 0.80, 26)] + [(c + V((6.8 * math.sin(q), 0.6 - 8.4 * math.cos(q), 8.0)) * k, (0.05 * math.sin(q), -0.55, -1)) for q in np.linspace(-0.75, 0.75, 9)]
    f.on("head", locks(spots[:26], hair_paint(hex), 0.115, 0.012, 0.15, seed, 0.05, 260 if kit.fine else 50, thin, 0.55, stray=0.04, wave=0.004), locks(spots[26:], hair_paint(hex), 0.042, 0.010, 0.2, seed, 0.05, 220 if kit.fine else 46, thin, 0.5, stray=0.04))


def dire_wolves(v):
    """Black, shaggy, the size of ponies. The countess calls all of them Sweetheart."""
    w = "abcd".index(v); f = Body(Steed(WOLF)); f.w = w; f.size = 1.16; g = f.rig; J = g.J; coats = ((0x2b292f, 0x151419, 0x8a8486), (0x332f33, 0x1a181b, 0x958c86), (0x26262d, 0x121216, 0x7d7a80), (0x37302e, 0x1c1817, 0x9a9084))[w]; wolf(f, *coats, w, 0.90, 0.0165); h = Head.made[-1]; f.on("muzzle", [ball(V(h.at) + V((x * h.EYE[0], h.EYE[1] - 0.75, h.EYE[2])) * h.size, h.size * 0.85, paint(0xf0b030, glow=1.6)) for x in (-1, 1)])
    skin = max((t[0] for t in f.ties if t[0].type == "MESH"), key=lambda o: len(o.data.vertices)); few = 1 if kit.fine else 3; bones = ["trunk", "crest0", "crest1"] + LEGS_
    f.skin(bones, [fur(skin, hair_paint(c), n // few, l, flow=(0, 0.75, -0.65), lift=0.36, thick=0.0018 if kit.fine else 0.0054, clump=0.72, group=26, stiff=0.35, steps=5, seed=40 + i, where=lambda p, n, wh=wh: wh(p, n) * np.clip((p[:, 1] + 0.68) * 12, 0, 1)) for i, (c, n, l, wh) in enumerate(((coats[1], 13000, 0.150, lambda p, n: (p[:, 2] > 0.80) * np.clip(1.2 - 1.6 * (p[:, 1] + 0.35), 0.15, 1)), (coats[0], 12000, 0.130, lambda p, n: (p[:, 2] > 0.46) * (p[:, 2] < 0.80) * np.clip(0.3 - n[:, 2], 0, 1)), (coats[1], 5000, 0.085, lambda p, n: (p[:, 2] < 0.50) * (p[:, 2] > 0.22) * np.clip(n[:, 1], 0, 1))))], whole=True)
    team, st = paint(TEAM, rough=0.95), silver(); blanket(f, team, 6.5, 0.44, 0.25, st); straps(f, leather(0x2a2222), 5.0, (-0.12, 0.14)); a, b = V(J["neck"]), V(J["neck2"]); d = (b - a).normalized(); c = a.lerp(b, 0.62); u = V((1, 0, 0)); n = d.cross(u); r = 0.175
    on = lambda q, e=0.0: c + (u * math.sin(q) * 0.92 + n * math.cos(q) * 1.10) * (r + e); f.on("crest0", tube([on(q) for q in np.linspace(0, TAU, 50)], [(0.040, 0.010)] * 50, team, seg=10, n=1, side=tuple(d)))
    k = min(np.linspace(0, TAU, 80), key=lambda q: on(q).z + 0.6 * on(q).y); p = on(k, 0.012); f.on("crest0", ball(p + V((0, -0.020, -0.045)), 0.030, st), ball(p + V((0, -0.030, -0.068)), 0.008, paint(0x101014)))
    f.moves, f.guard = hunt("bite", 0.38, 0.80, 0.21, 1.05, dict(crane=(4, 0, 0))); return f


LEGS_ = [b + s for s in "LR" for b in ("qf", "qc", "qh", "qt", "qg", "qk", "qb")]


def pipe(at, h, r, mat, lip=True):
    """An organ pipe: a cone for a foot, a mouth, a tube open at the top."""
    a = V(at); out = [tube([a, a + V((0, 0, 0.09))], [r * 0.30, r], mat, seg=18, n=2, round_ends=False), tube([a + V((0, 0, 0.09)), a + V((0, 0, h))], [r] * 2, mat, seg=20, n=1, round_ends=False), tube([a + V((0, 0, h - 0.012)), a + V((0, 0, h + 0.004))], [r * 1.10] * 2, mat, seg=20, n=1), ball(a + V((0, 0, h + 0.004)), (r * 0.86, r * 0.86, 0.004), paint(0x0c0b0d))]
    return out + ([plate_mouth(a + V((0, -r * 0.92, 0.135)), r)] if lip else [])


def plate_mouth(p, r): return box((r * 1.10, r * 0.34, r * 0.85), tuple(p), paint(0x0c0b0d), r * 0.08)


# The one who dined well, near by: a softer jaw, a broad nose, lips of a man and the blood of all those dinners in his cheeks.
WELL_FED = dict(skin=0xc9ab98, blush=0.75, lip=0x9a6e62, lips=0.82, jaw=0.98, chin=0.86, nose=1.02, bridge=0.6, wings=0.5, frown=0.12, bags=0.5, fill=0.5, stubble=0.08, stubble_hex=0x5a5048, freckles=0.25)


def footman(f, w, k, hat=True, hem=0.62):
    """The livery of the house: a tail coat in the side's colour with silver, pale breeches, a powdered wig."""
    team, st = paint(TEAM), silver(); stockings(f, leather(0x1c1818), breeches=paint((0x2a2730, 0x302a2c, 0x292c33, 0x2e2a28)[w])); long_coat(f, team, hem, 0.96, 3 + w, slit=1.1, lining=paint(0x2a2730), out=0.10, trim=st); waistcoat(f, paint(0x2a2730), 0.062); buttons(f, (-0.075, 0.075), (1.03, 1.30), 5); jabot(f, 0.85); sleeves(f, team, 0.95, glove=paint(0xc9c2b4)); sleeve_heads(f, team, 0.95); turned_cuffs(f, paint(0x2a2730)); h = Head(heads.face(**{**FACES[k], "scalp": 0xc9c3bb, **(WELL_FED if kit.fine and k == 4 else {})}), head_at(f)); h.brows(HAIR[k], 1.0); h.lashes(); h.shaved(); f.on("head", h.parts); tresses(f, h, 0xc9c3bb, 0.18, w, 0.25)
    if hat: wear(f, h, tricorne(paint(0x211e22), st))
    return h


def tricorne(mat, edge):
    """Three brims turned up against a low crown."""
    n = 90; up = lambda q: 0.5 + 0.5 * math.cos(3 * (q - math.pi / 2)); crown = lathe([(0.1, 12.6), (5.0, 12.4), (8.2, 10.8), (9.1, 7.6), (9.4, 5.2)], mat, 64, (0, 0.9, 0), wobble=lambda q, k: 1.06); crown["room"] = (8.4, 9.2, 0.9, 4.2, 99, 11.6)
    at = lambda q, t: V(((9.3 + (6.8 - 4.6 * (1 - up(q + math.pi))) * t) * math.cos(q) * 1.02, 0.9 + (9.6 + (6.8 - 4.6 * (1 - up(q + math.pi))) * t) * math.sin(q) * 1.02, 5.2 + 7.2 * (1 - up(q + math.pi)) * t ** 0.9 + 1.0 * t)); P = [at(q, t) for t in np.linspace(0, 1, 6) for q in np.linspace(0, TAU, n, endpoint=False)]
    o = mesh(P, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)], mat); o.modifiers.new("t", "SOLIDIFY").thickness = 0.35; return [crown, o, tube(P[-n:] + P[-n:-n + 1], [0.34] * (n + 1), edge, seg=8, n=1)]


def night_organ(v):
    """A church organ on a gun carriage, played with both feet. Windows break first."""
    w = "abcd".index(v); J = dict(pivot=(0, 0.0, 0.86), post=(0, 0, 0.50), load=(0, -0.80, 1.05)); C = {n: (x * 0.60, y, r) for n, x, y, r in (("wheelFL", 1, -0.30, 0.38), ("wheelFR", -1, -0.30, 0.38), ("wheelBL", 1, 0.72, 0.26), ("wheelBR", -1, 0.72, 0.26))}; f = person(ELF, (1.00, 0.52), rig=Crewed(ELF, J, C)); f.w = w; f.size = 0.92 if kit.fine else 1.06;  # on the board it stands alone in a tile and must fill it; card and recruiting keep their size
    g = f.rig; eb, st, ir, team = ebony(), silver(), wrought(), paint(TEAM)
    f.on("frame", [balk((x * 0.40, -0.62, 0.42), (x * 0.40, 1.30, 0.42), 0.040, 0.052, eb) for x in (-1, 1)], [balk((-0.46, y, 0.40), (0.46, y, 0.40), 0.036, 0.036, eb) for y in (-0.55, 0.30, 1.24)], [tube([(-0.62, y, z), (0.62, y, z)], [0.026] * 2, ir, seg=12, n=1) for y, z in ((-0.30, 0.38), (0.72, 0.26))], [balk((x * 0.40, 0.72, 0.28), (x * 0.40, 0.72, 0.42), 0.03, 0.05, eb) for x in (-1, 1)], [place(box((0.13, 0.62, 0.016), (0, 0, 0), eb, 0.004), (0.14 * i, 0.92, 0.482)) for i in range(-2, 3)])
    # the case, its carved arches and the cloth in front of them
    f.on("post", box((1.06, 0.48, 0.60), (0, -0.08, 0.77), eb, 0.018), box((1.14, 0.56, 0.05), (0, -0.08, 1.085), eb, 0.014), box((1.14, 0.56, 0.05), (0, -0.08, 0.485), eb, 0.014), [tube([(x + 0.115 * math.cos(q), -0.330, 0.84 + 0.14 * math.sin(q)) for q in np.linspace(0, math.pi, 12)] + [(x - 0.115, -0.330, 0.55)], [0.012] * 13, st, seg=8, n=1) for x in (-0.36, 0, 0.36)], [tube([(x + 0.115, -0.330, 0.84), (x + 0.115, -0.330, 0.55)], [0.012] * 2, st, seg=8) for x in (-0.36, 0, 0.36)])
    P = [V((x, -0.335 - 0.016 * abs(math.sin(9 * x)) - 0.012, 1.055 - t * (0.20 + 0.12 * abs(math.sin(3 * math.pi * (x + 0.53) / 1.06)) ** 0.8))) for t in np.linspace(0, 1, 8) for x in np.linspace(-0.53, 0.53, 61)]; o = mesh(P, [(i * 61 + j, i * 61 + j + 1, (i + 1) * 61 + j + 1, (i + 1) * 61 + j) for i in range(7) for j in range(60)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.010; f.on("post", [box((0.012, 0.44, 0.30), (x * 0.538, -0.09, 0.90), team, 0.004) for x in (-1, 1)], [tube([(x * 0.541, -0.31 + 0.044 * i, 0.752), (x * 0.541, -0.31 + 0.044 * i, 0.712)], [0.007, 0.004], st, seg=6) for i in range(11) for x in (-1, 1)]); f.on("post", o, [tube([P[7 * 61 + j], P[7 * 61 + j] + V((0, 0, -0.035))], [0.006, 0.004], st, seg=6) for j in range(0, 61, 2)])
    n = 11; tall = lambda t: 0.62 + 0.80 * t ** 1.25 + 0.05 * math.sin(9 * t)  # from the low pipes on the right, over which one sees the player, to the great ones on the left
    f.on("beam", [pipe((-0.48 + 0.96 * i / (n - 1), -0.20, 1.10), tall(i / (n - 1)), 0.030 + 0.017 * i / (n - 1), st) for i in range(n)], [pipe((-0.43 + 0.96 * i / (n - 1), -0.08, 1.10), tall(i / (n - 1)) * 0.86, 0.028 + 0.014 * i / (n - 1), st, False) for i in range(n - 1)], tube([(-0.53 + 1.06 * t, -0.225 - 0.010 * t, 1.10 + 0.55 * tall(t)) for t in np.linspace(0, 1, 9)], [(0.022, 0.030)] * 9, eb, seg=10, n=3, side=(0, 0, 1)))
    f.on("post", [balk((s * 0.545, -0.12, 1.08), (s * 0.545, -0.12, 1.10 + h), 0.026, 0.05, eb) for s, h in ((-1, 0.62), (1, 1.48))], [spike((s * 0.545, -0.12, 1.08 + h), (0, 0, 1), 0.20, 0.030, st) for s, h in ((-1, 0.64), (1, 1.50))])
    f.on("beam", [[tube([(0.13 * i, -0.30, 0.955), (0.13 * i, -0.46, 0.960), (0.13 * i, -0.62, 0.965)], [0.012, 0.018, 0.028], st, seg=16, n=2, round_ends=False), lathe_y((0.13 * i, -0.60, 0.965), [(0.026, 0.0), (0.034, 0.06), (0.056, 0.11), (0.052, 0.112), (0.024, 0.03)], st), ball((0.13 * i, -0.665, 0.965), (0.030, 0.006, 0.030), paint(0x0c0b0d))] for i in range(-3, 4)])  # trumpets that point at the enemy
    f.on("post", box((0.86, 0.20, 0.035), (0, 0.26, 1.00), eb, 0.008), box((0.72, 0.135, 0.016), (0, 0.275, 1.026), paint(0xd9cfb8, kind="bone"), 0.003), [box((0.014, 0.080, 0.018), (-0.33 + 0.047 * i, 0.250, 1.042), paint(0x17151a), 0.003) for i in range(15) if i % 7 not in (2, 6)], box((0.46, 0.012, 0.22), (0, 0.165, 1.24), eb, 0.006), [place(o, (0, 0.215, 1.23), (8, 0, 180)) for o in score_()]); f.on("frame", box((0.62, 0.24, 0.05), (0, 1.00, 0.985), eb, 0.012), [balk((x, 1.00, 0.44), (x * 0.95, 1.00, 0.97), 0.024, 0.036, eb) for x in (-0.26, 0.26)], box((0.60, 0.23, 0.045), (0, 1.00, 1.022), team, 0.020), [box((0.045, 0.24, 0.022), (-0.24 + 0.08 * i, 0.62, 0.535), oak(2), 0.004) for i in range(7)])
    for x, y, z in ((-0.50, 0.20, 1.11), (0.50, 0.20, 1.11), (-0.44, -0.28, 1.11)): wax, fire = candle((x, y, z), 0.13, 0.017, 3); f.on("post", wax, fire, lathe([(0.0, z - 0.012), (0.040, z - 0.010), (0.044, z + 0.004), (0.0, z)], st, 20, (x, y, 0)))
    for x in (-1, 1):  # cloth in swags along both sides of the carriage
        n_y, n_z = 60, 8; P = [V((x * (0.450 + 0.012 * math.sin(30 * y) * k_), y, 0.500 - (0.10 + 0.10 * abs(math.sin(math.pi * (y - 0.18) / 0.37)) ** 0.7) * k_)) for k_ in np.linspace(0, 1, n_z) for y in np.linspace(0.18, 1.29, n_y)]; o = mesh(P, [(i * n_y + j, i * n_y + j + 1, (i + 1) * n_y + j + 1, (i + 1) * n_y + j) for i in range(n_z - 1) for j in range(n_y - 1)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008; f.on("frame", o)
    [f.on(n_, black_wheel(c[2], 0.055, 10, c)) for n_, c in C.items()]; hot = burning(0xd8dce6, 0.8); f.on("load", [tube([(0.13 * i + r * math.cos(q), -0.80 - d, 0.965 + r * math.sin(q)) for q in np.linspace(0, TAU, 22)], [0.006] * 22, hot, seg=8, n=1) for i in (-3, -1, 1, 3) for r, d in ((0.060, 0.0), (0.085, 0.13), (0.115, 0.27))])
    k = (0, 6, 3, 5)[w]; black = paint(0x25222a); stockings(f, leather(0x1a1617), pale=0x35323a); long_coat(f, black, 0.56, 0.95, 3 + w, slit=0.6, out=0.11); waistcoat(f, team, 0.07); jabot(f); sleeves(f, black, 0.92, skin=FACES[k]["skin"], curl=(EASY, EASY)); sleeve_heads(f, black, 0.92); lace_cuffs(f, 1.1); visage(f, k, "long", age=(1.0, 0.9, 0.5, 0.2)[w])
    side = (0.0, 0.92, 0); seat = dict(STAND, spine=(10, 0, 0), head=(-4, 0, 0), handR=(-0.24, -0.52, 1.10), handL=(0.24, -0.52, 1.10), haftR=(-1, -0.2, -0.1), haftL=(1, -0.2, -0.1), elbowR=(-1, 0.3, -0.6), elbowL=(1, 0.3, -0.6)); sit = dict(root=(0, 0.09, 0.21), footL=(-0.02, -0.30, 0.44), footR=(0.02, -0.30, 0.44), kneeL=(0.4, -1, 0.4), kneeR=(-0.4, -1, 0.4), load=(0, 0, 0), crew=side)
    serve(f, seat, side, side, 0.0, 0.0, 0.05, own=True, turn=150); base = {**f.guard, **sit}; fall = f.moves["die"]
    def play_(t, big=1.0): a, b = math.sin(TAU * t), math.sin(TAU * t - 1.3); c = moves.shift(dict(base), spine=(4 * a * big, 0, 7 * b * big), head=(-6 * b * big, 0, 5 * a), handR=(-0.10 * a, 0, 0.05 * max(0, math.sin(2 * TAU * t))), handL=(0.10 * b, 0, 0.05 * max(0, -math.sin(2 * TAU * t))), footL=(0.12 * a, 0, 0.05 * max(0, b)), footR=(0.12 * b, 0, 0.05 * max(0, -b))); return c
    def go(t): return {**play_(t, 0.7), "roll": (150 * t, 0, 0), "frame": (0.012 * math.sin(TAU * t), 0, 0.022 * math.sin(2 * TAU * t)), "lean": (2.0 * math.sin(2 * TAU * t + 1), 2.0 * math.sin(TAU * t), 0)}
    up = dict(spine=(-14, 0, 0), head=(-14, 0, 0), handR=(-0.42, -0.36, 1.62), handL=(0.42, -0.36, 1.62), haftR=(-1, -0.2, 0.4), haftL=(1, -0.2, 0.4)); down = dict(spine=(26, 0, 0), head=(10, 0, 0), handR=(-0.30, -0.54, 1.02), handL=(0.30, -0.54, 1.02), load=(1, 0, 0)); f.moves["attack"] = moves.keys(base, (0, {}), (1 / 8, dict(spine=(16, 0, 0), handR=(-0.14, -0.52, 1.10))), (2 / 8, dict(up, spine=(-4, 0, 0))), (3 / 8, dict(up, frame=(0, -0.03, 0), beam=(-2, 0, 0))), (4 / 8, dict(down, frame=(0, 0.10, 0.05), lean=(-5, 0, 0), beam=(-5, 0, 0), roll=(-20, 0, 0))), (5 / 8, dict(down, frame=(0, 0.13, 0.01), lean=(-2, 1, 0), beam=(3, 0, 0), roll=(-26, 0, 0))), (6 / 8, dict(down, spine=(18, 0, 0), frame=(0, 0.07, 0), beam=(-2, 0, 0), roll=(-14, 0, 0), load=(0, 0, 0))), (7 / 8, dict(spine=(8, 0, 0), frame=(0, 0.02, 0))), (1, {}))
    f.moves["idle"], f.moves["walk"] = play_, go; f.moves["hit"] = moves.keys(base, (0, dict(lean=(-4, 7, 0), frame=(0, 0.03, 0.04), beam=(5, 0, 0), spine=(-16, 0, -10), head=(-10, 8, 6), handR=(-0.40, -0.40, 1.40), handL=(0.40, -0.40, 1.36))), (1 / 3, dict(lean=(2, -3, 0), beam=(-4, 0, 0), spine=(22, 0, 4))), (2 / 3, dict(lean=(-1, 1, 0), beam=(2, 0, 0))), (1, {})); f.moves["die"] = lambda t: {**fall(t), "load": (0, 0, 0)}; f.guard = base; return f


def lathe_y(at, prof, mat, seg=26): return aim(lathe(prof, mat, seg, raw=True), at, (0, -1, 0))


def black_wheel(r, w, spokes, at):
    """A wheel of black wood with an iron tyre and a silver cap."""
    out = wheel(r, w, spokes, at); eb = ebony(); wood = {oak(i).name for i in range(3)}
    for o in out:
        if o.data.materials and o.data.materials[0].name in wood: o.data.materials[0] = eb
    s = 1 if at[0] > 0 else -1; return out + [ball((at[0] + s * w * 1.4, at[1], at[2]), (0.012, r * 0.10, r * 0.10), silver())]


def chandelier(v):
    """A wrought iron tower of candles, wheeled to the front and tipped over with great care."""
    w = "abcd".index(v); J = dict(pivot=(0, -0.34, 0.36), post=(0, 0.3, 0.4), load=(0, -0.02, 2.24)); C = {n: (x * 0.40, y, 0.19) for n, x, y in (("wheelFL", 1, -0.34), ("wheelFR", -1, -0.34), ("wheelBL", 1, 0.36), ("wheelBR", -1, 0.36))}; f = person(ELF, (1.00, 0.62), rig=Crewed(ELF, J, C)); f.w = w; f.size = 0.90; g = f.rig; ir, st, team = wrought(), silver(), paint(TEAM); rnd = random.Random(w)
    f.on("frame", box((0.70, 0.86, 0.06), (0, 0.01, 0.27), ebony(), 0.014), [tube([(-0.42, y, 0.19), (0.42, y, 0.19)], [0.020] * 2, ir, seg=10, n=1) for y in (-0.34, 0.36)], tube([(-0.30, -0.34, 0.36), (0.30, -0.34, 0.36)], [0.024] * 2, ir, seg=12, n=1), [balk((x, -0.34, 0.28), (x, -0.34, 0.38), 0.022, 0.030, ir) for x in (-0.30, 0.30)], [balk((x * 0.26, 0.40, 0.30), (x * 0.26, 0.56, 1.02), 0.020, 0.026, ebony()) for x in (-1, 1)], tube([(-0.32, 0.56, 1.02), (0.32, 0.56, 1.02)], [0.020] * 2, ebony(), seg=12, n=1))
    P = [V((s_x, s_y, 0.250 - t * 0.115 - 0.02 * abs(math.sin(7 * a)) * t)) for t in np.linspace(0, 1, 4) for a in np.linspace(0, TAU, 80, endpoint=False) for k in [(abs(math.cos(a)) ** 6 + abs(math.sin(a)) ** 6) ** (-1 / 6)] for s_x, s_y in [((0.365 + 0.012 * math.sin(16 * a) * t) * k * math.cos(a), 0.01 + (0.445 + 0.012 * math.sin(16 * a) * t) * k * math.sin(a))]]; o = mesh(P, [(i * 80 + j, i * 80 + (j + 1) % 80, (i + 1) * 80 + (j + 1) % 80, (i + 1) * 80 + j) for i in range(3) for j in range(80)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.008; f.on("frame", o)
    c0 = V((0, -0.02, 0)); f.on("beam", [tube([(sx * 0.24, sy * 0.24 - 0.04, 0.36), (sx * 0.17, sy * 0.17 - 0.03, 0.80), (sx * 0.06, sy * 0.06 - 0.02, 1.35), (sx * 0.035, sy * 0.035 - 0.02, 2.00)], [0.020, 0.018, 0.016, 0.014], ir, seg=10, n=6) for sx in (-1, 1) for sy in (-1, 1)], tube([(0, -0.02, 1.2), (0, -0.02, 2.20)], [0.018, 0.014], ir, seg=10), [tube([V((0.21 * math.cos(q + math.pi / 4) * m, 0.21 * math.sin(q + math.pi / 4) * m - 0.035, z)) for q in np.linspace(0, TAU, 5)], [0.012] * 5, ir, seg=8, n=1) for z, m in ((0.56, 1.42), (0.90, 1.02))])
    for r, z, n, h in ((0.50, 0.98, 14, 0.12), (0.37, 1.42, 11, 0.12), (0.24, 1.82, 8, 0.12)):  # three crowns of candles on scrolled arms
        f.on("beam", tube([c0 + V((r * math.cos(q), r * math.sin(q), z)) for q in np.linspace(0, TAU, 48)], [(0.026, 0.009)] * 48, ir, seg=8, n=1, side=(0, 0, 1)), [tube([c0 + V((0.04 * math.cos(q), 0.04 * math.sin(q), z + 0.16)), c0 + V((r * 0.5 * math.cos(q), r * 0.5 * math.sin(q), z + 0.06)), c0 + V((r * 0.72 * math.cos(q), r * 0.72 * math.sin(q), z - 0.09)), c0 + V((r * math.cos(q), r * math.sin(q), z - 0.01))], [0.010, 0.012, 0.012, 0.010], ir, seg=8, n=6) for q in np.linspace(0, TAU, 7)[:-1] + 0.3])
        for i in range(n):
            q = TAU * i / n + 0.2; p = c0 + V((r * math.cos(q), r * math.sin(q), z + 0.030)); wax, fire = candle(p, h * rnd.uniform(0.6, 1.25), 0.0185, i); f.on("beam", wax, fire, lathe([(0.0, -0.012), (0.034, -0.008), (0.038, 0.004), (0.0, 0.0)], ir, 14, p, raw=True))
            if i % 2: f.on("beam", tube([p + V((0.012, 0, -0.02)), p + V((0.016, 0, -0.075))], [0.005, 0.0035], paint(0xe2d6b8, kind="skin"), seg=6))
        f.on("beam", [tube([c0 + V((r * math.cos(q + a * 0.30) * 1.005, r * math.sin(q + a * 0.30) * 1.005, z - 0.02 - 0.085 * math.sin(math.pi * a))) for a in np.linspace(0, 1, 9)], [(0.006, 0.022)] * 9, team, seg=8, n=2, side=(0, 0, 1)) for q in np.arange(0, TAU - 0.01, TAU / 8)])
    wax, fire = candle((0, -0.02, 2.20), 0.17, 0.030, 9); f.on("load", wax, fire); [f.on(n_, black_wheel(c[2], 0.045, 8, c)) for n_, c in C.items()]
    k = (4, 2, 0, 7)[w]; footman(f, w, k)
    if kit.fine: lighter = [tube([(0, 0, -0.60), (0, 0, 0.95)], [0.013, 0.011], paint(0x9a7446, kind="leather", grain=0.6), seg=10), tube([(0, 0, 0.95), (0.05, 0, 1.03), (0.10, 0, 1.02)], [0.008, 0.007, 0.005], silver(), seg=8, n=5), lathe([(0.004, 1.13), (0.030, 1.03), (0.026, 1.03), (0.0, 1.10)], silver(), 18, (0.0, 0, 0), raw=True)]; f.on("handR", held(g, "R", lighter, 1.2))
    x = 0.96; guard = dict(STAND, handR=(-0.28, -0.36, 1.16), haftR=(-0.2, -1, 0.1), handL=(0.28, -0.36, 1.16), haftL=(0.2, -1, 0.1), spine=(6, 0, 0)); serve(f, guard, (x, 0.42, -24 if x > 0 else 24), (0, 1.1, 0), 0.0, 80.0, 0.03, strain=9.0); return f


class Swarm:
    """Many small flyers round one point. Controls: `trunk` moves the middle, `wave` = (share of a beat, how far they spread, how far they stretch towards the front), `off` = how far they have fallen."""
    def __init__(self, n, home=(0, 0.05, 1.02), seed=0, wide=1.0):
        A = rig_.A; self.fat, self.springs, self.skirt, self.clear, self.legs, self.arms, self.n = {}, [], {}, 0.1, 1.0, 1.0, n; rnd = np.random.default_rng(seed); h = A(*home); self.bones = {"trunk": (None, h, h + (0, 0.2, 0))}; self.J = dict(trunk=h); self.at = []; self.how = []
        for i in range(n):
            q = i * 2.39996 + rnd.uniform(-0.2, 0.2); z = 1 - 2 * (i + 0.5) / n; r = math.sqrt(1 - z * z); self.at.append(A(0.42 * r * math.cos(q), 0.42 * r * math.sin(q), 0.50 * z) * wide); self.how.append((rnd.uniform(0, TAU), rnd.choice((-1, 1)), rnd.uniform(0.75, 1.15), rnd.uniform(0, 0.35), rnd.uniform(0, TAU), rnd.choice((0, 1))))
            c = h + self.at[-1]; self.bones[f"b{i}"] = ("trunk", c, c + (0, 0.1, 0))
            for s, x in (("l", 1), ("r", -1)): self.bones[f"{s}{i}"] = (f"b{i}", c + (0.018 * x, 0, 0.012), c + (0.12 * x, 0, 0.012)); self.bones[f"{s}t{i}"] = (f"{s}{i}", c + (0.125 * x, -0.045, 0.012), c + (0.24 * x, 0, 0.012))
    hang = Biped.hang

    def solve(self, c):
        c = {**rig_.STAND, **c}; B, T, A = self.bones, rig_.turn, rig_.A; mid = B["trunk"][1] + A(*c["trunk"]); t, wide, long = c["wave"]; u = c["off"][0]; W = T(*c["tilt"]); out = {"trunk": (W, mid)}
        for i, (home, (ph, way, k, late, beat_, back)) in enumerate(zip(self.at, self.how)):
            a = TAU * t * way + ph; go = 0.13 * k; p = home * (wide, wide * (1 + long), wide) + A(go * math.cos(a) - go * math.cos(ph), go * math.sin(a) - go * math.sin(ph), 0.07 * math.sin(2 * a)) * (1 - u); at = mid + W @ p; flap = math.cos(TAU * 3 * t + beat_); yaw = 24 * math.sin(a) * way; R_ = W @ T(-18 + 8 * math.sin(a), 16 * math.cos(a), yaw)
            fall = min(1.0, max(0.0, u * 1.45 - late)) ** 1.8
            if fall > 0: far = 0.35 + 1.45 * ((i * 0.618) % 1.0); ground = A(mid[0] + p[0] * far + 0.16 * math.cos(ph * 3), mid[1] + p[1] * far + 0.16 * math.sin(ph * 5), 0.022); at = at * (1 - fall) + ground * fall; e = min(1.0, fall * 1.3); R_ = T(-18 * (1 - e) - 80 * math.sin(math.pi * e), 180 * back * e, yaw + 70 * e * way); flap = flap * (1 - e) + (0.25 if back else -0.12) * e
            out[f"b{i}"] = (R_, at + A(0, 0, 0.020 * flap * (1 - fall)))
            for s, x in (("l", 1), ("r", -1)):
                M = R_ @ T(roll=-x * (12 + 46 * flap)); q = out[f"b{i}"][1] + R_ @ (B[f"{s}{i}"][1] - B[f"b{i}"][1]); out[f"{s}{i}"] = (M, q); out[f"{s}t{i}"] = (M @ T(roll=-x * 26 * (flap if fall < 0.9 else 0.1), yaw=x * (14 + 14 * flap) * (1 - fall)), q + M @ (B[f"{s}t{i}"][1] - B[f"{s}{i}"][1]))
        return out


def bat(f, i, c, k, skin_, fur_, seed, web=None):
    """One bat of the cloud, looking along -Y, its middle at `c`."""
    c = V(c); at = lambda x, y, z: c + V((x, y, z)) * k; web = web or skin_; bone = paint(fur_, kind="skin"); body_ = paint(fur_, kind="cloth", grain=0.6)
    core = [ball(at(0, 0.012, 0), (0.026 * k, 0.046 * k, 0.026 * k), body_), ball(at(0, -0.044, 0.010), (0.019 * k, 0.021 * k, 0.018 * k), body_), tube([at(0, -0.056, 0.006), at(0, -0.068, 0.004)], [0.009 * k, 0.006 * k], paint(0x4a3432, kind="skin"), seg=10)]
    for s in (-1, 1): core += [tube([at(s * 0.009, -0.038, 0.020), at(s * 0.018, -0.040, 0.044), at(s * 0.022, -0.036, 0.062)], [(0.006 * k, 0.010 * k), (0.005 * k, 0.012 * k), 0.0010], paint(0x5a3d3a, kind="skin"), seg=10, n=5, side=(0, 1, 0)), ball(at(s * 0.009, -0.060, 0.015), 0.0034 * k, paint(0xe04a30, kind="wet")), tube([at(s * 0.010, 0.050, -0.006), at(s * 0.014, 0.080, -0.010)], [0.004 * k, 0.002 * k], bone, seg=6), tube([at(s * 0.0035, -0.066, 0.001), at(s * 0.0035, -0.067, -0.006)], [0.0014 * k, 0.0004], paint(0xe8e0cc), seg=6)]
    f.on(f"b{i}", core, fur(core[0], hair_paint(fur_), 1600 if kit.fine else 150, 0.014 * k, flow=(0, 1, 0), lift=0.4, thick=0.0009 if kit.fine else 0.004, seed=seed))
    for s, x in (("l", 1), ("r", -1)):
        S, E, W_ = at(x * 0.018, -0.012, 0.012), at(x * 0.075, 0.004, 0.016), at(x * 0.125, -0.045, 0.012); tips = [at(x * 0.262, -0.012, 0.008), at(x * 0.232, 0.062, 0.002), at(x * 0.160, 0.094, 0.0)]; H = at(x * 0.012, 0.052, -0.004)
        near_ = lambda P, i=i, s=s: (lambda t: {f"{s}{i}": 1 - t, f"{s}t{i}": t})(np.clip((np.abs(P[:, 0] - c.x) - 0.095 * k) / (0.045 * k), 0, 1)); m = 6; rim = []
        for a, b in zip([*tips, H][:-1], [*tips, H][1:]): rim += [a.lerp(b, t).lerp(W_ if b is not H else E, 0.26 * math.sin(math.pi * t)) for t in np.linspace(0, 1, m, endpoint=False)]
        rim.append(H); src = lambda j: (W_ if j < 2 * m else W_.lerp(E, (j - 2 * m) / m * 0.999)); n = len(rim); P = [src(j).lerp(rim[j], t) - V((0, 0, 0.012 * k * math.sin(math.pi * t))) for j in range(n) for t in np.linspace(0, 1, 5)]; dark = paint(skin_, kind="skin", rough=0.6); part = web == TEAM and not kit.fine; cloth = dark if part or web != TEAM else paint(TEAM); band = lambda j: part and m // 2 <= j < 2 * m  # on the board the side's colour is one band of the wing, a third of it: a wing all in it reads as a red leaf
        o1 = mesh(P, [(j * 5 + l, j * 5 + l + 1, j * 5 + l + 6, j * 5 + l + 5) for j in range(n - 1) for l in range(4) if not band(j)], cloth); o3 = [mesh(P, [(j * 5 + l, j * 5 + l + 1, j * 5 + l + 6, j * 5 + l + 5) for j in range(n - 1) for l in range(4) if band(j)], paint(TEAM))] if part else []
        o2 = mesh([S, E, W_, S.lerp(H, 0.5), E.lerp(H, 0.5), H, S.lerp(W_, 0.5) + V((0, -0.010 * k, 0))], [(0, 1, 4, 3), (3, 4, 5), (0, 6, 2, 1)], cloth, smooth=False)
        for o in (o1, o2, *o3): o.modifiers.new("t", "SOLIDIFY").thickness = 0.0022 * k
        f.by(near_, o1, o2, *o3, tube([S, E, W_], [0.0068 * k, 0.0056 * k, 0.0046 * k], bone, seg=8, n=3), *[tube([W_, W_.lerp(t_, 0.5) + V((0, 0, 0.004 * k)), t_], [0.0040 * k, 0.0032 * k, 0.0012 * k], bone, seg=6, n=3) for t_ in tips], tube([W_, W_ + V((-x * 0.004, -0.020, 0.004)) * k], [0.0035 * k, 0.0008], paint(0xb8a890, kind="bone"), seg=6))


def bat_cloud(v):
    """Nine hundred small bats who have agreed on a direction."""
    w = "abcd".index(v); n = 17 if kit.fine else 3; big = 1.0 if kit.fine else 2.0; g = Swarm(n, seed=w, wide=1.0 if kit.fine else 1.25); f = Body(g); f.w = w; f.spill = 0.5; rnd = random.Random(w)  # on the board three large black ones with sky between them, each with a band of the side's colour on its wings: seventeen small ones read as a thorn bush there, and nine clouds of them as a heap
    for i in range(n):
        if kit.fine and i == 7: continue  # on the card one wing of it stood straight up before its body and read as a wing alone
        bat(f, i, g.bones[f"b{i}"][1], rnd.uniform(1.05, 1.45) * big, (0x4a3634, 0x3a2c30, 0x54403a)[i % 3] if kit.fine else 0x1d181b, (0x2a2024, 0x33262a, 0x241d22)[i % 3] if kit.fine else 0x18141a, i, TEAM if i % 5 in (1, 3) or not kit.fine else None)
    base = dict(rig_.STAND, wave=(0, 1, 0)); k = lambda *rows: moves.keys(base, *rows); run = lambda m, wide=None: (lambda t: (lambda c: {**c, "wave": (t, c["wave"][1], c["wave"][2])})(m(t)))
    idle = lambda t: {**base, "wave": (t, 1.0 + 0.05 * math.sin(TAU * t), 0), "trunk": (0, 0, 0.05 * math.sin(TAU * t))}; walk = lambda t: {**base, "wave": (t, 0.88, 0.35), "tilt": (12, 0, 0), "trunk": (0, 0, 0.06 * math.sin(TAU * t))}
    f.moves = dict(idle=idle, walk=walk, attack=run(k((0, {}), (1 / 8, dict(trunk=(0, 0.12, 0.10), wave=(0, 0.86, 0))), (2 / 8, dict(trunk=(0, 0.22, 0.20), wave=(0, 0.66, 0.1), tilt=(-10, 0, 0))), (3 / 8, dict(trunk=(0, -0.22, 0.10), wave=(0, 0.50, 1.3), tilt=(26, 0, 0))), (4 / 8, dict(trunk=(0, -0.68, -0.22), wave=(0, 0.46, 1.6), tilt=(24, 0, 0))), (5 / 8, dict(trunk=(0, -0.74, -0.16), wave=(0, 0.95, 0.4), tilt=(6, 0, 0))), (6 / 8, dict(trunk=(0, -0.34, 0.08), wave=(0, 1.12, 0))), (7 / 8, dict(trunk=(0, -0.10, 0.05), wave=(0, 1.04, 0))), (1, {}))),
                   hit=run(k((0, dict(trunk=(0, 0.10, 0.02), wave=(0, 1.40, 0))), (1 / 3, dict(trunk=(0, 0.14, -0.05), wave=(0, 1.25, 0))), (2 / 3, dict(trunk=(0, 0.05, 0), wave=(0, 1.1, 0))), (1, {}))), die=lambda t: {**base, "wave": (t * 0.6, 1.0 + 0.15 * min(1, t * 3), 0), "off": (min(1.0, t * 1.45), 0, 0)}); f.guard = base; return f


class Spirit(Biped):
    """Someone on two legs with wings on the back: the control `wing` beats them as on a bird."""
    def __init__(self, joints, wing, hock=False):
        super().__init__(joints, hock); c = self.bones["chest"][1]; self.bones["trunk"] = ("chest", c, c + (0, 0.2, 0)); self.bones.update(rig_.wings(*wing))
    def solve(self, c): c = {**rig_.STAND, **c}; out = super().solve(c); out["trunk"] = out["chest"]; return rig_.beat(self, c, out)


GARGOYLE = animal(skull=(7.8, 8.4, 6.6), cheek=(5.6, -1.4, -1.8, 4.6, 5.0, 4.6), snout=((-4.5, 0.4, 5.2), (-8.5, -1.0, 4.3), (-12, -1.7, 3.8), (-14.0, -2.0, 3.2)), wide=1.10, chin=0.66, brow=2.7, mouth=1.3, ear=((5.0, 1.8, 5.4), (9.0, 2.4, 9.8), (13.4, 3.2, 12.6), 3.0, 2.6, 0.42), neck=(6.6, 5.6, 4.6), eye_at=(3.9, -6.7, 2.2), eye=1.05, lid=0.30, slant=0.8, iris=0xd8a040, skin=0x8a8880, inner=0x5a5852, bumps=0.05)
IMP = dict(hip=(0.115, 0.05, 0.72), spine=(0, 0.06, 0.82), chest=(0, 0.02, 0.98), neck=(0, -0.08, 1.24), head=(0, -0.17, 1.30), shoulder=(0.245, 0.0, 1.17), elbow=(0.42, 0.06, 0.93), wrist=(0.54, -0.08, 0.72), knee=(0.21, -0.14, 0.50), hock=(0.20, 0.16, 0.28), ankle=(0.21, 0.05, 0.070), toe=(0.225, -0.10, 0.03))


def stone_wing(f, mat, ribs, web, shoulder, elbow, wrist, tip):
    """A wing carved from one block: fingers of stone with thinner stone between them, painted once."""
    for s, x in (("L", 1), ("R", -1)):
        a, b, c, d = (V((p[0] * x, p[1], p[2])) for p in (shoulder, elbow, wrist, tip)); bones = [f"wa{s}", f"wb{s}", f"wc{s}"]; tips = [d, V((d.x * 0.90, d.y + 0.10, d.z - 0.40)), V((c.x * 0.98, c.y + 0.12, c.z - 0.62)), V((b.x * 0.75, b.y + 0.08, b.z - 0.56))]; root = V((0.05 * x, 0.15, a.z - 0.26)); rim = []; m = 8
        f.skin(["trunk"] + bones, tube([a - V((x * 0.06, 0.02, 0.04)), a, a.lerp(b, 0.5) + V((0, 0, 0.01)), b, c], [0.040, 0.046, 0.034, 0.038, 0.032], mat, seg=14), sharp=8); f.on(f"wc{s}", spike(c, (x * 0.1, -0.5, 1), 0.10, 0.018, ribs))
        for p, q in zip([*tips], [*tips[1:], root]): rim += [p.lerp(q, t) + (c - p.lerp(q, 0.5)).normalized() * 0.085 * math.sin(math.pi * t) for t in np.linspace(0, 1, m, endpoint=False)]
        rim.append(root); n = len(rim); src = lambda j: c if j <= 3 * m else c.lerp(b, min(1, (j - 3 * m) / (m * 0.5))) if j < 3.5 * m else b.lerp(a, (j - 3.5 * m) / (m * 0.5)); P = [src(j).lerp(rim[j], t) + V((0, 0.035 * math.sin(math.pi * t), 0)) for j in range(n) for t in np.linspace(0, 1, 9)]
        for off, paint_, thick in ((0.0, web, 0.012), (0.010, mat if kit.fine else web, 0.010)): o = mesh([p + V((0, off, 0)) for p in P], [(j * 9 + l, j * 9 + l + 1, j * 9 + l + 10, j * 9 + l + 9) for j in range(n - 1) for l in range(8)], paint_); o.modifiers.new("t", "SOLIDIFY").thickness = thick; f.skin(["trunk"] + bones, o, sharp=5)  # on the board both faces in the side's colour: seen from above, the back of a wing is often all there is
        f.skin(bones, *[tube([c, c.lerp(t_, 0.5) + V((0, 0.030, 0)), t_], [0.026, 0.020, 0.008], ribs, seg=10, n=6) for t_ in tips[:3]], tube([b, b.lerp(tips[3], 0.5) + V((0, 0.03, 0)), tips[3]], [0.024, 0.018, 0.008], ribs, seg=10, n=6), sharp=6)


def gargoyles(v):
    """Rain spouts with a grudge. By day they pretend, and nobody has dusted them in years."""
    w = "abcd".index(v); W = ((0.10, 0.12, 1.22), (0.34, 0.24, 1.52), (0.56, 0.22, 1.74), (1.02, 0.30, 1.62)); g = Spirit(IMP, W, True); g.skirt_span, g.build = None, (1.0, 1.0, 0.0); f = Body(g); f.w = w; f.size = 1.06; hue = (0x8f8c84, 0x7f8386, 0x99917f, 0x868078)[w]; stone, dark, team = paint(hue, kind="stone", grain=0.8), paint(dull_(hue, 0.72), kind="stone", grain=0.8), paint(TEAM)
    bones = ["pelvis", "spine", "chest", "neck"] + [b + s for s in "LR" for b in ("arm", "fore", "thigh", "shin", "hock", "foot")]; f.skin(bones, body(lean_body, "gargoyle lean", IMP, stone, ((-0.78, -0.42, 0.0), (0.78, 0.36, 1.52)), 0.0075))
    for s in "LR": f.on(f"hand{s}", hand(g, s, stone, 1.4, curl=(16, 34, 30), size=1.18), []); p = joint(f, f"hand{s}"); fwd = V(g.haft[s][1])
    h = Head({**GARGOYLE, "skin": hue}, joint(f, "head") + V((0, -0.045, 0.060)), 0.0150, grotesque, animal_tint, ((-16, -20, -14), (16, 14, 15))); h.skin.data.materials[0] = paint(0xffffff, kind="stone", tint=True, grain=0.8); n = [tube([(x * 4.4, 0.5, 6.6), (x * 7.0, 1.5, 11.5), (x * (10.5, 7.5, 12, 9)[w], 5.5, 15.5), (x * (13.0, 6.0, 9, 14)[w], 10.0, (16, 21, 12, 14)[w])], [1.9, 1.6, 1.1, 0.2], dark, seg=12, n=6) for x in (-1, 1)]; h.add(n)
    fang = paint(dull_(hue, 1.12), kind="stone", grain=0.5); h.add([spike((x * a, y, z), (x * 0.10, -0.12, d_), l_, r_, fang) for x in (-1, 1) for a, y, z, d_, l_, r_ in ((2.5, -13.4, -3.0, -1, 4.4, 0.80), (1.0, -14.4, -3.0, -1, 2.0, 0.50), (3.6, -10.8, -3.0, -1, 2.4, 0.60), (3.3, -12.0, -5.0, 1, 3.6, 0.66))]); f.on("head", h.parts)
    stone_wing(f, stone, dark, team, *W); T = V((0, 0.17, 0.74)); pts = [T, T + V((0, 0.16, -0.14)), T + V((0.05, 0.34, -0.20)), T + V((0.02, 0.50, -0.06))]
    g.hang("tail", "pelvis", tuple(T), tuple(pts[-1]), 60, 6, 0.0); f.by(lambda P: (lambda t: {"pelvis": 1 - t, "tail": t})(np.clip((P[:, 1] - 0.18) / 0.14, 0, 1)), tube(pts, [0.050, 0.034, 0.024, 0.016], stone, seg=12, n=7), aim(plate([(0, 0.15), (0.055, 0.03), (0.0, 0.0), (-0.055, 0.03)], 0.026, dark, 0.008), pts[-1], (0, 0.5, 0.8)))
    rust = paint(0x54463e, metal=True, rough=0.75); ringed = lambda c_, r_, up_, k_: tube([V(c_) + V((r_ * math.cos(q) * (0 if up_ else 1), r_ * math.cos(q) * (1 if up_ else 0), 1.35 * r_ * math.sin(q))) for q in np.linspace(0, TAU, 14)], [k_] * 14, rust, seg=8, n=1)  # the iron that once held it to the wall
    f.skin(["chest", "neck"], tube([(0.128 * math.sin(q), -0.045 - 0.122 * math.cos(q), 1.225 - 0.034 * math.cos(q)) for q in np.linspace(0, TAU, 40)], [(0.017, 0.010)] * 40, rust, seg=10, n=1, side=(0, 0, 1))); g.hang("chain", "chest", (0, -0.176, 1.185), (0, -0.180, 0.96), 30, 4, 0.8); f.on("chain", [ringed((0, -0.182, 1.168 - 0.046 * i), 0.019, i % 2, 0.0062) for i in range((5, 3, 4, 6)[w])]); moss = paint(0x5f6a38, kind="cloth", grain=1.0); rnd = random.Random(w); f.on("chest", [ball((x * rnd.uniform(0.14, 0.24), rnd.uniform(0.02, 0.10), 1.225 + rnd.uniform(-0.02, 0.01)), (rnd.uniform(0.02, 0.05), rnd.uniform(0.02, 0.04), 0.012), moss) for x in (-1, 1) for _ in range(5)])
    f.blood = None; f.moves, f.guard = haunt(dict(rig_.STAND, spine=(14, 0, 0), head=(-14, 0, 8), handR=(-0.46, -0.36, 1.06), handL=(0.46, -0.36, 1.06), haftR=(-0.3, -0.6, 0.7), haftL=(0.3, -0.6, 0.7), kneeL=(0.6, -1, 0.2), kneeR=(-0.6, -1, 0.2))); return f


def dull_(hex, k): return sum(int(((hex >> s) & 255) * k) << s for s in (16, 8, 0))


def lean_body(P, J):
    """A lean beast on hocked legs: deep chest, hollow flanks, long hard muscles, three claws on every foot. Cut by someone who had looked at dogs."""
    M = mirror(P); g = float(J["chest"][2]) * 100; at = lambda n: np.array(J[n]) * 100; s, e, w, h, k, hk = (at(n) for n in ("shoulder", "elbow", "wrist", "hip", "knee", "hock")); line = lambda pts, r=0.1: limb(M, pts, (r,) * len(pts))
    d = animal_body(P, J, 0.80, 1.06, 0.66, 0.80, "claw", None); d = melt(d, limb(M, [(3, 5, g + 26), (12, 3, g + 25), s + (-2, 1, 5)], (6.5, 6.0, 4.5)), 3); d = melt(d, egg(M, (4, 0.5, g - 12), (9.6, 10.0, 13.0)), 4)  # the flanks run from the ribs into the hips
    d = melt(d, egg(M, (7.0, -10.5, g + 13), (8.4, 5.2, 6.2), (8, 0, 16)), 2.6); d = melt(d, egg(M, s + (2.0, -1, 0), (7.4, 8.0, 8.8)), 2.0)
    d = melt(d, egg(M, s + (e - s) * 0.55 + (0.5, -2.6, 1), (4.4, 4.6, 8.0), (0, -35, 0)), 2.0); d = melt(d, egg(M, e + (w - e) * 0.28 + (1.4, 0, 1), (4.4, 4.8, 8.6), (0, -30, 0)), 2.0)
    for i in range(5): d = clay.crease(d, line([(5.5, -12.5 + 0.8 * i, g + 5 - 4.4 * i), (12, -8.0 + 0.8 * i, g + 7 - 4.4 * i), (15.0, 1, g + 10.5 - 4.4 * i)]), 1.1, 0.85)
    d = clay.crease(d, line([(0, -14, g + 20), (0, -12, g + 4), (0, -10, g - 24)]), 1.2, 0.8); d = clay.crease(d, line([(0, -14, g + 6), (6, -12, g + 4), (9, -10, g - 2), (9.5, -8, g - 16), (6, -9, g - 25)]), 1.4, 0.9)
    for i in range(3): d = clay.crease(d, line([(0, -12, g - 3 - 6.4 * i), (4, -11.5, g - 2.6 - 6.4 * i), (8.5, -9, g - 3.8 - 6.4 * i)]), 1.0, 0.55)
    d = clay.crease(d, line([(1, -13, g + 23), (10, -10, g + 25), s + (-1, -5, 5)]), 1.6, -1.2); d = melt(d, egg(M, h + (k - h) * 0.40 + (1.5, -2.5, 0), (5.6, 6.2, 12.0), (28, 0, 0)), 3.0); d = melt(d, egg(M, k + (0, -2.4, 1), (3.8, 3.4, 4.2)), 1.6); d = clay.crease(d, line([k + (0, 4, -4), hk + (0, 4, 2)]), 1.2, -1.0)
    return d + 0.13 * np.sin(P[:, 0] * 2.1 + 1.3 * np.sin(P[:, 2] * 0.7)) * np.sin(P[:, 1] * 2.3 + P[:, 2] * 0.5) * np.sin(P[:, 2] * 1.9)  # the marks of the chisel


def grotesque(P, f):
    """A beast's head as masons cut them for a gutter: deep brows, hollow cheeks, a wrinkled nose, a beard of stone."""
    M = mirror(P); d = animal_shape(P, f); line = lambda *pts: limb(M, pts, (0.1,) * len(pts)); d = melt(d, egg(M, (6.4, -4.6, -0.4), (2.2, 3.2, 1.5), (0, 20, -20)), 0.9); d = carve(d, egg(M, (7.0, -5.6, -4.2), (2.0, 3.6, 1.9)), 1.2)
    d = melt(d, egg(M, (2.5, -14.2, -0.4), (1.5, 1.9, 1.3)), 0.7); d = carve(d, egg(M, (2.7, -15.8, -0.5), (0.7, 0.9, 0.6)), 0.3)
    for i in range(3): d = clay.crease(d, line((0, -9.4 - 1.5 * i, 3.6 - 0.45 * i), (2.6, -8.9 - 1.5 * i, 2.8 - 0.45 * i), (4.4, -8.0 - 1.5 * i, 0.4 - 0.5 * i)), 0.42, 0.75)
    for i in range(3): d = clay.crease(d, line((0.2, -6.9 + 0.9 * i, 6.0 + 0.9 * i), (3.0, -6.3 + 0.9 * i, 6.7 + 0.9 * i), (5.8, -4.0 + 0.9 * i, 6.0 + 0.9 * i)), 0.42, 0.65)
    d = melt(d, limb(M, [(0.6, -9.4, -5.6), (0.8, -10.2, -8.6), (0.4, -9.6, -11.6)], (1.7, 1.2, 0.3)), 1.0)
    if kit.fine: d = carve(d, egg(M, (0, 5, -16.5), (10, 10, 7.5)), 1.0)  # near by the neck ends round inside the iron collar, not in a flat cut before the chest
    return d


def haunt(guard, high=0.52):
    """All five moves for heavy things with legs, arms and wings: they hang in the air by force of will, drop on the enemy, and fall like what they are."""
    g = {**rig_.STAND, **guard}; low = dict(footL=(0.02, 0.10, 0.10), footR=(-0.02, 0.02, 0.05), stepL=(38, 0, 0), stepR=(34, 0, 0)); g.update(low, root=(0, 0, high)); h = high
    def flap(t, big=1.0, mid=16): a = TAU * t; return dict(wing=(mid + 34 * math.cos(a) * big, 4 + 18 * math.cos(a - 0.9) * big, 2 + 16 * math.cos(a - 1.7) * big), wrist=(6 + 10 * max(0, -math.sin(a)), -8 * max(0, -math.sin(a)), 18 * max(0, -math.sin(a))))
    air = lambda z, y=0.0: dict(root=(0, y, z), footL=(0.02, y + 0.10, z + 0.10), footR=(-0.02, y + 0.02, z + 0.05))
    def idle(t): z = h - 0.06 * math.cos(TAU * t - 0.4); return {**g, **flap(t), **air(z), "spine": (14 + 3 * math.sin(TAU * t), 0, 0), "head": (-14 - 3 * math.sin(TAU * t), 0, 8 + 4 * math.sin(TAU * t - 1))}
    def go(t): z = h - 0.15 * math.cos(TAU * t - 0.4); return {**g, **flap(t, 1.55, -8), **air(z), "hips": (26, 0, 0), "spine": (18, 0, 0), "head": (-34, 0, 0), "stepL": (60, 0, 0), "stepR": (54, 0, 0), "footL": (0.02, 0.34, z + 0.26), "footR": (-0.02, 0.26, z + 0.20)}
    base = {**g, **flap(0)}; feet = dict(stepL=(-14, 0, 0), stepR=(-14, 0, 0)); K = lambda *rows: moves.keys(base, *rows)
    attack = K((0, {}), (1 / 8, dict(air(h + 0.10, 0.06), wing=(-22, -10, -12))), (2 / 8, dict(air(h + 0.26, 0.16), wing=(56, 22, 12), spine=(-10, 0, -16), head=(8, 0, 12), handR=(-0.54, 0.02, 1.56), handL=(0.44, -0.30, 1.30), haftR=(-0.3, 0.3, 1), haftL=(0.3, -0.3, 1))), (3 / 8, dict(root=(0, -0.16, h + 0.02), footL=(0.04, -0.34, h + 0.02), footR=(-0.04, -0.14, h + 0.08), stepL=(-20, 0, 0), stepR=(-10, 0, 0), wing=(52, 24, 20), wrist=(20, 0, 20), hips=(-4, 0, -10), spine=(4, 0, -26), head=(-4, 0, 20), handR=(-0.50, 0.06, 1.74), handL=(0.40, -0.42, 1.16), haftR=(-0.2, 0.2, 1), haftL=(0.2, -0.6, 0.6))),
        (4 / 8, dict(feet, root=(0, -0.46, 0.0), footL=(0.05, -0.66, 0.04), footR=(-0.05, -0.36, 0.0), hips=(12, 0, 6), spine=(26, 0, 20), head=(-26, 0, -14), wing=(34, 16, 12), wrist=(10, 0, 10), handR=(-0.10, -0.74, 1.22), handL=(0.48, 0.02, 0.96), haftR=(0.2, -1, 0.2), haftL=(0.4, 0.3, -0.4), elbowR=(-1, 0.1, 0.1))), (5 / 8, dict(root=(0, -0.52, -0.12), footL=(0.05, -0.66, 0.0), footR=(-0.05, -0.36, 0.0), stepL=(0, 0, 0), stepR=(0, 0, 0), hips=(16, 0, 12), spine=(34, 0, 34), head=(-30, 0, -26), wing=(14, 0, 0), wrist=(16, 0, 14), handR=(0.30, -0.56, 0.86), handL=(0.50, 0.14, 1.02), haftR=(0.9, -0.5, -0.5), haftL=(0.4, 0.3, -0.4))), (6 / 8, dict(air(0.16, -0.30), wing=(48, 18, 10))), (7 / 8, dict(air(h - 0.08, -0.08), wing=(-20, -8, -12))), (1, {}))
    hit = K((0, dict(air(h - 0.02, 0.12), spine=(-14, 6, -10), head=(-10, 8, 10), wing=(50, 30, 20), wrist=(14, 0, 20))), (1 / 3, dict(air(h - 0.18, 0.10), spine=(24, -4, 0), wing=(-14, 0, 6))), (2 / 3, dict(air(h - 0.06, 0.03), wing=(20, 6, 0))), (1, {}))
    stiff = dict(wing=(34, 14, 6), wrist=(26, 16, 20), kneeL=(0.6, -1, 0.2), kneeR=(-0.6, -1, 0.2))  # turned to stone in the air, it drops like a block and rolls on its back
    die = K((0, dict(stiff, **air(h, 0.06), spine=(-10, 0, 0))), (1 / 6, dict(stiff, **air(h * 0.62, 0.08))), (2 / 6, dict(stiff, root=(0, 0.06, -0.08), footL=(0.02, 0.0, 0), footR=(-0.02, 0.0, 0), stepL=(0, 0, 0), stepR=(0, 0, 0), hips=(-8, 6, 0))), (3 / 6, dict(stiff, root=(0, 0.16, -0.30), hips=(-46, 12, 0), footL=(0.02, -0.20, 0.12), footR=(-0.02, -0.16, 0.16), stepL=(-40, 0, 0), stepR=(-44, 0, 0))), (4 / 6, dict(stiff, root=(0, 0.28, -0.53), hips=(-82, 12, 0), footL=(0.04, -0.34, 0.30), footR=(-0.04, -0.28, 0.36), stepL=(-70, 0, 0), stepR=(-76, 0, 0), wing=(4, 0, 0))), (5 / 6, dict(stiff, root=(0, 0.28, -0.55), hips=(-84, 13, 0), footL=(0.04, -0.34, 0.28), footR=(-0.04, -0.28, 0.34), stepL=(-70, 0, 0), stepR=(-76, 0, 0), wing=(2, 0, 0))), (1, dict(stiff, root=(0, 0.28, -0.55), hips=(-84, 13, 0), footL=(0.04, -0.34, 0.28), footR=(-0.04, -0.28, 0.34), stepL=(-70, 0, 0), stepR=(-76, 0, 0), wing=(2, 0, 0))))
    return dict(idle=idle, walk=go, attack=attack, hit=hit, die=lambda t: die(min(1.0, 1.15 * t))), base


class Coach:
    """A coach and its horses, each on bones of its own: `nags` holds the controls of every horse, `frame`, `lean`, `roll` and `off` move the coach."""
    def __init__(self, J, spots, wheels, home=(0, 1.55, 0.95)):
        A = rig_.A; self.fat, self.springs, self.skirt, self.clear, self.legs, self.arms = {}, [], {}, 0.1, 1.0, 1.0; h = A(*home); self.bones = {"trunk": (None, h, h + (0, 0.3, 0))}; self.J = dict(trunk=h); self.spots = [A(*p) for p in spots]; self.nags = [Steed(J) for _ in spots]; [setattr(s, "steed", s) for s in self.nags]; self.wheels = {n: A(*v) for n, v in wheels.items()}
        for k, (s, p) in enumerate(zip(self.nags, self.spots)): self.bones.update({f"{n}.{k}": (up and f"{up}.{k}", a + p, b + p) for n, (up, a, b) in list(s.bones.items())})
        self.bones.update({n: ("trunk", v, v + (0, 0, 0.2)) for n, v in self.wheels.items()}); self.bones["pole"] = ("trunk", A(0, 0.55, 0.72), A(0, -2.6, 0.80))
    hang = Biped.hang

    def harness(self, f, k, build_):
        """Lets `build_` dress horse number `k` as a beast of its own and takes all of it over. The reins run up to the empty seat."""
        p = self.spots[k]; sub = Body(self.nags[k]); hand_ = rig_.A(0.02, 0.52, 1.24) - p; sub.rig.bones["handL"] = ("trunk", hand_, hand_ + (0, 0, 0.1)); sub.rig.haft = {"L": (rig_.A(0, 0, 1), rig_.A(0, 0, 0))}; build_(sub); m = Matrix.Translation(V(p)); have = {n[:-len(f".{k}")] for n in self.bones if n.endswith(f".{k}")}
        for n, (up, a, b) in sub.rig.bones.items():
            if n not in have and n != "handL": self.bones[f"{n}.{k}"] = (f"{up}.{k}", a + p, b + p)
        for name, stiff, damp, weight in sub.rig.springs: self.springs.append((f"{name}.{k}", stiff, damp, weight)); self.__dict__.setdefault("limits", {})[f"{name}.{k}"] = sub.rig.__dict__.get("limits", {}).get(name)
        for o, weigh, whole in sub.ties:
            if o.type == "MESH": o.data.transform(m)
            else: Q = np.empty(len(o.data.points) * 3, np.float32); o.data.points.foreach_get("position", Q); o.data.points.foreach_set("position", (Q.reshape(-1, 3) + p).astype(np.float32).ravel())
            f.ties.append((o, lambda P, weigh=weigh: {"trunk" if n == "handL" else f"{n}.{k}": v_ for n, v_ in weigh(P - p).items()}, whole))

    def solve(self, c):
        c = {**rig_.STAND, **c}; B, T, A = self.bones, rig_.turn, rig_.A; F = T(*c["lean"]); at = B["trunk"][1] + A(*c["frame"]); out = {"trunk": (F, at)}; off = c["off"][0]
        for n, v in self.wheels.items(): s = np.sign(v[0]); q = at + F @ (v - B["trunk"][1]); q = q + A(s * 0.35 * off * (s < 0), 0, 0); q[2] = max(q[2], 0.03) if off else q[2]; out[n] = (F @ T(c["roll"][0]), q)
        out["pole"] = (T(c["post"][0]) if off else F, at + F @ (B["pole"][1] - B["trunk"][1]))
        for k, (s, p) in enumerate(zip(self.nags, self.spots)): out.update({f"{n}.{k}": (R_, q + p) for n, (R_, q) in s.solve(c["nags"][k]).items()})
        return out


def coach_body(f, team):
    """Black lacquer, silver lamps, drawn curtains, and a cloth over the seat where no coachman sits."""
    lac, st, ir = paint(0x1f1c22, kind="bone", rough=0.28), silver(), wrought(); c = 1.62; ring_ = lambda z, a, b, n=64: [V((k * a * math.cos(q), c + k * b * math.sin(q), z)) for q in np.linspace(0, TAU, n, endpoint=False) for k in [(abs(math.cos(q)) ** 7 + abs(math.sin(q)) ** 7) ** (-1 / 7)]]; rows = [(0.66, 0.26, 0.46), (0.70, 0.36, 0.62), (0.82, 0.44, 0.72), (1.02, 0.48, 0.77), (1.24, 0.50, 0.79), (1.88, 0.53, 0.83)]
    f.on("trunk", loft([ring_(*r_) for r_ in rows], lac), loft([ring_(*r_) for r_ in ((1.87, 0.58, 0.88), (1.92, 0.59, 0.89), (1.98, 0.54, 0.83), (2.06, 0.36, 0.60), (2.09, 0.10, 0.20))], lac), [tube((lambda r_: r_ + r_[:1])(ring_(z, a, b)), [0.012] * 65, st, seg=8, n=1) for z, a, b in ((1.245, 0.507, 0.797), (1.895, 0.592, 0.892), (0.835, 0.448, 0.728))], [spike((x * 0.52, c + y * 0.80, 1.94), (0, 0, 1), 0.10, 0.026, st) for x in (-1, 1) for y in (-1, 1)])
    for x in (-1, 1):  # a door with a window on each side, the curtain drawn, and two smaller windows
        for y, a in ((0.0, 0.19), (-0.50, 0.135), (0.50, 0.135)):
            arch = [(-a, 1.30), (a, 1.30), (a, 1.62)] + [(a * math.cos(q), 1.62 + 0.15 * math.sin(q)) for q in np.linspace(0.3, math.pi - 0.3, 7)] + [(-a, 1.62)]; at = lambda u, z, e: V((x * (0.502 + 0.030 * (z - 1.24) / 0.64 + e), c + y + u, z)); f.on("trunk", tube([at(u, z, 0.012) for u, z in arch + arch[:1]], [0.013] * (len(arch) + 1), st, seg=8, n=1)); n = 21
            P = [at(-a + 2 * a * j / (n - 1), 1.30 + (0.32 + 0.14 * math.sin(math.pi * j / (n - 1)) ** 0.6) * t, 0.006 + 0.008 * math.sin(j * 1.5)) for t in np.linspace(0, 1, 6) for j in range(n)]; o = mesh(P, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(5) for j in range(n - 1)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.004; f.on("trunk", o)
        f.on("trunk", tube([V((x * 0.512, c - 0.22, 1.26)), V((x * 0.500, c - 0.22, 0.86)), V((x * 0.500, c + 0.22, 0.86)), V((x * 0.512, c + 0.22, 1.26))], [0.008] * 4, st, seg=6, n=1), ball((x * 0.520, c - 0.17, 1.14), (0.014, 0.030, 0.014), st), aim(plate([(0, 0.10), (0.075, 0.07), (0.065, -0.03), (0, -0.10), (-0.065, -0.03), (-0.075, 0.07)], 0.014, st, 0.004), (x * 0.507, c, 1.05), (0, 0, 1), 90))
        p = V((x * 0.60, c - 0.80, 1.44)); f.on("trunk", box((0.11, 0.11, 0.18), tuple(p), paint(0xffc870, glow=1.6), 0.012), [box((0.125, 0.125, 0.022), tuple(p + V((0, 0, z))), st, 0.006) for z in (-0.10, 0.10)], [tube([p + V((a, b, -0.10)), p + V((a, b, 0.10))], [0.007] * 2, st, seg=6) for a in (-0.055, 0.055) for b in (-0.055, 0.055)], spike(p + V((0, 0, 0.10)), (0, 0, 1), 0.13, 0.045, st), tube([p + V((-x * 0.02, 0.03, 0)), p + V((-x * 0.09, 0.10, 0.02))], [0.012] * 2, ir, seg=8))
        for y, s in ((0.70, -1), (2.46, 1)): f.on("trunk", tube([(x * 0.34, y, 0.46), (x * 0.34, y + s * 0.16, 0.62), (x * 0.34, y + s * 0.12, 0.90), (x * 0.34, y - s * 0.06, 0.96), (x * 0.36, y - s * 0.24, 0.86)], [(0.014, 0.030)] * 5, ir, seg=10, n=7, side=(1, 0, 0)))
    f.on("trunk", [balk((x * 0.24, 0.62, 0.50), (x * 0.24, 2.56, 0.56), 0.034, 0.044, ebony()) for x in (-1, 1)], [tube([(-0.56, y, z), (0.56, y, z)], [0.030] * 2, ir, seg=12, n=1) for y, z in ((0.70, 0.40), (2.42, 0.54))], box((0.78, 0.40, 0.06), (0, 0.58, 1.02), ebony(), 0.02), [tube([(x * 0.34, 0.80, 0.80), (x * 0.34, 0.58, 1.00)], [0.022] * 2, ir, seg=8) for x in (-1, 1)])
    if not kit.fine: f.on("trunk", loft([ring_(*r_) for r_ in ((1.975, 0.50, 0.78), (2.00, 0.50, 0.78), (2.075, 0.37, 0.61), (2.105, 0.11, 0.21))], team))  # on the board a pall in the side's colour lies on the roof: from above the roof is most of the coach
    n, m = 14, 49; P = []  # the cloth over the driver's seat
    for i in range(n):
        for a in np.linspace(0, TAU, m, endpoint=False): t = i / (n - 1); k = (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** (-1 / 5); r = min(1, t * 2.6); down = max(0, t - 0.38) / 0.62; P.append(V((0.40 * r * k * math.cos(a) * (1 + 0.05 * down * math.sin(11 * a)), 0.58 + 0.24 * r * k * math.sin(a) * (1 + 0.05 * down * math.sin(11 * a)), 1.17 - 0.02 * r - 0.40 * down - 0.02 * down * math.cos(9 * a))))
    o = mesh(P, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)], team); o.modifiers.new("t", "SOLIDIFY").thickness = 0.012; f.on("trunk", o, tube(P[-m:] + P[-m:-m + 1], [0.014] * (m + 1), st, seg=8, n=1))
    glove = V((-0.545, c - 0.10, 1.36)); f.on("trunk", [tube([glove + V((0.02, 0, -0.02)), glove + V((-0.012, 0.016 * i, 0.02)), glove + V((-0.004, 0.020 * i, 0.075))], [0.012, 0.010, 0.007], paint(0xe2dccf), seg=8, n=4) for i in (-1.5, -0.5, 0.5, 1.5)])  # somebody looks out


def black_coach(v):
    """Four black horses, no coachman, curtains drawn. It always arrives exactly when it should."""
    w = "abcd".index(v); spots = [(x * 0.40, y, 0) for y in (-0.72, -2.52) for x in (-1, 1)]; C = {n: (x * 0.62, y, r) for n, x, y, r in (("wheelFL", 1, 0.70, 0.40), ("wheelFR", -1, 0.70, 0.40), ("wheelBL", 1, 2.42, 0.54), ("wheelBR", -1, 2.42, 0.54))}; g = Coach(HORSE, spots, C); f = Body(g); f.w = w; f.size = 0.56; f.spill = 0.7; team, st = paint(TEAM), silver(); coach_body(f, team); [f.on(n, black_wheel(c[2], 0.060, 10 if c[2] < 0.5 else 12, c)) for n, c in C.items()]
    def dress(sub, k):
        horse(sub, ((0x231f21, 0x181517), (0x2a2526, 0x1c191a), (0x1f1c22, 0x151318), (0x262122, 0x1a1617))[k], 0x121013, 0.3, girth=0.98, leg=0.98, seed=k); tack(sub, leather(0x2a2222), None, saddle=False); J = sub.rig.J; P0 = V(J["poll"]); top = P0 + V((0, 0.02, 0.09)); sub.rig.hang("plume", "muzzle", tuple(top), tuple(top + V((0, 0.16, 0.26))), 40, 5, 0.3); sub.by(lambda P: (lambda t: {"muzzle": 1 - t, "plume": t})(np.clip(np.linalg.norm(P - np.array(top), axis=1) / 0.14, 0, 1)), crest(hair_paint(TEAM), [(top + V((0.012 * i, 0, 0)), (0.12 * i, 0.10 + 0.1 * abs(i), 1.0)) for i in (-1, 0, 1)], 0.34, seed=k)); sub.on("muzzle", ball(top, (0.022, 0.022, 0.018), st))
        a, b = V(J["neck"]), V(J["neck2"]); d = (b - a).normalized(); c_ = a.lerp(b, 0.05); n_ = d.cross(V((1, 0, 0))); sub.on("trunk", tube([c_ + V((1, 0, 0)) * math.sin(q) * 0.215 + n_ * math.cos(q) * 0.30 for q in np.linspace(0, TAU, 40)], [(0.050, 0.034)] * 40, team, seg=10, n=1, side=tuple(d)), tube([c_ + V((1, 0, 0)) * math.sin(q) * 0.232 + n_ * math.cos(q) * 0.318 + d * 0.012 for q in np.linspace(0, TAU, 40)], [0.012] * 40, st, seg=8, n=1)); blanket(sub, paint(0x2a2630), 1.8, 0.34, 0.26, st); sub.on("trunk", [tube([(s * 0.235, -0.48, 1.12), (s * 0.300, 0.05, 1.10), (s * 0.27, 0.80, 0.98)], [(0.008, 0.022)] * 3, leather(0x2a2222), seg=8, side=(0, 0, 1)) for s in (-1, 1)])
    for k in range(4): g.harness(f, k, lambda sub, k=k: dress(sub, (k + w) % 4))
    f.on("pole", tube([(0, 0.60, 0.72), (0, -1.0, 0.76), (0, -3.0, 0.84)], [0.036, 0.032, 0.026], ebony(), seg=12, n=4), [tube([(-0.62, y, z), (0.62, y, z)], [0.022] * 2, ebony(), seg=10, n=1) for y, z in ((0.42, 0.74), (-1.30, 0.78))])
    gal, base = hunt("slam", 0.42); each = lambda name, t, late=0.0: [gal[name](min(1.0, max(0.0, t - late * (k // 2)))) for k in range(4)]; calm = lambda t: [moves.shift(gal["idle"]((t + 0.23 * k) % 1.0), hoofFL=(0, -0.10 * max(0, math.sin(TAU * t)), 0.16 * max(0, math.sin(TAU * t))) if k == 2 + w % 2 else (0, 0, 0)) for k in range(4)]; run = lambda t: [gal["walk"]((t + 0.27 * k) % 1.0) for k in range(4)]; K = lambda *rows: moves.keys({}, *rows)
    def with_(m, nags): return lambda t: {**m(t), "nags": nags(t)}
    def dead(t):  # each pair falls outwards, away from the pole
        out = []
        for k in range(4):
            c = gal["die"](min(1.0, max(0.0, t * 1.15 - 0.08 * (k // 2)))); m = 1 if k % 2 else -1; x, y, z = c["trunk"]; far = (0.24, 0.42, 0.50, 0.30)[k]; go = min(1, t * 2.2); c = dict(c, trunk=(far * m * go, y + (0.10, -0.16, 0.14, -0.08)[k] * go, z), tilt=(c["tilt"][0], m * c["tilt"][1], (14, -9, -16, 11)[k] * go)); out.append(c)
        return out
    f.moves = dict(idle=with_(lambda t: dict(frame=(0, 0, 0.006 * math.sin(TAU * t)), lean=(0, 0.6 * math.sin(TAU * t), 0)), calm), walk=with_(lambda t: dict(frame=(0, 0, 0.018 * math.sin(2 * TAU * t)), lean=(1.0 * math.sin(2 * TAU * t + 1), 1.6 * math.sin(TAU * t), 0), roll=(120 * t, 0, 0)), run),
                   attack=with_(K((0, {}), (1 / 8, dict(frame=(0, 0.04, 0))), (2 / 8, dict(frame=(0, 0.16, 0), lean=(-3, 0, 0), roll=(-24, 0, 0))), (3 / 8, dict(frame=(0, 0.02, 0), lean=(-3, 0, 0))), (4 / 8, dict(frame=(0, -0.36, 0.07), lean=(3, 3, 0), roll=(56, 0, 0))), (5 / 8, dict(frame=(0, -0.42, 0.02), lean=(5, -3, 0), roll=(66, 0, 0))), (6 / 8, dict(frame=(0, -0.16, 0), lean=(1, 1, 0), roll=(20, 0, 0))), (7 / 8, dict(frame=(0, -0.05, 0), roll=(6, 0, 0))), (1, {})), lambda t: each("attack", t)), hit=with_(K((0, dict(lean=(-3, 14, 0), frame=(0.05, 0.12, 0.07), roll=(-14, 0, 0))), (1 / 3, dict(lean=(2, -7, 0), frame=(0, 0.10, 0.01), roll=(-12, 0, 0))), (2 / 3, dict(lean=(0, 3, 0), frame=(0, 0.04, 0), roll=(-4, 0, 0))), (1, {})), lambda t: each("hit", t)),
                   die=with_(K((0, dict(lean=(0, 6, 0), frame=(0, 0.02, 0.02))), (1 / 6, dict(lean=(4, 20, 0), frame=(0.06, -0.06, 0.04), off=(0.3, 0, 0), post=(4, 0, 0))), (2 / 6, dict(lean=(5, 48, 4), frame=(0.22, -0.10, -0.04), off=(0.7, 0, 0), post=(10, 0, 0))), (3 / 6, dict(lean=(4, 82, 7), frame=(0.40, -0.10, -0.36), off=(1, 0, 0), post=(14, 0, 0))), (4 / 6, dict(lean=(3, 88, 8), frame=(0.44, -0.10, -0.42), off=(1, 0, 0), post=(14, 0, 0))), (1, dict(lean=(3, 88, 8), frame=(0.44, -0.10, -0.42), off=(1, 0, 0), post=(14, 0, 0)))), dead))
    f.guard = f.moves["idle"](0); return f


def fan(k=1.0):
    """Black sticks and silk in the side's colour, open."""
    n = 15; a = lambda i: math.radians(-62 + 124 * i / (n - 1)); fold = lambda i: 0.006 * (1 if i % 2 else -1); P = [V((r * math.sin(a(i)), fold(i), r * math.cos(a(i)))) * k for i in range(n) for r in (0.10, 0.17, 0.25)]; o = mesh(P, [(i * 3 + j, i * 3 + j + 1, (i + 1) * 3 + j + 1, (i + 1) * 3 + j) for i in range(n - 1) for j in range(2)], paint(TEAM), smooth=False); o.modifiers.new("t", "SOLIDIFY").thickness = 0.002; return [o] + [tube([V((0, fold(i) - 0.003, -0.02)) * k, V((0.245 * math.sin(a(i)), fold(i) - 0.004, 0.245 * math.cos(a(i)))) * k], [(0.0045 * k, 0.0016 * k), (0.0030 * k, 0.0014 * k)], paint(0x1a171a, kind="bone"), seg=6, n=1, side=(1, 0, 0)) for i in range(n)] + [tube([P[i * 3 + 2], P[i * 3 + 5]], [0.0032 * k] * 2, silver(), seg=6, n=1) for i in range(n - 1)]


def countess(v):
    """She founded the house and buried everyone who objected. Red gown, white gloves, no shadow."""
    w = "abcd".index(v); f = person(dict(ELF, head=(0, 0.02, 1.486)), (1.00, 0.07)); f.size = 1.10; g = f.rig; team, red, st = paint(TEAM), paint(0x5a0c18, rough=0.55), silver()
    if not kit.fine: team, red = paint(0x2b2026, rough=0.55), team  # on the board red is a side of its own, so there the gown is her side's
    stockings(f, leather(0x1a1617), r=(0.045, 0.055, 0.042)); bell(f, red, team, 0.245, 2 + w, 0x1a1216); y = on_front(f); f.skin(["spine", "chest"], [tube([(x * a, y(x * a, z) - 0.004, z) for a, z in ((0.070, 1.36), (0.055, 1.22), (0.022, 1.02))], [(0.005, 0.009)] * 3, st, seg=8, side=(1, 0, 0)) for x in (-1, 1)], [ball((0, y(0, z) - 0.005, z), (0.014, 0.007, 0.011), paint(0x8a0a14, kind="wet")) for z in np.linspace(1.06, 1.34, 5)])
    f.skin(["pelvis", "spine"], tube([(0.168 * math.cos(q), 0.02 + 0.136 * math.sin(q), 1.010 - 0.020 * max(0, -math.sin(q))) for q in np.linspace(0, TAU, 44)], [(0.030, 0.010)] * 44, team, seg=10, n=1, side=(0, 0, 1))); o, tie = flap(g, "front", (0.0, -0.150, 0.99), 0.075, 0.30, team, 3, rag=0.0); f.by(tie, o)
    kid = paint(0xb9b2a6); sleeves(f, kid, 0.88, glove=kid, grip=(1.25, 1.2), curl=(EASY, None)); [f.skin(["chest", f"arm{s}"], rumple(tube([joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), k) for k in (-0.18 if kit.fine else -0.10, 0.12, 0.36, 0.50)], [0.098 if kit.fine else 0.074, 0.112, 0.104, 0.062], red, seg=34, n=8), (joint(f, f"arm{s}"), joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), 0.3), joint(f, f"arm{s}").lerp(joint(f, f"fore{s}"), 0.5)), 0.012, 1)) for s in "LR"]
    lined_cape(f, paint(0x201b20), 0.05, 0.46, 4); stand_collar(f, paint(0x201b20), paint(TEAM), 0.30, 0.150, 0.85, 0.12, 0.100); f.on("chest", *fan_collar(st))
    h = visage(f, 1, "none" if kit.fine else "long", hairline=6.6 if kit.fine else 5.6, age=0.30, frown=0.12, jaw=0.82, chin=0.78, cheek=1.08, lip=0x8a1420, nose=0.76, nose_long=0.25, snub=0.2, fat=0.05, lid=0.36, long=1.0, iris=0xb8302a, neck=1.0, fair=0.8, her=1.0)
    if kit.fine: swept(f, h, HAIR[1], (0, 8.8, 12.0), w, 2.3); coil(f, h, HAIR[1], (0, 9.2, 12.4), (6.6, 5.0, 5.8), w); [ringlet(f, h, HAIR[1], [(x * 7.3, 1.6, -0.5), (x * 7.9, 0.6, -6.0), (x * 7.6, -0.4, -9.5)], 1.05, w + i) for i, x in enumerate((-1, 1))]
    wear(f, h, tiara(h, 2.9) if kit.fine else [place(o, (0, 0.2, 0.6), (0, 0, 0), 1.05) for o in tiara()]); wear(f, h, [tube([(x * 7.7, 0.8, -3.6), (x * 7.8, 0.6, -5.4)], [0.12, 0.12], st, seg=8) for x in (-1, 1)], [ball((x * 7.8, 0.6, -5.9), (0.42, 0.42, 0.62), paint(0x9a0a18, kind="wet")) for x in (-1, 1)])
    f.on("handL", held(g, "L", fan(1.10), 1.2)); spark(f, 0xe03038, 1.25); guard = dict(STAND, spine=(-3, 0, -4), head=(-2, 0, 12), hips=(0, 0, -8), handR=(-0.44, -0.40, 1.20), haftR=(-0.6, -0.4, 0.7), elbowR=(-1, 0.3, -0.5), handL=(0.30, -0.36, 1.12), haftL=(0.45, -0.10, 1), draw=(0, 0, 0)); march = dict(guard, handR=(-0.36, -0.30, 1.06)); f = settle(f, guard, march, moves.amend(moves.cast(guard), {3: dict(handL=(0.46, -0.30, 1.36)), 4: dict(handL=(0.52, -0.10, 1.20), haftL=(0.8, 0.1, 0.8)), 5: dict(handL=(0.52, -0.08, 1.18), haftL=(0.8, 0.1, 0.8))}), 1.1); f.moves["walk"] = moves.walk(march, 0.25, 0.08, sway=1.4, bounce=0.018, lean=3.0, arms=0.10); return f


def fan_collar(mat):
    """Silver wires that hold the collar up behind the head."""
    def on(u, t): q = math.pi + u * (math.pi - 0.85); r = 0.100 + 0.150 * t ** 1.4 - 0.013; return V((r * math.sin(q), 0.020 - (0.093 + 0.135 * t ** 1.4 - 0.013) * math.cos(q), 1.425 - 0.016 * math.cos(q) + 0.30 * t * (0.80 + 0.20 * math.cos(math.pi * u) + 0.12 * abs(u) ** 6)))  # the same sheet as `stand_collar`
    return [tube([on(u, t) for t in np.linspace(0.05, 0.97, 9)], [0.0034 - 0.0010 * i / 8 for i in range(9)], mat, seg=6, n=2) for u in np.linspace(-0.86, 0.86, 9)] + [ball(on(u, 0.98), 0.0062, mat) for u in np.linspace(-0.86, 0.86, 9)]


def alone(lens, look, change, facing, at=(0, 0, 0), more=(), **k): return {**salon({}, {}, {}), "lens": lens, "look": look, "who": [("a", change, facing, at), *more], **k}
cup_bearers.card = salon(dict(handR=(-0.20, -0.44, 1.20), haftR=(0, 0, 1), handL=(0.38, -0.26, 0.98)), dict(handR=(-0.30, -0.36, 1.24)), dict(handR=(-0.30, -0.36, 1.24)))
dire_wolves.card = alone(118, (0.06, 0, 1.08), dict(bite=(20, 0, 0), crane=(-4, 0, -28)), 30, (0.12, -0.3, 0), [("b", dict(bite=(6, 0, 0), crane=(-4, 0, 8)), -22, (-0.80, 1.3, 0)), ("c", dict(crane=(-6, 0, 0)), 34, (0.95, 1.7, 0))], close=0)
night_organ.card = alone(120, (0.0, 0, 1.40), dict(crew=(0, 0.76, 0), spine=(18, 0, -25), head=(-10, 0, -55), handR=(-0.20, -0.66, 1.07), handL=(0.22, -0.66, 1.07), haftR=(1, -0.2, -0.1), haftL=(-1, -0.2, -0.1)), 100, (0.35, 0, 0), close=0.15)
chandelier.card = alone(120, (0.04, 0, 1.40), dict(crew=(1.00, -0.46, -16), beam=(0, 0, 0), handR=(-0.36, -0.24, 1.10), haftR=(-0.12, 0.05, 1), elbowR=(-1, 0.4, -0.5), draw=(0, 1, 0), handL=(0.20, -0.10, 1.02), haftL=(0.3, 0.2, 1), elbowL=(1, 0.5, -0.2)), 24, (-0.24, 0.1, 0), close=0.20)
bat_cloud.card = alone(235, (0.0, 0, 1.06), dict(wave=(0.10, 1.0, 0)), 24, (0, -0.2, 0), close=0)
gargoyles.card = alone(112, (0.0, 0, 1.62), dict(root=(0, 0, 0.40), wing=(24, 10, 4), head=(-16, 0, -18), handR=(-0.40, -0.44, 1.16), handL=(0.44, -0.40, 1.00)), 30, (0.02, -0.3, 0), [("b", dict(wing=(34, 10, 0), root=(0, 0, 0.62)), -20, (-0.98, 1.5, 0)), ("c", dict(wing=(10, 10, 0), root=(0, 0, 0.55), head=(-14, 0, -10)), -12, (1.0, 1.3, 0))], close=0)
black_coach.card = alone(138, (0.30, 0, 0.45), {}, 26, (0.0, 0.2, 0), close=0, **{"from": (0.0, -9.0, 1.9)})
countess.card = alone(178, (0.02, 0, 1.68), dict(handR=(-0.34, -0.42, 1.14), handL=(0.30, -0.40, 1.16), haftL=(0.30, -0.1, 1), head=(-2, 0, -14), hips=(0, 0, 8)), 14, close=0.32)
UNITS = (cup_bearers, dire_wolves, night_organ, chandelier, bat_cloud, gargoyles, black_coach, countess)
