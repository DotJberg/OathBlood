"""Building blocks for the sound effects: struck things, scraped things, water, air and throats, all from maths.

Every block gives a mono array with its peak at 1. `mix` lays them in time.
"""
import numpy as np

SR = 48000
R = np.random.default_rng(1)


def seed(n):
    global R
    R = np.random.default_rng(n)


def u(a, b): return float(R.uniform(a, b))
def around(x, by=0.06): return x * u(1 - by, 1 + by)
def size(d): return max(16, int(d * SR))
def time(d): return np.arange(size(d)) / SR
def unit(x): return x / (np.abs(x).max() + 1e-12)
def noise(d): return R.standard_normal(size(d))


def curve(d, points):
    """Points are (time, value), joined smoothly; positive values move by ratio, as the ear hears them."""
    t, v = np.array(points, float).T
    if (v > 0).all(): return np.exp(np.interp(time(d), t, np.log(v)))
    return np.interp(time(d), t, v)


def weigh(x):
    """The ear's own filter, from ITU-R BS.1770: less bass, more of the upper middle."""
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR); z = np.exp(-2j * np.pi * f / SR)
    shelf = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z**2) / (1 - 1.69065929318241 * z + 0.73248077421585 * z**2)
    low = (1 - 2 * z + z**2) / (1 - 1.99004745483398 * z + 0.99007225036621 * z**2)
    return np.fft.irfft(np.fft.rfft(x) * shelf * low, x.shape[-1])


def loudness(x, window=0.2):
    """The loudest moment in dB: how loud a short sound seems. Two channels add up."""
    x = np.atleast_2d(x); n = int(window * SR); x = np.pad(x, ((0, 0), (n, n)))
    c = np.cumsum((weigh(x) ** 2).sum(0)); return 10 * np.log10((c[n:] - c[:-n]).max() / n + 1e-12)


def fade(d, attack, ring):
    t = time(d)
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-np.maximum(0, t - attack) / ring)


def mix(*parts):
    """Parts are (start, sound, level)."""
    out = np.zeros(max(int(at * SR) + len(x) for at, x, _ in parts))
    for at, x, level in parts:
        i = int(at * SR); out[i:i + len(x)] += x * level
    return out


def convolve(x, y):
    n = len(x) + len(y) - 1; m = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(y, m), m)[:n]


def band(x, low, high, order=2):
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-3
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt((1 + (low / f) ** (2 * order)) * (1 + (f / high) ** (2 * order))), len(x))


def shaped(x, gain):
    """Filters x in short frames; gain(second, frequencies) is the filter at that moment."""
    n, hop = 1024, 256
    w = np.sin(np.pi * (np.arange(n) + 0.5) / n) ** 2 / 2
    f = np.fft.rfftfreq(n * 2, 1 / SR) + 1
    p = np.concatenate([np.zeros(n), x, np.zeros(n * 2)]); out = np.zeros(len(p) + n)
    for i in range(0, len(x) + n, hop):
        out[i:i + n * 2] += np.fft.irfft(np.fft.rfft(p[i:i + n] * w, n * 2) * gain(max(0, (i - n / 2) / SR), f), n * 2)
    return out[n:n + len(x)]


def burst(low, high, attack, ring, long=None):
    d = long or attack + ring * 6
    return unit(band(noise(d), low, high) * fade(d, attack, ring))


def air(d, centre, level, width=0.8):
    """Moving air: noise whose centre slides. centre and level are point lists, width is in octaves."""
    c = curve(d, centre)
    s = shaped(noise(d), lambda t, f: np.exp(-0.5 * (np.log2(f / c[min(len(c) - 1, int(t * SR))]) / width) ** 2) / np.sqrt(f))
    return unit(s * curve(d, level))


def tone(d, pitch, level=None, partials=(1,), ring=None):
    phase = 2 * np.pi * np.cumsum(curve(d, pitch) if isinstance(pitch, list) else np.full(size(d), float(pitch))) / SR
    s = sum(a * np.sin(phase * (k + 1)) for k, a in enumerate(partials))
    return unit(s * (curve(d, level) if level else fade(d, 0.002, ring or d / 5)))


def struck(parts, d=None, soft=0.0004):
    """Something solid is hit: parts are (pitch, level, ring)."""
    d = d or max(r for *_, r in parts) * 6
    t = time(d); s = np.zeros(len(t))
    for f, a, r in parts: s += a * np.sin(2 * np.pi * f * t + u(0, 6.28)) * np.exp(-t / r)
    return unit(s * np.minimum(1, t / soft))


