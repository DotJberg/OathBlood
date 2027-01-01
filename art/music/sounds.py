"""Makes the sound effects and data/audio/README.md: python3 art/music/sounds.py [name ...]"""
import functools, multiprocessing, os, pathlib, re, subprocess, sys, zlib

if __name__ == "__main__": os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from synth import *
from synth import seed

HERE = pathlib.Path(__file__).resolve().parent
AUDIO = HERE.parent.parent / "data/audio"
SOUNDS = {}
CLEAN = ("heal", "shrine", "turn-ours", "box-rare", "rally", "coins", "ui-", "select", "base", "ward-up", "timer", "step-insects", "card", "war-cry",
         "oath-humans", "oath-orcs", "oath-mountain-elves", "oath-ryole", "oath-ryole-beasts", "oath-tidefolk", "oath-saurians", "oath-hive",
         "oath-undead", "oath-vampires", "oath-giants", "oath-sporelings", "oath-clockmakers", "oath-avians",
         "raise", "wind-up", "bloom",
         "bowl-full", "wave-comes", "mark", "fight-far",
         "step-bones", "step-giant", "step-clockwork", "step-soft", "step-claws",
         "hurt-undead", "fall-undead", "hurt-vampire", "fall-vampire",
         "hurt-giant", "fall-giant", "hurt-mushroom", "fall-mushroom",
         "hurt-clockwork", "fall-clockwork", "hurt-bird", "fall-bird",
         "hurt-tidefolk", "fall-tidefolk",
         "gun-shot", "sling", "blowpipe", "water-shot", "water-hit",
         "ice-shot", "ice-hit", "light-ray", "bell-toll", "organ-blast",
         "wail", "high-note", "egg-bursts", "skull-howl", "lightning",
         "roar-dragon", "hurt-dragon", "fall-dragon",
         "breath-fire", "breath-frost", "breath-light", "breath-grave", "breath-water",
         "wings-great", "wings-bone", "step-dragon", "chains",
         "hurt-dinosaur", "fall-dinosaur", "roar-dinosaur",
         "hurt-", "fall-stone", "fall-horse", "fall-spirit", "fall-beast", "fall-insect", "high-note", "order-given", "step-buzz", "step-hover", "step-wings", "step-paws", "step-iron",
         "build-up", "hex", "oath-dwarves", "tunnel", "squad-lost", "skull-howl", "claws-and-bite")


def sound(name, use, count=1, loop=0):
    """count is how many variants; loop is the exact length in seconds of a sound made to repeat."""
    def add(make): SOUNDS[name] = (make, use, count, loop); return make
    return add


# Weapons

def flesh(weight=1.0):
    return unit(mix((0, thud(190 / weight, 75 / weight, 0.035 * weight), 1), (0, burst(250, 1600, 0.001, 0.018), 0.8), (0.008, scatter(0.09, 9, lambda: bubble(250, 900), 1.5), 0.35)))


@sound("blade-hit", "a sword or axe cuts someone without armour", 3)
def _(v):
    b = (1, 0.88, 1.12)[v]; d = 0.20
    slice_ = unit(shaped(noise(d), lambda t, f: np.exp(-0.5 * (np.log2(f / (700 + 3300 * b * np.exp(-((t - 0.03) / 0.05) ** 2))) / 0.85) ** 2)) * curve(d, [(0, 0.02), (0.03, 1), (0.07, 0.45), (d, 0.003)]))
    wet = unit(band(noise(0.22), 160, 1500) * curve(0.22, [(0, 0.05), (0.008, 1), (0.07, 0.45), (0.22, 0.003)]) * (0.5 + 0.5 * unit(band(noise(0.22), 20, 70))))
    steel = band(metal(around(1750 * b), 0.22, 14), 1500, 9000)
    return room(mix((0, air(0.14, [(0, 500), (0.14, 2400 * b)], [(0, 0.01), (0.12, 1), (0.14, 0.4)], 0.6), 0.5), (0.02, steel, 0.16), (0.11, slice_, 1), (0.13, thud(150 * b, 55 * b, 0.07, 0.02), 1), (0.135, wet, 1)), 0.4, 0.13, 3200)


@sound("blade-on-armour", "a blade is stopped by plate or mail", 3)
def _(v):
    b = (820, 960, 700)[v]
    return mix((0, burst(2500, 11000, 0.0004, 0.006), 0.8), (0, metal(around(b), 0.13), 1), (0.004, metal(around(b * 1.9), 0.20, 14), 0.6), (0, thud(260, 130, 0.03), 0.6),
               (0.05, scatter(0.13, 4, lambda: metal(u(1400, 2600), 0.03, 8), 1.5), 0.25))


@sound("spear-thrust", "a spear or pike goes in", 3)
def _(v):
    b = (1, 0.9, 1.1)[v]
    wet = unit(band(noise(0.24), 220, 2600) * curve(0.24, [(0, 0.05), (0.006, 1), (0.05, 0.4), (0.24, 0.003)]) * (0.5 + 0.5 * unit(band(noise(0.24), 28, 100))))
    point = band(metal(around(2300 * b), 0.10, 10), 1500, 9000)
    return room(mix((0, air(0.13, [(0, 450), (0.13, 2300 * b)], [(0, 0.01), (0.12, 1), (0.13, 0.3)], 0.5), 0.6), (0.115, point, 0.18), (0.12, burst(700, 6500, 0.0005, 0.012), 0.8), (0.12, thud(165 * b, 55, 0.08, 0.022), 1), (0.123, wet, 1), (0.125, crack(around(300), 5, 0.03), 0.4)), 0.4, 0.13, 3200)


@sound("blunt-hit", "a mace, hammer, fist or shield lands", 3)
def _(v):
    return mix((0, thud(around(170), around(72), 0.06), 1), (0, burst(180, 2200, 0.0008, 0.022), 1), (0.006, crack(around(520), 7, 0.045), 0.8), (0.02, flesh(1.3), 0.5), (0.06, body(0.9, 0.15), 0.3))


@sound("claws-and-bite", "claws rake twice through hide, then jaws close", 3)
def _(v):
    b = (1, 0.88, 1.12)[v]
    rake = lambda d, hi: unit(shaped(noise(d), lambda t, fr: np.exp(-0.5 * (np.log2(fr / (hi * (1.1 - 0.6 * t / d))) / 0.9) ** 2)) * curve(d, [(0, 0.02), (d * 0.3, 1), (d, 0.004)]) * (0.45 + 0.55 * unit(band(noise(d), 40, 130))))
    wet = unit(band(noise(0.25), 160, 1400) * curve(0.25, [(0, 0.05), (0.008, 1), (0.08, 0.4), (0.25, 0.003)]) * (0.5 + 0.5 * unit(band(noise(0.25), 18, 60))))
    chomp = mix((0, thud(150 * b, 50, 0.08, 0.02), 1.1), (0, burst(250, 4500, 0.0005, 0.014), 0.9), (0.004, crack(420 * b, 7, 0.035), 0.7), (0.004, wet, 0.8))
    return room(mix((0, rake(0.17, 3000 * b), 0.9), (0.06, thud(120, 60, 0.04), 0.5), (0.17, rake(0.18, 2400 * b), 1), (0.23, thud(110, 55, 0.05), 0.6), (0.38, unit(chomp), 1.15)), 0.45, 0.13, 3200)


@sound("arrow-shot", "a bow is loosed", 3)
def _(v):
    d = 0.16; t = time(d); f = around(150)
    string = unit(sum(u(0.5, 1) * np.sin(2 * np.pi * f * k * u(0.99, 1.02) * t + u(0, 6)) * np.exp(-t * (32 + 9 * k)) / k ** 0.4 for k in range(1, 18)))
    return mix((0, string, 0.8), (0, burst(900, 7000, 0.0005, 0.007), 1), (0, wood(around(300), 0.010), 0.7), (0.008, air(0.34, [(0, 5200), (0.10, 3600), (0.34, 1500)], [(0, 0.05), (0.02, 1), (0.12, 0.45), (0.34, 0.005)], 0.5), 0.9))


@sound("arrow-hit", "an arrow or bolt strikes and quivers", 3)
def _(v):
    d = 0.32; t = time(d)
    quiver = unit(band(noise(d), 250, 1600) * np.maximum(0, np.sin(2 * np.pi * around(38) * t * (1 - t * 0.5))) * np.exp(-t / 0.08))
    return room(mix((0, air(0.12, [(0, 1600), (0.12, 3800)], [(0, 0.01), (0.11, 1), (0.12, 0.1)], 0.7), 0.7), (0.115, burst(700, 8000, 0.0003, 0.012), 1.2), (0.115, wood(around(340), 0.030), 1), (0.115, thud(200, 100, 0.025), 0.45), (0.118, crack(700, 5, 0.02), 0.6), (0.125, quiver, 0.7)), 0.3, 0.12)


@sound("crossbow", "a crossbow is loosed", 2)
def _(v):
    f = around((118, 106)[v], 0.03)
    string = unit(struck([(f, 1, 0.05), (f * 2.01, 0.6, 0.035), (f * 3.03, 0.4, 0.025), (f * 4.1, 0.2, 0.015)]))
    return mix((0, wood(900, 0.006), 0.35), (0.018, string, 1), (0.018, wood(around(210), 0.04), 0.9), (0.018, thud(190, 75, 0.05), 1), (0.018, burst(300, 3800, 0.0005, 0.012), 0.8),
               (0.03, air(0.30, [(0, 3000), (0.1, 2100), (0.30, 800)], [(0, 0.05), (0.02, 1), (0.1, 0.4), (0.30, 0.004)], 0.6), 0.5))


@sound("thrown-axe", "an axe turns through the air and bites", 2)
def _(v):
    turn = lambda f: unit(band(noise(0.11), f * 0.6, f * 2.2) * np.hanning(size(0.11)))
    bite = mix((0, burst(300, 4200, 0.0005, 0.02), 1), (0, thud(170, 60, 0.07), 1.2), (0, wood(around(230), 0.045), 0.9), (0.01, crack(500, 5, 0.04), 0.5), (0.004, band(metal(around(1500), 0.10, 12), 1000, 7000), 0.22))
    return room(mix(*[(0.11 * i, turn(520 + 90 * i), 0.3 + 0.12 * i) for i in range(4)], (0.45, bite, 1.3)), 0.3, 0.10, 3500)


@sound("catapult-launch", "a catapult or rock lobber throws", 2)
def _(v):
    slap = lambda: mix((0, burst(300, 4500, 0.0004, 0.012), 1), (0, wood(u(260, 340), 0.02), 0.7))
    return room(mix((0, slap(), 0.7), (0.02, air(0.46, [(0, 260), (0.2, 900), (0.46, 380)], [(0, 0.02), (0.19, 1), (0.46, 0.01)], 1.2), 1), (0.24, wood(around(110), 0.07), 1), (0.24, burst(150, 3500, 0.0005, 0.028), 1.2), (0.24, thud(130, 58, 0.12), 1.1), (0.245, crack(320, 7, 0.05), 0.6),
                    (0.36, slap(), 0.3), (0.45, slap(), 0.2), (0.53, slap(), 0.12)), 0.5, 0.12, 2500)


@sound("boulder-hit", "a boulder lands: heavy stone on earth", 3)
def _(v):
    b = (1, 0.9, 1.1)[v]; d = 0.8
    crunch = unit(band(noise(d), 110, 1100) * curve(d, [(0, 0.05), (0.004, 1), (0.09, 0.5), (0.3, 0.13), (d, 0.003)]) * (0.7 + 0.3 * unit(band(noise(d), 8, 40))))
    return room(mix((0, thud(125 * b, 44 * b, 0.17, 0.05), 1.2), (0, crunch, 1.1), (0, burst(250, 2600, 0.0006, 0.014), 0.6), (0.003, stone(around(300)), 0.6), (0.03, stone(around(230)), 0.4), (0.05, scatter(0.8, 70, soil, 1.7), 0.6), (0.19, thud(95 * b, 50 * b, 0.08), 0.5), (0.19, burst(120, 900, 0.002, 0.03), 0.4), (0.12, scatter(0.6, 12, lambda: stone(u(350, 900)), 1.5), 0.2)), 0.6, 0.12, 1800)


@sound("cannon-shot", "a bombard fires", 2)
def _(v):
    d = 1.5; blast = shaped(noise(d), lambda t, f: 1 / np.sqrt(1 + (f / (180 + 5200 * np.exp(-t / 0.045))) ** 4)) * (np.exp(-time(d) / 0.10) + 0.16 * np.exp(-time(d) / 0.42))
    return room(np.tanh(2.6 * mix((0, unit(blast), 1), (0, thud(around(150), 38, 0.16, 0.04), 1.1), (0, burst(1500, 12000, 0.0003, 0.004), 0.6))), 1.3, 0.30, 1400)


@sound("magic-bolt", "a caster throws a bolt of magic", 2)
def _(v):
    d = 0.75; t = time(d)
    glow = unit(sum(np.sin(2 * np.pi * f * u(0.99, 1.01) * t + u(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * u(5, 13) * t + u(0, 6))) for f in (293.7, 440, 587, 698, 880, 1175, 1397) for _ in range(3)) * curve(d, [(0, 0.005), (0.14, 1), (0.35, 0.5), (d, 0.003)]))
    return room(mix((0, air(d, [(0, 350), (0.14, 1900), (0.4, 1100), (d, 500)], [(0, 0.02), (0.12, 1), (0.35, 0.4), (d, 0.003)], 1.2), 1), (0, glow, 0.5), (0.03, flame(0.55, [(0, 0.05), (0.10, 1), (0.55, 0.005)]), 0.7)), 0.8, 0.22)


@sound("magic-hit", "a bolt of magic bursts on its target", 2)
def _(v):
    d = 1.0; t = time(d)
    glow = unit(sum(np.sin(2 * np.pi * f * u(0.99, 1.01) * t + u(0, 6)) for f in (293.7, 349, 440, 587, 698, 880, 1175) for _ in range(3)) * curve(d, [(0, 0.005), (0.08, 1), (0.3, 0.4), (d, 0.003)]))
    return room(mix((0, burst(80, 1500, 0.004, 0.07), 1), (0, thud(130, 50, 0.16, 0.06), 1), (0, air(0.8, [(0, 2600), (0.2, 1300), (0.8, 500)], [(0, 0.05), (0.02, 1), (0.25, 0.4), (0.8, 0.003)], 1.3), 0.9), (0.01, glow, 0.5), (0.05, crackle(0.6, 45), 0.3)), 0.9, 0.25)


@sound("fire", "a spell or arrow sets something alight", 2)
def _(v):
    catch = air(0.45, [(0, 250), (0.12, 1100), (0.45, 380)], [(0, 0.02), (0.09, 1), (0.22, 0.5), (0.45, 0.01)], 1.1)
    lick = unit(band(noise(1.4), 90, 1400) * curve(1.4, [(0, 0.01), (0.2, 1), (0.6, 0.5), (1.4, 0.004)]) * (0.45 + 0.55 * unit(band(noise(1.4), 6, 17)) ** 2))
    return mix((0, catch, 1), (0.05, lick, 0.8), (0.12, crackle(1.2, 26), 0.35))


@sound("poison-spit", "something spits, and it sizzles where it lands", 2)
def _(v):
    hawk = voice(0.16, [(0, 100), (0.16, 72)], [(0, "er"), (0.16, "uh")], [(0, 0.05), (0.04, 1), (0.16, 0.01)], 0.85, 1.0, 1.2, 0.8, 0.2)
    spit = mix((0, burst(700, 5000, 0.001, 0.012), 1), (0.004, air(0.16, [(0, 2600), (0.16, 1300)], [(0, 1), (0.16, 0.02)], 0.7), 0.6))
    splat = mix((0, thud(190, 80, 0.035), 0.8), (0, burst(220, 1700, 0.002, 0.03), 1), (0.02, scatter(0.12, 7, lambda: bubble(260, 800), 1.4), 0.5))
    fizz = unit(scatter(0.75, 150, lambda: burst(u(1800, 3500), u(5000, 8000), 0.0002, 0.0015), 1.6)) 
    return room(mix((0, hawk, 0.6), (0.14, spit, 0.9), (0.36, unit(splat), 1), (0.40, fizz, 0.4)), 0.3, 0.08, 3500)


@sound("web", "a net flies out and pulls tight", 2)
def _(v):
    fly = unit(air(0.40, [(0, 400), (0.28, 1100), (0.40, 700)], [(0, 0.01), (0.28, 1), (0.40, 0.05)], 1.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * time(0.40))))
    cords = scatter(0.30, 16, lambda: burst(u(250, 700), u(1800, 4200), 0.002, u(0.006, 0.018)), 1.4)
    return room(mix((0, fly, 0.8), (0.34, burst(150, 1600, 0.004, 0.04), 1), (0.34, thud(140, 70, 0.05), 0.6), (0.35, cords, 0.9), (0.48, creak(0.45, [(0, 80), (0.45, 150)], 330, [(0, 0.05), (0.1, 1), (0.45, 0.01)]), 0.35)), 0.4, 0.12, 3000)


@sound("gun-shot", "an old hand gun fires with black powder: a sharp crack and a puff", 2)
def _(v):
    # Much smaller, sharper, drier than cannon-shot: tiny ignition fizz + sharp muzzle crack + black-powder puff
    fizz = burst(2600, 9500, 0.0002, 0.006)
    crack_hi = burst(1200, 11500, 0.00015, 0.0065)
    crack_mid = burst(240, 3600, 0.0002, 0.020)
    pop = thud(around((370, 330)[v]), around((115, 102)[v]), 0.034, 0.008)
    puff = air(0.36, [(0, 1750), (0.045, around(760)), (0.36, 260)],
               [(0, 0.14), (0.012, 1.0), (0.10, 0.34), (0.36, 0.004)], 1.02)
    tail = unit(band(noise(0.48), 160, 1600, 2) * fade(0.48, 0.004, 0.085))
    raw = mix((0.000, fizz, 0.45), (0.006, crack_hi, 1.15), (0.006, crack_mid, 1.05),
              (0.006, pop, 0.96), (0.012, puff, 0.86), (0.018, tail, 0.44))
    return trim_fade(room(warm(band(raw, 85, 12000, 2), 1.95), 0.42, 0.16, 2400), 0.68, 0.10)


@sound("sling", "a sling whirls twice and lets go", 2)
def _(v):
    turn = lambda f, d: air(d, [(0, f * 0.6), (d * 0.5, f), (d, f * 0.6)], [(0, 0.03), (d * 0.5, 1), (d, 0.03)], 1.0)
    leather = mix((0, burst(400, 4500, 0.0004, 0.012), 1), (0, thud(190, 100, 0.022), 0.6), (0.012, burst(500, 3000, 0.001, 0.010), 0.4))
    return room(mix((0, turn(480, 0.30), 0.55), (0.26, turn((620, 680)[v], 0.24), 0.85), (0.47, leather, 1), (0.48, air(0.30, [(0, 1500), (0.30, 1100)], [(0, 0.2), (0.03, 1), (0.30, 0.004)], 0.7), 0.5)), 0.35, 0.10, 3500)


@sound("blowpipe", "a short breath through a reed", 2)
def _(v):
    # Short tight puff through a hollow bamboo reed (odd-harmonic tube resonance + crisp dart exit)
    d = (0.28, 0.25)[v]
    f_tube = around((590, 660)[v], 0.04)
    puff_src = unit(noise(d) * curve(d, [(0, 0.12), (0.010, 1.0), (0.065, 0.62), (0.14, 0.20), (d, 0.004)]))
    # Hollow reed bore resonances (fundamental, 3rd, 5th harmonics)
    bore = unit(shaped(puff_src, lambda sec, fr: (
        1.0 / np.sqrt((1 - (fr / f_tube) ** 2) ** 2 + (fr / (f_tube * 3.5)) ** 2)
        + 0.72 / np.sqrt((1 - (fr / (f_tube * 2.95)) ** 2) ** 2 + (fr / (f_tube * 5.0)) ** 2)
        + 0.42 / np.sqrt((1 - (fr / (f_tube * 4.85)) ** 2) ** 2 + (fr / (f_tube * 7.5)) ** 2)
    ) / np.sqrt(1 + (fr / 5800) ** 4)))
    lip_pop = mix((0.0, thud(275, 145, 0.018, 0.007), 0.72), (0.0, burst(420, 2600, 0.0006, 0.009), 0.90))
    dart_zip = air(0.18, [(0, around(4400)), (0.05, 2900), (0.18, 1300)],
                   [(0, 0.06), (0.012, 1.0), (0.18, 0.004)], 0.52)
    raw = mix((0.0, unit(lip_pop), 0.90), (0.002, bore, 1.12), (0.022, dart_zip, 0.78))
    return trim_fade(room(warm(raw, 1.60), 0.22, 0.08, 4500), 0.36, 0.06)


@sound("water-shot", "a cannon throws a column of water", 1)
def _(v):
    # Pressurized hydraulic cannon launch + heavy surging geyser column thrown through the air
    d = 0.80
    kick = mix(
        (0.00, thud(162, 54, 0.095, 0.028), 1.25),
        (0.00, burst(140, 1800, 0.002, 0.036), 1.08),
        (0.005, wood(220, 0.028), 0.46),
    )
    jet = unit(air(d, [(0, 320), (0.08, 1450), (0.28, 1950), (0.58, 1150), (d, 480)],
                   [(0, 0.06), (0.038, 1.0), (0.28, 0.82), (0.56, 0.42), (d, 0.004)], 1.06)
               * (0.64 + 0.36 * unit(band(noise(d), 10, 42))))
    spray = unit(air(d * 0.85, [(0, 1400), (0.12, 3400), (d * 0.85, 1300)],
                     [(0, 0.04), (0.05, 1.0), (0.32, 0.55), (d * 0.85, 0.004)], 0.85))
    bubs = scatter(0.72, 68, lambda: bubble(260, 1850), 1.35)
    raw = mix((0.00, unit(kick), 1.15), (0.008, jet, 1.18), (0.02, spray, 0.62), (0.03, bubs, 0.68))
    return trim_fade(room(warm(raw, 1.65), 0.34, 0.12, 3800), 0.90, 0.12)


@sound("water-hit", "a column of water bursts on people and stone", 1)
def _(v):
    # Heavy water column slamming onto stone & armour and exploding into spray and run-off
    impact = mix(
        (0.00, thud(142, 48, 0.085, 0.026), 1.22),
        (0.00, burst(160, 3600, 0.001, 0.040), 1.18),
        (0.002, stone(275), 0.64),
        (0.012, flesh(1.0), 0.52),
    )
    burst_sp = splash(0.84, 1.48)
    second_sp = splash(0.62, 1.05)
    spatter = scatter(0.76, 85, lambda: mix((0, bubble(420, 2800), 0.85), (0, burst(1800, 7200, 0.0003, 0.003), 0.52)), 1.45)
    raw = mix((0.00, unit(impact), 1.16), (0.006, burst_sp, 1.24), (0.10, second_sp, 0.68), (0.04, spatter, 0.72))
    return trim_fade(room(warm(raw, 1.60), 0.38, 0.14, 4200), 0.94, 0.14)


@sound("ice-shot", "a lump of ice leaves a metal cradle with a frosty ring", 1)
def _(v):
    # Metal cradle release + cold frosty ice ring + icy whoosh flying out
    cradle = mix(
        (0.00, ratchet_click(1720, 1.05), 0.95),
        (0.004, band(metal(1160, 0.095, 12), 550, 5600, 2), 0.98),
        (0.006, thud(155, 64, 0.055, 0.018), 0.82),
        (0.008, burst(900, 6800, 0.0003, 0.016), 0.80),
    )
    # Cold crystalline frost ring (ice/glass partials shimmering sharply as the lump slides clear)
    frost_ring = struck([
        (1174.7, 0.82, 0.28), (1182.0, 0.52, 0.25),
        (1760.0, 0.95, 0.22), (1770.5, 0.58, 0.20),
        (2637.0, 0.74, 0.15), (3240.0, 0.58, 0.11),
        (4186.0, 0.42, 0.075), (5420.0, 0.26, 0.05),
    ], 0.78, 0.002)
    chill_fly = air(0.66, [(0, 1600), (0.10, 3600), (0.34, 2100), (0.66, 950)],
                    [(0, 0.05), (0.04, 1.0), (0.28, 0.48), (0.66, 0.004)], 0.62)
    crystals = scatter(0.45, 22, lambda: struck([(u(2600, 6800) * k, a, u(0.012, 0.042)) for k, a in ((1, 1), (1.76, 0.65), (2.75, 0.42))]), 1.5)
    raw = mix((0.00, unit(cradle), 1.12), (0.016, frost_ring, 0.92), (0.020, chill_fly, 0.78), (0.035, crystals, 0.56))
    return trim_fade(room(warm(raw, 1.48), 0.40, 0.16, 6200), 0.86, 0.12)


@sound("ice-hit", "a lump of ice shatters", 1)
def _(v):
    # Heavy solid ice smash + jagged brittle shards scattering across stone (chunkier and colder than ward-breaks)
    def ice_chunk():
        f = u(1500, 5600)
        return unit(mix(
            (0, struck([(f * k * u(0.96, 1.04), a, u(0.012, 0.042) / (k ** 0.45))
                        for k, a in ((1.0, 1.0), (1.46, 0.88), (2.18, 0.68), (3.12, 0.44))]), 1.0),
            (0, burst(1800, 9800, 0.0002, 0.0045), 0.62),
        ))

    smash = mix(
        (0.00, thud(150, 50, 0.068, 0.022), 1.10),
        (0.00, burst(700, 10500, 0.0002, 0.024), 1.22),
        (0.002, crack(780, 7, 0.026), 0.96),
        (0.004, stone(420), 0.65),
    )
    burst_shards = scatter(0.14, 34, ice_chunk, 1.25)
    skitter = scatter(0.76, 52, ice_chunk, 1.65)
    frost_dust = air(0.42, [(0, 4200), (0.12, 2600), (0.42, 1100)], [(0, 0.08), (0.02, 1.0), (0.42, 0.004)], 0.78)
    raw = mix((0.00, unit(smash), 1.22), (0.005, burst_shards, 1.08), (0.075, skitter, 0.84), (0.01, frost_dust, 0.48))
    return trim_fade(room(warm(raw, 1.56), 0.42, 0.14, 6800), 0.94, 0.12)


@sound("light-ray", "a beam of gathered light: a glassy chord swells and flashes", 2)
def _(v):
    d = 0.95; root = (293.7, 329.6)[v]
    swell = curve(d, [(0, 0.01), (0.42, 1), (0.5, 0.55), (d, 0.003)])
    glass = unit(sum(a * np.sin(2 * np.pi * root * k * u(0.998, 1.002) * time(d) + u(0, 6)) for k, a in ((1, 1), (1.5, 0.8), (2, 0.7), (3, 0.45), (4, 0.3), (6.01, 0.15)) for _ in range(3)) * swell)
    return room(mix((0, glass, 0.7), (0, air(0.44, [(0, 800), (0.44, 4200)], [(0, 0.01), (0.42, 1), (0.44, 0.02)], 0.8), 0.35), (0.42, burst(900, 7000, 0.001, 0.05), 0.45), (0.42, thud(150, 70, 0.08), 0.6), (0.42, shine(0.9, (root * 4, root * 6), 0.2, 0.02, 3.01), 0.3)), 0.9, 0.25, 5000)


@sound("bell-toll", "a cracked church bell tolls once", 1)
def _(v):
    # Open-air cracked bronze church bell, once (up to 1.8 s): split doublets + fractured tritone + metallic crack buzz
    d = 1.72
    f0 = 138.6  # C#3 / Db3 grim deep church bell hum
    ratios = (
        (1.000, 1.019, 1.12, 1.18),  # deep hum split by crack
        (1.984, 2.044, 1.15, 0.98),  # prime wide dissonant beating
        (2.368, 2.438, 0.96, 0.82),  # grim minor third split
        (2.845, 2.942, 0.78, 0.62),  # cracked tritone partial
        (3.930, 4.060, 0.86, 0.52),  # nominal strike note split
        (5.120, 5.310, 0.56, 0.32),
        (6.480, 6.740, 0.36, 0.20),
        (8.120, 8.460, 0.22, 0.12),
    )
    parts = []
    for r1, r2, a, dec in ratios:
        parts.append((f0 * r1, a, dec))
        parts.append((f0 * r2, a * 0.88, dec * 0.92))
    bell = struck(parts, d, 0.0028)
    # Metallic crack chatter right after the iron clapper strikes (split edges buzzing against each other)
    bd = 0.52
    t = time(bd)
    crack_buzz = unit(band(noise(bd), 580, 3400, 2) * (0.36 + 0.64 * np.abs(np.sin(2 * np.pi * 64 * t))) * fade(bd, 0.002, 0.14))
    clapper = mix((0, thud(160, 48, 0.12, 0.036), 0.92), (0, burst(260, 4600, 0.0004, 0.022), 0.96))
    raw = mix((0.0, bell, 1.24), (0.002, crack_buzz, 0.52), (0.0, unit(clapper), 0.72))
    return trim_fade(room(warm(raw, 1.42), 0.82, 0.24, 4400), 1.76, 0.26)


@sound("organ-blast", "a church organ strikes one dark chord like a blow", 1)
def _(v):
    # Full Gothic pipe organ blast: one huge dark D-minor/Phrygian chord hitting like a physical blow (<= 1.8 s)
    d = 1.18
    t = time(d)
    # Instant commanding wind-chest blow -> forceful hold -> crisp key release into stone hall
    env = curve(d, [(0.0, 0.02), (0.014, 1.0), (0.06, 0.94), (0.86, 0.88), (1.02, 0.24), (d, 0.004)])

    def pipe_rank(f, rank_gain, bright=1.0):
        # Slightly detuned principal + reed organ pipes with characteristic steady harmonic spectrum
        s = np.zeros(len(t))
        for df, dg in ((1.0, 1.0), (1.0018, 0.55), (0.9983, 0.45)):
            ph = 2 * np.pi * f * df * t + u(0, 6.28)
            for k in range(1, 10):
                if f * k > 9500: break
                s += dg * np.sin(ph * k) * (1.0 / (k ** (0.85 if bright > 0.8 else 1.25)))
        return unit(s) * rank_gain

    # Dark Gothic chord: 16' pedal D2 + A2, 8' D3 + F3 + A3 + Eb4 (icy Phrygian bite!), 4' D4 + A4 + F4
    chord_notes = (
        (73.42, 1.15, 0.70),   # D2 16' Bourdon/Subbass
        (110.00, 0.78, 0.70),  # A2 fifth
        (146.83, 1.05, 1.00),  # D3 8' Principal + Trompette
        (174.61, 0.92, 0.95),  # F3 minor third
        (220.00, 0.88, 0.95),  # A3 fifth
        (293.66, 0.96, 1.05),  # D4 4' Octave
        (311.13, 0.76, 1.00),  # Eb4 dark Phrygian stab!
        (349.23, 0.72, 1.00),  # F4
        (440.00, 0.68, 1.05),  # A4 mixture
        (587.33, 0.48, 1.05),  # D5 upper crown
    )
    organ = unit(sum(pipe_rank(f, g, b) for f, g, b in chord_notes)) * env
    # Pipe chiff (brief pressurized air rush through metal/wood mouths on attack) + sub chest blow
    chiff = air(0.16, [(0, 1100), (0.03, 2800), (0.16, 1400)], [(0, 0.25), (0.012, 1.0), (0.06, 0.28), (0.16, 0.005)], 0.95)
    blow = thud(115, 42, 0.14, 0.045)
    raw = mix((0.0, organ, 1.28), (0.0, chiff, 0.36), (0.0, blow, 0.68))
    return trim_fade(room(warm(band(raw, 42, 7500, 2), 1.48), 0.95, 0.34, 3400), 1.74, 0.28)


@sound("wail", "three grey voices wail, far away and cold", 1)
def _(v):
    # Three pale, desaturated, cold banshee voices far away in mist (minor-2nd / minor-3rd hollow lament, <= 1.5 s)
    d = 1.18
    # Cold grey minor cluster: A4 (440), D5 (587), Eb5 (622) sighing gently downward
    v1 = voice(d, [(0, 560), (0.22, 587.3), (0.68, 576.0), (d, 512.0)],
               [(0, "oo"), (0.30, "oh"), (0.72, "oo"), (d, "oo")],
               [(0, 0.015), (0.22, 0.92), (0.55, 1.0), (0.92, 0.45), (d, 0.004)],
               1.12, 0.08, 1.25, 0.32, 0.03)
    v2 = voice(d, [(0, 608), (0.28, 622.3), (0.72, 608.0), (d, 542.0)],
               [(0, "oo"), (0.36, "uh"), (0.80, "oo"), (d, "oo")],
               [(0, 0.012), (0.28, 0.88), (0.60, 1.0), (0.96, 0.42), (d, 0.004)],
               1.18, 0.10, 1.35, 0.28, 0.03)
    v3 = voice(d, [(0, 428), (0.18, 440.0), (0.62, 434.0), (d, 386.0)],
               [(0, "oo"), (0.26, "oh"), (0.70, "oo"), (d, "oo")],
               [(0, 0.015), (0.20, 0.85), (0.52, 0.96), (0.90, 0.40), (d, 0.004)],
               1.04, 0.08, 1.15, 0.30, 0.02)
    cold_wind = air(d + 0.15, [(0, 620), (0.45, 1180), (d + 0.15, 520)],
                    [(0, 0.02), (0.38, 1.0), (0.82, 0.55), (d + 0.15, 0.004)], 0.58)
    trio = mix((0.00, v1, 1.0), (0.07, v2, 0.92), (0.04, v3, 0.86), (0.0, cold_wind, 0.38))
    # Push far away and cold: strip warm bass & crisp proximity highs, bathe in pale misty stone reverb
    far = unit(band(room(trio, 1.05, 0.58, 2500), 260, 2900, 2))
    return trim_fade(warm(far, 1.35), 1.44, 0.26)


@sound("high-note", "an opera trio holds one note, beautiful and wrong", 1)
def _(v):
    d = 1.5
    def singer(f, vowels, level, bend=1.0, late=0.0):
        t = np.arange(0, d + 0.01, 0.02); wave = 1 + 0.013 * np.clip((t - 0.25) / 0.3, 0, 1) * np.sin(2 * np.pi * u(5.2, 5.9) * t + u(0, 6))
        slide = 1 + (bend - 1) * np.clip((t - 0.55) / 0.5, 0, 1)
        return voice(d, list(zip(t, f * wave * slide * (0.97 + 0.03 * np.clip(t / 0.08, 0, 1)))), vowels, [(0, 0.01), (0.12 + late, 0.8), (0.9, 1), (1.25, 0.6), (d, 0.004)], 1.12, 0.02, 0.10, 0.45)
    ah = [(0, "oh"), (0.2, "ah"), (d, "ah")]
    # each part is sung by two, a hair apart
    return room(mix(*[(u(0, 0.02), singer(f * k, ah, 1, bend, late), w) for f, bend, late, w in ((220.0, 1, 0, 0.8), (349.2, 1, 0.03, 0.9), (523.3, 1.055, 0.06, 0.6)) for k in (0.9985, 1.002)]), 1.4, 0.45, 3600)


