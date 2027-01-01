#!/usr/bin/env python3
"""What did this change do? Plays two versions of the game with the same seeds and lists only what moved beyond chance.

    python3 sim/compare.py                      main against the present folder, 5 to 10 minutes on 4 threads
    python3 sim/compare.py HEAD~3 HEAD          any two versions: a commit, a branch, or . for the present folder
    python3 sim/compare.py . .                  the same version twice, with other seeds: whatever it lists is chance
    python3 sim/compare.py main . --seeds 60    five times as many matches; what was played already is kept
    python3 sim/compare.py main . --pack FOLDER a folder for a long run on a Windows computer: start run.cmd in it
    python3 sim/compare.py --read FOLDER        the report on that folder, once it is back
    python3 sim/compare.py nothing              checks the arithmetic itself

A version brings its own rules, units, maps and computer players, so new rules may be compared with old ones. Both are watched
by the simulator of the present folder. Where that doesn't fit one of them, each is watched by its own, and the report says so.
A version from before sim/outliers.blood (b44ec86c) has none of its own. To judge a change that old, undo it on a branch of today.

How chance is judged: a file is 8 matches of one map, objective, size and seed, and the two files with the same seed are a pair.
The seed also deals the armies, so every setting gets its own: with one for all, the same armies would count 76 times.
Squads and blows within a file hang together, so files are counted and not blows. With thousands of numbers side by side
some always look odd, so each must be far less likely than one in twenty, the more so the more are asked (Benjamini and
Hochberg, for all sections together): if nothing changed, 19 of 20 reports list nothing. "+-" is two standard errors.
Say how many --seeds before you look: adding some until something shows up breaks that promise.
"""
import argparse, collections, concurrent.futures, math, os, pathlib, shutil, subprocess, sys, tempfile, zlib
import numpy as np
import measure, outliers

KEEP = measure.KEEP / "compare"
WORKSPACE = 'Workspace { members: ["rules", "sim"], toolchain: "0.0.25" }\n'
# The second time a version plays against itself it takes seeds this much higher.
OTHER = 100_000
# The seed of a file is its number and then these many digits for the setting.
DIGITS = 7
GAMES = 8
SECTIONS = ["units", "abilities", "oaths", "factions", "maps", "matches", "the rest"]
WORDS = {m: words for m, words, _ in outliers.METRICS}
# These lines only say that something happened, so what counts is how often.
OFTEN = ("tile/", "reason/", "event/", "trait/keen-ears")


