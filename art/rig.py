"""Skeletons, posing and skinning. A fighter is built once in a neutral pose; each frame only moves its points.

A bone is (parent, head, tail) in the neutral pose. A pose gives each bone a turn R and a new place p for its head:
a point x tied to the bone goes to p + R (x - head). A pose is written as a few controls, listed in `STAND`.
"""
import math
import numpy as np
from scipy.spatial import cKDTree
import bpy
import kit
from kit import flat

A = lambda *v: np.array(v, float)


def turn(pitch=0.0, roll=0.0, yaw=0.0):
    """Degrees. Pitch leans forward (-Y), roll leans to its left (+X), yaw turns to its left."""
    a, b, c = np.radians((pitch, roll, yaw)); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


def unit(v): return v / max(np.linalg.norm(v), 1e-9)


def frame(along, hint):
    """A right-handed set of axes: the first along a direction, the second as near `hint` as it can be."""
    a = unit(along); b = hint - a * (hint @ a); b = unit(b) if np.linalg.norm(b) > 1e-6 else unit(np.cross(a, (0.3, 0.5, 0.8)))
    return np.column_stack([a, b, np.cross(a, b)])


def swing(a, b):
    """The shortest turn from direction a to direction b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b
    if c < -0.9999: return -np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def halfway(R):
    """Half of a turn."""
    w = A(R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]); s, c = np.linalg.norm(w), np.trace(R) - 1; a = math.atan2(s, c) / 2
    if s < 1e-6: return np.eye(3)
    w = w / s; K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


# Every control a two-legged pose may set. Hands are placed as if the chest had not turned; feet as offsets from where they stand.
STAND = dict(root=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), head=(0, 0, 0),
             handR=(-0.36, -0.20, 1.02), handL=(0.36, -0.20, 1.02), haftR=(-0.2, -0.5, 1), haftL=(0.2, -0.5, 1), elbowR=(-0.6, 0.8, -0.5), elbowL=(0.6, 0.8, -0.5),
             footR=(0, 0, 0), footL=(0, 0, 0), stepR=(0, 0, 0), stepL=(0, 0, 0), kneeR=(-0.25, -1, 0), kneeL=(0.25, -1, 0), shield=(0, -1, 0), up=(0, 0, 1), jaw=(0, 0, 0), draw=(0, 1, 0), two=(0, 0, 0), shot=(0, 0, 0), holdR=(0, 0, 0), holdL=(0, 0, 0))  # hold: a spot on the machine that hand keeps hold of (see Crewed). draw: how far a bowstring is pulled, whether an arrow is on it, whether a bow just let go still points along its line, and on a card whether a crewman carries his bone "cargo". two: the left hand holds the right hand's weapon too, this far along it (below 0: towards the butt)
STAND.update(trunk=(0, 0, 0), tilt=(0, 0, 0), crane=(0, 0, 0), nod=(0, 0, 0), bite=(0, 0, 0), hoofFL=(0, 0, 0), hoofFR=(0, 0, 0), hoofBL=(0, 0, 0), hoofBR=(0, 0, 0), seat=(1, 0, 0))
# Four legs: where the trunk is and how it turns, neck, head and jaw, each hoof as an offset, and whether the rider is in the saddle (1) or thrown (0).


class Biped:
    """People, orcs, dwarves, and beasts that walk on two legs (`hock` adds the extra joint of an animal's leg)."""
    def __init__(self, joints, hock=False, k=1.0):
        J = {n: A(*v) * k for n, v in joints.items()}; self.J, self.hock = J, hock
        span = lambda j: np.linalg.norm(A(*j["elbow"]) - A(*j["shoulder"])) + np.linalg.norm(A(*j["wrist"]) - A(*j["elbow"]))
        self.legs, self.arms, self.tall = J["hip"][2] / HUMAN["hip"][2], span(J) / span(HUMAN), k  # poses are written for a human and scaled to fit
        self.bones = {"pelvis": (None, J["hip"] * (0, 1, 1), J["spine"]), "spine": ("pelvis", J["spine"], J["chest"]), "chest": ("spine", J["chest"], J["neck"]),
                      "neck": ("chest", J["neck"], J["head"]), "head": ("neck", J["head"], J["head"] + (0, 0, 0.25 * k))}
        for s, x in (("L", 1), ("R", -1)):
            q = lambda n: J[n] * (x, 1, 1)
            self.bones.update({f"arm{s}": ("chest", q("shoulder"), q("elbow")), f"fore{s}": (f"arm{s}", q("elbow"), q("wrist")), f"hand{s}": (f"fore{s}", q("wrist"), q("wrist") + unit(q("wrist") - q("elbow")) * 0.12 * k), f"delt{s}": ("chest", q("shoulder"), q("elbow"))})
            low = "hock" if hock else "ankle"
            self.bones.update({f"thigh{s}": ("pelvis", q("hip"), q("knee")), f"shin{s}": (f"thigh{s}", q("knee"), q(low))})
            if hock: self.bones[f"hock{s}"] = (f"shin{s}", q("hock"), q("ankle"))
            self.bones[f"foot{s}"] = (f"hock{s}" if hock else f"shin{s}", q("ankle"), q("toe"))
        if "jaw" in J: self.bones["jaw"] = ("head", J["jaw"], J["jaw"] + (0, -0.1, 0))
        self.bones["shield"] = ("chest", J["wrist"], J["wrist"] + (0, 0, 0.2))
        self.fat = {}  # how thick the body is round a bone, compared with a limb: decides which bone wins between two
        self.clear = 0.10  # how far a skirt stays off the thighs
        self.springs, self.skirt = [], {}  # hanging things: see `hang`
        self.haft = {s: self.grip_axes(s) for s in "LR"}

    def grip_axes(self, s):
        """Where a haft points, and the axes of the hand, in the neutral pose: thumb side, then fingers."""
        fore = unit(self.bones[f"hand{s}"][2] - self.bones[f"hand{s}"][1]); thumb = A(0, -1, 0); thumb = unit(thumb - fore * (thumb @ fore)); return thumb, fore

    def hang(self, name, parent, head, tail, stiff=60.0, damp=7.0, weight=0.0, push=None, limit=None):
        """A bone that lags behind its parent: cloth, a tail, a plume. `push`: the side a skirt panel faces, so thighs can lift it. `limit`: degrees it may swing from where it would come to rest."""
        self.bones[name] = (parent, A(*head), A(*tail)); self.springs.append((name, stiff, damp, weight)); self.__dict__.setdefault("limits", {})[name] = limit
        if push is not None: self.skirt[name] = unit(A(*push))

    def reach(self, start, goal, l1, l2, hint):
        """Where the elbow goes. Returns it and the goal, pulled in if it is out of reach."""
        d = goal - start; n = np.linalg.norm(d); far = min(max(n, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.998); u = d / max(n, 1e-9)
        a = (l1 * l1 - l2 * l2 + far * far) / (2 * far); h = math.sqrt(max(l1 * l1 - a * a, 0)); side = hint - u * (hint @ u)
        return start + u * a + unit(side) * h, start + u * far

    def nock(self, c, out, goal, sh, jaw):
        """The string and what it bends. Pulled a little (under 0.15), it holds the right hand where it is; pulled further, it goes with the hand and the bow turns to point along the arrow. Returns where the right wrist goes."""
        B = self.bones; M, p = out["handL"]; thumb, fore = self.haft["L"]; palm = 0.09 * self.arms; rest = B["string"][1] - B["handL"][1]; pull = c["draw"][0]; at = p + M @ (rest - fore * pull); rise = rest - fore * (rest @ fore)
        if pull > 0.15 or c["draw"][2] > 0.5:  # drawn, or just let go: still on its line
            at = goal + unit(goal - sh) * palm if pull > 0.15 else jaw + unit(jaw - sh) * palm
            up, own = M @ thumb, np.column_stack([thumb, fore, np.cross(thumb, fore)]).T
            for _ in range(2): line = unit(p + M @ (fore * self.bow["reach"] + rise) - at); w = unit(up - line * (up @ line)); M = np.column_stack([w, line, np.cross(w, line)]) @ own
            out["handL"] = (M, p)
            if pull <= 0.15: at = p + M @ rest
        elif pull > 0: goal = at - unit(at - sh) * palm
        out["string"] = (M, at); out["arrow"] = (M if c["draw"][1] > 0.5 else M * 0, at)  # no size at all: gone
        side = np.cross(thumb, fore)
        for b, x in (("limbU", 1), ("limbD", -1)):  # each limb bends until the string has its length again
            root = p + M @ (B[b][1] - B["handL"][1]); tip = B[b][2] - B[b][1]; low, high = 0.0, 1.0; long = np.linalg.norm(B[b][2] - B["string"][1])
            for _ in range(14):
                a = (low + high) / 2; K = np.outer(side, side) * (1 - math.cos(a)) + np.eye(3) * math.cos(a) + math.sin(a) * -x * np.array([[0, -side[2], side[1]], [side[2], 0, -side[0]], [-side[1], side[0], 0]])
                if np.linalg.norm(root + M @ K @ tip - at) > long: low = a
                else: high = a
            out[b] = (M @ K, root)
        return goal

    def solve(self, c):
        """All bones but the hanging ones, for the controls `c`."""
        c = {**STAND, **c}; B, k, out = self.bones, self.legs, {}
        put = lambda b, R, p: out.__setitem__(b, (R, p)); follow = lambda b, parent: out[parent][1] + out[parent][0] @ (np.asarray(B[b][1], float) - B[parent][1])
        H = turn(*c["hips"]); put("pelvis", H, B["pelvis"][1] + A(*c["root"]) * k)
        sp = np.array(c["spine"], float); half = turn(*(sp / 2))
        put("spine", H @ half, follow("spine", "pelvis")); put("chest", H @ half @ half, follow("chest", "spine")); C = out["chest"][0]
        hd = turn(*(np.array(c["head"], float) / 2)); put("neck", C @ hd, follow("neck", "chest")); put("head", C @ hd @ hd, follow("head", "neck"))
        if "jaw" in B: put("jaw", out["head"][0] @ turn(*c["jaw"]), follow("jaw", "head"))
        for s, x in (("L", 1), ("R", -1)) if "string" in B else (("R", -1), ("L", 1)):
            a, f, h = f"arm{s}", f"fore{s}", f"hand{s}"; sh = follow(a, "chest"); spot = lambda v: sh + C @ ((A(*v) - A(*HUMAN["shoulder"]) * (x, 1, 1)) * self.arms); hint = C @ A(*c[f"elbow{s}"]); goal = spot(c[f"hand{s}"])
            if s == "L" and c["two"][0]: palm = 0.09 * self.arms; w = C @ unit(A(*c["haftR"])); goal = out["handR"][1] + unit(out["handR"][1] - out["foreR"][1]) * palm + w * c["two"][0]; goal = goal - unit(goal - sh) * palm; c["haftL"] = c["haftR"]
            if s == "L" and "string" in B: goal = goal + C @ A(-0.17, -0.16, 0.03) * self.arms * min(max(c["draw"][0], 0) / 0.05, 1) * min(max((0.15 - c["draw"][0]) / 0.09, 0), 1)  # an arrow held on the slack string: the bow comes to the middle, or the right arm would go through the chest
            if s == "R" and "string" in B: goal = self.nock(c, out, goal, sh, spot((-0.03, -0.16, 1.47)))
            if f"grip{s}" in c: goal = c[f"grip{s}"] - unit(c[f"grip{s}"] - sh) * 0.09 * self.arms
            el, wr = self.reach(sh, goal, np.linalg.norm(B[a][2] - B[a][1]), np.linalg.norm(B[f][2] - B[f][1]), hint)
            rest = A(x * 0.5, 0.9, -0.5); high = max(0.0, (C.T @ unit(el - sh))[2] + 0.2); sh = sh + C @ A(-0.012 * x, 0, 0.040) * high * self.arms; el, wr = self.reach(sh, goal, np.linalg.norm(B[a][2] - B[a][1]), np.linalg.norm(B[f][2] - B[f][1]), hint)  # the shoulder rises with the arm
            put(a, frame(el - sh, hint) @ frame(B[a][2] - B[a][1], rest).T, sh); put(f, frame(wr - el, hint) @ frame(B[f][2] - B[f][1], rest).T, el); put(f"delt{s}", C @ halfway(C.T @ out[a][0]), sh)
            thumb, finger = self.haft[s]; w = C @ unit(A(*c[f"haft{s}"])); edge = lambda v: C @ A(0, -v[2], v[1]); grip = lambda: frame(w, unit(wr - el) + 0.15 * (C @ A(0, -1, 0)) + 0.6 * edge(C.T @ w)) @ frame(thumb, finger).T  # edge: the way a blow travels, so an axe lands edge first however low the haft
            if s in self.__dict__.get("tips", {}):  # the point of a long weapon stops at the ground
                arm = self.tips[s] - B[h][1]
                for _ in range(8):
                    deep = 0.012 - (wr + grip() @ arm)[2]
                    if deep <= 0: break
                    w = unit(w + A(0, 0, 1.1 * deep / np.linalg.norm(arm)))
                c[f"haft{s}"] = C.T @ w
            put(h, grip(), wr)
            t, sn, ft = f"thigh{s}", f"shin{s}", f"foot{s}"; hip = follow(t, "pelvis"); foot = turn(*c[f"step{s}"])
            ankle = B[ft][1] + A(*c[f"foot{s}"]) * k; hint = H @ A(*c[f"knee{s}"]); low = ankle
            if self.hock:
                hk = f"hock{s}"; lift = max(0.0, c[f"foot{s}"][2]); lean = foot @ turn(18 * min(1, lift * 4)); low = ankle + lean @ (B[hk][1] - B[ft][1])
            l1, l2 = np.linalg.norm(B[t][2] - B[t][1]), np.linalg.norm(B[sn][2] - B[sn][1]); kn, low = self.reach(hip, low, l1, l2, hint); rest = A(x * 0.2, -1, 0)
            put(t, frame(kn - hip, hint) @ frame(B[t][2] - B[t][1], rest).T, hip); put(sn, frame(low - kn, hint) @ frame(B[sn][2] - B[sn][1], rest).T, kn)
            if self.hock: put(hk, swing(B[hk][2] - B[hk][1], ankle - low), low); put(ft, foot, low + unit(ankle - low) * np.linalg.norm(B[hk][2] - B[hk][1]))
            else: put(ft, foot, low)
        if "nut" in B: R, p = out["handR"]; gone = c["shot"][0] > 0.5; out["nut"], out["slack"] = (R * (1.0 - gone), p), (R * float(gone), p)  # a crossbow's drawn string with its bolt, and the string after the shot
        if "arrow" in B and "string" not in B: p = B["arrow"][0]; put("arrow", out[p][0] * (1.0 if c["draw"][1] > 0.5 else 0.0), follow("arrow", p))  # a thing to throw, a flash
        put("shield", frame(C @ A(*c["shield"]), C @ A(*c["up"])) @ frame(A(0, -1, 0), A(0, 0, 1)).T, out["handL"][1])
        return out


def play(rig, move, frames, loop, steps=10, rate=10.0):
    """Runs `move(t)`, t from 0 to 1, and lets the hanging bones swing after it. Returns a pose per frame."""
    hz = rate * steps; dt = 1 / hz; tips, out = {}, []; n = frames * steps
    names = [s[0] for s in rig.springs]
    after = 0 if loop else getattr(rig, "rest", 0) * steps  # a long tail needs time to come to rest: the last frame of a move shows it when it has
    run = range(-n if loop else -2 * steps, n + after)
    for i in run:
        t = (i % n) / n if loop else min(max(i, 0), n - steps if i >= n else n) / n
        now = move(t); pose = rig.solve(now); wag, phase = now.get("wag", (0, 0))  # a wave that runs down a tail in the steps
        for name, stiff, damp, weight in rig.springs:
            parent, head, tail = rig.bones[name]; R, p = pose[parent]; at = p + R @ (head - rig.bones[parent][1]); d0 = tail - head; l = np.linalg.norm(d0)
            lying = np.clip(1 - 2 * pose["pelvis"][0][2, 2], 0, 1) if name in rig.skirt else getattr(rig, "limp", 2) * np.clip(1 - 2 * pose["trunk"][0][2, 2], 0, 1) if name.startswith("dock") else 0
            tail_ = name.startswith("dock") and hasattr(rig, "ground")
            if name.startswith("crew") and hasattr(rig, "ground"): lying = 0.6 * np.clip(1 - 2 * pose["trunk"][0][2, 2], 0, 1)  # those in a basket slump when it topples
            if tail_: lying = max(lying, np.clip(2.5 * (1 - pose["trunk"][1][2] / rig.bones["trunk"][1][2]) - 0.4, 0, 1))  # a body that sinks takes its tail along
            d1 = turn(yaw=wag * math.sin(2 * math.pi * phase - 0.8 * int(name[4:]))) @ d0 if tail_ else d0; want = unit(R @ d1 / l + A(0, 0, -weight - 0.5 * lying)) * l; tip, v, was = tips.get(name, (at + want, np.zeros(3), at)); tip = tip + 0.8 * (at - was) * tail_  # what falls takes its tail along
            v = v + ((at + want - tip) * stiff - v * (damp + 2 * lying * tail_)) * dt; tip = tip + v * dt; d = unit(tip - at)
            if name in rig.skirt:  # legs lift the panel in front of them
                side = pose["pelvis"][0] @ rig.skirt[name]
                for leg in "LR":
                    th = pose[f"thigh{leg}"][0] @ unit(rig.bones[f"thigh{leg}"][2] - rig.bones[f"thigh{leg}"][1]); near = 0.62 + 0.38 * np.sign(rig.bones[f"thigh{leg}"][1][0]) * rig.skirt[name][0]
                    need = (th @ side) * near + rig.clear * (1 - lying) - 0.35 * lying; have = d @ side
                    if need > have: d = unit(d + side * (need - have))
            if rig.limits.get(name):
                rest = unit(R @ d0 if tail_ else want); c, most = np.clip(d @ rest, -1, 1), math.radians(rig.limits[name])
                if math.acos(c) > most: d = rest * math.cos(most) + unit(d - rest * c) * math.sin(most)
            low = (getattr(rig, "ground", 0) - at[2]) / l
            if tail_ and d[2] < low: low = min(low, 0.95); d = unit(d * (1, 1, 0)) * math.sqrt(1 - max(low, -1) ** 2) + A(0, 0, low); v = v * (0.7, 0.7, 0)  # it lies on the ground and doesn't sink into it
            tip = at + d * l; tips[name] = (tip, v, at); pose[name] = (swing(R @ d0, d) @ R, at)
        if "pouch" in rig.bones: (M, _), (R, p) = pose["arrow"], pose["pouch"]; pose["arrow"] = (R * np.linalg.norm(M[0]), p + R @ (rig.bones["arrow"][1] - rig.bones["pouch"][1]))  # the stone lies in the sling, wherever that swings
        if i >= 0 and i % steps == 0 and (i < n - steps or i == n - steps + after): out.append(pose)
    for i, m in enumerate(rig.__dict__.get("mates", ())):  # people beside a beast, each with a body and moves of his own: `move.mates` has his move and his place (x, y, yaw)
        own, (x, y, yaw) = move.mates[i] if hasattr(move, "mates") else (lambda t, m=m: m.guard, m.place); T = turn(yaw=yaw)
        for pose, his in zip(out, play(m.rig, own, frames, loop, steps, rate)): pose.update({f"{i}:{n}": (T @ R, T @ p + A(x, y, 0)) for n, (R, p) in his.items()})
    return out


class Steed:
    """Four legs, a neck, a head and what hangs from them. Joints are for the left side; see mounts.HORSE. Alone it is a beast of its own."""
    def __init__(self, J, k=1.0):
        J = self.J = {n: A(*v) * k for n, v in J.items()}; self.k, self.fat, self.springs, self.skirt, self.clear = k, {}, [], {}, 0.10; self.legs = self.arms = k; t = J["trunk"]
        self.bones = {"trunk": (None, t, t + (0, 0.3, 0)), "crest0": ("trunk", J["neck"], J["neck2"]), "crest1": ("crest0", J["neck2"], J["poll"]), "muzzle": ("crest1", J["poll"], J["nose"]), "mouth": ("muzzle", J["jaw"], J["jaw"] + (0, -0.1, 0))}
        for s, x in (("L", 1), ("R", -1)):
            q = lambda n: J[n] * (x, 1, 1)
            self.bones.update({f"qf{s}": ("trunk", q("elbow"), q("carpus")), f"qc{s}": (f"qf{s}", q("carpus"), q("fetlock")), f"qh{s}": (f"qc{s}", q("fetlock"), q("hoof")),
                               f"qt{s}": ("trunk", q("hip"), q("stifle")), f"qg{s}": (f"qt{s}", q("stifle"), q("hock")), f"qk{s}": (f"qg{s}", q("hock"), q("fetlock2")), f"qb{s}": (f"qk{s}", q("fetlock2"), q("hoof2"))})
    hang = Biped.hang; reach = Biped.reach; flies = False

    def limbs(self, s): return (f"qf{s}", f"qc{s}", f"qh{s}", f"hoofF{s}", A(0, -1, 0.1)), (f"qt{s}", None, f"qb{s}", f"hoofB{s}", A(0, -1, 0.2))

    def spit(self, at):
        """Something that leaves the mouth: on the bone "load", there while the control `load` is 1."""
        self.bones["load"] = ("mouth", A(*at), A(*at) + (0, -0.1, 0))

    def solve(self, c):
        c = {**STAND, **c}; B, k, out = self.bones, self.k, {}; put = lambda b, R, p: out.__setitem__(b, (R, p)); follow = lambda b: out[B[b][0]][1] + out[B[b][0]][0] @ (B[b][1] - B[B[b][0]][1])
        T = turn(*c["tilt"]); put("trunk", T, B["trunk"][1] + A(*c["trunk"]) * k); h = turn(*(np.array(c["crane"], float) / 2)); put("crest0", T @ h, follow("crest0")); put("crest1", T @ h @ h, follow("crest1")); put("muzzle", T @ h @ h @ turn(*c["nod"]), follow("muzzle")); put("mouth", out["muzzle"][0] @ turn(*c["bite"]), follow("mouth"))
        lying = self.flies or abs(c["tilt"][1]) > 45  # legs of a fallen or a flying beast go with its body
        for s, x in (("L", 1), ("R", -1)):
            for up, mid, low, ctrl, hint in self.limbs(s):
                o = A(*c[ctrl]) * k; start = follow(up); lift = min(1.0, max(0.0, c[ctrl][2]) * 4.5); goal = B[low][1] + o
                if lying: goal = out["trunk"][1] + T @ (B[low][1] + o - B["trunk"][1]); goal[2] = max(goal[2], 0.09 * k)
                base = T if lying else np.eye(3); hint = T @ hint
                if mid: chain = [(up, mid, goal)]
                else:  # the hind leg folds like a Z: hold the cannon first, then reach its top
                    kn = f"qk{s}"; hold = base @ turn(30 * lift + 48 * c[ctrl][1]); chain = [(up, f"qg{s}", goal + hold @ (B[kn][1] - B[low][1]))]
                for a, b, to in chain:
                    l1, l2 = np.linalg.norm(B[a][2] - B[a][1]), np.linalg.norm(B[b][2] - B[b][1]); joint, end = self.reach(start, to, l1, l2, hint); rest = A(0, -1, 0.1)
                    put(a, frame(joint - start, hint) @ frame(B[a][2] - B[a][1], rest).T, start); put(b, frame(end - joint, hint) @ frame(B[b][2] - B[b][1], rest).T, joint)
                if not mid: d = goal - end; d = unit(d) * np.linalg.norm(B[kn][2] - B[kn][1]); put(kn, frame(d, hint) @ frame(B[kn][2] - B[kn][1], A(0, -1, 0.1)).T, end); end = end + d
                put(low, base @ turn(70 * lift), end)
        if "load" in B: q = B["load"][0]; put("load", out["muzzle" if q == "mouth" else q][0] * (1.0 if c["load"][0] > 0.5 else 0.0), follow("load"))
        return out


class Strider(Steed):
    """A steed on its hind legs alone: raptors and their big cousins. The left foot follows `hoofBL`, the right one `hoofFR`, which mounts.ride moves in turn."""
    def __init__(self, J, k=1.0):
        fore = dict(elbow=(0.1, -0.3, 0.9), carpus=(0.1, -0.35, 0.6), fetlock=(0.1, -0.35, 0.3), hoof=(0.1, -0.4, 0.2)); super().__init__({**fore, **J}, k)
        for s in "LR":
            for b in ("qf", "qc", "qh"): del self.bones[b + s]

    def limbs(self, s): return ((f"qt{s}", None, f"qb{s}", "hoofBL" if s == "L" else "hoofFR", A(0, -1, 0.2)),)


def wings(shoulder, elbow, wrist, tip):
    """Bones of a pair of wings, built spread out to the sides."""
    out = {}
    for s, x in (("L", 1), ("R", -1)): a, b, c, d = (A(*v) * (x, 1, 1) for v in (shoulder, elbow, wrist, tip)); out.update({f"wa{s}": ("trunk", a, b), f"wb{s}": (f"wa{s}", b, c), f"wc{s}": (f"wb{s}", c, d)})
    return out


def beat(rig, c, out):
    """Poses the wings on a trunk that is already in `out`."""
    B = rig.bones
    for s, x in (("L", 1), ("R", -1)):
        M = out["trunk"][0] @ turn(pitch=c["bank"][2])
        for i, b in enumerate((f"wa{s}", f"wb{s}", f"wc{s}")):
            p = B[b][0]; at = out[p][1] + out[p][0] @ (B[b][1] - B[p][1]); up = c["wing"][i] + (c["bank"][0 if x > 0 else 1] if i == 0 else 0); M = M @ turn(yaw=x * c["wrist"][i]) @ turn(roll=-x * up); out[b] = (M, at)
    return out


class Winged(Steed):
    """Four legs and two wings: griffons. J also names shoulder, wingtip and what lies between: see `wings`. In the air its legs hang from the body."""
    flies = True
    def __init__(self, J, k=1.0):
        super().__init__({n: v for n, v in J.items() if n not in ("shoulder", "bend", "wrist", "tip")}, k); self.bones.update(wings(*(A(*J[n]) * k for n in ("shoulder", "bend", "wrist", "tip"))))

    def solve(self, c): c = {**STAND, **c}; return beat(self, c, super().solve(c))


class Bird:
    """Two wings, a neck, a tail and feet that grab. Joints for the left side; see flyers.EAGLE."""
    def __init__(self, J):
        J = self.J = {n: A(*v) for n, v in J.items()}; self.fat, self.springs, self.skirt, self.clear = {}, [], {}, 0.1; self.legs = self.arms = 1.0
        self.bones = {"trunk": (None, J["trunk"], J["trunk"] + (0, 0.3, 0)), "crest0": ("trunk", J["neck"], J["neck2"]), "crest1": ("crest0", J["neck2"], J["poll"]), "muzzle": ("crest1", J["poll"], J["nose"]), "mouth": ("muzzle", J["jaw"], J["jaw"] + (0, -0.1, 0)), "fan": ("trunk", J["tail"], J["tail2"]), **wings(J["shoulder"], J["elbow"], J["wrist"], J["tip"])}
        for s, x in (("L", 1), ("R", -1)): q = lambda n: J[n] * (x, 1, 1); self.bones.update({f"haunch{s}": ("trunk", q("hip"), q("knee")), f"shank{s}": (f"haunch{s}", q("knee"), q("ankle")), f"talon{s}": (f"shank{s}", q("ankle"), q("toe"))})
    hang = Biped.hang

    def solve(self, c):
        c = {**STAND, **c}; B, out = self.bones, {}; follow = lambda b: out[B[b][0]][1] + out[B[b][0]][0] @ (B[b][1] - B[B[b][0]][1]); T = turn(*c["tilt"]); out["trunk"] = (T, B["trunk"][1] + A(*c["trunk"])); h = turn(*(np.array(c["crane"], float) / 2))
        for b, M in (("crest0", T @ h), ("crest1", T @ h @ h), ("muzzle", T @ h @ h @ turn(*c["nod"])), ("mouth", T @ h @ h @ turn(*c["nod"]) @ turn(*c["bite"])), ("fan", T @ turn(*c["fan"]))): out[b] = (M, follow(b))
        for s in "LR":
            a, b, d = c["claws"]
            for n, M in ((f"haunch{s}", T @ turn(a)), (f"shank{s}", T @ turn(a + b)), (f"talon{s}", T @ turn(a + b + d))): out[n] = (M, follow(n))
        return beat(self, c, out)


class Crawler:
    """Many legs, a body in parts, jaws that close sideways, and perhaps a pair of arms. `legs`: (hip, knee, foot) of each leg on the left. `J` names trunk, waist (where the hind body joins), tail, neck, nose, jaw and, for arms, shoulder, elbow, wrist, tip."""
    def __init__(self, J, legs):
        J = self.J = {n: A(*v) for n, v in J.items()}; self.fat, self.springs, self.skirt, self.clear, self.legs, self.arms, self.n = {}, [], {}, 0.1, 1.0, 1.0, len(legs); t = J["trunk"]
        self.bones = {"trunk": (None, t, t + (0, 0.2, 0)), "belly": ("trunk", J["waist"], J["tail"]), "muzzle": ("trunk", J["neck"], J["nose"])}
        for s, x in (("L", 1), ("R", -1)):
            q = lambda v: A(*v) * (x, 1, 1); self.bones[f"jaw{s}"] = ("muzzle", q(J["jaw"]), q(J["jaw"]) + (0, -0.1, 0))
            for i, (h, k, f) in enumerate(legs): self.bones.update({f"up{i}{s}": ("trunk", q(h), q(k)), f"lo{i}{s}": (f"up{i}{s}", q(k), q(f))})
            if "shoulder" in J: self.bones.update({f"arm{s}": ("trunk", q(J["shoulder"]), q(J["elbow"])), f"fore{s}": (f"arm{s}", q(J["elbow"]), q(J["wrist"])), f"hand{s}": (f"fore{s}", q(J["wrist"]), q(J["tip"]))})
    hang = Biped.hang; reach = Biped.reach

    def spit(self, at, parent="muzzle"): self.bones["load"] = (parent, A(*at), A(*at) + (0, -0.1, 0))

    def wing(self, i, at, tip):
        """One of two or three pairs of stiff wings: it beats by the i-th number of the control `wing` and folds back by the i-th of `wrist`."""
        for s, x in (("L", 1), ("R", -1)): self.bones[f"wing{i}{s}"] = ("trunk", A(*at) * (x, 1, 1), A(*tip) * (x, 1, 1))

    def push(self, at): self.bones["ball"] = (None, A(*at), A(*at) + (0, 0, 0.1))  # a ball to roll: `roll` turns it, `post` moves it

    def solve(self, c):
        """Feet stay on the ground: `hoofFL` moves the first, third... on the left and the second on the right, `hoofFR` the others. `claws` 1 folds all legs under the body, `fan` turns the hind body, `bite` opens the jaws. Hands are places on the body as built."""
        c = {**STAND, **c}; B, out = self.bones, {}; T = turn(*c["tilt"]); home = B["trunk"][1]; p = home + A(*c["trunk"]); out["trunk"] = (T, p); at = lambda v: p + T @ (v - home); follow = lambda b: out[B[b][0]][1] + out[B[b][0]][0] @ (B[b][1] - B[B[b][0]][1])
        out["belly"] = (T @ turn(*c["fan"]), follow("belly")); H = T @ turn(*c["crane"]) @ turn(*c["nod"]); out["muzzle"] = (H, follow("muzzle")); fold = min(1.0, max(0.0, c["claws"][0]))
        for s, x in (("L", 1), ("R", -1)):
            out[f"jaw{s}"] = (H @ turn(yaw=x * c["bite"][0]), follow(f"jaw{s}"))
            for i in range(self.n):
                a, b = f"up{i}{s}", f"lo{i}{s}"; h, k, f = B[a][1], B[a][2], B[b][2]; foot = f + A(*c["hoofFL" if (i % 2 == 0) == (s == "L") else "hoofFR"]); tuck = at(h * (0.45, 1, 1) + (f - h) * (0.30, 0.45, 0.42)); goal = foot * (1 - fold) + tuck * fold; rest = unit(k - (h + f) / 2); hint = T @ rest
                kn, end = self.reach(at(h), goal, np.linalg.norm(k - h), np.linalg.norm(f - k), hint); out[a] = (frame(kn - at(h), hint) @ frame(k - h, rest).T, at(h)); out[b] = (frame(end - kn, hint) @ frame(f - k, rest).T, kn)
            if f"arm{s}" in B:
                a, b, d = f"arm{s}", f"fore{s}", f"hand{s}"; h, k, f = B[a][1], B[a][2], B[b][2]; rest = unit(k - (h + f) / 2); hint = T @ unit(A(*c[f"elbow{s}"])); kn, end = self.reach(at(h), at(A(*c[f"hand{s}"])), np.linalg.norm(k - h), np.linalg.norm(f - k), hint); out[a] = (frame(kn - at(h), hint) @ frame(k - h, rest).T, at(h)); out[b] = (frame(end - kn, hint) @ frame(f - k, rest).T, kn); way = T @ unit(A(*c[f"haft{s}"])); up = A(0, 0.3, 1); out[d] = (frame(way, T @ up) @ frame(B[d][2] - B[d][1], up).T, end)
        for i in range(3):
            for s, x in (("L", 1), ("R", -1)):
                if (b := f"wing{i}{s}") in B: out[b] = (T @ turn(yaw=x * c["wrist"][i]) @ turn(roll=-x * c["wing"][i]), follow(b))
        if "ball" in B: out["ball"] = (turn(c["roll"][0]), B["ball"][1] + A(*c["post"]))
        if "load" in B: q = B["load"][0]; out["load"] = (out[q][0] * (1.0 if c["load"][0] > 0.5 else 0.0), follow("load"))
        return out


class Chain:
    """A body in many equal parts behind a head, each with a pair of legs: centipedes. `path`: the middles of the parts from the neck to the tail; `legs`: how a left leg goes from its part, as (hip, knee, foot).
    Controls: `wave` (share of a step, sway to the sides, how far the front is lifted), `trunk` and `tilt` (move the front third), `crane`, `bite`, `claws` (1: legs drawn in)."""
    def __init__(self, path, nose, jaw, legs):
        P = self.path = np.array(path, float); n = self.n = len(P); self.fat, self.springs, self.skirt, self.clear, self.legs, self.arms = {}, [], {}, 0.1, 1.0, 1.0; self.bones, self.way = {}, []
        for i in range(n):
            d = P[max(i - 1, 0)] - P[min(i + 1, n - 1)]; d[2] = 0; d = unit(d); side = np.cross(d, (0, 0, 1.0)) * -1; self.way.append(d); self.bones[f"seg{i}"] = (None, P[i], P[i] + d * 0.1); at = lambda v: P[i] + side * v[0] - d * v[1] + A(0, 0, v[2])
            for s, x in (("L", 1), ("R", -1)): h, k, f = (at((v[0] * x, v[1], v[2])) for v in legs); self.bones[f"up{i}{s}"] = (f"seg{i}", h, k); self.bones[f"lo{i}{s}"] = (f"up{i}{s}", k, f)
        self.bones["muzzle"] = ("seg0", P[0], A(*nose)); self.J = dict(trunk=P[0])
        for s, x in (("L", 1), ("R", -1)): self.bones[f"jaw{s}"] = ("muzzle", A(*jaw) * (x, 1, 1), A(*jaw) * (x, 1, 1) + (0, -0.1, 0))
    hang = Biped.hang

    def solve(self, c):
        c = {**STAND, **c}; B, out, n = self.bones, {}, self.n; follow = lambda b: out[B[b][0]][1] + out[B[b][0]][0] @ (B[b][1] - B[B[b][0]][1]); t, sway, rise = c["wave"]; front = np.clip(1 - np.arange(n) / (n * 0.42), 0, 1); Q = self.path.copy(); fold = c["claws"][0]
        for i in range(n): side = np.cross(self.way[i], (0, 0, 1.0)); e = min(1, i / 3) * 0.7 + 0.3; Q[i] += side * sway * e * math.sin(2 * math.pi * t - i * 0.75) + A(*c["trunk"]) * front[i] ** 0.8 + A(0, 0.10, 1) * rise * front[i] ** 1.6
        for i in range(n):
            a, b = Q[max(i - 1, 0)], Q[min(i + 1, n - 1)]; old, new = self.path[max(i - 1, 0)] - self.path[min(i + 1, n - 1)], a - b; R = swing(unit(old), unit(new)); R = turn(*(np.array(c["tilt"], float) * front[i])) @ R @ turn(roll=c["roll"][0]); out[f"seg{i}"] = (R, Q[i]); up = min(1.0, max(0.0, (Q[i][2] - self.path[i][2]) * 4))
            for s, x in (("L", 1), ("R", -1)):
                ph = 2 * math.pi * (t * 2 - i * 0.22 + (0.5 if x < 0 else 0)); go = c["load"][1]; step = turn(yaw=x * 20 * go * math.sin(ph)) @ turn(roll=-x * (14 * go * max(0, math.cos(ph)) + 24 * up + 34 * fold)); axis = self.way[i]; out[f"up{i}{s}"] = (R @ step, follow(f"up{i}{s}")); out[f"lo{i}{s}"] = (R @ step @ about(axis, x * (30 * up + 95 * fold)), follow(f"lo{i}{s}"))
        H = out["seg0"][0] @ turn(*c["crane"]); out["muzzle"] = (H, follow("muzzle"))
        for s, x in (("L", 1), ("R", -1)): out[f"jaw{s}"] = (H @ turn(yaw=x * c["bite"][0]), follow(f"jaw{s}"))
        return out


def about(axis, deg):
    """A turn round any axis."""
    x, y, z = unit(A(*axis)); a = math.radians(deg); K = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0))); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


