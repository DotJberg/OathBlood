"""War machines and the people who serve them. A new one is its joints, its timber, and `serve` for the moves."""
from outfit import *
from rig import Crewed


def oak(shade=0): return paint((0x7a5836, 0x6a4b2d, 0x8a6842)[shade % 3], kind="leather", grain=0.9)


def balk(a, b, w=0.045, h=None, mat=None, soft=0.008):
    """A squared beam from a to b, its edges worn."""
    a, b = V(a), V(b); d = b - a; o = box((w * 2, (h or w) * 2, d.length), (0, 0, 0), mat or oak(), soft); side = V((1, 0, 0)) if abs(d.normalized().x) < 0.8 else V((0, 1, 0)); z = d.normalized(); y = z.cross(side).normalized(); x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = (a + b) / 2; o.data.transform(m); return o


def wheel(r=0.30, w=0.05, spokes=8, at=(0, 0, 0), solid_=False):
    """On an axle along X."""
    c = V(at); q_ = np.linspace(0, 6.283, 33); ring = lambda k, x: [c + V((x, math.cos(q) * r * k, math.sin(q) * r * k)) for q in q_]; out = [tube(ring(0.90, 0), [(w * 0.5, r * 0.10)] * 33, oak(1), seg=8, n=1, side=(1, 0, 0)), tube(ring(1.0, 0), [(w * 0.56, 0.007)] * 33, iron(), seg=8, n=1, side=(1, 0, 0)), tube([c + V((-w * 1.1, 0, 0)), c + V((w * 1.1, 0, 0))], [r * 0.19] * 2, oak(2), seg=18, n=2), tube([c + V((-w * 1.4, 0, 0)), c + V((w * 1.4, 0, 0))], [r * 0.09] * 2, iron(), seg=12, n=1)]
    if solid_: return out + [tube([c + V((-w * 0.36, 0, 0)), c + V((w * 0.36, 0, 0))], [r * 0.86] * 2, oak(0), seg=36, n=1, round_ends=False)]
    return out + [tube([c + V((0, math.cos(q) * r * 0.15, math.sin(q) * r * 0.15)), c + V((0, math.cos(q) * r * 0.88, math.sin(q) * r * 0.88))], [(w * 0.30, r * 0.065)] * 2, oak(i), seg=8, n=1, side=(1, 0, 0)) for i in range(spokes) for q in [6.283 * i / spokes]]


def rope(pts, r=0.011, mat=None): return tube(pts, [r] * len(pts), mat or paint(0xb79c68, kind="leather", grain=0.8), seg=8, n=3)


def coil(a, b, r, turns=6, thick=0.013):
    """Rope wound round the line from a to b."""
    a, b = V(a), V(b); z = (b - a).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); n = turns * 14; return rope([a.lerp(b, i / n) + (x * math.cos(6.283 * i / 14) + y * math.sin(6.283 * i / 14)) * r for i in range(n + 1)], thick)


def enlarge(f, k, since=0):
    """Makes a machine that was built to the measure of its crew `k` times larger: all that was tied from number `since` on, and its joints. Call it before `serve`."""
    g, B = f.rig, f.rig.bones; g.wheels = {n: c * k for n, c in g.wheels.items()}; g.slack = getattr(g, "slack", 0) * k
    for o, _, _ in f.ties[since:]: o.data.transform(Matrix.Scale(k, 4))
    for n in ("post", "beam", "load", "snap", *g.wheels):
        if n in B: b, *at = B[n]; B[n] = (b, *(np.asarray(p) * k for p in at))


