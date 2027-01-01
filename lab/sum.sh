#!/bin/sh
# sum.sh NAME... : one block per run with what mattered
cd "$(dirname "$0")/../build/lab/runs"
for n in "$@"; do echo "== $n: $(grep -c 'round' $n/all.txt) turns"; grep -E 'SEATED|ENDED|LOST|BACK|CUT|END of|waits|OUT OF|REFUSED|FAILED|ok=|away \[[0-9]|server line open=false|never|BROKEN|----' $n/all.txt | grep -v 'server starts\|host has ended' | cut -c1-170; grep -hE 'SERVER lost|LOST|REFUSED|ERROR' $n/server/*.log 2>/dev/null | cut -c1-140 | sort | uniq -c | head -5; done
