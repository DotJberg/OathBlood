"""How fighters move. A move is a function of time, 0 to 1, that gives the controls of a pose (see rig.STAND).

Every move starts from the fighter's own guard, so one slash or one death fits all who stand differently.
"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from rig import STAND, HUMAN, turn

FRAMES = dict(idle=6, walk=8, attack=8, hit=3, die=6, breath=8)  # the rows of a sheet, in this order; the last only for those who breathe
LOOPS = ("idle", "walk")
STRIKE = (4, 5)  # the attack frames in which the blow lands and its blade leaves a streak
sin, cos, TAU = math.sin, math.cos, 2 * math.pi


def plus(a, b): return tuple(x + y for x, y in zip(a, b))


def keys(guard, *rows):
    """Smooth movement through poses at given frames. The viewer stands at about (-0.5, -0.6, 0.6): a weapon on that line is only a dot, so it comes back to the guard upright. A pose names only what differs from the guard; ("+", x, y, z) adds to it."""
    guard = {**STAND, **guard}; T, X = [], []
    for t, change in rows:
        c = dict(guard)
        for k, v in change.items(): assert k in STAND, k; c[k] = plus(guard[k], v[1:]) if v[0] == "+" else v
        T.append(t); X.append(np.concatenate([np.array(c[k], float) for k in STAND]))
    f = PchipInterpolator(T, np.array(X))
    def move(t):
        x = f(min(max(t, T[0]), T[-1])); return {k: tuple(x[3 * i:3 * i + 3]) for i, k in enumerate(STAND)}
    return move


def amend(move, poses, frames=8):
    """The same move with some of its key poses changed: {frame: {control: value}}. Between them and their neighbours it goes straight."""
    def new(t):
        x = min(max(t, 0), 1) * frames; i = int(x); k = x - i; c = dict(move(t)); a, b = poses.get(i, {}), poses.get(i + 1, {})
        for n in {*a, *b}: p, q = (np.array(d.get(n) or move(j / frames)[n], float) for d, j in ((a, i), (b, i + 1))); c[n] = tuple(p + (q - p) * k)
        return c
    return new


def shift(c, **more):
    for k, v in more.items(): c[k] = plus(c[k], v)
    return c


def idle(guard, breath=1.0):
    guard = {**STAND, **guard}
    def move(t):
        a, b = sin(TAU * t), sin(TAU * t - 0.9)
        return shift(dict(guard), root=(0.004 * b, 0, -0.021 * breath * a), spine=(3.6 * breath * a, 0, 1.6 * b), head=(-1.8 * breath * b, 0, 3.0 * a), handR=(-0.008, 0, 0.032 * breath * b), handL=(0.006, 0, 0.026 * breath * b), haftR=(-0.03 * a, 0.10 * b, 0))
    return move


def walk(guard, stride=0.31, lift=0.12, sway=1.2, bounce=0.034, lean=6.0, arms=0.14, free=0.8):
    """`guard` is how it holds its arms on the march; the feet are placed here. `free`: how much the left arm swings against the right."""
    guard = {**STAND, **guard}
    def foot(t):
        t %= 1.0
        if t < 0.58: k = t / 0.58; up = max(0, k - 0.70) / 0.30; pitch = -14 * max(0, 1 - k * 7) + 26 * up ** 1.4; return (0, stride * (2 * k - 1), 0.055 * up ** 1.4), (pitch, 0, 0)
        k = (t - 0.58) / 0.42; s = 0.5 - 0.5 * cos(math.pi * k)
        return (0, stride * (1 - 2 * s), lift * sin(math.pi * k) ** 0.9 + 0.055 * (1 - k) ** 2), (26 * (1 - k) ** 1.2 - 14 * k ** 2 + 10 * sin(math.pi * k), 0, 0)
    def move(t):
        c = dict(guard); a = sin(TAU * t); c["footL"], c["stepL"] = foot(t); c["footR"], c["stepR"] = foot(t + 0.5); swing = cos(TAU * t); more = min(sway, 1.2)  # left foot lands at 0; who sways a lot already gets no `more`
        low = -bounce * cos(2 * TAU * (t - 0.06))
        return shift(c, root=(0.014 * sway * a, 0, low - 0.03), hips=(lean * 0.4, (2.2 * sway + 0.8 * more) * a, -(5 * sway + 3 * more) * swing), spine=(lean * 0.6, -(2.5 * sway + 1.5 * more) * a, (15 * sway + 5 * more) * swing), head=(-lean * 0.7, 1.5 * more * a, -(9 * sway + 2 * more) * swing),
                     handR=(0, -arms * swing, 0.02 * abs(swing) + 0.4 * low), handL=(0, arms * free * swing, 0.4 * low), haftR=(0.05 * a, 0.18 * swing, 0))
    return move


def slash(guard, reach=1.0, jaw=0):
    """A cut from over the right shoulder down across the body. `jaw` opens the mouth of those who have one that moves."""
    r, guard = reach, {**STAND, **guard}; wide = dict(jaw=(guard["jaw"][0] + jaw, 0, 0))
    return keys(guard, (0, {}),
        (1 / 8, dict(root=("+", 0, 0.05, -0.03), hips=("+", -2, 0, -6), spine=(-3, 0, -14), handR=(-0.42, 0.02, 1.42), haftR=(-0.45, 0.25, 0.9), head=("+", 0, 0, 8))),
        (2 / 8, dict(root=("+", 0, 0.08, -0.05), hips=("+", -4, 0, -8), spine=(-9, -4, -20), handR=(-0.40, 0.02, 1.62), haftR=(-0.30, 0.50, 0.90), elbowR=(-1, 0.3, 0.2), head=("+", 2, 0, 16), footL=("+", 0, 0.02, 0.05), stepL=("+", -10, 0, 0))),
        (3 / 8, dict(**wide, root=("+", 0, -0.11, -0.04), hips=("+", 3, 0, 2), spine=(4, 0, 4), handR=(-0.40, -0.18, 1.80), haftR=(-0.06, -0.10, 1.0), elbowR=(-1, -0.1, 0.3), head=("+", 2, 0, 0), footL=("+", 0, -0.14 * r, 0.04), stepL=("+", -12, 0, 0))),
        (4 / 8, dict(**wide, root=("+", 0, -0.17 * r, -0.08), hips=("+", 6, 0, 8), spine=(12, 2, 13), handR=(-0.14, -0.50, 1.38), haftR=(0.0, -1, 0.22), elbowR=(-1, 0.2, -0.3), head=("+", -7, 0, -10), footL=("+", 0, -0.20 * r, 0), handL=("+", 0.08, 0.10, -0.02), stepR=("+", 20, 0, 0), footR=("+", 0, -0.01, 0.045))),
        (5 / 8, dict(**wide, root=("+", 0, -0.18 * r, -0.11), hips=("+", 9, 0, 13), spine=(20, 5, 24), handR=(0.08, -0.44, 1.02), haftR=(0.60, -0.75, -0.45), elbowR=(-0.8, -0.3, -0.5), head=("+", -14, 0, -20), footL=("+", 0, -0.20 * r, 0), handL=("+", 0.12, 0.14, -0.03), stepR=("+", 24, 0, 0), footR=("+", 0, -0.01, 0.055))),
        (6 / 8, dict(root=("+", 0, -0.12 * r, -0.07), hips=("+", 5, 0, 6), spine=(11, 2, 11), handR=(-0.05, -0.42, 1.00), haftR=(0.30, -0.85, 0.05), head=("+", -7, 0, -8), footL=("+", 0, -0.14 * r, 0.03), handL=("+", 0.06, 0.07, 0), stepR=("+", 12, 0, 0), footR=("+", 0, 0, 0.025))),
        (7 / 8, dict(root=("+", 0, -0.03, -0.03), hips=("+", 1, 0, 2), spine=("+", 3, 0, 3), handR=("+", 0.10, -0.08, -0.04), haftR=("+", -0.15, 0.20, 0), footL=("+", 0, -0.02, 0))), (1, {}))


def thrust(guard, reach=1.0):
    """Shield first, then the point over its edge: how a line fights. Fits spears too."""
    r = reach; low = dict(elbowR=(-1, 0.5, 0.1))
    return keys(guard, (0, {}),
        (1 / 8, dict(**low, root=("+", 0, 0.04, -0.04), hips=("+", 0, 0, -6), spine=("+", 2, 0, -8), handR=(-0.42, -0.16, 1.18), haftR=(0.55, -0.45, 0.70), handL=("+", 0, -0.04, 0.04), head=("+", 0, 0, 10))),
        (2 / 8, dict(**low, root=("+", 0, 0.08, -0.09), hips=("+", 0, 0, -9), spine=("+", 3, -2, -13), handR=(-0.44, -0.08, 1.26), haftR=(0.60, -0.79, 0.12), handL=("+", -0.02, -0.08, 0.06), head=("+", -2, 0, 18), footL=("+", 0, 0.02, 0.05), stepL=("+", -10, 0, 0))),
        (3 / 8, dict(**low, root=("+", 0, -0.10 * r, -0.07), hips=("+", 4, 0, 0), spine=("+", 6, 0, -2), handR=(-0.36, -0.24, 1.32), haftR=(0.34, -0.94, 0.14), handL=("+", 0.06, -0.02, 0.02), head=("+", -6, 0, 4), footL=("+", 0, -0.17 * r, 0.04), stepL=("+", -12, 0, 0))),
        (4 / 8, dict(**low, root=("+", 0, -0.22 * r, -0.10), hips=("+", 6, 0, 14), spine=("+", 9, 2, 20), handR=(-0.16, -0.53, 1.36), haftR=(-0.24, -0.97, 0.17), handL=("+", 0.16, 0.12, -0.04), shield=(0.55, -1, 0.05), head=("+", -9, 0, -16), footL=("+", 0, -0.24 * r, 0), stepR=("+", 24, 0, 0), footR=("+", 0, -0.02, 0.055))),
        (5 / 8, dict(**low, root=("+", 0, -0.23 * r, -0.11), hips=("+", 7, 0, 16), spine=("+", 11, 2, 23), handR=(-0.14, -0.54, 1.33), haftR=(-0.32, -0.95, 0.16), handL=("+", 0.17, 0.13, -0.05), shield=(0.6, -1, 0.05), head=("+", -10, 0, -18), footL=("+", 0, -0.24 * r, 0), stepR=("+", 26, 0, 0), footR=("+", 0, -0.02, 0.06))),
        (6 / 8, dict(**low, root=("+", 0, -0.13 * r, -0.07), hips=("+", 3, 0, 4), spine=("+", 5, 0, 4), handR=(-0.36, -0.18, 1.26), haftR=(0.15, -0.9, 0.42), handL=("+", 0.07, 0.04, 0), head=("+", -4, 0, -2), footL=("+", 0, -0.15 * r, 0.03), stepR=("+", 10, 0, 0), footR=("+", 0, 0, 0.02))),
        (7 / 8, dict(root=("+", 0, -0.03, -0.03), spine=("+", 2, 0, 0), handR=("+", 0, -0.02, 0.04), haftR=(0.40, -0.35, 0.85), footL=("+", 0, -0.03, 0))), (1, {}))


def cleave(guard, reach=1.0, across=0.0):
    """A heavy weapon lifted high and brought straight down with the whole back. `across` lands it to the side, away from the viewer: for the very big, whose blow would leave the frame."""
    r = reach; x = across
    return keys(guard, (0, {}),
        (1 / 8, dict(root=("+", 0, 0.04, -0.08), hips=("+", 4, 0, -4), spine=("+", 8, 0, -8), handR=(-0.42, -0.10, 1.12), haftR=(-0.5, 0.1, 1), handL=("+", 0.04, -0.06, 0.10), head=("+", -6, 0, 6))),
        (2 / 8, dict(root=("+", 0, 0.07, 0.01), hips=("+", -6, 0, -6), spine=(-14, 0, -12), handR=(-0.40, -0.12, 1.60), haftR=(-0.16, 0.45, 0.90), elbowR=(-1, 0.1, 0.2), handL=(0.34, -0.42, 1.42), head=("+", 6, 0, 8), footL=("+", 0, -0.02, 0.08), stepL=("+", -14, 0, 0))),
        (3 / 8, dict(root=("+", 0, -0.08, 0.0), hips=("+", 0, 0, 0), spine=(0, 0, -2), handR=(-0.38, -0.20, 1.78), haftR=(-0.06, -0.10, 1.0), elbowR=(-1, -0.1, 0.2), handL=(0.42, -0.30, 1.30), head=("+", 0, 0, 2), footL=("+", 0, -0.16 * r, 0.05), stepL=("+", -10, 0, 0))),
        (4 / 8, dict(root=("+", 0, -0.19 * r, -0.10), hips=("+", 8, 0, 6), spine=(18, 0, 8), handR=(-0.12 + 0.25 * x, -0.52 + 0.12 * x, 1.34), haftR=(-0.02 + x, -1, 0.18 + 0.3 * x), elbowR=(-1, 0.1, -0.2), handL=(0.44, -0.12, 1.04), elbowL=(1, 0.5, -0.5), head=("+", -10, 0, -6), footL=("+", 0, -0.22 * r, 0), stepR=("+", 22, 0, 0), footR=("+", 0, 0, 0.05))),
        (5 / 8, dict(root=("+", 0, -0.20 * r, -0.16), hips=("+", 12, 0, 8), spine=(30, 0, 12), handR=(-0.10 + 0.30 * x, -0.46 + 0.08 * x, 1.06), haftR=(0.02 + 1.3 * x, -0.98, -0.12 + 0.3 * x), elbowR=(-1, 0.1, -0.4), handL=(0.44, -0.16, 0.96), elbowL=(1, 0.5, -0.5), head=("+", -18, 0, -8), footL=("+", 0, -0.22 * r, 0), stepR=("+", 26, 0, 0), footR=("+", 0, 0, 0.06))),
        (6 / 8, dict(root=("+", 0, -0.14 * r, -0.12), hips=("+", 7, 0, 4), spine=(20, 0, 6), handR=(-0.18 + 0.20 * x, -0.38, 1.04), haftR=(-0.10 + x, -0.95, 0.2 * x), handL=(0.44, -0.18, 0.98), elbowL=(1, 0.4, -0.4), head=("+", -10, 0, -4), footL=("+", 0, -0.16 * r, 0.02), stepR=("+", 12, 0, 0), footR=("+", 0, 0, 0.03))),
        (7 / 8, dict(root=("+", 0, -0.04, -0.04), hips=("+", 2, 0, 0), spine=("+", 4, 0, 0), handR=("+", 0, -0.06, -0.04), haftR=("+", 0.25, 0.10, 0), footL=("+", 0, -0.03, 0))), (1, {}))


def pounce(guard, reach=1.2, jaw=24):
    """A beast's leap: the claw reaches first, then the blade sweeps across."""
    r, guard = reach, {**STAND, **guard}; wide = dict(jaw=(guard["jaw"][0] + jaw, 0, 0))
    return keys(guard, (0, {}),
        (1 / 8, dict(root=("+", 0, 0.07, -0.12), hips=("+", 8, 0, -4), spine=("+", 10, 0, -10), handR=(-0.52, 0.10, 1.12), haftR=(-0.7, 0.4, 0.6), handL=(0.34, -0.20, 1.10), head=("+", -12, 0, 6))),
        (2 / 8, dict(**wide, root=("+", 0, 0.02, -0.10), hips=("+", 8, 0, -6), spine=("+", 6, 0, -18), handR=(-0.56, 0.14, 1.30), haftR=(-0.6, 0.6, 0.5), handL=(0.20, -0.46, 1.34), elbowL=(1, 0, -0.2), head=("+", -10, 0, 16), footL=("+", 0, -0.04, 0.07), stepL=("+", -14, 0, 0))),
        (3 / 8, dict(**wide, root=("+", 0, -0.13 * r, 0.03), hips=("+", 6, 0, -2), spine=("+", 4, 0, -6), handR=(-0.56, -0.18, 1.42), haftR=(-0.85, -0.10, 0.5), handL=(0.14, -0.54, 1.36), elbowL=(1, 0, -0.2), head=("+", -8, 0, 6), footL=("+", 0, -0.20 * r, 0.10), stepL=("+", -18, 0, 0), footR=("+", 0, 0, 0.04), stepR=("+", 22, 0, 0))),
        (4 / 8, dict(**wide, root=("+", 0, -0.24 * r, -0.08), hips=("+", 9, 0, 10), spine=("+", 10, 2, 16), handR=(-0.28, -0.48, 1.30), haftR=(-0.40, -0.95, 0.10), elbowR=(-1, 0.2, 0), handL=(0.40, -0.26, 1.24), head=("+", -13, 0, -12), footL=("+", 0, -0.26 * r, 0), stepR=("+", 24, 0, 0), footR=("+", 0, -0.04, 0.06))),
        (5 / 8, dict(**wide, root=("+", 0, -0.25 * r, -0.11), hips=("+", 10, 0, 14), spine=("+", 13, 4, 26), handR=(0.04, -0.46, 1.16), haftR=(0.65, -0.75, -0.12), elbowR=(-0.9, -0.3, -0.2), handL=(0.50, 0.02, 1.16), head=("+", -16, 0, -22), footL=("+", 0, -0.26 * r, 0), stepR=("+", 28, 0, 0), footR=("+", 0, -0.04, 0.07))),
        (6 / 8, dict(root=("+", 0, -0.16 * r, -0.08), hips=("+", 5, 0, 5), spine=("+", 7, 2, 10), handR=(-0.10, -0.42, 1.06), haftR=(0.25, -0.90, 0.10), head=("+", -8, 0, -8), footL=("+", 0, -0.17 * r, 0.03), stepR=("+", 12, 0, 0), footR=("+", 0, 0, 0.03))),
        (7 / 8, dict(root=("+", 0, -0.04, -0.04), spine=("+", 3, 0, 2), handR=("+", 0.12, -0.08, -0.04), haftR=("+", 0.3, 0.1, 0), footL=("+", 0, -0.03, 0))), (1, {}))