@sound("egg-bursts", "a hot egg cracks and hisses", 1)
def _(v):
    # Brittle hot shell cracks open sharply -> scalding steam/ember hiss & hot sizzle
    shell_crack = mix(
        (0.000, burst(1700, 10200, 0.0002, 0.0065), 1.18),
        (0.000, struck([(f * k * u(0.96, 1.04), a, u(0.003, 0.011))
                        for f in (1350, 2180) for k, a in ((1.0, 1.0), (1.62, 0.82), (2.48, 0.56))]), 0.95),
        (0.018, burst(1900, 9600, 0.0002, 0.0055), 0.88),
        (0.036, burst(1400, 8200, 0.0002, 0.006), 0.70),
        (0.002, thud(160, 68, 0.044, 0.016), 0.78),
    )
    hd = 0.80
    steam_hiss = unit(air(hd, [(0, 2200), (0.07, 4800), (0.34, 3200), (hd, 1450)],
                          [(0, 0.04), (0.04, 1.0), (0.32, 0.70), (0.62, 0.28), (hd, 0.004)], 0.74)
                      * (0.64 + 0.36 * unit(band(noise(hd), 16, 68))))
    flame_puff = flame(0.45, [(0, 0.04), (0.05, 1.0), (0.20, 0.45), (0.45, 0.005)])
    sizzle = crackle(0.72, 58)
    raw = mix((0.00, unit(shell_crack), 1.16), (0.025, steam_hiss, 1.12), (0.030, flame_puff, 0.54), (0.040, sizzle, 0.72))
    return trim_fade(room(warm(raw, 1.58), 0.30, 0.10, 4800), 0.92, 0.12)


@sound("lightning", "a storm mage or storm giant lets a lightning bolt go: a dry electric crack and a small roll of thunder", 2)
def _(v):
    # Short, dry electric crack close by (stepped-leader snaps + razor discharge) + small rolling thunder behind it (<= 1.2 s)
    sparks = (
        [(0.000, 1.05), (0.011, 0.78), (0.024, 1.20), (0.044, 0.68), (0.070, 0.44)],
        [(0.000, 0.96), (0.009, 1.20), (0.028, 0.82), (0.052, 0.52)],
    )[v]
    arc_parts = []
    for at, lv in sparks:
        arc_parts.append((at, burst(2000, 12500, 0.00010, u(0.004, 0.008)), lv))
        arc_parts.append((at + 0.001, burst(800, 5800, 0.00015, u(0.008, 0.018)), lv * 0.95))
    # Jagged dry electric arc rip right on the bolt (0.00..0.22 s)
    sizz_d = 0.22
    sizz = unit(band(noise(sizz_d), 1400, 9800, 2) * fade(sizz_d, 0.0004, 0.055)
                * (0.35 + 0.65 * unit(band(noise(sizz_d), 85, 290))))
    # Nearby air-clap shockwave -> compact small rolling thunder (0.02..1.08 s)
    clap = mix((0.0, thud(around(165), 46, 0.13, 0.032), 1.15), (0.0, burst(120, 2800, 0.0004, 0.042), 1.18))
    td = (0.98, 0.92)[v]
    roll_env = [(0, 0.08), (0.04, 0.95), (0.20, 0.62), (0.36, 0.90), (0.56, 0.50), (0.74, 0.34), (td, 0.004)]
    thunder = unit(shaped(noise(td), lambda t, f: 1 / np.sqrt(1 + (f / (210 + 620 * np.exp(-t / 0.24))) ** 4))
                   * curve(td, roll_env) * (0.62 + 0.38 * unit(band(noise(td), 5, 18))))
    raw = mix((0.0, unit(mix(*arc_parts)), 1.32), (0.0, sizz, 0.88), (0.016, unit(clap), 1.12), (0.055, thunder, 0.96))
    return trim_fade(room(warm(raw, 2.05), 0.56, 0.18, 3000), 1.15, 0.16)


# Movement: each is one group of steps that repeats without a gap

def boot(weight=1.0): return unit(mix((0, thud(120 / weight, 58 / weight, 0.022), 1), (0, burst(140, 900, 0.002, 0.012), 0.7), (0.012, burst(900, 4200, 0.008, 0.018), 0.32), (0.05, burst(700, 3500, 0.006, 0.012), 0.16)))
def squad(beats, make, men, spread): return [(max(0, b + u(-spread, spread) + spread), make(), u(0.4, 1)) for b in beats for _ in range(men)]


@sound("step-boots", "light foot soldiers walk; repeats", 4, loop=1.0)
def _(v): return mix(*squad((0, 0.5), boot, 4, 0.035))


@sound("step-armoured", "armoured soldiers walk; repeats", 2, loop=1.1)
def _(v):
    return mix(*squad((0, 0.55), lambda: boot(1.25), 4, 0.03), *[(b + u(0.02, 0.12), metal(u(1500, 3000), u(0.012, 0.035), 9), u(0.10, 0.28)) for b in (0, 0.55) for _ in range(6)],
               *[(b + u(0.0, 0.08), burst(3500, 9500, 0.01, 0.02), 0.12) for b in (0, 0.55) for _ in range(3)])


@sound("step-hooves", "riders gallop; repeats", 2, loop=0.9)
def _(v):
    hoof = lambda: mix((0, thud(u(140, 175), u(66, 80), 0.030), 1), (0, burst(200, 1500, 0.001, 0.014), 0.8), (0.006, soil(), 0.5), (0.02, scatter(0.05, 4, soil), 0.25))
    return mix(*[(b + u(0, 0.02), hoof(), w * u(0.7, 1)) for b, w in ((0, 0.55), (0.10, 0.75), (0.21, 1), (0.45, 0.55), (0.55, 0.75), (0.66, 1))], *[(b + 0.05 + u(0, 0.02), hoof(), 0.3 * w) for b, w in ((0.03, 0.55), (0.13, 0.75), (0.25, 1), (0.48, 0.55), (0.58, 0.75), (0.70, 1))])


def tread(beats, make, d):
    """Feet of living things: never quite on the beat, never twice as hard."""
    return mix(*[((b + u(-0.03, 0.03)) % d, make(), w * u(0.45, 1)) for b, w in beats])


@sound("step-paws", "beasts and rats run: quick breaths and pads in the grass; repeats", 2, loop=0.7)
def _(v):
    pad = lambda: mix((0, unit(band(noise(0.06), 80, 420) * np.hanning(size(0.06))), 1), (0.01, unit(band(noise(0.09), 900, 3200) * np.hanning(size(0.09))), 0.22))
    pant = [(0.02, breath_out(0.15, 1150), 0.75), (0.20, breath_out(0.12, 1750), 0.4), (0.37, breath_out(0.15, 1100), 0.7), (0.55, breath_out(0.12, 1700), 0.38)]
    return mix(*pant, *[(b + u(0, 0.015), pad(), w * u(0.7, 1)) for b, w in ((0.0, 0.9), (0.07, 0.7), (0.35, 0.9), (0.42, 0.7))])


@sound("step-wheels", "a siege engine rolls; repeats", 2, loop=1.6)
def _(v):
    d = 1.6; n = size(d); f = np.fft.rfftfreq(n, 1 / SR); w = np.fft.irfft(np.fft.rfft(noise(d)) / np.sqrt((1 + (60 / (f + 1)) ** 4) * (1 + (f / 330) ** 4)), n)
    roll = unit(w * (0.7 + 0.3 * np.sin(2 * np.pi * time(d) / 0.4)))  # whole turns only, so that it repeats
    return mix((0, roll, 0.8), (0.1, creak(0.5, [(0, 34), (0.25, 62), (0.5, 40)], around(520)), 0.3), (0.9, creak(0.45, [(0, 44), (0.45, 70)], around(470)), 0.26), *[(0.05 + 0.4 * k + u(0, 0.05), wood(u(170, 260), 0.03), u(0.35, 0.6)) for k in range(4)], *[(u(0, 1.45), pebble(), u(0.08, 0.2)) for _ in range(14)])


@sound("step-wings", "a flyer beats its wings; repeats", 2, loop=1.2)
def _(v):
    def beat(w):
        d = 0.52
        push = unit(shaped(noise(d), lambda t, f: 1 / np.sqrt(1 + (f / (260 + 1500 * np.exp(-((t - 0.20) / 0.07) ** 2))) ** 4) / (1 + (160 / f) ** 2)) * curve(d, [(0, 0.004), (0.12, 0.25), (0.20, 1), (0.27, 0.4), (d, 0.003)]))
        plume = unit(band(noise(0.22), 1200, 4500) * curve(0.22, [(0, 0.01), (0.12, 1), (0.22, 0.01)]) * (0.4 + 0.6 * unit(band(noise(0.22), 25, 60))))
        return mix((0, push, w), (0.08, plume, 0.14 * w))
    return room(mix((0, beat(1), 1), (u(0.56, 0.62), beat(0.8), 1)), 0.4, 0.14, 2500)


@sound("step-insects", "many thin hard legs run over the ground; repeats", 2, loop=0.9)
def _(v):
    out = np.zeros(size(0.9))
    for _ in range(5):  # each creature puts three legs down, then the other three
        at = u(0, 0.15); near = u(0.35, 1)
        while at < 0.9:
            for leg in range(3):
                w = burst(u(300, 700), u(1300, 2600), 0.002, u(0.004, 0.010)) * near * u(0.4, 1)
                i = (int((at + leg * u(0.016, 0.026)) * SR) + np.arange(len(w))) % len(out); out[i] += w
            at += u(0.13, 0.17)
    return mix((0, unit(out), 1), (0, unit(band(noise(0.9), 400, 1800)), 0.05))


@sound("step-water", "wading or swimming; repeats", 2, loop=1.4)
def _(v): return mix((0, splash(0.55, 1.3), 1), (0.05, burst(120, 600, 0.03, 0.06), 0.5), (0.7, splash(0.55, 1.15), 0.85), (0.75, burst(120, 500, 0.03, 0.06), 0.45))


@sound("step-bones", "dry feet and loose joints of a small troop; repeats", 2, loop=1.0)
def _(v):
    bone = lambda: mix((0, struck([(f * u(0.93, 1.07), a, r) for f, a, r in ((1250, 1, 0.012), (2050, 0.7, 0.009), (3400, 0.4, 0.005))]), 1), (0, burst(1200, 6000, 0.0003, 0.003), 0.5))
    drag = lambda: unit(band(noise(0.20), 500, 3200) * curve(0.20, [(0, 0.05), (0.03, 0.8), (0.09, 0.45), (0.20, 0.003)]))
    foot = lambda: mix((0, boot(0.8), 0.9), (0.02, drag(), 0.55))
    return mix(*squad((0, 0.5), foot, 3, 0.05), *[(b + u(0.03, 0.14), bone(), u(0.10, 0.22)) for b in (0, 0.5) for _ in range(3)])


@sound("step-giant", "one very heavy foot on earth, felt more than heard; repeats", 2, loop=1.3)
def _(v):
    w = (1.0, 1.08)[v]
    sub = thud(74 / w, 24 / w, 0.22 * w, 0.055)
    body_hit = thud(165 / w, 52 / w, 0.095 * w, 0.028)
    earth_crunch = unit(band(noise(0.28), 65, 580, 2) * fade(0.28, 0.006, 0.065))
    tremor = unit(band(noise(0.68), 26, 105, 2) * curve(0.68, [(0, 0.2), (0.05, 1.0), (0.30, 0.52), (0.68, 0.01)]) * (0.7 + 0.3 * unit(band(noise(0.68), 4, 13))))
    dirt = scatter(0.36, 20, soil, 1.6)
    lift = air(0.16, [(0, 220), (0.16, 95)], [(0, 0.02), (0.11, 1.0), (0.16, 0.05)], 0.9)
    raw = mix((0.04, sub, 1.45), (0.04, body_hit, 0.85), (0.042, earth_crunch, 0.75), (0.055, tremor, 0.85), (0.07, dirt, 0.34), (1.10, lift, 0.16))
    return warm(band(raw, 28, 1250, 2), 1.60)


@sound("step-clockwork", "tin soldiers march: tick, tock, and a foot on each; repeats", 2, loop=1.0)
def _(v):
    tick = lambda f: mix((0, struck([(f, 1, 0.010), (f * 2.3, 0.5, 0.006), (f * 3.9, 0.25, 0.004)]), 1), (0, burst(1500, 6000, 0.0002, 0.002), 0.5))
    return mix(*[(b, tick(f), 0.42) for b, f in ((0.0, 1500), (0.25, 1150), (0.5, 1500), (0.75, 1150))], *squad((0, 0.5), lambda: boot(1.1), 3, 0.010))


@sound("step-soft", "soft feet sink into wet moss and pull free; repeats", 2, loop=0.8)
def _(v):
    def sink(w):  # the foot goes in slowly, water comes out of the moss, the sole lets go
        press = unit(band(noise(0.17), 120, 900) * curve(0.17, [(0, 0.01), (0.06, 1), (0.17, 0.01)]))
        wet = scatter(0.15, 16, lambda: bubble(380, 1300), 1.0)
        free = unit(band(noise(0.05), 500, 1900) * np.hanning(size(0.05)))
        return mix((0, press, 1), (0.03, wet, 0.45), (0.20, free, 0.35)) * w
    return mix((0.0, sink(1), 1), (0.40 + u(-0.02, 0.02), sink(0.8), 1))


@sound("step-claws", "quick bird feet scratch over the ground; repeats", 2, loop=0.8)
def _(v):
    def scratch():  # three toes drag through dry earth; no knock, or it is a horse
        n = 0.075; toes = np.abs(unit(band(noise(n), 90, 260)))
        return mix((0, unit(band(noise(n), 1300, 5200) * curve(n, [(0, 0.05), (0.018, 1), (n, 0.004)]) * (0.2 + 0.8 * toes)), 1), (0.012, scatter(0.06, 5, lambda: burst(u(500, 1100), u(1800, 3200), 0.001, 0.006)), 0.7))
    return mix(*[(max(0, b + u(-0.025, 0.025)), scratch(), w * u(0.6, 1)) for b, w in ((0, 1), (0.09, 0.6), (0.17, 0.8), (0.40, 1), (0.47, 0.6), (0.58, 0.8))])


# Creatures: hurt, then falling

def body(weight=1.0, gear=0.0):
    parts = [(0, thud(115 / weight, 48 / weight, 0.06 * weight), 1), (0, burst(100, 700, 0.003, 0.03), 0.7), (0.09, thud(100 / weight, 52 / weight, 0.035), 0.5), (0.02, scatter(0.18, 9, soil), 0.25)]
    if gear: parts.append((0.02, scatter(0.28, 7, lambda: metal(u(1200, 2600), 0.03, 9), 1.5), gear))
    return unit(mix(*parts))


THROATS = {  # throat length, pitch, growl, breath
    "human": (1.0, 205, 0.16, 0.30), "dwarf": (0.90, 150, 0.35, 0.28), "orc": (0.70, 92, 0.65, 0.50), "elf": (1.12, 300, 0.06, 0.42)}


def grunt(who, v):
    throat, f, rough, breath = THROATS[who]; f = around(f, 0.04); chaos = 0.3 if who == "orc" else 0.05
    d, pitch, mouth = ((0.52, ((0, 1.0), (0.08, 1.5), (0.22, 1.3), (0.52, 0.7)), ((0, "uh"), (0.08, "ah"), (0.52, "uh"))),
                       (0.62, ((0, 1.2), (0.09, 1.7), (0.30, 1.35), (0.62, 0.7)), ((0, "ah"), (0.25, "ae"), (0.62, "uh"))),
                       (0.44, ((0, 0.95), (0.06, 1.35), (0.20, 1.15), (0.44, 0.7)), ((0, "er"), (0.07, "uh"), (0.44, "oh"))))[v]
    cry = voice(d, [(t, f * k) for t, k in pitch], list(mouth), [(0, 0.05), (0.02, 1), (d * 0.35, 0.6), (d * 0.65, 0.16), (d, 0.002)], throat, rough, breath, 0.95, chaos)
    gasp = air(0.24, [(0, 1500 * throat), (0.24, 1000 * throat)], [(0, 0.05), (0.05, 1), (0.24, 0.005)], 0.8)
    return room(mix((0, cry, 1), (d * 0.6, gasp, 0.13)), 0.5, 0.16)


def last_cry(who, v, gear):
    throat, f, rough, breath = THROATS[who]; f = around(f, 0.04) * (1, 1, 0.86)[v]; d = (0.85, 0.70, 0.60)[v]
    pitch = (((0, 1.3), (0.10, 1.8), (0.40, 1.35), (d, 0.55)), ((0, 1.6), (0.08, 1.75), (d, 0.62)), ((0, 1.1), (0.06, 1.5), (0.25, 1.2), (d, 0.6)))[v]
    mouth = ([(0, "uh"), (0.08, "ah"), (0.5, "ah"), (d, "uh")], [(0, "ae"), (0.2, "ah"), (d, "oh")], [(0, "uh"), (0.07, "eh"), (0.3, "uh"), (d, "oh")])[v]
    cry = voice(d, [(t, f * k) for t, k in pitch], mouth, [(0, 0.05), (0.03, 1), (d * 0.45, 0.75), (d * 0.8, 0.25), (d, 0.004)], throat, min(1, rough + 0.1), breath + 0.1, 0.9, 0.3 if who == "orc" else 0.06)
    return room(mix((0, cry, 1), (d * 0.86, body(1.0 if who != "elf" else 0.85, gear), 0.9)), 0.4, 0.10)


for who, folk, gear in (("human", "a human or Ryole", 0.25), ("orc", "an orc", 0.12), ("dwarf", "a dwarf", 0.4), ("elf", "an elf or one of the water people", 0.08)):
    sound(f"hurt-{who}", f"{folk} is hurt", 3)(functools.partial(grunt, who))
    sound(f"fall-{who}", f"{folk} falls", 3)(functools.partial(last_cry, who, gear=gear))


@sound("hurt-beast", "a wolf, cat, bear or stag folk is hurt: a snarl that breaks", 3)
def _(v):
    d = (0.62, 0.54, 0.70)[v]; f = around((150, 172, 132)[v], 0.03)
    level = [(0, 0.04), (0.02, 1), (d * 0.3, 0.55), (d * 0.6, 0.2), (d, 0.003)]
    bark = voice(d, [(0, f), (0.06, f * 1.8), (d * 0.35, f * 1.3), (d, f * 0.6)], [(0, "eh"), (0.08, "ae"), (d * 0.5, "eh"), (d, "er")], level, 0.80, 0.9, 1.0, 0.95, 0.4)
    chest = voice(d, [(0, f * 0.5), (0.08, f * 0.75), (d, f * 0.4)], [(0, "uh"), (d, "er")], level, 0.68, 1.0, 0.8, 0.9, 0.25)
    return mix((0, bark, 1), (0.01, chest, 0.6), (0, burst(700, 4500, 0.002, 0.03), 0.25))


@sound("fall-beast", "a wolf, cat, bear or stag folk falls: a last snarl, a breath, a body", 2)
def _(v):
    f = around((140, 118)[v], 0.03); d = 0.85; level = [(0, 0.04), (0.025, 1), (0.35, 0.5), (0.6, 0.2), (d, 0.003)]
    snarl = voice(d, [(0, f), (0.07, f * 1.8), (0.35, f * 1.25), (d, f * 0.4)], [(0, "eh"), (0.1, "ae"), (0.45, "eh"), (d, "uh")], level, 0.78, 0.9, 1.0, 0.95, 0.35)
    chest = voice(d, [(0, f * 0.5), (0.1, f * 0.7), (d, f * 0.3)], [(0, "uh"), (d, "oh")], level, 0.66, 1.0, 0.8, 0.9, 0.2)
    return mix((0, snarl, 1), (0.01, chest, 0.6), (0.58, body(1.25), 1.2), (0.60, scatter(0.4, 20, soil, 1.6), 0.45))


def rat_cry(d, pitch, vowels, level, throat=1.18, rough=0.68, breath=0.85, chaos=0.34):
    """A man-sized rat person's voice: nasal, raspy rodent shriek with subtle throaty chest weight and rapid rodent tremor."""
    main = voice(d, pitch, vowels, level, throat, rough, breath, 0.92, chaos)
    # Rapid panicked rodent chitter-tremor on the shriek
    trem = 0.78 + 0.22 * np.sin(2 * np.pi * u(24, 34) * time(d))
    main = unit(main * trem)
    sub = voice(d, [(t, f * 0.50) for t, f in pitch], [(t, "er" if v in ("ee", "eh") else "uh") for t, v in vowels],
                level, throat * 0.88, min(1.0, rough + 0.14), breath * 0.55, 0.85, min(0.50, chaos + 0.10))
    rasp = unit(air(d, [(0, 2600), (d * 0.25, 4600), (d, 2100)], level, 0.70) * (0.5 + 0.5 * unit(band(noise(d), 32, 110))))
    return unit(mix((0, main, 1.0), (0, sub, 0.26), (0, rasp, 0.40)))


@sound("hurt-rat", "a rat is hurt: a hoarse, spitting snarl", 3)
def _(v):
    d = (0.50, 0.44, 0.58)[v]; f = (225, 250, 200)[v]; level = [(0, 0.04), (0.018, 1), (d * 0.3, 0.5), (d * 0.6, 0.18), (d, 0.003)]
    snarl = voice(d, [(0, f * 0.8), (0.05, f * 1.6), (d * 0.4, f * 1.2), (d, f * 0.7)], [(0, "eh"), (0.06, "ae"), (d, "er")], level, 1.05, 0.8, 1.6, 0.9, 0.3)
    spit = unit(band(noise(d), 1500, 5500) * curve(d, level) * (0.5 + 0.5 * unit(band(noise(d), 24, 60))))
    return mix((0, snarl, 1), (0, spit, 0.3), (0, thud(170, 80, 0.03), 0.4))


@sound("fall-rat", "a rat falls: squeaks that come slower and lower, then a small body", 2)
def _(v):
    top = (820, 730)[v]; parts = []; at = 0.0
    for i, d in enumerate((0.075, 0.07, 0.08, 0.10, 0.17)):
        f = top * (1.0, 1.08, 0.95, 0.82, 0.68)[i]; t = time(d); p = 2 * np.pi * np.cumsum(curve(d, [(0, f * 0.8), (d * 0.3, f * 1.12), (d, f * 0.62)]) * (1 + 0.05 * unit(band(noise(d), 40, 160)))) / SR
        squeak = unit((np.sin(p) + 0.45 * np.sin(2 * p) + 0.25 * np.sin(3 * p)) * (0.7 + 0.3 * unit(band(noise(d), 300, 1500)))) * curve(d, [(0, 0.02), (0.012, 1), (d * 0.6, 0.6), (d, 0.004)])
        parts.append((at, band(squeak, 350, 3200), (0.9, 1, 0.9, 0.7, 0.5)[i])); at += d + 0.018 * (i + 1)
    return room(mix(*parts, (at - 0.10, body(0.8, 0.0), 1.5), (at - 0.07, scatter(0.3, 14, soil, 1.6), 0.6)), 0.4, 0.12, 2800)


def hiss(d, level, rattle=44): return unit(air(d, [(0, 3800), (d * 0.3, 5600), (d, 3600)], level, 0.6) * (0.55 + 0.45 * np.sin(2 * np.pi * rattle * time(d))))


def lizard_breath(d, start, end):
    """A big reptile lets its breath go: air through a wet throat that flutters, hardly a voice."""
    level = [(0, 0.03), (0.025, 1), (d * 0.35, 0.55), (d * 0.7, 0.2), (d, 0.003)]
    air_out = unit(air(d, [(0, start), (d * 0.2, start * 1.3), (d, end)], level, 0.8) * (0.7 + 0.3 * unit(band(noise(d), 18, 60))))
    throat = unit(band(noise(d), 180, 900) * curve(d, level) * (0.35 + 0.65 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(curve(d, [(0, 46), (d, 26)])) / SR)) ** 2))
    return mix((0, air_out, 0.7), (0, throat, 1))


@sound("hurt-lizard", "a lizard is hurt: its breath bursts out in a rattling hiss", 3)
def _(v): return room(mix((0, lizard_breath((0.50, 0.42, 0.58)[v], (1900, 2200, 1700)[v], 1300), 1), (0, thud(150, 70, 0.04), 0.5)), 0.3, 0.09, 3200)


@sound("fall-lizard", "a lizard falls: a long rattling breath, the body, a heavy tail", 2)
def _(v): return room(mix((0, lizard_breath((0.85, 0.75)[v], (1800, 1600)[v], 700), 1), (0.50, body(1.15), 1.1), (0.76, thud(120, 58, 0.05), 0.6), (0.76, scatter(0.3, 14, soil, 1.5), 0.4)), 0.35, 0.10, 3000)


def chitter(d, rate, level):
    """Hard mouth parts rubbed together: dry clicks with no pitch of their own."""
    parts = []; r = curve(d, rate); t = 0.0
    while t < d: parts.append((t, burst(u(1300, 2200), u(3500, 6500), 0.0004, 0.0022), u(0.4, 1))); t += u(0.75, 1.25) / r[min(len(r) - 1, int(t * SR))]
    s = mix(*parts)[:size(d)]
    return unit(np.pad(s, (0, size(d) - len(s))) * curve(d, level))


def screech(d, f):
    """The dry shriek of something with no lips."""
    return voice(d, [(0, f), (d * 0.15, f * 1.5), (d * 0.5, f * 1.3), (d, f * 0.7)], [(0, "eh"), (d * 0.3, "ee"), (d, "eh")], [(0, 0.05), (0.02, 1), (d * 0.5, 0.6), (d, 0.003)], 1.35, 0.5, 1.2, 0.8, 0.35)


def shell(f=900): return unit(mix((0, crack(f, 5, 0.012), 1), (0.01, scatter(0.07, 8, lambda: burst(1500, 7000, 0.0004, 0.004), 1.5), 0.5)))


def rasp(d, rate, level, low=1700, high=6200):
    """Hard ridges drawn over each other, as a cricket or a beetle does it: noise in quick even strokes."""
    phase = np.cumsum(curve(d, rate)) / SR
    return unit(band(noise(d), low, high) * np.maximum(0, np.sin(2 * np.pi * phase)) ** 1.5 * curve(d, level))


def husk(weight=1.0):
    """A shell gives way."""
    return unit(mix((0, burst(250 / weight, 2600, 0.0006, 0.014), 1), (0, thud(210 / weight, 85 / weight, 0.03), 0.8), (0.005, scatter(0.09, 14, lambda: burst(u(500, 1500), u(2500, 6000), 0.0004, u(0.002, 0.006)), 1.6), 0.9)))


@sound("hurt-insect", "an insect is hurt: its shell cracks and it rasps", 3)
def _(v):
    d = (0.42, 0.36, 0.5)[v]; r = (78, 92, 66)[v]
    return room(mix((0, husk(), 1), (0.05, rasp(d, [(0, r * 0.8), (0.08, r * 1.3), (d, r * 0.7)], [(0, 0.03), (0.05, 1), (d * 0.6, 0.6), (d, 0.004)]), 0.7), (0.05, rasp(d, [(0, r * 0.4), (d, r * 0.33)], [(0, 0.03), (0.06, 1), (d, 0.004)], 350, 1500), 0.55)), 0.25, 0.08, 4500)


@sound("fall-insect", "an insect falls: its shell breaks, the rasping runs down, the legs still tick", 2)
def _(v):
    r = (74, 60)[v]
    return room(mix((0, husk(1.3), 1), (0.05, rasp(0.8, [(0, r * 1.3), (0.8, r * 0.22)], [(0, 0.05), (0.05, 1), (0.5, 0.5), (0.8, 0.004)]), 0.6), (0.05, rasp(0.7, [(0, r * 0.5), (0.7, r * 0.15)], [(0, 0.05), (0.05, 1), (0.7, 0.004)], 300, 1400), 0.6),
                    (0.48, body(0.9), 0.9), (0.48, husk(1.4), 0.8), *[(0.72 + 0.09 * i + u(0, 0.03), burst(1400, 5500, 0.0004, 0.003), 0.28 * 0.75 ** i) for i in range(5)]), 0.3, 0.09, 4000)


@sound("hurt-monster", "a troll or other large monster is hurt", 2)
def _(v):
    d = 0.95; f = around((92, 78)[v])
    a = voice(d, [(0, f), (0.15, f * 1.7), (0.5, f * 1.4), (d, f * 0.8)], [(0, "oh"), (0.15, "ah"), (0.6, "ah"), (d, "oh")], [(0, 0.05), (0.07, 1), (0.5, 0.75), (d, 0.004)], 0.66, 0.5, 0.8, 0.9, 0.5)
    b = voice(d, [(0, f * 1.5), (0.15, f * 2.6), (d, f * 1.2)], [(0, "uh"), (0.2, "ah"), (d, "oh")], [(0, 0.05), (0.09, 1), (0.5, 0.6), (d, 0.004)], 0.74, 0.6, 0.9, 0.9, 0.5)
    return room(mix((0, a, 1), (0.01, b, 0.7)), 0.8, 0.18, 2500)


@sound("fall-monster", "a troll or other large monster falls", 2)
def _(v):
    d = 1.5; f = around((95, 82)[v])
    a = voice(d, [(0, f), (0.18, f * 1.8), (0.7, f * 1.4), (d, f * 0.6)], [(0, "oh"), (0.2, "ah"), (0.9, "ah"), (d, "oo")], [(0, 0.05), (0.08, 1), (0.8, 0.7), (d, 0.004)], 0.64, 0.5, 0.8, 0.9, 0.5)
    b = voice(d, [(0, f * 1.6), (0.18, f * 2.8), (d, f)], [(0, "uh"), (0.2, "ah"), (d, "oh")], [(0, 0.05), (0.1, 1), (0.7, 0.5), (d, 0.004)], 0.72, 0.6, 1.0, 0.9, 0.5)
    return room(mix((0, a, 1), (0.02, b, 0.65), (1.42, thud(95, 38, 0.20, 0.05), 1.2), (1.42, burst(70, 900, 0.003, 0.07), 0.9), (1.47, scatter(0.5, 34, soil, 1.6), 0.4), (1.66, thud(80, 45, 0.08), 0.5)), 0.8, 0.16, 2200)


@sound("hurt-undead", "an undead fighter is hurt: dry bones knock and rasp", 3)
def _(v):
    # Dry calcified rib/joint knocks + brittle hollow marrow/ribcage rasp (zero living voice)
    knocks = (
        [(0.00, 980, 1.15), (0.036, 1520, 0.90), (0.092, 860, 0.76)],
        [(0.00, 840, 1.14), (0.050, 1320, 0.94), (0.082, 1880, 0.72), (0.142, 1080, 0.56)],
        [(0.00, 1200, 1.10), (0.028, 760, 1.04), (0.106, 1620, 0.78)],
    )[v]
    rd = (0.30, 0.35, 0.28)[v]
    # Dry hollow bone-grating rasp
    grate = unit(air(rd, [(0, 900), (rd * 0.30, around(2100)), (rd, 1050)],
                     [(0, 0.04), (0.03, 1.0), (rd * 0.58, 0.72), (rd, 0.005)], 0.65)
                 * (0.40 + 0.60 * unit(band(noise(rd), 32, 118))))
    dust = unit(band(noise(rd), 1700, 4600, 2) * fade(rd, 0.015, rd * 0.32) * (0.55 + 0.45 * unit(band(noise(rd), 20, 80))))
    parts = [(at, bone_click(around(f, 0.05), u(0.0034, 0.0056)), lv) for at, f, lv in knocks]
    parts += [(0.012, grate, 1.02), (0.018, dust, 0.42), (0.0, burst(260, 1400, 0.0005, 0.010), 0.52)]
    return trim_fade(room(warm(mix(*parts), 1.85), 0.24, 0.09, 3800), 0.44, 0.06)


@sound("fall-undead", "a skeleton comes apart and settles in a heap", 2)
def _(v):
    # Dry spine/pelvis uncouples, then a skeleton tumbles apart into a loose dry heap
    d = (1.02, 0.94)[v]
    parts = [
        (0.00, bone_lock(760 if v == 0 else 860), 1.08),
        (0.015, air(0.26, [(0, 1600), (0.26, 720)], [(0, 0.08), (0.04, 1.0), (0.26, 0.008)], 0.68), 0.52),
        (0.06, thud(125, 62, 0.045, 0.018), 0.46),
    ]
    # Main cascade of heavy ribs/femurs/skull tumbling down, then light bones bouncing and settling
    n_bones = 24 if v == 0 else 21
    for i in range(n_bones):
        frac = i / float(n_bones)
        at = 0.07 + (frac ** 1.38) * (d - 0.22) + u(-0.012, 0.012)
        f = u(680, 1300) if i < 6 else u(1050, 2600)
        ring = u(0.0038, 0.0062) if i < 6 else u(0.0022, 0.0042)
        lvl = (1.05 - 0.62 * frac) * u(0.55, 1.0)
        parts.append((max(0.05, at), bone_click(f, ring), lvl))
    # Final small bone / jawbone settling clack in the dust
    parts.append((d - 0.16, bone_click(u(1250, 1850), 0.0032), 0.50))
    parts.append((d - 0.11, bone_click(u(1650, 2250), 0.0024), 0.30))
    parts.append((0.12, scatter(0.68, 24, soil, 1.5), 0.44))
    return trim_fade(room(warm(mix(*parts), 1.60), 0.30, 0.10, 4000), d + 0.05, 0.10)


@sound("hurt-vampire", "a vampire is hurt: a snarling hiss through teeth", 3)
def _(v):
    d = (0.80, 0.70, 0.90)[v]; f = (128, 142, 114)[v]
    shape = [(0, 0.03), (0.04, 1), (d * 0.35, 0.5), (d * 0.7, 0.14), (d, 0.003)]
    hissing = unit(shaped(noise(d), lambda t, fr: sum(a * np.exp(-0.5 * (np.log2(fr / c) / 0.5) ** 2) for c, a in ((1700, 0.8), (3400, 1)))) * curve(d, shape))
    growl = voice(d, [(0, f), (0.10, f * 1.5), (d, f * 0.7)], [(0, "eh"), (0.15, "ah"), (d, "er")], shape, 0.95, 0.6, 1.0, 0.85, 0.12)
    return mix((0, growl, 1), (0.02, hissing, 0.55))


@sound("fall-vampire", "a vampire falls: a snarl, then only ash", 2)
def _(v):
    f = (125, 108)[v]; d = 0.45
    snarl = voice(d, [(0, f), (0.07, f * 1.5), (d, f * 0.6)], [(0, "eh"), (0.1, "ah"), (d, "uh")], [(0, 0.04), (0.03, 1), (0.25, 0.6), (d, 0.004)], 0.98, 0.7, 0.8, 0.9, 0.15)
    ash = unit(shaped(noise(1.0), lambda t, fr: np.exp(-0.5 * (np.log2(fr / (2800 * np.exp(-t / 0.7))) / 0.9) ** 2)) * curve(1.0, [(0, 0.02), (0.12, 1), (0.5, 0.3), (1.0, 0.003)]))
    return room(mix((0, snarl, 1), (0.28, burst(100, 700, 0.01, 0.06), 0.7), (0.26, ash, 0.6), (0.4, scatter(0.6, 40, lambda: burst(1800, 6000, 0.0006, 0.003), 1.5), 0.22)), 0.7, 0.2, 3200)


