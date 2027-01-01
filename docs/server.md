# The server: how it works, the Linux service and match logs

[SERVER.md](../SERVER.md) is the guide for everybody. `blood build relay.main -o build/relay` builds the server.

- `online/gate.blood` is its own way in, for the home network and for an open port. The server has a lasting key. The address that friends get carries 24 letters, a hash of that key. The server first shows a certificate for the key, the game compares, and only then they talk TLS 1.3. The password goes through it like everything else. A listener can't read it, use it again, or try passwords at home.
- Behind a tunnel, such as Tailscale Funnel, the server only listens on this computer and the tunnel does the encrypting. The game checks its certificate like a browser.
- `online/relay.blood` has the rooms and the limits for strangers: how many may call, how much and how fast they may talk, and how often a password or an invite may be wrong. A room has a secret of its own, which the invite carries, so the password never leaves the hosts' hands.

## As a service on Linux

On Linux it can also run as a service that is started by hand, stops by itself after an hour without anyone playing, and only has a public address while it runs. That needs [Tailscale Funnel](https://tailscale.com/docs/features/tailscale-funnel), signed in and allowed as in SERVER.md. Once:

```sh
blood build relay.main -o build/relay
sudo install build/relay /usr/local/bin/blood-game-relay
sudo install -m 644 relay/blood-game-relay.service /etc/systemd/system/
sudo install -m 644 relay/blood-game-relay.conf /etc/tmpfiles.d/    # deletes old logs
sudo systemctl daemon-reload
```

Each time you want to play:

```sh
sudo systemctl start blood-game-relay     # start the server
systemctl status blood-game-relay         # is it running?
sudo systemctl stop blood-game-relay      # stop it now
```

It takes about 10 seconds to become reachable. A room where nothing happens doesn't count as playing. The first start makes the password. This shows it, and whoever hosts needs it behind the computer's Tailscale name and a space:

```sh
sudo grep '^password' /var/lib/private/blood-game-relay/server.txt
```

To update the server, stop it and run the first five commands again. The password stays. Everyone needs the same version of the game.

## Match logs

The server writes one text file for each match and deletes it after 15 days. It has the players' names, armies, every order and what it did, how long each line takes there and back, broken connections and the result, but no addresses. A match can use 2 MB, a day 20 MB.

```sh
relay/logs            # all matches, newest first
relay/logs live       # follow the newest match, then the next one
relay/logs ABC-DEF    # one match by its code, or by its number in the list
```

This reads the logs of the service. For a server that you started yourself, put `BLOOD_GAME_LOGS=~/.local/state/blood-server` in front.

To see the board as a round began, or at the end without a number, run this from the game's folder. The match must have been played with the same version of the rules.

```sh
blood build replay.main -o build/replay
sudo cat /var/lib/private/blood-game-relay/20261228-201500-ABC-DEF.log > match.log
build/replay match.log 3
```