def mate(f, other, pose, at, yaw=0.0, bone=None, **act):
    """A second person at the machine of `f`, built and dressed like any other, who stands on its frame in `pose` and has moves of their own; when it breaks they fall off it backwards (or stand on `bone`, if the unit moves that itself). `act`: moves in place of the usual ones, attack=…, die=…. Call it after the head of `f` is made: a card looks at the first head."""
    other.size = 1.0; other.freeze(); g = {**R.STAND, **pose}; struck = moves.hit(g, 1.3); acts = dict(idle=moves.idle(g, 1.7), attack=lambda t: g, hit=struck, die=moves.die(g, way=0)); acts["walk"] = lambda t: moves.shift(dict(g), spine=(4 * math.sin(12.566 * t), 0, 5 * math.sin(6.283 * t)), root=(0.02 * math.sin(6.283 * t), 0, -0.02 + 0.015 * math.sin(12.566 * t))); acts.update(act)
    g_, whole = f.rig, f.rig.solve; f.guests = [(o,) for o, *_ in other.parts]
    if not bone: q = np.array(at, float); g_.bones["mate"] = ("frame", q, q + (0, 0, 0.2)); back = R.turn(yaw=yaw) @ np.array((0, 1.0, 0))
    def solve(c):
        out = whole(c)
        if not bone: M, p = out["frame"]; u = min(1.0, max(c.get("off", (0, 0, 0))[0], 0.0)); r = c.get("lean", (0, 0, 0)); o = p + M @ (q - f.rig.bones["frame"][1]) + back * 0.45 * u; o[2] *= 1 - u; out["mate"] = ((M if u == 0 else np.eye(3)) @ R.turn(-0.5 * r[0], -0.5 * r[1]), o)
        else: out["mate"] = out[bone]
        out["mate does"] = c.get("mate", g); return out
    def freeze():
        for n, m in acts.items(): f.moves[n] = (lambda old, m: lambda t: {**old(t), "mate": m(t)})(f.moves[n], m)
        return type(f).freeze(f)
    def points(pose, facing=0.0, at=(0, 0, 0), floor=True, every=1):  # his points come after those of the machine and its first crewman
        M, p = pose["mate"]; Q = other.points(R.play(other.rig, lambda t: pose["mate does"], 1, False)[0], yaw, (0, 0, 0), False, every) @ M.T + p; Q[:, 2] = np.maximum(Q[:, 2], 0.006) if floor else Q[:, 2]
        return np.concatenate([type(f).points(f, pose, facing, at, floor, every), Q @ R.turn(yaw=facing).T * f.size + np.array(at)]).astype(np.float32)
    def show(Q): type(f).show(f, Q[:len(f.X)]); other.show(Q[len(f.X):])
    g_.solve, f.freeze, f.points, f.show = solve, freeze, points, show; return other


def heave(f, low=26.0, back=28.0, hit=2.2, clear=0.0):
    """The crewman works with the whole body, not with the arms alone: down over the machine, then the weight thrown back on the rear foot. `low`, `back`: degrees; `hit`: how much harder the machine is shaken; `clear`: metres he falls further away from it."""
    from lizards import mixed
    m = 1 if f.guard["crew"][0] > 0 else -1; rear = "R" if m > 0 else "L"; struck, fall = f.moves["hit"], f.moves["die"]
    wind = mixed(f.moves["attack"], (0.04, 0.22, 0.29, 0.40), spine=(low, 0, 10 * m), root=(0, -0.10, -0.15), head=(-low * 0.6, 0, 8 * m))
    f.moves["attack"] = mixed(wind, (0.38, 0.49, 0.64, 0.86), spine=(-back, 0, -26 * m), root=(0, 0.20, -0.17), head=(back * 0.5, 0, 18 * m), **{f"foot{rear}": (-0.05 * m, 0.30, 0.0)})
    f.moves["hit"] = lambda t: (lambda c: {**c, "lean": tuple(hit * q for q in c["lean"]), "frame": tuple(hit * q for q in c["frame"]), "spine": tuple(1.4 * q for q in c["spine"])})(struck(t))
    if clear: f.moves["die"] = lambda t: (lambda c, u: {**c, "crew": (c["crew"][0] + m * clear * u, *c["crew"][1:])})(fall(t), min(1, t * 1.7))
    return f


