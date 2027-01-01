# Where the game keeps your things

The folder is called `blood-game`, from the time before the game was called OathBlood.

Your collection is saved in `~/.local/state/blood-game/collection.json` (also on a Mac; `%LOCALAPPDATA%\blood-game` on Windows). Your saved armies are beside it in `collection-armies.json`, and your last 40 matches in `collection-matches.json` and one `collection-match-N.json` each. The names and records of your squads are in `collection-squads.json`. The server you play on is in `server.txt`, with its password, so only you can read that file. Set `BLOOD_GAME_SAVE=/some/file.json` to play with another one.

A match alone against the computer waits when you close the game or choose **Leave and continue later** in its menu, for as long as you like: **Continue your match** on the title goes on with it. It is in `collection.json.alone`. One match can wait.