class Mounted(Biped):
    """A rider on a steed. The rider is built standing at the middle, as if on foot, and only a pose puts him in the saddle, so all gear fits."""
    def __init__(self, joints, steed):
        super().__init__(joints); self.steed = steed; assert not set(self.bones) & set(steed.bones), "rider and steed share a bone name"; self.bones.update(steed.bones); self.lift = steed.J["saddle"] - self.bones["pelvis"][1]

    def solve(self, c):
        c = {**STAND, **c}; beast = self.steed.solve(c); T, p = beast["trunk"]; home = self.steed.bones["trunk"][1]; on = min(1.0, max(0.0, c["seat"][0])); out = super().solve(c)
        for b, (R, q) in out.items():
            if on > 0.001:
                u, _, v = np.linalg.svd(on * (T @ R) + (1 - on) * R); out[b] = (u @ v, on * (p + T @ (q + self.lift - home)) + (1 - on) * q)
        return {**beast, **out}


STAND.update(wing=(0, 0, 0), wrist=(0, 0, 0), bank=(0, 0, 0), fan=(0, 0, 0), claws=(0, 0, 0))
# Wings: how high the whole wing, its forearm and its hand are lifted; how far each is swept back; extra lift of the left and right wing, and a twist; the tail's
# pitch; how far the feet reach forward, as degrees at the hip and the knee.
STAND.update(crew=(0, 0, 0), frame=(0, 0, 0), lean=(0, 0, 0), post=(0, 0, 0), beam=(0, 0, 0), roll=(0, 0, 0), off=(0, 0, 0), load=(1, 0, 0))
# A war machine: where its hand stands and which way they face (x, y, yaw), its frame and how that leans, its uprights, its throwing arm or barrel, how far the wheels
# have turned, how far they have come off, and whether it is loaded.