@sound("hurt-giant", "a giant is hurt: a very deep, slow grunt from a huge chest", 3)
def _(v):
    # Massive, slow chest grunt strictly within 0.2..0.6 s (0.48..0.58 s)
    d, f0, pk, end_k, vow = (
        (0.50, 56, 1.24, 0.72, [(0, "oh"), (0.14, "uh"), (0.50, "oh")]),
        (0.54, 50, 1.28, 0.68, [(0, "uh"), (0.16, "oh"), (0.54, "oo")]),
        (0.46, 62, 1.20, 0.74, [(0, "oh"), (0.12, "ah"), (0.46, "uh")]),
    )[v]
    f = around(f0, 0.04)
    grunt_v = voice(d, [(0, f * 0.92), (0.09, f * pk), (d * 0.55, f * (pk - 0.12)), (d, f * end_k)],
                    vow, [(0, 0.03), (0.06, 1.0), (d * 0.52, 0.80), (d * 0.82, 0.28), (d, 0.003)],
                    0.54, 0.55, 0.52, 0.88, 0.26)
    # Huge chest sub-cavity weight
    chest = unit(tone(d, [(0, f * 0.95), (0.09, f * pk), (d, f * end_k)],
                      [(0, 0.03), (0.07, 1.0), (d * 0.58, 0.72), (d, 0.004)], (1.0, 0.45, 0.18)))
    breath = air(d, [(0, 280), (0.12, 540), (d, 220)], [(0, 0.04), (0.08, 1.0), (d, 0.005)], 0.85)
    raw = mix((0.0, grunt_v, 1.15), (0.0, chest, 0.52), (0.0, breath, 0.22))
    return trim_fade(room(warm(raw, 1.72), 0.34, 0.12, 1800), 0.58, 0.07)


@sound("fall-giant", "a giant falls: a long groan, then the ground shakes", 2)
def _(v):
    f = (62, 54)[v]; d = 0.95
    groan = voice(d, [(0, f), (0.12, f * 1.6), (0.5, f * 1.3), (d, f * 0.8)], [(0, "oh"), (0.2, "ah"), (0.6, "ah"), (d, "oh")], [(0, 0.03), (0.08, 1), (0.6, 0.7), (d, 0.004)], 0.66, 0.45, 0.5, 0.9, 0.12)
    return room(mix((0, groan, 1), (0.85, thud(120, 32, 0.28, 0.05), 1.5), (0.85, burst(60, 1100, 0.003, 0.09), 1.1), (0.88, scatter(0.7, 50, soil, 1.7), 0.5), (0.88, scatter(0.6, 12, pebble, 1.7), 0.2), (1.12, thud(80, 36, 0.12), 0.5)), 0.8, 0.16, 1900)


@sound("hurt-mushroom", "a mushroom fighter is hurt: a soft, damp puff with a small surprised voice", 3)
def _(v):
    # Soft damp spongy puff (gentle airy squeeze, NO hard pop!) + small hollow surprised woodland voice
    d = (0.35, 0.39, 0.31)[v]
    f0 = around((315, 355, 285)[v], 0.05)
    # Soft damp pneumatic spore-puff (gentle attack, muffled mossy air)
    puff = mix(
        (0.00, air(d, [(0, 320), (0.065, around(1280)), (0.18, 760), (d, 340)],
                   [(0, 0.02), (0.042, 1.0), (d * 0.55, 0.48), (d, 0.005)], 0.82), 1.05),
        (0.005, unit(band(noise(0.16), 190, 920, 2) * fade(0.16, 0.014, 0.042)), 0.72),
        (0.006, thud(145, 76, 0.042, 0.022), 0.42),
    )
    # Small soft breathy hollow voice ("oh!" / "uh!" — surprised rising-falling inflection)
    vd = (0.25, 0.28, 0.22)[v]
    vow = ([(0, "oo"), (0.05, "oh"), (vd, "uh")], [(0, "uh"), (0.06, "oh"), (vd, "oo")], [(0, "oh"), (0.05, "uh"), (vd, "oo")])[v]
    small_v = voice(vd, [(0, f0 * 0.86), (0.05, f0 * 1.28), (vd * 0.55, f0 * 1.10), (vd, f0 * 0.78)],
                    vow, [(0, 0.03), (0.032, 1.0), (vd * 0.55, 0.62), (vd, 0.004)],
                    1.28, 0.05, 0.80, 0.34, 0.02)
    raw = mix((0.0, unit(puff), 1.02), (0.022, small_v, 1.12))
    return trim_fade(room(warm(band(raw, 85, 4000, 2), 1.48), 0.28, 0.12, 2700), 0.44, 0.08)


@sound("fall-mushroom", "a mushroom fighter falls: something spongy sinks down and lets out a cloud", 2)
def _(v):
    d = (1.04, 0.96)[v]
    # Soft spongy sink / deflation (muffled damp squelch-sink + gentle hollow fading sigh)
    sd = 0.48
    sink_fc = curve(sd, [(0, 210 if v == 0 else 185), (0.16, 140), (0.34, 96), (sd, 68)])
    sink_cav = unit(np.sin(2 * np.pi * np.cumsum(sink_fc) / SR) * curve(sd, [(0, 0.02), (0.06, 1.0), (0.28, 0.55), (sd, 0.005)]))
    sponge = unit(band(noise(sd), 150, 920, 2) * curve(sd, [(0, 0.03), (0.07, 1.0), (0.30, 0.60), (sd, 0.005)])
                  * (0.52 + 0.48 * unit(band(noise(sd), 12, 46))))
    sigh = voice(0.36, [(0, around(285)), (0.09, 245), (0.36, 155)], [(0, "oo"), (0.14, "uh"), (0.36, "oo")],
                 [(0, 0.02), (0.05, 1.0), (0.22, 0.48), (0.36, 0.004)], 1.26, 0.05, 1.05, 0.28, 0.02)
    pops = mix((0.08, cap_pop(220, 0.075), 0.56), (0.20, cap_pop(265, 0.068), 0.48))
    # Wide soft spore cloud sighing out and settling
    cd = d - 0.12
    cloud = air(cd, [(0, 520), (0.18, 1750), (cd * 0.58, 980), (cd, 360)],
                [(0, 0.015), (0.16, 1.0), (cd * 0.52, 0.68), (cd, 0.004)], 0.86)
    mist = unit(band(noise(cd), 1500, 4000, 2) * curve(cd, [(0, 0.01), (0.20, 0.85), (cd * 0.55, 0.48), (cd, 0.004)])
                * (0.65 + 0.35 * unit(band(noise(cd), 8, 34))))
    raw = mix((0.0, sink_cav, 0.84), (0.0, sponge, 0.96), (0.01, sigh, 0.62), (0.0, pops, 0.58), (0.10, cloud, 1.12), (0.16, mist, 0.40))
    return trim_fade(room(warm(raw, 1.50), 0.34, 0.14, 2800), d + 0.05, 0.14)


def spring_twang(f0=235, dur=0.19):
    """A taut coiled steel clock-spring twang: short, dry, metallic tension snap (never a cartoon boing)."""
    t = time(dur)
    wob = 1.0 + 0.016 * np.exp(-t / 0.035) * np.sin(2 * np.pi * u(32, 46) * t)
    ph = 2 * np.pi * np.cumsum(f0 * wob) / SR
    s = (0.75 * np.sin(ph) * np.exp(-t / (dur * 0.38))
         + 1.00 * np.sin(ph * 2.13 + 0.4) * np.exp(-t / (dur * 0.32))
         + 0.78 * np.sin(ph * 3.41 + 1.1) * np.exp(-t / (dur * 0.24))
         + 0.55 * np.sin(ph * 5.02 + 2.0) * np.exp(-t / (dur * 0.17))
         + 0.32 * np.sin(ph * 6.85) * np.exp(-t / (dur * 0.11)))
    ping = burst(1200, 6200, 0.0002, 0.004)
    return unit(mix((0, s * fade(dur, 0.0006, dur * 0.38), 1.0), (0, ping, 0.48)))


@sound("hurt-clockwork", "a clockwork soldier is hurt: tin rings, a spring twangs, a cog skips", 3)
def _(v):
    # Hollow tin shell rings + taut coiled steel spring twangs + brass cog skips teeth
    tin_f = around((1020, 1220, 880)[v], 0.05)
    tin = band(metal(tin_f, u(0.10, 0.15), 14, 0.85), 420, 4800, 2)
    dent = mix((0, thud(280, 130, 0.026, 0.010), 0.78), (0, burst(1400, 7200, 0.0002, 0.006), 0.85))
    twang = spring_twang(around((230, 275, 198)[v], 0.05), (0.20, 0.17, 0.22)[v])
    skips = (
        [(0.022, 1780, 0.98), (0.048, 2150, 0.86), (0.080, 1620, 0.68)],
        [(0.008, 1980, 1.02), (0.032, 1520, 0.90), (0.066, 2240, 0.74), (0.098, 1800, 0.54)],
        [(0.028, 1640, 0.96), (0.060, 2080, 0.82), (0.090, 1480, 0.62)],
    )[v]
    cogs = mix(*[(at, ratchet_click(around(f, 0.04), 0.98), lv) for at, f, lv in skips])
    raw = mix((0.0, dent, 0.82), (0.0, tin, (1.10, 0.96, 1.15)[v]), ((0.015, 0.026, 0.010)[v], twang, (0.80, 0.88, 0.78)[v]), (0.0, cogs, 1.04))
    return trim_fade(room(warm(raw, 1.85), 0.26, 0.11, 4600), 0.44, 0.07)


@sound("fall-clockwork", "a clockwork soldier falls: the mainspring runs out and small parts scatter", 2)
def _(v):
    d = (1.08, 1.00)[v]
    # Stage 1 (0.00..0.46 s): coiled mainspring runs out rapidly — fast mechanical ratchet burst + steel coil chatter (NO synth slide!)
    uncoil_t = 0.0
    uncoil_events = []
    while uncoil_t < 0.44:
        prog = uncoil_t / 0.44
        rate = 72.0 * (0.18 ** prog)  # fast spin-down 72 Hz -> 13 Hz
        f = 2200 - 850 * prog + u(-80, 80)
        uncoil_events.append((uncoil_t, ratchet_click(f, 0.70 + 0.40 * prog), (1.08 - 0.36 * prog) * u(0.75, 1.0)))
        uncoil_t += (1.0 / rate) * u(0.85, 1.15)
    # Metallic brass housing whirr/rattle as gears freewheel (noise-driven mechanical buzz, zero cartoon pitch glide)
    sd = 0.44
    t = time(sd)
    pulse_rate = curve(sd, [(0, 68), (0.22, 34), (sd, 12)])
    ph = 2 * np.pi * np.cumsum(pulse_rate) / SR
    coil_chatter = unit(band(noise(sd), 750, 3800, 2) * (0.42 + 0.58 * np.maximum(0, np.sin(ph)) ** 2)
                        * curve(sd, [(0, 0.25), (0.02, 1.0), (0.24, 0.62), (sd, 0.01)]))
    coil_snap = spring_twang(245 if v == 0 else 210, 0.18)
    # Stage 2 (0.34..1.05 s): hollow tin chassis hits earth, small brass cogs/pins/screws scatter and bounce
    chassis = mix(
        (0.00, thud(162, 68, 0.052, 0.018), 0.98),
        (0.00, band(metal(around(760), 0.12, 14), 360, 4200, 2), 1.02),
        (0.005, burst(420, 4200, 0.0005, 0.018), 0.74),
    )
    def small_part():
        f = u(1650, 4600)
        return struck([(f, 1.0, u(0.020, 0.054)), (f * u(1.62, 1.88), 0.74, u(0.012, 0.034)), (f * u(2.55, 2.95), 0.42, u(0.008, 0.020))], 0.15, 0.0002)

    scatter_parts = []
    for k in range(20):
        frac = k / 20.0
        at = 0.36 + (frac ** 1.30) * (d - 0.44) + u(-0.014, 0.014)
        scatter_parts.append((max(0.34, at), small_part(), (0.98 - 0.56 * frac) * u(0.55, 1.0)))
    raw = mix((0.0, mix(*uncoil_events), 1.18), (0.0, coil_chatter, 0.72), (0.0, coil_snap, 0.65),
              (0.34, unit(chassis), 1.08), (0.0, mix(*scatter_parts), 0.96))
    return trim_fade(room(warm(raw, 1.72), 0.30, 0.11, 4800), d + 0.05, 0.10)


def bird_wing(scale=1.0, light=False):
    """One feathered wing beat (crisp downstroke air + feather rustle)."""
    d = (0.13 if light else 0.17) * scale
    down = air(d, [(0, (240 if light else 175) / scale), (d * 0.34, (640 if light else 520) / scale), (d, 210 / scale)],
               [(0, 0.02), (d * 0.28, 1.0), (d * 0.60, 0.38), (d, 0.005)], 0.68)
    feathers = unit(air(d * 0.80, [(0, 1200), (d * 0.26, 3200), (d * 0.80, 1100)],
                        [(0, 0.02), (d * 0.24, 1.0), (d * 0.58, 0.36), (d * 0.80, 0.006)], 0.58)
                    * (0.50 + 0.50 * unit(band(noise(d * 0.80), 28, 105))))
    thump = thud(140 / scale, 62 / scale, 0.026 * scale, 0.012)
    return unit(mix((0.0, down, 1.0), (0.008, feathers, 1.08 if light else 0.92), (0.012, thump, 0.24 if light else 0.52)))


def bird_squawk(d, f_start, f_peak, f_end, grit=0.45):
    """Authentic corvid/raptor rough syrinx squawk: harsh pulse-train through a single narrow beak resonance (NOT human vowel formants)."""
    t = time(d)
    # Harsh crow/hawk syrinx fundamental (320-480 Hz) whose strong harmonics excite the narrow beak cavity (1.2-2.2 kHz)!
    f_raw = curve(d, [(0, f_start), (0.028, f_peak), (d * 0.55, f_peak * 0.92), (d, f_end)])
    f_jit = f_raw * (1.0 + 0.045 * grit * unit(band(noise(d), 45, 130)))
    ph = 2 * np.pi * np.cumsum(f_jit) / SR
    # Sharp glottal/syrinx pulse harmonics + rough 65-95 Hz rattle modulation (classic corvid "KAAW!")
    syrinx = sum(np.sin(ph * h + h * 0.4) / (h ** 0.35) for h in range(1, 10))
    rattle = 0.55 + 0.45 * np.sin(2 * np.pi * u(62, 88) * t + 1.2 * unit(band(noise(d), 10, 35)))
    rasp = unit(band(noise(d), 1000, 3800, 2)) * 0.32
    src = unit(syrinx * rattle) + rasp
    # Narrow avian beak/trachea resonance sweeping slightly with pitch (1350..2150 Hz) + secondary ridge ~3100 Hz
    fc = curve(d, [(0, f_start * 3.4), (0.032, f_peak * 3.8), (d, f_end * 3.1)])
    beak = shaped(src, lambda sec, fr: (
        1.0 / np.sqrt((1 - (fr / fc[min(len(fc) - 1, int(sec * SR))]) ** 2) ** 2 + (fr / (fc[min(len(fc) - 1, int(sec * SR))] * 3.2)) ** 2)
        + 0.35 / np.sqrt((1 - (fr / (fc[min(len(fc) - 1, int(sec * SR))] * 1.72)) ** 2) ** 2 + (fr / (fc[min(len(fc) - 1, int(sec * SR))] * 4.2)) ** 2)
    ) / np.sqrt(1 + (fr / 3900) ** 4))
    env = curve(d, [(0, 0.04), (0.016, 1.0), (d * 0.58, 0.78), (d, 0.004)])
    return unit(band(beak * env, 480, 4100, 2))


def caw(d, f, level):
    """A raven's throat: rough air driven through a short, hard beak."""
    p = 2 * np.pi * np.cumsum(curve(d, f) * (1 + 0.04 * unit(band(noise(d), 30, 110)))) / SR
    s = sum(np.sin(p * k + u(0, 6)) for k in range(1, 26)) * (0.4 + 0.6 * np.maximum(0, np.sin(p / 3))) + 9 * unit(band(noise(d), 900, 7000))
    s = shaped(unit(s), lambda t, fr: sum(a / (1 + ((fr - c) / w) ** 2) for c, w, a in ((1650, 200, 1), (2750, 300, 0.9), (4300, 500, 0.5))) + 0.02)
    return unit(np.tanh(2.5 * unit(s)) * curve(d, level))


def breath_out(d, centre, level=1.0):
    """One breath through an open mouth."""
    return unit(air(d, [(0, centre), (d * 0.4, centre * 1.25), (d, centre * 0.8)], [(0, 0.01), (d * 0.3, 1), (d * 0.6, 0.5), (d, 0.004)], 0.75)) * level


@sound("hurt-bird", "a bird fighter is hurt: two hoarse croaks with a wing beat", 3)
def _(v):
    f = (215, 240, 190)[v]; k = lambda d, m: caw(d, [(0, f * m * 0.9), (0.04, f * m * 1.12), (d, f * m * 0.8)], [(0, 0.03), (0.03, 1), (d * 0.6, 0.6), (d, 0.003)])
    return room(mix((0, k(0.22, 1.08), 1), (0.19, k(0.34, 0.95), 0.85), (0.08, bird_wing(1.5), 0.6), (0.28, bird_wing(1.3), 0.45)), 0.5, 0.15, 4200)


@sound("fall-bird", "a bird fighter falls: a croak, a few wild beats, a light body", 2)
def _(v):
    f = (240, 205)[v]
    return room(mix((0, caw(0.42, [(0, f * 0.9), (0.05, f * 1.15), (0.42, f * 0.6)], [(0, 0.03), (0.025, 1), (0.25, 0.6), (0.42, 0.004)]), 1), *[(0.22 + t, bird_wing(1.2 - 0.1 * i), 0.55 - 0.1 * i) for i, t in enumerate((0, 0.13, 0.27))], (0.66, body(0.85), 1)), 0.35, 0.10, 3500)


@sound("hurt-tidefolk", "a tidefolk fighter is hurt: a hoarse cry, water thrown up", 3)
def _(v):
    d = (0.48, 0.42, 0.55)[v]; f = (176, 196, 158)[v]
    cry = voice(d, [(0, f * 0.95), (0.07, f * 1.4), (d * 0.4, f * 1.2), (d, f * 0.7)], [(0, "uh"), (0.08, "ah"), (d, "oh")], [(0, 0.04), (0.025, 1), (d * 0.4, 0.55), (d, 0.003)], 0.90, 0.5, 0.7, 0.9, 0.12)
    return room(mix((0, burst(150, 1500, 0.002, 0.03), 0.6), (0.02, band(cry, 90, 2600), 0.9), (0, splash(0.6, 1.3), 0.6)), 0.4, 0.12, 2800)


@sound("fall-tidefolk", "a tidefolk fighter falls into shallow water", 2)
def _(v):
    gasp = air(0.30, [(0, 700), (0.08, 1300), (0.30, 500)], [(0, 0.03), (0.06, 1), (0.30, 0.01)], 0.6)
    return room(mix((0, gasp, 0.4), (0.18, thud(115, 42, 0.12), 1.1), (0.18, burst(120, 2200, 0.002, 0.05), 1), (0.19, splash(1.2, 1.8), 1), (0.42, splash(0.7, 1.2), 0.45), (0.8, scatter(0.5, 8, lambda: bubble(180, 520), 1.2), 0.25)), 0.5, 0.14, 3200)


@sound("engine-breaks", "a siege engine falls apart", 2)
def _(v):
    return room(mix((0, crack(around(260), 9, 0.05), 1), (0, thud(140, 62, 0.07), 0.8), (0.10, creak(0.40, [(0, 45), (0.40, 150)], 380), 0.4), (0.48, crack(210, 10, 0.07), 1), (0.52, wood(130, 0.06), 0.9), (0.55, metal(around(760), 0.10, 12), 0.25),
                    (0.60, scatter(0.75, 24, lambda: wood(u(180, 620), u(0.012, 0.03)), 1.6), 0.7), (0.66, thud(105, 48, 0.09), 0.8), (0.9, scatter(0.5, 5, lambda: metal(u(1400, 2400), 0.03, 7), 1.5), 0.12)), 0.5, 0.12)


# Magic and abilities

@sound("heal", "wounds close", 1)
def _(v):
    glow = tone(1.6, 293.7, [(0, 0.005), (0.6, 1), (1.6, 0.005)], (1, 0.3, 0.12)) + tone(1.6, 440.4, [(0, 0.005), (0.7, 0.8), (1.6, 0.005)], (1, 0.25))
    return room(mix((0, unit(glow), 0.4), (0, air(1.4, [(0, 900), (1.4, 3400)], [(0, 0.01), (0.7, 1), (1.4, 0.01)], 0.5), 0.12), (0.10, shine(1.9, (587.3, 740.0, 880.0, 1174.7, 1480.0), 0.45, 0.11, 3.01), 0.8)), 1.4, 0.35, 6000)


@sound("ward-up", "a shield of magic closes round a squad", 1)
def _(v):
    d = 1.3; t = time(d)
    glass = unit(sum(np.sin(2 * np.pi * f * u(0.997, 1.003) * t + u(0, 6)) for f in (293.7, 440, 587.3, 880, 1174.7, 1760) for _ in range(3)) * curve(d, [(0, 0.01), (0.4, 1), (0.6, 0.6), (d, 0.004)]))
    return room(mix((0, glass, 0.6), (0, air(0.5, [(0, 600), (0.42, 2800), (0.5, 2800)], [(0, 0.01), (0.40, 1), (0.5, 0.01)], 0.8), 0.35), (0.40, shine(1.2, (880, 1318.5, 1760), 0.35, 0.03, 3.01), 0.7), (0.40, thud(150, 80, 0.10), 0.7)), 1.0, 0.3)


@sound("ward-breaks", "a shield of magic shatters", 1)
def _(v):
    def shard():
        f = u(2200, 7000); return struck([(f * k * u(0.97, 1.03), a, u(0.010, 0.035) / k ** 0.5) for k, a in ((1, 1), (1.38, 0.9), (1.93, 0.7), (2.61, 0.5))])
    return room(mix((0, burst(1500, 11000, 0.0004, 0.030), 1.2), (0, thud(170, 75, 0.05), 0.6), (0.004, scatter(0.10, 40, shard, 1.3), 1), (0.08, scatter(0.8, 60, shard, 1.7), 0.8), (0.03, scatter(0.5, 40, lambda: burst(2500, 9000, 0.0004, 0.005), 1.5), 0.5)), 0.6, 0.15, 8000)


@sound("shell-cracks", "a shell, stone skin or heavy armour splits", 2)
def _(v):
    split = lambda k: mix((0, burst(220, 6000, 0.0003, 0.010), 1), (0, stone(300 * k), 0.8), (0.003, crack(520 * k, 5, 0.02), 0.6))
    return room(mix((0, thud(170, 62, 0.07), 1), (0, split(1), 1), (0.09, split(1.2), 0.45), (0.12, scatter(0.35, 7, lambda: stone(u(500, 1100)), 1.5), 0.4)), 0.35, 0.10, 3500)


@sound("blink", "a rider steps through the air and appears elsewhere", 1)
def _(v):
    suck = air(0.30, [(0, 700), (0.30, 3800)], [(0, 0.01), (0.28, 1), (0.30, 0.01)], 0.9)
    return room(mix((0, suck, 0.9), (0.30, burst(400, 5000, 0.001, 0.02), 0.8), (0.30, thud(140, 65, 0.07), 0.8), (0.32, air(0.35, [(0, 2600), (0.35, 700)], [(0, 0.05), (0.02, 1), (0.35, 0.004)], 0.9), 0.5), (0.31, shine(0.7, (1174.7, 1760, 2349.3), 0.14, 0.02, 3.01), 0.35)), 0.7, 0.25)


@sound("roots", "roots burst from the ground and hold", 1)
def _(v):
    return mix((0, burst(90, 900, 0.01, 0.08), 0.6), (0.02, scatter(0.9, 60, soil, 1.2), 0.6), (0.06, creak(0.95, [(0, 45), (0.5, 120), (0.95, 190)], 260), 1), (0.25, creak(0.70, [(0, 80), (0.70, 230)], 480), 0.6),
               *[(t, crack(u(380, 620), 5, 0.03), 0.6) for t in (0.18, 0.42, 0.61, 0.78)], (0.98, wood(150, 0.05), 0.8), (0.98, thud(130, 70, 0.05), 0.7))


@sound("war-cry", "a whole squad roars; no words", 2)
def _(v):
    # About ten human soldiers shouting raggedly together before a charge: clean crowd headroom, distinct voices, explosive barks & varied chants
    vowel_arcs = [
        lambda d: [(0, "eh"), (0.05, "ah"), (d * 0.72, "ah"), (d, "uh")],
        lambda d: [(0, "ae"), (0.07, "ah"), (d * 0.75, "ah"), (d, "oh")],
        lambda d: [(0, "ee"), (0.06, "ae"), (0.14, "ah"), (d * 0.75, "ah"), (d, "uh")],
        lambda d: [(0, "oh"), (0.08, "ah"), (d * 0.70, "ah"), (d, "uh")],
        lambda d: [(0, "er"), (0.06, "ah"), (d * 0.72, "ae"), (d, "uh")],
    ]
    # Captain initiates a clear first battle-shout, then 10 squadmates pile in raggedly over 0.08..0.52s
    starts = [0.00, 0.08, 0.13, 0.17, 0.21, 0.25, 0.30, 0.35, 0.40, 0.46, 0.52]
    pitches = [225, 285, 188, 250, 325, 168, 268, 210, 302, 196, 240]
    parts = []
    for i, (st, base_f) in enumerate(zip(starts, pitches)):
        st_j = max(0.0, st + (0.0 if i == 0 else u(-0.02, 0.025)))
        f = around(base_f * (1.04 if v else 0.97), 0.07)
        d = u(0.62, 1.08) if i > 0 else u(0.92, 1.15)
        throat = u(0.90, 1.11)
        rough = u(0.14, 0.34)
        breath = u(0.32, 0.52)
        chaos = u(0.03, 0.09)
        att = u(0.018, 0.040)
        pk = u(1.10, 1.28)
        end_k = u(0.58, 0.76)
        arc = [(0, f * u(0.86, 0.96)), (att * 1.9, f * pk), (d * u(0.42, 0.62), f * (pk - 0.07)), (d, f * end_k)]
        env = [(0, 0.04), (att, 1.0), (d * u(0.32, 0.52), u(0.75, 0.92)), (d * 0.76, u(0.32, 0.52)), (d, 0.003)]
        vow = vowel_arcs[(i + v * 2) % len(vowel_arcs)](d)
        shout = voice(d, arc, vow, env, throat, rough, breath, u(0.85, 0.95), chaos)
        # Sharp aspirated H / Y / R breath burst so each soldier starts like a crisp human shout
        onset = air(0.055, [(0, u(1000, 1900)), (0.055, u(1500, 2900))], [(0, 0.1), (0.012, 1.0), (0.055, 0.01)], 0.65)
        s = unit(mix((0, onset, 0.30), (0.006, shout, 1.0)))
        lvl = (1.0 if i == 0 else u(0.62, 0.90) if i < 5 else u(0.38, 0.68))
        parts.append((st_j, s, lvl))
        # Four soldiers throw sharp staccato battle-barks ("HAH!" / "YAH!") mixed through the wave
        if i in (1, 3, 6, 9):
            bd = u(0.20, 0.30)
            bark = voice(bd, [(0, f * 1.02), (0.035, f * 1.30), (bd, f * 0.74)], [(0, "eh"), (0.04, "ah"), (bd, "uh")],
                         [(0, 0.05), (0.015, 1), (bd * 0.45, 0.65), (bd, 0.004)], throat, rough + 0.08, breath + 0.08, 0.94, 0.09)
            bt = st_j + u(0.42, 0.66) if i in (1, 3) else max(0.03, st_j - u(0.08, 0.16))
            parts.append((bt, bark, lvl * 0.75))
    crowd = unit(mix(*parts))
    # Crisp human voice clarity in upper mids (1.2-4.2 kHz), light outdoor slapback (clean headroom via CLEAN list)
    crowd = unit(crowd + 0.28 * band(crowd, 1200, 4200))
    return room(crowd, 0.38, 0.08, 3600)


@sound("rally-horn", "a captain calls friends together", 1)
def _(v):
    d = 1.75; p = [(0, 143), (0.05, 146.8), (0.42, 146.8), (0.47, 220), (1.55, 220), (d, 214)]; l = [(0, 0.02), (0.05, 0.9), (0.38, 0.75), (0.44, 0.5), (0.52, 1), (1.4, 0.9), (d, 0.005)]
    return room(mix((0, brass(d, p, l, 0.42), 1), (0.012, brass(d, [(t, f * 1.004) for t, f in p], l, 0.36), 0.6)), 1.6, 0.3, 3000)


@sound("smoke", "a smoke pot bursts and hides a squad", 1)
def _(v):
    cloud = unit(band(noise(1.5), 110, 1100) * curve(1.5, [(0, 0.02), (0.08, 1), (0.4, 0.5), (1.5, 0.003)]) * (0.65 + 0.35 * unit(band(noise(1.5), 3, 11))))
    return mix((0, stone(620), 0.6), (0, scatter(0.12, 7, pebble, 1.4), 0.5), (0.01, thud(150, 60, 0.07), 1), (0.015, cloud, 0.85))


@sound("tunnel", "digging a tunnel", 1)
def _(v):
    # Three-act subterranean arc: gritty rapid burrowing DOWN into earth -> deep muffled underground rumble -> bursting UP out of earth
    def claw_dig(bright):
        d = u(0.13, 0.18)
        tear = unit(air(d, [(0, bright), (d, bright * 0.40)], [(0, 0.08), (0.02, 1), (d * 0.62, 0.52), (d, 0.01)], 0.85) * (0.45 + 0.55 * unit(band(noise(d), 28, 120))))
        grit = scatter(d, 22, soil, 1.35)
        body_thump = thud(u(112, 142), u(50, 66), 0.038)
        return unit(mix((0, body_thump, 0.62), (0.004, tear, 0.95), (0.010, grit, 1.0)))

    # Act 1 (0.00 - 0.62s): rapid gritty digging strokes descending in brightness as it burrows under
    burrow_strokes = [(0.00, 2100, 0.95), (0.095, 1750, 1.0), (0.195, 1380, 0.95), (0.305, 1020, 0.88), (0.425, 720, 0.80), (0.55, 480, 0.72)]
    dig_in = mix(*[(t, claw_dig(br), lv) for t, br, lv in burrow_strokes])
    # Progressively muffle Act 1 as the creature sinks below ground
    dig_in = unit(shaped(dig_in, lambda t, f: 1 / np.sqrt(1 + (f / max(240.0, 3600.0 * np.exp(-t / 0.26))) ** 4)))

    # Act 2 (0.45 - 1.15s): deep muffled subterranean churning rumble
    rd = 0.78
    churn = unit(band(noise(rd), 35, 200) * curve(rd, [(0, 0.05), (0.18, 0.90), (0.50, 0.80), (0.68, 1.0), (rd, 0.05)]) * (0.65 + 0.35 * unit(band(noise(rd), 4, 13))))
    muffled_shift = unit(band(scatter(0.65, 50, soil, 1.0), 45, 310))

    # Act 3 (1.06 - 1.85s): heaving up & bursting out of the soil with cascading dirt clods
    rise = unit(shaped(noise(0.24), lambda t, f: 1 / np.sqrt(1 + (f / (170 + 1900 * (t / 0.24) ** 2)) ** 4)) * curve(0.24, [(0, 0.1), (0.20, 1.0), (0.24, 0.2)]))
    erupt = mix(
        (0.00, thud(116, 40, 0.14, 0.04), 1.18),
        (0.00, burst(75, 2700, 0.007, 0.065), 1.12),
        (0.01, air(0.32, [(0, 320), (0.085, 1850), (0.32, 500)], [(0, 0.04), (0.065, 1.0), (0.19, 0.5), (0.32, 0.005)], 1.0), 0.92),
        (0.025, scatter(0.68, 110, soil, 1.75), 1.10),
        (0.055, scatter(0.55, 11, lambda: thud(u(110, 165), u(55, 80), 0.022), 1.6), 0.55),
        (0.095, scatter(0.60, 16, pebble, 1.8), 0.20),
    )
    return room(mix((0.0, dig_in, 1.0), (0.42, churn, 0.90), (0.48, muffled_shift, 0.48), (0.94, rise, 0.75), (1.12, unit(erupt), 1.22)), 0.36, 0.08, 2400)


@sound("leap", "a jump over something, and the landing", 1)
def _(v): return mix((0, burst(150, 1200, 0.002, 0.02), 0.5), (0.02, air(0.42, [(0, 350), (0.2, 1300), (0.42, 550)], [(0, 0.03), (0.18, 1), (0.42, 0.04)], 0.7), 0.7), (0.47, thud(125, 52, 0.06), 1.1), (0.47, burst(120, 900, 0.002, 0.022), 0.7), (0.49, scatter(0.2, 14, soil, 1.5), 0.4))


@sound("flood", "rain falls and water rises over the field", 1)
def _(v):
    wave = unit(band(noise(2.4), 90, 900) * curve(2.4, [(0, 0.01), (0.9, 1), (1.4, 0.6), (2.4, 0.003)]) * (0.6 + 0.4 * unit(band(noise(2.4), 2, 7))))
    foam = unit(band(noise(1.8), 700, 2600) * curve(1.8, [(0, 0.01), (0.6, 1), (1.8, 0.003)]) * (0.5 + 0.5 * unit(band(noise(1.8), 5, 20))))
    return mix((0, wave, 1), (0.5, foam, 0.3), (0.25, unit(scatter(1.9, 260, lambda: bubble(160, 700))), 0.9), (0.85, splash(0.9, 1.6), 0.5))


def bone_click(f=1450, ring=0.0042):
    """Dry calcified bone clacking against bone: ultra-short, brittle, unpitched ivory/calcium snap."""
    # Dense cluster of heavily damped inharmonic modes so it reads as dry bone, NEVER a pitched woodblock/marimba
    modes = [(f * k * u(0.90, 1.10), u(0.55, 1.0) / (k ** 0.35), ring * u(0.55, 1.15) / (k ** 0.45))
             for k in (0.58, 0.86, 1.0, 1.29, 1.63, 2.08, 2.67, 3.38)]
    body = struck(modes, ring * 7 + 0.008, 0.00014)
    snap = burst(max(800, f * 0.85), min(9800, f * 5.2), 0.00010, ring * 0.45)
    grit = burst(280, 1300, 0.0002, ring * 0.75)
    return unit(mix((0, snap, 1.15), (0, body, 0.82), (0, grit, 0.46)))


def bone_lock(f=980):
    """A dry bone joint snapping firmly into its socket: dry scrape, dull hollow seat, crisp calcium lock."""
    scrape = burst(1500, 6200, 0.0003, 0.0042)
    seat_modes = [(f * k * u(0.92, 1.08), u(0.5, 1.0) / (k ** 0.4), u(0.0035, 0.0068) / (k ** 0.4))
                  for k in (0.48, 0.76, 1.0, 1.42, 1.94, 2.75)]
    seat = struck(seat_modes, 0.045, 0.00016)
    seat_hit = burst(340, 2400, 0.0002, 0.0035)
    # Tight crisp locking click 10-16 ms later
    lock_snap = bone_click(f * u(1.55, 2.15), u(0.0028, 0.0044))
    return unit(mix((0.0, scrape, 0.48), (0.002, seat, 0.88), (0.002, seat_hit, 0.85), (u(0.011, 0.017), lock_snap, 1.25)))


def ratchet_click(f=1850, weight=1.0):
    """A hard steel pawl snapping over a brass clockwork tooth."""
    tooth = struck([(f * k * u(0.97, 1.03), a, u(0.003, 0.0075) * weight / (k ** 0.35))
                    for k, a in ((1.0, 1.0), (1.84, 0.88), (2.92, 0.68), (4.25, 0.42))], 0.055, 0.00014)
    tick = burst(1300, 9600, 0.00012, 0.0016 * weight)
    chassis = struck([(f * 0.34, 0.65, 0.008 * weight), (f * 0.57, 0.45, 0.006 * weight)], 0.05, 0.0002)
    return unit(mix((0, tick, 1.05), (0, tooth, 0.95), (0, chassis, 0.48)))


