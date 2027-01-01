#!/usr/bin/env python3
"""Asks how armies do that players pick from what they own. Plays with sim/armies.blood, runs and keeps like sim/measure.py.

    python3 sim/armies.py drafter      an army picked for the map against one by chance, from the same squads
    python3 sim/armies.py starters     the four starting factions against each other, and what each plays like
    python3 sim/armies.py rolls        what 3, 5, 10 and more boxes add to a starting army, and which squads help
    python3 sim/armies.py pairs        squads that win more together than their costs say, first by what they can do, then two by two
    python3 sim/armies.py nothing      checks the arithmetic itself

`--mac`, `--threads`, `--scale`, `--level`, `--trials` and `--seed` mean the same as there. "+-" is two standard errors.
"""
import argparse, collections, itertools, os
import measure
import numpy as np
from measure import noise, paired

# In front of the squads in a line: match, won, turn, start, army of the list, rounds, orders, skills used, damage from afar, close by and with skills, percent left.
FIRST = 12
# Only maps for so many players, or 0 for all.
SEATS = 0
STARTERS = ["humans", "wood-elves", "orcs", "dwarves"]


def lines(r, commands):
    """All matches of some commands, each as a list of armies."""
    out = []
    for c in commands:
        for l in r.file(c).read_text().splitlines():
            w = [int(x) for x in l.split()]
            if w[2] == 0: out.append([])
            out[-1].append(w)
    return out


def settings(most=1e9, siege=False):
    """Maps with their modes and size."""
    return [(m, g, m.points[0]) for m in measure.maps() for g in m.modes if g != "waves" and (siege or g != "siege") and m.points[0] <= most and SEATS in (0, m.players)]


def play(r, plays, armies, games):
    """The matches for each (map, mode, list of armies)."""
    level = "" if r.o.level == "normal" else f" -l {r.o.level}"
    parts = {(m.name, g, a): r.batches(f"armies {m.name} -a {a} -p {p} -g {g}{level}", games, "hard" if r.o.level == "hard" else "normal") for m, g, p in plays for a in armies}
    r.run([c for p in parts.values() for c in p])
    return {k: lines(r, p) for k, p in parts.items()}


def duel_of(games, a, b):
    """Of the matches that one of two armies won against the other: how many the first won, and how many there were."""
    won = lost = 0
    for g in games:
        for x, y in itertools.product(g, g):
            if (x[4], y[4]) == (a, b) and x[1] != y[1]: won, lost = won + x[1], lost + y[1]
    return won, won + lost


def worth(r, batches, trust=0.3):
    """What each squad was worth in these matches, for its cost, and the error. `batches` are matches of one setting each."""
    costs = np.array([int(w[3]) for w in measure.units()], float)
    same = [[[w[:4] + [0] * (measure.FIRST - 4) + w[FIRST:] for w in g] for g in games] for games in batches]
    # Teams win together, and the fit knows only one winner.
    value, error = measure.fit([b for b in same if b and max(sum(w[1] for w in g) for g in b) == 1], costs, trust)
    return value / costs, 2 * error / costs


def together(rows):
    """What squads could be worth beside each other, by name: who has to be there, and who gains from it."""
    can = lambda *names: np.array([any(n in w[15].split(",") for n in names) for w in rows])
    far = np.array([int(w[13].split("-")[1]) > 1 and w[8] != "engine" for w in rows])
    kind = lambda *names: np.array([w[8] in names for w in rows])
    slow = np.array([int(w[9]) <= 3 for w in rows])
    out = {
        "leader, everyone": (can("leader"), ~can("leader")), "rally, everyone": (can("rally"), ~can("rally")), "warcry, close fighters": (can("warcry"), ~far),
        "mend or surge, monsters": (can("mend", "surge"), kind("monster")), "mend or surge, heavy": (can("mend", "surge"), kind("heavy")), "barrier, everyone": (can("barrier"), ~can("barrier")),
        "keeper, clockwork": (can("keeper"), can("clockwork")), "wind, clockwork": (can("wind"), can("clockwork")), "spores, rooted": (can("sporing", "bloom"), can("rooted")),
        "swarm, swarm": (can("swarm"), can("swarm")), "shieldwall, shieldwall": (can("shieldwall"), can("shieldwall")), "bulwark, shooters": (can("bulwark"), far), "brace, shooters": (can("brace"), far),
        "brace, engines": (can("brace"), kind("engine")), "snare or chill, shooters": (can("snare", "chill"), far), "hex, everyone": (can("hex"), ~can("hex")), "gate, slow ones": (can("gate"), slow),
        "venom, bloodscent": (can("venom"), can("bloodscent")), "raise, everyone": (can("raise"), ~can("raise")), "smoke, close fighters": (can("smoke"), ~far), "shove, shooters": (can("shove"), far)}
    return out | {f"{f}, {f}": (np.array([w[1] == f for w in rows]),) * 2 for f in dict.fromkeys(w[1] for w in rows)}


