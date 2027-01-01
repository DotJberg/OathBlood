"""Hears the game without a window: which sound each squad makes, how loud each is, and whole matches mixed as the game mixes them.

mkdir -p ~/ears; echo "humans orcs crossroads" > ~/ears/fights.txt        # two peoples and a map on each line
BLOOD_GAME_EARS=~/ears blood test game -k "a match is heard"              # writes units.tsv and a .tsv of each match
python3 art/music/listen.py ~/ears loud                                   # every sound, the loudest first
python3 art/music/listen.py ~/ears squads                                 # who shares which sound, and what is never heard
python3 art/music/listen.py ~/ears mix humans-orcs battle-tense 40 30     # an mp3 of 30 s from second 40, with what stands out
"""
import collections, concurrent.futures, pathlib, random, re, subprocess, sys
import numpy as np
from synth import SR, loudness

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOUNDS = ROOT / "data/audio/sounds"
GAME = (ROOT / "game/sound.blood").read_text()


def read(path, channels=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(channels), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, channels).T.astype(float)


def plain(file): return re.sub(r"-[2-9]$", "", file)


def files():
    out = collections.defaultdict(list)
    for p in sorted(SOUNDS.glob("*.ogg")): out[plain(p.stem)].append(p.stem)
    for name, fs in re.findall(r'\("([\w-]+)", "([\w -]+)"\)', GAME[GAME.index("const BORROWED"):GAME.index("fn pitched")]): out[name] = fs.split()
    return out


def squads(folder):
    rows = [l.split("\t") for l in (folder / "units.tsv").read_text().splitlines()]
    by = collections.defaultdict(lambda: collections.defaultdict(list)); used = set()
    for unit, people, *rest in rows:
        for r in rest:
            what, name = r.split("=")
            if name: by[what][name].append(unit); used.add(name.split("@")[0])
    for what in by:
        print(f"\n## {what}")
        for name, units in sorted(by[what].items(), key=lambda p: -len(p[1])): print(f"{name} ({len(units)}): {' '.join(units)}")
    code = "\n".join(p.read_text() for p in (ROOT / "game").glob("*.blood") if p.name not in ("ears.blood",))
    print("\n## never heard\n" + " ".join(n for n in files() if n not in used and f'"{n}"' not in code and not n.startswith(("oath-", "recruit-", "breath-"))))


def loud():
    paths = sorted(SOUNDS.glob("*.ogg"))
    with concurrent.futures.ThreadPoolExecutor(3) as pool: rows = sorted(((loudness(x), 20 * np.log10(np.abs(x).max()), x.shape[-1] / SR, p.stem) for p, x in zip(paths, pool.map(read, paths))), reverse=True)
    for l, peak, long, name in rows: print(f"{l:6.1f} LU  peak {peak:5.1f}  {long:4.2f} s  {name}")


def mix(folder, fight, song, start, long):
    """Mixes as Audio.play does, at the settings a new player has."""
    cues = [(float(t), n, float(s)) for t, n, s in (l.split("\t") for l in (folder / f"{fight}.tsv").read_text().splitlines())]
    there, cache, last, ends, before = files(), {}, {}, {}, {}
    rng = random.Random(1); out = np.zeros((2, int((long + 4) * SR))); beds = np.zeros_like(out); lost = collections.Counter(); told = []
    for t, name, side in cues:
        if not start <= t < start + long: continue
        if t - last.get(name, -9) < (0.6 if name.startswith("hurt-") else 0.45 if name.startswith("fall-") else 0.08): lost["the same again too soon"] += 1; continue
        if sum(e > t for e in ends.values()) >= 11 and not name.startswith(("turn-", "squad-lost", "timer-low", "base-attacked", "ui-error")): lost["too many voices"] += 1; continue
        whole = name; name, _, high = name.partition("@"); fs = there[name]; first = rng.randrange(len(fs)); first += before.get(name) == fs[first]
        sway = 0.09 if name.startswith(("step-", "hurt-", "fall-", "wings-")) else 0.08 if re.search("-hit|-shot|thrust|bite|armour", name) else 0.02
        for f in (fs + fs)[first:first + len(fs)]:
            if ends.get(f, 0) > t: continue
            if f not in cache: cache[f] = read(SOUNDS / f"{f}.ogg")[0]
            x = cache[f]; k = int(high or 100) / 100 * rng.uniform(1 - sway, 1 + sway)
            x = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x) * 0.62 * 0.9
            i = int((t - start) * SR); x = x[:out.shape[1] - i]; a = (max(-1, min(1, side)) * 0.7 + 1) * np.pi / 4
            out[0, i:i + len(x)] += x * np.cos(a) * 2**0.5; out[1, i:i + len(x)] += x * np.sin(a) * 2**0.5
            ends[f] = t + len(x) / SR; last[whole] = t; before[name] = f; told.append((t - start, name, i, x)); break
        else: lost[f"{name} still in the air"] += 1
    if song != "none":
        m = read(ROOT / f"data/audio/music/{song}.ogg", 2); beds[:] = np.resize(m[:, 20 * SR:], beds.shape) * 0.7
        blows = [t for t, name, _, _ in told if re.search("-hit|thrust|bite|on-armour|^fall-|squad-lost", name)]; duck = [1.0]
        for k in range(1, beds.shape[1] // 480 + 1): duck.append(min(1, max(0.6, duck[-1] + (-0.016 if any(0 <= k / 100 - t < 0.8 for t in blows) else 0.0025))))
        beds *= np.interp(np.arange(beds.shape[1]) / 480, np.arange(len(duck)), duck)
    both = out + beds; peak = np.abs(both).max(); over = np.abs(both) - 0.7
    both = np.where(over > 0, np.sign(both) * (0.7 + 0.3 * np.tanh(over / 0.3)), both)  # as in raylib/native/sound.c
    path = folder / f"{fight}{'' if song == 'none' else '-with-music'}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-b:a", "192k", str(path)], input=np.clip(both * 0.7, -1, 1).T.astype(np.float32).tobytes(), check=True)
    print(f"{path}: peak {20 * np.log10(peak):.1f} dB at full volume, {(over > 0).mean():.2%} of it bent; {len(told)} sounds; lost: {dict(lost.most_common(6))}")
    heard = collections.defaultdict(list)
    for t, name, i, x in told:
        bed = beds[:, i:i + max(len(x), 9600)]; heard[name].append(loudness(x) - loudness(bed) if song != "none" else loudness(x))
    for name, over in sorted(heard.items(), key=lambda p: np.mean(p[1])): print(f"  {name:18} x{len(over):<3} {np.mean(over):+5.1f} dB{' over the music' if song != 'none' else ''}")


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1]).expanduser()
    if sys.argv[2] == "squads": squads(folder)
    elif sys.argv[2] == "loud": loud()
    else: mix(folder, sys.argv[3], sys.argv[4], float(sys.argv[5]), float(sys.argv[6]))
