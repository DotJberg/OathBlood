"""count.py RUN: kB up and down of each home's line, and the largest burst, from the packet records."""
import struct, sys, collections
for run in sys.argv[1:]:
    for home in ('hr', 'gr'):
        d = open(f'build/lab/runs/{run}/{home}.pcap', 'rb').read(); i = 24; tot = collections.Counter(); tick = collections.Counter(); sec = collections.Counter(); t0 = None; per = collections.defaultdict(lambda: [0, 0])
        while i + 16 <= len(d):
            s, us, cap, ln = struct.unpack('<IIII', d[i:i+16]); p = d[i+16:i+16+cap]; i += 16 + cap; t = s + us / 1e6; t0 = t0 or t
            up = p[26:30] != b'\xcb\x00\x71\x05'; k = 'up' if up else 'down'
            port = struct.unpack('>H', p[34:36] if up else p[36:38])[0]
            tot[k] += ln; tick[k, int((t - t0) * 10)] += ln; sec[k, int(t - t0)] += ln; per[port][0 if up else 1] += ln; last = t
        b = {k: max([v for (a, _), v in tick.items() if a == k]) for k in tot}; c = {k: max([v for (a, _), v in sec.items() if a == k]) for k in tot}
        print(f'{run} {home}: {last-t0:.0f} s, ' + ', '.join(f'{k} {tot[k]/1000:.0f} kB (0.1 s: {b[k]/1000:.0f} kB, 1 s: {c[k]/1000:.0f} kB)' for k in ('up', 'down')) + '; each line up/down kB: ' + ' '.join(f'{a/1000:.0f}/{b_/1000:.0f}' for a, b_ in per.values()))