JAW = (-0.03, -0.16, 1.47)  # where a drawing hand stops
DRAWN = dict(hips=(0, 0, -44), spine=(-2, 0, -30), head=(2, 0, 62), handL=(0.71, -0.33, 1.46), haftL=(-0.05, -0.05, 1), elbowL=(0.2, 0.4, -1), handR=JAW, haftR=(0.1, 0, 1), elbowR=(-0.8, 0.5, -0.12), draw=(0.4, 1, 0))  # full draw, for a card
TRAIL = dict(handL=(0.38, -0.06, 0.96), haftL=(0.22, -0.78, 0.60), elbowL=(0.7, 1, -0.2), draw=(0, 0, 0), handR=(-0.29, -0.10, 0.88), haftR=(0, -1, 0.1), elbowR=(-0.4, 1, -0.1))  # a bow on the march: its front end up, so that the back end hides behind the hip and not behind the head
RESTED = dict(draw=(0, 0, 0), handR=(-0.29, -0.08, 0.88), elbowR=(-0.4, 1, -0.1), hips=(0, 0, 0))  # the bow in one hand, no arrow


def shoot(guard):
    """Turns side on, draws to the jaw, looses, and takes the next arrow from the back. Needs outfit.bow; the string is gone from the hand at frame 4."""
    side = dict(hips=(0, 0, -44), spine=(-2, 0, -30), head=(2, 0, 70), footL=(0.02, -0.27, 0), footR=(-0.10, 0.18, 0), stepL=(0, 0, 10), stepR=(0, 0, -50), haftL=(-0.05, -0.05, 1), haftR=(0.1, 0, 1), elbowL=(0.2, 0.4, -1), elbowR=(-0.8, 0.5, -0.12))
    bow, jaw = (0.71, -0.33, 1.46), JAW
    return keys(guard, (0, {}),
        (1 / 8, dict(**{**side, "hips": (0, 0, -30), "spine": (2, 0, -20), "head": (2, 0, 46), "footL": (0.02, -0.25, 0.07), "stepL": (-14, 0, 8)}, root=(0, 0.05, -0.03), handL=(0.56, -0.38, 1.40), draw=(0.06, 1, 0))),
        (2 / 8, dict(**side, root=(0, -0.05, -0.06), handL=bow, handR=(0.20, -0.24, 1.47), draw=(0.2, 1, 0))),
        (3 / 8, dict(**side, root=(0, 0.03, -0.07), handL=bow, handR=jaw, draw=(0.4, 1, 0))),
        (4 / 8, dict(**{**side, "elbowR": (-0.8, 0.6, -0.25)}, root=(0, 0.03, -0.05), handL=plus(bow, (0.02, 0, 0.02)), handR=(-0.11, -0.09, 1.47), draw=(-0.02, 0, 1))),
        (5 / 8, dict(**{**side, "elbowR": (-0.7, 0.5, -0.9)}, root=(0, 0.03, -0.05), handL=plus(bow, (-0.02, 0, -0.06)), handR=(-0.24, 0.00, 1.26), draw=(0, 0, 1))),
        (6 / 8, dict(**{**side, "hips": (0, 0, -26), "spine": (4, 0, -14), "head": (4, 0, 34), "elbowR": (-0.8, -0.2, 0.7), "footL": (0.02, -0.21, 0.05), "stepL": (-8, 0, 8)}, handL=(0.52, -0.34, 1.16), handR=(-0.24, 0.06, 1.60), draw=(0, 0, 0))),
        (7 / 8, dict(handL=("+", 0.05, -0.02, 0.05), draw=(0.05, 1, 0))), (1, {}))