def fit_pairs(batches, costs, groups, trust=0.3):
    """Like `measure.fit`, and besides each squad's worth what every group adds when somebody of its first kind is there, for an army
    that otherwise holds only the second. Then for any two squads how much more they won together, one pair at a time: its
    size in the same measure, in logits, and how many standard errors that is."""
    n, k = len(costs), len(groups)
    data, extra = [], 0
    for games in batches:
        games = [g for g in games if sum(w[1] for w in g) == 1]
        if not games: continue
        seats = len(games[0])
        flat = [w for g in games for w in g]
        count = np.zeros((len(flat), n), np.float32)
        np.add.at(count, (np.repeat(np.arange(len(flat)), [len(w) - FIRST for w in flat]), np.concatenate([w[FIRST:] for w in flat]).astype(int)), 1)
        spent = count * costs
        share = spent / spent.sum(1).mean()
        # A squad is no company for itself.
        gain = np.stack([np.where((count @ a) > 1, share @ (a & b), 0) + np.where((count @ a) > 0, share @ (b & ~a), 0) for a, b in groups], 1) if k else np.zeros((len(flat), 0))
        seat = np.zeros((len(flat), 2 * seats))
        seat[np.arange(len(flat)), [w[2] for w in flat]] = seat[np.arange(len(flat)), [seats + w[3] for w in flat]] = 1
        data.append((np.c_[count, gain, seat].astype(np.float32), np.array([w[1] for w in flat], np.float32).reshape(-1, seats), np.r_[np.arange(n + k), n + k + extra + np.arange(2 * seats)]))
        extra += 2 * seats
    value, beta = 0.004, np.r_[0.004 * costs, np.zeros(k + extra)]
    chance = lambda x, won, at: (lambda s: np.exp(s - s.max(1, keepdims=True)) / np.exp(s - s.max(1, keepdims=True)).sum(1, keepdims=True))((x @ beta[at]).reshape(won.shape))
    for _ in range(12):
        weight = np.r_[1 / (trust * value * costs) ** 2, np.full(k, 1.0), np.full(extra, 4.0)]
        gradient, curve = -weight * (beta - np.r_[value * costs, np.zeros(k + extra)]), np.diag(weight)
        for x, won, at in data:
            p = chance(x, won, at)
            gradient[at] += (won - p).ravel() @ x
            y = x.reshape(*won.shape, -1)
            y = ((y - np.einsum("ms,msf->mf", p, y)[:, None]) * np.sqrt(p)[..., None]).reshape(x.shape)
            curve[np.ix_(at, at)] += y.T @ y
        step = np.linalg.solve(curve, gradient)
        beta = beta + step
        if np.abs(step).max() < 1e-3 * np.abs(beta).max(): break
        value = float(beta[:n] @ costs / (costs @ costs))
    more, sure = np.zeros((n, n)), np.zeros((n, n))
    for x, won, at in data:
        p = chance(x, won, at)
        here = (x[:, :n] > 0).astype(np.float64)
        more += here.T @ (here * (won - p).ravel()[:, None])
        sure += here.T @ (here * (p * (1 - p)).ravel()[:, None])
    error = np.sqrt(np.diag(np.linalg.inv(curve)))
    return beta[:n] / value / costs, 2 * error[:n] / value / costs, beta[n:n + k], 2 * error[n:n + k], more / np.maximum(sure, 1e-9), more / np.sqrt(np.maximum(sure, 1e-9))


