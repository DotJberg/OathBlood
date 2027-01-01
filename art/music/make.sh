#!/usr/bin/env bash
# Rebuilds all music and sounds into data/audio. One track only: python3 art/music/music.py title
set -euo pipefail
cd "$(dirname "$0")"
nice -n 10 python3 music.py
nice -n 10 python3 sounds.py