def version(name):
    """The folder of a version with its program in it, and what to call it. Only what matters for matches is in the folder."""
    KEEP.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=KEEP) as tmp:
        tmp = pathlib.Path(tmp)
        said = "the present folder"
        if name == ".":
            for d in ("rules", "sim", "data"): shutil.copytree(measure.ROOT / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            told = subprocess.run(["git", "log", "-1", "--format=%h %s", name, "--"], cwd=measure.ROOT, capture_output=True, text=True)
            if told.returncode: sys.exit(f"there is no version {name}")
            said = told.stdout.strip()
            tar = subprocess.run(["git", "archive", said.split()[0], "rules", "sim", "data"], cwd=measure.ROOT, capture_output=True, check=True).stdout
            subprocess.run(["tar", "x", "-C", tmp], input=tar, check=True)
        own = tmp / "own"
        (tmp / "sim").rename(own)
        made = []
        for sim, whose in ((measure.ROOT / "sim", "present"), (own, "own")):
            if not (sim / "outliers.blood").exists(): continue
            shutil.rmtree(tmp / "sim", ignore_errors=True)
            shutil.copytree(sim, tmp / "sim", ignore=lambda d, names: [n for n in names if not n.endswith(".blood") or n.endswith("_tests.blood")])
            files = sorted(f for d in ("rules", "sim") for f in (tmp / d).glob("*.blood") if not f.name.endswith("_tests.blood"))
            files += [tmp / "data/units.txt", tmp / "data/matchups.txt", *sorted((tmp / "data/maps").glob("*.txt"))]
            at = KEEP / measure.fingerprint(files)
            for f in files:
                (at / f.relative_to(tmp)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, at / f.relative_to(tmp))
            (at / "workspace.blood").write_text(WORKSPACE)
            made.append((at, whose))
    return said, made


def program(at, system=None):
    try: return measure.build(at, at / (system or "bin"), system, only=("outliers",))
    except subprocess.CalledProcessError: return None


def both(names):
    """Both versions, watched by the same simulator if there is one that fits."""
    (a, ways_a), (b, ways_b) = version(names[0]), version(names[1])
    for whose in ("present", "own"):
        x, y = ([at for at, w in ways if w == whose] for ways in (ways_a, ways_b))
        if x and y and program(x[0]) and program(y[0]):
            note = "" if whose == "present" else "**The simulator of the present folder doesn't fit both versions, so each was watched by its own. If a number is counted differently in the two, it seems to move.**"
            return [(a, x[0]), (b, y[0])], note
        print(f"the {whose} simulator doesn't fit both versions", file=sys.stderr)
    sys.exit("neither the present simulator nor its own can be built with one of the versions; see above")


def settings(at):
    """Every (map, objective, size) of a version, with the digits it adds to a seed."""
    all = [(m.name, g, str(p)) for m in measure.maps(at) for g in m.modes for p in m.points]
    return {s: str(zlib.crc32(" ".join(s).encode()) % 10 ** DIGITS).zfill(DIGITS) for s in all}


def common_settings(a, b):
    other = settings(b)
    return {s: digits for s, digits in settings(a).items() if s in other}


def play(sides, seeds, o):
    """All matches of both sides that aren't there yet, `--threads` files at a time, and the files."""
    common = common_settings(sides[0][0], sides[1][0])
    env = {**os.environ, "BLOOD_THREADS": "1"}

    def one(job):
        n, (at, shift), ((name, goal, points), digits) = job
        words = ["matches", "-l", o.level, "-n", str(GAMES), "--seed", f"{n + shift}{digits}", "--map", name, "-g", goal, "-p", points, "--to", f"out/{o.level}"]
        subprocess.run(["nice", "-n", "19", str(at / "bin/outliers"), *words], cwd=at, env=env, check=True, stderr=subprocess.DEVNULL)
    jobs = [(n, side, s) for n in seeds for s in common.items() for side in sides]
    with concurrent.futures.ThreadPoolExecutor(o.threads) as pool:
        for n, _ in enumerate(pool.map(one, jobs), 1):
            if n % 100 == 0 or n == len(jobs): print(f"{n} of {len(jobs)} parts", file=sys.stderr, flush=True)
    for at, _ in sides: subprocess.run([str(at / "bin/outliers"), "blows", "--to", "out"], cwd=at, check=True)
    return [[f for f in sorted((at / "out" / o.level).glob("*.tsv")) if number(f) - shift in seeds] for at, shift in sides]


def number(f): return int(f.stem.split("_")[5]) // 10 ** DIGITS


def names_of(key, where, faction):
    """What a line of the simulator counts for: (section, name), and whether it is how often something happens."""
    w = key.split("/")
    if w[0] == "unit":
        what = "/".join(w[2:])
        if what in WORDS:
            yield "units", f"{w[1]}: {WORDS[what]}", False
            if what in ("match/dealt", "match/taken", "match/won", "match/idle") and w[1] in faction: yield "factions", f"{faction[w[1]]}: {WORDS[what]}", False
        elif w[2] == "trait": yield "abilities", f"{w[1]}, {w[3]}: share of orders it changed", False
        elif what == "use/nothing": yield "abilities", f"{w[1]}: share of uses of its skill that changed nothing", False
    elif w[0] == "skill":
        yield "abilities", f"{w[1]}: share of uses that {'changed nothing' if w[2] == 'nothing' else 'were of use later'}", False
        if w[2] == "nothing": yield "abilities", f"{w[1]}: uses a match", True
    elif w[0] == "trait" and w[-1] == "mattered": yield "abilities", f"{w[1]}: share of orders it changed", False
    elif w[0] == "oath": yield "oaths", f"{w[1]}: {w[2]}", False
    elif w[0] in ("match", "uneven"):
        what = w[2] + (", one army at 40%" if w[0] == "uneven" else "")
        yield "matches", f"all: {what}", False
        yield "matches", f"{where[1]}: {what}", False
        if w[0] == "match": yield "maps", f"{where[0]}: {what}", False
    elif w[0] == "shrine" or key.endswith("/came"): yield "maps", "/".join(w[1:]), False
    elif key.startswith(OFTEN): yield "the rest", f"{'/'.join(w)}, times a match", True
    elif w[0] == "extra": yield "the rest", f"extra {w[1]}: {w[2]}{', times a match' if w[2] in ('had', 'helped') else ''}", w[2] in ("had", "helped")


def cells(files, faction):
    """{(section, name): {(setting, seed): [sum, how many]}}, the matches of each file, and which names are about how often something happens."""
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))
    names, played, counted = {}, collections.Counter(), set()
    for f in files:
        w = f.stem.split("_")
        where = tuple(w[1:4])
        at = (where, number(f) % OTHER)
        for l in f.read_text().splitlines():
            key, n, sum, _ = l.split("\t", 3)
            if key.endswith("/all/rounds"): played[at] += int(n)
            if (key, where) not in names: names[key, where] = list(names_of(key, where, faction))
            for section, name, often in names[key, where]:
                c = out[section, name][at]
                c[0] += float(n) if often else float(sum)
                if often: counted.add((section, name))
                else: c[1] += float(n)
    return out, played, counted


