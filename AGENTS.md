# OathBlood, for coding agents

A turn-based fantasy strategy game for 2 to 4 players, with collected armies, computer players and online play. It is written in the language Blood 0.0.30 (`.blood` files), with its own engine on top of raylib. "Blood" alone means the language, or blood; the game is OathBlood.

## Layout

- `rules/`: the rules, units' skills and the computer players. `game/`: screens, drawing, sound, update.
- `online/`: rooms, host and guest, the wire. `relay/`: the server program. `replay/`: prints a match log.
- `sim/`: balance simulator. `lab/`: matches over bad networks (Linux). `raylib/`: vendored; `raylib/README.md` says what is ours in it.
- `data/`: units, maps and texts as plain text, and the finished pictures and sounds. `art/`: the programs that make those; start with `art/README.md`.
- `pack/`: makes the downloads. `docs/`: details. `RULES.md` is for players and must match `rules/`.

## Commands

Run them from this folder, with `~/.blood/bin` on the `PATH`. Install Blood and the libraries as in `README.md`.

```sh
blood check                                  # all packages, no build; run it first
blood build game.main -o build/blood-game    # the game; it finds data/ from build/
blood build relay.main -o build/relay        # the server
blood build sim.main -o build/sim            # the simulator
build/sim crossroads -n 200                  # 200 matches on one map
blood test rules                             # rules and computer players
blood test online relay                      # network and server
blood test game sim                          # screens, saves, update, simulator
blood test game -k "small update"            # only tests with these words in their name
```

Test groups can run side by side. Builds in one folder can't: a later one stops the earlier.

Screenshots without a screen (Linux, needs `xvfb`). The names of the moments are in `moments()` in `game/trial.blood`:

```sh
mkdir -p /tmp/shots && echo '{"mode":0,"width":1920,"height":1080}' > /tmp/shots/settings.json
BLOOD_GAME_TRIAL=/tmp/shots BLOOD_GAME_SHOTS=near,bowl-full BLOOD_GAME_SAVE=/tmp/shots/x.save \
  xvfb-run -a -s "-screen 0 1920x1080x24" build/blood-game
```

`BLOOD_GAME_MAP="Border Fort"` shows the same fight on another map. Always set `BLOOD_GAME_SAVE` to a temporary file, or you play with the player's real collection.

## Rules that the code doesn't show

- `rules/` stays free of graphics, files and network. The game, the replay, the simulator and the tests all play by it.
- The host is the referee. Guests send orders, the host checks each one, and a guest only gets what their squads can see. Never send or show a guest anything about a hidden squad, not even in a tip, a sound or an error.
- The same orders and seed must give the same match everywhere: guests replay it afterwards. No clock, no outside chance in `rules/`.
- Raise the number in `VERSION` in `online/table.blood` when a match would mean something else over the network: rules, numbers in `data/`, orders or messages. Once for each release is enough. Don't raise it for looks.
- Some words that go over the wire are known by their exact text (`online/relay.blood`, `online/table.blood`). Read the comments there before you reword one.
- Installed games update themselves by fixed names: `Blood.exe`, `Blood.app`, `Contents/MacOS/Blood`, the files `Blood-*` of a release, the uninstall key, the save folder `blood-game`. Never rename them; `RELEASE.md` says more.
- After a change to maps or to drawing, open every map in `data/maps/` once, with the screenshot command above, and look at the pictures. Tests don't see a wrong picture.
- After a change to rules or units, run the simulator on a few maps and compare.
- A new rule or a fixed fault gets a test in the same package.

## Words

- Texts for players are short and in plain words. Say what to do, not how the program works.
- Say factions, soldiers, creatures, squads and structures. Never use words from tabletop games, such as figures, miniatures or dice.
- Comments say why, in the same plain style.

## What may go in

- Everything is made from scratch: no pictures, music or sounds made by AI, none from elsewhere. Pictures and sounds come from the programs in `art/`; change the program, not its output.
- Ask before adding a dependency.
- No secrets and no personal data in files, tests, logs or commit messages: no passwords, server addresses, names, e-mails or paths of a home folder.
