import re, time
from world import sh
LINES = {
 'good': None, 'd50': 'delay 50ms', 'd150': 'delay 150ms', 'd300': 'delay 300ms', 'd800': 'delay 800ms',
 'jitter': 'delay 100ms 80ms 25%', 'loss1': 'delay 40ms loss 1%', 'loss5': 'delay 40ms loss 5%', 'loss15': 'delay 40ms loss 15%',
 'k256': 'delay 40ms rate 256kbit', 'sat': 'delay 600ms 30ms loss 2%', 'd800l5': 'delay 800ms loss 5%', 'd300l15': 'delay 300ms loss 15%',
}
BUSY = {'loss1': 1, 'loss5': 1, 'loss15': 1, 'good': 1}
def run(w):
    kind, _, rest = w.name.split('.')[0].partition('-')
    globals()['s_' + kind](w, rest)
def match(w, **o):
    """Server, host and one guest: a short match."""
    w.server()
    h = w.play('h', 'host', **{'rounds': 3, **o}); g = w.play('g', 'guest', tries=6, **o)
    return h, g
def s_line(w, rest):
    """line-HOW: the guest's line is like this the whole time. line-HOW-h: the host's."""
    how, _, who = rest.partition('-')
    w.bad('hr' if who else 'gr', LINES[how])
    h, g = match(w); w.wait(g, 140)

def s_join(w, rest):
    """join-HOW[-h]: twelve players' joins one after the other over this line."""
    how, _, who = rest.partition('-')
    w.bad('hr' if who else 'gr', LINES[how]); w.server()
    w.play('h', 'host', guests=9, map='crossroads'); ps = [w.play(n, 'guest', joins=8 if BUSY.get(how) else 5, life=100) for n in ('g', 'g2', 'g3')]
    for p in ps: w.wait(p, 100)
def s_trip(w, rest):
    """trip-HOW[-tunnel]: what the server's log says about this line, and about 25 seconds without it."""
    how, _, reach = rest.partition('-')
    w.bad('gr', LINES[how]); w.server(reach or 'open')
    h = w.play('h', 'host', rounds=99, orders=4, pace=500, life=70); w.play('g', 'guest', tries=6, life=70)
    w.until('g', 'round 1 turn'); cut(w, 'gr', True); time.sleep(25); w.bad('gr', LINES[how]); time.sleep(10)
def s_first(w, rest):
    """first-HOW: one join as the very first contact, with the packets kept."""
    w.bad('gr', LINES[rest]); w.server(); w.play('h', 'host', guests=9, map='crossroads', life=20)
    w.until('h', r'code \[.+\]')
    w.bg("gr", f"tcpdump -U -n -i core -w {w.dir}/first.pcap", "dump"); time.sleep(.3)
    w.wait(w.play('g', 'guest', joins=1, life=14), 16)

def cut(w, home, on):
    """Everything outside this home is dropped without a word."""
    w.bad(home, 'loss 100%' if on else None)
def s_still(w, rest):
    """still-N[-h]: in the middle of a match nothing gets through for N seconds."""
    n, _, who = rest.partition('-'); home = 'hr' if who else 'gr'
    h, g = match(w, rounds=99, life=int(n) + 60, orders=4, pace=500)
    w.until('g', 'round 1 turn'); w.note('LINE STANDS STILL'); cut(w, home, True); time.sleep(float(n)); cut(w, home, False); w.note('line goes on')
    time.sleep(35)
def s_flood(w, rest):
    """flood-down|up: someone at the guest's home loads the line, whose router keeps far too much waiting."""
    w.server()
    for ns, dev in (('gr', 'core'), ('core', 'gr')): w.run_tc(ns, dev, 'rate 4mbit delay 15ms limit 700')
    to, frm, ip = ('g2', 'srv', None) if rest == 'down' else ('srv', 'g2', '203.0.113.5')
    if rest == 'down':
        w.x('gr', "nft add chain ip n q '{ type nat hook prerouting priority -100; }'"); w.x('gr', "nft add rule ip n q tcp dport 5001 dnat to 192.168.2.11"); ip = '198.51.100.6'
    w.bg(to, 'python3 lab/flood.py sink', 'sink'); time.sleep(.3)
    for i in range(4): w.bg(frm, f'python3 lab/flood.py send {ip}', f'send{i}')
    time.sleep(6)
    h = w.play('h', 'host', rounds=3); g = w.play('g', 'guest', tries=3); w.wait(g, 90)