def throw(guard, reach=1.0):
    """Over the shoulder and gone, then the next one from the belt. What flies is on the bone "arrow"."""
    r = reach; back = dict(hips=(-4, 0, -38), spine=(-10, 0, -26), head=("+", 6, 0, 30), footL=(0.05, -0.30, 0), footR=(-0.08, 0.20, 0), handR=(-0.50, 0.16, 1.62), haftR=(-0.2, 0.9, 0.5), elbowR=(-1, 0.4, 0.1), handL=(0.40, -0.46, 1.34)); out = dict(hips=(6, 0, 18), spine=(20, 4, 20), head=("+", -6, 0, -24), root=(0, -0.12, -0.09), footL=(0.05, -0.34, 0), footR=(-0.06, 0.24, 0.05), handL=(0.44, 0.06, 1.00), draw=(0, 0, 0))
    return keys(guard, (0, {}), (1 / 8, {**back, "spine": (-4, 0, -14), "handR": (-0.52, -0.02, 1.44)}), (2 / 8, back), (3 / 8, {**back, "root": (0, -0.05, -0.04), "hips": (0, 0, -20), "handR": (-0.46, 0.02, 1.72), "haftR": (-0.2, 0.5, 0.9)}), (4 / 8, {**out, "handR": (-0.34, -0.52 * r, 1.44), "haftR": (-0.05, -0.9, 0.3), "draw": (0, 0, 0)}), (5 / 8, {**out, "handR": (-0.10, -0.42, 1.02), "haftR": (0.3, -0.8, -0.5)}), (6 / 8, dict(spine=("+", 10, 0, -4), handR=(-0.28, -0.02, 0.86), haftR=(0, -1, 0.2), draw=(0, 0, 0))), (7 / 8, dict(spine=("+", 4, 0, -2), handR=("+", 0.02, 0.04, -0.12), draw=(0, 1, 0))), (1, {}))


def hit(guard, hard=1.0):
    h = hard
    return keys(guard, (0, dict(root=("+", 0, 0.05 * h, -0.03), hips=("+", -5 * h, 0, -6), spine=(-9 * h, -4, -12 * h), head=(-14 * h, 8, 10), handR=("+", -0.08, 0.04, 0.05), handL=("+", 0.05, 0.10, 0.04))),
        (1 / 3, dict(root=("+", -0.02, 0.10 * h, -0.08), hips=("+", 2, 0, -8), spine=(16 * h, -6, -16 * h), head=(14 * h, 8, 6), haftR=("+", 0.08, 0.30 * h, 0), handR=("+", 0.02, 0.06, -0.10), handL=("+", -0.04, 0.12, -0.06), footR=("+", 0, 0.08, 0), kneeL=(0.4, -1, 0))),
        (2 / 3, dict(root=("+", -0.01, 0.05 * h, -0.05), spine=("+", 6 * h, -2, -6), head=("+", 4, 2, 2), handR=("+", 0, 0.02, -0.04), handL=("+", 0, 0.05, -0.02), footR=("+", 0, 0.05, 0))), (1, {}))


def way_down(guard, thick):
    """How a fighter with this guard falls: see `die`."""
    g = {**STAND, **guard}; return int(round(sum(abs(x) for k in ("handR", "haftR", "handL", "spine", "footL") for x in g[k]) * 100)) % (2 if thick > 0.2 else 3)


def beside(way):
    """Where the weapon of a heavy fighter comes to lie, for `die`: along the leg, or across if he lies towards us, for there the picture ends."""
    return dict(way=way, haft=None if way else (-0.92, -0.05, 0.38))