def cap_pop(f=220, dur=0.075):
    """A fleshy mushroom cap bursting open with a muffled hollow pop and a soft damp puff (no water-bloop)."""
    # Soft-attack downward cavity pop (like a puffball or swollen cork popping muffled under moss)
    fc = curve(dur, [(0, f * 1.18), (0.007, f * 0.92), (0.022, f * 0.56), (dur, f * 0.42)])
    pop = unit(np.sin(2 * np.pi * np.cumsum(fc) / SR) * fade(dur, u(0.0035, 0.0058), u(0.010, 0.018)))
    # Soft muffled pneumatic puff of spores bursting out
    puff = air(dur * 1.15, [(0, f * 1.8), (0.014, f * 4.2), (dur * 1.15, f * 1.4)],
               [(0, 0.05), (0.008, 1.0), (0.032, 0.45), (dur * 1.15, 0.006)], 0.72)
    # Subtle damp fleshy tear
    flesh_rip = unit(band(noise(dur), 190, 980) * fade(dur, 0.004, 0.016))
    return unit(mix((0, pop, 1.10), (0.003, puff, 0.82), (0.002, flesh_rip, 0.52)))


@sound("raise", "a gravekeeper raises a fallen squad: earth breaks, bones click into place", 1)
def _(v):
    # Stage 1 (0.00 - 0.50s): grave earth breaks open from below
    heave = mix(
        (0.00, thud(108, 42, 0.13, 0.040), 1.12),
        (0.00, burst(80, 1400, 0.006, 0.062), 0.96),
        (0.02, crack(290, 5, 0.032), 0.58),
        (0.03, scatter(0.42, 42, soil, 1.45), 0.92),
        (0.06, scatter(0.36, 10, pebble, 1.55), 0.34),
        (0.14, thud(124, 54, 0.075), 0.68),
        (0.15, burst(140, 1850, 0.003, 0.042), 0.78),
    )
    grave_air = air(0.45, [(0, 260), (0.14, 680), (0.45, 220)], [(0, 0.04), (0.10, 1.0), (0.45, 0.005)], 0.85)

    # Stage 2 (0.32 - 1.12s): dry brittle bones clatter up and click firmly into place
    rattle_times = (0.32, 0.355, 0.39, 0.42, 0.46, 0.495, 0.535, 0.58, 0.625, 0.67)
    rattle = [(at + u(-0.006, 0.006), bone_click(u(1050, 2400), u(0.0028, 0.0050)), u(0.48, 0.95)) for at in rattle_times]
    locks = [
        (0.56, bone_lock(880), 0.88),
        (0.72, bone_lock(1050), 1.02),
        (0.87, bone_lock(780), 1.12),
        (1.00, mix((0, bone_lock(960), 1.10), (0.020, bone_click(1850, 0.0035), 0.90)), 1.16),
    ]
    bones = mix(*rattle, *locks)

    full = mix((0.0, unit(heave), 1.08), (0.04, grave_air, 0.28), (0.0, unit(bones), 1.22))
    return trim_fade(room(warm(full, 1.50), 0.32, 0.10, 3800), 1.18, 0.12)


@sound("wind-up", "a keeper winds up a machine: a key turns, the ratchet clicks, the spring tightens", 1)
def _(v):
    tooth = lambda k: mix((0, struck([(f * k * u(0.98, 1.02), a, r) for f, a, r in ((1900, 1, 0.006), (3150, 0.8, 0.005), (4700, 0.5, 0.004))]), 0.8), (0, burst(1200, 7000, 0.0002, 0.003), 0.8), (0, wood(420 * k, 0.012), 0.8), (0.018, burst(900, 4000, 0.0003, 0.002), 0.3))
    # three turns of the hand, five teeth each, and the last teeth come slower
    at = [turn * 0.42 + i * g for turn, g in ((0, 0.052), (1, 0.058), (2, 0.068)) for i in range(5)]
    twist = [(turn * 0.42, creak(0.30, [(0, 60), (0.30, 95)], 700 + 90 * turn), 0.16) for turn in range(3)]
    return room(mix(*[(t, tooth(1 + 0.012 * i), 0.75 + 0.25 * (i % 5 == 0)) for i, t in enumerate(at)], *twist, (1.22, metal(620, 0.05, 9), 0.35), (1.22, wood(230, 0.03), 0.8)), 0.25, 0.10, 4500)


@sound("bloom", "spores burst over the ground: a soft wet puff and a hiss that settles", 1)
def _(v):
    # Stage 1 (0.00 - 0.30s): soft, muted, wet fleshy spore-sac puff (zero sharp spray-can attack)
    puff_body = mix(
        (0.00, cap_pop(195, 0.090), 1.24),
        (0.004, thud(118, 52, 0.068, 0.028), 0.76),
        (0.008, air(0.26, [(0, 280), (0.065, 980), (0.26, 360)], [(0, 0.04), (0.045, 1.0), (0.14, 0.52), (0.26, 0.01)], 0.92), 1.02),
        (0.015, unit(band(noise(0.20), 180, 1050) * fade(0.20, 0.012, 0.055) * (0.45 + 0.55 * unit(band(noise(0.20), 16, 62)))), 0.78),
        (0.052, cap_pop(270, 0.062), 0.72),
        (0.098, cap_pop(235, 0.060), 0.62),
        (0.142, cap_pop(315, 0.054), 0.48),
    )

    # Stage 2 (0.08 - 0.90s): soft dusty-damp spore hiss drifting outward and settling gently onto the ground
    hd = 0.82
    hiss_main = air(hd, [(0, 920), (0.14, 2450), (0.40, 1480), (0.66, 820), (hd, 400)],
                    [(0, 0.015), (0.11, 1.0), (0.36, 0.74), (0.64, 0.32), (hd, 0.004)], 0.78)
    # Delicate misty spore shimmer settling down (kept warm & soft, never harsh static)
    mist = unit(band(noise(hd), 1800, 4800) * curve(hd, [(0, 0.01), (0.12, 0.88), (0.36, 0.56), (0.66, 0.18), (hd, 0.003)])
                * (0.65 + 0.35 * unit(band(noise(hd), 10, 42))))
    settle_dust = scatter(0.68, 28, lambda: burst(u(480, 1200), u(1500, 3200), 0.003, u(0.006, 0.015)), 1.30)

    full = mix((0.0, unit(puff_body), 1.18), (0.06, hiss_main, 1.02), (0.09, mist, 0.38), (0.16, settle_dust, 0.24))
    return trim_fade(room(warm(full, 1.44), 0.30, 0.12, 3000), 0.92, 0.14)


# World

def collapse(d, pieces, deep):
    return [(0, thud(110, deep, 0.16, 0.05), 1), (0, crack(300, 8, 0.05), 0.4), (0.05, unit(band(noise(d), 45, 420) * curve(d, [(0, 0.05), (0.15, 1), (d * 0.6, 0.5), (d, 0.004)])), 0.8),
            (0.06, scatter(d * 0.85, pieces, lambda: mix((0, stone(u(220, 900)), 0.7), (0, thud(u(110, 200), u(55, 90), 0.03), 0.8)), 1.35), 1.1), (0.2, air(d, [(0, 1400), (d, 500)], [(0, 0.01), (0.3, 1), (d, 0.004)], 1.0), 0.22)]


@sound("wall-collapse", "a wall comes down", 1)
def _(v): return room(mix(*collapse(1.4, 46, 42)), 0.6, 0.12, 2200)


@sound("tower-collapse", "a tower comes down", 1)
def _(v): return room(mix((0, creak(0.55, [(0, 22), (0.55, 60)], 210), 0.5), (0.25, scatter(0.3, 6, pebble), 0.25), *[(0.5 + t, x, l) for t, x, l in collapse(2.2, 90, 34)], (1.25, thud(85, 30, 0.24, 0.05), 1.3), (1.27, burst(60, 700, 0.004, 0.09), 0.8)), 1.0, 0.18, 2000)


@sound("tree-falls", "a tree is cut down", 1)
def _(v):
    leaf = lambda: burst(u(500, 1200), u(2200, 4200), 0.012, u(0.015, 0.05))
    rush = unit(air(1.0, [(0, 500), (1.0, 1300)], [(0, 0.01), (0.9, 1), (1.0, 0.3)], 1.1))
    snap = lambda f: mix((0, crack(f, 8, 0.05), 1), (0, burst(250, 4500, 0.0004, 0.015), 0.8))
    return room(mix((0, snap(260), 0.8), (0.12, creak(1.05, [(0, 75), (0.6, 120), (1.05, 210)], 170, [(0, 0.3), (0.85, 1), (1.05, 0.05)]), 0.7), (0.45, snap(300), 0.7), (0.78, snap(240), 0.8), (0.40, rush, 0.6),
                    (1.38, thud(110, 45, 0.16, 0.05), 1.2), (1.38, burst(90, 1500, 0.002, 0.08), 1.1), (1.38, crack(230, 12, 0.10), 0.8), (1.36, scatter(0.9, 90, leaf, 1.7), 0.7)), 0.6, 0.12, 2500)


@sound("tree-burns", "trees or a building burn", 1)
def _(v):
    snap = lambda: mix((0, burst(u(700, 1500), u(3500, 7500), 0.0002, u(0.002, 0.006)), 1), (0, wood(u(260, 600), 0.012), 0.8))
    return room(mix((0, flame(2.2, [(0, 0.02), (0.35, 1), (1.4, 0.75), (2.2, 0.004)]), 1), (0, unit(band(noise(2.2), 45, 190) * curve(2.2, [(0, 0.02), (0.4, 1), (2.2, 0.004)]) * (0.6 + 0.4 * unit(band(noise(2.2), 3, 10)))), 0.8), (0.1, scatter(2.0, 34, snap, 1.0), 0.8),
                    (0.7, crack(420, 6, 0.04), 0.7), (1.35, crack(300, 7, 0.05), 0.8), (1.42, thud(110, 60, 0.06), 0.4)), 0.4, 0.08, 3500)


@sound("powder-explodes", "powder barrels explode", 2)
def _(v):
    # Biggest boom in the game: very short sharp crack (<=0.04s), massive hard low boom clearly bigger
    # than tower-collapse with both deep sub weight and muscular 150-600 Hz laptop-speaker punch,
    # rich rolling open-air thunder tail that stays clean & unclipped when two play 0.2s apart,
    # then small bits of wood and earth pattering down.
    t0 = (0.018, 0.026)[v]

    # Very short violent crack right at t=0 (oak barrel splitting + ignition snap, <=0.03s)
    start_crack = unit(mix(
        (0.000, burst(1200, 9600, 0.0002, 0.007), 1.00),
        (0.000, burst(320, 3400, 0.0003, 0.015), 0.92),
        (0.002, crack(around((390, 340)[v]), 6, 0.016), 0.95),
    ))

    # Colossal boom core: supersonic shock + earth-shaking sub-bass + muscular 150-600 Hz punch
    s1, s2 = ((0.009, 0.021), (0.012, 0.026))[v]
    sub_blast = unit(band(noise(0.55), 28, 130) * curve(0.55, [(0, 0.55), (0.004, 1.0), (0.148, 0.98), (0.186, 0.26), (0.30, 0.10), (0.55, 0.005)]))
    mid_punch = unit(band(noise(0.45), 155, 580) * curve(0.45, [(0, 0.55), (0.003, 1.0), (0.138, 0.95), (0.178, 0.22), (0.28, 0.07), (0.45, 0.004)]))
    hi_tear = unit(band(noise(0.24), 580, 2600) * curve(0.24, [(0, 0.48), (0.002, 1.0), (0.058, 0.64), (0.125, 0.14), (0.24, 0.004)]))
    bang_core = mix(
        # Shockwave impact
        (0.000, burst(800, 10500, 0.0002, 0.013), 0.95),
        (0.000, burst(160, 2600, 0.0004, 0.055), 1.32),
        (s1, burst(140, 1800, 0.0006, 0.048), 1.05),
        # Deep sub-bass boom (bigger & deeper than tower-collapse)
        (0.000, thud(around(106), around(26), 0.26, 0.062), 2.65),
        (s2, thud(around(76), around(24), 0.22, 0.052), 2.10),
        (0.000, sub_blast, 2.55),
        # Muscular 150-600 Hz chest punch (cuts through with huge weight on small laptop speakers)
        (0.000, thud(around(460), around(175), 0.105, 0.028), 1.48),
        (s1, thud(around(330), around(142), 0.130, 0.038), 1.38),
        (s2, thud(around(240), around(118), 0.140, 0.042), 1.15),
        (0.000, mid_punch, 1.92),
        (0.000, hi_tear, 0.92),
        # Heavy timber barrel rupture inside the blast
        (0.003, crack(around(260), 9, 0.038), 0.80),
    )
    # Dense saturated detonation core: massive 155ms blast wall, then smooth handoff before +0.20s overlap
    bang_sat = unit(np.tanh(4.6 * unit(bang_core)))
    bd = len(bang_sat) / SR
    bang_env = curve(bd, [(0, 1.0), (0.150, 1.0), (0.184, 0.16), (0.23, 0.09), (0.36, 0.032), (bd, 0.002)])
    bang = bang_sat * bang_env

    # Rolling open-air thunder tail: smooth, dense, billowing outdoor rumble (low crest factor so it sounds
    # huge & wide across open terrain while keeping 0.20s overlap headroom clean & unclipped)
    td = (2.15, 2.28)[v]
    roll_low = shaped(noise(td), lambda t, f: 1 / np.sqrt((1 + (30 / f) ** 4) * (1 + (f / (118 + 1350 * np.exp(-t / 0.24))) ** 4)))
    roll_mid = shaped(noise(td), lambda t, f: 1 / np.sqrt((1 + (145 / f) ** 4) * (1 + (f / (245 + 950 * np.exp(-t / 0.26))) ** 4)))
    roll_raw = unit(unit(roll_low) * 1.20 + unit(roll_mid) * 0.56)
    roll_dense = unit(np.tanh(2.3 * roll_raw))
    # Slow open-air terrain billows (irregular rolling swells like thunder echoing across hills)
    billow = 0.60 + 0.40 * unit(band(noise(td), 1.4, 5.8))
    roll_env = curve(td, [(0, 0.15), (0.08, 0.62), (0.16, 0.23), (0.30, 0.34), (0.55, 0.46), (0.92, 0.32), (1.35, 0.15), (1.78, 0.048), (td, 0.003)])
    tail = unit(roll_dense * billow * roll_env)

    # Small bits of wood and earth pattering down (wood splinters/chips + dirt clods + fine earth shower)
    def wood_bit():
        return unit(mix((0, wood(u(240, 840), u(0.007, 0.019)), 1.0), (0, burst(520, 3400, 0.0004, 0.005), 0.38)))

    def clod():
        return unit(mix((0, thud(u(95, 165), u(48, 80), u(0.014, 0.028)), 0.90), (0, soil(), 1.0), (0.003, burst(380, 1800, 0.0008, u(0.004, 0.010)), 0.35)))

    def grit_tap():
        return unit(mix((0, soil(), 0.85), (0, burst(u(500, 1300), u(2000, 4600), 0.0004, u(0.002, 0.007)), 0.65)))

    wood_early = scatter(0.45, 7, wood_bit, 1.25)
    wood_rain = scatter(1.65, 28, wood_bit, 1.38)
    wood_snaps = mix((0.40, crack(around(410), 4, 0.022), 0.75), (0.95, crack(around(520), 3, 0.018), 0.52))
    clods = scatter(1.72, 20, clod, 1.32)
    earth_patter = scatter(1.90, 82, grit_tap, 1.42)

    parts = mix(
        (0.000, start_crack, 0.84),
        (t0, bang, 1.00),
        (t0 + 0.04, tail, 0.24),
        (t0 + 0.34, wood_early, 0.095),
        (t0 + 0.52, wood_rain, 0.140),
        (t0 + 0.38, wood_snaps, 0.090),
        (t0 + 0.48, clods, 0.160),
        (t0 + 0.42, earth_patter, 0.110),
    )
    return room(parts, 1.08, 0.09, 950)


@sound("crops-burn", "a field of dry wheat catches fire", 2)
def _(v):
    snap = lambda: mix((0, burst(u(900, 2000), u(4000, 8000), 0.0002, u(0.0015, 0.004)), 1), (0, wood(u(500, 900), 0.006), 0.4))
    return room(mix((0, flame(1.8, [(0, 0.02), (0.35, 1), (1.0, 0.7), (1.8, 0.004)]), 1), (0.05, unit(band(noise(1.6), 60, 220) * curve(1.6, [(0, 0.02), (0.4, 1), (1.6, 0.004)]) * (0.6 + 0.4 * unit(band(noise(1.6), 3, 11)))), 0.6), (0.05, scatter(1.6, 60, snap, 1.0), 0.75)), 0.3, 0.06, 4000)


def choir(d, pitches, vowel, throat=1.0):
    return unit(sum(voice(d, [(0, f * u(0.99, 1.01)), (d, f * u(0.99, 1.01))], [(0, "oo"), (d * 0.3, vowel), (d, vowel)], [(0, 0.005), (d * 0.3, 1), (d * 0.6, 0.8), (d, 0.004)], throat, 0.0, 0.25, 0.2) for f in pitches for _ in range(2)))


@sound("shrine-ours", "we take a shrine", 1)
def _(v): return room(mix((0, thud(120, 60, 0.08), 0.5), (0, shine(2.4, (293.7, 440, 587.3, 740), 0.7, 0.13, 3.01), 1), (0.2, choir(1.7, (293.7, 370, 440), "ah"), 0.4)), 1.8, 0.35, 5000)


@sound("shrine-theirs", "the enemy takes a shrine", 1)
def _(v): return room(mix((0, thud(110, 45, 0.16), 0.8), (0, struck([(146.8, 1, 0.9), (174.6, 0.6, 0.6), (293.7, 0.6, 0.5), (415.3, 0.5, 0.35), (622, 0.25, 0.2), (147.4, 0.6, 0.9)], 2.2, 0.002), 1), (0.25, choir(1.7, (146.8, 155.6, 220), "oo", 0.85), 0.45)), 1.8, 0.35, 2600)


@sound("base-attacked", "our base is under attack: an alarm bell", 1)
def _(v):
    toll = lambda: struck([(f * u(0.998, 1.002), a, r) for f, a, r in ((311, 0.6, 0.5), (622, 1, 0.38), (741, 0.8, 0.28), (937, 0.6, 0.22), (1244, 1, 0.20), (1609, 0.6, 0.12), (1905, 0.6, 0.10), (2630, 0.5, 0.06), (3450, 0.4, 0.04), (4300, 0.3, 0.03))], 1.4)
    return room(mix(*[(0.23 * i + u(0, 0.02), mix((0, toll(), 1), (0, burst(900, 8000, 0.0003, 0.006), 0.8)), (1, 0.75)[i % 2]) for i in range(7)]), 1.0, 0.22, 6000)


# Interface

@sound("ui-hover", "the pointer passes over something; very quiet", 1)
def _(v): return wood(1150, 0.006)


@sound("ui-click", "a button is pressed", 1)
def _(v): return mix((0, wood(640, 0.010), 1), (0, thud(240, 150, 0.012), 0.5))


@sound("ui-error", "that is not allowed: a muted horn says no, twice, the second time lower", 1)
def _(v):
    def no(p, d): return unit(sum(brass(d, [(0, p * k), (d, p * k * 0.97)], [(0, 0.02), (0.012, 1), (d * 0.75, 0.8), (d, 0.004)], 0.5) for k in (1, 1.06)))  # half a tone apart, so it rubs
    return room(mix((0, no(174.6, 0.10), 0.85), (0.14, no(130.8, 0.20), 1), (0, wood(260, 0.014), 0.3), (0.14, wood(190, 0.014), 0.3)), 0.2, 0.07, 2500)


@sound("select-squad", "one of our squads is chosen", 2)
def _(v): return mix((0, boot(), 0.5), (0.0, metal(around(2300, 0.03), 0.03, 8), 0.3), (0.03, struck([(587.3, 1, 0.07), (880 if v == 0 else 740, 0.7, 0.06), (1761, 0.2, 0.03)], 0.4, 0.003), 0.8))


@sound("order-given", "a squad has its order: a short tap on a field drum", 2)
def _(v):
    skin = lambda f: mix((0, thud(f * 1.7, f, 0.10, 0.015), 1), (0, struck([(f * 1.59, 0.6, 0.09), (f * 2.14, 0.45, 0.07), (f * 2.65, 0.3, 0.05), (f * 3.6, 0.2, 0.03)]), 0.5), (0, burst(700, 5000, 0.0008, 0.014), 0.5))
    f = (112, 120)[v]
    return room(mix((0, skin(f), 0.4), (0.09, skin(f), 0.5), (0.18, skin(f), 1)), 0.5, 0.18, 2800)


@sound("turn-ours", "our turn begins", 1)
def _(v):
    d = 0.95; p = [(0, 289), (0.03, 293.7), (0.20, 293.7), (0.23, 440), (d, 440)]
    return room(mix((0, thud(130, 65, 0.08), 0.8), (0.21, thud(130, 65, 0.11), 1), (0, brass(d, p, [(0, 0.02), (0.03, 0.9), (0.19, 0.6), (0.25, 1), (0.6, 0.6), (d, 0.005)], 0.33), 0.75), (0.21, shine(1.1, (880, 1174.7), 0.3), 0.25)), 1.2, 0.25, 4000)


@sound("turn-theirs", "the other side's turn begins", 1)
def _(v):
    boom = lambda: mix((0, thud(140, 66, 0.13), 1), (0, burst(150, 1300, 0.001, 0.020), 0.8), (0, thud(260, 150, 0.04), 0.4))
    return room(mix((0, boom(), 0.8), (0.24, boom(), 1), (0.24, brass(0.9, [(0, 170), (0.05, 174.6), (0.9, 174.6)], [(0, 0.02), (0.08, 0.9), (0.4, 0.6), (0.9, 0.005)], 0.30), 0.5), (0.24, brass(0.9, [(0, 143), (0.05, 146.8), (0.9, 146.8)], [(0, 0.02), (0.08, 0.9), (0.4, 0.6), (0.9, 0.005)], 0.30), 0.5)), 1.0, 0.25, 2500)


@sound("timer-low", "a second of the last ten goes by; shorter than one, or the next would be left out", 1)
def _(v):
    tick = lambda f: mix((0, burst(f * 2, f * 9, 0.0002, 0.002), 1), (0, wood(f, 0.012), 0.9), (0.006, burst(3000, 8000, 0.0002, 0.0015), 0.3))
    return mix((0, tick(620), 1), (0.5, tick(430), 0.9))


@sound("coins", "coins are paid", 2)
def _(v):
    coin = lambda: struck([(f * k * u(0.99, 1.01), a, r) for f in (u(2300, 3300),) for k, a, r in ((1, 0.7, 0.09), (1.007, 0.5, 0.09), (1.73, 1, 0.07), (2.55, 0.7, 0.05), (3.6, 0.4, 0.03))])
    return mix(*[(t + u(0, 0.015), coin(), l) for t, l in ((0, 0.8), (0.065, 1), (0.13, 0.7), (0.22, 0.85), (0.33, 0.55), (0.40, 0.4))])


def lid(): return mix((0, metal(1700, 0.02, 8), 0.5), (0.05, creak(0.32, [(0, 30), (0.32, 95)], 480), 0.6), (0.37, wood(210, 0.04), 0.8), (0.37, thud(140, 70, 0.05), 0.7))


@sound("box-rare", "a box opens on a rare card", 1)
def _(v):
    return room(mix((0, lid(), 0.7), (0.05, air(0.5, [(0, 500), (0.45, 5000), (0.5, 5000)], [(0, 0.01), (0.45, 1), (0.5, 0.02)], 0.5), 0.35), (0.42, thud(140, 55, 0.18), 0.9), (0.42, shine(2.4, (587.3, 740, 880, 1174.7, 1480, 1760, 2349.3), 0.6, 0.06, 3.01), 1),
                    (0.44, brass(1.5, [(0, 291), (0.04, 293.7), (1.5, 293.7)], [(0, 0.02), (0.06, 1), (0.7, 0.6), (1.5, 0.004)], 0.34), 0.35), (0.44, brass(1.5, [(0, 437), (0.04, 440), (1.5, 440)], [(0, 0.02), (0.08, 1), (0.7, 0.6), (1.5, 0.004)], 0.3), 0.3), (0.9, scatter(0.9, 22, lambda: struck([(u(3500, 7500), 1, 0.05)])), 0.18)), 1.6, 0.3, 6500)


@sound("card-flip", "a card turns over", 3)
def _(v):
    d = 0.11
    paper = unit(shaped(noise(d), lambda t, f: np.exp(-0.5 * (np.log2(f / (1500 + 3200 * t / d)) / 0.9) ** 2)) * curve(d, [(0, 0.02), (0.05, 0.7), (0.095, 1), (d, 0.05)]) * (0.6 + 0.4 * np.sin(2 * np.pi * u(55, 75) * time(d))))
    return mix((0, paper, 0.8), (0.10, burst(300, 4200, 0.0005, 0.010), 1), (0.10, thud(210, 120, 0.018), 0.6), (0.115, air(0.10, [(0, 2600), (0.10, 1200)], [(0, 1), (0.10, 0.01)], 0.9), 0.2))


# Blood oaths and match cues

def trim_fade(x, max_d, fade_d=0.20):
    """Keep a sound inside its length budget with a smooth natural fade-out."""
    n = min(len(x), size(max_d))
    y = x[:n].copy()
    fn = min(n, size(fade_d))
    y[-fn:] *= np.linspace(1.0, 0.0, fn) ** 1.6
    return y


def warm(x, drive=1.5):
    return unit(np.tanh(unit(x) * drive))


def war_drum(base=115, low=44, ring=0.14):
    """Heavy battlefield war drum: taut skin impact, deep hollow shell boom, faint snare rattle."""
    skin = burst(160, 1500, 0.0012, 0.024)
    boom = thud(base, low, ring, 0.045)
    body_hit = wood(base * 1.15, 0.032)
    rattle = burst(900, 3600, 0.004, 0.045)
    return unit(mix((0, boom, 1.25), (0, skin, 0.85), (0.002, body_hit, 0.45), (0.008, rattle, 0.18)))


@sound("oath-humans", "The Last Muster: a war horn, drums, and tired soldiers who stand up again in armour", 1)
def _(v):
    # Deep dark war horn rising solemnly a fifth (D3 -> A3) with a second lower weathered horn
    hd = 1.95
    p1 = [(0, 142), (0.08, 146.8), (0.54, 146.8), (0.64, 220.0), (1.60, 220.0), (hd, 212.0)]
    l1 = [(0, 0.02), (0.10, 0.90), (0.50, 0.72), (0.58, 0.50), (0.72, 1.0), (1.42, 0.82), (hd, 0.004)]
    p2 = [(0, 108), (0.10, 110.0), (0.56, 110.0), (0.68, 146.8), (1.62, 146.8), (hd, 142.0)]
    l2 = [(0, 0.01), (0.14, 0.72), (0.52, 0.60), (0.72, 0.90), (1.45, 0.72), (hd, 0.004)]
    horn_breath = air(hd, [(0, 380), (0.70, 760), (1.55, 520), (hd, 280)], l1, 0.75)
    horns = unit(mix((0, brass(hd, p1, l1, 0.35), 1.0), (0.018, brass(hd, [(t, f * 1.004) for t, f in p1], l1, 0.30), 0.52),
                     (0.03, brass(hd, p2, l2, 0.26), 0.78), (0, horn_breath, 0.14)))
    horns = warm(horns, 1.45)

    # Stern heavy war drums: double-beat muster call then slow weighty march hits
    drums = mix(
        (0.00, war_drum(122, 46, 0.13), 0.98),
        (0.18, war_drum(114, 42, 0.17), 1.18),
        (0.62, war_drum(118, 44, 0.16), 1.08),
        (1.12, war_drum(112, 40, 0.18), 0.98),
        (1.58, war_drum(106, 38, 0.19), 0.88),
    )

    # Tired soldiers standing up again in heavy steel armour: dark plate thuds, muted chainmail rustle, heavy boots & rising efforts
    def plate_clank():
        # Dark, heavy steel breastplate/pauldron knock (low-mid iron, NOT bright cutlery)
        iron = band(metal(u(420, 780), u(0.045, 0.095), 14, 0.75), 260, 2600, 2)
        dull = thud(u(180, 260), u(78, 115), 0.032)
        scrape = burst(450, 2200, 0.002, 0.018)
        return unit(mix((0, iron, 0.90), (0, dull, 0.85), (0.002, scrape, 0.55)))

    def mail_shift(d=0.22):
        # Heavy chainmail rings shifting together as a soldier hauls himself upright
        links = scatter(d, 26, lambda: band(metal(u(1100, 2400), u(0.008, 0.022), 7), 800, 3800), 1.15)
        leather = unit(band(noise(d), 180, 950) * curve(d, [(0, 0.05), (0.05, 1), (d, 0.02)]))
        return unit(mix((0, links, 0.85), (0, leather, 0.55)))

    def soldier_stand():
        step = mix((0, boot(1.48), 1.0), (0.015, scatter(0.12, 8, soil, 1.3), 0.65))
        return unit(mix((0.00, mail_shift(0.24), 0.85), (0.04, plate_clank(), 0.95), (0.14, step, 1.05), (0.17, plate_clank(), 0.72)))

    soldiers = mix(
        (0.86, soldier_stand(), 0.78),
        (1.18, soldier_stand(), 0.92),
        (1.52, soldier_stand(), 1.05),
        (1.86, soldier_stand(), 1.00),
        (2.14, mix((0.00, boot(1.55), 1.15), (0.01, plate_clank(), 1.05), (0.05, mail_shift(0.28), 0.85), (0.20, plate_clank(), 0.62)), 1.08),
    )
    # Tired, strained low human grunts/exhales as battered men rise back to their feet
    g1 = voice(0.44, [(0, 112), (0.14, 132), (0.44, 88)], [(0, "mm"), (0.12, "uh"), (0.44, "er")], [(0, 0.05), (0.07, 1), (0.26, 0.65), (0.44, 0.004)], 0.94, 0.45, 0.72, 0.76, 0.08)
    g2 = voice(0.50, [(0, 138), (0.14, 158), (0.50, 98)], [(0, "uh"), (0.18, "er"), (0.50, "uh")], [(0, 0.05), (0.08, 1), (0.30, 0.60), (0.50, 0.004)], 1.00, 0.38, 0.78, 0.70, 0.06)
    g3 = voice(0.38, [(0, 124), (0.10, 144), (0.38, 94)], [(0, "er"), (0.14, "uh"), (0.38, "mm")], [(0, 0.05), (0.06, 1), (0.24, 0.55), (0.38, 0.004)], 0.97, 0.40, 0.80, 0.65, 0.05)
    efforts = mix((1.02, g1, 0.68), (1.46, g2, 0.64), (1.92, g3, 0.56))

    body_mix = mix((0.00, drums, 1.08), (0.10, horns, 1.12), (0.00, soldiers, 0.96), (0.00, efforts, 0.58))
    return trim_fade(room(warm(body_mix, 1.38), 0.85, 0.20, 2800), 2.75, 0.30)


@sound("oath-orcs", "The Red Hour: many deep voices roar together, axes beat on shields", 1)
def _(v):
    # Savage warband beating iron axes on heavy wood-and-iron shields: driving war rhythm ending on a brutal double-strike
    def shield_strike():
        hull = wood(u(130, 185), 0.052)
        boom = thud(u(165, 210), u(62, 82), 0.062)
        iron = band(metal(u(760, 1450), u(0.045, 0.085), 12), 450, 4800)
        bite = burst(550, 6800, 0.00025, 0.010)
        return unit(mix((0, boom, 1.00), (0, hull, 1.05), (0, bite, 0.95), (0.001, iron, 0.88)))

    beats = (0.02, 0.46, 0.88, 1.24, 1.56, 1.84, 2.04)
    shields = []
    for bi, b in enumerate(beats):
        w = 0.85 + 0.045 * bi
        for k in range(6):
            st = max(0.0, b + (0.0 if k == 0 else u(-0.016, 0.040)))
            shields.append((st, shield_strike(), w * u(0.55, 1.0)))
    shield_bus = warm(mix(*shields), 1.65)

    # Many deep orc voices roaring together: clear open-throated staggered roars so you hear a whole horde of deep throats
    vows = [
        lambda d: [(0, "uh"), (0.06, "ah"), (d * 0.65, "ah"), (d, "oh")],
        lambda d: [(0, "oh"), (0.08, "ah"), (d * 0.70, "ah"), (d, "uh")],
        lambda d: [(0, "er"), (0.07, "oh"), (d * 0.55, "ah"), (d, "er")],
        lambda d: [(0, "ah"), (0.10, "ah"), (d * 0.65, "oh"), (d, "uh")],
    ]
    # Warboss launches first roar right after beat 1, then horde erupts in two surging waves
    starts = [0.06, 0.16, 0.23, 0.29, 0.35, 0.42, 0.50, 0.58, 0.68, 0.78, 0.90, 1.02, 1.15, 1.28]
    pitches = [84, 118, 72, 98, 132, 68, 92, 112, 78, 138, 86, 104, 74, 122]
    roars = []
    for i, (st, bf) in enumerate(zip(starts, pitches)):
        d = u(0.88, 1.38) if i < 6 else u(0.72, 1.15)
        f = around(bf, 0.08)
        pk = u(1.24, 1.52)
        arc = [(0, f * u(0.84, 0.95)), (u(0.08, 0.16), f * pk), (d * 0.52, f * (pk - 0.10)), (d, f * u(0.60, 0.76))]
        env = [(0, 0.04), (u(0.03, 0.08), 1.0), (d * 0.50, u(0.78, 0.95)), (d * 0.80, 0.42), (d, 0.004)]
        throat = u(0.64, 0.79)
        r = voice(d, arc, vows[i % len(vows)](d), env, throat, u(0.55, 0.82), u(0.40, 0.62), 0.96, u(0.26, 0.44))
        lvl = 1.08 if i == 0 else u(0.56, 0.90)
        roars.append((st + u(-0.015, 0.025), r, lvl))
    horde = warm(mix(*roars), 1.32)
    # Emphasize chest depth AND guttural open-mouth formant clarity (550-2200 Hz) so voices read unmistakably
    horde = unit(horde + 0.30 * band(horde, 90, 300) + 0.42 * band(horde, 550, 2200))

    both = mix((0.0, shield_bus, 1.10), (0.0, horde, 1.22))
    return trim_fade(room(warm(both, 1.40), 0.72, 0.15, 2800), 2.68, 0.28)


@sound("oath-dwarves", "The Mountain Stands: three great slabs land one on the other, the last under a low horn", 1)
def _(v):
    def slab(w):
        slide = unit(band(noise(0.22), 160, 1100) * curve(0.22, [(0, 0.02), (0.18, 1), (0.22, 0.1)]) * (0.4 + 0.6 * np.abs(unit(band(noise(0.22), 25, 80)))))
        return mix((0, slide, 0.3), (0.21, thud(130 / w, 44 / w, 0.10 * w), 1.2), (0.21, stone(300 / w), 0.9), (0.212, stone(460 / w), 0.5), (0.22, scatter(0.25, 9, pebble, 1.6), 0.18))
    return room(mix((0, slab(0.8), 0.6), (0.36, slab(1.0), 0.8), (0.74, slab(1.3), 1.2), (0.95, brass(1.0, [(0, 98), (1.0, 97)], [(0, 0.01), (0.08, 1), (0.5, 0.6), (1.0, 0.004)], 0.35), 0.5)), 1.0, 0.2, 2200)