def rate(won, n): return f"{won / max(n, 1):6.1%} {noise(won / max(n, 1), n):4.1f}"


def measure_drafter(r):
    plays = settings(siege=True)
    owns = ["humans", "wood-elves", "orcs", "dwarves", "orcs+10", "all"]
    armies = [f"pick:{o};any:{o}" for o in owns]
    # Whoever owns fewer points than an army has takes everything, and there is nothing to pick.
    choice = lambda o, p: p <= (3000 if o == "all" else 2000 if "+" in o else 1000)
    got = {}
    for o, a in zip(owns, armies): got |= play(r, [x for x in plays if choice(o, x[2])], [a], 300)
    print("Matches the picked army won against one by chance from the same squads, where one of the two won\nmap                  mode    points " + "".join(f"{o:>15}" for o in owns))
    total = collections.Counter()
    for m, g, p in plays:
        row = [duel_of(got.get((m.name, g, a), []), 0, 1) for a in armies]
        for o, (w, n) in zip(owns, row): total.update({(o, 0): w, (o, 1): n})
        print(f"{m.name:20} {g:7} {p:6} " + "".join(f"{rate(w, n) if n else '':>15}" for w, n in row))
    print(f"{'all':35} " + "".join(f"{rate(total[o, 0], total[o, 1]):>15}" for o in owns))


def measure_starters(r):
    plays = [(m, g, 750 if m.players == 4 and p == 1000 else p) for m, g, p in settings(1000, True) if not r.o.maps or m.name in r.o.maps.split(",")]
    tried = dict(t.split("=") for t in r.o.squads.split(";") if t)
    list_of = lambda f: ",".join(f"{u}*{2 if k < 4 else 1}" for k, u in enumerate(tried[f].split(","))) if f in tried else f
    armies = ";".join(f"pick:{list_of(f)}" for f in STARTERS)
    got = play(r, plays, [armies], 2000)
    rows = measure.units()
    won, sums, pairs, seen = collections.defaultdict(list), collections.defaultdict(list), collections.Counter(), collections.Counter()
    print("Wins as a share of fair\nmap                  mode    points " + "".join(f"{f:>12}" for f in STARTERS) + "    +-  rounds")
    for m, g, p in plays:
        games = got[m.name, g, armies]
        fair = 1 / 2 if paired(m, g) else 1 / m.players
        by = [[w[1] / fair for game in games for w in game if w[4] == f] for f in range(4)]
        for f in range(4):
            won[f, m.players].append(np.mean(by[f]))
            won[f, "error"].append(np.var(by[f]) / len(by[f]))
        for a, b in itertools.combinations(range(4), 2):
            w, n = duel_of(games, a, b)
            pairs[a, b, m.players, 0] += w
            pairs[a, b, m.players, 1] += n
        for game in games:
            for w in game:
                army = [rows[u] for u in w[FIRST:]]
                seen.update((w[4], u[0]) for u in {tuple(u) for u in army})
                hit = max(w[8] + w[9], 1)
                cost = sum(int(u[3]) for u in army)
                sums[w[4]].append([len(army), sum(int(u[4]) for u in army), sum(int(u[4]) * int(u[5]) for u in army), sum(int(u[3]) * int(u[9]) for u in army) / cost, w[8] / hit, w[10] / hit, w[7] / len(army), cost / p])
        print(f"{m.name:20} {g:7} {p:6} " + "".join(f"{np.mean(b):12.2f}" for b in by) + f"  {2 * np.sqrt(np.var(by[0]) / len(by[0])):4.2f} {np.mean([g[0][5] for g in games]):6.1f}")
    print("\n                 two players  four players   all    +-   squads soldiers health speed  from afar  by skills  skills a squad  points spent")
    for f, name in enumerate(STARTERS):
        every = won[f, 2] + won[f, 4]
        s = np.mean(sums[f], 0)
        print(f"{name:16} {np.mean(won[f, 2]):11.2f} {np.mean(won[f, 4]):13.2f} {np.mean(every):5.2f} {2 * np.sqrt(sum(won[f, 'error'])) / len(every):5.2f} {s[0]:8.1f} {s[1]:8.0f} {s[2]:6.0f} {s[3]:5.1f} {s[4]:10.0%} {s[5]:10.0%} {s[6]:15.2f} {s[7]:13.0%}")
    print("\nWho wins against whom: of the matches one of the two won      two players    four players")
    for a, b in itertools.combinations(range(4), 2):
        print(f"  {STARTERS[a]:12} against {STARTERS[b]:28}" + "".join(f"{rate(pairs[a, b, n, 0], pairs[a, b, n, 1]):>16}" for n in (2, 4)))
    print("\nHow often each squad is taken")
    for f, name in enumerate(STARTERS): print(f"  {name:12}" + ", ".join(f"{u} {n / len(sums[f]):.0%}" for (g, u), n in seen.most_common() if g == f))