def die(guard, height=0.90, thick=0.14, back=0.12, armsR=(-0.62, 0.06, 1.24), armsL=(0.50, 0.04, 1.02), haft=None, head=(-4, 0, 34), way=None):
    """Struck; one knee gives way after the other, the weapon sinks out of the hand. `height` of the hips when standing; `thick` how high they lie.
    `way`: 0 falls on the back, 1 turns away from the blow and falls across, 2 sinks to both knees and then on the face. Without it the guard decides, so a unit always falls its own way; the thick-bodied never on the face."""
    flat_ = -(height - thick); g = {**STAND, **guard}; free = dict(two=(0, 0, 0), **(dict(draw=(0, 0, 0)) if g["draw"][0] > 0 else {})); wide = dict(free, haftL=(0.35, 0.03, 0.95))  # he lets go of string and shaft
    if way is None: way = way_down(g, thick)
    if haft is None: haft = (0.40, 0.05, 0.92) if way == 1 else (-0.75, 0.05, 0.6)  # on the ground these two run level across the picture; straight towards the viewer a weapon seems to stand
    sunk = (-0.05, 0.64, 0.76) if way == 1 else (-0.8, 0.0, 0.3); left = (0.40, 0.03, 0.92) if way == 1 else (0.30, 0.03, -0.95)  # beside him, its head at his feet: across, it would lie on his face
    struck = (0, dict(free, root=("+", 0, 0.04, -0.04), hips=(-5, 0, -8), spine=(-9, -4, -10), head=(-14, 8, 8), handR=("+", -0.10, 0.03, 0.06), handL=("+", 0.08, 0.06, 0.06), haftR=(-0.6, 0.1, 0.8)))
    if way == 2:
        low = -(height - 0.43); out = dict(footR=(0.0, 0.34, 0.02), stepR=(72, 0, -6)); lie = dict(wide, elbowR=(-1, 0, -0.2), elbowL=(1, 0, -0.2), hips=(88, 0, 0), spine=(2, 0, 0), footR=(-0.05, 0.60, 0.0), footL=(0.08, 0.57, 0.0), stepR=(84, 0, -14), stepL=(80, 0, 22), kneeR=(-0.3, -1, 0), kneeL=(0.5, -1, 0), shield=(0.05, -1, 0.05))
        return keys(guard, struck,
            (1 / 6, dict(wide, **out, root=(-0.02, 0.05, low * 0.72), hips=(3, 4, -10), spine=(12, 4, -6), head=(12, 4, 6), handR=(-0.40, -0.10, 0.94), haftR=(-0.85, 0.15, 0.45), handL=(0.14, -0.26, 1.10), footL=(0.02, -0.16, 0), kneeL=(0.2, -1, 0))),
            (2 / 6, dict(free, haftL=(0.4, -0.4, 0.82), **out, root=(0, 0.02, low), hips=(4, -3, -6), spine=(20, -3, 0), head=(26, 0, 4), handR=(-0.40, -0.10, 0.90), haftR=(-0.90, 0.35, 0.10), handL=(0.20, -0.22, 1.02), footL=(0.02, 0.26, 0.02), stepL=(70, 0, 8), kneeL=(0.25, -1, 0))),
            (3 / 6, dict(wide, **out, root=(0, -0.04, low * 1.04), hips=(34, -4, -3), spine=(26, 0, 0), head=(16, 0, 0), handR=(-0.46, -0.24, 1.12), haftR=(-0.85, 0.30, -0.30), handL=(0.36, -0.26, 1.14), footL=(0.05, 0.34, 0.02), stepL=(74, 0, 14))),
            (4 / 6, dict(lie, root=(0, -0.12, flat_ + 0.03), head=(-22, 0, 24), handR=(-0.52, -0.08, 1.50), haftR=(-0.77, 0, -0.64), haftL=(0.77, 0, 0.64), handL=(0.44, -0.10, 1.16))),
            (5 / 6, dict(lie, root=(0, -0.13, flat_ - 0.01), head=(-14, 0, 44), handR=(-0.50, -0.05, 1.54), haftR=(-0.77, 0, -0.64), haftL=(0.77, 0, 0.64), handL=(0.46, -0.06, 1.12))), (1, dict(lie, root=(0, -0.13, flat_ - 0.01), head=(-14, 0, 44), handR=(-0.50, -0.05, 1.54), haftR=(-0.77, 0, -0.64), haftL=(0.77, 0, 0.64), handL=(0.46, -0.06, 1.12))))
    lie = dict(wide, root=(0, back, flat_), hips=(-90, 0, 0), spine=(0, 0, 0), head=head, handR=armsR, handL=armsL, haftR=haft, haftL=left, footR=(-0.16, -0.36, 0.0), footL=(0.12, -0.64, 0.0), stepR=(-10, 0, -45), stepL=(-62, 0, 40), kneeR=(-1.4, -1, 0), kneeL=(0.4, -1, 0))
    move = keys(guard, struck,
        (1 / 6, dict(free, root=(0.03, 0.10, flat_ * 0.24), hips=(-8, 5, -8), spine=(4, -6, -8), head=(10, 8, 8), handR=(-0.46, -0.06, 0.98), handL=(0.26, -0.24, 1.10), haftR=(-0.85, 0.10, 0.45), footR=("+", 0, 0.04, 0.02), stepR=("+", 24, 0, 0), kneeL=(0.15, -1, 0), kneeR=(0.0, -1, 0), shield=(0.3, -1, 0.1))),  # the right knee goes first
        (2 / 6, dict(free, haftL=(0.4, 0.42, 0.82), root=(-0.02, 0.16, flat_ * 0.56), hips=(-20, 7, -8), spine=(8, 2, -4), head=(18, 6, 10), handR=(-0.48, 0.02, 0.96), handL=(0.40, -0.12, 1.08), haftR=(-0.74, 0.59, 0.32) if way == 1 else (-0.85, 0.20, 0.10), footR=(0.0, 0.06, 0.04), stepR=(38, 0, -10), footL=(0.03, -0.30, 0.0), stepL=(-8, 0, 6), kneeL=(0.12, -1, 0), kneeR=(-0.25, -1, 0), shield=(0.3, -1, 0.15))),
        (3 / 6, dict(free, haftL=(0.35, 0.28, 0.88) if way == 1 else (0.80, -0.45, 0.15), root=(0, back + 0.04, flat_ * 0.88), hips=(-54, 4, -3), spine=(10, 0, 0), head=(20, 4, 14), handR=(-0.56, 0.06, 1.10), handL=(0.50, -0.06, 1.12), haftR=sunk, footR=(-0.08, -0.16, 0.02), stepR=(6, 0, -24), footL=(0.07, -0.50, 0.05), stepL=(-28, 0, 15), kneeR=(-0.7, -1, 0), kneeL=(0.25, -1, 0), shield=(0.2, -1, 0.1))),
        (4 / 6, dict(lie, haftL=left if way == 1 else (0.55, 0.0, -0.80), hips=(-88, 0, 0), spine=(-2, 0, 0), head=(-12, 0, head[2] * 0.5), handR=plus(armsR, (0, -0.07, 0.03)), handL=plus(armsL, (0, -0.10, 0.03)), footR=(-0.12, -0.38, 0.0), footL=(0.09, -0.62, 0.03), stepR=(-8, 0, -30), stepL=(-50, 0, 25), kneeR=(-0.9, -1, 0), kneeL=(0.3, -1, 0))), (5 / 6, lie), (1, lie))
    if way == 0: return move
    def across(t): a = 74 * min(1, t * 1.7) ** 1.3; c = {**STAND, **spun(move, lambda _: a)(t)}; x, y, z = c["root"]; k = math.radians(a); return {**c, "root": (x * math.cos(k) - y * math.sin(k), x * math.sin(k) + y * math.cos(k), z)}
    return across


def spun(move, yaw):
    """Turns a whole fighter about its middle, feet and all, by yaw(t) degrees on top of `move`."""
    def turned(t):
        c = {**STAND, **move(t)}; a = yaw(t); T = turn(yaw=a); c["hips"] = (c["hips"][0], c["hips"][1], c["hips"][2] + a)
        for s, x in (("L", 1), ("R", -1)): b = np.array(HUMAN["ankle"]) * (x, 1, 0); p = T @ (b + np.array(c[f"foot{s}"])) - b; c[f"foot{s}"] = tuple(p); q = c[f"step{s}"]; c[f"step{s}"] = (q[0], q[1], q[2] + a)
        return c
    return turned