def chance(t, df):
    """How likely a t so far from 0 is by chance (Wallace's way to the normal distribution)."""
    return math.erfc((8 * df + 1) / (8 * df + 3) * math.sqrt(df * math.log1p(t * t / df)) / math.sqrt(2))


def moved(a, b, least=20, files=8):
    """(before, after, error of the difference, chance, how many) of one number from its pairs of files, or None if there are too few."""
    at = sorted(set(a) | set(b))
    x, y = np.array([a.get(k, (0, 0)) for k in at], float), np.array([b.get(k, (0, 0)) for k in at], float)
    n, m = x[:, 1].sum(), y[:, 1].sum()
    if min(n, m) < least: return None
    # How many files really carry the numbers, on the side with fewer. One long file is no crowd.
    df = min(z.sum() ** 2 / (z ** 2).sum() for z in (x[:, 1], y[:, 1])) - 1
    if df < files - 1: return None
    p, q = x[:, 0].sum() / n, y[:, 0].sum() / m
    off = (y[:, 0] - q * y[:, 1]) / m - (x[:, 0] - p * x[:, 1]) / n
    error = math.sqrt((off ** 2).sum() * len(at) / (len(at) - 1))
    if error < 1e-12: return p, q, 0.0, 0.0 if abs(p - q) > 1e-9 else 1.0, (n, m)
    return p, q, error, chance((q - p) / error, df), (n, m)


def beyond(found, share=0.05):
    """The keys that moved beyond chance: a line for each section, each with the same part of `share`."""
    out = set()
    for section in SECTIONS:
        rows = sorted((r[3], k) for k, r in found.items() if k[0] == section)
        most = max((i for i, (p, _) in enumerate(rows, 1) if p <= share / len(SECTIONS) * i / len(rows)), default=0)
        out |= {k for _, k in rows[:most]}
    return out


def compare(a, b): return {k: r for k in a.keys() & b.keys() if (r := moved(a[k], b[k]))}


def blows(at):
    """What `outliers blows` worked out without any chance: whom each unit fells with one blow, and how far it gets away."""
    fells, away = collections.defaultdict(set), {}
    for l in (at / "out/blows.tsv").read_text().splitlines():
        key, _, value, *_ = l.split("\t")
        w = key.split("/")
        if w[0] == "away": away[w[1]] = round(float(value))
        elif float(value) >= 1: fells[f"{w[1]}, {w[2]}"].add(w[3])
    return fells, away


