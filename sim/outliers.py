#!/usr/bin/env python3
"""Puts the files of `outliers` (sim/outliers.blood) together and lists what is far out of line, worst first.

    blood build sim.outliers.main -o build/outliers
    build/outliers matches -n 200 --to out; build/outliers matches -l hard -n 40 --to out
    build/outliers pieces -n 3 --to out; build/outliers blows --to out
    python3 sim/outliers.py out                 the report; --top 40 for longer lists, --unit frost-engine for all about one
    python3 sim/outliers.py --pack FOLDER       a folder for a Windows computer: outliers.exe, data and run.cmd,
                                                and abuse.cmd for the search of sim/abuse.blood

Files of several computers may lie in one folder if they used different --seed or --part. Needs nothing but Python.
"+-" is two standard errors. "again" is how to see the example: put build/outliers before it.
"""
import argparse, collections, math, pathlib, re, shutil, statistics, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
# What is compared between units: key, words, and what is so little that it is as good as nothing.
METRICS = [
    ("match/dealt", "points destroyed in a match per 100 it costs", 10), ("match/taken", "points lost in a match per 100 it costs", 10),
    ("match/won", "wins, 1 is fair", 0), ("match/fell", "squads felled in a match", 0.2), ("match/attacks", "attacks in a match", 0.5),
    ("match/uses", "uses of its skill in a match", 0.3), ("match/first", "round of its first deed", 1), ("match/idle", "share of matches it does nothing at all", 0.1),
    ("hit/points", "points destroyed by an attack per 100 it costs", 5), ("hit/fell", "squads felled by an attack", 0.1), ("hit/whole", "share of attacks that fell a full squad at once", 0.05),
    ("hit/targets", "enemy squads hit by an attack", 0.5), ("hit/answered", "share of attacks it is hurt in return", 0.2), ("hit/own", "own points hurt by an attack per 100 it costs", 5),
    ("use/points", "points destroyed by its skill per 100 it costs", 5), ("use/fell", "squads felled by its skill", 0.1), ("use/whole", "share of uses that fell a full squad at once", 0.05),
    ("use/targets", "enemy squads hit by its skill", 0.5), ("use/own", "own points hurt by its skill per 100 it costs", 5),
]
STRIKES = {"volley", "deadeye", "flurry", "leap", "firestorm", "breath"}
GROUNDS = "Plain Road Forest Hill Water Ford LowWall Wall Building Rubble Shrine Marsh Bridge Stumps Rocks Hedge Crops Crates Trench Stubble Powder".split()
LETTERS = dict(zip(".=f^~-w#rSmBtohgcv,p", "Plain Road Forest Hill Water Ford LowWall Wall Rubble Shrine Marsh Bridge Stumps Rocks Hedge Crops Crates Trench Stubble Powder".split())) | {c: "Building" for c in "123"} | {"T": "Forest"}
COVERS = "Forest Rubble Building Trench LowWall Crates Powder Wall Rocks".split()
REASONS = ["ambush, if unseen", "from hiding", "friends beside it", "charge", "frenzy", "higher ground", "bloodscent", "leader", "rallied", "shaken", "dread", "cover", "shieldwall",
           "steady", "fortify", "bulwark", "shield", "hollow", "rooted"]


class Sum:
    def __init__(s): s.n, s.sum, s.sq, s.most, s.least = 0, 0.0, 0.0, None, None

    def add(s, n, sum, sq, most, least):
        s.n += n; s.sum += sum; s.sq += sq
        if s.most is None or most[0] > s.most[0]: s.most = most
        if s.least is None or least[0] < s.least[0]: s.least = least

    @property
    def mean(s): return s.sum / s.n if s.n else 0.0

    @property
    def noise(s): return 2 * math.sqrt(max(s.sq / s.n - s.mean ** 2, 0) / s.n) if s.n > 1 else math.inf