def dance(guard, reach=1.0):
    """Two blades and a full turn on one foot: the right cuts, then the left, before the first is seen."""
    r = reach; low = dict(root=(0, 0.02, -0.16), kneeL=(0.5, -1, 0), kneeR=(-0.6, -1, 0)); wide = dict(handR=(-0.62 * r, -0.22, 1.24), haftR=(-1, -0.35, 0.05), elbowR=(-1, 0.3, 0), handL=(0.34, 0.10, 1.10), haftL=(0.4, 0.9, 0.1))
    m = keys(guard, (0, {}), (1 / 8, dict(low, spine=(10, 0, -26), handR=(-0.10, -0.30, 1.16), haftR=(0.9, -0.3, 0.2), handL=(0.16, -0.34, 1.08), haftL=(-0.9, -0.3, 0.2))), (2 / 8, dict(low, root=(0, 0.04, -0.20), spine=(14, 0, -34), handR=(0.06, -0.28, 1.18), haftR=(0.9, 0.1, 0.2), handL=(0.0, -0.32, 1.06), haftL=(-0.9, 0, 0.2))),
        (3 / 8, dict(root=(0, -0.14, -0.04), spine=(4, 0, 14), footR=(0, -0.20, 0.16), **wide)), (4 / 8, dict(root=(0, -0.26, -0.05), spine=(9, 0, 10), footR=(0.02, -0.30, 0.05), footL=(0, -0.22, 0.0), **{**wide, "handR": (-0.06, -0.54 * r, 1.12), "haftR": (-0.10, -1, 0.02), "elbowR": (-1, 0.2, -0.3)})),
        (5 / 8, dict(root=(0, -0.28, -0.08), spine=(12, 0, 16), footL=(0, -0.42, 0.06), footR=(0, -0.20, 0), handR=(0.26, -0.40, 1.00), haftR=(1, -0.45, -0.10), elbowR=(-1, 0, -0.4), handL=(0.46 * r, -0.16, 1.42), haftL=(0.6, 0.3, 0.8), elbowL=(1, 0.3, 0))), (6 / 8, dict(root=(0, -0.24, -0.10), spine=(14, 0, -16), footL=(0, -0.34, 0), handL=(0.06, -0.54 * r, 1.08), haftL=(-0.05, -1, 0.0), elbowL=(1, 0.2, -0.3), handR=(-0.32, -0.12, 1.02), haftR=(-0.7, -0.3, 0.3))), (7 / 8, dict(root=(0, -0.05, -0.06), footL=(0, -0.08, 0))), (1, {}))
    return spun(m, lambda t: float(np.interp(t * 8, (0, 1, 2, 3, 4, 5, 6, 8), (0, -36, 60, 230, 350, 372, 364, 360))))


def aimed(guard, kick=1.0, muzzle=False):
    """A crossbow or a gun: to the shoulder, still, a jolt, and down to load. Fires at frame 4. `muzzle`: loaded from the front, so its end goes up and the left hand rams."""
    k = kick; up = dict(spine=(6, 0, -24), hips=(0, 0, -12), head=(12, -8, 30), handR=(0.02, -0.32, 1.42), haftR=(0.60, -0.80, 0.12), elbowR=(-1, 0.1, -0.35), elbowL=(0.3, 0, -1), two=(0.20, 0, 0), footL=("+", 0.02, -0.08, 0)); load = dict(two=(0, 0, 0), spine=(18, 0, -8), head=(14, 0, 10), handR=(-0.20, -0.34, 1.02), haftR=(0.15, -0.8, -0.55)); ram = (0.10, -0.50, 0.92), (0.02, -0.40, 1.00)
    if muzzle: load.update(handR=(-0.12, -0.34, 0.88), haftR=(0.30, -0.25, 0.92), elbowL=(1, 0.2, -0.2)); ram = (0.18, -0.46, 1.42), (0.12, -0.44, 1.22)
    return keys(guard, (0, {}), (1 / 8, dict(up, handR=(-0.06, -0.30, 1.28), haftR=(0.52, -0.85, -0.10))), (2 / 8, up), (3 / 8, dict(up, root=("+", 0, 0, -0.01))), (4 / 8, dict(up, shot=(1, 0, 0), spine=(6 - 27 * k, 0, -38), head=(16, -8, 32), root=("+", 0, 0.22 * k, -0.04), footR=("+", 0, 0.12 * k, 0), handR=(-0.02, -0.32 + 0.09 * k, 1.44 + 0.08 * k), haftR=(0.62, -0.76, 0.14 + 0.55 * k))), (5 / 8, dict(up, shot=(1, 0, 0), spine=(6 - 15 * k, 0, -27), root=("+", 0, 0.06 * k, 0), handR=(0.0, -0.30 + 0.04 * k, 1.42), haftR=(0.61, -0.79, 0.13 + 0.14 * k))), (6 / 8, dict(load, shot=(1, 0, 0), handL=ram[0])), (7 / 8, dict(load, handL=ram[1], spine=(12, 0, -8))), (1, {}))


def fly(guard, high=0.55, beat=1.0, strike="claws", drop=0.75):
    """All five moves for something with wings. `high`: how far above its neutral height it hovers, `drop`: how far below that it lies dead; `strike`: with claws, or with the beak or jaws ("bite"), or "talons": it throws itself back in the air, feet first, as eagles do; not for a bird with a rider."""
    g = {**STAND, **guard}; b = beat; TAU_ = 2 * math.pi
    def flap(t, big=1.0):
        a = TAU_ * t; up = math.cos(a); late = math.cos(a - 0.9); last = math.cos(a - 1.7); fold = max(0.0, -math.sin(a)); return dict(wing=(14 + 34 * up * big * b, 6 + 20 * late * big * b, 4 + 24 * last * big * b), wrist=(4 + 8 * fold, -10 * fold, 26 * fold), bank=(0, 0, -8 * math.sin(a)))
    def idle(t): f = flap(t, 0.85); return shift({**g, **f}, trunk=(0, 0, high - 0.07 * math.cos(TAU_ * t - 0.4)), crane=(4 * math.sin(TAU_ * t), 0, 0), nod=(-4 * math.sin(TAU_ * t), 0, 0), fan=(6 * math.sin(TAU_ * t - 1), 0, 0), claws=(5 * math.sin(TAU_ * t - 1), 0, 0))
    def go(t): f = flap(t, 1.1); return shift({**g, **f}, trunk=(0, 0, high - 0.09 * math.cos(TAU_ * t - 0.4)), tilt=(14, 0, 0), crane=(-10 + 4 * math.sin(TAU_ * t), 0, 0), fan=(5 * math.sin(TAU_ * t - 1), 0, 0), claws=(-34, 20, 0))
    base = {k: v for k, v in idle(0).items() if k in ("wing", "wrist", "bank", "trunk", "crane", "nod", "fan", "claws")}; h = high; grab = dict(claws=(-46, -14, -6), crane=(14, 0, 0), nod=(10, 0, 0)) if strike == "claws" else dict(crane=(26, 0, 0), nod=(-16, 0, 0), bite=(4, 0, 0)); wide = dict(claws=(-22, 10, 0)) if strike == "claws" else dict(crane=(-26, 0, 0), nod=(12, 0, 0), bite=(30, 0, 0))
    if strike == "talons":
        rake = dict(claws=(-34, -14, -8), nod=(26, 0, 0), crane=(20, 0, 0), fan=(-30, 0, 0), bite=(18, 0, 0))  # legs stretched out in front, under the beak
        attack = keys({**g, **base}, (0, {}), (1 / 8, dict(trunk=(0, 0.10, h + 0.12), wing=(-26, -12, -16), tilt=("+", 6, 0, 0))), (2 / 8, dict(trunk=(0, 0.20, h + 0.40), wing=(56, 24, 14), wrist=(4, 0, 2), tilt=("+", 20, 0, 0), claws=(20, 20, 0))), (3 / 8, dict(trunk=(0, -0.10, h + 0.16), wing=(34, -14, -26), wrist=(-26, 34, 40), tilt=("+", 44, 0, 0), crane=(-20, 0, 0), nod=(-10, 0, 0), claws=(10, 30, 0))), (4 / 8, dict(rake, trunk=(0, -0.58, h - 0.16), wing=(26, 16, 14), wrist=(-6, 0, 0), tilt=("+", -26, 0, 0))), (5 / 8, dict(rake, claws=(-20, -4, 30), trunk=(0, -0.62, h - 0.26), wing=(40, 20, 20), wrist=(6, 0, 6), tilt=("+", -34, 0, 0))), (6 / 8, dict(trunk=(0, -0.34, h - 0.04), wing=(-24, -8, -14), tilt=("+", -8, 0, 0), claws=(20, 0, -20))), (7 / 8, dict(trunk=(0, -0.10, h - 0.02), wing=(24, 0, -6))), (1, {}))
    else: attack = keys({**g, **base}, (0, {}), (1 / 8, dict(trunk=(0, 0.06, h + 0.05), wing=(-24, -12, -16), tilt=("+", 4, 0, 0))), (2 / 8, dict(trunk=(0, 0.16, h + 0.30), wing=(58, 24, 18), wrist=(6, 0, 4), tilt=("+", -26, 0, 0), claws=(20, 10, 0), bite=(12, 0, 0))), (3 / 8, {**wide, "trunk": (0, 0.0, h + 0.26), "wing": (62, 30, 26), "wrist": (10, 0, 10), "tilt": ("+", -24, 0, 0)}), (4 / 8, {**wide, **grab, "trunk": (0, -0.42, h - 0.26), "wing": (26, 22, 34), "wrist": (16, 0, 18), "tilt": ("+", -6 if strike == "claws" else 16, 0, 0)}), (5 / 8, {**grab, "trunk": (0, -0.46, h - 0.32), "wing": (-8, 0, 12), "wrist": (10, 0, 8), "tilt": ("+", 2 if strike == "claws" else 20, 0, 0)}), (6 / 8, dict(trunk=(0, -0.26, h - 0.08), wing=(-22, -8, -14), tilt=("+", 4, 0, 0))), (7 / 8, dict(trunk=(0, -0.10, h - 0.02), wing=(24, 0, -6))), (1, {}))
    hit = keys({**g, **base}, (0, dict(trunk=(0, 0.12, h - 0.02), tilt=("+", -14, 8, 0), wing=(48, 40, 44), wrist=(20, -10, 30), crane=(-24, 0, 10), bite=(20, 0, 0))), (1 / 3, dict(trunk=(0, 0.10, h - 0.14), tilt=("+", 6, -6, 0), wing=(-12, 0, 16), crane=(12, 0, -6))), (2 / 3, dict(trunk=(0, 0.04, h - 0.06), wing=(16, 0, 0))), (1, {})); low = -drop
    die = keys({**g, **base}, (0, dict(trunk=(0, 0.10, h), tilt=("+", -16, 10, 0), wing=(52, 40, 44), wrist=(20, -10, 30), crane=(-28, 0, 14), bite=(24, 0, 0))), (1 / 6, dict(trunk=(0, 0.08, h * 0.75), tilt=("+", 12, 26, 10), wing=(40, 46, 50), wrist=(24, 0, 34), crane=(20, 0, 10))), (2 / 6, dict(trunk=(0.03, 0.02, h * 0.35), tilt=(30, 38, 18), wing=(54, 36, 40), wrist=(20, 0, 30), crane=(26, 0, 0), claws=(-20, 30, 0))), (3 / 6, dict(trunk=(0.05, 0.0, low * 0.85), tilt=(16, 22, 24), wing=(22, 12, 10), wrist=(14, 0, 14), crane=(22, 0, 16), claws=(-40, 40, 0))),
        (4 / 6, dict(trunk=(0.06, 0, low), tilt=(6, 10, 26), wing=(-2, -6, 4), wrist=(16, 4, 16), crane=(24, 0, 30), nod=(10, 0, 0), claws=(-60, 50, 0), bank=(0, 6, 0))), (5 / 6, dict(trunk=(0.06, 0, low), tilt=(6, 8, 26), wing=(-3, -3, 2), wrist=(18, 4, 18), crane=(26, 0, 34), nod=(12, 0, 0), claws=(-64, 50, 0), bank=(0, 6, 0))), (1, dict(trunk=(0.06, 0, low), tilt=(6, 8, 26), wing=(-3, -3, 2), wrist=(18, 4, 18), crane=(26, 0, 34), nod=(12, 0, 0), claws=(-64, 50, 0), bank=(0, 6, 0))))
    return dict(idle=idle, walk=go, attack=attack, hit=hit, die=die), {**g, **base}


