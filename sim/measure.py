#!/usr/bin/env python3
"""Measures the balance with thousands of matches between computer players. Needs numpy and Blood on the PATH or in ~/.blood, `lld` for the Mac and MinGW for Windows.

    python3 sim/measure.py units                what every squad is worth; --apply moves the costs half the way there
    python3 sim/measure.py peoples              armies of one people, as a share of fair; --apply moves all costs of a people
    python3 sim/measure.py seats                turn order and start on every map and mode, how long matches last and how they end; --maps a,b only there
    python3 sim/measure.py sieges               how often the keep holds, for some numbers of rounds
    python3 sim/measure.py waves                how often the shrine holds; --sizes normal:160,normal:170 tries other hordes
    python3 sim/measure.py oaths                wins with and without each blood oath
    python3 sim/measure.py extras --only 3      wins with and without an extra of the army (here the early oath); --scale 10 for each people
    python3 sim/measure.py kite                 shooting and stepping back out of reach
    python3 sim/measure.py nothing              checks the arithmetic itself

A run may be stopped at any time. The same command goes on where it stopped, and shows the table at the end. What was
played lies in ~/.cache/blood-game/balance-2, in a folder for each version of the rules, units and maps, with a copy
of them, so files may change here while it runs. `--mac` also sends work to the Mac and `--pc` to the gaming
PC, one job at a time for each through the render queue. `--scale 0.1` plays a tenth of the matches. A long run belongs in a service:

    systemd-run --user -d -E PATH --collect -p CPUWeight=20 -u bg-units sh -c 'python3 sim/measure.py units --mac > units.txt 2>&1'

"+-" is two standard errors: how far a number can be off by chance.
"""
import argparse, collections, hashlib, json, os, pathlib, shutil, subprocess, sys, time
os.environ["OPENBLAS_NUM_THREADS"] = "4"
import numpy as np
import farm_job

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEEP = pathlib.Path.home() / ".cache/blood-game/balance-2"
FARM = pathlib.Path.home() / ".cache/blood-game/farm"
UNITS = ROOT / "data/units.txt"
WIDTHS = [15, 13, 8, 4, 4, 5, 2, 8, 8, 2, 5, 6, 5, 4, 2, 0]
# Matches in one command, so that it takes well under a minute.
BATCH = {"normal": 1000, "hard": 40}
# Seconds of one core that a job for the Mac may take: under two minutes there, because others wait for it. A longer part is played here.
JOB = 2000
# Where the columns of units begin in the simulator's table. Before: match, won, turn, start, oath, rounds, orders, shots, steps back, out of reach, percent left.
FIRST = 11

# What the simulator calls in the Mac's system library. If a link for the Mac says "undefined symbol", add it here.
MAC_CALLS = """
_NSGetEnviron __error _exit _tlv_atexit _tlv_bootstrap atexit bzero calloc clock_gettime clock_gettime_nsec_np close dlerror dlsym dprintf dup2 fchmod
fcntl fflush free fstat fstatat fsync getentropy getenv getpagesize getpid getppid getrlimit issetugid kevent64 mach_port_deallocate mach_thread_self
madvise malloc memchr memcmp memcpy memmove memset memset_pattern16 mmap mprotect munmap nanosleep open openat os_sync_wait_on_address
os_sync_wait_on_address_with_timeout os_sync_wake_by_address_all os_sync_wake_by_address_any pipe posix_memalign pthread_atfork pthread_attr_destroy
pthread_attr_init pthread_attr_set_qos_class_np pthread_attr_setguardsize pthread_attr_setstacksize pthread_create pthread_detach
pthread_is_threaded_np pthread_join pthread_key_create pthread_main_np pthread_self pthread_setspecific raise read realloc renameat sched_yield
sigaction sigaltstack sigprocmask strlen sysconf sysctl sysctlbyname task_self_trap thread_info unlinkat write
"""

Map = collections.namedtuple("Map", "name points modes players")


def units():
    return [l.split() for l in UNITS.read_text().splitlines() if l.strip() and not l.startswith("#")]