def s_switch(w, rest):
    """switch-cable|router|gone: another address in the home; another address outside; the old one simply goes."""
    h, g = match(w, rounds=99, life=95, orders=4, pace=500); w.until('g', 'round 1 turn'); w.note('ADDRESS CHANGES')
    if rest == 'cable': sh('ip -n g addr del 192.168.2.10/24 dev eth0; ip -n g addr add 192.168.2.50/24 dev eth0; ip -n g route replace default via 192.168.2.1')
    if rest == 'both': sh('ip -n g addr add 192.168.2.50/24 dev eth0; ip -n g route replace default via 192.168.2.1 src 192.168.2.50')
    if rest == 'router':
        cut(w, 'gr', True); time.sleep(40)
        sh('ip -n gr addr del 198.51.100.6/30 dev core; ip -n core addr del 198.51.100.5/30 dev gr; ip -n gr addr add 198.51.100.10/30 dev core; ip -n core addr add 198.51.100.9/30 dev gr; ip -n gr route replace default via 198.51.100.9')
        w.x('gr', 'conntrack -F', ok=True); cut(w, 'gr', False); w.note('router is back with another address')
    if rest == 'hostrouter':
        sh('ip -n hr addr del 198.51.100.2/30 dev core; ip -n core addr del 198.51.100.1/30 dev hr; ip -n hr addr add 198.51.100.14/30 dev core; ip -n core addr add 198.51.100.13/30 dev hr; ip -n hr route replace default via 198.51.100.13')
    time.sleep(45)
def s_lid(w, rest):
    """lid-N[-h]: the laptop sleeps for N seconds."""
    n, _, who = rest.partition('-'); home, ns = ('hr', 'h') if who else ('gr', 'g')
    h, g = match(w, rounds=99, life=int(n) + 60, orders=4, pace=500); w.until('g', 'round 1 turn'); w.note('LID CLOSED')
    p = h if who else g
    sh(f'pkill -STOP -P {p.pid}; kill -STOP {p.pid}'); sh(f'ip -n {ns} link set eth0 down'); time.sleep(float(n))
    sh(f'ip -n {ns} link set eth0 up; ip -n {ns} route replace default via 192.168.{1 if who else 2}.1'); sh(f'pkill -CONT -P {p.pid}; kill -CONT {p.pid}'); w.note('lid open'); time.sleep(35)
def forget(w, home, secs):
    """The router forgets connections nobody used for so long, and then drops what still comes on them."""
    w.nft(home, f'''table ip f {{ set alive {{ type inet_service; flags dynamic, timeout; timeout {secs}s; }}
      chain out {{ type filter hook forward priority 0;
        iifname "lan0" tcp flags & (syn|ack) == syn update @alive {{ tcp sport }} accept
        iifname "lan0" ip protocol tcp tcp sport @alive update @alive {{ tcp sport }} accept
        iifname "core" ip protocol tcp tcp dport @alive update @alive {{ tcp dport }} accept
        ip protocol tcp drop; }} }}''')
def s_quiet(w, rest):
    """quiet-N: the guest's router forgets after N seconds, and the guest thinks for 100."""
    forget(w, 'gr', int(rest)); h, g = match(w, rounds=3, timer=0, think=80, life=140); w.wait(g, 130)
def s_ports(w, rest):
    """ports-drop|reject|443: the guest's network only lets 443 and 80 out."""
    w.nft('gr', f'table ip f {{ chain out {{ type filter hook forward priority 0; iifname "lan0" ip protocol tcp tcp dport != {{ 80, 443 }} {"reject" if rest == "reject" else "drop"}; }} }}')
    if rest == '443': w.server(address='203.0.113.5:443', extra='--port 443')
    else: w.server()
    w.play('h', 'host', rounds=2); g = w.play('g', 'guest', tries=2); w.wait(g, 60)
