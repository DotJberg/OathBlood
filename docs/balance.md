# Testing balance

The simulator plays thousands of matches between computer players. Build it first: `blood build sim.main -o build/sim`.

```sh
build/sim crossroads                   # 1000 matches on one map
build/sim border-fort -n 5000 -g rout  # more matches, another objective
build/sim four-rivers -a faction       # one faction per army
build/sim old-kingdom --teams          # two against two
build/sim twin-towers -a faction --trial    # what each blood oath is worth
build/sim council-ring -a hard --mirror --oath late  # what it is worth to choose the oath when the bowl is full
build/sim thirteenth-night -g waves --horde hard   # friends against waves
build/sim crossroads -l hard --rival easy --trials 100  # one level against another; hard plays the quick setting, a sixteenth of the turns it tries out in the game
build/sim twin-towers --csv out.csv    # a line for every army, for fitting prices
```

`python3 sim/measure.py units` plays all maps and shows what every squad is worth, and `--apply` moves the costs half the way there. Run it after changing stats or rules. `peoples`, `seats`, `sieges`, `waves`, `oaths` and `kite` measure the rest, and `--help` tells more. A run can be stopped, and the same command goes on with it.

It reports match length, wins by turn order, start position and faction, and how armies with each unit did. `+-` is how far a number can be off by chance, so ignore smaller differences. The same `--seed` always plays the same matches.

`build/sim` plays with the normal computer player unless told otherwise, because the hard one thinks its turns through and is hundreds of times slower. `python3 sim/tune.py rout` shows which weights of the hard one would win more, after a change to the rules or the units. The normal one is clumsy with siege and buildings. Use the numbers to find broken units and unfair maps, then trust people about what is fun.

`blood build sim.duel.main -o build/duel`, then `build/duel council-ring --a most:siege --b any`, plays one kind of army against another: `most:` takes as much of one role, class or attack as the rules allow, `roles` is a mixed army, and the head of `sim/duel.blood` lists the rest. Mixed armies should do better than one-sided ones, and everything should win between 45% and 65%.

Averages hide what one unit or rule can do. `blood build sim.outliers.main -o build/outliers`, then `build/outliers blows`, `pieces` and `matches -n 40` fill the folder `outliers`, and `python3 sim/outliers.py outliers` lists what is far out of line, with a command that replays an example of each. `python3 sim/outliers.py --pack FOLDER` makes a folder for a long run on Windows.