def write(costs):
    out, i = [], 0
    for l in UNITS.read_text().splitlines(True):
        if l.strip() and not l.startswith("#"):
            w = l.split()
            w[3] = str(costs[i])
            i += 1
            l = " ".join(c.rjust(n) if k in (3, 4, 5, 6, 9, 14) else c.ljust(n) for k, (c, n) in enumerate(zip(w, WIDTHS))).rstrip() + "\n"
        out.append(l)
    UNITS.write_text("".join(out), newline="\n")


def maps(root=ROOT):
    all = []
    for f in sorted((root / "data/maps").glob("*.txt")):
        w = [l.split() for l in f.read_text().split("map:")[0].splitlines() if l.strip()]
        all.append(Map(f.stem, [int(x) for l in w if l[0] == "points:" for x in l[1:]], {l[1]: int(l[2]) if len(l) > 2 else 0 for l in w if l[0] == "mode:"},
                       sum(l[0] == "start:" for l in w)))
    return all


def fields(command):
    """The options of a command, such as {"-p": "1000"}, and its map."""
    w = command.split()
    return {a: b for a, b in zip(w[2:], w[3:] + [""]) if a.startswith("-")}, w[1]


def effort(command, players):
    o, name = fields(command)
    hard = "hard" in (o.get("-l"), o.get("--horde"), o.get("--la"))  # `duel` names the level of its first army so
    waves = 8 if hard and o.get("-g") == "waves" else 1  # Measured on the Mac: a hard horde is many soldiers, and every one of them is thought through.
    return int(o["-n"]) * 0.0105 * (int(o["-p"]) * players[name] / 2000) ** 1.7 * (0.9 * int(o["--trials"]) if hard else 1) * waves


def sources():
    return sorted(f for d in ("rules", "sim") for f in (ROOT / d).glob("*.blood") if not f.name.endswith("_tests.blood"))


def fingerprint(files): return hashlib.sha256(b"".join(f.name.encode() + f.read_bytes() for f in files)).hexdigest()[:12]


def build(root, at, system=None, only=("sim", "duel", "armies", "outliers")):
    """`sim`, `duel`, `armies` and `outliers` in a folder, or `only` some of them, unless they are there. For the Mac they are linked here too, against nothing but a list of names, and for Windows as in pack/release."""
    env = {**os.environ, "BLOOD_JOBS": "3"}
    if system == "windows":
        store = KEEP / "windows-store"  # its own: Blood does not see that another compiler made what it kept, and wants it closed to others
        store.mkdir(mode=0o700, parents=True, exist_ok=True)
        env |= {"BLOOD_CC": str(ROOT / "pack/cc/clang"), "SUBSYSTEM": "console", "BLOOD_CACHE_DIR": str(store), "BLOOD_WIN_DIRECT_LLD": "0", "BLOOD_NO_RELR": "1", "BLOOD_CPU": "x86-64-v2"}
    if system == "mac":
        sdk = KEEP / "macsdk"
        (sdk / "usr/lib").mkdir(parents=True, exist_ok=True)
        (sdk / "SDKSettings.json").write_text('{"Version":"15.0","MaximumDeploymentTarget":"15.99","CanonicalName":"macosx15.0"}')
        names = ", ".join("_" + n for n in MAC_CALLS.split())
        (sdk / "usr/lib/libSystem.tbd").write_text("--- !tapi-tbd\ntbd-version: 4\ntargets: [ arm64-macos ]\ninstall-name: '/usr/lib/libSystem.B.dylib'\ncurrent-version: 1351\n"
                                                   f"exports:\n  - targets: [ arm64-macos ]\n    symbols: [ {names} ]\n...\n")
        cc = KEEP / "mac-cc"
        cc.write_text(f'#!/bin/sh\ncase "$1" in @*) exec clang -mlinker-version=907 --ld-path=/usr/bin/ld64.lld -isysroot {sdk} "$@" ;; esac\nexec clang "$@"\n')
        cc.chmod(0o755)
        env |= {"BLOOD_CC": str(cc), "BLOOD_MACOSX_SDK": str(sdk), "SDKROOT": str(sdk)}
    target = {"mac": ["--target", "aarch64-apple-darwin"], "windows": ["--target", "windows-x64"]}.get(system, [])
    at.mkdir(parents=True, exist_ok=True)
    for name, entry in (("sim", "sim.main"), ("duel", "sim.duel.main"), ("armies", "sim.armies.main"), ("outliers", "sim.outliers.main"), ("abuse", "sim.abuse.main")):
        if name not in only: continue
        if system == "windows" or not system and os.name == "nt": name += ".exe"
        if (at / name).exists(): continue
        new = at / f"new-{name}"
        subprocess.run([*([] if os.name == "nt" else ["nice", "-n", "15"]), shutil.which("blood") or str(pathlib.Path.home() / ".blood/bin/blood"), "build", entry, *target, "-o", str(new)],
                       cwd=root, env=env, check=True, stdout=sys.stderr)
        new.replace(at / name)
    return at