def thud(top, bottom, ring, drop=0.03):
    d = ring * 6; t = time(d)
    f = bottom + (top - bottom) * np.exp(-t / drop)
    return unit(np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * fade(d, 0.002, ring)))


def metal(base, ring, count=22, spread=1.0):
    """A plate: many parts that fit no scale, the high ones dying first, each split in two so that it shimmers."""
    parts = []
    for k in range(count):
        f = base * (1 + spread * (k * 0.47 + 0.035 * k * k)) * u(0.96, 1.04)
        if f > 15000: break
        a = u(0.4, 1) / (1 + k * 0.10); r = ring * u(0.6, 1.3) / (1 + f / 5000)
        parts += [(f, a, r), (f * u(1.002, 1.006), a * 0.7, r)]
    return struck(parts)


def wood(f, ring=0.018):
    """A knock on timber: uneven parts and a rough strike, or it would sound like a tuned block."""
    parts = [(f * k * u(0.9, 1.1), u(0.4, 1) / k ** 0.4, ring * u(0.5, 1) / k ** 0.6) for k in (1, 1.45, 1.9, 2.7, 3.6, 4.9, 6.6)]
    return unit(mix((0, struck(parts, ring * 6), 1), (0, burst(f * 1.2, f * 9, 0.0004, ring * 0.22), 0.8)))


def crack(f, splinters=6, over=0.03):
    return unit(mix(*[(u(0, over) if i else 0, wood(f * u(0.7, 2.4), u(0.006, 0.02)), u(0.3, 0.9) if i else 1) for i in range(splinters)]))


def stone(f):
    return unit(mix((0, struck([(f * k * u(0.93, 1.07), a, u(0.005, 0.013)) for k, a in ((1, 1), (1.5, 0.8), (2.2, 0.5), (3.1, 0.3))]), 1), (0, burst(300, 2200, 0.0005, 0.005), 0.5)))


def creak(d, rate, f, level=None):
    """Wood under load: it sticks and slips; rate is how often per second. Many uneven parts, or it sounds like water."""
    n = size(d); x = np.zeros(n); r = curve(d, rate) * (1 + 0.45 * unit(band(noise(d), 1, 14))); i = 0
    while i < n:
        w = min(n - i, int(u(20, 90))); x[i:i + w] += R.standard_normal(w) * np.linspace(1, 0, w) * u(0.15, 1) ** 1.5; i += max(8, int(SR / r[i] * u(0.7, 1.3)))
    s = convolve(x, struck([(f * k * u(0.94, 1.06), u(0.4, 1) / k ** 0.35, u(0.004, 0.011) / k ** 0.3) for k in (1, 1.37, 1.9, 2.5, 3.1, 4.2, 5.3, 6.7, 8.1, 10)]))[:n]
    return unit(s * (0.6 + 0.4 * unit(band(noise(d), 1, 12))) * curve(d, level or [(0, 0.01), (d * 0.2, 1), (d * 0.8, 0.8), (d, 0.01)]))


def scatter(d, count, make, early=1.0):
    """Many small pieces; early above 1 puts more of them at the start and lets them get weaker."""
    parts = []
    for _ in range(count):
        at = u(0, 1) ** early
        parts.append((at * d, make(), u(0.25, 1) * (1 - 0.75 * at if early > 1 else 1)))
    return unit(mix(*parts))


def soil(): return burst(u(120, 300), u(500, 1500), 0.002, u(0.006, 0.02))
def pebble(): return stone(u(500, 1500))
def bubble(low=350, high=1800):
    f = u(low ** 0.5, high ** 0.5) ** 2; d = 14 / f; t = time(d * 4)
    return unit(np.sin(2 * np.pi * f * t * (1 + u(0, 0.12) * t / d)) * fade(d * 4, 0.0015, d * 0.6))


