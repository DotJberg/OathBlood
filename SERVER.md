# Host your own server

Friends in the same home network can play OathBlood together without a server. Friends in different homes meet on one, and any of you can run it. It is a small free program for Windows, Linux and the Mac. It needs no account, and the computer it runs on needs no game.

## Start it

| | File | First start |
|---|---|---|
| **Windows** 10/11 | `Blood-Server-Windows.exe` | Open it. If a blue window says "Windows protected your PC", click **More info**, then **Run anyway**. When the firewall asks, allow **private networks**. |
| **Mac** (macOS 15+, Apple silicon) | `Blood-Server-Mac.zip` | Double-click the zip if Safari hasn't unpacked it, then double-click `Blood-Server-Mac`. The Mac says it was "Not Opened": click **Done**. Open **System Settings**, **Privacy & Security**, scroll down, click **Open Anyway**, and open the program again. When the Mac asks whether it may accept connections, click **Allow**. |
| **Linux** | `Blood-Server-Linux` | Open a terminal and run the two lines below. If you use a firewall, allow TCP port 47400 from your home network. |

```sh
chmod +x ~/Downloads/Blood-Server-Linux
~/Downloads/Blood-Server-Linux
```

The first start makes a password that nobody can guess. Then the server shows one line, like this one:

```
192.168.1.20/ABCDEFGHIJKLMNOPQRSTUVWX abcdefghijkl
```

This line is for whoever hosts matches: you, and friends you trust to open rooms on your server. Whoever has it can use your server, so send it in a private message. In the game, a host clicks **Play**, **Friends**, and **Set** beside "Server", then **Paste** and **Save**. That is needed once.

Friends who only join need none of this. The host clicks **Invite** in the room and sends them what it copies. An invite opens that one room. It holds the server's address, but not the password, and nobody can open a room with it.

**To stop it**, press Ctrl+C or close the window. A match can go on if the server is back within three minutes. The line stays the same at every start. The server and all games must have the same version.

## Who can reach it

At first it only answers computers in the same network. In a café, an office or a dormitory that means everybody there, but they still need the password. For friends elsewhere there are two ways. Both need a change in the settings, a small text file called `server.txt`. The server shows where it is. Open it with any text editor, change the lines named below, save it, and start the server again.

### In the same house

Nothing to do. If friends get no answer, the computer's firewall is the usual reason: allow the server there.

### Tailscale Funnel: no change to your router

[Tailscale](https://tailscale.com/download) is a program with a free plan. Its Funnel gives the server a public address and hides where you live. Friends don't need Tailscale.

1. Install Tailscale on the server's computer and sign in.
2. In a terminal (on Windows: Command Prompt), run this once:

   ```sh
   tailscale funnel --bg --tls-terminated-tcp=443 tcp://127.0.0.1:47400
   ```

   The first time it shows a link, where you allow Funnel. Then it shows the computer's public name, like `my-computer.some-name.ts.net`. On Linux, put `sudo` in front. On a Mac with Tailscale from the App Store, write `/Applications/Tailscale.app/Contents/MacOS/Tailscale` instead of `tailscale`.
3. In `server.txt`, set these two lines, with your name:

   ```
   reach tunnel
   address my-computer.some-name.ts.net
   ```
4. Start the server and send friends the new line.

The first time, it can take ten minutes until the name works everywhere. Funnel stays on, also after a restart of the computer. When the server isn't running, any other program on this computer that uses port 47400 would hear your friends' passwords. So if other people use the computer too, or you stop hosting, run `tailscale funnel --tls-terminated-tcp=443 off`. The name of your computer becomes public, because every encrypted address is entered in public lists, so give it a name that says nothing about you.

Other tunnels are not supported: behind them the server takes strangers for your home network.

### An open port, or a rented computer

Friends then see your home's internet address, and so does whoever gets the line.

1. In your router's settings, look for "port forwarding". Pass **TCP port 47400** on to the computer with the server, and let the router always give that computer the same home address. A rented computer has no router, but often a firewall at the company that rents it out.
2. Allow the port in the computer's own firewall.
   - **Windows**: Windows Security, Firewall, "Allow an app through firewall", and tick **Private** for the server. Tick **Public** too if Windows calls your network public.
   - **Linux** with ufw: `sudo ufw allow 47400/tcp`
   - **Mac**: System Settings, Network, Firewall, Options, and allow the server.
3. Find your internet address: your router shows it, and so does any "what is my IP" page. If the two differ, your provider shares one address among many homes, and only Tailscale works. It must be the kind with four numbers (IPv4).
4. In `server.txt`, set these two lines, with your address or a name that leads to it:

   ```
   reach open
   address 203.0.113.5
   ```
5. Start the server and send friends the new line.

Many homes get a new address now and then. If friends suddenly get no answer, look at step 3 again. Many routers don't let you use your own internet address from inside. At home, use the same line with the computer's home address in front of the `/`.

Some networks in hotels, schools and companies only let web pages through, and block port 47400. Friends there get in if your router passes its **port 443** on to port 47400, and you write `address 203.0.113.5:443`. With Tailscale they get in anyway.

When you no longer need it, remove the port from the router.

## What keeps it safe

- Everything between the games and the server is encrypted, the password too. The letters behind the `/` let the game know your server from an impostor, which is why friends should paste the line and not type it. With Tailscale, its certificate does that. The encryption is TLS 1.3 from the young language the game is written in, and no outside expert has checked it yet. So use a password that you use nowhere else, best the one the server makes. Others on the way see who talks to whom, when, how much, and that it is an OathBlood server.
- Nobody opens a room without the password, and nobody enters one without its invite. Every room has a secret of its own, which ends when the host closes the room. After ten wrong passwords or invites, the server doesn't listen to that address for ten minutes. Through Tailscale it can't tell strangers apart, so there only the length of the password and of the invite protects you.
- If an invite got into the wrong hands, the host closes the places that are empty, or the room, and hosts again: the new room has a new invite.
- The server never changes your router or firewall. It only opens to the internet when you write `open` or set up a tunnel.
- **You can see everything that passes through your server**, hidden squads too. Friends have to trust you with that.
- `server.txt` holds the password and the server's key. Don't send it to anyone.

If the line got into the wrong hands, stop the server, delete the password behind `password` in `server.txt`, and start it again. It makes a new one, and your friends need the new line. If `server.txt` itself got out, delete the whole file: then the key is new too, and you choose your settings again. You can choose your own password: at least 12 plain letters, digits and signs, without spaces.

## What it keeps

One text file for each match, beside `server.txt`: the players' names, armies, every order and what it did, how long each line takes there and back, broken connections and the result. No internet addresses. It deletes them after 15 days while it runs, and also stops at 20 MB a day. In its window it shows when a room opens and closes and why, when somebody joins and leaves, and for every caller who didn't get in the reason: a wrong password, an invite that fits no room or a closed one, another version, a full room, a match that is running. It shows the room's code, and never names, passwords or invites.

| | Folder |
|---|---|
| Windows | `%LOCALAPPDATA%\blood-server` |
| Mac, Linux | `~/.local/state/blood-server` |

To remove everything, delete this folder and the program.

## More settings

`port` chooses another port, and `idle-stop 60` stops the server when nobody has played for 60 minutes. Each setting except the password and the key can also be given for one start, such as `--idle-stop 60`. `--help` shows them all.