def report(sides, files, note, level, top, same_version):
    (a, at_a), (b, at_b) = sides
    keys = [{(*f.stem.split("_")[1:4], number(f) % OTHER): f for f in some} for some in files]
    same = sorted(keys[0].keys() & keys[1].keys())
    if not same: sys.exit("no matches that both versions played")
    files = [[k[s] for s in same] for k in keys]
    books = [outliers.units(at) for at in (at_a, at_b)]
    data, played, counted = zip(*(cells(f, {u: w[1] for u, w in book.items()}) for f, book in zip(files, books)))
    # Where nothing of the kind happened, it happened 0 times, also if one version never does it.
    for d, n in zip(data, played):
        for k in counted[0] | counted[1]:
            for at in n: d[k][at][1] = n[at]
    counts = [sum(n.values()) for n in played]
    found = compare(*data)
    sure = beyond(found)
    print(f"# What changed\n\nBefore: {a}\n\nAfter: {b}\n\n{counts[0]} and {counts[1]} matches between {level} computers in {len({s[:3] for s in same})} settings, {len(same)} pairs of files.")
    if note: print("\n" + note)
    if same_version: print("\n**Both are the same, and only the seeds differ. Every line below is chance.**")
    won = sorted(r[2] for k, r in found.items() if k[0] == "units" and k[1].endswith(WORDS["match/won"]))
    print(f"\n{len(sure)} of {len(found)} numbers moved beyond chance; about one in twenty of those listed may still be chance.", end=" ")
    if won: print(f"What isn't listed may have moved too little to be seen: the wins of a usual unit must move by at least {4.5 * won[len(won) // 2]:.2f} (1 is fair) with so many matches.")
    for section in SECTIONS:
        rows = sorted((r[3], k[1], r) for k, r in found.items() if k in sure and k[0] == section)
        print(f"\n## {section.capitalize()}: {len(rows)} of {sum(k[0] == section for k in found)}")
        if rows: outliers.table(["what", "before", "after", "moved", "+-", "how many"], [(name, outliers.num(p), outliers.num(q), f"{'+' if q > p else '-'}{outliers.num(abs(q - p))}", outliers.num(2 * e), f"{n:.0f}, {m:.0f}") for _, name, (p, q, e, _, (n, m)) in rows], top)

    odd = [{(u, words): (v, mid) for _, u, words, v, _, mid, _, _ in outliers.odd_units(outliers.load("", f)[0], book)} for f, book in zip(files, books)]
    print("\n## Outliers, as in `outliers.py`\n\nOnly where the number itself moved beyond chance.")
    crossed = 0
    for title, one, other in (("New", odd[1], odd[0]), ("Gone", odd[0], odd[1])):
        rows = [(u, words, outliers.num(v), outliers.num(mid)) for (u, words), (v, mid) in one.items() if (u, words) not in other]
        shown = [r for r in rows if ("units", f"{r[0]}: {r[1]}") in sure]
        crossed += len(rows) - len(shown)
        print(f"\n**{title}: {len(shown)}**")
        if shown: outliers.table(["unit", "what", "it", "peers"], shown, top)
    print(f"\n{crossed} more crossed the line, but not beyond chance or because their peers changed.")

    (fells_a, away_a), (fells_b, away_b) = blows(at_a), blows(at_b)
    print("\n## Worked out, without any chance\n\nFull, dearer squads that a unit fells with one order in the open, and how many tiles from its enemy it ends after a blow.")
    rows = [(k, len(fells_a[k]), len(fells_b[k]), ", ".join(sorted(fells_b[k] - fells_a[k])[:5]) or "-", ", ".join(sorted(fells_a[k] - fells_b[k])[:5]) or "-") for k in fells_a.keys() | fells_b.keys() if fells_a[k] != fells_b[k]]
    if rows: outliers.table(["unit, with", "before", "after", "new, such as", "no more, such as"], sorted(rows, key=lambda r: (-abs(r[1] - r[2]), r[0])), top)
    rows = sorted((u, away_a[u], away_b[u]) for u in away_a.keys() & away_b.keys() if away_a[u] != away_b[u])
    if rows: outliers.table(["unit", "tiles away before", "after"], rows, 99)

    print("\n## Only in one of them\n")
    # A number that hardly ever comes up says nothing by being absent.
    have = [{name for (section, name), c in d.items() if sum(n for _, n in c.values()) >= 100} for d in data]
    every = [{name for _, name in d} for d in data]
    maps = [{" ".join(s) for s in settings(at)} for at in (at_a, at_b)]
    for what, x, y, all_x, all_y in (("Settings", *maps, *maps), ("Units", *books, *books), ("Numbers", *have, *every)):
        for when, only in (("before", sorted(set(x) - set(all_y))), ("after", sorted(set(y) - set(all_x)))):
            print(f"{what} only {when}: {', '.join(only[:20]) or 'none'}{f' and {len(only) - 20} more' if len(only) > 20 else ''}\n")


RUN = r"""@echo off
rem Plays both versions for a long time with low priority. Stop it when you like and start it again: it goes on.
rem run.cmd 1 and run.cmd 2 in two windows share the work. "set BLOOD_THREADS=8" before it uses 8 processors.
cd /d "%~dp0"
set FIRST=%1
set STEP=2
if "%FIRST%"=="" set FIRST=1
if "%1"=="" set STEP=1
for /l %%s in (%FIRST%,%STEP%,SEEDS) do for /f "tokens=1-4" %%a in (settings.txt) do (
  call :do before %%s 0 %%a %%b %%c %%d
  call :do after %%s SHIFT %%a %%b %%c %%d
)
echo Done. Copy this whole folder back.
exit /b
:do
set /a N=%2+%3
set DIGITS=%7
cd %1
start "" /b /wait /belownormal outliers.exe matches -l LEVEL -n 40 --seed %N%%DIGITS% --map %4 -g %5 -p %6 --to out/LEVEL
rem Once more, it goes on where it was.
if errorlevel 1 start "" /b /wait /belownormal outliers.exe matches -l LEVEL -n 40 --seed %N%%DIGITS% --map %4 -g %5 -p %6 --to out/LEVEL
if errorlevel 1 pause
cd ..
exit /b
"""