def hurl(guard, reach=1.0):
    """A spear or javelin, drawn back level with the ear and thrown. It is on the bone "arrow"."""
    r = reach; aim = dict(hips=(-2, 0, -44), spine=(-8, 0, -30), head=("+", 4, 0, 62), footL=(0.04, -0.34, 0), footR=(-0.08, 0.22, 0), stepL=(0, 0, 8), stepR=(0, 0, -46), handR=(-0.42, 0.22, 1.54), haftR=(0.72, -0.66, 0.16), elbowR=(-1, 0.4, 0), handL=(0.60, -0.36, 1.48), haftL=(0, 0, 1)); out = dict(hips=(6, 0, 16), spine=(18, 2, 22), head=("+", -6, 0, -26), root=(0, -0.14, -0.10), footL=(0.05, -0.40, 0), footR=(-0.06, 0.22, 0.06), stepR=(26, 0, -20), handL=(0.44, 0.06, 1.02), draw=(0, 0, 0))
    return keys(guard, (0, {}), (1 / 8, {**aim, "handR": (-0.46, 0.0, 1.36), "spine": (-2, 0, -16), "hips": (0, 0, -26), "head": ("+", 2, 0, 34), "handL": (0.46, -0.36, 1.26)}), (2 / 8, aim), (3 / 8, {**aim, "handR": (-0.42, 0.26, 1.56), "root": (0, 0.03, -0.05)}), (4 / 8, {**out, "handR": (-0.26, -0.54 * r, 1.46), "haftR": (0.0, -1, -0.05)}), (5 / 8, {**out, "handR": (-0.12, -0.46, 1.10), "haftR": (0.1, -0.9, -0.4)}), (6 / 8, dict(spine=("+", 9, 0, 4), handR=(-0.30, 0.02, 1.50), haftR=(0, -0.2, 1), draw=(0, 0, 0))), (7 / 8, dict(spine=("+", 3, 0, -2), handR=("+", 0, -0.02, 0.08), draw=(0, 1, 0))), (1, {}))


def sling(guard, reach=1.0):
    """Once round over the head and let go. The cord is held in the right hand and points down at rest; the stone is on the bone "arrow"."""
    r = reach; up = dict(hips=(0, 0, -24), spine=(-5, 0, -18), head=("+", 3, 0, 26), footL=(0.05, -0.26, 0), footR=(-0.07, 0.18, 0), handL=(0.46, -0.42, 1.34), elbowR=(-1, 0.3, 0.1)); out = dict(hips=(5, 0, 14), spine=(16, 2, 18), head=("+", -5, 0, -20), root=("+", 0, -0.10, -0.05), footL=(0.05, -0.32, 0), footR=(-0.06, 0.22, 0.05), handL=(0.44, 0.04, 1.02), draw=(0, 0, 0))
    return keys(guard, (0, {}), (1 / 8, {**up, "handR": (-0.48, 0.02, 1.48), "haftR": (-0.75, 0.65, 0.05)}), (2 / 8, {**up, "handR": (-0.38, 0.08, 1.74), "haftR": (0.55, 0.85, 0.12)}), (3 / 8, {**up, "handR": (-0.34, -0.02, 1.76), "haftR": (0.75, -0.60, 0.12), "hips": (0, 0, -10)}), (4 / 8, {**out, "handR": (-0.28, -0.52 * r, 1.50), "haftR": (-0.10, -1, 0.15)}), (5 / 8, {**out, "handR": (-0.10, -0.46, 1.08), "haftR": (0.25, -0.70, -0.70)}),
        (6 / 8, dict(spine=("+", 6, 0, 3), handR=(0.0, -0.34, 1.10), draw=(0, 0, 0))), (7 / 8, dict(handR=("+", 0.06, -0.04, 0.05), draw=(0, 1, 0))), (1, {}))


def blow(guard):
    """A pipe set to the lips, a breath in, a puff. The dart is gone too fast to see."""
    up = dict(hips=(0, 0, -10), spine=(2, 0, -8), head=("+", 4, 0, 6), handR=(-0.07, -0.40, 1.52), haftR=(0.05, -1, 0.02), elbowR=(-1, 0.3, -0.5), handL=(0.09, -0.62, 1.50), haftL=(0.05, -1, 0.02), elbowL=(1, 0.2, -0.6), footL=("+", 0.01, -0.08, 0))
    return keys(guard, (0, {}), (1 / 8, dict(up, handR=(-0.14, -0.40, 1.34), handL=(0.14, -0.58, 1.30), haftR=(0.05, -0.9, 0.4))), (2 / 8, up), (3 / 8, dict(up, spine=(-6, 0, -8), root=("+", 0, 0.02, 0.01))), (4 / 8, dict(up, spine=(9, 0, -8), root=("+", 0, -0.05, -0.02))), (5 / 8, dict(up, spine=(7, 0, -8), root=("+", 0, -0.04, -0.02))), (6 / 8, dict(spine=("+", 6, 0, 0), handR=(-0.20, -0.36, 1.14), handL=(0.10, -0.40, 1.02))), (7 / 8, dict(spine=("+", 3, 0, 0), handL=(0.16, -0.36, 0.98))), (1, {}))