@sound("oath-wood-elves", "The Old Wood Wakes: roots creak and tear up, trunks shoot up, leaves rush", 1)
def _(v):
    # Stage 1 (0.00 - 0.95s): heavy roots creak and tear up out of the earth
    earth_tear = mix((0.0, burst(68, 950, 0.012, 0.10), 0.88), (0.03, scatter(0.90, 75, soil, 1.15), 0.82))
    root_creak = creak(1.05, [(0, 22), (0.45, 75), (0.95, 165), (1.05, 220)], 175, [(0, 0.06), (0.16, 0.90), (0.82, 1.0), (1.05, 0.03)])
    rips = mix((0.14, crack(320, 7, 0.045), 0.84), (0.38, crack(240, 9, 0.055), 0.96), (0.64, crack(390, 8, 0.042), 0.90))

    # Stage 2 (0.55 - 1.55s): massive living trunks shoot rapidly upward (rising hollow woody groan + rapid timber expansion snaps)
    def trunk_shoot(dur, f_lo, f_hi):
        # Upward-sweeping hollow wooden cavity resonance (sounds unmistakably like huge timber thrusting skyward)
        c_rate = [(0, 55), (dur * 0.55, 195), (dur * 0.88, 320), (dur, 240)]
        groan = creak(dur, c_rate, (f_lo + f_hi) * 0.42, [(0, 0.05), (dur * 0.30, 1.0), (dur * 0.80, 0.90), (dur, 0.02)])
        # Rising woody-tube air surge + rapid ascending hollow knocks as trunk segments extend
        tube = unit(shaped(noise(dur), lambda t, f: np.exp(-0.5 * (np.log2(f / (f_lo + (f_hi - f_lo) * (t / dur) ** 1.1)) / 0.45) ** 2))
                    * curve(dur, [(0, 0.04), (dur * 0.45, 1.0), (dur * 0.85, 0.80), (dur, 0.02)]))
        knocks = mix(*[(dur * (0.20 + 0.14 * k), wood(f_lo * (0.9 + 0.25 * k), 0.032), 0.65 + 0.08 * k) for k in range(5)])
        burst_top = mix((0, wood(f_lo * 0.85, 0.055), 1.05), (0, thud(140, 58, 0.09), 0.90), (0.01, crack(f_lo * 1.5, 7, 0.04), 0.85))
        return unit(mix((0, groan, 0.95), (0, tube, 0.72), (0, knocks, 0.65), (dur * 0.78, burst_top, 1.00)))

    trunks = mix(
        (0.52, trunk_shoot(0.68, 155, 480), 1.02),
        (0.78, trunk_shoot(0.64, 195, 620), 1.08),
        (1.04, trunk_shoot(0.58, 145, 440), 0.96),
    )

    # Stage 3 (1.15 - 2.68s): lush, organic forest canopy of leaves rushing open (warm leafy rustle, zero harsh static)
    def leaf_flutter(d, lo, hi, swell_t):
        # Soft individual leafy brushing bursts + warm low-mid/upper-mid undulating foliage breeze
        rustle = unit(band(noise(d), lo, hi, 2) * curve(d, [(0, 0.01), (swell_t, 1.0), (d * 0.72, 0.68), (d, 0.004)])
                      * (0.52 + 0.48 * unit(band(noise(d), 4, 24))))
        return rustle

    soft_leaf = lambda: burst(u(480, 1100), u(1700, 3600), 0.014, u(0.024, 0.068))
    canopy = mix(
        (1.14, leaf_flutter(1.42, 420, 2600, 0.34), 1.08),
        (1.38, leaf_flutter(1.26, 850, 3600, 0.32), 0.80),
        (1.62, leaf_flutter(1.05, 520, 2900, 0.28), 0.88),
        (1.16, scatter(1.42, 165, soft_leaf, 1.18), 0.96),
    )

    full = mix((0.0, earth_tear, 0.88), (0.04, root_creak, 1.05), (0.0, rips, 0.92), (0.0, trunks, 1.12), (0.0, canopy, 1.14))
    return trim_fade(room(full, 0.62, 0.14, 2900), 2.75, 0.28)


@sound("oath-water-elves", "The River Breaks Loose: a dam gives way, water rushes in", 1)
def _(v):
    # Stage 1 (0.00 - 0.58s): strained timber-and-stone dam groans, then violently cracks & blows apart
    strain = creak(0.36, [(0, 28), (0.26, 135), (0.36, 230)], 195, [(0, 0.20), (0.24, 1.0), (0.36, 0.08)])
    dam_break = mix(
        (0.20, crack(195, 13, 0.085), 1.22),
        (0.22, stone(230), 0.95),
        (0.24, thud(122, 34, 0.24, 0.058), 1.42),
        (0.24, burst(60, 3400, 0.002, 0.090), 1.22),
        (0.33, crack(295, 10, 0.065), 1.02),
        (0.37, wood(135, 0.065), 0.88),
        (0.40, stone(330), 0.78),
    )

    # Stage 2 (0.35 - 2.65s): massive turbulent river floodwave rushes in with crashing crests
    rd = 2.30
    sub_surge = unit(band(noise(rd), 36, 175) * curve(rd, [(0, 0.04), (0.24, 0.95), (0.85, 1.0), (1.55, 0.74), (rd, 0.008)]) * (0.68 + 0.32 * unit(band(noise(rd), 2, 9))))
    river_roar = unit(air(rd, [(0, 250), (0.45, 820), (1.15, 1250), (rd, 460)],
                          [(0, 0.02), (0.22, 0.88), (0.75, 1.0), (1.48, 0.78), (rd, 0.005)], 1.25) * (0.62 + 0.38 * unit(band(noise(rd), 2.5, 14))))
    whitewater = unit(air(rd, [(0, 1150), (0.55, 3300), (1.25, 2500), (rd, 1200)],
                          [(0, 0.01), (0.28, 0.80), (0.85, 1.0), (1.58, 0.68), (rd, 0.005)], 0.95) * (0.58 + 0.42 * unit(band(noise(rd), 4, 22))))
    waves = mix(
        (0.36, splash(0.95, 1.60), 1.12),
        (0.74, splash(1.05, 1.50), 1.18),
        (1.18, splash(1.05, 1.40), 1.05),
        (1.62, splash(0.95, 1.30), 0.85),
        (0.48, scatter(1.85, 210, lambda: bubble(130, 1100), 1.05), 0.72),
    )

    full = mix((0.00, strain, 0.78), (0.00, dam_break, 1.24), (0.34, sub_surge, 0.95), (0.34, river_roar, 1.28), (0.40, whitewater, 0.88), (0.00, waves, 1.02))
    return trim_fade(room(full, 0.65, 0.14, 3200), 2.75, 0.30)


@sound("oath-mountain-elves", "The White Wind: an icy storm howls over the place", 1)
def _(v):
    d = 2.65
    # Broad roaring arctic blizzard gale sweeping violently across the field (strong, grand presence)
    gust = 0.64 + 0.36 * unit(band(noise(d), 1.4, 6.2))
    gale_env = curve(d, [(0, 0.04), (0.26, 0.88), (0.95, 1.0), (1.75, 0.88), (2.28, 0.42), (d, 0.005)])
    gale = unit(air(d, [(0, 320), (0.68, 1280), (1.42, 940), (d, 380)],
                    [(0, 0.04), (0.28, 0.90), (0.98, 1.0), (1.78, 0.84), (d, 0.005)], 1.22) * gust)
    low_wind = unit(band(noise(d), 50, 240) * gale_env * (0.68 + 0.32 * unit(band(noise(d), 1.5, 5.5))))

    # Eerie narrow-Q howling blizzard formants gliding hauntingly in dark D-minor / Phrygian intervals
    def howl_band(centres, levels, q_oct=0.14):
        c = curve(d, centres)
        s = shaped(noise(d), lambda t, f: np.exp(-0.5 * (np.log2(f / c[min(len(c) - 1, int(t * SR))]) / q_oct) ** 2))
        return unit(s * curve(d, levels))

    howl1 = howl_band([(0, 340), (0.45, 587), (1.02, 622), (1.62, 520), (d, 294)], [(0, 0.03), (0.28, 0.88), (0.98, 1.0), (1.78, 0.72), (d, 0.004)], 0.14)
    howl2 = howl_band([(0, 640), (0.58, 1175), (1.20, 1245), (1.82, 880), (d, 540)], [(0, 0.02), (0.42, 0.82), (1.12, 1.0), (1.85, 0.62), (d, 0.004)], 0.12)
    howl3 = howl_band([(0, 1150), (0.78, 1865), (1.38, 1760), (d, 980)], [(0, 0.01), (0.58, 0.72), (1.22, 0.92), (1.92, 0.45), (d, 0.003)], 0.11)

    # Crystalline freezing ice cracks & biting frozen sleet driven by the wind
    def ice_snap():
        f = u(2500, 6900)
        return unit(mix((0, burst(2200, 11500, 0.0002, 0.0035), 1.0),
                        (0, struck([(f * k * u(0.97, 1.03), a, u(0.010, 0.036) / k ** 0.5) for k, a in ((1, 1), (1.43, 0.85), (2.11, 0.65), (2.89, 0.42))]), 0.90)))

    frost_cracks = mix(
        (0.24, scatter(0.68, 28, ice_snap, 1.0), 0.60),
        (0.84, scatter(1.05, 48, ice_snap, 1.15), 0.78),
        (0.45, unit(band(noise(1.75), 4200, 12000) * curve(1.75, [(0, 0.04), (0.35, 1), (1.20, 0.82), (1.75, 0.01)]) * (0.55 + 0.45 * unit(band(noise(1.75), 16, 65)))), 0.44),
    )
    ice_groan = unit(tone(1.3, [(0, 210), (0.65, 260), (1.3, 185)], [(0, 0.03), (0.45, 0.92), (1.3, 0.01)], (1, 0.42, 0.26)) * (0.62 + 0.38 * unit(band(noise(1.3), 18, 55))))

    full = mix((0, gale, 1.25), (0, low_wind, 0.88), (0, howl1, 1.18), (0, howl2, 0.95), (0, howl3, 0.54), (0.0, frost_cracks, 0.86), (0.38, ice_groan, 0.30))
    # Smoothly compress peak dynamics so the storm hits as grandly as flood & tower-collapse
    return trim_fade(warm(room(warm(full, 1.65), 0.85, 0.22, 5400), 1.55), 2.75, 0.28)


@sound("oath-ryole", "Starfall: a high whistle from the sky, then light bursts with a glassy ring", 1)
def _(v):
    # Stage 1 (0.00 - 0.84s): high piercing celestial whistle falling rapidly from the sky
    wd = 0.84
    t = time(wd)
    f_fall = curve(wd, [(0, 3550), (0.36, 2420), (0.68, 1360), (wd, 840)])
    env_w = curve(wd, [(0, 0.04), (0.12, 0.58), (0.55, 0.92), (0.80, 1.0), (wd, 0.28)])
    ph = 2 * np.pi * np.cumsum(f_fall) / SR
    whistle = unit((np.sin(ph) + 0.34 * np.sin(ph * 1.503) + 0.18 * np.sin(ph * 2.006)) * (0.92 + 0.08 * np.sin(2 * np.pi * 19 * t)) * env_w)
    air_scream = air(wd, [(0, 3800), (0.45, 2300), (wd, 920)], [(0, 0.02), (0.22, 0.55), (0.78, 1.0), (wd, 0.22)], 0.35)
    fall = unit(mix((0, whistle, 1.05), (0, air_scream, 0.65)))

    # Stage 2 (0.82 - 2.75s): radiant detonation + grand, dark, crystalline glassy ring
    burst_hit = warm(mix(
        (0.00, thud(150, 36, 0.26, 0.055), 1.38),
        (0.00, burst(260, 11500, 0.0005, 0.055), 1.15),
        (0.005, air(0.95, [(0, 4200), (0.18, 1800), (0.95, 520)], [(0, 0.06), (0.025, 1.0), (0.30, 0.50), (0.95, 0.004)], 1.1), 1.00),
    ), 2.3)

    # Grand dark glassy bell-ring (D-Phrygian celestial glass harmonics with authentic 2.756x & 3.01x glass modes)
    def glass_bell(f, dur, ring):
        return struck([
            (f, 1.0, ring),
            (f * 1.0035, 0.68, ring * 0.96),
            (f * 2.002, 0.44, ring * 0.72),
            (f * 2.756, 0.50, ring * 0.58),
            (f * 3.012, 0.34, ring * 0.44),
            (f * 4.18, 0.22, ring * 0.28),
            (f * 5.404, 0.14, ring * 0.18),
        ], dur, 0.003)

    glass_chord = warm(mix(
        (0.00, glass_bell(293.7, 1.98, 1.05), 1.00),   # D4 dark core
        (0.00, glass_bell(440.0, 1.98, 0.95), 0.90),   # A4 fifth
        (0.01, glass_bell(622.3, 1.92, 0.82), 0.62),   # Eb5 dark Phrygian tension
        (0.02, glass_bell(880.0, 1.88, 0.74), 0.72),   # A5 bright glass crown
        (0.04, glass_bell(1174.7, 1.78, 0.64), 0.58),  # D6 celestial ring
        (0.06, glass_bell(1760.0, 1.58, 0.48), 0.38),  # A6 crystalline halo
    ), 1.55)
    shard = lambda: struck([(f * k * u(0.98, 1.02), a, u(0.035, 0.12) / k ** 0.4) for f in (u(1900, 5600),) for k, a in ((1, 1), (1.72, 0.75), (2.76, 0.55))])
    shimmer = scatter(1.40, 48, shard, 1.40)

    # Balance peak vs sustain so the whistle & glassy ring tower as loudly as the other oaths
    full = mix((0.00, fall, 0.96), (0.81, burst_hit, 1.15), (0.82, glass_chord, 1.38), (0.86, shimmer, 0.68))
    return trim_fade(warm(room(full, 1.15, 0.28, 7200), 1.42), 2.80, 0.32)


@sound("oath-ryole-beasts", "The Great Hunt: a wolf's howl, answered by others, then running paws", 1)
def _(v):
    def wolf_howl(d, f0, f_hi, f_end, husky=0.14):
        """Authentic canine wolf howl: smooth hollow fundamental + 2nd/3rd harmonics through a warm single canine tract resonance (NO bright human high-formant buzz)."""
        t = time(d)
        # Natural canine scoop up into a mournful hold with slight organic wander, then smooth fall
        wander = 1.0 + 0.014 * unit(band(noise(d), 1.2, 5.2)) + 0.004 * np.sin(2 * np.pi * u(4.8, 6.2) * t)
        f = curve(d, [(0, f0), (d * 0.17, f_hi * 0.92), (d * 0.28, f_hi), (d * 0.66, f_hi * 0.96), (d * 0.86, f_hi * 0.76), (d, f_end)]) * wander
        env = curve(d, [(0, 0.015), (d * 0.14, 0.88), (d * 0.28, 1.0), (d * 0.68, 0.88), (d * 0.88, 0.38), (d, 0.004)])
        ph = 2 * np.pi * np.cumsum(f) / SR
        # Smooth flute-horn-like canine glottal wave: rich fundamental + hollow 2nd/3rd, weak upper harmonics
        # Slight gravelly throat catch at onset & husky organic vocal texture throughout
        rasp_env = curve(d, [(0, 1.0), (d * 0.20, 0.45), (d * 0.58, 0.22), (d, 0.32)])
        raw = (1.00 * np.sin(ph)
               + 0.48 * np.sin(2 * ph + 0.3)
               + 0.22 * np.sin(3 * ph + 0.8)
               + 0.09 * np.sin(4 * ph)
               + 0.04 * np.sin(5 * ph)) * (1.0 + husky * rasp_env * unit(band(noise(d), 30, 180)))
        # Canine vocal tract: warm hollow 'oo/aw' single resonance around 450-860 Hz, dark above 1500 Hz
        fc = curve(d, [(0, 440), (d * 0.26, u(680, 840)), (d * 0.72, u(620, 740)), (d, 420)])
        tract = shaped(raw, lambda sec, fr: (0.26 + 1.0 / np.sqrt((1 - (fr / fc[min(len(fc) - 1, int(sec * SR))]) ** 2) ** 2 + (fr / (fc[min(len(fc) - 1, int(sec * SR))] * 1.40)) ** 2)) / np.sqrt(1 + (fr / 1550) ** 4))
        breath = air(d, [(0, 480), (d * 0.30, 920), (d, 460)], [(0, 0.05), (d * 0.12, 1.0), (d * 0.65, 0.55), (d, 0.01)], 0.58)
        return unit(mix((0, unit(tract) * env, 1.0), (0, breath * env, 0.22)))

    # Lone wolf opens in the dark, then 4 packmates answer at wild, non-chordal pitches across the night woods
    lead = wolf_howl(1.26, 218, 442, 285, husky=0.24)
    alpha = wolf_howl(1.22, 168, 318, 210, husky=0.30)
    pack1 = wolf_howl(1.12, 262, 523, 338, husky=0.18)
    pack2 = wolf_howl(1.04, 196, 396, 255, husky=0.25)
    distant = band(wolf_howl(0.98, 290, 582, 378, husky=0.16), 220, 1300)

    howls = mix(
        (0.00, lead, 1.08),
        (0.48, alpha, 0.92),
        (0.74, pack1, 0.80),
        (0.96, pack2, 0.72),
        (1.10, distant, 0.48),
    )
    howls_wet = room(warm(howls, 1.25), 1.10, 0.30, 2200)

    # Running paws: crisp, agile hunting pack bursting across dirt, gravel & dry brush (NOT muffled timpani)
    def paw_step():
        pad = thud(u(175, 240), u(88, 118), 0.013, 0.008)
        turf = burst(280, 1950, 0.0018, 0.011)
        claws = burst(2200, 6800, 0.0005, 0.0038)
        grit = soil()
        return unit(mix((0, pad, 0.78), (0, turf, 0.95), (0.003, claws, 0.58), (0.005, grit, 0.72)))

    paws = []
    for wolf in range(6):
        offset = 1.36 + wolf * 0.052 + u(0, 0.028)
        stride = u(0.22, 0.27)
        for cycle in range(6):
            base = offset + cycle * stride
            if base > 2.66: break
            swell = min(1.0, (base - 1.30) / 0.36) * (1.0 if base < 2.25 else max(0.15, (2.75 - base) / 0.50))
            for sub, w in ((0.0, 0.85), (0.048, 1.0), (0.125, 0.72), (0.172, 0.92)):
                at = base + sub + u(-0.007, 0.007)
                if at < 2.70:
                    paws.append((at, paw_step(), swell * w * u(0.55, 1.0)))
    brush = unit(air(1.38, [(0, 680), (0.55, 1850), (1.38, 800)], [(0, 0.02), (0.38, 1.0), (0.95, 0.76), (1.38, 0.005)], 0.95) * (0.52 + 0.48 * unit(band(noise(1.38), 8, 28))))
    run_bus = mix((0.0, warm(mix(*paws), 1.45), 1.12), (1.40, brush, 0.44))

    full = mix((0.0, howls_wet, 1.08), (0.0, run_bus, 1.08))
    return trim_fade(warm(full, 1.25), 2.85, 0.25)


@sound("oath-tidefolk", "The Sea Remembers: a deep conch, and a slow heavy wave runs up a beach", 1)
def _(v):
    # Deep ancient sea-conch horn: warm resonant shell harmonics + lip-buzz edge + breathy spiral bore
    def conch(d, f0, f_hold, f_end):
        t = time(d)
        f = curve(d, [(0, f0), (0.16, f_hold), (d * 0.78, f_hold * 0.992), (d, f_end)]) * (1 + 0.004 * np.sin(2 * np.pi * 4.2 * t))
        env = curve(d, [(0, 0.015), (0.14, 0.92), (0.35, 1.0), (d * 0.76, 0.84), (d, 0.004)])
        ph = 2 * np.pi * np.cumsum(f) / SR
        # Richer calcium-shell cavity harmonics (warm hollow shell brassiness, muted above 1.6 kHz)
        tone_s = sum(np.sin(ph * k) * a for k, a in ((1, 1.0), (2, 0.76), (3, 0.56), (4, 0.30), (5, 0.16), (6, 0.08), (7, 0.04))) * env
        bore_air = air(d, [(0, 360), (0.25, 780), (d * 0.75, 620), (d, 320)], [(0, 0.04), (0.10, 0.95), (d * 0.72, 0.65), (d, 0.004)], 0.65)
        lip = burst(160, 1050, 0.010, 0.055)
        raw = mix((0, warm(tone_s, 1.45), 1.05), (0, bore_air, 0.30), (0, lip, 0.24))
        return unit(band(raw, 65, 1750, 2))

    c1 = conch(1.80, 108.0, 116.5, 110.5)
    c2 = conch(1.62, 164.0, 174.6, 166.0)
    conches = room(mix((0.0, c1, 1.18), (0.22, c2, 0.36)), 1.05, 0.28, 2100)

    # Slow heavy ocean wave swelling, breaking heavily, and running smoothly up a shingle/sand beach
    wd = 2.45
    swell = unit(band(noise(wd), 34, 210) * curve(wd, [(0, 0.02), (0.62, 0.82), (1.02, 1.0), (1.42, 0.65), (wd, 0.008)]) * (0.72 + 0.28 * unit(band(noise(wd), 1.2, 5.5))))
    crest = unit(air(wd, [(0, 170), (0.72, 420), (1.10, 1380), (1.56, 2250), (wd, 680)],
                     [(0, 0.01), (0.52, 0.48), (0.96, 0.98), (1.34, 1.0), (1.88, 0.64), (wd, 0.004)], 1.15) * (0.72 + 0.28 * unit(band(noise(wd), 2, 11))))
    wash_d = 1.65
    surf_wash = unit(air(wash_d, [(0, 880), (0.40, 3450), (0.95, 2400), (wash_d, 820)],
                         [(0, 0.02), (0.30, 1.0), (0.78, 0.78), (1.25, 0.38), (wash_d, 0.004)], 0.85) * (0.76 + 0.24 * unit(band(noise(wash_d), 3, 14))))
    foam = scatter(1.45, 180, lambda: bubble(380, 2600), 1.15)
    shingle = unit(band(noise(1.35), 2200, 7500) * curve(1.35, [(0, 0.01), (0.35, 0.88), (0.85, 0.62), (1.35, 0.005)]) * (0.55 + 0.45 * unit(band(noise(1.35), 14, 55))))
    wave_break = mix((0, thud(86, 32, 0.26, 0.08), 1.0), (0.02, splash(0.75, 1.65), 0.75))

    wave = mix((0.38, swell, 1.02), (0.40, crest, 1.20), (1.28, unit(wave_break), 0.92), (1.26, surf_wash, 1.08), (1.35, foam, 0.50), (1.42, shingle, 0.34))
    full = mix((0.0, conches, 1.15), (0.0, wave, 1.18))
    return trim_fade(warm(full, 1.35), 2.90, 0.30)


@sound("oath-gnawers", "A Thousand Tunnels: scratching and digging under the ground that comes nearer, then earth breaks open", 1)
def _(v):
    # Stage 1 (0.00 - 1.65s): unmistakable frantic claw-scratching & digging underground coming nearer (muffled -> crisp & right underfoot)
    ud = 1.66
    def claw_scratch():
        # Three rapid sharp nail-scrape strokes tearing through packed earth & roots
        s1 = burst(u(900, 2100), u(3200, 7200), 0.0005, u(0.005, 0.014))
        s2 = burst(u(1100, 2400), u(3600, 7600), 0.0005, u(0.004, 0.011))
        grit = soil()
        return unit(mix((0.0, s1, 1.0), (0.018, s2, 0.82), (0.004, grit, 0.72)))

    def dig_thrust():
        d = u(0.10, 0.15)
        tear = unit(air(d, [(0, u(1100, 2300)), (d, u(420, 880))], [(0, 0.08), (0.016, 1), (d * 0.6, 0.5), (d, 0.01)], 0.75) * (0.45 + 0.55 * unit(band(noise(d), 32, 130))))
        return unit(mix((0, thud(u(110, 150), u(50, 70), 0.028), 0.52), (0, tear, 1.0), (0.008, scatter(d, 16, soil, 1.35), 0.92)))

    # Start sparse & muffled, accelerate into a frantic swarming scraping crescendo directly beneath your boots
    scratches = []
    for k in range(110):
        at = (u(0, 1) ** 0.60) * ud
        prox = 0.26 + 0.74 * (at / ud) ** 1.15
        scratches.append((at, claw_scratch(), prox * u(0.50, 1.0)))
    digs = []
    for k in range(28):
        at = (u(0, 1) ** 0.68) * (ud - 0.08)
        prox = 0.28 + 0.72 * (at / ud) ** 1.15
        digs.append((at, dig_thrust(), prox * u(0.55, 1.0)))

    # Two brief muffled rodent chitter-squeaks rising from the tunnel dark
    chitters = mix(
        (0.62, rat_cry(0.15, [(0, 440), (0.04, 640), (0.15, 370)], [(0, "eh"), (0.06, "ee"), (0.15, "er")], [(0, 0.05), (0.02, 1), (0.15, 0.005)], 1.2, 0.68, 0.8, 0.34), 0.28),
        (1.18, rat_cry(0.18, [(0, 490), (0.05, 720), (0.18, 400)], [(0, "ee"), (0.10, "ae"), (0.18, "er")], [(0, 0.05), (0.02, 1), (0.18, 0.005)], 1.22, 0.70, 0.85, 0.36), 0.34),
    )

    under_raw = unit(mix((0, unit(mix(*scratches)), 1.18), (0, unit(mix(*digs)), 1.02), (0, chitters, 0.36)))
    # Proximity filter: starts muffled underground (~520 Hz so scratches are STILL clearly rhythmic/audible), sweeps wide open to 6800 Hz!
    under = unit(shaped(under_raw, lambda t, f: 1 / np.sqrt(1 + (f / (520 + 6400 * (min(t, ud) / ud) ** 1.85)) ** 4))
                 * curve(len(under_raw) / SR, [(0, 0.32), (0.55, 0.56), (1.15, 0.86), (ud, 1.0), (len(under_raw) / SR, 0.22)]))
    sub_rumble = unit(band(noise(ud), 40, 165) * curve(ud, [(0, 0.08), (0.85, 0.45), (1.55, 0.85), (ud, 0.25)]))

    # Stage 2 (1.58 - 2.68s): earth crust tears & breaks open in rapid chain of tunnel breaches + frantic scurrying claws out
    def breach(weight=1.0):
        turf_rip = mix((0, crack(340, 6, 0.035), 0.75), (0, burst(120, 3400, 0.003, 0.055), 1.22))
        return unit(mix(
            (0.00, thud(122 / weight, 40 / weight, 0.14, 0.042), 1.32),
            (0.00, turf_rip, 1.18),
            (0.01, air(0.30, [(0, 360), (0.07, 2100), (0.30, 500)], [(0, 0.05), (0.05, 1), (0.30, 0.005)], 1.0), 0.85),
            (0.02, scatter(0.60, 95, soil, 1.65), 1.12),
            (0.04, scatter(0.50, 16, pebble, 1.65), 0.36),
        ))

    swarm_out = scatter(0.88, 72, lambda: mix((0, thud(u(175, 245), 94, 0.013), 0.72), (0, burst(360, 2100, 0.0015, 0.008), 0.82), (0.002, burst(2500, 7600, 0.0005, 0.003), 0.48)), 1.10)
    erupt = mix((1.58, breach(1.0), 1.35), (1.72, breach(0.9), 1.02), (1.87, breach(1.1), 0.90), (1.76, swarm_out, 0.86))

    full = mix((0.0, under, 1.14), (0.0, sub_rumble, 0.48), (0.0, erupt, 1.25))
    return trim_fade(room(full, 0.42, 0.09, 3000), 2.75, 0.25)


@sound("oath-saurians", "The Old Blood: a slow heartbeat, a deep hiss, a drum of skin", 1)
def _(v):
    # Slow ancient heartbeat: deep primal lub-DUB with warm visceral blood pulse
    def heartbeat():
        lub = mix((0, thud(74, 30, 0.15, 0.058), 1.22), (0, burst(40, 160, 0.016, 0.070), 0.78))
        dub = mix((0, thud(92, 38, 0.12, 0.044), 1.05), (0, burst(50, 200, 0.010, 0.052), 0.68))
        return unit(mix((0.0, lub, 1.0), (0.24, dub, 0.88)))

    beats = mix((0.00, heartbeat(), 1.20), (1.06, heartbeat(), 1.15), (2.06, heartbeat(), 0.75))

    # Organic deep reptilian hiss: cavernous hollow throat-breath + raw cold-blooded sibilance (NO robotic sine tremolo)
    hd = 1.68
    hiss_env = [(0, 0.01), (0.20, 0.86), (0.65, 1.0), (1.18, 0.74), (hd, 0.004)]
    # Natural organic lung turbulence (slow breath heave + subtle irregular glottal grit)
    lung_mod = 0.68 + 0.32 * unit(band(noise(hd), 2.5, 11))
    throat_grit = 0.80 + 0.20 * unit(band(noise(hd), 26, 68))
    chest_hiss = unit(air(hd, [(0, 340), (0.48, 760), (1.15, 520), (hd, 290)], hiss_env, 0.78) * lung_mod * throat_grit)
    scale_hiss = unit(air(hd, [(0, 2100), (0.45, 3800), (1.12, 2800), (hd, 1700)], hiss_env, 0.62) * lung_mod)
    deep_hiss = unit(mix((0, chest_hiss, 1.08), (0, scale_hiss, 0.82)))

    # Ancient taut animal-skin ritual drum: palm/mallet hide slap + resonant circular membrane overtones
    def skin_drum(pitch=114):
        mem = struck([(pitch, 1.0, 0.20), (pitch * 1.59, 0.58, 0.12), (pitch * 2.13, 0.34, 0.075), (pitch * 2.65, 0.18, 0.045)], 0.95, 0.0012)
        bend = thud(pitch * 1.48, pitch * 0.56, 0.16, 0.040)
        slap = burst(260, 2200, 0.0008, 0.014)
        return unit(mix((0, bend, 1.12), (0, mem, 0.82), (0, slap, 0.72)))

    drums = mix(
        (0.46, skin_drum(112), 0.96),
        (0.84, skin_drum(134), 0.78),
        (1.50, skin_drum(106), 1.08),
        (1.86, skin_drum(130), 0.80),
        (2.18, skin_drum(98), 1.00),
    )

    full = mix((0.0, beats, 1.22), (0.46, deep_hiss, 1.02), (0.0, drums, 1.12))
    return trim_fade(room(warm(full, 1.38), 0.90, 0.20, 2600), 2.75, 0.28)


@sound("oath-hive", "The Hatching: wet shells crack open, wings and legs begin to buzz", 1)
def _(v):
    # Stage 1 (0.00 - 1.18s): brittle wet chitinous egg-shells cracking open (crisp shell fractures + sticky wet tear, NOT bubbly pops)
    def wet_shell_crack():
        # Crisp multi-splinter brittle chitin/eggshell fracture
        shatter = mix(
            (0.000, burst(1600, 9200, 0.0002, 0.0042), 1.10),
            (0.000, struck([(f * k * u(0.96, 1.04), a, u(0.003, 0.009)) for f in (u(1100, 2100),) for k, a in ((1, 1), (1.58, 0.85), (2.38, 0.65), (3.4, 0.45))]), 0.92),
            (0.012, burst(2100, 9800, 0.0002, 0.0035), 0.82),
            (0.026, burst(1400, 7600, 0.0002, 0.0045), 0.68),
        )
        # Sticky wet membrane peeling/tearing open (viscous mid-band squelch, subtle micro-wetness)
        tear = unit(band(noise(0.15), 260, 1950) * curve(0.15, [(0, 0.08), (0.015, 1), (0.075, 0.55), (0.15, 0.005)]) * (0.45 + 0.55 * unit(band(noise(0.15), 26, 95))))
        goo = scatter(0.14, 7, lambda: burst(u(320, 900), u(1200, 2800), 0.002, u(0.005, 0.014)), 1.4)
        return unit(mix((0, shatter, 1.15), (0.008, tear, 0.90), (0.014, goo, 0.52)))

    cracks = mix(
        (0.00, wet_shell_crack(), 0.95),
        (0.17, wet_shell_crack(), 1.05),
        (0.32, wet_shell_crack(), 0.92),
        (0.50, wet_shell_crack(), 1.08),
        (0.70, wet_shell_crack(), 0.98),
        (0.92, wet_shell_crack(), 0.84),
    )

    # Stage 2 (0.58 - 2.68s): swarming wings buzz to life (organic darting bursts & takeoff pitch-rises) + frantic skittering legs
    bd = 2.10
    buzz_sum = np.zeros(size(bd))
    for k in range(18):
        f_start = u(105, 190)
        f_run = f_start * u(1.12, 1.38)  # wings spin up as insects take flight
        start = u(0.0, 0.62)
        rise_end = min(bd - 0.25, start + u(0.22, 0.45))
        f_curve = curve(bd, [(0, f_start), (start, f_start), (rise_end, f_run), (bd, f_run * u(0.94, 1.06))])
        drift = 1.0 + 0.09 * unit(band(noise(bd), 2.5, 14))
        ph = 2 * np.pi * np.cumsum(f_curve * drift) / SR
        # Thin papery wingbeat pulse harmonics
        wing = sum(np.sin(ph * h) / (h ** 0.65) for h in range(1, 18))
        # Organic darting & fluttering amplitude (not a steady chainsaw drone)
        dart = np.clip(0.35 + 0.65 * unit(band(noise(bd), 4, 22)), 0.08, 1.0)
        env = curve(bd, [(0, 0.001), (start, 0.002), (rise_end, 1.0), (bd * 0.80, 0.92), (bd, 0.004)])
        buzz_sum += unit(wing) * env * dart * u(0.45, 1.0)
    wings = warm(unit(band(buzz_sum, 650, 5800, 2) + 0.42 * band(buzz_sum, 150, 680)), 1.55)

    # Dense frantic skittering of hundreds of thin chitinous legs + dry mandible chittering
    leg_tick = lambda: burst(u(1200, 2400), u(3800, 8200), 0.00025, u(0.0009, 0.0024))
    legs = scatter(1.95, 310, leg_tick, 0.82)
    legs = unit(legs * curve(len(legs) / SR, [(0, 0.14), (0.48, 0.90), (1.25, 1.0), (len(legs) / SR, 0.02)]))
    mandibles = chitter(1.62, [(0, 28), (0.72, 66), (1.62, 38)], [(0, 0.05), (0.45, 0.92), (1.18, 0.78), (1.62, 0.02)])

    full = mix((0.00, cracks, 1.15), (0.58, wings, 1.28), (0.64, legs, 1.02), (0.80, mandibles, 0.62))
    return trim_fade(warm(room(full, 0.36, 0.09, 5200), 1.45), 2.75, 0.25)