def s_portal(w, rest):
    """portal-1: a login page answers everything."""
    w.nft('gr', 'table ip q { chain p { type nat hook prerouting priority -100; iifname "lan0" ip protocol tcp redirect to :8080; } }')
    w.bg('gr', 'python3 lab/portal.py', 'portal'); w.bg('gr', 'python3 lab/dns.py 192.168.2.1 -', 'dns'); w.resolver('192.168.2.1')
    w.server(); w.play('h', 'host'); w.until('h', r'code \[.+\]')
    w.wait(w.play('g', 'guest', name='mark'), 30); w.wait(w.play('g', 'guest', relay='funnel.example abc', name='funnel'), 30)
    w.wait(w.play('g', 'guest', relay=w.line.replace('203.0.113.5', 'play.example'), name='name'), 30)
def s_dns(w, rest):
    """dns-ok|drop|none|private: what the network's own name service says about the server's name."""
    if rest in ('ok', 'private'): w.bg('gr', f'python3 lab/dns.py {"203.0.113.5" if rest == "ok" else "192.168.2.1"} -', 'dns')
    if rest == 'none': w.bg('gr', 'python3 lab/dns.py - -', 'dns')
    if rest == 'drop': w.nft('gr', 'table ip f { chain i { type filter hook input priority 0; udp dport 53 drop; } }')
    w.resolver('192.168.2.1'); w.server(); w.play('h', 'host', rounds=2)
    w.wait(w.play('g', 'guest', relay=w.line.replace('203.0.113.5', 'play.example')), 60)
def s_mtu(w, rest):
    """mtu-N[-hole][-h]: small packets only behind the router; with hole nobody is told."""
    n, _, more = rest.partition('-'); home = 'hr' if more.endswith('h') else 'gr'
    sh(f'ip -n {home} link set core mtu {n}; ip -n core link set {home} mtu {n}')
    if 'hole' in more:
        for ns in (home, 'core'): w.nft(ns, 'table ip m { chain o { type filter hook output priority 0; icmp type destination-unreachable drop; } }')
    h, g = match(w, rounds=2); w.wait(g, 100)
def s_near(w, rest):
    """near-same|apart|silent: host and guest in one home network, by the 8-letter code; apart: the Wi-Fi keeps devices apart."""
    if rest == 'apart': sh('bridge -n gr link set dev to_g isolated on; bridge -n gr link set dev to_g2 isolated on')
    if rest == 'silent': w.nft('g2', 'table ip f { chain i { type filter hook input priority 0; ct state new iifname "eth0" drop; } }')
    w.play('g2', 'host', relay='', rounds=2, name='h'); w.until('h', 'offers')
    w.wait(w.play('g', 'guest', relay='', code='192.168.2.11', tries=1), 90)
def s_noarp(w, rest):
    """noarp-1: the router says once that nobody is there."""
    w.server(); w.play('h', 'host', guests=9, map='crossroads'); w.until('h', r'code \[.+\]'); sh('ip -n gr neigh flush all')
    w.nft('gr', 'table ip f { chain o { type filter hook forward priority 0; iifname "lan0" meta mark 0 reject with icmp type host-unreachable; } }')
    g = w.play('g', 'guest', joins=2, life=40); time.sleep(.6); w.x('gr', 'nft delete table ip f'); w.wait(g, 40)
def s_brink(w, rest):
    """brink-HOW-MS: the guest gives each order when their clock shows MS milliseconds."""
    how, _, ms = rest.partition('-'); w.bad('gr', LINES[how]); w.server()
    w.play('h', 'host', rounds=1, orders=0, pace=100, life=85); w.wait(w.play('g', 'guest', brink=ms, orders=1, life=85), 90)
def six(w, native=False):
    """The guest's home has IPv6 alone, with NAT64 and DNS64 at the router."""
    sh('ip -n g addr flush dev eth0; ip -n g -6 addr add fd00:2::10/64 dev eth0 nodad; ip -n gr -6 addr add fd00:2::1/64 dev lan0 nodad; ip -n g -6 route add default via fd00:2::1; ip -n gr -6 route add local 64:ff9b::/96 dev lo')
    w.bg('gr', 'python3 lab/nat64.py', 'nat64'); w.bg('gr', 'python3 lab/dns.py - 64:ff9b::cb00:7105', 'dns'); w.resolver('fd00:2::1'); time.sleep(.5)