class Crewed(Biped):
    """A machine at the middle and one of its crew, built at the middle too: only a pose puts them beside it. `J` names the pivot of the beam, where the load lies and the wheels {name: middle}."""
    def __init__(self, joints, J, wheels):
        super().__init__(joints); up = A(0, 0, 0.2); self.hug = False; self.wheels = {n: A(*v) for n, v in wheels.items()}
        self.bones.update(frame=(None, A(0, 0, 0.3), A(0, 0, 0.5)), post=("frame", A(*J["post"]), A(*J["post"]) + up), beam=("frame", A(*J["pivot"]), A(*J["pivot"]) + up), load=("beam", A(*J["load"]), A(*J["load"]) + up), **{n: ("frame", v, v + up) for n, v in self.wheels.items()})

    def solve(self, c):
        c = {**STAND, **c}; B = self.bones; x, y, yaw = c["crew"]; T = turn(yaw=yaw); F = turn(*c["lean"]); at = B["frame"][1] + A(*c["frame"])
        for s in "LR":
            if any(c[f"hold{s}"]): c[f"grip{s}"] = T.T @ (at + F @ (A(*c[f"hold{s}"]) - B["frame"][1]) - A(x, y, 0))
        man = {b: (T @ R, T @ p + A(x, y, 0)) for b, (R, p) in super().solve(c).items()}; on = lambda b: at + F @ (B[b][1] - B["frame"][1]); out = {"frame": (F, at), "post": (F @ turn(*c["post"]), on("post")), "beam": (F @ turn(*c["beam"]), on("beam"))}
        R, p = out["beam"]
        if "snap" in B: out["snap"] = (R, p + R @ (B["snap"][1] - B["beam"][1] - A(0, self.slack * (c["load"][0] < 0.5), 0)))  # the string of a great bow flies straight when the bolt is gone
        out["load"] = (R * (1.0 if c["load"][0] > 0.5 else 0.0), p + R @ (B["load"][1] - B["beam"][1]))
        if "cargo" in B:
            R, p = man["handR"]
            if self.hug: R, p = T, sum(man[f"hand{s}"][1] + man[f"hand{s}"][0] @ self.haft[s][1] * 0.09 * self.arms for s in "LR") / 2  # between his two hands
            out["cargo"] = (R * float(c["draw"][2] > 0.5), p)
        if "cord" in B: s = self.pulls; R, p = man[f"hand{s}"]; out["cord"] = (F, p + R @ self.haft[s][1] * 0.09 * self.arms if c["draw"][0] > 0 else on("cord"))  # in his hand, or hanging from the machine
        for n, v in self.wheels.items():  # a lost wheel rolls away and falls flat, but not onto the one who lies there
            s = np.sign(v[0]) or 1.0; off = c["off"][0] * (s * x < 0.3); q = on(n) + A(s * 0.30, 0.10 * np.sign(v[1]), 0) * off; q[2] = (1 - off) * max(q[2], 0.02) + off * 0.05; out[n] = (F @ turn(roll=s * 84 * off) @ turn(c["roll"][0]), q)
        return {**man, **out}