def pack(sides, note, o):
    to = pathlib.Path(o.pack)
    for name, (said, at) in zip(("before", "after"), sides):
        code = program(at, "windows") or sys.exit("the program for Windows can't be built; see above")
        shutil.copytree(at / "data", to / name / "data", dirs_exist_ok=True)
        shutil.copy(code / "outliers.exe", to / name)
        subprocess.run([str(at / "bin/outliers"), "blows", "--to", str((to / name / "out").resolve())], cwd=at, check=True)
        (to / name / "version.txt").write_text(f"{said}\n{at}\n{note}\n")
    shift = OTHER if sides[0][1] == sides[1][1] else 0
    (to / "settings.txt").write_text("".join(f"{' '.join(s)} {digits}\r\n" for s, digits in common_settings(sides[0][1], sides[1][1]).items()), newline="")
    (to / "run.cmd").write_text(RUN.replace("SEEDS", str(o.seeds)).replace("SHIFT", str(shift)).replace("LEVEL", o.level).replace("\n", "\r\n"), newline="")
    print("ready:", to)


def nothing():
    """Invented files whose blows hang together: without a change nothing may show, and a real one must."""
    rng = np.random.default_rng(1)
    def side(shift):
        out = {}
        for k in range(300):
            n = rng.poisson(4, 200) * rng.integers(1, 6, 200)  # many blows of one match are one stroke of luck
            sums = n * (10 + 3 * rng.standard_normal(200) + (shift if k < 5 else 0))
            out["units", f"{k}"] = {i: (s, c) for i, (s, c) in enumerate(zip(sums, n))}
        return out
    false = [len(beyond(compare(side(0), side(0)))) for _ in range(60)]
    print(f"without a change: a line in {sum(f > 0 for f in false)} of 60 reports, {sum(false)} lines among 18000 numbers")
    assert sum(f > 0 for f in false) <= 6 and sum(false) <= 12
    seen = beyond(compare(side(0), side(2)))
    print(f"with 5 real changes: {sorted(int(k[1]) for k in seen)}")
    assert {("units", f"{k}") for k in range(5)} <= seen and len(seen) <= 7
    # A t of 2.262 with 9 pairs of files too many is one in twenty, by the tables.
    assert abs(chance(2.262, 9) - 0.05) < 0.001 and abs(chance(4.781, 9) - 0.001) < 0.0002
    assert moved({1: (1, 1)}, {1: (2, 1)}) is None
    print("the arithmetic is right")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("before", nargs="?", default="main")
    p.add_argument("after", nargs="?", default=".")
    p.add_argument("--seeds", type=int, help="files of each setting: 12, or 400 for Windows")
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--level", default="normal", choices=["easy", "normal", "hard"])
    p.add_argument("--top", type=int, default=25)
    p.add_argument("--pack")
    p.add_argument("--read")
    o = p.parse_args()
    if o.before == "nothing": return nothing()
    if o.read:
        ats = [pathlib.Path(o.read) / n for n in ("before", "after")]
        said = [(at / "version.txt").read_text().splitlines() for at in ats]
        levels = [d.name for d in (ats[0] / "out").iterdir() if d.is_dir()]
        for level in levels: report([(s[0], at) for s, at in zip(said, ats)], [sorted((at / "out" / level).glob("*.tsv")) for at in ats], said[0][2], level, o.top, said[0][1] == said[1][1])
        return
    o.seeds = o.seeds or (400 if o.pack else 12)
    sides, note = both([o.before, o.after])
    if o.pack: return pack(sides, note, o)
    shifts = [0, OTHER if sides[0][1] == sides[1][1] else 0]
    seeds = range(1, o.seeds + 1)
    files = play([(at, shift) for (_, at), shift in zip(sides, shifts)], seeds, o)
    report(sides, files, note, o.level, o.top, sides[0][1] == sides[1][1])


if __name__ == "__main__": main()