def s_six(w, rest):
    """six-name|number|both: a server called by name, or by its IPv4 number, from a network with IPv6 alone."""
    six(w); w.server(); w.play('h', 'host', rounds=2); w.until('h', r'code \[.+\]')
    line = w.line.replace('203.0.113.5', 'play.example') if rest == 'name' else w.line
    if rest == 'dead':
        w.bg('g2', 'true', 'x'); sh('ip -n g addr add 192.168.2.10/24 dev eth0')
    w.wait(w.play('g', 'guest', relay=line, tries=2), 60)
def s_addr(w, rest):
    """addr-1: a computer with cable, Wi-Fi, a VPN, Docker's and a virtual machine's networks."""
    def nic(name, a, kind='dummy'): sh(f'ip -n h link add {name} type {kind}; ip -n h addr add {a} dev {name}; ip -n h link set {name} up')
    if rest == 'vm':
        nic('docker0', '172.17.0.1/16', 'bridge'); nic('br-1', '172.18.0.1/16', 'bridge'); nic('virbr0', '192.168.122.1/24', 'bridge')
    if rest == 'vpn': nic('wg0', '10.8.0.2/24'); nic('tailscale0', '100.101.102.103/32')
    if rest == 'low': nic('virbr0', '192.168.0.1/24', 'bridge'); nic('vboxnet0', '192.168.56.1/24')
    if rest == 'ten':
        sh('ip -n h addr flush dev eth0; ip -n h addr add 10.0.0.23/24 dev eth0; ip -n h route add default via 10.0.0.1'); nic('virbr0', '192.168.122.1/24', 'bridge'); nic('vmnet8', '192.168.200.1/24')
    if rest == 'two': nic('wlan0', '192.168.1.40/24')
    w.wait(w.play('h', 'host', relay='', life=1), 5)
def s_arp(w, rest):
    """arp-1: the home router loses its own next hop for a moment, and says so."""
    w.server(); w.play('h', 'host', guests=9, map='crossroads'); w.until('h', r'code \[.+\]')
    sh('ip -n gr neigh flush all; ip -n core neigh flush all'); w.x('core', "nft 'table arp f { chain i { type filter hook input priority 0; iifname \"gr\" drop; }; }'")
    w.bg('g', f'tcpdump -U -n -i eth0 -w {w.dir}/first.pcap', 'dump'); time.sleep(.3)
    g = w.play('g', 'guest', joins=2, life=40); time.sleep(4); w.x('core', 'nft delete table arp f'); w.wait(g, 30)
def s_bytes(w, rest):
    """bytes-PLAYERS[-POINTS]: a whole match, counting every packet of the host's and one guest's line."""
    n, _, pts = rest.partition('-'); n = int(n)
    w.server()
    for ns in ('hr', 'gr'): w.bg(ns, f'sh -c "exec tcpdump -Z root -U -s 60 -n -i core -w - tcp 2>/dev/null >{w.dir}/{ns}.pcap"', f'dump-{ns}')
    time.sleep(.5)
    o = dict(rounds=99, orders=99, pace=150, timer=0, life=150, points=pts or 1000, map='council-ring' if n == 2 else 'four-rivers')
    w.play('h', 'host', guests=n - 1, **o); ps = []
    for i in range(n - 1): ps.append(w.play(('g', 'g2', 'h')[i], 'guest', name=f'g{i+1}', seed=20 + i, **o))
    w.wait(ps[0], 150); time.sleep(.5)
def s_lobby(w, rest):
    """lobby-N[-h]: the line stands still for N seconds while everyone is in the lobby; then the guest joins again by themselves."""
    n, _, who = rest.partition('-'); home = 'hr' if who else 'gr'
    w.server(); w.play('h', 'host', guests=1, lobby=1, life=100); g = w.play('g', 'guest', life=100, name='g')
    w.until('g', 'SEATED'); time.sleep(1); w.note('LINE STANDS STILL'); cut(w, home, True); time.sleep(float(n)); cut(w, home, False); w.note('line goes on')
    time.sleep(6 if int(n) < 20 else 14); w.wait(w.play('g2', 'guest', life=20, tries=3, name='joins-again'), 25)