class Aboard(Biped):
    """Someone who stands on a thing that moves: a boat, a disc, a howdah. The deck is at height 0; `frame` lifts and moves everything, `lean` tilts it, `crew` is where they stand on it. `load`: the middle of what leaves the gun; `post`: the foot of a mast."""
    def __init__(self, joints, load=(0, -1, 0.5), post=(0, 0, 0)):
        super().__init__(joints); up = A(0, 0, 0.2); self.bones.update({n: (None, A(*p), A(*p) + up) for n, p in (("frame", (0, 0, 0)), ("post", post), ("load", load))})

    def solve(self, c):
        c = {**STAND, **c}; x, y, yaw = c["crew"]; T, F, at = turn(yaw=yaw), turn(*c["lean"]), A(*c["frame"]); on = lambda p: at + F @ p; man = {b: (F @ T @ R, on(T @ p + A(x, y, 0))) for b, (R, p) in super().solve(c).items()}
        return {**man, "frame": (F, at), "post": (F @ turn(*c["post"]), on(self.bones["post"][1])), "load": (F * (1.0 if c["load"][0] > 0.5 else 0.0), on(self.bones["load"][1]))}


# ---------------------------------------------------------------- tying points to bones

class Body:
    """The objects of one fighter and the bones each point follows."""
    def __init__(self, rig): self.rig, self.ties, self.parts, self.thrusts, self.size, self.yoke, self.layer, self.manes = rig, [], [], False, 1.0, None, {}, {}  # manes: long hair that lies on the clothes (mane.py); layer: which pieces are cloth of the trunk or of the arms

    def on(self, bone, *things):
        """Rigid on one bone."""
        for o in flat(things): self.ties.append((o, lambda P, b=bone: {b: np.ones(len(P))}, False))
        return things[0]

    def skin(self, bones, *things, sharp=6, whole=False):
        """Bends with several bones, by nearness. `whole` moves each strand in one piece, from its root."""
        kind = "sleeve" if "armL" in bones and "foreL" in bones and len(bones) == 3 or "armR" in bones and "foreR" in bones and len(bones) == 3 else "trunk" if "chest" in bones and set(bones) <= {"pelvis", "spine", "chest", "neck"} else None
        for o in flat(things): self.layer[o.name] = kind; self.ties.append((o, lambda P, b=bones: near(self.rig, P, b, sharp), whole))
        return things[0]

    def by(self, weights, *things, whole=False):
        """`weights(points)` gives {bone: share of each point}."""
        for o in flat(things): self.ties.append((o, weights, whole))
        return things[0]

    def freeze(self):
        """Bakes the modifiers and works out which bones move each point."""
        if hasattr(self, "trail") and self.trail[0] in ("handR", "handL") and type(self.rig) is Biped: self.rig.tips = {self.trail[0][-1]: A(*self.trail[2])}  # shortcut: only on foot; a rider's ground is not at 0
        self.names = list(self.rig.bones); index = {n: i for i, n in enumerate(self.names)}; dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        X, I, W, at = [], [], [], 0; self.ties.sort(key=lambda t: t[0].name in self.manes); done = set(); self.ties = [t for t in self.ties if t[0].name not in self.manes or not (t[0].name in done or done.add(t[0].name))]  # the first tie of long hair counts
        bed = None  # what the hair lies on comes first
        for o, weigh, whole in self.ties:
            if o.type == "MESH":
                if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
                if self.yoke and self.layer.get(o.name) in ("trunk", "sleeve") and o.name not in self.layer.get("skin", ()): self.yoke.refine(o.data, 2 if kit.fine else 1)
                P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); root = P
                if not (o.get("woody") and "rest" in o.data.attributes): a = o.data.attributes.get("rest") or o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", P.ravel())
            else:
                P = np.empty(len(o.data.points) * 3, np.float32); o.data.points.foreach_get("position", P); P = P.reshape(-1, 3); k = len(P) // len(o.data.curves); root = np.repeat(P[::k], k, 0) if whole else P
            if o.name in self.manes and self.manes[o.name] is None: P = root = (P + end).astype(np.float32)
            elif o.name in self.manes:
                if bed is None: from mane import Bed; bed = Bed(self, np.concatenate(X), self.parts)
                front, gap = self.manes[o.name]; S = P.reshape(len(front), -1, 3).astype(float)
                if gap is None: line = S.mean(0, keepdims=True); by = bed.lay(line.copy(), front[:1], o.get("lift", 0.022)) - line; S = S + by; end = by[0, -1]  # a braid moves in one piece
                else: S = bed.lay(S, front, gap)
                P = root = S.reshape(-1, 3).astype(np.float32)
            kind = self.layer.get(o.name); w = weigh(root.astype(float))
            if self.yoke and kind == "mantle":  # the hem of a hood lies on the coat, whatever the shoulder under it does
                w = self.yoke.tie(root.astype(float), w, False)
                for s in "LR": w[f"delt{s}"] = w[f"delt{s}"] + w.pop(f"arm{s}")  # it slides over a raised arm and does not go with it
                P = self.yoke.above(root).astype(np.float32); o.data.vertices.foreach_set("co", P.ravel())
            elif self.yoke and kind:
                w = self.yoke.tie(root.astype(float), w, kind == "sleeve"); k = 1 if o.type == "MESH" else len(P) // len(o.data.curves); at_ = root[::k]  # a hair goes where its root goes
                moved = self.yoke.fit(at_, kind == "sleeve", o.name in self.layer.get("skin", ()), kit.of_plate(o)) - at_; P = (P + np.repeat(moved, k, 0)).astype(np.float32)
                if o.type != "MESH": o.data.points.foreach_set("position", P.ravel())
            M = np.zeros((len(P), len(self.names)), np.float32)
            for b, v in w.items(): M[:, index[b]] += v
            top = np.argsort(-M, axis=1)[:, :4]; v = np.take_along_axis(M, top, 1); v /= np.maximum(v.sum(1, keepdims=True), 1e-9)
            X.append(P); I.append(top); W.append(v); self.parts.append((o, at, at + len(P))); at += len(P)
        self.X, self.I, self.W = np.concatenate(X), np.concatenate(I), np.concatenate(W).astype(np.float32)
        self.heads = np.array([self.rig.bones[n][1] for n in self.names], np.float32); self.drape(index)
        return self

    def weights_of(self, o, P): return next(w for x, w, _ in self.ties if x is o)(P.astype(float))

    def drape(self, index):
        """Finds the cloth that hangs over the legs, and how thick the legs under it are."""
        self.over, self.shins = None, []; hung = [index[n] for n in self.rig.skirt]
        if not hung or "thighL" not in index: return
        share = lambda names: np.where(np.isin(self.I, names), self.W, 0).sum(1); loose = share(hung) > 0.02; at = []
        for _, a, b in self.parts:
            if loose[a:b].mean() > 0.3: k = a + np.nonzero(loose[a:b])[0]; at.append(k)
        if not at: return
        seen = lambda k: (lambda P: (np.hypot(P[:, 0], P[:, 1]), np.stack([np.arctan2(P[:, 0], -P[:, 1]) * 0.25, P[:, 2]], 1)))(self.X[k])
        def wider(a, b): (ra, ua), (rb, ub) = seen(a), seen(b); d, n = cKDTree(ub).query(ua); k = d < 0.03; return not k.any() or np.median(ra[k] - rb[n[k]]) > -0.006
        stack = []
        for k in at: stack.insert(next((i + 1 for i in range(len(stack) - 1, -1, -1) if wider(k, stack[i])), 0), k)  # what is wider, or was put on later, lies on top
        at = stack; gap = [np.full(len(k), 0.010 + 0.008 * min(i, 3)) for i, k in enumerate(at)]
        self.upon = [(k, np.concatenate(at[:i])) for i, k in enumerate(at) if i]; at = np.concatenate(at); out = self.X[at] - self.X[at].mean(0) * (0, 1, 0); out[:, 2] = 0; self.over = (at, out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6), np.concatenate(gap), index["pelvis"])
        P = self.X[at]; r = np.hypot(P[:, 0], P[:, 1]); near_ = cKDTree(P).query(P, k=min(40, len(P)), distance_upper_bound=0.05); k = np.minimum(near_[1], len(P) - 1); w = np.isfinite(near_[0]); self.fold = np.clip(r - (r[k] * w).sum(1) / w.sum(1), -0.02, 0.02)
        legs = [index[b + s] for b in ("thigh", "shin", "hock", "foot") for s in "LR" if b + s in index]; free = np.ones(len(self.X), bool); free[at] = False; self.limbs = np.nonzero(free & (share(legs) > 0.1))[0]; self.of = np.array(legs)[np.argmax([share([b])[self.limbs] for b in legs], 0)]; self.loose = np.clip(share(hung)[at] * 1.5, 0, 1); self.strip = (share([index[n] for n in self.rig.skirt if n.startswith("skirt")])[at] < 0.01)[:, None]
        for s in "LR":
            for b in (f"thigh{s}", f"shin{s}"):
                _, a, c = self.rig.bones[b]; P = self.X[share([index[b]]) > 0.6]
                if len(P) < 50: continue
                t = (P - a) @ (c - a) / ((c - a) @ (c - a)); d = np.linalg.norm(P - a - t[:, None] * (c - a), axis=1); self.shins.append((index[b], a, c, [np.percentile(d[k], 93) if (k := abs(t - q) < 0.08).sum() > 8 else 0.0 for q in np.linspace(0, 1, 9)]))

    def lift(self, out, R, p, every):
        """Legs push the cloth over them outwards, so nothing pokes through it."""
        at, side, gap, hips = self.over; k = at % every == 0; at, side, gap, strip = at[k] // every, side[k] @ R[hips].T, gap[k] + np.maximum(self.fold[k], -0.007), self.strip[k];  # with its folds, and its back behind its front
        Q = out[at].astype(float)
        for b, a, c, thick in self.shins:
            a, c = R[b] @ a + p[b], R[b] @ c + p[b]; l = np.linalg.norm(c - a); u = (c - a) / l; t = (Q - a) @ u / l; below = 0.12 + (0.9 * np.clip((-u[2] - 0.3) / 0.4, 0, 1) if self.names[b].startswith("thigh") else 0); near_ = (t > 0) & (t < 1 + below)  # from a knee the cloth hangs down
            if not near_.any(): continue
            q = Q[near_] - a; q = q - (q @ u)[:, None] * u; o = side[near_]; level = np.clip((u[2] + 0.75) / 0.25, 0, 1) * np.clip((o @ (u + (0, 0, 1)) + 0.3) / 0.3, 0, 1)[:, None] * strip[near_]; o = o * (1 - level) + (0, 0, 0.6); o = o - (o @ u)[:, None] * u;  # over a thigh that is lifted high, upwards; a strip would split on it
            n = np.linalg.norm(o, axis=1); o = np.where(n[:, None] > 0.5, o / np.maximum(n, 1e-6)[:, None], q / np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None])
            need = (np.interp(t[near_], np.linspace(0, 1, 9), thick) + gap[near_]) * np.clip(t[near_] / 0.12, 0, 1) ** 0.5; along = (q * o).sum(1); wide = np.sqrt(np.maximum((q * q).sum(1) - along ** 2, 0)); far = np.where(wide < 0.6 * need, np.sqrt(np.maximum(need ** 2 - wide ** 2, 0)), np.maximum(1.25 * need - 0.75 * wide, 0));  # beside the leg it runs down in a slope, not round it like a pipe
            push = np.where(far > 0, np.clip(far - along, 0, 0.35), 0) * np.clip((1 + below - t[near_]) / (below - 0.10), 0, 1); Q[near_] += push[:, None] * o
        out[at] = Q
        if every > 1: return
        mid, H = p[hips] + R[hips] @ self.heads[hips], R[hips]; turned = lambda k: (lambda q: (np.hypot(q[:, 0], q[:, 1]), np.stack([np.arctan2(q[:, 0], -q[:, 1]) * 0.25, q[:, 2]], 1)))((out[k] - mid) @ H)
        for a, b in self.upon:  # an apron stays on top of the coat, seen from the hips outwards
            (ra, ua), (rb, ub) = turned(a), turned(b); d, n = cKDTree(ub).query(ua, k=6); under = np.where(d < 0.030, rb[n], 0).max(1) + 0.010; push = np.clip(under - ra, 0, 0.18); q = (out[a] - mid) @ H; q[:, 2] = 0; out[a] += (push / np.maximum(ra, 1e-3))[:, None] * q @ H.T

    def settle(self, out, R, p, every):
        """Cloth over a raised thigh, or on one who sinks or lies, rests on the legs like a sheet; what is under the legs lies on the ground."""
        if every > 1 or not len(self.limbs): return
        at, side, gap, hips = self.over; side = side @ R[hips].T; up = side[:, 2]; high = (p[hips] + R[hips] @ self.heads[hips])[2]; Q = out[at].astype(float)
        for b, a, c, _ in self.shins[::2]:  # someone kneels: the coat lies over the thigh
            th = R[b] @ (c - a); th = th / np.linalg.norm(th); w = np.clip((th[2] + 0.75) / 0.25, 0, 1)
            if w == 0: continue
            d = sheet(out[self.limbs[self.of == b]], Q, 1.5) + gap + self.fold - Q[:, 2]; Q[:, 2] += self.loose * np.where((d > 0) & (d < 0.9), d, 0) * w * np.clip((side[:, :2] @ th[:2] + 0.3) / 0.2, 0, 1)
        tilt = np.clip((0.90 - R[hips][2, 2]) / 0.55, 0, 1); s = tilt * np.clip((0.80 - high) / 0.35, 0, 1)
        if tilt > 0:
            over = np.clip((up + 0.25) / 0.35, 0, 1); rest = (sheet(out[self.limbs], Q) + gap + self.fold) * over + (0.012 + np.maximum(self.fold, 0)) * (1 - over); d = rest - Q[:, 2]
            Q[:, 2] += self.loose * np.where(d > 0, d * np.maximum(np.clip((up - 0.15) / 0.3, 0, 1), np.clip((up + 0.25) / 0.2, 0, 1) * min(1, 3 * tilt)), d * s)
        out[at] = Q
        if tilt > 0:
            faces = np.zeros(len(out)); faces[at] = up
            for a, b in self.upon:  # an apron comes to lie on the coat, not in it
                a, b = a[faces[a] > -0.1], b[faces[b] > -0.1]
                if len(a) and len(b): out[a, 2] = resting(out[a], out[b])

    def points(self, pose, facing=0.0, at=(0, 0, 0), floor=True, every=1):
        """Where every point is in a pose, turned by `facing` degrees and moved. `every` 9: only each ninth, to measure with."""
        X, I, W = self.X[::every], self.I[::every], self.W[::every]
        R = np.array([pose[n][0] for n in self.names], np.float32); p = np.array([pose[n][1] for n in self.names], np.float32) - np.einsum("nij,nj->ni", R, self.heads)
        out = np.zeros_like(X)
        for k in range(4):
            i, w = I[:, k], W[:, k:k + 1]; use = np.nonzero(w[:, 0] > 1e-4)[0]
            out[use] += w[use] * (np.einsum("nij,nj->ni", R[i[use]], X[use]) + p[i[use]])
        if self.over: self.lift(out, R, p, every); self.settle(out, R, p, every)
        if floor: low = out[:, 2] < 0.006; out[low, 2] = 0.006 + (out[low, 2] - 0.006) * 0.03  # cloth and limbs rest on the ground
        return out @ turn(yaw=facing).T.astype(np.float32) * self.size + np.array(at, np.float32)

    def show(self, Q):
        """Writes points into the scene."""
        for o, a, b in self.parts:
            if o.type == "MESH": o.data.vertices.foreach_set("co", Q[a:b].ravel()); o.data.update()
            else: o.data.points.foreach_set("position", Q[a:b].ravel()); o.data.update_tag()