def load(folder, files=None):
    """Everything by name, and the lines about whole matches also by map, objective, size and level. Of all files in the folder, or of these."""
    data, by = collections.defaultdict(Sum), collections.defaultdict(lambda: collections.defaultdict(Sum))
    files = files or sorted(pathlib.Path(folder).glob("*.tsv"))
    for f in files:
        w = f.stem.split("_")
        for l in f.read_text().splitlines():
            key, n, sum, sq, most, mg, mr, least, lg, lr = l.split("\t")
            row = (int(n), float(sum), float(sq), (float(most), w, int(mg), int(mr)), (float(least), w, int(lg), int(lr)))
            data[key].add(*row)
            if w[0] == "match" and key.split("/")[0] in ("match", "uneven"): by[tuple(w[1:4] + [w[4]])][key].add(*row)
    return data, by, files


def again(x, key=""):
    """The command that shows an example."""
    if not x: return ""
    _, w, game, round = x
    if w[0] == "match":
        level, trials = re.match(r"([a-z]+)(\d*)", w[4]).groups()
        return f"matches --map {w[1]} -g {w[2]} -p {w[3]} -l {level}{' --trials ' + trials if trials else ''} --seed {w[5]} --show {game} --round {round}"
    if w[0] == "piece":
        _, unit, foes, field, who, *_ = key.split("/")
        return f"pieces --unit {unit} --foes {foes} --map {field}{' -l easy' if who == 'charging' else ''} --seed {w[2]} --show {game}"
    return ""


