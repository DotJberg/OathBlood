<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/logo-on-dark.svg"><img src="docs/logo-on-light.svg" alt="OathBlood" width="480"></picture></p>

# OathBlood

**A turn-based fantasy strategy game for 2 to 4 players.** Collect soldiers, creatures and war machines from eighteen factions, build an army, and fight for shrines, forts and villages, against friends or the computer. When enough of your own have fallen, your faction can keep its blood oath: one great deed, once in a match.

![Dragons and giants meet an army at Border Fort](docs/battle.jpg)

![The bowl is full: the blood oath can be kept](docs/oath.jpg)

## Play

**[Download OathBlood](https://dotjberg.com/blood)** for Windows 10/11, macOS 15+ (Apple silicon) and Linux.

New here? **Learn to play** on the title takes about five minutes. F1 opens the rules on any screen, in a battle too. They are also in [RULES.md](RULES.md).

**With friends online:** click **Play**, **Friends**, **Open a room**, then **Invite**, and send your friends what that copies; they click **Join a friend** and paste it. The invite needs a [small free server](SERVER.md) that one of you runs; on the same home network the room's 8-letter code works without one.

## Made from scratch

OathBlood is written in the language [Blood](https://blood-lang.org) and has its own engine: the rules, the computer players, the drawing of the battlefield, the network play and the updates are all in this repository. [raylib](https://github.com/raysan5/raylib) opens the window and draws on it.

## Build it

Install Blood 0.0.30: `curl -fsSL https://blood-lang.org/install.sh | sh`, then put `~/.blood/bin` on your `PATH`.

- **Linux** (Ubuntu/Debian): `sudo apt install clang libx11-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev libgl-dev`
- **macOS** 15+ on Apple silicon: `xcode-select --install`
- **Windows** 10/11: see [Blood's guide](https://github.com/anomalyco/blood/blob/v0.0.30/docs/windows-bootstrap.md)

From this folder:

```sh
blood run game.main                     # play
blood check                             # look for mistakes without building
blood test rules online game relay sim  # run the tests
blood build game.main -o build/blood-game
pack/measure build/blood-game 1920x1080 # how fast it draws
```

Units, match-ups and maps are plain text in `data/`. Edit them and play again, no rebuild needed.

## What is where

| Folder | What it holds |
|---|---|
| `rules/` | The rules and the computer player. No graphics, no files, no network. |
| `game/` | The screens, the battlefield, sound and the update. |
| `online/` | Invites, hosting a room, joining, coming back, match logs, and the check of a finished match. |
| `relay/` | The server, a small program that lets friends in different homes play together. |
| `replay/` | Plays a match log again and prints the board. |
| `sim/` | Plays thousands of matches to test balance. |
| `lab/` | Plays matches over bad networks, on Linux: `lab/build.sh`, then `python3 lab/world.py line-d300`. `lab/world.py` says more. |
| `raylib/` | The window and drawing code, from raylib. |
| `data/` | Units, match-ups, maps, pictures and sounds. |
| `art/` | The programs that make the pictures, the music and the sounds. |
| `pack/` | Makes the downloads. |

## Read more

- [Rules](RULES.md)
- [Host your own server](SERVER.md)
- [Playing online: the details](docs/online.md), with what the host can and can't see
- [The server: how it works, the Linux service and match logs](docs/server.md)
- [Testing balance](docs/balance.md)
- [Where the game keeps your things](docs/saves.md)
- [Making a release](RELEASE.md)

## Licence

The code is under the MIT licence. Art, music and sound: all rights reserved. raylib and the font keep [their](raylib/LICENSE) [own](data/font/OFL.txt) licences.
