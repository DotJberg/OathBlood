#!/usr/bin/env python3
"""Finds better weights for how the hard computer player judges a position, in rules/judge.blood.

Hard players meet each other, and each judges by slightly different weights: every group in GROUPS is added or taken
away at random. Who wins then tells what each of them is worth. Needs numpy and a built simulator:

    blood build sim.duel.main -o build/duel && python3 sim/tune.py rout          # tells what each change does
    blood build sim.duel.main -o build/duel && python3 sim/tune.py rout --apply  # and moves the weights that way

2000 matches show changes that win four or five in a hundred more; one in ten of the others looks as if it did, too.
So let every change meet the player without it before you keep it: `build/duel MAP --la hard --lb hard --shift 19:300`
gives the second army other weights. A large effect can also mean that the change the other way is terrible.
"""
import argparse, concurrent.futures, os, re, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JUDGE = os.path.join(ROOT, "rules/judge.blood")
# The tables of weights, the goal, and maps with points.
MODES = {
    "rout": (["ROUT"], "rout", ["council-ring 1000", "rat-market 1000", "the-quarry 1000", "twin-towers 1000"]),
    "shrines": (["SHRINES"], "shrines", ["council-ring 1000", "rat-market 1000", "the-quarry 1000", "gate-of-ryole 1000"]),
    "base": (["BASES"], "base", ["council-ring 1000", "rat-market 1000", "the-quarry 1000", "first-landing 500 --teams"]),
    "siege": (["ATTACK", "DEFEND"], "siege", ["border-fort 1000", "the-iron-door 1000", "the-long-wall 1000"]),
    "hunt": (["HUNT"], "rout", ["crossroads 500", "first-landing 500", "palm-stone 500", "last-shrine 500"]),
    "race": (["RACE"], "shrines", ["crossroads 500", "broken-seal 500", "palm-stone 500", "four-rivers 500"]),
    "grab": (["GRAB"], "base", ["crossroads 500", "first-landing 500", "palm-stone 500"]),
}
# Which numbers of a position count more or less, by their place in `Match.features`, and by how much.
GROUPS = {
    "on its way": "19:-500", "someone near the goal": "20:-300", "own army": "0:1500+2:1000", "enemy army": "1:-1500+3:-1000",
    "whole squads": "2:1000+0:-1000+3:-1000+1:1000", "own danger": "17:-1000", "enemy danger": "18:1000",
    "could fall": "49:-700+51:-500", "could be felled": "50:700+52:500", "own shrines": "21:300", "enemy shrines": "22:-300",
    "alone": "45:-800", "scattered": "65:-400", "outnumbered": "66:-1000", "outnumbering": "67:700",
    "home unguarded": "63:-1200", "enemy base unguarded": "64:700", "seen": "61:-600", "cover": "5:600+7:600",
    "archers and engines": "9:1000+12:1000", "on a shrine": "57:600", "skills ready": "53:600",
}


def play(job):
    where, goal, seed, trials = job
    name, points, *more = where.split()
    out = subprocess.run(["build/duel", name, "-p", points, "-g", goal, *more, "-n", "50", "--a", "any", "--la", "hard", "--lb", "hard",
                          "--trials", str(trials), "--seed", str(seed), "--tilt", ";".join(GROUPS.values())],
                         cwd=ROOT, check=True, capture_output=True, text=True, env={**os.environ, "BLOOD_THREADS": "1"}).stdout
    matches = {}
    for line in out.splitlines():
        if line.startswith("T "):
            _, match, _, *rest = line.split()
            matches.setdefault(match, []).append([float(x) for x in rest])
    # Won, defends a keep, own signs, and those of the others on average.
    return [[*me, *((sum(np.array(o[2:]) for o in all) - np.array(me[2:])) / (len(all) - 1))] for all in matches.values() for me in all]


def move(table, effects, errors):
    """Moves the weights of a table by up to half a change, where they seem to matter."""
    text = open(JUDGE).read()
    m = re.search(rf"^const {table}: \[i64; \d+\] = \[(.*)\]$", text, re.M)
    w = [int(x) for x in m[1].split(",")]
    for change, e, err in zip(GROUPS.values(), effects, errors):
        z = e / err
        if abs(z) < 2: continue
        for one in change.split("+"):
            k, by = one.split(":")
            w[int(k)] += int(np.clip(z / 8, -0.5, 0.5) * int(by))
    open(JUDGE, "w").write(text[:m.start(1)] + ", ".join(map(str, w)) + text[m.end(1):])


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("mode", choices=MODES)
    a.add_argument("--games", type=int, default=2000)
    a.add_argument("--trials", type=int, default=100)
    a.add_argument("--jobs", type=int, default=5)
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--apply", action="store_true", help="write the better weights to rules/judge.blood")
    o = a.parse_args()
    tables, goal, maps = MODES[o.mode]
    jobs = [(maps[k % len(maps)], goal, o.seed * 1000 + k, o.trials) for k in range(max(o.games // 50, len(maps)))]
    with concurrent.futures.ThreadPoolExecutor(o.jobs) as pool:
        rows = np.array([r for rows in pool.map(play, jobs) for r in rows])
    n = len(GROUPS)
    for role, table in enumerate(tables):
        r = rows[rows[:, 1] == role] if len(tables) > 1 else rows
        x = np.c_[r[:, 2:], np.ones(len(r))]
        fit = np.linalg.lstsq(x, r[:, 0], rcond=None)[0]
        # Players of one match aren't independent.
        err = np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * np.mean((r[:, 0] - x @ fit) ** 2) * (1 if len(tables) > 1 else 2))
        print(f"{table}, {len(r)} armies: matches in a hundred that each change wins, and its error")
        for k in np.argsort(-np.abs(fit[:n] / err[:n])): print(f"  {list(GROUPS)[k]:22} {200 * fit[k]:+5.1f} +-{200 * err[k]:.1f}")
        if o.apply: move(table, fit[:n], err[:n])


if __name__ == "__main__":
    main()