def spew(guard, reach=1.0):
    """A four-legged beast draws its head back, swells, and throws up on command. What comes out is on the bone "load"."""
    g = dict(guard, load=(0, 0, 0)); r = reach; out = dict(trunk=("+", 0, -0.14 * r, -0.05), tilt=(5, 0, 0), crane=(12, 0, 0), nod=(-16, 0, 0), bite=(40, 0, 0), hoofFL=(0, -0.10, 0), load=(1, 0, 0))
    return keys(g, (0, {}), (1 / 8, dict(trunk=("+", 0, 0.05, 0), tilt=(-3, 0, 0), crane=(-12, 0, 0), nod=(6, 0, 0))), (2 / 8, dict(trunk=("+", 0, 0.10, 0.03), tilt=(-7, 0, 0), crane=(-26, 0, 0), nod=(14, 0, 0), bite=(5, 0, 0))), (3 / 8, dict(trunk=("+", 0, 0.12, 0.04), tilt=(-9, 0, 0), crane=(-30, 0, 0), nod=(10, 0, 0), bite=(16, 0, 0))), (4 / 8, out), (5 / 8, {**out, "crane": (18, 0, 0), "bite": (36, 0, 0)}), (6 / 8, dict(trunk=("+", 0, -0.06, -0.03), crane=(14, 0, 0), bite=(20, 0, 0))), (7 / 8, dict(crane=(5, 0, 0), bite=(6, 0, 0))), (1, {}))


def crawl(guard, strike="bite", stride=0.15, lift=0.10, k=1.0, over=-0.15, swing=1.0):
    """All five moves for many legs. `strike`: bite, leap, spray (with the hind body over the back), spit, stab (with arms or a sting in front), cast, butt. `k`: how big its movements are; `over`: how far the trunk is from its place when it lies dead on its back (less than 0)."""
    g = {**STAND, "load": (0, 0, 0), **guard}; to = lambda x, y, z: ("+", x * k, y * k, z * k)
    def leg(t):
        t %= 1.0
        if t < 0.55: return (0, stride * (2 * t / 0.55 - 1), 0)
        q = (t - 0.55) / 0.45; u = 0.5 - 0.5 * cos(math.pi * q); return (0, stride * (1 - 2 * u), lift * sin(math.pi * q) ** 0.9)
    def idle(t): a, b = sin(TAU * t), sin(TAU * t - 1); return shift(dict(g), trunk=(0, 0, 0.012 * k * a), crane=(3 * b, 0, 5 * a), fan=(3 * b, 0, 2 * a), bite=(5 * max(0, a), 0, 0), handL=(0, 0, 0.015 * k * b), handR=(0, 0, -0.015 * k * b))
    def walk(t): a, b = sin(TAU * t), sin(2 * TAU * t); c = dict(g); c["hoofFL"], c["hoofFR"] = leg(t), leg(t + 0.5); return shift(c, trunk=(0.012 * k * a, 0, 0.014 * k * b), tilt=(1.5 * b, 2 * a, 3 * a * swing), crane=(2 * b, 0, -4 * a * swing), fan=(2 * b, 0, -5 * a * swing), handL=(0, 0.02 * k * a, 0), handR=(0, -0.02 * k * a, 0))
    crouch = dict(trunk=to(0, 0.10, -0.07), tilt=("+", -5, 0, 0), crane=("+", -8, 0, 0)); step = dict(hoofFL=(0, -0.16 * k, 0), hoofFR=(0, -0.10 * k, 0))
    rows = dict(
        bite=((1, crouch), (2, dict(crouch, trunk=to(0, 0.14, -0.04), crane=("+", -16, 0, 0), bite=(38, 0, 0))), (3, dict(trunk=to(0, -0.08, 0.04), tilt=("+", 6, 0, 0), bite=(44, 0, 0), hoofFL=(0, -0.10 * k, 0.05 * k))), (4, dict(step, trunk=to(0, -0.28, 0.0), tilt=("+", 8, 0, 0), crane=("+", 10, 0, 0), bite=(-4, 0, 0))), (5, dict(step, trunk=to(0, -0.28, 0.01), tilt=("+", 4, 6, 0), crane=("+", 4, 12, 0), bite=(-4, 0, 0))), (6, dict(trunk=to(0, -0.12, 0), bite=(12, 0, 0), hoofFL=(0, -0.06 * k, 0.04 * k)))),
        leap=((1, dict(trunk=to(0, 0.08, -0.12), tilt=("+", -4, 0, 0))), (2, dict(trunk=to(0, 0.14, -0.18), tilt=("+", -10, 0, 0), crane=("+", -8, 0, 0))), (3, dict(trunk=to(0, -0.14, 0.46), tilt=("+", -20, 0, 0), claws=(0.45, 0, 0), hoofFL=(0, 0, 0.36 * k), hoofFR=(0, 0, 0.36 * k), bite=(30, 0, 0), wing=(50, 0, 0))), (4, dict(trunk=to(0, -0.44, 0.24), tilt=("+", 16, 0, 0), claws=(0.25, 0, 0), hoofFL=(0, -0.44 * k, 0.12 * k), hoofFR=(0, -0.40 * k, 0.16 * k), bite=(36, 0, 0), crane=("+", 10, 0, 0), wing=(40, 0, 0))), (5, dict(trunk=to(0, -0.46, -0.06), tilt=("+", 10, 0, 0), hoofFL=(0, -0.44 * k, 0), hoofFR=(0, -0.44 * k, 0), bite=(-4, 0, 0), crane=("+", 12, 0, 0))), (6, dict(trunk=to(0, -0.24, 0.20), claws=(0.3, 0, 0), hoofFL=(0, -0.24 * k, 0.20 * k), hoofFR=(0, -0.24 * k, 0.20 * k), wing=(30, 0, 0))), (7, dict(trunk=to(0, -0.03, -0.05)))),
        spray=((1, dict(crouch, fan=("+", 30, 0, 0))), (2, dict(trunk=to(0, 0.10, -0.02), tilt=("+", 8, 0, 0), fan=("+", 95, 0, 0), crane=("+", 10, 0, 0))), (3, dict(trunk=to(0, 0.10, -0.03), tilt=("+", 12, 0, 0), fan=("+", 112, 0, 0), crane=("+", 14, 0, 0))), (4, dict(trunk=to(0, 0.0, 0.02), tilt=("+", 20, 0, 0), fan=("+", 128, 0, 0), crane=("+", 16, 0, 0), load=(1, 0, 0))), (5, dict(trunk=to(0, 0.02, 0.0), tilt=("+", 17, 0, 0), fan=("+", 122, 0, 0), crane=("+", 14, 0, 0), load=(1, 0, 0))), (6, dict(tilt=("+", 8, 0, 0), fan=("+", 70, 0, 0)))),
        spit=((1, crouch), (2, dict(crouch, trunk=to(0, 0.12, 0.02), tilt=("+", -16, 0, 0), bite=(14, 0, 0))), (3, dict(trunk=to(0, 0.12, 0.05), tilt=("+", -20, 0, 0), bite=(24, 0, 0))), (4, dict(step, trunk=to(0, -0.08, 0.0), tilt=("+", 6, 0, 0), bite=(34, 0, 0), load=(1, 0, 0))), (5, dict(step, trunk=to(0, -0.09, -0.01), tilt=("+", 7, 0, 0), bite=(28, 0, 0), load=(1, 0, 0))), (6, dict(trunk=to(0, -0.04, 0), bite=(8, 0, 0)))),
        stab=((1, dict(crouch, handR=to(-0.02, 0.10, 0.12), handL=to(0.02, 0.08, 0.10))), (2, dict(crouch, trunk=to(0, 0.12, 0.02), tilt=("+", -14, 0, 0), handR=to(-0.04, 0.12, 0.30), haftR=(0, -0.4, 1), handL=to(0.04, 0.12, 0.26), haftL=(0, -0.4, 1), bite=(20, 0, 0))), (3, dict(trunk=to(0, -0.08, 0.02), handR=to(0.02, -0.10, 0.26), haftR=(0.1, -1, 0.3), handL=to(0.0, 0.04, 0.24), haftL=(0, -0.6, 0.8))), (4, dict(step, trunk=to(0, -0.26, -0.02), tilt=("+", 12, 0, 6), handR=to(0.08, -0.26, -0.06), haftR=(0.25, -0.9, -0.5), handL=to(0.0, -0.04, 0.22), haftL=(0, -0.7, 0.7))), (5, dict(step, trunk=to(0, -0.30, -0.03), tilt=("+", 15, 0, -6), handR=to(0.10, -0.12, -0.12), haftR=(0.3, -0.7, -0.7), handL=to(-0.08, -0.26, -0.06), haftL=(-0.25, -0.9, -0.5))), (6, dict(trunk=to(0, -0.12, 0)))),
        cast=((1, dict(crouch, handR=to(-0.04, 0, 0.10), handL=to(0.04, 0, 0.10))), (2, dict(trunk=to(0, 0.06, 0.06), tilt=("+", -14, 0, 0), handR=to(-0.10, 0, 0.30), handL=to(0.10, 0, 0.30), load=(1, 0, 0))), (3, dict(trunk=to(0, 0.07, 0.08), tilt=("+", -18, 0, 0), handR=to(-0.12, 0, 0.36), handL=to(0.12, 0, 0.36), load=(1, 0, 0))), (4, dict(trunk=to(0, -0.05, 0.02), tilt=("+", 3, 0, 0), handR=to(0, -0.16, 0.10), handL=to(0, -0.16, 0.10), load=(1, 0, 0))), (5, dict(trunk=to(0, -0.05, 0.01), tilt=("+", 4, 0, 0), handR=to(0, -0.16, 0.06), handL=to(0, -0.16, 0.06), load=(1, 0, 0))), (6, dict(trunk=to(0, -0.02, 0)))),
        butt=((1, dict(crouch, crane=("+", 10, 0, 0))), (2, dict(trunk=to(0, 0.14, -0.06), tilt=("+", 6, 0, 0), crane=("+", 18, 0, 0), bite=(18, 0, 0))), (3, dict(trunk=to(0, -0.10, -0.06), tilt=("+", 8, 0, 0), crane=("+", 16, 0, 0), bite=(22, 0, 0))), (4, dict(step, trunk=to(0, -0.30, 0.0), tilt=("+", -4, 0, 0), crane=("+", -10, 0, 0), bite=(-6, 0, 0))), (5, dict(step, trunk=to(0, -0.32, 0.08), tilt=("+", -16, 0, 0), crane=("+", -26, 0, 0), bite=(-6, 0, 0))), (6, dict(trunk=to(0, -0.14, 0.03), tilt=("+", -6, 0, 0), crane=("+", -8, 0, 0)))))[strike]
    attack = keys(g, (0, {}), *((i / 8, r) for i, r in rows), (1, {})); hit = keys(g, (0, dict(trunk=to(0.02, 0.12, 0.03), tilt=("+", -14, -8, 6), crane=("+", -14, 0, 10), bite=(26, 0, 0), fan=("+", 14, 0, 8))), (1 / 3, dict(trunk=to(0, 0.10, -0.06), tilt=("+", 6, 5, 0), crane=("+", 8, 0, 0))), (2 / 3, dict(trunk=to(0, 0.04, -0.02))), (1, {})); low = over
    die = keys(g, (0, dict(trunk=to(0.02, 0.10, 0.04), tilt=("+", -16, 10, 0), crane=("+", -18, 0, 10), bite=(30, 0, 0))), (1 / 6, dict(trunk=(0.10 * k, 0.08 * k, 0.16 * k), tilt=(-8, 70, 8), claws=(0.35, 0, 0), bite=(34, 0, 0))), (2 / 6, dict(trunk=(0.16 * k, 0.06 * k, low + 0.06 * k), tilt=(0, 150, 12), claws=(0.55, 0, 0), bite=(30, 0, 0))), (3 / 6, dict(trunk=(0.18 * k, 0.05 * k, low), tilt=(0, 186, 14), claws=(0.45, 0, 0), bite=(16, 0, 0))), (4 / 6, dict(trunk=(0.18 * k, 0.05 * k, low), tilt=(0, 176, 14), claws=(0.85, 0, 0), bite=(10, 0, 0))), (5 / 6, dict(trunk=(0.18 * k, 0.05 * k, low), tilt=(0, 179, 14), claws=(1, 0, 0), bite=(12, 0, 0))), (1, dict(trunk=(0.18 * k, 0.05 * k, low), tilt=(0, 179, 14), claws=(1, 0, 0), bite=(12, 0, 0))))
    return dict(idle=idle, walk=walk, attack=attack, hit=hit, die=die), g