@sound("oath-undead", "Nobody Dies Twice: a cracked bell tolls under the earth, bones rattle and lock together", 1)
def _(v):
    # Stage 1 (0.00 - 2.65s): a deep, ancient CRACKED bronze/iron bell tolling beneath the earth
    def buried_cracked_bell(f0, dur):
        # Crack breaks axial symmetry: every partial splits into an uneasy beating doublet + dark tritone/minor overtones
        ratios = (
            (1.000, 1.022, 1.08, 1.50),   # low hum (dark beating)
            (1.980, 2.048, 1.05, 1.24),   # prime split wide by the crack
            (2.360, 2.435, 0.90, 0.96),   # grim minor third split
            (2.835, 2.940, 0.76, 0.74),   # fractured tritone mode
            (3.910, 4.055, 0.74, 0.58),   # nominal split
            (5.100, 5.310, 0.50, 0.38),
            (6.450, 6.740, 0.32, 0.24),
        )
        parts = []
        for r1, r2, a, dec in ratios:
            parts.append((f0 * r1, a, dec))
            parts.append((f0 * r2, a * 0.86, dec * 0.92))
        bell_body = struck(parts, dur, 0.0055)
        # Metallic crack-rattle buzz right after clapper strike (split bell edges vibrating against each other)
        buzz_d = 0.56
        t = time(buzz_d)
        buzz = unit(band(noise(buzz_d), 420, 2400) * (0.40 + 0.60 * np.abs(np.sin(2 * np.pi * 58 * t))) * fade(buzz_d, 0.003, 0.16))
        clapper = mix((0, thud(128, 38, 0.18, 0.05), 1.02), (0, burst(140, 1450, 0.002, 0.042), 0.78))
        raw = mix((0, bell_body, 1.22), (0.003, buzz, 0.58), (0, clapper, 0.76))
        # Muffled under packed earth & cavernous crypt stone, keeping just enough cracked bronze sheen (up to 1.6 kHz)
        crypt = room(raw, 1.38, 0.42, 1300)
        return unit(band(crypt, 42, 1180, 2) + 0.32 * band(crypt, 950, 2100, 2))

    bell = mix((0.00, buried_cracked_bell(116.5, 2.65), 1.28), (1.22, buried_cracked_bell(116.5, 1.50), 0.56))
    earth_stir = mix(
        (0.06, unit(band(noise(1.65), 34, 145) * curve(1.65, [(0, 0.05), (0.28, 0.90), (1.05, 0.68), (1.65, 0.01)])), 0.65),
        (0.32, scatter(1.25, 48, soil, 1.15), 0.42),
    )

    # Stage 2 (0.44 - 2.52s): dry brittle bones rattle in chaotic clusters, then snap/lock firmly together
    rattles = []
    for k in range(52):
        at = 0.44 + (k / 52.0) ** 1.08 * 1.38 + u(-0.018, 0.018)
        swell = 0.36 + 0.64 * min(1.0, (at - 0.40) / 0.85)
        rattles.append((max(0.42, at), bone_click(u(950, 2600), u(0.0028, 0.0054)), swell * u(0.48, 1.0)))
    # Distinct heavy skeletal joints locking into place (spine, ribs, limbs, jaw)
    locks = [
        (1.38, bone_lock(840), 0.96),
        (1.58, bone_lock(1020), 1.04),
        (1.76, bone_lock(760), 1.12),
        (1.94, bone_lock(920), 1.14),
        (2.11, bone_lock(720), 1.18),
        (2.26, mix((0, bone_lock(820), 1.14), (0.018, bone_click(1920, 0.0040), 0.96)), 1.22),
    ]
    bones = room(warm(mix(*rattles, *locks), 1.95), 0.34, 0.11, 4200)

    full = mix((0.0, warm(bell, 1.60), 1.42), (0.0, earth_stir, 0.66), (0.0, bones, 1.16))
    return trim_fade(warm(full, 1.75), 2.76, 0.28)


@sound("oath-vampires", "The Red Tithe: a long breath drawn in, a heartbeat that quickens, many small wings", 1)
def _(v):
    # Stage 1 (0.00 - 1.10s): a long, cold, hungry breath drawn IN (rising swell + rising cavity + sharp intake catch)
    bd = 1.08
    inhale_env = [(0, 0.015), (0.28, 0.36), (0.72, 0.80), (0.98, 1.0), (1.04, 0.24), (bd, 0.003)]
    throat_in = air(bd, [(0, 300), (0.45, 580), (0.86, 980), (1.00, 1320), (bd, 700)], inhale_env, 0.62)
    teeth_in = air(bd, [(0, 1450), (0.55, 2500), (0.96, 4100), (bd, 2200)], inhale_env, 0.48)
    draw_mod = 0.76 + 0.24 * unit(band(noise(bd), 8, 28))
    catch = mix((0.99, burst(220, 1400, 0.003, 0.020), 0.52), (0.995, thud(130, 72, 0.032), 0.40))
    breath = unit(mix((0, unit(throat_in * draw_mod), 1.12), (0, unit(teeth_in * draw_mod), 0.74), (0, catch, 0.48)))

    # Stage 2 (0.18 - 2.55s): dark chest heartbeat that clearly & steadily quickens (accelerando!)
    def vamp_beat(gap_ld, weight=1.0):
        lub = mix((0, thud(80, 28, 0.13 * weight, 0.048), 1.30), (0, burst(38, 180, 0.012, 0.055 * weight), 0.75))
        dub = mix((0, thud(100, 38, 0.10 * weight, 0.036), 1.10), (0, burst(48, 230, 0.008, 0.042 * weight), 0.65))
        return unit(mix((0.0, lub, 1.0), (gap_ld, dub, 0.88)))

    beat_plan = (
        (0.18, 0.21, 1.08, 0.88),
        (0.78, 0.18, 1.00, 1.00),
        (1.25, 0.155, 0.92, 1.12),
        (1.62, 0.135, 0.84, 1.22),
        (1.91, 0.115, 0.78, 1.28),
        (2.14, 0.100, 0.72, 1.22),
        (2.33, 0.090, 0.68, 1.06),
        (2.49, 0.080, 0.64, 0.82),
    )
    heart = mix(*[(at, vamp_beat(g, w), lv) for at, g, w, lv in beat_plan])

    # Stage 3 (1.02 - 2.76s): many small soft leathery bat wings fluttering rapidly upward into the night
    def small_bat_wing():
        # Soft-attack light papery/leathery air flick (NO sharp machine-gun clicks!)
        d = u(0.072, 0.112)
        f_mid = u(460, 1080)
        flick = air(d, [(0, f_mid * 0.50), (d * 0.44, f_mid), (d, f_mid * 0.46)],
                    [(0, 0.02), (d * 0.34, 1.0), (d * 0.70, 0.52), (d, 0.006)], 0.72)
        # Soft thin leather membrane brush (gentle attack, mid-high soft rustle)
        membrane = air(d * 0.72, [(0, u(1100, 1800)), (d * 0.35, u(2200, 3400)), (d * 0.72, u(1100, 1700))],
                       [(0, 0.02), (d * 0.30, 1.0), (d * 0.72, 0.01)], 0.60)
        return unit(mix((0, flick, 1.05), (d * 0.10, membrane, 0.50)))

    flutters = []
    # 22 small bats fluttering rapidly & organically (10-15 Hz) in a dark rising cloud
    for b in range(22):
        start = 1.02 + (b / 22.0) ** 1.12 * 0.62 + u(0, 0.06)
        rate = u(10.0, 14.8)
        t_cur = start
        amp = u(0.45, 1.0)
        while t_cur < 2.68:
            env = min(1.0, (t_cur - 0.98) / 0.46) * (1.0 if t_cur < 2.26 else max(0.14, (2.78 - t_cur) / 0.52))
            flutters.append((t_cur, small_bat_wing(), amp * env * u(0.60, 1.0)))
            t_cur += u(0.82, 1.18) / rate
    # Soft nocturnal swirling wing-draft bed
    swirl_d = 1.72
    swirl = unit(air(swirl_d, [(0, 360), (0.65, 1050), (1.20, 820), (swirl_d, 420)],
                     [(0, 0.01), (0.45, 1.0), (1.15, 0.82), (swirl_d, 0.005)], 0.90) * (0.64 + 0.36 * unit(band(noise(swirl_d), 9, 22))))
    wings_bus = warm(mix((0.0, unit(mix(*flutters)), 1.18), (1.06, swirl, 0.54)), 1.28)

    full = mix((0.0, room(breath, 0.85, 0.24, 3400), 1.12), (0.0, room(warm(heart, 1.45), 0.50, 0.14, 1100), 1.38), (0.0, room(wings_bus, 0.55, 0.18, 3800), 0.98))
    return trim_fade(warm(full, 1.38), 2.80, 0.28)


@sound("oath-giants", "When Mountains Walk: three huge slow steps, the ground shakes, walls crack and fall", 1)
def _(v):
    # Three colossal, slow earth-shattering footsteps (0.00s, 0.84s, 1.66s)
    def giant_step(weight=1.0):
        pre = air(0.055, [(0, 320), (0.055, 110)], [(0, 0.04), (0.045, 1.0), (0.055, 0.2)], 0.9)
        impact = warm(mix(
            (0.00, thud(84 / weight, 21 / weight, 0.33 * weight, 0.075), 1.70),
            (0.00, thud(225 / weight, 66 / weight, 0.14 * weight, 0.036), 1.24),
            (0.00, burst(40, 1250, 0.002, 0.090), 1.22),
            (0.004, stone(around(185)), 0.88),
            (0.016, stone(around(260)), 0.68),
            (0.02, scatter(0.32, 36, soil, 1.55), 0.78),
            (0.03, scatter(0.28, 12, pebble, 1.60), 0.44),
        ), 2.18)
        rd = 0.76
        shake = unit(band(noise(rd), 25, 115) * curve(rd, [(0, 0.38), (0.06, 1.0), (0.36, 0.66), (0.64, 0.24), (rd, 0.01)])
                     * (0.65 + 0.35 * unit(band(noise(rd), 4, 14))))
        return unit(mix((0.0, pre, 0.34), (0.035, impact, 1.34), (0.055, shake, 0.98)))

    steps = mix(
        (0.00, giant_step(0.96), 1.04),
        (0.84, giant_step(1.02), 1.16),
        (1.66, giant_step(1.08), 1.30),
    )

    # Walls stress-cracking under the tremor after steps 1 & 2, then violently cracking & collapsing after step 3
    def wall_crack():
        return unit(mix(
            (0.00, crack(u(220, 340), 7, 0.042), 1.08),
            (0.00, stone(u(240, 420)), 0.98),
            (0.004, burst(260, 4200, 0.0004, 0.022), 0.94),
            (0.018, scatter(0.24, 18, pebble, 1.55), 0.58),
        ))

    cracks = mix(
        (0.38, wall_crack(), 0.56),
        (1.16, wall_crack(), 0.84),
        (1.38, wall_crack(), 0.70),
        (1.80, wall_crack(), 1.06),
        (1.96, wall_crack(), 0.92),
    )
    wall_fall = mix(
        (0.00, crack(240, 10, 0.065), 1.10),
        (0.04, thud(108, 36, 0.18, 0.05), 1.10),
        (0.05, unit(band(noise(1.05), 48, 480) * curve(1.05, [(0, 0.08), (0.14, 1.0), (0.58, 0.62), (1.05, 0.005)])), 0.94),
        (0.05, scatter(0.95, 62, lambda: mix((0, stone(u(200, 880)), 0.85), (0, thud(u(105, 195), u(48, 86), 0.032), 0.88)), 1.28), 1.26),
        (0.18, air(0.90, [(0, 1250), (0.90, 420)], [(0, 0.02), (0.24, 1.0), (0.90, 0.005)], 1.0), 0.34),
    )

    full = mix((0.0, steps, 1.26), (0.0, cracks, 0.92), (1.82, unit(wall_fall), 1.20))
    return trim_fade(room(warm(full, 1.48), 0.78, 0.16, 2200), 2.88, 0.28)


@sound("oath-sporelings", "The Great Ring: a deep soft hum, wet earth moves, many caps burst open with muffled pops", 1)
def _(v):
    # Layer 1 (0.00 - 2.75s): deep, soft, velvety ancient mycelial hum beneath the forest floor
    hd = 2.74
    t = time(hd)
    hum_env = curve(hd, [(0, 0.015), (0.34, 0.90), (1.20, 1.0), (2.15, 0.78), (hd, 0.004)])
    pulse = 0.84 + 0.16 * np.sin(2 * np.pi * 1.7 * t + 0.3)
    hum_raw = (
        1.00 * np.sin(2 * np.pi * 73.4 * t + 0.12 * np.sin(2 * np.pi * 0.6 * t))
        + 0.68 * np.sin(2 * np.pi * 74.0 * t + 1.1)
        + 0.58 * np.sin(2 * np.pi * 110.0 * t + 0.5)
        + 0.38 * np.sin(2 * np.pi * 146.8 * t + 2.0)
        + 0.24 * np.sin(2 * np.pi * 174.6 * t + 0.9)
    )
    hum = unit(band(hum_raw, 48, 300, 2) * hum_env * pulse)

    # Layer 2 (0.14 - 1.55s): wet, loamy earth moves and heaves softly, then yields room for the blooming caps
    wd = 1.45
    loam = unit(band(noise(wd), 55, 340) * curve(wd, [(0, 0.03), (0.32, 0.92), (0.85, 1.0), (1.22, 0.45), (wd, 0.006)])
                * (0.58 + 0.42 * unit(band(noise(wd), 3, 13))))
    def wet_shift():
        d = u(0.16, 0.26)
        squelch = air(d, [(0, u(200, 380)), (d * 0.45, u(540, 1020)), (d, u(220, 420))],
                      [(0, 0.06), (d * 0.35, 1.0), (d, 0.01)], 0.68)
        mud = unit(band(noise(d), 120, 820) * fade(d, 0.018, d * 0.34) * (0.45 + 0.55 * unit(band(noise(d), 14, 52))))
        return unit(mix((0, squelch, 0.85), (0.01, mud, 0.95)))

    wet_earth = mix(
        (0.14, loam, 0.96),
        (0.22, wet_shift(), 0.84),
        (0.52, wet_shift(), 0.96),
        (0.86, wet_shift(), 0.86),
        (0.26, scatter(1.15, 38, soil, 1.15), 0.46),
    )

    # Layer 3 (0.76 - 2.60s): many mushroom caps burst open in a ring with unmistakable muffled fleshy pops
    pops = []
    # First 5 larger isolated caps open clearly one by one so the muffled-pop texture reads unmistakably
    for at, f0, lv in ((0.76, 190, 1.08), (0.95, 255, 1.14), (1.11, 175, 1.16), (1.24, 310, 1.10), (1.35, 225, 1.12)):
        pops.append((at, cap_pop(f0, u(0.068, 0.090)), lv))
    # Then a blooming ring of 28 distinct overlapping muffled pops across varied cap sizes
    for k in range(28):
        at = 1.40 + (k / 28.0) ** 0.95 * 1.12 + u(-0.018, 0.018)
        f0 = u(165, 440)
        swell = 0.66 + 0.34 * np.sin(np.pi * min(1.0, (at - 1.36) / 1.22))
        pops.append((max(1.36, at), cap_pop(f0, u(0.052, 0.080)), swell * u(0.62, 1.08)))
    pops_bus = unit(mix(*pops))
    # Bring out the muffled fleshy cavity presence (180-780 Hz) so each pop reads distinctly over the damp earth
    pops_bus = warm(unit(pops_bus + 0.32 * band(pops_bus, 180, 780)), 1.45)

    # Soft misty spore cloud rising out of the popped caps and settling gently
    mist_d = 1.48
    spore_mist = air(mist_d, [(0, 680), (0.46, 1950), (1.00, 1120), (mist_d, 460)],
                     [(0, 0.01), (0.38, 0.88), (0.86, 0.72), (mist_d, 0.004)], 0.82)

    full = mix((0.0, hum, 1.24), (0.0, wet_earth, 0.82), (0.0, pops_bus, 1.38), (1.24, spore_mist, 0.54))
    return trim_fade(room(warm(full, 1.38), 0.66, 0.17, 2500), 2.78, 0.30)


@sound("oath-clockmakers", "Every Spring at Once: a great key turns, ratchets run faster and faster, a clock strikes", 1)
def _(v):
    # Stage 1 (0.00 - 0.64s): a massive iron/brass key seats and makes two heavy grinding winding turns
    def key_turn(dur, clicks):
        strain = creak(dur, [(0, 16), (dur * 0.6, 46), (dur, 68)], 360, [(0, 0.10), (dur * 0.25, 0.88), (dur * 0.85, 1.0), (dur, 0.05)])
        grind = unit(band(noise(dur), 220, 1500) * curve(dur, [(0, 0.08), (dur * 0.3, 0.9), (dur * 0.85, 1.0), (dur, 0.04)]))
        pawls = [(dur * (0.12 + 0.78 * i / max(1, clicks - 1)), ratchet_click(u(840, 1160), 1.45), 0.90 + 0.04 * i) for i in range(clicks)]
        return unit(mix((0, strain, 0.80), (0, grind, 0.45), *pawls))

    key_seat = mix(
        (0.00, band(metal(680, 0.095, 13), 280, 3800), 1.04),
        (0.00, thud(168, 68, 0.055), 0.94),
        (0.00, burst(520, 4800, 0.0003, 0.013), 0.94),
    )
    turns = mix((0.00, key_seat, 1.06), (0.06, key_turn(0.26, 4), 1.02), (0.36, key_turn(0.26, 5), 1.10))

    # Stage 2 (0.60 - 1.68s): interlocking brass & iron ratchets run faster and faster (NO rising siren!)
    t_cur = 0.60
    ratchet_events = []
    idx = 0
    while t_cur < 1.66:
        prog = (t_cur - 0.60) / 1.06
        rate = 10.5 * (6.8 ** prog)  # 10.5 Hz -> 71 Hz
        lvl = 0.56 + 0.50 * prog
        f_main = 1480 + 620 * prog + u(-55, 55)
        ratchet_events.append((t_cur, ratchet_click(f_main, 1.08 - 0.32 * prog), lvl))
        # Secondary heavy iron gear train clicking on every 2nd tooth
        if idx % 2 == 0:
            ratchet_events.append((t_cur + u(0.002, 0.008), ratchet_click(720 + 260 * prog, 1.28 - 0.25 * prog), lvl * 0.90))
        t_cur += (1.0 / rate) * u(0.92, 1.08)
        idx += 1

    # Tactile bronze clockwork housing rumble & mechanical gear-tooth whirr (dark mechanical momentum, zero siren whine)
    sd = 1.12
    gear_rumble = unit(band(noise(sd), 75, 420) * curve(sd, [(0, 0.04), (0.45, 0.52), (0.98, 1.0), (sd, 0.18)])
                       * (0.62 + 0.38 * unit(band(noise(sd), 14, 52))))
    gear_whirr = unit(band(noise(sd), 900, 3400) * curve(sd, [(0, 0.02), (0.55, 0.45), (0.98, 1.0), (sd, 0.14)])
                      * (0.52 + 0.48 * unit(band(noise(sd), 35, 110))))
    ratchet_bus = warm(mix((0.0, warm(mix(*ratchet_events), 1.85), 1.24), (0.60, gear_rumble, 0.58), (0.62, gear_whirr, 0.36)), 1.55)

    # Stage 3 (1.66 - 2.88s): monumental cathedral brass clock strikes cleanly & grandly in the open air!
    hammer = mix(
        (0.00, ratchet_click(1060, 1.55), 0.96),
        (0.024, thud(152, 54, 0.115, 0.032), 1.20),
        (0.024, burst(420, 6400, 0.00025, 0.014), 0.94),
    )
    cd = 1.35
    clock_parts = [
        (146.8, 1.15, 1.02), (147.2, 0.62, 0.98),    # D3 deep tower hum
        (293.7, 1.25, 0.92), (294.3, 0.64, 0.88),    # D4 prime
        (349.2, 0.84, 0.74),                          # F4 dark minor third
        (440.0, 0.78, 0.66),                          # A4 fifth
        (587.3, 1.00, 0.58),                          # D5 authoritative strike note
        (880.0, 0.60, 0.38),                          # A5 brass crown
        (1174.7, 0.50, 0.26),                         # D6 cathedral shimmer
        (1760.0, 0.30, 0.16),
        (2349.3, 0.18, 0.09),
    ]
    clock_strike = warm(mix((0.0, hammer, 0.82), (0.024, struck(clock_parts, cd, 0.0016), 1.42)), 1.58)
    # Faint steady escapement tick continuing beneath the ringing clock bell
    post_ticks = mix((2.04, ratchet_click(1620, 0.7), 0.28), (2.30, ratchet_click(1420, 0.7), 0.24), (2.56, ratchet_click(1620, 0.7), 0.20))

    full = mix((0.0, room(warm(turns, 1.65), 0.42, 0.14, 3800), 1.14), (0.0, room(ratchet_bus, 0.45, 0.14, 4800), 1.16),
               (1.66, room(clock_strike, 1.08, 0.28, 5400), 1.42), (0.0, post_ticks, 0.62))
    return trim_fade(warm(full, 1.55), 2.88, 0.28)


@sound("oath-avians", "All the Wings at Once: one cry of an eagle, then a storm of beating wings goes over", 1)
def _(v):
    # Stage 1 (0.00 - 1.05s): one fierce, wild cry of an eagle/hawk soaring overhead (pure-yet-breathy descending raptor scream)
    ed = 0.96
    t = time(ed)
    # Real red-tailed hawk / golden eagle scream contour: rapid fierce upward scoop -> piercing crest -> dramatic descending wild cry
    f_cry = curve(ed, [(0, 2150), (0.055, 2920), (0.20, 2860), (0.44, 2420), (0.72, 1860), (ed, 1340)])
    # Natural fast avian syrinx micro-roughness (irregular 60-140 Hz jitter, NO robotic slow vibrato, NO buzzy subharmonic)
    f_mod = f_cry * (1.0 + 0.011 * unit(band(noise(ed), 55, 145)) + 0.006 * unit(band(noise(ed), 6, 18)))
    ph = 2 * np.pi * np.cumsum(f_mod) / SR
    # Piercing raptor harmonic structure (bright fundamental + crisp 2nd + delicate 3rd)
    tone_cry = (1.00 * np.sin(ph) + 0.36 * np.sin(2 * ph + 0.3) + 0.14 * np.sin(3 * ph + 0.8))
    # Subtle natural syrinx breath-flutter modulation (irregular, NOT sine buzz)
    rasp = 0.82 + 0.18 * unit(band(noise(ed), 45, 130))
    cry_pts = [(0, 0.015), (0.042, 0.96), (0.18, 1.0), (0.52, 0.86), (0.80, 0.34), (ed, 0.004)]
    cry_env = curve(ed, cry_pts)
    # Pitch-tracked turbulent syrinx air right around f_cry(t) and 1.5*f_cry(t): gives authentic wild hawk-scream texture!
    rasp_air = shaped(noise(ed), lambda sec, fr: (
        np.exp(-0.5 * (np.log2(fr / f_cry[min(len(f_cry) - 1, int(sec * SR))]) / 0.22) ** 2)
        + 0.55 * np.exp(-0.5 * (np.log2(fr / (f_cry[min(len(f_cry) - 1, int(sec * SR))] * 1.65)) / 0.28) ** 2)
    ))
    eagle_raw = mix((0, unit(tone_cry * rasp) * cry_env, 1.05), (0, unit(rasp_air) * cry_env, 0.62))
    # Gentle warm peak shaping (keep it organic and piercing, NOT distorted/electronic) + vast open-sky echo
    eagle = room(warm(eagle_raw, 1.16), 1.15, 0.34, 4800)

    # Stage 2 (0.68 - 2.82s): a storm of large beating feathered wings sweeping OVER the battlefield
    def big_wingbeat(scale=1.0):
        # Snappy, rhythmic, percussive large feathered wingbeat: sharp air-whip downstroke + crisp feather-vane snap
        d = u(0.15, 0.21) * scale
        down_air = air(d, [(0, 145 / scale), (d * 0.32, 480 / scale), (d, 160 / scale)],
                       [(0, 0.02), (d * 0.26, 1.0), (d * 0.54, 0.36), (d, 0.004)], 0.65)
        air_thump = thud(u(115, 148) / scale, u(44, 58) / scale, 0.044 * scale, 0.018)
        # Crisp feathered quill/vane whip right at the downstroke crest (reads 100% as beating wings, not wind!)
        feathers = unit(air(d * 0.72, [(0, 1050), (d * 0.24, 3300), (d * 0.72, 1150)],
                            [(0, 0.02), (d * 0.22, 1.0), (d * 0.52, 0.36), (d * 0.72, 0.005)], 0.54)
                        * (0.48 + 0.52 * unit(band(noise(d * 0.72), 30, 115))))
        vane_snap = burst(u(1200, 2000), u(3800, 6800), 0.0045, u(0.010, 0.020))
        up = air(0.12, [(0, 520), (0.06, 940), (0.12, 540)], [(0, 0.02), (0.06, 1.0), (0.12, 0.008)], 0.58)
        return unit(mix((0.0, down_air, 1.06), (0.018, air_thump, 0.90), (0.012, feathers, 1.05), (0.024, vane_snap, 0.60), (d * 0.76, up, 0.24)))

    # 13 bold close raptors beating rhythmically (3.6-5.2 beats/sec) so individual wing-flaps punch through the storm
    beats = []
    for bird in range(13):
        start = 0.68 + (bird / 13.0) ** 0.90 * 0.56 + u(0, 0.045)
        stride = u(0.185, 0.270)
        sc = u(0.84, 1.16)
        t_cur = start
        while t_cur < 2.72:
            over = np.exp(-0.5 * ((t_cur - 1.66) / 0.54) ** 2)
            lvl = (0.24 + 0.76 * over) * u(0.62, 1.0)
            beats.append((t_cur, big_wingbeat(sc), lvl))
            t_cur += stride * u(0.90, 1.10)

    # Light background wing-wake draft (kept well behind the rhythmic beating wings)
    wd = 2.08
    pass_env = [(0, 0.02), (0.48, 0.52), (0.96, 1.0), (1.40, 0.72), (1.80, 0.26), (wd, 0.005)]
    wing_gale = unit(air(wd, [(0, 220), (0.88, 720), (1.44, 440), (wd, 200)], pass_env, 0.95)
                     * (0.48 + 0.52 * unit(band(noise(wd), 6, 20))))
    wing_sub = unit(band(noise(wd), 38, 140) * curve(wd, pass_env) * (0.58 + 0.42 * unit(band(noise(wd), 4, 14))))

    storm_raw = mix((0.0, unit(mix(*beats)), 1.45), (0.68, wing_gale, 0.28), (0.68, wing_sub, 0.28))
    storm = unit(shaped(storm_raw, lambda sec, fr: 1 / np.sqrt(1 + (fr / (1600 + 5400 * np.exp(-0.5 * ((sec - 1.64) / 0.52) ** 2))) ** 4)))
    storm_wet = room(warm(storm, 1.38), 0.52, 0.12, 4400)

    full = mix((0.00, eagle, 1.08), (0.00, storm_wet, 1.24))
    return trim_fade(warm(full, 1.28), 2.84, 0.28)


@sound("bowl-full", "a drop falls into a stone bowl that is full, a dark bell answers", 1)
def _(v):
    # Single blood/water drop into a full stone bowl: crisp surface click + rising Minnaert bubble plip + stone basin resonance
    dd = 0.15
    f_drop = curve(dd, [(0, 500), (0.018, 910), (0.044, 1460), (dd, 1660)])
    plip = unit(np.sin(2 * np.pi * np.cumsum(f_drop) / SR) * fade(dd, 0.0012, 0.018))
    click = burst(2000, 7600, 0.0002, 0.0022)
    ripple = mix((0.044, bubble(700, 1320), 0.30), (0.078, bubble(880, 1550), 0.18))
    basin = struck([(293.7, 0.85, 0.065), (610, 0.58, 0.040), (1080, 0.32, 0.022)], 0.28, 0.001)
    drop = unit(mix((0.0, click, 0.52), (0.002, plip, 1.20), (0.003, basin, 0.48), (0.0, ripple, 0.52)))

    # Dark bronze temple bell answering (minor third partial F4 over D3/D4 gives authentic dark solemn bronze tone)
    bd = 1.28
    bell_parts = [
        (146.8, 1.05, 0.68), (147.5, 0.62, 0.64),   # D3 hum (slow beating)
        (293.7, 1.05, 0.60), (294.6, 0.62, 0.56),   # D4 prime
        (349.2, 0.86, 0.48),                         # F4 minor third (dark!)
        (440.0, 0.58, 0.38),                         # A4 fifth
        (587.3, 0.72, 0.32),                         # D5 nominal
        (740.0, 0.28, 0.20),                         # F#5 bronze glint
        (880.0, 0.34, 0.16),                         # A5
        (1174.7, 0.24, 0.11),                        # D6
        (1520.0, 0.16, 0.06),                        # tarnished overtone
    ]
    bell = struck(bell_parts, bd, 0.0045)
    mallet = mix((0, thud(155, 70, 0.055), 0.52), (0, burst(220, 1800, 0.002, 0.015), 0.40))
    bell_full = warm(mix((0, bell, 1.12), (0, mallet, 0.34)), 1.35)

    full = mix((0.00, drop, 0.92), (0.16, bell_full, 1.22))
    return trim_fade(room(full, 0.58, 0.22, 3200), 1.44, 0.22)


@sound("wave-comes", "far horns and drums: a new wave of enemies is on its way", 1)
def _(v):
    call = lambda f, d: horn(d, f, 1, 0.42)
    far = mix((0, call(110.0, 0.55), 1), (0.45, call(164.8, 1.35), 1), (0.47, call(110.0, 1.3), 0.6), (0.49, call(166.0, 1.3), 0.5))
    drum = lambda: mix((0, thud(130, 52, 0.12, 0.02), 1), (0, burst(150, 1300, 0.001, 0.02), 0.4))
    return room(mix((0, band(far, 60, 2600), 1), *[(t, drum(), w) for t, w in ((0, 0.8), (0.45, 1), (0.9, 0.7), (1.125, 0.6), (1.35, 1))]), 1.6, 0.35, 2200)


@sound("mark", "a friend points at a place on the map", 1)
def _(v):
    # Soft, tactile map-table tap + dry parchment brush + warm understated wooden-harp point tone (distinct from message)
    tap = mix((0.0, wood(660, 0.010), 0.95), (0.0, thud(210, 120, 0.014), 0.45), (0.004, burst(1400, 4800, 0.001, 0.009), 0.35))
    # Warm soft D5 + subtle A4/D5 woody-plucked resonance (shorter, warmer, less bell-like than message)
    pt = struck([(440.0, 0.42, 0.095), (587.3, 1.0, 0.115), (1174.7, 0.22, 0.055), (1762.0, 0.08, 0.025)], 0.36, 0.004)
    full = mix((0.00, tap, 0.85), (0.016, pt, 0.95))
    return trim_fade(room(full, 0.20, 0.12, 3400), 0.42, 0.08)


@sound("fight-far", "a fight out of sight that a squad with keen ears hears", 3, -7)
def _(v):
    # Three or four blows of steel and shields behind a hill: only what is low gets here, and the valley rings after it
    blows = [(0.0, 1.0), (0.23, 0.7), (0.52, 0.95), (0.80, 0.6)][:3 + v % 2]
    parts = []
    for at, level in blows:
        blow = mix((0, metal(around(430, 0.12), 0.16), 1), (0.004, metal(around(690, 0.12), 0.12, 9), 0.6), (0, thud(around(170), around(75), 0.07), 0.9), (0.01, burst(180, 900, 0.002, 0.03), 0.6))
        parts.append((max(0.0, at + u(-0.04, 0.04)), unit(blow), level))
    return room(band(mix(*parts), 90, 760, 2), 0.9, 0.5, 900)


# Dragons and great beasts

def land_echo(x, echoes=((0.19, 0.34, 1450), (0.41, 0.20, 920), (0.66, 0.11, 580)), tail_long=1.05, tail_wet=0.20, tail_dark=1500):
    """Open-air terrain reflections: distinct valley/ridge slapbacks growing darker, plus wide outdoor air."""
    parts = [(0.0, unit(x), 1.0)]
    for delay, lvl, hi in echoes:
        ref = unit(band(x, 45, hi, 2))
        parts.append((delay, ref, lvl))
    return room(mix(*parts), tail_long, tail_wet, tail_dark)


def dragon_chest(d, pitch_pts, level_pts, sub_ratio=0.52):
    """House-sized ribcage sub-glottal rumble: dark organic fundamental + subharmonic chest tremor."""
    f = curve(d, pitch_pts) * (1.0 + 0.055 * unit(band(noise(d), 3, 22)) + 0.035 * unit(band(noise(d), 25, 90)))
    ph = 2 * np.pi * np.cumsum(np.maximum(f, 22.0)) / SR
    sub_ph = ph * sub_ratio
    trem = 0.72 + 0.28 * unit(band(noise(d), 5, 24))
    body = (
        1.00 * np.sin(ph)
        + 0.72 * np.sin(sub_ph + 0.5)
        + 0.58 * np.sin(2.0 * ph + 0.8)
        + 0.32 * np.sin(3.0 * ph + 1.4)
        + 0.18 * np.sin(4.0 * ph + 0.3)
    )
    cav = unit(band(body * trem, 28, 340, 2))
    return unit(np.tanh(cav * 1.9)) * curve(d, level_pts)


def dragon_pipe_air(d, pitch_pts, level_pts, bright=1.0):
    """Hoarse, wide turbulent breath roaring through a vast leathery throat (cavernous formants, no fizz)."""
    env = curve(d, level_pts)
    turb = 0.58 + 0.42 * unit(band(noise(d), 6, 36))
    grit = 0.68 + 0.32 * unit(band(noise(d), 38, 130))
    # Huge cavernous pharyngeal cavity + hoarse upper-throat friction
    c1 = [(t, max(180, min(520, f * 4.4 * bright))) for t, f in pitch_pts]
    c2 = [(t, max(580, min(1650, f * 12.5 * bright))) for t, f in pitch_pts]
    low_rush = air(d, c1, level_pts, 0.75)
    hoarse = air(d, c2, level_pts, 0.62)
    dry_edge = unit(band(noise(d), 1400, int(3400 * bright), 2) * env * grit)
    return unit(mix((0, low_rush * turb, 1.05), (0, hoarse * turb * grit, 0.92), (0, dry_edge, 0.38)))


