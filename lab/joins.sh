#!/bin/sh
# joins.sh NAME... : all joins of each run together
cd "$(dirname "$0")/../build/lab/runs"
for n in "$@"; do python3 - $n <<'P'
import re,sys,glob,collections
n=sys.argv[1]; ok=0; mids=[]; mx=[]; bad=collections.Counter(); t=[]
for f in glob.glob(f'{n}/g*.log'):
    s=open(f).read()
    m=[int(x) for x in re.findall(r'SEATED after (\d+)',s)]; mids+=m
    for ms,why in re.findall(r'ENDED won=false after (\d+) ms: (.*)',s): bad[why]+=1; t.append(int(ms))
mids.sort()
print(f'{n:16} {len(mids)} joined, middle {mids[len(mids)//2] if mids else 0} ms, longest {mids[-1] if mids else 0} ms; failed {sum(bad.values())} after {t}: {dict(bad)}')
P
done
