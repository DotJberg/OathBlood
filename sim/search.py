#!/usr/bin/env python3
"""Looks for the strongest army of each map: is there one that nobody can beat, and what do the best have in common?

    python3 sim/search.py --mac                    all maps up to 1000 points, a line for each as soon as it is there
    python3 sim/search.py --most 3000 --maps X,Y   these maps, larger ones too
    python3 sim/search.py limits --points 500      what other rules for an army would let through
    python3 sim/search.py boxes --players 4        the best army from a starting army and some boxes, against a bare one
    python3 sim/search.py nothing                  looks for armies in a world made up here, where the best is known

Armies start as drafts, then three families on their own play among themselves, and the better half has children: some
squads swapped, or two armies mixed. The best of all families then meet in fresh matches. Last, the same search goes
against the winner alone, for an army that beats it. `--heavy`, `--always`, `--loose`, `--alike` and `--squads` try
other rules; `limits` compares the ones in `LIMITS`.
"""
import argparse, collections, os
import measure, armies
import numpy as np
from armies import FIRST, duel_of, rate


class Rules:
    """What a legal army is; as in rules/units.blood unless the options say otherwise."""

    def __init__(self, o, rows, points, own=None):
        """`own`: squads a player has of each unit, when not everything."""
        self.points, self.most, self.squads, self.own = points, o.alike, o.squads or 999, own
        self.cost = [int(w[3]) for w in rows]
        self.heavy = max(points * o.heavy // 100, o.always)
        self.loose = points * o.loose // 100
        self.flits = [w[8] in ("engine", "flyer") for w in rows]
        self.dragon = ["breath" in w[15].split(",") for w in rows]
        self.kinds = [u for u, c in enumerate(self.cost) if c <= self.heavy and (own is None or own.get(u))]

    def fits(self, army, u):
        return (self.cost[u] <= self.heavy and len(army) < self.squads and sum(self.cost[v] for v in army) + self.cost[u] <= self.points and army.count(u) < min(1 if self.cost[u] >= 300 else self.most, 9 if self.own is None else self.own.get(u, 0))
                and not (self.dragon[u] and any(self.dragon[v] for v in army))
                and (not self.flits[u] or sum(self.cost[v] for v in army if self.flits[v]) + self.cost[u] <= self.loose))

    def fill(self, rng, army, liked=()):
        """Adds squads until none fits, now and then one that good armies have."""
        while some := [u for u in self.kinds if self.fits(army, u)]:
            known = [u for u in liked if self.fits(army, u)]
            army = army + [int(rng.choice(known if known and rng.random() < 0.5 else some))]
        return tuple(sorted(army))

    def child(self, rng, best):
        liked = [u for a in best for u in a]
        a = list(best[rng.integers(len(best))])
        if rng.random() < 0.3:
            pool, a = a + list(best[rng.integers(len(best))]), []
            for u in rng.permutation(pool):
                if self.fits(a, u): a.append(int(u))
        for _ in range(min(int(rng.integers(1, 4)), len(a) - 1)): a.pop(rng.integers(len(a)))
        return self.fill(rng, a, liked)


def evolve(rng, rules, judge, start, rounds):
    """The armies of the last round, best first. `judge` gives each army's wins as a share of fair and its matches."""
    known, here, size = collections.defaultdict(lambda: np.zeros(2)), list(dict.fromkeys(start)), len(start)
    for k in range(rounds):
        for a, (share, n) in zip(here, judge(here, k)): known[a] = known[a] / 2 + [share * n, n]
        # Twenty matches as good as any army's keep a lucky newcomer from the top.
        here.sort(key=lambda a: -(known[a][0] + 20) / (known[a][1] + 20))
        if k == rounds - 1: return here
        best = here[:size // 2]
        here = list(best)
        while len(here) < size:
            a = rules.child(rng, best)
            if a not in here: here.append(a)


class World:
    """One map, objective and size, and matches between armies there."""

    def __init__(self, r, m, g, points):
        self.r, self.m, self.names = r, m, [w[0] for w in measure.units()]
        self.of = {n: k for k, n in enumerate(self.names)}
        self.play = f"armies {m.name} -p {points} -g {g}" + ("" if r.o.level == "normal" else f" -l {r.o.level} --trials {r.o.trials}")

    def text(self, a): return ",".join(self.names[u] for u in a)
    def command(self, some, n, seed): return f"{self.play} -a {';'.join(s if isinstance(s, str) else self.text(s) for s in some)} -n {n} --seed {self.r.o.seed * 1000000 + seed}"

    def games(self, commands):
        self.r.run(commands)
        return armies.lines(self.r, commands)

    def among(self, each, seed):
        """Judges armies by matches among themselves, so many for each."""
        def judge(here, k):
            won = [[] for _ in here]
            for g in self.games([self.command(here, round(len(here) * each / self.m.players), seed + k)]):
                for w in g: won[w[4]].append(w[1])
            return [(np.mean(w) * self.m.players if w else 1, len(w)) for w in won]
        return judge

    def against(self, foe, each, seed):
        """Judges armies by how they do against one. Four seats hold three of them at once."""
        def judge(here, k):
            seats = self.m.players - 1
            tables = [here[i:i + seats] for i in range(0, len(here), seats)]
            commands = [self.command([foe] + (t + here)[:seats], each, seed + k) for t in tables]
            self.r.run(commands)
            out = []
            for t, c in zip(tables, commands):
                for i in range(len(t)):
                    w, n = duel_of(armies.lines(self.r, [c]), i + 1, 0)
                    out.append((2 * w / max(n, 1), n))
            return out
        return judge


def drafted_for(world):
    """What sensible players and chance bring here, half and half."""
    return [tuple(sorted(w[FIRST:])) for game in world.games([world.command(["pick:all", "any:all"], 96, 1)]) for w in game]


def families(o, rng, rules, world, drafts):
    """The best armies of three families, best first, and how they did among themselves."""
    # Drafts are legal in the game, and perhaps not under the rules to try.
    drafts = [a if all(rules.fits(list(a[:i] + a[i + 1:]), a[i]) for i in range(len(a))) else rules.fill(rng, []) for a in drafts]
    out = []
    for f in range(3):
        out += evolve(rng, rules, world.among(o.each, 1000 * (f + 1)), [drafts[i] for i in rng.permutation(len(drafts))[:32]], o.rounds)[:5]
    out = list(dict.fromkeys(out))
    marks = world.among(o.each * 6, 5000)(out, 0)
    return [out[i] for i in sorted(range(len(out)), key=lambda i: -marks[i][0])]


def beaten(o, rng, rules, world, finalists):
    """The army found against the best one, how often it wins, and how often the best one beats a drafted army."""
    best, each = finalists[0], o.each
    start = finalists[1:] + [rules.fill(rng, []) for _ in range(12)]
    foes = evolve(rng, rules, world.against(best, each, 6000), start, max(3, o.rounds // 2))
    two = world.m.players == 2
    # Fresh matches: the best of many always looks better than it is.
    against = duel_of(world.games([world.command([best, foes[0]] if two else [best, *foes[:3]], 16 * each, 7000)]), 1, 0)
    drafted = duel_of(world.games([world.command([best] + ["pick:all"] * (1 if two else 3), 12 * each, 8000)]), 0, 1)
    return foes[0], against, drafted


def say(rows, a): return ", ".join(rows[u][0] + (f" x{n}" if n > 1 else "") for u, n in collections.Counter(a).items())


def fields(o):
    """Every map, objective and size asked for, small ones first."""
    o.each = max(10, round(40 * o.scale))
    for m in sorted(measure.maps(), key=lambda m: m.points[0] * m.players):
        points = o.points or m.points[0]
        if points > o.most or o.maps and m.name not in o.maps.split(",") or o.players not in (0, m.players): continue
        # In a siege the sides ask for different armies, and four around a base play in teams.
        yield from ((m, g, points) for g in m.modes if g not in ("waves", "siege") and not (g == "base" and m.players == 4))


def measure_search(o):
    r, rows = measure.Runner(o), measure.units()
    has, count = collections.defaultdict(list), 0
    for m, g, points in fields(o):
        world, rules, rng = World(r, m, g, points), Rules(o, rows, points), np.random.default_rng(o.seed)
        drafts = drafted_for(world)
        finalists = families(o, rng, rules, world, drafts)
        foe, against, drafted = beaten(o, rng, rules, world, finalists)
        count += 1
        for u in range(len(rows)): has[u].append(np.mean([u in a for a in finalists]))
        print(f"{m.name} {g} {points}: the best beats a drafted army {rate(*drafted)}; the army found against it beats it {rate(*against)}\n  best    {say(rows, finalists[0])}\n  second  {say(rows, finalists[1])}\n  against {say(rows, foe)}", flush=True)
    share = {u: np.array(v) for u, v in has.items()}
    print(f"\nUnits in the {count} fields' best armies: the average share of them, and in how many fields it is in more than a third")
    for u in sorted(share, key=lambda u: -share[u].mean())[:25]: print(f"  {rows[u][0]:18} {rows[u][1]:12} {share[u].mean():5.0%} {(share[u] > 1 / 3).sum():3}")
    print("In none: " + ", ".join(rows[u][0] for u in share if share[u].max() == 0))
    by = collections.Counter()
    for u in share: by[rows[u][1]] += share[u].mean()
    all = sum(by.values())
    print("Factions, share of kinds in the best armies: " + ", ".join(f"{f} {n / all:.0%}" for f, n in by.most_common()))


# Percent of the points for one squad, a cost that is always allowed, percent for flyers and engines together, squads.
LIMITS = {"as now": (40, 0, 50, 0), "250 always": (40, 250, 50, 0), "any squad": (100, 0, 50, 0), "any flyers": (40, 0, 100, 0), "only alike": (100, 0, 100, 0),
          "6 squads": (40, 0, 50, 6), "8 squads": (40, 0, 50, 8), "12 squads": (40, 0, 50, 12)}


def measure_limits(o):
    """The best armies of each set of rules meet. Rules that let nothing stronger through can go."""
    r, rows = measure.Runner(o), measure.units()
    names = o.only.split(",") if o.only else list(LIMITS)
    total = collections.defaultdict(list)
    for m, g, points in fields(o):
        world = World(r, m, g, points)
        drafts, sets, seen = drafted_for(world), {}, {}
        for n in names:
            o.heavy, o.always, o.loose, o.squads = LIMITS[n]
            rules, rng = Rules(o, rows, points), np.random.default_rng(o.seed)
            sets[n] = families(o, rng, rules, world, drafts)
            seen[n] = beaten(o, rng, rules, world, sets[n])
        top = {n: s[:4] for n, s in sets.items()}
        all = list(dict.fromkeys(a for s in top.values() for a in s))
        marks = dict(zip(all, world.among(o.each * 6, 9000)(all, 0)))
        print(f"\n{m.name} {g} {points}\n               against all  beats drafted  is beaten by  squads  dearest squad  flyers and engines")
        for n in names:
            cost = lambda a, some=lambda u: True: sum(rules.cost[u] for u in a if some(u)) / points
            row = [np.mean([marks[a][0] for a in top[n]]), 100 * seen[n][2][0] / max(seen[n][2][1], 1), 100 * seen[n][1][0] / max(seen[n][1][1], 1), np.mean([len(a) for a in top[n]]),
                   100 * np.mean([max(rules.cost[u] for u in a) / points for a in top[n]]), 100 * np.mean([cost(a, lambda u: rules.flits[u]) for a in top[n]])]
            total[n].append(row)
            print("  {:12} {:11.2f} {:13.0f}% {:12.0f}% {:7.1f} {:13.0f}% {:18.0f}%".format(n, *row) + f"   {say(rows, top[n][0])}", flush=True)
    print("\nall together")
    for n in names: print("  {:12} {:11.2f} {:13.0f}% {:12.0f}% {:7.1f} {:13.0f}% {:18.0f}%".format(n, *np.mean(total[n], 0)))


def measure_boxes(o):
    """Each box is one squad of any unit. The owner searches for the best army against bare starting armies, which pick as usual."""
    r, rows = measure.Runner(o), measure.units()
    of = {w[0]: k for k, w in enumerate(rows)}
    tried = dict(t.split("=") for t in o.starters.split(";") if t)
    total = collections.defaultdict(lambda: np.zeros(2))
    for f in armies.STARTERS:
        first = tried[f].split(",") if f in tried else [w[0] for w in rows if w[1] == f][:8]
        foe = "pick:" + ",".join(f"{u}*{2 if k < 4 else 1}" for k, u in enumerate(first))
        for m, g, points in fields(o):
            world = World(r, m, g, points)
            for n in [int(x) for x in o.boxes.split(",")]:
                for c in range(o.owners):
                    rng = np.random.default_rng([o.seed, of[first[0]], n, c])
                    own = collections.Counter({of[u]: 2 if k < 4 else 1 for k, u in enumerate(first)})
                    own.update(int(u) for u in rng.integers(0, len(rows), n))
                    rules = Rules(o, rows, points, own)
                    best = evolve(rng, rules, world.against(foe, o.each, 100 * n + c), [rules.fill(rng, []) for _ in range(15)], o.rounds)[0]
                    games = world.games([world.command([foe] + [best] * (m.players - 1), 8 * o.each, 9000 + 100 * n + c)])
                    total[f, n] += np.sum([duel_of(games, i, 0) for i in range(1, m.players)], 0)
        print(f"{f:12}" + "".join(f"{n:3} boxes {rate(*total[f, n])}   " for n in [int(x) for x in o.boxes.split(',')]), flush=True)


def measure_nothing(o):
    rows = [w[:] for w in measure.units()]
    rules, rng = Rules(o, rows, 1000), np.random.default_rng(3)
    # Everything is worth its cost, but one unit half more, and two that are only good together. Two out of 150 rarely
    # meet by chance, so one of the first armies has them; the search must not lose them. sim/armies.py pairs finds such.
    worth = np.array(rules.cost, float)
    strong, a, b = (next(i for i, w in enumerate(rows) if w[0] == n) for n in ("footmen", "raiders", "clansmen"))
    worth[strong] *= 1.5
    def strength(army): return (worth[list(army)].sum() + (150 if a in army and b in army else 0)) / 100
    def judge(here, k):
        s = np.array([strength(x) for x in here])
        won, n = np.zeros(len(here)), np.zeros(len(here))
        for _ in range(20 * len(here)):
            x, y = rng.choice(len(here), 2, replace=False)
            w = x if rng.random() < 1 / (1 + np.exp(s[y] - s[x])) else y
            won[w] += 1; n[x] += 1; n[y] += 1
        return [(2 * w / max(m, 1), m) for w, m in zip(won, n)]
    start = [rules.fill(rng, [a, b] if k == 0 else []) for k in range(32)]
    last = evolve(rng, rules, judge, start, 25)[:5]
    for army in last + start:
        assert all(rules.fits(list(army[:i] + army[i + 1:]), army[i]) for i in range(len(army)))
    assert np.mean([strength(x) for x in last]) > max(map(strength, start)) and all(strong in x for x in last) and any(a in x and b in x for x in last), [say(rows, x) for x in last]
    print("the search finds the strong unit and the two that belong together, and every army is legal")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", nargs="?", default="search", choices=["search", "limits", "boxes", "nothing"])
    a.add_argument("--mac", action="store_true", help="the Mac plays as well")
    a.add_argument("--pc", action="store_true", help="the gaming PC plays as well, when its owner doesn't")
    a.add_argument("--threads", type=int, default=3)
    a.add_argument("--scale", type=float, default=1, help="how many of the usual matches")
    a.add_argument("--rounds", type=int, default=10, help="generations of each family")
    a.add_argument("--maps", default="", help="only these, separated by commas")
    a.add_argument("--players", type=int, default=0, help="only maps for so many, 2 or 4")
    a.add_argument("--most", type=int, default=1000, help="no larger maps than for so many points")
    a.add_argument("--points", type=int, default=0, help="this size on every map")
    a.add_argument("--heavy", type=int, default=40, help="percent of the points one squad may cost")
    a.add_argument("--always", type=int, default=0, help="a squad of this cost is always allowed")
    a.add_argument("--loose", type=int, default=50, help="percent for flyers and engines together")
    a.add_argument("--alike", type=int, default=3)
    a.add_argument("--squads", type=int, default=0, help="the most squads in an army")
    a.add_argument("--boxes", default="0,3,5,10", help="for boxes: how many are opened")
    a.add_argument("--owners", type=int, default=3, help="for boxes: players with their own boxes, for each number")
    a.add_argument("--starters", default="", help="for boxes: other starting squads, as --squads of sim/armies.py")
    a.add_argument("--only", default="", help="for limits: only these rules, separated by commas")
    a.add_argument("--level", default="normal", choices=["easy", "normal", "hard"])
    a.add_argument("--trials", type=int, default=100)
    a.add_argument("--seed", type=int, default=1)
    o = a.parse_args()
    os.nice(15)
    globals()["measure_" + o.what](o)


if __name__ == "__main__": main()