def resting(A, B):
    """How high the points A lie when they rest on the cloth points B under them."""
    d, n = cKDTree(B[:, :2]).query(A[:, :2], k=range(1, min(8, len(B)) + 1))  # a list of neighbours, so that a single one keeps its column too
    return np.maximum(A[:, 2], np.where(d < 0.030, B[n, 2], 0).max(1) + 0.010)


def sheet(L, Q, steep=1.1, cell=0.025):
    """How high a sheet laid over the points L would lie above each point of Q; it runs down beside them as steeply as `steep`."""
    lo = np.minimum(L[:, :2].min(0), Q[:, :2].min(0)) - 3 * cell; n = np.ceil((np.maximum(L[:, :2].max(0), Q[:, :2].max(0)) + 3 * cell - lo) / cell).astype(int) + 1
    top = np.zeros(n); g = np.round((L[:, :2] - lo) / cell).astype(int); np.maximum.at(top, (g[:, 0], g[:, 1]), L[:, 2])
    for _ in range(24):
        h = np.pad(top, 1, "edge"); top = np.maximum(top, np.max([h[2:, 1:-1], h[:-2, 1:-1], h[1:-1, 2:], h[1:-1, :-2]], 0) - steep * cell); top = np.maximum(top, np.max([h[2:, 2:], h[:-2, 2:], h[2:, :-2], h[:-2, :-2]], 0) - steep * cell * 1.41)
    for _ in range(3): h = np.pad(top, 1, "edge"); h = (h[2:] + 2 * h[1:-1] + h[:-2]) / 4; top = (h[:, 2:] + 2 * h[:, 1:-1] + h[:, :-2]) / 4  # or the cells show as steps in the cloth
    top = top + 0.005  # what the smoothing took off a knee
    g = (Q[:, :2] - lo) / cell; i = np.floor(g).astype(int); f = g - i; H = lambda a, b: top[i[:, 0] + a, i[:, 1] + b]
    return (H(0, 0) * (1 - f[:, 0]) + H(1, 0) * f[:, 0]) * (1 - f[:, 1]) + (H(0, 1) * (1 - f[:, 0]) + H(1, 1) * f[:, 0]) * f[:, 1]