def rig_out(f, side, push):
    """What the crew's hands need on any machine: a bar at the back to push it by, and the cord that lets it go. Returns the bar's two grips."""
    g = f.rig; k, high = g.arms, g.bones["armR"][1][2]; P = {b: np.concatenate([np.array([v.co for v in o.data.vertices]) for o, tie, _ in f.ties if o.type == "MESH" and b in tie(np.zeros((1, 3)))] or [np.zeros((0, 3))]) for b in ("frame", "post")}; P = np.concatenate(list(P.values())); near = lambda p, ok: (lambda Q: V(Q[np.argmin(np.linalg.norm(Q - np.array(p), axis=1))]))(P[ok] if ok.any() else P)
    y, z = push[1] - 0.46 * k, high * 0.74
    if abs(push[0]) > 0.3:  # beside the machine: a bar that sticks out over the wheel, on a strut
        m = 1 if push[0] > 0 else -1; a, b = near((m * 0.14, y, z), P[:, 0] * m > 0.02), V((push[0] + m * 0.30 * k, y, z)); f.on("frame", tube([a, b], [0.024, 0.020], oak(2), seg=12, n=1), balk(near((m * 0.20, y, z - 0.42), P[:, 0] * m > 0.02), a.lerp(b, 0.55), 0.020, 0.024, oak(1))); ends = [V((push[0] + s * 0.19 * k, y, z)) for s in (-1, 1)]; feet = []
    else: feet = [near((push[0] + s * 0.20, y - 0.22, z - 0.45), P[:, 1] < y - 0.02) for s in (-1, 1)]; ends = [V((push[0] + s * 0.23 * k, y, z)) for s in (-1, 1)]
    if feet: f.on("frame", [balk(a, b, 0.024, 0.030, oak(i)) for i, (a, b) in enumerate(zip(feet, ends))], tube([ends[0] - V((0.10, 0, 0)), ends[1] + V((0.10, 0, 0))], [0.022] * 2, oak(2), seg=12, n=1))
    x, y, yaw = side; ahead = R.turn(yaw=yaw) @ (0, -1, 0); a = near(np.array((x, y, high * 0.66)) + ahead * 0.42 * k, P[:, 2] > high * 0.40); b = a + V((0, 0, -0.26)); g.pulls = "R" if x > 0 else "L"; g.bones["cord"] = ("frame", np.array(b), np.array(b) + (0, 0, 0.1)); line = rope([a.lerp(b, t) for t in np.linspace(0, 1, 9)] , 0.0125 if not kit.fine else 0.007)
    f.by(lambda P: (lambda t: {"frame": 1 - t, "cord": t})(np.clip((a.z - P[:, 2]) / 0.26, 0, 1)), line); f.on("cord", ball(b, 0.022, oak(1))); return [tuple(e) for e in ends]


