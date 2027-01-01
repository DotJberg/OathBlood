#!/usr/bin/env python3
"""One faction against armies of a random faction, on the eight settings of the hard check. Every match has the faction
in it, so it needs a ninth of the matches that `measure.py peoples` does. Plays with sim/duel.blood, runs and keeps like sim/measure.py.

    python3 sim/duels.py dwarves,giants --level hard --games 400     3,200 hard matches each, +-0.05, half an hour on four threads
    python3 sim/duels.py avians --games 2000                         normal computers, +-0.02
    python3 sim/duels.py orcs --kind starter:                        a starting army instead of the whole faction

A share is wins over a fair share (a half, or a quarter on a map for four, where the faction meets three others), averaged
over the settings. "+-" is two standard errors. `--local` plays here and sends nothing to the Mac and the PC.
"""
import argparse, re
import measure
import numpy as np

# Map, points, mode, players: as `few` in measure_peoples.
FEW = [("council-ring", 1000, "shrines", 2), ("twin-towers", 2000, "rout", 2), ("the-wedding", 750, "rout", 4), ("rat-market", 1000, "shrines", 2),
       ("first-landing", 500, "shrines", 4), ("gate-of-ryole", 2000, "rout", 2), ("crossroads", 500, "shrines", 4), ("the-quarry", 1000, "shrines", 2)]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("factions", help="separated by commas")
    a.add_argument("--level", default="normal", choices=measure.BATCH)
    a.add_argument("--games", type=int, default=400, help="matches for each setting")
    a.add_argument("--kind", default="faction:", help="what stands before the faction's name in duel's --a")
    a.add_argument("--b", default="faction", help="the other army, as duel's --b")
    a.add_argument("--trials", type=int, default=100)
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--threads", type=int, default=4)
    a.add_argument("--local", action="store_true")
    o = a.parse_args()
    o.mac = o.pc = not o.local
    o.scale = 1
    r = measure.Runner(o)
    names = o.factions.split(",")
    parts = {(f, s): r.batches(f"duel {s[0]} -p {s[1]} -g {s[2]} --a {o.kind}{f} --b {o.b} --la {o.level} --lb {o.level}", o.games, o.level) for f in names for s in FEW}
    r.run([c for p in parts.values() for c in p])
    print(f"{o.level}, {o.games} matches a setting, against {o.b}\narmy             share   +-   by setting: " + " ".join(s[0][:8] for s in FEW))
    for f in names:
        shares, var = [], 0
        for s in FEW:
            won = n = 0
            for c in parts[f, s]:
                k = int(c.split(" -n ")[1].split()[0])
                won += float(re.search(r"([\d.]+)% won", r.file(c).read_text())[1]) / 100 * k
                n += k
            p, fair = won / n, 1 / s[3]
            shares.append(p / fair)
            var += p * (1 - p) / n / fair ** 2
        print(f"{f:16} {np.mean(shares):.2f} {2 * np.sqrt(var) / len(FEW):.2f}   " + " ".join(f"{x:8.2f}" for x in shares))


if __name__ == "__main__": main()
