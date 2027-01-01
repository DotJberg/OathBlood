"""Bad networks to try the server in, for Linux. Nothing here touches the computer's own network.
A small internet in namespaces: srv 203.0.113.5, two homes behind routers (h; g, g2, g3), core in the middle.

  lab/build.sh                                 builds the player without a screen and the server
  python3 lab/world.py line-d300 still-30      plays these scenes side by side, each in a network of its own
  lab/sum.sh line-d300 still-30                what mattered in them; everything is in build/lab/runs/NAME/all.txt
  lab/joins.sh join-loss5                      how long the joins of join-... took

scenes.py lists the scenes. To compare two versions, build each with a name (lab/build.sh old) and add -b old."""
import sys; sys.dont_write_bytecode = True
import os, re, subprocess as sp, sys, time, shutil, threading
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = ROOT + '/build/lab'
BUILD = 'new'
def sh(c, ok=False):
    r = sp.run(c, shell=True, capture_output=True, text=True)
    if r.returncode and not ok: raise SystemExit(f'!! {c}: {r.stderr.strip()[:300]}')
    return r.stdout

class World:
    def __init__(w, name):
        w.name, w.dir, w.procs, w.logs = name, f'{L}/runs/{name}', [], []
        shutil.rmtree(w.dir, ignore_errors=True); os.makedirs(w.dir)
        w.t0 = time.time()
        sh('mount -t tmpfs none /run; mkdir -p /run/netns')
        for n in 'core srv hr gr h g g2 g3'.split(): sh(f'ip netns add {n}; ip -n {n} link set lo up')
        w.link('core', 'srv', '203.0.113.1/24', '203.0.113.5/24')
        w.link('core', 'hr', '198.51.100.1/30', '198.51.100.2/30')
        w.link('core', 'gr', '198.51.100.5/30', '198.51.100.6/30')
        for r, sub, kids in (('hr', '192.168.1', ['h']), ('gr', '192.168.2', ['g', 'g2', 'g3'])):
            sh(f'ip -n {r} link add lan0 type bridge; ip -n {r} addr add {sub}.1/24 dev lan0; ip -n {r} link set lan0 up')
            for i, k in enumerate(kids):
                sh(f'ip -n {r} link add to_{k} type veth peer name eth0 netns {k}; ip -n {r} link set to_{k} master lan0 up')
                sh(f'ip -n {k} addr add {sub}.{10+i}/24 dev eth0; ip -n {k} link set eth0 up; ip -n {k} route add default via {sub}.1')
            sh(f'ip -n {r} route add default via {"198.51.100.1" if r=="hr" else "198.51.100.5"}')
            w.x(r, "nft 'table ip n { chain p { type nat hook postrouting priority 100; oifname \"core\" masquerade; }; }'")
        sh('ip -n srv route add default via 203.0.113.1')
        for n in ('core', 'hr', 'gr'): w.x(n, 'sysctl -qw net.ipv4.ip_forward=1')
    def link(w, a, b, ia, ib):
        sh(f'ip -n {a} link add {b} type veth peer name {a} netns {b}; ip -n {a} addr add {ia} dev {b}; ip -n {b} addr add {ib} dev {a}; ip -n {a} link set {b} up; ip -n {b} link set {a} up')
    def x(w, ns, c, ok=False): return sh(f'ip netns exec {ns} {c}', ok)
    def bg(w, ns, c, log):
        w.logs.append(log)
        p = sp.Popen(f'exec ip netns exec {ns} {c} > {w.dir}/{log}.log 2>&1', shell=True, cwd=ROOT, stdin=sp.DEVNULL); w.procs.append(p); return p
    def bad(w, home, how):
        """netem on both directions of a home's line outside, or None for a good line."""
        for ns, dev in ((home, 'core'), ('core', home)):
            sh(f'tc -n {ns} qdisc replace dev {dev} root netem {how} limit 2000' if how else f'tc -n {ns} qdisc del dev {dev} root', ok=not how)
    def server(w, reach='open', address='203.0.113.5', extra=''):
        w.note('server starts')
        if reach == 'tunnel': address = w.funnel()
        w.srv = w.bg('srv', f"script -qfc '{L}/{BUILD}/relay --folder {w.dir}/server --reach {reach} --address {address} {extra}' /dev/null", 'server')
        for _ in range(60):
            time.sleep(.1)
            m = re.search(r'^    (\S+ \S+)\s*$', open(f'{w.dir}/server.log').read(), re.M)
            if m: w.line = m[1]; break
        return w.line
    def funnel(w):
        """A tunnel's end on the server's computer, whose signer everyone here trusts."""
        d = w.dir
        sh(f'openssl req -x509 -newkey rsa:2048 -nodes -days 9 -subj /CN=lab -keyout {d}/ca.key -out {d}/ca.pem')
        sh(f'openssl req -newkey rsa:2048 -nodes -subj /CN=play.example -keyout {d}/leaf.key -out {d}/leaf.csr')
        open(f'{d}/ext', 'w').write('subjectAltName=DNS:play.example\nbasicConstraints=CA:FALSE\n')
        sh(f'openssl x509 -req -days 9 -in {d}/leaf.csr -CA {d}/ca.pem -CAkey {d}/ca.key -CAcreateserial -extfile {d}/ext -out {d}/leaf.pem')
        open(f'{d}/hosts', 'w').write('203.0.113.5 play.example\n')
        sh(f'mount --bind {d}/ca.pem /etc/ssl/certs/ca-certificates.crt; mount --bind {d}/hosts /etc/hosts')
        w.bg('srv', f'python3 lab/funnel.py {d}', 'funnel')
        return 'play.example'
    def play(w, ns, mode, relay=None, **o):
        o.setdefault('name', ns); o.setdefault('file', f'{w.dir}/code'); o.setdefault('life', 150)
        a = ' '.join(f"'{k}={v}'" for k, v in o.items())
        return w.bg(ns, f"{L}/{BUILD}/lab mode={mode} 'relay={w.line if relay is None else relay}' {a}", o['name'])
    def note(w, t): open(f'{w.dir}/notes.log', 'a').write(f'{w.stamp()} ---- {t}\n')
    def stamp(w): return '%.2f' % (time.time() % 3600)
    def bytes(w, ns, dev='eth0'): return [int(open_ns(ns, f'/sys/class/net/{dev}/statistics/{k}_bytes')) for k in ('tx', 'rx')]
    def wait(w, p, most=150):
        try: p.wait(most)
        except sp.TimeoutExpired: w.note('still running when the time was up')
    def run_tc(w, ns, dev, how): sh(f'tc -n {ns} qdisc replace dev {dev} root netem {how}')
    def nft(w, ns, rules):
        open(f'{w.dir}/{ns}.nft', 'w').write(rules.rstrip()[:-1] + '\n}\n'); w.x(ns, f'nft -f {w.dir}/{ns}.nft')
    def resolver(w, ip):
        os.makedirs('/run/systemd/resolve', exist_ok=True); open('/run/systemd/resolve/stub-resolv.conf', 'w').write(f'nameserver {ip}\noptions timeout:5 attempts:2\n')
    def grep(w, log, what): return os.path.exists(f'{w.dir}/{log}.log') and re.search(what, open(f'{w.dir}/{log}.log').read()) is not None
    def until(w, log, what, most=60):
        end = time.time() + most
        while time.time() < end:
            if w.grep(log, what): return True
            time.sleep(.05)
        w.note(f'never saw {what} in {log}'); return False
    def end(w):
        for p in w.procs: p.terminate()
        lines = []
        for l in set(w.logs) | {'notes'}:
            if l == 'server' or not os.path.exists(f'{w.dir}/{l}.log'): continue
            for t in open(f'{w.dir}/{l}.log'):
                try: lines.append((float(t.split()[0]), t.rstrip()))
                except (ValueError, IndexError): lines.append((9999, t.rstrip()))
        lines.sort()
        t0 = w.t0 % 3600
        with open(f'{w.dir}/all.txt', 'w') as f:
            for s, t in lines: f.write(('%6.1f ' % (s - t0) if s != 9999 else '       ') + t.split(' ', 1)[-1] + '\n')
def open_ns(ns, path): return sh(f'ip netns exec {ns} cat {path}')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '-b': BUILD = a[1]; a = a[2:]
    import scenes
    if a[0] == '--in':
        w = World(a[1])
        try: scenes.run(w)
        except Exception as e: import traceback; w.note('BROKEN ' + traceback.format_exc())
        w.end()
    else:
        ps = []
        for n in a:
            ps.append(sp.Popen(['unshare', '-rnm', '--fork', '--pid', '--kill-child', '--mount-proc', 'nice', '-n', '10', sys.executable, __file__, '-b', BUILD, '--in', n]))
            time.sleep(.4)
        for p in ps: p.wait()
