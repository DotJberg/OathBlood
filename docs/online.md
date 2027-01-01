# Playing online: the details

In short: one player clicks **Play**, **Friends**, **Open a room**, **Invite** and sends friends what that copies. They click **Join a friend** and paste it.

## Rooms and invites

- The invite works from anywhere, at home too, through a server that the host or a friend of theirs runs: see [SERVER.md](../SERVER.md). The game comes without one. Only whoever hosts sets the server up, once, under **Play**, **Friends**, **Server** or with **Set a server** in the open room, with the line its owner gave them. Guests need nothing but the invite. It opens this one room: it holds the server's address, but not its password, and nobody can host with it.
- The 8-letter code is the host's address, so it only works on the same home network. It needs no server, and a room shows it when no server is set. A room opened with a server set doesn't listen on the home network at all; if the server is set in an open room, the code goes on working beside the invite. If the server can't be reached, the room says so, and the host can click **Open the room at home**. Windows asks once whether OathBlood may use the network when a room is open at home: choose **Allow**. For a VPN, open the room at home and type the host's address.

In the room the host says what each place is (open for a friend, a computer player, or closed) and can change the map, the objective, the army size and the round time with everybody staying. Everybody can open the army screen and recruit from there without losing their place.

The room stays for the whole evening. After a match everybody is back in it, and the same invite still works. It closes when the host leaves it. A host whose game was closed gets the same room back, with the same invite, as long as the server runs.

If your connection breaks, the game calls again by itself, in the room and in a match. If you closed the game during a match, open it and click **Rejoin** within three minutes. This works for guests and for the host, and also when the server was restarted. [RULES.md](../RULES.md) says what happens to those who don't come back.

## The host's game is the referee

- Guests only send orders. The host checks each one against the rules.
- Guests only receive what their squads can see, so there are no hidden squads to look up.
- The luck is mixed from random text from every player, and the host commits to theirs before seeing the rest.
- After the match, each guest's game replays it from the host's record and compares it with what it saw. If anything differs, the match pays no coins.

**What this can't stop:** a host with a modified game can look through the fog and see coming luck, and anyone can edit their own save file. In a match with the same units for all, a friend who helps the host can see everyone else's part of the draw before giving their own. Whoever runs the server can read the messages that pass through it, and its logs show every squad, hidden or not. On the way to the server everything is encrypted. With the 8-letter code the games talk directly and unencrypted, and leave no log.

## Try it on one computer

Run `build/relay --folder /some/folder --reach tunnel --address localhost:47400`, which only listens on this computer. Start the game several times, each with its own `BLOOD_GAME_SAVE`. Paste the line that the server shows into the one that hosts, and its invite into the others.