class Runner:
    """Plays commands of the simulator with this version of the game, each only once."""

    def __init__(self, o):
        self.o = o
        # The file says that this computer is to stay calm. Then everything goes through the queue.
        if o.mac and (FARM / "easy").exists(): o.threads = 0
        files = sources() + [ROOT / "data/units.txt", ROOT / "data/matchups.txt", ROOT / "data/levels.txt", *sorted((ROOT / "data/maps").glob("*.txt"))]
        self.at = KEEP / fingerprint(files)
        for f in files + [ROOT / "sim/farm_job.py"]:
            to = self.at / f.relative_to(ROOT)
            to.parent.mkdir(parents=True, exist_ok=True)
            if not to.exists() or f.name == "farm_job.py": shutil.copy(f, to)
        (self.at / "workspace.blood").write_text('Workspace { members: ["rules", "sim"], toolchain: "0.0.30" }\n')
        (self.at / "out").mkdir(exist_ok=True)
        # New costs need no new programs.
        code = fingerprint(sources())
        self.bin = build(self.at, KEEP / f"sim-{code}")
        shutil.rmtree(self.at / "build/windows", ignore_errors=True)  # the queue gives the PC whatever brings programs for it
        for system in ["mac"] * o.mac + ["windows"] * o.pc: shutil.copytree(build(self.at, KEEP / f"{system}-{code}", system), self.at / "build" / system, dirs_exist_ok=True)
        self.players = {m.name: m.players for m in maps()}

    def file(self, command):
        name = command.replace(" ", "_").replace("/", "-")
        # Linux allows 255 characters, and a list of many squads is longer.
        if len(name) > 240: name = name[:200] + "_" + hashlib.sha256(name.encode()).hexdigest()[:16]
        return self.at / "out" / (name + ".txt")

    def keep(self, command, text):
        part = self.file(command).with_suffix(".part")
        part.write_text(text)
        part.replace(self.file(command))

    def farm(self, *words): return subprocess.run([str(FARM / "farm"), *words], cwd=self.at, check=True, capture_output=True, text=True).stdout.strip()

    def run(self, commands):
        todo = [c for c in dict.fromkeys(commands) if not self.file(c).exists()]
        began, all, there, mac, trouble = time.time(), len(todo), [], 0, 0
        while todo or there:
            for one in there[:]:
                name, tag, sent = one
                job = FARM / "jobs" / name
                late = self.o.threads > 0 and not todo and not (job / "out").exists()
                if late:
                    # What is left goes faster here than through the queue.
                    self.farm("drop", name)
                    trouble = 3
                if late or (job / "done").exists() or (job / "no-mac").exists():
                    result = self.at / f"build/art/sim/{tag}.json"
                    if result.exists():
                        for c, text in json.loads(result.read_text()).items(): self.keep(c, text)
                        mac += len(sent)
                    elif not late:
                        trouble += 1
                        print("the Mac or the PC failed at", name, flush=True)
                    todo += [c for c in sent if not self.file(c).exists()]
                    there.remove(one)
            # One for each, so that neither waits.
            while len(there) < self.o.mac + self.o.pc and len(todo) > (self.o.threads > 0) and trouble < 3:
                sent, sum = [], 0
                while len(todo) > (self.o.threads > 0) and sum + effort(todo[-1], self.players) < JOB:
                    sent.append(todo.pop())
                    sum += effort(sent[-1], self.players)
                tag = f"m{time.time_ns() // 1000000}"
                if not sent: break
                there.append((self.farm("add", "-p", "9", "sim/farm_job.py", "--", tag, *sent), tag, sent))
            if todo and self.o.threads > 0:
                c = todo.pop(0)
                self.keep(c, farm_job.play(self.at, self.bin, c, self.o.threads))
            elif there: time.sleep(3)
            elif todo: sys.exit("the Mac and the PC failed three times, or the parts are too long for it; run it again with --threads 4")
            print(f"{all - len(todo) - len([c for one in there for c in one[2]])} of {all} parts, {mac} on the Mac and the PC, {time.time() - began:.0f} s", file=sys.stderr, flush=True)

    def batches(self, command, games, level="normal"):
        """The same matches in parts, each with its own seed."""
        games = max(20, round(games * self.o.scale))
        n = min(BATCH[level], games)
        # More trials make a match longer, and a part must stay under two minutes on the Mac.
        if level == "hard": n = max(1, n * 100 // max(self.o.trials, 100))
        more = f" --trials {self.o.trials}" if level == "hard" else ""
        return [f"{command}{more} -n {n} --seed {self.o.seed * 1000 + k}" for k in range(round(games / n))]

    def matches(self, commands):
        """A list of matches, each a list of armies."""
        out = []
        for c in commands:
            for l in self.file(c).read_text().splitlines():
                w = [int(x) for x in l.split()]
                if w[2] == 0: out.append([])
                out[-1].append(w)
        return out


def settings(some=lambda m, g: True):
    return [(m, g) for m in maps() for g in m.modes if g not in ("siege", "waves") and some(m, g)]


def paired(m, g): return g == "siege" or g == "base" and m.players == 4


def noise(rate, n): return 200 * np.sqrt(max(rate * (1 - rate), 1e-9) / max(n, 1))


def fit(batches, costs, trust):
    """Strength of an army = sum of its squads' worth. The chance to win follows from the strengths in the match.
    Turn order and start count too, for each map and mode, so a lucky seat isn't credited to a unit."""
    n, data, extra = len(costs), [], 0
    for games in batches:
        games = [g for g in games if any(a[1] for a in g)]
        seats = len(games[0])
        x = np.zeros((len(games), seats, n + 2 * seats), np.float32)
        for a, g in enumerate(games):
            for b, w in enumerate(g):
                np.add.at(x[a, b], w[FIRST:], 1)
                x[a, b, n + w[2]] = x[a, b, n + seats + w[3]] = 1
        data.append((x, np.array([[w[1] for w in g] for g in games], np.float32), np.r_[np.arange(n), n + extra + np.arange(2 * seats)]))
        extra += 2 * seats
    value = 0.004  # what one point is worth; found by the fit
    beta = np.r_[value * costs, np.zeros(extra)]
    for _ in range(12):
        weight = np.r_[1 / (trust * value * costs) ** 2, np.full(extra, 4.0)]
        gradient, curve = -weight * (beta - np.r_[value * costs, np.zeros(extra)]), np.diag(weight)
        for x, won, at in data:
            s = x @ beta[at]
            p = np.exp(s - s.max(1, keepdims=True))
            p /= p.sum(1, keepdims=True)
            p = p.astype(np.float32)
            flat = x.reshape(-1, x.shape[2])
            gradient[at] += (won - p).reshape(-1) @ flat
            # The spread of each match around its own mean.
            flat = ((x - (p[:, None] @ x)) * np.sqrt(p)[..., None]).reshape(flat.shape)
            curve[np.ix_(at, at)] += flat.T @ flat
        step = np.linalg.solve(curve, gradient)
        beta = beta + step
        if np.abs(step).max() < 1e-3 * np.abs(beta).max(): break
        value = float(beta[:n] @ costs / (costs @ costs))
    return beta[:n] / value, np.sqrt(np.diag(np.linalg.inv(curve)))[:n] / value


def measure_units(r):
    """Half the settings with armies of any units, half with armies of one people. With --only, one of these squads is in every second army,
    and the others are taken to be worth about what they cost, so a seventh of the matches is enough."""
    only = r.o.only.split(",") if r.o.only else []
    plays = [(m, g, ("mixed", "faction")[k % 2]) for k, (m, g) in enumerate((m, g) for m in maps() for g in m.modes if g != "waves" and not (paired(m, g) and g == "base"))]
    # One squad may cost 40% of an army at most.
    dearest = max((int(w[3]) for w in units() if w[0] in only), default=0)
    plays = [p for p in plays if p[0].points[0] * 0.4 >= dearest]
    hard = r.o.level == "hard"  # Ninety times slower, so only two players, and only for a few squads.
    if hard: plays = [p for p in plays if only and p[0].players == 2 and p[0].points[0] <= 2000]
    parts = [r.batches(f"sim {m.name} -p {m.points[0]} -g {g} -a {'mixed' if only else a} --spread 25" + (f" --with {r.o.only}" if only else "") + (" -l hard" if hard else ""), 600 * len(only) ** 0.5 if only else 4000, r.o.level)
             for m, g, a in plays]
    r.run([c for p in parts for c in p])
    batches = [r.matches(p) for p in parts]
    rows, costs = units(), np.array([int(w[3]) for w in units()], float)
    worth, error = fit(batches, costs, np.array([0.5 if w[0] in only else 0.05 for w in rows]) if only else 0.3)
    worth *= costs.mean() / worth.mean()
    new = np.clip(np.round((costs + worth) / 10) * 5, 20, 900).astype(int)
    if only: new = np.where([w[0] in only for w in rows], np.round(worth / 5) * 5, costs).astype(int)
    print(f"{sum(map(len, batches))} matches, {len(plays)} settings; costs off by {np.abs(worth / costs - 1).mean():.1%} on average, +- {np.median(2 * error / costs):.1%}")
    print("unit               people           cost worth    +-   new")
    for i in np.argsort(worth / costs):
        if only and rows[i][0] not in only: continue
        print(f"{rows[i][0]:18} {rows[i][1]:15} {costs[i]:5.0f} {worth[i]:5.0f} {2 * error[i]:5.0f} {new[i]:5d}")
    if r.o.apply: write(new)


def measure_peoples(r):
    level = r.o.level
    # The hard player only checks, on a few maps.
    few = ("council-ring", "twin-towers", "the-wedding", "rat-market", "first-landing", "gate-of-ryole", "crossroads", "the-quarry")
    plays = settings(lambda m, g: level == "normal" or m.name in few and g == ("rout" if m.name in few[1:3] + few[5:6] else "shrines"))
    parts = [r.batches(f"sim {m.name} -p {m.points[0]} -g {g} -a faction -l {level}", 2000 if level == "normal" else 400, level) for m, g in plays]
    r.run([c for p in parts for c in p])
    rows = units()
    share = collections.defaultdict(list)
    for (m, g), p in zip(plays, parts):
        won = collections.defaultdict(list)
        for game in r.matches(p):
            for w in game:
                if w[FIRST:]: won[rows[w[FIRST]][1]].append(w[1])
        fair = 1 / 2 if paired(m, g) else 1 / m.players
        for f, v in won.items(): share[f].append((np.mean(v) / fair, np.var(v) / len(v) / fair ** 2, len(v)))
    mean = {f: np.mean([s[0] for s in v]) for f, v in share.items()}
    print(f"{level} player, {len(plays)} settings\npeople           share of fair   +-   least  most  armies")
    for f, v in sorted(share.items(), key=lambda x: -mean[x[0]]):
        print(f"{f:16} {mean[f]:13.2f} {2 * np.sqrt(sum(s[1] for s in v)) / len(v):4.2f} {min(s[0] for s in v):7.2f} {max(s[0] for s in v):5.2f} {sum(s[2] for s in v):7}")
    if r.o.apply: write([max(20, round(int(w[3]) * (1 + (mean[w[1]] - 1) * 0.35) / 5) * 5) for w in rows])


def measure_seats(r):
    """Few matches first, and more where it isn't clear yet whether a seat misses 2 points. "in 2" are the matches that are over within two rounds,
    "half" those whose winner still has more than half of the army."""
    some, hard = r.o.maps.split(",") if r.o.maps else [], r.o.level == "hard"
    plays, parts = settings(lambda m, g: not some or m.name in some), {}
    for games in (400,) if hard else (5000, 10000, 20000):
        for k, (m, g) in enumerate(plays):
            if k not in parts or unclear(tables[k]): parts[k] = r.batches(f"sim {m.name} -p {m.points[0]} -g {g} -a mixed{' -l hard' if hard else ''}", games, r.o.level)
        r.run([c for p in parts.values() for c in p])
        tables = {k: seats_of(r.matches(p)) for k, p in parts.items()}
    print("map                   mode    points matches  rounds orders draws  in 2  half  edge of each place in the first round, then of each start, in points   +-")
    for k, (m, g) in enumerate(plays):
        edges, err, n, rounds, orders, draws, quick, half = tables[k]
        off = np.abs(edges).max()
        print(f"{m.name:21} {g:7} {m.points[0]:6} {n:7} {rounds:7.1f} {orders:6.0f} {draws:5.1%} {quick:5.1%} {half:5.1%}  {' '.join(f'{e:+5.1f}' for e in edges[0])}  | {' '.join(f'{e:+5.1f}' for e in edges[1])}  {err:4.1f}"
              + ("  MISSES" if off - err > 2 else "  unclear" if off + err > 2 else ""))


def seats_of(games):
    seats = len(games[0])
    won, by = np.zeros((2, seats)), np.zeros((2, seats))
    for g in games:
        for w in g:
            for kind, at in ((0, w[2]), (1, w[3])): won[kind, at] += w[1]; by[kind, at] += 1
    rate = won / np.maximum(by, 1)
    fair = won[0].sum() / by[0].sum()
    n = len(games)
    return 100 * (rate - fair), noise(fair, n), n, np.mean([g[0][5] for g in games]), np.mean([g[0][6] for g in games]), np.mean([not any(w[1] for w in g) for g in games]), \
        np.mean([g[0][5] <= 2 for g in games]), np.mean([any(w[1] and w[10] > 50 for w in g) for g in games])


def unclear(t): return abs(np.abs(t[0]).max() - 2) < t[1]


def measure_sieges(r):
    plays = [(m, m.modes["siege"] + d) for m in maps() if "siege" in m.modes for d in range(-r.o.around, r.o.around + 1)]
    parts = [r.batches(f"sim {m.name} -p {m.points[0]} -g siege -a {a} --rounds {n} -l {r.o.level}", 5000 if r.o.level == "normal" else 200, r.o.level) for m, n in plays for a in ("mixed", "faction")]
    r.run([c for p in parts for c in p])
    print("map              points rounds  holds, any units  holds, one people   +-")
    for k, (m, n) in enumerate(plays):
        # The attackers go first, so the second player holds the keep.
        rate = [np.mean([g[1][1] for g in r.matches(p)]) for p in parts[2 * k:2 * k + 2]]
        print(f"{m.name:16} {m.points[0]:6} {n:6}{'*' if n == m.modes['siege'] else ' '} {rate[0]:16.1%} {rate[1]:18.1%} {noise(rate[0], len(r.matches(parts[2 * k]))):4.1f}")


def measure_waves(r):
    """The friends are as clever as the horde, because that is who plays on that level."""
    sizes = [(w.split(":")[0], int(w.split(":")[1])) for w in r.o.sizes.split(",")]
    plays = [(m, p, l, s) for m in maps() if "waves" in m.modes for p in m.points for l, s in sizes]
    parts = [r.batches(f"sim {m.name} -p {p} -g waves -a mixed --horde {l} --size {s}{'' if l == 'normal' else f' -l {l}'}", 3000 if l != "hard" else 1000, "hard" if l == "hard" else "normal") for m, p, l, s in plays]
    r.run([c for p in parts for c in p])
    print("map              points  horde    size   held    +-  rounds")
    for (m, p, l, s), part in zip(plays, parts):
        games = r.matches(part)
        held = np.mean([g[0][1] for g in games])
        print(f"{m.name:16} {p:6}  {l:7} {s:4}% {held:6.1%} {noise(held, len(games)):5.1f} {np.mean([g[0][5] for g in games]):7.1f}")


def measure_oaths(r):
    hard = r.o.level == "hard"
    plays = settings(lambda m, g: m.players == 2 and (not hard or m.name in ("council-ring", "the-quarry", "twin-towers")))
    parts = [r.batches(f"sim {m.name} -p {m.points[0]} -g {g} -a faction --trial{' -l hard' if hard else ''}", (6000 if hard else 100000) / len(plays), r.o.level) for m, g in plays]
    r.run([c for p in parts for c in p])
    rows, won = units(), collections.defaultdict(lambda: ([], [], []))
    for p in parts:
        for g in r.matches(p):
            for w in g:
                if not w[FIRST:]: continue
                a = won[rows[w[FIRST]][1]]
                a[w[4] > 0].append(w[1])
                if w[4]: a[2].append(w[4] == 2)
    print("people           with it  without   worth   +-  kept  armies")
    for f, (no, yes, kept) in sorted(won.items(), key=lambda x: np.mean(x[1][0]) - np.mean(x[1][1])):
        a, b = np.mean(yes), np.mean(no)
        print(f"{f:16} {a:7.1%} {b:8.1%} {100 * (a - b):+7.1f} {np.hypot(noise(a, len(yes)), noise(b, len(no))):4.1f} {np.mean(kept):5.0%} {len(yes) + len(no):7}")
    no, yes, _ = (sum(x, []) for x in zip(*won.values()))
    print(f"{'all':16} {np.mean(yes):7.1%} {np.mean(no):8.1%} {100 * (np.mean(yes) - np.mean(no)):+7.1f} {np.hypot(noise(np.mean(yes), len(yes)), noise(np.mean(no), len(no))):4.1f}")


def measure_extras(r):
    """Every other army has the extra and pays for it in points. --only picks extras by number; --scale 10 for each people."""
    plays = settings(lambda m, g: m.players == 2)
    for n in [int(w) for w in (r.o.only or "0,1,2,3,4").split(",")]:
        parts = [r.batches(f"sim {m.name} -p {m.points[0]} -g {g} -a faction --extra {n}", 10000 / len(plays)) for m, g in plays]
        r.run([c for p in parts for c in p])
        rows, won = units(), collections.defaultdict(lambda: ([], []))
        for p in parts:
            for k, g in enumerate(r.matches(p)):
                for w in g:
                    # The simulator gives it to the players whose number and match add up to an even number.
                    if w[FIRST:]: won[rows[w[FIRST]][1]][(w[0] + w[2]) % 2 == 0].append(w[1])
        no, yes = (sum(x, []) for x in zip(*won.values()))
        print(f"extra {n}: with it {np.mean(yes):.1%}, without {np.mean(no):.1%}, worth {100 * (np.mean(yes) - np.mean(no)):+.1f} +-{np.hypot(noise(np.mean(yes), len(yes)), noise(np.mean(no), len(no))):.1f}, {len(yes) + len(no)} armies", flush=True)
        if r.o.scale >= 5:
            for f, (no, yes) in sorted(won.items(), key=lambda x: np.mean(x[1][0]) - np.mean(x[1][1])):
                print(f"  {f:16} {np.mean(yes):6.1%} {np.mean(no):6.1%} {100 * (np.mean(yes) - np.mean(no)):+6.1f} +-{np.hypot(noise(np.mean(yes), len(yes)), noise(np.mean(no), len(no))):.1f}", flush=True)


def measure_kite(r):
    """How often the computer does it by itself, and whether an army that does nothing else can lose."""
    plays = settings()
    parts = [r.batches(f"sim {m.name} -p {m.points[0]} -g {g} -a mixed", 1000) for m, g in plays]
    rows = units()
    shooters = [w for w in rows if int(w[13].split("-")[1]) > 1 and w[11] != "siege" and w[8] != "engine"]
    duels = [(u, g, f"duel council-ring -p 1000 -g {g} --a {u[0]}*{1000 // int(u[3])} --b {foe} --pa {how} -n {max(20, round(400 * r.o.scale))} --seed {r.o.seed}")
             for u in shooters for g in ("shrines", "rout") for foe in ("any",) for how in ("bot", "kite")]
    r.run([c for p in parts for c in p] + [d[2] for d in duels])
    games = [g for p in parts for g in r.matches(p)]
    shots, backs, clear = (sum(w[k] for g in games for w in g) for k in (7, 8, 9))
    print(f"{len(games)} matches with any units: after {backs / shots:.1%} of {shots} shots the squad steps back, after {clear / shots:.1%} out of everyone's reach\n")
    won = {(u[0], g, c.split("--pa ")[1].split()[0]): float(r.file(c).read_text().split(": ")[-1].split("%")[0]) for u, g, c in duels}
    print("1000 points of one squad that shoots against any units: wins led as always, then when it only shoots and steps back\nunit               moves range  shrines  kite    rout  kite")
    for u in sorted(shooters, key=lambda u: -max(won[u[0], g, "kite"] for g in ("shrines", "rout"))):
        print(f"{u[0]:18} {u[9]:>5} {u[13]:>5} {won[u[0], 'shrines', 'bot']:7.0f}% {won[u[0], 'shrines', 'kite']:4.0f}% {won[u[0], 'rout', 'bot']:6.0f}% {won[u[0], 'rout', 'kite']:4.0f}%")


def measure_nothing(r):
    """Checks the fit with matches made up from known worths, without playing any."""
    rng, costs = np.random.default_rng(1), np.full(12, 100.0)
    truth = costs * np.linspace(0.7, 1.3, 12)
    games = []
    for g in range(20000):
        armies = [list(rng.integers(0, 12, rng.integers(4, 9))) for _ in range(2)]
        edge = 0.01 * (truth[armies[0]].sum() - truth[armies[1]].sum()) + 0.5  # going first is worth something, too
        first = int(rng.random() < 1 / (1 + np.exp(-edge)))
        games.append([[g, first if p == 0 else 1 - first, p, p] + [0] * (FIRST - 4) + a for p, a in enumerate(armies)])
    worth, error = fit([games[:10000], games[10000:]], costs, 0.3)
    off = np.abs(worth / worth.mean() - truth / truth.mean())
    assert off.max() < 0.08 and (error < 5).all(), off
    before = UNITS.read_text()
    write([int(w[3]) for w in units()])
    assert UNITS.read_text() == before
    print("the fit finds what was put in, and costs are written back unchanged")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=[n[8:] for n in globals() if n.startswith("measure_")])
    a.add_argument("--mac", action="store_true", help="the Mac plays as well")
    a.add_argument("--pc", action="store_true", help="the gaming PC plays as well, when its owner doesn't")
    a.add_argument("--threads", type=int, default=4, help="threads on this computer; 0 leaves all matches to the Mac")
    a.add_argument("--scale", type=float, default=1, help="how many of the usual matches")
    a.add_argument("--level", default="normal", choices=BATCH, help="for seats, peoples, sieges, oaths and units --only: who plays")
    a.add_argument("--maps", default="", help="for seats: only these maps, separated by commas")
    a.add_argument("--trials", type=int, default=100, help="ways a hard player tries out in a go; 400 as in the game")
    a.add_argument("--only", default="", help="for units: measure just these squads, separated by commas")
    a.add_argument("--around", type=int, default=2, help="for sieges: how many rounds more and fewer to try")
    a.add_argument("--sizes", default="easy:150,normal:175,hard:200", help="for waves: hordes and their sizes in percent")
    a.add_argument("--apply", action="store_true", help="for units and peoples: write the new costs")
    a.add_argument("--seed", type=int, default=1)
    o = a.parse_args()
    if os.name != "nt": os.nice(15)  # On Windows start it from a shell with a low priority.
    globals()["measure_" + o.what](Runner(o))


if __name__ == "__main__": main()