def serve(f, guard, side, push, cocked=-78.0, thrown=4.0, kick=0.05, own=False, bolt=False, strain=0.0, stride=0.31, turn=135, sink=58):
    """Moves for a machine and the one who works it. `side` and `push`: where they stand to fire it and to roll it, (x, y, yaw); one who stands beside it also rolls it from there. The beam goes from `cocked` to `thrown` degrees. It is fired with a cord, by the hand next to the machine; `own`: his hands do what `guard` says instead. `bolt`: it leaves at once, the machine jumps back, and he lays the next one in by hand. `strain`: degrees that the arm is bent back further before it flies. `sink`: degrees a barrel drops when all is lost."""
    if abs(side[0]) > 0.3 and not own: push = (side[0] * 0.88, side[1], 0)  # he rolls it from where he fires it, so nobody jumps from one place to the other
    if abs(thrown - cocked) > 40 and not hasattr(f, "trail"): a, b = (np.array(f.rig.bones[n][1]) for n in ("beam", "load")); u = (b - a) / np.linalg.norm(b - a); f.trail = "beam", tuple(b - 0.10 * u), tuple(b + 0.14 * u)  # the arm is a blur
    ends = own or rig_out(f, side, push); s, o, m = ("R", "L", 1) if side[0] > 0 else ("L", "R", -1); hand = lambda near, far, **more: more if own else {f"hand{s}": (-m * near[0], *near[1:]), f"hand{o}": (m * far[0], *far[1:]), "draw": (1, 1, 0), **more}
    g = {**R.STAND, **guard, "crew": side, "beam": (cocked, 0, 0), **hand((0.27, -0.34, 1.10), (0.29, -0.14, 1.00)), **({} if own else {f"haft{s}": (0, -0.3, 1)})}; TAU = 2 * math.pi; still = moves.idle(g, 1.6); step = moves.walk({**g, "crew": push} if own else {**g, "crew": push, "draw": (0, 1, 0), "holdR": ends[0], "holdL": ends[1], "haftR": (1, 0, 0.1), "haftL": (-1, 0, 0.1), "elbowR": (-1, 0.4, -0.5), "elbowL": (1, 0.4, -0.5)}, stride, lean=16)
    walk = lambda t: {**step(t), "roll": (turn * t, 0, 0), "frame": (0, 0, 0.007 * math.sin(2 * TAU * t)), "beam": (cocked + 1.5 * math.sin(2 * TAU * t + 1), 0, 0)}
    look = hand((0.20, -0.44, 1.14), (0.29, -0.16, 1.02), spine=(20, 0, 0), head=(-14, 0, 0), root=(0, 0, -0.06)); take = hand((0.16, -0.48, 1.18), (0.00, -0.46, 1.12), spine=(10, 0, m * 6), root=(0, -0.02, -0.06)); pull = hand((0.20, -0.24, 1.16), (0.02, -0.28, 1.12), spine=(-12, 0, -m * 12), head=(4, 0, m * 6), root=(0, 0.09, -0.09), footL=(0.05, -0.18, 0)); far = {**pull, **hand((0.24, -0.14, 1.12), (0.06, -0.24, 1.08)), "spine": (-17, 0, -m * 18), "root": (0, 0.13, -0.12)}
    gone = dict(load=(0, 0, 0)); attack = moves.keys(g, (0, {}), (1 / 8, dict(look, beam=(cocked - 3 - 0.3 * strain, 0, 0))), (2 / 8, dict(take, beam=(cocked - 5 - 0.65 * strain, 0, 0))), (3 / 8, dict(pull, beam=(cocked - 7 - strain, 0, 0))), (4 / 8, dict(far, beam=(cocked * 0.30 + thrown * 0.7, 0, 0), frame=(0, -kick * 0.4, 0.03), lean=(3, 0, 0))), (5 / 8, dict(far, beam=(thrown, 0, 0), frame=(0, kick, 0.02), lean=(-3, 0, 0), **gone)), (6 / 8, dict(pull, beam=(thrown - 9, 0, 0), frame=(0, kick * 0.5, 0), **{**gone, "spine": (-4, 0, 0)})), (7 / 8, dict(beam=(thrown + (cocked - thrown) * 0.55, 0, 0), spine=(8, 0, 0), **gone)), (1, {}))
    if bolt:
        slow, new = attack, dict(crew=(side[0] * 0.80, side[1] - 0.10, side[2]), spine=(16, 0, -m * 10), root=(0, -0.04, -0.05), **{f"hand{o}": (m * 0.05, -0.34, 1.14)})
        def attack(t): c = slow(t); u = t * 8; back = max(0.0, 1 - abs(u - 4.1) / 0.9) if u < 4.1 else max(0.0, 1 - (u - 4.1) / 2.4); return {**c, "frame": (0, kick * back, 0.045 * back * (u < 4.6)), "lean": (-6.0 * back, 0, 0), "roll": (-22 * back, 0, 0), "beam": (cocked + (thrown - cocked) * back, 0, 0), "load": (float(u < 3.6 or u > 7.6), 0, 0), "draw": (c["draw"][0] if u < 5.6 else 0, 1, float(6.6 < u <= 7.6))}
    struck = moves.hit(guard); fall = moves.die(guard, way=0); hit = lambda t: {**struck(t), "crew": side, "beam": (cocked + 7 * (1 - t), 0, 0), "lean": (-3 * (1 - t), 6 * (1 - t) ** 2, 0), "frame": (0, 0.03 * (1 - t), 0.03 * (1 - t))}
    away = np.sign(side[0]) * (abs(side[0]) > 0.3) * 0.34; yaw = side[2] * (0.25 if abs(side[2]) < 60 else 1); back = 0.0 if away else 0.45
    def die(t): u = min(1, t * 1.7); e = u * u; return {**fall(min(1, t * 1.3)), "draw": (0, 0, 0), "crew": (side[0] + away * u, side[1] + back * u, side[2] + (yaw - side[2]) * u), "beam": (cocked + (thrown + sink - cocked) * min(1, t * 1.4) ** 1.5, 0, 0), "post": (64 * e, 0, 0), "lean": (5 * e, -7 * m * e, 6 * e), "frame": (0, 0, -0.17 * e), "off": (u, 0, 0), "roll": (50 * u, 0, 0), "load": (1 if t < 0.2 else 0, 0, 0)}
    f.moves, f.guard = dict(idle=lambda t: {**g, **still(t), "crew": side, "beam": (cocked + 0.5 * math.sin(TAU * t), 0, 0)}, walk=walk, attack=attack, hit=hit, die=die), g; return f