def splash(d, weight=1.0):
    """Water thrown up and falling back: mostly torn water, with a mist of tiny bubbles in it."""
    n = size(d); drops = np.zeros(n + SR // 5)
    for _ in range(int(700 * d)):
        b = bubble(500 / weight, 5200 / weight); at = int(u(0, 1) ** 1.5 * n); drops[at:at + len(b)] += b * u(0, 1) ** 4 * (1 - 0.8 * at / n)
    return unit(mix((0, air(d, [(0, 700 / weight), (d * 0.15, 2100 / weight), (d * 0.5, 1500 / weight), (d, 900 / weight)], [(0, 0.02), (0.03, 1), (d * 0.3, 0.45), (d * 0.6, 0.2), (d, 0.002)], 1.1), 1), (0.01, unit(drops), 0.8)))


def crackle(d, per_second): return scatter(d, int(d * per_second), lambda: burst(u(700, 2500), u(3500, 9000), 0.0003, u(0.001, 0.006)))
def flame(d, level): return unit(air(d, [(0, 260), (d * 0.3, 420), (d, 260)], level, 1.1) * (1 + 0.5 * unit(band(noise(d), 2, 14))))


def shine(d, pitches, ring, gap=0.0, glass=2.76):
    """Small glass bells, one after the other."""
    return unit(mix(*[(i * gap, struck([(f, 1, ring), (f * 1.003, 0.5, ring), (f * 2.003, 0.3, ring * 0.6), (f * glass, 0.22, ring * 0.3), (f * 5.4, 0.08, ring * 0.12)], d, 0.003), 1) for i, f in enumerate(pitches)]))


VOWELS = {"ah": (730, 1090, 2440, 3400), "uh": (560, 1190, 2390, 3300), "oh": (510, 860, 2410, 3250), "oo": (320, 800, 2240, 3200),
          "ae": (680, 1700, 2450, 3500), "eh": (530, 1800, 2480, 3500), "er": (470, 1300, 1750, 3200), "mm": (260, 1000, 2100, 3100), "ee": (290, 2250, 2950, 3600)}


def voice(d, pitch, vowels, level, throat=1.0, rough=0.2, breath=0.25, push=0.7, chaos=0.0):
    """A throat: the vocal folds snap shut once a cycle, the mouth colours it.

    rough makes cycles uneven (gruff), chaos shakes the pitch itself (a roar), push adds force.
    """
    over = 4; n = size(d) * over
    f = curve(d, pitch) * (1 + unit(band(noise(d), 2, 18)) * (0.025 + 0.04 * rough) + unit(band(noise(d), 60, 400)) * (0.02 + 0.5 * chaos))
    f = np.repeat(np.maximum(f, 20), over)
    phase = np.cumsum(f) / (SR * over); cycle = phase.astype(int); p = phase - cycle
    top = cycle[-1] + 2
    gain = (1 + (0.12 + 0.6 * rough) * R.uniform(-1, 1, top)) * (1 - 0.5 * rough * (np.arange(top) % 2))
    rise = 0.45 - 0.12 * push; shut = rise + 0.20 - 0.14 * push
    flow = np.where(p < rise, 0.5 - 0.5 * np.cos(np.pi * p / rise), np.where(p < shut, np.cos(np.pi / 2 * (p - rise) / (shut - rise)), 0)) * gain[cycle]
    snap = np.diff(flow, prepend=0)
    spectrum = np.fft.rfft(snap); spectrum[len(spectrum) // over:] = 0
    source = unit(np.fft.irfft(spectrum, n)[::over])
    wind = unit(band(noise(d), 300, 9000)) * (0.3 + 0.7 * flow[::over])
    # breath comes first and stays last, as in a real shout
    wind = wind * curve(d, [(0, 2.2), (0.035, 1), (d * 0.6, 1), (d, 2.5)])
    source = source + breath * wind
    ends = np.array([t for t, _ in vowels]); shapes = np.array([VOWELS[v] for _, v in vowels], float) * throat

    def mouth(t, fr):
        g = np.zeros(len(fr), complex)
        for k, a in enumerate((1, -0.8, 0.75, -0.55)):
            c = np.interp(t, ends, shapes[:, k]); w = (80 + c * 0.05) * (1 + 0.5 * rough)
            g += a * (w / c) * 3 / (1 - (fr / c) ** 2 + 1j * fr * w / c ** 2)
        c = 4600 * throat ** 0.5
        return g + 0.10 / (1 - (fr / c) ** 2 + 0.3j * fr / c)
    s = unit(shaped(source, mouth)) * curve(d, level)
    return unit(np.tanh(s * (1.6 + 2.2 * rough + 2 * chaos)))


def brass(d, pitch, level, bright=0.35):
    """A horn call: more breath gives more high parts."""
    f = curve(d, pitch) * (1 + 0.003 * np.sin(2 * np.pi * 5 * time(d))); l = curve(d, level); phase = 2 * np.pi * np.cumsum(f) / SR
    return unit(sum(np.sin(phase * k) * np.exp(-(k - 1) * (1.05 - bright * 1.9 * l)) for k in range(1, 15)) * l)


def room(x, long=0.5, wet=0.15, dark=4500):
    tail = band(noise(long), 150, dark) * np.exp(-time(long) / (long / 5)); tail = np.pad(tail, (int(0.011 * SR), 0))
    w = convolve(x, tail)
    return mix((0, unit(x), 1), (0, unit(w), wet))