def s_half(w, rest):
    """half-1: the server's name has an IPv6 address that swallows everything, and a good IPv4 one."""
    sh('ip -n g -6 addr add 2001:db8:2::10/64 dev eth0 nodad; ip -n gr -6 addr add 2001:db8:2::1/64 dev lan0 nodad; ip -n g -6 route add default via 2001:db8:2::1')
    w.nft('gr', 'table ip6 f { chain i { type filter hook prerouting priority 0; ip6 daddr 2001:db8:9::/48 drop; } }')
    w.bg('gr', 'python3 lab/dns.py 203.0.113.5 2001:db8:9::5', 'dns'); w.resolver('192.168.2.1'); w.server(); w.play('h', 'host', guests=9, map='crossroads'); w.until('h', r'code \[.+\]')
    w.bg('g', "sh -c 'getent ahosts play.example; getent ahostsv6 play.example; ip -6 route get 2001:db8:9::5'", 'names'); time.sleep(1)
    w.wait(w.play('g', 'guest', relay=w.line.replace('203.0.113.5', 'play.example'), joins=2, life=50), 50)
def s_place(w, rest):
    """place-HOW[-never]: the clock for placing waits until the map is on the guest's screen, 6 seconds after the start; never: the guest's game doesn't say so."""
    how, _, never = rest.partition('-'); w.bad('gr', LINES[how]); w.server()
    w.play('h', 'host', rounds=2, sight=1, see=500, place=1000)
    w.wait(w.play('g', 'guest', tries=3, see=999999 if never else 6000, place=40000 if never else 9000), 120)
def s_late(w, rest):
    """late-HOW: the room opens without a server and the host sets one inside the room. A friend at home came in by the code before, one elsewhere comes by the invite."""
    w.bad('gr', LINES[rest]); w.server()
    w.play('g2', 'host', name='hst', late=6, guests=2, map='four-rivers', rounds=2); w.until('hst', 'offers')
    w.play('g3', 'guest', relay='', code='192.168.2.11', name='near', tries=2)
    w.wait(w.play('h', 'guest', name='far', tries=3), 120)
def s_back(w, rest):
    """back-HOW: the guest's game is closed in the middle of a match and opened again: back to the same place with the ticket."""
    w.bad('gr', LINES[rest]); w.server(); o = dict(rounds=99, orders=4, pace=500)
    w.play('h', 'host', life=110, **o); g = w.play('g', 'guest', tries=6, life=110, ticket=f'{w.dir}/ticket', **o)
    w.until('g', 'round 2 turn'); w.note('GAME CLOSED'); g.kill(); time.sleep(12); w.note('game opened again')
    w.play('g', 'guest', name='again', back=f'{w.dir}/ticket', life=60, **o); time.sleep(45)
def s_restart(w, rest):
    """restart-HOW: the host's game is closed in the middle of a match and opened again: the match goes on, and the guest is back by themselves."""
    w.bad('hr', LINES[rest]); w.server(); o = dict(rounds=99, orders=4, pace=500)
    h = w.play('h', 'host', life=110, save=f'{w.dir}/save', **o); w.play('g', 'guest', tries=6, life=110, **o)
    w.until('g', 'round 2 turn'); w.note('HOST CLOSED'); h.kill(); time.sleep(12); w.note('host opened again')
    w.play('h', 'host', name='again', resume=f'{w.dir}/save', life=60, **o); time.sleep(45)
def s_four(w, rest):
    """four-HOW: four players, the three guests behind this line."""
    w.bad('gr', LINES[rest]); w.server(); o = dict(rounds=3, orders=3, pace=300, life=140, map='four-rivers')
    w.play('h', 'host', guests=3, **o); ps = [w.play(n, 'guest', name=f'gst{i}', seed=20 + i, tries=3, **o) for i, n in enumerate(('g', 'g2', 'g3'))]
    for p in ps: w.wait(p, 140)
