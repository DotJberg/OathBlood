"""Turns the scores (*.abc) into mastered tracks: python3 art/music/music.py [name ...]

These lines in the scores are not plain ABC:
  %use battle            what the track is for, copied to data/audio/README.md
  %def x C2 EC zC E2     names a bar; $x plays it, $x*4 plays it for four bars
  %mix 4 0.5 13 1.6     loudness per MIDI channel, where it is not 1
  %drive 0.55            how hard the mix pushes the soft limit in the hall: less keeps the drums sharp
  %level 0.5             evens out slow changes in loudness: 0 leaves them, 1 removes them
  %tone -2 5             dB on the lows (under 110 Hz) and on the air (over 2.8 kHz) in the final mix
  %once 12               not a loop: 12 seconds, with the end left to ring
"""
import concurrent.futures, pathlib, re, subprocess, sys, tempfile
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent.parent / "data/audio/music"
RATE, LOUDNESS = 48000, -17


def run(*args, **kw):
    r = subprocess.run([str(a) for a in args], capture_output=True, **kw)
    if r.returncode: raise SystemExit(f"{args[0]} failed:\n" + r.stderr.decode(errors="replace")[-2000:])
    return r


def expand(text):
    names = dict(re.findall(r"^%def (\w+) (.+)$", text, re.M))
    return re.sub(r"\$(\w+)(?:\*(\d+))?", lambda m: " | ".join([names[m[1]].strip()] * int(m[2] or 1)), text)


def seconds(text, name):
    """The length by the bars; every voice must have the same number, or the loop would drift."""
    parts = re.split(r"^V:(\d+).*$", text, flags=re.M)
    bars = {}
    for voice, body in zip(parts[1::2], parts[2::2]):
        music = [l for l in body.splitlines() if not l.startswith("%")]
        bars[voice] = sum(l.count("|") for l in music) + sum(int(n) - 1 for l in music for n in re.findall(r"Z(\d+)", l))
    if len(set(bars.values())) != 1: raise SystemExit(f"{name}: the voices have different numbers of bars: {bars}")
    top, bottom = map(int, re.search(r"^M:(\d+)/(\d+)", text, re.M).groups())
    return bars["1"] * top * 4 / bottom * 60 / int(re.search(r"^Q:1/4=(\d+)", text, re.M)[1])


def master(audio, path, loop, tone):
    """Sets the loudness, holds the peaks (counted between samples too) and writes the file."""
    # The end of a loop is played before its start, so the filters and the limiter are already settled when the file begins.
    lead = 2 * RATE if loop else 0
    fed = np.concatenate([audio[-lead:], audio, audio[:RATE]]) if loop else audio
    raw = ["-f", "f32le", "-ar", RATE, "-ac", 2, "-i", "-"]
    gain = 0
    for _ in range(2):
        chain = f"bass=g={tone[0]}:f=110,treble=g={tone[1]}:f=2800:w=0.6,volume={gain}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=80:level=false:latency=1,aresample={RATE}"
        out = np.frombuffer(run("ffmpeg", "-v", "error", *raw, "-af", chain, "-f", "f32le", "-", input=fed.astype(np.float32).tobytes()).stdout, np.float32).reshape(-1, 2)
        out = out[lead:lead + len(audio)]
        log = run("ffmpeg", "-hide_banner", *raw, "-af", "ebur128", "-f", "null", "-", input=out.tobytes()).stderr.decode()
        gain += LOUDNESS - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    path.parent.mkdir(parents=True, exist_ok=True)
    run("ffmpeg", "-v", "error", "-y", *raw, "-c:a", "libvorbis", "-q:a", "5", "-fflags", "+bitexact", "-flags:a", "+bitexact", path, input=out.tobytes())
    return gain


def build(name):
    text = expand((HERE / f"{name}.abc").read_text())
    tone = re.search(r"^%tone (\S+) (\S+)", text, re.M)
    once = re.search(r"^%once ([\d.]+)", text, re.M)
    long = seconds(text, name)
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "t.abc").write_text(text)
        log = run("abc2midi", d / "t.abc", "-o", d / "t.mid", "-quiet").stdout.decode()
        faults = [l for l in log.splitlines() if re.search("warning|error", l, re.I) and "out of sequence" not in l]
        if faults: raise SystemExit(f"{name}: " + "\n".join(faults))
        drive = re.search(r"^%drive (\S+)", text, re.M)
        mix = [1.0] * 32
        for line in re.findall(r"^%mix (.+)$", text, re.M):
            pairs = line.split()
            for channel, level in zip(pairs[::2], pairs[1::2]): mix[int(channel)] = float(level)
        maps = []
        for line in re.findall(r"^%map (.+)$", text, re.M):
            pairs = line.split()
            for channel, inst in zip(pairs[::2], pairs[1::2]): maps.append(f"massign {int(channel)}, {int(inst)}")
        extra_map = ("\n" + "\n".join(maps) + "\n") if maps else "\n"
        (d / "t.csd").write_text(f"<CsoundSynthesizer>\n<CsInstruments>\ngiMix ftgen 99, 0, 32, -2, {', '.join(map(str, mix))}\n{(HERE / 'instruments.orc').read_text()}{extra_map}</CsInstruments>\n"
                                 f"<CsScore>\ni 99 0 {long + 6} {drive[1] if drive else 1}\n</CsScore>\n</CsoundSynthesizer>\n")
        run("csound", "-d", "-m0", "-F", d / "t.mid", "-o", d / "raw.wav", "-W", "-f", d / "t.csd")
        raw = np.frombuffer(run("ffmpeg", "-v", "error", "-i", d / "raw.wav", "-f", "f32le", "-ac", "2", "-").stdout, np.float32).reshape(-1, 2)
    if once:
        audio = raw[:round(float(once[1]) * RATE)].copy()
        fade = min(len(audio), round(1.5 * RATE)); audio[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    else:  # the hall's tail is laid over the start, so the loop has no gap
        n = round(long * RATE); audio, tail = raw[:n].copy(), raw[n:]; audio[:len(tail)] += tail
    even = re.search(r"^%level (\S+)", text, re.M)
    if even:
        n = len(audio); f = np.fft.rfftfreq(n, 1 / RATE)
        power = np.fft.irfft(np.fft.rfft((audio ** 2).mean(1)) * np.exp(-(f * 4) ** 2), n)
        audio *= (power / power.mean()).clip(1e-3)[:, None] ** (-float(even[1]) / 2)
    gain = master(audio, OUT / f"{name}.ogg", not once, tone.groups() if tone else (0, 0))
    return f"{name}: {len(audio) / RATE:.1f} s, raw peak {abs(raw).max():.2f}, gain {gain:+.1f} dB"


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in HERE.glob("*.abc"))
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for line in pool.map(build, names): print(line, flush=True)