@sound("roar-dragon", "when a dragon is picked or strikes: a rumble from the chest that opens into a hoarse, wide roar with an echo of the land", 2)
def _(v):
    # Stage 1 (0.00..0.30 s): deep cavernous chest rumble -> Stage 2 (0.24..1.16 s): opens into a hoarse, wide dragon roar -> Stage 3 (1.05..1.96 s): clear echo of the land
    if v == 0:
        rd = 1.24
        f0 = around(45.0, 0.03)
        p_main = [(0.00, f0 * 0.76), (0.20, f0 * 0.90), (0.36, f0 * 1.78), (0.56, f0 * 1.96), (0.86, f0 * 1.48), (1.08, f0 * 0.92), (rd, f0 * 0.62)]
        p_false = [(0.00, f0 * 1.40), (0.22, f0 * 1.60), (0.38, f0 * 3.15), (0.60, f0 * 3.45), (0.90, f0 * 2.40), (rd, f0 * 1.25)]
        vow_main = [(0.00, "mm"), (0.18, "oo"), (0.34, "oh"), (0.52, "ah"), (0.86, "er"), (rd, "oh")]
        vow_false = [(0.00, "oh"), (0.32, "ah"), (0.72, "ae"), (rd, "er")]
        env_chest = [(0.00, 0.05), (0.12, 0.88), (0.32, 1.00), (0.74, 0.86), (1.04, 0.34), (rd, 0.004)]
        env_roar = [(0.00, 0.02), (0.18, 0.24), (0.32, 0.98), (0.54, 1.00), (0.86, 0.72), (1.08, 0.22), (rd, 0.003)]
        env_false = [(0.00, 0.01), (0.22, 0.12), (0.36, 1.00), (0.64, 0.86), (0.94, 0.38), (rd, 0.003)]
        echoes = ((0.28, 0.42, 1420), (0.56, 0.26, 860), (0.82, 0.14, 520))
    else:
        rd = 1.26
        f0 = around(41.0, 0.03)
        p_main = [(0.00, f0 * 0.80), (0.16, f0 * 0.96), (0.30, f0 * 1.62), (0.48, f0 * 1.44), (0.66, f0 * 1.92), (0.96, f0 * 1.28), (rd, f0 * 0.60)]
        p_false = [(0.00, f0 * 1.45), (0.18, f0 * 1.65), (0.34, f0 * 2.95), (0.66, f0 * 3.35), (0.98, f0 * 2.15), (rd, f0 * 1.15)]
        vow_main = [(0.00, "oo"), (0.16, "oh"), (0.32, "ah"), (0.66, "ah"), (0.96, "er"), (rd, "oo")]
        vow_false = [(0.00, "uh"), (0.30, "er"), (0.66, "ah"), (rd, "oh")]
        env_chest = [(0.00, 0.06), (0.10, 0.92), (0.30, 1.00), (0.78, 0.90), (1.06, 0.32), (rd, 0.004)]
        env_roar = [(0.00, 0.02), (0.16, 0.28), (0.30, 0.94), (0.48, 0.78), (0.66, 1.00), (0.96, 0.58), (rd, 0.003)]
        env_false = [(0.00, 0.01), (0.20, 0.16), (0.34, 0.92), (0.66, 1.00), (0.98, 0.34), (rd, 0.003)]
        echoes = ((0.26, 0.44, 1480), (0.54, 0.27, 880), (0.80, 0.14, 540))

    # Organic turbulent breath modulation so the roar surges like a living lung, never a steady tone
    lung_surge = 0.72 + 0.28 * unit(band(noise(rd), 5, 24))
    chest = dragon_chest(rd, p_main, env_chest, 0.50)
    # Initial low chest-throat rumble before jaws open wide
    rumble_growl = voice(0.46, p_main[:3] + [(0.46, p_main[2][1] * 0.88)], [(0, "mm"), (0.20, "oo"), (0.46, "oh")],
                         [(0, 0.05), (0.10, 0.95), (0.28, 1.0), (0.46, 0.02)], 0.42, 0.90, 0.78, 0.85, 0.44)
    # Primary massive vocal-fold roar (more breath + chaos so it sounds hoarse and wild, not motor-like)
    roar_core = unit(voice(rd, p_main, vow_main, env_roar, 0.43, 0.78, 1.15, 0.94, 0.58) * lung_surge)
    # Hoarse wide pharyngeal / ventricular-fold tear
    roar_rasp = unit(band(voice(rd, p_false, vow_false, env_false, 0.53, 0.90, 1.45, 0.92, 0.68), 220, 2600, 2) * lung_surge)
    # Immense blast of turbulent hot breath widening the roar
    roar_air = dragon_pipe_air(rd, p_main, env_false, 1.08)
    jaw_open = mix((0.24 if v == 0 else 0.20, thud(88, 32, 0.14, 0.045), 0.72),
                   (0.24 if v == 0 else 0.20, burst(80, 760, 0.014, 0.060), 0.52))

    dry = mix((0.0, chest, 1.04), (0.0, rumble_growl, 0.76), (0.0, roar_core, 1.12),
              (0.0, roar_rasp, 0.92), (0.0, roar_air, 0.96), (0.0, jaw_open, 0.44))
    dry_shaped = warm(band(dry, 28, 3800, 2), 1.52)
    # Clear valley/mountain echo of the land rolling back after the roar subsides
    wet = land_echo(dry_shaped, echoes=echoes, tail_long=1.05, tail_wet=0.26, tail_dark=1500)
    return trim_fade(warm(wet, 1.18), 1.96, 0.26)


@sound("hurt-dragon", "a dragon is hurt: a short, angry grunt with a hiss of breath", 2)
def _(v):
    # Short, sharp, furious deep reptilian chest grunt (0.00..0.38 s) + warm throaty angry hiss of breath (0.14..0.75 s)
    gd = (0.39, 0.36)[v]
    f0 = around((52.0, 46.0)[v], 0.04)
    p_g = (
        [(0.00, f0 * 0.90), (0.042, f0 * 1.66), (0.14, f0 * 1.38), (gd, f0 * 0.72)],
        [(0.00, f0 * 0.96), (0.038, f0 * 1.74), (0.12, f0 * 1.28), (gd, f0 * 0.68)],
    )[v]
    vow_g = ([(0, "uh"), (0.05, "er"), (0.18, "oh"), (gd, "uh")],
             [(0, "oh"), (0.05, "ah"), (0.16, "er"), (gd, "oo")])[v]
    env_g = [(0.00, 0.06), (0.024, 1.00), (0.15, 0.84), (0.28, 0.36), (gd, 0.004)]

    chest = dragon_chest(gd, p_g, env_g, 0.50)
    grunt_v = voice(gd, p_g, vow_g, env_g, 0.45, 0.76, 1.00, 0.92, 0.48)
    snarl_hi = band(voice(gd, [(t, f * 1.60) for t, f in p_g], [(0, "er"), (gd, "oh")], env_g, 0.56, 0.86, 1.30, 0.90, 0.56), 220, 2100, 2)
    jolt = thud(104, 34, 0.095, 0.030)

    # Angry hot breath hiss forced from deep throat & jaws (organic resonant cavity, NOT compressed air brake)
    hd = (0.58, 0.55)[v]
    hiss_env = [(0.00, 0.02), (0.065, 1.00), (0.26, 0.76), (0.44, 0.34), (hd, 0.004)]
    lung_mod = 0.68 + 0.32 * unit(band(noise(hd), 7, 30))
    palate_grit = 0.76 + 0.24 * unit(band(noise(hd), 32, 95))
    throat_hiss = unit(air(hd, [(0, 380), (0.08, around(820)), (0.30, 560), (hd, 310)], hiss_env, 0.74) * lung_mod * palate_grit)
    fang_hiss = unit(air(hd, [(0, 1450), (0.08, around((2450, 2200)[v])), (0.30, 1680), (hd, 960)], hiss_env, 0.52) * lung_mod)
    hiss_snarl = unit(mix((0, throat_hiss, 1.18), (0, fang_hiss, 0.72)))

    raw = mix((0.00, jolt, 0.78), (0.00, chest, 1.08), (0.00, grunt_v, 1.20),
              (0.006, unit(snarl_hi), 0.66), (0.14 if v == 0 else 0.12, hiss_snarl, 1.04))
    return trim_fade(room(warm(band(raw, 28, 3900, 2), 1.48), 0.38, 0.13, 2200), 0.78, 0.09)


@sound("fall-dragon", "a dragon falls: a long failing breath, then a huge body strikes the ground and the dust settles", 2)
def _(v):
    # Stage 1 (0.00..1.16 s): long failing cavernous breath & dying rattle sigh
    bd = (1.14, 1.08)[v]
    f0 = around((54.0, 48.0)[v], 0.03)
    p_fail = [(0.00, f0 * 1.12), (0.14, f0 * 1.22), (0.46, f0 * 0.84), (0.80, f0 * 0.58), (bd, f0 * 0.42)]
    env_fail = [(0.00, 0.03), (0.12, 0.88), (0.34, 1.00), (0.70, 0.58), (0.96, 0.22), (bd, 0.004)]
    falter = 0.62 + 0.38 * unit(band(noise(bd), 4, 20))
    groan = unit(voice(bd, p_fail, [(0, "oh"), (0.24, "er"), (0.64, "oh"), (bd, "oo")],
                       env_fail, 0.44, 0.80, 1.65, 0.64, 0.42) * falter)
    chest_fail = dragon_chest(bd, p_fail, env_fail, 0.50)
    # Huge hollow failing exhalation — front and center so it reads unmistakably as a failing breath
    exhale_env = [(0.00, 0.02), (0.10, 0.76), (0.38, 1.00), (0.78, 0.68), (bd, 0.004)]
    exhale_low = unit(air(bd, [(0, 480), (0.22, 740), (0.70, 380), (bd, 190)], exhale_env, 0.78) * (0.64 + 0.36 * unit(band(noise(bd), 5, 22))))
    exhale_hi = unit(air(bd, [(0, 1300), (0.20, 1950), (0.66, 1100), (bd, 520)], exhale_env, 0.64) * (0.62 + 0.38 * unit(band(noise(bd), 10, 36))))
    breath_fail = mix((0.0, groan, 0.88), (0.0, chest_fail, 0.80), (0.01, exhale_low, 1.16), (0.03, exhale_hi, 0.76))

    # Stage 2 (hit_t): huge dragon body strikes the earth — seismic slam + secondary wing/tail crash
    hit_t = (0.98, 0.92)[v]
    impact = mix(
        (0.00, thud(74, 19, 0.36, 0.078), 1.78),
        (0.00, thud(176, 48, 0.15, 0.036), 1.24),
        (0.00, burst(36, 1250, 0.002, 0.095), 1.28),
        (0.004, stone(around(165)), 0.72),
        (0.015, crack(around(210), 7, 0.045), 0.56),
        (0.025, scatter(0.62, 54, soil, 1.50), 0.92),
        (0.040, scatter(0.52, 16, pebble, 1.50), 0.48),
        (0.19, thud(92, 32, 0.16, 0.045), 0.82),
        (0.19, burst(80, 1100, 0.004, 0.048), 0.74),
        (0.33, thud(74, 36, 0.09, 0.030), 0.44),
    )
    quake = unit(band(noise(0.88), 22, 95, 2) * curve(0.88, [(0, 0.32), (0.05, 1.0), (0.38, 0.64), (0.72, 0.22), (0.88, 0.008)])
                 * (0.64 + 0.36 * unit(band(noise(0.88), 3.5, 13))))

    # Stage 3: dust billows out and dry grit/earth settles over the ground
    dd = 1.12
    dust_cloud = unit(air(dd, [(0, 560), (0.14, 1480), (0.54, 780), (dd, 310)],
                          [(0, 0.02), (0.12, 1.0), (0.48, 0.72), (0.86, 0.28), (dd, 0.004)], 0.92)
                      * (0.66 + 0.34 * unit(band(noise(dd), 4, 18))))
    dust_grit = scatter(1.02, 74, lambda: mix((0, soil(), 0.90), (0, burst(u(520, 1500), u(1900, 4400), 0.0015, u(0.004, 0.013)), 0.72)), 1.42)
    last_sigh = air(0.46, [(0, 460), (0.46, 200)], [(0, 0.04), (0.12, 0.9), (0.46, 0.004)], 0.80)

    raw = mix((0.0, warm(breath_fail, 1.38), 1.04),
              (hit_t, warm(impact, 1.88), 1.46),
              (hit_t + 0.02, quake, 1.05),
              (hit_t + 0.11, dust_cloud, 0.78),
              (hit_t + 0.13, dust_grit, 0.56),
              (hit_t + 0.18, last_sigh, 0.30))
    return trim_fade(room(warm(band(raw, 24, 4600, 2), 1.35), 0.62, 0.16, 2000), 2.16, 0.22)


@sound("breath-fire", "a dragon breathes fire: air drawn in, then a roaring stream of fire that tears off", 1)
def _(v):
    # Stage 1 (0.00..0.44 s): massive cavern-lung inhale drawing air in
    id = 0.44
    in_env = [(0.00, 0.02), (0.12, 0.38), (0.34, 0.96), (0.41, 1.00), (id, 0.10)]
    in_low = air(id, [(0, 165), (0.24, 340), (0.41, 560), (id, 380)], in_env, 0.78)
    in_throat = air(id, [(0, 560), (0.26, 1280), (0.41, 2100), (id, 1200)], in_env, 0.58)
    inhale = unit(mix((0, in_low, 1.08), (0, in_throat, 0.78)) * (0.76 + 0.24 * unit(band(noise(id), 8, 32))))

    # Stage 2 (0.41..1.92 s): sudden furnace ignition -> roaring stream of fire that tears off across the field
    fd = 1.52
    ign_boom = mix(
        (0.00, thud(108, 32, 0.24, 0.055), 1.42),
        (0.00, burst(110, 2400, 0.006, 0.085), 1.24),
        (0.012, burst(700, 5200, 0.002, 0.030), 0.74),
    )
    f_env = [(0.00, 0.06), (0.06, 0.96), (0.24, 1.00), (0.74, 0.94), (1.10, 0.68), (1.34, 0.28), (fd, 0.004)]
    billow = 0.54 + 0.46 * unit(band(noise(fd), 4, 21))
    rip = 0.56 + 0.44 * unit(band(noise(fd), 20, 68))
    furnace_sub = unit(band(noise(fd), 34, 185, 2) * curve(fd, f_env) * (0.62 + 0.38 * unit(band(noise(fd), 3, 15))))
    flame_roar = unit(air(fd, [(0, 260), (0.14, 720), (0.58, 920), (1.06, 560), (fd, 230)], f_env, 1.12) * billow)
    flame_tear = unit(air(fd, [(0, 920), (0.16, 2400), (0.64, 1980), (1.12, 1180), (fd, 520)], f_env, 0.74) * rip)
    # Trailing licking flame-tongue whip as the fire stream tears off
    tail_lick = unit(flame(0.76, [(0, 0.05), (0.18, 1.0), (0.52, 0.55), (0.76, 0.005)]))
    throat_push = dragon_chest(0.75, [(0, 52), (0.14, 66), (0.75, 40)], [(0, 0.1), (0.08, 1.0), (0.45, 0.6), (0.75, 0.005)], 0.52)
    embers = crackle(1.42, 68)

    stream = mix((0.00, unit(ign_boom), 1.25), (0.00, furnace_sub, 1.18), (0.01, flame_roar, 1.32),
                 (0.02, flame_tear, 0.84), (0.72, tail_lick, 0.56), (0.02, throat_push, 0.48), (0.08, embers, 0.66))
    raw = mix((0.00, inhale, 0.82), (0.41, warm(stream, 1.72), 1.34))
    return trim_fade(room(warm(band(raw, 28, 5800, 2), 1.24), 0.54, 0.16, 2500), 1.94, 0.22)


@sound("breath-frost", "a dragon breathes frost: air drawn in, a howling, crystalline storm, and ice that crackles on the ground", 1)
def _(v):
    # Stage 1 (0.00..0.40 s): cold, hollow air drawn in
    id = 0.40
    in_env = [(0.00, 0.02), (0.12, 0.42), (0.34, 1.00), (id, 0.10)]
    in_air = unit(mix(
        (0, air(id, [(0, 220), (0.24, 620), (0.37, 1080), (id, 520)], in_env, 0.68), 1.0),
        (0, air(id, [(0, 1200), (0.36, 3000), (id, 1700)], in_env, 0.52), 0.48),
    ))

    # Stage 2 (0.37..1.66 s): howling, crystalline blizzard stream (wide cold howl, NOT a whistling kettle)
    sd = 1.32
    s_env = [(0.00, 0.04), (0.11, 0.94), (0.38, 1.00), (0.86, 0.78), (1.16, 0.30), (sd, 0.004)]
    gust = 0.62 + 0.38 * unit(band(noise(sd), 2.5, 11))
    gale = unit(air(sd, [(0, 340), (0.24, 1280), (0.72, 960), (sd, 380)], s_env, 1.15) * gust)
    cold_sub = unit(band(noise(sd), 45, 220, 2) * curve(sd, s_env) * (0.68 + 0.32 * unit(band(noise(sd), 2, 8))))

    def howl_band(centres, levels, q_oct=0.18):
        c = curve(sd, centres)
        s = shaped(noise(sd), lambda t, f: np.exp(-0.5 * (np.log2(f / c[min(len(c) - 1, int(t * SR))]) / q_oct) ** 2))
        return unit(s * curve(sd, levels))

    howl_env = [(0.00, 0.02), (0.16, 0.86), (0.44, 1.00), (0.88, 0.72), (sd, 0.004)]
    howl1 = howl_band([(0, 360), (0.28, 622), (0.70, 523), (sd, 330)], howl_env, 0.19)
    howl2 = howl_band([(0, 720), (0.36, 1175), (0.78, 988), (sd, 620)], howl_env, 0.16)
    # Crystalline ice-needle shimmer whipping through the gale
    def frost_glint():
        f = u(2400, 6600)
        return struck([(f, 1.0, u(0.016, 0.048)), (f * 1.48, 0.75, u(0.011, 0.032)), (f * 2.18, 0.45, u(0.007, 0.020))], 0.15, 0.0005)
    crystals = scatter(1.18, 76, frost_glint, 1.08)

    # Stage 3 (0.74..1.95 s): unmistakable brittle ice freezing and crackling across the ground
    def ice_ground_crack():
        f = u(1400, 4400)
        return unit(mix(
            (0.0, burst(1300, 9200, 0.0002, u(0.003, 0.009)), 1.05),
            (0.0, struck([(f * k * u(0.95, 1.05), a, u(0.009, 0.032) / (k ** 0.5))
                          for k, a in ((1.0, 1.0), (1.44, 0.88), (2.12, 0.68), (2.96, 0.44))]), 1.05),
            (0.002, crack(u(640, 1180), 3, 0.013), 0.48),
        ))

    ground_freeze = mix(
        (0.00, scatter(0.42, 24, ice_ground_crack, 1.0), 0.86),
        (0.30, scatter(0.84, 58, ice_ground_crack, 1.22), 1.18),
        (0.72, scatter(0.48, 22, ice_ground_crack, 1.45), 0.88),
    )

    storm = mix((0.00, gale, 1.28), (0.00, cold_sub, 0.92), (0.00, howl1, 0.84), (0.00, howl2, 0.56), (0.04, crystals, 0.84))
    raw = mix((0.00, in_air, 0.80), (0.37, warm(storm, 1.48), 1.26), (0.74, ground_freeze, 1.10))
    return trim_fade(room(warm(band(raw, 36, 9000, 2), 1.20), 0.50, 0.15, 6200), 1.96, 0.18)


@sound("breath-light", "a dragon breathes light: a chord that swells, a beam that burns, a glow that fades", 1)
def _(v):
    d = 1.5; swell = curve(d, [(0, 0.01), (0.45, 0.6), (0.6, 1), (1.0, 0.7), (d, 0.004)])
    burn = unit(band(noise(d), 500, 4200) * swell * (0.6 + 0.4 * unit(band(noise(d), 12, 50))))
    chord = unit(sum(np.sin(2 * np.pi * f * k * time(d) + u(0, 6)) for f in (146.8, 220, 293.7, 440) for k in (0.997, 1.003))) * swell
    return room(mix((0, chord, 0.75), (0, burn, 0.6), (0.52, thud(150, 48, 0.14), 0.9), (0.56, shine(1.2, (880, 1174.7, 1760), 0.35, 0.04, 3.01), 0.3)), 1.4, 0.30, 4000)


@sound("breath-grave", "a dragon breathes grave-wind: air drawn in, then a cold howl out of a deep vault", 1)
def _(v):
    d = 1.9
    howl = lambda f, w: unit(shaped(noise(d), lambda t, fr: np.exp(-0.5 * (np.log2(fr / (f * (0.75 + 0.35 * np.exp(-((t - 0.85) / 0.45) ** 2)))) / w) ** 2)) * curve(d, [(0, 0.003), (0.42, 0.02), (0.60, 1), (1.3, 0.7), (d, 0.004)]))
    groan = voice(1.4, [(0, 58), (0.3, 74), (1.4, 46)], [(0, "oo"), (0.3, "oh"), (1.4, "oo")], [(0, 0.02), (0.2, 1), (0.9, 0.6), (1.4, 0.004)], 0.6, 0.4, 0.8, 0.8, 0.08)
    return room(mix((0, air(0.45, [(0, 350), (0.45, 1300)], [(0, 0.02), (0.40, 1), (0.45, 0.05)], 0.8), 0.5), (0, howl(420, 0.14), 1), (0, howl(630, 0.12), 0.6), (0, howl(180, 0.8), 0.9), (0.45, groan, 0.7), (0.45, thud(80, 32, 0.25), 0.6)), 1.4, 0.35, 2400)


@sound("breath-water", "a dragon breathes water: a gulp, then a mighty stream like a breaking wave", 1)
def _(v):
    # Stage 1 (0.00..0.38 s): a massive, dark wet organic gulp (swallowing water into a huge throat, NOT a cartoon bloop)
    gd = 0.36
    # Wet cavernous throat swallow: filtered turbulent liquid drawn back + heavy glottal-pharyngeal glug
    gulp_env = [(0.00, 0.03), (0.06, 0.72), (0.17, 1.00), (0.28, 0.68), (gd, 0.01)]
    glug_src = unit(band(noise(gd), 70, 950, 2) * curve(gd, gulp_env) * (0.48 + 0.52 * unit(band(noise(gd), 12, 42))))
    fc_gulp = curve(gd, [(0, 145), (0.10, 260), (0.20, 340), (0.30, 175), (gd, 110)])
    gulp_cav = unit(shaped(glug_src, lambda sec, fr: (
        1.0 / np.sqrt((1 - (fr / fc_gulp[min(len(fc_gulp) - 1, int(sec * SR))]) ** 2) ** 2 + (fr / (fc_gulp[min(len(fc_gulp) - 1, int(sec * SR))] * 2.4)) ** 2)
        + 0.45 / np.sqrt((1 - (fr / (fc_gulp[min(len(fc_gulp) - 1, int(sec * SR))] * 2.2)) ** 2) ** 2 + (fr / (fc_gulp[min(len(fc_gulp) - 1, int(sec * SR))] * 3.2)) ** 2)
    )))
    gulp_slosh = unit(air(gd, [(0, 240), (0.14, 720), (0.26, 460), (gd, 180)], gulp_env, 0.78)
                      * (0.52 + 0.48 * unit(band(noise(gd), 14, 52))))
    gulp_bubs = scatter(0.32, 22, lambda: bubble(180, 760), 1.15)
    # Deep wet swallow thud/clamp as throat closes before erupting
    gulp_clamp = mix((0.0, thud(122, 48, 0.075, 0.028), 1.0), (0.0, burst(110, 750, 0.008, 0.032), 0.72))
    gulp = unit(mix((0.00, gulp_cav, 1.18), (0.01, gulp_slosh, 0.92), (0.02, gulp_bubs, 0.74), (0.24, unit(gulp_clamp), 0.88)))

    # Stage 2 (0.34..1.92 s): mighty stream surging out like a breaking ocean wave
    wd = 1.58
    w_env = [(0.00, 0.05), (0.08, 0.96), (0.36, 1.00), (0.86, 0.86), (1.28, 0.42), (wd, 0.004)]
    surge_hit = mix(
        (0.00, thud(118, 36, 0.24, 0.058), 1.38),
        (0.00, burst(110, 2200, 0.004, 0.075), 1.18),
    )
    wave_sub = unit(band(noise(wd), 34, 190, 2) * curve(wd, w_env) * (0.64 + 0.36 * unit(band(noise(wd), 2.5, 11))))
    torrent = unit(air(wd, [(0, 320), (0.18, 1280), (0.58, 1980), (1.06, 1120), (wd, 420)], w_env, 1.18)
                   * (0.62 + 0.38 * unit(band(noise(wd), 3.5, 16))))
    spray = unit(air(wd, [(0, 1200), (0.22, 3400), (0.72, 2600), (wd, 1050)], w_env, 0.86)
                 * (0.60 + 0.40 * unit(band(noise(wd), 6, 26))))
    crests = mix(
        (0.02, splash(0.96, 1.65), 1.18),
        (0.36, splash(1.02, 1.48), 1.15),
        (0.76, splash(0.84, 1.25), 0.88),
        (0.06, scatter(1.42, 175, lambda: bubble(200, 1950), 1.15), 0.72),
    )
    wave_stream = mix((0.00, unit(surge_hit), 1.18), (0.00, wave_sub, 1.05), (0.01, torrent, 1.28),
                      (0.02, spray, 0.82), (0.00, crests, 1.08))

    raw = mix((0.00, gulp, 0.94), (0.34, warm(wave_stream, 1.50), 1.32))
    return trim_fade(room(warm(band(raw, 28, 7200, 2), 1.22), 0.50, 0.16, 4000), 1.94, 0.22)


def iron_link_hit(base=440, ring=0.022):
    """One arm-thick forged iron chain link colliding with another: dead, heavy, gritty iron clank (no bell ring)."""
    # Densely clustered, heavily damped inharmonic modes: thick forged iron links damp each other instantly
    ratios = (0.64, 0.91, 1.00, 1.27, 1.54, 1.89, 2.26, 2.71, 3.24, 3.85, 4.62, 5.45)
    parts = [(base * r * u(0.93, 1.07), u(0.50, 1.00) / (r ** 0.35), ring * u(0.55, 1.20) / (r ** 0.45)) for r in ratios]
    iron = struck(parts, ring * 7 + 0.02, 0.00018)
    # Crisp iron-on-iron impact clank + gritty metallic scrape + heavy dead mass thud
    clack = burst(950, 6200, 0.00012, ring * 0.28)
    grit = burst(320, 2200, 0.00025, ring * 0.55)
    heft = thud(base * 0.44, base * 0.16, 0.026, 0.009)
    return unit(mix((0.0, iron, 0.92), (0.0, clack, 1.12), (0.0, grit, 0.95), (0.0, heft, 0.88)))


@sound("wings-great", "one slow beat of leather wings as wide as a house, the air is pushed down", 2)
def _(v):
    d = 0.95
    push = unit(shaped(noise(d), lambda t, f: 1 / np.sqrt(1 + (f / (170 + 1500 * np.exp(-((t - 0.32) / 0.12) ** 2))) ** 3) / (1 + (55 / f) ** 2)) * curve(d, [(0, 0.01), (0.30, 1), (0.42, 0.4), (d, 0.004)]))
    hide = unit(band(noise(0.16), 250, 2600) * curve(0.16, [(0, 0.02), (0.02, 1), (0.16, 0.005)]) * (0.4 + 0.6 * unit(band(noise(0.16), 30, 90))))
    return room(mix((0, push, 1), ((0.27, 0.29)[v], hide, 0.5), (0.30, thud(80, 38, 0.10), 0.6)), 0.6, 0.14, 2200)


@sound("wings-bone", "one slow beat of huge wings of rattling bones and torn skin", 1)
def _(v):
    d = 0.8
    push = unit(band(noise(d), 45, 520) * curve(d, [(0, 0.01), (0.14, 0.5), (0.24, 1), (0.40, 0.4), (d, 0.003)]))
    skin = unit(band(noise(0.45), 400, 2400) * curve(0.45, [(0, 0.01), (0.12, 1), (0.45, 0.005)]) * np.maximum(0, np.sin(2 * np.pi * 27 * time(0.45))) ** 2)
    bone = lambda: struck([(f * u(0.95, 1.05), a, r) for f, a, r in ((780, 1, 0.014), (1330, 0.7, 0.010), (2300, 0.35, 0.006))])
    return room(mix((0, push, 1), (0.12, skin, 0.45), *[(0.26 + 0.045 * i + u(0, 0.015), bone(), 0.34 - 0.04 * i) for i in range(6)]), 0.5, 0.15, 2500)


@sound("step-dragon", "one very heavy clawed foot on earth, with a chain that drags a little in the second", 2)
def _(v):
    w = (1.00, 1.06)[v]

    def talon_dig(f_base):
        return unit(mix(
            (0.00, stone(around(f_base)), 0.78),
            (0.00, wood(around(f_base * 1.15), 0.012), 0.72),
            (0.002, burst(680, 3600, 0.0005, 0.014), 0.92),
            (0.005, soil(), 0.95),
        ))

    pre_air = air(0.075, [(0, 260), (0.075, 95)], [(0, 0.04), (0.06, 1.0), (0.075, 0.2)], 0.85)
    t_hit = 0.048
    claws = mix(
        (t_hit - 0.014, talon_dig(460), 0.82),
        (t_hit - 0.003, talon_dig(540), 0.96),
        (t_hit + 0.012, talon_dig(390), 0.88),
        (t_hit + 0.028, talon_dig(620), 0.66),
    )
    pad_hit = mix(
        (0.00, thud(72 / w, 21 / w, 0.28 * w, 0.068), 1.65),
        (0.00, thud(164 / w, 46 / w, 0.12 * w, 0.032), 1.14),
        (0.00, unit(band(noise(0.32), 55, 620, 2) * fade(0.32, 0.005, 0.072)), 0.96),
        (0.01, scatter(0.42, 34, soil, 1.55), 0.64),
        (0.02, scatter(0.34, 10, pebble, 1.55), 0.36),
    )
    quake = unit(band(noise(0.68), 24, 98, 2) * curve(0.68, [(0, 0.28), (0.05, 1.0), (0.34, 0.56), (0.68, 0.008)])
                 * (0.66 + 0.34 * unit(band(noise(0.68), 4, 13))))

    parts = [(0.0, pre_air, 0.28), (t_hit, unit(pad_hit), 1.36), (t_hit + 0.015, quake, 0.94), (0.0, claws, 0.86)]

    if v == 1:
        # Heavy dead-iron shackle chain dragging briefly across dirt & gravel after the step
        drag_t = 0.20
        drag_links = []
        t_c = 0.0
        for i in range(13):
            frac = i / 13.0
            lvl = (0.52 + 0.48 * np.sin(np.pi * frac)) * u(0.62, 1.0)
            drag_links.append((t_c, iron_link_hit(u(340, 620), u(0.014, 0.024)), lvl))
            t_c += u(0.042, 0.076)
        drag_grit = unit(air(0.76, [(0, 380), (0.28, 900), (0.76, 320)],
                             [(0, 0.04), (0.16, 1.0), (0.56, 0.72), (0.76, 0.006)], 0.85)
                         * (0.55 + 0.45 * unit(band(noise(0.76), 12, 42))))
        drag_dirt = scatter(0.72, 28, lambda: mix((0, soil(), 0.9), (0, pebble(), 0.55)), 1.15)
        chain_drag = unit(mix((0.0, mix(*drag_links), 1.18), (0.0, drag_grit, 0.52), (0.02, drag_dirt, 0.44)))
        parts.append((drag_t, band(chain_drag, 90, 4600, 2), 0.78))

    raw = mix(*parts)
    max_d = 0.94 if v == 0 else 1.18
    return trim_fade(room(warm(band(raw, 24, 4600, 2), 1.56), 0.36, 0.10, 2400), max_d, 0.14)


@sound("chains", "massive iron chain links as thick as an arm pulled tight", 1)
def _(v):
    link = lambda f, r: mix((0, iron_link_hit(f, r), 1), (0, band(metal(f * 3.1, r * 2.6, 12), 900, 6500), 0.45))
    run = [(0.40 * (i / 13) ** 0.8 + u(0, 0.01), link(u(420, 700), 0.022), 0.35 + 0.03 * i) for i in range(13)]
    return room(mix(*run, (0.52, link(330, 0.05), 1.3), (0.52, thud(140, 52, 0.07), 0.6), (0.60, link(520, 0.035), 0.5), (0.55, creak(0.5, [(0, 48), (0.5, 20)], 700), 0.15)), 0.6, 0.16, 4000)