def mangonel(f, team, metal=None, flag=0.33):
    """Two long balks, a frame, a twist of rope and an arm with a bucket. Built with the arm straight up."""
    m = metal or iron(); fr, po, be = [], [], []
    for x in (-0.25, 0.25): fr += [balk((x, -0.72, 0.36), (x, 0.80, 0.36), 0.045, 0.060, oak(0)), box((0.022, 0.10, 0.17), (x * 1.24, 0.02, 0.36), m, 0.004)]; po += [balk((x, -0.06, 0.40), (x, -0.24, 1.06), 0.040, 0.050, oak(1))]; fr += [balk((x, -0.66, 0.42), (x, -0.27, 0.93), 0.028, 0.034, oak(2))]
    fr += [balk((-0.31, y, 0.35), (0.31, y, 0.35), 0.042, 0.042, oak(i)) for i, y in enumerate((-0.66, 0.72))] + [tube([(-0.40, y, 0.30), (0.40, y, 0.30)], [0.026] * 2, oak(1), seg=12, n=1) for y in (-0.46, 0.50)]
    po += [balk((-0.33, -0.24, 1.06), (0.33, -0.24, 1.06), 0.050, 0.050, oak(2)), tube([(-0.15, -0.215, 1.06), (0, -0.210, 1.06), (0.15, -0.215, 1.06)], [0.070, 0.082, 0.070], leather(0x6b4128), seg=18), rope([(-0.10, -0.215, 1.145), (-0.10, -0.128, 1.06), (-0.10, -0.215, 0.975)], 0.010), rope([(0.10, -0.215, 1.145), (0.10, -0.128, 1.06), (0.10, -0.215, 0.975)], 0.010)]
    fr += [coil((-0.23, 0.02, 0.40), (0.23, 0.02, 0.40), 0.058, 13, 0.018), tube([(-0.30, 0.64, 0.50), (0.30, 0.64, 0.50)], [0.034] * 2, oak(2), seg=12, n=1), coil((-0.10, 0.64, 0.50), (0.10, 0.64, 0.50), 0.038, 7, 0.010)] + [balk((x, 0.64, 0.36), (x, 0.64, 0.55), 0.028, 0.050, oak(1)) for x in (-0.25, 0.25)] + [tube([(s * 0.31, 0.64 + math.cos(q) * 0.13, 0.50 + math.sin(q) * 0.13), (s * 0.31, 0.64 - math.cos(q) * 0.13, 0.50 - math.sin(q) * 0.13)], [0.011] * 2, oak(0), seg=8, n=1) for s in (-1, 1) for q in (0.5, 2.07)]
    be += [tube([(0, 0.02, 0.33), (0, 0.02, 0.62), (0, 0.03, 1.36)], [0.050, 0.046, 0.034], oak(2), seg=16), coil((0, 0.023, 0.76), (0, 0.025, 0.90), 0.046, 5, 0.010), coil((0, 0.03, 1.12), (0, 0.03, 1.22), 0.040, 4, 0.010)]
    cup = lathe([(0.02, -0.055), (0.085, -0.050), (0.125, -0.005), (0.140, 0.060), (0.128, 0.062), (0.112, 0.0), (0.075, -0.035), (0.01, -0.038)], oak(1), 32, (0, 0, 0), raw=False); hoop = tube([(math.cos(q) * 0.139, math.sin(q) * 0.139, 0.045) for q in np.linspace(0, 6.283, 28)], [(0.014, 0.006)] * 28, m, seg=6, n=1, side=(0, 0, 1)); be += aim([cup, hoop], V((0, 0.01, 1.45)), (0, -1, 0.12))
    f.on("frame", fr); f.on("post", po); f.on("beam", be); f.on("load", rock((0, -0.055, 1.45), 0.105, 3))
    f.on("post", tube([(flag, -0.24, 1.06), (flag, -0.24, 1.62)], [0.012] * 2, oak(0), seg=8, n=1)); banner = mesh([V((flag + 0.02 * math.sin(v * 7), -0.23 + 0.36 * u, 1.60 - 0.03 * u - 0.25 * v * (1 - 0.35 * u) + 0.012 * math.sin(u * 9))) for u in np.linspace(0, 1, 13) for v in np.linspace(0, 1, 7)], [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(12) for j in range(6)], team); banner.modifiers.new("t", "SOLIDIFY").thickness = 0.006; f.on("post", banner)
    for n, v in f.rig.wheels.items(): f.on(n, wheel(0.30, 0.055, 8, v))


def rock(at, r, seed=0, mat=None):
    """A rough stone ball, knapped by hand."""
    o = ball((0, 0, 0), r, mat or paint(0x8f897c, kind="stone")); P = np.array([list(v.co) for v in o.data.vertices]); rnd = np.random.default_rng(seed); D = rnd.normal(size=(26, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; far = P @ D.T; cut = r * rnd.uniform(0.80, 0.97, 26); worst = np.maximum(far / cut, 1).max(1)
    P = P / worst[:, None] + np.array(at); o.data.vertices.foreach_set("co", P.ravel()); return o


MANGONEL = dict(pivot=(0, 0.02, 0.40), post=(0, -0.08, 0.42), load=(0, -0.055, 1.45)); WHEELS = {"wheelFL": (0.37, -0.46, 0.30), "wheelFR": (-0.37, -0.46, 0.30), "wheelBL": (0.37, 0.50, 0.30), "wheelBR": (-0.37, 0.50, 0.30)}