def measure_rolls(r):
    """Every match seats players of one faction who opened a different number of boxes."""
    plays = settings(2000 if r.o.big else 1000)
    boxes = [0, 3, 5, 10], [0, 10, 25, None]
    own = lambda f, n: "pick:all" if n is None else f"pick:{f}" + (f"+{n}" if n else "")
    got = {(f, k): list(play(r, plays, [";".join(own(f, n) for n in b)], 1000).values()) for f in STARTERS for k, b in enumerate(boxes)}
    games = {k: [g for v in b for g in v] for k, b in got.items()}
    name = lambda n: "everything" if n is None else f"{n} boxes" if n else "bare"
    print("Of the matches that one of the two won, how many the one with more boxes won. Four seats count each pair.\n" + " " * 28 + "".join(f"{f:>13}" for f in STARTERS) + "          all")
    for k, b in enumerate(boxes):
        for x, y in itertools.combinations(range(4), 2):
            row = [duel_of(games[f, k], y, x) for f in STARTERS]
            print(f"  {name(b[y]):>10} against {name(b[x]):8}" + "".join(f"{rate(*v):>13}" for v in row) + f"{rate(*np.sum(row, 0)):>13}")
    print("\nIn a match with four seats, wins of each as a share of fair")
    for k, b in enumerate(boxes):
        for x in range(4):
            print(f"  {name(b[x]):>10}" + "".join(f"{4 * np.mean([w[1] for g in games[f, k] if len(g) == 4 and sum(w[1] for w in g) == 1 for w in g if w[4] == x]):8.2f}" for f in STARTERS))
    rows = measure.units()
    print("\nSquads out of boxes that did most and least for their cost beside a starting army (1.00 is what they cost)")
    both = []
    for f in STARTERS:
        value, error = worth(r, got[f, 0] + got[f, 1])
        both.append(value)
        order = [i for i in np.argsort(-value) if rows[i][1] != f and error[i] < 0.35]
        say = lambda some: ", ".join(f"{rows[i][0]} {value[i]:.2f}" for i in some)
        print(f"  {f}: most {say(order[:8])}\n  {'':{len(f)}}  least {say(order[-8:])}")
    mean = np.mean(both, 0)
    print("  all four: most " + ", ".join(f"{rows[i][0]} {mean[i]:.2f}" for i in np.argsort(-mean)[:12]) + "\n            least " + ", ".join(f"{rows[i][0]} {mean[i]:.2f}" for i in np.argsort(-mean)[-12:]))


def measure_pairs(r):
    plays = [(m, g, p) for m, g, p in settings(siege=True) if not (g == "base" and m.players == 4)]
    parts = [r.batches(f"armies {m.name} -a any:all -p {p} -g {g}", 4000) for m, g, p in plays]
    r.run([c for p in parts for c in p])
    rows = measure.units()
    costs = np.array([int(w[3]) for w in rows], float)
    groups = together(rows)
    value, error, gain, off, more, sure = fit_pairs([lines(r, p) for p in parts], costs, list(groups.values()))
    print(f"Costs are off by {np.abs(value / value.mean() - 1).mean():.1%} on average, +- {np.median(error):.1%}")
    print("\nWhat it adds to have both, as points of the chance to win an even match, for an army that is otherwise all of the second kind\n(half of that when half the army is)")
    for i in np.argsort(-gain): print(f"  {list(groups)[i]:28} {25 * gain[i]:+6.1f} {25 * off[i]:5.1f}{'  sure' if abs(gain[i]) > 1.25 * off[i] else ''}")
    up = [(i, j) for i in range(len(rows)) for j in range(i + 1, len(rows))]
    by = sorted(up, key=lambda p: -sure[p])
    print(f"\nPairs of squads. Among {len(up)} pairs chance alone gives about {len(up) * 0.00023:.0f} over 3.5 errors; there are {sum(sure[p] > 3.5 for p in up)}, and {sum(sure[p] < -3.5 for p in up)} under -3.5")
    for p in by[:20] + by[-10:]: print(f"  {rows[p[0]][0]:18} {rows[p[1]][0]:18} {25 * more[p]:+6.1f} points {50 * more[p] / sure[p]:5.1f}, {sure[p]:+.1f} errors")