def cast(guard, both=False):
    """Draws power up from the ground and throws it. The light in the hand is on the bone "arrow" and shows only while it burns."""
    g = dict(guard, draw=(0, 0, 0)); lit = dict(draw=(0, 1, 0)); other = (lambda x, y, z: dict(handL=(-x, y, z))) if both else (lambda x, y, z: {})
    return keys(g, (0, {}), (1 / 8, dict(spine=("+", 8, 0, -8), root=("+", 0, 0.02, -0.05), handR=(-0.40, -0.10, 0.98), **other(-0.40, -0.10, 0.98))), (2 / 8, dict(spine=("+", -8, 0, -14), root=("+", 0, 0.06, -0.02), handR=(-0.44, 0.02, 1.52), haftR=(-0.2, 0, 1), elbowR=(-1, 0.3, 0), **other(-0.44, 0.02, 1.52), **lit)), (3 / 8, dict(spine=("+", -11, 0, -16), handR=(-0.38, -0.02, 1.72), haftR=(-0.1, 0, 1), elbowR=(-1, 0.3, 0.1), head=("+", -6, 0, 4), **other(-0.38, -0.02, 1.72), **lit)),
        (4 / 8, dict(spine=("+", 12, 0, 16), root=("+", 0, -0.12, -0.06), footL=("+", 0, -0.14, 0), handR=(-0.18, -0.56, 1.76), haftR=(0, -0.7, 0.7), elbowR=(-1, 0.3, -0.2), **other(-0.24, -0.54, 1.74), **lit)), (5 / 8, dict(spine=("+", 13, 0, 18), root=("+", 0, -0.13, -0.07), footL=("+", 0, -0.14, 0), handR=(-0.17, -0.58, 1.72), haftR=(0, -0.8, 0.6), elbowR=(-1, 0.3, -0.2), **other(-0.23, -0.56, 1.70), **lit)), (6 / 8, dict(spine=("+", 6, 0, 6), root=("+", 0, -0.06, -0.03), footL=("+", 0, -0.07, 0.02), handR=(-0.30, -0.40, 1.20))), (7 / 8, dict(spine=("+", 2, 0, 1))), (1, {}))


def afloat(guard, high=0.80, gun=None, kick=0.10, fall=0.0):
    """Someone on a deck that hangs in the air (rig.Aboard). `high`: how far up it hangs, `gun`: what their hands do as it fires, `fall`: where the deck lies when it is over."""
    g = {**STAND, **guard, "load": (0, 0, 0), "frame": (0, 0, high)}; own = idle({**STAND, **guard}, 1.2); gun = gun or {}
    def still(t): a, b = sin(TAU * t), sin(TAU * t - 1.2); return {**own(t), "load": (0, 0, 0), "crew": g["crew"], "frame": (0, 0, high + 0.035 * a), "lean": (1.6 * b, 2.2 * a, 0)}
    def go(t): a, b = sin(TAU * t), cos(TAU * t); return {**shift(own(t), spine=(6, 0, 0), root=(0, 0, -0.03)), "load": (0, 0, 0), "crew": g["crew"], "frame": (0.02 * b, 0, high + 0.045 * a), "lean": (9 + 1.5 * b, 4 * a, 0)}
    fire = keys(g, (0, {}), (1 / 8, dict(gun, lean=(-3, 0, 0), frame=(0, 0.03, high + 0.02))), (2 / 8, dict(gun, lean=(-6, 0, 0), frame=(0, 0.08, high + 0.05))), (3 / 8, dict(gun, lean=(4, 0, 0), frame=(0, -0.06, high))), (4 / 8, dict(gun, lean=(-7, 2, 0), frame=(0, kick, high + 0.02), load=(1, 0, 0), spine=("+", -6, 0, 0))), (5 / 8, dict(gun, lean=(-4, 2, 0), frame=(0, kick * 0.8, high), load=(1, 0, 0))), (6 / 8, dict(gun, lean=(3, -1, 0), frame=(0, kick * 0.3, high - 0.02))), (7 / 8, dict(lean=(1, 0, 0))), (1, {}))
    struck = hit({**STAND, **guard}); drop = die({**STAND, **guard}); hurt = lambda t: {**struck(t), "load": (0, 0, 0), "crew": g["crew"], "frame": (0, 0.10 * (1 - t), high - 0.07 * sin(math.pi * t)), "lean": (-10 * (1 - t), 14 * (1 - t) ** 2, 0)}
    def down(t): e = min(1, t * 1.6) ** 2; return {**drop(t), "load": (0, 0, 0), "crew": g["crew"], "frame": (0, 0, high + (fall - high) * e), "lean": (13 * e, 15 * e, 8 * e), "post": (30 * e, 12 * e, 0)}
    return dict(idle=still, walk=go, attack=fire, hit=hurt, die=down), g