def dino_throat(d, pitch_pts, env_pts, snout_pts, grit=0.78, sub_lvl=0.95):
    """Great reptile / crocodilian-dinosaur throat: coarse irregular low pulse train through a dark chest & scaly snout cavity."""
    over = 4
    n = size(d) * over
    f_base = curve(d, pitch_pts)
    # Heavy organic pulse-to-pulse instability (coarse reptilian tissue slaps, zero smooth synth)
    f = f_base * (1.0 + 0.08 * grit * unit(band(noise(d), 3, 22)) + 0.16 * grit * unit(band(noise(d), 24, 95)))
    f = np.repeat(np.maximum(f, 16.0), over)
    ph = np.cumsum(f) / (SR * over)
    cyc = ph.astype(int)
    p = ph - cyc
    top = cyc[-1] + 2
    # Irregular pulse strength + subharmonic period-doubling rattle
    amp = (1.0 + 0.55 * grit * R.uniform(-1, 1, top)) * (1.0 - 0.38 * grit * (np.arange(top) % 2))
    # Smooth, dark, meaty asymmetric glottal thump per cycle (bandlimited, zero aliasing fizz)
    pw = np.clip(0.32 + 0.14 * R.uniform(-1, 1, top), 0.18, 0.48)[cyc]
    pulse = np.where(p < pw, np.sin(np.pi * p / pw) ** 2, 0.0) * amp[cyc]
    snap = np.diff(pulse, prepend=0)
    spec = np.fft.rfft(snap)
    spec[len(spec) // over:] = 0
    src = unit(np.fft.irfft(spec, n)[::over])

    # Add coarse pharyngeal breath-gravel modulated directly by the vocal-fold pulses
    gravel = unit(band(noise(d), 140, 2600, 2)) * (0.28 + 0.72 * np.abs(pulse[::over]))
    raw_src = src + (0.55 + 0.45 * grit) * gravel

    # Dark reptilian chest + pharyngeal + scaly snout cavities (MUCH darker than human/lion vowels)
    c_snout = curve(d, snout_pts)
    body = shaped(raw_src, lambda sec, fr: (
        1.15 / np.sqrt((1 - (fr / 108.0) ** 2) ** 2 + (fr / (108.0 * 1.9)) ** 2)
        + 0.95 / np.sqrt((1 - (fr / c_snout[min(len(c_snout) - 1, int(sec * SR))]) ** 2) ** 2 + (fr / (c_snout[min(len(c_snout) - 1, int(sec * SR))] * 2.2)) ** 2)
        + 0.52 / np.sqrt((1 - (fr / (c_snout[min(len(c_snout) - 1, int(sec * SR))] * 2.35)) ** 2) ** 2 + (fr / (c_snout[min(len(c_snout) - 1, int(sec * SR))] * 2.8)) ** 2)
    ) / np.sqrt(1 + (fr / 2200.0) ** 4))

    # Deep felt sub-thoracic vibration following the same pitch contour
    sub_ph = 2 * np.pi * np.cumsum(np.maximum(f_base, 18.0)) / SR
    sub = unit(band((np.sin(sub_ph) + 0.65 * np.sin(sub_ph * 0.52 + 0.4) + 0.42 * np.sin(sub_ph * 2.0 + 0.9))
                    * (0.68 + 0.32 * unit(band(noise(d), 4, 20))), 20, 180, 2))

    env = curve(d, env_pts)
    combined = mix((0.0, unit(body) * env, 1.18), (0.0, sub * env, sub_lvl))
    return unit(np.tanh(unit(combined) * 1.85))


@sound("hurt-dinosaur", "a great reptile is hurt: a deep, throaty bark", 3)
def _(v):
    # Explosive, deep, throaty crocodilian/tyrant bark (<= 0.7 s): sharp rising-then-snapping guttural bark with scaly pharyngeal rasp
    d, f_start, f_pk, f_end, s_hi, s_lo = (
        (0.50, 68.0, 108.0, 40.0, 560.0, 260.0),
        (0.60, 58.0, 92.0, 34.0, 480.0, 225.0),
        (0.43, 76.0, 118.0, 46.0, 620.0, 290.0),
    )[v]
    f_start = around(f_start, 0.04)
    f_pk = around(f_pk, 0.04)
    f_end = around(f_end, 0.04)
    p_pts = [(0.00, f_start), (0.045, f_pk), (0.14, f_pk * 0.86), (0.30, f_end * 1.18), (d, f_end)]
    s_pts = [(0.00, s_lo * 1.15), (0.045, s_hi), (0.18, s_hi * 0.82), (d, s_lo)]
    env = [(0.00, 0.06), (0.016, 1.00), (0.13, 0.92), (0.28, 0.50), (d * 0.80, 0.18), (d, 0.003)]

    bark_low = dino_throat(d, p_pts, env, s_pts, grit=0.84, sub_lvl=0.68)
    # Throaty open-snout reptilian bark layer (guttural pharyngeal bite in 260..1600 Hz)
    bark_bite = band(voice(d, [(t, f * 1.35) for t, f in p_pts], [(0, "uh"), (0.05, "ah"), (0.18, "er"), (d, "oh")],
                           env, 0.48, 0.92, 1.10, 0.96, 0.56), 240, 1850, 2)
    punch = mix(
        (0.00, thud(132, 44, 0.058, 0.018), 0.78),
        (0.00, burst(180, 1750, 0.0012, 0.026), 0.98),
    )
    throat_air = unit(air(d * 0.74, [(0, 420), (0.04, around(1180)), (d * 0.74, 380)],
                          [(0, 0.06), (0.018, 1.0), (d * 0.42, 0.42), (d * 0.74, 0.005)], 0.65)
                      * (0.55 + 0.45 * unit(band(noise(d * 0.74), 30, 105))))

    raw = mix((0.0, unit(punch), 0.66), (0.0, bark_low, 1.18), (0.004, unit(bark_bite), 0.86), (0.008, throat_air, 0.56))
    return trim_fade(room(warm(band(raw, 28, 3400, 2), 1.46), 0.32, 0.11, 2000), 0.66, 0.08)


@sound("fall-dinosaur", "a great reptile falls: a groan and a heavy fall", 2)
def _(v):
    # Stage 1 (0.00..0.82 s): deep coarse failing reptilian groan -> Stage 2 (0.66..1.56 s): massive multi-ton body crash onto earth
    gd = (0.82, 0.76)[v]
    f0 = around((54.0, 48.0)[v], 0.04)
    p_pts = [(0.00, f0 * 1.12), (0.10, f0 * 1.20), (0.38, f0 * 0.78), (gd, f0 * 0.46)]
    s_pts = [(0.00, 360), (0.12, 410), (0.45, 290), (gd, 195)]
    env = [(0.00, 0.04), (0.07, 0.96), (0.30, 1.00), (0.58, 0.64), (gd, 0.004)]

    groan = dino_throat(gd, p_pts, env, s_pts, grit=0.76, sub_lvl=0.98)
    exhale = unit(air(gd, [(0, 360), (0.16, 620), (gd, 220)], env, 0.78) * (0.64 + 0.36 * unit(band(noise(gd), 6, 28))))

    hit_t = (0.66, 0.60)[v]
    impact = mix(
        (0.00, thud(78, 20, 0.32, 0.072), 1.72),
        (0.00, thud(178, 48, 0.13, 0.032), 1.20),
        (0.00, burst(38, 1200, 0.002, 0.085), 1.24),
        (0.004, stone(around(175)), 0.66),
        (0.02, scatter(0.52, 44, soil, 1.55), 0.86),
        (0.035, scatter(0.42, 14, pebble, 1.55), 0.44),
        # Heavy secondary tail/head thud hitting earth
        (0.18, thud(96, 34, 0.14, 0.042), 0.78),
        (0.18, burst(85, 1050, 0.004, 0.044), 0.66),
    )
    quake = unit(band(noise(0.74), 22, 98, 2) * curve(0.74, [(0, 0.32), (0.05, 1.0), (0.36, 0.60), (0.74, 0.008)])
                 * (0.64 + 0.36 * unit(band(noise(0.74), 3.5, 14))))

    raw = mix((0.0, groan, 1.12), (0.02, exhale, 0.48), (hit_t, warm(impact, 1.85), 1.44), (hit_t + 0.02, quake, 1.02))
    return trim_fade(room(warm(band(raw, 22, 3600, 2), 1.38), 0.50, 0.14, 1800), 1.56, 0.18)


@sound("roar-dinosaur", "the great tyrant lizard: lower and rougher than a dragon, nearly a rumble one feels", 1)
def _(v):
    # Colossal tyrant lizard bellow (<= 1.6 s): MUCH lower and rougher than roar-dragon — visceral sub-felt rumble + coarse scaly throat rattle
    d = 1.48
    # Starts in a sub-felt 24-28 Hz seismic chest throb, swells into a brutally rough 34-46 Hz crocodilian/tyrant bellow, sinks back into earth-rumble
    p_low = [(0.00, 25.0), (0.20, 28.0), (0.38, 43.0), (0.64, 46.0), (0.98, 35.0), (1.26, 26.0), (d, 21.0)]
    p_gravel = [(0.00, 38.0), (0.22, 44.0), (0.40, 74.0), (0.68, 78.0), (1.02, 56.0), (d, 32.0)]
    s_pts = [(0.00, 190.0), (0.24, 240.0), (0.42, 370.0), (0.72, 340.0), (1.06, 250.0), (d, 175.0)]
    env_main = [(0.00, 0.06), (0.14, 0.72), (0.34, 1.00), (0.74, 0.96), (1.08, 0.62), (1.32, 0.24), (d, 0.004)]
    env_gravel = [(0.00, 0.02), (0.22, 0.28), (0.40, 1.00), (0.76, 0.88), (1.10, 0.42), (d, 0.003)]

    # Layer 1: Primary seismic, ultra-rough tyrant throat bellow (almost every vocal-fold pulse felt in the gut)
    bellow = dino_throat(d, p_low, env_main, s_pts, grit=0.92, sub_lvl=1.22)
    # Layer 2: Coarse dark scaly pharyngeal rattle register (band-limited 90..1500 Hz, raw rough texture, zero high screech)
    rattle = band(dino_throat(d, p_gravel, env_gravel, [(t, c * 1.35) for t, c in s_pts], grit=0.96, sub_lvl=0.25), 95, 1650, 2)
    # Layer 3: Visceral infrasound / sub-bass chest rumble that literally vibrates the ground (22..95 Hz)
    t = time(d)
    f_sub = curve(d, p_low)
    sub_pulse = 0.65 + 0.35 * np.sin(2 * np.pi * np.cumsum(f_sub) / SR)
    felt_rumble = unit(band(noise(d), 22, 96, 2) * curve(d, env_main) * sub_pulse)
    # Layer 4: Dark heavy hot breath forced out of massive jaws (kept deep & rough, no high hiss)
    jaw_wind = unit(air(d, [(0, 170), (0.38, 420), (0.85, 340), (d, 155)], env_gravel, 0.82)
                    * (0.55 + 0.45 * unit(band(noise(d), 14, 48))))
    chest_thump = thud(74, 22, 0.22, 0.068)

    raw = mix((0.00, bellow, 1.32), (0.00, unit(rattle), 0.78), (0.00, felt_rumble, 0.92),
              (0.02, jaw_wind, 0.62), (0.28, chest_thump, 0.68))
    # Dark outdoor weight (heavy ground reflection, NOT bright canyon echo)
    return trim_fade(room(warm(band(raw, 20, 2400, 2), 1.54), 0.56, 0.16, 1150), 1.58, 0.20)


# Recruiting: the tavern's door, the yard, and a greeting for each of the four levels

def pluck(f, ring=0.5): return struck([(f, 1, ring), (f * 2.001, 0.5, ring * 0.6), (f * 3.003, 0.3, ring * 0.4), (f * 4.01, 0.14, ring * 0.25), (f * 5.02, 0.06, ring * 0.15)], ring * 5, 0.001)
def mugs(): return mix((0, wood(u(300, 360), 0.03), 1), (0, thud(170, 90, 0.035), 0.7), (0.004, burst(600, 4000, 0.0005, 0.008), 0.4), (0.11 + u(0, 0.03), wood(u(240, 290), 0.035), 0.85), (0.115, thud(150, 80, 0.04), 0.7))
def horn(d, f, level=1.0, bright=0.36): l = [(0, 0.02), (0.07, 1), (d * 0.7, 0.75), (d, 0.004)]; return mix((0, brass(d, [(0, f * 0.975), (0.05, f), (d, f)], l, bright), level), (0.012, brass(d, [(0, f * 0.98), (0.05, f * 1.004), (d, f * 1.004)], l, bright - 0.05), 0.6 * level))


@sound("door-opens", "the tavern's door: the latch lifts, the hinges creak, it knocks against the wall", 1)
def _(v): return room(mix((0, metal(1300, 0.018, 7), 0.5), (0.03, wood(190, 0.03), 0.6), (0.16, creak(0.85, [(0, 16), (0.3, 46), (0.85, 22)], 330), 0.55), (0.2, creak(0.7, [(0, 9), (0.7, 20)], 140), 0.35), (1.02, wood(120, 0.05), 0.5), (1.02, thud(110, 60, 0.05), 0.45)), 0.7, 0.16, 3000)


@sound("recruit-common", "a common unit is greeted: mugs knock on the table, two notes of a lute", 1)
def _(v): return room(mix((0, mugs(), 0.9), (0.30, pluck(196.0), 0.7), (0.52, pluck(293.7, 0.7), 0.8)), 0.7, 0.15, 3500)


@sound("recruit-uncommon", "an uncommon unit is greeted: mugs, and a lute runs up to a chord", 1)
def _(v): return room(mix((0, mugs(), 0.8), (0.28, pluck(196.0), 0.7), (0.44, pluck(246.9), 0.7), (0.60, pluck(293.7), 0.75), (0.80, pluck(392.0, 0.9), 0.9), (0.81, pluck(293.7, 0.9), 0.5), (0.82, pluck(196.0, 0.9), 0.5), (0.80, shine(0.9, (1568,), 0.25, 0, 3.01), 0.12)), 0.9, 0.18, 3500)


@sound("recruit-rare", "a rare unit is greeted: the room falls quiet for a horn call", 1)
def _(v):
    hit = mix((0, thud(170, 48, 0.19, 0.055), 1.25), (0, burst(180, 3600, 0.0008, 0.035), 0.65), (0.006, metal(1450, 0.045, 9), 0.32))
    rise = air(0.72, [(0, 210), (0.5, 820), (0.72, 1320)], [(0, 0.01), (0.46, 0.26), (0.68, 1), (0.72, 0.02)], 0.46)
    chord = mix((0, horn(1.15, 196.0, 0.8, 0.34), 0.55), (0.08, horn(1.25, 246.9, 0.85, 0.34), 0.62),
                (0.16, horn(1.35, 293.7, 0.9, 0.35), 0.72), (0.18, pluck(146.8, 1.0), 0.38),
                (0.28, shine(1.0, (1174.7, 1760), 0.38, 0.10, 3.01), 0.14))
    return room(mix((0, hit, 1), (0, rise, 0.38), (0.05, chord, 0.92)), 1.5, 0.25, 3000)


@sound("recruit-omen", "before a rare or legendary unit shows: three drum beats and a rising breath, while the door is still shut", 1)
def _(v): return room(mix((0, thud(90, 34, 0.30, 0.06), 1.0), (0, burst(50, 500, 0.004, 0.10), 0.4), (0.6, thud(90, 34, 0.30, 0.06), 0.9), (1.2, thud(84, 30, 0.40, 0.06), 1.2), (1.2, burst(50, 600, 0.004, 0.14), 0.5), (0.1, air(1.2, [(0, 300), (1.1, 2400), (1.2, 2400)], [(0, 0.01), (1.1, 1), (1.2, 0.02)], 0.7), 0.14)), 1.2, 0.25, 2600)


@sound("recruit-legendary", "a legendary unit is greeted as its card lands: a great blow, deep horns, drums that press on, then all horns and voices at once", 1)
def _(v):
    blow = lambda k: mix((0, thud(112 * k, 34 * k, 0.36, 0.055), 1.6), (0, burst(65, 1250, 0.002, 0.10), 0.8), (0.008, metal(980, 0.075, 8), 0.26))
    low = mix((0, horn(1.5, 73.4, 1, 0.42), 1), (0.02, horn(1.5, 110.0, 1, 0.40), 0.8), (0.5, horn(0.95, 146.8, 1, 0.38), 0.6))
    press = mix(*[(at, thud(96, 40, 0.10, 0.04), 0.45 + 0.4 * at) for at in (0.50, 0.72, 0.90, 1.04, 1.15)])
    rise = air(1.25, [(0, 200), (1.2, 2200), (1.25, 2400)], [(0, 0.01), (0.7, 0.2), (1.18, 1), (1.25, 0.02)], 0.6)
    # The climax, 1.25 s after the blow; HAIL in game/collect.blood lets the light swell with it.
    horns = [(0.012 * n, horn(3.9, f, 1, 0.42), l) for n, (f, l) in enumerate(((73.4, 1), (110.0, 0.8), (146.8, 0.9), (185.0, 0.6), (220.0, 0.7), (293.7, 0.75)))]
    choir = [(0.03, voice(4.4, [(0, f * 0.985), (0.25, f), (4.4, f)], [(0, "oh"), (0.4, "ah"), (4.4, "ah")], [(0, 0.02), (0.3, 1), (2.6, 0.8), (4.4, 0.004)], 1.0, 0.1, 0.3, 0.6), 0.30) for f in (146.8, 185.0, 220.0, 293.7)]
    climax = mix((0, blow(0.9), 1.3), *horns, *choir, (0.10, shine(3.0, (587.3, 740.0, 880, 1174.7, 1480), 0.9, 0.11, 3.01), 0.26))
    return room(mix((0, blow(1), 1.2), (0.03, low, 0.8), (0, press, 1), (0, rise, 0.30), (1.25, climax, 1)), 2.6, 0.32, 3000)


@sound("tavern-room", "the tavern at night: low talk, a fire, a mug set down; repeats", 1, loop=6.0)
def _(v):
    talk = [(u(0, 5.2), voice(d, [(0, f), (d * 0.5, f * u(0.9, 1.15)), (d, f * u(0.75, 0.95))], [(0, a), (d, b)], [(0, 0.02), (d * 0.3, 1), (d, 0.01)], u(0.9, 1.15), u(0.3, 0.7), 0.5, 0.4), u(0.25, 0.8))
            for _ in range(46) for d, f, a, b in [(u(0.14, 0.42), u(85, 170), list(VOWELS)[int(u(0, 8.99))], list(VOWELS)[int(u(0, 8.99))])]]
    return room(mix((0, band(mix(*talk), 120, 1500), 1), (0, crackle(6.0, 9), 0.10), (0, flame(6.0, [(0, 0.8), (3, 1), (6.0, 0.8)]), 0.10), (2.1, mugs(), 0.10), (4.6, wood(260, 0.03), 0.07), (6.0, np.zeros(16), 0)), 0.9, 0.35, 2200)


@sound("yard-night", "the yard behind the tavern at night: wind, crickets, the sign swings; repeats", 1, loop=6.0)
def _(v):
    chirp = lambda f: mix(*[(i * 0.021, tone(0.012, f, [(0, 0.01), (0.004, 1), (0.012, 0.01)]), 1) for i in range(4)])
    return mix((0, air(6.0, [(0, 380), (2.2, 620), (4.4, 340), (6.0, 380)], [(0, 0.5), (2.0, 1), (4.3, 0.4), (6.0, 0.5)], 1.2), 1), *[(t + u(0, 0.1), chirp(f), l) for f, l, n in ((4300, 0.05, 9), (3900, 0.03, 7)) for t in np.linspace(0.1, 5.5, n)], (3.0, creak(0.5, [(0, 12), (0.5, 20)], 420), 0.05), (6.0, np.zeros(16), 0))


# How loud each seems, by the start of its name: `loudness` in synth.py, in dB. The game plays them all alike, and the music
# is at -18 beside them. A blow is louder than the cry it causes, a fall louder than a blow, and feet stay below all of it.
LEVELS = {
    "ui-hover": -56, "ui-click": -28, "ui-error": -14, "order-given": -18, "select-squad": -21, "mark": -19, "card-flip": -25, "timer-low": -20, "coins": -16,
    "turn-": -15.5, "shrine-": -13, "bowl-full": -13, "wave-comes": -12, "oath-": -15, "tunnel": -14.5,
    "step-giant": -19.5, "step-dragon": -18.5, "step-iron": -19, "step-insects": -22.5, "step-buzz": -22, "step-hover": -22, "step-": -21.5, "wings-": -18.5,
    "blade-": -11, "spear-": -11, "blunt-": -11, "claws-": -11, "arrow-hit": -12, "bullet-hit": -12, "great-hit": -11, "boulder-hit": -12.5, "engine-hit": -13, "magic-hit": -12, "fire": -12, "ice-hit": -12, "water-hit": -11,
    "cannon-shot": -9, "lightning": -11, "gun-shot": -11.5, "arrow-shot": -14,
    "hurt-dragon": -13, "hurt-": -17, "fall-dragon": -11.5, "fall-giant": -13, "fall-": -14.5, "squad-lost": -8.5, "engine-breaks": -11,
    "powder-explodes": -8.5, "tower-collapse": -9.5, "wall-collapse": -10.5, "roar-": -10.5, "breath-": -10, "chains": -16, "heal": -14.5, "rally-horn": -12, "war-cry": -12,
    "door-opens": -18, "recruit-common": -13, "recruit-uncommon": -12.3, "recruit-rare": -11, "recruit-omen": -14, "recruit-legendary": -9.5, "tavern-room": -24, "yard-night": -26,
}


def level(name): return next((l for start, l in LEVELS.items() if name.startswith(start)), -13)


# Sounds that some squads have for themselves

@sound("great-hit", "a giant, a tree or a ram strikes: a blow as heavy as a horse", 3)
def _(v):
    w = (1, 1.1, 0.92)[v]
    return room(mix((0, air(0.14, [(0, 200), (0.14, 900)], [(0, 0.01), (0.12, 1), (0.14, 0.1)], 1.1), 0.4), (0.12, thud(150 / w, 38 / w, 0.16, 0.035), 1.4), (0.12, burst(90, 2200, 0.0008, 0.035), 1.1), (0.123, crack(260 / w, 7, 0.04), 0.7), (0.13, scatter(0.4, 24, soil, 1.7), 0.5), (0.27, thud(85 / w, 40 / w, 0.08), 0.4)), 0.5, 0.12, 1800)


@sound("bullet-hit", "a lead ball strikes", 2)
def _(v):
    return room(mix((0, burst(1500, 9000, 0.0002, 0.005), 0.8), (0, thud(240, 80, 0.035, 0.010), 1), (0.001, burst(300, 2600, 0.0004, 0.014), 1), (0.004, metal(around(2300), 0.03, 8), 0.16), (0.02, scatter(0.12, 8, soil, 1.6), 0.3)), 0.25, 0.08, 3000)


@sound("engine-hit", "a siege engine is struck: beams split, iron rattles", 2)
def _(v):
    split = lambda f: mix((0, burst(600, 7000, 0.0003, 0.008), 1), (0, crack(f, 9, 0.05), 1))
    return room(mix((0, thud(130, 50, 0.09), 1), (0, split(around(420)), 1), (0.05, metal(around(1100), 0.10, 14), 0.30), (0.08, split(620), 0.5), (0.12, scatter(0.45, 14, lambda: wood(u(350, 900), 0.014), 1.5), 0.55), (0.15, scatter(0.4, 5, lambda: metal(u(1200, 2400), 0.05, 9), 1.4), 0.2)), 0.45, 0.12, 3500)


@sound("squad-lost", "the last of a squad falls: two drum beats under two falling notes of a low horn", 2)
def _(v):
    f = (62, 58)[v]; drum = lambda k: mix((0, thud(f * 2.6 * k, f * k, 0.16, 0.03), 1.3), (0, struck([(f * 1.59 * k, 0.6, 0.12), (f * 2.14 * k, 0.4, 0.09)]), 0.5), (0, burst(150, 1500, 0.001, 0.02), 0.5))
    horn = lambda p, d: mix(*[(0, brass(d, [(0, p * k * 1.01), (d, p * k * 0.985)], [(0, 0.01), (0.04, 1), (d * 0.5, 0.65), (d, 0.004)], 0.45), l) for k, l in ((1, 1), (0.5, 0.6))])
    return room(mix((0, drum(1.15), 0.7), (0, horn(293.7, 0.30), 0.75), (0.24, drum(1), 0.9), (0.24, horn(220, 0.85), 1)), 1.1, 0.24, 2600)


@sound("step-iron", "something of iron as big as a house walks; repeats", 2, loop=1.3)
def _(v):
    boom = band(metal(around(120), 0.11, 30), 90, 2200)
    return room(mix((0.03, thud(100, 32, 0.20, 0.04), 1.4), (0.03, burst(80, 1800, 0.001, 0.06), 1), (0.03, boom, 0.55), (0.05, crack(around(260), 6, 0.05), 0.35), (0.06, scatter(0.45, 26, soil, 1.6), 0.5), *[(u(0.4, 1.0), band(metal(u(400, 800), 0.04, 10), 300, 3500), u(0.04, 0.12)) for _ in range(5)]), 0.5, 0.12, 2000)


@sound("step-buzz", "a swarm on thin wings hangs in the air; repeats", 2, loop=1.0)
def _(v):
    d = 1.0; t = time(d); s = np.zeros(len(t))
    for _ in range(12):  # whole turns only, so that it repeats
        p = 2 * np.pi * round(u(105, 190)) * t + u(2, 7) * np.sin(2 * np.pi * t * round(u(1, 3)) + u(0, 6)) + 0.9 * unit(band(noise(d), 3, 60))
        near = 0.15 + np.maximum(0, np.sin(np.pi * t * round(u(1, 2)) + u(0, 3.14))) ** 4
        wing = np.maximum(0, np.sin(p)) ** 3
        s += near * u(0.5, 1) * (0.45 * wing + 0.8 * wing * unit(band(noise(d), 300, 4500)))
    return unit(band(s, 150, 4000))


@sound("step-hover", "something without weight drifts past: a breath of wind with a faint glint; repeats", 2, loop=1.4)
def _(v):
    d = 1.4; wind = lambda c, w: air(d, [(0, c * 0.8), (0.7, c * 1.3), (d, c * 0.8)], [(0, 0.02), (0.6, 1), (d, 0.02)], w)
    return mix((0, wind(520, 0.5), 1), (0, wind(1500, 0.35), 0.35), (0.25, shine(1.1, (1174.7, 1568.0, 1760.0), 0.35, 0.16, 3.01), 0.10))


@sound("hurt-stone", "someone of living stone is struck: rock chips and a grinding groan", 2)
def _(v):
    d = 0.5; grind = unit(band(noise(d), 90, 700) * (0.4 + 0.6 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(curve(d, [(0, 46), (d, 26)])) / SR))) * curve(d, [(0, 0.1), (0.05, 1), (0.3, 0.6), (d, 0.004)]))
    return room(mix((0, thud(170, 70, 0.05), 0.8), (0, stone(around(420)), 1), (0, burst(300, 5200, 0.0004, 0.014), 0.9), (0.02, grind, 0.8), (0.06, scatter(0.4, 12, pebble, 1.7), 0.4)), 0.35, 0.10, 3000)


@sound("fall-stone", "someone of living stone breaks apart", 2)
def _(v):
    d = 0.7; grind = unit(band(noise(d), 60, 500) * (0.4 + 0.6 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(curve(d, [(0, 40), (d, 17)])) / SR))) * curve(d, [(0, 0.1), (0.05, 1), (0.5, 0.7), (d, 0.004)]))
    return room(mix((0, burst(250, 5000, 0.0004, 0.02), 0.9), (0, stone(300), 0.8), (0.02, grind, 0.8), (0.55, thud(105, 36, 0.18, 0.05), 1.3), (0.55, burst(90, 1500, 0.002, 0.06), 1), (0.57, scatter(0.25, 9, lambda: stone(u(180, 420)), 1.4), 0.8), (0.60, scatter(0.8, 34, pebble, 1.8), 0.5)), 0.5, 0.13, 2600)


@sound("hurt-wood", "a walking tree is struck: the trunk splits, leaves shake", 2)
def _(v):
    rustle = lambda d: unit(band(noise(d), 1800, 6500) * curve(d, [(0, 0.02), (0.08, 1), (d, 0.004)]) * (0.4 + 0.6 * unit(band(noise(d), 18, 60))))
    return room(mix((0, thud(130, 48, 0.10), 1), (0, wood(around(150), 0.05), 0.8), (0, burst(400, 6000, 0.0004, 0.012), 0.9), (0.003, crack(around(380), 12, 0.10), 1), (0.10, crack(around(520), 8, 0.16), 0.6), (0.08, rustle(0.6), 0.28)), 0.5, 0.12, 3200)


def neigh(d, f, level, shake=11):
    """A horse: a cry from a long throat that shakes as it falls."""
    t = np.arange(0, d + 0.01, 0.01); p = np.interp(t, [0, 0.10, d * 0.4, d], [f * 0.75, f * 1.5, f * 1.3, f * 0.55]) * (1 + 0.10 * np.clip((t - 0.12) / 0.1, 0, 1) * np.sin(2 * np.pi * shake * t))
    return voice(d, list(zip(t, p)), [(0, "eh"), (0.12, "ae"), (d * 0.6, "eh"), (d, "uh")], level, 0.80, 0.35, 0.6, 0.9, 0.12)


@sound("hurt-horse", "a horse is hurt: it snorts and stamps", 2)
def _(v):
    d = (0.60, 0.52)[v]
    snort = unit(shaped(noise(d), lambda t, f: np.exp(-0.5 * (np.log2(f / (520 + 700 * np.exp(-t / 0.10))) / 1.0) ** 2)) * curve(d, [(0, 0.03), (0.04, 1), (0.22, 0.45), (d, 0.003)]) * (0.35 + 0.65 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(curve(d, [(0, 30), (d, 15)])) / SR)) ** 0.7))
    hoof = lambda: mix((0, thud(140, 55, 0.055), 1), (0, burst(150, 1400, 0.001, 0.022), 0.8), (0.01, scatter(0.14, 9, soil, 1.5), 0.5))
    return room(mix((0, snort, 1), (0.36, hoof(), 0.8), (0.50, hoof(), 0.55)), 0.35, 0.10, 3200)


@sound("fall-horse", "a horse and its rider go down", 2)
def _(v):
    hoof = lambda w: mix((0, thud(150, 62, 0.04), w), (0, burst(200, 1800, 0.001, 0.018), 0.8 * w))
    snort = unit(band(noise(0.4), 350, 2200) * curve(0.4, [(0, 0.03), (0.03, 1), (0.4, 0.003)]) * (0.45 + 0.55 * np.maximum(0, np.sin(2 * np.pi * 27 * time(0.4)))))
    return room(mix((0, hoof(1), 0.6), (0.09, hoof(1), 0.7), (0.21, hoof(1), 0.6), (0.05, snort, 0.55), (0.34, thud(105, 38, 0.16, 0.04), 1.4), (0.34, burst(80, 1300, 0.002, 0.06), 1), (0.36, scatter(0.4, 10, lambda: metal(u(800, 2300), 0.06, 11), 1.5), 0.4), (0.40, scatter(0.5, 34, soil, 1.6), 0.5), (0.62, body(1.1, 0.15), 0.6)), 0.5, 0.12, 3000)


@sound("hurt-spirit", "a ghost is hurt: a cold breath torn in two", 2)
def _(v):
    d = 0.55; f = (330, 290)[v]
    sigh = voice(d, [(0, f), (0.08, f * 1.25), (d, f * 0.7)], [(0, "oo"), (0.1, "oh"), (d, "oo")], [(0, 0.02), (0.05, 1), (0.3, 0.5), (d, 0.004)], 1.0, 0.05, 1.6, 0.3)
    return room(mix((0, sigh, 0.7), (0.04, np.roll(sigh, 300), 0.4), (0, air(d, [(0, 700), (0.1, 1900), (d, 600)], [(0, 0.02), (0.06, 1), (d, 0.004)], 0.5), 0.8)), 1.0, 0.5, 2600)


@sound("fall-spirit", "a ghost goes out: a long sigh that thins to nothing", 2)
def _(v):
    d = 1.1; f = (310, 270)[v]
    sigh = voice(d, [(0, f), (0.12, f * 1.15), (d, f * 0.5)], [(0, "oh"), (0.4, "oo"), (d, "oo")], [(0, 0.02), (0.08, 1), (0.5, 0.45), (d, 0.003)], 1.0, 0.05, 1.8, 0.3)
    return room(mix((0, sigh, 0.7), (0.03, sigh, 0.4), (0, air(d, [(0, 600), (0.15, 1700), (d, 350)], [(0, 0.02), (0.1, 1), (d, 0.003)], 0.5), 0.8)), 1.3, 0.55, 2400)


@sound("build-up", "a low wall goes up: a hammer on stakes, stones set down", 1)
def _(v):
    knock = lambda k: mix((0, burst(900, 9000, 0.0002, 0.006), 0.9), (0, wood(around(360 * k), 0.035), 1), (0, wood(around(190 * k), 0.05), 0.7), (0, thud(150, 62, 0.05), 0.8), (0.002, metal(around(2600), 0.03, 7), 0.15))
    slab = lambda f: mix((0, stone(f), 1), (0, stone(f * 1.7), 0.6), (0, thud(130, 50, 0.07), 0.9), (0, burst(250, 5500, 0.0006, 0.014), 0.9), (0.03, unit(band(noise(0.22), 500, 3800) * curve(0.22, [(0, 0.05), (0.03, 1), (0.22, 0.004)])), 0.3))
    return room(mix((0, knock(1), 0.8), (0.27, knock(1.05), 1), (0.51, knock(1.1), 0.9), (0.88, slab(360), 1), (1.12, slab(300), 0.8), (0.92, scatter(0.4, 18, pebble, 1.7), 0.3)), 0.5, 0.14, 4000)


@sound("hex", "a curse settles on someone: a dark breath drawn backwards, then a low knock", 1)
def _(v):
    d = 0.62; whisper = unit(band(noise(d), 500, 3800) * (0.3 + 0.7 * np.maximum(0, np.sin(2 * np.pi * 9 * time(d)))) * curve(d, [(0, 0.01), (0.55, 1), (d, 0.02)]))
    low = tone(d + 0.5, [(0, 98), (0.6, 92.5), (d + 0.5, 69)], [(0, 0.01), (0.55, 1), (d + 0.5, 0.004)], (1, 0.6, 0.45, 0.3, 0.2)) + tone(d + 0.5, [(0, 103.8), (0.6, 98), (d + 0.5, 73)], [(0, 0.01), (0.55, 0.9), (d + 0.5, 0.004)], (1, 0.6, 0.4, 0.3))
    return room(mix((0, whisper, 0.6), (0, unit(low), 0.8), (0.60, thud(120, 46, 0.12), 1), (0.60, burst(150, 1500, 0.001, 0.02), 0.4)), 1.0, 0.3, 2400)


@sound("skull-howl", "a wooden throwing arm, then a skull howls through the air like wind in a bottle", 1)
def _(v):
    arm = mix((0, air(0.16, [(0, 260), (0.12, 900), (0.16, 500)], [(0, 0.02), (0.11, 1), (0.16, 0.05)], 1.0), 0.7), (0.12, wood(140, 0.05), 1.1), (0.12, thud(150, 60, 0.07), 1), (0.125, crack(320, 5, 0.03), 0.5))
    d = 1.3
    howl = lambda f, w: unit(shaped(noise(d), lambda t, fr: np.exp(-0.5 * (np.log2(fr / (f * (1.25 - 0.55 * t / d + 0.05 * np.sin(2 * np.pi * 6 * t)))) / w) ** 2)) * curve(d, [(0, 0.01), (0.12, 1), (0.6, 0.5), (d, 0.003)]))
    return room(mix((0, unit(arm), 1), (0.15, howl(560, 0.05), 0.8), (0.15, howl(840, 0.06), 0.4), (0.15, howl(400, 0.5), 0.3), (0.2, scatter(0.5, 6, lambda: bone_click(u(1100, 1700), 0.004), 1.3), 0.25)), 1.1, 0.32, 2600)


def finish(x, target, loop, drive):
    if loop:  # the end is laid over the start, so it repeats without a gap
        n = size(loop); rest = x[n:]; x = np.pad(x, (0, n))[:n]; x[:min(n, len(rest))] += rest[:n]
        x = band(x, 28, 20000)
    else:
        x = band(np.pad(x, SR), 28, 20000)[SR // 2:-SR // 2]  # the filter runs round in a circle, so silence keeps the end off the start
        loud = np.nonzero(np.abs(x) > np.abs(x).max() * 0.004)[0]; x = x[max(0, loud[0] - 48):loud[-1] + 1]
        n = min(len(x), size(0.03)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); x[:24] *= np.linspace(0, 1, 24)
    x = unit(np.tanh(unit(x) * drive)); y = x; gain = 0
    for _ in range(5):  # above a half the peaks bend, so a sharp sound can be as loud as a soft one
        gain = min(gain + target - loudness(y), 24); y = x * 10 ** (gain / 20); y = np.where(np.abs(y) > 0.5, np.sign(y) * (0.5 + 0.35 * np.tanh((np.abs(y) - 0.5) / 0.35)), y)
    return y


# Cries with a field around them in their own recipe.
FIELD = ("-human", "-orc", "-dwarf", "-elf", "-bird", "-lizard", "-undead", "-monster", "-mushroom")


def build(job):
    name, v = job; make, _, _, loop = SOUNDS[name]
    seed(zlib.crc32(f"{name}{v}".encode()))
    x = make(v)
    if name.startswith(("hurt-", "fall-")) and not name.endswith(FIELD): x = room(x, 0.9, 0.24, 3000)  # the field answers, or every cry ends as if cut with scissors
    x = finish(x, level(name), loop, 0.3 if name.startswith(CLEAN) else 2.2); path = AUDIO / "sounds" / (name + (f"-{v + 1}" if v else "") + ".ogg")
    for _ in range(4):  # packing moves the peaks of sharp sounds, and the game cuts off what is above 1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(path)], input=x.astype(np.float32).tobytes(), check=True)
        packed = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        if np.abs(packed).max() < 0.99: break
        x = x * 0.94


def readme():
    lines = ["# Music and sounds", "", "Made by `art/music/make.sh` from scores and code; this list too. Nothing here is a recording.",
             "`-2` and `-3` are variants of the same sound: play one at random. The sounds have one channel, the music two.", "", "## Music", ""]
    for p in sorted(HERE.glob("*.abc")):
        s = p.read_text(); once = "plays once" if "%once" in s else "loops"
        lines.append(f"- `music/{p.stem}.ogg`: {re.search(r'^%use (.+)$', s, re.M)[1]}; {once}. \"{re.search(r'^T:(.+)$', s, re.M)[1]}\"")
    lines += ["", "## Sounds", ""]
    for name, (_, use, count, loop) in SOUNDS.items():
        lines += [f"- `sounds/{name}{f'-{v}' if v > 1 else ''}.ogg`: {use}" + (f", every {loop:g} s" if loop else "") for v in range(1, count + 1)]
    (AUDIO / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    (AUDIO / "sounds").mkdir(parents=True, exist_ok=True)
    jobs = [(n, v) for n in (sys.argv[1:] or SOUNDS) for v in range(SOUNDS[n][2])]
    with multiprocessing.Pool(int(os.environ.get("JOBS", 3))) as pool: pool.map(build, jobs, chunksize=1)
    readme(); print(f"{len(jobs)} sounds")