def measure_nothing(r):
    """Counts wins in matches made up here."""
    line = lambda won, army: [0, won, 0, 0, army] + [0] * (FIRST - 5)
    games = [[line(1, 0), line(0, 1)]] * 3 + [[line(0, 0), line(1, 1)]] + [[line(0, 0), line(0, 1), line(1, 2), line(0, 3)]] * 5
    assert duel_of(games, 0, 1) == (3, 4) and duel_of(games, 1, 0) == (1, 4) and duel_of(games, 2, 3) == (5, 5)
    print("wins are counted right")
    # Sixty squads worth 70 to 130 of 100; the first makes the next twenty better, and the last two belong together.
    # With few kinds a pair would hide in the worth of its two squads.
    rng, costs, kinds = np.random.default_rng(1), np.full(60, 100.0), np.arange(60)
    truth, leader, led = rng.permutation(np.linspace(0.7, 1.3, 60)), kinds == 0, (kinds > 0) & (kinds < 21)
    def strength(a): return 0.4 * truth[a].sum() + (0.8 * led[a].sum() / 8 if 0 in a else 0) + (0.8 if 58 in a and 59 in a else 0)
    games = []
    for g in range(60000):
        armies = [rng.integers(0, 60, 8) for _ in range(2)]
        first = int(rng.random() < 1 / (1 + np.exp(strength(armies[1]) - strength(armies[0]))))
        games.append([[g, first if p == 0 else 1 - first, p, p] + [0] * (FIRST - 4) + list(a) for p, a in enumerate(armies)])
    value, error, gain, off, more, sure = fit_pairs([games[:30000], games[30000:]], costs, [(leader, led), (kinds == 30, kinds > 30)])
    miss = np.abs(value / value.mean() - truth)
    assert np.mean(miss < error) > 0.85 and abs(gain[0] - 0.8) < off[0] and abs(gain[1]) < 1.5 * off[1], (miss, error, gain, off)
    best = np.unravel_index(np.argmax(np.triu(sure, 1)), sure.shape)
    assert best == (58, 59) and 0.5 < more[best] < 1.1, (best, more[best], sure[best])
    print("the fit finds worths, a leader with its followers, and the pair that was put in")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=[n[8:] for n in globals() if n.startswith("measure_")])
    a.add_argument("--mac", action="store_true", help="the Mac plays as well")
    a.add_argument("--pc", action="store_true", help="the gaming PC plays as well, when its owner doesn't")
    a.add_argument("--threads", type=int, default=4, help="threads on this computer; 0 leaves all matches to the Mac")
    a.add_argument("--scale", type=float, default=1, help="how many of the usual matches")
    a.add_argument("--level", default="normal", choices=["easy", "normal", "hard"])
    a.add_argument("--trials", type=int, default=100, help="turns a hard player tries out; 1600 as in the game")
    a.add_argument("--players", type=int, default=0, help="only maps for so many, 2 or 4")
    a.add_argument("--maps", default="", help="for starters: only these maps, separated by commas")
    a.add_argument("--squads", default="", help="for starters: other starting squads, two of each of the first four: orcs=raiders,troll,...;dwarves=...")
    a.add_argument("--big", action="store_true", help="for rolls: maps for 1500 and 2000 points too")
    a.add_argument("--seed", type=int, default=1)
    o = a.parse_args()
    os.nice(15)
    global SEATS
    SEATS = o.players
    globals()["measure_" + o.what](measure.Runner(o))


if __name__ == "__main__": main()
