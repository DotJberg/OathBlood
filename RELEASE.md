# Releases

The game is called OathBlood. Up to 0.3.0 it was called Blood, and its files and folders still are: the installed games update themselves by these names. So `Blood-*` in a release, `Blood.exe`, `Blood.app` with `Contents/MacOS/Blood`, the Windows folder `Programs\Blood-game`, the uninstall key and the save folder `blood-game` must not be renamed.

The game is three files: `Blood-Setup.exe` (Windows 10/11), `Blood.dmg` (macOS 15+, Apple silicon) and `Blood.AppImage` (Linux). Their names never change, so these links always lead to the newest release:

- `https://github.com/DotJberg/blood-game-releases/releases/latest/download/Blood-Setup.exe`
- `https://github.com/DotJberg/blood-game-releases/releases/latest/download/Blood.dmg`
- `https://github.com/DotJberg/blood-game-releases/releases/latest/download/Blood.AppImage`

Beside them is the server that friends in different homes can play through, for those who host one: `Blood-Server-Windows.exe`, `Blood-Server-Mac.zip` and `Blood-Server-Linux`. [SERVER.md](SERVER.md) is its guide. The release carries it too. `LICENSES.txt` has the licences for it; the game carries its own.

## Make one

1. Set the version in `game/package.blood` and `game/update.blood`, write what is new for players in `docs/releases/0.1.1.md`, commit, and push. Work in a clone of [OathBlood](https://github.com/DotJberg/OathBlood), because its workflow builds the Mac's programs.
2. Make all files. They land in `~/.cache/blood-game/packages/0.1.1`.

   ```sh
   pack/release 0.1.1                    # or only one: pack/release 0.1.1 linux; the server alone: pack/release 0.1.1 server
   pack/try ~/.cache/blood-game/packages/0.1.1/Blood.AppImage /some/folder    # starts it in older systems, with pictures
   ```

   The Mac's two programs are the only thing that can't be built on Linux. Either of these makes them, whichever is available:

   - **The workflow `package` on GitHub.** `mac` and `server` start it by themselves and wait, if this commit has no run yet. It takes about a minute. `CODE=ACCOUNT/NAME pack/release ...` takes them from another repository.
   - **A Mac**, with a clean checkout of the same commit: the `blood pkg fetch`, `blood build` and `strip` lines of `.github/workflows/package.yml`. Bring the two programs here before `mac` and `server`, compare their SHA-256, and name the commit. Then no run is looked for:

     ```sh
     cd ~/.cache/blood-game/packages/0.1.1
     cp FROM-THE-MAC/blood-game blood-game-mac
     cp FROM-THE-MAC/blood-server blood-server-mac
     git -C THE-REPOSITORY rev-parse HEAD > mac-commit
     ```

   The command stops if a program names a private folder, or needs a newer Linux than Ubuntu 22.04. The cells of the fighters' sheets move close together, by `pack/tighten`, because four fifths of a sheet are empty and every start of a match would unpack that. Most pictures get smaller on the way, by `pack/shrink`: the colours become a JPEG of quality 90 and the opacity a grey PNG beside it, which the game puts together again. Those in the repository stay as they are, and so do the interface, the effects and the masks. If a colour suffers too much, the picture gets a higher quality or stays a PNG, and the log names it. What `pack/shrink` made is kept, so a later release only waits for new pictures there, unless that script has changed. `pack/tighten` does all sheets again each time, about four to six minutes for 296.

   Each of the game's three files has 810 to 880 MB. Packing the data takes five to ten minutes, and each program one or two, so make everything in one call: every call for the game packs the data again. The server alone takes under a minute. It needs about 6 GB of free disk, and keeps about 5 GB, two of them the finished files.
3. Upload them.

   ```sh
   pack/release 0.1.1 upload           # a draft in blood-game-releases, which only we see
   pack/release 0.1.1 upload-server    # adds the server's files to it
   gh release edit v0.1.1 --repo DotJberg/blood-game-releases --draft=false --latest    # for everyone
   ```

   `upload` sends the game's three files, the small updates and `update.txt`, with the text in `docs/releases`. Neither looks for a run on GitHub. Nobody else sees a draft, and no game finds it, so try it first. To send it again, delete the old draft before: `gh release delete v0.1.1 --repo DotJberg/blood-game-releases`, else there are two. Game and server must come from the same commit, or they don't understand each other. `blood-game-releases` has no code, so tag that commit here: `git tag v0.1.1 COMMIT && git push origin v0.1.1`.

   Releases stay in `blood-game-releases` for ever: 0.2.0 to 0.3.0 take updates from no other address. `OathBlood` only links to them.

   Not as a pre-release: the links above skip those.

### What it needs

`sudo apt install clang lld podman nsis mingw-w64 xorriso hfsprogs squashfs-tools python3-pil python3-numpy`, and in `~/.cache/blood-game/packages` `dl/sign/rcodesign` from [apple-codesign](https://github.com/indygreg/apple-platform-rs/releases), which signs the Mac app. The libraries of Ubuntu 22.04 and the start of an AppImage are made by themselves the first time.

## What a friend sees at the first start

None of the files is signed with a paid certificate, so each system asks once.

**Windows**

1. Open `Blood-Setup.exe`. A blue window says "Windows protected your PC".
2. Click **More info**, then **Run anyway**.
3. Choose the folder, or leave it as it is. An update goes into the same folder without asking.
4. The game is in the start menu as **OathBlood**. It installs for you alone and asks for no administrator.

To remove it: Settings, Apps, Installed apps, OathBlood, Uninstall. Your collection stays in `%LOCALAPPDATA%\blood-game`.

**Mac**

1. Open `Blood.dmg` and pull **OathBlood** onto **Applications**.
2. Open OathBlood from Applications. The Mac says that it was "Not Opened". Click **Done**, not "Move to Trash".
3. Open **System Settings**, **Privacy & Security**, and scroll down to the line that says it was blocked to protect your Mac. Click **Open Anyway**.
4. Click **Open Anyway** again and type your password or use Touch ID.

The file itself is still called `Blood.app`, so the Mac may show "Blood" in some places. This hasn't been looked at on a Mac yet.

Since macOS 15, a right click and Open no longer gets around this.

**Linux**

1. Make the file executable: right click, Properties, "Executable as Program" (the words differ), or `chmod +x Blood.AppImage`.
2. Open it.

It needs nothing else: Ubuntu 24.04, Fedora and SteamOS have the `fuse3` it starts with. Without that it unpacks itself into `/tmp`, which takes a moment and about 700 MB until the computer restarts.

## How the game updates itself

`game/update.blood` does it, from the first version that has it. Whoever has an older one downloads by hand once more.

1. At launch it only fetches `update.txt` from the newest release, with the system's `curl`. No answer within five seconds means no update, and nobody notices.
2. If that names a newer version, the title asks: "Version X is available. Would you like to update?", with the size of the download. It asks once for each launch, and only on the title: whoever is in a match, a lesson or a room is asked when they are back. After **No** a small line beside the version opens the question again. With an unfinished match it says that this may not open in the new version. Nothing is downloaded before **Yes**.
3. After **Yes** the menu is locked. A window shows how much of the package for this system is there. Its SHA-256 must be the one in `update.txt`. Then it is unpacked beside the old game, the game closes, old and new change places by renaming, and the new one starts. With a second game open it waits until that is closed.
4. From one of the three versions before, only a small package comes down, with what changed: 3 to 7 MB when it is only the program, more with new pictures: from 0.3.0 to 1.0.0 about 260 MB, because most squads were drawn again. The game makes the new version beside the old one out of its own files and that package. Every file must have the SHA-256 that the package names, and on Linux the whole AppImage the one in `update.txt`. If anything doesn't fit, nothing changes: the window says so, names the size of the whole package and offers **Try again** with that.
5. **Cancel** stops it and unlocks the menu. A download that is whole stays for the next time. Half a download is thrown away and begins again from the start.
6. The old version goes away only when the new one has opened its window, whose title then says "Updated to" and the version for a moment. If the new one closes without a window, or takes too long (90 seconds to begin, then 3 minutes to open it), the old one comes back, says so and doesn't try that package again. If the change itself fails because a file is in use, the old one starts again, says so and offers **Try again**, without another download.
7. Whatever goes wrong unlocks the menu, says what it was in one sentence and leaves the game as it was.

The switch "Updates" in the settings turns the look at launch off, because it shows GitHub the player's address. Whoever can't join a friend because the versions differ gets a button there, **Look for a new version**, which leads to the same question, also with the switch off.

Versions 0.2.0 and 0.2.1 still update without asking: they download in the background and restart on the title. That ends with the first version after them. What they need from the new one is the note `trial`, see `Home.settle` and `Home.arrived`, so its form must stay.

`pack/release VERSION upload` writes `update.txt` and sends it along. A release without it offers no update. It looks like this. The address must be a file of that version in `blood-game-releases`, else the game refuses it. A line that begins with any other word is skipped, so later games can get lines of their own:

```
version 0.2.0
linux https://github.com/DotJberg/blood-game-releases/releases/download/v0.2.0/Blood.AppImage SHA-256 BYTES
windows https://github.com/DotJberg/blood-game-releases/releases/download/v0.2.0/Blood-Setup.exe SHA-256 BYTES
mac https://github.com/DotJberg/blood-game-releases/releases/download/v0.2.0/Blood.dmg SHA-256 BYTES
linux-from 0.1.9 https://github.com/DotJberg/blood-game-releases/releases/download/v0.2.0/Blood-0.1.9-linux.patch SHA-256 BYTES
```

The last line is a small package, for exactly the version it names. `upload` makes them by itself: it fetches the packages of the last three releases, compares them with their `update.txt`, and `pack/patch` writes what is different and checks that the old package and the patch give the new one, byte by byte. That downloads about 2.4 GB and takes a few minutes for each version. `pack/release VERSION patches` does only that. Versions up to 0.2.1 can't use them and take the whole package. `game/patch.blood` describes the file.

- **Every release from now on must carry `update.txt`.** The games out there only look at the newest release. One without it stops all updates, and nobody is told.
- **A package that is replaced after publishing needs a new `update.txt`**, with its new SHA-256 and size. Until then every game refuses the new file. With it, also games that had given up on the first one because it didn't open ask again.
- The version stands in `game/package.blood` and in `game/update.blood`. Both must be the new one.
- Name a system only if its program was built as this version. An older file under a new number would look like a version that doesn't start.
- **Windows** installs into the player's own `%LOCALAPPDATA%\Programs`, so no administrator is asked. The installer runs unseen with `/S /NCRC /UNPACK` and only unpacks.
- A Windows game from 0.3.0 or before that updates itself is still called "Blood" in the start menu, because its old uninstaller stays and only removes that entry. In the list of installed apps it is OathBlood. Running the new installer by hand changes both.
- **Mac**: only browsers and the like put the quarantine mark on a file. `curl` doesn't, so an update opens without the questions of the first start. The game takes no mark away.
- **Where the game can't write to its own folder**, as when it runs out of the Mac's disk image, nothing can be downloaded. The title says that a new version is out and to get it at dotjberg.com/blood. After a version that didn't open, it says that the old one is back, with the same address.
- **If unpacking fails**, the package is right all the same: the game tries once more at once, and **Try again** needs no other download. The Mac first closes a disk image of its own that a killed game left open.
- When the system or a terminal ends the game (SIGTERM, SIGINT, SIGHUP), it ends as with **Quit**.
- **Where the disk is too small**, nothing is downloaded after a **Yes** either, and the window says so. It needs the size of the package on Linux, twice that on Windows and the Mac, where it is unpacked too. A small update needs room for the whole new version beside the old one.
- Three things are known and stay as they are. On a network drive (NFS) without locks a game can't tell whether another one is open, so there it may not restart into the new version. The old program stays in memory, without a window, until the new one has opened its own. And a power cut in the microseconds between the two renames leaves the game's file under its name with `.old` behind it: take the `.old` away by hand.
- Small files lie beside the game while an update is under way: `trial`, `ready`, `held`, `patch`, and on Windows `lock` and, for a moment, `room`. `game/update.blood` says what they mean.

To try one without a release, serve a folder on this computer and start a packed game with `BLOOD_GAME_UPDATE_TEST=http://127.0.0.1:8123/`. The addresses in its `update.txt` then begin with that. No other address is taken.

### Before the first release with small updates

They were tried in the packed game only on Linux. Once on Windows and once on the Mac, before the first release that carries `Blood-*.patch` is published. Here for 1.0.0, with 0.3.0 installed:

1. Make that version and upload it as a draft, as above. That also makes the patches and `update.txt`. Then:

   ```sh
   mkdir -p ~/.cache/blood-game/trial/latest/download ~/.cache/blood-game/trial/download && cd ~/.cache/blood-game/trial
   ln -s ../../packages/1.0.0 download/v1.0.0
   sed 's|https://github.com/DotJberg/blood-game-releases/releases/|http://127.0.0.1:8123/|' ../packages/1.0.0/update.txt > latest/download/update.txt
   python3 -m http.server 8123 --bind 127.0.0.1
   ```

2. The game only takes `127.0.0.1`, so bring that port to the other computer: `ssh -R 8123:127.0.0.1:8123 THE-COMPUTER`, and leave it open.
3. Install the version before there, from its public package, and close it. Start it from a terminal:

   ```sh
   BLOOD_GAME_UPDATE_TEST=http://127.0.0.1:8123/ /Applications/Blood.app/Contents/MacOS/Blood                                       # Mac
   $env:BLOOD_GAME_UPDATE_TEST="http://127.0.0.1:8123/"; & "$env:LOCALAPPDATA\Programs\Blood-game\Blood.exe"      # Windows, PowerShell
   ```

4. The question must name the size of the `.patch` and not that of the whole package. After **Yes** the new version opens by itself and says "Updated to". The server's lines must show the `.patch` and no `Blood-Setup.exe` or `Blood.dmg`. Play a moment, close it, and start it once more without the variable. On the Mac `codesign --verify --deep --strict /Applications/Blood.app` must say nothing. On Windows uninstall it at the end: the folder must be gone.

If it says that the small update doesn't fit, don't publish the patches: take the `-from` lines out of `update.txt`, and everybody gets the whole package.
