#!/bin/bash
# looks at all shots, wide and upright: ./walks.sh      then  python3 walks.py
cd "$(dirname "$0")"; mkdir -p out/log; (for s in ${W-01 02 03 04 06 07 09 10 11 12 13}; do echo "s$s"; done; for s in ${T-01 02 03 06 07 11 12 13}; do echo "s$s --tall"; done) | xargs -P 3 -I{} sh -c 'set -- {}; node film.cjs $1 --walk $2 > out/log/walk_$1$2.log 2>&1'