def table(head, rows, top):
    print("\n| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in rows[:top]: print("| " + " | ".join(str(c) for c in r) + " |")
    if len(rows) > top: print(f"\n({len(rows) - top} more)")


def num(x): return f"{x:.0f}" if abs(x) >= 100 else f"{x:.1f}" if abs(x) >= 10 else f"{x:.2f}"


def units(root=ROOT):
    w = [l.split() for l in (root / "data/units.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
    return {u[0]: u for u in w}


def peers(book, u):
    """The units of the same kind and about the same cost, or of the same kind if there are too few."""
    same = [v for v in book.values() if v[2] == u[2] and v[0] != u[0]]
    near = [v for v in same if 0.65 <= int(v[3]) / int(u[3]) <= 1.55]
    return near if len(near) >= 4 else same


def odd_units(data, book, least=60):
    """(how odd, unit, metric, value, noise, the middle of its peers, sum) for all that is clearly out of line."""
    out = []
    for m, words, floor in METRICS:
        have = {u: data[f"unit/{u}/{m}"] for u in book if f"unit/{u}/{m}" in data and data[f"unit/{u}/{m}"].n >= least}
        # A skill that heals or slows is not weak because it fells nobody.
        if m.startswith("use/"): have = {u: s for u, s in have.items() if STRIKES & set(book[u][15].split(","))}
        for u, s in have.items():
            others = [have[v[0]].mean for v in peers(book, book[u]) if v[0] in have]
            if len(others) < 4: continue
            mid = statistics.median(others)
            spread = 1.4826 * statistics.median(abs(o - mid) for o in others)
            sure = max(abs(s.mean - mid) - s.noise, 0)
            sure = mid + sure if s.mean > mid else mid - sure
            times = (sure + floor) / (mid + floor)
            if abs(sure - mid) > spread and abs(math.log(times)) > math.log(1.2 if m == "match/won" else 1.6): out.append((abs(math.log(times)), u, words, s.mean, s.noise, mid, times, s))
    return sorted(out, key=lambda r: -r[0])


def report(o):
    data, by, files = load(o.folder)
    book = units()
    if o.unit: return about(data, o.unit)
    games = collections.Counter()
    for (_, _, _, level), rows in by.items():
        for k in ("match/all/rounds", "uneven/all/rounds"): games[level] += rows[k].n
    print(f"# Outliers\n\n{sum(games.values())} matches ({', '.join(f'{n} {l}' for l, n in games.items())}) in {len(by)} settings, {len(files)} files.")

    print("\n## Units far from others of their kind and cost\n\nHow far: how many times the middle of its peers, chance taken off. Peers are of the same kind and cost, and for skills only those that do damage. Being far off is a question and not yet a fault.")
    odd = odd_units(data, book)
    table(["unit", "cost", "what", "it", "+-", "peers", "how far", "again"],
          [(u, book[u][3], words, num(v), num(noise), num(mid), f"x {times:.1f}", again(s.most if v > mid else s.least)) for score, u, words, v, noise, mid, times, s in odd], o.top)
    print("\nUnits with the most such lines: " + ", ".join(f"{u} {n}" for u, n in collections.Counter(r[1] for r in odd).most_common(20)))

    print("\n## Skills")
    rows = []
    for u, w in book.items():
        used, use = data.get(f"unit/{u}/match/uses"), data.get(f"unit/{u}/use/points")
        if not used: continue
        nothing = data.get(f"unit/{u}/use/nothing")
        rows.append((used.mean, u, [t for t in w[15].split(",") if f"skill/{t}/nothing" in data or t in SKILLS], used, use, nothing))
    rows.sort(key=lambda r: r[0])
    table(["unit", "skill", "matches", "uses a match", "uses that changed nothing", "points per 100 cost and use", "felled a use"],
          [(u, ",".join(t), used.n, num(m), f"{100 * no.mean:.0f}%" if no else "-", num(use.mean) if use else "-", num(data[f'unit/{u}/use/fell'].mean) if use else "-") for m, u, t, used, use, no in rows], o.top)
    print("\nMarks that were of use before they wore off (a rallied or shaken squad struck, a hexed one was hit, a barrier soaked, a snared one could not strike):",
          ", ".join(f"{k.split('/')[1]} {100 * s.mean:.0f}% of {s.n}" for k, s in data.items() if k.endswith("/paid")))
    print("\nChanged nothing: " + ", ".join(f"{k.split('/')[1]} {100 * s.mean:.0f}% of {s.n}" for k, s in data.items() if k.startswith("skill/") and k.endswith("/nothing") and s.mean > 0))

    never(data, book, o.top)
    matches(by, o.top)
    pieces(data, book, o.top)
    blows(data, book, o.top)


SKILLS = "rally warcry snare firestorm surge barrier smoke tunnel leap shove fortify volley deadeye flurry gate hex raise wind bloom breath".split()


def never(data, book, top):
    orders = data["match/all/orders"].mean
    print("\n## What never or hardly ever happens")
    least = 300
    dead, rare = [], []
    for u, w in book.items():
        for t in w[15].split(","):
            s = data.get(f"unit/{u}/trait/{t}")
            if s and s.n >= least: (dead if s.sum == 0 else rare).append((s.mean, u, t, s))
    print(f"\nEach order was played again without one ability of one unit on the board. Changed nothing in at least {least} orders:", ", ".join(f"{u} {t} (0 of {s.n})" for _, u, t, s in dead) or "none")
    rare.sort(key=lambda r: r[0])
    table(["ability", "orders tried", "orders it changed in a match with that unit", "again"], [(f"{u} {t}", s.n, num(m * orders), again(s.most)) for m, u, t, s in rare], top)
    print("\nThe same by ability:", ", ".join(f"{k.split('/')[1]} {num(s.mean * orders)}" for k, s in sorted(data.items(), key=lambda x: x[1].mean) if k.startswith("trait/") and k.endswith("/mattered")))
    print("\nSkills nobody used:", ", ".join(t for t in SKILLS if f"skill/{t}/nothing" not in data) or "none")
    print("\nReasons for damage that never came up:", ", ".join(r for r in REASONS if f"reason/{r}/percent" not in data) or "none", "| keen ears heard", data["trait/keen-ears/heard"].n, "fights")
    print("\nOaths:")
    names = sorted({k.split("/")[1] for k in data if k.startswith("oath/")})
    def of(n, k): return data.get(f"oath/{n}/{k}")
    table(["faction", "armies", "bowl full", "kept once full", "points it was worth at once, % of the army", "changed nothing"],
          [(n, of(n, "full").n, f"{100 * of(n, 'full').mean:.0f}%", f"{100 * of(n, 'kept once full').mean:.0f}%" if of(n, "kept once full") else "-", num(of(n, "points").mean) if of(n, "points") else "-",
            f"{100 * of(n, 'nothing').mean:.0f}%" if of(n, "nothing") else "-") for n in names if of(n, "full")], 99)
    print("\nExtras:", ", ".join(f"{k[6:]} {s.n if k.endswith(('/had', '/helped')) else f'{100 * s.mean:.0f}%'}" for k, s in sorted(data.items()) if k.startswith("extra/")))
    print("\nTiles, how often:")
    drawn = collections.Counter(LETTERS.get(c) for f in (ROOT / "data/maps").glob("*.txt") for c in f.read_text().split("\nmap:")[1])
    table(["ground", "tiles on all maps", "a squad stopped there", "it covered somebody", "it was changed"], [(g, drawn[g], *(data[f"tile/{g}/{k}"].n if k != "covered" or g in COVERS else "-" for k in ("stood", "covered", "changed"))) for g in GROUNDS], 99)
    print(f"\nUpper floors: {data['tile/upstairs/stood'].n} stops. Powder went off {data['tile/Powder/exploded'].n} times. Tiles trampled: {data['tile/any/trampled'].n}.")
    print("\nShrines taken in under half of the matches:", ", ".join(f"{k[7:-6]} {100 * s.mean:.0f}%" for k, s in sorted(data.items(), key=lambda x: x[1].mean) if k.startswith("shrine/") and s.mean < 0.5) or "none")
    houses = sorted(((s.mean, k[6:-8]) for k, s in data.items() if k.startswith("house/")))
    print(f"\nHouses nobody ever entered: {sum(m == 0 for m, _ in houses)} of {len(houses)}: " + ", ".join(k for m, k in houses if m == 0))
    print("\nMap events:")
    table(["event", "came", "squads swept each time"], sorted(((k[6:-5], f"{100 * s.mean:.0f}%", num(data[k[:-4] + "swept"].mean) if k[:-4] + "swept" in data else "-") for k, s in data.items() if k.startswith("event/") and k.endswith("/came")), key=lambda r: int(r[1][:-1])), 99)


def matches(by, top):
    print("\n## Matches that are no fun, by map, objective, size and level")
    asks = [("over by round 3", 0.05, 1), ("someone never saw an enemy", 0.02, 1), ("someone never struck", 0.05, 1), ("lost with half an army", 0.3, 1), ("longest lull", 2.5, 1), ("quiet rounds %", 40, 1), ("first blow in round", 4.5, 1),
            ("end time", 0.25, 1), ("draw", 0.02, 1), ("ahead after 2 rounds won", 0.75, 1), ("lost in 2 rounds %", 25, 1), ("rounds to wait once out", 5, 1), ("lead changes", 0.5, -1), ("rounds", 5, -1), ("rounds", 16, 1)]
    for name, limit, sign in asks:
        rows = []
        for where, r in by.items():
            s = r.get(f"match/all/{name}")
            if s and s.n >= (5 if where[3].startswith("hard") else 20) and (s.mean - limit) * sign > 0: rows.append((s.mean * -sign, " ".join(where), num(s.mean), num(s.noise), s.n, again(s.most if sign > 0 else s.least)))
        if rows: print(f"\n**{name}** {'over' if sign > 0 else 'under'} {limit}:"); table(["where", "it", "+-", "matches", "again"], [r[1:] for r in sorted(rows)], min(top, 12))
    rows = []
    for where, r in by.items():
        for k, s in r.items():
            if " wins of fair" in k and k.startswith("match/") and s.n >= 40 and abs(s.mean - 1) > s.noise + 0.15: rows.append((-abs(s.mean - 1), " ".join(where), k.split("/")[2].replace(" wins of fair", ""), num(s.mean), num(s.noise), s.n))
    print("\n**Decided by the place or the turn** (1 is fair):"); table(["where", "who", "wins", "+-", "matches"], [r[1:] for r in sorted(rows)], top)
    print("\n**How matches end**, by objective, and what the best loser still had:")
    ends = collections.defaultdict(lambda: collections.defaultdict(Sum))
    for where, r in by.items():
        for k, s in r.items():
            if s.n: ends[where[1], "hard" if where[3].startswith("hard") else where[3], k.split("/")[0]][k.split("/")[2]].add(s.n, s.sum, s.sq, s.most, s.least)
    def share(r, k): return f"{100 * r[k].mean:.0f}%"
    table(["objective", "level", "armies", "matches", "rounds", "how", "best loser had left", "lost with half an army or more", "by round 3", "ahead after 2 rounds won", "defenders won"],
          [(g, l, "one at 40%" if kind == "uneven" else "even", r["rounds"].n, num(r["rounds"].mean), ", ".join(f"{k[4:]} {share(r, k)}" for k in list(r) if k.startswith("end ") and r[k].mean > 0.005), f"{r['best loser had left %'].mean:.0f}%",
            share(r, "lost with half an army"), share(r, "over by round 3"), share(r, "ahead after 2 rounds won") if r["ahead after 2 rounds won"].n else "-", share(r, "defenders won") if r["defenders won"].n else "-") for (g, l, kind), r in sorted(ends.items())], 99)


def pieces(data, book, top):
    got = collections.defaultdict(dict)
    for k, s in data.items():
        if k.startswith("piece/"):
            _, u, foes, field, who, what = k.split("/")
            got[u, foes][field, who, what] = (s, k)
    if not got: return
    print("\n## One squad alone, led as well as it can be\n\nAgainst 12 typical squads and 3 times three at once, on open and on broken ground, led by a computer player and by one that always runs at it. It counts only if it works against both and on both.")
    def surely(cell, what): return all(s.mean > 0.99 for (_, _, x), (s, _) in cell.items() if x == what)
    rows = []
    for u, w in book.items():
        cells = {f: got[u, f] for (v, f) in list(got) if v == u}
        if not cells: continue
        cost = int(w[3])
        def worth(f): return sum(int(book[x][3]) for x in f.split(","))
        clean = [f for f, c in cells.items() if surely(c, "untouched")]
        won = [f for f, c in cells.items() if surely(c, "won")]
        one = [f for f, c in cells.items() if surely(c, "every blow fells")]
        rows.append((sum(worth(f) for f in won) / cost, u, cost, won, clean, one, sum(worth(f) for f in clean) / cost, cells))
    def names(f): return ", ".join(sorted(f, key=lambda x: (-x.count(","), x))) or "-"
    def example(cells, f, what):
        s, k = next(v for (a, b, x), v in cells[f].items() if x == what)
        return again(s.most, k)
    print("\n**Wins without ever being hit**, by the points it beats so for each point it costs:")
    table(["unit", "cost", "beats", "how many of 15", "whom", "again"], [(u, c, num(x), len(clean), names(clean), example(cells, clean[-1], "untouched")) for _, u, c, won, clean, one, x, cells in sorted(rows, key=lambda r: -r[6]) if clean], top)
    print("\n**Fells every one of them with one blow each:**")
    table(["unit", "cost", "how many of 15", "whom", "again"], [(u, c, len(one), names(one), example(cells, one[-1], "every blow fells")) for _, u, c, won, clean, one, x, cells in sorted(rows, key=lambda r: (-len(r[5]), r[2])) if one], top)
    print("\n**Beats the most for its points**, hit or not:")
    table(["unit", "cost", "beats", "how many of 15", "three at once"], [(u, c, num(x), len(won), names([f for f in won if "," in f])) for x, u, c, won, clean, one, _, cells in sorted(rows, key=lambda r: -r[0])], top)
    print("\n**Dear units (150 points or more) that beat the least:**")
    table(["unit", "cost", "beats", "how many of 15", "whom"], [(u, c, num(x), len(won), names(won)) for x, u, c, won, *_ in sorted(rows, key=lambda r: r[0]) if c >= 150], top)


def blows(data, book, top):
    got = collections.defaultdict(list)
    for k, s in data.items():
        if k.startswith("blow/"):
            _, u, way, foe = k.split("/")
            if s.mean >= 1: got[u, way].append((int(book[foe][3]), foe))
    if not got: return
    print("\n## Fells a full, dearer squad with one order, in the open and with average luck")
    rows = sorted(got.items(), key=lambda x: -sum(c for c, _ in x[1]) / int(book[x[0][0]][3]))
    table(["unit", "cost", "range", "with", "how many dearer kinds", "the dearest"], [(u, book[u][3], book[u][13], way, f"{len(v)} of {sum(int(w[3]) > int(book[u][3]) for w in book.values())}", ", ".join(f"{f} {c}" for c, f in sorted(v, reverse=True)[:4])) for (u, way), v in rows], top)
    print("\n## Comes 2 tiles nearer, strikes and gets away in the same turn\n\nTiles from its enemy at the end, in the open, beyond its own range. Flyers and squads with nimble or trample slip away from fighters, others stay, and a swoop ends 2 tiles back. With skirmish nobody strikes back either.")
    far = [(round(s.mean) - int(book[u][13].split("-")[1]), u) for u in book if (s := data.get(f"away/{u}"))]
    table(["unit", "cost", "range", "tiles", "abilities"], [(u, book[u][3], book[u][13], n, book[u][15]) for n, u in sorted(far, reverse=True) if n > 0], top)


def about(data, unit):
    for k, s in data.items():
        if f"/{unit}/" in k and s.n: print(f"{k[len('unit/'):]:58} {num(s.mean):>7} +-{num(s.noise):6} of {s.n:6}  most {num(s.most[0])}: {again(s.most, k)}")


RUN = r"""@echo off
rem Plays for a long time with low priority and writes into results\. Stop it when you like and start it again: it goes on.
rem run.cmd 1/2 and run.cmd 2/2 share the work between two windows or two computers. "set BLOOD_THREADS=8" before it uses 8 processors.
cd /d "%~dp0"
set PART=%1
if "%PART%"=="" set PART=1/1
if "%PART:~0,2%"=="1/" call :do blows
call :do pieces -n 5 --part %PART%
call :do matches -n 2000 --part %PART%
call :do matches -l hard -n 100 --trials 100 --part %PART%
echo Done. Copy the folder "results" back.
exit /b
:do
start "" /b /wait /belownormal outliers.exe %* --to results
rem Once more, it goes on where it was.
if errorlevel 1 start "" /b /wait /belownormal outliers.exe %* --to results
if errorlevel 1 pause
exit /b
"""


ABUSE = r"""@echo off
rem Looks for ways to win far too easily (sim/abuse.blood), with low priority, and writes into abuse\. Stop it when you like and start it again: it goes on.
rem "abuse.cmd 2" in a second window or on a second computer is another search, and its files add up with the first. "set BLOOD_THREADS=8" before it uses 8 processors.
cd /d "%~dp0"
set SEED=%1
if "%SEED%"=="" set SEED=1
for %%p in (1000 500 750 1500 2000 3000) do for %%g in (rout base shrines) do start "" /b /wait /belownormal abuse.exe %%g -p %%p --seed %SEED% --to abuse --wide 3 --rounds 14 --size 32 --each 8 --fresh 50 --trials 100
echo Done. Copy the folder "abuse" back and read its .md files. duel.exe shows an example again: the line after "again:".
"""


def pack(to):
    import measure
    to = pathlib.Path(to)
    with tempfile.TemporaryDirectory(dir=measure.KEEP) as small:  # only these two members: the others want packages that the simulator does not
        small = pathlib.Path(small)
        for d in ("rules", "sim"): shutil.copytree(ROOT / d, small / d)
        (small / "workspace.blood").write_text('Workspace { members: ["rules", "sim"], toolchain: "0.0.25" }\n')
        code = measure.build(small, measure.KEEP / f"windows-{measure.fingerprint(measure.sources())}", "windows", only=("outliers", "abuse", "duel"))
    shutil.copytree(ROOT / "data/maps", to / "data/maps", dirs_exist_ok=True)
    for f in ("units.txt", "matchups.txt"): shutil.copy(ROOT / "data" / f, to / "data")
    for f in ("outliers.exe", "abuse.exe", "duel.exe"): shutil.copy(code / f, to)
    (to / "run.cmd").write_text(RUN.replace("\n", "\r\n"), newline="")
    (to / "abuse.cmd").write_text(ABUSE.replace("\n", "\r\n"), newline="")
    print("ready:", to)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="?")
    p.add_argument("--top", type=int, default=25)
    p.add_argument("--unit")
    p.add_argument("--pack")
    o = p.parse_args()
    if o.pack: pack(o.pack)
    elif o.folder: report(o)
    else: p.error("say which folder")


if __name__ == "__main__": main()