def near(rig, P, bones, sharp=6):
    out = {}
    for b in bones:
        _, a, c = rig.bones[b]; d = c - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); out[b] = (rig.fat.get(b, 1.0) / (np.linalg.norm(P - a - t[:, None] * d, axis=1) + 0.01)) ** sharp
    s = sum(out.values()); return {b: w / s for b, w in out.items()}


# ---------------------------------------------------------------- skeletons

HUMAN = dict(hip=(0.105, 0.02, 0.90), spine=(0, 0.02, 1.00), chest=(0, 0.01, 1.17), neck=(0, 0.025, 1.43), head=(0, 0.02, 1.52), shoulder=(0.215, 0.01, 1.365), elbow=(0.40, 0.03, 1.14), wrist=(0.525, -0.06, 0.93),
             knee=(0.135, -0.03, 0.50), ankle=(0.155, 0.03, 0.105), toe=(0.175, -0.15, 0.03))
BROAD = dict(hip=(0.15, 0.03, 0.78), spine=(0, 0.04, 0.90), chest=(0, 0.02, 1.08), neck=(0, -0.10, 1.40), head=(0, -0.17, 1.46), shoulder=(0.345, 0.0, 1.33), elbow=(0.60, 0.06, 1.05), wrist=(0.78, -0.08, 0.80),
             knee=(0.22, -0.06, 0.44), ankle=(0.245, 0.03, 0.115), toe=(0.29, -0.20, 0.035))
BEAST = dict(hip=(0.12, 0.05, 0.88), spine=(0, 0.05, 0.98), chest=(0, 0.02, 1.17), neck=(0, -0.05, 1.47), head=(0, -0.13, 1.56), shoulder=(0.27, 0.0, 1.38), elbow=(0.47, 0.06, 1.12), wrist=(0.61, -0.06, 0.89),
             knee=(0.18, -0.12, 0.58), hock=(0.20, 0.17, 0.30), ankle=(0.21, 0.06, 0.075), toe=(0.225, -0.10, 0.03))
STAND.update(wind=(0, 0, 0), swing=(0, 0, 0), reach=(0, 0, 0))  # clockwork.Works: how far the key and the wheels have turned, a pendulum (pitch, roll, yaw), how far an arm on a spring has shot out
STAND.update(wave=(0, 0, 0))  # rig.Chain: share of a step, sway, how far the front is lifted
